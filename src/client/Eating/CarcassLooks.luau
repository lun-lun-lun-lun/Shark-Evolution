--!strict
-- Spec: wiki/systems/sections-and-skeletons.md (Drawing)
-- Draws every creature a shark has bitten. Each draws from its parts mesh (FishLooks.takeRig: one skinned mesh per species,
-- its skin torn into chunks, each on a bone, over a skeleton on a chain of ring bones), and a chunk that's gone has its bone
-- moved far out of sight, since Roblox's bones can't scale. So a carcass is one draw call, however many chunks it has.
-- Species with no parts mesh yet draw their rigid fish mesh whole; a person is a pooled avatar losing limbs (AvatarLimbs). At
-- most CARCASS_MAX_DRAWN are drawn, nearest first; none are drawn past CARCASS_RADIUS. Where each one is comes from its record
-- and the clock, or from the jaws holding it (Tug), so nothing's sent per frame. In the jaws it struggles and its holder
-- thrashes; a chunk coming off stays in the jaws a moment as the rest is thrown; and bone with nothing holding it falls away
-- on its own (Sections.pieces) and is gone. Cosmetic only: the server decides what comes off.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local EatProtocol = require(Shared:WaitForChild("Eating"):WaitForChild("EatProtocol"))
local Growth = require(Shared:WaitForChild("Eating"):WaitForChild("Growth"))
local Sections = require(Shared:WaitForChild("Eating"):WaitForChild("Sections"))
local Tug = require(Shared:WaitForChild("Eating"):WaitForChild("Tug"))
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local SwimConfig = require(Shared:WaitForChild("Swim"):WaitForChild("SwimConfig"))
local Client = script.Parent.Parent
local FishLooks = require(Client:WaitForChild("Fish"):WaitForChild("FishLooks"))
local HunterLooks = require(Client:WaitForChild("Hunters"):WaitForChild("HunterLooks"))
local PeopleLooks = require(Client:WaitForChild("People"):WaitForChild("PeopleLooks"))
local SharkLooks = require(Client:WaitForChild("Look"):WaitForChild("SharkLooks"))
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local Net = require(Client:WaitForChild("Net"):WaitForChild("Blink"))
local Sfx = require(Client:WaitForChild("Sfx"):WaitForChild("Sfx"))
local EatSounds = require(Client:WaitForChild("Sfx"):WaitForChild("EatSounds"))
local AvatarLimbs = require(script.Parent:WaitForChild("AvatarLimbs"))
local EatEffects = require(script.Parent:WaitForChild("EatEffects"))
local Quality = require(Client:WaitForChild("Quality"))

local C = EatConfig
local P = EatProtocol

local CarcassLooks = {}

local TAU = 2 * math.pi
local CHUNK_PARKED = CFrame.new(0, -C.CARCASS_FAR, 0)
local RING_PARKED = CFrame.new(0, -C.RING_FAR, 0)

-- A chunk coming away: it flies to the mouth that took it, or just up and away, and is gone.
type Rip = { bone: Bone, ring: number, born: number, biter: number }

