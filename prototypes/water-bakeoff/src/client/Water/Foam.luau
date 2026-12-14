--!strict
-- Spec: wiki/systems/water.md (Foam)
-- Foam that rides the drawn swell for its whole life. Each patch belongs to an anchor part that lies
-- on the plane best fitting the mesh under all its patches, and its particles are locked to the anchor,
-- so they stay on the moving water; free particles riding the swell drift off it after about 2 s.
-- A patch plays a flipbook from a dense churn to lace to islands as it fades, as real foam does
-- over 1.5–5 s, and at water tier 2 over a faint turquoise glow where fresh foam pushed bubbles
-- under. Anchors drift slowly downwind and are reused once their foam has gone. After drone
-- footage of whitecaps, wakes and beaches (2026-10-31). Each frame moves a third of the active
-- anchors near enough to the water's centre to ride a drawn swell, in one BulkMoveTo. A splash's
-- foam spreads wider, in bigger patches, the bigger the shark.
-- A spawn's patches land anywhere over its anchor part, which is sized to the profile's area and
-- set back behind the spot, so they spread behind the crest and along it. They used to come from
-- an attachment moved between patches, but a locked emitter's particles stay on its attachment,
-- so every patch sat on the last one's spot (Studio, 2026-10-31).
-- A breaking crest forms rather than appears: its patches come one by one over FOAM_SPILL_TIME, each
-- fading in from nothing as a thin line (the flipbook) that spills back into lace, and the anchor rides
-- the wave at first, then the wave moves on and leaves the foam behind (Studio, 2026-11-05).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local FxTextures = require(script.Parent.FxTextures)
local Surface = require(script.Parent.Surface)

-- The wind blows along the first wave, so foam drifts that way and its patches lie along it.
local WIND = Vector3.new(WaterConfig.WAVE_DIR_X[1], 0, WaterConfig.WAVE_DIR_Z[1]).Unit
local LIFT = WaterConfig.FOAM_LIFT
local DRIFT = WaterConfig.FOAM_DRIFT
-- A breaking crest's anchor starts at the first wave's speed, along it.
local CREST_SPEED = WaterConfig.WAVE_SPEED[1]
local SPILL_TIME = WaterConfig.FOAM_SPILL_TIME
local CARRY_TIME = WaterConfig.FOAM_CARRY_TIME
local CARRY_RANGE = WaterConfig.FOAM_CARRY_RANGE
-- Slower than this and an anchor's steps between frames can't be seen.
local CARRY_SMOOTH = 1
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
	texture: string,
	transparency: NumberSequence,
	-- How much the fresh foam grows from, as a share of its full size.
	sizes: { NumberSequence },
	-- Patches come one by one over FOAM_SPILL_TIME and ride the wave, or all at once where they fell.
	spills: boolean,
	-- How far either way the anchor's heading strays from the wind's, in radians.
	stray: number,
}

-- Size sequences made once, for patches SIZE_SMALLEST studs across and up in steps of SIZE_RATIO,
-- to a big shark's splash: a patch spreads a little while fresh, then holds.
local SIZE_STEPS = 24
local SIZE_SMALLEST = 4
local SIZE_RATIO = 1.18
local foamSizes: { NumberSequence } = {}
local crestSizes: { NumberSequence } = {}
local glowSizes: { NumberSequence } = {}

local function sizeSequence(size: number, start: number, spread: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, size * start, size * 0.1),
		NumberSequenceKeypoint.new(0.3, size, size * 0.15),
		NumberSequenceKeypoint.new(1, size * spread, size * 0.15),
	})
end

for step = 1, SIZE_STEPS do
	local size = SIZE_SMALLEST * SIZE_RATIO ^ (step - 1)
	foamSizes[step] = sizeSequence(size, 0.7, 1.08)
	crestSizes[step] = sizeSequence(size, 0.92, 1.12)
	glowSizes[step] = sizeSequence(size * 1.15, 0.7, 1.15)
end

