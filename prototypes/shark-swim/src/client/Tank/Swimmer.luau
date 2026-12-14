--!strict
-- A stand-in for the game's movement, as the swim viewer's Swim mode does it (prototypes/shark-viewer/viewer.js): the
-- shark always swims forward, turning towards a target, at PACE or boosting, and banks into turns up to its style's
-- limit. Its boost and turn rate are the game's (src/shared/Movement/MovementConfig.luau, mapped into this place),
-- scaled to the shark's length as the game scales them. It moves the model, then lets SharkRig pose the body.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SwimBody = require(Shared:WaitForChild("Swim"):WaitForChild("SwimBody"))
local SwimConfig = require(Shared.Swim:WaitForChild("SwimConfig"))
local MovementConfig = require(Shared:WaitForChild("Movement"):WaitForChild("MovementConfig"))

-- Studs a second at the reference size: this place's own swimming pace, the game's first cruise speed. The game now
-- glides to a stop when let go (MovementConfig.CRUISE_SPEED is 0), but this place is for watching the body swim.
local PACE = 11
local SharkRig = require(script.Parent.Parent:WaitForChild("Look"):WaitForChild("SharkRig"))

local Swimmer = {}
Swimmer.__index = Swimmer

export type Swimmer = typeof(setmetatable(
	{} :: {
		rig: SharkRig.SharkRig,
		model: Model,
		pivotOffset: CFrame,
		home: Vector3,
		snout: Vector3,
		forward: Vector3,
		up: Vector3,
		velocity: Vector3,
		speed: number, -- studs per second
		boost: number,
		size: number, -- the shark's length over the reference shark's
		wanderT: number,
		swimOn: boolean,
		cost: number, -- seconds the swimming body took last frame
	},
	Swimmer
))

function Swimmer.new(model: Model, name: string, home: Vector3, phase: number): Swimmer
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
		end
	end
	local rig = SharkRig.new(model, name)
	local self = setmetatable({}, Swimmer) :: any
	self.rig, self.model, self.home = rig, model, home
	self.pivotOffset = rig.part.CFrame:Inverse() * model:GetPivot()
	self.forward, self.up = Vector3.xAxis, Vector3.yAxis
	self.snout = home + Vector3.new(0.4 * rig.length, 0, 0)
	self.velocity, self.speed, self.boost = Vector3.zero, 0, 0
	self.size = rig.body.TL / MovementConfig.REFERENCE_LENGTH
	self.wanderT, self.swimOn, self.cost = phase, true, 0
	self:place()
	rig:reset()
	return self
end

function Swimmer.place(self: Swimmer)
	local partCF = self.rig:frameFor(self.snout, self.forward, self.up)
	self.model:PivotTo(partCF * self.pivotOffset)
end

-- A point that wanders round the shark's home, a body length or so across.
function Swimmer.wanderPoint(self: Swimmer, dt: number): Vector3
	self.wanderT += dt
	local t, R = self.wanderT, 0.75 * self.rig.length
	return self.home
		+ Vector3.new(
			R * math.sin(0.21 * t) * math.cos(0.083 * t),
			0.32 * R * math.sin(0.29 * t + 1.3),
			0.8 * R * math.cos(0.17 * t)
		)
end

-- One frame: steer towards target (or wander), move, bank, then pose the body.
function Swimmer.update(self: Swimmer, dt: number, target: Vector3?, boostHeld: boolean)
	local L, M = self.rig.length, MovementConfig
	local goal = target or self:wanderPoint(dt)
	if (self.snout - self.home).Magnitude > 2.2 * L then
		goal = self.home -- strayed: head back
	end
	local toGoal = goal - self.snout
	if toGoal.Magnitude > 1e-4 then
		local want = toGoal.Unit
		local ang = math.acos(math.clamp(self.forward:Dot(want), -1, 1))
		if ang > 1e-5 then
			local axis = self.forward:Cross(want)
			if axis.Magnitude < 1e-6 then
				axis = Vector3.yAxis
			end
			local rate = M.TURN_RATE * self.size ^ M.TURN_SIZE_EXPONENT * (1 - (1 - M.BOOST_TURN_FACTOR) * self.boost)
			self.forward = CFrame.fromAxisAngle(axis.Unit, math.min(ang, rate * dt))
				:VectorToWorldSpace(self.forward).Unit
		end
	end
	local held = if boostHeld then 1 else 0
	self.boost += (held - self.boost) * (1 - math.exp(-(if boostHeld then 6 else 2.5) * dt))
	local goalSpeed = (PACE + (M.BOOST_SPEED - PACE) * self.boost) * self.size ^ M.SPEED_SIZE_EXPONENT
	self.speed += (goalSpeed - self.speed) * (1 - math.exp(-3 * dt))
	local velocity = self.forward * self.speed
	-- Bank into turns from the sideways acceleration, up to the style's limit, then ease the roll.
	local accel = (velocity - self.velocity) / math.max(dt, 1e-4)
	self.velocity = velocity
	accel -= self.forward * accel:Dot(self.forward)
	if accel.Magnitude > 8 * L then
		accel = accel.Unit * 8 * L
	end
	local body = self.rig.body
	local upGoal = SwimBody.bankUp(self.forward :: any, accel :: any, L, body.style.bankDeg) :: any
	local up = self.up:Lerp(upGoal, 1 - math.exp(-SwimConfig.BANK.RATE * body.clock * dt))
	self.up = (up - self.forward * up:Dot(self.forward)).Unit
	self.snout += velocity * dt
	self:place()
	self.cost = 0
	if self.swimOn then
		local t0 = os.clock()
		self.rig:update(dt, self.speed, self.boost)
		self.cost = os.clock() - t0
	end
end

function Swimmer.setSwim(self: Swimmer, on: boolean)
	self.swimOn = on
	if on then
		self.rig:reset()
	else
		self.rig:clear()
	end
end

return Swimmer
