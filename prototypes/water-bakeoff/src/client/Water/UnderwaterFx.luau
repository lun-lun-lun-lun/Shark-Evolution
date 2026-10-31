--!strict
-- Spec: wiki/systems/rendering.md (Depth zones) and wiki/systems/water.md (Look)
-- Underwater dressing that the engine animates: marine snow and drifting bubbles in boxes around
-- the camera, sun rays, and the bright Snell's-window disc under the surface.
-- The rays are textured additive Beams hanging from just under the surface along the refracted
-- sun direction. Being parallel, they meet towards the sun in perspective, as real shafts do. A
-- ray that drifts out of range fades out and comes back ahead of the camera, so none pops, and
-- each one's brightness wavers like light through a moving surface. Per frame it costs a few
-- position and brightness writes.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local FxTextures = require(script.Parent.FxTextures)

local SEA = WaterConfig.SEA_LEVEL_Y
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
-- The Snell's-window disc sits this share of the way from the camera up to the surface over it. A
-- disc at a fixed height under the deepest trough ended up just over a camera in a trough of the
-- bigger swell and filled the screen white (2026-10-30).
local DISC_HEIGHT = 0.75

-- Sun rays. Their tops sit RAY_TOP_DEPTH under sea level, where the beam is still transparent, so
-- a passing trough doesn't show the top end.
local RAY_COUNT = 16
local RAY_TOP_DEPTH = 3
local RAY_NEAR = 18
-- Rays go within this angle either side of the camera's heading, inside the view, and move
-- once more than about 115° off it (the cosine RAY_BEHIND below).
local RAY_SPREAD = 0.5
local RAY_BEHIND = 0.42
local RAY_RADIUS = 70
local RAY_FADE_DISTANCE = 20
local RAY_FADE_TIME = 0.5
local RAY_FAST_SPEED = 12
-- Rays closer than RAY_CLEAR to the camera vanish, fading over the next RAY_CLEAR_FADE studs.
local RAY_CLEAR = 3
local RAY_CLEAR_FADE = 9
local RAY_BRIGHTNESS = 2.5
local WATER_INDEX = 1.33
local RAY_TILT = 0.4
-- How bright the rays are in each zone: 1 sunlit, 2 middle, 3 deep.
local RAY_LEVELS = { 1, 0.55, 0 }
local RAY_LEVEL_RATE = 1.5

-- Drifting bubbles rise at a steady 1.2–2.2 studs a second, near real bubbles' 0.2–0.3 m/s, from a box
-- that stays at least BUBBLE_CEILING under the surface, so they fade out before they could reach the air.
local BUBBLE_BOX = Vector3.new(70, 24, 70)
local BUBBLE_CEILING = 14

local snowPart: Part
local snow: ParticleEmitter
local bubblePart: Part
local bubbles: ParticleEmitter
local rayHolder: Part
local rayTops: { Attachment } = {}
local rayBottoms: { Attachment } = {}
local rays: { Beam } = {}
local rayBorn: { number } = {}
local rayLengths: { number } = {}
local rayRate: { number } = {}
local rayPhase: { number } = {}
local rayDirection = -Vector3.yAxis
local rayLevel = 0
local cameraSpeed = 0
local lastCameraPosition = Vector3.zero
local raysOn = false
local random = Random.new(7)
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

-- Sunlight's direction under water: the sun's, bent towards straight down by refraction, then
-- steepened by RAY_TILT. A low afternoon sun leans true rays 44° off vertical, and seen from a
-- camera facing away from the sun, as most of the route does, they shrink to faint smudges; games
-- draw them steeper, and real rays read best that way too (motion brief, 2026-10-30).
local function refractedSun(): Vector3
	local sun = Lighting:GetSunDirection()
	if sun.Y < 0.05 then
		return -Vector3.yAxis
	end
	local x = -sun.X / WATER_INDEX * RAY_TILT
	local z = -sun.Z / WATER_INDEX * RAY_TILT
	return Vector3.new(x, -math.sqrt(math.max(1 - x * x - z * z, 0)), z)
end

