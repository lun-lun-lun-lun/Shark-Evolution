--!strict
-- Spec: wiki/systems/water.md (Splashes and wakes)
-- Detects sharks crossing the drawn surface at probes along each body, from positions the client
-- already has, and plays pooled particle bursts shaped after real footage: a skirt of streaky spray
-- sheets with droplets and mist thrown up, a ring of lace and lingering foam left on the water
-- (Foam, which rides the swell), and bubbles dragged under. Wakes follow footage too: at cruising
-- speed a fin leaves a V of light-catching ridges with no foam; fast, the wake turns white, with a
-- foam strip, foam patches that age from churn to lace, and spray off the bow. Underwater, fast
-- sharks trail bubbles. No remote events.
-- A splash is as big as the shark is heavy, and goes as it hits the water: a clean dive slides in
-- through one small hole, trails bubbles down and throws up a jet once the tail is in; a belly flop
-- slaps the whole body down with a wide, low burst all along it. Big ones heave the swell mesh
-- (Ripples). Wakes grow with the shark too: widths and foam with its weight, the depth it leaves
-- one from and its spacing along the path with its length, and its speeds as shark-movement's do.
-- The ring and the wake's foam patches, which are short-lived, are given the surface's vertical
-- speed and acceleration where they land, so they ride the swell for the few seconds they last.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local Droplets = require(script.Parent.Droplets)
local Foam = require(script.Parent.Foam)
local OceanTiles = require(script.Parent.OceanTiles)
local FxTextures = require(script.Parent.FxTextures)
local Ripples = require(script.Parent.Ripples)
local Surface = require(script.Parent.Surface)

local CHECK_INTERVAL = 1 / WaterConfig.SPLASH_CHECK_HZ
local PROBES = WaterConfig.SPLASH_PROBES
local PROBE_SHARE = 1 / #PROBES
local FOAM_SPACING = WaterConfig.WAKE_FOAM_SPACING
local FOAM_SPEED = WaterConfig.WAKE_FOAM_SPEED
local REFERENCE = WaterConfig.SPLASH_REFERENCE_LENGTH
local BULK = WaterConfig.SPLASH_BULK
local CLEAN_SLAP = WaterConfig.SPLASH_CLEAN_SLAP
local FLOP_SLAP = WaterConfig.SPLASH_FLOP_SLAP
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local STUDIO = game:GetService("RunService"):IsStudio()
local SHAPE_TIME = WaterConfig.SHAPE_TIME
local SHAPE_RANGE2 = WaterConfig.SHAPE_RANGE ^ 2
local SHEET_PITCH = WaterConfig.SHEET_PITCH
local MARK_RADIUS = WaterConfig.SPLASH_MARK_RADIUS
local MARK_LIFE = WaterConfig.SPLASH_MARK_LIFE
local MARK_SPREAD = WaterConfig.SPLASH_MARK_SPREAD
local WHITE = Color3.fromRGB(235, 245, 255)
-- Splash bubbles start this far under the surface at the reference size, so they rise and fade
-- before reaching the air.
local BUBBLE_DEPTH = 4
local BOW_SPACING = 2.5
local CLOSE_TO_CAMERA = 12
local MAX_WAKE_FOAM_RATE = 20
local TRAIL_BUBBLE_SPACING = 2
local TRAIL_BUBBLE_DEPTH = 5
-- Whether the game sheds its own bubbles from each shark's tail, in place of the trail here.
local gameBubbles = false
-- A fin's V opens at the Kelvin angle, about 19.5° each side, within these half-widths.
local KELVIN = math.tan(math.rad(19.5))
local V_MIN_HALF_WIDTH = 3
-- A wake edge further out than this from the shark sits on the swell under itself, not the shark's.
local EDGE_ON_SWELL = 8
-- Physics can move a shark on fewer frames than are drawn (in Place1 it moved on about 40% of them,
-- 2026-11-01), so a wake reads its speed smoothed over this many seconds, or it flickers off between
-- steps and reads white water from the moving frames' bursts.
local WAKE_SMOOTH = 0.1
-- Splash sizes step by quarter octaves, so a size's curves are made once and shared.
local STEPS_PER_OCTAVE = 4
local SMALLEST_STEP = -12
local LARGEST_STEP = 48
-- What lingers (mist, the ring) lasts at most this many times as long on a big splash.
local LINGER_MAX = 2.5
-- One heave per entry or leap: probes crossing within this many seconds of the last don't add one.
local HEAVE_GAP = 0.6
-- A shark unseen for this many frames (gone, or out of range) has its wake's instances freed.
local FORGET_AFTER = 300

-- Splash styles, by how the body met the water.
local DIVE = 1
local BETWEEN = 2
local FLOP = 3
local EXIT = 4
local JET = 5

type Rig = {
	attachment: Attachment,
	high: Attachment,
	under: Attachment,
	sheets: ParticleEmitter,
	droplets: ParticleEmitter,
	spray: ParticleEmitter,
	mist: ParticleEmitter,
	ring: ParticleEmitter,
	bubbles: ParticleEmitter,
	usedAt: number,
	look: Look?,
}

-- Everything a splash's emitters need at one style, strength bucket and size step, made once.
type Look = {
	sheetHeight: number,
	sheetSize: NumberSequence,
	sheetSquash: NumberSequence,
	sheetSpeed: NumberRange,
	sheetLifetime: NumberRange,
	dropletSpeed: NumberRange,
	dropletSize: NumberSequence,
	dropletLifetime: NumberRange,
	dropletSpread: Vector2,
	dropletDrag: number,
	spraySpeed: NumberRange,
	spraySize: NumberSequence,
	sprayLifetime: NumberRange,
	spraySpread: Vector2,
	sprayDrag: number,
	mistSpeed: NumberRange,
	mistSize: NumberSequence,
	mistLifetime: NumberRange,
	ringSize: NumberSequence,
	ringLifetime: NumberRange,
	bubbleSpeed: NumberRange,
	bubbleSize: NumberSequence,
	bubbleLifetime: NumberRange,
	bubbleSpread: Vector2,
	bubbleDrag: number,
	bubbleDepth: number,
}

-- How a style shapes a splash: its sheets' height and squash (above 0 taller and thinner), its
-- spreads in degrees, speed and size multipliers, and particle counts as multiples of a splash's.
type Style = {
	sheet: number,
	squash: number,
	sheets: number,
	sheetsStrong: number,
	droplets: number,
	dropletSpread: number,
	dropletSpeed: number,
	spray: number,
	spraySpread: number,
	mist: number,
	mistSize: number,
	ring: number,
	bubbles: number,
	bubbleSpread: number,
	bubbleDepth: number,
	foam: number,
}

