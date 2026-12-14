--!nocheck
-- The live bench's server half (prototypes/entity-bench/live): the entity benchmarks on a real Roblox game server.
--
--   Phase 1, as the server starts: whether native code is on, single operations, the tier-B step, packet building,
--   predator turns and sorting, and Parallel Luau (plain maths and calm-school evaluation split over 1-8 Actors).
--   Phase 2, once the client says its own tests are done (so neither disturbs the other): the network (unreliable
--   packets at and over the size cap, a big reliable payload against the same in chunks, with a small event behind
--   each), predators against a seabed of parts, and the server's frame under a load of 2,000 reacting fish, 100
--   predators and 20 players' packets.
--
-- Results go to every client as JSON (BenchResults), and print with [LIVEBENCH] tags.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local SharedTableRegistry = game:GetService("SharedTableRegistry")
local Stats = game:GetService("Stats")

local Bench = ReplicatedStorage:WaitForChild("EntityBench")
local Util = require(Bench.Util)

-- The workers' results. Get, not set: a worker that starts first gets this same table by name, where a table made
-- here and set would replace the one it already holds (the first live run waited on every job for that).
local shared = SharedTableRegistry:GetSharedTable("LiveBench")

local remotes = Instance.new("Folder")
remotes.Name = "LiveBench"
remotes.Parent = ReplicatedStorage
local function remote(class, name)
	local r = Instance.new(class)
	r.Name = name
	r.Parent = remotes
	return r
end
local control = remote("RemoteEvent", "Control")
local resultsRemote = remote("RemoteEvent", "Results")
local unreliable = remote("UnreliableRemoteEvent", "Unreliable")
local reliable = remote("RemoteEvent", "Reliable")
local status = remote("StringValue", "Status")

local function say(text)
	status.Value = text
	print("[LIVEBENCH] " .. text)
end

local server = { studio = RunService:IsStudio(), placeVersion = game.PlaceVersion, jobId = game.JobId }
local phase1Done = false

-- ---------------------------------------------------------------------------------------------------------------
-- Phase 1

local actors = {}
for _, child in ServerScriptService:WaitForChild("ParallelServer"):GetChildren() do
	if child:IsA("Actor") then
		table.insert(actors, child)
	end
end
table.sort(actors, function(a, b)
	return a.Name < b.Name
end)

-- Sends `kind` work to the first k workers and waits for all of them; returns the wall time from the first start to
-- the last finish and the sum of each worker's own time (ms).
local runs = 0
local function parallel(kind, k, args)
	runs += 1
	local keys = {}
	local sent = os.clock()
	for w = 1, k do
		local key = kind .. runs .. ":" .. w
		keys[w] = key
		actors[w]:SendMessage(kind, key, table.unpack(args(w, k)))
	end
	local deadline = os.clock() + 15
	while os.clock() < deadline do
		task.wait()
		local done = true
		for _, key in keys do
			if shared[key .. ":f"] == nil then
				done = false
				break
			end
		end
		if done then
			break
		end
	end
	local first, last, sum = math.huge, -math.huge, 0
	for _, key in keys do
		local s, f = shared[key .. ":s"], shared[key .. ":f"]
		if s and f then
			first, last, sum = math.min(first, s), math.max(last, f), sum + (f - s)
		end
	end
	return (last - first) * 1000, sum * 1000, (os.clock() - sent) * 1000
end