-- Hang ray `index` at a random point ahead of the camera.
local function placeRay(index: number, cameraCFrame: CFrame, now: number, fresh: boolean)
	local look = cameraCFrame.LookVector
	local heading = math.atan2(look.Z, look.X)
	local angle = heading + random:NextNumber(-RAY_SPREAD, RAY_SPREAD)
	-- New rays, and any for a slow camera, go anywhere in range, fading in over RAY_FADE_TIME. A fast
	-- camera would pass a moved ray before it faded in, so it gets them at the far edge, where the
	-- distance fade keeps them faint, and they brighten as it closes in.
	local fast = not fresh and cameraSpeed > RAY_FAST_SPEED
	local far = RAY_RADIUS - RAY_FADE_DISTANCE
	local radius = if fast then random:NextNumber(far, RAY_RADIUS - 2) else random:NextNumber(RAY_NEAR, far)
	local position = cameraCFrame.Position
	local top =
		Vector3.new(position.X + radius * math.cos(angle), SEA - RAY_TOP_DEPTH, position.Z + radius * math.sin(angle))
	rayTops[index].WorldPosition = top
	local length = random:NextNumber(60, 130)
	rayLengths[index] = length
	rayBottoms[index].WorldPosition = top + rayDirection * length
	local width = random:NextNumber(3, 9)
	rays[index].Width0 = width
	rays[index].Width1 = width * 1.4
	rayBorn[index] = if fast then now - RAY_FADE_TIME else now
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

	-- Bubbles: a few at a time, rising at a steady speed and swelling a little as they go.
	bubblePart = invisiblePart("BubbleBox", BUBBLE_BOX)
	bubbles = Instance.new("ParticleEmitter")
	bubbles.Texture = FxTextures.FxBubble
	bubbles.Shape = Enum.ParticleEmitterShape.Box
	bubbles.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	bubbles.EmissionDirection = Enum.NormalId.Top
	bubbles.Rate = 10
	bubbles.Lifetime = NumberRange.new(4, 6)
	bubbles.Speed = NumberRange.new(1.2, 2.2)
	bubbles.SpreadAngle = Vector2.new(10, 10)
	bubbles.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.15, 0.1),
		NumberSequenceKeypoint.new(1, 0.35, 0.2),
	})
	bubbles.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.15, 0.15),
		NumberSequenceKeypoint.new(0.75, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	bubbles.Color = ColorSequence.new(Color3.fromRGB(225, 245, 255))
	bubbles.LightEmission = 0.3
	bubbles.LightInfluence = 0.5
	bubbles.LockedToPart = false
	bubbles.Enabled = false
	bubbles.Parent = bubblePart

	-- Sun rays: additive, textured with soft streaks, fading in under the surface and out with depth.
	rayHolder = invisiblePart("SunRays", Vector3.one)
	for index = 1, RAY_COUNT do
		local top = Instance.new("Attachment")
		top.Parent = rayHolder
		local bottom = Instance.new("Attachment")
		bottom.Parent = rayHolder
		local beam = Instance.new("Beam")
		beam.Attachment0 = top
		beam.Attachment1 = bottom
		beam.Texture = FxTextures.FxRay
		beam.TextureMode = Enum.TextureMode.Stretch
		beam.TextureLength = 1
		beam.FaceCamera = true
		-- One segment drew nothing once a ray's lower end passed behind the camera, as rays coming
		-- towards it do; a few segments let the part in front draw (Studio, 2026-10-31).
		beam.Segments = 8
		-- Added light, so Brightness can fade a ray in and out. Added light barely shows on bright
		-- turquoise water, so the texture's core is nearly opaque.
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.Brightness = 0
		beam.Color = ColorSequence.new(Color3.fromRGB(205, 242, 255))
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.12, 0.15),
			NumberSequenceKeypoint.new(0.5, 0.45),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Enabled = false
		beam.Parent = rayHolder
		rayTops[index] = top
		rayBottoms[index] = bottom
		rays[index] = beam
		rayBorn[index] = 0
		rayLengths[index] = 0
		rayRate[index] = random:NextNumber(0.6, 1.6)
		rayPhase[index] = random:NextNumber(0, 2 * math.pi)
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

local function setRays(on: boolean, cameraCFrame: CFrame, now: number)
	raysOn = on
	if on then
		rayDirection = refractedSun()
		for index = 1, RAY_COUNT do
			placeRay(index, cameraCFrame, now, true)
		end
	end
	for _, beam in rays do
		beam.Enabled = on
	end
end

