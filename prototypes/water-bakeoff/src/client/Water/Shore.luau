--!strict
-- Spec: wiki/systems/water.md (Foam)
-- Foam where the water meets something, as Sea of Thieves foams anything that cuts the surface: a
-- swash line round the island's waterline and a ring round each sea stack and dock post.
-- The swash line is a loop of flat Beams on the drawn surface, one per segment, whose ends sit
-- where the surface meets the sand. As the swell rises and falls the line runs up the beach and
-- back, dense and fresh on the way up and thinning to lace on the way back, and a crest that
-- reaches the shore breaks into surf just off it, as drone footage of beaches shows (2026-10-31).
-- Drawn while the camera is above water within SHORE_RANGE. Each frame moves a quarter of the
-- points and rings near enough to the camera to ride a drawn swell, the rings in one BulkMoveTo.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local Foam = require(script.Parent.Foam)
local FxTextures = require(script.Parent.FxTextures)
local Surface = require(script.Parent.Surface)

local SEA = WaterConfig.SEA_LEVEL_Y
local SEGMENTS = WaterConfig.SHORE_SEGMENTS
local WIDTH = WaterConfig.SHORE_WIDTH
local RANGE = WaterConfig.SHORE_RANGE
local SLICES = 4
-- Beyond this the swell is drawn flat, so foam there needs no moving once laid flat.
local FLAT_BEYOND = WaterConfig.SWELL_ZERO_RADIUS + 8
-- Foam lies this far over the drawn surface, clear of it.
local LIFT = 0.12
-- Which way the swash points' secondary axis faces: 1 inland, -1 out to sea. On a flat Beam the
-- texture's +x side lies against that axis, so -1 puts the shore texture's front edge (+x) on the
-- sand; at 1 it faced out to sea (Studio, 2026-10-31).
local INLAND = -1
-- The front edge sits this share of the half width from the band's middle, so the middle goes
-- that far out to sea for the edge to fall on the waterline.
local EDGE = 0.8
-- A ring's band of foam sits from 0.53 to 0.83 of its half width (tools/make_fx_textures.py), so a
-- ring whose inner edge hugs a column of width w is w * RING_SCALE across.
local RING_SCALE = 2 * 0.6 / 0.53
-- Dense on the way up the beach, lace on the way back.
local FRESH = NumberSequence.new(0)
local OLD = NumberSequence.new(0.35)
-- Surf: where a crest at least SURF_HEIGHT over sea level reaches the shore, it breaks into
-- white water a few studs out, at most SURF_RATE patches a second per island.
local SURF_HEIGHT = WaterConfig.SURF_HEIGHT
local SURF_RATE = WaterConfig.SURF_RATE

type Island = {
	centre: Vector3,
	radius: number,
	points: { Attachment },
	beams: { Beam },
	-- Each point's way out from the centre, level; its way along the shore; the attachment's
	-- secondary axis; and where the way out meets the island at sea level.
	radials: { Vector3 },
	tangents: { Vector3 },
	sides: { Vector3 },
	seaX: { number },
	seaZ: { number },
	heights: { number },
	rising: { boolean },
	nextSurf: number,
	-- Whether the whole waterline was last placed out where the swell is drawn flat.
	flat: boolean,
}

type Ring = {
	part: Part,
	beam: Beam,
	x: number,
	z: number,
	flat: boolean,
}

local holder: Part
local islands: { Island } = {}
local rings: { Ring } = {}
local ringParts: { BasePart } = {}
local ringCFrames: { CFrame } = {}
local random = Random.new(31)
local watching = false
local nextLook = 0
local enabled = true
local shown = false
local slice = 0

local Shore = {}

local function flatBeam(a0: Attachment, a1: Attachment, texture: string): Beam
	local beam = Instance.new("Beam")
	beam.Attachment0 = a0
	beam.Attachment1 = a1
	beam.Texture = texture
	beam.TextureSpeed = 0
	beam.FaceCamera = false
	beam.LightEmission = 0.1
	beam.LightInfluence = 0.85
	beam.Color = ColorSequence.new(WaterConfig.FOAM_COLOUR)
	beam.ZOffset = WaterConfig.FOAM_ZOFFSET
	-- Scenery can arrive while the foam is showing.
	beam.Enabled = shown
	beam.Parent = holder
	return beam
