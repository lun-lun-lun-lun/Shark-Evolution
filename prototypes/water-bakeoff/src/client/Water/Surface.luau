--!strict
--!native
-- Spec: wiki/systems/water.md (Surface, Swell, Look)
-- The sea surface: one skinned swell patch around the camera and four plain parts that frame it out
-- to the haze. A part's ripple frames map from its corner, so the patch and the frame step with the
-- camera in whole FLIPBOOK_STUDS and the ripples stay put in the world. The swell is written
-- round-robin to the patch's bones, which it lifts, tilts and shifts sideways towards the crests.
-- Gameplay follows the swell (decision D15), so every tier draws it; tier 0 updates fewer bones a
-- frame and doesn't tilt them. The top is half see-through over opaque depth sheets; the underside
-- is opaque, so the sun rays under it draw (WaterConfig.UNDERSIDE_TRANSPARENCY).
-- Changing a skinned mesh's material costs a render spike, so a frame step changes only the side of
-- the patch the camera can see; the plain parts cost nothing and switch between the top's and the
-- underside's look when the camera crosses the surface.
-- Each frame samples the swell a row of bones at a time (Swell.sampleRow) and writes each bone one
-- CFrame built from a quaternion, with no trigonometry for the tilt.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))
local Swell = require(Shared.Water.Swell)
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
local MAX_OFFSET = WaterConfig.SURFACE_MAX_OFFSET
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
local SHEET_Y = SEA - WaterConfig.DEPTH_SHEET_DEPTH - 0.5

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
local frameParts: { BasePart } = {}
local sheetParts: { BasePart } = {}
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
local visible = true
local sheetShown = false
local above = true
local tier = 0
local frameIndex = 0
local patchX = math.huge
local patchZ = math.huge
local refreshAll = true
local shownFrame = 0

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

