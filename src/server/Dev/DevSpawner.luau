--!strict
-- Spec: wiki/systems/fish-simulation.md (The spawner)
-- For admins (Admin: anyone in Studio, the experience's owner in a live server; NetGuard drops it from anyone else):
-- the spawner panel's requests (DevSpawn). Spawns schools of a species ahead of the asker's shark, sends hunters of a
-- kind after it, or clears every school and hunter, in the whole server. Tells the asker what came of it through its
-- DevSpawned attribute, which the panel shows.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FishConfig = require(Shared.Fish.FishConfig)
local HunterConfig = require(Shared.Hunters.HunterConfig)
local P = require(Shared.Fish.SpawnProtocol)
local Admin = require(Shared.Dev.Admin)
local FishService = require(script.Parent.Parent.Fish.FishService)
local HunterService = require(script.Parent.Parent.Hunters.HunterService)
local SharkService = require(script.Parent.Parent.Movement.SharkService)
local Net = require(script.Parent.Parent.Net.Blink)

local DevSpawner = {}

function DevSpawner.start()
	Net.DevSpawn.On(function(player: Player, action: number, index: number, count: number)
		if not Admin.allowed(player) then
			return
		end
		count = math.clamp(count, 1, P.MAX_COUNT)
		local model = SharkService.sharkOf(player)
		local root = model and model.PrimaryPart
		local said: string
		if action == P.CLEAR then
			local schools = #FishService.records
			FishService.clear()
			HunterService.clear()
			said = string.format("Cleared %d schools and every hunter", schools)
		elseif not root then
			said = "No shark to spawn by"
		elseif action == P.SPAWN and FishConfig.ORDER[index] then
			local name = FishConfig.ORDER[index]
			local placed = FishService.spawn(name, root, count)
			said = if placed > 0
				then string.format("Spawned %d × %s", placed, name)
				else string.format("No room for %s here", name)
		elseif action == P.HUNTER and HunterConfig.ORDER[index] then
			local name = HunterConfig.ORDER[index]
			local sent = 0
			for _ = 1, count do
				if HunterService.spawnNow(player, name) then
					sent += 1
				end
			end
			said = string.format("Sent %d × %s hunter", sent, name)
		else
			return
		end
		player:SetAttribute("DevSpawned", said)
	end)
end

return DevSpawner
