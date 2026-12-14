--!nocheck
-- An honest shark on a bad connection against the server's speed check (wiki/systems/shark-movement.md, Server checks).
--
-- The client swims a straight line, the worst case for distance, at cruise, boost and dash speeds. It sends its position
-- at 20 Hz and hears the server after a one-way delay with jitter. Packets can be lost, and an outage stops everything
-- both ways until it ends. The server checks at CHECK_INTERVAL, and on a move reads its own write until the next packet
-- arrives. A reset comes every minute, far more often than a player presses one. A pull-back reaches the client like any
-- other move, and restarts it from there. The connections are assumptions, not traces from real phones.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local test, check = Harness.test, Harness.check

local SpeedBudget = Loader.require("src/shared/Movement/SpeedBudget.luau")
local SwimStep = Loader.require("src/shared/Movement/SwimStep.luau")
local C = Loader.require("src/shared/Movement/MovementConfig.luau")

local MINUTES = 30
local STEP = 0.05
local top = SwimStep.stats(C.REFERENCE_LENGTH).maxSpeed

-- Distance swum by each STEP of time: dash, then boost, then cruise, every 20 s.
local swum = { 0 }
for i = 1, math.floor((MINUTES * 60 + 60) / STEP) do
	local c = (i * STEP) % 20
	swum[i + 1] = swum[i] + (if c < 1.2 then top elseif c < 8 then 0.7 * top else 0.38 * top) * STEP
end
local function dist(t)
	return swum[math.clamp(math.floor(t / STEP) + 1, 1, #swum)]
end

-- Returns how many times the shark was pulled back in the run, and how many episodes those made (3 s apart).
local function simulate(net, seed)
	math.randomseed(seed)
	local duration = MINUTES * 60

	local outages = {}
	local at = 20
	while at < duration do
		local length = net.stallMin + math.random() * (net.stallMax - net.stallMin)
		table.insert(outages, { at, at + length })
		at += length - math.log(1 - math.random()) * 60
	end
	local function arrive(t)
		for _, outage in outages do
			if t >= outage[1] and t < outage[2] then
				return outage[2] + math.random() * 0.1
			end
		end
		return t
	end
	local function oneWay()
		return net.trip / 2 + math.random() * net.jitter
	end

	local packets = {}
	local tau = 0
	while tau < duration do
		tau += STEP
		if math.random() >= net.loss then
			table.insert(packets, { tau = tau, at = arrive(tau + oneWay()) })
		end
	end
	table.sort(packets, function(a, b)
		return a.at < b.at
	end)

	-- The client's moves, each from when it heard. What it sent at t came from the latest it had heard by t.
	local heard = { { at = 0, to = 0 } }
	local function clientAt(t)
		local best = heard[1]
		for _, move in heard do
			if move.at <= t and move.at >= best.at then
				best = move
			end
		end
		return Vector3.new(best.to + dist(t) - dist(best.at), 0, 0)
	end
	local function send(to, t)
		table.insert(heard, { at = arrive(t + oneWay()), to = to })
		if #heard > 40 then
			table.remove(heard, 2)
		end
	end

	local b = SpeedBudget.new(Vector3.zero, top * C.CHECK_SPEED_SLACK, C.CHECK_BURST_SECONDS)
	local shown = Vector3.zero
	local newest, nextPacket = 0, 1
	local pulls, episodes, lastPull = 0, 0, -math.huge
	local nextReset = 60
	local t = 0
	while t < duration do
		t += C.CHECK_INTERVAL
		local fresh = false
		while nextPacket <= #packets and packets[nextPacket].at <= t do
			if packets[nextPacket].tau > newest then
				newest = packets[nextPacket].tau
				fresh = true
			end
			nextPacket += 1
		end
		if fresh then
			shown = clientAt(newest)
		end
		if t >= nextReset then
			nextReset += 60
			local to = t * 500 + 50000
			SpeedBudget.teleport(b, Vector3.new(to, 0, 0), t, C.TELEPORT_GRACE)
			send(to, t)
			shown = Vector3.new(to, 0, 0)
		elseif not SpeedBudget.check(b, shown, Vector3.zero, C.CHECK_INTERVAL, t) then
			pulls += 1
			if t - lastPull > 3 then
				episodes += 1
			end
			lastPull = t
			SpeedBudget.teleport(b, b.lastValid, t, C.TELEPORT_GRACE)
			send(b.lastValid.X, t)
			shown = b.lastValid
		end
	end
	return pulls, episodes
end

local function connection(name, net, allowed)
	test("an honest shark on " .. name .. " is pulled back at most " .. allowed .. " times in half an hour", function()
		for seed = 1, 3 do
			local pulls = simulate(net, seed)
			check(pulls <= allowed, "pulled back " .. pulls .. " times, seed " .. seed)
		end
	end)
end

-- The project's target: 150-300 ms round trip, jitter, packet loss.
connection("the target connection", { trip = 0.3, jitter = 0.09, loss = 0.01, stallMin = 0, stallMax = 0 }, 0)
connection(
	"a connection with 0.5-2 s outages",
	{ trip = 0.3, jitter = 0.15, loss = 0.03, stallMin = 0.5, stallMax = 2 },
	0
)
connection(
	"a 600 ms trip with 1-4 s outages",
	{ trip = 0.6, jitter = 0.25, loss = 0.05, stallMin = 1, stallMax = 4 },
	0
)
connection("a 1 s trip with 2-8 s outages", { trip = 1, jitter = 0.4, loss = 0.1, stallMin = 2, stallMax = 8 }, 1)
