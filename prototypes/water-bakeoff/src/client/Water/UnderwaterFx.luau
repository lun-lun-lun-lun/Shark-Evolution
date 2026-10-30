--!strict
-- Spec: wiki/systems/rendering.md (Depth zones) and wiki/systems/water.md (Look)
-- Underwater dressing that the engine animates: marine snow in a box around the camera, a small
-- pool of additive light-shaft Beams in the upper zones, and the bright Snell's-window disc under
-- the surface. Per frame it costs a few position writes.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))

local SEA = WaterConfig.SEA_LEVEL_Y
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SHAFT_COUNT = 6
local SHAFT_LENGTH = 55
local SHAFT_RING = 40
local SHAFT_REANCHOR = 45
-- Shafts lean a little, as if the sun is off to one side.
local SHAFT_LEAN = Vector3.new(0.22, 0, 0.1)
local DISC_Y = SEA - WaterConfig.SURFACE_MAX_OFFSET - 0.6

local snowPart: Part
local snow: ParticleEmitter
local shaftTops: { Attachment } = {}
local shaftBottoms: { Attachment } = {}
local shafts: { Beam } = {}
local shownShafts = 0
local shaftAnchorX = math.huge
local shaftAnchorZ = math.huge
local disc: Part
local discShown = false
local discRadius = 0
local windowEnabled = false
local underwater = false

local UnderwaterFx = {}

local function invisiblePart(name: string, size: Vector3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = size
	part.Parent = Workspace
	return part
end

function UnderwaterFx.init()
	-- Marine snow: world-space flakes the shark swims through, so speed reads as parallax.
	snowPart = invisiblePart("MarineSnowBox", Vector3.new(60, 40, 60))
	snow = Instance.new("ParticleEmitter")
	snow.Texture = SMOKE
	snow.Shape = Enum.ParticleEmitterShape.Box
	snow.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	snow.Rate = 30
	snow.Lifetime = NumberRange.new(4, 8)
	snow.Speed = NumberRange.new(0.2, 0.6)
	snow.SpreadAngle = Vector2.new(180, 180)
	snow.Size = NumberSequence.new(0.2)
	snow.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.45),
		NumberSequenceKeypoint.new(0.8, 0.45),
		NumberSequenceKeypoint.new(1, 1),
	})
	snow.Color = ColorSequence.new(Color3.fromRGB(215, 235, 245))
	snow.LightEmission = 0.25
	snow.LightInfluence = 0.6
	snow.LockedToPart = false
	snow.Enabled = false
	snow.Parent = snowPart

	-- Light shafts: additive cards, wider at the bottom, fading out downward.
	local shaftHolder = invisiblePart("LightShafts", Vector3.one)
	for index = 1, SHAFT_COUNT do
		local top = Instance.new("Attachment")
		top.Parent = shaftHolder
		local bottom = Instance.new("Attachment")
		bottom.Parent = shaftHolder
		local beam = Instance.new("Beam")
		beam.Attachment0 = top
		beam.Attachment1 = bottom
		beam.Width0 = 5
		beam.Width1 = 14
		beam.FaceCamera = true
		beam.Segments = 1
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.Color = ColorSequence.new(Color3.fromRGB(190, 235, 255))
		beam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(1, 1) })
		beam.Enabled = false
		beam.Parent = shaftHolder
		shaftTops[index] = top
		shaftBottoms[index] = bottom
		shafts[index] = beam
	end

	-- Snell's window: the sky seen from below squeezed into a bright disc overhead.
	disc = Instance.new("Part")
	disc.Name = "SnellsWindow"
	disc.Shape = Enum.PartType.Cylinder
	disc.Material = Enum.Material.Neon
	disc.Color = Color3.fromRGB(190, 232, 255)
	disc.Transparency = 0.35
	disc.Anchored = true
	disc.CanCollide = false
	disc.CanQuery = false
	disc.CanTouch = false
	disc.CastShadow = false
	disc.Size = Vector3.new(0.2, 10, 10)
	disc.LocalTransparencyModifier = 1
	disc.Parent = Workspace
end

-- The window is part of the mesh surface; Terrain water draws its own.
function UnderwaterFx.setWindow(enabled: boolean)
	windowEnabled = enabled
end

local function placeShafts(x: number, z: number)
	shaftAnchorX = x
	shaftAnchorZ = z
	for index = 1, SHAFT_COUNT do
		local angle = index / SHAFT_COUNT * 2 * math.pi + 0.4
		local radius = SHAFT_RING * (0.55 + 0.45 * ((index * 0.618) % 1))
		local top = Vector3.new(x + radius * math.cos(angle), SEA - 1, z + radius * math.sin(angle))
		shaftTops[index].WorldPosition = top
		shaftBottoms[index].WorldPosition = top + (SHAFT_LEAN - Vector3.yAxis) * SHAFT_LENGTH
	end
end

-- zone: 0 above water, then 1 sunlit, 2 middle, 3 deep (from Look.zone()).
function UnderwaterFx.update(cameraPosition: Vector3, zone: number)
	local below = zone > 0
	if below ~= underwater then
		underwater = below
		snow.Enabled = below
		if not below then
			snow:Clear()
		end
	end
	if below then
		snowPart.CFrame = CFrame.new(cameraPosition)
	end

	local wantedShafts = if zone == 1 then SHAFT_COUNT elseif zone == 2 then SHAFT_COUNT // 2 else 0
	if wantedShafts > 0 then
		if
			math.abs(cameraPosition.X - shaftAnchorX) > SHAFT_REANCHOR
			or math.abs(cameraPosition.Z - shaftAnchorZ) > SHAFT_REANCHOR
		then
			placeShafts(cameraPosition.X, cameraPosition.Z)
		end
	end
	if wantedShafts ~= shownShafts then
		shownShafts = wantedShafts
		for index, beam in shafts do
			beam.Enabled = index <= wantedShafts
		end
	end

	local depth = SEA - cameraPosition.Y
	local showDisc = windowEnabled and below and depth >= WaterConfig.SNELL_WINDOW_MIN_DEPTH
	if showDisc ~= discShown then
		discShown = showDisc
		disc.LocalTransparencyModifier = if showDisc then 0 else 1
	end
	if showDisc then
		local radius = math.min(depth * WaterConfig.SNELL_WINDOW_FACTOR, WaterConfig.SNELL_WINDOW_MAX_RADIUS)
		if math.abs(radius - discRadius) > 0.5 then
			discRadius = radius
			disc.Size = Vector3.new(0.2, radius * 2, radius * 2)
		end
		-- A cylinder's axis is along X: turn it upright.
		disc.CFrame = CFrame.new(cameraPosition.X, DISC_Y, cameraPosition.Z) * CFrame.Angles(0, 0, math.pi / 2)
	end
end

return UnderwaterFx
