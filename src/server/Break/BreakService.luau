--!strict
-- Spec: wiki/systems/destruction.md
-- Decides everything broken. Each thing that can break (a Model with a `Break` attribute, see BreakPrefab) gets an
-- id and a record: its box, its pieces, which still stand, which lie loose and how they were knocked off. A client
-- claims "my nose met thing X at server time T, here, going this way this fast"; the server checks the shark could
-- have been there and that fast, works out what that impact does (Break.hit) and tells everyone. A loose piece is
-- eaten by a claim too, judged against where the piece was at the claim's time (Break.pieceAt), and feeds the shark
-- its share of what the thing is worth; a shark that eats every piece of a thing has eaten a whole one. The server
-- never touches the thing's parts: what's broken is data here and each client shows it (BreakLooks). A broken
-- thing is whole again later, once no shark is near.
--
-- A vehicle in a calm school breaks the same way (BreakConfig.WRECKS): a crash that takes a piece off it takes it out
-- of its school and makes it a thing with an id of its own, a wreck, lying where it was hit, its pieces the chunks
-- its build already has. A wreck is gone later, or once nothing of it is left, and its vehicle then comes back to
-- its school as an eaten fish does.

local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Break = require(Shared.Break.Break)
local BreakConfig = require(Shared.Break.BreakConfig)
local BreakProtocol = require(Shared.Break.BreakProtocol)
local CalmSchool = require(Shared.Fish.CalmSchool)
local FishConfig = require(Shared.Fish.FishConfig)
local EatConfig = require(Shared.Eating.EatConfig)
local Growth = require(Shared.Eating.Growth)
local Sections = require(Shared.Eating.Sections)
local SwimStep = require(Shared.Movement.SwimStep)
local Probe = require(Shared.Perf.Probe)
local GrowthService = require(script.Parent.Parent.Eating.GrowthService)
local FishService = require(script.Parent.Parent.Fish.FishService)
local HunterService = require(script.Parent.Parent.Hunters.HunterService)
local SharkService = require(script.Parent.Parent.Movement.SharkService)
local Net = require(script.Parent.Parent.Net.Blink)
local BreakPrefab = require(script.Parent.BreakPrefab)

local C = BreakConfig
local P = BreakProtocol

-- What a wreck was: the school it left and its place there, and where it was when it was hit.
export type Wreck = {
	school: number,
	index: number,
	species: string,
	time: number,
	position: Vector3,
	heading: Vector3,
}

export type Object = {
	id: number,
	kind: string,
	def: BreakConfig.Kind,
	model: Model?, -- a thing's Model; a wreck has none
	wreck: Wreck?, -- set on a wreck
	seedKey: number, -- what its hits' seeds come from: its id, or for a wreck its school and place (Break.wreckKey)
	centre: Vector3, -- its box, sides along the world's axes
	half: Vector3,
	floorY: number, -- the ground under it: the bottom of its box
	pieces: { Break.Piece },
	links: { number }, -- each piece's neighbours, a mask (Break.links, Break.wreckLinks)
	ground: number, -- the pieces the world holds up; 0 for a wreck, or a thing afloat
	count: number,
	partCount: number, -- how many parts it's built from (before any are cut: Kind.fragment)
	full: number, -- the mask with every piece on
	standing: number, -- pieces still on it
	loose: number, -- pieces knocked off and still there to eat
	batchOf: { [number]: Break.Batch }, -- piece → the hit that knocked it off
	eater: { [number]: number }, -- piece → the UserId that ate it
	gain: { [number]: number }, -- piece → the growth fraction it gave
	repairAt: number, -- server time it's next tried for being whole again
	hitAt: number, -- server time of its last hit
	isBroken: boolean, -- in `broken`
}

local BreakService = {}

BreakService.objects = {} :: { [number]: Object }

