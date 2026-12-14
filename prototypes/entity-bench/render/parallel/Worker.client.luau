--!nocheck
-- One Parallel Luau worker of the render bench's parallel test (experiments.luau). Eight sit in Actors under
-- StarterPlayerScripts.ParallelBench. When the LocalPlayer's ParallelRun attribute changes, worker w of K takes fish
-- w, w + K, w + 2K... of workspace.ParallelFish, and every frame works out their CFrames in parallel (the same
-- closed-form maths as the controller's serial run: a school's anchor lapping its circle, the fish's wander and its
-- tail beat), then synchronizes and moves them with one BulkMoveTo.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local index = tonumber(string.match(script.Parent.Name, "%d+")) or 1

local parts, cframes = {}, {}
local centres, phases, radii = {}, {}, {}
local count = 0

local function setup()
	table.clear(parts)
	table.clear(cframes)
	count = 0
	local k = player:GetAttribute("ParallelK") or 0
	local folder = workspace:FindFirstChild("ParallelFish")
	if k < index or not folder then
		return
	end
	local n = player:GetAttribute("ParallelN") or 0
	local list = folder:GetChildren()
	table.sort(list, function(a, b)
		return tonumber(a.Name) < tonumber(b.Name)
	end)
	for i = index, math.min(n, #list), k do
		count += 1
		parts[count] = list[i]
		centres[count] = list[i]:GetAttribute("C")
		phases[count] = list[i]:GetAttribute("P")
		radii[count] = list[i]:GetAttribute("R")
		cframes[count] = CFrame.identity
	end
end

player:GetAttributeChangedSignal("ParallelRun"):Connect(setup)

RunService.PreRender:ConnectParallel(function()
	if count == 0 then
		return
	end
	local t = os.clock()
	for i = 1, count do
		local a = phases[i] + t * 0.8
		local r = radii[i]
		local c = centres[i]
		local wander = Vector3.new(math.sin(t * 0.4 + i), 0.6 * math.sin(t * 0.5 + i), math.sin(t * 0.3 + i)) * 0.7
		local p = c + Vector3.new(r * math.cos(a), 0.3 * r * math.sin(2 * a), r * math.sin(a)) + wander
		local v = Vector3.new(-math.sin(a), 0.6 * math.cos(2 * a), math.cos(a))
		local forward = v.Unit
		local level = Vector3.yAxis - forward * forward.Y
		local up = if level.Magnitude > 1e-3 then level.Unit else Vector3.zAxis
		local right = forward:Cross(up)
		local yaw = 0.2 * math.sin(25 * t + i)
		local ca, sa = math.cos(yaw), math.sin(yaw)
		cframes[i] = CFrame.fromMatrix(p, right * ca - forward * sa, up)
	end
	task.synchronize()
	workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end)
