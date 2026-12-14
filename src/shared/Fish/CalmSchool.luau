--!strict
--!native
-- Spec: wiki/systems/fish-simulation.md (Tier A: calm schools)
-- Where each fish of a calm school is at server time t, from the school's record alone, so the server and every
-- client agree without anything being stepped or sent per frame. The school's anchor laps an ellipse round its centre
-- that rises and dips twice a lap. Each fish keeps a place in the school's moving frame (forward along the path, up,
-- right) and wanders slowly round it. Every per-fish number comes from hash32, built from bit32, never from Random.
-- Species on the beach, on the surface or crawling the seabed keep a flat formation, and those on the surface ride the
-- swell (the same function of position and server time everywhere, D15), level. A school keeps its room by how long its
-- fish are drawn (drawScale), which is for the eye: what they are for eating goes by their real length. A school a shark
-- disturbs scatters (CalmSchool.scatter): its fish dart sideways away from the shark and come back, from numbers the
-- server sends once, so it's still a function of the clock.

local FishConfig = require(script.Parent.FishConfig)
local WaterConfig = require(script.Parent.Parent.Water.WaterConfig)
local Swell = require(script.Parent.Parent.Water.Swell)

local CalmSchool = {}

export type Record = {
	id: number, -- u16
	species: string, -- a key of FishConfig.SPECIES
	count: number, -- fish, 1 to FishConfig.MAX_COUNT
	seed: number, -- u32
	spawnTime: number, -- the server time the path starts from
	center: Vector3, -- the middle of the path
	radiusX: number, -- the path's half-widths before the yaw, studs
	radiusZ: number,
	rise: number, -- how far the path rises and dips, studs
	yaw: number, -- the path's turn about +Y, radians
	speed: number, -- studs a second along the path; negative laps the other way
	alive: number, -- u32, one bit per fish
}

export type School = {
	record: Record,
	species: FishConfig.Species,
	count: number,
	bodyRadius: number, -- the radius of the sphere holding one whole drawn fish of average size, studs
	spread: number, -- the formation's radius, studs
	omega: number, -- radians a second round the path
	phase: number,
	risePhase: number,
	cosYaw: number,
	sinYaw: number,
	wander: number, -- studs
	flat: boolean, -- no height in the formation or the wander (the beach, the surface, crabs on the seabed)
	surface: number?, -- riding the swell this many studs above it, if set
	baseX: { number }, -- each fish's place: right, up, forward
	baseY: { number },
	baseZ: { number },
	freqX: { number },
	freqY: { number },
	freqZ: { number },
	phaseX: { number },
	phaseY: { number },
	phaseZ: { number },
	wiggle: { number }, -- each fish's tail-beat phase, for the look
	scale: { number }, -- each fish's size, a share of its species'
	-- Its last scatter (CalmSchool.scatter): the server time it begins (-math.huge for none), each fish's offset at its
	-- farthest, sideways (studs, X and Z), and the farthest any goes.
	scatterAt: number,
	scatterX: { number },
	scatterZ: { number },
	scatterReach: number,
	-- Fish shoved off their places (CalmSchool.push), by their index; nil until one is. And how far any of them can be
	-- from its place, until when (server time).
	pushes: { [number]: Push }?,
	pushReach: number,
	pushUntil: number,
}

-- A fish shoved off its place: from server time `at` it's `from` off it, moving at `velocity` (studs, studs a second),
-- and eases back (CalmSchool.shoved). `before` is the shove it replaced, for looking back before `at`.
export type Push = {
	at: number,
	from: Vector3,
	velocity: Vector3,
	before: Push?,
}

local TWO_PI = 2 * math.pi
local TWO_POW_32 = 4294967296
local SCHOOL_SLOT = 64 -- per-fish draws use slots 0..MAX_COUNT-1; the school's own use this one

