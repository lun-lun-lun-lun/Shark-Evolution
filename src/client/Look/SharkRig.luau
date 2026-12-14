--!strict
--!native
-- Spec: wiki/systems/animation.md
-- Binds the swimming body to a shark imported with Studio's 3D Importer: finds its bones, fits the export's rest
-- layout (SharkRigs) to them, and writes each driven bone's Transform every frame.
--
-- Imported bones keep their heads but not their tails, and the importer may scale, turn or re-centre the model, so
-- the rig's layout is fitted to the bones' heads (the best of the 24 axis-aligned turns T, with a uniform scale and a
-- shift). The swimming body runs on the rig's own layout at that scale, in the rig's frame (+Y up, the snout towards
-- +Z), as it does in the swim viewer: it opens the jaw, trims and rolls about that frame's axes, so on a turned import
-- (Studio turns every export to face -Z) a body run in the part's frame shut the jaw into the head instead of opening
-- it (the user, 2026-11-01: "it goes in"). Its head frame is the part's rotation times T, and every bone's rest
-- rotation is carried into the rig's frame, rest(b) = T⁻¹ · (the bone's rest rotation in the part's space):
--   Root.Transform = Root.CFrame⁻¹ · part⁻¹ · (Root's head, change(Root) · rest(Root))
--   b.Transform    = rest(b)⁻¹ · change(parent)⁻¹ · change(b) · rest(b)   (a rotation only)
-- where change() is the swimming body's output. The Jaw also moves when a move shoots it out (SwimBody's jawShift),
-- in the frame it hangs in: change(parent) · rest(Jaw).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Swim = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Swim")
local SharkRigs = require(Swim:WaitForChild("SharkRigs"))
local SwimBody = require(Swim:WaitForChild("SwimBody"))
local SwimConfig = require(Swim:WaitForChild("SwimConfig"))

local SharkRig = {}
SharkRig.__index = SharkRig

