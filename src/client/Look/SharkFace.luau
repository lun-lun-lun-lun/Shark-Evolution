--!strict
--!native
-- Spec: wiki/systems/animation.md (Faces)
-- An imported shark's face, alive: the face bones the swimming body leaves alone, posed every frame from the shark's
-- face rig (SharkFaces). It blinks; its eyes dart to the nearest fish or shark, and glance about when there's none;
-- and its face follows what it's doing: a squint while it bites, a focused V while it boosts, wide eyes in the air.
-- Everything moves as the stud-model rig expects (rig-and-export.md, Poses): gaze slides the iris across the eye, and
-- the catchlights ride on the iris, so they glint as it moves; lids snap shut or open, since a lid stopped halfway
-- pokes out of the eye; brows swing flat on the head. Cosmetic only.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Swim = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Swim")
local SharkFaces = require(Swim:WaitForChild("SharkFaces"))
local FaceConfig = require(script.Parent:WaitForChild("FaceConfig"))

local C = FaceConfig

local SharkFace = {}
SharkFace.__index = SharkFace

type Eye = {
	bone: Bone,
	u: Vector3, -- the eye's side and up in the bone's own space, each as long as the iris's room
	v: Vector3,
	uUnit: Vector3, -- the same, unit
	vUnit: Vector3,
	restU: number, -- the resting gaze, shares of the room along u and v
	restV: number,
	gx: number, -- the gaze now
	gy: number,
}
type Slide = { bone: Bone, move: Vector3 } -- a bone's move in its own space

-- What the shark is doing this frame, for its face.
export type Context = {
	boosting: boolean,
	biting: boolean,
	airborne: boolean,
	forward: Vector3, -- the head's forward, world space
	target: Vector3?, -- the nearest thing worth looking at, world space
}

export type SharkFace = typeof(setmetatable(
	{} :: {
		eyes: { Eye },
		upperLids: { Slide },
		lowerLids: { Slide },
		wideLids: { Slide },
		brows: { { bone: Bone, axis: Vector3, sign: number } },
		angry: number,
		happy: number,
		random: Random,
		clock: number,
		blinkAt: number,
		blinkUntil: number,
		doubled: boolean,
		glanceAt: number,
		glanceX: number,
		glanceY: number,
		microAt: number,
		microX: number,
		microY: number,
		idleBrowAt: number,
		idleBrowUntil: number,
		brow: number, -- degrees, positive towards the angry V
		wide: number, -- 0 to 1
		-- What's on the bones now, so a frame that changes nothing writes nothing: the upper and lower lids shut,
		-- the brows' angle and how wide the eyes are.
		upperShut: boolean?,
		lowerShut: boolean?,
		browShown: number,
		wideShown: number,
	},
	SharkFace
))

-- A point in a disc of radius r, evenly spread.
local function inDisc(random: Random, r: number): (number, number)
	local a = random:NextNumber(0, 2 * math.pi)
	local m = r * math.sqrt(random:NextNumber())
	return math.cos(a) * m, math.sin(a) * m
end