local function updateRays(cameraCFrame: CFrame, now: number)
	local position = cameraCFrame.Position
	local look = cameraCFrame.LookVector
	local flat = math.sqrt(look.X * look.X + look.Z * look.Z)
	local lookX = if flat > 1e-3 then look.X / flat else 0
	local lookZ = if flat > 1e-3 then look.Z / flat else 0
	for index = 1, RAY_COUNT do
		local top = rayTops[index].WorldPosition
		local dx = top.X - position.X
		local dz = top.Z - position.Z
		local distance = math.sqrt(dx * dx + dz * dz)
		-- Out of range, or well behind the camera where nobody sees it go: move it ahead.
		local behind = flat > 1e-3 and (dx * lookX + dz * lookZ) < -RAY_BEHIND * distance
		if distance > RAY_RADIUS or behind then
			placeRay(index, cameraCFrame, now, false)
			distance = RAY_RADIUS - RAY_FADE_DISTANCE
		end
		local fadeIn = math.min((now - rayBorn[index]) / RAY_FADE_TIME, 1)
		local fadeOut = math.clamp((RAY_RADIUS - distance) / RAY_FADE_DISTANCE, 0, 1)
		-- A ray right by the camera would fill the screen: fade it by the distance to its axis.
		local along = math.clamp((position - top):Dot(rayDirection), 0, rayLengths[index])
		local nearest = (position - (top + rayDirection * along)).Magnitude
		fadeOut *= math.clamp((nearest - RAY_CLEAR) / RAY_CLEAR_FADE, 0, 1)
		local waver = 0.65 + 0.35 * math.sin(now * rayRate[index] + rayPhase[index])
		rays[index].Brightness = RAY_BRIGHTNESS * rayLevel * fadeIn * fadeOut * waver
	end
end

-- zone: 0 above water, then 1 sunlit, 2 middle, 3 deep (from Look.zone()).
-- surfaceY is the drawn surface's height over the camera.
function UnderwaterFx.update(cameraCFrame: CFrame, zone: number, dt: number, now: number, surfaceY: number)
	local cameraPosition = cameraCFrame.Position
	cameraSpeed = (cameraPosition - lastCameraPosition).Magnitude / math.max(dt, 1e-3)
	lastCameraPosition = cameraPosition
	local below = zone > 0
	if below ~= underwater then
		underwater = below
		snow.Enabled = below
		bubbles.Enabled = below
		if not below then
			snow:Clear()
			bubbles:Clear()
		end
	end
	if below then
		snowPart.CFrame = CFrame.new(cameraPosition)
		local top = math.min(cameraPosition.Y + 8, SEA - BUBBLE_CEILING)
		bubblePart.CFrame = CFrame.new(cameraPosition.X, top - BUBBLE_BOX.Y * 0.5, cameraPosition.Z)
	end

	-- The rays brighten and dim with the zone; crossing the surface switches them at once.
	local target = if below then RAY_LEVELS[zone] else 0
	if not below then
		rayLevel = 0
	elseif rayLevel < target then
		rayLevel = math.min(rayLevel + RAY_LEVEL_RATE * dt, target)
	elseif rayLevel > target then
		rayLevel = math.max(rayLevel - RAY_LEVEL_RATE * dt, target)
	end
	local wantRays = rayLevel > 0 or target > 0
	if wantRays ~= raysOn then
		setRays(wantRays, cameraCFrame, now)
	end
	if raysOn then
		updateRays(cameraCFrame, now)
	end

	local depth = surfaceY - cameraPosition.Y
	local showDisc = windowEnabled and below and depth >= WaterConfig.SNELL_WINDOW_MIN_DEPTH
	if showDisc ~= discShown then
		discShown = showDisc
		disc.LocalTransparencyModifier = if showDisc then 0 else 1
	end
	if showDisc then
		-- The window spans the same cone, depth × SNELL_WINDOW_FACTOR at the surface, at any height.
		local rise = depth * DISC_HEIGHT
		local radius = math.min(rise * WaterConfig.SNELL_WINDOW_FACTOR, WaterConfig.SNELL_WINDOW_MAX_RADIUS)
		if math.abs(radius - discRadius) > 0.5 then
			discRadius = radius
			disc.Size = Vector3.new(0.2, radius * 2, radius * 2)
		end
		-- A cylinder's axis is along X: turn it upright.
		disc.CFrame = CFrame.new(cameraPosition.X, cameraPosition.Y + rise, cameraPosition.Z)
			* CFrame.Angles(0, 0, math.pi / 2)
	end
end

return UnderwaterFx
