--!strict
-- Spec: wiki/systems/water.md (Splashes and wakes)
-- Detects sharks crossing the drawn surface at probes along each body, from positions the client
-- already has, and plays pooled particle bursts shaped after real footage: a skirt of streaky spray
-- sheets with droplets and mist thrown up, a ring of lace and lingering foam left on the water
-- (Foam, which rides the swell), and bubbles dragged under. Wakes follow footage too: at cruising
-- speed a fin leaves a V of light-catching ridges with no foam; fast, the wake turns white, with a
-- foam strip, foam patches that age from churn to lace, and spray off the bow. Underwater, fast
-- sharks trail bubbles. No remote events.
-- The ring and the wake's foam patches, which are short-lived, are given the surface's vertical
-- speed and acceleration where they land, so they ride the swell for the few seconds they last.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local Foam = require(script.Parent.Foam)
local FxTextures = require(script.Parent.FxTextures)
local Ripples = require(script.Parent.Ripples)
local Surface = require(script.Parent.Surface)

local CHECK_INTERVAL = 1 / WaterConfig.SPLASH_CHECK_HZ
local PROBES = WaterConfig.SPLASH_PROBES
local PROBE_SHARE = 1 / #PROBES
local FOAM_SPACING = WaterConfig.WAKE_FOAM_SPACING
local FOAM_SPEED = WaterConfig.WAKE_FOAM_SPEED
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local WHITE = Color3.fromRGB(235, 245, 255)
-- Splash bubbles start this far under the surface, so they rise and fade before reaching the air.
local BUBBLE_DEPTH = 4
local BOW_SPACING = 2.5
local CLOSE_TO_CAMERA = 12
local MAX_WAKE_FOAM_RATE = 20
local TRAIL_BUBBLE_SPACING = 2
local TRAIL_BUBBLE_DEPTH = 5
-- A fin's V opens at the Kelvin angle, about 19.5° each side, within these half-widths.
local KELVIN = math.tan(math.rad(19.5))
local V_MIN_HALF_WIDTH = 3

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
}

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
	foamDistance: number,
	bowDistance: number,
	bubbleDistance: number,
	wake: boolean,
	fast: boolean,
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

local holder: Part
local rigs: { Rig } = {}
local trackers: { [BasePart]: Tracker } = {}
local sheetSizes: { NumberSequence } = {}
local sheetHeights = { 4, 7, 10 }
local dropletSpeeds: { NumberRange } = {}
local spraySpeeds: { NumberRange } = {}
local ringSizes: { NumberSequence } = {}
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