local STYLES: { Style } = {
	-- A clean dive: a narrow crown at the hole, more bubbles dragged deeper.
	{
		sheet = 0.8,
		squash = 0.6,
		sheets = 1,
		sheetsStrong = 0,
		droplets = 0.6,
		dropletSpread = 15,
		dropletSpeed = 1.1,
		spray = 0.6,
		spraySpread = 20,
		mist = 0.4,
		mistSize = 0.8,
		ring = 0.75,
		bubbles = 1.6,
		bubbleSpread = 30,
		bubbleDepth = 1.4,
		foam = 0.8,
	},
	-- Between: the splash as the bake-off tuned it.
	{
		sheet = 1,
		squash = 0,
		sheets = 1,
		sheetsStrong = 1,
		droplets = 1,
		dropletSpread = 35,
		dropletSpeed = 1,
		spray = 1,
		spraySpread = 45,
		mist = 1,
		mistSize = 1,
		ring = 1,
		bubbles = 1,
		bubbleSpread = 70,
		bubbleDepth = 1,
		foam = 1,
	},
	-- A belly flop: a wide, low wall of spray thrown out all along the body, a big mist and foam.
	{
		sheet = 1.15,
		squash = -0.5,
		sheets = 1,
		sheetsStrong = 1,
		droplets = 1.3,
		dropletSpread = 60,
		dropletSpeed = 0.9,
		spray = 1.5,
		spraySpread = 70,
		mist = 1.8,
		mistSize = 1.3,
		ring = 1.3,
		bubbles = 0.8,
		bubbleSpread = 85,
		bubbleDepth = 0.6,
		foam = 1.4,
	},
	-- Leaving the water: the skirt dragged up round the body and the water falling off it.
	{
		sheet = 1,
		squash = 0.2,
		sheets = 1,
		sheetsStrong = 1,
		droplets = 1,
		dropletSpread = 30,
		dropletSpeed = 1,
		spray = 1,
		spraySpread = 40,
		mist = 1,
		mistSize = 1,
		ring = 1,
		bubbles = 0,
		bubbleSpread = 70,
		bubbleDepth = 1,
		foam = 1,
	},
	-- The jet after a clean dive: a thin column straight up out of the hole.
	{
		sheet = 0.9,
		squash = 1.2,
		sheets = 1,
		sheetsStrong = 0,
		droplets = 0.8,
		dropletSpread = 6,
		dropletSpeed = 1.15,
		spray = 0.6,
		spraySpread = 12,
		mist = 0,
		mistSize = 0.6,
		ring = 0.6,
		bubbles = 0,
		bubbleSpread = 30,
		bubbleDepth = 1,
		foam = 0.6,
	},
}

-- The reference splash's numbers by strength bucket (as the bake-off tuned them): the sheets'
-- height, and the droplets' and spray's speeds and the ring's sizes, from and to.
local SHEET_HEIGHTS = { 4, 7, 10 }
local DROPLET_SPEEDS = { { 12, 20 }, { 18, 30 }, { 26, 42 } }
local SPRAY_SPEEDS = { { 5, 9 }, { 8, 13 }, { 11, 18 } }
local RING_SIZES = { { 2, 10 }, { 3, 16 }, { 4, 24 } }

type Probe = {
	side: number,
	lastY: number,
	lastPosition: Vector3,
	lastSplash: number,
}

type Tracker = {
	probes: { Probe },
	lastX: number,
	lastY: number,
	lastZ: number,
	lastSeen: number,
	-- The body's centre at the last check, for its velocity between checks.
	checkPosition: Vector3,
	-- The last entry's hole: where and when, whether it went in cleanly, how hard, and its rig.
	holeX: number,
	holeZ: number,
	holeAt: number,
	holeClean: boolean,
	holeStrength: number,
	holeRig: Rig?,
	heaveAt: number,
	foamDistance: number,
	bowDistance: number,
	bubbleDistance: number,
	wake: boolean,
	fast: boolean,
	-- Whether the tile sea is drawing its foam as a ribbon in the water (updateWake).
	ribbon: boolean,
	-- The wake's sizes: its weight and its length over the reference size, the square root of its
	-- length ratio (its speeds), how long its wake lingers, and the part size they were set for.
	wakeSize: number,
	bodySize: number,
	pace: number,
	linger: number,
	sizedFor: number,
	-- Its velocity, smoothed over WAKE_SMOOTH.
	velX: number,
	velY: number,
	velZ: number,
	v0: Attachment,
	v1: Attachment,
	foam0: Attachment,
	foam1: Attachment,
	centre: Attachment,
	bow: Attachment,
	tail: Attachment,
	vTrail: Trail,
	foamTrail: Trail,
	wakeFoam: ParticleEmitter,
	bowSpray: ParticleEmitter,
	bubbleTrail: ParticleEmitter,
}

-- A jet waiting to shoot up from a clean dive's hole.
type Jet = {
	x: number,
	z: number,
	at: number,
	strength: number,
	scale: number,
	active: boolean,
}

local holder: Part
local rigs: { Rig } = {}
local trackers: { [BasePart]: Tracker } = {}
local looks: { [number]: Look } = {}
local jets: { Jet } = {}
local checkTimer = 0
local frame = 0
local ripplesOn = false

local Splashes = {}

local function sequence(from: number, to: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, from), NumberSequenceKeypoint.new(1, to) })
end

-- Fades in fast, holds, then fades out: `hold` is the transparency while visible.
local function fadeSequence(hold: number, holdUntil: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, math.min(hold + 0.3, 1)),
		NumberSequenceKeypoint.new(0.08, hold),
		NumberSequenceKeypoint.new(holdUntil, hold + (1 - hold) * 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
end

local function emitter(parent: Attachment, texture: string): ParticleEmitter
	local particles = Instance.new("ParticleEmitter")
	particles.Texture = texture
	particles.Rate = 0
	particles.LightInfluence = 1
	particles.LockedToPart = false
	particles.Color = ColorSequence.new(WHITE)
	particles.Parent = parent
	return particles
end

-- A particle lying flat on the water: it faces along its velocity, which stays vertical.
local function flat(particles: ParticleEmitter)
	particles.EmissionDirection = Enum.NormalId.Top
	particles.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	particles.Speed = NumberRange.new(0.05)
	particles.SpreadAngle = Vector2.zero
end

local function newAttachment(name: string): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	attachment.Parent = holder
	return attachment
end

-- A splash's curves at `style`, strength `bucket` and size `step` (2^(step / 4) times the
-- reference). Sizes grow with the size ratio and speeds and times with its square root, under the
-- same gravity, so a big splash rises as high for its size and hangs longer; droplets and bubbles
-- grow less than the splash, so a big one reads as finer spray.
local function lookFor(style: number, bucket: number, step: number): Look
	local key = (style * 4 + bucket) * 128 + step + 64
	local found = looks[key]
	if found then
		return found
	end
	local s = STYLES[style]
	local scale = 2 ^ (step / STEPS_PER_OCTAVE)
	local root = math.sqrt(scale)
	local linger = math.min(root, LINGER_MAX)
	local fine = scale ^ 0.8
	local bubble = scale ^ 0.6
	local height = SHEET_HEIGHTS[bucket] * s.sheet * scale
	local droplet = DROPLET_SPEEDS[bucket]
	local spray = SPRAY_SPEEDS[bucket]
	local ring = RING_SIZES[bucket]
	local look: Look = {
		sheetHeight = height,
		sheetSize = NumberSequence.new({
			NumberSequenceKeypoint.new(0, height * 0.45),
			NumberSequenceKeypoint.new(0.35, height),
			NumberSequenceKeypoint.new(1, height * 1.1),
		}),
		sheetSquash = NumberSequence.new(s.squash),
		sheetSpeed = NumberRange.new(0.5 * root, 2 * root),
		sheetLifetime = NumberRange.new(0.8 * root, 1.2 * root),
		dropletSpeed = NumberRange.new(droplet[1] * s.dropletSpeed * root, droplet[2] * s.dropletSpeed * root),
		dropletSize = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.5 * fine, 0.2 * fine),
			NumberSequenceKeypoint.new(1, 0.3 * fine, 0.1 * fine),
		}),
		dropletLifetime = NumberRange.new(0.8 * root, 1.4 * root),
		dropletSpread = Vector2.new(s.dropletSpread, s.dropletSpread),
		dropletDrag = 0.6 / root,
		spraySpeed = NumberRange.new(spray[1] * root, spray[2] * root),
		spraySize = sequence(1.5 * scale, 5 * scale),
		sprayLifetime = NumberRange.new(0.7 * root, 1.1 * root),
		spraySpread = Vector2.new(s.spraySpread, s.spraySpread),
		sprayDrag = 1.5 / root,
		mistSpeed = NumberRange.new(2 * root, 5 * root),
		mistSize = sequence(5 * scale * s.mistSize, 14 * scale * s.mistSize),
		mistLifetime = NumberRange.new(1.6 * linger, 2.6 * linger),
		ringSize = sequence(ring[1] * scale * s.ring, ring[2] * scale * s.ring),
		ringLifetime = NumberRange.new(2.2 * linger, 2.8 * linger),
		bubbleSpeed = NumberRange.new(2 * root, 7 * root),
		bubbleSize = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.3 * bubble, 0.2 * bubble),
			NumberSequenceKeypoint.new(1, 0.45 * bubble, 0.25 * bubble),
		}),
		bubbleLifetime = NumberRange.new(1.6 * root, 2.6 * root),
		bubbleSpread = Vector2.new(s.bubbleSpread, s.bubbleSpread),
		bubbleDrag = 2.5 / root,
		bubbleDepth = BUBBLE_DEPTH * root * s.bubbleDepth,
	}
	looks[key] = look
	return look
