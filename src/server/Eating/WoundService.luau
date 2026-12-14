--!strict
-- Spec: wiki/systems/eating-and-bites.md (Fights), wiki/systems/sections-and-skeletons.md
-- Every creature a shark has bitten but not finished: data, never Instances, out of its school until it heals. A bite
-- that doesn't swallow prey whole is one go: the shark holds on and thrashes for a moment, a chunk comes off by how big the
-- prey is next to it (Sections), the prey's thrown out of its mouth and swims off, bleeding, and the shark has to go back
-- for the next, until it's dead and then eaten. Prey too big to hold takes a nick. A carcass sinks and can be finished by
-- anyone. Nothing here is stepped per fish: where a creature is comes from its record and the clock (Tug) or from the shark
-- holding it, and a record goes out to everyone (Wounded) only when something about it changes. A creature that fights
-- (FishConfig.TEMPERS) turns on the shark that bit it: free of its jaws it swims off, then charges and bites, by turns,
-- until it gives up (Fight back); a charge is a steered path, turning and speeding up a little worse than a player's shark
-- its length, re-aimed only when the shark has moved off its aim.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe = require(game:GetService("ReplicatedStorage").Shared.Perf.Probe)

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CalmSchool = require(Shared.Fish.CalmSchool)
local EatConfig = require(Shared.Eating.EatConfig)
local EatProtocol = require(Shared.Eating.EatProtocol)
local FishConfig = require(Shared.Fish.FishConfig)
local Growth = require(Shared.Eating.Growth)
local Sections = require(Shared.Eating.Sections)
local Tug = require(Shared.Eating.Tug)
local FishService = require(script.Parent.Parent.Fish.FishService)
local SharkService = require(script.Parent.Parent.Movement.SharkService)
local Net = require(script.Parent.Parent.Net.Blink)
local GrowthService = require(script.Parent.GrowthService)

local C = EatConfig
local P = EatProtocol

-- A path a creature was on, as everyone was told: from when (server time), and its record's path then.
type Segment = {
	from: number,
	t0: number,
	pos: Vector3,
	dir: Vector3,
	flags: number,
	aim: Vector3,
	speed: number,
	top: number,
}

type Wound = {
	record: Tug.Record,
	data: Sections.Data,
	prey: EatConfig.Prey,
	length: number,
	wear: { [number]: number },
	holder: Player?,
	gap: number,
	nextTear: number,
	lastBite: number,
	floor: number,
	flat: boolean, -- on the surface or in the air: nothing changes height
	rebite: { [Player]: number }, -- no biting it again before this server time
	died: number, -- when it died, or math.huge
	fighter: Player?, -- who it's in a fight with, and how long that shark was when it began: see `bite`
	fightLength: number,
	splitting: boolean, -- it's just died: once everyone's seen the bite that did it, what fell off it comes off its mask
	-- One that fights back (Fight back): the shark it's after, until when, and whether it's swimming off ("back") or
	-- charging ("charge"), since when.
	angry: Player?,
	angryUntil: number,
	mood: string,
	moodSince: number,
	aimed: boolean, -- charging, it's been set on its way at the shark
	aimAt: number, -- and isn't re-aimed again before this server time

	-- The path everyone was last told of, and the ones before it as far back as a claim can be (CLAIM_MAX_AGE), oldest
	-- first: a claim is judged on the path its client saw then, not on one the server gave the creature since.
	sent: Segment?,
	past: { Segment },
	-- The shark it has hold of, biting back (Bitten back), until when, where on that shark and facing which way (both in
	-- its frame), and its share of the tug.
	grip: Player?,
	gripSince: number,
	gripUntil: number,
	gripPoint: Vector3,
	gripDir: Vector3,
	gripShare: number,
}

local WoundService = {}

local wounds: { [number]: Wound } = {}
local holding: { [Player]: Wound } = {}
local lastId = 0
local count = 0
local rng = Random.new()
local rayParams = RaycastParams.new()
local respawn: (school: number, index: number, now: number) -> () = function(
	_school: number,
	_index: number,
	_now: number
)
end

local function tell(player: Player, code: number, a: number, b: number, value: number)
	Net.EatResult.Fire(player, code, a, b, value)
end

local function fire(w: Wound, to: Player?)
	local r = w.record
	local index = FishConfig.INDEX[r.species] or 0
	local p, d, b, a = r.pos, r.dir, r.bite, r.aim
	if to then
		Net.Wounded.Fire(
			to,
			r.id,
			index,
			r.mask,
			r.flags,
			r.holder,
			r.t0,
			p.X,
			p.Y,
			p.Z,
			d.X,
			d.Y,
			d.Z,
			r.seed,
			r.school,
			r.index,
			b.X,
			b.Y,
			b.Z,
			a.X,
			a.Y,
			a.Z,
			r.speed,
			r.top
		)
	else
		Net.Wounded.FireAll(
			r.id,
			index,
			r.mask,
			r.flags,
			r.holder,
			r.t0,
			p.X,
			p.Y,
			p.Z,
			d.X,
			d.Y,
			d.Z,
			r.seed,
			r.school,
			r.index,
			b.X,
			b.Y,
			b.Z,
			a.X,
			a.Y,
			a.Z,
			r.speed,
			r.top
		)
	end
end

