-- Writes a copy of a saved place with the game's scripts as they are on disk now, to open in Studio and playtest
-- without touching the published place (wiki/systems/offline-tools.md):
--
--   lune run tools/place_local.luau [place file] [output file] [--map] [--sea] [--interpreted]
--
-- --interpreted leaves every `--!native` line out of the scripts it puts in, so the copy runs them as iPhones run all
-- client code (the server's too, in this copy).
--
-- --map also puts in the map's own scripts as they are on disk (the water from prototypes/water-bakeoff and the map's
-- server and client), the way prototypes/map/tools/install.py does. --sea gives the place the ripple frames the sea
-- plays (wiki/systems/water.md, The sea): plain copies of its own WaterTop frames, with no colour map, as
-- prototypes/map/tools/sea_frames.py does in an open place, so the sunlit tile sea is the sea; and it clears the
-- old sea swap's attributes. It needs --map, for the scripts that draw it. (It was --sea-swap until 2026-11-12.)
--
-- The saved place (.cache/place/Test1.rbxl by default, from Studio's File, Download a Copy) holds the map and the
-- imported meshes. This puts src/ into it the way prototypes/map/tools/game.py installs the game into an open place:
-- every folder of src/shared but Water under ReplicatedStorage.Shared (the map keeps its own copy of the water's),
-- src/server as ServerScriptService.SharkServer and src/client as StarterPlayerScripts.SharkClient, and turns
-- Workspace's SharkGame on. Unlike game.py it can add scripts the place doesn't have yet, which Studio's MCP can't.
-- It writes .cache/place/MapLocal.rbxl by default; open that file in Studio and aim the Studio tools at it with
-- SE_STUDIO_NAME=MapLocal. Nothing here goes anywhere but this PC's disk, and the published place is never opened.

local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local Instance = roblox.Instance
local Content = (roblox :: any).Content

local names: { string } = {}
local flags: { [string]: boolean } = {}
for _, arg in process.args do
	if string.sub(arg, 1, 2) == "--" then
		flags[arg] = true
	else
		table.insert(names, arg)
	end
end
-- A script's text as it goes into the place.
local function source(file: string): string
	local text = fs.readFile(file)
	if flags["--interpreted"] then
		text = string.gsub(text, "^%-%-!native[^\n]*\n", "")
		text = string.gsub(text, "\n%-%-!native[^\n]*", "")
	end
	return text
end

local placeFile = names[1] or ".cache/place/Test1.rbxl"
local outFile = names[2] or ".cache/place/MapLocal.rbxl"

local INITS = {
	{ "init.server.luau", "Script" },
	{ "init.client.luau", "LocalScript" },
	{ "init.luau", "ModuleScript" },
}

-- A file or folder of src/ as an instance, by Rojo's rules.
local function build(path: string, name: string): any
	if fs.isDir(path) then
		local made
		for _, init in INITS do
			if fs.isFile(path .. "/" .. init[1]) then
				made = Instance.new(init[2])
				made.Source = source(path .. "/" .. init[1])
				break
			end
		end
		made = made or Instance.new("Folder")
		made.Name = name
		local children = fs.readDir(path)
		table.sort(children)
		for _, child in children do
			local isInit = false
			for _, init in INITS do
				isInit = isInit or child == init[1]
			end
			if not isInit and (fs.isDir(path .. "/" .. child) or string.match(child, "%.luau$")) then
				build(path .. "/" .. child, child).Parent = made
			end
		end
		return made
	end
	local base = string.gsub(name, "%.luau$", "")
	local class = "ModuleScript"
	if string.match(base, "%.server$") then
		class, base = "Script", string.gsub(base, "%.server$", "")
	elseif string.match(base, "%.client$") then
		class, base = "LocalScript", string.gsub(base, "%.client$", "")
	end
	local made = Instance.new(class)
	made.Name = base
	made.Source = source(path)
	return made
end

local game = roblox.deserializePlace(fs.readFile(placeFile))

local function at(path: string): any
	local found: any = game
	for name in string.gmatch(path, "[^%.]+") do
		found = found and found:FindFirstChild(name)
	end
	return found
end

local function mount(source: string, parentPath: string, name: string)
	local parent = at(parentPath)
	assert(parent, "the place has no " .. parentPath)
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	build(source, name).Parent = parent
	print(string.format("  %-28s -> %s.%s%s", source, parentPath, name, if old then "" else "  (new)"))
end

local shared = fs.readDir("src/shared")
table.sort(shared)
for _, name in shared do
	if name ~= "Water" and fs.isDir("src/shared/" .. name) then
		mount("src/shared/" .. name, "ReplicatedStorage.Shared", name)
	end
end
mount("src/server", "ServerScriptService", "SharkServer")
mount("src/client", "StarterPlayer.StarterPlayerScripts", "SharkClient")
at("Workspace"):SetAttribute("SharkGame", true)

-- The map's own scripts: each (parent, name, class, file) of prototypes/map/tools/install.py's tree.
assert(not flags["--sea-swap"], "--sea-swap is gone with the sea swap (2026-11-12): --sea makes the sea's frames")
if flags["--map"] or flags["--sea"] then
	local MAP = "prototypes/map/src/"
	local WATER = "prototypes/water-bakeoff/src/"
	local rows: { { string } } = {}
	for _, name in { "OceanConfig", "OceanField", "Rogue", "Swell", "WaterConfig" } do
		table.insert(rows, { "ReplicatedStorage.Shared.Water", name, "ModuleScript", WATER .. "shared/Water/" .. name })
	end
	for _, name in { "MapData", "MapLooks", "MapTextures" } do
		table.insert(rows, { "ReplicatedStorage.Shared.Map", name, "ModuleScript", MAP .. "shared/Map/" .. name })
	end
	table.insert(rows, { "ServerScriptService", "MapServer", "Script", MAP .. "server/init.server" })
	table.insert(
		rows,
		{ "StarterPlayer.StarterPlayerScripts", "MapClient", "LocalScript", MAP .. "client/init.client" }
	)
	for _, name in { "Explore", "TimeOfDay" } do
		table.insert(
			rows,
			{ "StarterPlayer.StarterPlayerScripts.MapClient", name, "ModuleScript", MAP .. "client/" .. name }
		)
	end
	for _, name in
		{
			"Droplets",
			"Flipbook",
			"Flow",
			"Foam",
			"FxTextures",
			"OceanTiles",
			"Ripples",
			"Splashes",
			"Surface",
			"UnderwaterFx",
			"Whitecaps",
		}
	do
		table.insert(
			rows,
			{
				"StarterPlayer.StarterPlayerScripts.MapClient.Water",
				name,
				"ModuleScript",
				WATER .. "client/Water/" .. name,
			}
		)
	end
	table.insert(
		rows,
		{ "StarterPlayer.StarterPlayerScripts.MapClient.Water", "Look", "ModuleScript", MAP .. "client-water/Look" }
	)
	local added = 0
	for _, row in rows do
		local parent = at(row[1])
		assert(parent, "the place has no " .. row[1])
		local script = parent:FindFirstChild(row[2])
		if not script then
			script = Instance.new(row[3])
			script.Name = row[2]
			script.Parent = parent
			added += 1
		end
		script.Source = source(row[4] .. ".luau")
	end
	print(string.format("  the map's %d scripts (%d new)", #rows, added))
end

if flags["--sea"] then
	assert(flags["--map"], "--sea needs --map")
	local frames = at("MaterialService.WaterFlipbook")
	assert(frames, "the place has no MaterialService.WaterFlipbook")
	-- The sunlit sea's frames (OceanTiles): the place's own ripple frames with no colour map, so nothing pale lies over
	-- the water's glints. A place that has them keeps them.
	local made, kept = 0, 0
	for _, variant in frames:GetChildren() do
		local index = string.match(variant.Name, "^WaterTop(%d+)$")
		if index then
			if frames:FindFirstChild("OceanPlain" .. index) then
				kept += 1
			else
				local copy = variant:Clone()
				copy.Name = "OceanPlain" .. index
				-- The place file keeps a map as Content, which is what Studio reads: setting the old string property
				-- here left the copy with the frame it was cloned from.
				copy.ColorMapContent = Content.fromUri("")
				copy.Parent = frames
				made += 1
			end
		end
	end
	assert(made + kept > 0, "the place has no WaterTop frames to copy")
	-- Nothing reads these since the swap went; the server sets SeaKind itself as it starts.
	at("Workspace"):SetAttribute("SeaSwap", nil)
	at("Workspace"):SetAttribute("SeaKind", nil)
	print(string.format("  the sea's frames: %d made, %d there already", made, kept))
end

fs.writeFile(outFile, roblox.serializePlace(game))
print("wrote " .. outFile)