local function newRig(index: number): Rig
	local attachment = newAttachment("Splash" .. index)
	local high = newAttachment("SplashHigh" .. index)
	local under = newAttachment("SplashUnder" .. index)

	-- Sheets: the skirt of streaky spray thrown up around the body, upright and facing the camera.
	-- The sheet texture's base is at its bottom edge, so the sheets sit centred above the water.
	local sheets = emitter(high, FxTextures.FxSheet)
	sheets.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
	sheets.Speed = NumberRange.new(0.5, 2)
	sheets.SpreadAngle = Vector2.new(25, 25)
	sheets.Lifetime = NumberRange.new(0.8, 1.2)
	sheets.Size = sheetSizes[2]
	sheets.Transparency = fadeSequence(0.05, 0.45)
	sheets.Rotation = NumberRange.new(-8, 8)
	sheets.LightEmission = 0.15
	sheets.ZOffset = 0.4

	-- Droplets: stretched along their flight, flung up and out, falling under gravity.
	local droplets = emitter(attachment, FxTextures.FxDroplet)
	droplets.EmissionDirection = Enum.NormalId.Top
	droplets.Orientation = Enum.ParticleOrientation.VelocityParallel
	droplets.SpreadAngle = Vector2.new(35, 35)
	droplets.Acceleration = Vector3.new(0, -90, 0)
	droplets.Drag = 0.6
	droplets.Lifetime = NumberRange.new(0.8, 1.4)
	droplets.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.5, 0.2),
		NumberSequenceKeypoint.new(1, 0.3, 0.1),
	})
	droplets.Transparency = fadeSequence(0, 0.7)
	droplets.LightEmission = 0.25

	-- Spray: clusters of fine droplets that spread and hang a moment.
	local spray = emitter(attachment, FxTextures.FxSpray)
	spray.EmissionDirection = Enum.NormalId.Top
	spray.SpreadAngle = Vector2.new(45, 45)
	spray.Acceleration = Vector3.new(0, -45, 0)
	spray.Drag = 1.5
	spray.Lifetime = NumberRange.new(0.7, 1.1)
	spray.Size = sequence(1.5, 5)
	spray.Transparency = fadeSequence(0.1, 0.5)
	spray.Rotation = NumberRange.new(0, 360)
	spray.LightEmission = 0.2

	-- Mist: a few large, faint, slow puffs that give the splash volume.
	local mist = emitter(attachment, SMOKE)
	mist.EmissionDirection = Enum.NormalId.Top
	mist.Speed = NumberRange.new(2, 5)
	mist.SpreadAngle = Vector2.new(40, 40)
	mist.Acceleration = Vector3.new(0, 2, 0)
	mist.Drag = 1
	mist.Lifetime = NumberRange.new(1.6, 2.6)
	mist.Size = sequence(5, 14)
	mist.Transparency = sequence(0.72, 1)
	mist.LightEmission = 0.05

	-- Ring: a ring of foam that spreads out on the water and thins.
	local ring = emitter(attachment, FxTextures.FxFoamRing)
	flat(ring)
	ring.Lifetime = NumberRange.new(2.2, 2.8)
	ring.Size = ringSizes[2]
	ring.Transparency = fadeSequence(0.1, 0.5)
	ring.Rotation = NumberRange.new(0, 360)

	-- Bubbles: dragged down on entry, then rising slowly and fading before they reach the air.
	local bubbles = emitter(under, FxTextures.FxBubble)
	bubbles.EmissionDirection = Enum.NormalId.Bottom
	bubbles.SpreadAngle = Vector2.new(70, 70)
	bubbles.Speed = NumberRange.new(2, 7)
	bubbles.Acceleration = Vector3.new(0, 4, 0)
	bubbles.Drag = 2.5
	bubbles.Lifetime = NumberRange.new(1.6, 2.6)
	bubbles.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.3, 0.2),
		NumberSequenceKeypoint.new(1, 0.45, 0.25),
	})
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
	}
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
		foamDistance = 0,
		bowDistance = 0,
		bubbleDistance = 0,
		wake = false,
		fast = false,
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

	for bucket, height in sheetHeights do
		sheetSizes[bucket] = NumberSequence.new({
			NumberSequenceKeypoint.new(0, height * 0.45),
			NumberSequenceKeypoint.new(0.35, height),
			NumberSequenceKeypoint.new(1, height * 1.1),
		})
	end
	dropletSpeeds = { NumberRange.new(12, 20), NumberRange.new(18, 30), NumberRange.new(26, 42) }
	spraySpeeds = { NumberRange.new(5, 9), NumberRange.new(8, 13), NumberRange.new(11, 18) }
	ringSizes = { sequence(2, 10), sequence(3, 16), sequence(4, 24) }
	for index = 1, WaterConfig.SPLASH_POOL do
		rigs[index] = newRig(index)
	end
end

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
		tracker.foamTrail.Enabled = fast
	end
end

function Splashes.reset()
	for _, tracker in trackers do
		setWake(tracker, false, false)
		tracker.vTrail:Clear()
		tracker.foamTrail:Clear()
		tracker.lastSeen = -1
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

local function share(count: number): number
	return math.max(1, math.round(count * PROBE_SHARE))
end

