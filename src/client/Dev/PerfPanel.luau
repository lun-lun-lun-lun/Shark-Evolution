--!strict
-- Spec: wiki/systems/testing-and-performance.md (The frame probe)
-- The frame probe's readout, on any device: with Workspace's PerfProbe attribute true, a small panel shows frames a
-- second, each system's share of a frame, memory by kind, what the network brings in, and what's drawn. Tapping it
-- folds it; "report" works out the percentiles and puts everything in a box to copy out (tap it, select all, copy),
-- which is how a phone's numbers get back to a PC. Without PerfProbe it doesn't start.
--
-- For playtests (tools/perf_playtest.py): the player's PerfCommand attribute takes "reset" (start measuring from now)
-- and "report" (anything after a "#" is ignored, so a nonce can repeat one); the report lands in the player's
-- PerfReport attribute as JSON, with PerfReportId counting them.

local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local UserInputService = game:GetService("UserInputService")

local Probe = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local PerfPanel = {}

local REFRESH = 1 -- seconds between the panel's refreshes
local SHOWN = 9 -- the costliest systems listed

local player = Players.LocalPlayer

-- What the game itself can count: set by the client's entry point (schools, fish drawn, sharks, carcasses).
PerfPanel.counts = nil :: (() -> { [string]: number })?

-- Network and memory are sampled each refresh and averaged over the measurement.
local samples = 0
local recvSum, sendSum, physRecvSum, physSendSum = 0, 0, 0, 0
local reports = 0

local function stat(name: string): number
	local ok, value = pcall(function(): any
		return (Stats :: any)[name]
	end)
	return if ok and type(value) == "number" then value else -1
end

