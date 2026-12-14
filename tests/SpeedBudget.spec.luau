--!nocheck
-- Specs for the server's speed check (wiki/systems/shark-movement.md, Server checks).

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local Vector2 = roblox.Vector2
local CFrame = roblox.CFrame
local test, check = Harness.test, Harness.check

local SpeedBudget = Loader.require("src/shared/Movement/SpeedBudget.luau")
local SwimStep = Loader.require("src/shared/Movement/SwimStep.luau")
local C = Loader.require("src/shared/Movement/MovementConfig.luau")

local stats = SwimStep.stats(C.REFERENCE_LENGTH)
local DT = 1 / 60

local function budgetAt(position)
	return SpeedBudget.new(position, stats.maxSpeed * C.CHECK_SPEED_SLACK, C.CHECK_BURST_SECONDS)
end

test("accepts a shark held at top speed", function()
	local b = budgetAt(Vector3.zero)
	local ok = true
	for i = 1, 100 do
		local p = Vector3.new(stats.maxSpeed * C.CHECK_INTERVAL * i, 0, 0)
		ok = ok and SpeedBudget.check(b, p, Vector3.zero, C.CHECK_INTERVAL, i * C.CHECK_INTERVAL)
	end
	check(ok, "flagged a legal swim")
end)

test("accepts a real dash, boost and leap from the swim step", function()
	local surface = SwimStep.surfaceY(0, 0, 0)
	local a = SwimStep.newState(CFrame.new(0, surface - 4, 0) * CFrame.Angles(math.rad(40), 0, 0))
	local nextState = SwimStep.newState(CFrame.new())
	local b = budgetAt(a.position)
	local ok, leapt = true, false
	local t = 0
	for frame = 1, 600 do
		local input = {
			move = Vector2.new(0, if frame < 200 then 0 else -1),
			aimLook = Vector3.new(0, 0.6, -0.8),
			aimRight = Vector3.new(1, 0, 0),
			boost = frame > 5,
			time = t,
		}
		SwimStep.step(a, input, stats, DT, nextState)
		a, nextState = nextState, a
		t += DT
		leapt = leapt or a.airborne
		if frame % 6 == 0 then
			ok = ok and SpeedBudget.check(b, a.position, a.velocity, C.CHECK_INTERVAL, t)
		end
	end
	check(leapt, "the swim never left the water")
	check(ok, "flagged a legal swim")
end)

test("accepts a second of positions that arrive all at once", function()
	local b = budgetAt(Vector3.zero)
	local ok = true
	for i = 1, 10 do
		ok = ok and SpeedBudget.check(b, Vector3.zero, Vector3.zero, C.CHECK_INTERVAL, i * C.CHECK_INTERVAL)
	end
	ok = ok and SpeedBudget.check(b, Vector3.new(stats.maxSpeed, 0, 0), Vector3.zero, C.CHECK_INTERVAL, 1.1)
	check(ok, "flagged a late burst")
end)

test("flags a teleport and keeps the last good position", function()
	local b = budgetAt(Vector3.zero)
	SpeedBudget.check(b, Vector3.new(1, 0, 0), Vector3.zero, C.CHECK_INTERVAL, 0.1)
	local ok = SpeedBudget.check(b, Vector3.new(5000, 0, 0), Vector3.zero, C.CHECK_INTERVAL, 0.2)
	check(not ok, "missed a 5,000-stud jump")
	check(b.lastValid == Vector3.new(1, 0, 0), "lost the last good position")
end)

test("a grown shark's budget lets it swim at its new speed, and a shrunk one's comes down", function()
	local b = budgetAt(Vector3.zero)
	local grown = SwimStep.stats(3 * C.REFERENCE_LENGTH, C.REFERENCE_LENGTH)
	check(grown.maxSpeed > stats.maxSpeed, "a grown shark's top speed is higher")
	SpeedBudget.setMaxSpeed(b, grown.maxSpeed * C.CHECK_SPEED_SLACK, C.CHECK_BURST_SECONDS)
	local ok = true
	-- Far past the old budget, for longer than its burst, at the new top speed.
	for i = 1, 60 do
		local p = Vector3.new(grown.maxSpeed * C.CHECK_INTERVAL * i, 0, 0)
		ok = ok and SpeedBudget.check(b, p, Vector3.zero, C.CHECK_INTERVAL, i * C.CHECK_INTERVAL)
	end
	check(ok, "flagged a grown shark at its own top speed")
	SpeedBudget.setMaxSpeed(b, stats.maxSpeed * C.CHECK_SPEED_SLACK, C.CHECK_BURST_SECONDS)
	check(b.allowance <= b.burst, "its allowance came down with it")
end)

test("flags NaN and infinite values", function()
	local b = budgetAt(Vector3.zero)
	check(not SpeedBudget.check(b, Vector3.new(0 / 0, 0, 0), Vector3.zero, 0.1, 0.1), "missed a NaN position")
	check(not SpeedBudget.check(b, Vector3.zero, Vector3.new(math.huge, 0, 0), 0.1, 0.2), "missed an infinite velocity")
end)

test("after the server moves a shark, old positions are let through for the grace period", function()
	local b = budgetAt(Vector3.zero)
	SpeedBudget.teleport(b, Vector3.new(0, 0, 1000), 5, C.TELEPORT_GRACE)
	check(SpeedBudget.check(b, Vector3.zero, Vector3.zero, 0.1, 5.1), "punished a position from before the move")
	check(b.lastValid == Vector3.new(0, 0, 1000), "trusted a position from before the move")
	check(SpeedBudget.check(b, Vector3.new(0, 0, 1000), Vector3.zero, 0.1, 5.2), "punished the new spot")
	check(SpeedBudget.check(b, Vector3.new(0, 0, 1001), Vector3.zero, 0.1, 5 + C.TELEPORT_GRACE + 0.1), "after grace")
end)