-- One probe's splash. Its particle counts are a share of a whole splash's budget (about 70 at
-- full strength), so the probes along a body add up to one splash, spread along its length.
function Splashes.splash(position: Vector3, strength: number, downward: boolean, now: number, cameraPosition: Vector3)
	local rig = takeRig(now)
	local bucket = if strength < 0.34 then 1 elseif strength < 0.67 then 2 else 3
	local surface = Surface.drawnHeight(position.X, position.Z, now, cameraPosition)
	rig.attachment.WorldPosition = Vector3.new(position.X, surface + 0.15, position.Z)
	rig.high.WorldPosition = Vector3.new(position.X, surface + sheetHeights[bucket] * 0.4, position.Z)
	rig.under.WorldPosition = Vector3.new(position.X, surface - BUBBLE_DEPTH, position.Z)
	rig.sheets.Size = sheetSizes[bucket]
	rig.droplets.Speed = dropletSpeeds[bucket]
	rig.spray.Speed = spraySpeeds[bucket]
	rig.ring.Size = ringSizes[bucket]
	Surface.ride(rig.ring, position.X, position.Z, now, cameraPosition)
	-- Right by the camera, the sheets and mist would fill the screen white, so they're left out.
	local close = (position - cameraPosition).Magnitude < CLOSE_TO_CAMERA
	if not close then
		rig.sheets:Emit(if strength >= 0.6 then 2 else 1)
		rig.mist:Emit(share(1 + 2 * strength))
	end
	rig.droplets:Emit(share(4 + 18 * strength))
	rig.spray:Emit(share(2 + 5 * strength))
	rig.ring:Emit(1)
	-- Lingering foam rides the swell on its own anchor, ageing from churn to lace.
	Foam.spawn(position.X, position.Z, "splash", strength, now)
	if downward then
		rig.bubbles:Emit(share(4 + 16 * strength))
	end
	if ripplesOn and strength >= WaterConfig.RIPPLE_MIN_STRENGTH then
		Ripples.add(position.X, position.Z, now, strength)
	end
end

function Splashes.cameraBubbles(cameraPosition: Vector3, now: number)
	local rig = takeRig(now)
	rig.under.WorldPosition = cameraPosition - Vector3.new(0, 1, 0)
	rig.bubbles:Emit(30)
end

-- look and half: the shark's facing and half its length, for the points along its body.
local function updateWake(
	tracker: Tracker,
	position: Vector3,
	look: Vector3,
	half: number,
	dt: number,
	now: number,
	cameraPosition: Vector3
)
	local dx = position.X - tracker.lastX
	local dy = position.Y - tracker.lastY
	local dz = position.Z - tracker.lastZ
	tracker.lastX = position.X
	tracker.lastY = position.Y
	tracker.lastZ = position.Z
	local moved = math.sqrt(dx * dx + dz * dz)
	local speed = moved / math.max(dt, 1e-3)
	local travelled = math.sqrt(moved * moved + dy * dy)
	local surface = Surface.drawnHeight(position.X, position.Z, now, cameraPosition)
	local depth = surface - position.Y

	-- Bubbles behind a fast shark well under the surface.
	local swimSpeed = travelled / math.max(dt, 1e-3)
	if depth > TRAIL_BUBBLE_DEPTH and swimSpeed >= WaterConfig.BUBBLE_TRAIL_SPEED and swimSpeed < 400 then
		tracker.tail.WorldPosition = position - look * (half * 0.9)
		tracker.bubbleDistance += travelled
		local count = math.min(math.floor(tracker.bubbleDistance / TRAIL_BUBBLE_SPACING), 6)
		if count > 0 then
			tracker.bubbleDistance -= count * TRAIL_BUBBLE_SPACING
			tracker.bubbleTrail:Emit(count)
		end
	else
		tracker.bubbleDistance = 0
	end

	local on = depth >= -1 and depth <= WaterConfig.WAKE_DEPTH and speed >= WaterConfig.WAKE_MIN_SPEED and speed < 400
	local fast = on and speed >= (if tracker.fast then FOAM_SPEED * 0.8 else FOAM_SPEED)
	setWake(tracker, on, fast)
	if not on then
		tracker.foamDistance = 0
		tracker.bowDistance = 0
		return
	end
	local sideX = -dz / moved
	local sideZ = dx / moved
	local y = surface + 0.12
	local vHalf =
		math.clamp(speed * WaterConfig.WAKE_V_LIFETIME * KELVIN, V_MIN_HALF_WIDTH, WaterConfig.WAKE_V_HALF_WIDTH)
	tracker.v0.WorldPosition = Vector3.new(position.X + sideX * vHalf, y, position.Z + sideZ * vHalf)
	tracker.v1.WorldPosition = Vector3.new(position.X - sideX * vHalf, y, position.Z - sideZ * vHalf)
	if not fast then
		tracker.foamDistance = 0
		tracker.bowDistance = 0
		return
	end
	local foamHalf = WaterConfig.WAKE_FOAM_HALF_WIDTH
	tracker.foam0.WorldPosition = Vector3.new(position.X + sideX * foamHalf, y + 0.03, position.Z + sideZ * foamHalf)
	tracker.foam1.WorldPosition = Vector3.new(position.X - sideX * foamHalf, y + 0.03, position.Z - sideZ * foamHalf)
	tracker.centre.WorldPosition = Vector3.new(position.X, y, position.Z)
	-- Foam and spray by distance, not time, keep the wake's density the same at any speed, up to a
	-- cap on foam patches a second.
	local spacing = math.max(FOAM_SPACING, speed / MAX_WAKE_FOAM_RATE)
	tracker.foamDistance += moved
	local count = math.min(math.floor(tracker.foamDistance / spacing), 4)
	if count > 0 then
		tracker.foamDistance -= count * spacing
		Surface.ride(tracker.wakeFoam, position.X, position.Z, now, cameraPosition)
		tracker.wakeFoam:Emit(count)
	end
	local snout = position + look * (half * 0.9)
	tracker.bow.WorldPosition = Vector3.new(snout.X, y, snout.Z)
	tracker.bowDistance += moved
	local sprays = math.min(math.floor(tracker.bowDistance / BOW_SPACING), 4)
	if sprays > 0 then
		tracker.bowDistance -= sprays * BOW_SPACING
		tracker.bowSpray:Emit(sprays)
	end