local PROFILES: { [Kind]: Profile } = {
	-- Foam forms along the breaking crest, across the wind, and is left behind it as the crest
	-- moves on (drone footage of whitecaps, 2026-10-31). The patches lie in a thin line along the
	-- crest, and each is mostly a line itself, so they read as one breaking crest, not a white oval.
	crest = {
		patches = 4,
		size = 17,
		behind = 1.5,
		across = 15,
		lifetime = NumberRange.new(4.5, 7),
		glowLifetime = NumberRange.new(1.8, 2.6),
		texture = FxTextures.FxWhitecap,
		-- From nothing, slowly enough to read as forming even close up.
		transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.14, 0.05),
			NumberSequenceKeypoint.new(0.82, 0.1),
			NumberSequenceKeypoint.new(1, 1),
		}),
		sizes = crestSizes,
		spills = true,
		stray = 0.3,
	},
	splash = {
		patches = 2,
		size = 8,
		behind = 2.5,
		across = 2.5,
		lifetime = NumberRange.new(4, 6),
		glowLifetime = NumberRange.new(2, 3),
		texture = FxTextures.FxFoamAge,
		-- A quick fade in: a splash's foam comes with a burst of spray that hides it.
		transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.6),
			NumberSequenceKeypoint.new(0.06, 0.05),
			NumberSequenceKeypoint.new(0.75, 0.15),
			NumberSequenceKeypoint.new(1, 0.5),
		}),
		sizes = foamSizes,
		spills = false,
		stray = 0,
	},
}

-- The glow under fresh foam. Faint: a strong one read as a flat cyan disc under the foam (Studio, 2026-10-31).
local GLOW_TRANSPARENCY = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.15, 0.62),
	NumberSequenceKeypoint.new(0.6, 0.78),
	NumberSequenceKeypoint.new(1, 1),
})

-- How see-through whitecaps are (Foam.setCapTransparency, the player's settings): a crest's foam and its glow show
-- that much less. Splashes' foam keeps its own look.
local CREST: Kind = "crest"
local CREST_TRANSPARENCY = PROFILES[CREST].transparency
local crestGlow = GLOW_TRANSPARENCY

-- `sequence` with everything it shows showing `clear` less: transparency 1 − (1 − t)(1 − clear).
local function fainter(sequence: NumberSequence, clear: number): NumberSequence
	if clear <= 0 then
		return sequence
	end
	local keep = 1 - clear
	local points = {}
	for index, point in sequence.Keypoints do
		points[index] = NumberSequenceKeypoint.new(point.Time, 1 - (1 - point.Value) * keep, point.Envelope * keep)
	end
	return NumberSequence.new(points)
end

type Anchor = {
	part: Part,
	foam: ParticleEmitter,
	glow: ParticleEmitter,
	x: number,
	z: number,
	ends: number,
	active: boolean,
	kind: Kind?,
	born: number,
	-- Its heading, level: along the wind, give or take a little.
	alongX: number,
	alongZ: number,
	-- How fast it starts along that heading, patches still to come, when the next one comes, and how
	-- long between them.
	carry: number,
	pending: number,
	nextEmit: number,
	emitGap: number,
	-- The part's size, the area its patches land on, and how far that reaches behind the spot.
	area: Vector3,
	behind: number,
	-- How far its patches reach from its middle, along its heading and across it, over which its plane is fitted.
	reachAlong: number,
	reachAcross: number,
}

local anchors: { Anchor } = {}
-- Whether a crest's foam is laid as patches on the tile sea (WaterConfig.WHITECAP_ON_TILES; Foam.init).
local crestOnTiles: boolean = WaterConfig.WHITECAP_ON_TILES == true
local limit = 0
local glowOn = false
local holder: Folder
local moveParts: { BasePart } = table.create(MOST)
local moveCFrames: { CFrame } = table.create(MOST)
local slice = 0
local random = Random.new(23)

local Foam = {}

-- Where an anchor sits: on the plane that best fits the mesh under all its patches cover, with its x axis along its
-- heading, so the patches' firm leading edges face downwind, and set back half its area's depth behind the spot (x, z).
-- All of an anchor's patches lie in this one plane, so it's the plane that decides how much of them floats or sinks.
local function surfaceFrame(anchor: Anchor): CFrame
	local alongX, alongZ = anchor.alongX, anchor.alongZ
	local x = anchor.x - alongX * anchor.behind * 0.5
	local z = anchor.z - alongZ * anchor.behind * 0.5
	local height, slopeX, slopeZ = Surface.meshPlane(x, z, alongX, alongZ, anchor.reachAlong, anchor.reachAcross)
	local along = Vector3.new(alongX, slopeX * alongX + slopeZ * alongZ, alongZ).Unit
	local up = Vector3.new(-slopeX, 1, -slopeZ).Unit
	return CFrame.fromMatrix(Vector3.new(x, height + LIFT, z), along, up)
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
	foam.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	foam.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	foam.Rate = 0
	foam.EmissionDirection = Enum.NormalId.Top
	foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	foam.Speed = STILL
	foam.SpreadAngle = Vector2.zero
	foam.Rotation = NumberRange.new(-12, 12)
	foam.RotSpeed = NumberRange.new(-2, 2)
	foam.Color = ColorSequence.new(WaterConfig.FOAM_COLOUR)
	foam.LightEmission = WaterConfig.FOAM_EMISSION
	foam.LightInfluence = WaterConfig.FOAM_LIGHT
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
	glow.Transparency = GLOW_TRANSPARENCY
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
		kind = nil,
		born = 0,
		alongX = WIND.X,
		alongZ = WIND.Z,
		carry = 0,
		pending = 0,
		nextEmit = 0,
		emitGap = 0,
		area = part.Size,
		behind = 0,
		reachAlong = 1,
		reachAcross = 1,
	}
