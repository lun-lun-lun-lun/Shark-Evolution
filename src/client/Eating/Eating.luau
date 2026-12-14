--!strict
-- Spec: wiki/systems/eating-and-bites.md
-- Your shark's eating, on your client, all on its own: there's no Bite button. How prey is eaten goes by its size
-- category next to you (Growth.eatMode). Below yours it's devoured whole: sucked in from the suction cone if it's small
-- next to you, bitten and swallowed if not, and every eat plays the bite move. Your own or above it's a fight, one bite at
-- a time: you reach it and thrash, the two of you dragging each other (Tug), until the server says a chunk's come off; then
-- it's thrown out of your mouth, you're yanked away, and you go back for the next until it's dead. Too big to hold, you take
-- a nick and bounce off. A vehicle is never bitten, by any shark: it's rammed (Breaking). Each eat is shown at once
-- and claimed from the server, which decides; a rejected claim puts the fish
-- back. Results from the server drive the blood, the yank, the camera's shake, popups, toasts and the hurt flash.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local EatProtocol = require(Shared:WaitForChild("Eating"):WaitForChild("EatProtocol"))
local Growth = require(Shared:WaitForChild("Eating"):WaitForChild("Growth"))
local Sections = require(Shared:WaitForChild("Eating"):WaitForChild("Sections"))
local Tug = require(Shared:WaitForChild("Eating"):WaitForChild("Tug"))
local HunterConfig = require(Shared:WaitForChild("Hunters"):WaitForChild("HunterConfig"))
local Client = script.Parent.Parent
local SharkCamera = require(Client:WaitForChild("Movement"):WaitForChild("SharkCamera"))
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local FishLooks = require(Client:WaitForChild("Fish"):WaitForChild("FishLooks"))
local SchoolView = require(Client:WaitForChild("Fish"):WaitForChild("SchoolView"))
local HunterLooks = require(Client:WaitForChild("Hunters"):WaitForChild("HunterLooks"))
local SharkLooks = require(Client:WaitForChild("Look"):WaitForChild("SharkLooks"))
local EatEffects = require(script.Parent:WaitForChild("EatEffects"))
local CarcassLooks = require(script.Parent:WaitForChild("CarcassLooks"))
local EatSounds = require(Client:WaitForChild("Sfx"):WaitForChild("EatSounds"))
local Music = require(Client:WaitForChild("Music"):WaitForChild("Music"))
local Net = require(Client:WaitForChild("Net"):WaitForChild("Blink"))

local C = EatConfig
local P = EatProtocol

local Eating = {}

-- Told the species (a FishConfig key, if a school) each time your shark eats something: the HUD's quests and
-- Field Guide listen (init.client.luau sets it).
Eating.onEaten = nil :: ((string?) -> ())?
-- Asked of a species each frame; true if your shark, as it's moving now, would break one of those apart by swimming
-- into it, so its jaws leave it to the crash (Breaking sets it: destruction, Vehicles). Slower, it's eaten as ever.
Eating.leaves = nil :: ((species: string) -> boolean)?

type Flying = {
	species: string,
	part: BasePart,
	size: Vector3,
	from: Vector3,
	born: number,
	time: number,
	preyLength: number, -- its real length, for the gulp it goes down with
	sucked: boolean,
}

-- What you have in your jaws: this bite, on, or just claimed.
type Latch = {
	entry: CarcassLooks.Entry?, -- what's drawing it
	id: number, -- the server's id for it, 0 until it answers
	school: CalmSchool.School?, -- where it came from, if a school: put back if the claim's refused
	index: number,
	species: string,
	prey: EatConfig.Prey,
	length: number,
	gap: number,
	bornAt: number,
	waiting: boolean, -- the server hasn't answered this claim yet
	claimA: number, -- what the claim named, as a refusal will
	claimB: number,
}

local player = Players.LocalPlayer
local studio = RunService:IsStudio()
local flying: { Flying } = {}
local latch: Latch? = nil
local shakeNow = 0.7 -- how hard this bite shakes the view, by the piece it'll take (Growth.biteShake)
local rng = Random.new()
local lastBiteMove = -math.huge
local nextBite = -math.huge
local nextNeeds = -math.huge
local rebiteAt: { [number]: number } = {} -- bitten creature's id to os.clock(): not again before then
-- Bitten creature's id to how long you were when your fight with it began, and the gap: as the server keeps it.
local fights: { [number]: { length: number, gap: number, at: number } } = {}
local otherBiteAt: { [number]: number } = {} -- another shark's owner to os.clock() of its last bite move
local tokens = C.EAT_BURST
local tokensAt = -math.huge
-- How each species is eaten at your present size, worked out once for each size.
local modeOf: { [string]: string } = {}
local gapOf: { [string]: number } = {}
local modeLength, modeVolume, modeClass = -1, -1, -1
-- Counts the times your size has changed: what's kept for a size (`wayOf`) is stale once it has.
local sizes = 0

