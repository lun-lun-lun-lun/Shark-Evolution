--!strict
-- Spec: wiki/systems/water.md (Whitecaps)
-- Whitecaps: a breaking crest leaves a patch of foam that rides the swell and ages to lace
-- behind it (Foam), and throws spray off downwind. Water tiers 1 and 2 only. WHITECAP_HZ random
-- points a second ahead of a camera above water may break, with a chance that rises steeply from
-- the troughs to the crests: whitecaps come from short wind waves breaking all over a rough sea,
-- most often where the swell lifts and steepens them. Breaking only where the swell's four waves
-- added up past a height left long stretches with none, as such tall crests come in groups
-- (Studio, 2026-10-31). Costs a few swell samples a frame.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))
local Swell = require(Shared.Water.Swell)
local Foam = require(script.Parent.Foam)
local FxTextures = require(script.Parent.FxTextures)
local Surface = require(script.Parent.Surface)

local SEA = WaterConfig.SEA_LEVEL_Y
local SUM = Swell.amplitudeSum()
local CHANCE = WaterConfig.WHITECAP_CHANCE
local INTERVAL = 1 / WaterConfig.WHITECAP_HZ
local RADIUS = WaterConfig.WHITECAP_RADIUS
local NEAR = 15
-- The wind blows along the first wave, which carries the spray.
local WIND = Vector3.new(WaterConfig.WAVE_DIR_X[1], 0, WaterConfig.WAVE_DIR_Z[1]).Unit

local holder: Part
local sprayAt: Attachment
local spray: ParticleEmitter
local timer = 0
local random = Random.new(11)
-- Spray waiting for a frame of its own: an emitter emits where its attachment is at its next
-- particle update, so two crests breaking in one frame would both throw spray from the second.
local WAITING_MOST = 4
local waiting: { Vector3 } = table.create(WAITING_MOST)
local sprayedAt = -math.huge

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

local function throwSpray(at: Vector3, now: number)
	sprayAt.WorldPosition = at
	spray:Emit(2)
	sprayedAt = now
end

local function breakCrest(x: number, z: number, surface: number, crest: number, now: number)
	Foam.spawn(x, z, "crest", crest, now)
	local at = Vector3.new(x, surface + 0.6, z)
	if now > sprayedAt then
		throwSpray(at, now)
	elseif #waiting < WAITING_MOST then
		table.insert(waiting, at)
	end
end

function Whitecaps.update(dt: number, now: number, cameraCFrame: CFrame)
	if #waiting > 0 and now > sprayedAt then
		local at = table.remove(waiting, 1)
		if at then
			throwSpray(at, now)
		end
	end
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
		-- How high on the swell the point is, from 0 in a deep trough to 1 on a tall crest, by the
		-- sea's own height: the drawn one flattens the swell with distance.
		local crest = math.clamp((Swell.height(x, z, now) / SUM + 0.6) / 1.2, 0, 1)
		if random:NextNumber() < CHANCE * crest * crest then
			breakCrest(x, z, Surface.drawnHeight(x, z, now, position), crest, now)
		end
	end
end

function Whitecaps.reset()
	timer = 0
	table.clear(waiting)
	spray:Clear()
end

return Whitecaps