end

-- How far from a ball-shaped island's centre, across, the water meets it at `height`.
local function acrossBall(centreY: number, radius: number, height: number): number
	local below = height - centreY
	return math.sqrt(math.max(radius * radius - below * below, 0))
end

local function addIsland(ball: BasePart)
	local island: Island = {
		centre = ball.Position,
		radius = ball.Size.X / 2,
		points = {},
		beams = {},
		radials = {},
		tangents = {},
		sides = {},
		seaX = {},
		seaZ = {},
		heights = {},
		rising = {},
		nextSurf = 0,
		flat = false,
	}
	local atSea = acrossBall(island.centre.Y, island.radius, SEA)
	for index = 1, SEGMENTS do
		local point = Instance.new("Attachment")
		point.Parent = holder
		island.points[index] = point
		local angle = (index - 1) / SEGMENTS * 2 * math.pi
		local radial = Vector3.new(math.cos(angle), 0, math.sin(angle))
		island.radials[index] = radial
		island.tangents[index] = Vector3.new(-radial.Z, 0, radial.X)
		island.sides[index] = -radial * INLAND
		island.seaX[index] = island.centre.X + atSea * radial.X
		island.seaZ[index] = island.centre.Z + atSea * radial.Z
		island.heights[index] = SEA
		island.rising[index] = true
	end
	for index = 1, SEGMENTS do
		local beam = flatBeam(island.points[index], island.points[index % SEGMENTS + 1], FxTextures.FxShore)
		beam.TextureMode = Enum.TextureMode.Wrap
		beam.TextureLength = WaterConfig.SHORE_TILE
		beam.Segments = 2
		beam.Width0 = WIDTH
		beam.Width1 = WIDTH
		beam.Transparency = FRESH
		island.beams[index] = beam
	end
	table.insert(islands, island)
end

local function addRing(column: BasePart)
	local size = math.min(column.Size.X, column.Size.Y, column.Size.Z)
	local width = size * RING_SCALE
	local part = Instance.new("Part")
	part.Name = "ContactFoam"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.CFrame = CFrame.new(column.Position.X, SEA + LIFT, column.Position.Z)
	part.Parent = holder
	local ends = {}
	for index, x in { -width / 2, width / 2 } do
		local attachment = Instance.new("Attachment")
		-- A Beam that doesn't face the camera spreads its width along its attachments' secondary
		-- axis; turned level, the beam lies flat.
		attachment.Orientation = Vector3.new(90, 0, 0)
		attachment.Position = Vector3.new(x, 0, 0)
		attachment.Parent = part
		ends[index] = attachment
	end
	local beam = flatBeam(ends[1], ends[2], FxTextures.FxFoamRing)
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength = 1
	beam.Segments = 2
	beam.Width0 = width
	beam.Width1 = width
	beam.Transparency = NumberSequence.new(0.15)
	table.insert(rings, { part = part, beam = beam, x = column.Position.X, z = column.Position.Z, flat = false })
end

-- How far a part reaches up and down from its centre, whatever its rotation: a dock post is a
-- cylinder lying along its x axis, turned upright.
local function halfHeight(part: BasePart): number
	local cframe = part.CFrame
	local size = part.Size
	return 0.5
		* (
			math.abs(cframe.RightVector.Y) * size.X
			+ math.abs(cframe.UpVector.Y) * size.Y
			+ math.abs(cframe.LookVector.Y) * size.Z
		)
end

local function consider(child: Instance)
	if not child:IsA("Part") then
		return
	end
	local half = halfHeight(child)
	local cutsSurface = child.Position.Y - half < SEA and child.Position.Y + half > SEA
	if child.Name == "Island" and child.Shape == Enum.PartType.Ball then
		addIsland(child)
	elseif (child.Name == "SeaStack" or child.Name == "DockPost") and cutsSurface then
		addRing(child)
	end
end

-- The scenery streams in from the server a part at a time, so take what has arrived and each
-- part that arrives later. Looking once took the island and missed every post and stack.
local function watchWorld(now: number)
	if now < nextLook then
		return
	end
	nextLook = now + 1
	local world = Workspace:FindFirstChild("BakeoffWorld")
	if not world then
		return
	end
	watching = true
	for _, child in world:GetChildren() do
		consider(child)
	end
	world.ChildAdded:Connect(consider)
