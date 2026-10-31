--!strict
-- Spec: wiki/systems/water.md (Foam)
-- Foam that rides the drawn swell for its whole life. Each patch belongs to an anchor part that
-- follows the surface's height and tilt where it sits, and its particles are locked to the anchor,
-- so they stay on the moving water; free particles riding the swell drift off it after about 2 s.
-- A patch plays a flipbook from a dense churn to lace to islands as it fades, as real foam does
-- over 1.5–5 s, and at water tier 2 over a faint turquoise glow where fresh foam pushed bubbles
-- under. Anchors drift slowly downwind and are reused once their foam has gone. After drone
-- footage of whitecaps, wakes and beaches (2026-10-31). Each frame moves a third of the active
-- anchors near enough to the camera to ride a drawn swell, in one BulkMoveTo.
-- A spawn's patches land anywhere over its anchor part, which is sized to the profile's area and
-- set back behind the spot, so they spread behind the crest and along it. They used to come from
-- an attachment moved between patches, but a locked emitter's particles stay on its attachment,
-- so every patch sat on the last one's spot (Studio, 2026-10-31).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local FxTextures = require(script.Parent.FxTextures)
local Surface = require(script.Parent.Surface)

-- The wind blows along the first wave, so foam drifts that way and its patches lie along it.
local WIND = Vector3.new(WaterConfig.WAVE_DIR_X[1], 0, WaterConfig.WAVE_DIR_Z[1]).Unit
local LIFT = WaterConfig.FOAM_LIFT
local DRIFT = WaterConfig.FOAM_DRIFT
local GLOW_DEPTH = WaterConfig.FOAM_GLOW_DEPTH
local SLICES = 3
-- Beyond this the swell is drawn flat, so anchors there need no moving.
local FLAT_BEYOND = WaterConfig.SWELL_ZERO_RADIUS + 8
local MOST = math.max(table.unpack(WaterConfig.FOAM_ANCHORS))
local PARKED = CFrame.new(0, -5000, 0)
-- Barely moving, so the flat particles have a direction to lie across; 0.02 studs a second lifts
-- them 0.1 studs over a whole life.
local STILL = NumberRange.new(0.02)
-- An anchor part's thickness: patches land within half of it of the surface they lie on.
local AREA_THICKNESS = 0.05

export type Kind = "crest" | "splash"

type Profile = {
	patches: number,
	-- Patch size in studs at scale 1, and how far patches spread from the anchor along the wind
	-- (behind a crest, as the crest moves on) and across it.
	size: number,
	behind: number,
	across: number,
	lifetime: NumberRange,
	glowLifetime: NumberRange,
}

local PROFILES: { [Kind]: Profile } = {
	-- Foam forms along the breaking crest, across the wind, and is left behind it as the crest
	-- moves on (drone footage of whitecaps, 2026-10-31).
	crest = {
		patches = 5,
		size = 11,
		behind = 6,
		across = 10,
		lifetime = NumberRange.new(4, 7),
		glowLifetime = NumberRange.new(1.8, 2.6),
	},
	splash = {
		patches = 2,
		size = 8,
		behind = 2.5,
		across = 2.5,
		lifetime = NumberRange.new(4, 6),
		glowLifetime = NumberRange.new(2, 3),
	},
}

type Anchor = {
	part: Part,
	foam: ParticleEmitter,
	glow: ParticleEmitter,
	x: number,
	z: number,
	ends: number,
	active: boolean,
	-- The part's size, the area its patches land on, and how far that reaches behind the spot.
	area: Vector3,
	behind: number,
}

local anchors: { Anchor } = {}
local limit = 0
local glowOn = false
local holder: Folder
local moveParts: { BasePart } = table.create(MOST)
local moveCFrames: { CFrame } = table.create(MOST)
local slice = 0
local lastCamera = Vector3.zero
-- Size sequences made once, for patches SIZE_SMALLEST to SIZE_SMALLEST + (SIZE_STEPS - 1) *
-- SIZE_STEP studs across: a patch spreads a little while fresh, then holds.
local SIZE_STEPS = 6
local SIZE_SMALLEST = 4
local SIZE_STEP = 2.4
local foamSizes: { NumberSequence } = {}
local glowSizes: { NumberSequence } = {}

