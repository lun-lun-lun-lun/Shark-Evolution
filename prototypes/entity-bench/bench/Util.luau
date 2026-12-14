--!nocheck
--!native
-- Timing helpers for the entity benchmarks: run a function for a number of frames, then summarise the per-frame
-- times in microseconds (mean, p50, p95, p99, max), and print results as JSON lines the runner collects.

local HttpService = game:GetService("HttpService")

local Util = {}

-- Studio's script-timeout watchdog makes every loop iteration and call about 110 ns dearer once a script has run
-- 10 s without yielding (measured 2026-11-03 in RunScript: 8 ns a probe iteration before, 121 ns after; one
-- task.wait() resets it). So every measurement yields first if 4 s have passed since the last yield.
local lastYield = os.clock()
function Util.breathe()
	if os.clock() - lastYield > 4 then
		task.wait()
		lastYield = os.clock()
	end
end

-- Summary of samples (seconds) in microseconds.
function Util.summary(samples: { number })
	local sorted = table.clone(samples)
	table.sort(sorted)
	local n = #sorted
	local sum = 0
	for _, s in sorted do
		sum += s
	end
	local function pct(p)
		return sorted[math.clamp(math.ceil(p * n), 1, n)] * 1e6
	end
	return {
		n = n,
		mean = sum / n * 1e6,
		p50 = pct(0.5),
		p95 = pct(0.95),
		p99 = pct(0.99),
		max = sorted[n] * 1e6,
	}
end

-- Calls fn(k) for k = 1..frames after `warm` untimed calls, timing each; returns the summary.
function Util.frames(frames: number, warm: number, fn: (number) -> ())
	Util.breathe()
	for k = 1, warm do
		fn(-k)
	end
	local samples = table.create(frames, 0)
	for k = 1, frames do
		Util.breathe()
		local t0 = os.clock()
		fn(k)
		samples[k] = os.clock() - t0
	end
	return Util.summary(samples)
end

-- Time per call of fn() repeated `calls` times, in nanoseconds, best of `rounds`.
function Util.perCall(calls: number, rounds: number, fn: (number) -> ()): number
	local best = math.huge
	for _ = 1, rounds do
		Util.breathe()
		local t0 = os.clock()
		for i = 1, calls do
			fn(i)
		end
		best = math.min(best, os.clock() - t0)
	end
	return best / calls * 1e9
end

Util.results = {}

function Util.emit(group: string, name: string, data: { [string]: any })
	data.group = group
	data.name = name
	table.insert(Util.results, data)
	print("[BENCH] " .. HttpService:JSONEncode(data))
end

return Util
