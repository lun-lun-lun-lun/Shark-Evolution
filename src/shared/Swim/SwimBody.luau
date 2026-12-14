--!strict
--!native
-- Spec: wiki/systems/animation.md
-- The swimming body, ported from the reference implementation (prototypes/shark-viewer/swim.js), which it must match
-- step for step: tests/SwimBody.spec.luau replays the reference's swims through it and compares every bone.
--
-- The head goes where the movement puts it. The body follows its path, held to it by the water, so a turn bends it
-- round and a loop coils it. The tail beats in a travelling wave written in body lengths, its sweep steady and its beat
-- carrying the speed. Roll travels down the body as a short twist. The fins stay stiff until they have a job: turning,
-- climbing, diving, braking, boosting. Every clock slows with size, and one-shot moves (bites, dodges, rolls, breaches
-- and each species' signature) carry the drama. Cosmetic only: it never feeds back into movement.
--
-- Pure math on numbers and vectors, so it runs the same in Lune and in Roblox. It reads each bone's rest head and tail
-- in the model's space, takes the snout's position and the head's rotation (model axes to world) each frame, and
-- writes each driven bone's rotation as a change from rest in world space, plus its head's world position. Quaternions
-- are four numbers (x, y, z, w) in flat arrays. Nothing allocates per frame.

local SwimConfig = require(script.Parent.SwimConfig)

export type Bone = { parent: string?, head: { number }, tail: { number } }
export type Profile = SwimConfig.Profile
type Vec = typeof(vector.create(0, 0, 0))

local CHAIN = { "Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Tail" }
local PLACE_ORDER = { "Chest", "Spine1", "Head", "Spine2", "Spine3", "Spine4", "Tail" } -- parents first
local FINS = {
	{ "PectoralL", "PectoralL2" },
	{ "PectoralR", "PectoralR2" },
	{ "Dorsal" },
	{ "Dorsal2" },
	{ "TailUpper", "TailWhip" },
	{ "TailLower" },
}
local TAIL_TIPS = { "TailUpper", "TailLower", "TailWhip" }
local PECTORAL, LOBE, OTHER = 1, 2, 3 -- what a fin does: pectoral jobs, carrying the wave through the tail, sweeping

local DEG = math.pi / 180
local TAU = 2 * math.pi
local UP = vector.create(0, 1, 0)
local RIGHT = vector.create(1, 0, 0)
local FORWARD = vector.create(0, 0, 1)
local ZERO = vector.create(0, 0, 0)
local EPSILON = 2.220446049250313e-16
local acos, asin, atan2, sin, cos, sqrt, exp, abs, min, max =
	math.acos, math.asin, math.atan2, math.sin, math.cos, math.sqrt, math.exp, math.abs, math.min, math.max
local dot, cross = vector.dot, vector.cross

local function clamp(x: number, lo: number, hi: number): number
	return if x < lo then lo elseif x > hi then hi else x
end

local function clamp1(x: number): number
	return if x > 1 then 1 elseif x < -1 then -1 else x
end

local function smoothstep(a: number, b: number, x: number): number
	local t = clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function bump(u: number, a: number, b: number, c: number, d: number): number
	return smoothstep(a, b, u) * (1 - smoothstep(c, d, u))
end

-- Unit length, or unchanged when zero (as three.js normalises).
local function norm(v: Vec): Vec
	local l = sqrt(dot(v, v))
	return if l > 0 then v / l else v
end

-- q · v for a unit quaternion.
local function rotate(qx: number, qy: number, qz: number, qw: number, v: Vec): Vec
	local q = vector.create(qx, qy, qz)
	local t = cross(q, v) * 2
	return v + t * qw + cross(q, t)
end

local function mul(
	ax: number,
	ay: number,
	az: number,
	aw: number,
	bx: number,
	by: number,
	bz: number,
	bw: number
): (number, number, number, number)
	return ax * bw + aw * bx + ay * bz - az * by,
		ay * bw + aw * by + az * bx - ax * bz,
		az * bw + aw * bz + ax * by - ay * bx,
		aw * bw - ax * bx - ay * by - az * bz
end

local function axisAngle(axis: Vec, angle: number): (number, number, number, number)
	local s = sin(angle / 2)
	return axis.x * s, axis.y * s, axis.z * s, cos(angle / 2)
end

-- The rotation taking +Z to dir and +Y to up (both unit and perpendicular): the basis (up × dir, up, dir).
local function frameQuat(dir: Vec, up: Vec): (number, number, number, number)
	local xa = cross(up, dir)
	local m11, m12, m13 = xa.x, up.x, dir.x
	local m21, m22, m23 = xa.y, up.y, dir.y
	local m31, m32, m33 = xa.z, up.z, dir.z
	local trace = m11 + m22 + m33
	if trace > 0 then
		local s = 0.5 / sqrt(trace + 1)
		return (m32 - m23) * s, (m13 - m31) * s, (m21 - m12) * s, 0.25 / s
	elseif m11 > m22 and m11 > m33 then
		local s = 2 * sqrt(1 + m11 - m22 - m33)
		return 0.25 * s, (m12 + m21) / s, (m13 + m31) / s, (m32 - m23) / s
	elseif m22 > m33 then
		local s = 2 * sqrt(1 + m22 - m11 - m33)
		return (m12 + m21) / s, 0.25 * s, (m23 + m32) / s, (m13 - m31) / s
	end
	local s = 2 * sqrt(1 + m33 - m11 - m22)
	return (m13 + m31) / s, (m23 + m32) / s, 0.25 * s, (m21 - m12) / s
end

-- The shortest rotation taking unit vector a to unit vector b.
local function fromUnitVectors(a: Vec, b: Vec): (number, number, number, number)
	local r = dot(a, b) + 1
	local x, y, z
	if r < EPSILON then
		r = 0
		if abs(a.x) > abs(a.z) then
			x, y, z = -a.y, a.x, 0
		else
			x, y, z = 0, -a.z, a.y
		end
	else
		local c = cross(a, b)
		x, y, z = c.x, c.y, c.z
	end
	local l = sqrt(x * x + y * y + z * z + r * r)
	return x / l, y / l, z / l, r / l
end

local function slerp(
	ax: number,
	ay: number,
	az: number,
	aw: number,
	bx: number,
	by: number,
	bz: number,
	bw: number,
	t: number
): (number, number, number, number)
	if t == 0 then
		return ax, ay, az, aw
	elseif t == 1 then
		return bx, by, bz, bw
	end
	local c = aw * bw + ax * bx + ay * by + az * bz
	if c < 0 then
		bx, by, bz, bw, c = -bx, -by, -bz, -bw, -c
	end
	if c >= 1 then
		return ax, ay, az, aw
	end
	local sqrSin = 1 - c * c
	if sqrSin <= EPSILON then
		local s = 1 - t
		local x, y, z, w = s * ax + t * bx, s * ay + t * by, s * az + t * bz, s * aw + t * bw
		local l = sqrt(x * x + y * y + z * z + w * w)
		return x / l, y / l, z / l, w / l
	end
	local sinHalf = sqrt(sqrSin)
	local half = atan2(sinHalf, c)
	local ra, rb = sin((1 - t) * half) / sinHalf, sin(t * half) / sinHalf
	return ax * ra + bx * rb, ay * ra + by * rb, az * ra + bz * rb, aw * ra + bw * rb
end

-- up made perpendicular to the unit vector dir, normalised; a fallback if they're parallel.
local function orthoUp(up: Vec, dir: Vec): Vec
	local out = up - dir * dot(up, dir)
	if dot(out, out) < 1e-10 then
		if abs(dir.y) < 0.9 then
			out = UP - dir * dir.y
		else
			out = RIGHT - dir * dir.x
		end
	end
	return norm(out)
end

-- Unit vector v turned towards unit vector target by at most maxAngle radians.
local function turnTowards(v: Vec, target: Vec, maxAngle: number): Vec
	local ang = acos(clamp1(dot(v, target)))
	if ang <= maxAngle or ang < 1e-6 then
		return target
	end
	local axis = cross(v, target)
	if dot(axis, axis) < 1e-12 then
		axis = cross(if abs(v.y) < 0.9 then UP else RIGHT, v)
	end
	local qx, qy, qz, qw = axisAngle(norm(axis), maxAngle)
	return norm(rotate(qx, qy, qz, qw, v))
end

-- The rotation turning unit vector v by angle about the axis v × target (towards target); none if they're parallel.
local function swingTowards(v: Vec, target: Vec, angle: number): (number, number, number, number)
	local axis = cross(v, target)
	local l = sqrt(dot(axis, axis))
	if l < 1e-6 then
		return 0, 0, 0, 1
	end
	return axisAngle(axis * (1 / l), angle)
end

-- Visual bank: the up a swimmer leans to in a turn, like a plane's, tipped from world up towards the turn's centre by
-- its sideways acceleration (studs per second squared) over its body length, at most maxDeg (the style's bankDeg). The
-- movement keeps the physics body upright; this only rolls what's drawn.
local function bankUp(forward: Vec, latAccel: Vec, bodyLength: number, maxDeg: number?): Vec
	local out = orthoUp(latAccel * (SwimConfig.BANK.GAIN / max(bodyLength, 1e-6)) + UP, forward)
	local maxAngle = (maxDeg or 45) * DEG
	local upright = orthoUp(UP, forward)
	if acos(clamp1(dot(out, upright))) > maxAngle then
		out = turnTowards(upright, out, maxAngle)
	end
	return out
end

type Fin = {
	index: number, -- its place in the driven bones
	parent: number, -- its parent's place in the driven bones
	parentFin: number, -- its parent's place in fins, or 0 when the parent is a spine bone
	kind: number, -- PECTORAL, LOBE or OTHER
	side: number, -- +1 on the left (+X), -1 on the right, 0 on the midline
	cfg: SwimConfig.FinConfig,
	maxAngle: number,
	vertScale: number, -- a lobe's share of a whip's curl
	restDir: Vec, -- rest tail minus rest head, unit
	len: number,
	head: Vec,
	goal: Vec,
	goalDir: Vec,
	tip: Vec,
	off: Vec, -- the spring: the tip's offset from its goal...
	offVel: Vec, -- ...and how fast it changes
	goalPrev: Vec,
	goalVel: Vec,
	fresh: boolean,
	rigid: boolean, -- it was last carried rigid on its parent, not posed (step's lobesOnly)
	px: number, -- its pose, a rotation in world space
	py: number,
	pz: number,
	pw: number,
	x0: number, -- tail lobes: where they sit on the midline...
	x1: number,
	lat: number, -- ...and their turns
	vert: number,
}

-- The playing move's knobs (all neutral with none).
type Knobs = {
	headYaw: number,
	cBend: number,
	tailFlick: number,
	headLift: number,
	arch: number,
	curl: number,
	roll: number,
	pitch: number,
	beatMul: number,
	ampMul: number,
	jaw: number,
	jawW: number,
	jawFwd: number,
	pecDown: number,
	pecTuck: number,
	loose: number,
}

-- A slot for one move playing: free when it has no name.
type Playing = { name: string?, t: number, dur: number, dir: number }

local SwimBody = {}
SwimBody.__index = SwimBody

export type SwimBody = typeof(setmetatable(
	{} :: {
		names: { string }, -- driven bones, parents first: Root, the chain, Jaw, then the fins
		index: { [string]: number },
		outQ: { number }, -- each driven bone's change from rest, x y z w at 4 * (i - 1) + 1
		headPos: { Vec }, -- each driven bone's head in world space
		parentOf: { number }, -- each driven bone's parent's index (0 for Root)
		offsets: { Vec }, -- each driven bone's rest head relative to its parent's
		length: number, -- snout to tail base, in the rig's units
		TL: number, -- snout to the farthest tail tip, along the body
		clock: number, -- every rate and frequency is multiplied by this: slower on bigger sharks
		moveScale: number, -- and moves last this many times as long
		profile: Profile,
		style: SwimConfig.Style,
		flex: number,
		rootOffset: Vec,
		R: { Vec },
		e: { Vec },
		len: { number },
		u: { Vec },
		restInv: { number },
		xj: { number }, -- each joint's place along the body, 0 at the snout, 1 at the tail tip
		xm: { number }, -- each segment's middle
		xc: number, -- the centre joint's
		-- A curl toward the belly into a wheel, set by the caller each frame (a fast spin in the air): how far the
		-- snout's and the tail's segments turn down, in radians, the curve even between (π closes the ring).
		wheel: number,
		-- How hard it's thrashing, set by the caller each frame, 0 to 1 (SwimConfig.THRASH).
		thrash: number,
		thrashPhase: number,
		stiff: { number },
		bend: { number },
		X: { Vec },
		P: { Vec },
		W: { Vec },
		D: { number },
		V: { number }, -- each segment's frame with the wave and the moves laid over it
		y: { number }, -- the midline's sideways offset at each joint, in total lengths
		ang: { number }, -- each segment's turn from the wave and the moves, sideways...
		angV: { number }, -- ...and up
		chainIndex: { number },
		placeIndex: { number },
		headIndex: number,
		jawIndex: number,
		headDir: Vec,
		fins: { Fin },
		leadPos: Vec,
		leadPrev: Vec,
		leadQ: { number }, -- the drawn head's frame now (1-4) and last frame (5-8)
		rawQ: { number }, -- the movement's head frame last frame
		phase: number,
		headPhase: number,
		walkPhase: number,
		hz: number,
		amp: number,
		speed: number,
		boost: number,
		accel: number,
		yawRate: number,
		pitchRate: number,
		kick: number,
		glide: number,
		glideTime: number,
		boostTime: number,
		coastLeft: number,
		trim: number,
		sideRoll: number,
		sideSign: number,
		straightTime: number,
		sideHeld: number,
		jawEase: number,
		jaw: number,
		jawShift: Vec, -- how far a move shoots the jaw out, in world space (already in the Jaw's head)
		moves: { Playing }, -- moves playing, mixed: a fixed set of slots (evalMove)
		move: string?, -- the newest still playing
		moveDir: number,
		mv: Knobs,
		lastH: number,
		ratio: number,
	},
	SwimBody
))

local function v3(a: { number }): Vec
	return vector.create(a[1], a[2], a[3])
end

-- bones: name -> { parent, head, tail } in the model's space. profile: SwimConfig.profileFor(name), or a number (a
-- flex for an unlisted requiem shark). opts.length: the shark's total length in studs for its clock, if its bones
-- aren't in studs.
function SwimBody.new(bones: { [string]: Bone }, profile: (Profile | number)?, opts: { length: number? }?): SwimBody
	local prof: Profile
	if type(profile) == "table" then
		prof = profile
	else
		prof = SwimConfig.profileFor("")
		prof.flex = if type(profile) == "number" then profile else 1
	end
	local self = setmetatable({}, SwimBody) :: any
	self.profile, self.style, self.flex = prof, prof.style, prof.flex
	local function head(name: string): Vec
		return v3(bones[name].head)
	end
	local function tail(name: string): Vec
		return v3(bones[name].tail)
	end
	-- Joints, snout to tail base: snout, neck, centre, then the end of each spine bone behind it.
	self.R = {
		tail("Head"),
		head("Head"),
		head("Chest"),
		tail("Spine1"),
		tail("Spine2"),
		tail("Spine3"),
		tail("Spine4"),
		tail("Tail"),
	}
	local n = #CHAIN
	self.e, self.len, self.u, self.restInv = {}, {}, {}, table.create(4 * n, 0)
	self.length = 0
	for s = 1, n do
		local d = self.R[s + 1] - self.R[s]
		local l = sqrt(dot(d, d))
		self.len[s] = l
		self.length += l
		local e = d / l
		self.e[s] = e
		self.u[s] = orthoUp(UP, e)
		local x, y, z, w = frameQuat(e, self.u[s])
		local o = 4 * (s - 1)
		self.restInv[o + 1], self.restInv[o + 2], self.restInv[o + 3], self.restInv[o + 4] = -x, -y, -z, w
	end
	-- Total length, snout to the farthest tail tip along the body's axis, and each joint's place along it: the wave is
	-- written in these.
	local snout = self.R[1]
	local axis = norm(snout - self.R[n + 1])
	local function along(p: Vec): number
		return dot(snout - p, axis)
	end
	local TL = along(self.R[n + 1])
	for _, name in TAIL_TIPS do
		if bones[name] then
			TL = max(TL, along(tail(name)))
		end
	end
	self.TL = TL
	self.xj, self.xm = {}, {}
	for j = 1, n + 1 do
		self.xj[j] = along(self.R[j]) / TL
	end
	for s = 1, n do
		self.xm[s] = (self.xj[s] + self.xj[s + 1]) / 2
	end
	self.xc = self.xj[3]
	self.wheel = 0
	self.thrash, self.thrashPhase = 0, 0
	local studs = if opts and opts.length then opts.length else TL
	local size = SwimConfig.SIZE
	self.clock = clamp((studs / size.REF) ^ size.EXPONENT, size.MIN, size.MAX)
	self.moveScale = self.clock ^ -size.MOVES
	self.stiff, self.bend = {}, {}
	for s = 1, n do
		self.stiff[s] = SwimConfig.STIFF[s] / prof.flex
		self.bend[s] = SwimConfig.BEND_DEG[s] * prof.flex * DEG
	end
	-- State.
	self.X, self.P, self.W = table.clone(self.R), table.clone(self.R), table.clone(self.u)
	self.D, self.V = table.create(4 * n, 0), table.create(4 * n, 0)
	for s = 1, n do
		self.D[4 * s], self.V[4 * s] = 1, 1
	end
	self.y, self.ang, self.angV = table.create(n + 1, 0), table.create(n, 0), table.create(n, 0)
	self.leadPos, self.leadPrev = ZERO, ZERO
	self.leadQ, self.rawQ = { 0, 0, 0, 1, 0, 0, 0, 1 }, { 0, 0, 0, 1 }
	self.phase, self.headPhase, self.walkPhase, self.hz, self.amp = 0, 0, 0, 0, 0
	self.speed, self.boost, self.accel, self.yawRate, self.pitchRate = 0, 0, 0, 0, 0
	self.kick, self.glide, self.glideTime, self.boostTime, self.coastLeft = 0, 0, 0, 0, 0
	self.trim, self.sideRoll, self.sideSign, self.straightTime, self.sideHeld = 0, 0, 1, 0, 0
	self.jawEase = SwimConfig.JAW.CRUISE_DEG * DEG
	self.jaw = self.jawEase
	self.jawShift = ZERO
	self.moves = table.create(SwimConfig.MAX_MOVES)
	for k = 1, SwimConfig.MAX_MOVES do
		self.moves[k] = { name = nil, t = 0, dur = 1, dir = 1 }
	end
	self.move, self.moveDir = nil, 1
	self.mv = {
		headYaw = 0,
		cBend = 0,
		tailFlick = 0,
		headLift = 0,
		arch = 0,
		curl = 0,
		roll = 0,
		pitch = 0,
		beatMul = 1,
		ampMul = 1,
		jaw = 0,
		jawW = 0,
		jawFwd = 0,
		pecDown = 0,
		pecTuck = 0,
		loose = 0,
	}
	self.lastH, self.ratio = SwimConfig.MAX_STEP, 1 -- the last substep's length, for time-corrected Verlet

	-- Driven bones and how each hangs off its parent.
	self.names, self.index, self.parentOf, self.offsets = { "Root" }, { Root = 1 }, { 0 }, { ZERO }
	local function add(name: string)
		table.insert(self.names, name)
		local i = #self.names
		self.index[name] = i
		local p = bones[name].parent :: string
		self.parentOf[i] = self.index[p]
		self.offsets[i] = head(name) - head(p)
	end
	for _, name in PLACE_ORDER do
		add(name)
	end
	self.jawIndex = 0
	if bones.Jaw then
		add("Jaw")
		self.jawIndex = self.index.Jaw
	end
	self.fins = {}
	local finAt: { [string]: number } = {}
	for _, chain in FINS do
		local parent = if bones[chain[1]] then bones[chain[1]].parent else nil
		for _, name in chain do
			local b = bones[name]
			if not b or b.parent ~= parent then
				break
			end
			local key = string.gsub(name, "[LR](2?)$", "%1")
			local cfg = SwimConfig.FINS[key] or SwimConfig.FINS.Dorsal
			add(name)
			local restVec = tail(name) - head(name)
			local isTail = string.sub(key, 1, 4) == "Tail"
			local fin: Fin = {
				index = self.index[name],
				parent = self.index[parent :: string],
				parentFin = finAt[parent :: string] or 0,
				kind = if key == "Pectoral" then PECTORAL elseif isTail then LOBE else OTHER,
				side = if string.find(name, "L2?$") then 1 elseif string.find(name, "R2?$") then -1 else 0,
				cfg = cfg,
				maxAngle = (if cfg.MAX_DEG > 0 then cfg.MAX_DEG else prof.style.lobeMaxDeg) * DEG,
				vertScale = if key == "TailLower" then 0.5 else 1.2,
				restDir = norm(restVec),
				len = sqrt(dot(restVec, restVec)),
				head = ZERO,
				goal = ZERO,
				goalDir = ZERO,
				tip = ZERO,
				off = ZERO,
				offVel = ZERO,
				goalPrev = ZERO,
				goalVel = ZERO,
				fresh = true,
				rigid = false,
				px = 0,
				py = 0,
				pz = 0,
				pw = 1,
				x0 = if isTail then along(head(name)) / TL else 0,
				x1 = if isTail then along(tail(name)) / TL else 0,
				lat = 0,
				vert = 0,
			}
			table.insert(self.fins, fin)
			finAt[name] = #self.fins
			parent = name
		end
	end
	self.chainIndex, self.placeIndex = {}, {}
	for s, name in CHAIN do
		self.chainIndex[s] = self.index[name]
	end
	for k, name in PLACE_ORDER do
		self.placeIndex[k] = self.index[name]
	end
	self.headIndex = self.index.Head
	self.headDir = norm(tail("Head") - head("Head"))
	self.rootOffset = head("Chest") - head("Root")
	self.outQ = table.create(4 * #self.names, 0)
	for i = 1, #self.names do
		self.outQ[4 * i] = 1
	end
	self.headPos = table.create(#self.names, ZERO)
	return self
end

-- The playing moves' knobs at this moment, mixed (all neutral with none). Each move runs on its own clock and starts and
-- ends neutral, so none can jolt another: turns and lifts add, rates multiply, the loosest twist wins, and the jaw goes
-- to a mean of what each move wants, leaning to the widest, for as long as any of them holds it.
local function evalMove(self: SwimBody)
	local m = self.mv
	m.headYaw, m.cBend, m.tailFlick, m.headLift, m.arch, m.curl, m.roll, m.pitch = 0, 0, 0, 0, 0, 0, 0, 0
	m.beatMul, m.ampMul, m.jaw, m.jawW, m.jawFwd, m.pecDown, m.pecTuck, m.loose = 1, 1, 0, 0, 0, 0, 0, 0
	local thrash = self.thrash
	if not self.move and not (thrash > 0) then
		return
	end
	local gape = self.profile.gapeDeg * DEG
	local jawSum, jawNorm, jawFree = 0, 0, 1
	for _, c in self.moves do
		local move = c.name
		if not move then
			continue
		end
		local u = clamp(c.t / c.dur, 0, 1)
		local d = c.dir
		local secs = u * SwimConfig.MOVES[move] -- seconds into the move on the lemon shark's clock
		local jawIn = smoothstep(0, 0.08, u) -- a move takes the jaw over from wherever it hangs, not at once
		local jaw, jawW = 0, 0
		if move == "bite" then
			local open = if u < 0.3 then smoothstep(0, 0.3, u) else 1 - smoothstep(0.3, 0.55, u)
			jaw = gape * open
			jawW = jawIn * (1 - smoothstep(0.8, 1, u))
			m.headLift += (12 * open - 4 * bump(u, 0.5, 0.65, 0.7, 0.95)) * DEG
			m.ampMul *= 1 + 0.15 * smoothstep(0, 0.1, u) * (1 - smoothstep(0, 0.5, u))
		elseif move == "shake" then
			local e = smoothstep(0, 0.1, u) * (1 - smoothstep(0.85, 1, u))
			m.headYaw += 16 * DEG * sin(TAU * 3.5 * secs) * e
			jaw = 16 * DEG
			jawW = e
		elseif move == "dodge" then
			local C = if u < 0.45
				then smoothstep(0, 0.45, u)
				elseif u < 0.75 then 1 - 1.2 * smoothstep(0.45, 0.75, u)
				else -0.2 * (1 - smoothstep(0.75, 1, u))
			m.cBend += d * 42 * DEG * C
		elseif move == "roll" then
			m.roll += d * TAU * smoothstep(0, 1, u)
			m.loose = max(m.loose, 1 - smoothstep(0.85, 1, u))
		elseif move == "breach" then
			local up = bump(u, 0, 0.15, 0.6, 0.8)
			m.beatMul *= 1 + 2.5 * up
			m.ampMul *= 1 + 0.25 * up
			m.pitch += 30 * DEG * bump(u, 0.1, 0.45, 0.55, 0.95)
			m.roll += d * 25 * DEG * bump(u, 0.5, 0.7, 0.8, 1)
			m.loose = max(m.loose, 0.5 * bump(u, 0.45, 0.6, 0.85, 1))
		elseif move == "hunch" then
			local e = smoothstep(0, 0.15, u) * (1 - smoothstep(0.85, 1, u))
			m.headLift += 14 * DEG * e
			m.arch += 10 * DEG * e
			m.pecDown += 30 * DEG * e
			m.ampMul *= 1 + 0.6 * e
			m.beatMul *= 1 - 0.2 * e
		elseif move == "slap" then
			local r = bump(u, 0, 0.28, 0.7, 1)
			m.roll += d * 80 * DEG * r
			m.loose = max(m.loose, 0.6 * r)
			m.tailFlick += -d * 55 * DEG * bump(u, 0.38, 0.5, 0.52, 0.68)
		elseif move == "whip" then
			local tuck = smoothstep(0, 0.25, u) * (1 - smoothstep(0.7, 0.9, u))
			m.pecTuck += 35 * DEG * tuck
			m.headLift += -8 * DEG * tuck
			m.beatMul *= 1 - 0.7 * tuck
			m.curl += (30 * smoothstep(0.1, 0.45, u) + 110 * smoothstep(0.45, 0.66, u)) * DEG * (1 - smoothstep(
				0.66,
				1,
				u
			))
		elseif move == "strike" then
			local up = if u < 0.16 then smoothstep(0, 0.16, u) else 1 - smoothstep(0.3, 1, u)
			m.headLift += 70 * DEG * up
			m.curl += -12 * DEG * up
			jaw = gape * bump(u, 0, 0.12, 0.22, 0.4)
			jawW = jawIn * (1 - smoothstep(0.6, 1, u))
		elseif move == "slingshot" then
			jaw = gape * smoothstep(0.05, 0.3, u) * (1 - smoothstep(0.38, 0.46, u))
			jawW = jawIn * (1 - smoothstep(0.85, 1, u))
			m.jawFwd += 0.09 * smoothstep(0.25, 0.38, u) * (1 - smoothstep(0.5, 0.9, u))
			m.headLift += 12 * DEG * smoothstep(0.05, 0.3, u) * (1 - smoothstep(0.5, 0.9, u))
		elseif move == "spin" then
			jaw = max(0.7 * gape * bump(u, 0, 0.12, 0.15, 0.22), 10 * DEG * bump(u, 0.15, 0.22, 0.85, 1))
			jawW = jawIn * (1 - smoothstep(0.9, 1, u))
			m.roll += d * 2 * TAU * smoothstep(0.15, 0.9, u)
			m.loose = max(m.loose, bump(u, 0.1, 0.2, 0.85, 1))
		elseif move == "corkscrew" then
			m.roll += d * TAU * smoothstep(0, 1, u)
			m.loose = max(m.loose, 1 - smoothstep(0.85, 1, u))
			m.headYaw += 6 * DEG * sin(TAU * 2 * secs) * bump(u, 0, 0.1, 0.9, 1)
		elseif move == "feed" then
			local e = smoothstep(0, 0.15, u) * (1 - smoothstep(0.85, 1, u))
			jaw = 35 * DEG * e
			jawW = e
			m.beatMul *= 1 - 0.3 * e
		end
		if jawW > 0 then
			jawSum += jawW * jaw * jaw
			jawNorm += jawW * jaw
			jawFree *= 1 - jawW
		end
	end
	-- The thrash mixes in like a move.
	if thrash > 0 then
		local T = SwimConfig.THRASH
		local p = self.thrashPhase
		local jaw = T.JAW_DEG * DEG
		m.headYaw += T.HEAD_DEG * DEG * sin(p) * thrash
		m.cBend += T.BEND_DEG * DEG * sin(p - 0.9) * thrash
		m.roll += T.ROLL_DEG * DEG * sin(0.5 * p) * thrash
		m.headLift += T.LIFT_DEG * DEG * sin(1.5 * p) * thrash
		m.ampMul *= 1 + T.SWEEP * thrash
		m.beatMul *= 1 + T.BEATS * thrash
		m.loose = max(m.loose, thrash)
		jawSum += thrash * jaw * jaw
		jawNorm += thrash * jaw
		jawFree *= 1 - thrash
	end
	if jawNorm > 1e-6 then
		m.jaw = jawSum / jawNorm
	end
	m.jawW = 1 - jawFree
end

-- The midline's sideways offset at x (0 snout, 1 tail tip), in total lengths: y = ½·A·ā(x)·sin(φ − 2πx/λ), ā the
-- style's envelope scaled to 1 at the tail tip.
local function midline(self: SwimBody, x: number): number
	local style = self.style
	local e = style.envelope
	return 0.5
		* self.amp
		* (e[1] + e[2] * x + e[3] * x * x)
		/ (e[1] + e[2] + e[3])
		* sin(self.phase - TAU * x / style.wavelength)
end

-- A move's sideways turn of a segment centred at x, measured as its far end (from the centre joint) moving to the
-- shark's left. which: 0 for Head, 1 for Chest, -1 behind the centre.
local function moveYaw(self: SwimBody, x: number, which: number): number
	local m = self.mv
	local a = m.cBend * abs(x - self.xc) / 0.5 + m.tailFlick * smoothstep(0.4, 1, x)
	if m.headYaw ~= 0 then
		a += if which == 0
			then m.headYaw
			elseif which == 1 then 0.4 * m.headYaw
			else -0.25 * m.headYaw * smoothstep(0.3, 1, x)
	end
	return a
end

-- A move's upward turn of a segment centred at x (its far end rising).
local function moveLift(self: SwimBody, x: number, which: number): number
	local m = self.mv
	local a = 0
	if which == 0 then
		a += m.headLift
	elseif which == 1 then
		a += 0.35 * m.headLift
	end
	if m.arch ~= 0 then
		a += (if which >= 0 then m.arch else -m.arch) * abs(x - self.xc) / 0.5
	end
	if m.curl ~= 0 and which < 0 and x > 0.35 then
		a += m.curl * ((x - 0.35) / 0.65) ^ 1.5
	end
	if self.wheel ~= 0 then
		a -= self.wheel * abs(x - self.xc) / 0.5
	end
	return a
end

-- The great hammerhead swims rolled onto one side after a few quiet seconds of cruising, switching sides now and
-- then, and rights itself to turn, boost or move.
local function sideSwim(self: SwimBody, dt: number)
	local S = SwimConfig.SIDE
	local quiet = abs(self.yawRate) < S.QUIET_TURN and self.boost < 0.2 and not self.move and not (self.thrash > 0)
	self.straightTime = if quiet then self.straightTime + dt else 0
	local goal = 0
	if self.straightTime > S.AFTER * self.moveScale then
		goal = self.sideSign * S.DEG * DEG
		self.sideHeld += dt
		if self.sideHeld > S.HOLD * self.moveScale then
			self.sideSign = -self.sideSign
			self.sideHeld = 0
		end
	elseif self.sideHeld > 0 then
		self.sideSign = -self.sideSign
		self.sideHeld = 0
	end
	self.sideRoll += (goal - self.sideRoll) * (1 - exp(-S.RATE * self.clock * dt))
end

-- A driven bone's head from its parent's head and change.
local function place(self: SwimBody, i: number)
	local p = self.parentOf[i]
	local o, Q = 4 * (p - 1), self.outQ
	self.headPos[i] = self.headPos[p] + rotate(Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4], self.offsets[i])
end

-- Put the body straight, at rest shape, with its snout at pos and the head turned by q.
function SwimBody.reset(self: SwimBody, pos: Vec, qx: number, qy: number, qz: number, qw: number)
	self.leadPos, self.leadPrev = pos, pos
	local L, raw = self.leadQ, self.rawQ
	L[1], L[2], L[3], L[4], L[5], L[6], L[7], L[8] = qx, qy, qz, qw, qx, qy, qz, qw
	raw[1], raw[2], raw[3], raw[4] = qx, qy, qz, qw
	for k = 1, #self.R do
		self.X[k] = rotate(qx, qy, qz, qw, self.R[k] - self.R[1]) + pos
		self.P[k] = self.X[k]
	end
	for s = 1, #CHAIN do
		self.W[s] = rotate(qx, qy, qz, qw, self.u[s])
		local o = 4 * (s - 1)
		self.D[o + 1], self.D[o + 2], self.D[o + 3], self.D[o + 4] = qx, qy, qz, qw
	end
	self.yawRate, self.pitchRate, self.accel, self.kick, self.glide, self.glideTime = 0, 0, 0, 0, 0, 0
	self.boostTime, self.coastLeft, self.trim, self.sideRoll, self.straightTime, self.sideHeld = 0, 0, 0, 0, 0, 0
	for _, c in self.moves do
		c.name = nil
	end
	self.move = nil
	evalMove(self)
	self:pose(0, true)
end

-- Grow or shrink the body where it is by `ratio`, about its snout, for a shark that's eaten or starved. It keeps its pose,
-- its beat and any move it's playing. studs: its total length now, for its clock (as in new). Not in the swim viewer's
-- reference, whose sharks don't grow.
function SwimBody.rescale(self: SwimBody, ratio: number, studs: number)
	local about = self.X[1]
	local R, X, P = self.R, self.X, self.P
	for j = 1, #R do
		R[j] *= ratio
		X[j] = about + (X[j] - about) * ratio
		P[j] = about + (P[j] - about) * ratio
	end
	for s = 1, #self.len do
		self.len[s] *= ratio
	end
	self.length *= ratio
	self.TL *= ratio
	for i = 1, #self.offsets do
		self.offsets[i] *= ratio
	end
	self.rootOffset *= ratio
	for _, f in self.fins do
		f.len *= ratio
		f.off *= ratio
		f.offVel *= ratio
		f.goalPrev = about + (f.goalPrev - about) * ratio
	end
	local size = SwimConfig.SIZE
	self.clock = clamp((studs / size.REF) ^ size.EXPONENT, size.MIN, size.MAX)
	self.moveScale = self.clock ^ -size.MOVES
end

-- Start a one-shot move (SwimConfig.MOVES) on top of whatever's playing: moves mix, each running its own course, so
-- starting one never cuts another off (evalMove). dir: +1 or -1 picks a side for dodges and rolls; by default they
-- alternate. One started with MAX_MOVES already playing isn't played.
function SwimBody.play(self: SwimBody, name: string, dir: number?)
	local seconds = SwimConfig.MOVES[name]
	if not seconds then
		return
	end
	for _, c in self.moves do
		if not c.name then
			self.moveDir = if dir and dir ~= 0 then dir else -self.moveDir
			c.name, c.t, c.dur, c.dir = name, 0, seconds * self.moveScale, self.moveDir
			self.move = name
			if name == "dodge" or name == "breach" then
				self.kick = 1
			end
			return
		end
	end
end

-- Whether a move is playing, among any others.
function SwimBody.isPlaying(self: SwimBody, name: string): boolean
	for _, c in self.moves do
		if c.name == name then
			return true
		end
	end
	return false
end

-- How many substeps the game takes for a frame of dt seconds: the reference's count, without the one a frame only a
-- hair over a whole number of MAX_STEPs would add (SwimConfig.STEP_SLACK). For step's maxSteps.
function SwimBody.stepsFor(dt: number): number
	local whole = min(max(dt, 0), SwimConfig.MAX_DT) / SwimConfig.MAX_STEP
	return max(1, math.ceil(whole - SwimConfig.STEP_SLACK))
end

-- Advance by dt. pos and q: the snout's position and the head's rotation this frame. speed: body lengths per second
-- along the path. boost: 0 to 1. coast: 0 to 1, the caller asking the tail to rest (in the air, say). maxSteps: the
-- most substeps to take (nil: as many as MAX_STEP asks, as the reference does); a body far from the camera, stepped
-- only now and then, takes its longer steps in one. lobesOnly: true poses only the tail's lobes, which carry the wave,
-- and leaves every other fin rigid on its parent at its rest (nil, as the reference does it: every fin posed and
-- sprung); for a body small on screen on a weak device, where the fins are three tenths of a substep's work. Neither
-- is in the swim viewer's reference.
function SwimBody.step(
	self: SwimBody,
	dt: number,
	pos: Vec,
	qx: number,
	qy: number,
	qz: number,
	qw: number,
	speed: number,
	boost: number?,
	coast: number?,
	maxSteps: number?,
	lobesOnly: boolean?
)
	local b, coasting = boost or 0, coast or 0
	dt = min(max(dt, 0), SwimConfig.MAX_DT)
	local st, c, B, G = self.style, self.clock, SwimConfig.BEAT, SwimConfig.GLIDE
	local raw = self.rawQ
	-- How the movement turns: the head frame's angular velocity, eased so a jittery frame doesn't twitch the fins.
	if dt > 0 then
		local dx, dy, dz, dw = mul(qx, qy, qz, qw, -raw[1], -raw[2], -raw[3], raw[4])
		if dw < 0 then
			dx, dy, dz, dw = -dx, -dy, -dz, -dw
		end
		local s = sqrt(dx * dx + dy * dy + dz * dz)
		local omega = ZERO
		if s > 1e-9 then
			omega = vector.create(dx, dy, dz) * (2 * atan2(s, dw) / (s * dt))
		end
		local yaw = dot(omega, rotate(qx, qy, qz, qw, UP))
		local pitch = -dot(omega, rotate(qx, qy, qz, qw, RIGHT))
		local e = 1 - exp(-10 * dt)
		self.yawRate += (yaw - self.yawRate) * e
		self.pitchRate += (pitch - self.pitchRate) * e
		self.accel += ((speed - self.speed) / dt - self.accel) * (1 - exp(-6 * dt))
	end
	raw[1], raw[2], raw[3], raw[4] = qx, qy, qz, qw
	if b > 0.35 and self.boost <= 0.35 then
		self.kick = 1 -- the first beat of a boost sweeps wide
	end
	self.speed, self.boost = speed, b
	self.kick *= exp(-B.KICK_RATE * c * dt)
	if self.thrash > 0 then
		self.thrashPhase = (self.thrashPhase + TAU * SwimConfig.THRASH.HZ * c * dt) % (2 * TAU)
	end
	-- Moves.
	if self.move then
		self.move = nil
		local newest = math.huge
		for _, slot in self.moves do
			if slot.name then
				slot.t += dt
				if slot.t >= slot.dur then
					slot.name = nil
				elseif slot.t < newest then
					newest = slot.t
					self.move = slot.name
				end
			end
		end
	end
	evalMove(self)
	local mv = self.mv
	-- Glides: down steep descents, and coasting after a long boost; a long glide still flicks the tail now and then.
	local diveDeg = -asin(clamp(rotate(qx, qy, qz, qw, FORWARD).y, -1, 1)) / DEG
	if b > 0.5 then
		self.boostTime += dt
	else
		if self.boostTime > G.LONG_BOOST then
			self.coastLeft = G.COAST * self.moveScale
		end
		self.boostTime = 0
	end
	self.coastLeft = max(0, self.coastLeft - dt)
	local glideGoal = max(
		smoothstep(G.DESCENT_DEG, G.FULL_DEG, diveDeg) * (1 - b),
		if self.coastLeft > 0 then 1 else 0,
		clamp(coasting, 0, 1)
	) * (if self.move or self.thrash > 0 then 0 else 1)
	self.glide += (glideGoal - self.glide) * (1 - exp(-G.RATE * c * dt))
	if self.glide > 0.8 then
		self.glideTime += dt
		if self.glideTime > G.FLICK_EVERY * self.moveScale then
			self.kick = 1
			self.glideTime = 0
		end
	else
		self.glideTime = 0
	end
	-- The beat: speed in total lengths a second over the stride, so the sweep holds steady and the beat carries the
	-- speed; within its floor and cap, both slowed by size. A breach may pass the cap.
	local speedTL = speed * self.length / self.TL
	local hz = clamp(speedTL / st.stride * (1 + B.BOOST_BEATS * b), B.MIN_HZ * c, B.MAX_HZ * c)
	hz = min(hz * mv.beatMul, B.MAX_HZ * c * 1.5) * (1 - G.SLOW_BEAT * self.glide)
	self.hz = hz
	local ampGoal = st.sweep
		* min((1 + B.BOOST_SWEEP * b) * (1 + B.KICK * self.kick) * mv.ampMul, B.MAX_SWEEP)
		* (1 - (1 - G.RESIDUAL) * self.glide)
	self.amp += (ampGoal - self.amp) * (1 - exp(-B.AMP_RATE * c * dt))
	-- The jaw hangs a little open, more while boosting; a move's gape takes over while it plays.
	local J = SwimConfig.JAW
	local jawGoal = (J.CRUISE_DEG + (J.BOOST_DEG - J.CRUISE_DEG) * b) * DEG
	self.jawEase += (jawGoal - self.jawEase) * (1 - exp(-J.RATE * c * dt))
	self.jaw = self.jawEase + (mv.jaw - self.jawEase) * mv.jawW
	-- Nose up at slow speed (by style), side-swimming (the great hammerhead), and the moves' rolls and pitches: all
	-- drawn on the head's frame, so the body takes them up behind it.
	local T = SwimConfig.TRIM
	local trimGoal = st.trimDeg * DEG * (1 - smoothstep(T.SLOW, T.LEVEL, speed))
	self.trim += (trimGoal - self.trim) * (1 - exp(-T.RATE * c * dt))
	if self.profile.sideSwim then
		sideSwim(self, dt)
	end
	local ax, ay, az, aw = axisAngle(RIGHT, -(self.trim + mv.pitch))
	local bx, by, bz, bw = axisAngle(FORWARD, self.sideRoll + mv.roll)
	local L = self.leadQ
	self.leadPrev = self.leadPos
	self.leadPos = pos
	L[5], L[6], L[7], L[8] = L[1], L[2], L[3], L[4]
	local lx, ly, lz, lw = mul(qx, qy, qz, qw, ax, ay, az, aw)
	L[1], L[2], L[3], L[4] = mul(lx, ly, lz, lw, bx, by, bz, bw)
	local steps = max(1, math.ceil(dt / SwimConfig.MAX_STEP - 1e-9))
	if maxSteps and steps > maxSteps then
		steps = maxSteps
	end
	local h = dt / steps
	local walkHz = SwimConfig.PECTORAL.WALK_HZ
	for s = 1, steps do
		local t = s / steps
		self.phase = (self.phase + TAU * hz * h) % TAU
		self.headPhase = (self.headPhase + TAU * hz * B.HEAD_OSC_RATIO * h) % TAU
		self.walkPhase = (self.walkPhase + TAU * walkHz * c * h) % TAU
		self.ratio = min(h / self.lastH, 2)
		self.lastH = h
		local sx, sy, sz, sw = slerp(L[5], L[6], L[7], L[8], L[1], L[2], L[3], L[4], t)
		self:spine(h, self.leadPrev + (self.leadPos - self.leadPrev) * t, sx, sy, sz, sw)
		self:pose(h, nil, lobesOnly)
	end
end

-- The spine on one substep: the head rides the lead frame; every joint behind it keeps the momentum the water leaves
-- it, springs back towards its rest angle, keeps its bone's length and bends no further than its limit; then each
-- segment takes up the roll of the one in front, with a lag.
function SwimBody.spine(self: SwimBody, h: number, pos: Vec, qx: number, qy: number, qz: number, qw: number)
	local X, P, W, D = self.X, self.P, self.W, self.D
	local c, st = self.clock, self.style
	local dampAlong, dampSide = exp(-SwimConfig.DRAG_ALONG * h), exp(-SwimConfig.DRAG_SIDE * h)
	local ratio = self.ratio
	X[1], P[1] = pos, pos
	X[2] = rotate(qx, qy, qz, qw, self.R[2] - self.R[1]) + pos
	P[2] = X[2]
	D[1], D[2], D[3], D[4] = qx, qy, qz, qw
	W[1] = rotate(qx, qy, qz, qw, self.u[1])
	local loose = self.mv.loose
	local TW = SwimConfig.TWIST
	local twist = 1 - exp(-(st.twistRate + (TW.LOOSE_RATE - st.twistRate) * loose) * c * h)
	local twistMax = (st.twistMaxDeg + (TW.LOOSE_MAX_DEG - st.twistMaxDeg) * loose) * DEG
	for j = 3, #self.R do
		local s = j - 1 -- the segment ending at joint j
		local o, op = 4 * (s - 1), 4 * (s - 2) -- its quaternion, and the one in front's
		local x, p = X[j], P[j]
		-- Momentum: the last substep's motion, damped weakly along the body's line here (the segment's heading less
		-- its rest bend), strongly across it.
		local motion = (x - p) * ratio
		local line = rotate(D[o + 1], D[o + 2], D[o + 3], D[o + 4], FORWARD)
		local fwd = dot(motion, line)
		motion = (motion - line * fwd) * dampSide + line * (fwd * dampAlong)
		p = x
		x += motion
		local px, py, pz, pw = D[op + 1], D[op + 2], D[op + 3], D[op + 4]
		local ideal = rotate(px, py, pz, pw, self.e[s]) -- the rest angle, carried by the segment in front
		local before = x
		x += (X[j - 1] + ideal * self.len[s] - x) * (1 - exp(-self.stiff[s] * c * h)) -- spring back towards it...
		p += x - before -- ...moving the last position too, so it adds no momentum
		local a = norm(x - X[j - 1])
		local ang = acos(clamp1(dot(a, ideal)))
		if ang > self.bend[s] then
			a = turnTowards(a, ideal, ang - self.bend[s])
		end
		X[j] = X[j - 1] + a * self.len[s]
		P[j] = p
		-- Roll: this segment's up eases towards the up the segment in front carries, never more than twistMax apart.
		local target = orthoUp(rotate(px, py, pz, pw, self.u[s]), a)
		local up = orthoUp(W[s], a)
		local tw = acos(clamp1(dot(up, target)))
		up = turnTowards(up, target, tw - min(tw * (1 - twist), twistMax))
		W[s] = up
		local fx, fy, fz, fw = frameQuat(a, up)
		local R = self.restInv
		D[o + 1], D[o + 2], D[o + 3], D[o + 4] = mul(fx, fy, fz, fw, R[o + 1], R[o + 2], R[o + 3], R[o + 4])
	end
end

-- One fin: its pose (the jobs it's doing), then a spring towards it that the body's motion excites but steady swimming
-- doesn't bend, never flexing more than the fin's limit.
local function fin(self: SwimBody, f: Fin, h: number, snap: boolean?)
	local Q = self.outQ
	local op = 4 * (f.parent - 1)
	local px, py, pz, pw = Q[op + 1], Q[op + 2], Q[op + 3], Q[op + 4]
	place(self, f.index)
	local head = self.headPos[f.index]
	f.head = head
	local d = rotate(px, py, pz, pw, f.restDir) -- where the posed body carries it
	local F = rotate(px, py, pz, pw, FORWARD)
	local cfg = f.cfg
	local sweep = min(cfg.SWEEP_MAX_DEG, cfg.SWEEP_DEG * self.speed * self.length / self.TL) * DEG
	local sx, sy, sz, sw = 0, 0, 0, 1
	if f.kind == PECTORAL then
		local PE, m = SwimConfig.PECTORAL, self.mv
		local side = f.side
		local inside = clamp(side * self.yawRate / PE.TURN_REF, 0, 1)
		local climb = clamp(self.pitchRate / PE.PITCH_REF, 0, 1)
		local dive = clamp(-self.pitchRate / PE.PITCH_REF, 0, 1)
		local brake = clamp(-self.accel / PE.BRAKE_REF, 0, 1) * (1 - self.boost)
		local fwd = PE.TURN_FWD_DEG * inside + PE.BRAKE_DEG * brake - PE.TUCK_DEG * self.boost
		local down = PE.TURN_DOWN_DEG * inside + 0.4 * PE.BRAKE_DEG * brake
		local twist = PE.CLIMB_DEG * climb - PE.DIVE_DEG * dive + PE.TURN_TWIST_DEG * inside
		if self.profile.walk then
			local walk = 1 - smoothstep(0, PE.WALK_BELOW, self.speed)
			local stride = self.walkPhase + (if side > 0 then 0 else math.pi)
			fwd += PE.WALK_DEG * walk * sin(stride)
			down += 6 * walk * max(0, cos(stride))
		end
		if self.profile.scull then
			down += PE.SCULL_DEG * sin(self.phase + math.pi / 2)
		end
		fwd = fwd * DEG - sweep - m.pecTuck
		down = down * DEG + m.pecDown
		sx, sy, sz, sw = swingTowards(d, F, fwd) -- forward (or back)
		local qx, qy, qz, qw = swingTowards(rotate(sx, sy, sz, sw, d), -rotate(px, py, pz, pw, UP), down) -- down
		sx, sy, sz, sw = mul(qx, qy, qz, qw, sx, sy, sz, sw)
		qx, qy, qz, qw = axisAngle(rotate(sx, sy, sz, sw, d), side * twist * DEG) -- the trailing edge up or down
		sx, sy, sz, sw = mul(qx, qy, qz, qw, sx, sy, sz, sw)
	elseif f.kind == LOBE then
		-- Carry the wave on through the tail: aim the lobe along the midline's chord from its pivot to its tip, and
		-- curl it with the rear in a whip.
		local parentFin = if f.parentFin > 0 then self.fins[f.parentFin] else nil
		local parentLat = if parentFin then parentFin.lat else self.ang[7]
		local parentVert = if parentFin then parentFin.vert else self.angV[7]
		local up = self.W[7]
		-- Turning about the tail's up swings the tip by its reach across that axis, not its length along the body.
		local xm = (f.x0 + f.x1) / 2
		local cosUp = dot(d, up)
		local reach = f.len * sqrt(max(0, 1 - cosUp * cosUp))
		local a = if reach > 0.2 * f.len then atan2((midline(self, f.x1) - midline(self, f.x0)) * self.TL, reach) else 0
		a += moveYaw(self, xm, -1)
		f.lat = -a
		f.vert = moveLift(self, xm, -1) * f.vertScale
		sx, sy, sz, sw = axisAngle(up, f.lat - parentLat)
		if f.vert ~= parentVert then
			local along = norm(self.X[8] - self.X[7])
			local qx, qy, qz, qw = axisAngle(norm(cross(along, up)), f.vert - parentVert)
			sx, sy, sz, sw = mul(qx, qy, qz, qw, sx, sy, sz, sw)
		end
	elseif sweep > 0 then
		sx, sy, sz, sw = swingTowards(d, -F, sweep) -- dorsal fins and pectoral tips sweep back
	end
	f.px, f.py, f.pz, f.pw = sx, sy, sz, sw
	local goalDir = rotate(sx, sy, sz, sw, d)
	local goal = head + goalDir * f.len
	f.goalDir, f.goal = goalDir, goal
	if snap then
		f.off, f.offVel, f.goalPrev, f.goalVel, f.fresh = ZERO, ZERO, goal, ZERO, true
	end
	if h > 0 then
		-- The goal's change of velocity jolts the tip, which then rings back on a damped spring, solved exactly over
		-- the substep so it rings the same at any frame rate. Moving steadily, the fin doesn't bend.
		local goalVel = (goal - f.goalPrev) * (1 / h)
		if not f.fresh then
			f.offVel -= goalVel - f.goalVel
		end
		f.fresh, f.goalVel, f.goalPrev = false, goalVel, goal
		local w = TAU * max(cfg.HZ * self.clock, cfg.BEATS * self.hz)
		local z = cfg.ZETA
		local wd = w * sqrt(1 - z * z)
		local e = exp(-z * w * h)
		local cs, sn = cos(wd * h), sin(wd * h) / wd
		local off, vel = f.off, f.offVel
		f.off = off * (e * (cs + z * w * sn)) + vel * (e * sn)
		f.offVel = vel * (e * (cs - z * w * sn)) + off * (-e * w * w * sn)
		-- Curled into a spin's wheel (the caller's `wheel`), the fins are held to their pose, the more the tighter it
		-- curls. A spin past its fins' ring drives them to their limit, where they chattered every frame: on a great
		-- white from 18 radians a second at 60 frames a second, and on a lemon shark's 30 at 90 and more (the user,
		-- 2026-11-13: "Fix animation choppiness happens on shark when spinning horizontally for too long").
		if self.wheel ~= 0 then
			local hold = exp(-SwimConfig.WHEEL_FIN_HOLD * abs(self.wheel) * self.clock * h)
			f.off *= hold
			f.offVel *= hold
		end
	end
	local a = norm(goal + f.off - head)
	if acos(clamp1(dot(a, goalDir))) > f.maxAngle then
		a = turnTowards(goalDir, a, f.maxAngle)
		local off = head + a * f.len - goal
		f.off = off
		local out = norm(off) -- at its limit it stops moving outward
		local outward = dot(f.offVel, out)
		if outward > 0 then
			f.offVel -= out * outward
		end
	end
	f.tip = head + a * f.len
	local bx, by, bz, bw = fromUnitVectors(goalDir, a)
	bx, by, bz, bw = mul(bx, by, bz, bw, sx, sy, sz, sw)
	local o = 4 * (f.index - 1)
	Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4] = mul(bx, by, bz, bw, px, py, pz, pw)
end

-- The drawn pose: the wave and the moves laid over the spine, the bones placed down the chain, then the fins.
-- snap: put each fin at its pose, still (a reset). lobesOnly: as step's.
function SwimBody.pose(self: SwimBody, h: number, snap: boolean?, lobesOnly: boolean?)
	local Q, D, V, X, W = self.outQ, self.D, self.V, self.X, self.W
	local y, ang, angV, xj, xm = self.y, self.ang, self.angV, self.xj, self.xm
	local TL, style = self.TL, self.style
	local maxHead = SwimConfig.BEAT.HEAD_MAX_DEG * DEG
	for j = 1, #y do
		y[j] = midline(self, xj[j])
	end
	for s = 1, #CHAIN do
		-- Aim each bone along its chord of the midline: the midline's rise over the segment's run along the body, so a
		-- steep wave levels off instead of folding a short bone sideways. Head and Chest reach from the centre towards
		-- the snout, the rest towards the tail; a turn about the segment's up by +a swings a snout-ward far end left, a
		-- tail-ward one right.
		local isHead = s <= 2
		local far, near = if isHead then s else s + 1, if isHead then s + 1 else s
		local a = atan2((y[far] - y[near]) * TL, abs(xj[far] - xj[near]) * TL)
		if s == 1 then
			a = clamp(a, -maxHead, maxHead) + style.headOscDeg * DEG * sin(self.headPhase)
		end
		local which = if isHead then s - 1 else -1
		a += moveYaw(self, xm[s], which)
		local turn = if isHead then a else -a
		local lift = moveLift(self, xm[s], which)
		ang[s], angV[s] = turn, lift
		local o = 4 * (s - 1)
		local ax, ay, az, aw = axisAngle(W[s], turn)
		local vx, vy, vz, vw = mul(ax, ay, az, aw, D[o + 1], D[o + 2], D[o + 3], D[o + 4])
		if lift ~= 0 then
			-- Up: about the axis taking the far end towards the segment's up.
			local f = norm(X[s + 1] - X[s])
			if isHead then
				f = -f
			end
			local bx, by, bz, bw = axisAngle(norm(cross(f, W[s])), lift)
			vx, vy, vz, vw = mul(bx, by, bz, bw, vx, vy, vz, vw)
		end
		V[o + 1], V[o + 2], V[o + 3], V[o + 4] = vx, vy, vz, vw
	end
	-- Root carries the chest's frame, placed so the chest and the spine start at the centre joint, and the whole body
	-- sways by the midline's offset there.
	Q[1], Q[2], Q[3], Q[4] = V[5], V[6], V[7], V[8]
	local sway = norm(cross(norm(X[4] - X[3]), W[3])) * (y[3] * TL)
	self.headPos[1] = X[3] - rotate(V[5], V[6], V[7], V[8], self.rootOffset) + sway
	for s = 1, #CHAIN do
		local o, v = 4 * (self.chainIndex[s] - 1), 4 * (s - 1)
		Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4] = V[v + 1], V[v + 2], V[v + 3], V[v + 4]
	end
	for _, i in self.placeIndex do
		place(self, i)
	end
	if self.jawIndex > 0 then
		local o, oh = 4 * (self.jawIndex - 1), 4 * (self.headIndex - 1)
		local hx, hy, hz, hw = Q[oh + 1], Q[oh + 2], Q[oh + 3], Q[oh + 4]
		local jx, jy, jz, jw = axisAngle(RIGHT, self.jaw)
		Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4] = mul(hx, hy, hz, hw, jx, jy, jz, jw)
		place(self, self.jawIndex)
		local shift = rotate(hx, hy, hz, hw, self.headDir) * (self.mv.jawFwd * TL)
		self.jawShift = shift
		self.headPos[self.jawIndex] += shift
	end
	for _, f in self.fins do
		if lobesOnly and f.kind ~= LOBE then
			-- Carried rigid on its parent, at rest: its change from rest is its parent's (so its Transform is none),
			-- and its head and tip are kept for what hangs off them.
			local i = f.index
			local op, o = 4 * (f.parent - 1), 4 * (i - 1)
			local px, py, pz, pw = Q[op + 1], Q[op + 2], Q[op + 3], Q[op + 4]
			Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4] = px, py, pz, pw
			place(self, i)
			local head = self.headPos[i]
			f.head = head
			f.tip = head + rotate(px, py, pz, pw, f.restDir) * f.len
			f.rigid = true
		elseif f.rigid then
			-- Posed again after riding rigid: put at its pose, still, as a reset puts it, and sprung from the next
			-- substep on. Its spring was left wherever it was when it went rigid, and would whip it from there.
			f.rigid = false
			fin(self, f, 0, true)
		else
			fin(self, f, h, snap)
		end
	end