-- What a species' mode fixes for every school of it while your size holds. The frame's one pass over the schools
-- (`feed`) reads this where it used to work it all out again for each school, twice a frame: once for suction and once
-- for the bite. A record a species, filled again in place when your size changes, so growing makes nothing.
type Way = {
	sizes: number, -- which size it was worked out for (`sizes` then)
	act: number, -- what the jaws do with it: LEAVE, SUCK or BITE
	mode: string,
	gap: number,
	prey: EatConfig.Prey?,
	fishLength: number,
	within: number, -- studs: a school whose path's bounds are this far from the mouth, or further, has no fish in reach
	body: Sections.Data,
	full: number, -- every chunk of that body, as a mask
}
-- LEAVE: too small to notice, or a vehicle (crashed into, never bitten: Breaking). SUCK: small enough to suck in.
-- BITE: everything else, bitten, fought, nicked or too big ("needs").
local LEAVE, SUCK, BITE = 0, 1, 2
local wayOf: { [string]: Way } = {}

local function number(model: Instance, name: string, default: number): number
	local value = model:GetAttribute(name)
	return if type(value) == "number" then value else default
end

local function count(name: string)
	if studio then
		player:SetAttribute(name, number(player, name, 0) + 1)
	end
end

-- Our own copy of the server's eats-per-second bucket, so we don't claim what it would refuse. Like the server's, it goes
-- by the claims' own times.
local function take(t: number): boolean
	tokens = math.min(C.EAT_BURST, tokens + math.max(t - tokensAt, 0) * C.EATS_PER_SECOND)
	tokensAt = math.max(tokensAt, t)
	if tokens < 1 then
		return false
	end
	tokens -= 1
	return true
end

local function myShark(): (BasePart?, Model?, number, number, number)
	local root = SharkController.root
	local model = root and root.Parent
	if not root or not model or not model:IsA("Model") then
		return nil, nil, 0, 0, 0
	end
	return root, model, number(model, "Length", 7.9), number(model, "EatClass", 1), number(model, "Volume", 11.5)
end

-- Forgets what was worked out for another size.
local function resized(length: number, volume: number, class: number)
	if length ~= modeLength or volume ~= modeVolume or class ~= modeClass then
		modeLength, modeVolume, modeClass = length, volume, class
		table.clear(modeOf)
		table.clear(gapOf)
		sizes += 1
	end
end

-- How a species is eaten at your size, cached.
local function modeFor(
	species: string,
	preyLength: number,
	length: number,
	volume: number,
	class: number
): (string, number)
	resized(length, volume, class)
	local mode = modeOf[species]
	if mode then
		return mode, gapOf[species]
	end
	local prey = C.PREY[species]
	if not prey then
		modeOf[species], gapOf[species] = "ignore", 0
		return "ignore", 0
	end
	local m, gap = Growth.eatMode(length, volume, class, preyLength, prey)
	modeOf[species], gapOf[species] = m, gap
	return m, gap
end

-- Claims prey seen at server time t, saying where your shark is and which way it's facing: the server judges reach from
-- here, however late this reaches it, since by then it has your shark where it's swum to since.
local function claim(kind: number, a: number, b: number, t: number, frame: CFrame)
	local position, look = frame.Position, frame.LookVector * P.LOOK_STEPS
	Net.EatClaim.Fire(
		kind,
		a,
		b,
		t,
		position.X,
		position.Y,
		position.Z,
		math.round(look.X),
		math.round(look.Y),
		math.round(look.Z)
	)
end

-- The hit sphere's radius round fish i of a school, devoured whole: it covers that fish's whole drawn body and then some.
local function sphereOf(school: CalmSchool.School, i: number): number
	return Growth.devourRadius(school.bodyRadius * school.scale[i])
end

-- A species' way at your present size, worked out from one of its schools (a school's body radius is its species'
-- alone: CalmSchool.new, and tests/Bites.spec.luau holds it there). Its `within` is the reach a school's bounds are
-- tried against: the suction's, or the bite's, with the widest a fish's hit sphere can be in a school of it.
local function learn(school: CalmSchool.School, species: string, length: number, volume: number, class: number): Way
	local fishLength = school.species.length
	local mode, gap = modeFor(species, fishLength, length, volume, class)
	local widest = Growth.devourRadius(school.bodyRadius * (1 + FishConfig.SIZE_JITTER))
	local act, within = BITE, 0
	if mode == "snap" then
		act, within = SUCK, C.SUCK_REACH * length + widest
	elseif mode == "ignore" or mode == "ram" then
		act = LEAVE
	else
		within = C.BITE_REACH * length + math.max(fishLength, widest)
	end
	local body = Sections.of(species)
	local prey: EatConfig.Prey? = C.PREY[species]
	local way = wayOf[species]
	if way then
		way.sizes, way.act, way.mode, way.gap = sizes, act, mode, gap
		way.prey, way.fishLength, way.within = prey, fishLength, within
		way.body, way.full = body, Sections.full(body)
		return way
	end
	local made: Way = {
		sizes = sizes,
		act = act,
		mode = mode,
		gap = gap,
		prey = prey,
		fishLength = fishLength,
		within = within,
		body = body,
		full = Sections.full(body),
	}
	wayOf[species] = made
	return made
end

-- Plays the bite move on your shark: on every eat, at most once every BITE_MOVE_COOLDOWN seconds.
local function biteMove(model: Model)
	local clock = os.clock()
	if clock - lastBiteMove >= C.BITE_MOVE_COOLDOWN then
		lastBiteMove = clock
		SharkLooks.play(model, "bite")
		local look = SharkLooks.lookOf(model)
		EatSounds.snap(number(model, "Length", 7.9), if look and look.body then look.body.moveScale else 1)
	end
