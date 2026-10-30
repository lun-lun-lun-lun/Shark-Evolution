--!strict
-- Spec: wiki/systems/water.md (Splashes and wakes)
-- Detects sharks crossing sea level at probes along each body, from positions the client already
-- has, and plays pooled six-layer particle bursts. Wakes are two soft Trails plus foam dropped per
-- stud travelled. No remote events. Textures are Roblox's built-in rbxasset ones, so the prototype
-- needs no uploads.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local Ripples = require(script.Parent.Ripples)
local SurfaceTiles = require(script.Parent.SurfaceTiles)

local SEA = WaterConfig.SEA_LEVEL_Y
local CHECK_INTERVAL = 1 / WaterConfig.SPLASH_CHECK_HZ
local PROBES = WaterConfig.SPLASH_PROBES
local PROBE_SHARE = 1 / #PROBES
local FOAM_LIFETIME = WaterConfig.SPLASH_FOAM_LIFETIME
local FOAM_SPACING = WaterConfig.WAKE_FOAM_SPACING

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local RING = "rbxasset://textures/particles/explosion01_shockwave_main.dds"
local CORE = "rbxasset://textures/particles/explosion01_core_main.dds"
local WHITE = Color3.fromRGB(235, 245, 255)

type Rig = {
	attachment: Attachment,
	core: ParticleEmitter,
	droplets: ParticleEmitter,
	mist: ParticleEmitter,
	ring: ParticleEmitter,
	foam: ParticleEmitter,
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
	lastZ: number,
	lastSeen: number,
	foamDistance: number,
	outer0: Attachment,
	outer1: Attachment,
	inner0: Attachment,
	inner1: Attachment,
	centre: Attachment,
	outerTrail: Trail,
	innerTrail: Trail,
	wakeFoam: ParticleEmitter,
}

local holder: Part
local rigs: { Rig } = {}
local trackers: { [BasePart]: Tracker } = {}
local coreSizes: { NumberSequence } = {}
local ringSizes: { NumberSequence } = {}
local dropletSpeeds: { NumberRange } = {}
local checkTimer = 0
local frame = 0
local ripplesOn = false

local Splashes = {}

local function sequence(from: number, to: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, from), NumberSequenceKeypoint.new(1, to) })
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

local function flat(particles: ParticleEmitter)
	particles.EmissionDirection = Enum.NormalId.Top
	particles.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	particles.Speed = NumberRange.new(0.05)
	particles.SpreadAngle = Vector2.zero
end

local function newRig(index: number): Rig
	local attachment = Instance.new("Attachment")
	attachment.Name = "Splash" .. index
	attachment.Parent = holder

	-- Core: a short bright burst at the point of impact.
	local core = emitter(attachment, CORE)
	core.Speed = NumberRange.new(0)
	core.Lifetime = NumberRange.new(0.35, 0.5)
	core.Size = coreSizes[2]
	core.Transparency = sequence(0.15, 1)
	core.LightEmission = 0.3
	core.Rotation = NumberRange.new(0, 360)
	core.ZOffset = 0.5

	-- Droplets: stretched along their flight, falling under gravity.
	local droplets = emitter(attachment, SMOKE)
	droplets.EmissionDirection = Enum.NormalId.Top
	droplets.Orientation = Enum.ParticleOrientation.VelocityParallel
	droplets.Squash = NumberSequence.new(1.5)
	droplets.SpreadAngle = Vector2.new(22, 22)
	droplets.Acceleration = Vector3.new(0, -90, 0)
	droplets.Drag = 1.2
	droplets.Lifetime = NumberRange.new(0.5, 0.9)
	droplets.Size = sequence(0.5, 0.25)
	droplets.Transparency = sequence(0.1, 1)

	-- Mist: a few large, faint, slow sprites that give the splash volume.
	local mist = emitter(attachment, SMOKE)
	mist.EmissionDirection = Enum.NormalId.Top
	mist.Speed = NumberRange.new(2, 5)
	mist.SpreadAngle = Vector2.new(40, 40)
	mist.Acceleration = Vector3.new(0, 2, 0)
	mist.Drag = 1
	mist.Lifetime = NumberRange.new(1.2, 1.8)
	mist.Size = sequence(4, 12)
	mist.Transparency = sequence(0.75, 1)
	mist.LightEmission = 0.05

	-- Ring: one flat particle that grows and fades on the water.
	local ring = emitter(attachment, RING)
	flat(ring)
	ring.Lifetime = NumberRange.new(1.5)
	ring.Size = ringSizes[2]
	ring.Transparency = sequence(0.15, 1)
	ring.LightEmission = 0.2

	-- Foam: flat patches that linger and fade by spreading and thinning, never popping.
	local foam = emitter(attachment, SMOKE)
	flat(foam)
	foam.Lifetime = NumberRange.new(FOAM_LIFETIME - 1, FOAM_LIFETIME + 1)
	foam.Size = sequence(2.5, 9)
	foam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.3),
		NumberSequenceKeypoint.new(0.6, 0.55),
		NumberSequenceKeypoint.new(1, 1),
	})
	foam.Rotation = NumberRange.new(0, 360)
	foam.RotSpeed = NumberRange.new(-8, 8)

	-- Bubbles: pushed down on entry, then rising.
	local bubbles = emitter(attachment, SPARKLE)
	bubbles.EmissionDirection = Enum.NormalId.Bottom
	bubbles.SpreadAngle = Vector2.new(60, 60)
	bubbles.Speed = NumberRange.new(4, 9)
	bubbles.Acceleration = Vector3.new(0, 16, 0)
	bubbles.Drag = 2
	bubbles.Lifetime = NumberRange.new(1, 1.6)
	bubbles.Size = NumberSequence.new(0.35)
	bubbles.Transparency = sequence(0.2, 1)

	return {
		attachment = attachment,
		core = core,
		droplets = droplets,
		mist = mist,
		ring = ring,
		foam = foam,
		bubbles = bubbles,
		usedAt = -math.huge,
	}
