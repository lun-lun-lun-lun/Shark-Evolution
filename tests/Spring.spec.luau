--!nocheck
-- Specs for the HUD's springs (wiki/systems/ui.md, Motion): they settle, turn round without a jump, keep a flick's
-- speed, and rubber-band.

local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check, near = Harness.test, Harness.check, Harness.near

local Spring = Loader.require("src/shared/Ui/Spring.luau")

local function run(s, seconds)
	for _ = 1, math.floor(seconds * 60) do
		Spring.step(s, 1 / 60)
	end
end

test("a critically damped spring settles on its target without overshoot", function()
	local s = Spring.new(0)
	Spring.to(s, 1, 0.3, 1)
	local most = 0
	for _ = 1, 120 do
		Spring.step(s, 1 / 60)
		most = math.max(most, s.x)
	end
	check(s.rest, "at rest after 2 s")
	near(s.x, 1, 1e-9, "on its target")
	check(most <= 1 + 1e-6, "no overshoot: " .. most)
end)

test("an underdamped spring overshoots a little and still settles", function()
	local s = Spring.new(0)
	Spring.to(s, 1, 0.42, 0.72)
	local most = 0
	for _ = 1, 180 do
		Spring.step(s, 1 / 60)
		most = math.max(most, s.x)
	end
	check(most > 1.01 and most < 1.1, "overshoot between 1% and 10%: " .. most)
	check(s.rest, "at rest after 3 s")
end)

test("turning round mid-flight carries on from where it is, at its speed", function()
	local s = Spring.new(0)
	Spring.to(s, 1, 0.42, 0.72)
	run(s, 0.12)
	local x, v = s.x, s.v
	Spring.to(s, 0, 0.3, 1)
	Spring.step(s, 1 / 60)
	check(math.abs(s.x - x) < 0.1, "no jump when turned round")
	check(v > 0 and s.x > x - 0.01, "keeps going the old way for a moment")
	run(s, 1.5)
	near(s.x, 0, 1e-9, "ends at the new target")
end)

test("a flick's projection follows Apple's deceleration", function()
	near(Spring.project(1000), 499, 1e-6, "1000 px/s coasts 499 px")
	near(Spring.project(0), 0, 1e-9, "no speed, no coast")
end)

test("rubber-banding never passes its limit", function()
	near(Spring.rubber(0, 60), 0, 1e-9, "no pull, no move")
	check(Spring.rubber(120, 60) < 40, "120 px of pull moves under 40")
	check(Spring.rubber(1e6, 60) < 60, "never past the limit")
end)
