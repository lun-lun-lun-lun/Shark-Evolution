--!strict
-- Spec: wiki/systems/water.md (Splashes and wakes)
-- Detects sharks crossing sea level from positions the client already has, and plays pooled
-- particle bursts. No remote events. Particle textures are Roblox's built-in rbxasset ones, so the
-- prototype needs no uploads.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local Ripples = require(script.Parent.Ripples)
local SurfaceTiles = require(script.Parent.SurfaceTiles)

local SEA = WaterConfig.SEA_LEVEL_Y
local CHECK_INTERVAL = 1 / WaterConfig.SPLASH_CHECK_HZ
local WAKE_HALF_WIDTH = 1.8

local SMOKE_TEXTURE = "rbxasset://textures/particles/smoke_main.dds"
local SPARKLE_TEXTURE = "rbxasset://textures/particles/sparkles_main.dds"
local RING_TEXTURE = "rbxasset://textures/particles/explosion01_shockwave_main.dds"

type Rig = {
	attachment: Attachment,
	spray: ParticleEmitter,
	foam: ParticleEmitter,
	bubbles: ParticleEmitter,
	ring: ParticleEmitter,
	usedAt: number,
}

type Tracker = {
	side: number,
	lastY: number,
	lastX: number,
	lastZ: number,
	lastSplash: number,
	lastSeen: number,
	wake0: Attachment,
	wake1: Attachment,
	trail: Trail,
}

local holder: Part
local rigs: { Rig } = {}
local trackers: { [BasePart]: Tracker } = {}
local ringSizes: { NumberSequence } = {}
local sprayRanges: { NumberRange } = {}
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
	particles.Parent = parent
	return particles
end

local function newRig(index: number): Rig
	local attachment = Instance.new("Attachment")
	attachment.Name = "Splash" .. index
	attachment.Parent = holder

	local spray = emitter(attachment, SMOKE_TEXTURE)
	spray.EmissionDirection = Enum.NormalId.Top
	spray.SpreadAngle = Vector2.new(22, 22)
	spray.Acceleration = Vector3.new(0, -90, 0)
	spray.Drag = 1.2
	spray.Lifetime = NumberRange.new(0.5, 0.9)
	spray.Size = sequence(0.8, 2.4)
	spray.Transparency = sequence(0.1, 1)
	spray.Color = ColorSequence.new(Color3.fromRGB(235, 245, 255))
	spray.Rotation = NumberRange.new(0, 360)
	spray.RotSpeed = NumberRange.new(-60, 60)

	local foam = emitter(attachment, SMOKE_TEXTURE)
	foam.EmissionDirection = Enum.NormalId.Top
	foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	foam.Speed = NumberRange.new(0.05)
	foam.SpreadAngle = Vector2.zero
	foam.Lifetime = NumberRange.new(1.2, 1.6)
	foam.Size = sequence(2.5, 7)
	foam.Transparency = sequence(0.25, 1)
	foam.Color = ColorSequence.new(Color3.fromRGB(245, 250, 255))
	foam.Rotation = NumberRange.new(0, 360)

	local bubbles = emitter(attachment, SPARKLE_TEXTURE)
	bubbles.EmissionDirection = Enum.NormalId.Bottom
	bubbles.SpreadAngle = Vector2.new(60, 60)
	bubbles.Speed = NumberRange.new(4, 9)
	bubbles.Acceleration = Vector3.new(0, 16, 0)
	bubbles.Drag = 2
	bubbles.Lifetime = NumberRange.new(1, 1.6)
	bubbles.Size = NumberSequence.new(0.35)
	bubbles.Transparency = sequence(0.2, 1)
	bubbles.Color = ColorSequence.new(Color3.fromRGB(220, 240, 255))

	local ring = emitter(attachment, RING_TEXTURE)
	ring.EmissionDirection = Enum.NormalId.Top
	ring.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	ring.Speed = NumberRange.new(0.05)
	ring.SpreadAngle = Vector2.zero
	ring.Lifetime = NumberRange.new(1.5)
	ring.Size = ringSizes[2]
	ring.Transparency = sequence(0.15, 1)
	ring.Color = ColorSequence.new(Color3.fromRGB(225, 242, 255))
	ring.LightEmission = 0.2

	return { attachment = attachment, spray = spray, foam = foam, bubbles = bubbles, ring = ring, usedAt = -math.huge }
end