end

function Shore.init()
	holder = Instance.new("Part")
	holder.Name = "ShoreFoam"
	holder.Anchored = true
	holder.CanCollide = false
	holder.CanQuery = false
	holder.CanTouch = false
	holder.Transparency = 1
	holder.Size = Vector3.one
	holder.CFrame = CFrame.identity
	holder.Parent = Workspace
end

local function show(on: boolean)
	shown = on
	for _, island in islands do
		for _, beam in island.beams do
			beam.Enabled = on
		end
	end
	for _, ring in rings do
		ring.beam.Enabled = on
	end
end

local function across(island: Island, height: number): number
	return acrossBall(island.centre.Y, island.radius, height)
end

-- Where the drawn surface meets the island at point `index`: the band's middle, out to sea from the
-- waterline by EDGE of its half width, and the surface's height there.
local function waterline(island: Island, index: number, now: number, cameraPosition: Vector3): (Vector3, number)
	local centre = island.centre
	local radial = island.radials[index]
	local height = Surface.drawnHeight(island.seaX[index], island.seaZ[index], now, cameraPosition)
	local out = across(island, height) + EDGE * WIDTH / 2
	return Vector3.new(centre.X + out * radial.X, height + LIFT, centre.Z + out * radial.Z), height
end

-- Shore foam goes with the mesh surface; Terrain water draws its own.
function Shore.setEnabled(on: boolean)
	enabled = on
	if not on and shown then
		show(false)
	end
end

function Shore.update(now: number, cameraPosition: Vector3, surfaceY: number)
	if not watching then
		watchWorld(now)
		if not watching then
			return
		end
	end
	local near = false
	for _, island in islands do
		local offset = cameraPosition - island.centre
		if offset.X * offset.X + offset.Z * offset.Z < RANGE * RANGE then
			near = true
		end
	end
	local want = enabled and cameraPosition.Y > surfaceY and (near or #rings > 0)
	if want ~= shown then
		show(want)
	end
	if not shown then
		return
	end
	slice = slice % SLICES + 1
	for _, island in islands do
		-- Out where the swell is drawn flat, place the whole line once and leave it.
		local offset = island.centre - cameraPosition
		local reach = math.sqrt(offset.X * offset.X + offset.Z * offset.Z) - island.radius - WIDTH
		local flat = reach > FLAT_BEYOND
		if flat and island.flat then
			continue
		end
		island.flat = flat
		local first = if flat then 1 else slice
		local step = if flat then 1 else SLICES
		for index = first, SEGMENTS, step do
			local point, height = waterline(island, index, now, cameraPosition)
			local radial = island.radials[index]
			island.points[index].WorldCFrame = CFrame.fromMatrix(point, island.tangents[index], island.sides[index])
			local rising = height >= island.heights[index]
			island.heights[index] = height
			if rising ~= island.rising[index] then
				island.rising[index] = rising
				island.beams[index].Transparency = if rising then FRESH else OLD
			end
			if rising and height > SEA + SURF_HEIGHT and now >= island.nextSurf then
				island.nextSurf = now + 1 / SURF_RATE
				local out = across(island, height) + random:NextNumber(3, 9)
				Foam.spawn(
					island.centre.X + out * radial.X,
					island.centre.Z + out * radial.Z,
					"crest",
					random:NextNumber(0.3, 0.8),
					now
				)
			end
		end
	end
	table.clear(ringParts)
	table.clear(ringCFrames)
	for index = slice, #rings, SLICES do
		local ring = rings[index]
		local dx = ring.x - cameraPosition.X
		local dz = ring.z - cameraPosition.Z
		local flat = dx * dx + dz * dz > FLAT_BEYOND * FLAT_BEYOND
		if not (flat and ring.flat) then
			ring.flat = flat
			local height = Surface.drawnHeight(ring.x, ring.z, now, cameraPosition)
			table.insert(ringParts, ring.part)
			table.insert(ringCFrames, CFrame.new(ring.x, height + LIFT, ring.z))
		end
	end
	if #ringParts > 0 then
		Workspace:BulkMoveTo(ringParts, ringCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

return Shore