local Foam = {}

local function sizeSequence(size: number, spread: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, size * 0.7, size * 0.1),
		NumberSequenceKeypoint.new(0.3, size, size * 0.15),
		NumberSequenceKeypoint.new(1, size * spread, size * 0.15),
	})
end

-- Where an anchor sits on the drawn surface: at its height, tilted with it, with its x axis along
-- the wind, so the patches' firm leading edges face downwind, and set back half its area's depth
-- `behind` against the wind, so the area lies behind the spot (x, z).
local function surfaceFrame(x: number, z: number, now: number, behind: number): CFrame
	local height, slopeX, slopeZ = Surface.drawnSurface(x, z, now, lastCamera)
	local along = Vector3.new(WIND.X, slopeX * WIND.X + slopeZ * WIND.Z, WIND.Z).Unit
	local up = Vector3.new(-slopeX, 1, -slopeZ).Unit
	return CFrame.fromMatrix(Vector3.new(x, height + LIFT, z) - along * (behind * 0.5), along, up)
end

local function newAnchor(index: number): Anchor
	local part = Instance.new("Part")
	part.Name = "FoamAnchor" .. index
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.CFrame = PARKED
	part.Parent = holder

	-- On the part itself, so each patch lands anywhere in its box.
	local foam = Instance.new("ParticleEmitter")
	foam.Shape = Enum.ParticleEmitterShape.Box
	foam.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	foam.Texture = FxTextures.FxFoamAge
	foam.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	foam.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	foam.Rate = 0
	foam.EmissionDirection = Enum.NormalId.Top
	foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	foam.Speed = STILL
	foam.SpreadAngle = Vector2.zero
	foam.Rotation = NumberRange.new(-12, 12)
	foam.RotSpeed = NumberRange.new(-2, 2)
	-- A quick fade in, so a patch never pops; the flipbook thins it away at the end.
	foam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.6),
		NumberSequenceKeypoint.new(0.06, 0.05),
		NumberSequenceKeypoint.new(0.75, 0.15),
		NumberSequenceKeypoint.new(1, 0.5),
	})
	foam.Color = ColorSequence.new(WaterConfig.FOAM_COLOUR)
	foam.LightEmission = 0.1
	foam.LightInfluence = 0.85
	foam.ZOffset = WaterConfig.FOAM_ZOFFSET
	foam.LockedToPart = true
	foam.Parent = part

	-- The glow sits under the surface and shows through the half see-through top.
	local glowAt = Instance.new("Attachment")
	glowAt.Position = Vector3.new(0, -GLOW_DEPTH, 0)
	glowAt.Parent = part
	local glow = Instance.new("ParticleEmitter")
	glow.Texture = FxTextures.FxSoft
	glow.Rate = 0
	glow.EmissionDirection = Enum.NormalId.Top
	glow.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	glow.Speed = STILL
	glow.SpreadAngle = Vector2.zero
	-- Faint: a strong one read as a flat cyan disc under the foam (Studio, 2026-10-31).
	glow.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.15, 0.62),
		NumberSequenceKeypoint.new(0.6, 0.78),
		NumberSequenceKeypoint.new(1, 1),
	})
	glow.Color = ColorSequence.new(WaterConfig.FOAM_GLOW_COLOUR)
	glow.LightEmission = 0.3
	glow.LightInfluence = 0.4
	glow.LockedToPart = true
	glow.Parent = glowAt

	return {
		part = part,
		foam = foam,
		glow = glow,
		x = 0,
		z = 0,
		ends = -math.huge,
		active = false,
		area = part.Size,
		behind = 0,
	}
end