-- a × b mod 2^32, exactly: in 16-bit halves, so no product passes 2^53.
local function mul32(a: number, b: number): number
	local aLo, aHi = bit32.band(a, 0xFFFF), bit32.rshift(a, 16)
	local bLo, bHi = bit32.band(b, 0xFFFF), bit32.rshift(b, 16)
	local cross = bit32.band(aHi * bLo + aLo * bHi, 0xFFFF)
	return bit32.band(cross * 65536 + aLo * bLo, 0xFFFFFFFF)
end

-- MurmurHash3's finaliser: every input bit flips about half the output bits.
local function fmix32(h: number): number
	h = bit32.bxor(h, bit32.rshift(h, 16))
	h = mul32(h, 0x85EBCA6B)
	h = bit32.bxor(h, bit32.rshift(h, 13))
	h = mul32(h, 0xC2B2AE35)
	return bit32.bxor(h, bit32.rshift(h, 16))
end

-- A 32-bit integer hash of (seed, i), the same on every platform and engine version.
function CalmSchool.hash32(seed: number, i: number): number
	return fmix32(bit32.bxor(seed, mul32(i + 1, 0x9E3779B1)))
end

-- Draw k (0-15) of slot `slot` from seed, in [0, 1).
local function unit(seed: number, slot: number, k: number): number
	return CalmSchool.hash32(seed, slot * 16 + k) / TWO_POW_32
end
CalmSchool.unit = unit

-- How long a species is drawn, studs: its real length, for what eats it, times its draw scale, for seeing it.
function CalmSchool.drawnLength(species: FishConfig.Species): number
	return species.length * (species.drawScale or 1)
end

-- Whether a species keeps to one height: no height in the formation or the wander.
local function isFlat(species: FishConfig.Species): boolean
	return species.habitat == "beach" or species.habitat == "surface" or species.flat == true
end

-- The radius of the ball a school of `count` fills: half a fish, plus the room the others take.
function CalmSchool.radius(species: FishConfig.Species, count: number): number
	return 0.5 * CalmSchool.drawnLength(species) * (1 + species.spacing * (count ^ (1 / 3) - 1))
end

-- How far a school reaches above and below its anchor: its squashed ball, the wander, and a fish's own height.
function CalmSchool.height(species: FishConfig.Species, count: number): number
	local drawn = CalmSchool.drawnLength(species)
	if isFlat(species) then
		return 0.25 * drawn
	end
	local wander = FishConfig.WANDER * species.spacing * drawn * (species.wanderScale or 1)
	return CalmSchool.radius(species, count) * FishConfig.SQUASH + 0.6 * wander + 0.25 * drawn
end

