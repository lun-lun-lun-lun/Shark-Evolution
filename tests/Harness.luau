--!nocheck
-- A tiny test harness for the Lune specs: test() runs a case and records its failures, report() prints the tally.

local Harness = {}

local passed = 0
local failed = 0
local current = ""
local caseFailed = false

local function fail(message: string)
	if not caseFailed then
		print("FAIL " .. current)
	end
	caseFailed = true
	print("     " .. message)
end

function Harness.test(name: string, body: () -> ())
	current = name
	caseFailed = false
	local ok, err = pcall(body)
	if not ok then
		fail("error: " .. tostring(err))
	end
	if caseFailed then
		failed += 1
	else
		passed += 1
		print("ok   " .. name)
	end
end

function Harness.check(condition: boolean, message: string)
	if not condition then
		fail(message)
	end
end

function Harness.near(actual: number, expected: number, tolerance: number, label: string)
	if not (math.abs(actual - expected) <= tolerance) then
		fail(string.format("%s: got %.5f, expected %.5f ± %.5f", label, actual, expected, tolerance))
	end
end

function Harness.report(): number
	print(string.format("\n%d passed, %d failed", passed, failed))
	return if failed > 0 then 1 else 0
end

return Harness