end

-- The size step nearest a size ratio.
local function sizeStep(scale: number): number
	return math.clamp(math.round(math.log(scale, 2) * STEPS_PER_OCTAVE), SMALLEST_STEP, LARGEST_STEP)
end

local function newRig(index: number): Rig
	local attachment = newAttachment("Splash" .. index)
	local high = newAttachment("SplashHigh" .. index)
	local under = newAttachment("SplashUnder" .. index)

	-- Sheets: the skirt of streaky spray thrown up around the body, upright and facing the camera.
	-- The sheet texture's base is at its bottom edge, so the sheets sit centred above the water.
	local sheets = emitter(high, FxTextures.FxSheet)
	sheets.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
	sheets.SpreadAngle = Vector2.new(25, 25)
	sheets.Transparency = fadeSequence(0.05, 0.45)
	sheets.Rotation = NumberRange.new(-8, 8)
	sheets.LightEmission = 0.15
	sheets.ZOffset = 0.4

	-- Droplets: stretched along their flight, flung up and out, falling under gravity.
	local droplets = emitter(attachment, FxTextures.FxDroplet)
	droplets.EmissionDirection = Enum.NormalId.Top
	droplets.Orientation = Enum.ParticleOrientation.VelocityParallel
	droplets.Acceleration = Vector3.new(0, -90, 0)
	droplets.Transparency = fadeSequence(0, 0.7)
	droplets.LightEmission = 0.25

	-- Spray: clusters of fine droplets that spread and hang a moment.
	local spray = emitter(attachment, FxTextures.FxSpray)
	spray.EmissionDirection = Enum.NormalId.Top
	spray.Acceleration = Vector3.new(0, -45, 0)
	spray.Transparency = fadeSequence(0.1, 0.5)
	spray.Rotation = NumberRange.new(0, 360)
	spray.LightEmission = 0.2

	-- Mist: a few large, faint, slow puffs that give the splash volume.
	local mist = emitter(attachment, SMOKE)
	mist.EmissionDirection = Enum.NormalId.Top
	mist.SpreadAngle = Vector2.new(40, 40)
	mist.Acceleration = Vector3.new(0, 2, 0)
	mist.Drag = 1
	mist.Transparency = sequence(0.72, 1)
	mist.LightEmission = 0.05

	-- Ring: a ring of foam that spreads out on the water and thins.
	local ring = emitter(attachment, FxTextures.FxFoamRing)
	flat(ring)
	ring.Transparency = fadeSequence(0.1, 0.5)
	ring.Rotation = NumberRange.new(0, 360)

	-- Bubbles: dragged down on entry, then rising slowly and fading before they reach the air.
	local bubbles = emitter(under, FxTextures.FxBubble)
	bubbles.EmissionDirection = Enum.NormalId.Bottom
	bubbles.Acceleration = Vector3.new(0, 4, 0)
	bubbles.Transparency = fadeSequence(0.1, 0.6)
	bubbles.LightEmission = 0.3
	bubbles.LightInfluence = 0.5

	return {
		attachment = attachment,
		high = high,
		under = under,
		sheets = sheets,
		droplets = droplets,
		spray = spray,
		mist = mist,
		ring = ring,
		bubbles = bubbles,
		usedAt = -math.huge,
		look = nil,
	}
end

-- Set a rig's emitters to a look's curves, unless they already are.
local function wear(rig: Rig, look: Look)
	if rig.look == look then
		return
	end
	rig.look = look
	rig.sheets.Size = look.sheetSize
	rig.sheets.Squash = look.sheetSquash
	rig.sheets.Speed = look.sheetSpeed
	rig.sheets.Lifetime = look.sheetLifetime
	rig.droplets.Speed = look.dropletSpeed
	rig.droplets.Size = look.dropletSize
	rig.droplets.Lifetime = look.dropletLifetime
	rig.droplets.SpreadAngle = look.dropletSpread
	rig.droplets.Drag = look.dropletDrag
	rig.spray.Speed = look.spraySpeed
	rig.spray.Size = look.spraySize
	rig.spray.Lifetime = look.sprayLifetime
	rig.spray.SpreadAngle = look.spraySpread
	rig.spray.Drag = look.sprayDrag
	rig.mist.Speed = look.mistSpeed
	rig.mist.Size = look.mistSize
	rig.mist.Lifetime = look.mistLifetime
	rig.ring.Size = look.ringSize
	rig.ring.Lifetime = look.ringLifetime
	rig.bubbles.Speed = look.bubbleSpeed
	rig.bubbles.Size = look.bubbleSize
	rig.bubbles.Lifetime = look.bubbleLifetime
	rig.bubbles.SpreadAngle = look.bubbleSpread
	rig.bubbles.Drag = look.bubbleDrag
end

local function wakeTrail(a0: Attachment, a1: Attachment, texture: string, length: number, lifetime: number): Trail
	local trail = Instance.new("Trail")
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Texture = texture
	-- Static keeps the texture where it was laid on the water while the shark moves on.
	trail.TextureMode = Enum.TextureMode.Static
	trail.TextureLength = length
	trail.FaceCamera = false
	trail.Lifetime = lifetime
	trail.MinLength = 0.5
	trail.LightInfluence = 1
	trail.LightEmission = 0.1
	trail.Color = ColorSequence.new(WHITE)
	trail.Enabled = false
	trail.Parent = holder
	return trail