local objects = BreakService.objects
local broken: { Object } = {}
local nextId = 1
-- Things' ids count up from 1; wrecks take theirs from here up, round and round, skipping any still in use.
local WRECK_IDS = 40000
local nextWreck = WRECK_IDS
local wreckCount = 0
-- Puts a vehicle back in its school later, as an eaten fish comes back (EatService's; BreakService.start is given it).
local respawnLater: (number, number, number) -> () = function(_school: number, _index: number, _now: number) end
local rayParams = RaycastParams.new()
-- What holds a thing up: the world past the thing itself (BreakService.register).
local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Exclude
local rams: { [Player]: Break.Bucket } = {}
local pushes: { [Player]: Break.Bucket } = {}
local bites: { [Player]: Break.Bucket } = {}
-- How many whole things of each kind each player has eaten, this session.
local wholes: { [Player]: { [string]: number } } = {}
local rng = Random.new()
-- The once-a-second look at what's broken, while anything is.
local tending: RBXScriptConnection? = nil
local startTending: () -> ()

local function tell(player: Player, code: number, id: number, piece: number, value: number)
	Net.BreakResult.Fire(player, code, id, piece, value)
end

local function rootOf(player: Player): BasePart?
	local model = SharkService.sharkOf(player)
	local root = model and model.PrimaryPart
	return if root and root.Parent then root else nil
end

local function finite(x: number): boolean
	return x == x and x ~= math.huge and x ~= -math.huge
end

-- Gives a thing its record: its big blocks cut first where its kind says (BreakPrefab.cut), its pieces from its
-- parts (Break.group), each part named by its piece's number so clients find the same pieces; which pieces are
-- joined (Break.links) and which the world holds up (a ray down from each part's middle, past the thing itself, that
-- meets the world within GROUND_GAP of the part's bottom); and the Model its id, floor, joins, held-up pieces and box
-- as attributes, tagged for clients to find.
function BreakService.register(model: Model, kind: string): Object?
	local def = C.KINDS[kind]
	if not def or nextId > WRECK_IDS then
		return nil
	end
	local parts: { BasePart } = {}
	local original = 0
	if def.fragment then
		parts, original = BreakPrefab.cut(model, def.fragment)
	else
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(parts, d)
			end
		end
		original = #parts
	end
	if #parts == 0 then
		return nil
	end
	local centres: { Vector3 } = {}
	local reaches: { number } = {}
	local volumes: { number } = {}
	local low = Vector3.new(math.huge, math.huge, math.huge)
	local high = -low
	for i, part in parts do
		local cf, size = part.CFrame, part.Size
		centres[i] = cf.Position
		reaches[i] = size.Magnitude / 2
		volumes[i] = size.X * size.Y * size.Z
		-- its box in the world, whichever way it's turned
		local reach = Break.extent(cf, size)
		local a, b = cf.Position - reach, cf.Position + reach
		low = Vector3.new(math.min(low.X, a.X), math.min(low.Y, a.Y), math.min(low.Z, a.Z))
		high = Vector3.new(math.max(high.X, b.X), math.max(high.Y, b.Y), math.max(high.Z, b.Z))
	end
	local pieceOf, count = Break.group(centres, def.pieces)
	local frames: { CFrame } = {}
	local sizes: { Vector3 } = {}
	local ground = 0
	-- (from just over the part's top, as a ray finds nothing it starts inside, and a part may be half buried; the map's
	-- other props don't hold anything up)
	local props = model:FindFirstAncestor("Props")
	groundParams.FilterDescendantsInstances = if props then { model, props } else { model }
	for i, part in parts do
		part.Name = tostring(pieceOf[i])
		frames[i] = part.CFrame
		sizes[i] = part.Size
		local up = Break.extent(part.CFrame, part.Size).Y + 0.5
		local from = part.Position + Vector3.new(0, up, 0)
		if workspace:Raycast(from, Vector3.new(0, -(2 * up + C.GROUND_GAP), 0), groundParams) then
			ground = bit32.bor(ground, bit32.lshift(1, pieceOf[i] - 1))
		end
	end
	local links = Break.links(frames, sizes, pieceOf, count, C.LINK_GAP)
	local pieces = Break.pieces(centres, reaches, volumes, pieceOf, count)
	if ground ~= 0 then
		-- a piece the intact thing doesn't join to the ground (a ladder's rung a little off its legs) was held up by
		-- something the rays didn't see: it counts as held up itself, so only what a hit leaves unheld comes down
		local full = Break.full(count)
		ground = bit32.bor(ground, bit32.band(full, bit32.bnot(Break.supported(pieces, links, ground, full))))
	end
	local id = nextId
	nextId += 1
	local object: Object = {
		id = id,
		kind = kind,
		def = def,
		model = model,
		wreck = nil,
		seedKey = id,
		centre = (low + high) / 2,
		half = (high - low) / 2,
		floorY = low.Y,
		pieces = pieces,
		links = links,
		ground = ground,
		count = count,
		partCount = original,
		full = Break.full(count),
		standing = Break.full(count),
		loose = 0,
		batchOf = {},
		eater = {},
		gain = {},
		repairAt = 0,
		hitAt = 0,
		isBroken = false,
	}
	objects[id] = object
	model:SetAttribute("Break", kind)
	model:SetAttribute("BreakId", id)
	model:SetAttribute("BreakFloor", low.Y)
	model:SetAttribute("BreakLinks", Break.encodeLinks(links))
	model:SetAttribute("BreakGround", ground)
	-- its box, so a client knows where it is without reading its parts (BreakLooks: it reads them only when the
	-- thing is first in a shark's way, or first changes)
	model:SetAttribute("BreakCentre", object.centre)
	model:SetAttribute("BreakHalf", object.half)
	-- its parts arrive on a client together, so a client never has half a thing
	pcall(function()
		model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	end)
	CollectionService:AddTag(model, "Breakable")
	return object
end

local function markBroken(object: Object, now: number)
	object.repairAt = now + (if object.wreck then C.WRECK_TIME else C.REPAIR_TIME) + rng:NextNumber() * C.REPAIR_JITTER
	object.hitAt = now
	if not object.isBroken then
		object.isBroken = true
		table.insert(broken, object)
	end
	startTending()
end

-- How far along `way` (its length is how far to look) the world is from `from`, or nil if it isn't that near.
local function worldAhead(from: Vector3, way: Vector3): number?
	local hit = workspace:Raycast(from, way, rayParams)
	return if hit then hit.Distance else nil
end

-- Takes a crash from player's bucket and says how fast it counts as: no faster than the movement check lets this
-- shark go. Nil if the bucket's empty or that's too slow to break anything at all.
local function crashSpeed(player: Player, t: number, speed: number, body: Growth.Body, length: number): number?
	local bucket = rams[player]
	if not bucket then
		bucket = { tokens = C.RAM_BURST, at = t }
		rams[player] = bucket
	end
	if not Break.take(bucket, t, C.RAMS_PER_SECOND, C.RAM_BURST) then
		return nil
	end
	local counted = math.min(speed, SharkService.maxSpeed(player) or 0)
	local swim = SwimStep.stats(length, body.baseLength).swimSpeed
	return if counted >= C.MIN_SPEED * swim then counted else nil
end

-- A hit lands: `off` come off `object`, leaving `standing`, as a batch everyone will have alike (the numbers as the
-- message carries them). Tells everyone, and the claimer how many came off and the share of its speed it keeps.
-- `by` is whose hit it is, a user id; a playtest's hit is nobody's (no player, user 0).
local function knock(
	player: Player?,
	by: number,
	object: Object,
	t: number,
	now: number,
	point: Vector3,
	velocity: Vector3,
	standing: number,
	off: number,
	keep: number
)
	local id = object.id
	-- Its pieces aren't carried through the world: with something in their way, they're knocked off less hard.
	velocity = Break.carried(point, velocity, object.centre, object.half, worldAhead)
	velocity = Vector3.new(Break.f32(velocity.X), Break.f32(velocity.Y), Break.f32(velocity.Z))
	local batch: Break.Batch = { t0 = t, point = point, velocity = velocity, seed = Break.seed(object.seedKey, t) }
	for i = 1, object.count do
		if Break.has(off, i) then
			object.batchOf[i] = batch
			object.eater[i] = nil
			object.gain[i] = nil
		end
	end
	object.standing = standing
	object.loose = bit32.bor(object.loose, off)
	markBroken(object, now)
	Net.Broke.FireAll(id, standing, off, t, point.X, point.Y, point.Z, velocity.X, velocity.Y, velocity.Z, by)
	if player then
		tell(player, P.BROKE, id, Break.count(off), keep)
	end
end

-- A crash: the nose met the thing at `point` at time t, going `way` at `speed`.
local function ram(
	player: Player,
	object: Object,
	t: number,
	now: number,
	point: Vector3,
	way: Vector3,
	speed: number,
	body: Growth.Body,
	length: number
)
	local id = object.id
	local counted = crashSpeed(player, t, speed, body, length)
	local reach = (C.NOSE_RADIUS + C.RAM_TOLERANCE) * length + C.RAM_TOLERANCE_MIN
	if not counted or not (Break.boxGap(point, object.centre, object.half) <= reach) then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	local volume = body.baseMass * (length / body.baseLength) ^ 3
	local standing, off, through, keep = Break.hit(
		object.def,
		object.pieces,
		object.standing,
		Break.impact(volume, counted),
		point,
		way,
		C.TUNNEL_RADIUS * length,
		object.links,
		object.ground
	)
	if off == 0 then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	knock(player, player.UserId, object, t, now, point, way * counted, standing, off, if through then keep else 0)
end

-- An id for a new wreck, or nil if there's none to spare.
local function newWreckId(): number?
	for _ = WRECK_IDS, 65535 do
		nextWreck = if nextWreck >= 65535 then WRECK_IDS + 1 else nextWreck + 1
		if not objects[nextWreck] then
			return nextWreck
		end
	end
	return nil
end

-- A vehicle hit hard enough to lose a piece becomes a wreck: a thing lying where it was (`position`, `heading`, as a
-- message carries them), its pieces its build's chunks. Everyone's told of the wreck, then of the hit. `schoolId` and
-- `index` are where it came from (0 and 0: a hunting sub, which no school takes back), and `leave` takes it out of
-- there once it's sure, before anyone hears of the wreck. False if the hit takes nothing off, or there's no id to
-- spare: the caller says no.
local function wreckFrom(
	player: Player,
	species: string,
	pieces: { Break.Piece },
	position: Vector3,
	heading: Vector3,
	schoolId: number,
	index: number,
	t: number,
	now: number,
	point: Vector3,
	way: Vector3,
	counted: number,
	body: Growth.Body,
	length: number,
	leave: () -> ()
): boolean
	local def = C.WRECKS[species]
	local id = newWreckId()
	if not def or not id then
		return false
	end
	local count = #pieces
	local volume = body.baseMass * (length / body.baseLength) ^ 3
	-- a wreck's chunks are joined where their balls meet, and nothing holds it up: its biggest joined part stays
	local links = Break.wreckLinks(pieces)
	local standing, off, through, keep = Break.hit(
		def,
		pieces,
		Break.full(count),
		Break.impact(volume, counted),
		point,
		way,
		C.TUNNEL_RADIUS * length,
		links,
		0
	)
	if off == 0 then
		return false
	end
	-- The seabed under it, for what sinks.
	local below = workspace:Raycast(position, Vector3.new(0, -C.WRECK_DEPTH, 0), rayParams)
	local floorY = Break.f32(if below then below.Position.Y else position.Y - C.WRECK_DEPTH)
	local centre, half = Break.bounds(pieces)
	local object: Object = {
		id = id,
		kind = species,
		def = def,
		model = nil,
		wreck = {
			school = schoolId,
			index = index,
			species = species,
			time = t,
			position = position,
			heading = heading,
		},
		seedKey = Break.wreckKey(schoolId, index),
		centre = centre,
		half = half,
		floorY = floorY,
		pieces = pieces,
		links = links,
		ground = 0,
		count = count,
		partCount = count,
		full = Break.full(count),
		standing = Break.full(count),
		loose = 0,
		batchOf = {},
		eater = {},
		gain = {},
		repairAt = 0,
		hitAt = 0,
		isBroken = false,
	}
	objects[id] = object
	wreckCount += 1
	leave()
	Net.Wrecked.FireAll(
		id,
		FishConfig.INDEX[species],
		schoolId,
		index,
		t,
		position.X,
		position.Y,
		position.Z,
		heading.X,
		heading.Y,
		heading.Z,
		floorY
	)
	knock(player, player.UserId, object, t, now, point, way * counted, standing, off, if through then keep else 0)
	return true
end

-- A crash into a vehicle in a school: the nose met fish `index` of school `schoolId` at `point` at time t. If it takes
-- a piece off, the vehicle leaves its school and becomes a wreck (wreckFrom).
local function ramFish(
	player: Player,
	schoolId: number,
	index: number,
	t: number,
	now: number,
	point: Vector3,
	way: Vector3,
	speed: number,
	body: Growth.Body,
	length: number
)
	local school = FishService.byId[schoolId]
	local species = if school then school.record.species else ""
	local def = C.WRECKS[species]
	local prey = EatConfig.PREY[species]
	if
		not school
		or not def
		or not prey
		or index < 1
		or index > school.count
		or not CalmSchool.alive(school, index)
		or wreckCount >= C.MAX_WRECKS
	then
		tell(player, P.RAM_REFUSED, schoolId, index, 0)
		return
	end
	local counted = crashSpeed(player, t, speed, body, length)
	if not counted then
		tell(player, P.RAM_REFUSED, schoolId, index, 0)
		return
	end
	local data = Sections.of(species)
	local scale = school.species.length / math.max(data.length, 1e-3)
	local reach = (C.NOSE_RADIUS + C.RAM_TOLERANCE) * length + C.RAM_TOLERANCE_MIN
	-- Its pieces where it was then, if the point is on it; from the numbers a message carries, so every client's
	-- wreck is this one.
	local position, heading = Vector3.zero, Vector3.zAxis
	local function piecesAt(at: Vector3, dir: Vector3): { Break.Piece }?
		position = Vector3.new(Break.f32(at.X), Break.f32(at.Y), Break.f32(at.Z))
		heading = Vector3.new(Break.f32(dir.X), Break.f32(dir.Y), Break.f32(dir.Z))
		-- (the box first, from its chunks where they are: the pieces are made only for a point that's on it)
		local frame = Break.wreckFrame(position, heading)
		local centre, half = Break.chunkBounds(data, frame, scale)
		if not (Break.boxGap(point, centre, half) <= reach) then
			return nil
		end
		return Break.wreckPieces(data, frame, scale, prey.mass)
	end
	local pieces = piecesAt(CalmSchool.fish(school, index, t))
	if not pieces and CalmSchool.scatterReach(school, t) > 0 then
		-- Scattering then: a client that hadn't heard yet saw it where it would have been.
		pieces = piecesAt(CalmSchool.unscattered(school, index, t))
	end
	-- Out of its school, with no eater: nothing bleeds and no shark bites for it.
	local function leave()
		FishService.setAlive(schoolId, index, false, 0)
	end
	if
		not pieces
		or not wreckFrom(
			player,
			species,
			pieces,
			position,
			heading,
			schoolId,
			index,
			t,
			now,
			point,
			way,
			counted,
			body,
			length,
			leave
		)
	then
		tell(player, P.RAM_REFUSED, schoolId, index, 0)
	end
end

-- A crash into a hunting sub: the nose met hunter `hunterId` at `point`, where it was drawn at time t. A vehicle is never
-- bitten (Growth.eatMode's "ram"; the user, 2026-11-13: "Sharks wouldnt be biting vehicles, they'd need speed and
-- heaviness to ram and destroy them"), so this is how a hunting sub is beaten: if the crash takes a piece off, its
-- hunt is over and it's a wreck where it was, as a school's vehicle becomes one, which no school takes back.
local function ramHunter(
	player: Player,
	hunterId: number,
	t: number,
	now: number,
	point: Vector3,
	way: Vector3,
	speed: number,
	body: Growth.Body,
	length: number
)
	local kind, at, forward, kindLength = HunterService.peek(hunterId, t)
	local species = kind or ""
	local prey = EatConfig.PREY[species]
	if
		not at
		or not forward
		or not kindLength
		or not C.WRECKS[species]
		or not prey
		or not FishConfig.SPECIES[species]
		or wreckCount >= C.MAX_WRECKS
	then
		tell(player, P.HUNTER_REFUSED, hunterId, 0, 0)
		return
	end
	local counted = crashSpeed(player, t, speed, body, length)
	if not counted then
		tell(player, P.HUNTER_REFUSED, hunterId, 0, 0)
		return
	end
	-- Its pieces where it was then, if the point is on them, from the numbers a message carries, at the size a wreck
	-- of its species is drawn (a hunting sub is its school's species' length).
	local data = Sections.of(species)
	local scale = FishConfig.SPECIES[species].length / math.max(data.length, 1e-3)
	local position = Vector3.new(Break.f32(at.X), Break.f32(at.Y), Break.f32(at.Z))
	local heading = Vector3.new(Break.f32(forward.X), Break.f32(forward.Y), Break.f32(forward.Z))
	local pieces = Break.wreckPieces(data, Break.wreckFrame(position, heading), scale, prey.mass)
	local centre, half = Break.bounds(pieces)
	local reach = (C.NOSE_RADIUS + C.RAM_TOLERANCE) * length + C.RAM_TOLERANCE_MIN + C.HUNTER_RAM_TOLERANCE * kindLength
	local function leave()
		HunterService.remove(hunterId)
	end
	if
		not (Break.boxGap(point, centre, half) <= reach)
		or not wreckFrom(
			player,
			species,
			pieces,
			position,
			heading,
			0,
			0,
			t,
			now,
			point,
			way,
			counted,
			body,
			length,
			leave
		)
	then
		tell(player, P.HUNTER_REFUSED, hunterId, 0, 0)
	end
end

-- A push: the shark is against fish `index` of school `schoolId`, a vehicle, at `point`, wanting to go `way` at
-- `speed`, and not breaking it. The vehicle is shoved off its course that way, by the shark's share of the two's
-- weight, level if it rides the surface, and never into the world: with something in its way it's shoved only as
-- far as there's room. Everyone's told by the school's own message (FishService.push). Nothing's answered: the
-- client shows the shove when everyone does.
local function pushFish(
	player: Player,
	schoolId: number,
	index: number,
	now: number,
	point: Vector3,
	way: Vector3,
	speed: number,
	body: Growth.Body,
	length: number
)
	local school = FishService.byId[schoolId]
	local species = if school then school.record.species else ""
	local prey = EatConfig.PREY[species]
	if
		not school
		or not C.WRECKS[species]
		or not prey
		or index < 1
		or index > school.count
		or not CalmSchool.alive(school, index)
	then
		return
	end
	local bucket = pushes[player]
	if not bucket then
		bucket = { tokens = C.PUSH_BURST, at = now }
		pushes[player] = bucket
	end
	local counted = math.min(speed, SharkService.maxSpeed(player) or 0)
	if counted < C.PUSH_MIN or not Break.take(bucket, now, C.PUSHES_PER_SECOND, C.PUSH_BURST) then
		return
	end
	-- Where it is now: the shark has to be against it.
	local position, heading = CalmSchool.fish(school, index, now)
	local data = Sections.of(species)
	local scale = school.species.length / math.max(data.length, 1e-3)
	-- (its chunks' box, from where they are: a push is claimed up to six times a second, and needs no pieces made)
	local centre, half = Break.chunkBounds(data, Break.wreckFrame(position, heading), scale)
	local reach = (C.NOSE_RADIUS + C.RAM_TOLERANCE) * length + C.RAM_TOLERANCE_MIN
	if not (Break.boxGap(point, centre, half) <= reach) then
		return
	end
	local volume = body.baseMass * (length / body.baseLength) ^ 3
	local share = math.max(volume / (volume + prey.mass), C.PUSH_SHARE_MIN)
	local shove = way * math.min(counted * share, C.PUSH_MAX)
	if school.flat then
		shove = Vector3.new(shove.X, 0, shove.Z)
	end
	if shove.Magnitude < 1e-3 then
		return
	end
	-- (never into the world: FishService.push shortens it by what's in its way)
	FishService.push(schoolId, index, now, shove)
end

-- A wreck is gone: forgotten here and on every client. With `back`, its vehicle comes back to its school later.
local function removeWreck(object: Object, now: number, back: boolean)
	local wreck = object.wreck
	if not wreck or objects[object.id] ~= object then
		return
	end
	objects[object.id] = nil
	wreckCount -= 1
	object.isBroken = false
	local at = table.find(broken, object)
	if at then
		broken[at] = broken[#broken]
		broken[#broken] = nil
	end
	Net.WreckGone.FireAll(object.id)
	if back and wreck.school ~= 0 then -- (a hunting sub's comes back to no school)
		respawnLater(wreck.school, wreck.index, now)
	end
end

-- A loose piece eaten: the shark's root was at `at` facing `look` at time t.
local function eat(player: Player, object: Object, i: number, t: number, at: Vector3, look: Vector3, length: number)
	local id = object.id
	local batch = object.batchOf[i]
	if
		i < 1
		or i > object.count
		or not Break.has(object.loose, i)
		or not batch
		or t < batch.t0 + C.PIECE_GRACE
		or t > batch.t0 + Break.pieceTime(object.pieces[i])
	then
		tell(player, P.PIECE_REFUSED, id, i, 0)
		return
	end
	local piece = object.pieces[i]
	if not Break.fits(piece.size, length) then
		tell(player, P.TOO_BIG, id, i, 0)
		return
	end
	local bucket = bites[player]
	if not bucket then
		bucket = { tokens = C.PIECE_BURST, at = t }
		bites[player] = bucket
	end
	if not Break.take(bucket, t, C.PIECES_PER_SECOND, C.PIECE_BURST) then
		tell(player, P.PIECE_REFUSED, id, i, 0)
		return
	end
	local mouth = Growth.mouth(CFrame.lookAlong(at, look), length)
	local where = Break.pieceAt(batch, i, piece, object.def.float, object.floorY, t)
	if
		not Growth.reachesSphere(
			mouth,
			look,
			length,
			where,
			C.PIECE_SPHERE * piece.radius,
			C.PIECE_REACH + EatConfig.TOLERANCE,
			EatConfig.SERVER_CONE
		)
	then
		tell(player, P.PIECE_REFUSED, id, i, 0)
		return
	end
	object.loose = bit32.replace(object.loose, 0, i - 1)
	object.eater[i] = player.UserId
	local gained = GrowthService.swallow(player, object.def.food * piece.share)
	object.gain[i] = gained
	Net.PiecesGone.FireAll(id, object.loose, player.UserId)
	tell(player, P.PIECE_EATEN, id, i, gained)
	-- Every piece of it down this one shark: it has eaten a whole one.
	if object.standing == 0 and object.loose == 0 then
		local total = 0
		for k = 1, object.count do
			if object.eater[k] ~= player.UserId then
				return
			end
			total += object.gain[k] or 0
		end
		local mine = wholes[player]
		if not mine then
			mine = {}
			wholes[player] = mine
		end
		mine[object.kind] = (mine[object.kind] or 0) + 1
		tell(player, P.WHOLE, id, C.INDEX[object.kind], total)
	end
end

-- A claim, decoded by Blink once NetGuard has passed its packet: the kind, thing, piece and way are whole numbers in
-- range by then, but the time, the point and the speed may still not be finite.
local function onClaim(
	player: Player,
	kind: number,
	id: number,
	piece: number,
	claimed: number,
	x: number,
	y: number,
	z: number,
	wayX: number,
	wayY: number,
	wayZ: number,
	speed: number
)
	if not finite(claimed) or not finite(x) or not finite(y) or not finite(z) or not finite(speed) then
		return
	end
	local refused = if kind == P.EAT
		then P.PIECE_REFUSED
		elseif kind == P.RAM_FISH then P.RAM_REFUSED
		elseif kind == P.RAM_HUNTER then P.HUNTER_REFUSED
		else P.REJECTED
	local now = workspace:GetServerTimeNow()
	local t = math.min(claimed, now)
	local root = rootOf(player)
	local top = SharkService.maxSpeed(player)
	local body, _, length = GrowthService.get(player)
	local way = Break.unway(wayX, wayY, wayZ)
	local point = Vector3.new(x, y, z)
	-- The claim could be true (D7): not too old, and no further from where the server has the shark than its top
	-- speed covers in that time.
	if
		not root
		or not top
		or not body
		or not way
		or now - t > EatConfig.CLAIM_MAX_AGE
		or not ((point - root.Position).Magnitude <= top * EatConfig.CLAIM_MAX_AGE + length)
	then
		if kind ~= P.PUSH then -- (a push isn't answered: its `id` is a school's, not a thing's)
			tell(player, refused, id, piece, 0)
		end
		return
	end
	if kind == P.RAM_FISH then
		ramFish(player, id, piece, t, now, point, way, speed, body, length)
		return
	elseif kind == P.RAM_HUNTER then
		ramHunter(player, id, t, now, point, way, speed, body, length)
		return
	elseif kind == P.PUSH then
		pushFish(player, id, piece, now, point, way, speed, body, length)
		return
	end
	local object = objects[id]
	if not object then
		tell(player, refused, id, piece, 0)
	elseif kind == P.RAM then
		ram(player, object, t, now, point, way, speed, body, length)
	elseif kind == P.EAT then
		eat(player, object, piece, t, point, way, length)
	end
end

-- Tells one player what's broken, as it joins: each broken thing's standing pieces, and each hit's pieces still
-- loose, as that hit knocked them off.
local function sync(player: Player)
	for _, object in broken do
		local wreck = object.wreck
		if wreck then
			local p, h = wreck.position, wreck.heading
			Net.Wrecked.Fire(
				player,
				object.id,
				FishConfig.INDEX[wreck.species],
				wreck.school,
				wreck.index,
				wreck.time,
				p.X,
				p.Y,
				p.Z,
				h.X,
				h.Y,
				h.Z,
				object.floorY
			)
		end
		local sent = 0
		for i = 1, object.count do
			local batch = object.batchOf[i]
			if not batch or not Break.has(object.loose, i) or Break.has(sent, i) then
				continue
			end
			local mask = 0
			for k = i, object.count do
				if object.batchOf[k] == batch and Break.has(object.loose, k) then
					mask = bit32.replace(mask, 1, k - 1)
				end
			end
			sent = bit32.bor(sent, mask)
			local p, v = batch.point, batch.velocity
			Net.Broke.Fire(player, object.id, object.standing, mask, batch.t0, p.X, p.Y, p.Z, v.X, v.Y, v.Z, 0)
		end
		if sent == 0 then
			Net.Broke.Fire(player, object.id, object.standing, 0, 0, 0, 0, 0, 0, 0, 0, 0)
		end
	end
end

-- Whether no shark is within REPAIR_CLEAR studs of an object's box.
local function clearOf(object: Object): boolean
	local reach = C.REPAIR_CLEAR + object.half.Magnitude
	for _, player in Players:GetPlayers() do
		local root = rootOf(player)
		if root and (root.Position - object.centre).Magnitude < reach then
			return false
		end
	end
	return true
end

-- Once a second: loose pieces past their time are gone (Break.pieceTime); broken things whose time has come are whole
-- again if no shark is near; and a wreck whose time has come, with no shark near or WRECK_MOST after its last hit,
-- or with nothing left of it, is gone.
local function tend(now: number)
	local k = 1
	while k <= #broken do
		local object = broken[k]
		for i = 1, object.count do
			local batch = object.batchOf[i]
			if Break.has(object.loose, i) and batch and now > batch.t0 + Break.pieceTime(object.pieces[i]) then
				object.loose = bit32.replace(object.loose, 0, i - 1)
			end
		end
		local nothingLeft = object.wreck ~= nil and object.standing == 0 and object.loose == 0
		if now < object.repairAt and not nothingLeft then
			k += 1
			continue
		end
		-- (a shark near holds a thing broken and a wreck where it is, but a wreck only for so long)
		local overdue = object.wreck ~= nil and now > object.hitAt + C.WRECK_MOST
		if not nothingLeft and not overdue and not clearOf(object) then
			object.repairAt = now + C.REPAIR_RETRY
			k += 1
			continue
		end
		if object.wreck then
			removeWreck(object, now, true) -- (takes it out of `broken`: the next one is at k now)
			continue
		end
		object.standing = object.full
		object.loose = 0
		table.clear(object.batchOf)
		table.clear(object.eater)
		table.clear(object.gain)
		object.isBroken = false
		broken[k] = broken[#broken]
		broken[#broken] = nil
		Net.Broke.FireAll(object.id, object.full, 0, now, 0, 0, 0, 0, 0, 0, 0)
	end
end

-- Looks at what's broken once a second, for as long as anything is: with nothing broken the server does nothing
-- here at all.
function startTending()
	if tending then
		return
	end
	local elapsed = 0
	tending = Probe.connect(RunService.Heartbeat, "BreakService", function(dt)
		elapsed += dt
		if elapsed < 1 then
			return
		end
		elapsed = 0
		tend(workspace:GetServerTimeNow())
		if #broken == 0 and tending then
			tending:Disconnect()
			tending = nil
		end
	end)
end

-- For playtests, which can't reach this module (EatService's DevEatQuery has the why): ServerStorage.DevBreakQuery,
-- a folder that answers attributes. Set its Ask to a JSON object with an id, and its Answer becomes one with that id.
--   { action = "nearest", at = { x, y, z }, kind?, run? }  → the nearest whole thing (of that kind): { thing, kind,
--                                                        centre, half, floor, count, tough, aim (its first piece's
--                                                        middle) }. With `run`, only one a shark can swim north at
--                                                        from that many studs south of it, level with its middle,
--                                                        with nothing else of the world in the way.
--   { action = "state", thing }                      → { standing, loose, count, pieces = { { i, x, y, z,
--                                                        size, share } for each loose piece, where it is now } }
--   { action = "wholes", userId }                    → { wholes = { kind = n } }
--   { action = "wrecks" }                            → { wrecks = { { thing, kind, school, index, standing, loose,
--                                                        count, centre } for each wreck } }
--   { action = "repair" }                            → every broken thing is whole again now, and every wreck
--                                                        gone with its vehicle back in its school
--   { action = "knock", thing }                      → a hard hit on that thing's first piece by nobody here (user
--                                                        0), as another player's would arrive: { off, standing }
local function startQuery()
	local function answer(ask: any): { [string]: any }
		local now = workspace:GetServerTimeNow()
		if ask.action == "nearest" then
			local at = Vector3.new(ask.at[1], ask.at[2], ask.at[3])
			local best: Object? = nil
			local bestGap = math.huge
			local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Include
			params.FilterDescendantsInstances = if world then { world } else {}
			for _, object in objects do
				local model = object.model
				if not model or object.standing ~= object.full or (ask.kind and object.kind ~= ask.kind) then
					continue
				end
				local gap = (object.centre - at).Magnitude
				if gap >= bestGap then
					continue
				end
				if type(ask.run) == "number" then
					local from = object.centre + Vector3.new(0, 0, object.half.Z + ask.run)
					local hit = workspace:Spherecast(from, 2, Vector3.new(0, 0, -ask.run - object.half.Z), params)
					if hit and not hit.Instance:IsDescendantOf(model) then
						continue
					end
				end
				best, bestGap = object, gap
			end
			if not best then
				return {}
			end
			return {
				thing = best.id,
				kind = best.kind,
				centre = { best.centre.X, best.centre.Y, best.centre.Z },
				half = { best.half.X, best.half.Y, best.half.Z },
				floor = best.floorY,
				count = best.count,
				tough = best.def.tough,
				aim = { best.pieces[1].centre.X, best.pieces[1].centre.Y, best.pieces[1].centre.Z },
			}
		elseif ask.action == "state" then
			local object = objects[ask.thing]
			if not object then
				return {}
			end
			local pieces = {}
			for i = 1, object.count do
				local batch = object.batchOf[i]
				if Break.has(object.loose, i) and batch then
					local piece = object.pieces[i]
					local where = Break.pieceAt(batch, i, piece, object.def.float, object.floorY, now)
					table.insert(
						pieces,
						{ i = i, x = where.X, y = where.Y, z = where.Z, size = piece.size, share = piece.share }
					)
				end
			end
			return {
				standing = object.standing,
				loose = object.loose,
				count = object.count,
				pieces = pieces,
			}
		elseif ask.action == "wholes" then
			local player = Players:GetPlayerByUserId(ask.userId)
			return { wholes = (player and wholes[player]) or {} }
		elseif ask.action == "wrecks" then
			local list = {}
			for _, object in broken do
				local wreck = object.wreck
				if wreck then
					table.insert(list, {
						thing = object.id,
						kind = object.kind,
						school = wreck.school,
						index = wreck.index,
						standing = object.standing,
						loose = object.loose,
						count = object.count,
						centre = { object.centre.X, object.centre.Y, object.centre.Z },
					})
				end
			end
			return { wrecks = list }
		elseif ask.action == "pushed" then
			-- how far fish `index` of school `school` is shoved off its place now, and how fast that's changing
			local school = FishService.byId[ask.school]
			if not school then
				return {}
			end
			local off, moving = CalmSchool.pushed(school, ask.index, now)
			return { off = { off.X, off.Y, off.Z }, far = off.Magnitude, speed = moving.Magnitude }
		elseif ask.action == "knock" then
			-- what every client is told of another player's crash, with no other player: the thing's own rules
			-- decide what comes off (Break.hit), at twice what it takes, going north
			local object = objects[ask.thing]
			if not object or object.standing == 0 then
				return {}
			end
			local point = object.pieces[1].centre
			local way = -Vector3.zAxis
			local standing, off = Break.hit(
				object.def,
				object.pieces,
				object.standing,
				2 * object.def.tough,
				point,
				way,
				C.TUNNEL_RADIUS * 8,
				object.links,
				object.ground
			)
			if off == 0 then
				return {}
			end
			knock(nil, 0, object, now, now, point, way * 20, standing, off, 0)
			return { off = off, standing = standing }
		elseif ask.action == "repair" then
			-- (no shark is asked: a playtest wants it now)
			local list = table.clone(broken)
			for _, object in list do
				local wreck = object.wreck
				if wreck then
					-- a wreck is gone, and its vehicle back in its school at once
					removeWreck(object, now, false)
					if wreck.school ~= 0 then
						FishService.setAlive(wreck.school, wreck.index, true, 0)
					end
					continue
				end
				object.standing = object.full
				object.loose = 0
				table.clear(object.batchOf)
				table.clear(object.eater)
				table.clear(object.gain)
				object.isBroken = false
				Net.Broke.FireAll(object.id, object.full, 0, now, 0, 0, 0, 0, 0, 0, 0)
			end
			table.clear(broken)
			return { repaired = #list }
		end
		return {}
	end
	local query = Instance.new("Folder")
	query.Name = "DevBreakQuery"
	query:GetAttributeChangedSignal("Ask"):Connect(function()
		local ask = HttpService:JSONDecode(query:GetAttribute("Ask") :: string)
		local reply = answer(ask)
		reply.id = ask.id
		query:SetAttribute("Answer", HttpService:JSONEncode(reply))
	end)
	query.Parent = game:GetService("ServerStorage")
end

-- Starts breaking. `respawn(school, index, now)` puts a vehicle back in its school later, once its wreck is gone
-- (EatService.respawnLater: as an eaten fish comes back).
function BreakService.start(respawn: ((number, number, number) -> ())?)
	if respawn then
		respawnLater = respawn
	end
	-- Everything in the world built to break: the map's props, gathered into Models first, or the dev world's.
	local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = if world then { world } else {}
	local adopted, byOrder, registered, odd = 0, 0, 0, 0
	if world then
		adopted, byOrder = BreakPrefab.adopt(world)
		for _, d in world:GetDescendants() do
			if d:IsA("Model") then
				local kind = d:GetAttribute("Break")
				local object = if type(kind) == "string" then BreakService.register(d, kind) else nil
				if object then
					registered += 1
					-- A kind always built from so many parts, with another number, or a prop far wider than its kind
					-- is built: the gathering went wrong there (parts of several props in one thing).
					local parts, link = object.def.parts, object.def.link
					local wide = (parts or link)
						and math.max(object.half.X, object.half.Z) > 2 * (link or C.PROP_SPREAD)
					if (parts and object.partCount ~= parts) or wide then
						odd += 1
					end
				end
			end
		end
	end
	-- For the output, and for playtests to read: how many things break, how many of them were gathered from loose
	-- parts, how many of those don't have their kind's number of parts or are far too wide, and how many had to be
	-- told by the order of their folder's children (their parts carry no `Prop`: BreakPrefab).
	print(string.format("BREAK|things=%d|adopted=%d|odd=%d|byOrder=%d", registered, adopted, odd, byOrder))
	if odd > 0 then
		warn(
			string.format(
				"Break: %d of the map's props were gathered wrongly, from parts of more than one prop. Tag the map's parts "
					.. "(prototypes/map/tools/tag_props.py): this place hands them over in another order than they were built in.",
				odd
			)
		)
	end

	Net.BreakClaim.On(Probe.handler("BreakClaims", onClaim))

	-- The spawner cleared every school: their wrecks go too, and nothing comes back.
	FishService.onCleared(function()
		local now = workspace:GetServerTimeNow()
		for _, object in table.clone(broken) do
			if object.wreck then
				removeWreck(object, now, false)
			end
		end
	end)

	Players.PlayerAdded:Connect(sync)
	Players.PlayerRemoving:Connect(function(player)
		rams[player] = nil
		pushes[player] = nil
		bites[player] = nil
		wholes[player] = nil
	end)

	if RunService:IsStudio() then
		startQuery()
	end
end

return BreakService
