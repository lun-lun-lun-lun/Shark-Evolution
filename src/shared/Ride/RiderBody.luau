--!strict
--!native
-- Spec: wiki/systems/riders.md
-- A rider: a player's own avatar, R6 or R15 in any proportions, sitting astride their shark's back and posed every frame
-- from the shark's motion. Nothing is keyframed: the pose is built from the avatar's own measured joints, so it fits any
-- body, and every client poses every rider from the shark it already draws, so a rider costs no network.
--
-- How (after reports/Avatar riders and game animation.md, and SMASH's R6 retargeting handoff):
-- - Measure: the rig's joints at rest (each joint's Part0, Part1, C0 and C1, each part's size) give every pivot, limb
--   length and axis, whatever the avatar's scale or body type. R6's rigid arms and legs are aimed along the chord of a
--   virtual two-segment limb, as SMASH maps Sifu's motion onto R6.
-- - Seat: the crotch sits on the back's top at the seat. The legs wrap the back's cross-section (the shape the shark
--   is built on) just clear of the skin, and the hands hold its back ahead.
-- - Move: the torso is a damped spring on the hips. It balances against the slow part of the felt acceleration (leaning
--   into turns and boosts, and back toward upright when the shark rolls) and is jolted by the quick part (lagging back
--   as a boost kicks in, pitching forward on a sudden stop), in proportion and soft-capped. The head keeps its gaze and
--   follows on its own spring, the pelvis lifts when the shark drops away, dangling legs swing, and moments add holding
--   on, a bite's lunge, a rodeo wave in the air, a cheer and a flail.
-- - Solve: every part's world rotation, then each joint's Transform = (Part0 · C0)⁻¹ · Part1 · C1, a rotation only
--   since the parts are placed down the chain from the root; the root part goes where the pelvis lands with the root
--   joint at rest.
--
-- Pure math on numbers and vectors, so it runs the same in Lune and in Roblox. Rotations are three column vectors (the
-- part's right, up and back in world space). Nothing allocates per frame.

local RiderConfig = require(script.Parent.RiderConfig)

local C = RiderConfig

type Vec = typeof(vector.create(0, 0, 0))

local sqrt, sin, cos, atan2, exp, abs, min, max =
	math.sqrt, math.sin, math.cos, math.atan2, math.exp, math.abs, math.min, math.max
local dot, cross = vector.dot, vector.cross
local TAU = 2 * math.pi
local DEG = math.pi / 180
local ZERO = vector.create(0, 0, 0)
local X0 = vector.create(1, 0, 0)
local Y0 = vector.create(0, 1, 0)
local Z0 = vector.create(0, 0, 1)

local function clamp(x: number, lo: number, hi: number): number
	return if x < lo then lo elseif x > hi then hi else x
end

local function length(v: Vec): number
	return sqrt(dot(v, v))
end

local function unit(v: Vec, fallback: Vec): Vec
	local l = sqrt(dot(v, v))
	return if l > 1e-9 then v / l else fallback
end

local function lerp(a: Vec, b: Vec, t: number): Vec
	return a + (b - a) * t
end

local function ease(rate: number, dt: number): number
	return 1 - exp(-rate * dt)
end

-- R · v, for R as columns (x, y, z).
local function rmul(ax: Vec, ay: Vec, az: Vec, v: Vec): Vec
	return ax * v.x + ay * v.y + az * v.z
end

-- Rᵀ · v.
local function rtmul(ax: Vec, ay: Vec, az: Vec, v: Vec): Vec
	return vector.create(dot(ax, v), dot(ay, v), dot(az, v))
end

-- A · B.
local function rr(ax: Vec, ay: Vec, az: Vec, bx: Vec, by: Vec, bz: Vec): (Vec, Vec, Vec)
	return rmul(ax, ay, az, bx), rmul(ax, ay, az, by), rmul(ax, ay, az, bz)
end

-- Aᵀ · B.
local function rtr(ax: Vec, ay: Vec, az: Vec, bx: Vec, by: Vec, bz: Vec): (Vec, Vec, Vec)
	return rtmul(ax, ay, az, bx), rtmul(ax, ay, az, by), rtmul(ax, ay, az, bz)
end

-- Rᵀ as columns.
local function transpose(ax: Vec, ay: Vec, az: Vec): (Vec, Vec, Vec)
	return vector.create(ax.x, ay.x, az.x), vector.create(ax.y, ay.y, az.y), vector.create(ax.z, ay.z, az.z)
end

local function rotX(a: number): (Vec, Vec, Vec)
	local c, s = cos(a), sin(a)
	return X0, vector.create(0, c, s), vector.create(0, -s, c)
end

local function rotY(a: number): (Vec, Vec, Vec)
	local c, s = cos(a), sin(a)
	return vector.create(c, 0, -s), Y0, vector.create(s, 0, c)
end

local function rotZ(a: number): (Vec, Vec, Vec)
	local c, s = cos(a), sin(a)
	return vector.create(c, s, 0), vector.create(-s, c, 0), Z0
end

-- A body part's turn in a rider's terms, in its parent's frame (+X right, +Y up, +Z back): turn right by `turn`, then
-- lean forward by `forward`, then lean right by `right`, all radians.
local function bend(forward: number, right: number, turn: number): (Vec, Vec, Vec)
	local ax, ay, az = rotY(-turn)
	local bx, by, bz = rotX(-forward)
	ax, ay, az = rr(ax, ay, az, bx, by, bz)
	local cx, cy, cz = rotZ(-right)
	return rr(ax, ay, az, cx, cy, cz)
end

-- Any unit vector square to unit v.
local function square(v: Vec): Vec
	local a = if abs(v.x) < 0.9 then X0 else Y0
	return unit(cross(v, a), Z0)
end

-- The rotation taking the part's local axis `al` (unit) to world `aw` (unit), and its local axis `hl` (unit, square to
-- al) to world `hw` made square to aw; `cl` is al × hl.
local function aim(al: Vec, hl: Vec, cl: Vec, aw: Vec, hw: Vec): (Vec, Vec, Vec)
	local h = hw - aw * dot(aw, hw)
	h = if dot(h, h) > 1e-10 then h / length(h) else square(aw)
	local c = cross(aw, h)
	return aw * al.x + h * hl.x + c * cl.x, aw * al.y + h * hl.y + c * cl.y, aw * al.z + h * hl.z + c * cl.z
end

-- One exact step of a damped spring, x'' = -w²(x - e(t)) - 2·z·w·x', over h seconds, its rest point e moving evenly from
-- e0 to e1 across the step (each frame's goal is joined to the last by a straight line, so a push that starts between
-- frames lands the same at 30 fps as at 144). Stable at any step; z of 1 or more is solved as critically damped.
local function spring(x: number, v: number, e0: number, e1: number, w: number, z: number, h: number): (number, number)
	-- a ramp's own solution is the ramp, lagging 2·z·r/w behind it; what's left rings down on its own
	if z >= 0.999 then
		z = 1
	end
	local r = (e1 - e0) / h
	local lag = 2 * z * r / w
	local y = x - (e0 - lag)
	local u = v - r
	local ny, nu
	if z < 0.999 then
		local wd = w * sqrt(1 - z * z)
		local e = exp(-z * w * h)
		local c, s = cos(wd * h), sin(wd * h)
		ny, nu = e * (y * c + (u + z * w * y) / wd * s), e * (u * c - (z * w * u + w * w * y) / wd * s)
	else
		local e = exp(-w * h)
		local j = u + w * y
		ny, nu = (y + j * h) * e, (u - w * j * h) * e
	end
	return ny + e1 - lag, nu + r
end

-- A soft cap: about x for small x, never past ±limit.
local function soft(x: number, limit: number): number
	return limit * math.tanh(x / limit)
end

-- CFrame:GetComponents() (x, y, z, then the rotation by rows) as a position and three columns.
local function components(c: { number }): (Vec, Vec, Vec, Vec)
	return vector.create(c[1], c[2], c[3]),
		vector.create(c[4], c[7], c[10]),
		vector.create(c[5], c[8], c[11]),
		vector.create(c[6], c[9], c[12])
end

export type JointSpec = { name: string, part0: string, part1: string, c0: { number }, c1: { number } }
-- A rig as the client reads it from an avatar: "R6" or "R15", its joints and its parts' sizes.
export type RigSpec = { rig: string, joints: { JointSpec }, sizes: { [string]: Vec } }
-- The back's cross-section at the seat, in studs: its half width x[k] at dy[k] studs under its top (dy[1] = 0, then
-- falling to its bottom), the body being mirrored.
export type Shape = { dy: { number }, x: { number } }

type Joint = {
	name: string,
	p0: number,
	p1: number,
	c0P: Vec,
	c0X: Vec,
	c0Y: Vec,
	c0Z: Vec,
	c1P: Vec,
	c1X: Vec,
	c1Y: Vec,
	c1Z: Vec,
	-- Part1's rest rotation in Part0's frame, C0·C1⁻¹
	restX: Vec,
	restY: Vec,
	restZ: Vec,
}