end

local function newTracker(shark: BasePart): Tracker
	local probes: { Probe } = {}
	for index = 1, #PROBES do
		probes[index] = { side = 0, lastY = 0, lastPosition = Vector3.zero, lastSplash = -math.huge }
	end
	local v0 = newAttachment(shark.Name .. "WakeV0")
	local v1 = newAttachment(shark.Name .. "WakeV1")
	local foam0 = newAttachment(shark.Name .. "WakeFoam0")
	local foam1 = newAttachment(shark.Name .. "WakeFoam1")
	local centre = newAttachment(shark.Name .. "WakeCentre")
	local bow = newAttachment(shark.Name .. "WakeBow")
	local tail = newAttachment(shark.Name .. "BubbleTail")

	-- The V: narrow at the fin, opening to its full width as it ages.
	local vTrail = wakeTrail(v0, v1, FxTextures.FxWakeV, 12, WaterConfig.WAKE_V_LIFETIME)
	vTrail.WidthScale = sequence(0.15, 1)
	vTrail.Transparency = fadeSequence(0.25, 0.4)

	-- White water behind a fast shark: a churned strip that spreads a little and fades.
	local foamTrail = wakeTrail(foam0, foam1, FxTextures.FxFoamStrip, 10, 0.8)
	foamTrail.WidthScale = sequence(0.6, 1)
	foamTrail.Transparency = fadeSequence(0.2, 0.25)

	-- White water left in the wake: foam ageing from churn to lace. Free particles riding the swell
	-- drift off it after about 2 s, so these are short-lived; whitecaps and splashes use Foam.
	local wakeFoam = emitter(centre, FxTextures.FxFoamAge)
	flat(wakeFoam)
	wakeFoam.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	wakeFoam.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	wakeFoam.Lifetime = NumberRange.new(1.6, 2.4)
	wakeFoam.Size = sequence(3, 8)
	wakeFoam.Transparency = fadeSequence(0.2, 0.45)
	wakeFoam.Rotation = NumberRange.new(0, 360)
	wakeFoam.RotSpeed = NumberRange.new(-6, 6)

	-- Spray off the bow: up and out to the sides.
	local bowSpray = emitter(bow, FxTextures.FxSpray)
	bowSpray.EmissionDirection = Enum.NormalId.Top
	bowSpray.SpreadAngle = Vector2.new(55, 55)
	bowSpray.Speed = NumberRange.new(7, 14)
	bowSpray.Acceleration = Vector3.new(0, -70, 0)
	bowSpray.Drag = 1
	bowSpray.Lifetime = NumberRange.new(0.35, 0.6)
	bowSpray.Size = sequence(1, 3.5)
	bowSpray.Transparency = fadeSequence(0.1, 0.4)
	bowSpray.Rotation = NumberRange.new(0, 360)
	bowSpray.LightEmission = 0.2

	local bubbleTrail = emitter(tail, FxTextures.FxBubble)
	bubbleTrail.EmissionDirection = Enum.NormalId.Top
	bubbleTrail.SpreadAngle = Vector2.new(180, 180)
	bubbleTrail.Speed = NumberRange.new(0.5, 1.5)
	bubbleTrail.Acceleration = Vector3.new(0, 4, 0)
	bubbleTrail.Drag = 1.5
	bubbleTrail.Lifetime = NumberRange.new(1, 1.6)
	bubbleTrail.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2, 0.1),
		NumberSequenceKeypoint.new(1, 0.35, 0.15),
	})
	bubbleTrail.Transparency = fadeSequence(0.1, 0.6)
	bubbleTrail.LightEmission = 0.3
	bubbleTrail.LightInfluence = 0.5

	local tracker: Tracker = {
		probes = probes,
		lastX = 0,
		lastY = 0,
		lastZ = 0,
		lastSeen = -1,
		checkPosition = Vector3.zero,
		holeX = 0,
		holeZ = 0,
		holeAt = -math.huge,
		holeClean = false,
		holeStrength = 0,
		holeRig = nil,
		heaveAt = -math.huge,
		foamDistance = 0,
		bowDistance = 0,
		bubbleDistance = 0,
		wake = false,
		fast = false,
		ribbon = false,
		wakeSize = 1,
		bodySize = 1,
		pace = 1,
		linger = 1,
		sizedFor = -1,
		velX = 0,
		velY = 0,
		velZ = 0,
		v0 = v0,
		v1 = v1,
		foam0 = foam0,
		foam1 = foam1,
		centre = centre,
		bow = bow,
		tail = tail,
		vTrail = vTrail,
		foamTrail = foamTrail,
		wakeFoam = wakeFoam,
		bowSpray = bowSpray,
		bubbleTrail = bubbleTrail,
	}
	trackers[shark] = tracker
	return tracker
end

function Splashes.init()
	gameBubbles = Workspace:GetAttribute("SwimFx") == true
	Workspace:GetAttributeChangedSignal("SwimFx"):Connect(function()
		gameBubbles = Workspace:GetAttribute("SwimFx") == true
	end)
	holder = Instance.new("Part")
	holder.Name = "SplashHolder"
	holder.Anchored = true
	holder.CanCollide = false
	holder.CanQuery = false
	holder.CanTouch = false
	holder.Transparency = 1
	holder.Size = Vector3.one
	holder.CFrame = CFrame.identity
	holder.Parent = Workspace

	for index = 1, WaterConfig.SPLASH_POOL do
		rigs[index] = newRig(index)
	end
	-- The tile sea draws the heave too, on its nearest tiles.
	OceanTiles.setHeave(Ripples.sample, Ripples.box)
	for index = 1, WaterConfig.SPLASH_JETS do
		jets[index] = { x = 0, z = 0, at = 0, strength = 0, scale = 1, active = false }
	end
end

-- Whether big splashes heave the swell mesh (Ripples).
function Splashes.setRipples(enabled: boolean)
	ripplesOn = enabled
end

