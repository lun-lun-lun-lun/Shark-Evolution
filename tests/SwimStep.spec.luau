--!nocheck
-- Specs for the swim step (wiki/systems/shark-movement.md, Tests).

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local Vector2 = roblox.Vector2
local CFrame = roblox.CFrame
local test, check, near = Harness.test, Harness.check, Harness.near

local SwimStep = Loader.require("src/shared/Movement/SwimStep.luau")
local C = Loader.require("src/shared/Movement/MovementConfig.luau")

local DT = 1 / 60
local T0 = 1000 -- server time the swims start at, so the swell is somewhere along its cycle
local stats = SwimStep.stats(C.REFERENCE_LENGTH)
local DEEP = CFrame.new(0, -60, 0) -- facing -Z, far under the deepest trough
local LOOK = Vector3.new(0, 0, -1)
local RIGHT = Vector3.new(1, 0, 0)

local function input(move: Vector2?, boost: boolean?, aimLook: Vector3?, aimRight: Vector3?)
	return {
		move = move or Vector2.zero,
		aimLook = aimLook or LOOK,
		aimRight = aimRight or RIGHT,
		boost = boost or false,
		time = T0,
	}
end

-- Steps `state` for `seconds` at 60 Hz. inputAt(t) gives each frame's input; each(before, after, t) sees every step.
-- Returns the last state.
local function swim(state, seconds: number, inputAt, each)
	local a = state
	local b = SwimStep.newState(CFrame.new())
	local t = 0
	for _ = 1, math.floor(seconds / DT + 0.5) do
		local frame = inputAt(t)
		frame.time = T0 + t
		SwimStep.step(a, frame, stats, DT, b)
		if each then
			each(a, b, t)
		end
		a, b = b, a
		t += DT
	end
	return a
end

local function angleBetween(a, b): number
	return math.acos(math.clamp(a:Dot(b), -1, 1))
end

local function copy(state)
	local out = {}
	for k, v in state do
		out[k] = v
	end
	return out
end

test("the same input gives the same output", function()
	local function inputs(t)
		return input(Vector2.new(math.sin(t * 1.3), math.cos(t * 0.7)), (t % 2) < 0.8)
	end
	local a = swim(SwimStep.newState(DEEP), 6, inputs)
	local b = swim(SwimStep.newState(DEEP), 6, inputs)
	for key, value in a do
		check(b[key] == value, "differs in " .. key)
	end
end)

test("with the stick let go it glides to a stop, levels its nose and stays upright", function()
	local start = DEEP * CFrame.Angles(math.rad(-20), 0, 0)
	local heading = Vector3.new(start.LookVector.X, 0, start.LookVector.Z).Unit
	local swimming = SwimStep.newState(start)
	swimming.velocity = start.LookVector * stats.swimSpeed
	local s = swim(swimming, 0.5, function()
		return input()
	end)
	check(s.velocity.Magnitude > 0.3 * stats.swimSpeed, "stopped dead instead of gliding")
	s = swim(s, 3.5, function()
		return input()
	end)
	near(s.velocity.Magnitude, stats.cruiseSpeed, 0.3, "speed")
	check(stats.cruiseSpeed == 0, "swims on by itself")
	near(s.forward.Y, 0, 0.03, "nose height")
	check(s.forward:Dot(heading) > 0.999, "heading changed")
	check(s.up.Y > 0.999, "not upright")
end)

test("full stick swims, a press dashes, holding boosts, nothing passes top speed", function()
	local top = 0
	local s = swim(SwimStep.newState(DEEP), 3, function()
		return input(Vector2.new(0, 1))
	end)
	near(s.velocity.Magnitude, stats.swimSpeed, 0.3, "swim speed")
	local first
	s = swim(s, 2.5, function()
		return input(Vector2.new(0, 1), true)
	end, function(_, after)
		first = first or after.velocity.Magnitude
		top = math.max(top, after.velocity.Magnitude)
	end)
	check(first > stats.dashSpeed - 1, string.format("no dash: %.2f", first))
	check(top <= stats.maxSpeed + 1e-4, string.format("passed top speed: %.3f", top))
	near(s.velocity.Magnitude, stats.boostSpeed, 0.5, "boost speed")
	near(s.meter, 1 - C.BOOST_DASH_COST - C.BOOST_DRAIN * 2.5, 0.01, "meter")
end)

test("the meter runs out and boosting stops until Boost is pressed again", function()
	local emptyAt
	local s = swim(SwimStep.newState(DEEP), 6, function()
		return input(nil, true)
	end, function(_, after, t)
		if not emptyAt and after.meter == 0 then
			emptyAt = t
		end
	end)
	near(emptyAt or -1, (1 - C.BOOST_DASH_COST) / C.BOOST_DRAIN, 0.05, "empty at")
	check(not s.boosting, "still boosting on an empty meter")
	check(s.velocity.Magnitude < 0.25 * stats.boostSpeed, "still fast")
end)

