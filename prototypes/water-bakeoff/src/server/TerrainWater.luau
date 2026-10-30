--!strict
-- Variant T of the water bake-off: a Terrain water ocean from the seabed to sea level, filled in
-- chunks across the test area. Every other variant runs with no terrain at all.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BakeoffConfig = require(Shared:WaitForChild("Bakeoff"):WaitForChild("BakeoffConfig"))
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))

local CHUNK = 512

local TerrainWater = {}

local state = "empty" -- "empty", "filling" or "full"
local generation = 0

function TerrainWater.isFilled(): boolean
	return state ~= "empty"
end

function TerrainWater.fill()
	if state ~= "empty" then
		return
	end
	state = "filling"
	generation += 1
	local myGeneration = generation
	task.spawn(function()
		local terrain = Workspace.Terrain
		terrain.WaterColor = Color3.fromRGB(25, 80, 120)
		terrain.WaterTransparency = 0.3
		terrain.WaterReflectance = 1
		terrain.WaterWaveSize = 0.15
		terrain.WaterWaveSpeed = 10

		local started = os.clock()
		local top = WaterConfig.SEA_LEVEL_Y
		local bottom = BakeoffConfig.SEABED_Y
		local height = top - bottom
		for x = -BakeoffConfig.WATER_HALF_X, BakeoffConfig.WATER_HALF_X - CHUNK, CHUNK do
			for z = -BakeoffConfig.WATER_HALF_Z, BakeoffConfig.WATER_HALF_Z - CHUNK, CHUNK do
				if generation ~= myGeneration then
					return
				end
				local centre = Vector3.new(x + CHUNK / 2, bottom + height / 2, z + CHUNK / 2)
				terrain:FillBlock(CFrame.new(centre), Vector3.new(CHUNK, height, CHUNK), Enum.Material.Water)
				task.wait()
			end
		end
		print(("BAKEOFF_SERVER|terrain_fill_ms=%.0f"):format((os.clock() - started) * 1000))
		state = "full"
	end)
end

function TerrainWater.clear()
	generation += 1
	state = "empty"
	Workspace.Terrain:Clear()
end

return TerrainWater
