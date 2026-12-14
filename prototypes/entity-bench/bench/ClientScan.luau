--!nocheck
--!native
-- The client's per-frame calm-school work, two ways, on the same schools and the same camera path.
--
-- `current` copies what the game does on 2026-11-03 (src/client/Fish/FishLooks.luau, People/PeopleLooks.luau,
-- Eating/Eating.luau, Look/SharkLooks.luau): FishLooks, PeopleLooks, suction and the auto-bite each loop over every
-- school, and each evaluates the schools it wants on its own, so a school near the shark is evaluated up to four
-- times a frame; the faces' look target reads every drawn part's Parent and Position.
--
-- `optimized` does the same work once: schools sit in a static 2D grid built when the records arrive (a school's
-- path never moves, so its cells never change), the few that draw from far away (giants, ships, big NPC sharks) sit
-- in a short list of their own, each school near the camera is evaluated at most once a frame into a cache that
-- drawing, people, eating and look targets all read, and with `lod` schools further away are re-evaluated less often
-- (every 2nd frame past LOD_NEAR studs, every 4th past LOD_FAR), staggered by id, keeping their last positions.
--
-- Both build the same CFrames for the same fish. Instances are left to the engine bench: `moveCFrames` holds what
-- would go to BulkMoveTo, and `movedSchools` how many schools were moved.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local CalmSchool = require(Shared.Fish.CalmSchool)
local FishConfig = require(Shared.Fish.FishConfig)
local EatConfig = require(Shared.Eating.EatConfig)
local Growth = require(Shared.Eating.Growth)

local C = FishConfig
local E = EatConfig

local PEOPLE_RADIUS, PEOPLE_MAX = 220, 16
local CELL = 200
local LOD_NEAR, LOD_FAR = 120, 200

local ClientScan = {}

-- Stand-in pool axes (FishLooks: front −Z, up +Y): x = right, y = up.
local XF, XU, XR, YF, YU, YR = 0, 0, 1, 0, 1, 0

local function couldReach(school, point, reach)
	local record = school.record
	local bound = math.max(record.radiusX, record.radiusZ) + record.rise + school.spread + school.wander
	return (record.center - point).Magnitude - bound < reach
end

local function fishCFrame(p, forward, swing, beat, tau, wiggle)
	local level = Vector3.yAxis - forward * forward.Y
	local up = if level.Magnitude > 1e-3 then level.Unit else Vector3.zAxis
	local right = forward:Cross(up)
	local a = swing * math.sin(beat * tau + wiggle)
	local ca, sa = math.cos(a), math.sin(a)
	local f = forward * ca + right * sa
	local r = right * ca - forward * sa
	local x = f * XF + up * XU + r * XR
	local y = f * YF + up * YU + r * YR
	return CFrame.fromMatrix(p, x, y)
end

