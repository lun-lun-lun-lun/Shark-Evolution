--!strict
-- Spec: wiki/systems/water.md (Whitecaps)
-- Where the swell's waves add up to a tall crest, the crest breaks: a line of foam along it and
-- spray blown off downwind. Water tiers 1 and 2 only. A few random points a second are tested ahead of a camera above water,
-- so whitecaps come and go on the crests in view. Costs a few swell samples a frame.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))
local Swell = require(Shared.Water.Swell)
local FxTextures = require(script.Parent.FxTextures)
local Surface = require(script.Parent.Surface)

local SEA = WaterConfig.SEA_LEVEL_Y
local THRESHOLD = WaterConfig.WHITECAP_THRESHOLD * Swell.amplitudeSum()
local INTERVAL = 1 / WaterConfig.WHITECAP_HZ
local RADIUS = WaterConfig.WHITECAP_RADIUS
local NEAR = 15
-- The wind blows along the first wave, so crests run across it.
local WIND = Vector3.new(WaterConfig.WAVE_DIR_X[1], 0, WaterConfig.WAVE_DIR_Z[1]).Unit
local ALONG_CREST = Vector3.new(-WIND.Z, 0, WIND.X)
local FOAM_PER_CREST = 3
local CREST_SPREAD = 8

local holder: Part
local foamAt: Attachment
local sprayAt: Attachment
local foam: ParticleEmitter
local spray: ParticleEmitter
local timer = 0
local random = Random.new(11)

local Whitecaps = {}

local function fadeSequence(hold: number, holdUntil: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, math.min(hold + 0.3, 1)),
		NumberSequenceKeypoint.new(0.1, hold),
		NumberSequenceKeypoint.new(holdUntil, hold + (1 - hold) * 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
end

local function newAttachment(name: string): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	attachment.Parent = holder
	return attachment
end

function Whitecaps.init()
	holder = Instance.new("Part")
	holder.Name = "WhitecapHolder"
	holder.Anchored = true
	holder.CanCollide = false
	holder.CanQuery = false
	holder.CanTouch = false
	holder.Transparency = 1
	holder.Size = Vector3.one
	holder.CFrame = CFrame.identity
	holder.Parent = Workspace

	foamAt = newAttachment("WhitecapFoam")
	foam = Instance.new("ParticleEmitter")
	foam.Texture = FxTextures.FxFoam
	foam.Rate = 0
	foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	foam.SpreadAngle = Vector2.zero
	foam.Lifetime = NumberRange.new(2, 3)
	foam.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 4, 1),
		NumberSequenceKeypoint.new(1, 10, 2),
	})
	foam.Transparency = fadeSequence(0.15, 0.45)
	foam.Rotation = NumberRange.new(0, 360)
	foam.RotSpeed = NumberRange.new(-5, 5)
	foam.LightInfluence = 1
	foam.LockedToPart = false
	foam.Parent = foamAt

	-- Spray torn off the crest and blown downwind.
	sprayAt = newAttachment("WhitecapSpray")
	spray = Instance.new("ParticleEmitter")
	spray.Texture = FxTextures.FxSpray
	spray.Rate = 0
	spray.EmissionDirection = Enum.NormalId.Top
	spray.SpreadAngle = Vector2.new(30, 30)
	spray.Speed = NumberRange.new(4, 9)
	spray.Acceleration = WIND * 14 + Vector3.new(0, -35, 0)
	spray.Drag = 1.2
	spray.Lifetime = NumberRange.new(0.6, 1.1)
	spray.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1.5),
		NumberSequenceKeypoint.new(1, 4.5),
	})
	spray.Transparency = fadeSequence(0.2, 0.4)
	spray.Rotation = NumberRange.new(0, 360)
	spray.LightEmission = 0.2
	spray.LightInfluence = 1
	spray.LockedToPart = false
	spray.Parent = sprayAt
end

local function breakCrest(x: number, z: number, surface: number, now: number, cameraPosition: Vector3)
	local crest = Vector3.new(x, surface, z)
	for _ = 1, FOAM_PER_CREST do
		local at = crest
			+ ALONG_CREST * random:NextNumber(-CREST_SPREAD, CREST_SPREAD)
			+ WIND * random:NextNumber(-2, 2)
		local height = Surface.drawnHeight(at.X, at.Z, now, cameraPosition)
		foamAt.WorldPosition = Vector3.new(at.X, height + 0.2, at.Z)
		Surface.ride(foam, at.X, at.Z, now, cameraPosition)
		foam:Emit(1)
	end
	sprayAt.WorldPosition = crest + Vector3.new(0, 0.6, 0)
	spray:Emit(2)
end

function Whitecaps.update(dt: number, now: number, cameraCFrame: CFrame)
	local position = cameraCFrame.Position
	if not Surface.hasSwell() or Surface.currentTier() < 1 or position.Y < SEA then
		timer = 0
		return
	end
	timer = math.min(timer + dt, 4 * INTERVAL)
	local look = cameraCFrame.LookVector
	local heading = math.atan2(look.Z, look.X)
	while timer >= INTERVAL do
		timer -= INTERVAL
		local angle = heading + random:NextNumber(-0.9, 0.9)
		local radius = random:NextNumber(NEAR, RADIUS)
		local x = position.X + radius * math.cos(angle)
		local z = position.Z + radius * math.sin(angle)
		local surface = Surface.drawnHeight(x, z, now, position)
		if surface - SEA >= THRESHOLD then
			breakCrest(x, z, surface, now, position)
		end
	end
end

function Whitecaps.reset()
	timer = 0
	foam:Clear()
	spray:Clear()
end

return Whitecaps
