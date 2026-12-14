--!strict
-- Spec: wiki/systems/destruction.md
-- Your shark breaking things, on your client. Every step its controller takes it looks along the shark's real motion for the next
-- couple of frames: the first thing its nose would meet is hit, by its impact (its body's volume times its speed
-- squared, Break.hit). Too soft a hit does nothing and the engine stops the shark against it as it always did.
-- Otherwise pieces come off, shown at once (BreakLooks.predictHit), and the crash is claimed from the server, which
-- decides; if the whole thing came down its parts no longer stop anything, so the shark goes through, a little slower,
-- and if not it's shoved back. A refused claim puts the thing back. It also eats loose pieces on its own: one small
-- enough that reaches the mouth flies in, claimed the same way.
--
-- Vehicles in calm schools are in the nose's way too (BreakConfig.WRECKS): one hit hard enough to lose a piece leaves
-- its school and is shown at once as a wreck where it was (BreakLooks.predictWreck), its chunks coming off like any
-- thing's pieces. Hit too softly it's left alone: a vehicle is never bitten (Growth.eatMode's "ram"), so a crash
-- fast and heavy enough is the only way to break one. A hunting sub is in the nose's way too (HunterLooks), and
-- breaks the same way.
--
-- A vehicle is solid to your shark (VehicleBodies, run from here each step), so one it isn't breaking stops it. Up
-- against one, and swimming at it, the shark pushes it: a claim the server turns into a shove off the vehicle's
-- course, which every client then shows.
--
-- Nothing here makes a table a frame. The look along the nose goes over a vehicle's chunks where they are without
-- making pieces of them (Break.sweepChunks): those are made only for the one vehicle that's met, when it's hit. A
-- thing's own parts are read the first time the nose is at its box (BreakLooks.open). And the mouth looks at the loose
-- pieces on the move and, of those at rest, only the ones lying round it (BreakLooks.restNear).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Break = require(Shared:WaitForChild("Break"):WaitForChild("Break"))
local BreakConfig = require(Shared:WaitForChild("Break"):WaitForChild("BreakConfig"))
local BreakProtocol = require(Shared:WaitForChild("Break"):WaitForChild("BreakProtocol"))
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local Growth = require(Shared:WaitForChild("Eating"):WaitForChild("Growth"))
local Sections = require(Shared:WaitForChild("Eating"):WaitForChild("Sections"))
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local Probe = require(Shared:WaitForChild("Perf"):WaitForChild("Probe"))
local Client = script.Parent.Parent
local SharkCamera = require(Client:WaitForChild("Movement"):WaitForChild("SharkCamera"))
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local SharkLooks = require(Client:WaitForChild("Look"):WaitForChild("SharkLooks"))
local EatEffects = require(Client:WaitForChild("Eating"):WaitForChild("EatEffects"))
local Eating = require(Client:WaitForChild("Eating"):WaitForChild("Eating"))
local FishLooks = require(Client:WaitForChild("Fish"):WaitForChild("FishLooks"))
local HunterLooks = require(Client:WaitForChild("Hunters"):WaitForChild("HunterLooks"))
local SchoolView = require(Client:WaitForChild("Fish"):WaitForChild("SchoolView"))
local Sfx = require(Client:WaitForChild("Sfx"):WaitForChild("Sfx"))
local Net = require(Client:WaitForChild("Net"):WaitForChild("Blink"))
local BreakLooks = require(script.Parent:WaitForChild("BreakLooks"))
local VehicleBodies = require(script.Parent:WaitForChild("VehicleBodies"))

local C = BreakConfig
local P = BreakProtocol

local Breaking = {}

-- Told each time your shark eats a loose piece (`whole` false) or the last piece of a thing it ate all of (`whole`
-- true), with the thing's kind: the HUD listens (init.client.luau sets it).
Breaking.onEaten = nil :: ((kind: string, whole: boolean) -> ())?

local player = Players.LocalPlayer
local studio = RunService:IsStudio()
local rams: Break.Bucket = { tokens = C.RAM_BURST, at = -math.huge }
local shoves: Break.Bucket = { tokens = C.PUSH_BURST, at = -math.huge }
local bites: Break.Bucket = { tokens = C.PIECE_BURST, at = -math.huge }
-- The things round the nose and the pieces at rest round the mouth, this step: each list is used again every step, and
-- what's past its end is let go.
local near: { BreakLooks.Thing } = {}
local nearHeld = 0
local lying: { BreakLooks.Entry } = {}
local lyingHeld = 0
local stamp = 0
local nextTooBig = -math.huge
local nextBiteMove = -math.huge
local nextBump = -math.huge
-- The impact your shark would hit with as it's moving now (0 under the least speed that breaks anything), for what its
-- jaws leave to a crash (Eating.leaves).
local impactNow = 0
-- A vehicle in a school isn't tried again before this (by Break.wreckKey → os.clock()), nor pushed again before this.
local vehicleWait: { [number]: number } = {}
local pushWait: { [number]: number } = {}
-- A hunting sub isn't tried again before this (by its id → os.clock()).
local hunterWait: { [number]: number } = {}
local waits = { vehicleWait, pushWait, hunterWait }
-- The shark the last step was for and how long it was: BreakLooks is told when either changes.
local lastRoot: BasePart? = nil
local lastLength = 0
-- The world, for the seabed under a wreck and what's in its pieces' way: looked up again now and then, as
-- SharkController does.
local floorParams = RaycastParams.new()
floorParams.FilterType = Enum.RaycastFilterType.Include
local floorWorld: Instance? = nil
local floorWorldAt = -math.huge

local function number(model: Instance, name: string, default: number): number
	local value = model:GetAttribute(name)
	return if type(value) == "number" then value else default
end

local function count(name: string)
	if studio then
		player:SetAttribute(name, number(player, name, 0) + 1)
	end
end

local function myShark(): (BasePart?, Model?, number, number)
	local root = SharkController.root
	local model = root and root.Parent
	if not root or not model or not model:IsA("Model") then
		return nil, nil, 0, 0
	end
	return root, model, number(model, "Length", 7.9), number(model, "Volume", 11.5)
end

-- A thing breaking: its material's sound, and a burst of its dust along the way the pieces go. `size` is a piece's
-- solid size: the dust is sized for bits smaller than the pieces.
local function burst(point: Vector3, kind: string, size: number, way: Vector3?, mine: boolean)
	local def = C.defOf(kind)
	local material = def and C.MATERIALS[def.material]
	if not material then
		return
	end
	EatEffects.gore(point, math.clamp(1.5 * size, 1.5, 10), way or Vector3.yAxis, material.dust)
	Sfx.play(material.sound, if mine then nil else point)
end

-- The first thing the nose would meet moving from `lead` by `step`: the thing, the share of the step it's met at,
-- and the piece met; nil if nothing's in the way. A thing's own parts are read the first time the nose is at its box
-- (BreakLooks.open): until then it's only its box.
local function firstHit(
	lead: Vector3,
	step: Vector3,
	radius: number,
	clock: number
): (BreakLooks.Thing?, number, number)
	local finish = lead + step
	stamp += 1
	local found = BreakLooks.near(
		math.min(lead.X, finish.X) - radius,
		math.min(lead.Z, finish.Z) - radius,
		math.max(lead.X, finish.X) + radius,
		math.max(lead.Z, finish.Z) + radius,
		stamp,
		near
	)
	local best: BreakLooks.Thing? = nil
	local bestAt, bestPiece = math.huge, 0
	for k = 1, found do
		local thing = near[k]
		if thing.standing == 0 then
			continue
		end
		local o = lead - thing.centre
		local half = thing.half
		if
			not Break.segmentBox(
				o.X,
				o.Y,
				o.Z,
				step.X,
				step.Y,
				step.Z,
				half.X + radius,
				half.Y + radius,
				half.Z + radius
			)
		then
			continue
		end
		local detail = BreakLooks.open(thing, clock)
		if clock < detail.nextRam then
			continue
		end
		-- its standing parts, each in its own frame
		local standing = thing.standing
		local inverse, halves, pieceOf = detail.inverse, detail.halves, detail.pieceOf
		for j = 1, #inverse do
			local piece = pieceOf[j]
			if not Break.has(standing, piece) then
				continue
			end
			local frame = inverse[j]
			local a = frame * lead
			local d = frame:VectorToWorldSpace(step)
			local h = halves[j]
			local at = Break.segmentBox(a.X, a.Y, a.Z, d.X, d.Y, d.Z, h.X + radius, h.Y + radius, h.Z + radius)
			if at and at < bestAt then
				best, bestAt, bestPiece = thing, at, piece
			end
		end
	end
	for k = nearHeld, found + 1, -1 do
		near[k] = nil
	end
	nearHeld = found
	return best, bestAt, bestPiece
end

-- The world, for rays: looked up again now and then.
local function theWorld(): Instance?
	local clock = os.clock()
	if clock - floorWorldAt >= 2 or (floorWorld and not floorWorld.Parent) then
		floorWorldAt = clock
		local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
		if world ~= floorWorld then
			floorWorld = world
			floorParams.FilterDescendantsInstances = if world then { world } else {}
		end
	end
	return floorWorld
end

-- The seabed under `position`, for what sinks from a wreck there: what a ray down meets, or WRECK_DEPTH under it.
local function seabedUnder(position: Vector3): number
	local hit = if theWorld() then workspace:Raycast(position, Vector3.new(0, -C.WRECK_DEPTH, 0), floorParams) else nil
	return Break.f32(if hit then hit.Position.Y else position.Y - C.WRECK_DEPTH)
end

-- How far along `way` (its length is how far to look) the world is from `from`, or nil if it isn't that near: for
-- how far a hit's pieces can be carried (Break.carried, as the server works it out).
local function worldAhead(from: Vector3, way: Vector3): number?
	local hit = if theWorld() then workspace:Raycast(from, way, floorParams) else nil
	return if hit then hit.Distance else nil
end

-- A hit's velocity as the server will send it back: shortened where the world is in its pieces' way, then as a
-- message carries it.
local function carriedAs(point: Vector3, velocity: Vector3, centre: Vector3, half: Vector3): Vector3
	local v = Break.carried(point, velocity, centre, half, worldAhead)
	return Vector3.new(Break.f32(v.X), Break.f32(v.Y), Break.f32(v.Z))
end

-- A vehicle's chunks as pieces, `long` studs long with its middle at `position` heading `heading` (the numbers a
-- message carries): made for the one vehicle that's met, when it's hit.
local function chunksOf(species: string, long: number, position: Vector3, heading: Vector3): { Break.Piece }
	local data = Sections.of(species)
	local prey = EatConfig.PREY[species]
	return Break.wreckPieces(
		data,
		Break.wreckFrame(position, heading),
		long / math.max(data.length, 1e-3),
		if prey then prey.mass else 1
	)