end

function Foam.init()
	holder = Instance.new("Folder")
	holder.Name = "Foam"
	holder.Parent = Workspace
	for index = 1, MOST do
		anchors[index] = newAnchor(index)
	end
	-- In Studio, Workspace's DevWhitecapPatches (true or false) says whether crests break into patches on the tile
	-- sea, for looking at the sea with them and without. Taking them off clears the ones on the water.
	if RunService:IsStudio() then
		local function read()
			local asked = Workspace:GetAttribute("DevWhitecapPatches")
			crestOnTiles = if type(asked) == "boolean" then asked else WaterConfig.WHITECAP_ON_TILES == true
			if not Foam.crestPatches() then
				for _, anchor in anchors do
					if anchor.active and anchor.kind == "crest" then
						anchor.active = false
						anchor.foam:Clear()
						anchor.glow:Clear()
						anchor.part.CFrame = PARKED
					end
				end
			end
		end
		read()
		Workspace:GetAttributeChangedSignal("DevWhitecapPatches"):Connect(read)
	end
end

-- Whether a crest's foam is laid as patches on the sea being drawn: on the swell patch always, on the tile sea only
-- where WaterConfig.WHITECAP_ON_TILES says, as there the tiles draw the crests' foam themselves.
function Foam.crestPatches(): boolean
	return crestOnTiles or not Surface.tiles()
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

-- How see-through whitecaps are, 0 to 1: a crest's foam and glow, those on the water now as well.
function Foam.setCapTransparency(clear: number)
	clear = math.clamp(clear, 0, 1)
	local profile = PROFILES[CREST]
	profile.transparency = fainter(CREST_TRANSPARENCY, clear)
	crestGlow = fainter(GLOW_TRANSPARENCY, clear)
	for _, anchor in anchors do
		if anchor.kind == "crest" then
			anchor.foam.Transparency = profile.transparency
			anchor.glow.Transparency = crestGlow
		end
	end
end

-- A free anchor. A splash may take the one whose foam ends soonest, but a whitecap goes without: clearing
-- foam in use to make room made it vanish on the spot.
local function takeAnchor(steal: boolean): Anchor?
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
	return if steal then best else nil
end

