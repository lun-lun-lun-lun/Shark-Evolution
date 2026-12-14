--!strict
--!native
-- Spec: wiki/systems/eating-and-bites.md (The tug)
-- A shark and the prey in its jaws drag each other, depending on who's going faster and who's stronger. Each has a pull,
-- mass^(2/3) times its speed, and the two move at their velocities weighted by those pulls:
--   v = (Ps · Vs + Pp · Vp) / (Ps + Pp)
-- so the stronger and faster one has its way, and it shifts as the prey loses pieces. Pure, and the same everywhere: where a bitten creature is comes from its record and the server
-- clock, or from the shark holding it, so nothing about it is sent per frame.

local EatConfig = require(script.Parent.EatConfig)
local EatProtocol = require(script.Parent.EatProtocol)
local FishConfig = require(script.Parent.Parent.Fish.FishConfig)
local MovementConfig = require(script.Parent.Parent.Movement.MovementConfig)
local Swell = require(script.Parent.Parent.Water.Swell)
local WaterConfig = require(script.Parent.Parent.Water.WaterConfig)

local C = EatConfig
local M = MovementConfig

local Tug = {}

-- A bitten creature: what the server tells everyone when its state changes (Wounded).
export type Record = {
	id: number, -- u16
	species: string,
	mask: number, -- u32: which chunks are still on (Sections)
	flags: number, -- EatProtocol's FLAG_*
	holder: number, -- the UserId of the shark holding it, or 0
	t0: number, -- server time its path starts from
	pos: Vector3, -- where it was then
	dir: Vector3, -- which way it was headed then, a unit vector
	seed: number, -- u32
	school: number, -- u16: the school it came from, or 0
	index: number, -- u8: its place in the school
	bite: Vector3, -- where its holder has it, in its own frame (X right, Y up, -Z ahead)
	-- On a steered path (FLAG_STEERED; Tug.steer): the way it's turning toward, a unit vector, its speed at t0 and the speed
	-- it's closing on, studs a second. Unused otherwise.
	aim: Vector3,
	speed: number,
	top: number,
}

local TWO_PI = 2 * math.pi

-- A number from -1 to 1 that wanders slowly with x, the same everywhere for a seed: two sines at unrelated rates.
local function wander(seed: number, x: number): number
	local a = (seed % 1000) / 1000 * TWO_PI
	local b = (seed % 777) / 777 * TWO_PI
	return 0.62 * math.sin(x + a) + 0.38 * math.sin(2.3 * x + b)
end

-- The prey's own speed when it's fighting: its cruise, times FLEE_SPEED, within limits.
function Tug.fleeSpeed(species: string): number
	local s = FishConfig.SPECIES[species]
	local cruise = if s then s.speed * s.length else 5
	return math.clamp(cruise * C.FLEE_SPEED, C.FLEE_MIN, C.FLEE_MAX)
end

-- Which way a fighting creature pulls at time t: its way when it was caught, wandering, thrashing side to side.
function Tug.pullDirection(dir: Vector3, seed: number, t: number): Vector3
	local yaw = C.FLEE_WANDER * wander(seed, 0.8 * t) + math.rad(C.THRASH_DEG) * math.sin(TWO_PI * C.THRASH_HZ * t)
	local rise = 0.25 * wander(seed + 17, 0.5 * t)
	local c, s = math.cos(yaw), math.sin(yaw)
	local x, z = dir.X * c - dir.Z * s, dir.X * s + dir.Z * c
	local v = Vector3.new(x, dir.Y + rise, z)
	local m = v.Magnitude
	return if m > 1e-6 then v / m else dir
end

-- How hard something pulls: mass^(2/3) times how fast it's going, at the least a crawl.
function Tug.strength(mass: number, speed: number): number
	return math.max(mass, 1e-3) ^ (2 / 3) * math.max(speed, 1)
end

-- How fast a shark's length counts for in a tug: the swim speed of a shark built that long, so a grown shark pulls harder
-- than its own speed alone would (growth.md).
function Tug.swimSpeed(length: number): number
	return M.SWIM_SPEED * (length / M.REFERENCE_LENGTH) ^ M.SPEED_SIZE_EXPONENT
end

