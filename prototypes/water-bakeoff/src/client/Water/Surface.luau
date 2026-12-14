--!strict
--!native
-- Spec: wiki/systems/water.md (Surface, Swell, Look)
-- The sea surface: one skinned swell patch around the camera and four plain parts that frame it out
-- to the haze. A part's ripple frames map from its corner, so the patch and the frame step with the
-- camera in whole FLIPBOOK_STUDS and the ripples stay put in the world. The swell is written
-- round-robin to the patch's bones, which it lifts, tilts and shifts sideways towards the crests.
-- Gameplay follows the swell (decision D15), so every tier draws it; tier 0 updates fewer bones a
-- frame and doesn't tilt them. The top and the underside are see-through, the top over depth sheets
-- that fade what's deeper, the deepest opaque (WaterConfig.DEPTH_SHEET_DEPTHS).
-- Changing a skinned mesh's material costs a render spike, so a frame step changes only the side of
-- the patch the camera can see; the plain parts cost nothing and switch between the top's and the
-- underside's look when the camera crosses the surface.
-- Each frame samples the swell a row of bones at a time (Swell.sampleRow) and writes each bone one
-- CFrame built from a quaternion, with no trigonometry for the tilt. Splashes' heave (Ripples) adds
-- to the swell's height and slope, and the bones under a dent that's still forming are written every
-- frame, as it moves too fast for the round-robin.
-- The patch steps and the swell fades around the water's centre: the camera, or, when the shark it
-- follows is further than FOCUS_REACH (a big shark's far camera), a point FOCUS_REACH short of it.
-- Rogue waves (Rogue.luau), when they're on, stand on the swell with a fade of their own that reaches
-- nearly to the patch's edge, so one shows rising from further off than the swell is drawn.
-- The patch sits ahead of where the camera looks, so sun rays and foam draw after it rather than under
-- its see-through surface, and under water the frame is opaque too (WaterConfig.PATCH_LEAD).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))
local Swell = require(Shared.Water.Swell)
local Rogue = require(Shared.Water.Rogue)
local Flipbook = require(script.Parent.Flipbook)
local Ripples = require(script.Parent.Ripples)

local SEA = WaterConfig.SEA_LEVEL_Y
local PATCH = WaterConfig.PATCH_SIZE
local HALF = PATCH * 0.5
local SPACING = WaterConfig.BONE_SPACING
local BONES = PATCH // SPACING + 1
local STEP = WaterConfig.FLIPBOOK_STUDS
local EXTENT = WaterConfig.WATER_EXTENT
local FULL = WaterConfig.SWELL_FULL_RADIUS
local ZERO = WaterConfig.SWELL_ZERO_RADIUS
local ROGUE_FULL = WaterConfig.ROGUE_FULL_RADIUS
local ROGUE_ZERO = WaterConfig.ROGUE_ZERO_RADIUS
local MAX_OFFSET = WaterConfig.SURFACE_MAX_OFFSET
local FOCUS_REACH = WaterConfig.FOCUS_REACH
local PATCH_LEAD = WaterConfig.PATCH_LEAD
-- How much better another axis must face the view than the current one, before the patch's lead changes to it.
local LEAD_HYSTERESIS = 0.1
local SHEET_LEAD = PATCH_LEAD + 2 * WaterConfig.FLIPBOOK_STUDS
local HYSTERESIS = WaterConfig.CROSSING_HYSTERESIS
local EPSILON = 0.003
-- The time step used to read the surface's vertical speed and acceleration, and preallocated
-- particle speeds for riding it, in steps of RIDE_SPEED_STEP studs a second.
local RIDE_DT = 0.25
local RIDE_SPEED_STEP = 0.1
local RIDE_SPEEDS: { NumberRange } = {}
for index = 1, 60 do
	RIDE_SPEEDS[index] = NumberRange.new(index * RIDE_SPEED_STEP)
end
local STILL_SPEED = NumberRange.new(0.05)
local FRAME_Y = SEA - 0.1

-- The frame's four parts around the patch, as (x offset, z offset, x size, z size) from the patch
-- centre: a pinwheel of west, north, east and south, each reaching past one corner of the patch, so
-- no part passes 2048 studs. Studio counted the same draw calls for six parts as for four
-- (2026-10-31), but six took two more material changes a ripple frame. Every edge sits on the
-- FLIPBOOK_STUDS grid, so the ripples line up across the seams.
local WIDE = EXTENT - HALF
local LONG = EXTENT + HALF
local MIDDLE = LONG * 0.5
local SHIFT = WIDE * 0.5
local FRAME_LAYOUT = {
	{ -MIDDLE, -SHIFT, WIDE, LONG },
	{ -SHIFT, MIDDLE, LONG, WIDE },
	{ MIDDLE, SHIFT, WIDE, LONG },
	{ SHIFT, -MIDDLE, LONG, WIDE },
}
local SHEET_LAYOUT = {
	{ -EXTENT * 0.5, -EXTENT * 0.5 },
	{ EXTENT * 0.5, -EXTENT * 0.5 },
	{ -EXTENT * 0.5, EXTENT * 0.5 },
	{ EXTENT * 0.5, EXTENT * 0.5 },
}

