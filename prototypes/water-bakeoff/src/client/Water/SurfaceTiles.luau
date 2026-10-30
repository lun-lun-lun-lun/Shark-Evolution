--!strict
--!native
-- Spec: wiki/systems/water.md (Surface tiles, Swell)
-- A TILE_GRID x TILE_GRID grid of skinned tiles on a lattice that slides at DRIFT. A tile only moves
-- when its cell leaves the grid, so bones never jump. The swell is written round-robin to the bones
-- within SWELL_ZERO_RADIUS of the camera. Beyond the grid, a flat frame of plain parts carries the
-- water out to the haze.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))
local Swell = require(Shared.Water.Swell)
local Ripples = require(script.Parent.Ripples)

local SEA = WaterConfig.SEA_LEVEL_Y
local TILE = WaterConfig.TILE_SIZE
local GRID = WaterConfig.TILE_GRID
local HALF_GRID = (GRID - 1) // 2
local BONES = WaterConfig.BONES_PER_SIDE
local SEGMENTS = BONES - 1
local SPACING = WaterConfig.BONE_SPACING
local FULL = WaterConfig.SWELL_FULL_RADIUS
local ZERO = WaterConfig.SWELL_ZERO_RADIUS
local MAX_OFFSET = WaterConfig.SURFACE_MAX_OFFSET
local EPSILON = 0.003
local FAR_SIZE = 1024
local TOP_COLOUR = Color3.fromRGB(22, 115, 192)

type Tile = {
	parts: { BasePart },
	offsets: { CFrame },
	cellX: number,
	cellZ: number,
	pointBones: { { Bone } },
	pointUps: { { Vector3 } },
	-- Each bone's rest rotation and its inverse, to turn a world-space tilt into bone space.
	pointRests: { { CFrame } },
	pointRestInverses: { { CFrame } },
	lastHeight: { number },
	dirty: boolean,
}

local tiles: { Tile } = {}
local moveParts: { BasePart } = {}
local moveCFrames: { CFrame } = {}
local farParts: { BasePart } = {}
local occupancy: { number } = table.create(GRID * GRID, 0)
local freeList: { number } = table.create(GRID * GRID, 0)
local anchorRotation = CFrame.identity
local bonesPerTile = 0
local partsPerTile = 0
local usingTemplate = false
local running = false
local drifting = true
local layoutChanged = true
local visible = true
local tier = 0
local frameIndex = 0
local camCellX = 0
local camCellZ = 0
local driftX = 0
local driftZ = 0

local SurfaceTiles = {}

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

local function fallbackModel(): Model
	local model = Instance.new("Model")
	model.Name = "WaterTileFallback"
	local part = Instance.new("Part")
	part.Name = "WaterTop"
	part.Size = Vector3.new(TILE, 0.2, TILE)
	part.Material = Enum.Material.SmoothPlastic
	part.Color = TOP_COLOUR
	part.Reflectance = 0.1
	part.Parent = model
	return model
end

