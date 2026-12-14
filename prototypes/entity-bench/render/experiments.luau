--!nocheck
-- Play-mode experiments, run once in the Client datamodel by `render.py experiments`: things that may or may not pay
-- on the client, each against its plain form, with real fish meshes in view of a fixed camera, 1.5 s to settle and
-- 4 s measured.
--
--   parallel  2,000 and 4,000 moving fish, their CFrames worked out on the main thread (serial) or in 1, 2, 4 or 8
--             Parallel Luau workers (render/parallel/Worker.client.luau), each moving its own share
--   hidden    pooled parts hidden with Transparency 1 lying about: none, 2,000 or 4,000, beside 450 moving fish
--   shadows   2,000 moving barracuda-sized fish with CastShadow on and off

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local EYE = CFrame.lookAt(Vector3.new(0, -40, 0), Vector3.new(0, -40, -100))
camera.CameraType = Enum.CameraType.Scriptable
RunService:BindToRenderStep("BenchCamera", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = EYE
end)

local function mesh(id, texture)
	local ok, part = pcall(function()
		return AssetService:CreateMeshPartAsync(Content.fromUri(id))
	end)
	if not ok then
		return nil
	end
	part.TextureID = texture
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	return part
end
local sardine = mesh("rbxassetid://94718546120122", "rbxassetid://126097849644856")
local barracuda = mesh("rbxassetid://90014191706675", "rbxassetid://132130741662434")

local function layout(n, seed)
	local rng = Random.new(seed or 1)
	local centres, phases, radii = table.create(n), table.create(n), table.create(n)
	local centre
	for i = 1, n do
		if (i - 1) % 24 == 0 then
			local d = 20 + 230 * rng:NextNumber() ^ 0.7
			centre = EYE * Vector3.new(rng:NextNumber(-0.6, 0.6) * d, rng:NextNumber(-0.3, 0.3) * d, -d)
		end
		centres[i] = centre + Vector3.new(rng:NextNumber(-6, 6), rng:NextNumber(-2, 2), rng:NextNumber(-6, 6))
		phases[i] = rng:NextNumber(0, 2 * math.pi)
		radii[i] = rng:NextNumber(2, 5)
	end
	return centres, phases, radii
end

-- The same maths as the workers', on the main thread.
local function place(parts, cframes, centres, phases, radii, n, t)
	for i = 1, n do
		local a = phases[i] + t * 0.8
		local r = radii[i]
		local wander = Vector3.new(math.sin(t * 0.4 + i), 0.6 * math.sin(t * 0.5 + i), math.sin(t * 0.3 + i)) * 0.7
		local p = centres[i] + Vector3.new(r * math.cos(a), 0.3 * r * math.sin(2 * a), r * math.sin(a)) + wander
		local forward = Vector3.new(-math.sin(a), 0.6 * math.cos(2 * a), math.cos(a)).Unit
		local level = Vector3.yAxis - forward * forward.Y
		local up = if level.Magnitude > 1e-3 then level.Unit else Vector3.zAxis
		local right = forward:Cross(up)
		local yaw = 0.2 * math.sin(25 * t + i)
		local ca, sa = math.cos(yaw), math.sin(yaw)
		cframes[i] = CFrame.fromMatrix(p, right * ca - forward * sa, up)
	end
	workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end