-- Stats.MemoryTrackingEnabled and Stats.InstanceCount, each where the engine has it (nil where it hasn't).
local function tracking(): boolean?
	local ok, on = pcall(function()
		return (Stats :: any).MemoryTrackingEnabled
	end)
	return if ok and type(on) == "boolean" then on else nil
end

local function instanceCount(): number?
	local ok, n = pcall(function()
		return (Stats :: any).InstanceCount
	end)
	return if ok and type(n) == "number" then n else nil
end

local function memory(): { [string]: number }
	local out: { [string]: number } = {}
	for _, tag in Enum.DeveloperMemoryTag:GetEnumItems() do
		local ok, mb = pcall(Stats.GetMemoryUsageMbForTag, Stats, tag)
		if ok and mb >= 0.05 then
			out[tag.Name] = math.floor(mb * 10 + 0.5) / 10
		end
	end
	return out
end

local function round(v: number, places: number): number
	local k = 10 ^ places
	return math.floor(v * k + 0.5) / k
end

-- Whether --!native code runs natively here: a marked loop against the same loop unmarked would say, but a module
-- can't be both, so this times a loop the interpreter runs at a known pace against vector maths native code speeds up
-- most. Reported as the nanoseconds a step takes; compare with a PC's (native about 8, interpreted about 25).
local function loopStep(): number
	local t0 = os.clock()
	local x = 0
	for i = 1, 200000 do
		x += (i % 7) * 0.5
	end
	return (os.clock() - t0) / 200000 * 1e9 + x * 0
end

local function build(): string
	local report = Probe.report()
	local slots = {}
	for name, s in report.slots do
		slots[name] = { round(s.mean, 4), round(s.p50, 4), round(s.p95, 4), round(s.max, 3) }
	end
	local counters = {}
	for name, v in report.counters do
		counters[name] = round(v, 1)
	end
	local camera = workspace.CurrentCamera
	local viewport = if camera then camera.ViewportSize else Vector2.zero
	local n = math.max(samples, 1)
	local quality = "?"
	pcall(function()
		quality = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Name
	end)
	local counts = PerfPanel.counts
	-- What the quality levels start from and where they are (Quality, wiki/systems/rendering.md): the kind of screen
	-- and how the player plays, as Roblox tells a script, and the level now, why it started there, and whether
	-- memory holds it down.
	local displaySize, preferredInput = "?", "?"
	pcall(function()
		displaySize = (GuiService :: any).ViewportDisplaySize.Name
	end)
	pcall(function()
		preferredInput = (UserInputService :: any).PreferredInput.Name
	end)
	local out = {
		device = {
			touch = UserInputService.TouchEnabled,
			viewport = { math.floor(viewport.X), math.floor(viewport.Y) },
			quality = quality,
			displaySize = displaySize,
			preferredInput = preferredInput,
			studio = RunService:IsStudio(),
			loopStepNs = round(loopStep(), 1),
		},
		levels = {
			-- the level what holds memory is drawn at, and the pace everything else goes by (the same unless memory
			-- holds the level down)
			now = player:GetAttribute("QualityNow"),
			pace = player:GetAttribute("QualityPace"),
			start = player:GetAttribute("QualityStart"),
			memoryHeld = player:GetAttribute("QualityMemory"),
			memoryBlind = player:GetAttribute("QualityBlind"),
			held = player:GetAttribute("QualityLevel"),
			-- the kind of device memory's lines were set for, the lines, and a phone's or tablet's loop time
			device = player:GetAttribute("QualityDevice"),
		},
		-- The engine's own frame timings, which a script can read but which no source says are real on a phone: 0
		-- there means they aren't, and the levels can't tell a frame the graphics chip holds up from one the scripts do
		-- (wiki/decisions.md, D18).
		render = {
			frameTime = stat("FrameTime"),
			cpuFrameTime = stat("RenderCPUFrameTime"),
			gpuFrameTime = stat("RenderGPUFrameTime"),
		},
		frames = report.frames,
		seconds = round(report.seconds, 2),
		frameMs = {
			round(report.frame.mean, 3),
			round(report.frame.p50, 3),
			round(report.frame.p95, 3),
			round(report.frame.p99, 3),
			round(report.frame.max, 3),
		},
		scriptMs = {
			round(report.script.mean, 4),
			round(report.script.p50, 4),
			round(report.script.p95, 4),
			round(report.script.p99, 4),
			round(report.script.max, 3),
		},
		slots = slots, -- mean, p50, p95, max: ms a frame
		counters = counters, -- a second
		allocKbps = round(report.allocKbps, 1),
		heapKb = math.floor(report.heapKb),
		memoryMb = math.floor(Stats:GetTotalMemoryUsageMb()),
		memory = memory(),
		-- Whether this device reads its memory at all (false on most Android phones since 2025-12-04: every reading
		-- above is then 0, until the MicroProfiler is turned on in Roblox's settings and the app restarted), and how
		-- many instances the client holds, which it always can.
		memoryTracking = tracking(),
		instances = instanceCount(),
		net = {
			recvKbps = round(recvSum / n, 2),
			sendKbps = round(sendSum / n, 2),
			physRecvKbps = round(physRecvSum / n, 2),
			physSendKbps = round(physSendSum / n, 2),
		},
		drawn = {
			drawcalls = stat("SceneDrawcallCount"),
			triangles = stat("SceneTriangleCount"),
			shadowDrawcalls = stat("ShadowsDrawcallCount"),
			ui2dDrawcalls = stat("UI2DDrawcallCount"),
			ui2dTriangles = stat("UI2DTriangleCount"),
			ui3dDrawcalls = stat("UI3DDrawcallCount"),
			instances = stat("InstanceCount"),
			primitives = stat("PrimitivesCount"),
			moving = stat("MovingPrimitivesCount"),
		},
		game = if counts then counts() else {},
		server = workspace:GetAttribute("PerfServer"),
	}
	return HttpService:JSONEncode(out)
end

local function resetAll()
	Probe.reset()
	samples, recvSum, sendSum, physRecvSum, physSendSum = 0, 0, 0, 0, 0
end

function PerfPanel.start()
	if not Probe.on then
		return
	end

	-- What our own remotes bring in: bytes and packets, by remote.
	task.spawn(function()
		local reliable = ReplicatedStorage:WaitForChild("SHARK_BLINK_RELIABLE_REMOTE", 30)
		if reliable and reliable:IsA("RemoteEvent") then
			reliable.OnClientEvent:Connect(function(payload: unknown)
				if typeof(payload) == "buffer" then
					Probe.count("recvBlinkBytes", buffer.len(payload))
					Probe.count("recvBlinkPackets", 1)
				end
			end)
		end
		local remotes = ReplicatedStorage:WaitForChild("Remotes", 30)
		local hunters = remotes and remotes:WaitForChild("Hunters", 30)
		if hunters and hunters:IsA("UnreliableRemoteEvent") then
			hunters.OnClientEvent:Connect(function(payload: unknown)
				if typeof(payload) == "buffer" then
					Probe.count("recvHunterBytes", buffer.len(payload))
					Probe.count("recvHunterPackets", 1)
				end
			end)
		end
	end)

	local gui = Instance.new("ScreenGui")
	gui.Name = "PerfPanel"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 50
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	gui.Parent = player:WaitForChild("PlayerGui")

	local panel = Instance.new("TextButton")
	panel.Name = "Panel"
	panel.AutoButtonColor = false
	panel.Text = ""
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel.Position = UDim2.new(0.5, 0, 0, 74)
	panel.Size = UDim2.fromOffset(330, 0)
	panel.AutomaticSize = Enum.AutomaticSize.Y
	panel.BackgroundColor3 = Color3.fromRGB(8, 18, 28)
	panel.BackgroundTransparency = 0.25
	panel.BorderSizePixel = 0
	panel.Parent = gui
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 6), UDim.new(0, 6)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 4), UDim.new(0, 4)
	pad.Parent = panel
	local label = Instance.new("TextLabel")
	label.Name = "Text"
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 0)
	label.AutomaticSize = Enum.AutomaticSize.Y
	label.Font = Enum.Font.Code
	label.TextSize = 11
	label.TextColor3 = Color3.fromRGB(210, 240, 255)
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextYAlignment = Enum.TextYAlignment.Top
	label.TextWrapped = true
	label.Text = "perf: starting"
	label.Parent = panel

	local reportButton = Instance.new("TextButton")
	reportButton.Name = "Report"
	reportButton.AnchorPoint = Vector2.new(1, 0)
	reportButton.Position = UDim2.fromScale(1, 0)
	reportButton.Size = UDim2.fromOffset(54, 18)
	reportButton.BackgroundColor3 = Color3.fromRGB(40, 90, 130)
	reportButton.BorderSizePixel = 0
	reportButton.Font = Enum.Font.Code
	reportButton.TextSize = 11
	reportButton.TextColor3 = Color3.new(1, 1, 1)
	reportButton.Text = "report"
	reportButton.Parent = panel

	local box = Instance.new("TextBox")
	box.Name = "Copy"
	box.AnchorPoint = Vector2.new(0.5, 0)
	box.Position = UDim2.new(0.5, 0, 0, 200)
	box.Size = UDim2.fromOffset(330, 90)
	box.BackgroundColor3 = Color3.fromRGB(20, 30, 40)
	box.BorderSizePixel = 0
	box.TextColor3 = Color3.fromRGB(200, 230, 255)
	box.TextXAlignment = Enum.TextXAlignment.Left
	box.TextYAlignment = Enum.TextYAlignment.Top
	box.TextWrapped = true
	box.ClearTextOnFocus = false
	box.MultiLine = true
	box.TextSize = 9
	box.Font = Enum.Font.Code
	box.Text = ""
	box.Visible = false
	box.Parent = gui

	local folded = false
	panel.Activated:Connect(function()
		folded = not folded
		box.Visible = false
	end)

	local function report(): string
		local json = build()
		reports += 1
		player:SetAttribute("PerfReport", json)
		player:SetAttribute("PerfReportId", reports)
		return json
	end
	reportButton.Activated:Connect(function()
		box.Text = report()
		box.Visible = true
		resetAll()
	end)
	player:GetAttributeChangedSignal("PerfCommand"):Connect(function()
		local command = player:GetAttribute("PerfCommand")
		local word = string.match(if type(command) == "string" then command else "", "^(%a+)")
		if word == "reset" then
			resetAll()
		elseif word == "report" then
			report()
		elseif word == "fold" then
			folded = true
		end
	end)

	local live: { [string]: number } = {}
	local names: { string } = {}
	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt: number)
		elapsed += dt
		if elapsed < REFRESH then
			return
		end
		elapsed = 0
		samples += 1
		local recv, send = stat("DataReceiveKbps"), stat("DataSendKbps")
		local physRecv, physSend = stat("PhysicsReceiveKbps"), stat("PhysicsSendKbps")
		recvSum += recv
		sendSum += send
		physRecvSum += physRecv
		physSendSum += physSend
		local fps, mean, worst, script, alloc = Probe.live(live)
		if folded then
			label.Text = string.format("%.0f fps  script %.2f ms", fps, script)
			reportButton.Visible = false
			return
		end
		reportButton.Visible = true
		table.clear(names)
		for name in live do
			table.insert(names, name)
		end
		table.sort(names, function(a: string, b: string): boolean
			return live[a] > live[b]
		end)
		local parts = {}
		for i = 1, math.min(SHOWN, #names) do
			parts[i] = string.format("%s %.2f", names[i], live[names[i]])
		end
		local inset = GuiService:GetGuiInset()
		panel.Position = UDim2.new(0.5, 0, 0, 74 - inset.Y)
		label.Text = string.format(
			"%.0f fps  %.1f ms (worst %.1f)  script %.2f ms\n%s\nmem %.0f MB  lua %.1f  alloc %.0f KB/s\nrecv %.1f send %.1f KB/s (physics %.1f)\ndraws %d  tris %dk  parts %d moving %d\n%s",
			fps,
			mean,
			worst,
			script,
			table.concat(parts, "  "),
			Stats:GetTotalMemoryUsageMb(),
			gcinfo() / 1024,
			alloc,
			recv,
			send,
			physRecv,
			stat("SceneDrawcallCount"),
			stat("SceneTriangleCount") / 1000,
			stat("PrimitivesCount"),
			stat("MovingPrimitivesCount"),
			tostring(workspace:GetAttribute("PerfServerLine") or "")
		)
	end)
end

return PerfPanel