local function newTracker(shark: BasePart): Tracker
	local wake0 = Instance.new("Attachment")
	wake0.Name = shark.Name .. "Wake0"
	wake0.Parent = holder
	local wake1 = Instance.new("Attachment")
	wake1.Name = shark.Name .. "Wake1"
	wake1.Parent = holder
	local trail = Instance.new("Trail")
	trail.Attachment0 = wake0
	trail.Attachment1 = wake1
	trail.FaceCamera = false
	trail.Lifetime = 1
	trail.MinLength = 0.2
	trail.LightInfluence = 1
	trail.Color = ColorSequence.new(Color3.fromRGB(240, 248, 255))
	trail.Transparency = sequence(0.3, 1)
	trail.WidthScale = sequence(1, 2.2)
	trail.Enabled = false
	trail.Parent = holder
	local tracker: Tracker = {
		side = 0,
		lastY = 0,
		lastX = 0,
		lastZ = 0,
		lastSplash = -math.huge,
		lastSeen = -1,
		wake0 = wake0,
		wake1 = wake1,
		trail = trail,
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

	ringSizes = { sequence(1.5, 8), sequence(1.5, 14), sequence(1.5, 22) }
	sprayRanges = { NumberRange.new(10, 18), NumberRange.new(16, 28), NumberRange.new(24, 40) }
	for index = 1, WaterConfig.SPLASH_POOL do
		rigs[index] = newRig(index)
	end
end

function Splashes.setRipples(enabled: boolean)
	ripplesOn = enabled
end

function Splashes.reset()
	for _, tracker in trackers do
		tracker.trail.Enabled = false
		tracker.trail:Clear()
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

function Splashes.splash(
	x: number,
	z: number,
	strength: number,
	downward: boolean,
	now: number,
	cameraPosition: Vector3
)
	local rig = takeRig(now)
	local bucket = if strength < 0.34 then 1 elseif strength < 0.67 then 2 else 3
	rig.attachment.WorldPosition = Vector3.new(x, SurfaceTiles.drawnHeight(x, z, now, cameraPosition) + 0.15, z)
	rig.spray.Speed = sprayRanges[bucket]
	rig.ring.Size = ringSizes[bucket]
	rig.spray:Emit(math.round(3 + 9 * strength))
	rig.foam:Emit(math.round(1 + 3 * strength))
	rig.ring:Emit(1)
	if downward then
		rig.bubbles:Emit(math.round(2 + 6 * strength))
	end
	if ripplesOn and strength >= WaterConfig.RIPPLE_MIN_STRENGTH then
		Ripples.add(x, z, now, strength)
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
	if tracker.trail.Enabled ~= on then
		tracker.trail.Enabled = on
	end
	if on then
		local sideX = -dz / moved * WAKE_HALF_WIDTH
		local sideZ = dx / moved * WAKE_HALF_WIDTH
		local surface = SurfaceTiles.drawnHeight(position.X, position.Z, now, cameraPosition) + 0.12
		tracker.wake0.WorldPosition = Vector3.new(position.X + sideX, surface, position.Z + sideZ)
		tracker.wake1.WorldPosition = Vector3.new(position.X - sideX, surface, position.Z - sideZ)
	end
end

function Splashes.update(dt: number, now: number, cameraPosition: Vector3, sharks: { BasePart }, count: number)
	frame += 1
	checkTimer += dt
	local check = checkTimer >= CHECK_INTERVAL
	local interval = checkTimer
	if check then
		checkTimer = 0
	end
	local hysteresis = WaterConfig.CROSSING_HYSTERESIS
	for index = 1, count do
		local shark = sharks[index]
		local tracker = trackers[shark] or newTracker(shark)
		local position = shark.Position
		local y = position.Y - SEA
		if tracker.lastSeen ~= frame - 1 then
			-- New, or back from hiding: start fresh so a teleport isn't read as a crossing.
			tracker.side = if y >= 0 then 1 else -1
			tracker.lastY = y
			tracker.lastX = position.X
			tracker.lastZ = position.Z
			tracker.trail.Enabled = false
			tracker.trail:Clear()
		else
			updateWake(tracker, position, dt, now, cameraPosition)
			if check then
				local newSide = tracker.side
				if tracker.side < 0 and y > hysteresis then
					newSide = 1
				elseif tracker.side > 0 and y < -hysteresis then
					newSide = -1
				end
				if newSide ~= tracker.side then
					tracker.side = newSide
					local verticalSpeed = (y - tracker.lastY) / math.max(interval, 1e-3)
					if
						math.abs(verticalSpeed) >= WaterConfig.SPLASH_MIN_SPEED
						and now - tracker.lastSplash >= WaterConfig.SPLASH_COOLDOWN
					then
						tracker.lastSplash = now
						local strength = math.clamp(math.abs(verticalSpeed) / WaterConfig.SPLASH_FULL_SPEED, 0, 1)
						Splashes.splash(position.X, position.Z, strength, newSide < 0, now, cameraPosition)
					end
				end
				tracker.lastY = y
			end
		end
		tracker.lastSeen = frame
	end
end

return Splashes