local function pct(list, p)
	if #list == 0 then
		return nil
	end
	local s = table.clone(list)
	table.sort(s)
	return s[math.clamp(math.ceil(p * #s), 1, #s)]
end

local function stat(name)
	local ok, v = pcall(function()
		return Stats[name]
	end)
	return if ok then v else nil
end

-- Measures 4 s after 1.5 s, calling `each(t)` on PreRender (on the main thread) if given.
local function measure(each)
	local frames, scripts, draws = {}, {}, {}
	local measuring = false
	local last = os.clock()
	local conn = RunService.PreRender:Connect(function()
		local now = os.clock()
		local dt = now - last
		last = now
		local t0 = os.clock()
		if each then
			each(now)
		end
		if measuring then
			table.insert(frames, dt * 1000)
			table.insert(scripts, (os.clock() - t0) * 1000)
			local d = stat("SceneDrawcallCount")
			if d then
				table.insert(draws, d)
			end
		end
	end)
	task.wait(1.5)
	measuring = true
	task.wait(4)
	measuring = false
	conn:Disconnect()
	return {
		frames = #frames,
		frameP50 = pct(frames, 0.5),
		frameP95 = pct(frames, 0.95),
		frameP99 = pct(frames, 0.99),
		scriptP50 = pct(scripts, 0.5),
		drawCalls = pct(draws, 0.5),
	}
end

local results = { meshes = sardine ~= nil and barracuda ~= nil, variants = {} }
local function record(group, name, n, row)
	row.group, row.name, row.fish = group, name, n
	table.insert(results.variants, row)
	player:SetAttribute("BenchProgress", group .. ": " .. name)
end

local function makeFish(folder, template, n, centres, phases, radii)
	local parts = table.create(n)
	for i = 1, n do
		local p = template:Clone()
		p.Name = tostring(i)
		p:SetAttribute("C", centres[i])
		p:SetAttribute("P", phases[i])
		p:SetAttribute("R", radii[i])
		p.Parent = folder
		parts[i] = p
	end
	return parts
end

task.spawn(function()
	local ok, err = pcall(function()
		local template = sardine or Instance.new("Part")
		-- Parallel against serial.
		local folder = Instance.new("Folder")
		folder.Name = "ParallelFish"
		folder.Parent = workspace
		local run = 0
		for _, n in { 2000, 4000 } do
			local centres, phases, radii = layout(n)
			local parts = makeFish(folder, template, n, centres, phases, radii)
			local cframes = table.create(n, CFrame.identity)
			record("parallel", "serial, main thread", n, measure(function(t)
				place(parts, cframes, centres, phases, radii, n, t)
			end))
			for _, k in { 1, 2, 4, 8 } do
				run += 1
				player:SetAttribute("ParallelN", n)
				player:SetAttribute("ParallelK", k)
				player:SetAttribute("ParallelRun", run)
				task.wait(0.3)
				record("parallel", k .. " worker" .. (if k > 1 then "s" else ""), n, measure(nil))
			end
			run += 1
			player:SetAttribute("ParallelK", 0)
			player:SetAttribute("ParallelRun", run)
			task.wait(0.3)
			folder:ClearAllChildren()
		end

		-- Hidden pooled parts lying about, beside 450 moving fish.
		local moving = Instance.new("Folder")
		moving.Parent = workspace
		local centres, phases, radii = layout(450, 2)
		local fish = makeFish(moving, template, 450, centres, phases, radii)
		local cframes = table.create(450, CFrame.identity)
		for _, hiddenCount in { 0, 2000, 4000 } do
			local hidden = Instance.new("Folder")
			hidden.Parent = workspace
			for i = 1, hiddenCount do
				local p = template:Clone()
				p.Transparency = 1
				p.CFrame = EYE * CFrame.new((i % 40 - 20) * 3, (i // 40 % 10 - 5) * 3, -30 - i // 400 * 20)
				p.Parent = hidden
			end
			record("hidden", hiddenCount .. " hidden parts", 450, measure(function(t)
				place(fish, cframes, centres, phases, radii, 450, t)
			end))
			hidden:Destroy()
		end
		moving:Destroy()

		-- Shadows on big fish.
		local big = barracuda or template
		local shadowFolder = Instance.new("Folder")
		shadowFolder.Parent = workspace
		local c2, p2, r2 = layout(2000, 3)
		local bigFish = makeFish(shadowFolder, big, 2000, c2, p2, r2)
		local bigFrames = table.create(2000, CFrame.identity)
		for _, on in { false, true } do
			for _, p in bigFish do
				p.CastShadow = on
			end
			record("shadows", if on then "CastShadow on" else "CastShadow off", 2000, measure(function(t)
				place(bigFish, bigFrames, c2, p2, r2, 2000, t)
			end))
		end
		shadowFolder:Destroy()
		folder:Destroy()
	end)
	results.error = if ok then nil else tostring(err)
	results.done = true
	player:SetAttribute("BenchResult", HttpService:JSONEncode(results))
end)

return "started: meshes " .. tostring(results.meshes)
