--!strict
-- Spec: wiki/systems/water.md (Whitecaps)
-- Whitecaps: a breaking crest spills a thin line of foam along itself that rides with the wave, then
-- ages to lace behind it as the wave moves on (Foam), and throws a little spray off downwind. Water
-- tiers 1 and 2 only. WHITECAP_HZ random points a second, spread evenly over the sea ahead of a camera
-- above water, may break, with a chance that rises steeply up the upper side of the swell: whitecaps
-- come from short wind waves breaking all over a rough sea, most often where the swell lifts and
-- steepens them. Breaking only where the swell's four waves added up past a height left long
-- stretches with none, as such tall crests come in groups (Studio, 2026-10-31); breaking in the
-- troughs as well scattered foam with no link to the waves (Studio, 2026-11-05). Costs a few swell
-- samples a frame. Not on the FFT tile sea since 2026-11-24: there the tiles draw the crests' foam themselves
-- (WaterConfig.WHITECAP_ON_TILES, Foam.crestPatches).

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
local CREST = WaterConfig.WHITECAP_CREST
local INTERVAL = 1 / WaterConfig.WHITECAP_HZ
local RADIUS = WaterConfig.WHITECAP_RADIUS
local NEAR = WaterConfig.WHITECAP_NEAR
local PATCHES = WaterConfig.WHITECAP_PATCHES
local PATCH_RANGE = WaterConfig.WHITECAP_PATCH_RANGE
local GROUP_LENGTH = WaterConfig.WHITECAP_GROUP_LENGTH
local GROUP_FLOOR = WaterConfig.WHITECAP_GROUP_FLOOR
-- A group travels at half the first wave's speed.
local GROUP_SPEED = WaterConfig.WAVE_SPEED[1] * 0.5
local TAU = 2 * math.pi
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
-- Whether the camera was above water last frame, and until when the sea is catching up on foam.
local wasAbove = false
local surfacingUntil = -math.huge
-- How much the sea at a point breaks, from the map (Whitecaps.setRoughness); open sea if there's no map.
local roughness: ((number, number) -> number)? = nil

-- How see-through whitecaps are (Whitecaps.setCapTransparency, the player's settings): their spray shows that much
-- less, and at 1 no crest breaks at all.
local capClear: number = WaterConfig.WHITECAP_TRANSPARENCY

local Whitecaps = {}

-- The spray's transparency over its life, `capClear` fainter.
local function sprayLook(): NumberSequence
	local keep = 1 - capClear
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.25, 1 - 0.55 * keep),
		NumberSequenceKeypoint.new(0.5, 1 - 0.35 * keep),
		NumberSequenceKeypoint.new(1, 1),
	})
end

function Whitecaps.setRoughness(fn: (number, number) -> number)
	roughness = fn
end

function Whitecaps.setCapTransparency(clear: number)
	capClear = math.clamp(clear, 0, 1)
	if spray then
		spray.Transparency = sprayLook()
	end
end

-- How much breaking there is at a point now, averaging 1: long bands that travel along the wind, bent across it so
-- they don't read as straight lines. The square of a wave between 0 and 1 averages 0.375.
local function groupEnvelope(x: number, z: number, now: number): number
	local along = x * WIND.X + z * WIND.Z
	local across = z * WIND.X - x * WIND.Z
	local wave = 0.5 + 0.5 * math.sin(TAU * (along - GROUP_SPEED * now) / GROUP_LENGTH + 1.6 * math.sin(across / 240))
	return GROUP_FLOOR + (1 - GROUP_FLOOR) * wave * wave / 0.375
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

	-- Spray torn off the crest and blown downwind: small and faint, fading in, so it doesn't flash.
	sprayAt = newAttachment("WhitecapSpray")
	spray = Instance.new("ParticleEmitter")
	spray.Texture = FxTextures.FxSpray
	spray.Rate = 0
	spray.EmissionDirection = Enum.NormalId.Top
	spray.SpreadAngle = Vector2.new(30, 30)
	spray.Speed = NumberRange.new(3, 7)
	spray.Acceleration = WIND * 14 + Vector3.new(0, -35, 0)
	spray.Drag = 1.2
	spray.Lifetime = NumberRange.new(0.6, 1.1)
	spray.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.8),
		NumberSequenceKeypoint.new(1, 3),
	})
	spray.Transparency = sprayLook()
	spray.Rotation = NumberRange.new(0, 360)
	spray.LightEmission = 0.2
	spray.LightInfluence = 1
	spray.LockedToPart = false
	spray.Parent = sprayAt
end

local function throwSpray(at: Vector3, now: number)
	sprayAt.WorldPosition = at
	spray:Emit(1)
	sprayedAt = now
end

local function breakCrest(x: number, z: number, surface: number, strength: number, patches: number, now: number)
	if not Foam.spawn(x, z, "crest", strength, now, nil, patches) then
		return
	end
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
	-- (nor where a crest's foam isn't patches: the tile sea, whose tiles draw it themselves)
	if
		not Surface.hasSwell()
		or Surface.currentTier() < 1
		or position.Y < SEA
		or capClear >= 0.999
		or not Foam.crestPatches()
	then
		timer = 0
		wasAbove = false
		return
	end
	if not wasAbove then
		wasAbove = true
		surfacingUntil = now + WaterConfig.WHITECAP_SURFACING
	end
	local rate = if now < surfacingUntil then WaterConfig.WHITECAP_SURFACING_RATE else 1
	timer = math.min(timer + dt * rate, 4 * INTERVAL)
	local look = cameraCFrame.LookVector
	local heading = math.atan2(look.Z, look.X)
	while timer >= INTERVAL do
		timer -= INTERVAL
		local angle = heading + random:NextNumber(-0.9, 0.9)
		-- Evenly over the sea: taking the distance evenly crowded them round the camera.
		local radius = math.sqrt(random:NextNumber(NEAR * NEAR, RADIUS * RADIUS))
		local x = position.X + radius * math.cos(angle)
		local z = position.Z + radius * math.sin(angle)
		-- How high on the swell the point is, from 0 in a deep trough to 1 on a tall crest, by the
		-- sea's own height: the drawn one flattens the swell with distance.
		local height = math.clamp((Swell.height(x, z, now) / SUM + 0.6) / 1.2, 0, 1)
		local up = math.max((height - CREST) / (1 - CREST), 0)
		local rough = if roughness then roughness(x, z) else 1
		if random:NextNumber() < CHANCE * up * up * rough * groupEnvelope(x, z, now) * Swell.calm(x, z) then
			local patches = PATCHES[#PATCHES]
			for index, range in PATCH_RANGE do
				if radius < range then
					patches = PATCHES[index]
					break
				end
			end
			breakCrest(x, z, Surface.drawnHeight(x, z, now), up, patches, now)
		end
	end
end

function Whitecaps.reset()
	timer = 0
	wasAbove = false
	table.clear(waiting)
	spray:Clear()
end

return Whitecaps