-- A school ready to evaluate: the record plus each fish's draws, made once.
function CalmSchool.new(record: Record): School
	local species = FishConfig.SPECIES[record.species]
	assert(species, "no fish species " .. record.species)
	local n = record.count
	local seed = record.seed
	local spread = CalmSchool.radius(species, n)
	local meanRadius = math.sqrt(0.5 * (record.radiusX * record.radiusX + record.radiusZ * record.radiusZ))
	local drawn = CalmSchool.drawnLength(species)
	local school: School = {
		record = record,
		species = species,
		count = n,
		bodyRadius = 0.5 * drawn * species.standIn.Magnitude,
		spread = spread,
		omega = record.speed / math.max(meanRadius, 1e-3),
		phase = TWO_PI * unit(seed, SCHOOL_SLOT, 0),
		risePhase = TWO_PI * unit(seed, SCHOOL_SLOT, 1),
		cosYaw = math.cos(record.yaw),
		sinYaw = math.sin(record.yaw),
		wander = FishConfig.WANDER * species.spacing * drawn * (species.wanderScale or 1),
		flat = isFlat(species),
		surface = if species.habitat == "surface" then species.surface or 0 else nil,
		baseX = table.create(n, 0),
		baseY = table.create(n, 0),
		baseZ = table.create(n, 0),
		freqX = table.create(n, 0),
		freqY = table.create(n, 0),
		freqZ = table.create(n, 0),
		phaseX = table.create(n, 0),
		phaseY = table.create(n, 0),
		phaseZ = table.create(n, 0),
		wiggle = table.create(n, 0),
		scale = table.create(n, 1),
		scatterAt = -math.huge,
		scatterX = table.create(n, 0),
		scatterZ = table.create(n, 0),
		scatterReach = 0,
		pushes = nil,
		pushReach = 0,
		pushUntil = -math.huge,
	}
	local lo, hi = FishConfig.WANDER_FREQ[1], FishConfig.WANDER_FREQ[2]
	for i = 1, n do
		local slot = i - 1
		-- A point in the ball, evenly spread: a height and an angle round, then a cube-root radius.
		local z = 2 * unit(seed, slot, 0) - 1
		local angle = TWO_PI * unit(seed, slot, 1)
		local r = spread * unit(seed, slot, 2) ^ (1 / 3)
		local ring = math.sqrt(math.max(1 - z * z, 0))
		school.baseX[i] = r * ring * math.cos(angle)
		school.baseY[i] = if school.flat then 0 else r * z * FishConfig.SQUASH
		school.baseZ[i] = r * ring * math.sin(angle) * FishConfig.STRETCH
		school.freqX[i] = lo + (hi - lo) * unit(seed, slot, 3)
		school.freqY[i] = lo + (hi - lo) * unit(seed, slot, 4)
		school.freqZ[i] = lo + (hi - lo) * unit(seed, slot, 5)
		school.phaseX[i] = TWO_PI * unit(seed, slot, 6)
		school.phaseY[i] = TWO_PI * unit(seed, slot, 7)
		school.phaseZ[i] = TWO_PI * unit(seed, slot, 8)
		school.wiggle[i] = TWO_PI * unit(seed, slot, 9)
		school.scale[i] = 1 + FishConfig.SIZE_JITTER * (2 * unit(seed, slot, 10) - 1)
	end
	return school
end

-- The school's anchor at server time t, and its velocity (studs a second).
function CalmSchool.anchor(school: School, t: number): (Vector3, Vector3)
	local record = school.record
	local w = school.omega
	local theta = school.phase + w * (t - record.spawnTime)
	local c, s = math.cos(theta), math.sin(theta)
	local risePhase = 2 * theta + school.risePhase
	local lx, ly, lz = record.radiusX * c, record.rise * math.sin(risePhase), record.radiusZ * s
	local vx, vy, vz = -record.radiusX * s * w, 2 * record.rise * math.cos(risePhase) * w, record.radiusZ * c * w
	local cy, sy = school.cosYaw, school.sinYaw
	return record.center + Vector3.new(lx * cy - lz * sy, ly, lx * sy + lz * cy),
		Vector3.new(vx * cy - vz * sy, vy, vx * sy + vz * cy)
end

-- How far through a scatter a fish is, u seconds after it began: the share of its farthest offset it's at, and how fast
-- that share changes a second. It darts out (most of the way in SCATTER_RISE seconds), keeps away until SCATTER_HOLD and
-- eases back into its place by SCATTER_TIME, smoothly at both ends; exactly 0 outside 0 < u < SCATTER_TIME.
local function burst(u: number): (number, number)
	local time = FishConfig.SCATTER_TIME
	if not (u > 0 and u < time) then
		return 0, 0
	end
	local rise = FishConfig.SCATTER_RISE
	local e = math.exp(-u / rise)
	local g, dg = 1 - e, e / rise
	local hold = FishConfig.SCATTER_HOLD
	if u <= hold then
		return g, dg
	end
	local span = time - hold
	local s = (u - hold) / span
	local f, df = 1 - s * s * (3 - 2 * s), -6 * s * (1 - s) / span
	return g * f, dg * f + g * df
end
CalmSchool.burst = burst

