--!nocheck
-- TagBench: puts N moving entities in front of a fixed camera, tags each one with one of several methods, and
-- measures frame time, the tags' own script time and memory. Runs in the Client datamodel during play. Commands
-- arrive as JSON in the LocalPlayer's BenchCmd attribute; results go back in BenchResult.

local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Stats = game:GetService("Stats")
local HttpService = game:GetService("HttpService")
local ContentProvider = game:GetService("ContentProvider")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

local SPECIES = HttpService:JSONDecode([[__SPECIES__]])
local LIFETIME = __LIFETIME__
local TEX = "rbxasset://textures/tagbench/"
local OFFSET = Vector3.new(0, 2.2, 0)
local CAM_CF = CFrame.lookAt(Vector3.new(0, 0, 0), Vector3.new(0, 0, -100))
local MEMORY_TAGS = { "Instances", "Gui", "GraphicsParticles", "GraphicsTexture", "GraphicsParts", "GraphicsMeshParts", "LuaHeap" }

for _, s in SPECIES do
	s.colour = Color3.fromRGB(s.rgb[1], s.rgb[2], s.rgb[3])
end

local ground = workspace:FindFirstChild("Ground")
if ground then
	ground.CFrame = CFrame.new(0, -3000, 0)
end
camera.CameraType = Enum.CameraType.Scriptable
camera.FieldOfView = 70
camera.CFrame = CAM_CF

do
	local preload = {}
	for _, s in SPECIES do
		local a = Instance.new("Decal")
		a.Texture = TEX .. s.key .. "_wide.png"
		local b = Instance.new("Decal")
		b.Texture = TEX .. s.key .. "_square.png"
		table.insert(preload, a)
		table.insert(preload, b)
	end
	pcall(function()
		ContentProvider:PreloadAsync(preload)
	end)
end

local root = Instance.new("Folder")
root.Name = "TagBench"
root.Parent = workspace
local gui = Instance.new("ScreenGui")
gui.Name = "TagBenchScreen"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local function hash(i, k)
	local x = bit32.bxor(i * 374761393, k * 668265263)
	x = bit32.bxor(x, bit32.rshift(x, 13))
	x = (x * 1274126177) % 4294967296
	x = bit32.bxor(x, bit32.rshift(x, 16))
	return x / 4294967296
end

-- State for the current setup.
local method = "none"
local count = 0
local entities = {}
local base = {}
local phase = {}
local rate = {}
local radius = 3
local speedScale = 1
local species = {}
local quads = {}
local screenLabels = {}
local moveParts = {}
local moveCFrames = {}
local emitters = {}

local function textLabel(parent, text, size, colour, y, height)
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.new(1, 0, 0, height)
	label.Position = UDim2.fromOffset(0, y)
	label.Font = Enum.Font.GothamBold
	label.Text = text
	label.TextSize = size
	label.TextColor3 = colour
	label.TextStrokeTransparency = 0.2
	label.TextStrokeColor3 = Color3.fromRGB(8, 14, 22)
	label.Parent = parent
	return label
end

local function twoLines(parent, s)
	textLabel(parent, s.odds, 13, s.colour, 0, 16)
	textLabel(parent, s.name, 19, Color3.new(1, 1, 1), 16, 24)
end

local function clear()
	root:ClearAllChildren()
	gui:ClearAllChildren()
	table.clear(entities)
	table.clear(base)
	table.clear(phase)
	table.clear(rate)
	table.clear(species)
	table.clear(quads)
	table.clear(screenLabels)
	table.clear(moveParts)
	table.clear(moveCFrames)
	table.clear(emitters)
	count = 0
	method = "none"
end

