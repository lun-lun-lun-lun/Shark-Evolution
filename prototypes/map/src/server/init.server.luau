--!strict
-- Spec: wiki/systems/map.md
-- Brickwater Bay prototype, server: hands the water surface's template to clients, starts the
-- water clock every client shares, bakes the sea gameplay follows, and lets avatars spawn on the beach.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local TEMPLATE = "WaterPatch"

-- The swell stills towards the map's shores, here as on every client, so gameplay's sea is the one that's drawn (D15).
do
	local Shared = ReplicatedStorage:WaitForChild("Shared")
	local coastData = require(Shared:WaitForChild("Map"):WaitForChild("MapData")) :: any
	local Swell = require(Shared:WaitForChild("Water"):WaitForChild("Swell")) :: any
	Swell.setCoasts(coastData.COASTS, coastData.HALF)
end

-- Studio's 3D Importer leaves the water patch in Workspace; clients need it in ReplicatedStorage,
-- which isn't streamed.
local assets = ReplicatedStorage:FindFirstChild("MapAssets")
if not assets then
	local folder = Instance.new("Folder")
	folder.Name = "MapAssets"
	folder.Parent = ReplicatedStorage
	assets = folder
end
assert(assets)
if not assets:FindFirstChild(TEMPLATE) then
	for _, container in { ReplicatedStorage, ServerStorage, Workspace } do
		local found = container:FindFirstChild(TEMPLATE, true)
		if found and found:IsA("Model") then
			found:Clone().Parent = assets
			break
		end
	end
end
-- What the importer left in the template that nothing reads: an InitialPoses folder, three CFrameValues a bone, 525
-- instances which every client was sent and which its own copy of the patch kept as many of again. Gone before any
-- client has it (the game's own models lose theirs the same way: Fish.MeshTemplates). `tools/trim_imports.py` takes
-- them out of the place itself.
do
	local trimmed = 0
	for _, d in assets:GetDescendants() do
		if d.Name == "InitialPoses" and d:IsA("Folder") then
			trimmed += #d:GetDescendants() + 1
			d:Destroy()
		end
	end
	if trimmed > 0 then
		print("MAP_SERVER|trimmed=" .. trimmed)
	end
end
print("MAP_SERVER|template=" .. tostring(assets:FindFirstChild(TEMPLATE) ~= nil))

-- The day's sky from the start. The place's own Sky is Studio's default, three 1,024-pixel faces that every joining
-- client fetched and kept (16.8 MB as they're held uncompressed; a Sky isn't streamed) for the moment before its
-- TimeOfDay swapped them for Day's. Set here, before anyone joins, a client is sent Day's faces and never asks for
-- the default's. Each client still sets its own as the time of day changes.
do
	local Lighting = game:GetService("Lighting")
	local looks = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Map"):FindFirstChild("MapLooks")
	local faces = if looks then (require(looks) :: any).SKIES["Day"] else nil
	if faces then
		local sky = Lighting:FindFirstChildOfClass("Sky")
		if not sky then
			local made = Instance.new("Sky")
			made.Parent = Lighting
			sky = made
		end
		assert(sky)
		sky.SkyboxBk = faces.Bk
		sky.SkyboxFt = faces.Ft
		sky.SkyboxLf = faces.Lf
		sky.SkyboxRt = faces.Rt
		sky.SkyboxUp = faces.Up
		sky.SkyboxDn = faces.Dn
	end
end

-- With Workspace's SharkGame attribute on (tools/game.py), the game's sharks and fish run on the map instead of the
-- explorer: there are no avatars, sharks start in the lagoon, and the water's clock is server time itself. That's
-- the clock gameplay's swell runs on (Shared.Water.Swell), so the sea you see is the sea sharks leap out of.
local sharkGame = Workspace:GetAttribute("SharkGame") == true
if sharkGame then
	local MapData = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Map"):WaitForChild("MapData"))
	local map = Workspace:FindFirstChild("Map")
	if map then
		map:SetAttribute("SharkSpawn", CFrame.lookAt(MapData.SPAWN, MapData.SPAWN + Vector3.new(0, 0, -1)))
	end
end
-- The sea (wiki/systems/water.md, The sea): where the place has the sunlit sea's ripple frames, the sea is the FFT
-- wave field, here as on every client, and gameplay's surface (Swell.height) follows it (D15). The server bakes it
-- from the seed every client bakes it from, then says so in Workspace's SeaKind, "ride", and every client's gameplay
-- goes over to it then, whatever that client can draw. Until then, and in a place without the frames, the sea is the
-- swell ("swell"). There's no choosing: the sea swap of 2026-11-11 went on 2026-11-12 (the user: "I want the shining
-- FFT ocean to be the definitive sea (no more need for the switch panel)").
do
	local WaterShared = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water")
	local OceanConfig = require(WaterShared:WaitForChild("OceanConfig")) :: any
	local frames = game:GetService("MaterialService"):FindFirstChild("WaterFlipbook")
	local sunlit = frames ~= nil and frames:FindFirstChild(OceanConfig.RIPPLE_PLAIN_PREFIX .. "01") ~= nil
	Workspace:SetAttribute("SeaKind", "swell")
	if sunlit then
		task.spawn(function()
			local Swell = require(WaterShared:WaitForChild("Swell")) :: any
			local OceanField = require(WaterShared:WaitForChild("OceanField")) :: any
			-- A few milliseconds a frame, so the server keeps running while it bakes.
			local slice = os.clock()
			local field = OceanField.bake(OceanConfig, function()
				if os.clock() - slice > 0.004 then
					task.wait()
					slice = os.clock()
				end
			end)
			Swell.setOcean(field)
			Workspace:SetAttribute("SeaKind", "ride")
		end)
	end
end
Workspace:SetAttribute("MapStart", if sharkGame then 0 else Workspace:GetServerTimeNow())
Players.CharacterAutoLoads = not sharkGame