end

local function endLatch()
	latch = nil
	SharkController.pull = nil
	SharkController.pullShare = 0
end

-- The chunk's come off and it yanks you away: to the side it wasn't thrown, and back. `strength` is how hard, 0 to 1.
local function recoil(root: BasePart, model: Model, entry: CarcassLooks.Entry?, strength: number)
	local stats = SharkController.stats
	if not stats then
		return
	end
	local frame = root.CFrame
	local right = frame.RightVector
	local side = if rng:NextNumber() < 0.5 then 1 else -1
	if entry and bit32.band(entry.record.flags, P.FLAG_THROWN) ~= 0 then
		side = if entry.record.dir:Dot(right) > 0 then -1 else 1
	end
	local way = right * side - frame.LookVector * C.RECOIL_BACK + frame.UpVector * rng:NextNumber(-0.15, 0.3)
	SharkController.shove(way.Unit * (C.RECOIL_SPEED * stats.swimSpeed * strength), C.RECOIL_TIME, C.RECOIL_SHARE)
	SharkLooks.play(model, "dodge", side)
end

-- Takes hold of prey: drawn in your jaws at once, while the server decides.
local function startLatch(
	species: string,
	prey: EatConfig.Prey,
	preyLength: number,
	gap: number,
	school: CalmSchool.School?,
	index: number,
	position: Vector3,
	heading: Vector3,
	mouth: Vector3,
	length: number,
	volume: number,
	model: Model
)
	local up = Vector3.yAxis - heading * heading.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	local frame = CFrame.lookAt(position, position + heading, up)
	local data = Sections.of(species, prey.avatar)
	local bite = Sections.onBody(data, Sections.full(data), frame:PointToObjectSpace(mouth))
	local share = Tug.share(volume, Tug.swimSpeed(length), prey.mass, Tug.fleeSpeed(species), 1)
	local entry = CarcassLooks.predict(
		species,
		if school then school.record.id else 0,
		index,
		if school then school.record.seed else 0,
		position,
		heading,
		bite,
		not Tug.towed(share)
	)
	local clock = os.clock()
	latch = {
		entry = entry,
		id = 0,
		school = school,
		index = index,
		species = species,
		prey = prey,
		length = preyLength,
		gap = gap,
		bornAt = clock,
		waiting = true,
		claimA = if school then school.record.id else 0,
		claimB = index,
	}
	biteMove(model)
	EatSounds.hold(length)
end