-- A stretch of a creature falling on its own, world space.
type Piece = {
	at: CFrame, -- where its first ring is
	spinAt: CFrame, -- its middle, from there: it tumbles about that
	spinFrom: CFrame, -- and back
	velocity: Vector3,
	axis: Vector3,
	rate: number,
	sink: number,
	floor: number,
	ends: number, -- os.clock() it's gone
	gone: boolean,
}
type Loose = { piece: Piece, offset: CFrame } -- a ring on a piece, and where it is from the piece's first ring
type FallingBone = { bone: Bone, ring: number, piece: Piece } -- what had a bone of its own, falling (SectionData's `loose`)

export type Entry = {
	record: Tug.Record,
	charging: boolean?, -- turned on a shark and charging it (for its sound)
	data: Sections.Data,
	species: string,
	prey: EatConfig.Prey?,
	length: number,
	avatar: boolean,
	flat: boolean,
	floor: number,
	frame: CFrame,
	placed: boolean,
	velocity: Vector3,
	heading: Vector3,
	side: number, -- which way it lies across the jaws
	claimed: boolean, -- your shark has just bitten it, and it's drawn in your jaws until the server answers
	biter: number, -- the UserId that last had hold of it
	-- What draws it, while it's drawn:
	rig: FishLooks.PartRig?,
	model: Model?,
	part: BasePart?,
	rigid: BasePart?,
	bones: { [string]: Bone },
	offset: CFrame,
	shown: number, -- the mask it's drawn with
	shownDead: boolean,
	fresh: boolean, -- just acquired: what's gone already is simply gone, with no show
	skullOut: boolean,
	rips: { Rip },
	pose: { [number]: CFrame }, -- each ring's pose in the part's space now, by its place in data.rings
	loose: { [number]: Loose }, -- rings no longer on the body, the same way
	pieces: { Piece },
	freed: { [number]: boolean }, -- which of the data's `loose` have had what held them bitten off
	fallingBones: { FallingBone },
	straight: boolean, -- its rings are all at rest
	limbs: AvatarLimbs.State?,
	person: PeopleLooks.Borrowed?,
	phase: number,
	wave: number, -- where the wave down its rings has got to, how big it is and how fast
	waveDeg: number,
	waveHz: number,
	waveLag: number, -- how far behind each ring is the one in front, radians: a swimming S, or a struggle's curl
	clock: number, -- its rates, by its size
	spinTime: number, -- seconds a throw tumbles it
	struck: number, -- os.clock() a chunk last came off
	bleedAt: number,
	spurtAt: number,
	wound: Vector3, -- where it last lost something, in its own frame
	bones_until: number?, -- only its bones are left, falling, until this clock
	-- The spot bitten on it (record.bite) as its body bends: how far that's moved from where it is unbent, and how fast it's
	-- swinging, both in its own frame; and the ring that spot is on, for the bite it was found for.
	swing: Vector3,
	swingVel: Vector3,
	biteRing: number,
	biteFor: Vector3,
	towFrame: CFrame?, -- towing a shark: where its path has it, before it's drawn pivoting to keep the bite in the jaws
	-- For update: studs from the camera this frame (what the nearest are drawn by); whether it's far off and looked at
	-- only now and then (DOZE_*), the seconds gone by since it last was, and how hard its holder was thrashing then.
	gap: number,
	dozing: boolean,
	slept: number,
	thrashShare: number,
}

local entries: { [number]: Entry } = {}
local predicted: Entry? = nil
local folder: Folder
local me = Players.LocalPlayer.UserId
local sharks: Folder? = nil
local sharkOf: { [number]: Model } = {}
local sharkSweepAt = 0
local list: { Entry } = {}
local flyers: { { part: BasePart, from: CFrame, born: number, to: () -> Vector3 } } = {}
local rng = Random.new()
local floorParams = RaycastParams.new()
floorParams.FilterType = Enum.RaycastFilterType.Include
local floorWorld: Instance? = nil

-- Every bitten creature in the server has a record here, wherever it is. One far past where it could be drawn, that
-- isn't drawn and that this player has no hold of, is looked at only every DOZE_EVERY frames, with the time gone by
-- since: where it is, whether it's come into range. All of them on the same frame: where each is takes the sea's
-- height at that moment (Tug.pathAt), which costs most the first time it's asked for a moment, so nine looked at in
-- turn cost over twice what nine looked at together do (ree, 2026-11-21). "Far past" is DOZE_MARGIN studs beyond its
-- draw radius (CARCASS_RADIUS 400 at the least) from both the camera and your own shark, so at least 500 studs from
-- your mouth at its last look. A bite reaches under 100, and the two close by under 320 studs a second (the fastest
-- shark through a speed ring, 256, and what flees it), so even at ten frames a second there's a look, and one every
-- frame from then on, while it's still 180 studs off: what Eating aims at is never one of these. What has hold of it
-- still thrashes every frame.
local DOZE_EVERY = C.DOZE_EVERY
local DOZE_MARGIN = C.DOZE_MARGIN
local frames = 0 -- update's own count of frames

local function number(model: Instance, name: string, default: number): number
	local value = model:GetAttribute(name)
	return if type(value) == "number" then value else default
end

-- A shark's Length and Volume attributes, read once a frame however many creatures it has hold of and however many
-- ask (each read is a call into the engine; update asked twice a held creature a frame).
local sizeFrame: { [number]: number } = {}
local sizeLength: { [number]: number } = {}
local sizeVolume: { [number]: number } = {}
local function sizeOf(userId: number, model: Model): (number, number)
	if sizeFrame[userId] ~= frames then
		sizeFrame[userId] = frames
		sizeLength[userId] = number(model, "Length", 7.9)
		sizeVolume[userId] = number(model, "Volume", 11.5)
	end
	return sizeLength[userId], sizeVolume[userId]
end

-- The shark a UserId owns.
local function sharkFor(userId: number): Model?
	local known = sharkOf[userId]
	if known and known.Parent then
		return known
	end
	sharkOf[userId] = nil
	if sharks then
		for _, child in sharks:GetChildren() do
			if child:IsA("Model") and child:GetAttribute("OwnerUserId") == userId then
				sharkOf[userId] = child
				return child
			end
		end
	end
	return nil
end

CarcassLooks.sharkOf = sharkFor

-- Where a shark's mouth is now, its frame and its size.
local function mouthOf(userId: number): (Vector3?, CFrame?, number, number)
	local model = sharkFor(userId)
	local root = model and model:FindFirstChild("Root")
	if not model or not root or not root:IsA("BasePart") then
		return nil, nil, 0, 0
	end
	local length, volume = sizeOf(userId, model)
	local frame = root.CFrame
	return Growth.mouth(frame, length), frame, length, volume
end

-- Where a shark's jaws are as drawn, whipping about, or by its physics if it isn't swimming here.
local function jawsOf(userId: number): Vector3?
	local model = sharkFor(userId)
	if model then
		local jaw = SharkLooks.jaws(model)
		if jaw then
			return jaw
		end
	end
	return (mouthOf(userId))
end

local function hasFlag(r: Tug.Record, flag: number): boolean
	return bit32.band(r.flags, flag) ~= 0
end

-- The shark whose jaws it hangs from, or 0.
local function holderOf(e: Entry): number
	if e.claimed then
		return me
	end
	local r = e.record
	return if hasFlag(r, P.FLAG_HELD) then r.holder else 0
end

local function floorUnder(p: Vector3): number
	local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	if not world then
		return -math.huge
	end
	if world ~= floorWorld then
		floorWorld = world
		floorParams.FilterDescendantsInstances = { world }
	end
	local hit = workspace:Raycast(p, Vector3.new(0, -3000, 0), floorParams)
	return if hit then hit.Position.Y else -math.huge
end

-- Takes what draws a creature.
local function acquire(e: Entry)
	if e.avatar then
		local record = e.record
		local person = PeopleLooks.borrow(record.seed, record.school, record.index, e.species)
		if person then
			e.person = person
			e.model = person.model
			e.limbs = AvatarLimbs.attach(person.model)
			e.shown = 0xFFFFFFFF
		end
		return
	end
	local rig = FishLooks.takeRig(e.species)
	if not rig then
		e.rigid = FishLooks.borrow(e.species)
		return
	end
	e.rig, e.model, e.part, e.bones = rig, rig.model, rig.part, rig.bones
	e.offset = rig.offset
	-- Tinted as it was in its school, so a bite doesn't change its colour.
	FishLooks.tint(rig.part, e.record.school, e.record.index)
	e.shown = 0xFFFFFFFF
	e.fresh = true
	e.skullOut = false
	e.straight = false
	e.rips = {}
	e.pieces = {}
	e.loose = {}
	e.freed = {}
	e.fallingBones = {}
	e.pose = {}
	for j, bone in rig.rings do
		e.pose[rig.ringIndex[j]] = rig.rest[bone.Name]
	end
end

local function giveBack(e: Entry)
	if e.person then
		if e.limbs then
			AvatarLimbs.restore(e.limbs)
		end
		PeopleLooks.giveBack(e.person)
		e.person, e.limbs, e.model = nil, nil, nil
		return
	end
	if e.rigid then
		FishLooks.giveBack(e.species, e.rigid)
		e.rigid = nil
	end
	if e.rig then
		FishLooks.giveRig(e.rig)
		e.rig, e.model, e.part = nil, nil, nil
		e.bones = {}
	end
end

local function newEntry(record: Tug.Record): Entry
	local species = FishConfig.SPECIES[record.species]
	local prey = C.PREY[record.species]
	local avatar = species ~= nil and species.draw == "avatar"
	local length = if species then species.length else 5
	local size = SwimConfig.SIZE
	return {
		record = record,
		data = Sections.of(record.species, avatar),
		species = record.species,
		prey = prey,
		length = length,
		avatar = avatar,
		flat = species ~= nil
			and (species.habitat == "surface" or species.habitat == "air" or species.habitat == "beach"),
		floor = -math.huge,
		frame = CFrame.lookAt(record.pos, record.pos + record.dir),
		placed = false,
		velocity = Vector3.zero,
		heading = record.dir,
		side = if record.seed % 2 == 0 then 1 else -1,
		claimed = false,
		biter = record.holder,
		bones = {},
		offset = CFrame.identity,
		shown = 0xFFFFFFFF,
		shownDead = false,
		fresh = true,
		skullOut = false,
		rips = {},
		pose = {},
		loose = {},
		pieces = {},
		freed = {},
		fallingBones = {},
		straight = false,
		phase = (record.seed % 628) / 100,
		wave = (record.seed % 628) / 100,
		waveDeg = C.BEND_SWIM_DEG,
		waveHz = C.BEND_SWIM_HZ,
		waveLag = C.WAVE_LAG,
		clock = math.clamp((length / size.REF) ^ size.EXPONENT, size.MIN, size.MAX),
		spinTime = C.THROW_SPIN_TIME * (math.max(length, 1) / size.REF) ^ 0.25,
		struck = -math.huge,
		bleedAt = 0,
		spurtAt = 0,
		wound = record.bite,
		swing = Vector3.zero,
		swingVel = Vector3.zero,
		biteRing = 0,
		biteFor = Vector3.new(math.huge, 0, 0),
		towFrame = nil,
		gap = 0,
		dozing = false,
		slept = 0,
		thrashShare = 1,
	}
end

-- A chunk's bone goes: it flies off first, to the mouth of what bit it or just up and away.
local function rip(e: Entry, chunk: number, clock: number)
	local c = e.data.chunks[chunk]
	if not c then
		return
	end
	local bone = e.bones[c.bone]
	if bone then
		table.insert(e.rips, { bone = bone, ring = c.ring, born = clock, biter = e.biter })
	end
	local centre = c.centre
	e.wound = Vector3.new(centre[1], centre[2], centre[3])
end

-- A piece starting to fall from `at`, tumbling about the point `spinAt` from there.
local function newPiece(e: Entry, at: CFrame, spinAt: CFrame, clock: number, atOnce: boolean): Piece
	local sink = math.clamp(C.BONE_SINK * e.length, C.BONE_SINK_MIN, C.BONE_SINK_MAX)
	return {
		at = at,
		spinAt = spinAt,
		spinFrom = spinAt:Inverse(),
		velocity = e.velocity * 0.5 + rng:NextUnitVector() * (0.5 * sink),
		axis = rng:NextUnitVector(),
		rate = rng:NextNumber(C.BONE_SPIN[1], C.BONE_SPIN[2]) * e.clock,
		sink = sink,
		floor = if atOnce then -math.huge else floorUnder(at.Position),
		ends = e.bones_until or (clock + C.BONE_FALL_TIME),
		gone = atOnce,
	}
end

-- What nothing but flesh held (a fin's rays, a limb's rod) comes into sight when that flesh has gone, and falls on its own.
-- `quiet`: it's simply gone, with no show. And it goes with the flesh that holds it, if that fell with its ring.
local function freeBones(e: Entry, clock: number, quiet: boolean)
	local list = e.data.loose
	local rig, part = e.rig, e.part
	if not list or not rig or not part then
		return
	end
	local mask = e.record.mask
	for k, loose in list do
		if e.freed[k] or Sections.has(mask, loose.chunk) then
			continue
		end
		e.freed[k] = true
		local bone = rig.bones[loose.bone]
		local holder = e.data.chunks[loose.chunk]
		if not bone or quiet or not holder or e.loose[holder.ring] then
			continue
		end
		local ring = e.pose[loose.ring]
		local rest = rig.rest[loose.bone]
		local at = part.CFrame * (if ring then ring * bone.CFrame else rest)
		local c = loose.centre
		local middle = Vector3.new(c[1], c[2], c[3]) - e.offset.Position
		local piece = newPiece(e, at, CFrame.new((rest:PointToObjectSpace(middle))), clock, false)
		table.insert(e.pieces, piece)
		table.insert(e.fallingBones, { bone = bone, ring = loose.ring, piece = piece })
	end
end

-- Sets the rings of each new piece falling (Sections.pieces). `atOnce`: they're simply gone, with no show.
local function breakRings(e: Entry, clock: number, atOnce: boolean)
	local rig, part = e.rig, e.part
	if not rig or not part or #rig.rings == 0 then
		return
	end
	local dead = hasFlag(e.record, P.FLAG_DEAD) or e.bones_until ~= nil
	local ids = Sections.pieces(e.data, e.record.mask, dead)
	local rings = e.data.rings
	for first = 1, #rings do
		local id = ids[first]
		if id == 0 or e.loose[first] or not e.pose[first] then
			continue
		end
		-- This ring and those it falls with, as far as its middle goes.
		local last = first
		while last < #rings and ids[last + 1] == id do
			last += 1
		end
		local rest = rig.rest
		local head = rest[rings[first].bone]
		local tailRing = rings[last + 1]
		local before = if last > first then rings[last - 1] else rings[first - 1]
		local tailRest = if tailRing then rest[tailRing.bone] else nil
		local beforeRest = if before then rest[before.bone] else nil
		local middle: Vector3
		if tailRest then
			middle = (head.Position + tailRest.Position) / 2
		elseif beforeRest then
			middle = head.Position + (head.Position - beforeRest.Position) / 2
		else
			middle = head.Position
		end
		local spinAt = CFrame.new((head:PointToObjectSpace(middle)))
		local at = part.CFrame * e.pose[first]
		local piece = newPiece(e, at, spinAt, clock, atOnce)
		table.insert(e.pieces, piece)
		for k = first, last do
			local ring = rings[k]
			if rest[ring.bone] then
				e.loose[k] = { piece = piece, offset = head:ToObjectSpace(rest[ring.bone]) }
			end
		end
		if not atOnce then
			EatEffects.trickle(at.Position, 0.3 * math.min(e.length, 12), C.SPILL[e.species])
			-- each bare ring knocks as it comes apart, at uneven gaps, softer and duller each time (Sfx: bone.ring)
			local position = at.Position
			local knock = #e.pieces
			task.delay(math.min(knock, 9) * rng:NextNumber(0.08, 0.25), function()
				Sfx.play("bone.ring", position, nil, 0.85 ^ math.min(knock, 9))
			end)
		end
	end
end

-- Brings the drawn state in line with the record: chunks that have gone, the skull once the head's off, and whatever that
-- leaves with nothing holding it.
local function syncMask(e: Entry, clock: number)
	local mask = e.record.mask
	local dead = hasFlag(e.record, P.FLAG_DEAD)
	local fresh = e.fresh
	if mask == e.shown and dead == e.shownDead and not fresh then
		return
	end
	e.fresh = false
	local gone = bit32.band(e.shown, bit32.bnot(mask))
	local torn = 0
	if e.limbs then
		local holder = e.biter
		for bit = 1, 12 do
			if bit32.extract(gone, bit - 1) == 1 then
				local part = AvatarLimbs.partFor(e.limbs, bit)
				if part then
					local copy = part:Clone()
					for _, child in copy:GetChildren() do
						if not child:IsA("DataModelMesh") then
							child:Destroy()
						end
					end
					copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch = true, false, false, false
					copy.LocalTransparencyModifier = 0
					copy.Parent = folder
					local at = part.CFrame
					local here = e.frame.Position
					table.insert(flyers, {
						part = copy,
						from = at,
						born = clock,
						to = function(): Vector3
							local mouth = if holder ~= 0 then jawsOf(holder) else nil
							return mouth or here
						end,
					})
					torn += 1
				end
			end
		end
		AvatarLimbs.setMask(e.limbs, mask)
	elseif next(e.bones) then
		-- What rots away, or goes down whole, or was gone before this drew it, has no show; what fell with its ring has had one.
		local quiet = fresh or (e.bones_until ~= nil and e.biter == 0)
		for k = 1, #e.data.chunks do
			if bit32.extract(gone, k - 1) == 1 then
				local c = e.data.chunks[k]
				if quiet then
					local bone = e.bones[c.bone]
					if bone then
						bone.Transform = CHUNK_PARKED
					end
				elseif not e.loose[c.ring] then
					rip(e, k, clock)
					torn += 1
				end
			end
		end
		freeBones(e, clock, quiet)
		local skull = e.data.skull
		if skull and not e.skullOut and e.bones[skull] then
			for k, chunk in e.data.chunks do
				if chunk.head and not Sections.has(mask, k) then
					e.skullOut = true
					e.bones[skull].Transform = CFrame.identity
					break
				end
			end
		end
		breakRings(e, clock, fresh)
	end
	e.shown = mask
	e.shownDead = dead
	if torn > 0 and not fresh then
		-- A chunk's come off: it spasms, and it goes everywhere.
		e.struck = clock
		e.bleedAt = 0
		local r = e.record
		local mouth: Vector3?, biterLength: number = nil, 0
		if e.biter ~= 0 then
			local at_, _, long = mouthOf(e.biter)
			mouth, biterLength = at_, long
		end
		local size = 0.5 * (if biterLength > 0 then math.min(e.length, 2 * biterLength) else e.length)
		local at = e.frame * e.wound
		if e.biter ~= me and e.biter ~= 0 then
			-- another shark's tear, where it is (your own sounds on the server's TORE, in Eating)
			EatSounds.tore(e.species, if biterLength > 0 then biterLength else 7.9, at)
		end
		if e.avatar then
			EatEffects.blood(at, size, C.SPILL[e.species])
		else
			local out = at - e.frame.Position
			local direction = (if out.Magnitude > 1e-3 then out.Unit else r.dir) + r.dir * 0.5
			EatEffects.gore(at, size, if direction.Magnitude > 1e-3 then direction.Unit else r.dir, C.SPILL[e.species])
			if mouth then
				EatEffects.blood(mouth, 0.5 * size, C.SPILL[e.species])
			end
		end
	end