-- The face of a shark drawn by `rig` (SharkRig), or nil if its species has no face rig. seed varies the timing.
function SharkFace.new(rig: any, species: string, seed: number): SharkFace?
	local data = SharkFaces[species]
	if not data then
		return nil
	end
	local found: { [string]: Bone }, rest: { [string]: CFrame } = rig.found, rig.rest
	local turn: CFrame, scale: number = rig.turn, rig.scale
	-- A vector in the rig's frame (studs as built) carried into a bone's own space.
	local function toBone(name: string, d: { number }, unit: boolean?): Vector3
		local inPart = turn:VectorToWorldSpace(Vector3.new(d[1], d[2], d[3]))
		local local_ = rest[name]:VectorToObjectSpace(if unit then inPart else inPart * scale)
		return if unit then local_.Unit else local_
	end
	local self = setmetatable({}, SharkFace) :: any
	self.eyes, self.upperLids, self.lowerLids, self.wideLids, self.brows = {}, {}, {}, {}, {}
	for side, e in data.eyes do
		local name = "Eye" .. side
		if found[name] and rest[name] then
			local g = e.gazeMax
			table.insert(self.eyes, {
				bone = found[name],
				u = toBone(name, { e.u[1] * g, e.u[2] * g, e.u[3] * g }),
				v = toBone(name, { e.v[1] * g, e.v[2] * g, e.v[3] * g }),
				uUnit = toBone(name, e.u, true),
				vUnit = toBone(name, e.v, true),
				restU = e.rest[1] * e.toward,
				restV = e.rest[2],
				gx = e.rest[1] * e.toward,
				gy = e.rest[2],
			})
		end
	end
	for name, move in data.lids do
		if found[name] and rest[name] then
			local list = if string.sub(name, 1, 8) == "LidUpper" then self.upperLids else self.lowerLids
			table.insert(list, { bone = found[name], move = toBone(name, move) })
		end
	end
	for name, move in data.wide do
		if found[name] and rest[name] then
			table.insert(self.wideLids, { bone = found[name], move = toBone(name, move) })
		end
	end
	for name, brow in data.brows do
		if found[name] and rest[name] then
			table.insert(self.brows, { bone = found[name], axis = toBone(name, brow.axis, true), sign = brow.sign })
		end
	end
	self.angry, self.happy = data.angry, data.happy
	local random = Random.new(seed)
	self.random, self.clock, self.doubled = random, 0, false
	self.blinkAt = random:NextNumber(C.BLINK_EVERY[1], C.BLINK_EVERY[2])
	self.blinkUntil, self.glanceAt, self.glanceX, self.glanceY = -1, 0, 0, 0
	self.microAt, self.microX, self.microY = 0, 0, 0
	self.idleBrowAt = random:NextNumber(C.IDLE_BROW_EVERY[1], C.IDLE_BROW_EVERY[2])
	self.idleBrowUntil, self.brow, self.wide = -1, 0, 0
	self.upperShut, self.lowerShut, self.browShown, self.wideShown = nil, nil, 0, 0
	return self
end