-- Keeps the path everyone's being told of, and the one before it if it changed (Wound.past).
local function remember(w: Wound)
	local r = w.record
	local last = w.sent
	if
		last
		and last.t0 == r.t0
		and last.flags == r.flags
		and last.pos == r.pos
		and last.dir == r.dir
		and last.aim == r.aim
	then
		return -- the same path: a chunk came off, say
	end
	local now = workspace:GetServerTimeNow()
	if last then
		local past = w.past
		table.insert(past, last)
		while #past > 1 and past[2].from <= now - C.CLAIM_MAX_AGE do
			table.remove(past, 1)
		end
	end
	w.sent = {
		from = now,
		t0 = r.t0,
		pos = r.pos,
		dir = r.dir,
		flags = r.flags,
		aim = r.aim,
		speed = r.speed,
		top = r.top,
	}
end

local function send(w: Wound, to: Player?)
	if not to then
		remember(w)
	end
	fire(w, to)
	-- Dead, it falls apart (Sections.pieces): everyone's just been told the bite and that it's dead, so they let the pieces
	-- fall. What fell is no longer there to eat.
	if w.splitting and not to then
		w.splitting = false
		local r = w.record
		local carcass = Sections.carcass(w.data, r.mask)
		if carcass ~= r.mask then
			r.mask = carcass
			fire(w)
		end
	end
end

local function hasFlag(r: Tug.Record, flag: number): boolean
	return bit32.band(r.flags, flag) ~= 0
end

local function setFlag(r: Tug.Record, flag: number, on: boolean)
	r.flags = if on then bit32.bor(r.flags, flag) else bit32.band(r.flags, bit32.bnot(flag))
end

local function rootOf(player: Player): BasePart?
	local model = SharkService.sharkOf(player)
	local root = model and model.PrimaryPart
	return if root and root.Parent then root else nil
end

-- A shark's body volume at the length it's drawn: its weight in the tug.
local function volumeOf(player: Player): number
	local body, _, length = GrowthService.get(player)
	if not body then
		return 1
	end
	return body.baseMass * (length / body.baseLength) ^ 3
end

-- Bitten back (eating-and-bites): what bites a shark takes hold of it as a shark takes hold of what it bites. These serve the
-- creatures here and the hunters (HunterService).

-- Where something with its mouth at `mouth` and its middle at `from` takes hold of a shark: the nearest point of the
-- shark's body (Sections.onBody, on its own build at its length now), and which way the biter faces, both in the shark's
-- frame. Nil if the shark isn't there.
function WoundService.gripOn(player: Player, mouth: Vector3, from: Vector3): (Vector3?, Vector3?)
	local root = rootOf(player)
	local model = SharkService.sharkOf(player)
	if not root or not model then
		return nil, nil
	end
	local _, _, length = GrowthService.get(player)
	local species = model:GetAttribute("Species")
	local data = Sections.of(if type(species) == "string" then species else "")
	local scale = math.max(length, 1e-3) / math.max(data.length, 1e-3)
	local frame = root.CFrame
	local point = Sections.onBody(data, Sections.full(data), frame:PointToObjectSpace(mouth) / scale) * scale
	local toward = frame:PointToWorldSpace(point) - from
	local heading = frame:VectorToObjectSpace(if toward.Magnitude > 1e-3 then toward.Unit else frame.LookVector)
	return point, heading
end

-- How long something `biterLength` long, of `biter`'s size and weight, holds on to a shark before a piece comes away: the
-- TEAR_TIME of the gap as it sees the shark, as a shark's bite is timed (Growth.tearTime).
function WoundService.gripTime(player: Player, biterLength: number, biter: EatConfig.Prey): number
	local _, _, length, class = GrowthService.get(player)
	local gap = Growth.sizeGap(biterLength, biter.mass, biter.class, length, { class = class, mass = volumeOf(player) })
	return Growth.tearTime(biterLength, math.max(gap, 0))
end

-- How much a biter throws the shark it holds about, 0 to 1: its share by size and strength (Tug.throwShare, the biter
-- taken as the prey), as a shark throws what it holds about.
function WoundService.gripShare(player: Player, biterMass: number, biterSpecies: string): number
	local _, _, length = GrowthService.get(player)
	return Tug.throwShare(volumeOf(player), length, biterMass, biterSpecies, 1)
end

-- Tells everyone what has hold of a shark, or that it's let go (`seconds` 0).
function WoundService.fireGrip(
	kind: number,
	id: number,
	player: Player,
	point: Vector3,
	heading: Vector3,
	share: number,
	seed: number,
	seconds: number
)
	Net.EnemyGrip.FireAll(
		kind,
		id,
		player.UserId,
		point.X,
		point.Y,
		point.Z,
		heading.X,
		heading.Y,
		heading.Z,
		share,
		seed,
		seconds
	)
end

-- Where a record's path has a creature at server time t, and which way it's headed: sinking, on its school's path or
-- on its own.
local function pathOf(w: Wound, r: Tug.Record, t: number): (Vector3, Vector3)
	if hasFlag(r, P.FLAG_DEAD) then
		return Tug.sinkAt(r, t, w.length, w.floor), r.dir
	end
	if hasFlag(r, P.FLAG_SCHOOL) then
		local school = FishService.byId[r.school]
		if school then
			return CalmSchool.fish(school, r.index, t)
		end
	end
	return Tug.pathAt(r, t, w.flat)
end