function Foam.init()
	holder = Instance.new("Folder")
	holder.Name = "Foam"
	holder.Parent = Workspace
	for index = 1, MOST do
		anchors[index] = newAnchor(index)
	end
	for step = 1, SIZE_STEPS do
		local size = SIZE_SMALLEST + (step - 1) * SIZE_STEP
		foamSizes[step] = sizeSequence(size, 1.08)
		glowSizes[step] = sizeSequence(size * 1.15, 1.15)
	end
end

-- How many anchors the water tier may use: fewer on weaker phones.
function Foam.setTier(tier: number)
	limit = WaterConfig.FOAM_ANCHORS[math.clamp(tier, 0, 2) + 1]
	glowOn = tier >= 2
	for index = limit + 1, MOST do
		local anchor = anchors[index]
		if anchor.active then
			anchor.active = false
			anchor.foam:Clear()
			anchor.glow:Clear()
			anchor.part.CFrame = PARKED
		end
	end
end

-- A free anchor, or the one whose foam ends soonest.
local function takeAnchor(): Anchor?
	local best: Anchor? = nil
	for index = 1, limit do
		local anchor = anchors[index]
		if not anchor.active then
			return anchor
		end
		if best == nil or anchor.ends < best.ends then
			best = anchor
		end
	end
	return best
end

-- Lay a foam patch of `kind` at (x, z), `scale` 0..1 sizing it.
function Foam.spawn(x: number, z: number, kind: Kind, scale: number, now: number)
	local anchor = takeAnchor()
	if anchor == nil then
		return
	end
	local profile = PROFILES[kind]
	anchor.foam:Clear()
	anchor.glow:Clear()
	anchor.x = x
	anchor.z = z
	-- The area the patches land on: `behind` deep against the wind and `across` either side along
	-- the crest, its front edge on the spot where the crest broke.
	local area = Vector3.new(profile.behind, AREA_THICKNESS, 2 * profile.across)
	if area ~= anchor.area then
		anchor.area = area
		anchor.part.Size = area
	end
	anchor.behind = profile.behind
	anchor.part.CFrame = surfaceFrame(x, z, now, profile.behind)
	local size = profile.size * (0.6 + 0.6 * math.clamp(scale, 0, 1))
	local step = math.clamp(math.round((size - SIZE_SMALLEST) / SIZE_STEP) + 1, 1, SIZE_STEPS)
	anchor.foam.Size = foamSizes[step]
	anchor.glow.Size = glowSizes[step]
	anchor.foam.Lifetime = profile.lifetime
	anchor.glow.Lifetime = profile.glowLifetime
	anchor.foam:Emit(profile.patches)
	if glowOn then
		anchor.glow:Emit(1)
	end
	anchor.ends = now + profile.lifetime.Max
	anchor.active = true
end

-- Keep a third of the active anchors on the drawn surface each frame, drifting downwind.
function Foam.update(dt: number, now: number, cameraPosition: Vector3)
	lastCamera = cameraPosition
	slice = (slice + 1) % SLICES
	table.clear(moveParts)
	table.clear(moveCFrames)
	for index = 1, limit do
		local anchor = anchors[index]
		if anchor.active then
			if now > anchor.ends then
				anchor.active = false
				table.insert(moveParts, anchor.part)
				table.insert(moveCFrames, PARKED)
			elseif index % SLICES == slice then
				-- SLICES frames' drift, as each anchor moves every SLICES frames.
				anchor.x += WIND.X * DRIFT * SLICES * dt
				anchor.z += WIND.Z * DRIFT * SLICES * dt
				local dx = anchor.x - cameraPosition.X
				local dz = anchor.z - cameraPosition.Z
				if dx * dx + dz * dz < FLAT_BEYOND * FLAT_BEYOND then
					table.insert(moveParts, anchor.part)
					table.insert(moveCFrames, surfaceFrame(anchor.x, anchor.z, now, anchor.behind))
				end
			end
		end
	end
	if #moveParts > 0 then
		Workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

function Foam.reset()
	for _, anchor in anchors do
		anchor.active = false
		anchor.foam:Clear()
		anchor.glow:Clear()
		anchor.part.CFrame = PARKED
	end
end

return Foam