-- One frame of the face.
function SharkFace.update(self: SharkFace, dt: number, ctx: Context)
	self.clock += dt
	local now, random = self.clock, self.random

	-- Blinks, now and then a double.
	if now >= self.blinkAt then
		self.blinkUntil = now + C.BLINK_HOLD
		if not self.doubled and random:NextNumber() < C.DOUBLE_BLINK then
			self.doubled = true
			self.blinkAt = now + C.BLINK_HOLD + C.DOUBLE_GAP
		else
			self.doubled = false
			self.blinkAt = now + random:NextNumber(C.BLINK_EVERY[1], C.BLINK_EVERY[2])
		end
	end
	local blinking = now < self.blinkUntil

	-- Gaze: fixed ahead while boosting, else on the target, else glancing about ahead; always with a little shimmer.
	if now >= self.glanceAt then
		self.glanceAt = now + random:NextNumber(C.GLANCE_EVERY[1], C.GLANCE_EVERY[2])
		self.glanceX, self.glanceY = inDisc(random, C.GLANCE_SIZE)
	end
	if now >= self.microAt then
		self.microAt = now + random:NextNumber(C.MICRO_EVERY[1], C.MICRO_EVERY[2])
		self.microX, self.microY = inDisc(random, C.MICRO_SIZE)
	end
	local k = 1 - math.exp(-C.SACCADE_RATE * dt)
	for _, eye in self.eyes do
		local world = eye.bone.TransformedWorldCFrame
		local u, v = world:VectorToWorldSpace(eye.uUnit), world:VectorToWorldSpace(eye.vUnit)
		-- Which way to look, in world space, and how much of it to take (glances lean ahead only partly).
		local target = ctx.target
		local look = ctx.forward
		local share = 1
		if target and not ctx.boosting then
			local toward = target - world.Position
			if toward.Magnitude > 1e-4 then
				look = toward.Unit
			end
		elseif not ctx.boosting then
			share = C.GLANCE_AHEAD
		end
		local glance = if target or ctx.boosting then 0 else 1
		local gx = look:Dot(u) * share + self.glanceX * glance + self.microX
		local gy = look:Dot(v) * share + self.glanceY * glance + self.microY
		local m = math.sqrt(gx * gx + gy * gy)
		local fit = if m > 1 then 1 / m else 1
		eye.gx += (gx * fit - eye.gx) * k
		eye.gy += (gy * fit - eye.gy) * k
		eye.bone.Transform = CFrame.new(eye.u * (eye.gx - eye.restU) + eye.v * (eye.gy - eye.restV))
	end

	-- Lids: shut for a blink; the upper ones alone shut for a biting squint.
	local upperShut = blinking or ctx.biting
	if upperShut ~= self.upperShut then
		self.upperShut = upperShut
		for _, lid in self.upperLids do
			lid.bone.Transform = if upperShut then CFrame.new(lid.move) else CFrame.identity
		end
	end
	if blinking ~= self.lowerShut then
		self.lowerShut = blinking
		for _, lid in self.lowerLids do
			lid.bone.Transform = if blinking then CFrame.new(lid.move) else CFrame.identity
		end
	end

	-- Brows and wide eyes, eased: angry biting, focused boosting, raised and wide in the air, a lift now and then.
	if now >= self.idleBrowAt then
		self.idleBrowUntil = now + C.IDLE_BROW_HOLD
		self.idleBrowAt = now + random:NextNumber(C.IDLE_BROW_EVERY[1], C.IDLE_BROW_EVERY[2])
	end
	local browGoal = if ctx.biting
		then self.angry
		elseif ctx.boosting then self.angry * C.FOCUS_BROW
		elseif ctx.airborne then self.happy
		elseif now < self.idleBrowUntil then self.happy * C.IDLE_BROW
		else 0
	local ease = 1 - math.exp(-C.FACE_RATE * dt)
	self.brow += (browGoal - self.brow) * ease
	if math.abs(self.brow - browGoal) < 0.02 then
		self.brow = browGoal
	end
	if self.brow ~= self.browShown then
		self.browShown = self.brow
		for _, brow in self.brows do
			brow.bone.Transform = CFrame.fromAxisAngle(brow.axis, math.rad(self.brow * brow.sign))
		end
	end
	local wideGoal = if ctx.airborne then 1 else 0
	self.wide += (wideGoal - self.wide) * ease
	if math.abs(self.wide - wideGoal) < 0.002 then
		self.wide = wideGoal
	end
	if self.wide ~= self.wideShown then
		self.wideShown = self.wide
		for _, lid in self.wideLids do
			lid.bone.Transform = CFrame.new(lid.move * self.wide)
		end
	end
end

-- The shark grew or shrank by `ratio`: how far its irises and lids move, in studs, follows.
function SharkFace.rescale(self: SharkFace, ratio: number)
	for _, eye in self.eyes do
		eye.u *= ratio
		eye.v *= ratio
	end
	for _, list in { self.upperLids, self.lowerLids, self.wideLids } do
		for _, lid in list do
			lid.move *= ratio
		end
	end
end

-- Put every face bone back at rest.
function SharkFace.clear(self: SharkFace)
	for _, eye in self.eyes do
		eye.bone.Transform = CFrame.identity
		eye.gx, eye.gy = eye.restU, eye.restV
	end
	for _, list in { self.upperLids, self.lowerLids, self.wideLids } do
		for _, lid in list do
			lid.bone.Transform = CFrame.identity
		end
	end
	for _, brow in self.brows do
		brow.bone.Transform = CFrame.identity
	end
	self.brow, self.wide = 0, 0
	self.upperShut, self.lowerShut, self.browShown, self.wideShown = nil, nil, 0, 0
end

return SharkFace