local function setWake(tracker: Tracker, on: boolean, fast: boolean)
	if tracker.wake ~= on then
		tracker.wake = on
		tracker.vTrail.Enabled = on
	end
	if tracker.fast ~= fast then
		tracker.fast = fast
		-- (the foam strip is the sea's own ribbon where the tile sea draws the wake: updateWake)
		tracker.foamTrail.Enabled = fast and not tracker.ribbon
		if not fast then
			tracker.ribbon = false
		end
	end
end

-- Free a shark's wake: its attachments (and the emitters on them) and trails.
local function forget(shark: BasePart, tracker: Tracker)
	trackers[shark] = nil
	tracker.vTrail:Destroy()
	tracker.foamTrail:Destroy()
	tracker.v0:Destroy()
	tracker.v1:Destroy()
	tracker.foam0:Destroy()
	tracker.foam1:Destroy()
	tracker.centre:Destroy()
	tracker.bow:Destroy()
	tracker.tail:Destroy()
end

function Splashes.reset()
	for _, tracker in trackers do
		setWake(tracker, false, false)
		tracker.vTrail:Clear()
		tracker.foamTrail:Clear()
		tracker.lastSeen = -1
		tracker.holeRig = nil
	end
	for _, jet in jets do
		jet.active = false
	end
end

local function takeRig(now: number): Rig
	local oldest = rigs[1]
	for _, rig in rigs do
		if rig.usedAt < oldest.usedAt then
			oldest = rig
		end
	end
	oldest.usedAt = now
	return oldest
end

local function atLeastOne(amount: number): number
	return math.max(1, math.round(amount))
end

-- More particles for a bigger splash, though fewer than its size grows by: they grow too.
local function moreFor(scale: number): number
	return math.clamp(scale ^ 0.4, 0.6, 2.5)
end

-- An attribute of the part's, or of its model's: the game's shark keeps its own on its model.
local function attribute(part: BasePart, name: string): number?
	local value = part:GetAttribute(name)
	if type(value) ~= "number" then
		local parent = part.Parent
		value = if parent then parent:GetAttribute(name) else nil
	end
	return if type(value) == "number" and value > 0 then value else nil
end

-- A body's length, and its weight as a length: a typical shark's that weighs as much. From its
-- Length and Volume attributes, or its size along its facing and a typical build.
local function measure(part: BasePart): (number, number)
	local length = attribute(part, "Length") or part.Size.Z
	local volume = attribute(part, "Volume") or BULK * length ^ 3
	return length, (volume / BULK) ^ (1 / 3)
end

-- Size a shark's wake for its body, once and whenever its part changes size: trails and particles
-- by its weight as a length, as splashes are, so a big shark's wake is as wide and long for its size.
local function fitWake(tracker: Tracker, shark: BasePart)
	local length, weight = measure(shark)
	local size = weight / REFERENCE
	local root = math.sqrt(size)
	local linger = math.min(root, LINGER_MAX)
	tracker.wakeSize = size
	tracker.bodySize = length / REFERENCE
	tracker.pace = math.sqrt(length / REFERENCE)
	tracker.linger = linger
	tracker.sizedFor = shark.Size.Z
	tracker.vTrail.TextureLength = 12 * size
	tracker.vTrail.Lifetime = WaterConfig.WAKE_V_LIFETIME * linger
	tracker.vTrail.MinLength = 0.5 * size
	tracker.foamTrail.TextureLength = 10 * size
	tracker.foamTrail.Lifetime = 0.8 * linger
	tracker.foamTrail.MinLength = 0.5 * size
	tracker.wakeFoam.Size = sequence(3 * size, 8 * size)
	tracker.wakeFoam.Lifetime = NumberRange.new(1.6 * linger, 2.4 * linger)
	tracker.bowSpray.Size = sequence(size, 3.5 * size)
	tracker.bowSpray.Speed = NumberRange.new(7 * root, 14 * root)
	tracker.bowSpray.Lifetime = NumberRange.new(0.35 * root, 0.6 * root)
	tracker.bowSpray.Drag = 1 / root
	local bubble = size ^ 0.6
	tracker.bubbleTrail.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2 * bubble, 0.1 * bubble),
		NumberSequenceKeypoint.new(1, 0.35 * bubble, 0.15 * bubble),
	})
	tracker.bubbleTrail.Speed = NumberRange.new(0.5 * root, 1.5 * root)
	tracker.bubbleTrail.Lifetime = NumberRange.new(root, 1.6 * root)
	tracker.bubbleTrail.Drag = 1.5 / root
end

-- How broadside a body moving at `velocity` meets the water: 0 sliding in along its length, a
-- clean dive, to 1 slapping down across its path, a belly flop.
local function flopOf(look: Vector3, velocity: Vector3): number
	local speed = velocity.Magnitude
	if speed < 1e-3 then
		return 1
	end
	local along = look:Dot(velocity) / speed
	local slap = math.sqrt(math.max(0, 1 - along * along))
	local x = math.clamp((slap - CLEAN_SLAP) / (FLOP_SLAP - CLEAN_SLAP), 0, 1)
	return x * x * (3 - 2 * x)
end

-- One splash where a probe crossed: a rig worn to its look, with a probe's `share` of one whole
-- splash's particles (about 70 at full strength at the reference size).
local function burst(
	x: number,
	z: number,
	strength: number,
	style: number,
	scale: number,
	share: number,
	downward: boolean,
	now: number,
	cameraPosition: Vector3
): Rig
	local s = STYLES[style]
	local bucket = if strength < 0.34 then 1 elseif strength < 0.67 then 2 else 3
	local look = lookFor(style, bucket, sizeStep(scale))
	local rig = takeRig(now)
	wear(rig, look)
	local surface = Surface.drawnHeight(x, z, now)
	-- Its sheets stand with their base just under the water: a squash of q stretches a sheet to about 1 + q of
	-- its height (shrinks it to 1 / (1 - q) below 0), and its middle sits half that up, less a tenth.
	local stretch = if s.squash >= 0 then 1 + s.squash else 1 / (1 - s.squash)
	local lift = stretch * 0.5 - 0.1
	rig.attachment.WorldPosition = Vector3.new(x, surface + 0.15, z)
	rig.high.WorldPosition = Vector3.new(x, surface + look.sheetHeight * lift, z)
	rig.under.WorldPosition = Vector3.new(x, surface - look.bubbleDepth, z)
	Surface.ride(rig.ring, x, z, now)
	local more = moreFor(scale)
	-- Right by the camera, the sheets and mist would fill the screen white, so they're left out.
	local dx = x - cameraPosition.X
	local dy = surface - cameraPosition.Y
	local dz = z - cameraPosition.Z
	local away2 = dx * dx + dy * dy + dz * dz
	local close = away2 < math.max(CLOSE_TO_CAMERA, look.sheetHeight) ^ 2
	-- The splash's mass is solid (Droplets): a crown round where the body met the water, taller and narrower for a
	-- dive and low and wide for a flop, over a bulge of water; a dive's hole throws up a jet as it closes. All of
	-- it stands for SHAPE_TIME at the reference size and the square root of the splash's size longer.
	if away2 < SHAPE_RANGE2 then
		local stand = SHAPE_TIME * math.sqrt(scale) * (0.8 + 0.4 * strength)
		local part = share ^ 0.4
		if style == JET then
			Droplets.jet(x, z, (0.9 + 0.8 * strength) * scale, (3 + 5 * strength) * scale, stand * 0.9, now)
		else
			-- A crown's rim is about as high as it is wide across its base: taller for a dive, lower for a flop.
			local tallness = if s.squash >= 0 then 1 + 0.5 * s.squash else 1 / (1 - 0.6 * s.squash)
			local wide = (2.2 + 2.6 * strength) * scale * part / math.sqrt(tallness)
			Droplets.crown(x, z, wide, wide * 0.8 * tallness, stand, now)
			if style == BETWEEN or style == FLOP then
				Droplets.bulge(x, z, wide * 0.85, (0.4 + 0.5 * strength) * scale * part, stand * 0.8, now)
			end
		end
	end
	if not close then
		-- The upright sheets of spray are for a camera low over the water: one looking down sees them as flat fans.
		local sheets = s.sheets + (if strength >= 0.6 then s.sheetsStrong else 0)
		if sheets > 0 and -dy < SHEET_PITCH * math.sqrt(away2) then
			rig.sheets:Emit(sheets)
		end
		if s.mist > 0 then
			rig.mist:Emit(atLeastOne(share * (1 + 2 * strength) * s.mist * math.sqrt(more)))
		end
	end
	rig.droplets:Emit(atLeastOne(share * (4 + 18 * strength) * s.droplets * more))
	-- Blobs of thrown water as well: a dive's narrow crown, a flop's wide wall.
	local spread = if style == DIVE then 0 elseif style == BETWEEN then 0.5 elseif style == FLOP then 1 else 0.3
	Droplets.throw(x, surface, z, strength, scale, share, spread)
	rig.spray:Emit(atLeastOne(share * (2 + 5 * strength) * s.spray * more))
	-- Its foam: on the tile sea a mark in the water itself, which spreads from where the body went in, ragged, and
	-- thins away (OceanTiles.mark). Where the sea can't lay one (far from the camera, a weak device, the swell
	-- patch) it's the ring of lace and the patches on an anchor that it always was, which lie flat on the water.
	local root = math.sqrt(scale)
	local marked = Surface.tiles()
		and OceanTiles.mark(
			x,
			z,
			(MARK_RADIUS[1] + (MARK_RADIUS[2] - MARK_RADIUS[1]) * strength) * scale * s.foam * share ^ 0.4,
			0.75 + 0.25 * strength,
			now,
			(MARK_LIFE[1] + (MARK_LIFE[2] - MARK_LIFE[1]) * strength) * math.min(root, LINGER_MAX),
			MARK_SPREAD * root
		)
	if not marked then
		rig.ring:Emit(1)
		-- Lingering foam rides the swell on its own anchor, ageing from churn to lace.
		Foam.spawn(x, z, "splash", strength, now, scale * s.foam)
	end
	if downward and s.bubbles > 0 then
		rig.bubbles:Emit(atLeastOne(share * (4 + 16 * strength) * s.bubbles * more))
	end
	return rig