test("the meter refills after the delay", function()
	local state = SwimStep.newState(DEEP)
	state.meter = 0.5
	state.sinceBoost = 0
	local s = swim(state, C.BOOST_REFILL_DELAY - 0.1, function()
		return input()
	end)
	near(s.meter, 0.5, 1e-6, "refilled too soon")
	s = swim(s, 2.1, function()
		return input()
	end)
	near(s.meter, 0.5 + C.BOOST_REFILL * 2, 0.01, "meter")
end)

test("it turns towards the stick's direction, never faster than the turn rate", function()
	local fastest = 0
	-- The camera looks along +X, so stick forward means swim along +X, a right angle from the nose.
	local s = swim(SwimStep.newState(DEEP), 2, function()
		return input(Vector2.new(0, 1), false, Vector3.new(1, 0, 0), Vector3.new(0, 0, 1))
	end, function(before, after)
		fastest = math.max(fastest, angleBetween(before.forward, after.forward) / DT)
	end)
	check(fastest <= stats.turnRate + 1e-3, string.format("turned at %.3f rad/s", fastest))
	check(s.forward:Dot(Vector3.new(1, 0, 0)) > 0.99, "didn't turn to the stick")
	check(s.up.Y > 0.99, "not upright")
end)

-- The user, 2026-11-13: "Boost makes you turn much quicker in movement key direction relative to camera".
test("boosting, it turns much quicker towards the stick, never faster than the boost's turn rate", function()
	-- How long the nose takes to come within 10° of a right angle off it, the way the stick points from the camera.
	local function turnTime(boost: boolean): (number?, number)
		local fastest = 0
		local done: number? = nil
		swim(SwimStep.newState(DEEP), 2, function()
			return input(Vector2.new(0, 1), boost, Vector3.new(1, 0, 0), Vector3.new(0, 0, 1))
		end, function(before, after, t)
			fastest = math.max(fastest, angleBetween(before.forward, after.forward) / DT)
			if not done and after.forward:Dot(Vector3.new(1, 0, 0)) > math.cos(math.rad(10)) then
				done = t + DT
			end
		end)
		return done, fastest
	end
	local swum = turnTime(false)
	local boosted, fastest = turnTime(true)
	check(swum ~= nil and boosted ~= nil, "it never turned")
	check(
		boosted and swum and boosted < 0.6 * swum,
		string.format("boosting took %.2f s, swimming %.2f s", boosted or -1, swum or -1)
	)
	check(fastest <= stats.turnRate * C.BOOST_TURN_FACTOR + 1e-3, string.format("turned at %.3f rad/s", fastest))
end)

-- Turns round with stick back, the camera looking along `look`; returns the end state and the lowest and highest the
-- nose pointed, and how far it swung sideways, on the way.
local function turnRound(look)
	local lowest, highest, side = 1, -1, 0
	local s = swim(SwimStep.newState(DEEP), 2.5, function()
		return input(Vector2.new(0, -1), false, look, RIGHT)
	end, function(_, after)
		lowest = math.min(lowest, after.forward.Y)
		highest = math.max(highest, after.forward.Y)
		side = math.max(side, math.abs(after.forward.X))
	end)
	return s, lowest, highest, side
end

test("stick back turns it round to face the camera, diving under", function()
	local s, lowest, _, side = turnRound(LOOK)
	check(s.forward:Dot(Vector3.new(0, 0, 1)) > 0.99, "didn't turn round")
	check(s.up.Y > 0.99, "not upright after")
	check(lowest < -0.95, string.format("didn't go under: lowest nose %.2f", lowest))
	check(side < 0.05, string.format("swung to a side: %.2f", side))
end)

test("the chase camera's usual pitch still dives; looking down steeply from above turns it over the top", function()
	-- The chase camera sits about 10 degrees above the shark, looking a little down.
	local _, lowest = turnRound(Vector3.new(0, -math.sin(math.rad(10)), -math.cos(math.rad(10))))
	check(lowest < -0.95, string.format("the usual camera didn't dive: lowest nose %.2f", lowest))
	local steep = Vector3.new(0, -0.6, -0.8)
	local s, low, highest, side = turnRound(steep)
	check(highest > 0.95 and low > -0.05, string.format("didn't go over the top: %.2f to %.2f", low, highest))
	check(side < 0.05, string.format("swung to a side: %.2f", side))
	check(s.forward:Dot(-steep) > 0.99, "didn't end facing the camera")
end)

