--!strict
-- Spec: wiki/systems/rendering.md (Depth zones) and wiki/systems/water.md (Look)
-- Underwater dressing that the engine animates: marine snow and drifting bubbles in boxes around
-- the camera (the bubbles' leads it as it moves), sun rays, Snell's window (the bright disc of sky
-- overhead) and the sun's glow.
-- The rays follow real ones and Subnautica's shallows (2026-10-31): curtains of thin, soft shafts
-- hanging from just under the drawn surface along the sunlight's refracted direction, so in
-- perspective they meet at the sun's glow above and at the point opposite it below. They fade
-- with depth and distance, and are far brighter seen
-- towards the sun, as water scatters light mostly forwards. They stay put in the world, wrapping
-- round the camera only where they're faded out, so none pops in when the camera turns, and however
-- fast the camera moves each changes brightness at a limited rate. Each frame
-- updates a fifth of the rays, with a top position and a brightness each, and moves the sun's glow.
-- The parts that follow the camera move together in one BulkMoveTo.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local FxTextures = require(script.Parent.FxTextures)
local Look = require(script.Parent.Look)
local Surface = require(script.Parent.Surface)

local SEA = WaterConfig.SEA_LEVEL_Y
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
-- Snell's window is a flat Beam, textured as a bright disc with a wavy edge and added as light, a
-- share DISC_HEIGHT of the way from the camera up to the surface over it, sized to the window's
-- cone. A disc at a fixed height under the deepest trough ended up just over a camera in a trough
-- of the bigger swell and filled the screen white (2026-10-30), and the opaque neon disc it
-- replaced showed as a hard white ellipse and hid the sun (2026-10-31).
local DISC_HEIGHT = 0.75
local DISC_BRIGHTNESS = 0.6
-- The window dims with depth as the water takes up the light: by e every DISC_FALLOFF studs, to
-- about a quarter at the deep cruise's 110 studs.
local DISC_FALLOFF = 80
-- The sun seen from under water, which the opaque underside hides: a glow facing the camera,
-- SUN_UNDER studs under the drawn surface where the sunlight's refracted direction from the camera
-- meets it, SUN_ANGLE across, dimming with depth like the window.
local SUN_ANGLE = math.rad(20)
local SUN_UNDER = 1.5
local SUN_BRIGHTNESS = 2.5

-- Sun rays: a jittered RAY_GRID × RAY_GRID grid of them over a square RAY_SPAN studs either side of
-- the camera, measured where each ray crosses the camera's depth. One that leaves the square wraps
-- to its far side.
local RAY_GRID = WaterConfig.RAY_GRID
local RAY_COUNT = RAY_GRID * RAY_GRID
local RAY_SPAN = WaterConfig.RAY_SPAN
-- Rays fade out between these horizontal distances from the camera, so they're gone before they wrap.
local RAY_FADE_START = WaterConfig.RAY_FADE_START
local RAY_FADE_END = WaterConfig.RAY_FADE_END
-- A ray whose line passes within half its width plus RAY_CLEAR of the camera vanishes, fading over
-- the next RAY_CLEAR_FADE studs, so the camera never swims through a slab of light or sees one end-on.
local RAY_CLEAR = WaterConfig.RAY_CLEAR
local RAY_CLEAR_FADE = WaterConfig.RAY_CLEAR_FADE
-- Tops hang RAY_TOP_GAP under the drawn surface and follow it, one RAY_SLICES-th of the rays each frame,
-- swaying up to RAY_SWAY studs across the sunlight. Their far ends stay put, so the swell and the
-- sway tilt them a little, as passing waves do real ones.
local RAY_TOP_GAP = 0.6
local RAY_SLICES = WaterConfig.RAY_SLICES
-- How many frames it takes to go round every ray: RAY_SLICES, or twice that at water tier 0 (UnderwaterFx.setTier).
local raySlices = RAY_SLICES
-- At water tier 0 every other ray stays dark: half the see-through shafts for a weak phone to draw over the sea.
local rayEvery = 1
local RAY_SWAY = 1.2
local RAY_BRIGHTNESS = WaterConfig.RAY_BRIGHTNESS
-- At most this much brightness a second, so a ray never comes on faster than RAY_FADE_TIME.
local RAY_SLEW = RAY_BRIGHTNESS / WaterConfig.RAY_FADE_TIME
-- Dimmer than this a ray is switched off, which saves drawing it.
local RAY_OFF = 0.02
-- Forward scattering: a ray seen towards the sun is at full brightness, one seen across the sunlight
-- about a third, and one seen away from the sun RAY_AWAY. Judged by the view to a point RAY_LOOK
-- studs down the ray, near its brightest.
local RAY_AWAY = 0.15
local RAY_LOOK = 8
-- How bright the rays are in each zone: 1 sunlit, 2 middle, 3 deep.
local RAY_LEVELS = { 1, 0.55, 0 }
local RAY_LEVEL_RATE = 1.5
-- Seconds between checks that the sun hasn't moved.
local RAY_SUN_CHECK = 1
-- Fading in over the first tenth, a few studs under the surface where the waves bring the light
-- to a focus, then out with depth. Sampled once a segment, at each tenth; the texture softens the
-- very ends. A ray that started at full strength showed a crisp end (2026-10-31).
local RAY_FADE_ALONG = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.1, 0.32),
	NumberSequenceKeypoint.new(0.2, 0.4),
	NumberSequenceKeypoint.new(0.4, 0.6),
	NumberSequenceKeypoint.new(0.6, 0.78),
	NumberSequenceKeypoint.new(0.8, 0.92),
	NumberSequenceKeypoint.new(1, 1),
})
-- Whiter near the surface, bluer deeper down, as water takes the red out of sunlight first.
local RAY_COLOURS = ColorSequence.new(Color3.fromRGB(225, 248, 255), Color3.fromRGB(140, 215, 255))

