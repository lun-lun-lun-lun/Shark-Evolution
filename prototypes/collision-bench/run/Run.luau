-- What Studio's RunScript task runs (tools/run.py): the benchmark, from the place tools/run.py built.
local Bench = require(game:GetService("ReplicatedStorage"):WaitForChild("CollisionBench"):WaitForChild("Bench"))
Bench.run()