-- An old path, as a record, for pathOf (one table, reused).
local then_: Tug.Record = {
	id = 0,
	species = "",
	mask = 0,
	flags = 0,
	holder = 0,
	t0 = 0,
	pos = Vector3.zero,
	dir = Vector3.zAxis,
	seed = 0,
	school = 0,
	index = 0,
	bite = Vector3.zero,
	aim = Vector3.zAxis,
	speed = 0,
	top = 0,
}

-- Where a creature is at server time t, and which way it's headed. Held, it's at its holder's mouth now. Before its path
-- last changed, it's where the path it was on then had it, which is what a client saw that hadn't heard of the change
-- (a charge re-aimed, say).
function WoundService.at(w: Wound, t: number): (Vector3, Vector3)
	local r = w.record
	local holder = w.holder
	if holder and hasFlag(r, P.FLAG_HELD) then
		local root = rootOf(holder)
		if root then
			local _, _, length = GrowthService.get(holder)
			return Growth.mouth(root.CFrame, length), r.dir
		end
	end
	-- Biting a shark, it's on that shark's body.
	local gripped = w.grip
	if gripped then
		local root = rootOf(gripped)
		if root then
			local frame = Tug.gripFrame(root.CFrame, w.gripPoint, w.gripDir, w.length, 0)
			return frame.Position, frame.LookVector
		end
	end
	local sent = w.sent
	if sent and t < sent.from then
		local past = w.past
		for k = #past, 1, -1 do
			local seg = past[k]
			if seg.from <= t then
				if bit32.band(seg.flags, P.FLAG_HELD) ~= 0 then
					break -- in a shark's jaws then: where those were isn't kept
				end
				then_.species, then_.seed, then_.school, then_.index = r.species, r.seed, r.school, r.index
				then_.flags, then_.t0, then_.pos, then_.dir = seg.flags, seg.t0, seg.pos, seg.dir
				then_.aim, then_.speed, then_.top = seg.aim, seg.speed, seg.top
				return pathOf(w, then_, t)
			end
		end
	end
	return pathOf(w, r, t)
end

local function floorUnder(p: Vector3): number
	local hit = workspace:Raycast(p, Vector3.new(0, -3000, 0), rayParams)
	return if hit then hit.Position.Y else -math.huge
end

-- A way to swim off from p, near `want`, that isn't straight into a wall.
local function clearWay(p: Vector3, want: Vector3, distance: number): Vector3
	local way = want
	for k = 0, 5 do
		local a = k * 1.1 * (if k % 2 == 0 then 1 else -1)
		local c, s = math.cos(a), math.sin(a)
		local try = Vector3.new(want.X * c - want.Z * s, want.Y * 0.5, want.X * s + want.Z * c)
		try = if try.Magnitude > 1e-3 then try.Unit else want
		if not workspace:Raycast(p, try * distance, rayParams) then
			return try
		end
		way = try
	end
	return way
end

local function drop(w: Wound)
	local gripped = w.grip
	if gripped then
		-- Gone while it had hold of a shark: it lets go.
		w.grip = nil
		WoundService.fireGrip(P.GRIP_CREATURE, w.record.id, gripped, Vector3.zero, Vector3.zero, 0, w.record.seed, 0)
	end
	wounds[w.record.id] = nil
	count -= 1
	local holder = w.holder
	if holder and holding[holder] == w then
		holding[holder] = nil
	end
end

-- It's gone for good: eaten (mask 0, clients sink its bones) or healed. Goes back on its school's list.
local function finish(w: Wound, now: number, healed: boolean)
	local r = w.record
	setFlag(r, P.FLAG_GONE, true)
	send(w)
	drop(w)
	if r.school ~= 0 then
		if healed then
			FishService.setAlive(r.school, r.index, true, 0)
		else
			respawn(r.school, r.index, now)
		end
	end
end

-- The shark's hold ends: with a chunk come off and `thrown` the creature flies out of its mouth to one side; otherwise (it
-- was hit or moved, say) it carries on from there, away from the shark. Something too heavy to hang from the mouth just
-- carries on its way.
local function release(w: Wound, now: number, thrown: boolean)
	local holder = w.holder
	if not holder then
		return
	end
	local r = w.record
	local pos, _ = WoundService.at(w, now)
	w.rebite[holder] = now + C.REBITE
	w.holder = nil
	holding[holder] = nil
	local wasHeld = hasFlag(r, P.FLAG_HELD)
	r.holder = 0
	setFlag(r, P.FLAG_HELD, false)
	if wasHeld then
		-- It was hanging from the mouth: it goes on from there, away from the shark.
		local root = rootOf(holder)
		local away = if root then pos - root.Position else r.dir
		away = if away.Magnitude > 1e-3 then away.Unit else r.dir
		if thrown and root then
			-- Flung off to one side by the last shake of its head.
			local frame = root.CFrame
			local side = if rng:NextNumber() < 0.5 then 1 else -1
			away = (frame.RightVector * side + frame.LookVector * 0.7 + Vector3.yAxis * rng:NextNumber(-0.1, 0.3)).Unit
		end
		local distance = Tug.fleeSpeed(r.species) * C.FLEE_DASH
		if thrown then
			distance += Tug.throwSpeed(r.species) * C.THROW_TIME
		end
		local way = clearWay(pos, away, distance)
		setFlag(r, P.FLAG_THROWN, thrown)
		-- The bite was on the mouth, so the rest of it is that much further along.
		r.pos, r.t0 = pos + way * math.min(r.bite.Magnitude, 0.5 * w.length), now
		r.dir = way
		if hasFlag(r, P.FLAG_DEAD) then
			w.floor = floorUnder(pos)
		end
	end
	if w.angry then
		w.mood, w.moodSince = "back", now -- off it goes, then it comes back at the shark
	end
	w.lastBite = now
	send(w)