-- Drifting bubbles rise at a steady speed, the bigger the faster (0.9 to 2.3 studs a second, near real bubbles'
-- 0.2–0.3 m/s), from a box that stays at least BUBBLE_CEILING under the surface, so they fade out before they could
-- reach the air. Each comes from one of WaterConfig.BUBBLE_BANDS, an emitter each, picked by its share.
local BUBBLE_BOX = WaterConfig.BUBBLE_BOX
local BUBBLE_CEILING = WaterConfig.BUBBLE_CEILING
local BUBBLE_REST_LIFE = NumberRange.new(WaterConfig.BUBBLE_REST_LIFE[1], WaterConfig.BUBBLE_REST_LIFE[2])
local BUBBLE_SWIM_LIFE = NumberRange.new(WaterConfig.BUBBLE_SWIM_LIFE[1], WaterConfig.BUBBLE_SWIM_LIFE[2])
-- Back to the resting bubbles below this share of BUBBLE_SWIM_SPEED, so they don't switch to and fro.
local BUBBLE_REST_SHARE = 0.6
-- The snow and bubble boxes follow the camera in steps of BOX_STEP studs rather than every frame:
-- their flakes and bubbles spawn anywhere in a box 44–60 studs across, so a step shifts where they
-- spawn by at most 9% of it, and moving a part costs about 5 µs (Studio, 2026-10-31).
local BOX_STEP = 4
-- The camera's velocity, for the bubble box's lead, is smoothed over this many seconds.
local LEAD_SMOOTHING = 0.25
local BUBBLE_BATCH = WaterConfig.BUBBLE_BATCH

local snowPart: Part
local snow: ParticleEmitter
local snowAt = Vector3.new(math.huge, 0, 0)
local bubbleAt = Vector3.new(math.huge, 0, 0)
local moveParts: { BasePart } = table.create(4)
local moveCFrames: { CFrame } = table.create(4)
local bubblePart: Part
local bubbleBands: { ParticleEmitter } = {}
-- Each band's chance, smallest first, summed to 1.
local BAND_ODDS: { number } = {}
do
	local total = 0
	for k, band in WaterConfig.BUBBLE_BANDS do
		total += band.share
		BAND_ODDS[k] = total
	end
	for k in BAND_ODDS do
		BAND_ODDS[k] /= total
	end