end

-- The first vehicle in a school the nose would meet moving from `lead` by `step`: its school and place in it, the
-- share of the step it's met at, the chunk met, and where its middle was and which way it headed (as a message
-- carries them); nil if none's in the way. `waiting` says which aren't to be looked at yet. It goes over this step's
-- schools of vehicles (VehicleBodies.gather), and over each vehicle's chunks where they are without making pieces of
-- them (Break.sweepChunks).
local function firstVehicle(
	lead: Vector3,
	step: Vector3,
	radius: number,
	clock: number,
	waiting: { [number]: number },
	found: number
): (CalmSchool.School?, number, number, number, Vector3, Vector3)
	local best: CalmSchool.School? = nil
	local bestIndex, bestAt, bestPiece = 0, math.huge, 0
	local bestPosition, bestHeading = Vector3.zero, Vector3.zAxis
	local reach = step.Magnitude + radius
	local schools, reaches = VehicleBodies.schools, VehicleBodies.reaches
	for k = 1, found do
		local school = schools[k]
		local record = school.record
		local species = record.species
		local prey = EatConfig.PREY[species]
		local data = Sections.of(species)
		local scale = school.species.length / math.max(data.length, 1e-3)
		local bound = Sections.bound(data) * scale
		-- none of its school could be that near: said from its path's bounds alone
		if not prey or (record.center - lead).Magnitude - reaches[k] - bound > reach then
			continue
		end
		local positions, headings = SchoolView.fish(school, true)
		if not positions or not headings then
			continue
		end
		for i = 1, school.count do
			if not CalmSchool.alive(school, i) or FishLooks.isHidden(school, i) then
				continue
			end
			if clock < (waiting[Break.wreckKey(record.id, i)] or -math.huge) then
				continue
			end
			local o = lead - positions[i]
			local h = bound + radius
			if not Break.segmentBox(o.X, o.Y, o.Z, step.X, step.Y, step.Z, h, h, h) then
				continue
			end
			-- its chunks, where the numbers a message carries put them
			local at, dir = positions[i], headings[i]
			local position = Vector3.new(Break.f32(at.X), Break.f32(at.Y), Break.f32(at.Z))
			local heading = Vector3.new(Break.f32(dir.X), Break.f32(dir.Y), Break.f32(dir.Z))
			local met, piece = Break.sweepChunks(data, Break.wreckFrame(position, heading), scale, lead, step, radius)
			if met and met < bestAt then
				best, bestIndex, bestAt, bestPiece = school, i, met, piece
				bestPosition, bestHeading = position, heading
			end
		end
	end
	return best, bestIndex, bestAt, bestPiece, bestPosition, bestHeading