test("turning round at full speed holds its depth, keeping one way over or under", function()
	local swimming = swim(SwimStep.newState(DEEP), 2, function()
		return input(Vector2.new(0, 1))
	end)
	local y0 = swimming.position.Y
	local worst, lowest, ways = 0, 1, {}
	local s = swim(copy(swimming), 1.5, function()
		return input(Vector2.new(0, -1))
	end, function(_, after)
		worst = math.max(worst, math.abs(after.position.Y - y0))
		lowest = math.min(lowest, after.forward.Y)
		if after.flip ~= 0 then
			ways[after.flip] = true
		end
	end)
	check(s.forward:Dot(Vector3.new(0, 0, 1)) > 0.99, "didn't turn round")
	check(lowest < -0.95, "didn't dive")
	check(
		worst < 1,
		string.format(
			"its depth moved %.2f studs (a free half loop drops about %.1f)",
			worst,
			2 * stats.swimSpeed / stats.turnRate
		)
	)
	check(ways[-1] and not ways[1], "changed its mind about over or under")
	check(s.flip == 0, "still turning round when done")
end)

-- Steps a shark from `state` with stick back and the camera looking along `look`; returns how high above the swell it
-- got at all, and while not airborne.
local function stickBackNearSurface(state, look, seconds)
	local highest, highestSwimming = -math.huge, -math.huge
	local t = 0
	swim(state, seconds, function()
		return input(Vector2.new(0, -1), false, look, Vector3.new(-look.Z, 0, look.X).Unit)
	end, function(_, after, at)
		local above = after.position.Y - SwimStep.surfaceY(after.position.X, after.position.Z, T0 + at)
		highest = math.max(highest, above)
		if not after.airborne then
			highestSwimming = math.max(highestSwimming, above)
		end
		t = at
	end)
	return highest, highestSwimming
end

test("turning round at the surface never flies (the 2026-11-03 glitch)", function()
	-- Caught mid turn round just over the swell, its swim velocity held down by the surface and the stick asking up:
	-- the depth hold used to lift it on that inflated speed, out of the water at top speed, never airborne.
	local surface = SwimStep.surfaceY(0, 0, T0)
	local f = Vector3.new(0, -1, -1).Unit
	local at = Vector3.new(0, surface + 1, 0)
	local state = SwimStep.newState(CFrame.lookAt(at, at + f))
	state.velocity = Vector3.new(0, -10, -20)
	state.drive = Vector3.new(0, 15, -20)
	state.flip = -1
	local look = Vector3.new(0, -math.sin(math.rad(42)), math.cos(math.rad(42)))
	local highest = stickBackNearSurface(state, look, 3)
	check(highest < 6, string.format("rose %.1f studs over the swell", highest))
end)

test("holding stick back near the surface, whatever the camera, it's never above the swell unless airborne", function()
	local worst, worstCase = -math.huge, ""
	for pitch = -80, 80, 10 do
		for _, depth in { 1, 3, 6 } do
			for _, facing in { -1, 1 } do
				local look = Vector3.new(0, math.sin(math.rad(pitch)), -math.cos(math.rad(pitch)))
				local y = SwimStep.surfaceY(0, 0, T0) - depth
				local state = SwimStep.newState(CFrame.lookAt(Vector3.new(0, y, 0), Vector3.new(0, y, facing)))
				local _, swimming = stickBackNearSurface(state, look, 4)
				-- And falling back in from a leap, spinning, with the stick still back.
				local airborneState = SwimStep.newState(
					CFrame.lookAt(Vector3.new(0, y + depth + 6, 0), Vector3.new(0, y + depth + 6, facing))
				)
				airborneState.airborne = true
				airborneState.velocity = Vector3.new(0, 4, 20 * facing)
				airborneState.drive = airborneState.velocity
				local _, fromAir = stickBackNearSurface(airborneState, look, 4)
				for _, value in { swimming, fromAir } do
					if value > worst then
						worst, worstCase =
							value, string.format("camera %d°, depth %d, facing %d", pitch, depth, facing)
					end
				end
			end
		end
	end
	check(worst < 2, string.format("%.1f studs above the swell while swimming (%s)", worst, worstCase))
end)

test("a turn round takes about half a second at the turn rate", function()
	local t180
	swim(SwimStep.newState(DEEP), 2, function()
		return input(Vector2.new(0, -1))
	end, function(_, after, t)
		if not t180 and after.forward.Z > 0.95 then
			t180 = t
		end
	end)
	check(t180 ~= nil and t180 < math.pi / stats.turnRate + 0.25, "slow turn round: " .. tostring(t180))
end)

test("the camera's pitch steers it up and down", function()
	local down = Vector3.new(0, -1, -1).Unit
	local s = swim(SwimStep.newState(DEEP), 2, function()
		return input(Vector2.new(0, 1), false, down, RIGHT)
	end)
	near(s.forward.Y, down.Y, 0.02, "nose")
end)

