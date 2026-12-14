--!nocheck
-- The live bench's client half (prototypes/entity-bench/live): the entity benchmarks in a real Roblox client, then
-- the server's network tests, then everything shown as JSON in a text box to copy out (click it, Ctrl+A, Ctrl+C).
--
--   whether native code is on; single operations; the shipped client frame against the code before the optimization
--   pass, and the other client experiments (Experiments.client, cframes, parts, small); real fish meshes moving and
--   still (render/controller.luau); Parallel Luau, hidden parts and shadows (render/experiments.luau); then the
--   server's unreliable and reliable packets, timed on arrival.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local player = Players.LocalPlayer
local Bench = ReplicatedStorage:WaitForChild("EntityBench")
local Util = require(Bench.Util)
local remotes = ReplicatedStorage:WaitForChild("LiveBench")

-- What's shown: a status line and the results box.
local gui = Instance.new("ScreenGui")
gui.Name = "LiveBench"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
local statusLabel = Instance.new("TextLabel")
statusLabel.Size = UDim2.new(1, 0, 0, 36)
statusLabel.BackgroundColor3 = Color3.fromRGB(10, 20, 30)
statusLabel.TextColor3 = Color3.new(1, 1, 1)
statusLabel.TextScaled = true
statusLabel.Font = Enum.Font.Code
statusLabel.Text = "Live bench: starting"
statusLabel.Parent = gui
local box = Instance.new("TextBox")
box.Name = "Results"
box.Position = UDim2.new(0, 0, 0, 36)
box.Size = UDim2.new(1, 0, 0, 120)
box.BackgroundColor3 = Color3.fromRGB(20, 30, 40)
box.TextColor3 = Color3.fromRGB(200, 230, 255)
box.TextXAlignment = Enum.TextXAlignment.Left
box.TextYAlignment = Enum.TextYAlignment.Top
box.TextWrapped = true
box.ClearTextOnFocus = false
box.MultiLine = true
box.TextSize = 10
box.Font = Enum.Font.Code
box.Text = ""
box.Parent = gui
gui.Parent = player:WaitForChild("PlayerGui")

local serverStatus = remotes:WaitForChild("Status")
local function say(text)
	statusLabel.Text = "Live bench: " .. text .. "   |   server: " .. serverStatus.Value
	print("[LIVEBENCH] " .. text)
end
serverStatus.Changed:Connect(function()
	statusLabel.Text = statusLabel.Text:gsub("|   server: .*$", "|   server: " .. serverStatus.Value)
end)

local viewport = workspace.CurrentCamera.ViewportSize
local okQuality, quality = pcall(function()
	return UserSettings().GameSettings.SavedQualityLevel.Value
end)
local client = {
	native = nil,
	viewport = { viewport.X, viewport.Y },
	qualityLevel = if okQuality then quality else nil,
}

-- ---------------------------------------------------------------------------------------------------------------
-- The network tests: the server says what's coming on Control, and packets arrive on Unreliable and Reliable.

local network = { unreliable = {}, reliable = {} }
local expected = {}
remotes.Control.OnClientEvent:Connect(function(what, id, size, hz, count)
	if what == "unreliable" then
		expected[id] = { size = size, hz = hz, count = count, seen = {}, offsets = {}, received = 0, outOfOrder = 0, last = 0 }
	end
end)
remotes.Unreliable.OnClientEvent:Connect(function(b)
	local now = workspace:GetServerTimeNow()
	local id, seq, sent = buffer.readu32(b, 0), buffer.readu32(b, 4), buffer.readf64(b, 8)
	local e = expected[id]
	if not e then
		return
	end
	e.received += 1
	if seq < e.last then
		e.outOfOrder += 1
	end
	e.last = math.max(e.last, seq)
	e.seen[seq] = true
	table.insert(e.offsets, (now - sent) * 1000)
	e.bytes = buffer.len(b)
end)
remotes.Reliable.OnClientEvent:Connect(function(what, sent, payload)
	table.insert(network.reliable, {
		what = what,
		arrivedMs = (workspace:GetServerTimeNow() - sent) * 1000,
		bytes = if payload then buffer.len(payload) else 0,
	})
end)