end

-- A thrown creature's tumble, once over: nothing once it's done.
local function tumble(e: Entry, t: number): CFrame
	local r = e.record
	if not hasFlag(r, P.FLAG_THROWN) then
		return CFrame.identity
	end
	local u = (t - r.t0) / e.spinTime
	if u <= 0 or u >= 1 then
		return CFrame.identity
	end
	local a = TAU * u * u * (3 - 2 * u)
	return CFrame.Angles(if r.seed % 2 == 0 then a else -a, 0, if r.seed % 4 < 2 then a else -a)
end

-- A struggling creature's twist about its length, STRUGGLE_TWIST_DEG either way, out of step with its curl.
local function twist(e: Entry, t: number): CFrame
	if hasFlag(e.record, P.FLAG_DEAD) then
		return CFrame.identity
	end
	local roll = math.rad(C.STRUGGLE_TWIST_DEG) * math.sin(TAU * 0.6 * C.STRUGGLE_HZ * t + 3 * e.phase)
	return CFrame.Angles(0, 0, roll)
end

-- Where the record says it is now, and its up. Held, it hangs from its holder's jaws, whipping about as they do, by the
-- spot bitten as its body bends (Entry.swing): the jaws stay on what they bit, and the body swings about it. With hold of a
-- shark itself (Bitten back), it's on that shark's body, its head whipping about.
local function target(e: Entry, t: number, dt: number): CFrame
	local r = e.record
	local grip = HunterLooks.gripOf(P.GRIP_CREATURE, r.id)
	if grip then
		local on = HunterLooks.gripFrame(grip, e.length, t)
		if on then
			return on
		end
	end
	local holder = holderOf(e)
	if holder ~= 0 then
		local mouth, frame, length, volume = mouthOf(holder)
		if mouth and frame then
			local forward, up = frame.LookVector, frame.UpVector
			local model = sharkFor(holder)
			if model then
				local jaw, jawForward, jawUp = SharkLooks.jaws(model)
				if jaw and jawForward and jawUp then
					mouth, forward, up = jaw, jawForward, jawUp
				end
			end
			local dead = hasFlag(r, P.FLAG_DEAD)
			local flesh = if dead then 0 else Sections.left(e.data, r.mask)
			local mass = if e.prey then e.prey.mass else 1
			local share = Tug.share(volume, Tug.swimSpeed(length), mass, Tug.fleeSpeed(e.species), flesh)
			-- Across the jaws, more so the smaller it is; the bigger it is, the more it goes its own way.
			local across = forward:Cross(up) * e.side
			local want = across * (1 - share) + Tug.pullDirection(r.dir, r.seed, t) * share - forward * 0.25
			if not dead then
				-- And fighting them.
				want += forward * (0.9 * math.sin(TAU * 0.8 * C.STRUGGLE_HZ * t + e.phase)) + up * (0.35 * math.sin(
					TAU * 0.55 * C.STRUGGLE_HZ * t + 2 * e.phase
				))
			end
			want = if want.Magnitude > 1e-3 then want.Unit else across
			e.heading = e.heading:Lerp(want, 1 - math.exp(-18 * dt))
			e.heading = if e.heading.Magnitude > 1e-3 then e.heading.Unit else across
			local level = up - e.heading * up:Dot(e.heading)
			level = if level.Magnitude > 1e-3 then level.Unit else forward
			local at = CFrame.lookAt(Vector3.zero, e.heading, level) * twist(e, t)
			return at + (mouth - at:VectorToWorldSpace(r.bite + e.swing))
		end
	end
	if hasFlag(r, P.FLAG_DEAD) then
		local pos = Tug.sinkAt(r, t, e.length, e.floor)
		local roll = math.min((t - r.t0) / C.ROLL_TIME, 1) * math.pi * 0.9
		return CFrame.lookAt(pos, pos + r.dir) * CFrame.Angles(0, 0, roll) * tumble(e, t)
	end
	local pos: Vector3, dir: Vector3
	local school = if hasFlag(r, P.FLAG_SCHOOL) then FishLooks.byId(r.school) else nil
	if school then
		pos, dir = CalmSchool.fish(school, r.index, t)
	else
		pos, dir = Tug.pathAt(r, t, e.flat)
	end
	local up = Vector3.yAxis - dir * dir.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	local frame = CFrame.lookAt(pos, pos + dir, up) * tumble(e, t)
	if r.holder == 0 then
		return frame
	end
	-- Towing a shark that hangs from it, it twists to throw it off. The shark's mouth goes to the spot it bit as that swings
	-- (Eating), as fast as a shark may move; what it can't follow, the body here makes up, pivoting so that spot stays in
	-- its jaws, up to TOW_SLACK of its length.
	frame *= twist(e, t)
	e.towFrame = frame -- where its path has it: what the shark's pulled to (CarcassLooks.bitten)
	local jaws = jawsOf(r.holder)
	if jaws then
		local off = jaws - frame:PointToWorldSpace(r.bite + e.swing)
		local most = C.TOW_SLACK * e.length
		if off.Magnitude > most then
			off = off.Unit * most
		end
		frame += off
	end
	return frame