test("rising fast it leaps out, falls under its own gravity and dives back in", function()
	local surface = SwimStep.surfaceY(0, 0, T0)
	local state = SwimStep.newState(CFrame.new(0, surface - 3, 0) * CFrame.Angles(math.rad(50), 0, 0))
	state.velocity = state.forward * stats.boostSpeed
	state.boosting, state.boostHeld = true, true
	local leftAt, backAt, gravityOk, outOfWater = nil, nil, true, true
	swim(state, 4, function()
		return input(nil, true)
	end, function(before, after, t)
		if after.airborne and not leftAt then
			leftAt = t
		end
		if before.airborne and after.airborne then
			local fall = before.velocity.Y - after.velocity.Y
			if after.velocity.Magnitude < stats.maxSpeed - 1e-3 and math.abs(fall - C.AIR_GRAVITY * DT) > 1e-3 then
				gravityOk = false
			end
			if before.position.Y <= SwimStep.surfaceY(before.position.X, before.position.Z, T0 + t) then
				outOfWater = false
			end
		end
		if leftAt and not after.airborne and not backAt then
			backAt = t
			check(after.spinPitch == 0 and after.spinRoll == 0, "still spinning in the water")
		end
	end)
	check(leftAt ~= nil and leftAt < 0.5, "never left the water")
	check(backAt ~= nil, "never came back down")
	check(gravityOk, "air gravity isn't AIR_GRAVITY")
	check(outOfWater, "airborne under the surface")
end)

test("in the air, stick up flips it nose down and stick right rolls it right", function()
	local high = SwimStep.newState(CFrame.new(0, 500, 0))
	high.airborne = true
	local early
	local s = swim(copy(high), 0.6, function()
		return input(Vector2.new(0, 1))
	end, function(_, after, t)
		if not early and t >= 0.1 then
			early = after.forward
		end
	end)
	check(early.Y < 0, "stick up didn't put the nose down")
	near(s.spinPitch, -stats.airPitchRate, 0.05, "pitch rate")
	check(s.forward:Cross(s.up):Dot(RIGHT) > 0.999, "a flip turned it off its own right axis")

	local earlyUp
	s = swim(copy(high), 0.6, function()
		return input(Vector2.new(1, 0))
	end, function(_, after, t)
		if not earlyUp and t >= 0.1 then
			earlyUp = after.up
		end
	end)
	check(earlyUp:Dot(RIGHT) > 0, "stick right didn't roll it right")
	check(s.spinRoll > stats.airRollRate, "a held spin didn't wind up past the base rate")
	check(s.forward:Dot(LOOK) > 0.999, "a roll moved the nose")
end)

test("a spin held in the air winds up to SPIN_MAX, and stops when it's let go or turned", function()
	local high = SwimStep.newState(CFrame.new(0, 500, 0))
	high.airborne = true
	local early, rates = nil, {}
	local s = swim(copy(high), 3, function()
		return input(Vector2.new(1, 0))
	end, function(_, after, t)
		if not early and t >= 0.25 then
			early = after.spinRoll
		end
		table.insert(rates, after.spinRoll)
	end)
	local rising = true
	for i = 2, #rates do
		rising = rising and rates[i] >= rates[i - 1] - 1e-6
	end
	check(rising, "the spin slowed while held")
	check(early < 1.6 * stats.airRollRate, string.format("too fast too soon: %.2f", early))
	near(s.spinRoll, C.SPIN_MAX * stats.airRollRate, 0.05 * stats.airRollRate, "wound-up rate")
	check(s.airborne, "landed during the test")

	local released = swim(copy(s), 0.5, function()
		return input(Vector2.zero)
	end)
	check(math.abs(released.spinRoll) < 0.05 * stats.airRollRate, "kept spinning after it was let go")
	check(released.spinHeld == 0, "the wind-up wasn't reset")

	local turned = swim(copy(s), 0.5, function()
		return input(Vector2.new(-1, 0))
	end)
	check(turned.spinHeld < 0 and turned.spinHeld > -0.5, "turning the other way didn't start a fresh wind-up")
	check(turned.spinRoll < 0, "turning the other way didn't spin the other way")
end)

test("too slow to leap, it skims under the swell", function()
	local surface = SwimStep.surfaceY(0, 0, T0)
	local up = Vector3.new(0, math.sin(math.rad(15)), -math.cos(math.rad(15)))
	local ok = true
	swim(SwimStep.newState(CFrame.new(0, surface - 2, 0)), 8, function()
		return input(Vector2.new(0, 1), false, up, RIGHT)
	end, function(_, after, t)
		local p = after.position
		if after.airborne or p.Y >= SwimStep.surfaceY(p.X, p.Z, T0 + t + DT) then
			ok = false
		end
	end)
	check(ok, "broke the surface")
end)