-- Your jaws, each frame they're free, in one pass over the schools gathered this frame.
-- Suction: small prey whose sphere reaches the cone is pulled in and claimed, as the pass comes to its school.
-- The bite, when one's due (`biting`): the nearest prey in the bite cone that's too big to suck in, a bitten creature
-- or a hunter, bitten once the pass is over; prey it can't bite that touches the mouth says what class it needs.
-- A school is one or the other by its species' way at your size, so the two never meet, and what's claimed, when and
-- from where is as two passes had it (suction's claims school by school, then the bite's): tests/Eating.spec.luau
-- plays this module against those rules written out plainly.
local function feed(
	frame: CFrame,
	mouth: Vector3,
	model: Model,
	length: number,
	volume: number,
	class: number,
	biting: boolean
)
	local forward = frame.LookVector
	local suckReach, suckCone = C.SUCK_REACH, C.SUCK_CONE
	local t = SchoolView.time()
	local bestSchool: CalmSchool.School? = nil
	local bestIndex, bestHunter, bestWound = 0, 0, 0
	local bestDistance = math.huge
	local bestPosition, bestHeading = mouth, forward
	local bestMode, bestGap = "", 0
	local needed = math.huge
	local near, schools = SchoolView.near()
	local leaves = Eating.leaves
	resized(length, volume, class)
	for k = 1, schools do
		local school = near[k]
		local record = school.record
		local species = record.species
		local way = wayOf[species]
		if not way or way.sizes ~= sizes then
			way = learn(school, species, length, volume, class)
		end
		local act = way.act
		-- (with none of its fish alive there's nothing in it to reach)
		if act == LEAVE or (act == BITE and not biting) or record.alive == 0 then
			continue
		end
		-- Whether the school could have a fish in reach, from its path's bounds alone.
		local bound = math.max(record.radiusX, record.radiusZ) + record.rise + school.spread + school.wander
		if not ((record.center - mouth).Magnitude - bound < way.within) then
			continue
		end
		if leaves and leaves(species) then
			continue -- going fast enough to break it apart: it's crashed into, not sucked in or bitten
		end
		local pos, dir = SchoolView.fish(school, true)
		if not pos or not dir then
			continue
		end
		local fishLength = way.fishLength
		if act == SUCK then
			for i = 1, school.count do
				if not CalmSchool.alive(school, i) or FishLooks.isHidden(school, i) then
					continue
				end
				if
					not Growth.reachesSphere(mouth, forward, length, pos[i], sphereOf(school, i), suckReach, suckCone)
					or not take(t)
				then
					continue
				end
				FishLooks.hide(school, i, true)
				if school.species.draw == "avatar" then
					-- People aren't fish-pool parts: they just go, in a burst.
					EatEffects.blood(pos[i], fishLength)
					EatSounds.swallowed(species, fishLength, length, true)
				else
					local part = FishLooks.borrow(species)
					table.insert(flying, {
						species = species,
						part = part,
						size = part.Size * school.scale[i],
						from = pos[i],
						born = os.clock(),
						time = C.SUCK_TIME,
						preyLength = fishLength,
						sucked = true,
					})
					EatSounds.slurp(length)
				end
				claim(P.SUCK, record.id, i, t, frame)
				biteMove(model)
			end
			continue
		end
		local prey = way.prey
		if not prey then
			continue
		end
		local mode, gap = way.mode, way.gap
		-- What goes down whole is a generous sphere; what it has to fight, its real body.
		local whole = mode == "swallow"
		local body, full = way.body, way.full
		for i = 1, school.count do
			if not CalmSchool.alive(school, i) or FishLooks.isHidden(school, i) then
				continue
			end
			local reached = if whole
				then Growth.reachesSphere(
					mouth,
					forward,
					length,
					pos[i],
					sphereOf(school, i),
					C.BITE_REACH,
					C.BITE_CONE
				)
				else Growth.bodyInReach(
					mouth,
					forward,
					length,
					pos[i],
					dir[i],
					fishLength,
					body,
					full,
					C.FIGHT_REACH,
					C.BITE_CONE
				)
			if not reached then
				continue
			end
			if mode == "needs" then
				if Growth.inReachOf(mouth, forward, length, pos[i], dir[i], fishLength, 0, 0) then
					needed = math.min(needed, C.needsClass(prey)) -- touching the mouth
				end
				continue
			end
			if
				gap > 0
				and not Growth.bodyInReach(
					mouth,
					forward,
					length,
					pos[i],
					dir[i],
					fishLength,
					body,
					full,
					C.LATCH_REACH,
					C.BITE_CONE
				)
			then
				continue -- bigger than you: it takes the mouth on it
			end
			local distance = (pos[i] - mouth).Magnitude
			if distance < bestDistance then
				bestSchool, bestIndex, bestHunter, bestWound = school, i, 0, 0
				bestDistance, bestPosition, bestHeading, bestMode, bestGap = distance, pos[i], dir[i], mode, gap
			end
		end
	end
	if not biting then
		return
	end
	for id, hunter in HunterLooks.drawn() do
		local kind = HunterConfig.KINDS[hunter.kind]
		local prey = C.PREY[hunter.kind]
		if not kind or not prey then
			continue
		end
		local mode, gap = modeFor(hunter.kind, kind.length, length, volume, class)
		if mode == "ram" then
			continue -- a sub: rammed (Breaking), never bitten
		end
		local reached = if Growth.isWhole(mode)
			then Growth.reachesSphere(
				mouth,
				forward,
				length,
				hunter.position,
				Growth.devourRadius(HunterConfig.bodyRadius(kind)),
				C.BITE_REACH,
				C.BITE_CONE
			)
			else Growth.bodyInReach(
				mouth,
				forward,
				length,
				hunter.position,
				hunter.forward,
				kind.length,
				Sections.of(hunter.kind),
				Sections.full(Sections.of(hunter.kind)),
				C.FIGHT_REACH,
				C.BITE_CONE
			)
		if not reached then
			continue
		end
		if mode == "needs" or C.needsClass(prey) > class then -- a hunter above you is what hunts you: it can't be bitten
			if Growth.inReachOf(mouth, forward, length, hunter.position, hunter.forward, kind.length, 0, 0) then
				needed = math.min(needed, C.needsClass(prey))
			end
			continue
		end
		local distance = (hunter.position - mouth).Magnitude
		if distance < bestDistance then
			bestSchool, bestIndex, bestHunter, bestWound = nil, 0, id, 0
			bestDistance, bestPosition, bestHeading, bestMode, bestGap =
				distance, hunter.position, hunter.forward, mode, gap
		end
	end
	local clock = os.clock()
	for id, e in CarcassLooks.all() do
		local r = e.record
		if
			r.holder == player.UserId
			or clock < (rebiteAt[id] or 0)
			or r.mask == 0
			or e.bones_until
			or (e.prey and e.prey.vehicle)
		then
			continue
		end
		local pos, dir = e.frame.Position, e.frame.LookVector
		-- What's left of it goes down whole if it's small next to you, unless it's your fight; a fight goes by its body.
		local prey = e.prey
		local whole = prey ~= nil
			and fights[id] == nil
			and Growth.isWhole((Growth.eatMode(length, volume, class, e.length, prey)))
		local reached = if whole
			then Growth.inReachOf(mouth, forward, length, pos, dir, e.length, C.BITE_REACH, C.BITE_CONE)
			else Growth.bodyInReach(
				mouth,
				forward,
				length,
				pos,
				dir,
				e.length,
				e.data,
				r.mask,
				C.FIGHT_REACH,
				C.BITE_CONE
			)
		if not reached then
			continue
		end
		local distance = (pos - mouth).Magnitude
		if distance < bestDistance then
			bestSchool, bestIndex, bestHunter, bestWound = nil, 0, 0, id
			bestDistance, bestPosition, bestHeading = distance, pos, dir
			bestMode, bestGap = "wound", 0
		end
	end

	if bestHunter == 0 and bestWound == 0 and not bestSchool then
		if needed ~= math.huge and clock >= nextNeeds then
			nextNeeds = clock + C.NEEDS_COOLDOWN
			EatSounds.needs()
		end
		return
	end
	if not take(t) then
		return
	end
	nextBite = clock + C.BITE_COOLDOWN
	if bestWound ~= 0 then
		rebiteAt[bestWound] = clock + C.REBITE
		biteMove(model)
		EatEffects.blood(bestPosition, 2)
		claim(P.BITE_WOUNDED, bestWound, 0, t, frame)
		-- It's back in your jaws at once, if it's a fight and no one else has it: most bites are this one, and it shouldn't
		-- have to wait a round trip to start.
		local e = CarcassLooks.get(bestWound)
		local prey = e and e.prey
		if e and prey and e.record.holder == 0 then
			local dead = bit32.band(e.record.flags, P.FLAG_DEAD) ~= 0
			local mode, gap = modeFor(e.species, e.length, length, volume, class)
			local fought = fights[bestWound]
			if dead then
				gap = math.min(gap, 0)
				mode = if gap < 0 then mode else "tussle"
			elseif fought and length <= fought.length * C.FIGHT_GROWN then
				mode, gap = "tussle", fought.gap
			end
			local flesh = if dead then 0 else Sections.left(e.data, e.record.mask)
			local share = Tug.share(volume, Tug.swimSpeed(length), prey.mass, Tug.fleeSpeed(e.species), flesh)
			if mode == "tussle" and (dead or not Tug.towed(share)) then
				local bite = Sections.onBody(e.data, e.record.mask, e.frame:PointToObjectSpace(mouth))
				CarcassLooks.claim(e, bite)
				latch = {
					entry = e,
					id = bestWound,
					school = nil,
					index = 0,
					species = e.species,
					prey = prey,
					length = e.length,
					gap = gap,
					bornAt = clock,
					waiting = true,
					claimA = bestWound,
					claimB = 0,
				}
				EatSounds.hold(length)
			end
		end
		return
	end
	if bestHunter ~= 0 then
		local kind = HunterLooks.drawn()[bestHunter]
		local prey = C.PREY[kind.kind]
		if bestMode == "tussle" then
			local config = HunterConfig.KINDS[kind.kind]
			startLatch(
				kind.kind,
				prey,
				config.length,
				bestGap,
				nil,
				0,
				bestPosition,
				bestHeading,
				mouth,
				length,
				volume,
				model
			)
			local l = latch
			if l then
				l.claimA, l.claimB = bestHunter, 0
			end
		else
			biteMove(model)
		end
		claim(P.BITE_HUNTER, bestHunter, 0, HunterLooks.seenAt(), frame)
		EatEffects.blood(bestPosition, 2)
		return
	end
	local school = bestSchool :: CalmSchool.School
	local species = school.record.species
	local prey = C.PREY[species]
	FishLooks.hide(school, bestIndex, true)
	if bestMode == "tussle" then
		startLatch(
			species,
			prey,
			school.species.length,
			bestGap,
			school,
			bestIndex,
			bestPosition,
			bestHeading,
			mouth,
			length,
			volume,
			model
		)
	else
		biteMove(model)
		if bestMode == "swallow" and school.species.draw ~= "avatar" then
			-- Down in one: a copy of it goes into the mouth, a little slower than a sucked-in fish.
			local part = FishLooks.borrow(species)
			table.insert(flying, {
				species = species,
				part = part,
				size = part.Size * school.scale[bestIndex],
				from = bestPosition,
				born = clock,
				time = 2 * C.SUCK_TIME,
				preyLength = school.species.length,
				sucked = false,
			})
		elseif bestMode == "swallow" then
			-- a person swallowed whole goes at once (a nick sounds when the server says so)
			EatSounds.swallowed(species, school.species.length, length, false)
		end
	end
	EatEffects.blood(bestPosition, 0.5 * school.species.length)
	claim(P.BITE, school.record.id, bestIndex, t, frame)
end

-- A bite going on: the tug between you, and the view shaking. The thrashing and the blood are CarcassLooks', for anyone's bite.
local function fight(l: Latch, root: BasePart, length: number, volume: number)
	local clock = os.clock()
	-- However it went, a bite is short: the server's answer is lost or something's wrong.
	if clock - l.bornAt > 8 then
		local stuck = l.entry
		if stuck then
			CarcassLooks.unclaim(stuck)
		end
		endLatch()
		return
	end
	local entry = l.entry or CarcassLooks.get(l.id)
	if not entry then
		-- It's gone from under us (the server answers next).
		if clock - l.bornAt > 2 then
			endLatch()
		end
		return
	end
	l.entry = entry
	local r = entry.record
	-- The view shakes by how big a piece this bite will take, next to you.
	shakeNow = Growth.biteShake(Growth.biteSize(volume, l.prey.mass, l.gap, Sections.left(entry.data, r.mask), 1))
	SharkCamera.kick(C.THRASH_SHAKE * shakeNow)
	local t = workspace:GetServerTimeNow()
	local state = SharkController.state
	local dead = bit32.band(r.flags, P.FLAG_DEAD) ~= 0
	local flesh = if dead then 0 else Sections.left(entry.data, r.mask)
	local held = bit32.band(r.flags, P.FLAG_HELD) ~= 0
	local mouth = Growth.mouth(root.CFrame, length)
	if held then
		-- It hangs from your jaws: the two of you move at what you each want, weighted by who's stronger and faster. A
		-- dead one only drags. Boosting, you're going faster, so you pull harder.
		local mine = if state then state.velocity.Magnitude else 0
		local speed = math.max(mine, 0.25 * Tug.swimSpeed(length))
		local fleeing = Tug.fleeSpeed(l.species)
		local share = if dead
			then Tug.share(volume, speed, l.prey.mass, fleeing, C.DEAD_DRAG)
			else Tug.share(volume, speed, l.prey.mass, fleeing, flesh)
		local pull = Tug.pullDirection(r.dir, r.seed, t) * (if dead then 0 else fleeing)
		-- Your jaws stay on the spot you bit as its body bends (CarcassLooks), and that spot swinging throws you with it by
		-- its share of size and strength (Tug.throwShare): a big shark's tail throws you about, a sunfish's hardly moves you,
		-- and a head swings less than a tail. In the tug's mix as a share of its own.
		local _, swingVel = CarcassLooks.bitten(entry)
		local throw = Tug.throwShare(volume, length, l.prey.mass, l.species, flesh)
		if share > 0.02 then
			pull += swingVel * (throw / share)
		end
		if studio then
			player:SetAttribute("DebugSwingMax", math.max(number(player, "DebugSwingMax", 0), swingVel.Magnitude))
			player:SetAttribute("DebugBiteRing", entry.biteRing)
			player:SetAttribute("DebugThrow", throw)
		end
		SharkController.pull = pull
		SharkController.pullShare = share
		EatSounds.fight(shakeNow, share, 0, length)
	else
		-- You hang from it: it goes its own way and your mouth is held to the spot you bit, wherever its body's bending puts
		-- that, so you swing with it.
		local grip, swingVel = CarcassLooks.bitten(entry)
		local dtAhead = 0.05
		local b = Tug.pathAt(r, t + dtAhead, entry.flat)
		local b0 = Tug.pathAt(r, t, entry.flat)
		local velocity = (b - b0) / dtAhead
		if bit32.band(r.flags, P.FLAG_SCHOOL) ~= 0 then
			local school = FishLooks.byId(r.school)
			if school then
				local p1 = CalmSchool.fish(school, r.index, t + dtAhead)
				local p0 = CalmSchool.fish(school, r.index, t)
				velocity = (p1 - p0) / dtAhead
			end
		end
		SharkController.pull = velocity + swingVel + (grip - mouth) * C.TOW_CATCH
		SharkController.pullShare = C.TOW_PULL
		EatSounds.fight(shakeNow, C.TOW_PULL, 0, length)
		if studio then
			player:SetAttribute("DebugSwingMax", math.max(number(player, "DebugSwingMax", 0), swingVel.Magnitude))
			player:SetAttribute("DebugBiteRing", entry.biteRing)
			player:SetAttribute("DebugThrow", C.TOW_PULL)
		end
	end
end

-- Something has hold of you (Bitten back): it drags you about as you'd drag it, by its share of the tug, shaking you with
-- its head; your view shakes and you bleed from where its teeth are in. You can't bite while it has you.
local gripping = false
local gripSpurtAt = 0
local function gripped(g: HunterLooks.Grip, root: BasePart, length: number)
	-- (Whatever you held, the server's let go of for you: RELEASED tidies it up.)
	gripping = true
	local t = workspace:GetServerTimeNow()
	local frame = root.CFrame
	local heading = frame:VectorToWorldSpace(g.heading)
	-- It pulls as hard as it charges.
	local speed = Tug.swimSpeed(length)
	if g.kind == P.GRIP_CREATURE then
		local e = CarcassLooks.get(g.id)
		if e then
			speed = Tug.chargeSpeed(e.species)
		end
	else
		local h = HunterLooks.drawn()[g.id]
		if h then
			speed = Tug.chargeSpeed(h.kind)
		end
	end
	SharkController.pull = Tug.pullDirection(heading, g.seed, t) * speed
	SharkController.pullShare = g.share
	SharkCamera.kick(C.THRASH_SHAKE * (0.5 + 0.5 * g.share))
	local clock = os.clock()
	if clock >= gripSpurtAt then
		gripSpurtAt = clock + C.SPURT_EVERY
		local at = frame:PointToWorldSpace(g.point)
		local out = at - frame.Position
		EatEffects.spurt(at, 0.4 * math.min(length, 12), if out.Magnitude > 1e-3 then out.Unit else frame.UpVector)
	end
end

-- A piece of you came away and you're thrown off: across the way its head last whipped, and back from it.
local function thrownOff(root: BasePart, model: Model, length: number, g: HunterLooks.Grip?)
	local stats = SharkController.stats
	if not stats then
		return
	end
	local frame = root.CFrame
	local heading = if g then frame:VectorToWorldSpace(g.heading) else -frame.LookVector
	local across = heading:Cross(Vector3.yAxis)
	across = if across.Magnitude > 1e-3 then across.Unit else frame.RightVector
	local side = if g and Tug.gripWobble(g.seed, workspace:GetServerTimeNow()) < 0 then -1 else 1
	local way = (across * side + heading * 0.6).Unit
	SharkController.shove(way * (C.GRIP_THROW * stats.swimSpeed), C.RECOIL_TIME, C.RECOIL_SHARE)
	SharkCamera.kick(C.TEAR_KICK)
	SharkLooks.play(model, "dodge", side)
	if g then
		EatEffects.gore(frame:PointToWorldSpace(g.point), 0.5 * math.min(length, 12), way)
	end
end

-- What's kept by a bitten creature's id or another shark's owner is forgotten once it's no use: a wait that's over, a
-- fight with a creature that's gone (its id comes round again, 65,535 creatures later, and a fight left here would be
-- taken for one with the new creature), another shark's last bite once it's long past.
local SWEEP_EVERY = 5
local FIGHT_NEW = 10 -- seconds a fight is kept without its creature's record: the answer can come before the record
local sweepAt = 0
local function sweep(clock: number)
	sweepAt = clock + SWEEP_EVERY
	for id, at in rebiteAt do
		if clock >= at then
			rebiteAt[id] = nil
		end
	end
	local held = latch
	for id, fight in fights do
		if clock - fight.at > FIGHT_NEW and CarcassLooks.get(id) == nil and not (held and held.id == id) then
			fights[id] = nil
		end
	end
	for owner, at in otherBiteAt do
		if clock - at > 60 then
			otherBiteAt[owner] = nil
		end
	end
end

local function update()
	if os.clock() >= sweepAt then
		sweep(os.clock())
	end
	local root, model, length, class, volume = myShark()
	if not root or not model then
		return
	end
	FishLooks.setViewerLength(length)
	local frame = root.CFrame
	local mouth = Growth.mouth(frame, length)
	local clock = os.clock()
	-- Schools within reach of the mouth are gathered even when they're too small to draw (MOUTH_GATHER covers the
	-- longest prey the grid files, and the mouth moving since the frame's gather).
	SchoolView.setMouth(mouth, math.max(C.SUCK_REACH, C.BITE_REACH) * length + C.MOUTH_GATHER)

	-- Prey going down flies into the mouth and shrinks.
	for k = #flying, 1, -1 do
		local f = flying[k]
		local u = (clock - f.born) / f.time
		if u >= 1 then
			FishLooks.giveBack(f.species, f.part)
			table.remove(flying, k)
			EatSounds.swallowed(f.species, f.preyLength, length, f.sucked)
			continue
		end
		local eased = u * u
		f.part.Size = f.size * (1 - 0.6 * eased)
		f.part.CFrame = FishLooks.cframeFor(f.species, f.from:Lerp(mouth, eased), (mouth - f.from).Unit, frame.UpVector)
	end

	local g = HunterLooks.gripOn(player.UserId)
	if g then
		if not gripping then
			local kind = ""
			if g.kind == P.GRIP_CREATURE then
				local e = CarcassLooks.get(g.id)
				kind = if e then e.species else ""
			else
				local h = HunterLooks.drawn()[g.id]
				kind = if h then h.kind else ""
			end
			EatSounds.gripped(kind, length)
		end
		gripped(g, root, length)
		EatSounds.fight(0, nil, 0.6 + 0.4 * g.share, length)
		return
	elseif gripping then
		-- It's let go.
		gripping = false
		SharkController.pull = nil
		SharkController.pullShare = 0
	end

	local l = latch
	if l then
		fight(l, root, length, volume)
		return
	end
	EatSounds.calm()

	feed(frame, mouth, model, length, volume, class, clock >= nextBite)
end

local function onResult(code: number, a: number, b: number, value: number)
	local root, model, length, class, volume = myShark()
	local mouth = if root then Growth.mouth(root.CFrame, length) else Vector3.zero
	local clock = os.clock()
	local school = FishLooks.byId(a)
	local l = latch
	if code == P.EATEN then
		count("DebugEaten")
		local eaten = Eating.onEaten
		if eaten then
			eaten(if school then school.record.species else nil)
		end
	elseif code == P.GRABBED then
		count("DebugGrabbed")
		if l then
			l.id = value
			l.waiting = false
			fights[value] = { length = length, gap = l.gap, at = os.clock() }
		end
	elseif code == P.LATCHED then
		count("DebugGrabbed")
		fights[a] = fights[a] or { length = length, gap = value, at = os.clock() }
		if l and l.id == a then
			-- As it was claimed.
			l.waiting = false
		else
			local entry = CarcassLooks.get(a)
			local prey = entry and entry.prey
			if entry and prey then
				latch = {
					entry = entry,
					id = a,
					school = nil,
					index = 0,
					species = entry.species,
					prey = prey,
					length = entry.length,
					gap = value,
					bornAt = clock,
					waiting = false,
					claimA = a,
					claimB = 0,
				}
				EatSounds.hold(length)
			end
		end
	elseif code == P.TORE then
		count("DebugTore")
		rebiteAt[a] = clock + C.REBITE
		-- The chunk's off and it's thrown clear (CarcassLooks shows that, for anyone's bite): you're yanked away from it, and
		-- free to go back for the next.
		local entry = if l and l.entry then l.entry else CarcassLooks.get(a)
		EatSounds.tore(if entry then entry.species elseif l then l.species else "", length)
		if l then
			endLatch()
		end
		if model and root then
			biteMove(model)
			recoil(root, model, entry, 1)
		end
		SharkCamera.kick(C.TEAR_KICK * shakeNow)
	elseif code == P.NICKED then
		count("DebugNicked")
		rebiteAt[a] = clock + C.REBITE
		local nicked = CarcassLooks.get(a)
		local nickShake = 0.5
		EatSounds.nick(if nicked then nicked.species else "", length)
		if nicked then
			-- How big a nick it was: a second shark's bite on what another holds takes SCAVENGE of the portion.
			local prey = nicked.prey
			if prey then
				local _, gap = Growth.eatMode(length, volume, class, nicked.length, prey)
				local holder = nicked.record.holder
				local share = if holder ~= 0 and holder ~= player.UserId then C.SCAVENGE else 1
				local left = Sections.left(nicked.data, nicked.record.mask)
				nickShake = Growth.biteShake(Growth.biteSize(volume, prey.mass, gap, left, share))
			end
			CarcassLooks.tookBy(nicked, player.UserId)
			CarcassLooks.unclaim(nicked)
		end
		CarcassLooks.cancel()
		if l and l.waiting then
			endLatch()
		end
		EatEffects.blood(mouth, 0.4 * length)
		if model and root then
			recoil(root, model, nil, C.NICK_RECOIL)
		end
		SharkCamera.kick(C.NICK_KICK * nickShake)
	elseif code == P.FINISHED then
		count("DebugEaten")
		EatEffects.blood(mouth, 0.6 * length)
		local finished = if l then nil else CarcassLooks.get(a)
		EatSounds.finished(if l then l.species elseif finished then finished.species else "", length)
		if l then
			-- You had hold of it, so it's torn apart in your jaws; what's left of it just goes down, you don't.
			endLatch()
			if model and root then
				recoil(root, model, nil, 1)
			end
			SharkCamera.kick(C.TEAR_KICK * shakeNow)
		end
	elseif code == P.RELEASED then
		-- It's over with no bite: you were hit or moved, or another shark ate it.
		count("DebugReleased")
		rebiteAt[a] = clock + C.REBITE
		if l then
			local entry = l.entry
			if entry then
				CarcassLooks.unclaim(entry)
			end
			endLatch()
		end
	elseif code == P.REJECTED or code == P.TOO_BIG then
		count("DebugRejected")
		-- b is the fish's place in its school, or 0 if a is a hunter or a bitten creature.
		if school and b >= 1 then
			FishLooks.hide(school, b, false)
		end
		if l and l.waiting and l.claimA == a and l.claimB == b then
			if l.school then
				FishLooks.hide(l.school, l.index, false)
			end
			if l.entry then
				CarcassLooks.unclaim(l.entry)
			end
			if l.id == 0 then
				CarcassLooks.cancel()
			end
			endLatch()
		end
		if code == P.TOO_BIG then
			EatSounds.needs()
		end
	elseif code == P.HUNTER_KILLED then
		count("DebugHunterKills")
		local hunter = HunterLooks.drawn()[a]
		EatSounds.finished(if hunter then hunter.kind else "", length)
		EatEffects.blood(if hunter then hunter.position else mouth, 6)
	elseif code == P.GRIP_TORE then
		-- What had hold of you tore a piece off and let go (the hit itself follows, as HURT or KILLED).
		count("DebugTorn")
		EatSounds.gripTore(length)
		if root and model then
			thrownOff(root, model, length, HunterLooks.gripOn(player.UserId, 1))
		end
	elseif code == P.HURT or code == P.KILLED then
		count(if code == P.KILLED then "DebugKilled" else "DebugHurt")
		if l and l.waiting then
			if l.entry then
				CarcassLooks.unclaim(l.entry)
			end
			if l.id == 0 then
				CarcassLooks.cancel()
			end
			endLatch()
		end
		EatEffects.hurt()
		-- A hunter, or a creature fighting back (EatProtocol.NAME_SPECIES on): "Hit by a lemon shark".
		local name = (if b > P.NAME_SPECIES then FishConfig.ORDER[b - P.NAME_SPECIES] else HunterConfig.ORDER[b])
			or "something"
		name = (string.gsub(name, "-", " "))
		if code == P.KILLED then
			EatEffects.toast(string.format("eaten by a %s. back to the start", name))
			Music.died()
		end
	end
end

-- Whether your jaws are taken: you have hold of something, or something has hold of you (Breaking eats no loose pieces
-- meanwhile).
function Eating.busy(): boolean
	return latch ~= nil or gripping
end

function Eating.start()
	Net.EatResult.On(onResult)
	-- Other sharks' eats bleed too, and they bite as they eat.
	FishLooks.onDied = function(position: Vector3, species: string, eater: number)
		local s = FishConfig.SPECIES[species]
		EatEffects.blood(position, if s then s.length else 1)
		local shark = CarcassLooks.sharkOf(eater)
		local clock = os.clock()
		if shark and clock - (otherBiteAt[eater] or -math.huge) >= C.BITE_MOVE_COOLDOWN then
			otherBiteAt[eater] = clock
			SharkLooks.play(shark, "bite")
			local look = SharkLooks.lookOf(shark)
			EatSounds.snap(
				number(shark, "Length", 7.9),
				if look and look.body then look.body.moveScale else 1,
				position
			)
		end
	end
	Probe.connect(RunService.PreRender, "Eating", update)
end

return Eating