end

-- The falling pieces, a frame on.
local function fallPieces(e: Entry, dt: number, clock: number)
	for _, piece in e.pieces do
		if piece.gone then
			continue
		end
		if clock >= piece.ends then
			piece.gone = true
			continue
		end
		-- It closes on its sinking speed, and what it had when it came away dies off.
		local drag = math.exp(-C.BONE_DRAG * dt)
		local v = piece.velocity * drag + Vector3.new(0, -piece.sink * (1 - drag), 0)
		local at = piece.at + v * dt
		if at.Position.Y <= piece.floor then
			-- On the seabed it lies still.
			at = at + Vector3.new(0, piece.floor - at.Position.Y, 0)
			if piece.rate > 0 then
				-- landing: a soft knock and a puff of silt, or for a vehicle its engine block's clank (falling is silent)
				local material = EatSounds.material(e.species)
				local metal = material == "hull" or material == "cage" or material == "alu" or material == "wood"
				Sfx.play(if metal then "bone.engine" else "bone.land", at.Position)
			end
			v = Vector3.zero
			piece.rate = 0
		end
		if piece.rate > 0 then
			at = at * piece.spinAt * CFrame.fromAxisAngle(piece.axis, piece.rate * dt) * piece.spinFrom
		end
		piece.at, piece.velocity = at, v
	end