-- A shark measured every CHECK_INTERVAL from time `from` to time `to`, at where(t). Returns how many checks flagged it.
-- A flag pulls it back, as MovementGuard does.
local function run(b, from, to, where)
	local flags = 0
	local t = from
	while t < to do
		t += C.CHECK_INTERVAL
		if not SpeedBudget.check(b, where(t), Vector3.zero, C.CHECK_INTERVAL, t) then
			flags += 1
			SpeedBudget.teleport(b, b.lastValid, t, C.TELEPORT_GRACE)
		end
	end
	return flags
end

test("a stall of the whole burst isn't flagged, at top speed", function()
	local b = budgetAt(Vector3.zero)
	local flags = run(b, 0, C.CHECK_BURST_SECONDS, function()
		return Vector3.zero
	end)
	check(flags == 0, "flagged a shark that stood still")
	local swam = Vector3.new(stats.maxSpeed * C.CHECK_BURST_SECONDS, 0, 0)
	check(SpeedBudget.check(b, swam, Vector3.zero, C.CHECK_INTERVAL, C.CHECK_BURST_SECONDS + 0.1), "flagged the stall")
end)

test("during the grace, somewhere it never was is a violation", function()
	local b = budgetAt(Vector3.zero)
	SpeedBudget.teleport(b, Vector3.new(0, 0, 5000), 5, C.TELEPORT_GRACE)
	check(not SpeedBudget.check(b, Vector3.new(50000, 0, 0), Vector3.zero, 0.1, 5.1), "missed a jump in the grace")
	check(b.lastValid == Vector3.new(0, 0, 5000), "trusted a jump in the grace")
	check(not SpeedBudget.check(b, Vector3.new(0 / 0, 0, 0), Vector3.zero, 0.1, 5.2), "missed a NaN in the grace")
end)

test("a jump never becomes its good position, however long it stays there", function()
	local start = Vector3.new(0, 0, 0)
	local away = Vector3.new(30000, 0, 0)
	local b = budgetAt(start)
	check(not SpeedBudget.check(b, away, Vector3.zero, 0.1, 5), "missed the first jump")
	SpeedBudget.teleport(b, b.lastValid, 5, C.TELEPORT_GRACE)
	local flags = run(b, 5, 5 + 3.5 * C.TELEPORT_GRACE, function()
		return away
	end)
	check(flags >= 3, "let it stay where it jumped: flagged " .. flags .. " times")
	check(flags <= 4, "pulled it back more than once a grace: " .. flags .. " times")
	check(b.lastValid == start, "kept the jump as its good position")
end)

test("a shark that never went where it was sent is pulled back when the grace ends", function()
	local b = budgetAt(Vector3.zero)
	SpeedBudget.teleport(b, Vector3.new(0, 0, 5000), 5, C.TELEPORT_GRACE)
	check(SpeedBudget.check(b, Vector3.zero, Vector3.zero, 0.1, 5.1), "punished its old spot in the grace")
	check(not SpeedBudget.check(b, Vector3.zero, Vector3.zero, 0.1, 5 + C.TELEPORT_GRACE), "kept its old spot")
	check(b.lastValid == Vector3.new(0, 0, 5000), "lost where it was sent")
end)

test("a reset isn't flagged on a bad connection, even hearing of it seconds late", function()
	local top = stats.maxSpeed
	for _, trip in { 0.05, 0.15, 0.3, 0.6, 1, 2, 3, 5 } do
		local start = Vector3.new(0, 0, 0)
		local goal = Vector3.new(50000, 0, 0)
		local b = budgetAt(start)
		SpeedBudget.teleport(b, goal, 0, C.TELEPORT_GRACE)
		-- It swims on at top speed until it hears, half a trip out, and what it sends takes half a trip more.
		local flags = run(b, 0, 20, function(t)
			if t < trip then
				return start + Vector3.new(0, 0, top * t)
			end
			return goal + Vector3.new(0, 0, top * (t - trip))
		end)
		check(flags == 0, "flagged a reset " .. flags .. " times at a round trip of " .. trip .. " s")
		check(b.movedAt == nil and b.lastValid ~= goal, "never settled at a round trip of " .. trip .. " s")
	end
end)

test("a shark wrongly pulled back is pulled back once, however late it hears", function()
	local top = stats.maxSpeed
	for _, trip in { 0.15, 0.3, 0.6, 1, 2, 5 } do
		-- Everything it swam in a stall arrives at once, more than the allowance.
		local good = Vector3.new(0, 0, 0)
		local b = budgetAt(good)
		local late = Vector3.new(0, 0, b.burst + 50)
		check(not SpeedBudget.check(b, late, Vector3.zero, 0.1, 5), "the stall wasn't flagged")
		SpeedBudget.teleport(b, b.lastValid, 5, C.TELEPORT_GRACE)
		local flags = run(b, 5, 25, function(t)
			if t < 5 + trip then
				return late
			end
			return good + Vector3.new(top * (t - 5 - trip), 0, 0)
		end)
		check(flags == 0, "flagged it " .. flags .. " more times at a round trip of " .. trip .. " s")
		check(b.movedAt == nil and b.lastValid ~= good, "never settled at a round trip of " .. trip .. " s")
	end
end)