end

-- The same when the shark's hold ends with no bite, which it's told.
local function letGo(w: Wound, now: number)
	local holder = w.holder
	if holder then
		release(w, now, false)
		tell(holder, P.RELEASED, w.record.id, 0, 0)
	end
end

-- A shark lets go of whatever it holds: something's taken hold of it (Bitten back).
function WoundService.letGoOf(player: Player)
	local w = holding[player]
	if w then
		letGo(w, workspace:GetServerTimeNow())
	end
end

local function die(w: Wound, now: number)
	local r = w.record
	if hasFlag(r, P.FLAG_DEAD) then
		return
	end
	-- Where it dies, it stays: a carcass sinks from there.
	local pos = WoundService.at(w, now)
	setFlag(r, P.FLAG_DEAD, true)
	setFlag(r, P.FLAG_SCHOOL, false)
	r.pos, r.t0 = pos, now
	w.died = now
	w.floor = floorUnder(pos)
	w.splitting = true
end

-- One bite: `share` of the usual portion comes off near the bite point, and with `whole` at least a chunk. Returns how many
-- chunks came off, and the growth it gave.
local function tear(w: Wound, player: Player, now: number, share: number, whole: boolean): (number, number)
	local r = w.record
	local gap = if hasFlag(r, P.FLAG_DEAD) then math.min(w.gap, 0) else w.gap
	local portion = Growth.byGap(C.PORTION, gap) * share
	local mask, off, eaten = Sections.take(w.data, r.mask, w.wear, r.bite, portion, rng, whole)
	r.mask = mask
	-- What it's worth, up to what fits in the shark in one bite.
	local fits = Growth.byGap(C.CHUNK, gap) * volumeOf(player)
	local gain = GrowthService.feed(player, math.min(w.prey.mass * eaten, fits))
	w.lastBite = now
	local limit = if w.prey.avatar then C.DEATH_SHARE_AVATAR else C.DEATH_SHARE
	if mask ~= 0 and (Sections.left(w.data, mask) <= limit or Sections.headGone(w.data, mask)) then
		die(w, now)
	end
	return off, gain
end

local function newWound(
	species: string,
	prey: EatConfig.Prey,
	school: number,
	index: number,
	pos: Vector3,
	dir: Vector3,
	gap: number,
	bite: Vector3,
	now: number,
	onSchool: boolean
): Wound
	repeat
		lastId = lastId % 65535 + 1
	until not wounds[lastId]
	local s = FishConfig.SPECIES[species]
	local data = Sections.of(species, prey.avatar)
	local w: Wound = {
		record = {
			id = lastId,
			species = species,
			mask = Sections.full(data),
			flags = if onSchool then P.FLAG_SCHOOL else 0,
			holder = 0,
			t0 = now,
			pos = pos,
			dir = dir,
			seed = rng:NextInteger(0, 0xFFFFFFFF),
			school = school,
			index = index,
			bite = bite,
			aim = dir,
			speed = 0,
			top = 0,
		},
		data = data,
		prey = prey,
		length = if s then s.length else data.length,
		wear = {},
		holder = nil,
		gap = gap,
		nextTear = math.huge,
		lastBite = now,
		floor = -math.huge,
		flat = s ~= nil and (s.habitat == "surface" or s.habitat == "air" or s.habitat == "beach"),
		rebite = {},
		died = math.huge,
		fighter = nil,
		fightLength = 0,
		splitting = false,
		angry = nil,
		angryUntil = 0,
		mood = "back",
		moodSince = now,
		aimed = false,
		aimAt = 0,
		sent = nil,
		past = {},
		grip = nil,
		gripSince = 0,
		gripUntil = 0,
		gripPoint = Vector3.zero,
		gripDir = Vector3.zAxis,
		gripShare = 0,
	}
	wounds[lastId] = w
	count += 1
	return w
end

-- Where the mouth is on a creature at pos, heading dir, in its own frame: the bite point, on its body. A mouth that
-- bit from a little way off pulls it in, not out.
local function biteOn(data: Sections.Data, mask: number, pos: Vector3, dir: Vector3, mouth: Vector3): Vector3
	local up = Vector3.yAxis - dir * dir.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	local frame = CFrame.lookAt(pos, pos + dir, up)
	return Sections.onBody(data, mask, frame:PointToObjectSpace(mouth))
end

-- Lets go of the shark a creature has hold of (below).
local endGrip: (w: Wound, now: number) -> ()