local function phase1()
	say("phase 1: native check")
	local NativeCheck, PlainCheck = require(Bench.NativeCheck), require(Bench.PlainCheck)
	Util.emit("live-server", "native check", { nativeNs = NativeCheck.run(), plainNs = PlainCheck.run() })

	say("phase 1: single operations")
	require(Bench.Micro).run()

	say("phase 1: tier B")
	local TierB = require(Bench.TierB)
	for _, calm in { false, true } do
		for _, n in { 1000, 2000, 4000 } do
			local w = TierB.world(n, nil, calm)
			for _, layout in { "soa", "vec", "buf" } do
				local s = TierB[layout](w)
				local stepFn = TierB["step" .. layout:sub(1, 1):upper() .. layout:sub(2)]
				local step = 0
				local summary = Util.frames(if n >= 2000 then 20 else 40, 3, function()
					step += 1
					stepFn(s, if calm then 0 else 0.1, step)
				end)
				summary.fish, summary.layout, summary.calm = n, layout, calm
				summary.usPerFish = summary.p50 / n
				Util.emit("live-server", "tier-B step", summary)
			end
		end
	end

	say("phase 1: packets, turns, sorting, tier-B variants")
	local Experiments = require(Bench.Experiments)
	Experiments.interest()
	Experiments.small()
	Experiments.tierB()

	say("phase 1: Parallel Luau")
	local total = 24000000
	local t0 = os.clock()
	local sink = 0
	for i = 1, total do
		sink += math.sin(i * 0.001) * 0.5 + (i % 7) * 0.25
	end
	local serialMs = (os.clock() - t0) * 1000
	Util.emit("live-server", "parallel burn", { workers = 0, wallMs = serialMs, workMs = serialMs, speedup = 1 })
	for _, k in { 1, 2, 4, 8 } do
		if k <= #actors then
			local wall, work, waited = parallel("burn", k, function()
				return { total // k }
			end)
			Util.emit("live-server", "parallel burn", { workers = k, wallMs = wall, workMs = work, waitedMs = waited, speedup = serialMs / wall })
		end
	end
	-- Calm schools: every school of the stand-in bay evaluated for 30 frames.
	local Layout = require(Bench.Layout)
	local CalmSchool = require(ReplicatedStorage.Shared.Fish.CalmSchool)
	local schools = Layout.build()
	local pos, dir = table.create(32, Vector3.zero), table.create(32, Vector3.zero)
	Util.breathe()
	t0 = os.clock()
	for f = 1, 30 do
		for k = 1, #schools do
			CalmSchool.evaluate(schools[k], 1000 + f / 60, pos, dir)
		end
	end
	local schoolsSerial = (os.clock() - t0) * 1000
	Util.emit("live-server", "parallel schools", { workers = 0, wallMs = schoolsSerial, workMs = schoolsSerial, speedup = 1, schools = #schools })
	-- Each worker builds its own copy of the layout first; a warm-up run does that.
	parallel("schools", math.min(8, #actors), function()
		return { 1, 1, 1 }
	end)
	for _, k in { 1, 2, 4, 8 } do
		if k <= #actors then
			local per = math.ceil(#schools / k)
			local wall, work, waited = parallel("schools", k, function(w)
				return { (w - 1) * per + 1, w * per, 30 }
			end)
			Util.emit("live-server", "parallel schools", { workers = k, wallMs = wall, workMs = work, waitedMs = waited, speedup = schoolsSerial / wall })
		end
	end
	phase1Done = true
	say("phase 1 done (" .. #Util.results .. " results); waiting for the client")
	return sink
end

-- ---------------------------------------------------------------------------------------------------------------
-- Phase 2

local function randomBuffer(size, rng)
	local b = buffer.create(size)
	for o = 0, size - 4, 4 do
		buffer.writeu32(b, o, rng:NextInteger(0, 0xFFFFFFFF))
	end
	return b
end

local function network(player)
	say("phase 2: network")
	local rng = Random.new(5)
	server.pingMs = player:GetNetworkPing() * 1000
	-- Unreliable: incompressible packets (random bytes), each stamped with its config, sequence and server time.
	local configs = { { id = 1, size = 950, hz = 20, seconds = 8 }, { id = 2, size = 1000, hz = 10, seconds = 2 }, { id = 3, size = 1100, hz = 10, seconds = 2 } }
	for _, config in configs do
		local count = config.hz * config.seconds
		control:FireClient(player, "unreliable", config.id, config.size, config.hz, count)
		task.wait(0.5)
		for seq = 1, count do
			local b = randomBuffer(config.size, rng)
			buffer.writeu32(b, 0, config.id)
			buffer.writeu32(b, 4, seq)
			buffer.writef64(b, 8, workspace:GetServerTimeNow())
			unreliable:FireClient(player, b)
			task.wait(1 / config.hz)
		end
		task.wait(1)
	end
	-- Reliable: the stand-in bay's whole school payload in one event, then a small event straight behind it; then the
	-- same payload in the game's chunks (120 records, 0.25 s apart) with a small event behind the first.
	local Layout = require(Bench.Layout)
	local SchoolCodec = require(ReplicatedStorage.Shared.Fish.SchoolCodec)
	local _, _, info = Layout.build()
	local whole = randomBuffer(info.bytes, rng)
	reliable:FireClient(player, "whole", workspace:GetServerTimeNow(), whole)
	reliable:FireClient(player, "after whole", workspace:GetServerTimeNow())
	task.wait(4)
	local chunk = 120 * SchoolCodec.RECORD_SIZE
	local index = 0
	for from = 0, info.bytes - 1, chunk do
		index += 1
		local size = math.min(chunk, info.bytes - from)
		local part = buffer.create(size)
		buffer.copy(part, 0, whole, from, size)
		reliable:FireClient(player, "chunk " .. index, workspace:GetServerTimeNow(), part)
		if index == 1 then
			reliable:FireClient(player, "after chunk 1", workspace:GetServerTimeNow())
		end
		task.wait(0.25)
	end
	task.wait(4)
end

local function predators()
	say("phase 2: predators against a seabed")
	local Engine = require(Bench.Engine)
	local Predators = require(Bench.Predators)
	local field = Engine.seabed()
	Engine.queries(field)
	local sample = Engine.sampler(field)
	local envs = { rays = Predators.rays(field), field = Predators.fields(field, sample) }
	for _, n in { 20, 100, 400 } do
		for _, variant in { "rays", "rays, staggered", "field", "decide" } do
			local w = Predators.world(n, field.half, nil, variant ~= "rays")
			local env = if variant:sub(1, 4) == "rays" then envs.rays else envs.field
			local now = 0
			local summary = Util.frames(90, 10, function()
				now += 1 / 15
				Predators.step(w, 1 / 15, now, env, variant == "decide")
			end)
			summary.predators, summary.variant = n, variant
			Util.emit("live-server", "predators", summary)
		end
	end
	return field, envs
end

local function load(field, envs)
	say("phase 2: server frame under load")
	local TierB = require(Bench.TierB)
	local Predators = require(Bench.Predators)
	local Interest = require(Bench.Interest)
	local fish = TierB.soa(TierB.world(2000))
	local hunters = Predators.world(100, field.half, nil, true)
	local iw = Interest.world(2000)
	local is = Interest.state(iw)
	local dts, works = {}, {}
	local frame, step, now, tick = 0, 0, 0, 0
	local last = os.clock()
	local function heartbeat()
		local t = os.clock()
		table.insert(dts, (t - last) * 1000)
		last = t
		frame += 1
		local t0 = os.clock()
		-- 10 Hz tier B and packets, 15 Hz predators, on different frames.
		if frame % 6 == 0 then
			step += 1
			TierB.stepSoa(fish, 0.1, step)
		end
		if frame % 4 == 1 then
			now += 1 / 15
			Predators.step(hunters, 1 / 15, now, envs.field, true)
		end
		if frame % 6 == 3 then
			tick += 1
			Interest.move(iw, tick)
			Interest.naive(iw, is)
		end
		table.insert(works, (os.clock() - t0) * 1000)
	end
	-- 10 s idle first, then 10 s loaded.
	local idle = {}
	local conn = RunService.Heartbeat:Connect(function()
		local t = os.clock()
		table.insert(idle, (t - last) * 1000)
		last = t
	end)
	task.wait(10)
	conn:Disconnect()
	last = os.clock()
	conn = RunService.Heartbeat:Connect(heartbeat)
	task.wait(10)
	conn:Disconnect()
	local function pct(list, p)
		local s = table.clone(list)
		table.sort(s)
		return s[math.clamp(math.ceil(p * #s), 1, #s)]
	end
	Util.emit("live-server", "server frame", {
		state = "idle",
		frames = #idle,
		dtP50 = pct(idle, 0.5),
		dtP95 = pct(idle, 0.95),
		dtP99 = pct(idle, 0.99),
	})
	Util.emit("live-server", "server frame", {
		state = "2,000 tier-B fish at 10 Hz, 100 predators at 15 Hz, 20 players' packets at 10 Hz",
		frames = #dts,
		dtP50 = pct(dts, 0.5),
		dtP95 = pct(dts, 0.95),
		dtP99 = pct(dts, 0.99),
		workP50 = pct(works, 0.5),
		workP95 = pct(works, 0.95),
		workP99 = pct(works, 0.99),
		workMax = pct(works, 1),
	})
	local ok, heartbeatMs = pcall(function()
		return Stats.HeartbeatTimeMs
	end)
	server.statsHeartbeatMs = if ok then heartbeatMs else nil
	field.folder:Destroy()
end

local function phase2(player)
	local ok, err = pcall(function()
		network(player)
		local field, envs = predators()
		load(field, envs)
	end)
	if not ok then
		server.phase2Error = tostring(err)
	end
	server.results = Util.results
	local json = HttpService:JSONEncode(server)
	say("done: sending " .. #json .. " bytes of results")
	-- In pieces, in case one string is too long for a single event.
	local size = 40000
	local pieces = math.ceil(#json / size)
	for i = 1, pieces do
		resultsRemote:FireClient(player, i, pieces, json:sub((i - 1) * size + 1, i * size))
		task.wait(0.2)
	end
	say("done")
end

control.OnServerEvent:Connect(function(player, what)
	if what == "client done" then
		while not phase1Done do
			task.wait(1)
		end
		phase2(player)
	end
end)

task.wait(2)
local ok, err = pcall(phase1)
if not ok then
	server.phase1Error = tostring(err)
	phase1Done = true
	say("phase 1 failed: " .. tostring(err))
end
