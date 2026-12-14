--!nocheck
-- Specs for the speed rings (wiki/systems/shark-movement.md, Speed rings): going through one, the surge it gives, the
-- swim step carrying a shark past its top speed while it lasts, and the server's speed check letting it.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local Vector2 = roblox.Vector2
local CFrame = roblox.CFrame
local test, check = Harness.test, Harness.check

local SpeedRings = Loader.require("src/shared/Movement/SpeedRings.luau")
local SpeedBudget = Loader.require("src/shared/Movement/SpeedBudget.luau")
local SwimStep = Loader.require("src/shared/Movement/SwimStep.luau")
local C = Loader.require("src/shared/Movement/MovementConfig.luau")

local DT = 1 / 60
local stats = SwimStep.stats(C.REFERENCE_LENGTH)
local RING = { center = Vector3.new(0, -60, -40), axis = Vector3.new(0, 0, -1), radius = 12 }

test("through the ring's face inside its radius counts, either way; past its edge or short of it doesn't", function()
	check(SpeedRings.crossed(RING, Vector3.new(0, -60, -30), Vector3.new(0, -60, -50), 1), "straight through")
	check(SpeedRings.crossed(RING, Vector3.new(3, -57, -50), Vector3.new(3, -57, -30), 1), "back the other way")
	check(SpeedRings.crossed(RING, Vector3.new(11, -60, -39), Vector3.new(11, -60, -41), 1), "just inside the edge")
	check(not SpeedRings.crossed(RING, Vector3.new(13, -60, -39), Vector3.new(13, -60, -41), 1), "past the edge")
	check(
		SpeedRings.crossed(RING, Vector3.new(13, -60, -39), Vector3.new(13, -60, -41), 1.3),
		"with the server's reach"
	)
	check(not SpeedRings.crossed(RING, Vector3.new(0, -60, -30), Vector3.new(0, -60, -39), 1), "short of it")
	check(not SpeedRings.crossed(RING, Vector3.new(0, -60, -40), Vector3.new(0, -60, -40), 1), "not moving")
	-- a long move (the server sees ten a second) slanting through still counts where it crosses
	check(SpeedRings.crossed(RING, Vector3.new(-6, -60, -34), Vector3.new(6, -60, -46), 1), "slanting through")
	local found = SpeedRings.through({ RING }, Vector3.new(0, -60, -30), Vector3.new(0, -60, -50), 1)
	check(found == RING, "through finds it")
	check(SpeedRings.through({ RING }, Vector3.new(50, -60, -30), Vector3.new(50, -60, -50), 1) == nil, "far off")
end)

test("the surge starts at RING_SURGE and eases back to none at RING_TIME", function()
	check(SpeedRings.surge(-1) == 1, "before it")
	check(math.abs(SpeedRings.surge(0) - C.RING_SURGE) < 1e-9, "at once: " .. SpeedRings.surge(0))
	local half = SpeedRings.surge(C.RING_TIME / 2)
	check(half > 1 and half < C.RING_SURGE, "half way: " .. half)
	check(SpeedRings.surge(C.RING_TIME) == 1, "at its end")
	local last = math.huge
	local falling = true
	for k = 0, 20 do
		local s = SpeedRings.surge(C.RING_TIME * k / 20)
		falling = falling and s <= last
		last = s
	end
	check(falling, "it only ever eases back")
end)

test("a ring's blocks go round it at its radius, each along the ring", function()
	local n = 16
	for k = 1, n do
		local frame = SpeedRings.segment(RING, k, n)
		local out = frame.Position - RING.center
		check(math.abs(out.Magnitude - RING.radius) < 1e-4, "segment " .. k .. " at " .. out.Magnitude)
		check(math.abs(out:Dot(RING.axis)) < 1e-4, "segment " .. k .. " on the ring's face")
		check(math.abs(frame.LookVector:Dot(out.Unit)) < 1e-4, "segment " .. k .. " along the ring")
	end
end)

-- Swims a starter `seconds` at full stick ahead (no Boost) from deep water, with surge(t) as the ring's surge at t.
local function swim(seconds: number, surge)
	local a = SwimStep.newState(CFrame.new(0, -60, 0))
	local b = SwimStep.newState(CFrame.new())
	local fastest, t = 0, 0
	for _ = 1, math.floor(seconds / DT + 0.5) do
		SwimStep.step(a, {
			move = Vector2.new(0, 1),
			aimLook = Vector3.new(0, 0, -1),
			aimRight = Vector3.new(1, 0, 0),
			boost = false,
			time = 1000 + t,
			surge = surge(t),
		}, stats, DT, b)
		a, b = b, a
		t += DT
		fastest = math.max(fastest, a.drive.Magnitude)
	end
	return a, fastest
end

test("a ring surges a shark past its top speed, and it eases back to its swim speed after", function()
	local _, plain = swim(4, function()
		return 1
	end)
	check(
		plain <= stats.maxSpeed + 1e-6,
		("no ring: at most its top speed (%.1f of %.1f)"):format(plain, stats.maxSpeed)
	)
	local through = 1 -- at t = 1 s
	local after, fastest = swim(through + C.RING_TIME + 3, function(t)
		return SpeedRings.surge(t - through)
	end)
	check(
		fastest > stats.maxSpeed * (C.RING_SURGE - 0.05) and fastest <= stats.maxSpeed * C.RING_SURGE + 1e-6,
		("through a ring: up to %.1f, %.2f times its top speed"):format(fastest, fastest / stats.maxSpeed)
	)
	check(after.surge == 1, "the surge is over: " .. after.surge)
	check(
		after.velocity.Magnitude <= stats.swimSpeed + 1,
		("and it's back to its swim speed: %.1f of %.1f"):format(after.velocity.Magnitude, stats.swimSpeed)
	)
end)

test("the speed check lets a ring's surge through, and still stops the same speed with no ring", function()
	local top = stats.maxSpeed * C.CHECK_SPEED_SLACK
	-- a shark already at top speed for a while (its burst used up), then going 1.45 times as fast for RING_TIME
	local function run(surged: boolean): boolean
		local b = SpeedBudget.new(Vector3.zero, top, C.CHECK_BURST_SECONDS)
		b.allowance = 0
		local x, now, ok = 0, 0, true
		for i = 1, math.floor(C.RING_TIME / C.CHECK_INTERVAL) do
			if i == 1 and surged then
				SpeedBudget.surge(b, C.RING_SURGE, now, C.RING_TIME + C.RING_GRACE)
			end
			now += C.CHECK_INTERVAL
			x += top * 1.45 * C.CHECK_INTERVAL
			ok = SpeedBudget.check(b, Vector3.new(x, 0, 0), Vector3.zero, C.CHECK_INTERVAL, now) and ok
		end
		return ok
	end
	check(run(true), "through a ring: no pull-back")
	check(not run(false), "the same speed with no ring: pulled back")
end)

test("another ring on the way makes the surge's window longer, never shorter", function()
	local b = SpeedBudget.new(Vector3.zero, 100, 6)
	SpeedBudget.surge(b, 1.5, 0, 4)
	SpeedBudget.surge(b, 1.5, 1, 2)
	check(b.surgeUntil == 4, "a later, shorter one leaves it at 4: " .. b.surgeUntil)
	SpeedBudget.surge(b, 1.5, 3, 4)
	check(b.surgeUntil == 7, "a later, longer one takes it to 7: " .. b.surgeUntil)
	check(b.surgeFactor == 1.5, "the same factor")
end)