end

-- The rings: the wave down them (hard in a shark's jaws, quick fleeing, gentle swimming, none dead) and those that have come
-- away. A ring hangs from the one in front, so one that's come away is put where it's falling, and the next one back
-- where it should be from there.
local function poseRings(
	e: Entry,
	rig: FishLooks.PartRig,
	part: BasePart,
	dt: number,
	clock: number,
	t: number,
	near: boolean
)
	local r = e.record
	local deg, hz, lag = 0, e.waveHz, C.WAVE_LAG
	if near and not hasFlag(r, P.FLAG_DEAD) and e.bones_until == nil then
		if e.claimed or r.holder ~= 0 or HunterLooks.gripOf(P.GRIP_CREATURE, r.id) then
			-- Struggling (or shaking a shark it has hold of): the whole body curls one way and then the other, not a
			-- swimming S.
			deg, hz, lag = C.STRUGGLE_DEG, C.STRUGGLE_HZ, C.STRUGGLE_LAG
		elseif (hasFlag(r, P.FLAG_THROWN) and t - r.t0 < C.FLEE_DASH) or hasFlag(r, P.FLAG_STEERED) then
			-- Fleeing, or charging the shark it fights: quick and hard.
			deg, hz = C.BEND_FLEE_DEG, C.BEND_FLEE_HZ
		else
			deg, hz = C.BEND_SWIM_DEG, C.BEND_SWIM_HZ
		end
	end
	local ease = 1 - math.exp(-C.WAVE_EASE * dt)
	e.waveDeg += (deg - e.waveDeg) * ease
	e.waveHz += (hz - e.waveHz) * ease
	e.waveLag += (lag - e.waveLag) * ease
	e.wave = (e.wave + TAU * e.waveHz * e.clock * dt) % TAU
	local amount = math.rad(e.waveDeg) * (1 + C.SPASM * math.exp(-C.SPASM_RATE * (clock - e.struck)))
	local anyLoose = next(e.loose) ~= nil
	if amount < 1e-3 and not anyLoose then
		if not e.straight then
			e.straight = true
			for j, bone in rig.rings do
				bone.Transform = CFrame.identity
				e.pose[rig.ringIndex[j]] = rig.rest[bone.Name]
			end
		end
		return
	end
	e.straight = false
	local n = #rig.rings
	local inverse = if anyLoose then part.CFrame:Inverse() else CFrame.identity
	local ideal = rig.rest.Root or CFrame.identity
	local actual = ideal
	local ringLocal = rig.ringLocal
	for j, bone in rig.rings do
		local i = rig.ringIndex[j]
		local a = amount * (C.WAVE_HEAD + (1 - C.WAVE_HEAD) * j / n) * math.sin(e.wave - e.waveLag * j)
		local turn = CFrame.fromAxisAngle(rig.upOf[j], a)
		local here = ringLocal[j] -- (the bone's own CFrame, kept by the rig: reading it off the Bone is an engine call a ring)
		ideal = ideal * here * turn
		local loose = e.loose[i]
		if loose then
			local want = if loose.piece.gone then RING_PARKED else inverse * loose.piece.at * loose.offset
			bone.Transform = (actual * here):Inverse() * want
			actual = want
		elseif anyLoose then
			bone.Transform = (actual * here):Inverse() * ideal
			actual = ideal
		else
			bone.Transform = turn
			actual = ideal
		end
		e.pose[i] = actual
	end
end

-- The ring the bitten spot is on: the one its nearest chunk hangs from (0 if it has none), found once for each bite point.
local function ringOfBite(e: Entry): number
	local bite = e.record.bite
	if e.biteFor == bite then
		return e.biteRing
	end
	local best, bestDistance = 0, math.huge
	for _, c in e.data.chunks do
		local d = (Vector3.new(c.centre[1], c.centre[2], c.centre[3]) - bite).Magnitude
		if d < bestDistance then
			best, bestDistance = c.ring, d
		end
	end
	e.biteFor, e.biteRing = bite, best
	return best
end

-- Where the bitten spot has gone as the body bends (its ring's pose against that ring at rest) and how fast it's swinging,
-- in the creature's own frame (Entry.swing, swingVel): what keeps a holder's jaws on it and swings the holder with it.
local function swingOf(e: Entry, rig: FishLooks.PartRig, dt: number)
	local swing = Vector3.zero
	if not e.straight then
		local ring = ringOfBite(e)
		local pose = e.pose[ring]
		local info = e.data.rings[ring]
		local rest = info and rig.rest[info.bone]
		if pose and rest and not e.loose[ring] then
			local bite = e.record.bite
			local bent = pose:PointToWorldSpace(rest:PointToObjectSpace(e.offset:PointToObjectSpace(bite)))
			swing = e.offset:PointToWorldSpace(bent) - bite
		end
	end
	local rate = (swing - e.swing) / math.max(dt, 1e-3)
	e.swingVel = e.swingVel:Lerp(rate, 1 - math.exp(-C.SWING_EASE * dt))
	e.swing = swing
end

local function drawParts(e: Entry, frame: CFrame, dt: number, clock: number, t: number, near: boolean)
	local part, rig = e.part, e.rig
	if not part or not rig then
		return
	end
	part.CFrame = frame * e.offset
	if e.bones_until then
		-- All that's left is falling: it fades out at the end, since one mesh's pieces can't each fade.
		part.Transparency = math.clamp(1 - (e.bones_until - clock) / C.BONE_FADE, 0, 1)
	end
	fallPieces(e, dt, clock)
	poseRings(e, rig, part, dt, clock, t, near)
	swingOf(e, rig, dt)
	-- What had a bone of its own, falling, wherever the ring it hangs from has got to.
	for k = #e.fallingBones, 1, -1 do
		local falling = e.fallingBones[k]
		if falling.piece.gone then
			falling.bone.Transform = CHUNK_PARKED
			table.remove(e.fallingBones, k)
		else
			local ring = e.pose[falling.ring]
			local here = part.CFrame * (if ring then ring * falling.bone.CFrame else rig.rest[falling.bone.Name])
			falling.bone.Transform = here:ToObjectSpace(falling.piece.at)
		end
	end
	-- Chunks coming away fly at the mouth that took them and stay in its jaws a moment; those nothing took just go.
	for k = #e.rips, 1, -1 do
		local rip_ = e.rips[k]
		local age = clock - rip_.born
		local mouth = if rip_.biter ~= 0 then jawsOf(rip_.biter) else nil
		if age >= (if mouth then C.RIP_TIME + C.RIP_HOLD else C.RIP_TIME) then
			rip_.bone.Transform = CHUNK_PARKED
			table.remove(e.rips, k)
		else
			local ring = e.pose[rip_.ring]
			local here = part.CFrame * (if ring then ring * rip_.bone.CFrame else rig.rest[rip_.bone.Name])
			local u = math.min(age / C.RIP_TIME, 1)
			local to = mouth or here.Position + frame.UpVector * (e.length * 0.2)
			rip_.bone.Transform = CFrame.new(here:VectorToObjectSpace(to - here.Position) * (u * u))
		end
	end
end

local function drawPerson(e: Entry, frame: CFrame)
	local person = e.person
	if not person then
		return
	end
	local species = FishConfig.SPECIES[e.species]
	local r = e.record
	local lying = holderOf(e) ~= 0
		or hasFlag(r, P.FLAG_DEAD)
		or hasFlag(r, P.FLAG_THROWN)
		or (species and species.anim == "swim")
	if lying then
		-- Lying along its heading, back up.
		person.root.CFrame = CFrame.fromMatrix(frame.Position, frame.RightVector, frame.LookVector, -frame.UpVector)
	else
		person.root.CFrame = frame + Vector3.new(0, person.lift, 0)
	end
end

-- Nearest the camera first (update's order): by each entry's gap, worked out once a frame.
local function byGap(a: Entry, b: Entry): boolean
	return a.gap < b.gap
end

local function update(frameDt: number)
	frames += 1
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	local clock = os.clock()
	local t = workspace:GetServerTimeNow()
	if clock >= sharkSweepAt then
		-- a player who has left doesn't keep their shark's model here until someone asks for them again
		sharkSweepAt = clock + 10
		for userId, model in sharkOf do
			if not model.Parent then
				sharkOf[userId] = nil
			end
		end
		for userId in sizeFrame do
			if not sharkOf[userId] then
				sizeFrame[userId], sizeLength[userId], sizeVolume[userId] = nil, nil, nil
			end
		end
	end
	-- Where your own shark is, as its movement has it (no call into the engine): what's far from the camera but near
	-- your shark, with the camera zoomed far out, is still looked at every frame (DOZE_*).
	local state = SharkController.state
	local mineAt = if state then state.position else eye
	-- Nearest first, up to C.CARCASS_MAX_DRAWN; a held one always is, if it's near at all.
	table.clear(list)
	for _, e in entries do
		if e.dozing and frames % DOZE_EVERY ~= 0 then
			-- Far off and not its turn: only the time goes by, and whoever has hold of it goes on thrashing as it was.
			e.slept += frameDt
			local holder = e.record.holder
			if holder ~= 0 then
				local shark = sharkFor(holder)
				if shark then
					SharkLooks.thrash(shark, e.thrashShare)
				end
			end
			continue
		end
		e.gap = (e.frame.Position - eye).Magnitude
		table.insert(list, e)
	end
	local p = predicted
	if p then
		p.gap = (p.frame.Position - eye).Magnitude
		table.insert(list, p)
	end
	if #list > 1 then
		table.sort(list, byGap)
	end
	local drawnCount = 0
	-- Weak devices draw fewer at once (Quality): each is a whole skinned mesh.
	local most = math.min(C.CARCASS_MAX_DRAWN, Quality.now.carcasses)
	for _, e in list do
		local r = e.record
		-- (the time since it was last looked at: this frame's, and what went by while it dozed)
		local dt = frameDt + e.slept
		e.slept = 0
		-- Whoever has hold of it thrashes, and it goes with their jaws: so the harder it is to throw about, by size and
		-- strength, the less their head whips (Tug.throwShare). A dead one's thrown about whatever its size.
		local biter = if e.claimed then me else r.holder
		if biter ~= 0 then
			local shark = sharkFor(biter)
			if shark then
				local prey = e.prey
				local length, volume = sizeOf(biter, shark)
				local flesh = if hasFlag(r, P.FLAG_DEAD) then 0 else Sections.left(e.data, r.mask)
				local share = if prey then 1 - Tug.throwShare(volume, length, prey.mass, e.species, flesh) else 1
				e.thrashShare = share
				SharkLooks.thrash(shark, share)
			end
		end
		local goal = target(e, t, dt)
		local rate = if holderOf(e) ~= 0 or HunterLooks.gripOf(P.GRIP_CREATURE, r.id)
			then C.CARCASS_HELD_FOLLOW
			else C.CARCASS_FOLLOW
		local before = e.frame.Position
		e.frame = if e.placed then e.frame:Lerp(goal, 1 - math.exp(-rate * dt)) else goal
		if e.placed then
			local moved = (e.frame.Position - before) / math.max(dt, 1e-3)
			e.velocity = e.velocity:Lerp(moved, 1 - math.exp(-10 * dt))
		end
		e.placed = true
		local frame = e.frame
		local distance = (frame.Position - eye).Magnitude
		local species = FishConfig.SPECIES[e.species]
		local radius = math.max(C.CARCASS_RADIUS, if species and species.drawRadius then species.drawRadius else 0)
		-- What you have hold of is drawn whatever the cap: the tug between you reads how its body swings (bitten), and
		-- nothing that moves your shark may hang on a cosmetic budget.
		local yours = e.claimed or r.holder == me
		local wanted = distance <= radius and (yours or drawnCount < most)
		-- Far past where it could be drawn, from the camera and from your shark, and nothing of yours: until it's
		-- nearer it's looked at only now and then (DOZE_*, above).
		local past = radius + DOZE_MARGIN
		e.dozing = not yours and distance > past and (frame.Position - mineAt).Magnitude > past
		if wanted then
			drawnCount += 1
			if not e.model and not e.rigid then
				acquire(e)
			end
			syncMask(e, clock)
			if e.part then
				drawParts(e, frame, dt, clock, t, e.length / math.max(distance, 1e-3) >= C.BEND_MIN_APPARENT)
			elseif e.person then
				drawPerson(e, frame)
			elseif e.rigid then
				local forward, up = frame.LookVector, frame.UpVector
				e.rigid.CFrame = FishLooks.cframeFor(e.species, frame.Position, forward, up)
			end
			if not hasFlag(r, P.FLAG_DEAD) and distance < C.BLOOD_NEAR then
				-- A trickle of blood while it's alive and wounded, from where it last lost something: more just after.
				if r.mask ~= Sections.full(e.data) and clock >= e.bleedAt then
					e.bleedAt = clock + (if clock - e.struck < C.BLEED_FRESH_TIME then C.BLEED_FRESH else C.BLEED_EVERY)
					EatEffects.trickle(frame * e.wound, 0.3 * math.min(e.length, 12), C.SPILL[e.species])
				end
				-- Spurts from where the teeth are in, while it's in the jaws. Not from a person.
				if not e.avatar and holderOf(e) ~= 0 and clock >= e.spurtAt then
					e.spurtAt = clock + C.SPURT_EVERY
					local at = frame * r.bite
					local out = at - frame.Position
					EatEffects.spurt(
						at,
						0.4 * math.min(e.length, 12),
						if out.Magnitude > 1e-3 then out.Unit else frame.UpVector,
						C.SPILL[e.species]
					)
				end
			end
		elseif e.model or e.rigid then
			giveBack(e)
		end
	end
	-- A person's lost limbs fly into the mouth.
	for k = #flyers, 1, -1 do
		local f = flyers[k]
		local u = (clock - f.born) / C.RIP_TIME
		if u >= 1 then
			f.part:Destroy()
			table.remove(flyers, k)
		else
			local to = f.to()
			f.part.CFrame = f.from.Rotation + f.from.Position:Lerp(to, u * u)
		end
	end
	-- Bones fall and go.
	for id, e in entries do
		if e.bones_until and clock >= e.bones_until then
			giveBack(e)
			entries[id] = nil
		end
	end
end

local function toRecord(
	id: number,
	species: number,
	mask: number,
	flags: number,
	holder: number,
	t0: number,
	x: number,
	y: number,
	z: number,
	dx: number,
	dy: number,
	dz: number,
	seed: number,
	school: number,
	index: number,
	bx: number,
	by: number,
	bz: number,
	ax: number,
	ay: number,
	az: number,
	speed: number,
	top: number
): Tug.Record?
	local name = FishConfig.ORDER[species]
	if not name then
		return nil
	end
	return {
		id = id,
		species = name,
		mask = mask,
		flags = flags,
		holder = holder,
		t0 = t0,
		pos = Vector3.new(x, y, z),
		dir = Vector3.new(dx, dy, dz),
		seed = seed,
		school = school,
		index = index,
		bite = Vector3.new(bx, by, bz),
		aim = Vector3.new(ax, ay, az),
		speed = speed,
		top = top,
	}
end

local function onWounded(record: Tug.Record)
	local entry: Entry
	local known = entries[record.id]
	local p = predicted
	if known then
		entry = known
	elseif p and record.holder == me and p.record.school == record.school and p.record.index == record.index then
		-- What this client showed already: it's the same creature, now the server's.
		entry = p
		predicted = nil
		entries[record.id] = entry
		entry.phase = (record.seed % 628) / 100
		entry.side = if record.seed % 2 == 0 then 1 else -1
	else
		entry = newEntry(record)
		entries[record.id] = entry
	end
	local previous = entry.record
	entry.biter = if previous.holder ~= 0 then previous.holder else record.holder
	if record.holder == me then
		entry.claimed = false
	end
	local wasDead = hasFlag(previous, P.FLAG_DEAD)
	entry.record = record
	if record.holder == me then
		entry.dozing = false -- yours now: looked at every frame from the next
	end
	-- A fighter that's turned on a shark charges at its charge speed (a swim-off steers too, slower): a water rush swells
	-- toward you, displacement only.
	local charging = hasFlag(record, P.FLAG_STEERED)
		and not hasFlag(record, P.FLAG_DEAD)
		and record.top >= 0.95 * Tug.chargeSpeed(entry.species)
	if charging and not entry.charging then
		Sfx.play("hunted.charge", record.pos)
	end
	entry.charging = charging
	if hasFlag(record, P.FLAG_DEAD) and not wasDead then
		entry.floor = floorUnder(record.pos)
	end
	if hasFlag(record, P.FLAG_GONE) then
		local eaten = record.mask == 0
		if eaten and not entry.avatar and next(entry.bones) and not hasFlag(record, P.FLAG_SWALLOWED) then
			-- All the flesh has gone: its bones fall apart.
			record.flags = bit32.bor(record.flags, P.FLAG_DEAD)
			record.flags = bit32.band(record.flags, bit32.bnot(P.FLAG_HELD))
			record.holder = 0
			record.pos, record.t0 = entry.frame.Position, workspace:GetServerTimeNow()
			record.dir = entry.frame.LookVector
			entry.floor = floorUnder(record.pos)
			entry.bones_until = os.clock() + C.BONES_TIME
		else
			if entry.avatar and eaten then
				EatEffects.blood(entry.frame.Position, entry.length, C.SPILL[entry.species])
			end
			giveBack(entry)
			entries[record.id] = nil
			return
		end
	end
	-- Now, not next frame: two records can come together, and a creature's death is told in two (WoundService).
	if entry.rig or entry.person then
		syncMask(entry, os.clock())
	end
end

-- Shows prey this client has just bitten, held in its jaws, before the server has answered. Forgotten by cancel.
function CarcassLooks.predict(
	species: string,
	school: number,
	index: number,
	seed: number,
	pos: Vector3,
	dir: Vector3,
	bite: Vector3,
	held: boolean
): Entry
	local record: Tug.Record = {
		id = 0,
		species = species,
		mask = 0xFFFFFFFF,
		flags = if held then P.FLAG_HELD else P.FLAG_SCHOOL,
		holder = me,
		t0 = workspace:GetServerTimeNow(),
		pos = pos,
		dir = dir,
		seed = seed,
		school = school,
		index = index,
		bite = bite,
		aim = dir,
		speed = 0,
		top = 0,
	}
	local e = newEntry(record)
	record.mask = Sections.full(e.data)
	if predicted then
		giveBack(predicted)
	end
	predicted = e
	return e
end

function CarcassLooks.cancel()
	local p = predicted
	if p then
		giveBack(p)
		predicted = nil
	end
end

-- Your shark has just bitten a creature already bitten: it's drawn in your jaws at once, with the bite point `bite` on it,
-- until the server answers. A refusal undoes it.
function CarcassLooks.claim(e: Entry, bite: Vector3)
	e.claimed = true
	e.dozing = false
	e.record.bite = bite
end

function CarcassLooks.unclaim(e: Entry)
	e.claimed = false
end

-- A chunk that's just come off a creature went to this shark's jaws, though it wasn't holding it (a nick).
function CarcassLooks.tookBy(e: Entry, userId: number)
	for _, r in e.rips do
		if r.biter == 0 then
			r.biter = userId
		end
	end
end

-- Where the spot bitten on a creature is now, in the world, as its body bends, and how fast it's swinging with that bend
-- (not with the creature's own motion): what holds a shark's mouth to it, and swings the shark with it (Eating).
function CarcassLooks.bitten(e: Entry): (Vector3, Vector3)
	-- Towing, by where its path has it, not where it's drawn leaning to the jaws: that's what the shark's pulled to.
	local r = e.record
	local frame = if r.holder ~= 0 and not hasFlag(r, P.FLAG_HELD) and e.towFrame then e.towFrame else e.frame
	return (frame:PointToWorldSpace(r.bite + e.swing)), (frame:VectorToWorldSpace(e.swingVel))
end

-- Every bitten creature, for aiming bites; and the one with an id.
function CarcassLooks.all(): { [number]: Entry }
	return entries
end

function CarcassLooks.get(id: number): Entry?
	return entries[id]
end

function CarcassLooks.start()
	folder = Instance.new("Folder")
	folder.Name = "CarcassLooks"
	folder.Parent = workspace
	task.spawn(function()
		local found = workspace:WaitForChild("Sharks")
		if found:IsA("Folder") then
			sharks = found
		end
	end)
	Net.Wounded.On(function(...)
		local record = toRecord(...)
		if record then
			onWounded(record)
		end
	end)
	Probe.connect(RunService.PreRender, "CarcassLooks", update)
end

CarcassLooks.update = update

return CarcassLooks