local patchParts: { BasePart } = {}
local patchOffsets: { CFrame } = {}
local patchTop: BasePart? = nil
local patchBottom: BasePart? = nil
-- The patch's model, the template it's a copy of and the folder it sits in, for letting it go while the tile sea
-- draws and making it again if the sea is ever handed back (freePatch, restorePatch).
local patchModel: Model? = nil
local patchTemplate: Model? = nil
local surfaceFolder: Instance? = nil
local patchFreed = false
local frameParts: { BasePart } = {}
local sheetParts: { BasePart } = {}
local sheetHeights: { number } = {} -- each sheet's y, as its level puts it
local sheetLayouts: { { number } | false } = {} -- where an opaque level's sheet sits, or false for a one-piece sheet
local moveParts: { BasePart } = {}
local moveCFrames: { CFrame } = {}
local sheetCFrames: { CFrame } = {}
-- One entry per bone grid point, i + j × BONES + 1.
local pointBones: { { Bone } } = {}
local pointUps: { { Vector3 } } = {}
local pointEasts: { { Vector3 } } = {}
local pointSouths: { { Vector3 } } = {}
local lastHeight: { number } = table.create(BONES * BONES, 0)
local lastShiftX: { number } = table.create(BONES * BONES, 0)
local lastShiftZ: { number } = table.create(BONES * BONES, 0)
-- One row's swell samples, for the row's points in this frame's slice.
local rowHeight: { number } = table.create(BONES, 0)
local rowSlopeX: { number } = table.create(BONES, 0)
local rowSlopeZ: { number } = table.create(BONES, 0)
local rowShiftX: { number } = table.create(BONES, 0)
local rowShiftZ: { number } = table.create(BONES, 0)
local anchorRotation = CFrame.identity
local boneCount = 0
local usingTemplate = false
local running = false
-- The other sea (wiki/systems/water.md, FFT tile water): while a place has it on, the patch, frame and sheets stay
-- out of sight, and every height asked of this module is gameplay's surface, which is that sea's.
local tiles = false
local tilesNow = 0
local visible = true
-- Which depth sheets show: 0 none, 1 all of them (over the swell patch), 2 only the opaque ones (setSheets).
local sheetMode = 0
-- Whether the camera is over a tile sea, for its sheets.
local tileAbove = true
local above = true
local tier = 0
local frameIndex = 0
local patchX = math.huge
local patchZ = math.huge
local sheetsX = math.huge
local sheetsZ = math.huge
local refreshAll = true
local shownFrame = 0
-- The water's centre (Surface.setFocus), and the shark the camera follows.
local centreX = 0
local centreZ = 0
local focus: Vector3? = nil
-- The axis the patch leads along under water: one of ±x and ±z.
local leadX = 1
local leadZ = 0
-- Whether the frame is opaque under water (Surface.setFrameOpaque).
local frameOpaque = true
-- The colour of the sea's top: WaterConfig's, or the zone's from the look (Surface.setTopColour).
local topColour = WaterConfig.TOP_COLOUR
-- The sea paint: one Texture on the patch's top and one on each of the frame's parts, showing one image pinned to the
-- world. Each part maps the image from an origin of its own (the mesh's centre, a plain part's +x +z corner), with u
-- towards -x and v towards -z, and an offset moves it along +x and +z (Studio, 2026-11-05). It bends with the bones.
local PAINT = WaterConfig.PAINT_STUDS
local PAINT_INTERVAL = 1 / WaterConfig.PAINT_HZ
local paints: { Texture } = {}
local paintParts: { BasePart } = {}
local paintOriginX: { number } = {}
local paintShown = false
local paintDue = 0

local Surface = {}

local function fade(r: number): number
	if r <= FULL then
		return 1
	elseif r >= ZERO then
		return 0
	end
	local x = 1 - (r - FULL) / (ZERO - FULL)
	return x * x * (3 - 2 * x)
end

-- A rogue wave's fade: wider than the swell's, out to just inside the patch's edge.
local function rogueFade(r: number): number
	if r <= ROGUE_FULL then
		return 1
	elseif r >= ROGUE_ZERO then
		return 0
	end
	local x = 1 - (r - ROGUE_FULL) / (ROGUE_ZERO - ROGUE_FULL)
	return x * x * (3 - 2 * x)
end