end
local bandRandom = Random.new()
local bubblesSwimming = false
local bubbleRate = WaterConfig.BUBBLE_REST_RATE
-- Bubbles owed since the last batch.
local bubbleDue = 0
local fillBubbles = false
local lastCamera = Vector3.zero
local cameraVelocity = Vector3.zero
local rayHolder: Part
local rayTops: { Attachment } = {}
local rayBottoms: { Attachment } = {}
local rays: { Beam } = {}
-- Where each ray meets the surface, before its sway.
local rayX: { number } = {}
local rayZ: { number } = {}
local rayLength: { number } = {}
-- Half a ray's width halfway down it.
local rayHalfWidth: { number } = {}
local rayGain: { number } = {}
local rayRate: { number } = {}
local rayPhase: { number } = {}
local raySwayRate: { number } = {}
local raySwayPhase: { number } = {}
-- The Brightness last written, 0 while the ray is disabled.
local rayShown: { number } = {}
local rayDirection = -Vector3.yAxis
-- Across the sunlight, level: the way the rays sway.
local raySideX = 1
local raySideZ = 0
local raySun = 1
local raySunChecked = -math.huge
local raySlice = 0
local rehangAll = true
local rayLevel = 0
local raysOn = false
local random = Random.new(7)
local discPart: Part
local discEnds: { Attachment } = {}
local disc: Beam
local discShown = false
local discRadius = 0
local discLevel = -1
local sunPart: Part
local sunEnds: { Attachment } = {}
local sunGlow: Beam
local sunWidth = 0
local sunShown = 0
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

local function setDirection(direction: Vector3)
	rayDirection = direction
	local flat = math.sqrt(direction.X * direction.X + direction.Z * direction.Z)
	if flat > 1e-3 then
		raySideX = -direction.Z / flat
		raySideZ = direction.X / flat
	else
		raySideX = 1
		raySideZ = 0
	end
end

-- 0 to 1 over x from 0 to 1, flat at both ends, so a fade has no visible start or stop.
local function ease(x: number): number
	if x <= 0 then
		return 0
	elseif x >= 1 then
		return 1
	end
	return x * x * (3 - 2 * x)
end

