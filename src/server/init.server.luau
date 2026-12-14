--!strict
-- The server's entry point.

local RunService = game:GetService("RunService")

-- The map prototype's place can be set to explore the map with an avatar instead (prototypes/map/tools/game.py off).
if workspace:GetAttribute("SharkGame") == false then
	return
end

local BreakService = require(script.Break.BreakService)
local DevBots = require(script.Dev.DevBots)
local DevImports = require(script.Dev.DevImports)
local DevSpawner = require(script.Dev.DevSpawner)
local DevWorld = require(script.Dev.DevWorld)
local EatService = require(script.Eating.EatService)
local FishService = require(script.Fish.FishService)
local GrowthService = require(script.Eating.GrowthService)
local HunterService = require(script.Hunters.HunterService)
local MeshTemplates = require(script.Fish.MeshTemplates)
local PeopleService = require(script.People.PeopleService)
local PerfReport = require(script.Dev.PerfReport)
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local RiderService = require(script.Ride.RiderService)
local RingService = require(script.Movement.RingService)
local SharkService = require(script.Movement.SharkService)

-- The frame probe closes each frame before anything else hears of it (Workspace's PerfProbe turns it on).
Probe.start()
if RunService:IsStudio() then
	local moved = DevImports.adopt()
	if #moved > 0 then
		print("IMPORTS|" .. table.concat(moved, "|"))
	end
end
-- The importer's leftovers go before any player is sent the models (after Studio's imports have moved in, above).
MeshTemplates.trim()
if not workspace:FindFirstChild("Map") then
	DevWorld.build()
end
-- The speed rings, in the world's open water, before the first shark: the speed check knows them.
RingService.start()
-- Growth hears of every shark built, so it's set up before the first one is.
GrowthService.start(SharkService.setLength, SharkService.respawn)
SharkService.onSpawn(GrowthService.attach)
SharkService.start()
FishService.start()
PeopleService.start()
RiderService.start()
HunterService.start()
EatService.start()
-- What breaks: the map's props gathered into things, or the dev world's, each with its record.
BreakService.start(EatService.respawnLater)
DevSpawner.start()
DevBots.start()
PerfReport.start()