-- Lay a foam patch of `kind` at (x, z), `scale` 0..1 sizing it, `spread` (1 if nil) times as wide in
-- bigger patches: a splash's size ratio, for a big shark's splash. `patches` (the kind's if nil) is fewer
-- for a far whitecap. Returns whether it found an anchor.
function Foam.spawn(
	x: number,
	z: number,
	kind: Kind,
	scale: number,
	now: number,
	spread: number?,
	patches: number?
): boolean
	local profile = PROFILES[kind]
	if kind == "crest" and not Foam.crestPatches() then
		return false
	end
	local anchor = takeAnchor(not profile.spills)
	if anchor == nil then
		return false
	end
	local wide = spread or 1
	if anchor.kind ~= kind then
		anchor.kind = kind
		anchor.foam.Texture = profile.texture
		anchor.foam.Transparency = profile.transparency
		anchor.glow.Transparency = if kind == "crest" then crestGlow else GLOW_TRANSPARENCY
	end
	anchor.foam:Clear()
	anchor.glow:Clear()
	anchor.x = x
	anchor.z = z
	-- The area the patches land on: `behind` deep against the wind and `across` either side along
	-- the crest, its front edge on the spot where the crest broke.
	local behind = profile.behind * wide
	local area = Vector3.new(behind, AREA_THICKNESS, 2 * profile.across * wide)
	if area ~= anchor.area then
		anchor.area = area
		anchor.part.Size = area
	end
	anchor.behind = behind
	local heading = math.atan2(WIND.Z, WIND.X) + random:NextNumber(-profile.stray, profile.stray)
	anchor.alongX = math.cos(heading)
	anchor.alongZ = math.sin(heading)
	local size = profile.size * wide * (0.6 + 0.6 * math.clamp(scale, 0, 1))
	anchor.reachAlong = (behind + size) * 0.5
	anchor.reachAcross = area.Z * 0.5 + size * 0.5
	anchor.part.CFrame = surfaceFrame(anchor)
	local step = math.clamp(math.round(math.log(size / SIZE_SMALLEST) / math.log(SIZE_RATIO)) + 1, 1, SIZE_STEPS)
	anchor.foam.Size = profile.sizes[step]
	anchor.glow.Size = glowSizes[step]
	anchor.foam.Lifetime = profile.lifetime
	anchor.glow.Lifetime = profile.glowLifetime
	local count = patches or profile.patches
	anchor.born = now
	if profile.spills then
		anchor.foam:Emit(1)
		anchor.pending = count - 1
		anchor.emitGap = SPILL_TIME / count
		anchor.nextEmit = now + anchor.emitGap
		anchor.carry = CREST_SPEED
		anchor.ends = now + SPILL_TIME + profile.lifetime.Max
	else
		anchor.foam:Emit(count)
		anchor.pending = 0
		anchor.carry = 0
		anchor.ends = now + profile.lifetime.Max
	end
	if glowOn then
		anchor.glow:Emit(1)
	end
	anchor.active = true
	return true
end

-- Keep a third of the active anchors on the drawn surface each frame, drifting downwind, and every
-- frame those still riding a wave near the camera, whose steps would show.
function Foam.update(dt: number, now: number)
	local centreX, centreZ = Surface.centre()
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
			else
				if anchor.pending > 0 and now >= anchor.nextEmit then
					anchor.pending -= 1
					anchor.nextEmit += anchor.emitGap
					anchor.foam:Emit(1)
				end
				local carried = if anchor.carry > 0
					then anchor.carry * math.exp(-(now - anchor.born) / CARRY_TIME)
					else 0
				anchor.x += (WIND.X * DRIFT + anchor.alongX * carried) * dt
				anchor.z += (WIND.Z * DRIFT + anchor.alongZ * carried) * dt
				local dx = anchor.x - centreX
				local dz = anchor.z - centreZ
				local reach = dx * dx + dz * dz
				local riding = carried > CARRY_SMOOTH
				if
					(index % SLICES == slice and (riding or reach < FLAT_BEYOND * FLAT_BEYOND))
					or (riding and reach < CARRY_RANGE * CARRY_RANGE)
				then
					table.insert(moveParts, anchor.part)
					table.insert(moveCFrames, surfaceFrame(anchor))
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

-- Foam along a real coast, from the map's data (MapData.COASTS, tools/coastlines.py): the most striking thing a sea does
-- near land, and almost free, as a Beam strip costs only its overdraw. A swash line runs up and down the beach with the
-- swell, dense on the way up and lace on the way back. A reef wears a white line where the swell breaks on it, fresh as
-- each crest passes, wider where it faces the oncoming waves. Where it's gone, as at a pass through the reef, no foam
-- shows. Crests throw whitecap foam off the line, which rides on and is left behind.
-- A coast can be far longer than can be drawn, so a small pool of strips follows the nearest stretches, fading in and out
-- with distance. Each frame moves a quarter of them, onto the surface under them, and those out where the swell is drawn
-- flat stay put. Shore.luau is the same idea for the bake-off's ball-shaped island. It's here rather than in a script of
-- its own so that a place needs nothing new added through Rojo.
do
	local SEA = WaterConfig.SEA_LEVEL_Y
	local POOL = WaterConfig.COAST_POOL
	local RANGE = WaterConfig.SHORE_RANGE
	local FADE = WaterConfig.COAST_FADE
	local SHORE_WIDTH = WaterConfig.SHORE_WIDTH
	local REEF_WIDTH = WaterConfig.COAST_REEF_WIDTH
	local RUN_UP = WaterConfig.COAST_RUN_UP
	local DEPTH = WaterConfig.COAST_DEPTH
	local SURF_HEIGHT = WaterConfig.SURF_HEIGHT
	local SURF_INTERVAL = 1 / WaterConfig.SURF_RATE
	local REEF_FRESH = WaterConfig.COAST_REEF_FRESH
	local COAST_SLICES = 4
	-- Seconds between looks for which stretches are near.
	local SCAN = 0.5
	-- Foam lies this far over the drawn surface, clear of it.
	local COAST_LIFT = 0.12
	-- The swash band's bright front edge sits this share of its half width from its middle, so the middle goes that far out
	-- to sea for the edge to fall on the waterline.
	local EDGE = 0.8
	-- How far a released strip's stretch can get before another stretch takes it, past RANGE.
	local HYSTERESIS = 24

	-- Strength steps, weakest first: fresh foam and old lace at each, made once. The first is nothing.
	local LEVELS = 6
	local FRESH: { NumberSequence } = {}
	local OLD: { NumberSequence } = {}
	for level = 1, LEVELS do
		local share = (level - 1) / (LEVELS - 1)
		FRESH[level] = NumberSequence.new(1 - share)
		OLD[level] = NumberSequence.new(1 - 0.6 * share)
	end

	type Slot = {
		beam: Beam,
		a0: Attachment,
		a1: Attachment,
		-- The stretch it's showing, 0 for none.
		stretch: number,
		level: number,
		fresh: boolean,
		lastHeight: number,
		placed: boolean,
	}

	-- Per point.
	local pointX: { number } = {}
	local pointZ: { number } = {}
	local outX: { number } = {}
	local outZ: { number } = {}
	local steep: { number } = {}
	local facing: { number } = {}
	-- Per stretch: its two points, whether it's a reef, and its middle.
	local stretchA: { number } = {}
	local stretchB: { number } = {}
	local isReef: { boolean } = {}
	local middleX: { number } = {}
	local middleZ: { number } = {}
	local slotOf: { number } = {}

	local slots: { Slot } = {}
	local free: { number } = {}
	local coastHolder: Part
	local stretches = 0
	local shown = false
	local coastSlice = 0
	local nextScan = 0
	local nextSurf = 0
	local coastRandom = Random.new(41)

	-- `coasts` is MapData.COASTS, or nil for a map without any.
	function Foam.initCoast(coasts: { any }?)
		coastHolder = Instance.new("Part")
		coastHolder.Name = "CoastFoam"
		coastHolder.Anchored = true
		coastHolder.CanCollide = false
		coastHolder.CanQuery = false
		coastHolder.CanTouch = false
		coastHolder.Transparency = 1
		coastHolder.Size = Vector3.one
		coastHolder.CFrame = CFrame.identity
		coastHolder.Parent = Workspace

		for _, coast in coasts or {} do
			local data = coast.points
			local first = #pointX + 1
			local count = #data // 6
			for index = 0, count - 1 do
				local at = index * 6
				table.insert(pointX, data[at + 1])
				table.insert(pointZ, data[at + 2])
				table.insert(outX, data[at + 3])
				table.insert(outZ, data[at + 4])
				table.insert(steep, data[at + 5])
				table.insert(facing, data[at + 6])
			end
			local last = if coast.closed then count else count - 1
			for index = 1, last do
				local a = first + index - 1
				local b = first + index % count
				stretches += 1
				stretchA[stretches] = a
				stretchB[stretches] = b
				isReef[stretches] = coast.kind == "reef"
				middleX[stretches] = (pointX[a] + pointX[b]) * 0.5
				middleZ[stretches] = (pointZ[a] + pointZ[b]) * 0.5
				slotOf[stretches] = 0
			end
		end
		if stretches == 0 then
			return
		end
		for index = 1, POOL do
			local a0 = Instance.new("Attachment")
			a0.Parent = coastHolder
			local a1 = Instance.new("Attachment")
			a1.Parent = coastHolder
			local beam = Instance.new("Beam")
			beam.Attachment0 = a0
			beam.Attachment1 = a1
			beam.Texture = FxTextures.FxShore
			beam.TextureMode = Enum.TextureMode.Wrap
			beam.TextureLength = WaterConfig.SHORE_TILE
			beam.TextureSpeed = WaterConfig.COAST_DRIFT
			beam.FaceCamera = false
			beam.Segments = 2
			beam.LightEmission = WaterConfig.FOAM_EMISSION
			beam.LightInfluence = WaterConfig.FOAM_LIGHT
			beam.Color = ColorSequence.new(WaterConfig.FOAM_COLOUR)
			beam.ZOffset = WaterConfig.FOAM_ZOFFSET
			beam.Enabled = false
			beam.Parent = coastHolder
			slots[index] = {
				beam = beam,
				a0 = a0,
				a1 = a1,
				stretch = 0,
				level = 1,
				fresh = true,
				lastHeight = SEA,
				placed = false,
			}
			free[index] = index
		end
	end

	local function release(slot: Slot, index: number)
		slot.beam.Enabled = false
		slotOf[slot.stretch] = 0
		slot.stretch = 0
		table.insert(free, index)
	end

	-- Where one end of a strip lies, on the surface at its point: a swash line goes up the beach as the water rises. Its
	-- secondary axis points out to sea, which on a flat Beam puts the texture's bright +x edge towards the land.
	local function placeEnd(attachment: Attachment, point: number, reef: boolean): number
		local x, z = pointX[point], pointZ[point]
		local awayX, awayZ = outX[point], outZ[point]
		local height = Surface.meshHeight(x, z)
		local out = 0
		if not reef then
			out = EDGE * SHORE_WIDTH * 0.5 - math.clamp((height - SEA) / steep[point], -RUN_UP, RUN_UP)
		end
		attachment.WorldCFrame = CFrame.fromMatrix(
			Vector3.new(x + awayX * out, height + COAST_LIFT, z + awayZ * out),
			Vector3.new(-awayZ, 0, awayX),
			Vector3.new(awayX, 0, awayZ)
		)
		return height
	end

	local function strengthLevel(stretch: number, distance: number): number
		local strength = math.clamp((RANGE - distance) / FADE, 0, 1)
		if isReef[stretch] then
			-- A reef's lee side is quieter than the side the waves come from.
			strength *= 0.45 + 0.55 * math.max(facing[stretchA[stretch]], facing[stretchB[stretch]])
		end
		return 1 + math.round(strength * (LEVELS - 1))
	end

	local function applyStrength(slot: Slot)
		slot.beam.Transparency = if slot.fresh then FRESH[slot.level] else OLD[slot.level]
	end

	-- Gives the nearest stretches strips, takes strips off those that have gone out of range, and sets their strengths.
	local function scan(cameraPosition: Vector3)
		local x, z = cameraPosition.X, cameraPosition.Z
		local inRange = RANGE * RANGE
		local outOfRange = (RANGE + HYSTERESIS) * (RANGE + HYSTERESIS)
		for stretch = 1, stretches do
			local dx, dz = middleX[stretch] - x, middleZ[stretch] - z
			local squared = dx * dx + dz * dz
			local index = slotOf[stretch]
			if index > 0 then
				local slot = slots[index]
				if squared > outOfRange then
					release(slot, index)
				else
					local level = strengthLevel(stretch, math.sqrt(squared))
					if level ~= slot.level then
						slot.level = level
						applyStrength(slot)
					end
				end
			elseif squared < inRange and #free > 0 then
				local taken = table.remove(free) :: number
				local slot = slots[taken]
				slot.stretch = stretch
				slot.placed = false
				slotOf[stretch] = taken
				local a, b = stretchA[stretch], stretchB[stretch]
				if isReef[stretch] then
					slot.beam.Width0 = REEF_WIDTH * (0.55 + 0.45 * facing[a])
					slot.beam.Width1 = REEF_WIDTH * (0.55 + 0.45 * facing[b])
				else
					slot.beam.Width0 = SHORE_WIDTH
					slot.beam.Width1 = SHORE_WIDTH
				end
				slot.level = strengthLevel(stretch, math.sqrt(squared))
				slot.fresh = false
				applyStrength(slot)
				slot.beam.Enabled = true
			end
		end
	end

	local function surf(stretch: number, now: number)
		nextSurf = now + SURF_INTERVAL
		local a, b = stretchA[stretch], stretchB[stretch]
		local t = coastRandom:NextNumber()
		local x = pointX[a] + (pointX[b] - pointX[a]) * t
		local z = pointZ[a] + (pointZ[b] - pointZ[a]) * t
		local out = coastRandom:NextNumber(2, 8)
		Foam.spawn(x + outX[a] * out, z + outZ[a] * out, "crest", coastRandom:NextNumber(0.3, 0.8), now, nil, 3)
	end

	function Foam.updateCoast(now: number, cameraPosition: Vector3)
		if stretches == 0 then
			return
		end
		local want = cameraPosition.Y > SEA - DEPTH
		if want ~= shown then
			shown = want
			if not want then
				for index, slot in slots do
					if slot.stretch > 0 then
						release(slot, index)
					end
				end
			end
		end
		if not shown then
			return
		end
		if now >= nextScan then
			nextScan = now + SCAN
			scan(cameraPosition)
		end
		coastSlice = coastSlice % COAST_SLICES + 1
		local centreX, centreZ = Surface.centre()
		for index = coastSlice, POOL, COAST_SLICES do
			local slot = slots[index]
			local stretch = slot.stretch
			if stretch > 0 then
				local dx, dz = middleX[stretch] - centreX, middleZ[stretch] - centreZ
				local flat = dx * dx + dz * dz > FLAT_BEYOND * FLAT_BEYOND
				if not (flat and slot.placed) then
					slot.placed = true
					local reef = isReef[stretch]
					local height = placeEnd(slot.a0, stretchA[stretch], reef)
					placeEnd(slot.a1, stretchB[stretch], reef)
					local rising = height >= slot.lastHeight
					slot.lastHeight = height
					-- A swash line is fresh on its way up the beach; a reef's when a crest is over it.
					local fresh = if reef then height > SEA + REEF_FRESH else rising
					if fresh ~= slot.fresh then
						slot.fresh = fresh
						applyStrength(slot)
					end
					if rising and height > SEA + SURF_HEIGHT and now >= nextSurf then
						surf(stretch, now)
					end
				end
			end
		end
	end
end

return Foam