local function prepare(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.Locked = true
end

local function topLook(part: BasePart)
	part.Material = WaterConfig.FLIPBOOK_TOP_MATERIAL
	part.Color = WaterConfig.TOP_COLOUR
	part.Transparency = WaterConfig.SURFACE_TRANSPARENCY
end

local function undersideLook(part: BasePart)
	part.Material = WaterConfig.FLIPBOOK_UNDER_MATERIAL
	part.Color = WaterConfig.UNDERSIDE_COLOUR
	part.Transparency = WaterConfig.UNDERSIDE_TRANSPARENCY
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

local function setVisible(value: boolean)
	visible = value
	local modifier = if value then 0 else 1
	for _, part in moveParts do
		part.LocalTransparencyModifier = modifier
	end
end

local function showSheets(show: boolean)
	if show ~= sheetShown then
		sheetShown = show
		local modifier = if show then 0 else 1
		for _, sheet in sheetParts do
			sheet.LocalTransparencyModifier = modifier
		end
	end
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

-- Step the patch, the frame and the sheets to the camera, in whole FLIPBOOK_STUDS.
local function movePatch(x: number, z: number)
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
	for index, layout in SHEET_LAYOUT do
		sheetCFrames[index] = CFrame.new(x + layout[1], SHEET_Y, z + layout[2])
	end
	Workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	Workspace:BulkMoveTo(sheetParts, sheetCFrames, Enum.BulkMoveMode.FireCFrameChanged)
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

-- A third (tier 1) or half (tier 2) of the bones a frame, or all of them right after the patch
-- stepped, since every bone then sits over a new point of the sea.
local function updateBones(now: number, cameraPosition: Vector3)
	frameIndex += 1
	local slices = if refreshAll then 1 elseif tier >= 2 then 2 elseif tier == 1 then 3 else 4
	local tilted = tier >= 1
	local slice = frameIndex % slices
	refreshAll = false
	local withRipples = tier >= 2
	local originX = patchX - HALF
	local originZ = patchZ - HALF
	local step = slices * SPACING
	for j = 0, BONES - 1 do
		local worldZ = originZ + j * SPACING
		local dz = worldZ - cameraPosition.Z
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
			local dx = worldX - cameraPosition.X
			local f = if reached then fade(math.sqrt(dx * dx + dz * dz)) else 0
			local height = 0
			local shiftX = 0
			local shiftZ = 0
			local tiltX = 0
			local tiltZ = 0
			local tiltW = 1
			if f > 0 then
				local offset = rowHeight[k]
				if withRipples then
					offset += Ripples.sample(worldX, worldZ, now)
				end
				height = math.clamp(f * offset, -MAX_OFFSET, MAX_OFFSET)
				shiftX = f * rowShiftX[k]
				shiftZ = f * rowShiftZ[k]
				if tilted then
					tiltX, tiltZ, tiltW = slopeTilt(f * rowSlopeX[k], f * rowSlopeZ[k])
				end
			end
			local index = first + (k - 1) * slices + j * BONES + 1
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
			undersideLook(part)
		end
	end
end

function Surface.init(template: Instance?)
	local folder = Instance.new("Folder")
	folder.Name = "WaterSurface"
	folder.Parent = Workspace
	local model: Model? = if template and template:IsA("Model") then template else nil
	usingTemplate = model ~= nil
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
	for _ in SHEET_LAYOUT do
		local sheet = Instance.new("Part")
		sheet.Name = "DepthSheet"
		sheet.Size = Vector3.new(EXTENT, 1, EXTENT)
		sheet.Material = Enum.Material.SmoothPlastic
		sheet.Color = WaterConfig.DEPTH_SHEET_COLOUR
		prepare(sheet)
		sheet.LocalTransparencyModifier = 1
		sheet.Parent = folder
		table.insert(sheetParts, sheet)
		table.insert(sheetCFrames, CFrame.identity)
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
	setVisible(true)
end

function Surface.stop()
	running = false
	flattenBones()
	setVisible(false)
	showSheets(false)
end

-- Height of the drawn surface at (x, z): sea level plus the faded swell. Ripples are left out,
-- as the spec says for the camera-crossing test. The bones are drawn shifted towards the crests,
-- so the sea's point that ends up over (x, z) is found by undoing the shift once.
function Surface.drawnHeight(x: number, z: number, now: number, cameraPosition: Vector3): number
	if not running or boneCount == 0 then
		return SEA
	end
	local dx = x - cameraPosition.X
	local dz = z - cameraPosition.Z
	local f = fade(math.sqrt(dx * dx + dz * dz))
	if f <= 0 then
		return SEA
	end
	local shiftX, shiftZ = Swell.shift(x, z, now)
	return SEA + math.clamp(f * Swell.offset(x - f * shiftX, z - f * shiftZ, now), -MAX_OFFSET, MAX_OFFSET)
end

-- The drawn surface at (x, z): its height, as drawnHeight gives it, and its slope along x and z,
-- for things laid flat on it such as foam.
function Surface.drawnSurface(x: number, z: number, now: number, cameraPosition: Vector3): (number, number, number)
	if not running or boneCount == 0 then
		return SEA, 0, 0
	end
	local dx = x - cameraPosition.X
	local dz = z - cameraPosition.Z
	local f = fade(math.sqrt(dx * dx + dz * dz))
	if f <= 0 then
		return SEA, 0, 0
	end
	local shiftX, shiftZ = Swell.shift(x, z, now)
	local height, slopeX, slopeZ = Swell.sample(x - f * shiftX, z - f * shiftZ, now)
	return SEA + math.clamp(f * height, -MAX_OFFSET, MAX_OFFSET), f * slopeX, f * slopeZ
end

-- Whether the surface is drawn with a swell: at every tier, given the patch template.
function Surface.hasSwell(): boolean
	return running and boneCount > 0
end

-- The water tier the surface runs at, or -1 when it isn't running.
function Surface.currentTier(): number
	return if running then tier else -1
end

-- Make the next particles from a flat emitter (one facing along its vertical velocity) move up and
-- down with the drawn surface at (x, z): the surface's vertical speed and acceleration there, read
-- from three samples of its height. Such particles stay on a swelling surface for a few seconds.
function Surface.ride(particles: ParticleEmitter, x: number, z: number, now: number, cameraPosition: Vector3)
	if not Surface.hasSwell() then
		particles.EmissionDirection = Enum.NormalId.Top
		particles.Speed = STILL_SPEED
		particles.Acceleration = Vector3.zero
		return
	end
	local before = Surface.drawnHeight(x, z, now - RIDE_DT, cameraPosition)
	local here = Surface.drawnHeight(x, z, now, cameraPosition)
	local after = Surface.drawnHeight(x, z, now + RIDE_DT, cameraPosition)
	local speed = (after - before) / (2 * RIDE_DT)
	particles.EmissionDirection = if speed >= 0 then Enum.NormalId.Top else Enum.NormalId.Bottom
	local step = math.clamp(math.round(math.abs(speed) / RIDE_SPEED_STEP), 0, #RIDE_SPEEDS)
	particles.Speed = if step == 0 then STILL_SPEED else RIDE_SPEEDS[step]
	particles.Acceleration = Vector3.new(0, (after - 2 * here + before) / (RIDE_DT * RIDE_DT), 0)
end

-- surfaceY is the drawn surface's height under the camera, Surface.drawnHeight there.
function Surface.update(now: number, cameraPosition: Vector3, surfaceY: number)
	if not running then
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

	local x = math.round(cameraPosition.X / STEP) * STEP
	local z = math.round(cameraPosition.Z / STEP) * STEP
	if x ~= patchX or z ~= patchZ then
		movePatch(x, z)
		refreshAll = true
	end
	if Flipbook.isAvailable() then
		local index = Flipbook.frameAt(now)
		if index ~= shownFrame or sideChanged then
			showFrame(index)
		end
	end
	if boneCount > 0 then
		updateBones(now, cameraPosition)
	end
end

return Surface
