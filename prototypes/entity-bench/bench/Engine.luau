--!nocheck
--!native
-- Engine calls the entity code leans on, timed in edit mode (no rendering, no physics stepping): moving many anchored
-- parts, hiding and showing pooled parts, reading their properties, making and destroying them, and asking the world
-- where the seabed is (rays and spatial queries against a seabed of thousands of parts) against a precomputed height
-- field sampled in Luau.

local Util = require(script.Parent.Util)

local Engine = {}

local SEA = 0

local function pool(n: number, class: string, parent: Instance)
	local template = Instance.new(class)
	template.Anchored = true
	template.CanCollide = false
	template.CanQuery = false
	template.CanTouch = false
	template.CastShadow = false
	template.Size = Vector3.new(0.4, 0.6, 2)
	local parts = table.create(n)
	for i = 1, n do
		local p = template:Clone()
		p.CFrame = CFrame.new(i % 100 * 4, -50, i // 100 * 4)
		p.Parent = parent
		parts[i] = p
	end
	template:Destroy()
	return parts
end

local function cframes(n: number, frame: number)
	local list = table.create(n)
	for i = 1, n do
		local a = frame * 0.05 + i
		list[i] = CFrame.fromMatrix(
			Vector3.new(i % 100 * 4 + math.sin(a), -50 + math.cos(a), i // 100 * 4),
			Vector3.new(math.cos(a), 0, math.sin(a)),
			Vector3.yAxis
		)
	end
	return list
end

-- Moving N parts a frame, each way. Returns rows of µs per frame and ns per part.
function Engine.moves()
	local folder = Instance.new("Folder")
	folder.Name = "MoveBench"
	folder.Parent = workspace
	for _, class in { "Part", "MeshPart" } do
		for _, n in { 450, 1000, 2000, 4000 } do
			local parts = pool(n, class, folder)
			local lists = {}
			for f = 1, 8 do
				lists[f] = cframes(n, f)
			end
			local frames = if n >= 2000 then 60 else 120
			for _, mode in { "BulkMoveTo:FireCFrameChanged", "BulkMoveTo:FireAllEvents", "CFrame each" } do
				local summary = Util.frames(frames, 5, function(k)
					local list = lists[(math.abs(k) % 8) + 1]
					if mode == "CFrame each" then
						for i = 1, n do
							parts[i].CFrame = list[i]
						end
					else
						workspace:BulkMoveTo(
							parts,
							list,
							if mode == "BulkMoveTo:FireAllEvents"
								then Enum.BulkMoveMode.FireAllEvents
								else Enum.BulkMoveMode.FireCFrameChanged
						)
					end
				end)
				summary.parts = n
				summary.class = class
				summary.nsPerPart = summary.p50 * 1000 / n
				Util.emit("engine", "move " .. mode, summary)
			end
			-- Building the CFrames themselves, as FishLooks does a fish a frame.
			local cf = Util.frames(frames, 5, function(k)
				cframes(n, k)
			end)
			cf.parts = n
			cf.nsPerPart = cf.p50 * 1000 / n
			if class == "Part" then
				Util.emit("engine", "build CFrames (fromMatrix + Vector3 math)", cf)
			end
			folder:ClearAllChildren()
		end
	end
	folder:Destroy()
end

-- Hiding, showing and reading pooled parts: ns per part per operation.
function Engine.pooling()
	local early = table.create(1000, Vector3.one)
	Util.emit("engine", "pool read Vector3 from a Luau array, before any parts (20,000 calls)", {
		nsPerCall = Util.perCall(20000, 5, function(i)
			local _ = early[(i - 1) % 1000 + 1]
		end),
	})
	Util.emit("engine", "pool read Vector3 from a Luau array, before any parts (200,000 calls)", {
		nsPerCall = Util.perCall(200000, 5, function(i)
			local _ = early[(i - 1) % 1000 + 1]
		end),
	})
	local folder = Instance.new("Folder")
	folder.Parent = workspace
	local n = 1000
	local parts = pool(n, "Part", folder)
	local ops = {
		["Parent = nil, then back"] = function(i)
			local p = parts[(i - 1) % n + 1]
			p.Parent = nil
			p.Parent = folder
		end,
		["Parent = nil when already nil"] = function(i)
			parts[(i - 1) % n + 1].Parent = nil
		end,
		["Transparency 1, then 0"] = function(i)
			local p = parts[(i - 1) % n + 1]
			p.Transparency = 1
			p.Transparency = 0
		end,
		["LocalTransparencyModifier 1, then 0"] = function(i)
			local p = parts[(i - 1) % n + 1]
			p.LocalTransparencyModifier = 1
			p.LocalTransparencyModifier = 0
		end,
		["Size write"] = function(i)
			parts[(i - 1) % n + 1].Size = Vector3.new(0.4, 0.6, 2 + (i % 3) * 0.01)
		end,
		["read Position"] = function(i)
			local _ = parts[(i - 1) % n + 1].Position
		end,
		["read Parent"] = function(i)
			local _ = parts[(i - 1) % n + 1].Parent
		end,
		["read CFrame"] = function(i)
			local _ = parts[(i - 1) % n + 1].CFrame
		end,
	}
	local plain = table.create(n, Vector3.one)
	ops["read Vector3 from a Luau array"] = function(i)
		local _ = plain[(i - 1) % n + 1]
	end
	local order = {}
	for name in ops do
		table.insert(order, name)
	end
	table.sort(order)
	for _, name in order do
		if name == "Parent = nil when already nil" then
			for _, p in parts do
				p.Parent = nil
			end
		end
		local ns = Util.perCall(20000, 5, ops[name])
		Util.emit("engine", "pool " .. name, { nsPerCall = ns })
		if name == "Parent = nil when already nil" then
			for _, p in parts do
				p.Parent = folder
			end
		end
	end
	-- Making and destroying instead of pooling.
	local template = parts[1]:Clone()
	local made = table.create(2000)
	local t0 = os.clock()
	for i = 1, 2000 do
		local p = template:Clone()
		p.Parent = folder
		made[i] = p
	end
	local clone = (os.clock() - t0) / 2000 * 1e9
	t0 = os.clock()
	for i = 1, 2000 do
		made[i]:Destroy()
	end
	local destroy = (os.clock() - t0) / 2000 * 1e9
	Util.emit("engine", "pool Clone + parent a part", { nsPerCall = clone })
	Util.emit("engine", "pool Destroy a part", { nsPerCall = destroy })
	folder:Destroy()
end

-- A seabed of 64 × 64 blocks 48 studs across (3,072 studs square), heights from 30 to 400 studs down, with 600 rocks
-- and walls on it; and the same seabed as a 65 × 65 height field.
function Engine.seabed()
	local folder = Instance.new("Folder")
	folder.Name = "Seabed"
	folder.Parent = workspace
	local rng = Random.new(11)
	local N, SIZE = 64, 48
	local half = N * SIZE / 2
	local heights
	local function h(i, j)
		return -30 - 370 * (0.5 + 0.5 * math.sin(i * 0.21) * math.cos(j * 0.17))
	end
	for i = 0, N - 1 do
		for j = 0, N - 1 do
			local top = h(i, j)
			local p = Instance.new("Part")
			p.Anchored = true
			p.Size = Vector3.new(SIZE, 40, SIZE)
			p.CFrame = CFrame.new(-half + (i + 0.5) * SIZE, top - 20, -half + (j + 0.5) * SIZE)
			p.Parent = folder
		end
	end
	for _ = 1, 600 do
		local p = Instance.new("Part")
		p.Anchored = true
		p.Size = Vector3.new(rng:NextNumber(4, 30), rng:NextNumber(10, 80), rng:NextNumber(4, 30))
		local x, z = rng:NextNumber(-half, half), rng:NextNumber(-half, half)
		local i, j = math.clamp((x + half) // SIZE, 0, N - 1), math.clamp((z + half) // SIZE, 0, N - 1)
		p.CFrame = CFrame.new(x, h(i, j) + p.Size.Y / 2 - 2, z) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0)
		p.Parent = folder
	end
	-- The height field: the seabed's top every STEP studs, from rays, once (at build time, in the game).
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { folder }
	local STEP = 12
	local FN = 2 * half // STEP
	heights = table.create((FN + 1) * (FN + 1), 0)
	local t0 = os.clock()
	for i = 0, FN do
		for j = 0, FN do
			local x, z = -half + i * STEP, -half + j * STEP
			local hit = workspace:Raycast(Vector3.new(x, SEA - 0.5, z), Vector3.new(0, -2000, 0), params)
			heights[i * (FN + 1) + j + 1] = if hit then hit.Position.Y else -2000
		end
	end
	local bakeMs = (os.clock() - t0) * 1000
	return {
		folder = folder,
		params = params,
		heights = heights,
		N = FN,
		SIZE = STEP,
		half = half,
		bakeMs = bakeMs,
		samples = (FN + 1) * (FN + 1),
		parts = #folder:GetChildren(),
	}
end

-- The seabed height under (x, z) from the height field, bilinear.
function Engine.sampler(field)
	local heights, N, SIZE, half = field.heights, field.N, field.SIZE, field.half
	local stride = N + 1
	return function(x: number, z: number): number
		local u = math.clamp((x + half) / SIZE, 0, N - 1e-6)
		local v = math.clamp((z + half) / SIZE, 0, N - 1e-6)
		local i, j = u // 1, v // 1
		local fu, fv = u - i, v - j
		local k = i * stride + j + 1
		local a, b = heights[k], heights[k + 1]
		local c, d = heights[k + stride], heights[k + stride + 1]
		return (a + (b - a) * fv) + ((c + (d - c) * fv) - (a + (b - a) * fv)) * fu
	end
end

function Engine.queries(field)
	local params = field.params
	local half = field.half
	local sample = Engine.sampler(field)
	local rng = Random.new(5)
	local points = table.create(4096)
	for i = 1, 4096 do
		points[i] = Vector3.new(rng:NextNumber(-half, half), rng:NextNumber(-300, -20), rng:NextNumber(-half, half))
	end
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Include
	overlap.FilterDescendantsInstances = { field.folder }
	local rows = {
		["Raycast down 2,000 studs (seabed)"] = function(i)
			local p = points[(i - 1) % 4096 + 1]
			workspace:Raycast(Vector3.new(p.X, SEA - 0.5, p.Z), Vector3.new(0, -2000, 0), params)
		end,
		["Raycast ahead 40 studs (wall check)"] = function(i)
			local p = points[(i - 1) % 4096 + 1]
			workspace:Raycast(p, Vector3.new(40, 0, 0), params)
		end,
		["Spherecast ahead 40 studs, radius 3"] = function(i)
			local p = points[(i - 1) % 4096 + 1]
			workspace:Spherecast(p, 3, Vector3.new(40, 0, 0), params)
		end,
		["GetPartBoundsInRadius 20 studs"] = function(i)
			local p = points[(i - 1) % 4096 + 1]
			workspace:GetPartBoundsInRadius(p, 20, overlap)
		end,
		["height field sample (bilinear, Luau)"] = function(i)
			local p = points[(i - 1) % 4096 + 1]
			sample(p.X, p.Z)
		end,
	}
	local order = {}
	for name in rows do
		table.insert(order, name)
	end
	table.sort(order)
	for _, name in order do
		local calls = if name:find("height") then 200000 else 8000
		Util.emit("engine", "query " .. name, { nsPerCall = Util.perCall(calls, 3, rows[name]), seabedParts = field.parts })
	end
	-- How far the height field strays from the rays (the seabed blocks are flat-topped, so it smooths their steps).
	local errors = table.create(2000, 0)
	for i = 1, 2000 do
		local p = points[i]
		local hit = workspace:Raycast(Vector3.new(p.X, SEA - 0.5, p.Z), Vector3.new(0, -2000, 0), params)
		errors[i] = math.abs((if hit then hit.Position.Y else -2000) - sample(p.X, p.Z))
	end
	table.sort(errors)
	Util.emit("engine", "height field error vs rays", {
		p50Studs = errors[1000],
		p95Studs = errors[1900],
		maxStuds = errors[2000],
		bakeMs = field.bakeMs,
		samples = field.samples,
		stepStuds = field.SIZE,
	})
end

return Engine