-- How much further than its usual bounds a school's fish can be at server time t, studs: its scatter's reach while one
-- is on, and how far any shoved fish of it can be until it's back (what draws and gathers schools widens their bounds
-- by it).
function CalmSchool.scatterReach(school: School, t: number): number
	local u = t - school.scatterAt
	local scattered = if u > 0 and u < FishConfig.SCATTER_TIME then school.scatterReach else 0
	return if t < school.pushUntil then scattered + school.pushReach else scattered
end

-- How far off its place a shoved fish is at server time t, and how fast that's changing. From `from` at `velocity` it
-- eases back to nothing, critically damped at PUSH_RETURN a second: (from + (velocity + w from) u) e^(-w u), a closed
-- form, so the server and every client have it in the same place with nothing sent as it moves. Before the shove
-- began it's as the shove before it had it, or nowhere.
local function shoved(push: Push, t: number): (Vector3, Vector3)
	local u = t - push.at
	if u < 0 then
		local before = push.before
		if before then
			return shoved(before, t)
		end
		return Vector3.zero, Vector3.zero
	end
	if u > FishConfig.PUSH_TIME then
		return Vector3.zero, Vector3.zero
	end
	local w = FishConfig.PUSH_RETURN
	local e = math.exp(-w * u)
	local b = push.velocity + push.from * w
	return (push.from + b * u) * e, (push.velocity - b * (w * u)) * e
end
CalmSchool.shoved = shoved

-- Shoves fish i of a school off its place from server time `at`: `from` studs off it then, moving at `velocity`
-- (destruction, Pushing). The server and every client call this with the same numbers (the FishPush event). It
-- replaces the fish's last shove, which is kept for looking back before `at`.
function CalmSchool.push(school: School, i: number, at: number, from: Vector3, velocity: Vector3)
	local pushes: { [number]: Push } = school.pushes or {}
	school.pushes = pushes
	local before = pushes[i]
	if before then
		before.before = nil -- one back is enough
	end
	pushes[i] = { at = at, from = from, velocity = velocity, before = before }
	-- The furthest it can get: where it starts, plus what its speed carries it before the return takes over.
	local reach = from.Magnitude + velocity.Magnitude / (FishConfig.PUSH_RETURN * math.exp(1))
	school.pushReach = if at < school.pushUntil then math.max(school.pushReach, reach) else reach
	school.pushUntil = at + FishConfig.PUSH_TIME
end

-- How far off its place fish i is shoved at server time t, and how fast that's changing; nothing if it isn't.
function CalmSchool.pushed(school: School, i: number, t: number): (Vector3, Vector3)
	local pushes = school.pushes
	local push = pushes and pushes[i]
	if not push then
		return Vector3.zero, Vector3.zero
	end
	return shoved(push, t)
end

