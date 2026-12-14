--!nocheck
-- Play-mode render benchmark, run once in the Client datamodel by render.py. It loads eight of the game's rigid fish
-- meshes (the imports' asset ids, from Place1's FishMeshes) with AssetService:CreateMeshPartAsync, fixes the camera,
-- and for each variant fills the view with N pooled, anchored, non-colliding fish in schools 20–250 studs away,
-- moves them every frame with one BulkMoveTo (or doesn't), lets it settle, then records 4 s of frame times, the
-- script's own time and the engine's stats. Results go to the player's BenchResult attribute as JSON when done.

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

local MESHES = {
	{ "sardine", "rbxassetid://94718546120122", "rbxassetid://126097849644856" },
	{ "reef-fish", "rbxassetid://72798760873918", "rbxassetid://105103509335949" },
	{ "tuna", "rbxassetid://73907556851232", "rbxassetid://101610564464675" },
	{ "squid", "rbxassetid://93486662935998", "rbxassetid://114485057803349" },
	{ "pufferfish", "rbxassetid://94220348637215", "rbxassetid://140523389166172" },
	{ "shrimp-swarm", "rbxassetid://127611613797209", "rbxassetid://86751181555457" },
	{ "barracuda", "rbxassetid://90014191706675", "rbxassetid://132130741662434" },
	{ "hermit-crab", "rbxassetid://86175209602200", "rbxassetid://95677962383188" },
}

local EYE = CFrame.lookAt(Vector3.new(0, -40, 0), Vector3.new(0, -40, -100))
camera.CameraType = Enum.CameraType.Scriptable
RunService:BindToRenderStep("BenchCamera", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = EYE
end)

local function template(def)
	local ok, part = pcall(function()
		return AssetService:CreateMeshPartAsync(Content.fromUri(def[2]))
	end)
	if not ok then
		ok, part = pcall(function()
			return AssetService:CreateMeshPartAsync(def[2])
		end)
	end
	if not ok or not part then
		return nil, tostring(part)
	end
	part.TextureID = def[3]
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.CastShadow = false
	part.Name = def[1]
	return part
end

local templates, loadErrors = {}, {}
for _, def in MESHES do
	local part, err = template(def)
	if part then
		table.insert(templates, part)
	else
		table.insert(loadErrors, def[1] .. ": " .. err)
	end
end
local block = Instance.new("Part")
block.Size = Vector3.new(0.4, 0.6, 2)
block.Color = Color3.fromRGB(176, 196, 212)
block.Material = Enum.Material.SmoothPlastic
block.Anchored, block.CanCollide, block.CanQuery, block.CanTouch, block.CastShadow = true, false, false, false, false

local folder = Instance.new("Folder")
folder.Name = "RenderBench"
folder.Parent = workspace

-- Fish i's school centre and its own phase: schools of 24 spread over the view, 20 to 250 studs away.
local function layout(n)
	local rng = Random.new(1)
	local centres, phases, radii = table.create(n), table.create(n), table.create(n)
	local schoolCentre
	for i = 1, n do
		if (i - 1) % 24 == 0 then
			local d = 20 + 230 * rng:NextNumber() ^ 0.7
			schoolCentre = EYE * Vector3.new(rng:NextNumber(-0.6, 0.6) * d, rng:NextNumber(-0.3, 0.3) * d, -d)
		end
		centres[i] = schoolCentre + Vector3.new(rng:NextNumber(-6, 6), rng:NextNumber(-2, 2), rng:NextNumber(-6, 6))
		phases[i] = rng:NextNumber(0, 2 * math.pi)
		radii[i] = rng:NextNumber(2, 5)
	end
	return centres, phases, radii
end

local function stat(name)
	local ok, v = pcall(function()
		return Stats[name]
	end)
	return if ok then v else nil
end

local function memory(tag)
	local ok, v = pcall(function()
		return Stats:GetMemoryUsageMbForTag(tag)
	end)
	return if ok then v else nil
end

local results = { loaded = #templates, loadErrors = loadErrors, variants = {} }

local function run(name, n, kinds, mode)
	folder:ClearAllChildren()
	local parts = table.create(n)
	for i = 1, n do
		local t = if kinds == 0 then block else templates[(i - 1) % kinds + 1]
		local p = t:Clone()
		p.Parent = folder
		parts[i] = p
	end
	local centres, phases, radii = layout(n)
	local cframes = table.create(n, CFrame.identity)
	local half = { table.create(n // 2 + 1), table.create(n // 2 + 1) }
	local halfCF = { table.create(n // 2 + 1), table.create(n // 2 + 1) }
	for i = 1, n do
		table.insert(half[(i % 2) + 1], parts[i])
	end
	local function place(t, which)
		local list, cfs = parts, cframes
		if which then
			list, cfs = half[which], halfCF[which]
		end
		local k = 0
		for i = if which then which else 1, n, if which then 2 else 1 do
			local a = phases[i] + t * 0.8
			local r = radii[i]
			local p = centres[i] + Vector3.new(r * math.cos(a), 0.3 * r * math.sin(2 * a), r * math.sin(a))
			local v = Vector3.new(-math.sin(a), 0.6 * math.cos(2 * a), math.cos(a)).Unit
			k += 1
			cfs[k] = CFrame.lookAlong(p, v)
		end
		if which then
			workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		else
			workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	place(0)
	local frames, scripts = {}, {}
	local cpu, gpu, draws, tris = {}, {}, {}, {}
	local measuring = false
	local last = os.clock()
	local frame = 0
	local conn = RunService.PreRender:Connect(function()
		local now = os.clock()
		local dt = now - last
		last = now
		frame += 1
		local t0 = os.clock()
		if mode == "move" then
			place(now)
		elseif mode == "half" then
			place(now, frame % 2 + 1)
		end
		local spent = os.clock() - t0
		if measuring then
			table.insert(frames, dt * 1000)
			table.insert(scripts, spent * 1000)
			local c, g, d, tr = stat("RenderCPUFrameTime"), stat("RenderGPUFrameTime"), stat("SceneDrawcallCount"), stat("SceneTriangleCount")
			if c then
				table.insert(cpu, c)
			end
			if g then
				table.insert(gpu, g)
			end
			if d then
				table.insert(draws, d)
			end
			if tr then
				table.insert(tris, tr)
			end
		end
	end)
	task.wait(1.5)
	measuring = true
	task.wait(4)
	measuring = false
	conn:Disconnect()
	local function pct(list, p)
		if #list == 0 then
			return nil
		end
		local s = table.clone(list)
		table.sort(s)
		return s[math.clamp(math.ceil(p * #s), 1, #s)]
	end
	table.insert(results.variants, {
		name = name,
		fish = n,
		kinds = kinds,
		mode = mode,
		frames = #frames,
		frameP50 = pct(frames, 0.5),
		frameP95 = pct(frames, 0.95),
		frameP99 = pct(frames, 0.99),
		scriptP50 = pct(scripts, 0.5),
		scriptP95 = pct(scripts, 0.95),
		renderCpuP50 = pct(cpu, 0.5),
		renderGpuP50 = pct(gpu, 0.5),
		drawCalls = pct(draws, 0.5),
		triangles = pct(tris, 0.5),
		memoryInstancesMb = memory(Enum.DeveloperMemoryTag.Instances),
		memoryMeshesMb = memory(Enum.DeveloperMemoryTag.GraphicsMeshParts),
		memoryTotalMb = (pcall(function() return Stats:GetTotalMemoryUsageMb() end)) and Stats:GetTotalMemoryUsageMb() or nil,
	})
	player:SetAttribute("BenchProgress", name)
	folder:ClearAllChildren()
	task.wait(0.5)
end

task.spawn(function()
	local ok, err = pcall(function()
		run("empty", 0, 1, "move")
		for _, n in { 450, 1000, 2000 } do
			run("stand-in parts, moving", n, 0, "move")
		end
		if #templates > 0 then
			for _, n in { 450, 1000, 2000, 4000 } do
				run("1 mesh, moving", n, 1, "move")
			end
			for _, n in { 450, 2000, 4000 } do
				run(#templates .. " meshes, moving", n, #templates, "move")
			end
			run(#templates .. " meshes, still", 2000, #templates, "still")
			run(#templates .. " meshes, half moved a frame", 2000, #templates, "half")
			run(#templates .. " meshes, still", 4000, #templates, "still")
			run(#templates .. " meshes, half moved a frame", 4000, #templates, "half")
		end
	end)
	results.error = if ok then nil else tostring(err)
	results.done = true
	player:SetAttribute("BenchResult", HttpService:JSONEncode(results))
end)

return "started: " .. #templates .. " meshes loaded" .. (if #loadErrors > 0 then "; " .. table.concat(loadErrors, "; ") else "")