end

-- A point `fraction` of the way from the middle to the snout, along the body.
local function probePosition(position: Vector3, look: Vector3, half: number, fraction: number): Vector3
	return position + look * (fraction * half)
end

-- Probes cross the drawn surface, swell included, so splashes match what the camera sees.
local function checkProbe(probe: Probe, position: Vector3, interval: number, now: number, cameraPosition: Vector3)
	local y = position.Y - Surface.drawnHeight(position.X, position.Z, now, cameraPosition)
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
		if
			math.abs(verticalSpeed) >= WaterConfig.SPLASH_MIN_SPEED
			and now - probe.lastSplash >= WaterConfig.SPLASH_COOLDOWN
		then
			probe.lastSplash = now
			-- A boosting shark moves about 5 studs between checks: splash where the path crossed.
			local crossing = position
			if (probe.lastY > 0) ~= (y > 0) then
				local t = math.clamp(probe.lastY / (probe.lastY - y), 0, 1)
				crossing = probe.lastPosition:Lerp(position, t)
			end
			local strength = math.clamp(math.abs(verticalSpeed) / WaterConfig.SPLASH_FULL_SPEED, 0, 1)
			Splashes.splash(crossing, strength, newSide < 0, now, cameraPosition)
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
	for index = 1, count do
		local shark = sharks[index]
		local tracker = trackers[shark] or newTracker(shark)
		local cframe = shark.CFrame
		local position = cframe.Position
		local look = cframe.LookVector
		local half = shark.Size.Z * 0.5
		if tracker.lastSeen ~= frame - 1 then
			-- New, or back from hiding: start fresh so a teleport isn't read as a crossing.
			for probeIndex, probe in tracker.probes do
				local probeAt = probePosition(position, look, half, PROBES[probeIndex])
				probe.lastY = probeAt.Y - Surface.drawnHeight(probeAt.X, probeAt.Z, now, cameraPosition)
				probe.side = if probe.lastY >= 0 then 1 else -1
				probe.lastPosition = probeAt
			end
			tracker.lastX = position.X
			tracker.lastY = position.Y
			tracker.lastZ = position.Z
			tracker.foamDistance = 0
			tracker.bowDistance = 0
			tracker.bubbleDistance = 0
			setWake(tracker, false, false)
			tracker.vTrail:Clear()
			tracker.foamTrail:Clear()
		else
			updateWake(tracker, position, look, half, dt, now, cameraPosition)
			if check then
				for probeIndex, probe in tracker.probes do
					local probeAt = probePosition(position, look, half, PROBES[probeIndex])
					checkProbe(probe, probeAt, interval, now, cameraPosition)
				end
			end
		end
		tracker.lastSeen = frame
	end
end

return Splashes
