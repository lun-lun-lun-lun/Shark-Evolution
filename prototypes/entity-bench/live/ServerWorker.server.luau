--!nocheck
-- One Parallel Luau worker on the live server (live/LiveServer.server.luau sends it work). Eight sit in Actors under
-- ServerScriptService.ParallelServer. Each job writes when it started and finished into the "LiveBench" SharedTable,
-- under the key it was given, so the main script can see how much of the work really ran at once.
--
--   burn     a fixed number of loop iterations of plain maths
--   schools  evaluate a slice of the stand-in bay's calm schools for a number of frames, as relevancy or claim
--            checks might

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SharedTableRegistry = game:GetService("SharedTableRegistry")

local actor = script:GetActor()
local results = SharedTableRegistry:GetSharedTable("LiveBench")
local Bench = ReplicatedStorage:WaitForChild("EntityBench")
local CalmSchool = require(ReplicatedStorage:WaitForChild("Shared").Fish.CalmSchool)
local Layout = require(Bench.Layout)

local schools = nil
local pos, dir = table.create(32, Vector3.zero), table.create(32, Vector3.zero)

actor:BindToMessageParallel("burn", function(key: string, iterations: number)
	local t0 = os.clock()
	local sink = 0
	for i = 1, iterations do
		sink += math.sin(i * 0.001) * 0.5 + (i % 7) * 0.25
	end
	results[key .. ":s"] = t0
	results[key .. ":f"] = os.clock()
	results[key .. ":x"] = sink
end)

actor:BindToMessageParallel("schools", function(key: string, from: number, to: number, frames: number)
	if not schools then
		schools = Layout.build()
	end
	local t0 = os.clock()
	for f = 1, frames do
		local t = 1000 + f / 60
		for k = from, math.min(to, #schools) do
			CalmSchool.evaluate(schools[k], t, pos, dir)
		end
	end
	results[key .. ":s"] = t0
	results[key .. ":f"] = os.clock()
end)