local function hold(w: Wound, player: Player, length: number, volume: number, now: number)
	local r = w.record
	if w.grip then
		-- Bitten while it has hold of a shark: it lets go.
		endGrip(w, now)
	end
	if hasFlag(r, P.FLAG_STEERED) then
		-- Caught mid-charge: it goes on from where it is, its own way, with the shark on it.
		local pos, dir = WoundService.at(w, now)
		r.pos, r.dir, r.t0 = pos, dir, now
		setFlag(r, P.FLAG_STEERED, false)
	end
	w.holder = player
	holding[player] = w
	r.holder = player.UserId
	if w.fighter ~= player then
		w.fighter, w.fightLength = player, length
	end
	local dead = hasFlag(r, P.FLAG_DEAD)
	local flesh = if dead then 0 else Sections.left(w.data, r.mask)
	local share = Tug.share(volume, Tug.swimSpeed(length), w.prey.mass, Tug.fleeSpeed(r.species), flesh)
	-- A shark the prey outweighs hangs on and goes where it goes; otherwise the prey hangs from its jaws.
	local slaved = dead or not Tug.towed(share)
	setFlag(r, P.FLAG_HELD, slaved)
	setFlag(r, P.FLAG_THROWN, false)
	if slaved then
		setFlag(r, P.FLAG_SCHOOL, false)
	end
	w.nextTear = now + (if dead then C.TEAR_DEAD else Growth.tearTime(length, w.gap))
end

-- A creature that fights turns on the shark that just bit it, for FIGHT_TIME (Fight back): free, it swims off first.
local function provoke(w: Wound, player: Player, now: number)
	if FishConfig.temper(w.record.species) ~= "fight" or hasFlag(w.record, P.FLAG_DEAD) then
		return
	end
	if w.angry ~= player or w.mood ~= "charge" then
		w.mood, w.moodSince = "back", now
	end
	w.angry = player
	w.angryUntil = now + C.FIGHT_TIME
end

-- How fast it's going at server time t, studs a second, from its path.
local function speedOf(w: Wound, t: number): number
	local r = w.record
	if hasFlag(r, P.FLAG_STEERED) and not w.holder and not w.grip then
		return Tug.steeredSpeed(r, t)
	end
	return (WoundService.at(w, t + 0.05) - WoundService.at(w, t)).Magnitude / 0.05
end

-- It goes after something or away from it, turning toward `aim` and closing on `top` studs a second no better than a
-- player's shark its length (a steered path, FLAG_STEERED; Tug.pathAt), from where it is, heading the way it's heading at
-- the speed it's going (or as given), told to everyone. No snapping round: the user, 2026-11-07, "Give the enemies fair
-- actual turning and movement".
local function steerTo(
	w: Wound,
	aim: Vector3,
	top: number,
	now: number,
	from: Vector3?,
	heading: Vector3?,
	speed: number?
)
	local r = w.record
	local pos, dir = WoundService.at(w, now)
	local going = speed or speedOf(w, now)
	pos, dir = from or pos, heading or dir
	setFlag(r, P.FLAG_THROWN, false)
	setFlag(r, P.FLAG_SCHOOL, false)
	setFlag(r, P.FLAG_STEERED, true)
	r.pos, r.dir, r.t0 = pos, dir, now
	r.aim = if aim.Magnitude > 1e-3 then aim.Unit else dir
	r.speed, r.top = going, top
	send(w)
end

-- Off it swims about `away`, not into a wall, turning to it as it can (steerTo): at its flee speed, or `top`.
local function swimOff(
	w: Wound,
	away: Vector3,
	now: number,
	top: number?,
	from: Vector3?,
	heading: Vector3?,
	speed: number?
)
	local r = w.record
	local pos = from or WoundService.at(w, now)
	away = if away.Magnitude > 1e-3 then away.Unit else r.dir
	local flee = Tug.fleeSpeed(r.species)
	steerTo(w, clearWay(pos, away, flee * C.FLEE_DASH), top or flee, now, from, heading, speed)
end

-- It takes hold of the shark it's after, as a shark takes hold of what it bites (Bitten back): its mouth on the nearest
-- point of the shark's body, for the tear time of the gap as it sees the shark, while the two drag each other. False if it
-- can't (the shark's safe just now, or gone).
local function startGrip(w: Wound, player: Player, now: number): boolean
	if GrowthService.safe(player) then
		return false
	end
	local r = w.record
	local pos, dir = WoundService.at(w, now)
	local point, heading = WoundService.gripOn(player, pos + dir * (C.MOUTH_AHEAD * w.length), pos)
	if not point or not heading then
		return false
	end
	local seconds = WoundService.gripTime(player, w.length, w.prey)
	w.grip, w.gripPoint, w.gripDir = player, point, heading
	w.gripSince, w.gripUntil = now, now + seconds
	w.gripShare = WoundService.gripShare(player, w.prey.mass, r.species)
	-- Bitten, the shark lets go of whatever it holds.
	WoundService.letGoOf(player)
	-- Its path stops where it is; it's on the shark meanwhile, which everyone's told.
	setFlag(r, P.FLAG_STEERED, false)
	setFlag(r, P.FLAG_SCHOOL, false)
	setFlag(r, P.FLAG_THROWN, false)
	r.pos, r.dir, r.t0 = pos, dir, now
	send(w)
	WoundService.fireGrip(P.GRIP_CREATURE, r.id, player, point, heading, w.gripShare, r.seed, seconds)
	return true
end

-- It lets go of the shark it has hold of, where it is, and swims off, to come round again.
endGrip = function(w: Wound, now: number)
	local player = w.grip
	if not player then
		return
	end
	-- Where it is on the shark, going as fast as the shark is: it lets go from there, and turns away as it can.
	local pos, dir = WoundService.at(w, now)
	local root = rootOf(player)
	local speed = if root then root.AssemblyLinearVelocity.Magnitude else 0
	w.grip = nil
	WoundService.fireGrip(P.GRIP_CREATURE, w.record.id, player, Vector3.zero, Vector3.zero, 0, w.record.seed, 0)
	w.mood, w.moodSince = "back", now
	swimOff(w, if root then pos - root.Position else -dir, now, nil, pos, dir, speed)
