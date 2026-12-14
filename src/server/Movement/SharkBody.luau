--!strict
-- Spec: wiki/systems/shark-movement.md (Body)
-- Builds a player's shark: an invisible box that physics moves and the three movers SharkController drives. No
-- Humanoid. Each client draws it (src/client/Look/SharkLooks.luau): the swimming body on its species' stand-in or
-- imported mesh.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MovementConfig = require(ReplicatedStorage.Shared.Movement.MovementConfig)
local SharkSizes = require(ReplicatedStorage.Shared.Swim.SharkSizes)

local SharkBody = {}

local DEFAULT_SPECIES = "lemon-shark" -- the starter, until sharks have species

-- A shark for player, `length` studs long, at cframe, of `species` (the starter if nil). Not parented: the caller
-- places it.
function SharkBody.build(player: Player, length: number, cframe: CFrame, species: string?): Model
	local model = Instance.new("Model")
	model.Name = "Shark_" .. player.UserId
	model.ModelStreamingMode = Enum.ModelStreamingMode.PersistentPerPlayer
	model:SetAttribute("OwnerUserId", player.UserId)
	model:SetAttribute("Length", length)
	model:SetAttribute("BaseLength", length) -- what it spawned at, never changed: its speeds go by this
	model:SetAttribute("Species", species or DEFAULT_SPECIES)
	-- Its weight in water (studs³), which sizes its splashes.
	model:SetAttribute("Volume", SharkSizes.volume(species or DEFAULT_SPECIES, length))

	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(MovementConfig.BODY_WIDTH, MovementConfig.BODY_WIDTH, MovementConfig.BODY_LENGTH) * length
	root.CFrame = cframe
	root.Transparency = 1
	root.CanTouch = false
	root.CollisionGroup = "Sharks"
	-- No friction, so a shark slides along the seabed and walls instead of sticking.
	root.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0, 100, 100)
	root.Parent = model
	model.PrimaryPart = root

	local center = Instance.new("Attachment")
	center.Name = "Center"
	center.Parent = root

	local mass = root:GetMass()

	local thrust = Instance.new("LinearVelocity")
	thrust.Name = "Thrust"
	thrust.Attachment0 = center
	thrust.RelativeTo = Enum.ActuatorRelativeTo.World
	thrust.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
	thrust.ForceLimitMode = Enum.ForceLimitMode.Magnitude
	thrust.MaxForce = mass * MovementConfig.THRUST_MAX_ACCEL
	thrust.VectorVelocity = Vector3.zero
	thrust.Parent = root

	local heading = Instance.new("AlignOrientation")
	heading.Name = "Heading"
	heading.Mode = Enum.OrientationAlignmentMode.OneAttachment
	heading.Attachment0 = center
	heading.RigidityEnabled = true
	heading.CFrame = cframe.Rotation
	heading.Parent = root

	-- Cancels the engine's gravity: the swim step applies its own, and only in the air.
	local lift = Instance.new("VectorForce")
	lift.Name = "Lift"
	lift.Attachment0 = center
	lift.RelativeTo = Enum.ActuatorRelativeTo.World
	lift.ApplyAtCenterOfMass = true
	lift.Force = Vector3.new(0, mass * workspace.Gravity, 0)
	lift.Parent = root

	return model
end

return SharkBody