test("a long hitch is stepped as MAX_DT", function()
	local state = SwimStep.newState(DEEP)
	local a = SwimStep.step(state, input(Vector2.new(0.3, 1), true), stats, 1, SwimStep.newState(CFrame.new()))
	local b = SwimStep.step(state, input(Vector2.new(0.3, 1), true), stats, C.MAX_DT, SwimStep.newState(CFrame.new()))
	check(a.position == b.position and a.velocity == b.velocity and a.forward == b.forward, "differs")
end)

test("a NaN velocity is dropped", function()
	local state = SwimStep.newState(DEEP)
	state.velocity = Vector3.new(0 / 0, 0, 0)
	local out = SwimStep.step(state, input(), stats, DT, SwimStep.newState(CFrame.new()))
	local v = out.velocity
	check(v.X == v.X and v.Y == v.Y and v.Z == v.Z, "NaN came through")
end)

test("the step leaves its input state alone", function()
	local state = SwimStep.newState(DEEP)
	local before = copy(state)
	SwimStep.step(state, input(Vector2.new(1, 1), true), stats, DT, SwimStep.newState(CFrame.new()))
	for key, value in before do
		check(state[key] == value, "changed " .. key)
	end
end)

-- On land (the user, 2026-11-03: "hop and wiggle on their bellies to move while on land instead of glitching out";
-- 2026-11-13: "Land physics work like normal roblox", "more like a flopping body", "make the boost button, when on land,
-- do a jump"). The engine moves the body there (gravity, collisions, grip); the step holds it belly down, turned
-- towards the stick, and kicks: a hop, or a jump. The ground is a flat beach at GROUND, above any swell crest; the body
-- lies still on it (the specs have no engine: its velocity is given as nothing).
local GROUND = 12
local REST = GROUND + stats.halfHeight
local G = 196.2

local function onBeach(move: Vector2?, boost: boolean?, aimLook: Vector3?, aimRight: Vector3?, touching: boolean?)
	local frame = input(move, boost, aimLook, aimRight)
	frame.ground = GROUND
	frame.touching = if touching == nil then true else touching
	frame.velocity = Vector3.zero
	frame.gravity = G
	return frame
end

test("on land with the stick let go it holds itself level on its belly, and kicks nothing", function()
	-- Dropped onto the beach nose down and rolled over, as a leap might land it.
	local start = CFrame.new(0, REST, 0) * CFrame.Angles(math.rad(-40), 0, math.rad(70))
	local kicked = false
	local s = swim(SwimStep.newState(start), 1.5, function()
		return onBeach()
	end, function(_, after)
		kicked = kicked or after.kick ~= Vector3.zero
	end)
	check(s.onLand and s.touching and not s.airborne, "not on land")
	check(math.abs(s.forward.Y) < 0.02, string.format("nose not level: %.3f", s.forward.Y))
	check(s.up.Y > 0.99, string.format("not on its belly: up %.3f", s.up.Y))
	check(not kicked, "kicked with the stick let go")
end)

test("pushing the stick it kicks a hop every hopInterval, each its height and reach, staying level", function()
	local kicks, level, upright = 0, true, true
	local first: Vector3? = nil
	local s = swim(SwimStep.newState(CFrame.new(0, REST, 0)), 3, function()
		return onBeach(Vector2.new(0, 1))
	end, function(_, after)
		if after.kick ~= Vector3.zero then
			kicks += 1
			first = first or after.kick
			check(after.hop == 0, "a kick starts a hop")
		end
		level = level and math.abs(after.forward.Y) < 0.02
		upright = upright and after.up.Y > 0.99
	end)
	local expected = 3 / stats.hopInterval
	check(kicks >= expected - 1 and kicks <= expected + 1, string.format("%d hops, want about %.0f", kicks, expected))
	local kick = first or Vector3.zero
	local rise = kick.Y
	near(rise * rise / (2 * G), stats.hopHeight, 1e-6, "a hop's height under the engine's gravity")
	local airTime = 2 * rise / G
	near(-kick.Z * airTime, stats.hopReach, 1e-6, "a hop's reach, ahead (north)")
	check(level and upright, "tipped over")
	check(s.spinRoll == 0 and s.spinPitch == 0, "spun")
end)

test("not touching the ground (over an edge, or in the air off it), it doesn't hop", function()
	local kicked = false
	local s = swim(SwimStep.newState(CFrame.new(0, REST, 0)), 1, function(t)
		-- it touched once, then never again
		return onBeach(Vector2.new(0, 1), false, nil, nil, t < 0.02)
	end, function(_, after)
		kicked = kicked or (after.kick ~= Vector3.zero and not after.touching)
	end)
	check(s.onLand and not s.touching, "it should be on land and not touching")
	check(not kicked, "hopped off nothing")
end)

test("on land a shark that came down exactly on its back rights itself as fast as any other", function()
	local start = CFrame.new(0, REST, 0) * CFrame.Angles(0, 0, math.pi)
	check(SwimStep.newState(start).up.Y < -0.99, "starts on its back")
	local s = swim(SwimStep.newState(start), 0.5, function()
		return onBeach()
	end)
	check(s.onLand, "not on land")
	check(s.up.Y > 0.95, string.format("not on its belly in half a second: up %.3f", s.up.Y))
	near(s.up:Dot(s.forward), 0, 1e-3, "its back stays square to its nose")
end)

test("on land it turns along the ground towards the stick, and doesn't hop until it faces that way", function()
	local hopped, faced = nil, nil
	local s = swim(SwimStep.newState(CFrame.new(0, REST, 0)), 2, function()
		return onBeach(Vector2.new(1, 0)) -- the camera's right: east
	end, function(_, after, t)
		if not hopped and after.kick ~= Vector3.zero then
			hopped = t
		end
		if not faced and angleBetween(after.forward, RIGHT) <= math.rad(C.LAND_HOP_FACING) then
			faced = t
		end
	end)
	check(angleBetween(s.forward, RIGHT) < math.rad(5), "doesn't face east")
	check(faced ~= nil and hopped ~= nil and hopped >= faced, "hopped before it faced the way")
	local quarter = (math.pi / 2 - math.rad(C.LAND_HOP_FACING)) / stats.landTurnRate
	near(faced, quarter, 0.05, "turned at the land turn rate")
end)

test("a Boost press on land jumps, for a dash's worth of the meter; held, it doesn't jump again", function()
	local jumps = {}
	local s = swim(SwimStep.newState(CFrame.new(0, REST, 0)), 0.6, function()
		return onBeach(nil, true)
	end, function(_, after)
		if after.kick ~= Vector3.zero then
			table.insert(jumps, after.kick)
		end
	end)
	check(#jumps == 1, string.format("%d jumps for one press", #jumps))
	local height = math.max(C.LAND_JUMP_HEIGHT * stats.length, C.LAND_JUMP_MIN)
	local rise = if jumps[1] then jumps[1].Y else 0
	near(rise * rise / (2 * G), height, 1e-6, "the jump's height")
	check(height > 2 * stats.hopHeight, "a jump is well over a hop")
	near(s.meter, 1 - C.BOOST_DASH_COST, 1e-6, "meter")
	check(not s.boosting, "boosting on land")
	-- pushing the stick, it jumps that way
	local way: Vector3? = nil
	swim(SwimStep.newState(CFrame.new(0, REST, 0)), 0.1, function()
		return onBeach(Vector2.new(1, 0), true)
	end, function(_, after)
		way = way or (if after.kick ~= Vector3.zero then after.kick else nil)
	end)
	check(way ~= nil and (way :: Vector3).X > 0, "jumped the stick's way (east)")
end)

test("a leap that comes down on land lies on its belly instead of spinning", function()
	local state = SwimStep.newState(CFrame.new(0, REST + 0.05, 0))
	state.airborne = true
	state.velocity = Vector3.new(0, -12, -15)
	state.drive = state.velocity
	local spun = false
	local s = swim(state, 1, function()
		return onBeach(Vector2.new(1, 1)) -- the stick that would spin it in the air
	end, function(_, after)
		spun = spun or after.spinRoll ~= 0 or after.spinPitch ~= 0
	end)
	check(s.onLand and not s.airborne and not spun, "spun on the ground")
end)

test("back under the swell it swims again, but a wave washing over doesn't", function()
	local surface = SwimStep.surfaceY(0, 0, T0)
	local beached = SwimStep.newState(CFrame.new(0, surface - 0.5 * C.LAND_WET * stats.length, 0))
	beached.onLand = true
	local frame = input()
	frame.ground = surface - 0.5 * C.LAND_WET * stats.length - stats.halfHeight
	local washed = SwimStep.step(beached, frame, stats, DT, SwimStep.newState(CFrame.new()))
	check(washed.onLand, "a wave over it set it swimming")
	local under = SwimStep.newState(CFrame.new(0, surface - 2 * C.LAND_WET * stats.length, 0))
	under.onLand = true
	local swum = SwimStep.step(under, input(), stats, DT, SwimStep.newState(CFrame.new()))
	check(not swum.onLand, "still on land under water")
end)

test("with its belly clear of the swell a shark is in the air, rising or not", function()
	-- held at the surface by a tug, a shark had swum on above it (2026-11-13)
	local surface = SwimStep.surfaceY(0, 0, T0)
	local above = SwimStep.newState(CFrame.new(0, surface + stats.halfHeight + 0.3, 0))
	above.velocity = Vector3.new(0, 0, -10)
	above.drive = above.velocity
	local frame = input(Vector2.new(0, 1))
	frame.pull = Vector3.new(0, 0, -5)
	frame.pullShare = 0.5
	local out = SwimStep.step(above, frame, stats, DT, SwimStep.newState(CFrame.new()))
	check(out.airborne, "swimming above the water")
	-- its middle just over the surface, not rising: it skims, as before
	local skimming = SwimStep.newState(CFrame.new(0, surface + 0.2 * stats.halfHeight, 0))
	skimming.velocity = Vector3.new(0, 0, -10)
	skimming.drive = skimming.velocity
	local skim = SwimStep.step(skimming, input(Vector2.new(0, 1)), stats, DT, SwimStep.newState(CFrame.new()))
	check(not skim.airborne, "a skim at the surface took off")
end)

test("growing moves a shark part of the way to how a shark built that size moves", function()
	local L = C.REFERENCE_LENGTH
	local base = SwimStep.stats(L)
	local grown = SwimStep.stats(3 * L, L)
	local built = SwimStep.stats(3 * L)
	-- Faster than its base, and short of a shark built that size.
	for _, key in { "swimSpeed", "boostSpeed", "dashSpeed", "maxSpeed", "leapMinRise", "hopHeight", "hopReach" } do
		check(grown[key] > base[key], key .. " should rise with growth")
		check(grown[key] < built[key], key .. " should stay under a shark built that size")
	end
	-- Turning slower than its base, and still quicker than a shark built that size: weighty, not a big shark.
	for _, key in { "turnRate", "airPitchRate", "airRollRate", "landTurnRate" } do
		check(grown[key] < base[key], key .. " should fall with growth")
		check(grown[key] > built[key], key .. " should stay over a shark built that size")
	end
	-- By the share: at a share of a half, tripling its length swims it as a shark √3 times as long.
	near(grown.swimSpeed, base.swimSpeed * (3 ^ C.GROWTH_MOVE_SHARE) ^ C.SPEED_SIZE_EXPONENT, 1e-6, "its swim speed")
	near(SwimStep.stats(L, L).swimSpeed, base.swimSpeed, 1e-9, "at its base it's as it was")
	near(grown.length, 3 * L, 1e-9, "its length")
	near(grown.skimDepth, 3 * base.skimDepth, 1e-9, "how deep it skims")
	near(grown.halfHeight, 3 * base.halfHeight, 1e-9, "how high it stands")
	local resized = SwimStep.stats(L, L)
	SwimStep.resize(resized, 3 * L)
	for key, value in grown do
		check(resized[key] == value, key .. " differs resized in place")
	end
	-- It really swims at that speed.
	local swim = SwimStep.newState(DEEP)
	for i = 1, 240 do
		local frame = input(Vector2.new(0, 1), false)
		frame.time = T0 + i * DT
		swim = SwimStep.step(swim, frame, grown, DT, SwimStep.newState(DEEP))
	end
	near(swim.velocity.Magnitude, grown.swimSpeed, 0.3, "its speed swimming")
	-- Easing a size in never jumps its top speed: a step of a thousandth of its length moves it by about a thousandth.
	local a, b = SwimStep.stats(2 * L, L), SwimStep.stats(2 * L, L)
	SwimStep.resize(b, 2.002 * L)
	check(math.abs(b.swimSpeed / a.swimSpeed - 1) < 1e-3, "a sliver of size is a sliver of speed")
end)

test("a shove moves the shark its way, turns its nose a little and never starts a half loop", function()
	local stats = SwimStep.stats(C.REFERENCE_LENGTH)
	local state = SwimStep.newState(DEEP)
	state.velocity = state.forward * stats.swimSpeed
	state.drive = state.velocity
	local start = state.forward
	local right = DEEP.RightVector
	-- Pushed back and to its right, with the stick held forward, for just under half a second.
	local shove = (right - start * 0.55).Unit * (1.6 * stats.swimSpeed)
	local from = state.position
	local flipped = false
	local top = 0
	local seconds = 0.45
	local steps = math.floor(seconds / DT)
	for i = 1, steps do
		local frame = input(Vector2.new(0, 1), false)
		frame.time = T0 + i * DT
		frame.aimLook, frame.aimRight = start, right
		frame.pull = shove
		frame.pullShare = 0.85 * math.sqrt(1 - i / steps)
		state = SwimStep.step(state, frame, stats, DT, SwimStep.newState(DEEP))
		state.position = state.position -- as physics would leave it
		flipped = flipped or state.flip ~= 0
		top = math.max(top, state.drive.Magnitude)
	end
	check(not flipped, "it started a half loop")
	check(top <= stats.maxSpeed + 1e-3, "it passed its top speed: " .. top)
	local moved = state.position - from
	check(moved:Dot(right) > 3, "it went to its right: " .. moved:Dot(right))
	local angle = math.deg(math.acos(math.clamp(state.forward:Dot(start), -1, 1)))
	check(angle > 15 and angle < 120, "its nose was yanked round some way: " .. angle)
end)

test("towed by a heavy bite, the stick still turns the nose, slower than free", function()
	local stats = SwimStep.stats(C.REFERENCE_LENGTH)
	local function turned(share: number): number
		local state = SwimStep.newState(DEEP)
		state.velocity = state.forward * stats.swimSpeed
		state.drive = state.velocity
		local start = state.forward
		local right = DEEP.RightVector
		for i = 1, math.floor(0.5 / DT) do
			local frame = input(Vector2.new(1, 0), false) -- the stick hard right
			frame.time = T0 + i * DT
			frame.aimLook, frame.aimRight = start, right
			if share > 0 then
				frame.pull = start * stats.swimSpeed -- dragged straight on
				frame.pullShare = share
			end
			state = SwimStep.step(state, frame, stats, DT, SwimStep.newState(DEEP))
		end
		return math.deg(math.acos(math.clamp(state.forward:Dot(start), -1, 1)))
	end
	local free, towed = turned(0), turned(0.94)
	check(towed > 10, "towed, the stick hardly turned it: " .. towed)
	check(towed < 0.8 * free, "towed, it turned about as fast as free: " .. towed .. " against " .. free)
end)

test("deep under the surface, skipping the waves changes nothing in the step", function()
	-- SwimStep.step uses the lowest the surface can be instead of working the waves out, once the shark is too deep for
	-- the surface to matter. Here the same module is loaded with that shortcut taken out, and both are run through
	-- random swims at every depth: every field of every step must come out the same.
	local fs = require("@lune/fs")
	local luau = require("@lune/luau")
	local source = fs.readFile("src/shared/Movement/SwimStep.luau")
	local patched, hits = string.gsub(
		source,
		"local surface = if input%.pull == nil",
		"local surface = if false and input.pull == nil",
		1
	)
	check(hits == 1, "the shortcut's line was found in SwimStep.luau (this spec edits it out)")
	local path = "src/shared/Movement/SwimStep"
	local function node(p)
		return setmetatable({ __path = p }, {
			__index = function(_, key)
				if key == "Parent" then
					return node(string.match(p, "^(.*)/[^/]*$") or ".")
				end
				return node(p .. "/" .. key)
			end,
		})
	end
	local plain = luau.load(patched, {
		debugName = "SwimStep without the shortcut",
		environment = {
			script = node(path),
			require = function(target)
				return Loader.require(target.__path)
			end,
			Vector3 = roblox.Vector3,
			Vector2 = roblox.Vector2,
			CFrame = roblox.CFrame,
		},
	})()
	local seed = 99
	local function random()
		seed = (seed * 1103515245 + 12345) % 2147483648
		return seed / 2147483648
	end
	local fields = {
		"position",
		"velocity",
		"drive",
		"forward",
		"up",
		"spinPitch",
		"spinRoll",
		"spinHeld",
		"flip",
		"airborne",
		"onLand",
		"hop",
		"meter",
		"boosting",
		"boostHeld",
		"sinceBoost",
	}
	local steps, deep, differing = 0, 0, 0
	local floor = SwimStep.surfaceFloor()
	for _, length in { 3, C.REFERENCE_LENGTH, 30, 80 } do
		local s = SwimStep.stats(length)
		for swimNo = 1, 12 do
			local depth = -(random() ^ 2) * 400 + 5
			local a = SwimStep.newState(CFrame.new(random() * 200, depth, random() * 200))
			local b = SwimStep.newState(CFrame.new())
			local a2, b2 = copy(a), copy(b)
			local move = Vector2.new(0, 1)
			local aim = LOOK
			for i = 1, 240 do
				if i % 30 == 1 then
					move = Vector2.new(2 * random() - 1, 2 * random() - 1)
					local up = 2 * random() - 1
					aim = Vector3.new(2 * random() - 1, up, 2 * random() - 1).Unit
				end
				local right = aim:Cross(Vector3.new(0, 1, 0))
				right = if right.Magnitude > 1e-3 then right.Unit else RIGHT
				local frame = {
					move = move,
					aimLook = aim,
					aimRight = right,
					boost = (i // 45) % 2 == 1,
					time = T0 + swimNo * 100 + i * DT,
					ground = if random() < 0.1 then a.position.Y - 2 else nil,
				}
				if a.position.Y < floor - 60 then
					deep += 1
				end
				SwimStep.step(a, frame, s, DT, b)
				plain.step(a2, frame, s, DT, b2)
				steps += 1
				for _, field in fields do
					if b[field] ~= b2[field] then
						differing += 1
						break
					end
				end
				a, b = b, a
				a2, b2 = b2, a2
			end
		end
	end
	check(steps > 10000 and deep > 2000, string.format("%d steps, %d of them deep", steps, deep))
	check(differing == 0, differing .. " steps came out different")
end)
