--!strict
-- Spec: prototypes/collision-bench/README.md
-- Times Roblox's own spatial queries against src/Collide.luau doing the same job, on the place's real map and on
-- hurtboxes that move. Each job is run as a batch, several times, and the middle time kept; the same Collide code is
-- timed twice, compiled (`Native`) and interpreted (`Plain`). Run by tools/run.py in Studio's RunScript task, which
-- reads the [BENCH] lines this prints. Nothing here is the game's code and nothing is kept in the place.

local HttpService = game:GetService("HttpService")

local Native = require(script.Parent.Native.Collide)
local Plain = require(script.Parent.Plain.Collide)

local Bench = {}

local K = 4000 -- queries a batch against a world
local REPS = 7
local RADIUS = 1.2 -- a starter shark's box is 2.37 studs wide
local SHARK = Vector3.new(2.4, 2.4, 7.1) -- and this long
local MOUTH_AHEAD, MOUTH_RADIUS = 3.2, 1.0
local TAG = "[BENCH" .. "] " -- (the log echoes this file, so the tag isn't written whole anywhere else)

local function middle(times: { number }): number
	table.sort(times)
	return times[(#times + 1) // 2]
end

-- The middle time of REPS runs of a batch, in seconds, after one run to warm up.
local function timed(batch: () -> ()): number
	batch()
	local times = table.create(REPS, 0)
	for i = 1, REPS do
		local started = os.clock()
		batch()
		times[i] = os.clock() - started
	end
	return middle(times)
end

local function report(row: { [string]: any })
	print(TAG .. HttpService:JSONEncode(row))
	task.wait()
end

local function collidable(root: Instance): { BasePart }
	local parts = {}
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") and d.CanCollide then
			table.insert(parts, d)
		end
	end
	return parts
end

-- The parts as Collide's three shapes: a ball a sphere, a wedge a slope, everything else its box (a cylinder too).
local function world(C: typeof(Native), parts: { BasePart }): (any, { [string]: number })
	local w = C.newWorld()
	local kinds = { sphere = 0, box = 0, slope = 0, cylinderAsBox = 0 }
	for _, p in parts do
		if p:IsA("WedgePart") then
			C.addWedge(w, p.CFrame, p.Size)
			kinds.slope += 1
		elseif p:IsA("Part") and p.Shape == Enum.PartType.Ball then
			C.addSphere(w, p.Position, math.min(p.Size.X, p.Size.Y, p.Size.Z) / 2)
			kinds.sphere += 1
		else
			C.addBox(w, p.CFrame, p.Size)
			kinds.box += 1
			if p:IsA("Part") and p.Shape == Enum.PartType.Cylinder then
				kinds.cylinderAsBox += 1
			end
		end
	end
	C.build(w)
	return w, kinds
end

local function agreement(theirs: { number }, ours: { number }, within: number): (number, number)
	local same, worst = 0, 0
	for i = 1, #theirs do
		local a, b = theirs[i], ours[i]
		if (a < 0) == (b < 0) and (a < 0 or math.abs(a - b) <= within) then
			same += 1
		elseif a >= 0 and b >= 0 then
			worst = math.max(worst, math.abs(a - b))
		end
	end
	return same / #theirs, worst
end

-- Rays, swept spheres and sphere overlaps against one static world, Roblox's and Collide's.
local function worldJobs(name: string, parts: { BasePart }, include: Instance, origins: { Vector3 }, dirs: { Vector3 })
	local nativeWorld, kinds = world(Native, parts)
	local plainWorld = world(Plain, parts)
	local built = timed(function()
		world(Native, parts)
	end)
	report({ job = name .. ": build the tree", unit = "ms once", parts = #parts, kinds = kinds, native = built * 1e3 })

	local rayParams = RaycastParams.new()
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = { include }
	rayParams.RespectCanCollide = true
	local overlapParams = OverlapParams.new()
	overlapParams.FilterType = Enum.RaycastFilterType.Include
	overlapParams.FilterDescendantsInstances = { include }
	overlapParams.RespectCanCollide = true

	local down = table.create(K, -Vector3.yAxis)
	local theirs, ours = table.create(K, -1), table.create(K, -1)

	local function casts(label: string, ways: { Vector3 }, length: number, pad: number, within: number)
		local function roblox()
			for i = 1, K do
				local way = ways[i] * length
				local hit = if pad > 0
					then workspace:Spherecast(origins[i], pad, way, rayParams)
					else workspace:Raycast(origins[i], way, rayParams)
				theirs[i] = if hit then hit.Distance else -1
			end
		end
		local row: { [string]: any } = { job = name .. ": " .. label, unit = "us a query" }
		row.roblox = timed(roblox) / K * 1e6
		row.native = timed(function()
			Native.castMany(nativeWorld, origins, ways, K, length, pad)
		end) / K * 1e6
		row.plain = timed(function()
			Plain.castMany(plainWorld, origins, ways, K, length, pad)
		end) / K * 1e6
		roblox()
		local hits = Native.castMany(nativeWorld, origins, ways, K, length, pad, ours)
		local same, worst = agreement(theirs, ours, within)
		row.agree, row.worst, row.hitShare = same, worst, hits / K
		report(row)
	end

	casts("ray straight down, 60 studs", down, 60, 0, 0.05)
	casts("ray any way, 40 studs", dirs, 40, 0, 0.05)
	casts("sphere swept 4 studs (a frame's travel)", dirs, 4, RADIUS, 0.15)
	casts("sphere swept 40 studs", dirs, 40, RADIUS, 0.15)

	for _, r in { RADIUS, 6 } do
		local function roblox()
			for i = 1, K do
				theirs[i] = if #workspace:GetPartBoundsInRadius(origins[i], r, overlapParams) > 0 then 1 else -1
			end
		end
		local row: { [string]: any } = { job = name .. ": sphere overlap, radius " .. r, unit = "us a query" }
		row.roblox = timed(roblox) / K * 1e6
		row.native = timed(function()
			Native.overlapMany(nativeWorld, origins, K, r)
		end) / K * 1e6
		row.plain = timed(function()
			Plain.overlapMany(plainWorld, origins, K, r)
		end) / K * 1e6
		roblox()
		local counts = table.create(K, 0)
		Native.overlapMany(nativeWorld, origins, K, r, counts)
		for i = 1, K do
			ours[i] = if counts[i] > 0 then 1 else -1
		end
		local same = agreement(theirs, ours, 2)
		row.agree = same
		row.note = "Roblox's is by each part's bounding box, ours by the shape itself"
		report(row)
	end
end

-- N shark-sized hurtboxes moving about: as anchored Parts Roblox queries, and as Collide's arrays.
local function hurtboxJobs(n: number, rng: Random)
	local side = 60 * (n / 20) ^ (1 / 3) -- as crowded at every size as 20 sharks in a 60-stud cube
	local folder = Instance.new("Folder")
	folder.Name = "BenchHurtboxes" .. n
	local parts: { BasePart } = table.create(n)
	local frames: { { CFrame } } = { table.create(n), table.create(n) }
	local centre = Vector3.new(0, 4000 + n, 0)
	for i = 1, n do
		for set = 1, 2 do
			local at = centre
				+ Vector3.new(rng:NextNumber(-0.5, 0.5), rng:NextNumber(-0.5, 0.5), rng:NextNumber(-0.5, 0.5))
					* side
			frames[set][i] = CFrame.lookAt(at, at + rng:NextUnitVector())
		end
		local part = Instance.new("Part")
		part.Size = SHARK
		part.Anchored = true
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, true
		part.CFrame = frames[1][i]
		part.Parent = folder
		parts[i] = part
	end
	folder.Parent = workspace
	local ball = Instance.new("Part")
	ball.Shape = Enum.PartType.Ball
	ball.Size = Vector3.one * (2 * MOUTH_RADIUS)
	ball.Anchored = true
	ball.CanCollide, ball.CanTouch, ball.CanQuery = false, false, false
	ball.Parent = workspace
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { folder }
	task.wait()

	local nativeBoxes, plainBoxes = Native.newBoxes(n, SHARK), Plain.newBoxes(n, SHARK)
	Native.setBoxes(nativeBoxes, frames[1])
	Plain.setBoxes(plainBoxes, frames[1])
	local label = n .. " hurtboxes: "
	local theirs, ours = 0, 0

	-- every shark's mouth against every other shark's body
	local row: { [string]: any } = { job = label .. "every mouth against every body", unit = "us a tick", n = n }
	row.robloxBounds = timed(function()
		for i = 1, n do
			local cf = frames[1][i]
			workspace:GetPartBoundsInRadius(cf.Position + cf.LookVector * MOUTH_AHEAD, MOUTH_RADIUS, params)
		end
	end) * 1e6
	row.roblox = timed(function()
		theirs = 0
		for i = 1, n do
			local cf = frames[1][i]
			ball.CFrame = CFrame.new(cf.Position + cf.LookVector * MOUTH_AHEAD)
			for _, hit in workspace:GetPartsInPart(ball, params) do
				if hit ~= parts[i] then
					theirs += 1
				end
			end
		end
	end) * 1e6
	row.native = timed(function()
		ours = Native.mouthsVsBodies(nativeBoxes, MOUTH_AHEAD, MOUTH_RADIUS)
	end) * 1e6
	row.plain = timed(function()
		Plain.mouthsVsBodies(plainBoxes, MOUTH_AHEAD, MOUTH_RADIUS)
	end) * 1e6
	row.robloxHits, row.ourHits = theirs, ours
	row.note =
		"roblox: a ball part moved to each mouth and GetPartsInPart; robloxBounds: GetPartBoundsInRadius, by bounding boxes"
	report(row)

	-- every body against every other body
	row = { job = label .. "every body against every body", unit = "us a tick", n = n }
	row.roblox = timed(function()
		theirs = 0
		for i = 1, n do
			theirs += #workspace:GetPartsInPart(parts[i], params)
		end
	end) * 1e6
	row.native = timed(function()
		ours = Native.allBoxPairs(nativeBoxes)
	end) * 1e6
	row.plain = timed(function()
		Plain.allBoxPairs(plainBoxes)
	end) * 1e6
	row.robloxHits, row.ourHits = theirs, ours
	report(row)

	-- moving them all, as every frame would
	row = { job = label .. "move them all", unit = "us a frame", n = n }
	local flip = 1
	row.roblox = timed(function()
		flip = 3 - flip
		workspace:BulkMoveTo(parts, frames[flip], Enum.BulkMoveMode.FireCFrameChanged)
	end) * 1e6
	row.native = timed(function()
		flip = 3 - flip
		Native.setBoxes(nativeBoxes, frames[flip])
	end) * 1e6
	row.plain = timed(function()
		flip = 3 - flip
		Plain.setBoxes(plainBoxes, frames[flip])
	end) * 1e6
	row.note = "roblox: BulkMoveTo on anchored parts; ours: five array writes a box"
	report(row)

	folder:Destroy()
	ball:Destroy()
end

function Bench.run()
	local rng = Random.new(1)
	report({ job = "start", version = version() })

	-- 1. The place's own map.
	local map = workspace:FindFirstChild("Map")
	if map then
		local parts = collidable(map)
		local origins, dirs = table.create(K), table.create(K)
		for i = 1, K do
			local p = parts[rng:NextInteger(1, #parts)]
			local s = p.Size
			local reach = math.min(math.max(s.X, s.Z), 80)
			-- in the water over and beside what's there, where a shark swims
			origins[i] = p.Position
				+ Vector3.new(
					rng:NextNumber(-0.5, 0.5) * reach,
					s.Y / 2 + rng:NextNumber(0.5, 14),
					rng:NextNumber(-0.5, 0.5) * reach
				)
			dirs[i] = rng:NextUnitVector()
		end
		worldJobs("map", parts, map, origins, dirs)
	else
		report({ job = "map", skipped = "the place has no Workspace.Map" })
	end

	-- 2. A field of slopes, which the map has almost none of.
	do
		local folder = Instance.new("Folder")
		folder.Name = "BenchSlopes"
		local parts: { BasePart } = {}
		local centre = Vector3.new(0, 3000, 0)
		for i = 1, 1500 do
			local wedge = Instance.new("WedgePart")
			wedge.Size = Vector3.new(rng:NextNumber(4, 24), rng:NextNumber(2, 16), rng:NextNumber(4, 24))
			local at = centre
				+ Vector3.new(rng:NextNumber(-150, 150), rng:NextNumber(-40, 40), rng:NextNumber(-150, 150))
			-- most lying as slopes do, turned any way round, some tumbled
			wedge.CFrame = if i % 4 == 0
				then CFrame.lookAt(at, at + rng:NextUnitVector())
				else CFrame.new(at) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0)
			wedge.Anchored = true
			wedge.Parent = folder
			parts[i] = wedge
		end
		folder.Parent = workspace
		task.wait()
		local origins, dirs = table.create(K), table.create(K)
		for i = 1, K do
			origins[i] = centre
				+ Vector3.new(rng:NextNumber(-150, 150), rng:NextNumber(-45, 55), rng:NextNumber(-150, 150))
			dirs[i] = rng:NextUnitVector()
		end
		worldJobs("1,500 slopes", parts, folder, origins, dirs)
		folder:Destroy()
	end

	-- 3. Hurtboxes that move.
	for _, n in { 20, 200, 1000 } do
		hurtboxJobs(n, rng)
	end
	report({ job = "done" })
end

return Bench