-- Every fish's position and heading (a unit vector) at server time t, into pos[1..count] and dir[1..count].
-- Returns the count. Dead fish are evaluated too; record.alive says which to skip.
function CalmSchool.evaluate(school: School, t: number, pos: { Vector3 }, dir: { Vector3 }): number
	local anchor, velocity = CalmSchool.anchor(school, t)
	local speed = velocity.Magnitude
	local forward = if speed > 1e-6 then velocity / speed else Vector3.new(0, 0, -1)
	-- right = forward × up, kept level; up = right × forward.
	local rx, rz = -forward.Z, forward.X
	local level = math.sqrt(rx * rx + rz * rz)
	local right = if level > 1e-4 then Vector3.new(rx / level, 0, rz / level) else Vector3.new(1, 0, 0)
	local up = right:Cross(forward)
	local tau = t - school.record.spawnTime
	local w = school.wander
	local bob = if school.flat then 0 else 0.6 * w
	local drift = school.species.drift == true
	local turn = FishConfig.DRIFT_TURN
	local surface = school.surface
	local k, dk = burst(t - school.scatterAt)
	local sx, sz = school.scatterX, school.scatterZ
	-- The school's own arrays, looked up once: the same sums in the same order as CalmSchool.fish, a field read apiece
	-- cheaper for every fish of every school drawn, on phones that interpret this.
	local freqX, freqY, freqZ = school.freqX, school.freqY, school.freqZ
	local phaseX, phaseY, phaseZ = school.phaseX, school.phaseY, school.phaseZ
	local baseX, baseY, baseZ = school.baseX, school.baseY, school.baseZ
	local flat = school.flat
	local sin, cos = math.sin, math.cos
	local count = school.count
	local pushes = if t < school.pushUntil then school.pushes else nil
	for i = 1, count do
		local fx, fy, fz = freqX[i], freqY[i], freqZ[i]
		local ax = fx * tau + phaseX[i]
		local ay = fy * tau + phaseY[i]
		local az = fz * tau + phaseZ[i]
		local ox = baseX[i] + w * sin(ax)
		local oy = baseY[i] + bob * sin(ay)
		local oz = baseZ[i] + w * sin(az)
		local p = anchor + right * ox + up * oy + forward * oz
		if k ~= 0 then
			p += Vector3.new(sx[i] * k, 0, sz[i] * k)
		end
		local push = pushes and pushes[i]
		if push then
			p += (shoved(push, t))
		end
		if surface then
			p = Vector3.new(p.X, WaterConfig.SEA_LEVEL_Y + Swell.height(p.X, p.Z, t) + surface, p.Z)
		elseif flat then
			p = Vector3.new(p.X, anchor.Y, p.Z) -- on the beach, all at the ground's height
		end
		pos[i] = p
		if drift then
			local heading = phaseX[i] + turn * tau
			dir[i] = Vector3.new(cos(heading), 0, sin(heading))
		else
			-- The path's velocity plus the wander's, ignoring the frame's own turn (small next to either), and the scatter's.
			local v = forward * (speed + w * fz * cos(az)) + right * (w * fx * cos(ax)) + up * (bob * fy * cos(ay))
			if dk ~= 0 then
				v += Vector3.new(sx[i] * dk, 0, sz[i] * dk)
			end
			-- (a shove moves it without turning it: a boat pushed sideways still points along its course)
			if flat then
				v = Vector3.new(v.X, 0, v.Z)
			end
			local m = v.Magnitude
			dir[i] = if m > 1e-6 then v / m else forward
		end
	end
	return count
end

-- One fish's position and heading at server time t: the same numbers evaluate gives, from the same operations in
-- the same order (the spec holds the two equal for every species), but for fish i alone, so checking an eat claim
-- costs one fish, not its whole school (about 35 times less, testing-and-performance).
function CalmSchool.fish(school: School, i: number, t: number): (Vector3, Vector3)
	local anchor, velocity = CalmSchool.anchor(school, t)
	local speed = velocity.Magnitude
	local forward = if speed > 1e-6 then velocity / speed else Vector3.new(0, 0, -1)
	local rx, rz = -forward.Z, forward.X
	local level = math.sqrt(rx * rx + rz * rz)
	local right = if level > 1e-4 then Vector3.new(rx / level, 0, rz / level) else Vector3.new(1, 0, 0)
	local up = right:Cross(forward)
	local tau = t - school.record.spawnTime
	local w = school.wander
	local bob = if school.flat then 0 else 0.6 * w
	local ax = school.freqX[i] * tau + school.phaseX[i]
	local ay = school.freqY[i] * tau + school.phaseY[i]
	local az = school.freqZ[i] * tau + school.phaseZ[i]
	local ox = school.baseX[i] + w * math.sin(ax)
	local oy = school.baseY[i] + bob * math.sin(ay)
	local oz = school.baseZ[i] + w * math.sin(az)
	local p = anchor + right * ox + up * oy + forward * oz
	local k, dk = burst(t - school.scatterAt)
	local sx, sz = school.scatterX, school.scatterZ
	if k ~= 0 then
		p += Vector3.new(sx[i] * k, 0, sz[i] * k)
	end
	local pushes = if t < school.pushUntil then school.pushes else nil
	local push = pushes and pushes[i]
	if push then
		p += (shoved(push, t))
	end
	local surface = school.surface
	if surface then
		p = Vector3.new(p.X, WaterConfig.SEA_LEVEL_Y + Swell.height(p.X, p.Z, t) + surface, p.Z)
	elseif school.flat then
		p = Vector3.new(p.X, anchor.Y, p.Z)
	end
	if school.species.drift == true then
		local heading = school.phaseX[i] + FishConfig.DRIFT_TURN * tau
		return p, Vector3.new(math.cos(heading), 0, math.sin(heading))
	end
	local v = forward * (speed + w * school.freqZ[i] * math.cos(az))
		+ right * (w * school.freqX[i] * math.cos(ax))
		+ up * (bob * school.freqY[i] * math.cos(ay))
	if dk ~= 0 then
		v += Vector3.new(sx[i] * dk, 0, sz[i] * dk)
	end
	if school.flat then
		v = Vector3.new(v.X, 0, v.Z)
	end
	local m = v.Magnitude
	return p, if m > 1e-6 then v / m else forward