function ClientScan.new(schools)
	local s = {
		schools = schools,
		pos = table.create(C.MAX_COUNT, Vector3.zero),
		dir = table.create(C.MAX_COUNT, Vector3.zero),
		nearSchools = {},
		nearGap = {},
		peopleDist = table.create(PEOPLE_MAX, 0),
		peoplePos = table.create(PEOPLE_MAX, Vector3.zero),
		moveCFrames = table.create(C.MAX_DRAWN),
		movedSchools = 0,
		evaluations = 0,
		-- optimized
		cells = {},
		wide = {},
		stamp = table.create(#schools, 0),
		slotOf = table.create(#schools, 0),
		used = table.create(#schools, 0),
		active = {},
		slotPos = {},
		slotDir = {},
		slotAt = {},
		freeSlots = {},
		frame = 0,
		candidates = {},
		cachedCFrames = {},
	}
	for k, school in schools do
		local record = school.record
		local species = school.species
		local bound = math.max(record.radiusX, record.radiusZ) + record.rise + school.spread + school.wander
		school.bench = { index = k, bound = bound, drawR = species.drawRadius or C.DRAW_RADIUS }
		if (species.drawRadius or C.DRAW_RADIUS) > C.DRAW_RADIUS then
			table.insert(s.wide, school)
		else
			local cx0 = math.floor((record.center.X - bound) / CELL)
			local cx1 = math.floor((record.center.X + bound) / CELL)
			local cz0 = math.floor((record.center.Z - bound) / CELL)
			local cz1 = math.floor((record.center.Z + bound) / CELL)
			for cx = cx0, cx1 do
				for cz = cz0, cz1 do
					local key = cx * 65536 + cz
					local list = s.cells[key]
					if not list then
						list = {}
						s.cells[key] = list
					end
					table.insert(list, school)
				end
			end
		end
	end
	return s
end

-- What the frame is about: the camera, the shark's mouth and size, and server time.
export type Frame = {
	eye: Vector3,
	mouth: Vector3,
	forward: Vector3,
	length: number,
	class: number,
	t: number,
	look: boolean, -- a face refreshes its look target this frame
}

-- ---------------------------------------------------------------------------------------------------------------
-- The game as built.

local function currentDraw(s, f)
	local minLength = E.IGNORE_RATIO * f.length
	local eye, t = f.eye, f.t
	local nearSchools, nearGap = s.nearSchools, s.nearGap
	local count = 0
	for _, school in s.schools do
		local record = school.record
		local species = school.species
		if species.length < minLength or species.draw == "avatar" then
			continue
		end
		local gap = (record.center - eye).Magnitude - math.max(record.radiusX, record.radiusZ) - school.spread
		if gap < (species.drawRadius or C.DRAW_RADIUS) then
			count += 1
			local k = count
			while k > 1 and nearGap[k - 1] > gap do
				nearSchools[k], nearGap[k] = nearSchools[k - 1], nearGap[k - 1]
				k -= 1
			end
			nearSchools[k], nearGap[k] = school, gap
		end
	end
	local moveCFrames = s.moveCFrames
	table.clear(moveCFrames)
	local budget = C.MAX_DRAWN
	local pos, dir = s.pos, s.dir
	s.movedSchools = 0
	for k = 1, count do
		local school = nearSchools[k]
		if budget >= school.count then
			budget -= school.count
			s.movedSchools += 1
			local record = school.record
			local species = school.species
			local swing = math.rad(species.wiggle)
			local beat = 2 * math.pi * species.beat
			local tau = t - record.spawnTime
			local n = CalmSchool.evaluate(school, t, pos, dir)
			s.evaluations += 1
			for i = 1, n do
				if not CalmSchool.alive(school, i) then
					continue
				end
				table.insert(moveCFrames, fishCFrame(pos[i], dir[i], swing, beat, tau, school.wiggle[i]))
			end
		end
	end
end

local function currentPeople(s, f)
	local eye, t = f.eye, f.t
	local pos, dir = s.pos, s.dir
	local dist, at = s.peopleDist, s.peoplePos
	local count = 0
	for _, school in s.schools do
		if school.species.draw ~= "avatar" then
			continue
		end
		local record = school.record
		local gap = (record.center - eye).Magnitude - math.max(record.radiusX, record.radiusZ) - school.spread
		if gap > PEOPLE_RADIUS then
			continue
		end
		local n = CalmSchool.evaluate(school, t, pos, dir)
		s.evaluations += 1
		for i = 1, n do
			if not CalmSchool.alive(school, i) then
				continue
			end
			local d = (pos[i] - eye).Magnitude
			if d > PEOPLE_RADIUS or (count >= PEOPLE_MAX and d >= dist[count]) then
				continue
			end
			count = math.min(count + 1, PEOPLE_MAX)
			local k = count
			while k > 1 and dist[k - 1] > d do
				dist[k], at[k] = dist[k - 1], at[k - 1]
				k -= 1
			end
			dist[k], at[k] = d, pos[i]
		end
	end
	return count
end

local function currentSuck(s, f)
	local pos, dir = s.pos, s.dir
	local mouth, forward, length, class, t = f.mouth, f.forward, f.length, f.class, f.t
	local reach, cone = E.SUCK_REACH, E.SUCK_CONE
	local hits = 0
	for _, school in s.schools do
		local prey = E.PREY[school.record.species]
		if not prey or prey.class > class then
			continue
		end
		local fishLength = school.species.length
		local mode = Growth.mode(length, fishLength)
		if (mode ~= "gulp" and mode ~= "snap") or not couldReach(school, mouth, reach * length + fishLength) then
			continue
		end
		local n = CalmSchool.evaluate(school, t, pos, dir)
		s.evaluations += 1
		for i = 1, n do
			if not CalmSchool.alive(school, i) then
				continue
			end
			if Growth.inReach(mouth, forward, length, pos[i], E.PREY_RADIUS * fishLength, reach, cone) then
				hits += 1
			end
		end
	end
	return hits
end

local function currentBite(s, f)
	local pos, dir = s.pos, s.dir
	local mouth, forward, length, class, t = f.mouth, f.forward, f.length, f.class, f.t
	local best = math.huge
	for _, school in s.schools do
		local fishLength = school.species.length
		local mode = Growth.mode(length, fishLength)
		if mode == "ignore" or not couldReach(school, mouth, E.BITE_REACH * length + fishLength) then
			continue
		end
		local prey = E.PREY[school.record.species]
		local n = CalmSchool.evaluate(school, t, pos, dir)
		s.evaluations += 1
		for i = 1, n do
			if not CalmSchool.alive(school, i) then
				continue
			end
			local radius = E.PREY_RADIUS * fishLength
			if not Growth.inReach(mouth, forward, length, pos[i], radius, E.BITE_REACH, E.BITE_CONE) then
				continue
			end
			if prey and prey.class > class then
				continue
			end
			local d = (pos[i] - mouth).Magnitude
			if prey and mode == "bite" and d < best then
				best = d
			end
		end
	end
	return best
end

-- FishLooks.nearest: every drawn part's Parent and Position (parts given), for a face's look target.
local function currentNearest(parts, moved, from, range, forward, field)
	local best, bestDistance = nil, range
	for k = 1, moved do
		local part = parts[k]
		if part.Parent then
			local offset = part.Position - from
			local distance = offset.Magnitude
			if distance < bestDistance and distance > 1e-3 and offset:Dot(forward) >= field * distance then
				best, bestDistance = part.Position, distance
			end
		end
	end
	return best
end

function ClientScan.current(s, f: Frame, parts: { BasePart }?)
	currentDraw(s, f)
	currentPeople(s, f)
	currentSuck(s, f)
	currentBite(s, f)
	if f.look and parts then
		currentNearest(parts, math.min(#s.moveCFrames, #parts), f.mouth, 48, f.forward, -0.3)
	end
end

-- ---------------------------------------------------------------------------------------------------------------
-- One gather, one evaluation per school, shared by everything.

local function slotFor(s, school)
	local k = school.bench.index
	local slot = s.slotOf[k]
	if slot == 0 then
		slot = table.remove(s.freeSlots) or (#s.slotPos + 1)
		if not s.slotPos[slot] then
			s.slotPos[slot] = table.create(C.MAX_COUNT, Vector3.zero)
			s.slotDir[slot] = table.create(C.MAX_COUNT, Vector3.zero)
			s.cachedCFrames[slot] = table.create(C.MAX_COUNT)
		end
		s.slotOf[k] = slot
		s.slotAt[slot] = -1
		table.insert(s.active, k)
	end
	return slot
end

local function gather(s, school, f, frame, list)
	local b = school.bench
	if s.stamp[b.index] == frame then
		return
	end
	s.stamp[b.index] = frame
	local record = school.record
	local gap = (record.center - f.eye).Magnitude - math.max(record.radiusX, record.radiusZ) - school.spread
	if gap < b.drawR or couldReach(school, f.mouth, E.BITE_REACH * f.length + school.species.length) then
		b.gap = gap
		table.insert(list, school)
	end
end

function ClientScan.optimized(s, f: Frame, lod: boolean, parts: { BasePart }?)
	s.frame += 1
	local frame = s.frame
	local candidates = s.candidates
	table.clear(candidates)
	local eye = f.eye
	local r = C.DRAW_RADIUS
	local cx0, cx1 = math.floor((eye.X - r) / CELL), math.floor((eye.X + r) / CELL)
	local cz0, cz1 = math.floor((eye.Z - r) / CELL), math.floor((eye.Z + r) / CELL)
	for cx = cx0, cx1 do
		for cz = cz0, cz1 do
			local list = s.cells[cx * 65536 + cz]
			if list then
				for _, school in list do
					gather(s, school, f, frame, candidates)
				end
			end
		end
	end
	for _, school in s.wide do
		gather(s, school, f, frame, candidates)
	end
	-- Nearest first.
	for k = 2, #candidates do
		local school = candidates[k]
		local gap = school.bench.gap
		local j = k
		while j > 1 and candidates[j - 1].bench.gap > gap do
			candidates[j] = candidates[j - 1]
			j -= 1
		end
		candidates[j] = school
	end

	local t = f.t
	local minLength = E.IGNORE_RATIO * f.length
	local moveCFrames = s.moveCFrames
	table.clear(moveCFrames)
	local budget = C.MAX_DRAWN
	s.movedSchools = 0
	local peopleCount = 0
	local dist, at = s.peopleDist, s.peoplePos
	local mouth, forward, length, class = f.mouth, f.forward, f.length, f.class
	local best = math.huge
	local look = f.look
	local lookBest, lookDistance = nil, 48
	for _, school in candidates do
		local b = school.bench
		local record = school.record
		local species = school.species
		local n = school.count
		local fishLength = species.length
		local avatar = species.draw == "avatar"
		local mode = Growth.mode(length, fishLength)
		local drawIt = not avatar and fishLength >= minLength and b.gap < b.drawR and budget >= n
		local peopleIt = avatar and b.gap <= PEOPLE_RADIUS
		local eatIt = mode ~= "ignore" and couldReach(school, mouth, E.BITE_REACH * length + fishLength)
		if not (drawIt or peopleIt or eatIt) then
			continue
		end
		local slot = slotFor(s, school)
		s.used[b.index] = frame
		local pos, dir = s.slotPos[slot], s.slotDir[slot]
		-- Re-evaluate now, or keep the last positions for a far school between its turns (never one at the mouth).
		local fresh = true
		if lod and s.slotAt[slot] >= 0 and not eatIt then
			local every = if b.gap > LOD_FAR then 4 elseif b.gap > LOD_NEAR then 2 else 1
			fresh = (frame + record.id) % every == 0
		end
		if fresh then
			CalmSchool.evaluate(school, t, pos, dir)
			s.evaluations += 1
			s.slotAt[slot] = frame
		end
		if peopleIt then
			for i = 1, n do
				if not CalmSchool.alive(school, i) then
					continue
				end
				local d = (pos[i] - eye).Magnitude
				if d > PEOPLE_RADIUS or (peopleCount >= PEOPLE_MAX and d >= dist[peopleCount]) then
					continue
				end
				peopleCount = math.min(peopleCount + 1, PEOPLE_MAX)
				local k = peopleCount
				while k > 1 and dist[k - 1] > d do
					dist[k], at[k] = dist[k - 1], at[k - 1]
					k -= 1
				end
				dist[k], at[k] = d, pos[i]
			end
		end
		if drawIt then
			budget -= n
			if fresh then
				s.movedSchools += 1
				local swing = math.rad(species.wiggle)
				local beat = 2 * math.pi * species.beat
				local tau = t - record.spawnTime
				local wiggle = school.wiggle
				for i = 1, n do
					if CalmSchool.alive(school, i) then
						table.insert(moveCFrames, fishCFrame(pos[i], dir[i], swing, beat, tau, wiggle[i]))
					end
				end
			end
			if look then
				for i = 1, n do
					if CalmSchool.alive(school, i) then
						local offset = pos[i] - mouth
						local d = offset.Magnitude
						if d < lookDistance and d > 1e-3 and offset:Dot(forward) >= -0.3 * d then
							lookBest, lookDistance = pos[i], d
						end
					end
				end
			end
		end
		if eatIt then
			local prey = E.PREY[record.species]
			local radius = E.PREY_RADIUS * fishLength
			local edible = prey ~= nil and prey.class <= class
			local suckable = edible and (mode == "gulp" or mode == "snap")
			for i = 1, n do
				if not CalmSchool.alive(school, i) then
					continue
				end
				local p = pos[i]
				if suckable then
					Growth.inReach(mouth, forward, length, p, radius, E.SUCK_REACH, E.SUCK_CONE)
				end
				if
					Growth.inReach(mouth, forward, length, p, radius, E.BITE_REACH, E.BITE_CONE)
					and edible
					and mode == "bite"
				then
					best = math.min(best, (p - mouth).Magnitude)
				end
			end
		end
	end
	-- Schools no longer in use hand their slots back.
	local active = s.active
	local j = 1
	while j <= #active do
		local k = active[j]
		if s.used[k] ~= frame then
			table.insert(s.freeSlots, s.slotOf[k])
			s.slotOf[k] = 0
			active[j] = active[#active]
			active[#active] = nil
		else
			j += 1
		end
	end
	return lookBest, best, peopleCount
end

return ClientScan