local serverPieces, serverJson = {}, nil
remotes.Results.OnClientEvent:Connect(function(i, n, piece)
	serverPieces[i] = piece
	local count = 0
	for _ in serverPieces do
		count += 1
	end
	if count == n then
		serverJson = table.concat(serverPieces)
	end
end)

-- ---------------------------------------------------------------------------------------------------------------

local function runController(module)
	player:SetAttribute("BenchResult", nil)
	player:SetAttribute("BenchProgress", nil)
	pcall(function()
		RunService:UnbindFromRenderStep("BenchCamera")
	end)
	local started = require(module)
	say(module.Name .. ": " .. tostring(started))
	local deadline = os.clock() + 600
	while os.clock() < deadline do
		task.wait(1)
		local progress = player:GetAttribute("BenchProgress")
		if progress then
			say(module.Name .. ": " .. tostring(progress))
		end
		local text = player:GetAttribute("BenchResult")
		if text then
			local ok, data = pcall(HttpService.JSONDecode, HttpService, text)
			if ok and data.done then
				return data
			end
		end
	end
	return { error = "timed out" }
end

local function run()
	task.wait(5)
	say("native check")
	local NativeCheck, PlainCheck = require(Bench.NativeCheck), require(Bench.PlainCheck)
	local nativeNs, plainNs = NativeCheck.run(), PlainCheck.run()
	client.native = { nativeNs = nativeNs, plainNs = plainNs }
	say("single operations")
	require(Bench.Micro).run()
	local Experiments = require(Bench.Experiments)
	for _, name in { "client", "cframes", "parts", "small" } do
		say("experiments: " .. name)
		local ok, err = pcall(Experiments[name])
		if not ok then
			client["error_" .. name] = tostring(err)
		end
	end
	local camera = workspace.CurrentCamera
	client.render = runController(Bench.Render.controller)
	client.renderExperiments = runController(Bench.Render.experiments)
	pcall(function()
		RunService:UnbindFromRenderStep("BenchCamera")
	end)
	camera.CameraType = Enum.CameraType.Custom
	client.results = Util.results
	client.pingMs = player:GetNetworkPing() * 1000
	local ok, memory = pcall(function()
		return Stats:GetTotalMemoryUsageMb()
	end)
	client.memoryMb = if ok then memory else nil

	say("network (the server's turn)")
	remotes.Control:FireServer("client done")
	local deadline = os.clock() + 400
	while not serverJson and os.clock() < deadline do
		task.wait(1)
		say("waiting for the server")
	end
	for id, e in expected do
		local unique = 0
		for _ in e.seen do
			unique += 1
		end
		table.sort(e.offsets)
		local function pct(p)
			return if #e.offsets > 0 then e.offsets[math.clamp(math.ceil(p * #e.offsets), 1, #e.offsets)] else nil
		end
		network.unreliable[tostring(id)] = {
			size = e.size,
			hz = e.hz,
			sent = e.count,
			received = e.received,
			unique = unique,
			lost = e.count - unique,
			outOfOrder = e.outOfOrder,
			bytesSeen = e.bytes,
			oneWayMsP50 = pct(0.5),
			oneWayMsP95 = pct(0.95),
			oneWayMsMax = pct(1),
		}
	end
	local all = { client = client, network = network, server = serverJson and HttpService:JSONDecode(serverJson) or "no server results" }
	local json = HttpService:JSONEncode(all)
	box.Text = json
	box.Size = UDim2.new(1, 0, 1, -36)
	say("DONE (" .. #json .. " chars): click the box, Ctrl+A, Ctrl+C")
end

local ok, err = pcall(run)
if not ok then
	say("failed: " .. tostring(err))
	box.Text = HttpService:JSONEncode({ error = tostring(err), client = client, results = Util.results })
end