end

-- Bubbles dragged down where a probe follows a clean entry in through its hole.
local function zip(rig: Rig, x: number, z: number, strength: number, scale: number, now: number)
	local look = rig.look
	local depth = if look then look.bubbleDepth else BUBBLE_DEPTH
	rig.under.WorldPosition = Vector3.new(x, Surface.drawnHeight(x, z, now) - depth, z)
	rig.bubbles:Emit(atLeastOne((3 + 8 * strength) * moreFor(scale)))
end

local function addJet(x: number, z: number, at: number, strength: number, scale: number)
	for _, jet in jets do
		if not jet.active then
			jet.x, jet.z, jet.at, jet.strength, jet.scale = x, z, at, strength, scale
			jet.active = true
			return
		end
	end
end

local function heave(
	x: number,
	z: number,
	dirX: number,
	dirZ: number,
	along: number,
	height: number,
	weight: number,
	widen: number,
	now: number
)
	-- No smaller than the mesh can draw: the patch's bones, or the tile sea's vertices.
	local tiles = Surface.tiles()
	if tiles then
		-- The tile sea's own waves are a few studs high, and a small shark's dent, a stud deep, is lost among them:
		-- there it's drawn RIPPLE_TILE_GAIN times as deep, easing to RIPPLE_TILE_MOST for the biggest, whose dent
		-- would otherwise be deeper than the sea's waves are tall.
		local most: number = WaterConfig.RIPPLE_TILE_MOST
		local deep = most * (1 - math.exp(-math.abs(height) * WaterConfig.RIPPLE_TILE_GAIN / most))
		height = if height < 0 then -deep else deep
	end
	local size = math.max(
		if tiles then WaterConfig.RIPPLE_TILE_CRATER else WaterConfig.BONE_SPACING,
		WaterConfig.RIPPLE_CRATER * weight * widen
	)
	local wavelength = math.max(
		if tiles then WaterConfig.RIPPLE_TILE_WAVELENGTH else WaterConfig.RIPPLE_WAVELENGTH,
		WaterConfig.RIPPLE_WAVELENGTH_PER_LENGTH * weight
	)
	Ripples.add(x, z, dirX, dirZ, along, now, height, size, math.sqrt(weight / REFERENCE), wavelength)
end

-- A probe going in. Following a clean entry in through its hole, it only drags bubbles down, and
-- the tail going in sets off the jet. Otherwise it splashes as the body meets the water, and the
-- entry's first probe dents the swell: a clean dive a little at its hole, a flop deep, all along
-- the body.
local function enter(
	tracker: Tracker,
	probeIndex: number,
	look: Vector3,
	centre: Vector3,
	velocity: Vector3,
	crossing: Vector3,
	strength: number,
	length: number,
	weight: number,
	now: number,
	cameraPosition: Vector3
)
	local scale = weight / REFERENCE
	local timeScale = math.sqrt(scale)
	local dx = crossing.X - tracker.holeX
	local dz = crossing.Z - tracker.holeZ
	local hole = WaterConfig.SPLASH_HOLE * length + 1
	local holeRig = tracker.holeRig
	if
		holeRig
		and tracker.holeClean
		and now - tracker.holeAt < WaterConfig.SPLASH_ENTRY_TIME * timeScale
		and dx * dx + dz * dz < hole * hole
	then
		zip(holeRig, crossing.X, crossing.Z, strength, scale, now)
		if probeIndex == #PROBES then
			addJet(
				tracker.holeX,
				tracker.holeZ,
				now + WaterConfig.SPLASH_JET_DELAY * timeScale,
				tracker.holeStrength,
				scale
			)
		end
		return
	end
	local flop = flopOf(look, velocity)
	local style = if flop < 1 / 3 then DIVE elseif flop < 2 / 3 then BETWEEN else FLOP
	-- A dive's first probe throws the whole splash; a flop's probes each throw their share along the body.
	local share = 1 + (PROBE_SHARE - 1) * flop
	tracker.holeRig = burst(crossing.X, crossing.Z, strength, style, scale, share, true, now, cameraPosition)
	tracker.holeX = crossing.X
	tracker.holeZ = crossing.Z
	tracker.holeAt = now
	tracker.holeClean = flop < 0.5
	tracker.holeStrength = strength
	if ripplesOn and strength >= WaterConfig.RIPPLE_MIN_STRENGTH and now - tracker.heaveAt >= HEAVE_GAP then
		tracker.heaveAt = now
		local deep = WaterConfig.RIPPLE_DIVE_SHARE + (1 - WaterConfig.RIPPLE_DIVE_SHARE) * flop
		local depth = WaterConfig.RIPPLE_HEAVE * weight * strength * deep
		-- A dive dents at its hole; a flop under the whole body.
		local x = crossing.X + (centre.X - crossing.X) * flop
		local z = crossing.Z + (centre.Z - crossing.Z) * flop
		heave(x, z, look.X, look.Z, flop * 0.4 * length, -depth, weight, 0.6 + 0.4 * flop, now)
	end
end

-- A probe coming out: the skirt dragged up and the water falling off, and the leap's first probe
-- lifts a mound.
local function leave(
	tracker: Tracker,
	crossing: Vector3,
	strength: number,
	weight: number,
	now: number,
	cameraPosition: Vector3
)
	local scale = weight / REFERENCE
	-- Out of the water, the dive's hole is closed: going back in splashes afresh.
	tracker.holeClean = false
	burst(crossing.X, crossing.Z, strength, EXIT, scale, PROBE_SHARE, false, now, cameraPosition)
	if ripplesOn and strength >= WaterConfig.RIPPLE_MIN_STRENGTH and now - tracker.heaveAt >= HEAVE_GAP then
		tracker.heaveAt = now
		local height = WaterConfig.RIPPLE_HEAVE * weight * strength * WaterConfig.RIPPLE_EXIT_SHARE
		heave(crossing.X, crossing.Z, 0, 0, 0, height, weight, 0.6, now)
	end