-- Entities fill the view between 30 and 240 studs away, each circling its own point.
local function setup(newMethod, n, opts)
	clear()
	method = newMethod
	count = n
	radius = opts.radius or 3
	speedScale = opts.speed or 1
	local tanHalf = math.tan(math.rad(35))
	local aspect = camera.ViewportSize.X / math.max(camera.ViewportSize.Y, 1)
	local near = opts.near or 30
	local far = opts.far or 240
	for i = 1, n do
		local s = SPECIES[1 + (i - 1) % #SPECIES]
		species[i] = s
		local d = near + (far - near) * hash(i, 3)
		local x = (hash(i, 1) * 2 - 1) * tanHalf * d * aspect * 0.85
		local y = (hash(i, 2) * 2 - 1) * tanHalf * d * 0.8
		base[i] = CAM_CF * Vector3.new(x, y, -d)
		phase[i] = hash(i, 4) * math.pi * 2
		rate[i] = 0.6 + hash(i, 5) * 0.8
		local part = Instance.new("Part")
		part.Size = Vector3.new(1.2, 1, 2.4)
		part.Anchored = true
		part.CanCollide = false
		part.CanTouch = false
		part.CanQuery = false
		part.CastShadow = false
		part.Material = Enum.Material.SmoothPlastic
		part.Color = s.colour
		part.CFrame = CFrame.new(base[i])
		part.Parent = root
		entities[i] = part
	end

	for i = 1, n do
		local s = species[i]
		local part = entities[i]
		if method == "bb_text" or method == "bb_image" then
			local bb = Instance.new("BillboardGui")
			bb.Size = UDim2.fromOffset(130, 42)
			bb.StudsOffsetWorldSpace = OFFSET
			bb.AlwaysOnTop = false
			bb.LightInfluence = 0
			bb.ResetOnSpawn = false
			if method == "bb_text" then
				twoLines(bb, s)
			else
				local image = Instance.new("ImageLabel")
				image.BackgroundTransparency = 1
				image.Size = UDim2.fromScale(1, 1)
				image.Image = TEX .. s.key .. "_wide.png"
				image.Parent = bb
			end
			bb.Adornee = part
			bb.Parent = part
		elseif method == "screen" then
			local frame = Instance.new("Frame")
			frame.BackgroundTransparency = 1
			frame.AnchorPoint = Vector2.new(0.5, 1)
			frame.Size = UDim2.fromOffset(130, 42)
			twoLines(frame, s)
			frame.Parent = gui
			screenLabels[i] = frame
		elseif method == "particle" or method == "particle_frozen" or method == "particle_rate" then
			local attachment = Instance.new("Attachment")
			attachment.Position = OFFSET
			attachment.Parent = part
			local e = Instance.new("ParticleEmitter")
			e.Texture = TEX .. s.key .. "_square.png"
			e.Size = NumberSequence.new(3.2)
			e.Transparency = NumberSequence.new(0)
			e.Color = ColorSequence.new(Color3.new(1, 1, 1))
			e.Speed = NumberRange.new(0)
			e.SpreadAngle = Vector2.zero
			e.Rotation = NumberRange.new(0)
			e.RotSpeed = NumberRange.new(0)
			e.Acceleration = Vector3.zero
			e.Drag = 0
			e.LightInfluence = 0
			e.LightEmission = 0
			e.ZOffset = 0.5
			e.Orientation = Enum.ParticleOrientation.FacingCamera
			e.LockedToPart = true
			if method == "particle_rate" then
				-- The usual way: a steady stream, a few alive at once, fading in and out.
				e.Lifetime = NumberRange.new(1)
				e.Rate = 2
				e.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 1),
					NumberSequenceKeypoint.new(0.2, 0),
					NumberSequenceKeypoint.new(0.8, 0),
					NumberSequenceKeypoint.new(1, 1),
				})
				e.Parent = attachment
			else
				e.Lifetime = NumberRange.new(LIFETIME)
				e.Rate = 0
				e.Parent = attachment
				e:Emit(1)
				if method == "particle_frozen" then
					e.TimeScale = 0
				end
			end
			emitters[i] = e
		elseif method == "quad_decal" or method == "quad_plain" then
			local q = Instance.new("Part")
			q.Size = Vector3.new(3.2, 1, 0.05)
			q.Anchored = true
			q.CanCollide = false
			q.CanTouch = false
			q.CanQuery = false
			q.CastShadow = false
			if method == "quad_decal" then
				q.Transparency = 1
				local decal = Instance.new("Decal")
				decal.Face = Enum.NormalId.Back
				decal.Texture = TEX .. s.key .. "_wide.png"
				decal.Parent = q
			else
				q.Material = Enum.Material.SmoothPlastic
				q.Color = s.colour
			end
			q.Parent = root
			quads[i] = q
		end
	end

	for i = 1, n do
		moveParts[i] = entities[i]
		moveCFrames[i] = CFrame.identity
	end
	if method == "quad_decal" or method == "quad_plain" then
		for i = 1, n do
			moveParts[n + i] = quads[i]
			moveCFrames[n + i] = CFrame.identity
		end
	end
end

-- Measurement.
local recording = false
local frameMs = {}
local tagMs = {}
local handlerMs = {}
local recordUntil = 0
local pending = nil