end

-- How far a school's fish dart when it scatters in open water, studs: SCATTER_LENGTHS of their drawn length, within
-- SCATTER_DISTANCE (the server shortens it where a wall is in the way).
function CalmSchool.scatterDistance(species: FishConfig.Species): number
	local range = FishConfig.SCATTER_DISTANCE
	return math.clamp(FishConfig.SCATTER_LENGTHS * CalmSchool.drawnLength(species), range[1], range[2])
end

-- Scatters a school from server time `at` (fish-simulation, Scatter): each fish darts sideways, away from `origin`
-- fanned out by SCATTER_SPREAD in a way drawn from `seed`, `distance` studs (± SCATTER_JITTER) off its place, and comes
-- back (burst). The server and every client call this with the same numbers (the FishScatter event), so they agree on
-- every fish. It replaces any earlier scatter; times before `at` are as if there were none.
function CalmSchool.scatter(school: School, at: number, origin: Vector3, seed: number, distance: number)
	school.scatterAt = -math.huge -- where each fish would be without one
	local spread = FishConfig.SCATTER_SPREAD
	local jitter = FishConfig.SCATTER_JITTER
	local reach = 0
	for i = 1, school.count do
		local slot = i - 1
		local p = CalmSchool.fish(school, i, at)
		local a = TWO_PI * unit(seed, slot, 0)
		local ca, sa = math.cos(a), math.sin(a)
		local dx, dz = p.X - origin.X, p.Z - origin.Z
		local m = math.sqrt(dx * dx + dz * dz)
		local ax: number = if m > 1e-3 then dx / m else ca
		local az: number = if m > 1e-3 then dz / m else sa
		local wx: number = ax + spread * ca
		local wz: number = az + spread * sa
		local wm = math.sqrt(wx * wx + wz * wz)
		if wm < 1e-3 then
			wx, wz, wm = ax, az, 1
		end
		local d = math.max(distance, 0) * (1 + jitter * (2 * unit(seed, slot, 1) - 1))
		school.scatterX[i] = wx / wm * d
		school.scatterZ[i] = wz / wm * d
		reach = math.max(reach, d)
	end
	school.scatterAt = at
	school.scatterReach = reach
end

-- Fish i where it would be at server time t without the school's scatter: what a client that hasn't heard of the scatter
-- yet sees (the server's eat checks, EatService).
function CalmSchool.unscattered(school: School, i: number, t: number): (Vector3, Vector3)
	local at = school.scatterAt
	school.scatterAt = -math.huge
	local p, d = CalmSchool.fish(school, i, t)
	school.scatterAt = at
	return p, d
end

-- Whether fish i (1-based) is alive.
function CalmSchool.alive(school: School, i: number): boolean
	return bit32.extract(school.record.alive, i - 1) == 1
end

-- The alive mask with all of `count` fish alive.
function CalmSchool.fullMask(count: number): number
	return if count >= 32 then 0xFFFFFFFF else 2 ^ count - 1
end

return CalmSchool