end

-- Every driven bone's head placed from Root's head and the bones' rotations as they stand in outQ, parents first, the
-- jaw shot out as its move has it (jawShift): for a body whose rotations come from somewhere else (a shark's ragdoll
-- on land, shark-movement.md). Not in the swim viewer's reference.
function SwimBody.placeAll(self: SwimBody)
	for _, i in self.placeIndex do
		place(self, i)
	end
	if self.jawIndex > 0 then
		place(self, self.jawIndex)
		local Q, oh = self.outQ, 4 * (self.headIndex - 1)
		local shift = rotate(Q[oh + 1], Q[oh + 2], Q[oh + 3], Q[oh + 4], self.headDir) * (self.mv.jawFwd * self.TL)
		self.jawShift = shift
		self.headPos[self.jawIndex] += shift
	end
	local Q = self.outQ
	for _, f in self.fins do
		place(self, f.index)
		local head = self.headPos[f.index]
		local o = 4 * (f.index - 1)
		f.head = head
		f.tip = head + rotate(Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4], f.restDir) * f.len
	end
end

SwimBody.bankUp = bankUp
SwimBody.frameQuat = frameQuat
SwimBody.rotate = rotate
SwimBody.CHAIN = CHAIN
-- What a fin in `fins` is (its `kind`): for what hangs off the fins' tips (SwimFx).
SwimBody.FIN_PECTORAL, SwimBody.FIN_LOBE, SwimBody.FIN_OTHER = PECTORAL, LOBE, OTHER

return SwimBody