-- Hang ray `index` from just under the drawn surface, swayed; `whole` also places its far end.
local function hangRay(index: number, now: number, whole: boolean)
	local sway = RAY_SWAY * math.sin(now * raySwayRate[index] + raySwayPhase[index])
	local x = rayX[index] + raySideX * sway
	local z = rayZ[index] + raySideZ * sway
	rayTops[index].WorldPosition = Vector3.new(x, Surface.drawnHeight(x, z, now) - RAY_TOP_GAP, z)
	if whole then
		rayBottoms[index].WorldPosition = Vector3.new(rayX[index], SEA - RAY_TOP_GAP, rayZ[index])
			+ rayDirection * rayLength[index]
	end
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

	-- Bubbles: a few at a time, rising at a steady speed and swelling a little as they go. They come from Emit
	-- rather than Rate, whose particles don't draw at the lowest graphics levels (Studio, 2026-11-03).
	-- Big enough from the start to see from across the box: from 0.15 studs, a new one was under 3 pixels wide past
	-- about 15 studs away, so a burst seemed to take 1.5 s to arrive (Studio, 2026-11-05).
	-- Of many sizes, each wobbling as it rises (2026-11-12, after a video the user sent of bold, wobbling bubbles):
	-- squeezed one way and then the other, less each time. Since 2026-11-14 in bands, each its own emitter, from specks
	-- to 3 studs across, and on the swim effects' flipbook, a lumpy bubble changing shape (WaterConfig.BUBBLE_BANDS).
	bubblePart = invisiblePart("BubbleBox", BUBBLE_BOX)
	for index, band in WaterConfig.BUBBLE_BANDS do
		local emitter = Instance.new("ParticleEmitter")
		emitter.Name = "Bubbles" .. index
		emitter.Texture = WaterConfig.BUBBLE_FLIP
		emitter.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8
		emitter.FlipbookMode = Enum.ParticleFlipbookMode.Loop
		emitter.FlipbookStartRandom = true
		emitter.FlipbookFramerate = NumberRange.new(band.fps[1], band.fps[2])
		emitter.Shape = Enum.ParticleEmitterShape.Box
		emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		emitter.EmissionDirection = Enum.NormalId.Top
		emitter.Rate = 0
		emitter.Lifetime = NumberRange.new(BUBBLE_REST_LIFE.Min * band.life, BUBBLE_REST_LIFE.Max * band.life)
		emitter.Speed = NumberRange.new(band.rise[1], band.rise[2])
		emitter.SpreadAngle = Vector2.new(10, 10)
		local size, vary = band.size, band.vary
		emitter.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, size[1], size[1] * vary),
			NumberSequenceKeypoint.new(0.3, size[2], size[2] * vary),
			NumberSequenceKeypoint.new(1, size[3], size[3] * vary),
		})
		local w = band.wobble
		emitter.Squash = NumberSequence.new({
			NumberSequenceKeypoint.new(0, w),
			NumberSequenceKeypoint.new(0.2, -w * 0.9),
			NumberSequenceKeypoint.new(0.42, w * 0.73),
			NumberSequenceKeypoint.new(0.66, -w * 0.55),
			NumberSequenceKeypoint.new(1, 0),
		})
		-- Turned only a little, so the flipbook's light stays up and to the left, as the sun's is.
		emitter.Rotation = NumberRange.new(-25, 25)
		emitter.RotSpeed = NumberRange.new(-20, 20)
		emitter.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.05, 0.15),
			NumberSequenceKeypoint.new(0.75, 0.25),
			NumberSequenceKeypoint.new(1, 1),
		})
		emitter.Color = ColorSequence.new(Color3.fromRGB(225, 245, 255))
		emitter.LightEmission = 0.45
		emitter.LightInfluence = 0.35
		emitter.Brightness = 2.4
		emitter.LockedToPart = false
		emitter.Enabled = false
		emitter.Parent = bubblePart
		bubbleBands[index] = emitter
	end

	-- Sun rays: additive, each textured as a curtain of thin shafts.
	rayHolder = invisiblePart("SunRays", Vector3.one)
	local cell = 2 * RAY_SPAN / RAY_GRID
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
		-- A Beam scrolls its texture along itself by default, which slid dark bands down every ray
		-- and broke up the window's disc (Studio, 2026-10-31). Light shafts don't flow.
		beam.TextureSpeed = 0
		beam.FaceCamera = true
		-- One segment drew nothing once a ray's lower end passed behind the camera (Studio,
		-- 2026-10-31); more segments also sample the fade along the ray more finely.
		beam.Segments = 10
		-- Added light, so Brightness fades a ray in and out.
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.Brightness = 0
		beam.Color = RAY_COLOURS
		beam.Transparency = RAY_FADE_ALONG
		local width = random:NextNumber(6, 14)
		beam.Width0 = width
		beam.Width1 = width * 1.5
		beam.Enabled = false
		beam.Parent = rayHolder
		rayTops[index] = top
		rayBottoms[index] = bottom
		rays[index] = beam
		-- A jittered grid spreads the rays evenly without lining them up.
		rayX[index] = -RAY_SPAN + ((index - 1) % RAY_GRID + random:NextNumber(0.1, 0.9)) * cell
		rayZ[index] = -RAY_SPAN + ((index - 1) // RAY_GRID + random:NextNumber(0.1, 0.9)) * cell
		rayLength[index] = random:NextNumber(60, 110)
		rayHalfWidth[index] = width * 0.625
		rayGain[index] = random:NextNumber(0.6, 1)
		rayRate[index] = random:NextNumber(0.5, 1.4)
		rayPhase[index] = random:NextNumber(0, 2 * math.pi)
		raySwayRate[index] = random:NextNumber(0.25, 0.6)
		raySwayPhase[index] = random:NextNumber(0, 2 * math.pi)
		rayShown[index] = 0
	end

	-- Snell's window: the sky seen from below squeezed into a bright disc overhead. A Beam that
	-- doesn't face the camera spreads its width along its attachments' secondary axis (Studio,
	-- 2026-10-31), so turning that axis level lays the beam flat.
	discPart = invisiblePart("SnellsWindow", Vector3.one)
	for index = 1, 2 do
		local attachment = Instance.new("Attachment")
		attachment.Orientation = Vector3.new(90, 0, 0)
		attachment.Parent = discPart
		discEnds[index] = attachment
	end
	disc = Instance.new("Beam")
	disc.Attachment0 = discEnds[1]
	disc.Attachment1 = discEnds[2]
	disc.Texture = FxTextures.FxWindow
	disc.TextureMode = Enum.TextureMode.Stretch
	disc.TextureLength = 1
	disc.TextureSpeed = 0
	disc.FaceCamera = false
	disc.Segments = 6
	disc.LightEmission = 1
	disc.LightInfluence = 0
	disc.Brightness = 0
	disc.Color = ColorSequence.new(Color3.fromRGB(215, 242, 255))
	disc.Enabled = false
	disc.Parent = discPart

	-- The sun: a square Beam facing the camera, textured round.
	sunPart = invisiblePart("UnderwaterSun", Vector3.one)
	for index = 1, 2 do
		local attachment = Instance.new("Attachment")
		attachment.Parent = sunPart
		sunEnds[index] = attachment
	end
	sunGlow = Instance.new("Beam")
	sunGlow.Attachment0 = sunEnds[1]
	sunGlow.Attachment1 = sunEnds[2]
	sunGlow.Texture = FxTextures.FxGlow
	sunGlow.TextureMode = Enum.TextureMode.Stretch
	sunGlow.TextureLength = 1
	sunGlow.TextureSpeed = 0
	sunGlow.FaceCamera = true
	sunGlow.Segments = 1
	sunGlow.LightEmission = 1
	sunGlow.LightInfluence = 0
	sunGlow.Brightness = 0
	sunGlow.Color = ColorSequence.new(Color3.fromRGB(255, 250, 232))
	sunGlow.Enabled = false
	sunGlow.Parent = sunPart
end

-- The window and the sun's glow are part of the mesh surface, whose underside hides the sky;
-- Terrain water draws its own, and with no surface the engine's sun shows.
-- The water tier (0 to 2): at tier 0 the rays are gone round half as often, each catching up for the frames it sat
-- out, and every other one stays dark.
function UnderwaterFx.setTier(tier: number)
	raySlices = if tier <= 0 then 2 * RAY_SLICES else RAY_SLICES
	rayEvery = if tier <= 0 then 2 else 1
	raySlice = 0
end

function UnderwaterFx.setWindow(enabled: boolean)
	windowEnabled = enabled
end

local function setRays(on: boolean)
	raysOn = on
	rehangAll = on
	if not on then
		for index = 1, RAY_COUNT do
			rays[index].Enabled = false
			rayShown[index] = 0
		end
	end
end

local function updateRays(cameraPosition: Vector3, now: number, dt: number)
	local cameraX = cameraPosition.X
	local cameraY = cameraPosition.Y
	local cameraZ = cameraPosition.Z
	local dirX = rayDirection.X
	local dirY = rayDirection.Y
	local dirZ = rayDirection.Z
	-- How far along a ray, from the surface, it reaches the camera's depth.
	local reach = (SEA - cameraY) / math.max(-dirY, 0.2)
	local level = RAY_BRIGHTNESS * rayLevel * raySun
	-- One raySlices-th of the rays a frame, or all of them after a change.
	raySlice = raySlice % raySlices + 1
	local first = if rehangAll then 1 else raySlice
	local step = if rehangAll then 1 else raySlices
	-- How far a ray's brightness may move, since it was last updated `step` frames ago.
	local slew = RAY_SLEW * dt * step
	for index = first, RAY_COUNT, step do
		local x = rayX[index]
		local z = rayZ[index]
		local relX = x + dirX * reach - cameraX
		local relZ = z + dirZ * reach - cameraZ
		local moved = rehangAll
		if relX > RAY_SPAN or relX < -RAY_SPAN then
			local wrapped = (relX + RAY_SPAN) % (2 * RAY_SPAN) - RAY_SPAN
			x += wrapped - relX
			rayX[index] = x
			relX = wrapped
			moved = true
		end
		if relZ > RAY_SPAN or relZ < -RAY_SPAN then
			local wrapped = (relZ + RAY_SPAN) % (2 * RAY_SPAN) - RAY_SPAN
			z += wrapped - relZ
			rayZ[index] = z
			relZ = wrapped
			moved = true
		end

		local brightness = 0
		local distance = math.sqrt(relX * relX + relZ * relZ)
		if level > 0 and distance < RAY_FADE_END and index % rayEvery == 0 then
			local fade = ease((RAY_FADE_END - distance) / (RAY_FADE_END - RAY_FADE_START))
			-- Clear of the camera: its distance from the ray's line.
			local topY = SEA - RAY_TOP_GAP
			local wx = cameraX - x
			local wy = cameraY - topY
			local wz = cameraZ - z
			local along = wx * dirX + wy * dirY + wz * dirZ
			local px = wx - along * dirX
			local py = wy - along * dirY
			local pz = wz - along * dirZ
			local clear = math.sqrt(px * px + py * py + pz * pz) - rayHalfWidth[index] - RAY_CLEAR
			fade *= ease(clear / RAY_CLEAR_FADE)
			if fade > 0 then
				-- Forward scattering: how nearly the view to the ray looks towards the sun.
				local vx = x + dirX * RAY_LOOK - cameraX
				local vy = topY + dirY * RAY_LOOK - cameraY
				local vz = z + dirZ * RAY_LOOK - cameraZ
				local length = math.sqrt(vx * vx + vy * vy + vz * vz)
				local towards = if length > 1e-3 then -(vx * dirX + vy * dirY + vz * dirZ) / length else 0
				local half = (1 + towards) * 0.5
				local scatter = RAY_AWAY + (1 - RAY_AWAY) * half * half
				local flicker = 0.8 + 0.2 * math.sin(now * rayRate[index] + rayPhase[index])
				brightness = level * rayGain[index] * fade * scatter * flicker
			end
		end
		local shown = rayShown[index]
		-- Hung from the surface only if it shows, is about to, or has moved: a dark ray's top can wait where it is (its
		-- place under the swell costs a wave's height and an engine call, for nothing anyone sees).
		if moved or brightness > 0 or shown > 0 then
			hangRay(index, now, moved)
		end
		-- A ray that just wrapped or was rehung is somewhere new: it starts from nothing there.
		if moved and shown > 0 then
			rays[index].Enabled = false
			rayShown[index] = 0
			shown = 0
		end
		local toward = shown + math.clamp(brightness - shown, -slew, slew)
		if toward < RAY_OFF then
			if shown > 0 then
				rays[index].Enabled = false
				rayShown[index] = 0
			end
		elseif math.abs(toward - shown) > 0.003 then
			if shown == 0 then
				rays[index].Enabled = true
			end
			rays[index].Brightness = toward
			rayShown[index] = toward
		end
	end
	rehangAll = false
end

-- Lets `count` bubbles go, each from a band picked by its chance.
local function emitBubbles(count: number)
	for _ = 1, count do
		local roll = bandRandom:NextNumber()
		local pick = #BAND_ODDS
		for k, odds in BAND_ODDS do
			if roll <= odds then
				pick = k
				break
			end
		end
		bubbleBands[pick]:Emit(1)
	end
end

-- How far ahead of the camera the bubble box should centre: a moving camera soon outruns what it lets out behind
-- it. Bubbles come faster and shorter-lived while it moves, since left-behind ones show nothing.
local function bubbleLead(cameraPosition: Vector3, dt: number): Vector3
	local moved = cameraPosition - lastCamera
	lastCamera = cameraPosition
	if moved.Magnitude > WaterConfig.BUBBLE_JUMP then
		cameraVelocity = Vector3.zero
		fillBubbles = true
	elseif dt > 0 then
		cameraVelocity += (moved / dt - cameraVelocity) * math.min(dt / LEAD_SMOOTHING, 1)
	end
	local speed = cameraVelocity.Magnitude
	local swimSpeed = WaterConfig.BUBBLE_SWIM_SPEED
	local swimming = speed > (if bubblesSwimming then swimSpeed * BUBBLE_REST_SHARE else swimSpeed)
	if swimming ~= bubblesSwimming then
		bubblesSwimming = swimming
		bubbleRate = if swimming then WaterConfig.BUBBLE_SWIM_RATE else WaterConfig.BUBBLE_REST_RATE
		local lives = if swimming then BUBBLE_SWIM_LIFE else BUBBLE_REST_LIFE
		for index, band in WaterConfig.BUBBLE_BANDS do
			bubbleBands[index].Lifetime = NumberRange.new(lives.Min * band.life, lives.Max * band.life)
		end
	end
	local reach = speed * WaterConfig.BUBBLE_LEAD_TIME
	if reach > WaterConfig.BUBBLE_LEAD_MAX then
		return cameraVelocity * (WaterConfig.BUBBLE_LEAD_MAX / speed)
	end
	return cameraVelocity * WaterConfig.BUBBLE_LEAD_TIME
end

-- zone: 0 above water, then 1 sunlit, 2 middle, 3 deep (from Look.zone()).
-- surfaceY is the drawn surface's height over the camera.
function UnderwaterFx.update(cameraCFrame: CFrame, zone: number, dt: number, now: number, surfaceY: number)
	local cameraPosition = cameraCFrame.Position
	local below = zone > 0
	if below ~= underwater then
		underwater = below
		snow.Enabled = below
		for _, emitter in bubbleBands do
			emitter.Enabled = below
		end
		if below then
			fillBubbles = true
		else
			snow:Clear()
			for _, emitter in bubbleBands do
				emitter:Clear()
			end
		end
	end
	table.clear(moveParts)
	table.clear(moveCFrames)
	if below then
		local snowPosition = Vector3.new(
			math.round(cameraPosition.X / BOX_STEP) * BOX_STEP,
			math.round(cameraPosition.Y / BOX_STEP) * BOX_STEP,
			math.round(cameraPosition.Z / BOX_STEP) * BOX_STEP
		)
		if snowPosition ~= snowAt then
			snowAt = snowPosition
			table.insert(moveParts, snowPart)
			table.insert(moveCFrames, CFrame.new(snowPosition))
		end
		local lead = bubbleLead(cameraPosition, dt)
		local boxX = math.round((cameraPosition.X + lead.X) / BOX_STEP) * BOX_STEP
		local boxY = math.round((cameraPosition.Y + lead.Y) / BOX_STEP) * BOX_STEP
		local boxZ = math.round((cameraPosition.Z + lead.Z) / BOX_STEP) * BOX_STEP
		local top = math.min(boxY + 8, SEA - BUBBLE_CEILING)
		local bubblePosition = Vector3.new(boxX, top - BUBBLE_BOX.Y * 0.5, boxZ)
		if bubblePosition ~= bubbleAt then
			bubbleAt = bubblePosition
			table.insert(moveParts, bubblePart)
			table.insert(moveCFrames, CFrame.new(bubblePosition))
		end
	else
		lastCamera = cameraPosition
	end

	if now - raySunChecked >= RAY_SUN_CHECK then
		raySunChecked = now
		local direction, sun = Look.sunlight()
		raySun = sun
		Surface.setFrameOpaque(sun > 0)
		if (direction - rayDirection).Magnitude > 1e-3 then
			setDirection(direction)
			rehangAll = true
		end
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
		setRays(wantRays)
	end
	if raysOn then
		updateRays(cameraPosition, now, dt)
	end

	-- The window fades in over the 6 studs below SNELL_WINDOW_MIN_DEPTH and dims with depth.
	local depth = surfaceY - cameraPosition.Y
	local level = 0
	if windowEnabled and below then
		local fade = math.clamp((depth - WaterConfig.SNELL_WINDOW_MIN_DEPTH) / 6, 0, 1)
		level = math.round(DISC_BRIGHTNESS * math.exp(-depth / DISC_FALLOFF) * fade * 100) / 100
	end
	local showDisc = level > 0
	if showDisc ~= discShown then
		discShown = showDisc
		disc.Enabled = showDisc
	end
	if level ~= discLevel then
		discLevel = level
		disc.Brightness = level
	end
	if showDisc then
		-- The window spans the same cone, depth × SNELL_WINDOW_FACTOR at the surface, at any height.
		local rise = depth * DISC_HEIGHT
		local radius = math.min(rise * WaterConfig.SNELL_WINDOW_FACTOR, WaterConfig.SNELL_WINDOW_MAX_RADIUS)
		if math.abs(radius - discRadius) > 0.5 then
			discRadius = radius
			discEnds[1].Position = Vector3.new(-radius, 0, 0)
			discEnds[2].Position = Vector3.new(radius, 0, 0)
			disc.Width0 = radius * 2
			disc.Width1 = radius * 2
		end
		table.insert(moveParts, discPart)
		table.insert(moveCFrames, CFrame.new(cameraPosition.X, cameraPosition.Y + rise, cameraPosition.Z))
	end

	-- The sun, along the sunlight's way back up from the camera, under the surface over that point.
	local sunBrightness = 0
	if windowEnabled and below and raySun > 0 then
		local upX = -rayDirection.X
		local upY = -rayDirection.Y
		local upZ = -rayDirection.Z
		local reach = (surfaceY - SUN_UNDER - cameraPosition.Y) / upY
		if reach > 1 then
			local height = Surface.drawnHeight(cameraPosition.X + upX * reach, cameraPosition.Z + upZ * reach, now)
			reach = (height - SUN_UNDER - cameraPosition.Y) / upY
		end
		if reach > 1 then
			-- The ends sit either side of the centre along the camera's right, so the beam is square.
			local centre = cameraPosition + Vector3.new(upX, upY, upZ) * reach
			table.insert(moveParts, sunPart)
			table.insert(moveCFrames, CFrame.fromMatrix(centre, cameraCFrame.RightVector, cameraCFrame.UpVector))
			local width = 2 * reach * math.tan(SUN_ANGLE / 2)
			if math.abs(width - sunWidth) > 0.05 * sunWidth then
				sunWidth = width
				sunEnds[1].Position = Vector3.new(-width / 2, 0, 0)
				sunEnds[2].Position = Vector3.new(width / 2, 0, 0)
				sunGlow.Width0 = width
				sunGlow.Width1 = width
			end
			sunBrightness = math.round(SUN_BRIGHTNESS * raySun * math.exp(-depth / DISC_FALLOFF) * 100) / 100
		end
	end
	if sunBrightness ~= sunShown then
		if sunShown == 0 or sunBrightness == 0 then
			sunGlow.Enabled = sunBrightness > 0
		end
		sunShown = sunBrightness
		sunGlow.Brightness = sunBrightness
	end
	if #moveParts > 0 then
		Workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	-- After the box has moved, so these land where the camera now is.
	if fillBubbles then
		-- Where the camera has just arrived, rather than building up over their lifetimes.
		fillBubbles = false
		bubbleDue = 0
		for _, emitter in bubbleBands do
			emitter:Clear()
		end
		emitBubbles(WaterConfig.BUBBLE_FILL)
	elseif below then
		bubbleDue += bubbleRate * dt
		local due = bubbleDue // BUBBLE_BATCH * BUBBLE_BATCH
		if due > 0 then
			bubbleDue -= due
			emitBubbles(due)
		end
	end
end

return UnderwaterFx