end

local function wakeAttachment(name: string): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	attachment.Parent = holder
	return attachment
end

local function wakeTrail(
	a0: Attachment,
	a1: Attachment,
	lifetime: number,
	transparency: number,
	widthEnd: number
): Trail
	local trail = Instance.new("Trail")
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	-- A texture with soft, ragged alpha edges; an untextured Trail draws as a solid strip.
	trail.Texture = SMOKE
	trail.TextureMode = Enum.TextureMode.Stretch
	trail.FaceCamera = false
	trail.Lifetime = lifetime
	trail.MinLength = 0.2
	trail.LightInfluence = 1
	trail.LightEmission = 0.1
	trail.Color = ColorSequence.new(WHITE)
	trail.Transparency = sequence(transparency, 1)
	trail.WidthScale = sequence(1, widthEnd)
	trail.Enabled = false
	trail.Parent = holder
	return trail
end

local function newTracker(shark: BasePart): Tracker
	local probes: { Probe } = {}
	for index = 1, #PROBES do
		probes[index] = { side = 0, lastY = 0, lastPosition = Vector3.zero, lastSplash = -math.huge }
	end
	local outer0 = wakeAttachment(shark.Name .. "WakeOuter0")
	local outer1 = wakeAttachment(shark.Name .. "WakeOuter1")
	local inner0 = wakeAttachment(shark.Name .. "WakeInner0")
	local inner1 = wakeAttachment(shark.Name .. "WakeInner1")
	local centre = wakeAttachment(shark.Name .. "WakeCentre")
	local wakeFoam = emitter(centre, SMOKE)
	flat(wakeFoam)
	wakeFoam.Lifetime = NumberRange.new(2, 3)
	wakeFoam.Size = sequence(1.2, 3.5)
	wakeFoam.Transparency = sequence(0.4, 1)
	wakeFoam.Rotation = NumberRange.new(0, 360)
	local tracker: Tracker = {
		probes = probes,
		lastX = 0,
		lastZ = 0,
		lastSeen = -1,
		foamDistance = 0,
		outer0 = outer0,
		outer1 = outer1,
		inner0 = inner0,
		inner1 = inner1,
		centre = centre,
		outerTrail = wakeTrail(outer0, outer1, 1.6, 0.72, 1.8),
		innerTrail = wakeTrail(inner0, inner1, 0.7, 0.35, 0.5),
		wakeFoam = wakeFoam,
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

	coreSizes = { sequence(1.5, 4), sequence(2, 6), sequence(3, 9) }
	ringSizes = { sequence(1.5, 8), sequence(1.5, 14), sequence(1.5, 22) }
	dropletSpeeds = { NumberRange.new(10, 18), NumberRange.new(16, 28), NumberRange.new(24, 40) }
	for index = 1, WaterConfig.SPLASH_POOL do
		rigs[index] = newRig(index)
	end
end

function Splashes.setRipples(enabled: boolean)
	ripplesOn = enabled
end

local function setWake(tracker: Tracker, on: boolean)
	if tracker.outerTrail.Enabled ~= on then
		tracker.outerTrail.Enabled = on
		tracker.innerTrail.Enabled = on
	end
end

function Splashes.reset()
	for _, tracker in trackers do
		setWake(tracker, false)
		tracker.outerTrail:Clear()
		tracker.innerTrail:Clear()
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

-- One probe's splash. Its particle counts are a share of a whole splash's budget (about 25 at
-- full strength), so the probes along a body add up to one splash, spread along its length.
function Splashes.splash(position: Vector3, strength: number, downward: boolean, now: number, cameraPosition: Vector3)
	local rig = takeRig(now)
	local bucket = if strength < 0.34 then 1 elseif strength < 0.67 then 2 else 3
	local surface = SurfaceTiles.drawnHeight(position.X, position.Z, now, cameraPosition)
	rig.attachment.WorldPosition = Vector3.new(position.X, surface + 0.15, position.Z)
	rig.core.Size = coreSizes[bucket]
	rig.droplets.Speed = dropletSpeeds[bucket]
	rig.ring.Size = ringSizes[bucket]
	rig.core:Emit(1)
	rig.ring:Emit(1)
	rig.droplets:Emit(math.max(1, math.round((2 + 8 * strength) * PROBE_SHARE)))
	rig.mist:Emit(math.max(1, math.round((1 + 2 * strength) * PROBE_SHARE)))
	rig.foam:Emit(math.max(1, math.round((1 + 3 * strength) * PROBE_SHARE)))
	if downward then
		rig.bubbles:Emit(math.max(1, math.round((1 + 5 * strength) * PROBE_SHARE)))
	end
	if ripplesOn and strength >= WaterConfig.RIPPLE_MIN_STRENGTH then
		Ripples.add(position.X, position.Z, now, strength)
	end
end

function Splashes.cameraBubbles(cameraPosition: Vector3, now: number)
	local rig = takeRig(now)
	rig.attachment.WorldPosition = cameraPosition - Vector3.new(0, 1, 0)
	rig.bubbles:Emit(10)
end

local function updateWake(tracker: Tracker, position: Vector3, dt: number, now: number, cameraPosition: Vector3)
	local dx = position.X - tracker.lastX
	local dz = position.Z - tracker.lastZ
	tracker.lastX = position.X
	tracker.lastZ = position.Z
	local moved = math.sqrt(dx * dx + dz * dz)
	local speed = moved / math.max(dt, 1e-3)
	local depth = SEA - position.Y
	local on = depth >= 0 and depth <= WaterConfig.WAKE_DEPTH and speed >= WaterConfig.WAKE_MIN_SPEED and speed < 400
	setWake(tracker, on)
	if not on then
		tracker.foamDistance = 0
		return
	end
	local sideX = -dz / moved
	local sideZ = dx / moved
	local surface = SurfaceTiles.drawnHeight(position.X, position.Z, now, cameraPosition) + 0.12
	local outer = WaterConfig.WAKE_OUTER_HALF_WIDTH
	local inner = WaterConfig.WAKE_INNER_HALF_WIDTH
	tracker.outer0.WorldPosition = Vector3.new(position.X + sideX * outer, surface, position.Z + sideZ * outer)
	tracker.outer1.WorldPosition = Vector3.new(position.X - sideX * outer, surface, position.Z - sideZ * outer)
	tracker.inner0.WorldPosition = Vector3.new(position.X + sideX * inner, surface + 0.02, position.Z + sideZ * inner)
	tracker.inner1.WorldPosition = Vector3.new(position.X - sideX * inner, surface + 0.02, position.Z - sideZ * inner)
	tracker.centre.WorldPosition = Vector3.new(position.X, surface, position.Z)
	-- Foam by distance, not time, keeps the wake's density the same at any speed.
	tracker.foamDistance += moved
	local count = math.min(math.floor(tracker.foamDistance / FOAM_SPACING), 4)
	if count > 0 then
		tracker.foamDistance -= count * FOAM_SPACING
		tracker.wakeFoam:Emit(count)
	end
end

local function probePosition(shark: BasePart, fraction: number): Vector3
	return (shark.CFrame * CFrame.new(0, 0, -fraction * shark.Size.Z * 0.5)).Position
end

local function checkProbe(probe: Probe, position: Vector3, interval: number, now: number, cameraPosition: Vector3)
	local y = position.Y - SEA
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
		local position = shark.Position
		if tracker.lastSeen ~= frame - 1 then
			-- New, or back from hiding: start fresh so a teleport isn't read as a crossing.
			for probeIndex, probe in tracker.probes do
				local probeAt = probePosition(shark, PROBES[probeIndex])
				probe.lastY = probeAt.Y - SEA
				probe.side = if probe.lastY >= 0 then 1 else -1
				probe.lastPosition = probeAt
			end
			tracker.lastX = position.X
			tracker.lastZ = position.Z
			tracker.foamDistance = 0
			setWake(tracker, false)
			tracker.outerTrail:Clear()
			tracker.innerTrail:Clear()
		else
			updateWake(tracker, position, dt, now, cameraPosition)
			if check then
				for probeIndex, probe in tracker.probes do
					checkProbe(probe, probePosition(shark, PROBES[probeIndex]), interval, now, cameraPosition)
				end
			end
		end
		tracker.lastSeen = frame
	end
end

return Splashes