local function prepare(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.Locked = true
end

-- How see-through the top is (Surface.setTransparency), and the underside from it.
local topClear: number = WaterConfig.SURFACE_TRANSPARENCY
local function underClear(): number
	return 1 - math.min(1, (1 - topClear) * WaterConfig.UNDERSIDE_OPACITY)
end

local function topLook(part: BasePart)
	part.Material = WaterConfig.FLIPBOOK_TOP_MATERIAL
	part.Color = topColour
	part.Transparency = topClear
end

local function undersideLook(part: BasePart)
	part.Material = WaterConfig.FLIPBOOK_UNDER_MATERIAL
	part.Color = WaterConfig.UNDERSIDE_COLOUR
	part.Transparency = underClear()
end

-- Opaque while there are sun rays, so it always draws before them: its parts' centres swing past the side of the
-- view as the camera turns, and see-through ones then drew over the rays there at some headings and under them at
-- others. With no rays the order doesn't matter, and the dark night sky through the patch would show its edge
-- against an opaque frame.
local function frameUndersideLook(part: BasePart)
	if frameOpaque then
		part.Material = WaterConfig.FLIPBOOK_UNDER_MATERIAL
		part.Color = WaterConfig.FRAME_UNDER_COLOUR
		part.Transparency = 0
	else
		undersideLook(part)
	end
end

-- A plain part stands in for the patch when the template is missing: no swell, and it switches
-- looks with the frame.
local function fallbackPatch(): Model
	local model = Instance.new("Model")
	model.Name = "WaterPatchFallback"
	local part = Instance.new("Part")
	part.Name = "WaterFlat"
	part.Size = Vector3.new(PATCH, 0.2, PATCH)
	part.Parent = model
	return model
end

local function buildPatch(template: Model?, parent: Instance)
	local model = if template then template:Clone() else fallbackPatch()
	patchModel = model
	local anchor: BasePart? = nil
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			prepare(descendant)
			table.insert(patchParts, descendant)
			-- The tile asset may carry SurfaceAppearances, which would hide the ripple frames.
			for _, child in descendant:GetChildren() do
				if child:IsA("SurfaceAppearance") then
					child:Destroy()
				end
			end
			if descendant.Name == "WaterTop" then
				topLook(descendant)
				patchTop = descendant
				anchor = descendant
			elseif descendant.Name == "WaterBottom" then
				undersideLook(descendant)
				patchBottom = descendant
			elseif descendant.Name == "WaterFlat" then
				topLook(descendant)
				table.insert(frameParts, descendant)
				anchor = descendant
			end
		end
	end
	local base = assert(anchor or patchParts[1], "the WaterPatch template has no parts")
	anchorRotation = base.CFrame.Rotation
	for index, part in patchParts do
		patchOffsets[index] = base.CFrame:ToObjectSpace(part.CFrame)
	end
	model.Parent = parent

	-- Put the patch's centre at the origin on the sea plane to read each bone's grid point.
	local canonical = CFrame.new(0, SEA, 0) * anchorRotation
	for index, part in patchParts do
		part.CFrame = canonical * patchOffsets[index]
	end
	for index = 1, BONES * BONES do
		pointBones[index] = {}
		pointUps[index] = {}
		pointEasts[index] = {}
		pointSouths[index] = {}
	end
	for _, descendant in model:GetDescendants() do
		if
			descendant:IsA("Bone")
			and descendant.Name ~= "Root"
			and descendant:FindFirstChildWhichIsA("Bone") == nil
		then
			local position = descendant.WorldPosition
			local i = math.round((position.X + HALF) / SPACING)
			local j = math.round((position.Z + HALF) / SPACING)
			if i >= 0 and i < BONES and j >= 0 and j < BONES then
				local index = i + j * BONES + 1
				local rest = descendant.WorldCFrame.Rotation
				table.insert(pointBones[index], descendant)
				table.insert(pointUps[index], rest:VectorToObjectSpace(Vector3.yAxis))
				table.insert(pointEasts[index], rest:VectorToObjectSpace(Vector3.xAxis))
				table.insert(pointSouths[index], rest:VectorToObjectSpace(Vector3.zAxis))
				boneCount += 1
			end
		end
	end
end

-- Only seen from above, so it's taken away at other times. A part's LocalTransparencyModifier doesn't hide its Texture.
local function showPaint()
	local show = running and visible and above and tier >= WaterConfig.PAINT_MIN_TIER
	if show ~= paintShown then
		paintShown = show
		for index, texture in paints do
			texture.Parent = if show then paintParts[index] else nil
		end
	end
end

local function addPaint(part: BasePart)
	local texture = Instance.new("Texture")
	texture.Name = "SeaPaint"
	texture.Texture = WaterConfig.PAINT_TEXTURE
	texture.Face = Enum.NormalId.Top
	texture.StudsPerTileU = PAINT
	texture.StudsPerTileV = PAINT
	table.insert(paints, texture)
	table.insert(paintParts, part)
	table.insert(paintOriginX, 0)
end

local function setPaintOrigin(index: number, x: number, z: number)
	paintOriginX[index] = x
	paints[index].OffsetStudsV = -z % PAINT
end

local function setVisible(value: boolean)
	visible = value
	local modifier = if value then 0 else 1
	for _, part in moveParts do
		part.LocalTransparencyModifier = modifier
	end
	showPaint()
end

-- Mode 2 is for a see-through tile sea: a see-through sheet under it would draw over or under each tile by where
-- their centres fall, and the tiles' centres are everywhere, so only the opaque level shows there.
local function setSheets(mode: number)
	if mode ~= sheetMode then
		sheetMode = mode
		for index, sheet in sheetParts do
			local show = mode == 1 or (mode == 2 and sheetLayouts[index] ~= false)
			sheet.LocalTransparencyModifier = if show then 0 else 1
		end
	end
end

local function showSheets(show: boolean)
	setSheets(if show then 1 else 0)
end

local function flattenBones()
	for index = 1, BONES * BONES do
		if lastHeight[index] ~= 0 or lastShiftX[index] ~= 0 or lastShiftZ[index] ~= 0 then
			lastHeight[index] = 0
			lastShiftX[index] = 0
			lastShiftZ[index] = 0
			for _, bone in pointBones[index] do
				bone.Transform = CFrame.identity
			end
		end
	end
end

-- Step the patch and the frame to (x, z) and the sheets to (underX, underZ), in whole FLIPBOOK_STUDS. The sheets
-- centre on the water's centre, not the patch's: they meet in a seam, and the one with its centre behind the camera
-- draws over the surface, so the seam showed as a line across the sea when they led the view (Studio, 2026-11-05).
local function moveSheets(underX: number, underZ: number)
	sheetsX = underX
	sheetsZ = underZ
	for index in sheetParts do
		local layout = sheetLayouts[index]
		if layout then
			local at = layout :: { number }
			sheetCFrames[index] = CFrame.new(underX + at[1], sheetHeights[index], underZ + at[2])
		else
			-- One see-through sheet, further along the view than the patch, so it always draws before it.
			sheetCFrames[index] =
				CFrame.new(underX + leadX * SHEET_LEAD, sheetHeights[index], underZ + leadZ * SHEET_LEAD)
		end
	end
	Workspace:BulkMoveTo(sheetParts, sheetCFrames, Enum.BulkMoveMode.FireCFrameChanged)
end

local function movePatch(x: number, z: number, underX: number, underZ: number)
	patchX = x
	patchZ = z
	local count = 0
	local centre = CFrame.new(x, SEA, z) * anchorRotation
	for index, offset in patchOffsets do
		count = index
		moveCFrames[index] = centre * offset
	end
	for index, layout in FRAME_LAYOUT do
		moveCFrames[count + index] = CFrame.new(x + layout[1], FRAME_Y, z + layout[2])
	end
	if #paints > 0 then
		setPaintOrigin(1, x, z)
		for index, layout in FRAME_LAYOUT do
			setPaintOrigin(index + 1, x + layout[1] + layout[3] * 0.5, z + layout[2] + layout[4] * 0.5)
		end
		-- The new origins need the new u in the same frame, or the image jumps for a frame.
		paintDue = 0
	end
	Workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	moveSheets(underX, underZ)
end

-- The rotation that turns world up into the surface normal for a slope (∂h/∂x, ∂h/∂z): atan of
-- the steepness about a level axis, as a quaternion's x, z and w (its y is 0). The half angle's
-- cosine and sine come from the angle's cosine, 1 / √(1 + steepness²), without trigonometry.
local function slopeTilt(slopeX: number, slopeZ: number): (number, number, number)
	local steepness = math.sqrt(slopeX * slopeX + slopeZ * slopeZ)
	if steepness < 1e-4 then
		return 0, 0, 1
	end
	local cosine = 1 / math.sqrt(1 + steepness * steepness)
	local w = math.sqrt(0.5 + 0.5 * cosine)
	-- sin(angle / 2) / steepness, as sin(angle) = steepness × cosine.
	local scale = cosine / (2 * w)
	return -slopeZ * scale, slopeX * scale, w
end

-- Write grid point `index`'s bones for the sea there, already faded: lifted by `height`, shifted
-- towards the crests and tilted to the slope, unless that barely changed since they were last written.
local function setPoint(
	index: number,
	height: number,
	slopeX: number,
	slopeZ: number,
	shiftX: number,
	shiftZ: number,
	tilted: boolean
)
	local tiltX = 0
	local tiltZ = 0
	local tiltW = 1
	if tilted then
		tiltX, tiltZ, tiltW = slopeTilt(slopeX, slopeZ)
	end
	local last = lastHeight[index]
	-- Near a crest the height barely changes while the shift changes fastest, so test both.
	if
		math.abs(height - last) >= EPSILON
		or math.abs(shiftX - lastShiftX[index]) >= EPSILON
		or math.abs(shiftZ - lastShiftZ[index]) >= EPSILON
		or (height == 0 and last ~= 0)
	then
		lastHeight[index] = height
		lastShiftX[index] = shiftX
		lastShiftZ[index] = shiftZ
		local bones = pointBones[index]
		local ups = pointUps[index]
		local easts = pointEasts[index]
		local souths = pointSouths[index]
		for b = 1, #bones do
			-- Move in world axes, then tilt to the slope in world space: rest⁻¹ · tilt · rest,
			-- which is the tilt about its axis turned into the bone's rest frame.
			local move = ups[b] * height + easts[b] * shiftX + souths[b] * shiftZ
			local axis = easts[b] * tiltX + souths[b] * tiltZ
			bones[b].Transform = CFrame.new(move.X, move.Y, move.Z, axis.X, axis.Y, axis.Z, tiltW)
		end
	end
end

-- The sea at grid point `index`, over the sea's point (worldX, worldZ), r studs from the water's
-- centre: the swell and splashes' heave (offset, slope and shift) faded and clamped, plus any rogue
-- wave near (Rogue.near found `rogues` of them this frame) under its own fade.
local function drawPoint(
	index: number,
	worldX: number,
	worldZ: number,
	r: number,
	now: number,
	offset: number,
	slopeX: number,
	slopeZ: number,
	shiftX: number,
	shiftZ: number,
	rogues: number,
	tilted: boolean
)
	local f = fade(r)
	local height, sx, sz, hx, hz = 0, 0, 0, 0, 0
	if f > 0 then
		height = math.clamp(f * offset, -MAX_OFFSET, MAX_OFFSET)
		sx = f * slopeX
		sz = f * slopeZ
		hx = f * shiftX
		hz = f * shiftZ
	end
	if rogues > 0 then
		local fr = rogueFade(r)
		if fr > 0 then
			fr *= Swell.calm(worldX, worldZ)
			local rh, rsx, rsz, rhx, rhz = Rogue.sampleNear(worldX, worldZ, now)
			height += fr * rh
			sx += fr * rsx
			sz += fr * rsz
			hx += fr * rhx
			hz += fr * rhz
		end
	end
	setPoint(index, height, sx, sz, hx, hz, tilted)
end

-- A third (tier 1) or half (tier 2) of the bones a frame, or all of them right after the patch
-- stepped, since every bone then sits over a new point of the sea; and every bone under a dent
-- still forming.
local function updateBones(now: number)
	frameIndex += 1
	local slices = if refreshAll then 1 elseif tier >= 2 then 2 elseif tier == 1 then 3 else 4
	local tilted = tier >= 1
	local slice = frameIndex % slices
	refreshAll = false
	local withHeave = Ripples.active()
	-- Drawing the wave field (Swell.ocean, where the tiles couldn't be made), the patch has no rogue waves: gameplay's
	-- surface doesn't either.
	local rogues = if Swell.ocean() then 0 else Rogue.near(centreX, centreZ, now, ROGUE_ZERO)
	local originX = patchX - HALF
	local originZ = patchZ - HALF
	local step = slices * SPACING
	for j = 0, BONES - 1 do
		local worldZ = originZ + j * SPACING
		local dz = worldZ - centreZ
		-- The row's points in this slice, (i + j) % slices == slice: n of them from i = first.
		local first = (slice - j) % slices
		local n = (BONES - 1 - first) // slices + 1
		local x0 = originX + first * SPACING
		local reached = math.abs(dz) < ZERO
		if reached then
			Swell.sampleRow(x0, worldZ, now, step, n, rowHeight, rowSlopeX, rowSlopeZ, rowShiftX, rowShiftZ)
		end
		for k = 1, n do
			local worldX = x0 + (k - 1) * step
			local dx = worldX - centreX
			local r = math.sqrt(dx * dx + dz * dz)
			local offset, slopeX, slopeZ, shiftX, shiftZ = 0, 0, 0, 0, 0
			if reached then
				offset = rowHeight[k]
				slopeX = rowSlopeX[k]
				slopeZ = rowSlopeZ[k]
				shiftX = rowShiftX[k]
				shiftZ = rowShiftZ[k]
				if withHeave and r < ZERO then
					local heave, heaveX, heaveZ = Ripples.sample(worldX, worldZ, now)
					offset += heave
					slopeX += heaveX
					slopeZ += heaveZ
				end
			end
			local index = first + (k - 1) * slices + j * BONES + 1
			drawPoint(index, worldX, worldZ, r, now, offset, slopeX, slopeZ, shiftX, shiftZ, rogues, tilted)
		end
	end
	if not withHeave or slices == 1 then
		return
	end
	-- The points under a fast-moving dent that this frame's slice left out.
	local minX, minZ, maxX, maxZ = Ripples.hotArea(now)
	if minX > maxX then
		return
	end
	local i0 = math.max(0, math.ceil((minX - originX) / SPACING))
	local i1 = math.min(BONES - 1, math.floor((maxX - originX) / SPACING))
	local j0 = math.max(0, math.ceil((minZ - originZ) / SPACING))
	local j1 = math.min(BONES - 1, math.floor((maxZ - originZ) / SPACING))
	for j = j0, j1 do
		local worldZ = originZ + j * SPACING
		local dz = worldZ - centreZ
		for i = i0, i1 do
			if (i + j) % slices ~= slice then
				local worldX = originX + i * SPACING
				local dx = worldX - centreX
				local r = math.sqrt(dx * dx + dz * dz)
				if r < ZERO then
					local offset, slopeX, slopeZ, shiftX, shiftZ = Swell.sample(worldX, worldZ, now)
					local heave, heaveX, heaveZ = Ripples.sample(worldX, worldZ, now)
					offset += heave
					slopeX += heaveX
					slopeZ += heaveZ
					local index = i + j * BONES + 1
					drawPoint(index, worldX, worldZ, r, now, offset, slopeX, slopeZ, shiftX, shiftZ, rogues, tilted)
				end
			end
		end
	end
end

-- Show ripple frame `index` on what the camera can see: one side of the patch and the frame.
local function showFrame(index: number)
	shownFrame = index
	local name = if above then Flipbook.topName(index) else Flipbook.underName(index)
	local patchSide = if above then patchTop else patchBottom
	if patchSide then
		patchSide.MaterialVariant = name
	end
	for _, part in frameParts do
		part.MaterialVariant = name
	end
end

local function setSide(newAbove: boolean)
	above = newAbove
	for _, part in frameParts do
		if newAbove then
			topLook(part)
		else
			frameUndersideLook(part)
		end
	end
	showPaint()
end

function Surface.init(template: Instance?)
	local folder = Instance.new("Folder")
	folder.Name = "WaterSurface"
	folder.Parent = Workspace
	local model: Model? = if template and template:IsA("Model") then template else nil
	usingTemplate = model ~= nil
	patchTemplate = model
	surfaceFolder = folder
	buildPatch(model, folder)
	for _, part in patchParts do
		table.insert(moveParts, part)
	end
	for _, layout in FRAME_LAYOUT do
		local part = Instance.new("Part")
		part.Name = "WaterFrame"
		part.Size = Vector3.new(layout[3], 0.2, layout[4])
		prepare(part)
		topLook(part)
		part.Parent = folder
		table.insert(frameParts, part)
		table.insert(moveParts, part)
	end
	-- No template, no swell, so no crests for the paint to follow.
	if patchTop then
		addPaint(patchTop)
		for _, part in frameParts do
			addPaint(part)
		end
	end
	-- Each level of depth sheet, shallowest first, as four quarters round the patch.
	-- An opaque level needs no draw order, so it's four sheets out to WATER_EXTENT. See-through pieces drew over or
	-- under the surface by where their centres fell, which showed a dark rectangle where they met (Studio, 2026-11-05),
	-- so a see-through level is one sheet, as big as a part can be.
	for level, depth in WaterConfig.DEPTH_SHEET_DEPTHS do
		local transparency = WaterConfig.DEPTH_SHEET_TRANSPARENCY[level] or 0
		local pieces: { any } = if transparency > 0 then { false } else SHEET_LAYOUT
		for _, layout in pieces do
			local sheet = Instance.new("Part")
			sheet.Name = "DepthSheet"
			sheet.Size = if layout then Vector3.new(EXTENT, 1, EXTENT) else Vector3.new(2048, 1, 2048)
			sheet.Material = Enum.Material.SmoothPlastic
			sheet.Color = WaterConfig.DEPTH_SHEET_COLOUR
			prepare(sheet)
			sheet.Transparency = transparency
			sheet.LocalTransparencyModifier = 1
			sheet.Parent = folder
			table.insert(sheetParts, sheet)
			table.insert(sheetHeights, SEA - depth - 0.5)
			table.insert(sheetLayouts, layout)
			table.insert(sheetCFrames, CFrame.identity)
		end
	end
	for index = 1, #moveParts do
		moveCFrames[index] = CFrame.identity
	end
	setVisible(false)
end

function Surface.describe(): string
	local patch = if usingTemplate
		then ("patch %d studs with %d bones"):format(PATCH, boneCount)
		else "FALLBACK flat patch (no WaterPatch template found, so no swell)"
	return patch .. ", " .. Flipbook.describe()
end

function Surface.start(newTier: number)
	tier = newTier
	running = true
	frameIndex = 0
	shownFrame = 0
	patchX = math.huge
	patchZ = math.huge
	refreshAll = true
	Flipbook.setTier(newTier)
	flattenBones()
	-- While the tile sea draws (Surface.setTiles), the patch, its frame and its paint stay hidden. A graphics change
	-- starts the patch again at its new tier, and showing it then left a flat sea standing in the tiles' troughs, as
	-- update() never hides it while the tiles draw (the user, 2026-11-13: "Changing graphics settings bugs out the
	-- water").
	setVisible(not tiles)
end

function Surface.stop()
	running = false
	flattenBones()
	setVisible(false)
	showSheets(false)
end

-- Height of the drawn surface at (x, z): sea level plus the swell, faded with distance from the
-- water's centre, and any rogue wave under its own fade. Splashes' heave is left out, so a shark's own
-- dent can't read as a crossing. The bones are drawn shifted towards the crests, so the sea's point
-- that ends up over (x, z) is found by undoing the shift once.
function Surface.drawnHeight(x: number, z: number, now: number): number
	if tiles then
		return SEA + Swell.height(x, z, now)
	end
	if not running or boneCount == 0 then
		return SEA
	end
	local dx = x - centreX
	local dz = z - centreZ
	local r = math.sqrt(dx * dx + dz * dz)
	local f = fade(r)
	if Swell.ocean() then
		-- The patch drawn from the wave field, where the tiles couldn't be made: gameplay's surface, which undoes the
		-- field's shift four times over (once leaves up to 2 studs), faded and held as the bones are.
		if f <= 0 then
			return SEA
		end
		return SEA + math.clamp(f * Swell.height(x, z, now), -MAX_OFFSET, MAX_OFFSET)
	end
	local fr = if Rogue.ON then rogueFade(r) * Swell.calm(x, z) else 0
	if f <= 0 and fr <= 0 then
		return SEA
	end
	local shiftX, shiftZ = Swell.shift(x, z, now)
	local sx, sz = f * shiftX, f * shiftZ
	if fr > 0 then
		local rogueX, rogueZ = Rogue.shift(x, z, now)
		sx += fr * rogueX
		sz += fr * rogueZ
	end
	local height = math.clamp(f * Swell.offset(x - sx, z - sz, now), -MAX_OFFSET, MAX_OFFSET)
	if fr > 0 then
		height += fr * Rogue.offset(x - sx, z - sz, now)
	end
	return SEA + height
end

-- The mesh's height as drawn now at (x, z), from what its bones were last given: splashes' heave, the slices bones wait
-- for and all. Between bones the mesh is straight lines, up to a stud or so off the swell's own curve (drawnHeight), and
-- foam laid by that curve floated and sank (Studio, 2026-11-05). The bones are shifted sideways, so this first finds the
-- grid point that ends up over (x, z). Costs no trigonometry. Off the patch the sea is flat.
local function meshHeight(x: number, z: number): number
	if tiles then
		return SEA + Swell.height(x, z, tilesNow)
	end
	local originX = patchX - HALF
	local originZ = patchZ - HALF
	local u = (x - originX) / SPACING
	local v = (z - originZ) / SPACING
	local last = BONES - 1
	for _ = 1, 2 do
		if not (u >= 0 and v >= 0 and u < last and v < last) then
			return SEA
		end
		local i = u // 1
		local j = v // 1
		local fu = u - i
		local fv = v - j
		local k = i + j * BONES + 1
		local w0 = (1 - fu) * (1 - fv)
		local w1 = fu * (1 - fv)
		local w2 = (1 - fu) * fv
		local w3 = fu * fv
		local shiftX = lastShiftX[k] * w0
			+ lastShiftX[k + 1] * w1
			+ lastShiftX[k + BONES] * w2
			+ lastShiftX[k + BONES + 1] * w3
		local shiftZ = lastShiftZ[k] * w0
			+ lastShiftZ[k + 1] * w1
			+ lastShiftZ[k + BONES] * w2
			+ lastShiftZ[k + BONES + 1] * w3
		u = (x - shiftX - originX) / SPACING
		v = (z - shiftZ - originZ) / SPACING
	end
	if not (u >= 0 and v >= 0 and u < last and v < last) then
		return SEA
	end
	local i = u // 1
	local j = v // 1
	local fu = u - i
	local fv = v - j
	local k = i + j * BONES + 1
	return SEA
		+ lastHeight[k] * (1 - fu) * (1 - fv)
		+ lastHeight[k + 1] * fu * (1 - fv)
		+ lastHeight[k + BONES] * (1 - fu) * fv
		+ lastHeight[k + BONES + 1] * fu * fv
end

Surface.meshHeight = meshHeight

-- The flat plane that best fits the mesh over a rectangle round (x, z), reaching `along` studs each way along the level
-- heading (alongX, alongZ) and `across` each way across it: its height at the centre, and its slope along x and z. For
-- things laid flat over more of the sea than one point can speak for, so they don't float at one end and sink at the other.
function Surface.meshPlane(
	x: number,
	z: number,
	alongX: number,
	alongZ: number,
	along: number,
	across: number
): (number, number, number)
	local middle = meshHeight(x, z)
	local ahead = meshHeight(x + alongX * along, z + alongZ * along)
	local behind = meshHeight(x - alongX * along, z - alongZ * along)
	local left = meshHeight(x - alongZ * across, z + alongX * across)
	local right = meshHeight(x + alongZ * across, z - alongX * across)
	local slopeAlong = (ahead - behind) / (2 * along)
	local slopeAcross = (left - right) / (2 * across)
	return (middle + ahead + behind + left + right) / 5,
		slopeAlong * alongX - slopeAcross * alongZ,
		slopeAlong * alongZ + slopeAcross * alongX
end

-- Whether the surface is drawn with a swell: at every tier, given the patch template.
function Surface.hasSwell(): boolean
	return tiles or (running and boneCount > 0)
end

-- The patch again, from its template, after freePatch: only for a sea handed back from the tiles, which outside
-- Studio never happens (the server's SeaKind goes to "ride" once and stays).
local function restorePatch()
	if not patchFreed then
		return
	end
	patchFreed = false
	local folder = surfaceFolder
	if not folder then
		return
	end
	buildPatch(patchTemplate, folder)
	table.clear(moveParts)
	table.clear(moveCFrames)
	for _, part in patchParts do
		table.insert(moveParts, part)
	end
	for _, part in frameParts do
		table.insert(moveParts, part)
	end
	for index = 1, #moveParts do
		moveCFrames[index] = CFrame.identity
	end
	if patchTop then
		addPaint(patchTop)
		for _, part in frameParts do
			addPaint(part)
		end
	end
end

-- While the tile sea draws, the patch does nothing: it's out of sight and never stepped. Once the tiles are the sea
-- for good, the map's client calls this, and the patch's two skinned meshes, their bones and the sea's paint go:
-- about 180 instances and two meshes of 2,401 vertices each that a client otherwise holds all session for a sea it
-- never draws. The frame's four plain parts and the depth sheets stay (the sheets are the deep water under
-- see-through tiles), and so does the template, to make the patch from again if the tiles are ever taken away.
function Surface.freePatch()
	if patchFreed or not tiles or not usingTemplate then
		return
	end
	patchFreed = true
	for _, texture in paints do
		texture:Destroy()
	end
	table.clear(paints)
	table.clear(paintParts)
	table.clear(paintOriginX)
	local model = patchModel
	patchModel = nil
	if model then
		model:Destroy()
	end
	table.clear(patchParts)
	table.clear(patchOffsets)
	patchTop = nil
	patchBottom = nil
	boneCount = 0
	for index = 1, BONES * BONES do
		pointBones[index] = {}
		pointUps[index] = {}
		pointEasts[index] = {}
		pointSouths[index] = {}
		lastHeight[index] = 0
		lastShiftX[index] = 0
		lastShiftZ[index] = 0
	end
	table.clear(moveParts)
	table.clear(moveCFrames)
	for index, part in frameParts do
		moveParts[index] = part
		moveCFrames[index] = CFrame.identity
	end
end

-- Whether the patch has been let go (for the sea's playtest).
function Surface.patchFreed(): boolean
	return patchFreed
end

-- Hands the sea over to the FFT tile water, or takes it back.
function Surface.setTiles(on: boolean)
	if on == tiles then
		return
	end
	tiles = on
	if on then
		flattenBones()
		setVisible(false)
		showSheets(false)
	elseif running then
		restorePatch()
		patchX = math.huge
		patchZ = math.huge
		refreshAll = true
		setVisible(true)
	end
end

function Surface.tiles(): boolean
	return tiles
end

-- How see-through the sea is, 0 to 1 (WaterConfig.SURFACE_TRANSPARENCY until a player's setting says): the patch's
-- top and the frame's, the underside from it, and whether the tile seas have sheets under them.
function Surface.setTransparency(t: number)
	t = math.clamp(t, 0, 1)
	if t == topClear then
		return
	end
	topClear = t
	if patchTop then
		patchTop.Transparency = topClear
	end
	if patchBottom then
		patchBottom.Transparency = underClear()
	end
	for _, part in frameParts do
		if above then
			part.Transparency = topClear
		else
			frameUndersideLook(part)
		end
	end
end

function Surface.transparency(): number
	return topClear
end

-- The water tier the surface runs at, or -1 when it isn't running.
function Surface.currentTier(): number
	return if running then tier else -1
end

-- Make the next particles from a flat emitter (one facing along its vertical velocity) move up and
-- down with the drawn surface at (x, z): the surface's vertical speed and acceleration there, read
-- from three samples of its height. Such particles stay on a swelling surface for a few seconds.
function Surface.ride(particles: ParticleEmitter, x: number, z: number, now: number)
	if not Surface.hasSwell() then
		particles.EmissionDirection = Enum.NormalId.Top
		particles.Speed = STILL_SPEED
		particles.Acceleration = Vector3.zero
		return
	end
	local before = Surface.drawnHeight(x, z, now - RIDE_DT)
	local here = Surface.drawnHeight(x, z, now)
	local after = Surface.drawnHeight(x, z, now + RIDE_DT)
	local speed = (after - before) / (2 * RIDE_DT)
	particles.EmissionDirection = if speed >= 0 then Enum.NormalId.Top else Enum.NormalId.Bottom
	local step = math.clamp(math.round(math.abs(speed) / RIDE_SPEED_STEP), 0, #RIDE_SPEEDS)
	particles.Speed = if step == 0 then STILL_SPEED else RIDE_SPEEDS[step]
	particles.Acceleration = Vector3.new(0, (after - 2 * here + before) / (RIDE_DT * RIDE_DT), 0)
end

-- The shark the camera follows, or nil to centre the water on the camera (Surface.update).
function Surface.setFocus(point: Vector3?)
	focus = point
end

-- The water's centre, x and z: where the swell is drawn around, and fades from.
function Surface.centre(): (number, number)
	return centreX, centreZ
end

-- surfaceY is the drawn surface's height under the camera, Surface.drawnHeight there.
-- The colour of the sea's top where the camera is. Called every frame with an eased colour, so it writes the parts
-- only when it's moved by a couple of levels.
function Surface.setTopColour(colour: Color3)
	local most = 2 / 255
	if
		math.abs(colour.R - topColour.R) < most
		and math.abs(colour.G - topColour.G) < most
		and math.abs(colour.B - topColour.B) < most
	then
		return
	end
	topColour = colour
	if patchTop then
		patchTop.Color = colour
	end
	if above then
		for _, part in frameParts do
			part.Color = colour
		end
	end
end

-- UnderwaterFx says whether the sun is up, so whether there are rays for the frame to stay out of the way of.
function Surface.setFrameOpaque(opaque: boolean)
	if opaque == frameOpaque then
		return
	end
	frameOpaque = opaque
	if not above then
		for _, part in frameParts do
			frameUndersideLook(part)
		end
	end
end

-- The point the patch centres on: PATCH_LEAD ahead of the camera along the axis it most faces, or the water's
-- centre if that's already further along (a big shark's far camera). Swells out of view behind the camera aren't
-- drawn, which only a camera looking back past straight up or down could notice.
local function leadPoint(cameraPosition: Vector3, look: Vector3): (number, number)
	local lookX = look.X
	local lookZ = look.Z
	local bestX = if math.abs(lookX) >= math.abs(lookZ) then math.sign(lookX) else 0
	local bestZ = if math.abs(lookX) >= math.abs(lookZ) then 0 else math.sign(lookZ)
	if bestX * lookX + bestZ * lookZ > leadX * lookX + leadZ * lookZ + LEAD_HYSTERESIS then
		leadX = bestX
		leadZ = bestZ
	end
	local pull = (centreX - cameraPosition.X) * leadX + (centreZ - cameraPosition.Z) * leadZ
	local lead = math.max(PATCH_LEAD - pull, 0)
	return centreX + leadX * lead, centreZ + leadZ * lead
end

function Surface.update(now: number, cameraPosition: Vector3, cameraLook: Vector3, surfaceY: number)
	if not running then
		return
	end
	-- The water's centre: the camera, or FOCUS_REACH short of a shark further off than that.
	centreX = cameraPosition.X
	centreZ = cameraPosition.Z
	if focus then
		local dx = focus.X - centreX
		local dz = focus.Z - centreZ
		local distance = math.sqrt(dx * dx + dz * dz)
		if distance > FOCUS_REACH then
			local pull = (distance - FOCUS_REACH) / distance
			centreX += dx * pull
			centreZ += dz * pull
		end
	end
	if tiles then
		tilesNow = now
		-- Under a see-through tile sea, seen from above, the opaque sheets are the deep water, so nothing below shows
		-- as if through air. Which side the camera is on, with the patch's hysteresis, so a camera skimming the waves
		-- doesn't flicker them.
		if tileAbove and cameraPosition.Y < surfaceY - HYSTERESIS then
			tileAbove = false
		elseif not tileAbove and cameraPosition.Y > surfaceY + HYSTERESIS then
			tileAbove = true
		end
		local deep = topClear > 0 and tileAbove
		setSheets(if deep then 2 else 0)
		if deep then
			local underX = math.round(centreX / STEP) * STEP
			local underZ = math.round(centreZ / STEP) * STEP
			if underX ~= sheetsX or underZ ~= sheetsZ then
				moveSheets(underX, underZ)
			end
		end
		return
	end
	local show = cameraPosition.Y > SEA - WaterConfig.HIDE_DEPTH
	if show ~= visible then
		setVisible(show)
	end
	if not show then
		return
	end

	-- Which side the camera sees, with hysteresis so skimming the surface doesn't flicker.
	local sideChanged = false
	if above and cameraPosition.Y < surfaceY - HYSTERESIS then
		setSide(false)
		sideChanged = true
	elseif not above and cameraPosition.Y > surfaceY + HYSTERESIS then
		setSide(true)
		sideChanged = true
	end
	-- From below, the sheets would be a floor under the camera; they only fake depth from above.
	showSheets(above)

	local x, z = leadPoint(cameraPosition, cameraLook)
	x = math.round(x / STEP) * STEP
	z = math.round(z / STEP) * STEP
	local underX = math.round(centreX / STEP) * STEP
	local underZ = math.round(centreZ / STEP) * STEP
	if x ~= patchX or z ~= patchZ or underX ~= sheetsX or underZ ~= sheetsZ then
		-- A change of lead moves the patch, so the one-piece sheet follows with it here.
		movePatch(x, z, underX, underZ)
		refreshAll = true
	end
	if Flipbook.isAvailable() then
		local index = Flipbook.frameAt(now)
		if index ~= shownFrame or sideChanged then
			showFrame(index)
		end
	end
	if paintShown and now >= paintDue then
		paintDue = now + PAINT_INTERVAL
		local along = Swell.firstCrestX(now)
		for index, texture in paints do
			texture.OffsetStudsU = (along - paintOriginX[index]) % PAINT
		end
	end
	if boneCount > 0 then
		updateBones(now)
	end
end

return Surface