local function percentile(values, p)
	local n = #values
	if n == 0 then
		return -1
	end
	local sorted = table.clone(values)
	table.sort(sorted)
	return sorted[math.clamp(math.ceil(p * n), 1, n)]
end

local function mean(values)
	local n = #values
	if n == 0 then
		return -1
	end
	local sum = 0
	for _, v in values do
		sum += v
	end
	return sum / n
end

local function memory()
	local out = {}
	pcall(function()
		out.total = Stats:GetTotalMemoryUsageMb()
	end)
	for _, name in MEMORY_TAGS do
		pcall(function()
			out[name] = Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag[name])
		end)
	end
	return out
end

local function finish()
	recording = false
	local cmd = pending
	pending = nil
	local frames = #frameMs
	local total = 0
	for _, v in frameMs do
		total += v
	end
	local result = {
		seq = cmd.seq,
		method = method,
		n = count,
		frames = frames,
		fps = if total > 0 then frames / (total / 1000) else -1,
		ft_p50 = percentile(frameMs, 0.5),
		ft_p95 = percentile(frameMs, 0.95),
		ft_p99 = percentile(frameMs, 0.99),
		ft_mean = mean(frameMs),
		tag_p50 = percentile(tagMs, 0.5),
		tag_p95 = percentile(tagMs, 0.95),
		tag_mean = mean(tagMs),
		handler_p50 = percentile(handlerMs, 0.5),
		handler_p95 = percentile(handlerMs, 0.95),
		memory = memory(),
		viewport = { camera.ViewportSize.X, camera.ViewportSize.Y },
	}
	player:SetAttribute("BenchResult", HttpService:JSONEncode(result))
end

local clockStart = os.clock()
local function step(dt)
	local h0 = os.clock()
	camera.CFrame = CAM_CF
	local t = (os.clock() - clockStart) * speedScale
	local n = count
	for i = 1, n do
		local a = t * rate[i] + phase[i]
		local p = base[i] + Vector3.new(math.cos(a) * radius, math.sin(a * 2) * radius * 0.3, math.sin(a) * radius)
		moveCFrames[i] = CFrame.new(p) * CFrame.Angles(0, -a, 0)
	end
	local t0 = os.clock()
	if method == "quad_decal" or method == "quad_plain" then
		local turn = camera.CFrame.Rotation
		for i = 1, n do
			moveCFrames[n + i] = turn + (moveCFrames[i].Position + OFFSET)
		end
	end
	local t1 = os.clock()
	if n > 0 then
		workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	local t2 = os.clock()
	if method == "screen" then
		for i = 1, n do
			local label = screenLabels[i]
			local p, visible = camera:WorldToViewportPoint(moveCFrames[i].Position + OFFSET)
			if visible then
				label.Position = UDim2.fromOffset(p.X, p.Y)
				label.Visible = true
			else
				label.Visible = false
			end
		end
	end
	local t3 = os.clock()
	if recording then
		table.insert(frameMs, dt * 1000)
		-- The tags' own script time: facing the quads (their share of BulkMoveTo is counted in the handler), or
		-- placing the screen labels.
		table.insert(tagMs, ((t1 - t0) + (t3 - t2)) * 1000)
		table.insert(handlerMs, (t3 - h0) * 1000)
		if os.clock() >= recordUntil then
			finish()
		end
	end
end

RunService:BindToRenderStep("TagBench", Enum.RenderPriority.Last.Value + 1, step)

local function onCommand()
	local raw = player:GetAttribute("BenchCmd")
	if type(raw) ~= "string" or raw == "" then
		return
	end
	local cmd = HttpService:JSONDecode(raw)
	if cmd.op == "clear" then
		clear()
		player:SetAttribute("BenchResult", HttpService:JSONEncode({ seq = cmd.seq, ok = true }))
		return
	end
	setup(cmd.method, cmd.n, cmd)
	if cmd.op == "show" then
		player:SetAttribute("BenchResult", HttpService:JSONEncode({ seq = cmd.seq, ok = true }))
		return
	end
	-- measure: let it settle, then record.
	task.delay(cmd.warm or 1.5, function()
		table.clear(frameMs)
		table.clear(tagMs)
		table.clear(handlerMs)
		pending = cmd
		recordUntil = os.clock() + (cmd.seconds or 4)
		recording = true
	end)
end

player:GetAttributeChangedSignal("BenchCmd"):Connect(onCommand)
player:SetAttribute("BenchReady", true)
return "TagBench controller ready, viewport " .. tostring(camera.ViewportSize)