-- The prey's share of the tug, 0 to 1: its strength, by what's left of it (none once it's dead), against the shark's.
function Tug.share(sharkVolume: number, sharkSpeed: number, preyMass: number, preySpeed: number, flesh: number): number
	local prey = Tug.strength(preyMass, preySpeed) * math.clamp(flesh, 0, 1)
	return prey / (Tug.strength(sharkVolume, sharkSpeed) + prey)
end

-- Whether a shark so weak next to its prey just hangs on and is towed.
function Tug.towed(share: number): boolean
	return share >= C.TOW_AT
end

-- How hard a creature throws itself about, studs a second: a shark as hard as a shark its length swims (Tug.swimSpeed),
-- anything else FLEE_SPEED times its own cruise, with no floor, so a slow, soft thing like a sunfish is weak for its size.
function Tug.power(species: string): number
	local s = FishConfig.SPECIES[species]
	if not s then
		return 5 * C.FLEE_SPEED
	end
	if s.meshFrom == "SharkMeshes" then
		return Tug.swimSpeed(s.length)
	end
	return math.max(s.speed * s.length * C.FLEE_SPEED, 1)
end

-- How much one throws the other about when the two are joined at a bite, as the prey's share, 0 to 1: its mass^(2/3) ×
-- its power, by what's left of it, against the shark's mass^(2/3) × what a shark its length swims (the user, 2026-11-07: "a
-- mola mola wouldnt be throwing me around really but a cretoxyrhina would be throwing me around mostly"). The bitten spot
-- swinging as the prey struggles moves the shark by this much, and the shark's head thrashing moves the prey by the rest.
function Tug.throwShare(
	sharkVolume: number,
	sharkLength: number,
	preyMass: number,
	species: string,
	flesh: number
): number
	return Tug.share(sharkVolume, Tug.swimSpeed(sharkLength), preyMass, Tug.power(species), flesh)
end

-- Where something biting a shark is (a creature fighting back, a hunter): its mouth on `point` of the shark's body and facing
-- `heading`, both in the shark's frame `victim`, its head whipped `wobble` radians about its up at the mouth. Its middle is
-- MOUTH_AHEAD of its `length` behind its mouth, as a shark's is. The same on the server and every client.
function Tug.gripFrame(victim: CFrame, point: Vector3, heading: Vector3, length: number, wobble: number): CFrame
	local mouth = victim:PointToWorldSpace(point)
	local dir = victim:VectorToWorldSpace(heading)
	dir = if dir.Magnitude > 1e-6 then dir.Unit else victim.LookVector
	local up = Vector3.yAxis - dir * dir.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	return CFrame.lookAt(mouth, mouth + dir, up)
		* CFrame.Angles(0, wobble, 0)
		* CFrame.new(0, 0, C.MOUTH_AHEAD * length)
end

-- How far a biter's head is whipped at server time t, radians, from its seed's phase (Tug.gripFrame).
function Tug.gripWobble(seed: number, t: number): number
	return math.rad(C.GRIP_WOBBLE_DEG) * math.sin(TWO_PI * C.GRIP_WOBBLE_HZ * t + (seed % 628) / 100)
end

-- How fast a creature charges the shark it's fighting (WoundService, Fight back), studs a second: FIGHT_PACE times what a
-- shark its length swims, at least its flee speed and at most FIGHT_PACE_MAX.
function Tug.chargeSpeed(species: string): number
	local s = FishConfig.SPECIES[species]
	return math.clamp(C.FIGHT_PACE * Tug.swimSpeed(if s then s.length else 5), Tug.fleeSpeed(species), C.FIGHT_PACE_MAX)
end

-- How a creature that goes after a shark handles (the user, 2026-11-07: "Give the enemies fair actual turning and movement.
-- Make it somewhat worse handling than players so it feels fair"): its turn rate, radians a second, and how fast its speed
-- closes on what it wants, a share of the gap a second: ENEMY_TURN and ENEMY_ACCEL of what a player's shark its length
-- does (MovementConfig TURN_RATE by size, ACCEL).
function Tug.handling(length: number): (number, number)
	local turn = M.TURN_RATE * (math.max(length, 0.5) / M.REFERENCE_LENGTH) ^ M.TURN_SIZE_EXPONENT
	return turn * C.ENEMY_TURN, M.ACCEL * C.ENEMY_ACCEL
end

-- A steered path (FLAG_STEERED), u seconds on: from heading `dir` at `speed`, the heading turns toward `aim` at the
-- creature's turn rate, in the plane the two span, and the speed closes on `top` at its acceleration; once facing `aim`
-- it goes straight. Returns how far it's gone, its heading and its speed, in closed form, the same everywhere.
local function steer(record: Record, u: number): (Vector3, Vector3, number)
	local s = FishConfig.SPECIES[record.species]
	local w, k = Tug.handling(if s then s.length else 5)
	local dir, aim, top = record.dir, record.aim, record.top
	local d = top - record.speed
	local c = math.clamp(dir:Dot(aim), -1, 1)
	local angle = math.acos(c)
	local side = aim - dir * c
	if side.Magnitude < 1e-4 then
		-- Straight ahead, or straight behind: behind, it turns round sideways, level.
		side = if angle > 1 then dir:Cross(Vector3.yAxis) else Vector3.zero
		if angle > 1 and side.Magnitude < 1e-4 then
			side = dir:Cross(Vector3.xAxis)
		end
	end
	side = if side.Magnitude > 1e-6 then side.Unit else Vector3.zero
	local turnTime = if w > 1e-6 and side.Magnitude > 0 then angle / w else 0
	local speed = top - d * math.exp(-k * u)
	if turnTime <= 0 then
		-- Already facing it: straight on, speeding up or slowing.
		return dir * (top * u - d * (1 - math.exp(-k * u)) / k), dir, speed
	end
	-- Turning, for x seconds: ∫ (top - d·e^(-ks)) (cos ws, sin ws) ds, along dir and side.
	local x = math.min(u, turnTime)
	local e = math.exp(-k * x)
	local sw, cw = math.sin(w * x), math.cos(w * x)
	local q = k * k + w * w
	local ac = top * sw / w - d * (e * (w * sw - k * cw) + k) / q
	local bs = top * (1 - cw) / w - d * (w - e * (k * sw + w * cw)) / q
	if u <= turnTime then
		return dir * ac + side * bs, dir * cw + side * sw, speed
	end
	-- Then straight on along `aim`.
	local straight = top * (u - turnTime) - d * (e - math.exp(-k * u)) / k
	return dir * ac + side * bs + aim * straight, aim, speed
end

-- How fast a creature on a steered path is going at server time t (its record's speed closing on its top).
function Tug.steeredSpeed(record: Record, t: number): number
	local s = FishConfig.SPECIES[record.species]
	local _, k = Tug.handling(if s then s.length else 5)
	return record.top - (record.top - record.speed) * math.exp(-k * math.max(t - record.t0, 0))
end

-- How fast a creature comes out of a mouth, studs a second.
function Tug.throwSpeed(species: string): number
	local s = FishConfig.SPECIES[species]
	return math.clamp(C.THROW_SPEED * (if s then s.length else 5), C.THROW_MIN, C.THROW_MAX)
end

-- How far along its first heading a throw has carried a creature, u seconds after it left the mouth.
local function thrown(record: Record, u: number): number
	if bit32.band(record.flags, EatProtocol.FLAG_THROWN) == 0 then
		return 0
	end
	local speed = Tug.throwSpeed(record.species)
	if bit32.band(record.flags, EatProtocol.FLAG_DEAD) ~= 0 then
		speed *= C.THROW_DEAD
	end
	return speed * C.THROW_TIME * (1 - math.exp(-u / C.THROW_TIME))
end

-- The top of the water at (x, z) at server time t, as the sharks' movement has it.
local function waterTop(x: number, z: number, t: number): number
	return WaterConfig.SEA_LEVEL_Y + Swell.height(x, z, t)
end
Tug.waterTop = waterTop

-- Seconds until something `rise` studs above the water, going up at `vy` studs a second, falls back to it.
local function fallTime(rise: number, vy: number): number
	local g = M.AIR_GRAVITY
	return (vy + math.sqrt(math.max(vy * vy + 2 * g * rise, 0))) / g
end

-- How fast it left the mouth, studs a second: its throw's speed, or nothing if it wasn't thrown.
local function flingSpeed(record: Record): number
	if bit32.band(record.flags, EatProtocol.FLAG_THROWN) == 0 then
		return 0
	end
	local speed = Tug.throwSpeed(record.species)
	if bit32.band(record.flags, EatProtocol.FLAG_DEAD) ~= 0 then
		speed *= C.THROW_DEAD
	end
	return speed
end

-- A dash that slows, then a slow arc, from `from` along `dir`, u seconds on, with the throw's fling on top if `fling`.
local function swim(record: Record, from: Vector3, dir: Vector3, u: number, fling: boolean): (Vector3, Vector3)
	local speed = Tug.fleeSpeed(record.species)
	local dash = C.FLEE_DASH
	-- The distance along the first heading, slowing from the flee speed to the cruise.
	local cruise = C.CRUISE * speed
	local along = (speed - cruise) * dash * (1 - math.exp(-u / dash)) + (if fling then thrown(record, u) else 0)
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local mag = side.Magnitude
	side = if mag > 1e-6 then side / mag else Vector3.xAxis
	-- The arc, closed form: a circle at the cruise speed.
	local omega = 0.12 + 0.25 * math.abs(wander(record.seed, 1))
	local turn = if record.seed % 2 == 0 then 1 else -1
	local a = omega * u
	local sa, ca = math.sin(a), math.cos(a)
	return from + dir * (along + cruise * sa / omega) + side * (turn * cruise * (1 - ca) / omega),
		dir * ca + side * (turn * sa)
end

-- Kept under the water: no nearer its top than UNDER_TOP of the creature's length, or `deep` if that's nearer; heading
-- level at most there, as a unit vector (`dir` if it's none).
local function underTop(record: Record, pos: Vector3, heading: Vector3, dir: Vector3, t: number, deep: number)
	local species = FishConfig.SPECIES[record.species]
	local cap = waterTop(pos.X, pos.Z, t) - math.min(C.UNDER_TOP * (if species then species.length else 5), deep)
	if pos.Y > cap then
		pos = Vector3.new(pos.X, cap, pos.Z)
		heading = Vector3.new(heading.X, math.min(heading.Y, 0), heading.Z)
	end
	local m = heading.Magnitude
	return pos, if m > 1e-6 then heading / m else dir
end

-- Where a creature on a free path is at server time t, and which way it's headed. A dash that slows, then a slow arc,
-- with a fling on top if it's just been thrown; going after a shark or turning away from it (FLAG_STEERED), a steered
-- path, turning and speeding up no better than a player's shark its length. Nothing changes height on the surface or in
-- the air, where flat is true. What lives under the water never comes
-- up out of it: let go in the air, by a shark that leapt, it falls back in under the air's gravity, carried along by the
-- throw, and swims on from where it went in, heading down DIVE for each stud along (the user, 2026-11-07: let go in the
-- air, they "started swimming in the air"); let go under the water, it comes up no nearer the top than UNDER_TOP of its
-- length, or than it was let go if that was nearer.
function Tug.pathAt(record: Record, t: number, flat: boolean): (Vector3, Vector3)
	local u = math.max(t - record.t0, 0)
	local dir = record.dir
	if bit32.band(record.flags, EatProtocol.FLAG_STEERED) ~= 0 then
		local gone, heading = steer(record, u)
		local pos = record.pos + gone
		if flat then
			local level = Vector3.new(heading.X, 0, heading.Z)
			return Vector3.new(pos.X, record.pos.Y, pos.Z), if level.Magnitude > 1e-6 then level.Unit else dir
		end
		local deep = math.max(waterTop(record.pos.X, record.pos.Z, record.t0) - record.pos.Y, 0)
		return underTop(record, pos, heading, dir, t, deep)
	end
	if flat then
		local pos, heading = swim(record, record.pos, dir, u, true)
		pos = Vector3.new(pos.X, record.pos.Y, pos.Z)
		heading = Vector3.new(heading.X, 0, heading.Z)
		local m = heading.Magnitude
		return pos, if m > 1e-6 then heading / m else dir
	end
	local start = record.pos
	local from, way, entered = start, dir, 0
	local above = start.Y - waterTop(start.X, start.Z, record.t0)
	local deep = math.max(-above, 0)
	if above > 0 then
		local level = Vector3.new(dir.X, 0, dir.Z)
		level = if level.Magnitude > 1e-6 then level.Unit else Vector3.new(0, 0, -1)
		local across = math.sqrt(math.max(1 - dir.Y * dir.Y, 0))
		local vy = flingSpeed(record) * dir.Y
		local g = M.AIR_GRAVITY
		local hit = fallTime(above, vy)
		local function flight(s: number): Vector3
			local along = thrown(record, s) * across
			return Vector3.new(start.X + level.X * along, start.Y + vy * s - 0.5 * g * s * s, start.Z + level.Z * along)
		end
		if u < hit then
			local now = flight(u)
			local ahead = flight(u + 0.05) - now
			return now, if ahead.Magnitude > 1e-6 then ahead.Unit else level
		end
		from, way, entered = flight(hit), (level - Vector3.yAxis * C.DIVE).Unit, hit
	end
	local pos, heading = swim(record, from, way, u - entered, entered == 0)
	return underTop(record, pos, heading, dir, t, deep)
end

-- Where a carcass is at server time t: sinking from where it died or was last thrown, slowly, to `floor`. One let go
-- in the air falls to the water first, under the air's gravity.
function Tug.sinkAt(record: Record, t: number, length: number, floor: number): Vector3
	local u = math.max(t - record.t0, 0)
	local start = record.pos + record.dir * thrown(record, u)
	local above = record.pos.Y - waterTop(record.pos.X, record.pos.Z, record.t0)
	local y: number
	if above > 0 then
		local hit = fallTime(above, 0)
		if u < hit then
			return Vector3.new(start.X, record.pos.Y - 0.5 * M.AIR_GRAVITY * u * u, start.Z)
		end
		y = record.pos.Y - above - C.SINK_SPEED * length * (u - hit)
	else
		y = start.Y - C.SINK_SPEED * length * u
	end
	return Vector3.new(start.X, math.max(y, floor), start.Z)
end

return Tug