export type SharkRig = typeof(setmetatable(
	{} :: {
		name: string,
		model: Instance,
		part: BasePart, -- the part the bones hang from
		body: SwimBody.SwimBody,
		bones: { Bone }, -- in the swimming body's driven order
		restQ: { number }, -- each driven bone's rest rotation in the rig's frame (T⁻¹ times the part's), x y z w
		turnQ: { number }, -- T, the turn from the rig's frame into the part's, x y z w
		turn: CFrame, -- T as a CFrame
		scale: number, -- the import's size next to the rig's
		found: { [string]: Bone }, -- every bone, by name
		rest: { [string]: CFrame }, -- every bone's rest CFrame in the part's space
		rootRest: CFrame, -- Root.CFrame
		rootRestInv: CFrame,
		-- Where SharkRig.place last put the part: its CFrame, that turned back, its rotation (x y z w) and the snout.
		placed: CFrame,
		swumAt: CFrame, -- where the part was placed when the body last swam (or was straightened)
		placedInv: CFrame,
		placedQ: { number },
		placedSnout: Vector3,
		snout: Vector3, -- the snout at rest, in the part's space
		forwardQ: { number }, -- the rest frame (snout direction, up) in the part's space, x y z w
		length: number, -- snout to tail base, in studs
		fitError: number,
	},
	SharkRig
))

local function quatOf(cf: CFrame): (number, number, number, number)
	local axis, angle = cf:ToAxisAngle()
	local s = math.sin(angle / 2)
	return axis.X * s, axis.Y * s, axis.Z * s, math.cos(angle / 2)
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

-- Every bone under a model, by name, with the part the Root bone hangs from.
local function findBones(model: Instance): ({ [string]: Bone }, BasePart?)
	local bones: { [string]: Bone } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("Bone") then
			bones[d.Name] = d
		end
	end
	local root = bones.Root
	local part = if root then root:FindFirstAncestorWhichIsA("BasePart") else nil
	return bones, part
end

-- Each bone's rest CFrame in its part's space.
local function restFrames(bones: { [string]: Bone }, part: BasePart): { [string]: CFrame }
	local out: { [string]: CFrame } = {}
	local function walk(b: Bone): CFrame
		local cached = out[b.Name]
		if cached then
			return cached
		end
		local parent = b.Parent
		local cf = if parent and parent:IsA("Bone") then walk(parent) * b.CFrame else b.CFrame
		out[b.Name] = cf
		return cf
	end
	for _, b in bones do
		if b:IsDescendantOf(part) then
			walk(b)
		end
	end
	return out
end

-- The 24 turns that map axes to axes, as column triples.
local TURNS: { { Vector3 } } = {}
do
	local axes = { Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, -Vector3.xAxis, -Vector3.yAxis, -Vector3.zAxis }
	for _, x in axes do
		for _, y in axes do
			if math.abs(x:Dot(y)) < 0.5 then
				table.insert(TURNS, { x, y, x:Cross(y) })
			end
		end
	end
end

local function turn(t: { Vector3 }, v: Vector3): Vector3
	return t[1] * v.X + t[2] * v.Y + t[3] * v.Z
end

local function vec(a: { number }): Vector3
	return Vector3.new(a[1], a[2], a[3])
end

-- Fit the rig's rest heads to the imported ones: returns the turn, scale and shift, and the root-mean-square miss as a
-- share of the rig's size.
local function fit(rig: SharkRigs.Rig, rest: { [string]: CFrame }): ({ Vector3 }, number, Vector3, number)
	local names = {}
	for name in rig.bones do
		if rest[name] then
			table.insert(names, name)
		end
	end
	if #names < 6 then
		return TURNS[1], 1, Vector3.zero, math.huge
	end
	local ce, cr = Vector3.zero, Vector3.zero
	for _, name in names do
		ce += vec(rig.bones[name].head)
		cr += rest[name].Position
	end
	ce /= #names
	cr /= #names
	local spread = 0
	for _, name in names do
		spread += (vec(rig.bones[name].head) - ce).Magnitude ^ 2
	end
	local best, bestScale, bestShift, bestErr = TURNS[1], 1, Vector3.zero, math.huge
	for _, t in TURNS do
		local num = 0
		for _, name in names do
			num += turn(t, vec(rig.bones[name].head) - ce):Dot(rest[name].Position - cr)
		end
		local scale = num / math.max(spread, 1e-9)
		if scale > 0 then
			local shift = cr - turn(t, ce) * scale
			local err = 0
			for _, name in names do
				err += (turn(t, vec(rig.bones[name].head)) * scale + shift - rest[name].Position).Magnitude ^ 2
			end
			err = math.sqrt(err / #names) / math.max(math.sqrt(spread / #names) * scale, 1e-9)
			if err < bestErr then
				best, bestScale, bestShift, bestErr = t, scale, shift, err
			end
		end
	end
	return best, bestScale, bestShift, bestErr
end

-- Which rig in SharkRigs a model's bones belong to: the best fit, and how far off it is (under about 0.01 is a match).
function SharkRig.identify(model: Instance): (string?, number)
	local bones, part = findBones(model)
	if not part then
		return nil, math.huge
	end
	local rest = restFrames(bones, part)
	local bestName, bestErr = nil, math.huge
	for name, rig in SharkRigs do
		local _, _, _, err = fit(rig, rest)
		if err < bestErr then
			bestName, bestErr = name, err
		end
	end
	return bestName, bestErr
end

-- How big a model's bones are next to the rig's layout: the fit's scale, 1 if the importer kept the export's studs.
-- 1 too if the bones don't fit the rig.
function SharkRig.scaleOf(model: Instance, name: string): number
	local rig = SharkRigs[name]
	local bones, part = findBones(model)
	if not rig or not part then
		return 1
	end
	local _, scale, _, err = fit(rig, restFrames(bones, part))
	return if err < 0.05 then scale else 1
end

-- Where the export's snout direction (+Z) and up (+Y) point in an imported model's part space, from its bones' fit,
-- or nil if they don't fit. The importer turns every export from the toolkit alike, so a rigid fish (no bones) is
-- turned the way any imported shark is.
function SharkRig.exportAxes(model: Instance, name: string): (Vector3?, Vector3?)
	local rig = SharkRigs[name]
	local bones, part = findBones(model)
	if not rig or not part then
		return nil, nil
	end
	local t, _, _, err = fit(rig, restFrames(bones, part))
	if err >= 0.05 then
		return nil, nil
	end
	return t[3], t[2]
end

-- lengthStuds: the shark's total length for its clock (big sharks swim slower), if not the imported model's own.
function SharkRig.new(model: Instance, name: string, lengthStuds: number?): SharkRig
	local rig = SharkRigs[name]
	assert(rig, "no rig named " .. name)
	local found, part = findBones(model)
	assert(part, "no Root bone under " .. model:GetFullName())
	local rest = restFrames(found, part)
	local t, scale, shift, err = fit(rig, rest)
	local turnCF = CFrame.fromMatrix(Vector3.zero, t[1], t[2], t[3])
	local tx, ty, tz, tw = quatOf(turnCF)
	-- The body runs on the rig's own layout at the import's size, in the rig's frame.
	local layout: { [string]: SwimBody.Bone } = {}
	for boneName, b in rig.bones do
		if rest[boneName] then
			layout[boneName] = {
				parent = b.parent,
				head = { b.head[1] * scale, b.head[2] * scale, b.head[3] * scale },
				tail = { b.tail[1] * scale, b.tail[2] * scale, b.tail[3] * scale },
			}
		end
	end
	local body = SwimBody.new(layout, SwimConfig.profileFor(name), { length = lengthStuds })
	local self = setmetatable({}, SharkRig) :: any
	self.name, self.model, self.part, self.body, self.fitError = name, model, part, body, err
	self.turnQ, self.turn, self.scale, self.found, self.rest = { tx, ty, tz, tw }, turnCF, scale, found, rest
	self.bones, self.restQ = {}, table.create(4 * #body.names, 0)
	for i, boneName in body.names do
		self.bones[i] = found[boneName]
		local x, y, z, w = quatOf(rest[boneName])
		x, y, z, w = mul(-tx, -ty, -tz, tw, x, y, z, w)
		local o = 4 * (i - 1)
		self.restQ[o + 1], self.restQ[o + 2], self.restQ[o + 3], self.restQ[o + 4] = x, y, z, w
	end
	self.rootRest = found.Root.CFrame
	self.rootRestInv = self.rootRest:Inverse()
	self.placed, self.placedInv, self.placedQ, self.placedSnout =
		part.CFrame, part.CFrame:Inverse(), { 0, 0, 0, 1 }, Vector3.zero
	self.swumAt = self.placed
	-- The snout and the rest frame in the part's space, for placing the part.
	self.snout = turn(t, vec(rig.bones.Head.tail)) * scale + shift
	self.length = body.length
	local forward = (self.snout - rest.Chest.Position).Unit
	local up = (Vector3.yAxis - forward * forward.Y).Unit
	local fx, fy, fz, fw = SwimBody.frameQuat(forward :: any, up :: any)
	self.forwardQ = { fx, fy, fz, fw }
	return self
end

-- The part's CFrame that puts the snout at `snout` facing `forward` with `up` (unit, perpendicular), as the
-- movement asks for it.
function SharkRig.frameFor(self: SharkRig, snout: Vector3, forward: Vector3, up: Vector3): CFrame
	local ax, ay, az, aw = SwimBody.frameQuat(forward :: any, up :: any)
	local F = self.forwardQ
	local qx, qy, qz, qw = mul(ax, ay, az, aw, -F[1], -F[2], -F[3], F[4])
	local rot = CFrame.new(0, 0, 0, qx, qy, qz, qw)
	return rot + (snout - rot:VectorToWorldSpace(self.snout))
end

-- Where the part goes to put the snout at `snout` facing `forward` with `up`, as frameFor gives it, kept for this
-- frame's swim (swimPlaced, resetPlaced) and bones (writePlaced). The caller moves the part there itself, with every
-- other shark's in one BulkMoveTo: nothing here reads the part back, so the move can come after.
function SharkRig.place(self: SharkRig, snout: Vector3, forward: Vector3, up: Vector3): CFrame
	local ax, ay, az, aw = SwimBody.frameQuat(forward :: any, up :: any)
	local F = self.forwardQ
	local qx, qy, qz, qw = mul(ax, ay, az, aw, -F[1], -F[2], -F[3], F[4])
	local rot = CFrame.new(0, 0, 0, qx, qy, qz, qw)
	local cf = rot + (snout - rot:VectorToWorldSpace(self.snout))
	local P = self.placedQ
	P[1], P[2], P[3], P[4] = qx, qy, qz, qw
	self.placed, self.placedInv, self.placedSnout = cf, cf:Inverse(), snout
	return cf
end

-- The body's head frame where the part was placed: the part's rotation times T.
local function placedLead(self: SharkRig): (number, number, number, number)
	local P, T = self.placedQ, self.turnQ
	return mul(P[1], P[2], P[3], P[4], T[1], T[2], T[3], T[4])
end

-- Straighten the body where the part was placed, and write its bones.
function SharkRig.resetPlaced(self: SharkRig)
	local qx, qy, qz, qw = placedLead(self)
	self.body:reset(self.placedSnout :: any, qx, qy, qz, qw)
	self.swumAt = self.placed
	self:writePlaced()
end

-- One frame at the place it was given: swim and write the bones. As update, with maxSteps and lobesOnly for
-- SwimBody.step.
function SharkRig.swimPlaced(
	self: SharkRig,
	dt: number,
	speed: number,
	boost: number,
	coast: number?,
	maxSteps: number?,
	lobesOnly: boolean?
)
	local qx, qy, qz, qw = placedLead(self)
	self.body:step(dt, self.placedSnout :: any, qx, qy, qz, qw, speed / self.length, boost, coast, maxSteps, lobesOnly)
	self.swumAt = self.placed
	self:writePlaced()
end

-- Write each driven bone's Transform from the swimming body's output, for a part at the place it was given. The
-- quaternion products are written out: this runs for every bone of every shark in view, on phones that interpret Luau.
function SharkRig.writePlaced(self: SharkRig)
	local body = self.body
	local Q, R, bones = body.outQ, self.restQ, self.bones
	local parentOf, jaw = body.parentOf, body.jawIndex
	-- Root: its head and rotation in world space, through the part and its rest CFrame.
	do
		local ax, ay, az, aw = Q[1], Q[2], Q[3], Q[4]
		local bx, by, bz, bw = R[1], R[2], R[3], R[4]
		local head = body.headPos[1] :: any
		local world = CFrame.new(
			head.X,
			head.Y,
			head.Z,
			ax * bw + aw * bx + ay * bz - az * by,
			ay * bw + aw * by + az * bx - ax * bz,
			az * bw + aw * bz + ax * by - ay * bx,
			aw * bw - ax * bx - ay * by - az * bz
		)
		bones[1].Transform = self.rootRestInv * self.placedInv * world
	end
	for i = 2, #bones do
		local o, op = 4 * (i - 1), 4 * (parentOf[i] - 1)
		-- change(parent)⁻¹ · change(b)
		local px, py, pz, pw = -Q[op + 1], -Q[op + 2], -Q[op + 3], Q[op + 4]
		local qx, qy, qz, qw = Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4]
		local cx = px * qw + pw * qx + py * qz - pz * qy
		local cy = py * qw + pw * qy + pz * qx - px * qz
		local cz = pz * qw + pw * qz + px * qy - py * qx
		local cw = pw * qw - px * qx - py * qy - pz * qz
		-- rest(b)⁻¹ · that · rest(b)
		local bx, by, bz, bw = R[o + 1], R[o + 2], R[o + 3], R[o + 4]
		local mx = -bx * cw + bw * cx - by * cz + bz * cy
		local my = -by * cw + bw * cy - bz * cx + bx * cz
		local mz = -bz * cw + bw * cz - bx * cy + by * cx
		local mw = bw * cw + bx * cx + by * cy + bz * cz
		local tx = mx * bw + mw * bx + my * bz - mz * by
		local ty = my * bw + mw * by + mz * bx - mx * bz
		local tz = mz * bw + mw * bz + mx * by - my * bx
		local tw = mw * bw - mx * bx - my * by - mz * bz
		if i == jaw then
			-- The shift, in the frame the jaw hangs in before its own turn: change(parent) · rest(Jaw).
			local fx, fy, fz, fw = mul(Q[op + 1], Q[op + 2], Q[op + 3], Q[op + 4], bx, by, bz, bw)
			local shift = SwimBody.rotate(-fx, -fy, -fz, fw, body.jawShift)
			bones[i].Transform = CFrame.new(shift.x, shift.y, shift.z, tx, ty, tz, tw)
		else
			bones[i].Transform = CFrame.new(0, 0, 0, tx, ty, tz, tw)
		end
	end
end

-- The snout in world space and the body's head frame: the part's rotation times T.
local function lead(self: SharkRig): (Vector3, number, number, number, number)
	local cf = self.part.CFrame
	local qx, qy, qz, qw = quatOf(cf)
	local T = self.turnQ
	qx, qy, qz, qw = mul(qx, qy, qz, qw, T[1], T[2], T[3], T[4])
	return cf * self.snout, qx, qy, qz, qw
end

-- Straighten the body where the part now is.
function SharkRig.reset(self: SharkRig)
	local pos, qx, qy, qz, qw = lead(self)
	self.body:reset(pos :: any, qx, qy, qz, qw)
	self:write()
end

-- One frame: the part has been moved to where the movement put the shark; swim and write the bones.
-- speed: studs per second along the path. boost: 0 to 1. coast: 0 to 1, resting the tail (in the air, say).
function SharkRig.update(self: SharkRig, dt: number, speed: number, boost: number, coast: number?)
	local pos, qx, qy, qz, qw = lead(self)
	self.body:step(dt, pos :: any, qx, qy, qz, qw, speed / self.length, boost, coast)
	self:write()
end

-- The mesh has just been scaled by `ratio` (Model:ScaleTo), for a shark that grew or shrank: what the rig keeps in the
-- part's space follows, and the swimming body carries on at the new size. lengthStuds: the shark's total length now.
function SharkRig.rescale(self: SharkRig, ratio: number, lengthStuds: number)
	self.scale *= ratio
	self.snout *= ratio
	self.rootRest = self.found.Root.CFrame
	self.rootRestInv = self.rootRest:Inverse()
	self.body:rescale(ratio, lengthStuds)
	self.length = self.body.length
end

-- Play a one-shot move (SwimConfig.MOVES); dir picks a side for the ones that have one.
function SharkRig.play(self: SharkRig, name: string, dir: number?)
	self.body:play(name, dir)
end

-- Write each driven bone's Transform from the swimming body's output.
function SharkRig.write(self: SharkRig)
	local body, Q, R = self.body, self.body.outQ, self.restQ
	local parentOf, jaw = body.parentOf, body.jawIndex
	-- Root: its head and rotation in world space, through the part and its rest CFrame.
	local rx, ry, rz, rw = mul(Q[1], Q[2], Q[3], Q[4], R[1], R[2], R[3], R[4])
	local head = body.headPos[1] :: any
	local world = CFrame.new(head.X, head.Y, head.Z, rx, ry, rz, rw)
	self.bones[1].Transform = self.rootRest:Inverse() * self.part.CFrame:Inverse() * world
	for i = 2, #self.bones do
		local o, op = 4 * (i - 1), 4 * (parentOf[i] - 1)
		-- change(parent)⁻¹ · change(b)
		local cx, cy, cz, cw =
			mul(-Q[op + 1], -Q[op + 2], -Q[op + 3], Q[op + 4], Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4])
		-- rest(b)⁻¹ · that · rest(b)
		local bx, by, bz, bw = R[o + 1], R[o + 2], R[o + 3], R[o + 4]
		local tx, ty, tz, tw = mul(-bx, -by, -bz, bw, cx, cy, cz, cw)
		tx, ty, tz, tw = mul(tx, ty, tz, tw, bx, by, bz, bw)
		if i == jaw then
			-- The shift, in the frame the jaw hangs in before its own turn: change(parent) · rest(Jaw).
			local fx, fy, fz, fw = mul(Q[op + 1], Q[op + 2], Q[op + 3], Q[op + 4], bx, by, bz, bw)
			local shift = SwimBody.rotate(-fx, -fy, -fz, fw, body.jawShift)
			self.bones[i].Transform = CFrame.new(shift.x, shift.y, shift.z, tx, ty, tz, tw)
		else
			self.bones[i].Transform = CFrame.new(0, 0, 0, tx, ty, tz, tw)
		end
	end
end

-- Put every driven bone back at rest.
function SharkRig.clear(self: SharkRig)
	for _, bone in self.bones do
		bone.Transform = CFrame.identity
	end
end

return SharkRig
