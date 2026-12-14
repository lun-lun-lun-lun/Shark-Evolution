--!nocheck
--!native
-- Further optimizations that may or may not pay, each against what the game does now (2026-11-03, after the
-- optimization pass): the shipped client frame (the game's own SchoolView) against the code before it and against
-- the shipped code with its distance updates or frustum skipping off; other grid cells and update schedules, with the
-- on-screen error a schedule costs; ways of building a fish's CFrame; ways of batching BulkMoveTo; ways of hiding a
-- pooled part; bones instead of parts; tier-B variants (neighbour caps, cell sizes, 2D columns, a dense counting-sort
-- hash); packet builders; a predator's turn; sorting near schools; and what a CFrame costs the garbage collector.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local CalmSchool = require(Shared.Fish.CalmSchool)
local FishConfig = require(Shared.Fish.FishConfig)
local SchoolGrid = require(Shared.Fish.SchoolGrid)
local EatConfig = require(Shared.Eating.EatConfig)
local Growth = require(Shared.Eating.Growth)
local Bench = script.Parent -- ServerStorage.EntityBench in Studio's RunScript, ReplicatedStorage.EntityBench live
local Util = require(Bench.Util)
local Layout = require(Bench.Layout)
local ClientScan = require(Bench.ClientScan)
local SchoolView = require(Bench.Client.SchoolView)

local C = FishConfig
local E = EatConfig

local Experiments = {}

local magnitude = vector.magnitude
local cross = vector.cross
local XF, XU, XR, YF, YU, YR = 0, 0, 1, 0, 1, 0

-- ---------------------------------------------------------------------------------------------------------------
-- The shipped client frame: FishLooks, PeopleLooks and eating as built after the pass, reading the game's own
-- SchoolView. `lod` false asks every school for exact positions; `frustum` false moves schools out of view too.

local function couldReach(school, point, reach)
	return (school.record.center - point).Magnitude - SchoolGrid.bound(school) < reach
end

local function shippedFrame(state, f, lod, frustum)
	SchoolView.setView(CFrame.lookAt(f.eye, f.eye + f.forward), 70, 16 / 9, f.t)
	SchoolView.nextFrame()
	SchoolView.setMouth(f.mouth, math.max(E.SUCK_REACH, E.BITE_REACH) * f.length + E.MOUTH_GATHER)
	local near, count = SchoolView.near()
	local t = SchoolView.time()
	local minLength = E.IGNORE_RATIO * f.length
	local moveCFrames = state.moveCFrames
	table.clear(moveCFrames)
	local drawn, drawnNow = state.drawn, state.drawnNow
	table.clear(drawnNow)
	local budget = C.MAX_DRAWN
	state.stale = state.stale or {}
	table.clear(state.stale)
	for k = 1, count do
		local school = near[k]
		local species = school.species
		if species.length < minLength or species.draw == "avatar" then
			continue
		end
		local radius = (species.drawRadius or C.DRAW_RADIUS) + (if drawn[school] then C.DRAW_HYSTERESIS else 0)
		local n = school.count
		if SchoolView.gap(school) >= radius or budget < n then
			continue
		end
		budget -= n
		drawn[school] = true
		drawnNow[school] = true
		if frustum and not SchoolView.visible(school) then
			continue
		end
		local pos, dir, fresh = SchoolView.fish(school, not lod)
		if not pos then
			continue
		end
		if not fresh then
			table.insert(state.stale, school)
			continue
		end
		local record = school.record
		local swing = math.rad(species.wiggle)
		local beat = 2 * math.pi * species.beat
		local tau = t - record.spawnTime
		local wiggle = school.wiggle
		for i = 1, n do
			if not CalmSchool.alive(school, i) then
				continue
			end
			local forward = dir[i]
			local level = Vector3.yAxis - forward * forward.Y
			local lm = magnitude(level)
			local up = if lm > 1e-3 then level / lm else Vector3.zAxis
			local right = cross(forward, up)
			local a = swing * math.sin(beat * tau + wiggle[i])
			local ca, sa = math.cos(a), math.sin(a)
			local fw = forward * ca + right * sa
			local r = right * ca - forward * sa
			table.insert(moveCFrames, CFrame.fromMatrix(pos[i], fw * XF + up * XU + r * XR, fw * YF + up * YU + r * YR))
		end
	end
	for school in drawn do
		if not drawnNow[school] then
			drawn[school] = nil
		end
	end
	-- People.
	local reach = 220 + C.DRAW_HYSTERESIS
	local people = 0
	for k = 1, count do
		local school = near[k]
		if school.species.draw ~= "avatar" or SchoolView.gap(school) > reach then
			continue
		end
		local pos = SchoolView.fish(school, true)
		if pos then
			for i = 1, school.count do
				if CalmSchool.alive(school, i) and (pos[i] - f.eye).Magnitude <= 220 then
					people += 1
				end
			end
		end
	end
	-- Eating: suction and the auto-bite.
	local mouth, forward, length, class = f.mouth, f.forward, f.length, f.class
	for k = 1, count do
		local school = near[k]
		local fishLength = school.species.length
		local mode = Growth.mode(length, fishLength)
		if mode == "ignore" or not couldReach(school, mouth, E.BITE_REACH * length + fishLength) then
			continue
		end
		local pos = SchoolView.fish(school, true)
		if not pos then
			continue
		end
		local prey = E.PREY[school.record.species]
		local radius = E.PREY_RADIUS * fishLength
		for i = 1, school.count do
			if CalmSchool.alive(school, i) then
				local p = pos[i]
				if prey and prey.class <= class and (mode == "gulp" or mode == "snap") then
					Growth.inReach(mouth, forward, length, p, radius, E.SUCK_REACH, E.SUCK_CONE)
				end
				Growth.inReach(mouth, forward, length, p, radius, E.BITE_REACH, E.BITE_CONE)
			end
		end
	end
	-- A face's look target, from the cache.
	if f.look then
		local best = 48
		for school in drawnNow do
			local pos = SchoolView.cached(school)
			if pos then
				for i = 1, school.count do
					local d = magnitude(pos[i] - mouth)
					if d < best then
						best = d
					end
				end
			end
		end
	end
	return people
end

-- How far behind where they should be the fish of schools kept from an earlier frame are drawn, in pixels on a
-- 1080-pixel-high screen with a 70° field of view: their cached positions against this frame's.
local truePos, trueDir = table.create(32, Vector3.zero), table.create(32, Vector3.zero)
local function staleError(state, f, errors)
	local pixelsPerRadian = 1080 / math.rad(70)
	for _, school in state.stale do
		local cached = SchoolView.cached(school)
		if cached then
			CalmSchool.evaluate(school, f.t, truePos, trueDir)
			for i = 1, school.count do
				local distance = math.max(magnitude(truePos[i] - f.eye), 1)
				table.insert(errors, magnitude(truePos[i] - cached[i]) / distance * pixelsPerRadian)
			end
		end
	end
end

local function legs(landmarks)
	return {
		{ name = "start", from = Layout.SPAWN, heading = Vector3.new(1, 0, 0.3).Unit },
		{ name = "landmark", from = landmarks[1] + Vector3.new(-150, 0, 0), heading = Vector3.new(1, 0, 0) },
		{ name = "open sea", from = Vector3.new(2900, -60, -2900), heading = Vector3.new(-1, 0, 0) },
	}
end

local function frameAt(leg, k, length, class)
	local step = math.abs(k)
	local eye = leg.from + leg.heading * (step / 60 * 30)
	local shark = eye + leg.heading * (3 * length + 10)
	return {
		eye = eye,
		mouth = shark + leg.heading * (0.5 * length),
		forward = leg.heading,
		length = length,
		class = class,
		t = 1000 + step / 60,
		look = step % 8 == 0,
	}
end

function Experiments.client()
	local schools, landmarks = Layout.build()
	local rng = Random.new(4)
	for _, school in schools do
		local mask = school.record.alive
		for i = 1, school.count do
			if rng:NextNumber() < 0.1 then
				mask = bit32.replace(mask, 0, i - 1)
			end
		end
		school.record.alive = mask
	end
	local folder = Instance.new("Folder")
	folder.Parent = workspace
	local pool = table.create(450)
	for i = 1, 450 do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Parent = folder
		pool[i] = p
	end
	local moveParts = {}
	local function move(cf)
		table.clear(moveParts)
		table.move(pool, 1, math.min(#cf, 450), 1, moveParts)
		if #cf > 0 then
			workspace:BulkMoveTo(moveParts, cf, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	local variants = {
		{ name = "before the pass (four scans, no cache)" },
		{ name = "shipped (grid, cache, distance updates, frustum)", lod = true, frustum = true },
		{ name = "shipped, distance updates off", lod = false, frustum = true },
		{ name = "shipped, frustum skipping off", lod = true, frustum = false },
		{ name = "shipped, both off", lod = false, frustum = false },
	}
	for _, leg in legs(landmarks) do
		for _, variant in variants do
			local state = { moveCFrames = table.create(450), drawn = {}, drawnNow = {} }
			local scan = if variant.lod == nil then ClientScan.new(schools) else nil
			if not scan then
				SchoolView.reset(schools)
			end
			local moved = 0
			local summary = Util.frames(600, 30, function(k)
				local f = frameAt(leg, k, 6, 3)
				if scan then
					ClientScan.current(scan, f, pool)
					move(scan.moveCFrames)
					if k > 0 then
						moved += #scan.moveCFrames
					end
				else
					shippedFrame(state, f, variant.lod, variant.frustum)
					move(state.moveCFrames)
					if k > 0 then
						moved += #state.moveCFrames
					end
				end
			end)
			summary.leg = leg.name
			summary.variant = variant.name
			summary.fishMovedPerFrame = moved / 600
			Util.emit("experiments", "client frame", summary)
		end
	end

	-- Update schedules: their cost and the on-screen error they leave on the fish they keep.
	local schedules = {
		{ name = "every frame", near = 1e9, far = 1e9, every = { 1, 1 } },
		{ name = "first tried: 2nd past 120, 4th past 200", near = 120, far = 200, every = { 2, 4 } },
		{ name = "2nd past 80, 4th past 160", near = 80, far = 160, every = { 2, 4 } },
		{ name = "3rd past 120, 6th past 200", near = 120, far = 200, every = { 3, 6 } },
		{ name = "shipped: 2nd past 60, 3rd past 120", near = 60, far = 120, every = { 2, 3 } },
		{ name = "4th past 120, 8th past 200", near = 120, far = 200, every = { 4, 8 } },
	}
	local saved = { C.LOD_NEAR, C.LOD_FAR, C.LOD_EVERY }
	for _, schedule in schedules do
		C.LOD_NEAR, C.LOD_FAR, C.LOD_EVERY = schedule.near, schedule.far, schedule.every
		local total, moved = {}, 0
		local errors = {}
		for _, leg in legs(landmarks) do
			local state = { moveCFrames = table.create(450), drawn = {}, drawnNow = {} }
			SchoolView.reset(schools)
			local summary = Util.frames(600, 30, function(k)
				local f = frameAt(leg, k, 6, 3)
				shippedFrame(state, f, true, false)
				move(state.moveCFrames)
				if k > 0 then
					moved += #state.moveCFrames
				end
			end)
			table.insert(total, summary.mean)
			-- The error, measured untimed over another 120 frames.
			for k = 601, 720 do
				local f = frameAt(leg, k, 6, 3)
				shippedFrame(state, f, true, false)
				staleError(state, f, errors)
			end
		end
		table.sort(errors)
		local function pct(p)
			return if #errors > 0 then errors[math.clamp(math.ceil(p * #errors), 1, #errors)] else 0
		end
		Util.emit("experiments", "update schedule", {
			schedule = schedule.name,
			meanUsStart = total[1],
			meanUsLandmark = total[2],
			meanUsOpenSea = total[3],
			fishMovedPerFrame = moved / 1800,
			staleFish = #errors,
			errorPxP50 = pct(0.5),
			errorPxP95 = pct(0.95),
			errorPxMax = pct(1),
		})
	end
	C.LOD_NEAR, C.LOD_FAR, C.LOD_EVERY = saved[1], saved[2], saved[3]

	-- Grid squares: what a gather costs at each size (the query and the distance check, nothing else).
	for _, cell in { 50, 100, 200, 400, 800 } do
		local grid = SchoolGrid.new(cell)
		for k, school in schools do
			SchoolGrid.add(grid, k, school)
		end
		local seen, out = {}, {}
		local mark = 0
		local found = 0
		local row = { cell = cell }
		for _, leg in legs(landmarks) do
			local summary = Util.frames(600, 30, function(k)
				local f = frameAt(leg, k, 6, 3)
				mark += 1
				local n = SchoolGrid.query(grid, f.eye.X, f.eye.Z, C.DRAW_RADIUS + C.DRAW_HYSTERESIS, seen, mark, out, 0)
				n = SchoolGrid.query(grid, f.mouth.X, f.mouth.Z, 63.6, seen, mark, out, n)
				for i = 1, n do
					local school = schools[out[i]]
					local _ = (school.record.center - f.eye).Magnitude
				end
				if k > 0 then
					found += n
				end
			end)
			row[leg.name] = summary.mean
		end
		local listed = 0
		for _, list in grid.cells do
			listed += #list
		end
		row.candidatesPerFrame = found / 1800
		row.entries = listed
		Util.emit("experiments", "grid cell", row)
	end
	folder:Destroy()
	SchoolView.setView(nil)
end

-- ---------------------------------------------------------------------------------------------------------------
-- A fish's CFrame, five ways, and what a CFrame costs the garbage collector.

function Experiments.cframes()
	local n = 4096
	local rng = Random.new(2)
	local pos, dir = table.create(n), table.create(n)
	for i = 1, n do
		pos[i] = Vector3.new(rng:NextNumber(-100, 100), rng:NextNumber(-50, 0), rng:NextNumber(-100, 100))
		local d = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-0.3, 0.3), rng:NextNumber(-1, 1))
		dir[i] = d.Unit
	end
	local swing, beat, tau = math.rad(12), 2 * math.pi * 4, 12.3
	local sink = 0
	local ways = {
		["methods (before the pass)"] = function(i)
			local k = (i - 1) % n + 1
			local forward = dir[k]
			local level = Vector3.yAxis - forward * forward.Y
			local up = if level.Magnitude > 1e-3 then level.Unit else Vector3.zAxis
			local right = forward:Cross(up)
			local a = swing * math.sin(beat * tau + k)
			local ca, sa = math.cos(a), math.sin(a)
			local f = forward * ca + right * sa
			local r = right * ca - forward * sa
			sink += CFrame.fromMatrix(pos[k], f * XF + up * XU + r * XR, f * YF + up * YU + r * YR).X
		end,
		["vector library (shipped)"] = function(i)
			local k = (i - 1) % n + 1
			local forward = dir[k]
			local level = Vector3.yAxis - forward * forward.Y
			local lm = magnitude(level)
			local up = if lm > 1e-3 then level / lm else Vector3.zAxis
			local right = cross(forward, up)
			local a = swing * math.sin(beat * tau + k)
			local ca, sa = math.cos(a), math.sin(a)
			local f = forward * ca + right * sa
			local r = right * ca - forward * sa
			sink += CFrame.fromMatrix(pos[k], f * XF + up * XU + r * XR, f * YF + up * YU + r * YR).X
		end,
		["numbers, 12-number CFrame.new"] = function(i)
			local k = (i - 1) % n + 1
			local d, p = dir[k], pos[k]
			local fx, fy, fz = d.X, d.Y, d.Z
			-- up: world up less its share along forward, normalised; right = forward × up.
			local ux, uy, uz = -fx * fy, 1 - fy * fy, -fz * fy
			local lm = math.sqrt(ux * ux + uy * uy + uz * uz)
			ux, uy, uz = ux / lm, uy / lm, uz / lm
			local rx, ry, rz = fy * uz - fz * uy, fz * ux - fx * uz, fx * uy - fy * ux
			local a = swing * math.sin(beat * tau + k)
			local ca, sa = math.cos(a), math.sin(a)
			local gx, gy, gz = fx * ca + rx * sa, fy * ca + ry * sa, fz * ca + rz * sa
			local hx, hy, hz = rx * ca - fx * sa, ry * ca - fy * sa, rz * ca - fz * sa
			-- columns: X = right (h), Y = up, Z = back (-forward)
			sink += CFrame.new(p.X, p.Y, p.Z, hx, ux, -gx, hy, uy, -gy, hz, uz, -gz).X
		end,
		["CFrame.lookAlong, then a yaw"] = function(i)
			local k = (i - 1) % n + 1
			local a = swing * math.sin(beat * tau + k)
			sink += (CFrame.lookAlong(pos[k], dir[k]) * CFrame.fromAxisAngle(Vector3.yAxis, a)).X
		end,
		["no tail beat (far fish)"] = function(i)
			local k = (i - 1) % n + 1
			local forward = dir[k]
			local level = Vector3.yAxis - forward * forward.Y
			local lm = magnitude(level)
			local up = if lm > 1e-3 then level / lm else Vector3.zAxis
			sink += CFrame.fromMatrix(pos[k], cross(forward, up), up).X
		end,
	}
	local order = {}
	for name in ways do
		table.insert(order, name)
	end
	table.sort(order)
	for _, name in order do
		Util.emit("experiments", "fish CFrame", { way = name, nsPerFish = Util.perCall(100000, 5, ways[name]) })
	end
	-- What a CFrame takes on the heap: 100,000 kept alive, against the heap before.
	local keep = table.create(100000)
	Util.breathe()
	local before = gcinfo()
	for i = 1, 100000 do
		keep[i] = CFrame.new(i, 0, 0)
	end
	local after = gcinfo()
	Util.emit("experiments", "CFrame on the heap", { bytesEach = (after - before) * 1024 / 100000 - 8 })
	local vectors = table.create(100000)
	before = gcinfo()
	for i = 1, 100000 do
		vectors[i] = Vector3.new(i, 0, 0)
	end
	after = gcinfo()
	Util.emit("experiments", "Vector3 on the heap", { bytesEach = (after - before) * 1024 / 100000 })
	return sink + #keep + #vectors
end

-- ---------------------------------------------------------------------------------------------------------------
-- Moving and hiding parts: BulkMoveTo batching, hidden parts, hiding ways, and bones instead of parts.

function Experiments.parts()
	local folder = Instance.new("Folder")
	folder.Parent = workspace
	local function make(n, transparency)
		local list = table.create(n)
		for i = 1, n do
			local p = Instance.new("Part")
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Size = Vector3.new(0.4, 0.6, 2)
			p.Transparency = transparency
			p.CFrame = CFrame.new(i % 100 * 4, -50, i // 100 * 4)
			p.Parent = folder
			list[i] = p
		end
		return list
	end
	local function frames(n, f)
		local list = table.create(n)
		for i = 1, n do
			local a = f * 0.05 + i
			list[i] = CFrame.new(i % 100 * 4 + math.sin(a), -50 + math.cos(a), i // 100 * 4)
		end
		return list
	end
	for _, n in { 450, 2000 } do
		local parts = make(n, 0)
		local lists = { frames(n, 1), frames(n, 2), frames(n, 3), frames(n, 4) }
		local function batched(size)
			return function(k)
				local list = lists[math.abs(k) % 4 + 1]
				for from = 1, n, size do
					local to = math.min(from + size - 1, n)
					workspace:BulkMoveTo(
						table.move(parts, from, to, 1, {}),
						table.move(list, from, to, 1, {}),
						Enum.BulkMoveMode.FireCFrameChanged
					)
				end
			end
		end
		local ways = {
			{ "one call (shipped)", batched(n) },
			{ "a call per 32 (a school)", batched(32) },
			{ "a call per 128", batched(128) },
		}
		for _, way in ways do
			local summary = Util.frames(120, 5, way[2])
			Util.emit("experiments", "BulkMoveTo batching", { parts = n, way = way[1], nsPerPart = summary.p50 * 1000 / n })
		end
		folder:ClearAllChildren()
		-- Hidden parts cost the same to move?
		local hiddenParts = make(n, 1)
		local summary = Util.frames(120, 5, function(k)
			workspace:BulkMoveTo(hiddenParts, lists[math.abs(k) % 4 + 1], Enum.BulkMoveMode.FireCFrameChanged)
		end)
		Util.emit("experiments", "BulkMoveTo batching", { parts = n, way = "one call, all hidden (Transparency 1)", nsPerPart = summary.p50 * 1000 / n })
		folder:ClearAllChildren()
	end

	-- Hiding and showing a pooled part.
	local n = 1000
	local parts = make(n, 0)
	local far = CFrame.new(0, -4000, 0)
	local farList = table.create(n, far)
	local homeList = table.create(n)
	for i = 1, n do
		homeList[i] = parts[i].CFrame
	end
	local hides = {
		{ "Transparency 1, then 0 (shipped)", function()
			for i = 1, n do
				parts[i].Transparency = 1
			end
			for i = 1, n do
				parts[i].Transparency = 0
			end
		end },
		{ "LocalTransparencyModifier 1, then 0", function()
			for i = 1, n do
				parts[i].LocalTransparencyModifier = 1
			end
			for i = 1, n do
				parts[i].LocalTransparencyModifier = 0
			end
		end },
		{ "parked far away and back, in BulkMoveTo", function()
			workspace:BulkMoveTo(parts, farList, Enum.BulkMoveMode.FireCFrameChanged)
			workspace:BulkMoveTo(parts, homeList, Enum.BulkMoveMode.FireCFrameChanged)
		end },
		{ "Parent nil, then back (before the pass)", function()
			for i = 1, n do
				parts[i].Parent = nil
			end
			for i = 1, n do
				parts[i].Parent = folder
			end
		end },
	}
	for _, hide in hides do
		local summary = Util.frames(40, 3, hide[2])
		Util.emit("experiments", "hide a pooled part", { way = hide[1], nsPerHideAndShow = summary.p50 * 1000 / n })
	end
	folder:ClearAllChildren()

	-- Bones: one anchored part per school of 30, a bone per fish, posed by Transform or CFrame, against parts.
	local schoolsN, perSchool = 15, 30
	local bones = {}
	for s = 1, schoolsN do
		local holder = Instance.new("Part")
		holder.Anchored = true
		holder.Transparency = 1
		holder.CFrame = CFrame.new(s * 20, -50, 0)
		holder.Parent = folder
		for i = 1, perSchool do
			local b = Instance.new("Bone")
			b.CFrame = CFrame.new(i, 0, 0)
			b.Parent = holder
			table.insert(bones, b)
		end
	end
	local count = #bones
	local local1 = frames(count, 1)
	local local2 = frames(count, 2)
	for _, way in { "Transform", "CFrame" } do
		local summary = Util.frames(120, 5, function(k)
			local list = if k % 2 == 0 then local1 else local2
			for i = 1, count do
				bones[i][way] = list[i]
			end
		end)
		Util.emit("experiments", "bones instead of parts", { way = "Bone." .. way .. " each", fish = count, nsPerFish = summary.p50 * 1000 / count })
	end
	local fishParts = make(count, 0)
	local summary = Util.frames(120, 5, function(k)
		workspace:BulkMoveTo(fishParts, if k % 2 == 0 then local1 else local2, Enum.BulkMoveMode.FireCFrameChanged)
	end)
	Util.emit("experiments", "bones instead of parts", { way = "parts, one BulkMoveTo (shipped)", fish = count, nsPerFish = summary.p50 * 1000 / count })
	folder:Destroy()
end

-- ---------------------------------------------------------------------------------------------------------------
-- Tier B: the planned step (TierB.stepSoa: 8-stud cells, 27 of them, at most 7 neighbours, a hash table of linked
-- lists) against other caps, cell sizes, 2D columns, and a dense counting-sort grid in arrays.

local function tierBVariant(w, opts)
	local n = w.n
	local px, py, pz = table.create(n, 0), table.create(n, 0), table.create(n, 0)
	local vx, vy, vz = table.create(n, 0), table.create(n, 0), table.create(n, 0)
	for i = 1, n do
		px[i], py[i], pz[i] = w.p[i].X, w.p[i].Y, w.p[i].Z
		vx[i], vy[i], vz[i] = w.v[i].X, w.v[i].Y, w.v[i].Z
	end
	local cap, cell, columns, dense = opts.cap, opts.cell, opts.columns, opts.dense
	local R2 = 64
	local reach = math.ceil(8 / cell)
	local offsets = {}
	for dx = -reach, reach do
		for dz = -reach, reach do
			if columns then
				table.insert(offsets, { dx, 0, dz })
			else
				for dy = -reach, reach do
					table.insert(offsets, { dx, dy, dz })
				end
			end
		end
	end
	local function key(cx, cy, cz)
		return ((cx + 2048) * 4096 + (if columns then 0 else cy + 2048)) * 4096 + (cz + 2048)
	end
	local head, nextOf = {}, table.create(n, 0)
	-- Dense: hash each cell into one of 2n buckets, counting sort fish into an array by bucket.
	local buckets = 2 * n
	local start, sorted, bucketOf = table.create(buckets + 1, 0), table.create(n, 0), table.create(n, 0)
	local function bucket(cx, cy, cz)
		local h = bit32.bxor(cx * 92837111, (if columns then 0 else cy) * 689287499, cz * 283923481)
		return h % buckets + 1
	end
	return function()
		if dense then
			table.clear(start)
			for b = 1, buckets + 1 do
				start[b] = 0
			end
			for i = 1, n do
				local b = bucket(px[i] // cell, py[i] // cell, pz[i] // cell)
				bucketOf[i] = b
				start[b] += 1
			end
			local sum = 0
			for b = 1, buckets do
				local c = start[b]
				start[b] = sum
				sum += c
			end
			start[buckets + 1] = sum
			for i = 1, n do
				local b = bucketOf[i]
				start[b] += 1
				sorted[start[b]] = i
			end
			-- start[b] now ends bucket b; bucket b runs from start[b - 1] + 1 to start[b].
		else
			table.clear(head)
			for i = 1, n do
				local k = key(px[i] // cell, py[i] // cell, pz[i] // cell)
				nextOf[i] = head[k] or 0
				head[k] = i
			end
		end
		for i = 1, n do
			local x, y, z = px[i], py[i], pz[i]
			local cx, cy, cz = x // cell, y // cell, z // cell
			local sx, sy, sz, ax, ay, az, hx, hy, hz = 0, 0, 0, 0, 0, 0, 0, 0, 0
			local count = 0
			for _, o in offsets do
				if dense then
					local b = bucket(cx + o[1], cy + o[2], cz + o[3])
					for q = (if b > 1 then start[b - 1] else 0) + 1, start[b] do
						local j = sorted[q]
						if j ~= i then
							local dx, dy, dz = x - px[j], y - py[j], z - pz[j]
							local d2 = dx * dx + dy * dy + dz * dz
							if d2 < R2 and d2 > 1e-6 then
								sx += dx / d2
								sy += dy / d2
								sz += dz / d2
								ax += vx[j]
								ay += vy[j]
								az += vz[j]
								hx += px[j]
								hy += py[j]
								hz += pz[j]
								count += 1
								if count >= cap then
									break
								end
							end
						end
					end
				else
					local j = head[key(cx + o[1], cy + o[2], cz + o[3])]
					while j and j ~= 0 do
						if j ~= i then
							local dx, dy, dz = x - px[j], y - py[j], z - pz[j]
							local d2 = dx * dx + dy * dy + dz * dz
							if d2 < R2 and d2 > 1e-6 then
								sx += dx / d2
								sy += dy / d2
								sz += dz / d2
								ax += vx[j]
								ay += vy[j]
								az += vz[j]
								hx += px[j]
								hy += py[j]
								hz += pz[j]
								count += 1
								if count >= cap then
									break
								end
							end
						end
						j = nextOf[j]
					end
				end
				if count >= cap then
					break
				end
			end
			if count > 0 then
				local inv = 1 / count
				vx[i] += (sx * 6 + (ax * inv - vx[i]) * 0.8 + (hx * inv - x) * 0.4) * 0
				vy[i] += (sy * 6 + (ay * inv - vy[i]) * 0.8 + (hy * inv - y) * 0.4) * 0
				vz[i] += (sz * 6 + (az * inv - vz[i]) * 0.8 + (hz * inv - z) * 0.4) * 0
			end
		end
	end
end

function Experiments.tierB()
	local TierB = require(Bench.TierB)
	-- Tight schools held still (dt 0 in the step's terms): every fish has its full neighbours, the costliest case.
	for _, n in { 1000, 4000 } do
		local w = TierB.world(n, nil, true)
		local variants = {
			{ "planned: 3D 8-stud cells, cap 7", { cap = 7, cell = 8 } },
			{ "cap 4", { cap = 4, cell = 8 } },
			{ "cap 12", { cap = 12, cell = 8 } },
			{ "16-stud cells (8 of them round)", { cap = 7, cell = 16 } },
			{ "2D columns, 8 studs", { cap = 7, cell = 8, columns = true } },
			{ "dense counting-sort grid", { cap = 7, cell = 8, dense = true } },
		}
		for _, variant in variants do
			local step = tierBVariant(w, variant[2])
			local summary = Util.frames(if n >= 4000 then 20 else 40, 3, step)
			Util.emit("experiments", "tier-B variant", { fish = n, variant = variant[1], p50 = summary.p50, usPerFish = summary.p50 / n })
		end
	end
end

-- ---------------------------------------------------------------------------------------------------------------
-- Packets: building 20 players' packets from streamed entities, five ways.

function Experiments.interest()
	local Interest = require(Bench.Interest)
	local RECORD, CAP, MAP_MIN, RADIUS = 10, 95, -4096, 200
	for _, m in { 500, 2000, 5000 } do
		local w = Interest.world(m)
		local s = Interest.state(w)
		local x, y, z, yaw = w.x, w.y, w.z, w.yaw
		local shared = buffer.create(m * RECORD)
		local packets = s.packets
		local cellOf = table.create(m, 0)
		local function encode(b, o, i)
			buffer.writeu16(b, o, i)
			buffer.writeu16(b, o + 2, math.clamp((x[i] - MAP_MIN) * 8 // 1, 0, 65535))
			buffer.writeu16(b, o + 4, math.clamp((y[i] - MAP_MIN) * 8 // 1, 0, 65535))
			buffer.writeu16(b, o + 6, math.clamp((z[i] - MAP_MIN) * 8 // 1, 0, 65535))
			buffer.writeu8(b, o + 8, (yaw[i] / (2 * math.pi) * 256) // 1 % 256)
			buffer.writeu8(b, o + 9, 128)
		end
		-- A grid of 128-stud columns, rebuilt each tick, as lists in a table.
		local function columns(cell)
			local width = 8192 // cell
			local lists = {}
			for i = 1, m do
				local c = ((x[i] - MAP_MIN) // cell) * width + ((z[i] - MAP_MIN) // cell)
				cellOf[i] = c
				local list = lists[c]
				if list then
					table.insert(list, i)
				else
					lists[c] = { i }
				end
			end
			return lists, width
		end
		local ways = {
			["per player, exact (built: naive)"] = function()
				return Interest.naive(w, s)
			end,
			["shared 128-stud columns copied whole (wiki)"] = function()
				return Interest.cells(w, s)
			end,
			["shared records, exact per player (report's design 2)"] = function()
				for i = 1, m do
					encode(shared, (i - 1) * RECORD, i)
				end
				local lists, width = columns(128)
				local sent = 0
				for p = 1, 20 do
					local pp = w.players[p]
					local ci, cj = (pp.X - MAP_MIN) // 128, (pp.Z - MAP_MIN) // 128
					local b = packets[p]
					local k = 0
					for di = -2, 2 do
						for dj = -2, 2 do
							local list = lists[(ci + di) * width + (cj + dj)]
							if list then
								for _, i in list do
									local dx, dy, dz = x[i] - pp.X, y[i] - pp.Y, z[i] - pp.Z
									if k < CAP and dx * dx + dy * dy + dz * dz < RADIUS * RADIUS then
										buffer.copy(b, k * RECORD, shared, (i - 1) * RECORD, RECORD)
										k += 1
									end
								end
							end
						end
					end
					sent += k
				end
				return sent, 0
			end,
			["per player, grid then exact, encoded per player"] = function()
				local lists, width = columns(128)
				local sent = 0
				for p = 1, 20 do
					local pp = w.players[p]
					local ci, cj = (pp.X - MAP_MIN) // 128, (pp.Z - MAP_MIN) // 128
					local b = packets[p]
					local k = 0
					for di = -2, 2 do
						for dj = -2, 2 do
							local list = lists[(ci + di) * width + (cj + dj)]
							if list then
								for _, i in list do
									local dx, dy, dz = x[i] - pp.X, y[i] - pp.Y, z[i] - pp.Z
									if k < CAP and dx * dx + dy * dy + dz * dz < RADIUS * RADIUS then
										encode(b, k * RECORD, i)
										k += 1
									end
								end
							end
						end
					end
					sent += k
				end
				return sent, 0
			end,
			["shared 64-stud columns copied whole"] = function()
				for i = 1, m do
					encode(shared, (i - 1) * RECORD, i)
				end
				local lists, width = columns(64)
				local sent = 0
				for p = 1, 20 do
					local pp = w.players[p]
					local ci, cj = (pp.X - MAP_MIN) // 64, (pp.Z - MAP_MIN) // 64
					local b = packets[p]
					local k = 0
					for di = -4, 4 do
						for dj = -4, 4 do
							local nx = math.clamp(pp.X, (ci + di) * 64 + MAP_MIN, (ci + di + 1) * 64 + MAP_MIN)
							local nz = math.clamp(pp.Z, (cj + dj) * 64 + MAP_MIN, (cj + dj + 1) * 64 + MAP_MIN)
							if (nx - pp.X) ^ 2 + (nz - pp.Z) ^ 2 > RADIUS * RADIUS then
								continue
							end
							local list = lists[(ci + di) * width + (cj + dj)]
							if list then
								for _, i in list do
									if k < CAP then
										buffer.copy(b, k * RECORD, shared, (i - 1) * RECORD, RECORD)
										k += 1
									end
								end
							end
						end
					end
					sent += k
				end
				return sent, 0
			end,
		}
		local order = {}
		for name in ways do
			table.insert(order, name)
		end
		table.sort(order)
		for _, name in order do
			local sent = 0
			local tick = 0
			local summary = Util.frames(60, 5, function(k)
				tick += 1
				Interest.move(w, tick)
				local a = ways[name]()
				if k > 0 then
					sent += a
				end
			end)
			Util.emit("experiments", "packets", { entities = m, way = name, p50 = summary.p50, p95 = summary.p95, recordsPerPlayer = sent / 60 / 20 })
		end
	end
end

-- ---------------------------------------------------------------------------------------------------------------
-- A predator's turn toward its goal, three ways; and sorting near schools.

function Experiments.small()
	local n = 4096
	local rng = Random.new(8)
	local from, to = table.create(n), table.create(n)
	for i = 1, n do
		from[i] = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)).Unit
		to[i] = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)).Unit
	end
	local angle = 0.1
	local function built(a, b)
		local axis = a:Cross(b)
		local sine = axis.Magnitude
		local between = math.atan2(sine, a:Dot(b))
		if between <= angle then
			return b
		end
		return CFrame.fromAxisAngle(axis.Unit, angle):VectorToWorldSpace(a).Unit
	end
	local function rodrigues(a, b)
		local axis = cross(a, b)
		local sine = magnitude(axis)
		local cosine = vector.dot(a, b)
		if math.atan2(sine, cosine) <= angle then
			return b
		end
		-- Rotate a toward b by `angle` in their plane: a·cos + (b ⟂ a)·sin.
		local perp = b - a * cosine
		local pm = magnitude(perp)
		if pm < 1e-9 then
			return a
		end
		return a * math.cos(angle) + perp * (math.sin(angle) / pm)
	end
	local function nlerp(a, b)
		local between = math.acos(math.clamp(vector.dot(a, b), -1, 1))
		if between <= angle then
			return b
		end
		local v = a + (b - a) * (angle / between)
		return v / magnitude(v)
	end
	local sink = 0
	for _, way in { { "CFrame.fromAxisAngle (built)", built }, { "in the plane, vector library", rodrigues }, { "normalised lerp (approximate)", nlerp } } do
		local fn = way[2]
		local worst = 0
		for i = 1, 500 do
			local exact = built(from[i], to[i])
			local got = fn(from[i], to[i])
			worst = math.max(worst, math.deg(math.acos(math.clamp(exact:Dot(got), -1, 1))))
		end
		Util.emit("experiments", "predator turn", {
			way = way[1],
			nsPerTurn = Util.perCall(100000, 5, function(i)
				local k = (i - 1) % n + 1
				sink += fn(from[k], to[k]).X
			end),
			worstDegreesOff = worst,
		})
	end
	-- Sorting near schools by gap: insertion sort (shipped) against table.sort.
	for _, count in { 20, 60, 150 } do
		local gaps = table.create(count)
		for i = 1, count do
			gaps[i] = rng:NextNumber(0, 260)
		end
		local list = table.create(count, 0)
		local insertion = Util.perCall(20000, 5, function()
			for i = 1, count do
				local g = gaps[i]
				local j = i
				while j > 1 and list[j - 1] > g do
					list[j] = list[j - 1]
					j -= 1
				end
				list[j] = g
			end
		end)
		local sorted = Util.perCall(20000, 5, function()
			table.move(gaps, 1, count, 1, list)
			table.sort(list)
		end)
		Util.emit("experiments", "sorting near schools", { schools = count, insertionNs = insertion, tableSortNs = sorted })
	end
	return sink
end

return Experiments