local function buildTile(template: Model?, parent: Instance): Tile
	local model = if template then template:Clone() else fallbackModel()
	local parts: { BasePart } = {}
	local anchor: BasePart? = nil
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			prepare(descendant)
			table.insert(parts, descendant)
			if descendant.Name == "WaterTop" then
				anchor = descendant
			end
		elseif descendant:IsA("Humanoid") then
			descendant.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			descendant.EvaluateStateMachine = false
		end
	end
	local base = assert(anchor or parts[1], "the WaterTile template has no parts")
	anchorRotation = base.CFrame.Rotation
	local offsets: { CFrame } = table.create(#parts)
	for index, part in parts do
		offsets[index] = base.CFrame:ToObjectSpace(part.CFrame)
	end
	model.Parent = parent

	-- Put the tile's centre at the origin on the sea plane to read each bone's grid point.
	local canonical = CFrame.new(0, SEA, 0) * anchorRotation
	for index, part in parts do
		part.CFrame = canonical * offsets[index]
	end

	local pointCount = BONES * BONES
	local pointBones: { { Bone } } = table.create(pointCount)
	local pointUps: { { Vector3 } } = table.create(pointCount)
	local pointRests: { { CFrame } } = table.create(pointCount)
	local pointRestInverses: { { CFrame } } = table.create(pointCount)
	for index = 1, pointCount do
		pointBones[index] = {}
		pointUps[index] = {}
		pointRests[index] = {}
		pointRestInverses[index] = {}
	end
	local mapped = 0
	for _, descendant in model:GetDescendants() do
		if
			descendant:IsA("Bone")
			and descendant.Name ~= "Root"
			and descendant:FindFirstChildWhichIsA("Bone") == nil
		then
			local position = descendant.WorldPosition
			local i = math.round((position.X + TILE / 2) / SPACING)
			local j = math.round((position.Z + TILE / 2) / SPACING)
			if i >= 0 and i < BONES and j >= 0 and j < BONES then
				local index = i + j * BONES + 1
				local rest = descendant.WorldCFrame.Rotation
				table.insert(pointBones[index], descendant)
				table.insert(pointUps[index], rest:VectorToObjectSpace(Vector3.yAxis))
				table.insert(pointRests[index], rest)
				table.insert(pointRestInverses[index], rest:Inverse())
				mapped += 1
			end
		end
	end
	bonesPerTile = mapped
	partsPerTile = #parts

	return {
		parts = parts,
		offsets = offsets,
		cellX = math.huge,
		cellZ = math.huge,
		pointBones = pointBones,
		pointUps = pointUps,
		pointRests = pointRests,
		pointRestInverses = pointRestInverses,
		lastHeight = table.create(pointCount, 0),
		dirty = false,
	}
end

local function setVisible(value: boolean)
	visible = value
	local modifier = if value then 0 else 1
	for _, part in moveParts do
		part.LocalTransparencyModifier = modifier
	end
end

local function flattenTile(tile: Tile)
	for index = 1, BONES * BONES do
		if tile.lastHeight[index] ~= 0 then
			tile.lastHeight[index] = 0
			for _, bone in tile.pointBones[index] do
				bone.Transform = CFrame.identity
			end
		end
	end
	tile.dirty = false
end

local function assignTiles()
	for slot = 1, GRID * GRID do
		occupancy[slot] = 0
	end
	local freeCount = 0
	for tileIndex, tile in tiles do
		local dx = tile.cellX - camCellX + HALF_GRID
		local dz = tile.cellZ - camCellZ + HALF_GRID
		if dx >= 0 and dx < GRID and dz >= 0 and dz < GRID and occupancy[dx + dz * GRID + 1] == 0 then
			occupancy[dx + dz * GRID + 1] = tileIndex
		else
			freeCount += 1
			freeList[freeCount] = tileIndex
		end
	end
	for slot = 1, GRID * GRID do
		if occupancy[slot] == 0 then
			local tileIndex = freeList[freeCount]
			freeCount -= 1
			local tile = tiles[tileIndex]
			tile.cellX = camCellX - HALF_GRID + (slot - 1) % GRID
			tile.cellZ = camCellZ - HALF_GRID + (slot - 1) // GRID
			occupancy[slot] = tileIndex
			layoutChanged = true
			if tile.dirty then
				flattenTile(tile)
			end
		end
	end
end

local function moveTiles()
	local count = 0
	for _, tile in tiles do
		local centreX = tile.cellX * TILE + driftX + TILE * 0.5
		local centreZ = tile.cellZ * TILE + driftZ + TILE * 0.5
		local tileFrame = CFrame.new(centreX, SEA, centreZ) * anchorRotation
		for _, offset in tile.offsets do
			count += 1
			moveCFrames[count] = tileFrame * offset
		end
	end

	-- The far frame: west, east, north, south, then the four corners around the tile grid.
	local span = GRID * TILE
	local half = FAR_SIZE * 0.5
	local minX = (camCellX - HALF_GRID) * TILE + driftX
	local minZ = (camCellZ - HALF_GRID) * TILE + driftZ
	local midX = minX + span * 0.5
	local midZ = minZ + span * 0.5
	local westX = minX - half
	local eastX = minX + span + half
	local northZ = minZ - half
	local southZ = minZ + span + half
	local y = SEA - 0.1
	moveCFrames[count + 1] = CFrame.new(westX, y, midZ)
	moveCFrames[count + 2] = CFrame.new(eastX, y, midZ)
	moveCFrames[count + 3] = CFrame.new(midX, y, northZ)
	moveCFrames[count + 4] = CFrame.new(midX, y, southZ)
	moveCFrames[count + 5] = CFrame.new(westX, y, northZ)
	moveCFrames[count + 6] = CFrame.new(eastX, y, northZ)
	moveCFrames[count + 7] = CFrame.new(westX, y, southZ)
	moveCFrames[count + 8] = CFrame.new(eastX, y, southZ)

	Workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
end

local function writeTilePoint(cellX: number, cellZ: number, i: number, j: number, height: number, tilt: CFrame)
	local dx = cellX - camCellX + HALF_GRID
	local dz = cellZ - camCellZ + HALF_GRID
	if dx < 0 or dx >= GRID or dz < 0 or dz >= GRID then
		return
	end
	local tileIndex = occupancy[dx + dz * GRID + 1]
	if tileIndex == 0 then
		return
	end
	local tile = tiles[tileIndex]
	local index = i + j * BONES + 1
	local last = tile.lastHeight[index]
	if math.abs(height - last) < EPSILON and not (height == 0 and last ~= 0) then
		return
	end
	tile.lastHeight[index] = height
	local bones = tile.pointBones[index]
	local ups = tile.pointUps[index]
	local rests = tile.pointRests[index]
	local restInverses = tile.pointRestInverses[index]
	for b = 1, #bones do
		-- Lift along world up, then tilt to the slope in world space: rest⁻¹ · tilt · rest.
		bones[b].Transform = CFrame.new(ups[b] * height) * restInverses[b] * tilt * rests[b]
	end
	if height ~= 0 then
		tile.dirty = true
	end
end

-- A lattice point is shared by up to four tiles; write all of them in the same slice.
local function writePoint(gx: number, gz: number, height: number, tilt: CFrame)
	local cellX = gx // SEGMENTS
	local cellZ = gz // SEGMENTS
	local i = gx - cellX * SEGMENTS
	local j = gz - cellZ * SEGMENTS
	writeTilePoint(cellX, cellZ, i, j, height, tilt)
	if i == 0 then
		writeTilePoint(cellX - 1, cellZ, SEGMENTS, j, height, tilt)
	end
	if j == 0 then
		writeTilePoint(cellX, cellZ - 1, i, SEGMENTS, height, tilt)
	end
	if i == 0 and j == 0 then
		writeTilePoint(cellX - 1, cellZ - 1, SEGMENTS, SEGMENTS, height, tilt)
	end
end

-- The rotation that turns world up into the surface normal for a slope (∂h/∂x, ∂h/∂z).
local function slopeTilt(slopeX: number, slopeZ: number): CFrame
	local steepness = math.sqrt(slopeX * slopeX + slopeZ * slopeZ)
	if steepness < 1e-4 then
		return CFrame.identity
	end
	return CFrame.fromAxisAngle(Vector3.new(-slopeZ / steepness, 0, slopeX / steepness), math.atan(steepness))
end

local function updateBones(now: number, cameraPosition: Vector3)
	frameIndex += 1
	local slices = if tier >= 2 then 2 else 3
	local slice = frameIndex % slices
	local cameraX = cameraPosition.X
	local cameraZ = cameraPosition.Z
	-- One extra ring of points beyond the radius catches bones the camera just left, so they go flat.
	local reach = ZERO + SPACING
	local gxMin = math.floor((cameraX - driftX - reach) / SPACING)
	local gxMax = math.ceil((cameraX - driftX + reach) / SPACING)
	local gzMin = math.floor((cameraZ - driftZ - reach) / SPACING)
	local gzMax = math.ceil((cameraZ - driftZ + reach) / SPACING)
	local withRipples = tier >= 2
	for gz = gzMin, gzMax do
		local worldZ = gz * SPACING + driftZ
		local dz = worldZ - cameraZ
		for gx = gxMin, gxMax do
			if (gx + gz) % slices == slice then
				local worldX = gx * SPACING + driftX
				local dx = worldX - cameraX
				local f = fade(math.sqrt(dx * dx + dz * dz))
				local height = 0
				local tilt = CFrame.identity
				if f > 0 then
					local offset = Swell.offset(worldX, worldZ, now)
					if withRipples then
						offset += Ripples.sample(worldX, worldZ, now)
					end
					height = math.clamp(f * offset, -MAX_OFFSET, MAX_OFFSET)
					local slopeX, slopeZ = Swell.slope(worldX, worldZ, now)
					tilt = slopeTilt(f * slopeX, f * slopeZ)
				end
				writePoint(gx, gz, height, tilt)
			end
		end
	end
end

function SurfaceTiles.init(template: Instance?)
	local folder = Instance.new("Folder")
	folder.Name = "WaterSurface"
	folder.Parent = Workspace
	local model: Model? = if template and template:IsA("Model") then template else nil
	usingTemplate = model ~= nil
	for index = 1, GRID * GRID do
		local tile = buildTile(model, folder)
		tiles[index] = tile
		for _, part in tile.parts do
			table.insert(moveParts, part)
		end
	end
	local span = GRID * TILE
	local sizes = {
		Vector3.new(FAR_SIZE, 0.2, span),
		Vector3.new(FAR_SIZE, 0.2, span),
		Vector3.new(span, 0.2, FAR_SIZE),
		Vector3.new(span, 0.2, FAR_SIZE),
		Vector3.new(FAR_SIZE, 0.2, FAR_SIZE),
		Vector3.new(FAR_SIZE, 0.2, FAR_SIZE),
		Vector3.new(FAR_SIZE, 0.2, FAR_SIZE),
		Vector3.new(FAR_SIZE, 0.2, FAR_SIZE),
	}
	for _, size in sizes do
		local part = Instance.new("Part")
		part.Name = "FarWater"
		part.Size = size
		part.Material = Enum.Material.SmoothPlastic
		part.Color = TOP_COLOUR
		part.Reflectance = 0.1
		prepare(part)
		part.Parent = folder
		table.insert(farParts, part)
		table.insert(moveParts, part)
	end
	for index = 1, #moveParts do
		moveCFrames[index] = CFrame.identity
	end
	setVisible(false)
end

function SurfaceTiles.describe(): string
	if usingTemplate then
		return ("imported tile, %d bones and %d parts per tile"):format(bonesPerTile, partsPerTile)
	end
	return "FALLBACK flat parts (no WaterTile template found, so no swell)"
end

-- With `drift` off the ripple pattern stands still, and tiles only move when the camera changes cell.
function SurfaceTiles.start(newTier: number, drift: boolean)
	tier = newTier
	running = true
	drifting = drift
	layoutChanged = true
	frameIndex = 0
	for _, tile in tiles do
		tile.cellX = math.huge
		tile.cellZ = math.huge
		if tile.dirty then
			flattenTile(tile)
		end
	end
	setVisible(true)
end

function SurfaceTiles.stop()
	running = false
	for _, tile in tiles do
		if tile.dirty then
			flattenTile(tile)
		end
	end
	setVisible(false)
end

function SurfaceTiles.update(now: number, cameraPosition: Vector3)
	if not running then
		return
	end
	local show = cameraPosition.Y > SEA - WaterConfig.HIDE_DEPTH
	if show ~= visible then
		setVisible(show)
	end
	if not show then
		layoutChanged = true
		return
	end
	driftX = if drifting then WaterConfig.DRIFT_X * now else 0
	driftZ = if drifting then WaterConfig.DRIFT_Z * now else 0
	camCellX = math.floor((cameraPosition.X - driftX) / TILE)
	camCellZ = math.floor((cameraPosition.Z - driftZ) / TILE)
	assignTiles()
	if drifting or layoutChanged then
		moveTiles()
		layoutChanged = false
	end
	if tier >= 1 and bonesPerTile > 0 then
		updateBones(now, cameraPosition)
	end
end

-- Height of the drawn surface at (x, z): sea level plus the faded swell. Ripples are left out,
-- as the spec says for the camera-crossing test.
function SurfaceTiles.drawnHeight(x: number, z: number, now: number, cameraPosition: Vector3): number
	if not running or tier < 1 or bonesPerTile == 0 then
		return SEA
	end
	local dx = x - cameraPosition.X
	local dz = z - cameraPosition.Z
	local f = fade(math.sqrt(dx * dx + dz * dz))
	if f <= 0 then
		return SEA
	end
	return SEA + math.clamp(f * Swell.offset(x, z, now), -MAX_OFFSET, MAX_OFFSET)
end

return SurfaceTiles
