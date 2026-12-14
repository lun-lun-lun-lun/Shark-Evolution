--!strict
-- Spec: wiki/systems/testing-and-performance.md (The frame probe)
-- The server's half of the frame probe's readout. With Workspace's PerfProbe attribute true it publishes what the
-- server's frames cost: a line for the clients' panels every LINE_EVERY seconds (Workspace's PerfServerLine), and the
-- whole report as JSON whenever it's asked for, in ServerStorage.PerfQuery's Answer attribute. Set that instance's Ask
-- attribute to "reset" or "report" (anything after a "#" is ignored, so a nonce can repeat one): tools/perf_playtest.py
-- does, from Studio's server. The newest report also goes to Workspace's PerfServer attribute, so a phone's panel can
-- copy it out with its own.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Stats = game:GetService("Stats")

local Probe = require(ReplicatedStorage.Shared.Perf.Probe)

local PerfReport = {}

local LINE_EVERY = 5
local FULL_EVERY = 30 -- seconds between the reports published to clients

local sent, received, samples = 0, 0, 0

local function round(v: number, places: number): number
	local k = 10 ^ places
	return math.floor(v * k + 0.5) / k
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
	local n = math.max(samples, 1)
	return HttpService:JSONEncode({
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
		slots = slots,
		counters = counters,
		allocKbps = round(report.allocKbps, 1),
		heapKb = math.floor(report.heapKb),
		memoryMb = math.floor(Stats:GetTotalMemoryUsageMb()),
		sendKbps = round(sent / n, 2),
		recvKbps = round(received / n, 2),
		players = #Players:GetPlayers(),
		instances = Stats.InstanceCount,
	})
end

local function reset()
	Probe.reset()
	sent, received, samples = 0, 0, 0
end

function PerfReport.start()
	if not Probe.on then
		return
	end
	local query = Instance.new("Folder")
	query.Name = "PerfQuery"
	query.Parent = ServerStorage
	local answers = 0
	query:GetAttributeChangedSignal("Ask"):Connect(function()
		local ask = query:GetAttribute("Ask")
		local word = string.match(if type(ask) == "string" then ask else "", "^(%a+)")
		if word == "reset" then
			reset()
		elseif word == "report" then
			answers += 1
			query:SetAttribute("Answer", build())
			query:SetAttribute("AnswerId", answers)
		end
	end)

	local live: { [string]: number } = {}
	local lineAt, fullAt, sampleAt = 0, 0, 0
	RunService.Heartbeat:Connect(function(dt: number)
		sampleAt += dt
		lineAt += dt
		fullAt += dt
		if sampleAt >= 1 then
			sampleAt = 0
			samples += 1
			sent += Stats.DataSendKbps
			received += Stats.DataReceiveKbps
		end
		if lineAt >= LINE_EVERY then
			lineAt = 0
			local fps, mean, worst, script = Probe.live(live)
			workspace:SetAttribute(
				"PerfServerLine",
				string.format(
					"server %.0f fps  %.1f ms (worst %.1f)  script %.2f ms  send %.1f KB/s",
					fps,
					mean,
					worst,
					script,
					Stats.DataSendKbps
				)
			)
		end
		-- Live servers only: in Studio the playtest asks, and a report sent to clients would count in what they receive.
		if fullAt >= FULL_EVERY and not RunService:IsStudio() then
			fullAt = 0
			workspace:SetAttribute("PerfServer", build())
		end
	end)
end

return PerfReport