end

function Splashes.cameraBubbles(cameraPosition: Vector3, now: number)
	local rig = takeRig(now)
	wear(rig, lookFor(BETWEEN, 2, 0))
	rig.under.WorldPosition = cameraPosition - Vector3.new(0, 1, 0)
	rig.bubbles:Emit(30)
end

-- A point on the drawn surface for a wake's edge `out` studs to the side of the shark: far out, on
-- the swell under the edge itself, so a big shark's wide wake doesn't hang over troughs.
local function edge(x: number, z: number, out: number, y: number, now: number): Vector3
	if out > EDGE_ON_SWELL then
		y = Surface.drawnHeight(x, z, now) + 0.12
	end
	return Vector3.new(x, y, z)
end

-- look and half: the shark's facing and half its length, for the points along its body. Every
-- threshold, width and spacing is the reference's times the shark's own scale (fitWake).
local function updateWake(tracker: Tracker, position: Vector3, look: Vector3, half: number, dt: number, now: number)
	local dx = position.X - tracker.lastX
	local dy = position.Y - tracker.lastY
	local dz = position.Z - tracker.lastZ
	tracker.lastX = position.X
	tracker.lastY = position.Y
	tracker.lastZ = position.Z
	local moved = math.sqrt(dx * dx + dz * dz)
	local travelled = math.sqrt(moved * moved + dy * dy)
	local size = tracker.wakeSize
	local body = tracker.bodySize
	local pace = tracker.pace
	local inverse = 1 / math.max(dt, 1e-3)
	-- A jump both faster than any swimming and longer than half a body is a teleport: start afresh.
	if travelled * inverse > 400 * pace and travelled > 0.5 * body * REFERENCE then
		tracker.velX, tracker.velY, tracker.velZ = 0, 0, 0
		tracker.foamDistance = 0
		tracker.bowDistance = 0
		tracker.bubbleDistance = 0
		setWake(tracker, false, false)
		tracker.vTrail:Clear()
		tracker.foamTrail:Clear()
		return
	end
	local ease = 1 - math.exp(-dt / WAKE_SMOOTH)
	tracker.velX += (dx * inverse - tracker.velX) * ease
	tracker.velY += (dy * inverse - tracker.velY) * ease
	tracker.velZ += (dz * inverse - tracker.velZ) * ease
	local vx, vy, vz = tracker.velX, tracker.velY, tracker.velZ
	local speed = math.sqrt(vx * vx + vz * vz)
	local surface = Surface.drawnHeight(position.X, position.Z, now)
	local depth = surface - position.Y

	-- Bubbles behind a fast shark well under the surface: not where the game sheds its own from the shark's tail
	-- (its SwimFx sets Workspace's SwimFx).
	local swimSpeed = math.sqrt(vx * vx + vy * vy + vz * vz)
	if not gameBubbles and depth > TRAIL_BUBBLE_DEPTH * body and swimSpeed >= WaterConfig.BUBBLE_TRAIL_SPEED * pace then
		tracker.tail.WorldPosition = position - look * (half * 0.9)
		tracker.bubbleDistance += travelled
		local spacing = TRAIL_BUBBLE_SPACING * size ^ 0.6
		local trail = math.min(math.floor(tracker.bubbleDistance / spacing), 6)
		if trail > 0 then
			tracker.bubbleDistance -= trail * spacing
			tracker.bubbleTrail:Emit(trail)
		end
	else
		tracker.bubbleDistance = 0
	end

	-- A big shark skims deeper (SKIM_DEPTH body lengths), so the depth it leaves a wake from grows
	-- with its length.
	local on = depth >= -body and depth <= WaterConfig.WAKE_DEPTH * body and speed >= WaterConfig.WAKE_MIN_SPEED * pace
	local foamSpeed = FOAM_SPEED * pace
	local fast = on and speed >= (if tracker.fast then foamSpeed * 0.8 else foamSpeed)
	setWake(tracker, on, fast)
	if not on then
		tracker.foamDistance = 0
		tracker.bowDistance = 0
		return
	end
	local sideX = -vz / speed
	local sideZ = vx / speed
	local y = surface + 0.12
	local vHalf = math.clamp(
		speed * WaterConfig.WAKE_V_LIFETIME * tracker.linger * KELVIN,
		V_MIN_HALF_WIDTH * size,
		WaterConfig.WAKE_V_HALF_WIDTH * size
	)
	tracker.v0.WorldPosition = edge(position.X + sideX * vHalf, position.Z + sideZ * vHalf, vHalf, y, now)
	tracker.v1.WorldPosition = edge(position.X - sideX * vHalf, position.Z - sideZ * vHalf, vHalf, y, now)
	if not fast then
		tracker.foamDistance = 0
		tracker.bowDistance = 0
		return
	end
	local foamHalf = WaterConfig.WAKE_FOAM_HALF_WIDTH * size
	tracker.foam0.WorldPosition = edge(position.X + sideX * foamHalf, position.Z + sideZ * foamHalf, foamHalf, y, now)
		+ Vector3.new(0, 0.03, 0)
	tracker.foam1.WorldPosition = edge(position.X - sideX * foamHalf, position.Z - sideZ * foamHalf, foamHalf, y, now)
		+ Vector3.new(0, 0.03, 0)
	tracker.centre.WorldPosition = Vector3.new(position.X, y, position.Z)
	-- On the tile sea its foam is a ribbon in the water itself (OceanTiles.wake) where the sea can draw one: near
	-- the camera, on a device with tiles to spare for it. Elsewhere the flat strip and patches, as it always was.
	local ribbon = Surface.tiles()
		and OceanTiles.wake(
			tracker,
			position.X,
			position.Z,
			sideX,
			sideZ,
			foamHalf * WaterConfig.WAKE_RIBBON_WIDTH,
			math.max(FOAM_SPACING * size, 4),
			math.clamp((speed - foamSpeed * 0.8) / (foamSpeed * 0.5), 0.55, 1),
			now,
			WaterConfig.WAKE_RIBBON_LIFE * tracker.linger
		)
	if ribbon ~= tracker.ribbon then
		tracker.ribbon = ribbon
		tracker.foamTrail.Enabled = not ribbon
	end
	-- Foam and spray by distance, not time, keep the wake's density the same at any speed, up to a
	-- cap on foam patches a second.
	local spacing = math.max(FOAM_SPACING * size, speed / MAX_WAKE_FOAM_RATE)
	tracker.foamDistance += moved
	local patches = math.min(math.floor(tracker.foamDistance / spacing), 4)
	if patches > 0 then
		tracker.foamDistance -= patches * spacing
		if not ribbon then
			Surface.ride(tracker.wakeFoam, position.X, position.Z, now)
			tracker.wakeFoam:Emit(patches)
		end
	end
	local snout = position + look * (half * 0.9)
	tracker.bow.WorldPosition = Vector3.new(snout.X, y, snout.Z)
	tracker.bowDistance += moved
	local bowSpacing = BOW_SPACING * size
	local sprays = math.min(math.floor(tracker.bowDistance / bowSpacing), 4)
	if sprays > 0 then
		tracker.bowDistance -= sprays * bowSpacing
		tracker.bowSpray:Emit(sprays)
	end
end

-- A point `fraction` of the way from the middle to the snout, along the body.
local function probePosition(position: Vector3, look: Vector3, half: number, fraction: number): Vector3
	return position + look * (fraction * half)
end

-- Probes cross the drawn surface, swell included, so splashes match what the camera sees. A
-- splash's strength is the probe's vertical speed against what's fast for the shark's size.
local function checkProbe(
	tracker: Tracker,
	probeIndex: number,
	shark: BasePart,
	position: Vector3,
	velocity: Vector3,
	interval: number,
	now: number,
	cameraPosition: Vector3
)
	local probe = tracker.probes[probeIndex]
	local y = position.Y - Surface.drawnHeight(position.X, position.Z, now)
	local hysteresis = WaterConfig.CROSSING_HYSTERESIS
	local newSide = probe.side
	if probe.side < 0 and y > hysteresis then
		newSide = 1
	elseif probe.side > 0 and y < -hysteresis then
		newSide = -1
	end
	if newSide ~= probe.side then
		probe.side = newSide
		local verticalSpeed = (y - probe.lastY) / math.max(interval, 1e-3)
		local length, weight = measure(shark)
		-- Big sharks move this much faster (shark-movement's speeds), so their splashes are read against it.
		local pace = math.sqrt(length / REFERENCE)
		if
			math.abs(verticalSpeed) >= WaterConfig.SPLASH_MIN_SPEED * pace
			and now - probe.lastSplash >= WaterConfig.SPLASH_COOLDOWN
		then
			probe.lastSplash = now
			-- A boosting shark moves about 5 studs between checks: splash where the path crossed.
			local crossing = position
			if (probe.lastY > 0) ~= (y > 0) then
				local t = math.clamp(probe.lastY / (probe.lastY - y), 0, 1)
				crossing = probe.lastPosition:Lerp(position, t)
			end
			local strength = math.clamp(math.abs(verticalSpeed) / (WaterConfig.SPLASH_FULL_SPEED * pace), 0, 1)
			if newSide < 0 then
				local cframe = shark.CFrame
				enter(
					tracker,
					probeIndex,
					cframe.LookVector,
					cframe.Position,
					velocity,
					crossing,
					strength,
					length,
					weight,
					now,
					cameraPosition
				)
			else
				leave(tracker, crossing, strength, weight, now, cameraPosition)
			end
		end
	end
	probe.lastY = y
	probe.lastPosition = position
end

function Splashes.update(dt: number, now: number, cameraPosition: Vector3, sharks: { BasePart }, count: number)
	frame += 1
	checkTimer += dt
	local check = checkTimer >= CHECK_INTERVAL
	local interval = checkTimer
	if check then
		checkTimer = 0
	end
	for _, jet in jets do
		if jet.active and now >= jet.at then
			jet.active = false
			burst(jet.x, jet.z, jet.strength, JET, jet.scale, 1, false, now, cameraPosition)
		end
	end
	if STUDIO then
		-- Studio's hook, for its pictures: Workspace's DevSplash (a Vector3: x, the splash's size ratio, z) throws a
		-- splash there, of DevSplashStyle (1 a dive, 2 between, 3 a flop, 4 leaving, 5 a jet; 2 if unset) at
		-- DevSplashStrength (1 if unset).
		-- (and DevHeaveAge, while set, holds every heave at that age)
		local heaveAge: any = Workspace:GetAttribute("DevHeaveAge")
		Ripples.hold(if type(heaveAge) == "number" then heaveAge else nil)
		local asked = Workspace:GetAttribute("DevSplash")
		if typeof(asked) == "Vector3" then
			Workspace:SetAttribute("DevSplash", nil)
			local style: any = Workspace:GetAttribute("DevSplashStyle")
			local strength: any = Workspace:GetAttribute("DevSplashStrength")
			local hard: number = if type(strength) == "number" then math.clamp(strength, 0, 1) else 1
			local kind: number = if type(style) == "number" then math.clamp(style // 1, DIVE, JET) else BETWEEN
			burst(asked.X, asked.Z, hard, kind, asked.Y, 1, true, now, cameraPosition)
			-- and its heave, as an entry of that kind by a shark that size makes it (a leap's mound for leaving)
			if ripplesOn and kind ~= JET then
				local weight = asked.Y * REFERENCE
				local flop = if kind == DIVE then 0 elseif kind == FLOP then 1 else 0.5
				local deep = WaterConfig.RIPPLE_DIVE_SHARE + (1 - WaterConfig.RIPPLE_DIVE_SHARE) * flop
				local depth = WaterConfig.RIPPLE_HEAVE * weight * hard
				if kind == EXIT then
					heave(asked.X, asked.Z, 0, 0, 0, depth * WaterConfig.RIPPLE_EXIT_SHARE, weight, 0.6, now)
				else
					heave(asked.X, asked.Z, 0, 0, 0, -depth * deep, weight, 0.6 + 0.4 * flop, now)
				end
			end
		end
	end
	if frame % 60 == 0 then
		for shark, tracker in trackers do
			if frame - tracker.lastSeen > FORGET_AFTER then
				forget(shark, tracker)
			end
		end
	end
	for index = 1, count do
		local shark = sharks[index]
		local tracker = trackers[shark] or newTracker(shark)
		if shark.Size.Z ~= tracker.sizedFor then
			-- New, or grown: size its wake for its body.
			fitWake(tracker, shark)
		end
		local cframe = shark.CFrame
		local position = cframe.Position
		local look = cframe.LookVector
		local half = shark.Size.Z * 0.5
		if tracker.lastSeen ~= frame - 1 then
			-- New, or back from hiding: start fresh so a teleport isn't read as a crossing.
			for probeIndex, probe in tracker.probes do
				local probeAt = probePosition(position, look, half, PROBES[probeIndex])
				probe.lastY = probeAt.Y - Surface.drawnHeight(probeAt.X, probeAt.Z, now)
				probe.side = if probe.lastY >= 0 then 1 else -1
				probe.lastPosition = probeAt
			end
			tracker.lastX = position.X
			tracker.lastY = position.Y
			tracker.lastZ = position.Z
			tracker.checkPosition = position
			tracker.velX, tracker.velY, tracker.velZ = 0, 0, 0
			tracker.foamDistance = 0
			tracker.bowDistance = 0
			tracker.bubbleDistance = 0
			setWake(tracker, false, false)
			tracker.vTrail:Clear()
			tracker.foamTrail:Clear()
		else
			updateWake(tracker, position, look, half, dt, now)
			if check then
				local velocity = (position - tracker.checkPosition) / math.max(interval, 1e-3)
				tracker.checkPosition = position
				for probeIndex = 1, #PROBES do
					local probeAt = probePosition(position, look, half, PROBES[probeIndex])
					checkProbe(tracker, probeIndex, shark, probeAt, velocity, interval, now, cameraPosition)
				end
			end
		end
		tracker.lastSeen = frame
	end
end

return Splashes