end

-- The vehicle the nose would meet first moving from `lead` by `step`, its middle at `origin`: as firstVehicle, by
-- its chunks' boxes, and by its hull where it has a body (VehicleBodies: what stops the shark, so the nose never gets
-- to the boxes inside it), found by a ray from the shark's middle along its way to as far as the nose's ball will
-- reach. Then also where it's met, and whether that's a hull.
local function vehicleAhead(
	origin: Vector3,
	lead: Vector3,
	step: Vector3,
	radius: number,
	clock: number,
	waiting: { [number]: number },
	found: number
): (CalmSchool.School?, number, number, number, Vector3, Vector3, Vector3, boolean)
	local school, index, at, chunk, position, heading = firstVehicle(lead, step, radius, clock, waiting, found)
	local point = if school then lead + step * at else lead
	local far = step.Magnitude
	if far < 1e-6 then
		return school, index, at, chunk, position, heading, point, false
	end
	local nose = (lead - origin).Magnitude + radius
	local id, place, distance, where = VehicleBodies.ahead(origin, step * ((nose + far) / far))
	local hull = if id then FishLooks.byId(id) else nil
	if not id or not hull then
		return school, index, at, chunk, position, heading, point, false
	end
	local share = math.max(distance - nose, 0) / far
	local record = hull.record
	local prey = EatConfig.PREY[record.species]
	if
		share > at -- (a chunk's box is met first: one that reaches out past the hull. Met together, it's the hull)
		or not prey
		or clock < (waiting[Break.wreckKey(id, place)] or -math.huge)
		or not CalmSchool.alive(hull, place)
		or FishLooks.isHidden(hull, place)
	then
		return school, index, at, chunk, position, heading, point, false
	end
	local positions, headings = SchoolView.fish(hull, true)
	if not positions or not headings then
		return school, index, at, chunk, position, heading, point, false
	end
	-- its chunks, where the numbers a message carries put them
	local middle, dir = positions[place], headings[place]
	local data = Sections.of(record.species)
	local scale = hull.species.length / math.max(data.length, 1e-3)
	position = Vector3.new(Break.f32(middle.X), Break.f32(middle.Y), Break.f32(middle.Z))
	heading = Vector3.new(Break.f32(dir.X), Break.f32(dir.Y), Break.f32(dir.Z))
	local nearest = Break.nearestChunk(data, Break.wreckFrame(position, heading), scale, where)
	return hull, place, share, nearest, position, heading, where, true
