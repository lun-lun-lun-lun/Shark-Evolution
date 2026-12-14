-- Splits a saved copy of the place into the model files the offline tools mount (wiki/systems/offline-tools.md):
--
--   lune run tools/place_split.luau [place file] [output folder]
--
-- The place holds what the repository doesn't: the map as built and the imported mesh templates. Studio's File,
-- Download a Copy writes it (.cache/place/Test1.rbxl by default); this writes one .rbxm per piece beside it, named
-- <Service>.<Name>.rbxm, and prints what it wrote. Nothing here goes anywhere but this PC's disk.

local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local placeFile = process.args[1] or ".cache/place/Test1.rbxl"
local outDir = process.args[2] or string.gsub(placeFile, "%.rbxlx?$", "")

-- The pieces: a service or a path under one, and the names of its children to write (true: every child).
local PIECES: { { any } } = {
	{ "ReplicatedStorage", { "SharkMeshes", "FishMeshes", "PartMeshes", "HunterMeshes", "PeopleAvatars" } },
	-- the map's own modules, as installed with it (its MapData says where the beach is), its copy of the water's
	-- shared code, and its scripts, which draw the sea
	{ "ReplicatedStorage.Shared", { "Map", "Water" } },
	{ "ServerScriptService", { "MapServer" } },
	{ "StarterPlayer.StarterPlayerScripts", { "MapClient" } },
	{ "Workspace", { "Map" } },
	{ "MaterialService", true },
	{ "Lighting", true },
	{ "ServerStorage", true },
}

local game = roblox.deserializePlace(fs.readFile(placeFile))
if not fs.isDir(outDir) then
	fs.writeDir(outDir)
end

local wrote = 0
for _, piece in PIECES do
	local service: any = game
	for name in string.gmatch(piece[1], "[^%.]+") do
		service = service and service:FindFirstChild(name)
	end
	if not service then
		continue
	end
	local seen: { [string]: number } = {}
	for _, child in service:GetChildren() do
		local names = piece[2]
		if names ~= true and not table.find(names, child.Name) then
			continue
		end
		-- two children of one name (ServerStorage has two WaterFx) get a number
		seen[child.Name] = (seen[child.Name] or 0) + 1
		local suffix = if seen[child.Name] > 1 then "-" .. seen[child.Name] else ""
		local file = `{outDir}/{piece[1]}.{child.Name}{suffix}.rbxm`
		fs.writeFile(file, roblox.serializeModel({ child }))
		wrote += 1
		print(string.format("%-58s %-22s %6d instances", file, child.ClassName, #child:GetDescendants() + 1))
	end
end
print(wrote .. " files from " .. placeFile)