end

-- A creature with hold of a shark, FIGHT_HZ times a second: when its time's up a piece of the shark comes away and the
-- shark's thrown off, as a shark's bite does (an equal can't kill a shark at its base: FIGHT_LETHAL_GAP).
local function gripStep(w: Wound, now: number)
	local player = w.grip :: Player
	local r = w.record
	if not rootOf(player) or hasFlag(r, P.FLAG_DEAD) then
		endGrip(w, now)
		return
	end
	if now < w.gripUntil then
		return
	end
	local gap = w.gap
	local damage = Growth.byGap(C.FIGHT_DAMAGE, gap)
	endGrip(w, now)
	tell(player, P.GRIP_TORE, P.GRIP_CREATURE, r.id, damage)
	GrowthService.hurt(player, damage, r.species, gap >= C.FIGHT_LETHAL_GAP)
end

-- Lets go of `player`, whatever has hold of it here (it was moved, or it's leaving).
local function releaseGrips(player: Player)
	local now = workspace:GetServerTimeNow()
	for _, w in wounds do
		if w.grip == player then
			endGrip(w, now)
		end
	end
end

-- One look at a creature fighting back, FIGHT_HZ times a second: it gives up, swims off, charges, re-aims or bites.
local function fightStep(w: Wound, now: number)
	local r = w.record
	if w.grip then
		gripStep(w, now)
		return
	end
	local player = w.angry
	if not player or w.holder then
		return -- in a shark's jaws it struggles, and fights on once it's free
	end
	if hasFlag(r, P.FLAG_DEAD) then
		w.angry = nil
		return
	end
	local root = rootOf(player)
	local pos, dir = WoundService.at(w, now)
	local offset = if root then root.Position - pos else -dir
	if not root or now >= w.angryUntil or offset.Magnitude > C.FIGHT_GIVE_UP then
		-- It's had enough (or the shark's gone): it turns away and slows to a cruise, to heal in time.
		w.angry = nil
		swimOff(w, -offset, now, Tug.fleeSpeed(r.species) * C.CRUISE)
		return
	end
	local charge = Tug.chargeSpeed(r.species)
	if w.mood == "back" then
		-- Never from out of the water: a charge would carry it through the air.
		if now - w.moodSince < C.FIGHT_BACK or (not w.flat and pos.Y > Tug.waterTop(pos.X, pos.Z, now)) then
			return
		end
		w.mood, w.moodSince = "charge", now
		w.aimed = false -- so it's aimed below
	end
	local _, _, length = GrowthService.get(player)
	local nose = pos + dir * (0.5 * w.length)
	if w.aimed and (root.Position - nose).Magnitude < C.FIGHT_BITE_REACH * (length + 0.5 * w.length) then
		-- It bites: it takes hold, as a shark does (gripStep tears and lets go). If it can't, it swims off to come again.
		if not startGrip(w, player, now) then
			w.mood, w.moodSince = "back", now
			swimOff(w, pos - root.Position, now)
		end
		return
	end
	if now - w.moodSince > C.FIGHT_CHARGE then
		-- Missed: on it goes past, and comes round again.
		w.mood, w.moodSince = "back", now
		swimOff(w, dir, now)
		return
	end
	-- Aimed a little ahead of the shark: it turns toward that and speeds up as it can (steerTo), and it's re-aimed only
	-- once the shark's moved FIGHT_AIM_DEG off its aim, and no more often than every FIGHT_AIM_EVERY, so a charge costs a
	-- record or a few, not one a step.
	local goal = root.Position + root.AssemblyLinearVelocity * C.FIGHT_LEAD
	local want = goal - pos
	want = if want.Magnitude > 1e-3 then want.Unit else dir
	if not w.aimed or (now >= w.aimAt and want:Dot(r.aim) < math.cos(math.rad(C.FIGHT_AIM_DEG))) then
		-- Never through the world: with something between it and the shark it breaks off, to come round again.
		if workspace:Raycast(pos, goal - pos, rayParams) then
			w.mood, w.moodSince = "back", now
			swimOff(w, pos - root.Position, now)
			return
		end
		w.aimed, w.aimAt = true, now + C.FIGHT_AIM_EVERY
		steerTo(w, want, charge, now)
	end
end

-- A shark bites a creature out of its school or the hunters (`mode` from Growth.eatMode), a creature that isn't bitten
-- yet. Returns the bitten creature's id, or nil if there's no room for another.
function WoundService.begin(
	player: Player,
	species: string,
	prey: EatConfig.Prey,
	school: number,
	index: number,
	pos: Vector3,
	dir: Vector3,
	mode: string,
	gap: number,
	now: number,
	mouth: Vector3 -- where the claim says the mouth was
): number?
	if count >= C.MAX_WOUNDED then
		return nil
	end
	local _, _, length = GrowthService.get(player)
	-- Too big to care, it carries on along its school's path, with the shark on it or not. Anything lighter leaves it.
	local share = Tug.share(volumeOf(player), Tug.swimSpeed(length), prey.mass, Tug.fleeSpeed(species), 1)
	local onSchool = school ~= 0 and gap >= C.UNFAZED_GAP and (mode == "nick" or Tug.towed(share))
	local way = if onSchool then dir else clearWay(pos, dir, Tug.fleeSpeed(species) * C.FLEE_DASH)
	local w = newWound(species, prey, school, index, pos, way, gap, Vector3.zero, now, onSchool)
	w.record.bite = biteOn(w.data, w.record.mask, pos, dir, mouth)
	if mode == "nick" then
		local off, gain = tear(w, player, now, 1, false)
		provoke(w, player, now)
		send(w)
		tell(player, P.NICKED, w.record.id, off, gain)
	else
		hold(w, player, length, volumeOf(player), now)
		provoke(w, player, now)
		send(w)
	end
	return w.record.id
end

-- A shark bites a creature already bitten, from where and when the claim says (`frame`, `t`; EatService checked them).
-- Answers it with a result itself.
function WoundService.bite(player: Player, id: number, t: number, frame: CFrame)
	local w = wounds[id]
	local body, _, length, class = GrowthService.get(player)
	-- Not what has hold of you: in its jaws you can't bite it back, as what you hold can't bite you. A bite from before it
	-- took hold, or just after (GRIP_GRACE, for a client the news hadn't reached), counts however late it arrives, and it
	-- lets go.
	if
		not w
		or not body
		or w.prey.vehicle -- (none is ever bitten: one from before that rule)
		or holding[player]
		or w.holder == player
		or (w.grip == player and t >= w.gripSince + C.GRIP_GRACE)
	then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	local now = workspace:GetServerTimeNow()
	if now < (w.rebite[player] or 0) then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	local pos, dir = WoundService.at(w, t)
	local mouth = Growth.mouth(frame, length)
	local volume = volumeOf(player)
	local mode, gap = Growth.eatMode(length, volume, class, w.length, w.prey)
	local r = w.record
	if hasFlag(r, P.FLAG_DEAD) then
		gap = math.min(gap, 0)
		mode = if gap < 0 then mode else "tussle"
	elseif w.fighter == player and length <= w.fightLength * C.FIGHT_GROWN then
		-- A fight stays a fight until it's dead: what each bite feeds you doesn't make the rest of it go down whole.
		mode, gap = "tussle", w.gap
	end
	-- In reach, as a fish in a school is: where it was when the client saw it, or where its holder has it now. What's
	-- left of it to go down whole is a spine; a fight, its real body, the chunks still on.
	local reached = if Growth.isWhole(mode)
		then Growth.inReachOf(
			mouth,
			frame.LookVector,
			length,
			pos,
			dir,
			w.length,
			C.BITE_REACH + C.TOLERANCE,
			C.SERVER_CONE
		)
		else Growth.bodyInReach(
			mouth,
			frame.LookVector,
			length,
			pos,
			dir,
			w.length,
			w.data,
			r.mask,
			C.FIGHT_REACH + C.TOLERANCE,
			C.SERVER_CONE
		)
	if not reached then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	if mode == "needs" then
		tell(player, P.TOO_BIG, id, 0, C.needsClass(w.prey))
		return
	end
	if mode ~= "tussle" and mode ~= "nick" then
		-- Small next to this shark: down it goes, what's left of it, bones and all.
		local rest = Sections.left(w.data, r.mask)
		local gain = GrowthService.swallow(player, w.prey.mass * rest)
		r.mask = 0
		setFlag(r, P.FLAG_SWALLOWED, true)
		local other = w.holder
		if other then
			tell(other, P.RELEASED, id, 0, 0)
		end
		finish(w, now, false)
		tell(player, P.FINISHED, id, 0, gain)
		return
	end
	w.gap = gap
	r.bite = biteOn(w.data, r.mask, pos, dir, mouth)
	if w.holder or mode == "nick" then
		-- Someone else has it, or it's too big to hold: a bite and off again.
		local off, gain = tear(w, player, now, if w.holder then C.SCAVENGE else 1, false)
		w.rebite[player] = now + C.REBITE
		if r.mask == 0 then
			local other = w.holder
			if other then
				tell(other, P.FINISHED, id, 0, 0)
			end
			finish(w, now, false)
			tell(player, P.FINISHED, id, 0, gain)
		else
			provoke(w, player, now)
			send(w)
			tell(player, P.NICKED, id, off, gain)
		end
		return
	end
	hold(w, player, length, volume, now)
	provoke(w, player, now)
	send(w)
	tell(player, P.LATCHED, id, 0, gap)
end

-- Whether a shark is holding something.
function WoundService.isHolding(player: Player): boolean
	return holding[player] ~= nil
end

-- Forgets every bitten creature (the spawner cleared every school).
function WoundService.clear()
	for _, w in wounds do
		local gripped = w.grip
		if gripped then
			w.grip = nil
			WoundService.fireGrip(P.GRIP_CREATURE, w.record.id, gripped, Vector3.zero, Vector3.zero, 0, 0, 0)
		end
		setFlag(w.record, P.FLAG_GONE, true)
		send(w)
		local holder = w.holder
		if holder then
			tell(holder, P.RELEASED, w.record.id, 0, 0)
		end
	end
	table.clear(wounds)
	table.clear(holding)
	count = 0
end

-- For Studio's playtests.
-- Where a shark could bite what's left of a bitten creature, at server time t, in the world: the middle of its biggest
-- chunk still on, or its middle if none is (for tests and Studio tools).
local function bitePoint(w: Wound, t: number): Vector3
	local pos, dir = WoundService.at(w, t)
	local best, bestShare = nil :: Vector3?, -1
	for i, chunk in w.data.chunks do
		if Sections.has(w.record.mask, i) and chunk.share > bestShare then
			local c = chunk.centre
			best, bestShare = Vector3.new(c[1], c[2], c[3]), chunk.share
		end
	end
	if not best then
		return pos
	end
	local up = Vector3.yAxis - dir * dir.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	return (CFrame.lookAt(pos, pos + dir, up):PointToWorldSpace(best * (w.length / math.max(w.data.length, 1e-3))))
end

function WoundService.summary(): { { [string]: any } }
	local out: { { [string]: any } } = {}
	for id, w in wounds do
		local now = workspace:GetServerTimeNow()
		local pos, dir = WoundService.at(w, now)
		local on = bitePoint(w, now)
		table.insert(
			out,
			{
				id = id,
				species = w.record.species,
				mask = w.record.mask,
				left = Sections.left(w.data, w.record.mask),
				chunks = #w.data.chunks,
				flags = w.record.flags,
				holder = w.record.holder,
				gap = w.gap,
				x = pos.X,
				y = pos.Y,
				z = pos.Z,
				dx = dir.X,
				dy = dir.Y,
				dz = dir.Z,
				bx = on.X,
				by = on.Y,
				bz = on.Z,
				angry = if w.angry then w.angry.UserId else 0,
				grip = if w.grip then w.grip.UserId else 0,
				mood = w.mood,
			} :: { [string]: any }
		)
	end
	return out
end

function WoundService.start(queueRespawn: (number, number, number) -> ())
	respawn = queueRespawn
	local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = if world then { world } else {}

	GrowthService.onHurt(function(player: Player)
		local w = holding[player]
		if w then
			letGo(w, workspace:GetServerTimeNow())
		end
	end)
	-- Moved by the server, a shark lets go: it would bring what hangs from it along, or be hauled straight back to what
	-- it hangs from.
	SharkService.onTeleport(function(player: Player)
		local w = holding[player]
		if w then
			letGo(w, workspace:GetServerTimeNow())
		end
		releaseGrips(player)
	end)

	local elapsed = 0
	local fought = 0
	Probe.connect(RunService.Heartbeat, "WoundService", function(dt)
		local now = workspace:GetServerTimeNow()
		-- What fights back looks at the shark it's after FIGHT_HZ times a second.
		fought += dt
		if fought >= 1 / C.FIGHT_HZ then
			fought = 0
			for _, w in wounds do
				if w.angry or w.grip then
					fightStep(w, now)
				end
			end
		end
		-- The bites: when the thrashing's over a chunk comes away, the prey's thrown out of the mouth and the shark's free,
		-- to go back for the next.
		for player, w in holding do
			if not rootOf(player) then
				release(w, now, false)
				continue
			end
			if now >= w.nextTear then
				local r = w.record
				local off, gain = tear(w, player, now, 1, true)
				if r.mask == 0 then
					finish(w, now, false)
					tell(player, P.FINISHED, r.id, 0, gain)
				else
					release(w, now, true)
					tell(player, P.TORE, r.id, off, gain)
				end
			end
		end
		elapsed += dt
		if elapsed < 1 then
			return
		end
		elapsed = 0
		-- Once a second: carcasses rot away, and prey left alone long enough heals and rejoins its school.
		for _, w in wounds do
			if w.holder then
				continue
			end
			local r = w.record
			-- Nothing swims through the world: one swimming free that would meet it within WALL_AHEAD seconds turns
			-- off along a way that's clear (a new path, told to everyone once).
			if not hasFlag(r, P.FLAG_DEAD) and not hasFlag(r, P.FLAG_SCHOOL) and not w.grip then
				local pos = WoundService.at(w, now)
				local travel = WoundService.at(w, now + C.WALL_AHEAD) - pos
				if travel.Magnitude > 1 then
					local way = travel.Unit
					local hit = workspace:Raycast(pos, travel + way * (0.5 * w.length), rayParams)
					if hit then
						if w.angry then
							w.mood, w.moodSince = "back", now
						end
						swimOff(w, way - hit.Normal * (2 * way:Dot(hit.Normal)), now)
					end
				end
			end
			if hasFlag(r, P.FLAG_DEAD) then
				if now - w.died >= C.CARCASS_TIME then
					r.mask = 0
					finish(w, now, false)
				end
			elseif now - w.lastBite >= C.HEAL_TIME then
				local pos = WoundService.at(w, now)
				local clear = true
				for _, player in Players:GetPlayers() do
					local root = rootOf(player)
					if root and (root.Position - pos).Magnitude < C.RESPAWN_CLEAR then
						clear = false
						break
					end
				end
				if clear then
					finish(w, now, true)
				end
			end
		end
	end)

	Players.PlayerAdded:Connect(function(player)
		for _, w in wounds do
			send(w, player)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		local w = holding[player]
		if w then
			release(w, workspace:GetServerTimeNow(), false)
		end
		releaseGrips(player)
		for _, other in wounds do
			other.rebite[player] = nil
			if other.angry == player then
				other.angry = nil
			end
			if other.fighter == player then
				other.fighter = nil
			end
		end
	end)
end

return WoundService
