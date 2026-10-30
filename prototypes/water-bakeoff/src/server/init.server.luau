--!strict
-- Water bake-off test place, server side: builds the scenery, moves the replication focus along the
-- route, and fills Terrain water only while variant T runs. This place never ships (wiki/systems/water.md).

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Schedule = require(Shared:WaitForChild("Bakeoff"):WaitForChild("Schedule"))
local Route = require(Shared.Bakeoff.Route)

local TerrainWater = require(script.TerrainWater)
local World = require(script.World)

Players.CharacterAutoLoads = false
TerrainWater.clear()
World.setupLighting()
World.build()
local templateStatus = World.adoptTileTemplate()
Workspace:SetAttribute("TileTemplateStatus", templateStatus)
print("BAKEOFF_SERVER|template=" .. templateStatus)

local focus = Instance.new("Part")
focus.Name = "ReplicationFocus"
focus.Anchored = true
focus.CanCollide = false
focus.CanQuery = false
focus.CanTouch = false
focus.Transparency = 1
focus.Size = Vector3.one
focus.Parent = Workspace

local function onPlayer(player: Player)
	player.ReplicationFocus = focus
	if Workspace:GetAttribute("BakeoffStart") == nil then
		Workspace:SetAttribute("BakeoffStart", Workspace:GetServerTimeNow() + 2)
	end
end

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	onPlayer(player)
end

local pose = Route.newPose()
RunService.Heartbeat:Connect(function()
	local start = Workspace:GetAttribute("BakeoffStart")
	if typeof(start) ~= "number" then
		return
	end
	local segment, t = Schedule.locate(Workspace:GetServerTimeNow() - start)
	Route.evaluate(segment.leg, t, segment.duration, Lighting:GetSunDirection(), pose)
	focus.CFrame = CFrame.new(pose.focus)
	if segment.variant == "T" then
		TerrainWater.fill()
	elseif TerrainWater.isFilled() then
		TerrainWater.clear()
	end
end)