end

-- The first hunting sub (HunterLooks) the nose would meet moving from `lead` by `step`: its id, the share of the step
-- it's met at, the chunk met, where it's drawn and which way it heads (as a message carries them; its chunks are at
-- the size a wreck of its species is, as the server builds them) and its kind; nil if none's in the way. A sub is
-- never bitten (Growth.eatMode's "ram"): this is how it's beaten.
local function hunterAhead(
	lead: Vector3,
	step: Vector3,
	radius: number,
	clock: number
): (number?, number, number, Vector3, Vector3, string)
	local best: number? = nil
	local bestAt, bestPiece = math.huge, 0
	local bestPosition, bestHeading = Vector3.zero, Vector3.zAxis
	local bestKind = ""
	local reach = step.Magnitude + radius
	for id, hunter in HunterLooks.drawn() do
		local kind = hunter.kind
		local prey = EatConfig.PREY[kind]
		local info = FishConfig.SPECIES[kind]
		if not C.WRECKS[kind] or not prey or not info or clock < (hunterWait[id] or -math.huge) then
			continue
		end
		local data = Sections.of(kind)
		local scale = info.length / math.max(data.length, 1e-3)
		if (hunter.position - lead).Magnitude - Sections.bound(data) * scale > reach then
			continue
		end
		local at, dir = hunter.position, hunter.forward
		local position = Vector3.new(Break.f32(at.X), Break.f32(at.Y), Break.f32(at.Z))
		local heading = Vector3.new(Break.f32(dir.X), Break.f32(dir.Y), Break.f32(dir.Z))
		local met, piece = Break.sweepChunks(data, Break.wreckFrame(position, heading), scale, lead, step, radius)
		if met and met < bestAt then
			best, bestAt, bestPiece, bestKind = id, met, piece, kind
			bestPosition, bestHeading = position, heading
		end
	end
	return best, bestAt, bestPiece, bestPosition, bestHeading, bestKind
end

-- Pushing: up against a vehicle it isn't breaking, and swimming at it, the shark shoves it. What it wants is its
-- swim velocity, which stays up against something solid where its measured one drops: that drop is how it knows it's
-- against something. The server decides how far the vehicle's shoved, and tells everyone.
local function push(root: BasePart, length: number, dt: number, claims: number, found: number): number
	local state = SharkController.state
	if not state or state.onLand or Eating.busy() or claims >= C.CLAIMS_PER_FRAME then
		return claims
	end
	local wanted = state.velocity
	local speed = wanted.Magnitude
	if speed < C.PUSH_MIN then
		return claims
	end
	local way = wanted / speed
	if root.AssemblyLinearVelocity:Dot(way) > C.PUSH_BLOCKED * speed then
		return claims -- it's getting where it's swimming: nothing's in its way
	end
	local clock = os.clock()
	local frame = root.CFrame
	local along = math.abs(way:Dot(frame.LookVector))
	local lead = frame.Position + way * ((C.NOSE_AHEAD * along + C.NOSE_RADIUS * (1 - along)) * length)
	local ahead = math.clamp(C.LOOKAHEAD_FRAMES * dt, C.LOOKAHEAD_MIN, C.LOOKAHEAD_MAX)
	local step = wanted * ahead
	local school, index, _, _, _, _, met, hull =
		vehicleAhead(frame.Position, lead, step, C.NOSE_RADIUS * length, clock, pushWait, found)
	if not school or not hull then
		return claims -- (one with no body stops nothing: there's nothing to push against)
	end
	pushWait[Break.wreckKey(school.record.id, index)] = clock + C.PUSH_EVERY
	local t = workspace:GetServerTimeNow()
	if not Break.take(shoves, t, C.PUSHES_PER_SECOND, C.PUSH_BURST) then
		return claims
	end
	local wx, wy, wz = Break.way(way)
	Net.BreakClaim.Fire(P.PUSH, school.record.id, index, t, met.X, met.Y, met.Z, wx, wy, wz, Break.f32(speed))
	count("DebugPushed")
	return claims + 1
end

-- Crashes: the nose's way ahead, and what's in it.
local function crash(root: BasePart, length: number, volume: number, dt: number, claims: number, found: number): number
	local stats = SharkController.stats
	local velocity = root.AssemblyLinearVelocity
	local speed = velocity.Magnitude
	if not stats or speed < C.MIN_SPEED * stats.swimSpeed then
		impactNow = 0
		return claims
	end
	impactNow = Break.impact(volume, speed)
	local clock = os.clock()
	local frame = root.CFrame
	local way = velocity / speed
	-- The front of the body along its motion: its nose swimming forward, its flank when it's thrown sideways.
	local along = math.abs(way:Dot(frame.LookVector))
	local lead = frame.Position + way * ((C.NOSE_AHEAD * along + C.NOSE_RADIUS * (1 - along)) * length)
	local radius = C.NOSE_RADIUS * length
	local ahead = math.clamp(C.LOOKAHEAD_FRAMES * dt, C.LOOKAHEAD_MIN, C.LOOKAHEAD_MAX)
	local step = velocity * ahead
	local thing, at, piece = firstHit(lead, step, radius, clock)
	local school, index, vehicleAt, chunk, position, heading, where, hull =
		vehicleAhead(frame.Position, lead, step, radius, clock, vehicleWait, found)
	local hunter, hunterAt, hunterPiece, hunterPosition, hunterHeading, hunterKind =
		hunterAhead(lead, step, radius, clock)
	-- Whichever comes first: a thing, a vehicle still in its school, or a hunting sub.
	local vehicle = school ~= nil and vehicleAt < at
	local hunting = hunter ~= nil and hunterAt < (if vehicle then vehicleAt else at)
	if hunting then
		vehicle = false
		at, piece = hunterAt, hunterPiece
	elseif vehicle then
		at, piece = vehicleAt, chunk
	elseif not thing then
		return claims
	end
	-- The numbers as the claim will carry them, so the server works from the same.
	local met = if vehicle then where else lead + step * at
	local point = Vector3.new(Break.f32(met.X), Break.f32(met.Y), Break.f32(met.Z))
	local wx, wy, wz = Break.way(way)
	local sent = Break.unway(wx, wy, wz) or way
	local sentSpeed = Break.f32(speed)
	local sentVelocity = sent * sentSpeed
	sentVelocity = Vector3.new(Break.f32(sentVelocity.X), Break.f32(sentVelocity.Y), Break.f32(sentVelocity.Z))
	local impact = Break.impact(volume, sentSpeed)

	if hunting and hunter then
		-- A hunting sub, broken as a vehicle in a school is (its way, the tunnel and its chunks' joins as the server will
		-- take them). It has no body: too soft a hit leaves it be, and the shark swims on through it.
		hunterWait[hunter] = clock + C.RAM_COOLDOWN
		local hunterPieces = chunksOf(hunterKind, FishConfig.SPECIES[hunterKind].length, hunterPosition, hunterHeading)
		local standing, off, through, keep = Break.hit(
			C.WRECKS[hunterKind],
			hunterPieces,
			Break.full(#hunterPieces),
			impact,
			point,
			sent,
			C.TUNNEL_RADIUS * length,
			Break.wreckLinks(hunterPieces),
			0
		)
		local t = HunterLooks.seenAt()
		if off == 0 or claims >= C.CLAIMS_PER_FRAME or not Break.take(rams, t, C.RAMS_PER_SECOND, C.RAM_BURST) then
			return claims
		end
		-- out of sight at once, until its wreck comes (the server's Wrecked) or the server says no
		HunterLooks.hide(hunter, C.HUNTER_HIDE)
		Net.BreakClaim.Fire(P.RAM_HUNTER, hunter, 0, t, point.X, point.Y, point.Z, wx, wy, wz, sentSpeed)
		count("DebugRammed")
		count("DebugHunterRammed")
		burst(point, hunterKind, hunterPieces[hunterPiece].size, way, true)
		local free = not Eating.busy()
		if free and through then
			SharkController.slow(keep)
			SharkCamera.kick(C.THROUGH_KICK)
			count("DebugThrough")
		elseif free and standing ~= 0 then
			-- what's left of it will stand as its wreck: the shark's thrown back the way it came, as from a school's
			SharkController.slow(0.2)
			SharkController.shove(-way * (C.BOUNCE_SPEED * stats.swimSpeed), C.BOUNCE_TIME, C.BOUNCE_SHARE)
			SharkCamera.kick(C.BOUNCE_KICK)
			count("DebugBounced")
		else
			SharkCamera.kick(C.THROUGH_KICK)
		end
		return claims + 1
	end

	if vehicle and school then
		local record = school.record
		local def = C.WRECKS[record.species]
		vehicleWait[Break.wreckKey(record.id, index)] = clock + C.RAM_COOLDOWN
		local chunks = chunksOf(record.species, school.species.length, position, heading)
		-- (its way, the tunnel and its chunks' joins as the server will take them)
		local standing, off, through, keep = Break.hit(
			def,
			chunks,
			Break.full(#chunks),
			impact,
			point,
			sent,
			C.TUNNEL_RADIUS * length,
			Break.wreckLinks(chunks),
			0
		)
		-- (the positions are this frame's, at the school view's time: the claim's time is that one)
		local t = SchoolView.time()
		if off == 0 then
			-- too soft to break it: its hull stops the shark, with a thud (and it's bitten as it always was)
			if hull and clock >= nextBump then
				nextBump = clock + 0.6
				Sfx.play("body.whump", nil, length, 0.6)
				count("DebugBumped")
			end
			return claims
		end
		if claims >= C.CLAIMS_PER_FRAME or not Break.take(rams, t, C.RAMS_PER_SECOND, C.RAM_BURST) then
			return claims -- no claim to spare
		end
		local wreck = BreakLooks.predictWreck(school, index, position, heading, seabedUnder(position))
		if not wreck then
			return claims
		end
		BreakLooks.predictHit(wreck, off, {
			t0 = t,
			point = point,
			velocity = carriedAs(point, sentVelocity, wreck.centre, wreck.half),
			-- (a wreck's hits are seeded by its school and its place there)
			seed = Break.seed(Break.wreckKey(record.id, index), t),
		})
		Net.BreakClaim.Fire(P.RAM_FISH, record.id, index, t, point.X, point.Y, point.Z, wx, wy, wz, sentSpeed)
		count("DebugRammed")
		count("DebugWrecked")
		burst(point, record.species, chunks[piece].size, way, true)
		-- (in a fight its motion is the tug's, so the crash leaves it alone: as with a thing, below)
		local free = not Eating.busy()
		if free and through then
			-- through it: on it goes, a little slower
			SharkController.slow(keep)
			SharkCamera.kick(C.THROUGH_KICK)
			count("DebugThrough")
		elseif free and standing ~= 0 then
			-- what's left of it stands, and stops the shark (BreakLooks: a wreck's standing chunks are solid), and
			-- throws it back the way it came
			SharkController.slow(0.2)
			SharkController.shove(-way * (C.BOUNCE_SPEED * stats.swimSpeed), C.BOUNCE_TIME, C.BOUNCE_SHARE)
			SharkCamera.kick(C.BOUNCE_KICK)
			count("DebugBounced")
		else
			SharkCamera.kick(C.THROUGH_KICK)
		end
		return claims + 1
	end

	if not thing then
		return claims
	end
	local detail = BreakLooks.open(thing, clock)
	detail.nextRam = clock + C.RAM_COOLDOWN
	local standing, off, through, keep = Break.hit(
		detail.def,
		detail.pieces,
		thing.standing,
		impact,
		point,
		sent,
		C.TUNNEL_RADIUS * length,
		detail.links,
		detail.ground
	)
	if off == 0 then
		-- too soft to break it: a thud, if it's something that stops a shark
		if detail.solid[piece] and clock >= nextBump then
			nextBump = clock + 0.6
			Sfx.play("body.whump", nil, length, 0.6)
			count("DebugBumped")
		end
		return claims
	end
	local t = workspace:GetServerTimeNow()
	if
		BreakLooks.unanswered(thing)
		or claims >= C.CLAIMS_PER_FRAME
		or not Break.take(rams, t, C.RAMS_PER_SECOND, C.RAM_BURST)
	then
		return claims
	end
	local batch: Break.Batch = {
		t0 = t,
		point = point,
		velocity = carriedAs(point, sentVelocity, thing.centre, thing.half),
		seed = Break.seed(detail.seedKey, t),
	}
	local wasSolid = detail.solid[piece]
	BreakLooks.predictHit(thing, off, batch)
	Net.BreakClaim.Fire(P.RAM, thing.id, 0, t, point.X, point.Y, point.Z, wx, wy, wz, sentSpeed)
	count("DebugRammed")
	burst(point, thing.kind, detail.pieces[piece].size, way, true)
	if Eating.busy() then
		-- in a fight its motion is the tug's, and a bite's yank is its shove: the crash breaks what it breaks and
		-- leaves those alone (what's left standing still stops the shark)
		SharkCamera.kick(C.THROUGH_KICK)
	elseif through then
		-- through it: on it goes, a little slower
		SharkController.slow(keep)
		SharkCamera.kick(C.THROUGH_KICK)
		count("DebugThrough")
	elseif wasSolid and standing ~= 0 then
		-- what's left of it stops the shark, and throws it back the way it came
		SharkController.slow(0.2)
		SharkController.shove(-way * (C.BOUNCE_SPEED * stats.swimSpeed), C.BOUNCE_TIME, C.BOUNCE_SHARE)
		SharkCamera.kick(C.BOUNCE_KICK)
		count("DebugBounced")
	end
	return claims + 1
end

-- Whether a loose piece is there for the mouth (at `mouth`, facing `forward`) to take: in reach and small enough. One
-- too big says so, now and then: those aren't measured while one has just said so (TOO_BIG_COOLDOWN), and only the
-- pieces on the move and those lying round the mouth are ever asked about, so a small shark lying among big rubble
-- measures its reach to a few lumps, not to every one. (For a few hours on 2026-11-21 they were measured only every
-- REST_LOOK seconds: a small shark dashing through a piece could then pass it with no cue at all. Found by review.)
local function inReach(
	entry: BreakLooks.Entry,
	mouth: Vector3,
	forward: Vector3,
	length: number,
	clock: number,
	t: number
): boolean
	local piece = entry.info
	local fits = Break.fits(piece.size, length)
	if not fits and clock < nextTooBig then
		return false
	end
	-- (one past its time is gone, whether or not it's been hidden yet)
	if entry.swallowFrom or t < entry.batch.t0 + C.PIECE_GRACE or t > entry.expireAt then
		return false
	end
	-- One over this device's budget of moving pieces is drawn where it will come to rest before it's there
	-- (BreakLooks: Quality's `debris`). The server has it where the clock has it, so it isn't claimed from where it's
	-- drawn until it has arrived: a claim from there was refused, and took one from the server's bucket each time
	-- (so it was before 2026-11-21 too: what a client claims followed its quality level. Found by review).
	if not entry.moving and t < entry.restAt then
		return false
	end
	if BreakLooks.unanswered(entry.thing) then
		return false -- your own wreck, which the server hasn't given an id yet
	end
	if
		not Growth.reachesSphere(
			mouth,
			forward,
			length,
			entry.where,
			C.PIECE_SPHERE * piece.radius,
			C.PIECE_REACH,
			C.PIECE_CONE
		)
	then
		return false
	end
	if not fits then
		nextTooBig = clock + C.TOO_BIG_COOLDOWN
		Sfx.play("bite.needs")
		return false
	end
	return true
end

-- The piece goes down: shown at once, and claimed.
local function swallow(
	entry: BreakLooks.Entry,
	position: Vector3,
	forward: Vector3,
	model: Model,
	length: number,
	clock: number,
	t: number
)
	local thing = entry.thing
	BreakLooks.predictEat(thing, entry.piece)
	local wx, wy, wz = Break.way(forward)
	Net.BreakClaim.Fire(P.EAT, thing.id, entry.piece, t, position.X, position.Y, position.Z, wx, wy, wz, 0)
	count("DebugPieceClaims")
	if clock >= nextBiteMove then
		nextBiteMove = clock + EatConfig.BITE_MOVE_COOLDOWN
		SharkLooks.play(model, "bite")
		Sfx.play("bite.gulp_dry", nil, length)
	end
end

-- Loose pieces: one small enough that reaches the mouth goes down. Those on the move are all looked at; of those at
-- rest, only the ones lying round the mouth (BreakLooks.restNear), so debris the shark isn't at costs it nothing.
local function graze(root: BasePart, model: Model, length: number, claims: number): number
	local loose = BreakLooks.loose
	if loose == 0 then
		-- nothing lies anywhere: the last look's pieces aren't kept (each holds its thing's detail)
		if lyingHeld > 0 then
			table.clear(lying)
			lyingHeld = 0
		end
		return claims
	end
	if Eating.busy() then
		return claims
	end
	local moving = BreakLooks.moving
	local flying = #moving
	local lyingAbout = loose - flying
	local frame = root.CFrame
	local position = frame.Position
	local forward = frame.LookVector
	local mouth = Growth.mouth(frame, length)
	local clock = os.clock()
	local t = workspace:GetServerTimeNow()
	for k = flying, 1, -1 do
		local entry = moving[k]
		if inReach(entry, mouth, forward, length, clock, t) then
			if claims >= C.CLAIMS_PER_FRAME or not Break.take(bites, t, C.PIECES_PER_SECOND, C.PIECE_BURST) then
				return claims
			end
			claims += 1
			swallow(entry, position, forward, model, length, clock, t)
		end
	end
	if lyingAbout > 0 then
		-- (no further from the mouth than this is one in reach: Growth.reachesSphere)
		local reach = math.max(EatConfig.MOUTH_RADIUS, C.PIECE_REACH) * length
		local found = BreakLooks.restNear(mouth.X, mouth.Z, reach, C.PIECE_SPHERE, lying)
		for k = 1, found do
			local entry = lying[k]
			if inReach(entry, mouth, forward, length, clock, t) then
				if claims >= C.CLAIMS_PER_FRAME or not Break.take(bites, t, C.PIECES_PER_SECOND, C.PIECE_BURST) then
					break
				end
				claims += 1
				swallow(entry, position, forward, model, length, clock, t)
			end
		end
		for k = lyingHeld, found + 1, -1 do
			lying[k] = nil
		end
		lyingHeld = found
	elseif lyingHeld > 0 then
		-- pieces only fly: none of the last look's is kept either
		table.clear(lying)
		lyingHeld = 0
	end
	return claims
end

-- Every few seconds: a wait that's over is forgotten (each is kept by a vehicle's or a hunter's id, and a session rams
-- many), and what things are made of is let go where nothing needs it (BreakLooks.trim).
local sweepAt = 0
local function sweep(clock: number)
	sweepAt = clock + FishConfig.POOL_CHECK
	for _, waiting in waits do
		for key, at in waiting do
			if clock >= at then
				waiting[key] = nil
			end
		end
	end
	BreakLooks.trim(clock)
end

local function step(dt: number)
	local clock = os.clock()
	if clock >= sweepAt then
		sweep(clock)
	end
	local root, model, length, volume = myShark()
	if not root or not model then
		impactNow = 0
		return
	end
	if root ~= lastRoot or length ~= lastLength then
		-- (which pieces at rest stop it goes by its length, and another shark starts clear of them all)
		BreakLooks.sharkChanged(root ~= lastRoot)
		lastRoot, lastLength = root, length
	end
	-- this step's schools of vehicles, found once for the crash test, the push and the bodies
	local found = VehicleBodies.gather()
	local claims = crash(root, length, volume, dt, 0, found)
	claims = push(root, length, dt, claims, found)
	graze(root, model, length, claims)
	-- (after the crash: a vehicle it has just broken is out of its school, so its body goes before the engine's step)
	VehicleBodies.step(root, length, dt, clock)
end

local function onResult(code: number, id: number, piece: number, _value: number)
	if code == P.BROKE then
		count("DebugBroke")
		BreakLooks.settleHit(id)
	elseif code == P.REJECTED then
		count("DebugBreakRejected")
		BreakLooks.settleHit(id)
	elseif code == P.HUNTER_REFUSED then
		-- (here `id` is the hunter's): it's drawn again
		count("DebugBreakRejected")
		HunterLooks.hide(id, 0)
	elseif code == P.RAM_REFUSED then
		-- (here `id` is the school's and `piece` the vehicle's place in it)
		count("DebugBreakRejected")
		BreakLooks.dropWreck(id, piece)
	elseif code == P.PIECE_EATEN then
		count("DebugPiecesEaten")
		BreakLooks.settleEat(id, piece)
		local thing = BreakLooks.things[id]
		local hook = Breaking.onEaten
		if hook and thing then
			hook(thing.kind, false)
		end
	elseif code == P.PIECE_REFUSED or code == P.TOO_BIG then
		count("DebugPiecesRefused")
		BreakLooks.settleEat(id, piece)
		if code == P.TOO_BIG and os.clock() >= nextTooBig then
			nextTooBig = os.clock() + C.TOO_BIG_COOLDOWN
			Sfx.play("bite.needs")
		end
	elseif code == P.WHOLE then
		count("DebugWholes")
		local kind = C.ORDER[piece]
		if kind then
			Sfx.play("ui.catch")
			local hook = Breaking.onEaten
			if hook then
				hook(kind, true)
			end
		end
	end
end

function Breaking.start()
	BreakLooks.mouth = function(): Vector3?
		local root, _, length = myShark()
		return if root then Growth.mouth(root.CFrame, length) else nil
	end
	-- Someone else's crash, as it happens: its dust and its sound, where it is (BreakLooks calls this from the
	-- server's word of it; your own were shown as you hit).
	BreakLooks.onBroke = function(point: Vector3, kind: string, size: number)
		count("DebugOthersBroke")
		burst(point, kind, size, nil, false)
	end
	-- Where your shark is and how long, for which pieces at rest stop it (Break.restSolid): one stops it only if it
	-- can't eat it, and starts to only once it's clear of it, so nothing it's in pushes it out; grown big enough to
	-- eat it, it stops it no more.
	BreakLooks.shark = function(): (Vector3?, number)
		local root, _, length = myShark()
		if not root then
			return nil, 0
		end
		return root.Position, length
	end
	-- A vehicle your shark would break apart at the speed it's going is left to the crash: its jaws don't take it
	-- first. What flies comes down whole or not at all, so it's left only to a crash that would bring it down.
	Eating.leaves = function(species: string): boolean
		local def = C.WRECKS[species]
		return def ~= nil and impactNow >= (if def.whole then 1 else C.DENT_MIN) * def.tough
	end
	Net.BreakResult.On(onResult)
	-- On the controller's own step, before physics, so a thing that's coming down is out of the shark's way before
	-- the engine stops it there, and with no frame handler of its own; the frame probe times it as part of the
	-- controller's.
	SharkController.beforeStep = Probe.part("Breaking", "SharkController", step)
end

return Breaking