-- An arm or a leg. R15: the upper joint (shoulder, hip), the middle (elbow, knee) and the last (wrist, ankle). R6: the
-- upper joint only (mid and last 0).
type Limb = {
	side: number, -- -1 left, 1 right
	upper: number,
	mid: number,
	last: number,
	-- each part's along axis (towards its far end), right, and along × right, in its own space, made square
	ua: Vec,
	ur: Vec,
	uc: Vec,
	la: Vec,
	lr: Vec,
	lc: Vec,
	a: number, -- upper segment, studs (R6: half the limb)
	b: number, -- lower segment (R6: half the limb)
	whole: number, -- pivot to the far end
	thick: number,
	pivot: Vec, -- the upper joint's pivot at rest, in the pelvis's frame
	-- R6: the block's own top middle at rest (its virtual shoulder or hip, pelvis frame), and half its length. R15: the
	-- pivot, and 0.
	socket: Vec,
	half: number,
}

export type Rig = {
	r6: boolean,
	parts: { string },
	joints: { Joint },
	jointIndex: { [string]: number },
	root: number, -- HumanoidRootPart
	pelvis: number, -- LowerTorso or Torso
	chest: number, -- UpperTorso; the Torso on R6
	head: number,
	rootJoint: number,
	waist: number, -- 0 on R6
	neck: number,
	arms: { Limb }, -- left, right
	legs: { Limb },
	crotch: Vec, -- where it sits on the back, in the pelvis's frame
	shoulders: Vec, -- the shoulders' middle at rest, pelvis frame
	shoulderHalf: number, -- half the shoulders' width
	armLength: number,
	legThick: number,
	pelvisDepth: number,
	height: number, -- standing, feet to the top of the head
	-- the root part's frame from the pelvis's: root = pelvis · (C1 · C0⁻¹) of the root joint
	mP: Vec,
	mX: Vec,
	mY: Vec,
	mZ: Vec,
}

local R15_ARMS = {
	{ "LeftShoulder", "LeftElbow", "LeftWrist" },
	{ "RightShoulder", "RightElbow", "RightWrist" },
}
local R15_LEGS = { { "LeftHip", "LeftKnee", "LeftAnkle" }, { "RightHip", "RightKnee", "RightAnkle" } }
local R6_ARMS = { { "Left Shoulder" }, { "Right Shoulder" } }
local R6_LEGS = { { "Left Hip" }, { "Right Hip" } }
local R6_NEED: { string } = { "RootJoint", "Neck", "Left Shoulder", "Right Shoulder", "Left Hip", "Right Hip" }
local R15_NEED: { string } = {
	"Root",
	"Waist",
	"Neck",
	"LeftShoulder",
	"LeftElbow",
	"LeftWrist",
	"RightShoulder",
	"RightElbow",
	"RightWrist",
	"LeftHip",
	"LeftKnee",
	"LeftAnkle",
	"RightHip",
	"RightKnee",
	"RightAnkle",
}

local RiderBody = {}
RiderBody.__index = RiderBody

