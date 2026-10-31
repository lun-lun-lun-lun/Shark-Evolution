--!strict
-- Scenery for the water bake-off: a sand seabed, rocks, an island with a dock, and sea stacks that
-- break the surface, so every variant shows how it meets solid objects.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BakeoffConfig = require(Shared:WaitForChild("Bakeoff"):WaitForChild("BakeoffConfig"))

local SAND = Color3.fromRGB(196, 178, 128)
local ROCK = Color3.fromRGB(96, 98, 104)
local WOOD = Color3.fromRGB(124, 92, 62)
local TEMPLATE_NAME = "WaterPatch"
-- The stand-ins' breaches circle this point (Route.luau).
local ACTION_CENTRE = Vector3.new(10, 0, -10)
local REEF_COLOURS = {
	Color3.fromRGB(255, 120, 60),
	Color3.fromRGB(225, 45, 65),
	Color3.fromRGB(250, 205, 50),
	Color3.fromRGB(150, 80, 210),
	Color3.fromRGB(60, 190, 95),
	Color3.fromRGB(255, 125, 185),
	Color3.fromRGB(245, 245, 250),
}

local World = {}

local function block(
	parent: Instance,
	name: string,
	size: Vector3,
	cframe: CFrame,
	material: Enum.Material,
	colour: Color3
): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.CFrame = cframe
	part.Material = material
	part.Color = colour
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

function World.setupLighting()
	Lighting.ClockTime = 16.3
	Lighting.Brightness = 2.5
	Lighting.EnvironmentDiffuseScale = 1
	Lighting.EnvironmentSpecularScale = 1
	Lighting.GlobalShadows = true
	Lighting.Ambient = Color3.fromRGB(60, 64, 72)
	Lighting.OutdoorAmbient = Color3.fromRGB(128, 132, 140)
end

function World.build()
	-- The default place template's baseplate sits exactly at sea level. Removing it here only
	-- affects the play session, not the saved place.
	for _, name in { "Baseplate", "SpawnLocation" } do
		local leftover = Workspace:FindFirstChild(name)
		if leftover then
			leftover:Destroy()
		end
	end

	local folder = Instance.new("Folder")
	folder.Name = "BakeoffWorld"
	folder.Parent = Workspace

	local floor = BakeoffConfig.SEABED_Y
	for i = 0, 3 do
		block(
			folder,
			"Seabed",
			Vector3.new(2048, 4, 2048),
			CFrame.new(-3072 + i * 2048, floor - 2, 0),
			Enum.Material.Sand,
			SAND
		)
	end

	local random = Random.new(42)
	for _ = 1, 60 do
		local size = random:NextNumber(6, 30)
		local position = Vector3.new(random:NextNumber(-300, 300), floor + size * 0.3, random:NextNumber(-300, 300))
		local rotation =
			CFrame.Angles(random:NextNumber(0, math.pi), random:NextNumber(0, math.pi), random:NextNumber(0, math.pi))
		local shape = Vector3.new(size, size * random:NextNumber(0.5, 1), size * random:NextNumber(0.6, 1.2))
		block(folder, "Rock", shape, CFrame.new(position) * rotation, Enum.Material.Slate, ROCK)
	end

	local island =
		block(folder, "Island", Vector3.new(120, 120, 120), CFrame.new(-150, -40, 120), Enum.Material.Sand, SAND)
	island.Shape = Enum.PartType.Ball
	block(folder, "IslandBase", Vector3.new(70, 80, 70), CFrame.new(-150, -125, 120), Enum.Material.Slate, ROCK)

	block(folder, "DockDeck", Vector3.new(80, 1, 10), CFrame.new(-70, 2.5, 120), Enum.Material.WoodPlanks, WOOD)
	for _, x in { -100, -80, -60, -40 } do
		for _, z in { 115.5, 124.5 } do
			local post = block(
				folder,
				"DockPost",
				Vector3.new(44, 1.6, 1.6),
				CFrame.new(x, -20, z) * CFrame.Angles(0, 0, math.rad(90)),
				Enum.Material.Wood,
				WOOD
			)
			post.Shape = Enum.PartType.Cylinder
		end
	end

	block(folder, "SeaStack", Vector3.new(18, 230, 18), CFrame.new(70, -50, -90), Enum.Material.Slate, ROCK)
	block(folder, "SeaStack", Vector3.new(14, 200, 14), CFrame.new(150, -60, 50), Enum.Material.Slate, ROCK)
	block(folder, "SeaStack", Vector3.new(22, 240, 22), CFrame.new(-40, -45, -190), Enum.Material.Slate, ROCK)

	-- Brightly coloured reef blocks, to judge whether the underwater grade keeps colours vibrant:
	-- one cluster ahead of the deep cruise, one under the breaches.
	for index, colour in REEF_COLOURS do
		local deep = Vector3.new(random:NextNumber(25, 60), random:NextNumber(-118, -98), random:NextNumber(-14, 14))
		local shallow = ACTION_CENTRE
			+ Vector3.new(random:NextNumber(-28, 28), random:NextNumber(-22, -10), random:NextNumber(-28, 28))
		for _, position in { deep, shallow } do
			local size = Vector3.new(random:NextNumber(3, 7), random:NextNumber(3, 9), random:NextNumber(3, 7))
			local turn = CFrame.Angles(0, random:NextNumber(0, math.pi), random:NextNumber(-0.3, 0.3))
			block(folder, "Reef" .. index, size, CFrame.new(position) * turn, Enum.Material.SmoothPlastic, colour)
		end
	end
end

-- Studio's 3D Importer puts the patch in Workspace; clients need it in ReplicatedStorage, which
-- isn't streamed.
function World.adoptTileTemplate(): string
	local assets = ReplicatedStorage:FindFirstChild("BakeoffAssets")
	if assets == nil then
		local folder = Instance.new("Folder")
		folder.Name = "BakeoffAssets"
		folder.Parent = ReplicatedStorage
		assets = folder
	end
	assert(assets)
	if assets:FindFirstChild(TEMPLATE_NAME) then
		return "found in ReplicatedStorage"
	end
	for _, container in { Workspace, ReplicatedStorage, game:GetService("ServerStorage") } do
		local found = container:FindFirstChild(TEMPLATE_NAME, true)
		if found and found:IsA("Model") then
			found.Parent = assets
			return "moved from " .. container.Name
		end
	end
	return "missing"
end

return World
