--!strict
-- Spec: wiki/systems/fish-simulation.md (The spawner)
-- What Studio's spawner panel asks the server for: net.blink's DevSpawn carries an action, an index and a count.

local SpawnProtocol = {
	SPAWN = 1, -- schools of the species at this index of FishConfig.ORDER, ahead of your shark
	HUNTER = 2, -- hunters of the kind at this index of HunterConfig.ORDER, after you
	CLEAR = 3, -- every school and every hunter
	MAX_COUNT = 10, -- schools or hunters in one request
}

return SpawnProtocol