-- Reads a rig at rest: nil if it lacks a joint a rider needs.
function RiderBody.measure(spec: RigSpec): Rig?
	local r6 = spec.rig == "R6"
	local parts: { string } = {}
	local partIndex: { [string]: number } = {}
	local function part(name: string): number
		local i = partIndex[name]
		if not i then
			table.insert(parts, name)
			i = #parts
			partIndex[name] = i
		end
		return i
	end
	local root = part("HumanoidRootPart")
	local joints: { Joint } = {}
	local jointIndex: { [string]: number } = {}
	for _, j in spec.joints do
		if jointIndex[j.name] == nil then
			local p0, p1 = part(j.part0), part(j.part1)
			local aP, aX, aY, aZ = components(j.c0)
			local bP, bX, bY, bZ = components(j.c1)
			local tx, ty, tz = transpose(bX, bY, bZ)
			local rx, ry, rz = rr(aX, aY, aZ, tx, ty, tz)
			table.insert(joints, {
				name = j.name,
				p0 = p0,
				p1 = p1,
				c0P = aP,
				c0X = aX,
				c0Y = aY,
				c0Z = aZ,
				c1P = bP,
				c1X = bX,
				c1Y = bY,
				c1Z = bZ,
				restX = rx,
				restY = ry,
				restZ = rz,
			})
			jointIndex[j.name] = #joints
		end
	end
	local need: { string } = if r6 then R6_NEED else R15_NEED
	for _, name in need do
		if not jointIndex[name] then
			return nil
		end
	end
	local rootJoint = jointIndex[if r6 then "RootJoint" else "Root"]
	if joints[rootJoint].p0 ~= root then
		return nil
	end
	-- Every part's rest frame in the root part's space, down the chain from the root.
	local n = #parts
	local wP: { Vec } = table.create(n, ZERO)
	local wX: { Vec } = table.create(n, X0)
	local wY: { Vec } = table.create(n, Y0)
	local wZ: { Vec } = table.create(n, Z0)
	local placed: { boolean } = table.create(n, false)
	placed[root] = true
	local progress = true
	while progress do
		progress = false
		for _, J in joints do
			if placed[J.p0] and not placed[J.p1] then
				local px, py, pz = wX[J.p0], wY[J.p0], wZ[J.p0]
				local pivot = wP[J.p0] + rmul(px, py, pz, J.c0P)
				local cx, cy, cz = rr(px, py, pz, J.restX, J.restY, J.restZ)
				wX[J.p1], wY[J.p1], wZ[J.p1] = cx, cy, cz
				wP[J.p1] = pivot - rmul(cx, cy, cz, J.c1P)
				placed[J.p1] = true
				progress = true
			end
		end
	end
	local pelvis = joints[rootJoint].p1
	-- Measured in the pelvis's frame.
	local qP, qX, qY, qZ = wP[pelvis], wX[pelvis], wY[pelvis], wZ[pelvis]
	local function inPelvis(p: Vec): Vec
		return rtmul(qX, qY, qZ, p - qP)
	end
	local function pivotOf(name: string): Vec
		local J = joints[jointIndex[name]]
		return inPelvis(wP[J.p0] + rmul(wX[J.p0], wY[J.p0], wZ[J.p0], J.c0P))
	end
	local function pointOf(i: number, p: Vec): Vec
		return inPelvis(wP[i] + rmul(wX[i], wY[i], wZ[i], p))
	end
	-- A pelvis-frame direction in part i's own space.
	local function dirIn(i: number, d: Vec): Vec
		return rtmul(wX[i], wY[i], wZ[i], rmul(qX, qY, qZ, d))
	end
	local function size(i: number): Vec
		return spec.sizes[parts[i]] or vector.create(1, 1, 1)
	end
	local function axes(along: Vec, hint: Vec): (Vec, Vec, Vec)
		local a = unit(along, -Y0)
		local h = hint - a * dot(a, hint)
		h = if dot(h, h) > 1e-10 then h / length(h) else square(a)
		return a, h, cross(a, h)
	end
	local function limb(names: { string }, side: number, leg: boolean): Limb
		local U = joints[jointIndex[names[1]]]
		local up = U.p1
		local pivotLocal = U.c1P -- the upper joint's pivot in the upper part's space
		local L: Limb = {
			side = side,
			upper = jointIndex[names[1]],
			mid = 0,
			last = 0,
			ua = ZERO,
			ur = ZERO,
			uc = ZERO,
			la = ZERO,
			lr = ZERO,
			lc = ZERO,
			a = 0,
			b = 0,
			whole = 0,
			thick = min(size(up).x, size(up).z),
			pivot = pivotOf(names[1]),
			socket = pivotOf(names[1]),
			half = 0,
		}
		if names[2] then
			local M = joints[jointIndex[names[2]]]
			local E = joints[jointIndex[names[3]]]
			local low = M.p1
			-- The upper part runs from its pivot to the middle joint's; the lower from there to the far end: the ankle for
			-- a leg, the hand's middle for an arm (the hand at rest, carried into the lower arm's space).
			local midInUpper = M.c0P
			local farInLower = if leg then E.c0P else E.c0P - rmul(E.restX, E.restY, E.restZ, E.c1P)
			L.mid, L.last = jointIndex[names[2]], jointIndex[names[3]]
			L.a = length(midInUpper - pivotLocal)
			L.b = length(farInLower - M.c1P)
			L.whole = L.a + L.b
			L.ua, L.ur, L.uc = axes(midInUpper - pivotLocal, dirIn(up, X0))
			L.la, L.lr, L.lc = axes(farInLower - M.c1P, dirIn(low, X0))
		else
			-- R6: one block, posed as the developer's R6 animations pose it (their motion viewer, measured on their 234
			-- favourites): along the lower segment of a virtual arm or leg (elbow to wrist, knee to ankle), its far face's
			-- middle on the virtual wrist or ankle, from a virtual shoulder or hip at its own top middle, the chain split as
			-- theirs is (R6_ARM_UPPER, R6_LEG_UPPER of the block's length above the elbow or knee)
			local h = size(up).y / 2
			L.half = h
			L.whole = 2 * h
			local upperShare = if leg then C.R6_LEG_UPPER else C.R6_ARM_UPPER
			L.a, L.b = L.whole * upperShare, L.whole * (1 - upperShare)
			L.ua, L.ur, L.uc = axes(-Y0, dirIn(up, X0))
			L.socket = pointOf(up, vector.create(0, h, 0))
		end
		return L
	end
	local armNames = if r6 then R6_ARMS else R15_ARMS
	local legNames = if r6 then R6_LEGS else R15_LEGS
	local arms = { limb(armNames[1], -1, false), limb(armNames[2], 1, false) }
	local legs = { limb(legNames[1], -1, true), limb(legNames[2], 1, true) }
	local legThick = (legs[1].thick + legs[2].thick) / 2
	local pelvisSize = size(pelvis)
	local hipY = (legs[1].pivot.y + legs[2].pivot.y) / 2
	local crotchY = if r6 then -pelvisSize.y / 2 else min(-pelvisSize.y / 2, hipY) - C.CROTCH_DROP * legThick
	local crotch = vector.create(0, crotchY, (legs[1].pivot.z + legs[2].pivot.z) / 2)
	local head = joints[jointIndex.Neck].p1
	-- Standing height: the lowest foot point to the top of the head.
	local bottom = math.huge
	for _, L in legs do
		local footPart = joints[if L.last ~= 0 then L.last else L.upper].p1
		bottom = min(bottom, pointOf(footPart, vector.create(0, -size(footPart).y / 2, 0)).y)
	end
	local top = pointOf(head, vector.create(0, size(head).y / 2, 0)).y
	-- root = pelvis · C1 · C0⁻¹ of the root joint
	local RJ = joints[rootJoint]
	local tX, tY, tZ = transpose(RJ.c0X, RJ.c0Y, RJ.c0Z)
	local mX, mY, mZ = rr(RJ.c1X, RJ.c1Y, RJ.c1Z, tX, tY, tZ)
	local mP = RJ.c1P - rmul(mX, mY, mZ, RJ.c0P)
	return {
		r6 = r6,
		parts = parts,
		joints = joints,
		jointIndex = jointIndex,
		root = root,
		pelvis = pelvis,
		chest = if r6 then pelvis else joints[jointIndex.Waist].p1,
		head = head,
		rootJoint = rootJoint,
		waist = if r6 then 0 else jointIndex.Waist,
		neck = jointIndex.Neck,
		arms = arms,
		legs = legs,
		crotch = crotch,
		shoulders = (arms[1].pivot + arms[2].pivot) / 2,
		shoulderHalf = abs(arms[2].pivot.x - arms[1].pivot.x) / 2,
		armLength = (arms[1].whole + arms[2].whole) / 2,
		legThick = legThick,
		pelvisDepth = pelvisSize.z,
		height = top - bottom,
		mP = mP,
		mX = mX,
		mY = mY,
		mZ = mZ,
	}
end

-- How big a rider is drawn on a shark `sharkLength` studs long, for an avatar `height` studs tall standing as built.
function RiderBody.scaleFor(sharkLength: number, height: number): number
	local s = C.REF_SCALE
	if sharkLength < C.SMALL_LENGTH then
		s *= sharkLength / C.SMALL_LENGTH
	elseif sharkLength > C.REF_LENGTH then
		s *= (sharkLength / C.REF_LENGTH) ^ C.BIG_EXPONENT
	end
	s = min(s, C.MAX_HEIGHT * sharkLength / max(height, 1e-3))
	return clamp(s, C.MIN_SCALE, C.MAX_SCALE)
end

-- Where the hands hold the back, from the seat point, for a rider sitting `pose`: (ahead, out), studs ahead of the
-- seat along the back and out to each side, for a back as high there as at the seat. The caller finds the skin there.
-- Astride or kneeling they reach ahead to the shark's head, GRIP_REACH of an arm from the shoulders; sitting with the
-- legs out, between the thighs just ahead of the crotch; lying down, either side of the head ahead of the shoulders.
function RiderBody.gripSpot(rig: Rig, pose: string?): (number, number)
	local s = rig.shoulders - rig.crotch
	if pose == "forward" then
		local hips = abs(rig.legs[2].pivot.x - rig.legs[1].pivot.x) / 2
		return C.BETWEEN_AHEAD * (rig.legs[1].a + rig.legs[2].a) / 2, C.BETWEEN_OUT * hips
	elseif pose == "prone" then
		return length(s) * (1 - C.PRONE_BACK) + C.PRONE_REACH * rig.armLength,
			rig.shoulderHalf + C.PRONE_OUT * rig.armLength
	end
	-- the shoulders, the torso leaning REST_PITCH forward about the crotch, which sits SEAT_SINK into the back
	local c, sn = cos(C.REST_PITCH), sin(C.REST_PITCH)
	local high = s.y * c + s.z * sn - C.SEAT_SINK * rig.legThick
	local ahead = s.y * sn - s.z * c
	local reach = C.GRIP_REACH * rig.armLength
	local run = if reach > high then sqrt(reach * reach - high * high) else 0.25 * reach
	return ahead + run, C.GRIP_SPREAD * rig.shoulderHalf
end

-- The back's half width at dy studs under its top (0 above it or under its bottom).
local function halfWidth(shape: Shape, dy: number): number
	local ys, xs = shape.dy, shape.x
	if dy > 0 or dy < ys[#ys] then
		return 0
	end
	for k = 1, #ys - 1 do
		local a, b = ys[k], ys[k + 1]
		if dy <= a and dy >= b then
			local t = if a ~= b then (a - dy) / (a - b) else 0
			return xs[k] + (xs[k + 1] - xs[k]) * t
		end
	end
	return 0
end
RiderBody.halfWidth = halfWidth

-- Whether a ball of radius r at (x, y) in the seat frame (y from the top of the back) touches the back.
local function touches(shape: Shape, x: number, y: number, r: number): boolean
	local bottom = shape.dy[#shape.dy]
	if y > r or y < bottom - r then
		return false
	end
	local w = max(halfWidth(shape, clamp(y, bottom, 0)), halfWidth(shape, clamp(y + r * 0.5, bottom, 0)))
	return abs(x) < w + r
end
RiderBody.touches = touches

-- Whether a limb segment from `from`, `len` long along `dir`, clears the back (skipping its root, which sits on it).
local function clears(shape: Shape, from: Vec, dir: Vec, len: number, r: number): boolean
	for k = 2, 7 do
		local p = from + dir * (len * k / 7)
		if touches(shape, p.x, p.y, r) then
			return false
		end
	end
	return true
end

-- Whether a whole segment clears the back, from its start (for an R6 block below the part allowed to graze).
local function clearsAll(shape: Shape, from: Vec, dir: Vec, len: number, r: number): boolean
	for k = 0, 8 do
		local p = from + dir * (len * k / 8)
		if touches(shape, p.x, p.y, r) then
			return false
		end
	end
	return true
end

-- A thigh's way down the side: out by `out` from straight down, forward by `fwd`.
local function thighDir(side: number, out: number, fwd: number): Vec
	return vector.create(side * sin(out) * cos(fwd), -cos(out) * cos(fwd), -sin(fwd))
end

-- A shin's: out by `out` (negative: in towards the body), back by `back`.
local function shinDir(side: number, out: number, back: number): Vec
	return vector.create(side * sin(out) * cos(back), -cos(out) * cos(back), sin(back))
end

-- The way a thigh (R6: the whole leg) from `hip`, `len` long, takes down the side of the back: the least it turns out
-- from straight down, within THIGH_OUT_NATURAL, at a forward angle of at least `fwd`, going further forward (up to
-- THIGH_FORWARD_MAX) to find a way, as a rider's knees come forward round a broad back. Never splayed further out:
-- legs splayed sideways to clear a back read as the splits (the user, 2026-11-08; World of Warcraft players mock the
-- stance), so a back they can't go down the sides of is ridden another way (Pose). Nil if there's no way.
local function thighWay(shape: Shape, hip: Vec, side: number, len: number, r: number, fwd: number): (number?, number)
	local f = fwd
	while f <= C.THIGH_FORWARD_MAX + 1e-9 do
		for k = 0, math.floor(C.THIGH_OUT_NATURAL / (2 * DEG)) do
			local out = k * 2 * DEG
			if clears(shape, hip, thighDir(side, out, f), len, r) then
				return out, f
			end
		end
		f += 10 * DEG
	end
	return nil, fwd
end

-- How a rider sits on a shark (the user, 2026-11-08: "there can be other riding animations too if needed to better fit
-- some"): astride, its legs down the shark's sides; on a back too broad to straddle, sitting with its legs out in front
-- and its hands between them ("forward", Roblox's own sit for R6); kneeling (R15); or lying on its stomach along the
-- back ("prone"). The legs and the back choose astride or forward; RiderConfig.SPECIES can choose any for a species.
export type Pose = "astride" | "kneel" | "forward" | "prone"

-- The skin's height (from the back's top at the seat) where the back is |x| studs out from its middle.
local function surfaceAt(shape: Shape, x: number): number
	local ys, xs = shape.dy, shape.x
	local ax = abs(x)
	if ax <= xs[1] then
		return 0
	end
	for k = 1, #ys - 1 do
		if xs[k + 1] >= ax then
			local t = (ax - xs[k]) / max(xs[k + 1] - xs[k], 1e-6)
			return ys[k] + (ys[k + 1] - ys[k]) * t
		end
	end
	return ys[#ys]
end

-- The legs' knee and foot spots in the seat frame (origin on the back's top at the seat, +X right, +Y up, +Z back),
-- relaxed and holding tight, for a pelvis sitting upright on `shape`; how far that pelvis must rise off its seat for
-- them; and the pose. Astride, the legs wrap the back just clear of its skin, rising only on a back too wide for them
-- to go down its sides (where the automatic choice is to kneel, or for R6 to put its legs out in front).
local function wrapLegs(rig: Rig, shape: Shape, want: Pose?): ({ Vec }, { Vec }, { Vec }, { Vec }, number, Pose)
	local thick = rig.legThick
	local pelvisAt = vector.create(0, -C.SEAT_SINK * thick, 0) - rig.crotch
	local kneeRelax: { Vec }, footRelax: { Vec }, kneeTight: { Vec }, footTight: { Vec } = {}, {}, {}, {}
	local function put(i: number, tight: number, knee: Vec, foot: Vec)
		if tight == 1 then
			kneeTight[i], footTight[i] = knee, foot
		else
			kneeRelax[i], footRelax[i] = knee, foot
		end
	end
	-- The least rise at which both legs find their way, for a test of one leg's way from its hip, trying no more than
	-- `most` steps of 0.05 of a leg's thickness (40 if not given: two thicknesses).
	local function riseFor(found: (L: Limb, hip: Vec, r: number) -> boolean, most: number?): number?
		for k = 0, most or 40 do
			local rise = k * 0.05 * thick
			local ok = true
			for _, L in rig.legs do
				if not found(L, pelvisAt + L.pivot + Y0 * rise, C.LEG_CLEAR * L.thick) then
					ok = false
					break
				end
			end
			if ok then
				return rise
			end
		end
		return nil
	end
	-- (R6's virtual hip is its leg block's top middle, not the Motor6D's pivot at the Torso's corner)
	local function hipOf(L: Limb): Vec
		return if rig.r6 then L.socket else L.pivot
	end
	-- An R6 shin block's way down the side from `knee`: the least it turns out from straight down (never in: an R6 shin
	-- leaning in drives its top, which runs on up the shin's line past the knee, into the back), within
	-- THIGH_OUT_NATURAL, for the block to clear below its top R6_TOP_GRAZE (there it may graze the skin, as the
	-- developer's R6 legs sink a little into the torso). Nil if it can't.
	local function r6Shin(L: Limb, knee: Vec, back: number, prefer: number, r: number): number?
		local from = L.whole * (1 - C.R6_TOP_GRAZE)
		for k = 0, 60 do
			local o = max(prefer, 0) + k * 2 * DEG
			if o > C.THIGH_OUT_NATURAL then
				return nil
			end
			local d = shinDir(L.side, o, back)
			if clearsAll(shape, knee + d * (L.b - from), d, from, r) then
				return o
			end
		end
		return nil
	end
	-- An R6 leg astride: R6 draws only the shin's block, so its virtual thigh may pass through the back. The knee goes
	-- just outside the flank (the thigh turned out as far as that takes), the block hangs from it (r6Shin), and the leg
	-- only counts if the block's top floats within R6_LEG_GAP (and a quarter) of the hip: further, and the rider sits
	-- with its legs out instead, as the study of the developer's R6 animations advises (seat R6 riders astride where
	-- the back is narrow). Returns the knee and the ankle, or nil.
	local function r6Leg(L: Limb, hip: Vec, fwd: number, back: number, prefer: number, r: number): (Vec?, Vec?)
		for k = 0, 40 do
			local knee = hip + thighDir(L.side, k * 2 * DEG, fwd) * L.a
			if not touches(shape, knee.x, knee.y, r) then
				local o = r6Shin(L, knee, back, prefer, r)
				if o then
					local d = shinDir(L.side, o, back)
					local foot = knee + d * L.b
					if length(foot - d * L.whole - hip) <= C.R6_LEG_GAP * L.whole * 1.25 then
						return knee, foot
					end
				end
			end
		end
		return nil, nil
	end
	-- The rise a straddle needs is only looked for where it can matter: not at all for a pose that isn't astride, and
	-- with the pose left to the legs and the back, no higher than KNEEL_RISE, past which it sits with its legs out
	-- whatever a higher rise would find. (A back too broad to straddle used to run all 41 rises before giving up: for
	-- an R6 rider on a grown shark, most of what seating it cost.) Asked for by name, astride looks all the way up.
	local straddle: number? = nil
	if want == nil or want == "astride" then
		straddle = riseFor(function(L: Limb, hip: Vec, r: number): boolean
			local at = hip - L.pivot + hipOf(L)
			if rig.r6 then
				return (r6Leg(L, at, C.THIGH_FORWARD, C.SHIN_BACK, C.SHIN_IN, r)) ~= nil
			end
			return thighWay(shape, at, L.side, L.a, r, C.THIGH_FORWARD) ~= nil
		end, if want == nil then math.floor(C.KNEEL_RISE / 0.05 + 1e-6) else nil)
	end
	local pose: Pose = want or (if straddle and straddle <= C.KNEEL_RISE * thick then "astride" else "forward")
	if pose == "kneel" and rig.r6 then
		pose = "forward"
	end
	local rise = 0
	if pose == "prone" then
		-- lying along the back, the legs are placed each frame behind the hips (step)
		for i = 1, #rig.legs do
			put(i, 0, ZERO, ZERO)
			put(i, 1, ZERO, ZERO)
		end
	elseif pose == "astride" then
		rise = straddle or 2 * thick
		for i, L in rig.legs do
			local hip = pelvisAt + hipOf(L) + Y0 * rise
			local r = C.LEG_CLEAR * L.thick
			for tight = 0, 1 do
				local wanted = if tight == 1 then C.THIGH_FORWARD_TIGHT else C.THIGH_FORWARD
				if rig.r6 then
					local back = if tight == 1 then C.SHIN_BACK_TIGHT else C.SHIN_BACK
					local prefer = if tight == 1 then C.SHIN_IN_TIGHT else C.SHIN_IN
					local knee, foot = r6Leg(L, hip, wanted, back, prefer, r)
					if not knee then
						knee, foot = r6Leg(L, hip, C.THIGH_FORWARD, C.SHIN_BACK, C.SHIN_IN, r)
					end
					if knee and foot then
						put(i, tight, knee, foot)
						continue
					end
				end
				local out, fwd = thighWay(shape, hip, L.side, L.a, r, wanted)
				local spread = (out or C.THIGH_OUT_NATURAL) + (if tight == 1 then C.GRIP_OUT else C.RELAX_OUT)
				local knee = hip + thighDir(L.side, spread, fwd) * L.a
				-- the shin hangs down the side, leaning in where there's room, out where it must; an R6 leg is that shin's
				-- block, which runs on up its line past the knee, so the whole block has to clear
				local back = if tight == 1 then C.SHIN_BACK_TIGHT else C.SHIN_BACK
				local shinOut = 88 * DEG
				local prefer = if tight == 1 then C.SHIN_IN_TIGHT else C.SHIN_IN
				if rig.r6 then
					shinOut = r6Shin(L, knee, back, prefer, r) or C.THIGH_OUT_NATURAL
				else
					for k = 0, 50 do
						local o = prefer + k * 2 * DEG
						if clears(shape, knee, shinDir(L.side, o, back), L.b, r) then
							shinOut = o
							break
						end
					end
				end
				put(i, tight, knee, knee + shinDir(L.side, shinOut, back) * L.b)
			end
		end
	elseif pose == "kneel" then
		-- Sitting back on its heels: each knee on the skin ahead of its hip and a little out, each shin folded back along
		-- the back under it. The pelvis rises until the knees rest on the skin.
		for _, L in rig.legs do
			local hip = pelvisAt + hipOf(L)
			local knee = hip + thighDir(L.side, C.KNEEL_OUT, C.KNEEL_FORWARD) * L.a
			rise = max(rise, surfaceAt(shape, knee.x) + C.LEG_CLEAR * L.thick - knee.y)
		end
		for i, L in rig.legs do
			local hip = pelvisAt + hipOf(L) + Y0 * rise
			for tight = 0, 1 do
				local out = if tight == 1 then C.KNEEL_OUT_TIGHT else C.KNEEL_OUT
				local knee = hip + thighDir(L.side, out, C.KNEEL_FORWARD) * L.a
				-- the foot rests on the skin where it lands, which on a domed back is higher than under the knee
				local foot = knee + shinDir(L.side, 4 * DEG, C.KNEEL_SHIN_BACK) * L.b
				foot = vector.create(foot.x, max(foot.y, surfaceAt(shape, foot.x) + C.LEG_CLEAR * L.thick), foot.z)
				put(i, tight, knee, foot)
			end
		end
	else
		-- Legs out in front along the back, a little apart, the pelvis rising until they lie on it.
		rise = riseFor(function(L: Limb, hip: Vec, r: number): boolean
			return clears(shape, hip - L.pivot + hipOf(L), thighDir(L.side, C.FORWARD_OUT, C.FORWARD_LEGS), L.whole, r)
		end) or 2 * thick
		for i, L in rig.legs do
			local hip = pelvisAt + hipOf(L) + Y0 * rise
			for tight = 0, 1 do
				local d = thighDir(L.side, C.FORWARD_OUT, C.FORWARD_LEGS)
				if rig.r6 then
					put(i, tight, hip + d * (L.whole / 2), hip + d * L.whole)
				else
					local knee = hip + d * L.a
					put(i, tight, knee, knee + thighDir(L.side, C.FORWARD_OUT, C.FORWARD_LEGS + 8 * DEG) * L.b)
				end
			end
		end
	end
	return kneeRelax, footRelax, kneeTight, footTight, rise, pose
end

-- Each frame's input. The caller keeps one and refills it.
export type Input = {
	seatP: Vec, -- the seat in world space: on the back's top, at the seat
	seatX: Vec, -- the rider's right, up and back there (unit, square)
	seatY: Vec,
	seatZ: Vec,
	gripL: Vec, -- where the hands hold the back, world
	gripR: Vec,
	look: Vec?, -- a world direction to look along (unit), or nil to look ahead and glance about
	speed: number, -- the share of boost speed it swims at, 0 to about 1.5
	boost: number, -- 0 to 1
	airborne: boolean,
	hold: number, -- 0 to 1: rolling over, thrashing, curled in the air
	lunge: number, -- 0 to 1: biting
}

function RiderBody.newInput(): Input
	return {
		seatP = ZERO,
		seatX = X0,
		seatY = Y0,
		seatZ = Z0,
		gripL = ZERO,
		gripR = ZERO,
		look = nil,
		speed = 0,
		boost = 0,
		airborne = false,
		hold = 0,
		lunge = 0,
	}
end

export type RiderBody = typeof(setmetatable(
	{} :: {
		rig: Rig,
		scale: number, -- the rider's size, 1 for an avatar as built: its springs slow as it grows
		shape: Shape, -- the back's cross-section at the seat
		rise: number, -- how far its pelvis sits up off the seat, so its legs clear a wide back
		pose: Pose, -- astride, kneeling or legs forward
		kneeRelax: { Vec },
		footRelax: { Vec },
		kneeTight: { Vec },
		footTight: { Vec },
		-- every part's world frame this frame
		wP: { Vec },
		wX: { Vec },
		wY: { Vec },
		wZ: { Vec },
		-- every joint's Transform (a rotation), and the root part's frame: the output
		tX: { Vec },
		tY: { Vec },
		tZ: { Vec },
		tP: { Vec }, -- and its translation (R6 limbs only: theirs move off their sockets)
		rootP: Vec,
		rootX: Vec,
		rootY: Vec,
		rootZ: Vec,
		-- the seat's motion
		fresh: boolean,
		warm: number, -- frames before its acceleration is known
		lastP: Vec,
		lastX: Vec,
		lastY: Vec,
		lastZ: Vec,
		vel: Vec,
		acc: Vec,
		spin: Vec,
		feltSlow: Vec,
		-- springs: lean (pitch forward, roll right), head (yaw right, pitch up, roll right), lift, slide, dangle; each
		-- spring's rest point last frame is in `rest`, in that order
		rest: { number },
		pitch: number,
		pitchV: number,
		roll: number,
		rollV: number,
		headYaw: number,
		headYawV: number,
		headPitch: number,
		headPitchV: number,
		headRoll: number,
		headRollV: number,
		lift: number,
		liftV: number,
		slide: number,
		slideV: number,
		swingSide: number,
		swingSideV: number,
		swingFwd: number,
		swingFwdV: number,
		-- eased moments
		hold: number,
		crouch: number,
		lunge: number,
		rodeo: number,
		airTime: number,
		cheerLeft: number,
		cheerSide: number,
		flail: number,
		fling: number, -- how far its legs fly out in a spin, 0 to 1
		dizzy: number, -- 0 to 1, after spinning
		time: number,
		glanceIn: number,
		glanceYaw: number,
		glancePitch: number,
		seed: number,
	},
	RiderBody
))

-- A rider for a measured rig on a back of `shape`. scale: the rider's size, 1 for an avatar as built. seed: its own
-- glances. pose: how it sits, if not as its legs and the back choose (RiderConfig.SPECIES).
function RiderBody.new(rig: Rig, shape: Shape, scale: number?, seed: number?, pose: Pose?): RiderBody
	local self = setmetatable({}, RiderBody) :: any
	self.rig = rig
	self.scale = scale or 1
	self.shape = shape
	self.kneeRelax, self.footRelax, self.kneeTight, self.footTight, self.rise, self.pose = wrapLegs(rig, shape, pose)
	self.rest = table.create(9, 0)
	local n = #rig.parts
	self.wP, self.wX, self.wY, self.wZ =
		table.create(n, ZERO), table.create(n, X0), table.create(n, Y0), table.create(n, Z0)
	local m = #rig.joints
	self.tX, self.tY, self.tZ = table.create(m, X0), table.create(m, Y0), table.create(m, Z0)
	self.tP = table.create(m, ZERO)
	self.rootP, self.rootX, self.rootY, self.rootZ = ZERO, X0, Y0, Z0
	self.seed = (seed or 1) % 2147483647
	self.fresh = true
	self.warm = 1
	self.lastP, self.lastX, self.lastY, self.lastZ = ZERO, X0, Y0, Z0
	self.vel, self.acc, self.spin = ZERO, ZERO, ZERO
	self.feltSlow = vector.create(0, C.GRAVITY, 0)
	self.pitch, self.pitchV, self.roll, self.rollV = C.REST_PITCH, 0, 0, 0
	self.headYaw, self.headYawV, self.headPitch, self.headPitchV, self.headRoll, self.headRollV = 0, 0, 0, 0, 0, 0
	self.lift, self.liftV, self.slide, self.slideV = 0, 0, 0, 0
	self.swingSide, self.swingSideV, self.swingFwd, self.swingFwdV = 0, 0, 0, 0
	self.hold, self.crouch, self.lunge, self.rodeo, self.airTime = 0, 0, 0, 0, 0
	self.cheerLeft, self.cheerSide, self.flail, self.time = 0, 1, 0, 0
	self.fling, self.dizzy = 0, 0
	self.glanceIn, self.glanceYaw, self.glancePitch = 0, 0, 0
	return self
end

-- Wraps its legs again, for a back whose shape has changed (its shark grew or shrank by more than
-- RiderConfig.RESEAT_STEP): its seat's rise, its legs' spots and perhaps its pose are new, and everything it was doing
-- carries on (its lean and its springs, a wave, a cheer). pose: as in new.
function RiderBody.reseat(self: RiderBody, shape: Shape, pose: Pose?)
	self.shape = shape
	self.kneeRelax, self.footRelax, self.kneeTight, self.footTight, self.rise, self.pose =
		wrapLegs(self.rig, shape, pose)
end

-- The back it sits on is `ratio` times the size it was (its shark's body was resized by less than a reseat's worth):
-- the back's shape follows, in place, which is what a lying rider's legs rest on and what an R6 leg is kept out of.
-- Its legs keep the wrap they have until it's seated again.
function RiderBody.resize(self: RiderBody, ratio: number)
	local dy, x = self.shape.dy, self.shape.x
	for k = 1, #dy do
		dy[k] *= ratio
		x[k] *= ratio
	end
end

-- A number from lo to hi from the rider's own sequence (a Park-Miller generator), so glances never allocate.
local function nextNumber(self: RiderBody, lo: number, hi: number): number
	self.seed = (self.seed * 48271) % 2147483647
	return lo + (hi - lo) * (self.seed / 2147483647)
end

-- Forget its motion: the next frame starts it still, sitting (after a teleport, or when it comes back into view).
function RiderBody.reset(self: RiderBody)
	self.fresh = true
end

-- A knock: the shark was pushed along world `direction` (unit) by `g` (1 is a solid bump; FLAIL_FROM and up knocks
-- its hands off). The rider's torso is thrown the other way in proportion, soft-capped, its head lagging behind.
function RiderBody.impact(self: RiderBody, direction: Vec, g: number)
	if g <= 0 then
		return
	end
	local push = soft(g, C.IMPACT_MAX) * C.IMPACT / sqrt(self.scale)
	local forward = -dot(direction, self.lastZ)
	local right = dot(direction, self.lastX)
	local up = dot(direction, self.lastY)
	-- pushed back (a wall ahead): thrown forward; pushed right: thrown left; pushed up: pressed down
	self.pitchV -= forward * push
	self.rollV -= right * push
	self.liftV -= up * push * 0.1 * self.rig.legThick
	self.headPitchV -= forward * push * 0.6
	self.headRollV += right * push * 0.5
	if g > C.FLAIL_FROM then
		self.flail = max(self.flail, clamp((g - C.FLAIL_FROM) / C.FLAIL_FROM, 0, 1))
	end
end

-- Your own rider cheers (your shark ate): a fist pump on alternate arms.
function RiderBody.cheer(self: RiderBody)
	self.cheerLeft = C.CHEER_TIME
	self.cheerSide = -self.cheerSide
end

-- Places the child part of joint j at world rotation (cx, cy, cz), its pivot fixed to its parent's (placed already),
-- and writes the joint's Transform.
local function place(self: RiderBody, j: number, cx: Vec, cy: Vec, cz: Vec)
	local J = self.rig.joints[j]
	local p0, p1 = J.p0, J.p1
	local px, py, pz = self.wX[p0], self.wY[p0], self.wZ[p0]
	local pivot = self.wP[p0] + rmul(px, py, pz, J.c0P)
	local qx, qy, qz = rr(px, py, pz, J.c0X, J.c0Y, J.c0Z)
	self.wP[p1] = pivot - rmul(cx, cy, cz, J.c1P)
	self.wX[p1], self.wY[p1], self.wZ[p1] = cx, cy, cz
	-- Transform = (Part0 · C0)⁻¹ · Part1 · C1, its rotation
	local ax, ay, az = rr(cx, cy, cz, J.c1X, J.c1Y, J.c1Z)
	self.tX[j], self.tY[j], self.tZ[j] = rtr(qx, qy, qz, ax, ay, az)
	self.tP[j] = ZERO
end

-- Places the child part of joint j with its middle at `at` and world rotation (cx, cy, cz), wherever that leaves it
-- against its pivot (an R6 limb on its virtual wrist or ankle), and writes the joint's Transform, translation and all:
-- (Part0 · C0)⁻¹ · Part1 · C1.
local function placeAt(self: RiderBody, j: number, cx: Vec, cy: Vec, cz: Vec, at: Vec)
	local J = self.rig.joints[j]
	local p0, p1 = J.p0, J.p1
	local px, py, pz = self.wX[p0], self.wY[p0], self.wZ[p0]
	local pivot = self.wP[p0] + rmul(px, py, pz, J.c0P)
	local qx, qy, qz = rr(px, py, pz, J.c0X, J.c0Y, J.c0Z)
	self.wP[p1] = at
	self.wX[p1], self.wY[p1], self.wZ[p1] = cx, cy, cz
	local ax, ay, az = rr(cx, cy, cz, J.c1X, J.c1Y, J.c1Z)
	self.tX[j], self.tY[j], self.tZ[j] = rtr(qx, qy, qz, ax, ay, az)
	self.tP[j] = rtmul(qx, qy, qz, at + rmul(cx, cy, cz, J.c1P) - pivot)
end

-- An R6 block posed the developer's way: along `dir`, the middle of its far face on `tip`, slid back towards its
-- socket (`socket`, world) if its top would end further than `gap` from it (their viewer's fit pass, which keeps limbs
-- near the torso at the cost of the tip's exact place), then placed. `hint` is the world way its right side faces.
-- A leg's block isn't slid into the shark's back: like the viewer's fit, a move that would push it in is stopped.
local function placeBlock(
	self: RiderBody,
	L: Limb,
	dir: Vec,
	hint: Vec,
	tip: Vec,
	socket: Vec,
	gap: number,
	seat: Vec?,
	sx: Vec?,
	sy: Vec?,
	sz: Vec?
)
	local ax, ay, az = aim(L.ua, L.ur, L.uc, dir, hint)
	local up = rmul(ax, ay, az, vector.create(0, L.half, 0))
	local at = tip + up
	local miss = at + up - socket
	local far = length(miss)
	if far > gap then
		local slid = at - miss * ((far - gap) / far)
		local into = false
		if seat and sx and sy and sz then
			-- the slid block's middle and lower half against the back, in the seat's frame
			local r = 0.3 * L.thick
			for k = 0, 4 do
				local p = rtmul(sx, sy, sz, slid - up * (k / 4) - seat)
				if touches(self.shape, p.x, p.y, r) then
					into = true
					break
				end
			end
		end
		if not into then
			at = slid
		end
	end
	placeAt(self, L.upper, ax, ay, az, at)
end

-- The world pivot of joint j (its parent placed).
local function pivotOf(self: RiderBody, j: number): Vec
	local J = self.rig.joints[j]
	local p0 = J.p0
	return self.wP[p0] + rmul(self.wX[p0], self.wY[p0], self.wZ[p0], J.c0P)
end

-- Places joint j's child at its rest turn under its parent, turned by (bx, by, bz) in the parent's frame.
local function turnFrom(self: RiderBody, j: number, bx: Vec, by: Vec, bz: Vec)
	local J = self.rig.joints[j]
	local p0 = J.p0
	local ax, ay, az = rr(self.wX[p0], self.wY[p0], self.wZ[p0], bx, by, bz)
	ax, ay, az = rr(ax, ay, az, J.restX, J.restY, J.restZ)
	place(self, j, ax, ay, az)
end

-- Two-segment IK from `root` towards `target`, segments a and b, the middle joint bending towards `pole`. Returns the
-- upper and lower directions and the bend's hinge axis (pole × the root-to-target line, made square).
local function solveLimb(root: Vec, target: Vec, a: number, b: number, pole: Vec): (Vec, Vec, Vec)
	local d = target - root
	local dist = length(d)
	local dn = if dist > 1e-6 then d / dist else -Y0
	local reach = clamp(dist, abs(a - b) + 1e-3, (a + b) * 0.9995)
	local p = pole - dn * dot(pole, dn)
	p = if dot(p, p) > 1e-10 then p / length(p) else square(dn)
	local cosA = clamp((a * a + reach * reach - b * b) / (2 * a * reach), -1, 1)
	local sinA = sqrt(1 - cosA * cosA)
	local mid = root + (dn * cosA + p * sinA) * a
	local tip = root + dn * reach
	return (mid - root) / a, unit(tip - mid, dn), unit(cross(p, dn), X0)
end
RiderBody.solveLimb = solveLimb

-- A point turned about `pivot` by `side` radians about the seat's back axis and then `fwd` about its right axis, all in
-- the seat frame.
local function swing(v: Vec, pivot: Vec, cs: number, ss: number, cf: number, sf: number): Vec
	local r = v - pivot
	r = vector.create(r.x * cs - r.y * ss, r.x * ss + r.y * cs, r.z)
	return pivot + vector.create(r.x, r.y * cf + r.z * sf, -r.y * sf + r.z * cf)
end

-- One step of spring k (its place in `rest`): its rest point moves in a straight line from last frame's to this one's
-- `goal` (none on a fresh rider, `first`), which is kept for the next. Returns the spring's new x and v. Its own
-- function, not one made in step: a function made there was 176 bytes of garbage for every rider posed.
local function follow(
	rest: { number },
	first: boolean,
	dt: number,
	k: number,
	x: number,
	v: number,
	goal: number,
	w: number,
	z: number
): (number, number)
	local from = if first then goal else rest[k]
	rest[k] = goal
	return spring(x, v, from, goal, w, z, dt)
end

-- One frame: dt seconds, the shark's state in `input`. Writes every joint's Transform (tX, tY, tZ) and the root part's
-- frame (rootP, rootX, rootY, rootZ).
function RiderBody.step(self: RiderBody, dt: number, input: Input)
	local rig = self.rig
	dt = min(dt, C.MAX_DT)
	local P, X, Y, Z = input.seatP, input.seatX, input.seatY, input.seatZ
	local G = C.GRAVITY
	local gravityUp = vector.create(0, G, 0)

	-- The seat's motion: velocity, acceleration and turn rate. A fresh rider takes two frames to learn how its seat moves,
	-- and a jump faster than TELEPORT_SPEED (a teleport the caller missed) starts it afresh.
	local first = self.fresh or dt <= 0
	if not first then
		local vel = (P - self.lastP) / dt
		if dot(vel, vel) > C.TELEPORT_SPEED * C.TELEPORT_SPEED then
			first = true
		elseif self.warm > 0 then
			self.warm -= 1
			self.vel = vel
		else
			self.acc += ((vel - self.vel) / dt - self.acc) * ease(1 / C.FELT_FAST, dt)
			self.vel = vel
			-- the sum of old axis x new axis is 2 sin(angle) times the axis
			local turn = (cross(self.lastX, X) + cross(self.lastY, Y) + cross(self.lastZ, Z)) / (2 * dt)
			self.spin += (turn - self.spin) * ease(20, dt)
		end
	end
	if first then
		self.fresh = false
		self.warm = 1
		self.vel, self.acc, self.spin = ZERO, ZERO, ZERO
		self.feltSlow = gravityUp
		self.pitch, self.pitchV, self.roll, self.rollV = C.REST_PITCH, 0, 0, 0
		self.lift, self.liftV, self.slide, self.slideV = 0, 0, 0, 0
		self.swingSide, self.swingSideV, self.swingFwd, self.swingFwdV = 0, 0, 0, 0
		self.headYawV, self.headPitchV, self.headRollV = 0, 0, 0
		if dt <= 0 then
			dt = 1 / 60
		end
	end
	self.lastP, self.lastX, self.lastY, self.lastZ = P, X, Y, Z
	self.time += dt
	-- Each spring's rest point moves in a straight line from last frame's to this one's (none on a fresh rider): follow.
	local rest = self.rest

	-- Felt acceleration (the seat's, less gravity): its slow part to balance against, its quick part to be jolted by.
	local felt = self.acc + gravityUp
	self.feltSlow += (felt - self.feltSlow) * ease(1 / C.FELT_SLOW, dt)
	local quick = felt - self.feltSlow
	local qR, qU, qF = dot(quick, X) / G, dot(quick, Y) / G, -dot(quick, Z) / G
	local sR, sU, sF = dot(self.feltSlow, X), dot(self.feltSlow, Y), -dot(self.feltSlow, Z)
	local held = max(sU, 0.2 * G)
	local weight = clamp(length(self.feltSlow) / G, 0, 1) -- no balancing in free fall

	-- Turning and spinning in the seat's own terms: steering is its turn about its up; tumbling (rolls, flips, spins in
	-- the air) is the rest.
	local turnRight = -dot(self.spin, Y)
	local tumble = length(self.spin + Y * turnRight)

	-- Moments: holding on, crouching at speed, a bite's lunge, the rodeo wave, a cheer, a flail.
	local holdGoal = max(input.hold, clamp(tumble / C.HOLD_SPIN, 0, 1))
	self.hold += (holdGoal - self.hold) * ease(if holdGoal > self.hold then C.HOLD_IN else C.HOLD_OUT, dt)
	local crouchGoal = clamp(C.CROUCH_BOOST * input.boost + C.CROUCH_SPEED * clamp(input.speed, 0, 1.5), 0, 1)
	self.crouch += (crouchGoal - self.crouch) * ease(C.CROUCH_RATE, dt)
	self.lunge += (input.lunge - self.lunge) * ease(if input.lunge > self.lunge then C.LUNGE_IN else C.LUNGE_OUT, dt)
	self.airTime = if input.airborne then self.airTime + dt else 0
	local rodeoGoal = if self.airTime > C.AIR_DELAY and self.hold < 0.3 then 1 else 0
	self.rodeo += (rodeoGoal - self.rodeo) * ease(if rodeoGoal > self.rodeo then C.RODEO_IN else C.RODEO_OUT, dt)
	self.cheerLeft = max(0, self.cheerLeft - dt)
	self.flail *= exp(-C.FLAIL_FADE * dt)
	local hold = self.hold
	-- A fast tumble flings the legs out, and leaves it dizzy.
	local flingGoal = clamp((tumble - C.FLING_FROM) / (C.FLING_FULL - C.FLING_FROM), 0, 1)
	self.fling += (flingGoal - self.fling) * ease(if flingGoal > self.fling then C.FLING_IN else C.FLING_OUT, dt)
	self.dizzy =
		clamp(self.dizzy + max(0, tumble - C.DIZZY_FROM) * dt / (C.DIZZY_TURNS * TAU) - dt / C.DIZZY_FADE, 0, 1)
	local wobble = self.dizzy * (1 - hold) * C.DIZZY_DEG
	local wobbleSin, wobbleCos = sin(TAU * C.DIZZY_HZ * self.time), cos(TAU * C.DIZZY_HZ * self.time)

	-- The torso on its spring: the posture and the balance are where it settles; the jolt moves where that is for now.
	local slow = 1 / sqrt(self.scale)
	local w = TAU * C.LEAN_HZ * slow
	local balancePitch = clamp(C.BALANCE * atan2(sF, held), -C.BALANCE_BACK, C.BALANCE_FORWARD) * weight
	local balanceRoll = clamp(C.BALANCE * atan2(sR, held), -C.BALANCE_SIDE, C.BALANCE_SIDE) * weight
	local pose = self.pose
	local restPitch = if pose == "prone"
		then C.PRONE_PITCH
		elseif pose == "forward" then C.FORWARD_PITCH
		elseif pose == "kneel" then C.KNEEL_PITCH
		else C.REST_PITCH
	local crouches = if pose == "prone" then 0.15 elseif pose == "forward" then 0.6 else 1
	local postured = restPitch + C.CROUCH_PITCH * crouches * self.crouch
	local holdPitch = if pose == "prone" then C.PRONE_PITCH + 6 * DEG else C.HOLD_PITCH
	local pitchGoal = postured + (holdPitch - postured) * hold
	pitchGoal += balancePitch * (1 - 0.6 * hold) + C.LUNGE_PITCH * self.lunge * (1 - hold)
	pitchGoal += C.BREATH_DEG * sin(TAU * C.BREATH_HZ * self.time) * (1 - self.crouch) - 0.12 * self.rodeo
	local rollGoal = balanceRoll * (1 - 0.6 * hold) + 0.5 * wobble * wobbleSin
	pitchGoal += 0.3 * wobble * wobbleCos
	local joltF, joltR, joltU = soft(qF, C.JOLT_MAX), soft(qR, C.JOLT_MAX), soft(qU, C.JOLT_MAX)
	local uPitch = -C.JOLT * joltF + C.FOLD * max(0, joltU)
	local uRoll = -C.JOLT * joltR
	self.pitch, self.pitchV =
		follow(rest, first, dt, 1, self.pitch, self.pitchV, pitchGoal + uPitch / (w * w), w, C.LEAN_DAMP)
	self.roll, self.rollV =
		follow(rest, first, dt, 2, self.roll, self.rollV, rollGoal + uRoll / (w * w), w, C.LEAN_DAMP)
	if self.pitch > C.LEAN_FORWARD_MAX or self.pitch < -C.LEAN_BACK_MAX then
		self.pitch = clamp(self.pitch, -C.LEAN_BACK_MAX, C.LEAN_FORWARD_MAX)
		self.pitchV = 0
	end
	if abs(self.roll) > C.LEAN_SIDE_MAX then
		self.roll = clamp(self.roll, -C.LEAN_SIDE_MAX, C.LEAN_SIDE_MAX)
		self.rollV = 0
	end

	-- The pelvis lifts when the back drops away under it, and slides a little fore and aft.
	local wl = TAU * C.LIFT_HZ * slow
	local thick = rig.legThick
	self.lift, self.liftV = follow(rest, first, dt, 3, self.lift, self.liftV, -C.LIFT * thick * joltU, wl, C.LIFT_DAMP)
	if self.lift < 0 then
		self.lift, self.liftV = 0, max(self.liftV, 0)
	end
	local slideMax = C.SLIDE_MAX * rig.pelvisDepth
	self.slide, self.slideV = follow(
		rest,
		first,
		dt,
		4,
		self.slide,
		self.slideV,
		clamp(C.SLIDE * rig.pelvisDepth * joltF, -slideMax, slideMax),
		wl,
		1
	)

	-- Dangling legs swing with the quick felt acceleration and hang toward the felt down.
	local still = 1 - C.HOLD_STILL * max(hold, self.crouch * 0.5)
	local wd = TAU * C.DANGLE_HZ * slow
	local sagSide = -C.SAG * atan2(sR, held) * weight
	local sagFwd = -C.SAG * atan2(sF, held) * weight
	self.swingSide, self.swingSideV = follow(
		rest,
		first,
		dt,
		5,
		self.swingSide,
		self.swingSideV,
		(sagSide - C.DANGLE * joltR) * still,
		wd,
		C.DANGLE_DAMP
	)
	self.swingFwd, self.swingFwdV = follow(
		rest,
		first,
		dt,
		6,
		self.swingFwd,
		self.swingFwdV,
		(sagFwd - C.DANGLE * joltF) * still,
		wd,
		C.DANGLE_DAMP
	)
	self.swingSide = clamp(self.swingSide, -C.DANGLE_MAX, C.DANGLE_MAX)
	self.swingFwd = clamp(self.swingFwd, -C.DANGLE_MAX, C.DANGLE_MAX)

	-- The pelvis, rocking on its crotch with PELVIS_SHARE of the lean (R6, whose torso is one piece, takes all of it).
	local share = if rig.r6 then 1 elseif pose == "prone" then C.PRONE_SHARE else C.PELVIS_SHARE
	local bx, by, bz = bend(self.pitch * share, self.roll * share, 0)
	local ox, oy, oz = rr(X, Y, Z, bx, by, bz)
	-- hanging off into a turn, and up off the seat in a crouch
	local hipSpan = abs(rig.legs[2].pivot.x - rig.legs[1].pivot.x) + thick
	local hang = C.HANG_OFF * hipSpan * clamp(balanceRoll / C.BALANCE_SIDE, -1, 1) * (1 - hold)
	local perch = C.CROUCH_LIFT * thick * self.crouch * (1 - hold)
	local pelvis = rig.pelvis
	self.wX[pelvis], self.wY[pelvis], self.wZ[pelvis] = ox, oy, oz
	if pose == "prone" then
		-- lying on its belly: the front of its pelvis on the skin, PRONE_BACK of its torso behind the seat, so its chest
		-- lies over the seat
		local belly = vector.create(0, rig.crotch.y * 0.5, -0.5 * rig.pelvisDepth)
		local torso = length(rig.shoulders - rig.crotch)
		local at = P + rmul(X, Y, Z, vector.create(hang * 0.5, self.lift - C.SEAT_SINK * thick, C.PRONE_BACK * torso))
		self.wP[pelvis] = at - rmul(ox, oy, oz, belly)
	else
		local pelvisAt = P
			+ rmul(X, Y, Z, vector.create(hang, self.rise + perch + self.lift - C.SEAT_SINK * thick, self.slide))
		self.wP[pelvis] = pelvisAt - rmul(ox, oy, oz, rig.crotch)
	end
	-- the root part, where it puts the pelvis with the root joint at rest
	self.rootX, self.rootY, self.rootZ = rr(ox, oy, oz, rig.mX, rig.mY, rig.mZ)
	self.rootP = self.wP[pelvis] + rmul(ox, oy, oz, rig.mP)
	local root = rig.root
	self.wP[root], self.wX[root], self.wY[root], self.wZ[root] = self.rootP, self.rootX, self.rootY, self.rootZ
	local rj = rig.rootJoint
	self.tX[rj], self.tY[rj], self.tZ[rj] = X0, Y0, Z0
	self.tP[rj] = ZERO

	-- Where the head turns: along `look`, or ahead with a glance now and then; the turn is measured from the pelvis,
	-- and the waist (R15) takes WAIST_TWIST of it.
	local lookDir = input.look
	if not lookDir then
		self.glanceIn -= dt
		if self.glanceIn <= 0 then
			self.glanceIn = nextNumber(self, C.GLANCE_EVERY[1], C.GLANCE_EVERY[2])
			local quiet = 1 - clamp(input.speed, 0, 1) * 0.7
			self.glanceYaw = nextNumber(self, -1, 1) * C.GLANCE_YAW * quiet
			self.glancePitch = nextNumber(self, -0.6, 1) * C.GLANCE_PITCH * quiet
		end
	end
	local ahead = lookDir or -Z
	local inPelvis = rtmul(ox, oy, oz, ahead)
	local turnLook = clamp(C.TURN_LOOK * turnRight, -C.TURN_LOOK_MAX, C.TURN_LOOK_MAX) * (1 - hold)
	local glancing = if lookDir then 0 else (1 - clamp(abs(turnRight), 0, 1)) * (1 - hold)
	local yawGoal =
		clamp(atan2(inPelvis.x, -inPelvis.z) + self.glanceYaw * glancing + turnLook, -C.HEAD_YAW, C.HEAD_YAW)
	local wh = TAU * C.HEAD_HZ * slow
	self.headYaw, self.headYawV = follow(rest, first, dt, 7, self.headYaw, self.headYawV, yawGoal, wh, C.HEAD_DAMP)
	local twist = if rig.r6 then 0 else C.WAIST_TWIST
	local chest = rig.chest
	if not rig.r6 then
		local cx, cy, cz = bend(self.pitch * (1 - share), self.roll * (1 - share), self.headYaw * twist)
		turnFrom(self, rig.waist, cx, cy, cz)
	end
	local hx, hy, hz = self.wX[chest], self.wY[chest], self.wZ[chest]

	-- The head's pitch from the chest, and its roll kept HEAD_LEVEL level with the felt up, on their springs.
	local inChest = rtmul(hx, hy, hz, ahead)
	local pitchGoalHead = atan2(inChest.y, sqrt(inChest.x * inChest.x + inChest.z * inChest.z))
	pitchGoalHead = clamp(
		pitchGoalHead + self.glancePitch * glancing,
		-C.HEAD_DOWN,
		if pose == "prone" then C.PRONE_HEAD_UP else C.HEAD_UP
	)
	local ul = rtmul(hx, hy, hz, unit(self.feltSlow, Y0))
	local rollGoalHead = clamp(C.HEAD_LEVEL * atan2(ul.x, ul.y) * weight, -0.6, 0.6) + wobble * wobbleSin
	pitchGoalHead += 0.6 * wobble * wobbleCos
	self.headPitch, self.headPitchV =
		follow(rest, first, dt, 8, self.headPitch, self.headPitchV, pitchGoalHead, wh, C.HEAD_DAMP)
	self.headRoll, self.headRollV =
		follow(rest, first, dt, 9, self.headRoll, self.headRollV, rollGoalHead, wh, C.HEAD_DAMP)
	do
		local nx, ny, nz = bend(-self.headPitch, self.headRoll, self.headYaw * (1 - twist))
		turnFrom(self, rig.neck, nx, ny, nz)
	end

	-- Arms: each hand to its grip, or up in the air (rodeo, cheer), or knocked off (flail).
	local cheerW = 0
	if self.cheerLeft > 0 then
		cheerW = sin(math.pi * clamp(1 - self.cheerLeft / C.CHEER_TIME, 0, 1)) ^ 0.6
	end
	local flail = clamp(self.flail, 0, 1)
	for _, L in rig.arms do
		local shoulder = pivotOf(self, L.upper)
		local target = if L.side < 0 then input.gripL else input.gripR
		local raised = if L.side > 0 then self.rodeo else 0
		if L.side == self.cheerSide then
			raised = max(raised, cheerW)
		end
		if raised > 0.001 or flail > 0.01 then
			local reach = L.whole
			local wave = sin(self.time * 7) * 0.25
			local overhead = shoulder
				+ rmul(hx, hy, hz, vector.create(L.side * (0.3 + wave * 0.5), 0.92, -0.1 + wave * 0.3)) * reach
			local flung = shoulder + rmul(hx, hy, hz, vector.create(L.side * 0.75, 0.45, 0.35)) * reach
			target = lerp(lerp(target, overhead, raised), flung, flail)
		end
		local pole = rmul(hx, hy, hz, vector.create(L.side * C.ELBOW_OUT, -C.ELBOW_DOWN, C.ELBOW_BACK))
		if rig.r6 then
			-- one block, the forearm of a virtual arm from its socket reaching the target, its far face on the target,
			-- its right side kept to the chest's right
			local socket = self.wP[chest] + rmul(hx, hy, hz, L.socket)
			local _, lowerDir = solveLimb(socket, target, L.a, L.b, pole)
			placeBlock(self, L, lowerDir, hx, target, socket, C.R6_ARM_GAP * L.whole)
		else
			local upperDir, lowerDir, hinge = solveLimb(shoulder, target, L.a, L.b, pole)
			local ax, ay, az = aim(L.ua, L.ur, L.uc, upperDir, hinge)
			place(self, L.upper, ax, ay, az)
			ax, ay, az = aim(L.la, L.lr, L.lc, lowerDir, hinge)
			place(self, L.mid, ax, ay, az)
			local J = rig.joints[L.last]
			local fx, fy, fz = rr(ax, ay, az, J.restX, J.restY, J.restZ)
			place(self, L.last, fx, fy, fz)
		end
	end

	-- Legs: wrapped round the back between relaxed and tight, swung and kicked about the hip, to their spots.
	local tight = max(hold, self.crouch) * (1 - self.fling)
	for i, L in rig.legs do
		local hip = if rig.r6
			then self.wP[rig.pelvis] + rmul(self.wX[rig.pelvis], self.wY[rig.pelvis], self.wZ[rig.pelvis], L.socket)
			else pivotOf(self, L.upper)
		local hipSeat = rtmul(X, Y, Z, hip - P)
		local turnSide = self.swingSide + (flail * 25 * DEG + self.fling * C.FLING_SPREAD) * L.side
		local cs, ss, cf, sf = cos(turnSide), sin(turnSide), cos(self.swingFwd), sin(self.swingFwd)
		local kneeAt, footAt
		if pose == "prone" then
			-- stretched out behind along the back, a little apart, resting on the skin
			local r = C.LEG_CLEAR * L.thick
			local spread = C.PRONE_SPREAD * (1 - 0.5 * tight)
			if rig.r6 then
				-- one rigid leg, its end on the skin a leg's length behind the hip
				local fx = hipSeat.x + L.side * sin(spread) * L.whole
				local fy = max(surfaceAt(self.shape, fx) + r + 0.5 * L.thick, hipSeat.y - 0.4 * L.whole)
				local run = sqrt(max(L.whole * L.whole - (fx - hipSeat.x) ^ 2 - (fy - hipSeat.y) ^ 2, 0))
				footAt = vector.create(fx, fy, hipSeat.z + run)
				kneeAt = lerp(hipSeat, footAt, 0.5)
			else
				local kx = hipSeat.x + L.side * sin(spread) * L.a
				kneeAt = vector.create(
					kx,
					max(surfaceAt(self.shape, kx) + r, hipSeat.y - 0.3 * L.a),
					hipSeat.z + cos(spread) * L.a
				)
				local fx = kx + L.side * sin(spread) * 0.5 * L.b
				footAt = vector.create(fx, surfaceAt(self.shape, fx) + r + 0.15 * L.b, kneeAt.z + L.b)
			end
		else
			kneeAt = lerp(self.kneeRelax[i], self.kneeTight[i], tight)
			footAt = lerp(self.footRelax[i], self.footTight[i], tight)
		end
		local knee = swing(kneeAt, hipSeat, cs, ss, cf, sf)
		local foot = swing(footAt, hipSeat, cs, ss, cf, sf)
		local kneeW = P + rmul(X, Y, Z, knee)
		local footW = P + rmul(X, Y, Z, foot)
		if rig.r6 then
			-- one block along the shin, its far face on the ankle spot, its front kept forward: its right is the seat's back
			-- × that line
			local shin = unit(footW - kneeW, -Y)
			placeBlock(self, L, shin, cross(Z, shin), footW, hip, C.R6_LEG_GAP * L.whole, P, X, Y, Z)
		else
			local upperDir, lowerDir, hinge = solveLimb(hip, footW, L.a, L.b, kneeW - hip)
			-- a knee's right is the far side of the hinge from an elbow's: the shin folds back where a forearm folds in
			local ax, ay, az = aim(L.ua, L.ur, L.uc, upperDir, -hinge)
			place(self, L.upper, ax, ay, az)
			ax, ay, az = aim(L.la, L.lr, L.lc, lowerDir, -hinge)
			place(self, L.mid, ax, ay, az)
			local J = rig.joints[L.last]
			local fx, fy, fz = rr(ax, ay, az, J.restX, J.restY, J.restZ)
			local px, py, pz = rotX(-C.PLANTAR * (1 - 0.5 * tight))
			fx, fy, fz = rr(fx, fy, fz, px, py, pz)
			place(self, L.last, fx, fy, fz)
		end
	end
end

-- For tests and tools.
RiderBody.bend = bend
RiderBody.spring = spring
RiderBody.wrapLegs = wrapLegs

return RiderBody
