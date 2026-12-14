--!strict
-- Spec: wiki/systems/map.md (Building the map)
-- Prepares the place for the map: the stud-style MaterialVariants, the above-water lighting,
-- the Map folder, an edit-only sea sheet, and clearing out the template's baseplate (it sits at
-- sea level, over the lagoon).

local Kit = need("Kit")
local MapData = need("MapData")
local MapTextures = need("MapTextures")
local MapLooks = need("MapLooks")

local Setup = {}

local ORGANIC = { SE_Sand = true, SE_Rock = true, SE_Coral = true }

function Setup.materials(): number
	local MaterialService = game:GetService("MaterialService")
	local folder = Kit.folder(MaterialService, "SE_Map")
	local n = 0
	for name, def in MapTextures.materials do
		local mv = folder:FindFirstChild(name) :: MaterialVariant?
		if not mv then
			local created = Instance.new("MaterialVariant")
			created.Name = name
			mv = created
		end
		assert(mv)
		mv.BaseMaterial = Enum.Material.Plastic
		mv.ColorMap = def.colorMap
		mv.StudsPerTile = def.studsPerTile
		mv.MaterialPattern = if ORGANIC[name] then Enum.MaterialPattern.Organic else Enum.MaterialPattern.Regular
		mv.Parent = folder
		n += 1
	end
	return n
end

-- The above-water look, in edit mode too, so the place opens looking like the map.
function Setup.lighting()
	local Lighting = game:GetService("Lighting")
	MapLooks.applyStatic(Lighting, MapLooks.ABOVE)
	for _, name in { "DepthOfField", "SunRays" } do
		local fx = Lighting:FindFirstChild(name)
		if fx then
			fx:Destroy() -- decision D8: no depth of field, no sun rays
		end
	end
	local bloom = Lighting:FindFirstChildOfClass("BloomEffect")
	if bloom then
		bloom.Intensity = 0.35
		bloom.Size = 20
		bloom.Threshold = 1.6
	end
end

function Setup.clearPlace()
	local ServerStorage = game:GetService("ServerStorage")
	for _, name in { "Baseplate", "MapLab" } do
		local leftover = workspace:FindFirstChild(name)
		if leftover then
			leftover:Destroy()
		end
	end
	-- The water bake-off's surface template: kept, out of sight, where the water code looks for it.
	local patch = workspace:FindFirstChild("WaterPatch")
	if patch then
		patch.Parent = ServerStorage
	end
	local spawn = workspace:FindFirstChildOfClass("SpawnLocation")
	if spawn then
		spawn:Destroy()
	end
end

function Setup.mapFolder(clear: boolean): Folder
	local existing = workspace:FindFirstChild("Map")
	if existing and clear then
		existing:Destroy()
		existing = nil
	end
	if existing then
		return existing :: Folder
	end
	local map = Instance.new("Folder")
	map.Name = "Map"
	map.Parent = workspace
	return map
end

-- A see-through sheet at sea level, so the edit view shows where the water is. The game's
-- water code draws the real surface; the client deletes these sheets when play starts.
function Setup.editWater(map: Instance)
	local old = map:FindFirstChild("EditWater")
	if old then
		old:Destroy()
	end
	local folder = Kit.folder(map, "EditWater")
	local half = MapData.HALF
	local tile = math.min(2048, 2 * half)
	for x = -half, half - tile, tile do
		for z = -half, half - tile, tile do
			local p = Kit.block(folder, Vector3.new(tile, 0.2, tile), CFrame.new(x + tile / 2, -0.1, z + tile / 2), Color3.fromRGB(70, 168, 214), Enum.Material.Glass, { collide = false, shadow = false, query = false, transparency = 0.55 })
			p.Name = "EditOnlySea"
			p:SetAttribute("EditOnly", true)
		end
	end
end

function Setup.spawn(map: Instance, at: Vector3)
	local s = Instance.new("SpawnLocation")
	s.Name = "BeachSpawn"
	s.Anchored = true
	s.Size = Vector3.new(10, 1, 10)
	s.CFrame = CFrame.new(at)
	s.Material = Enum.Material.Plastic
	s.MaterialVariant = "SE_Planks"
	s.Color = Color3.fromRGB(196, 150, 100)
	s.Transparency = 0
	s.Neutral = true
	s.Duration = 0
	s.TopSurface = Enum.SurfaceType.Smooth
	local decal = s:FindFirstChildOfClass("Decal")
	if decal then
		decal:Destroy()
	end
	s.Parent = map
end

return Setup
