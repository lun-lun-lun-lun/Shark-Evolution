--!nocheck
-- Specs for the quality governor (wiki/systems/rendering.md, Quality levels): it runs against made-up devices, each a
-- frame time per level with some noise, and must settle on the right level without flapping.

local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local Governor = Loader.require("src/shared/Perf/Governor.luau")

-- A made-up device: `ms[level]` is the frame it can draw at each level (index 1 is level 0), `cap` the frame rate it's
-- held to (60 unless given), `noise` how far its frames stray, as a share. Runs `seconds` and returns the governor,
-- the levels it was at each second, and the mean frame rate over the last 30 seconds.
local function run(ms, seconds, start, options)
	options = options or {}
	local cap = options.cap or 60
	local noise = options.noise or 0.04
	local g = options.governor or Governor.new(3, start)
	local seed = options.seed or 12345
	local function random()
		seed = (seed * 1103515245 + 12345) % 2147483648
		return seed / 2147483648
	end
	local t, nextSecond = 0, 1
	local levels = {}
	local lateFrames, lateTime = 0, 0
	while t < seconds do
		local work = ms[g.level + 1] / 1000
		if options.heatAfter and t > options.heatAfter then
			work *= options.heat
		end
		work *= 1 + noise * (2 * random() - 1)
		-- the display shows whole refreshes: a frame is ready at the next one after its work
		local refresh = 1 / cap
		local dt = math.max(refresh, math.ceil(work / refresh - 1e-9) * refresh)
		if options.unsynced then
			dt = math.max(work, refresh)
		end
		if options.hitchEvery and math.floor((t + dt) / options.hitchEvery) > math.floor(t / options.hitchEvery) then
			dt = 0.6
		end
		-- a stumble: one frame of a tenth of a second, short enough to count as a frame
		if
			options.stumbleEvery
			and math.floor((t + dt) / options.stumbleEvery) > math.floor(t / options.stumbleEvery)
		then
			dt = 0.1
		end
		-- the scene gets heavier for `heavyFor` seconds in every `heavyEvery`
		if options.heavyEvery and t % options.heavyEvery < options.heavyFor then
			dt *= options.heavy
		end
		g:step(dt)
		t += dt
		if t >= nextSecond then
			table.insert(levels, g.level)
			nextSecond += 1
		end
		if t > seconds - 30 then
			lateFrames += 1
			lateTime += dt
		end
	end
	return g, levels, lateFrames / lateTime
end

test("a device that holds 60 at every level ends at the top and stays", function()
	local g, levels = run({ 6, 8, 10, 12 }, 120, 2)
	check(g.level == 3, "level " .. g.level)
	check(g.changes == 1, "one change, up from where it started: " .. g.changes)
	check(levels[#levels - 60] == 3, "there within a minute")
end)

test("a weak phone comes down to the level that holds a steady 60, and doesn't flap", function()
	-- 25 fps at the top, 34 a level down, 52 at level 1, 60 at the bottom. 52 is a frame missed every eighth: until
	-- 2026-11-12 it was let stay there (anything over 48 was), now it aims for 60.
	local g, levels, fps = run({ 15, 19, 29, 40 }, 600, 3, { unsynced = true, noise = 0.12 })
	check(g.level == 0, "level " .. g.level)
	check(levels[25] == 0, "down within 25 s: " .. levels[25])
	check(fps > 57, string.format("holding %.1f fps at the end", fps))
	check(g.changes <= 8, "changes in 10 minutes: " .. g.changes)
end)

test("a level at 55 fps or more is kept: aiming for 60 isn't flapping over a frame now and then", function()
	-- 17.5 ms at the top, with noise: about 55-58 fps there
	local g, _, fps = run({ 9, 12, 15, 17.5 }, 600, 3, { unsynced = true, noise = 0.06 })
	check(g.level >= 2, "level " .. g.level)
	check(g.changes <= 6, "changes in 10 minutes: " .. g.changes)
	check(fps > 54, string.format("holding %.1f fps at the end", fps))
end)

test("a ceiling holds the level under it, locks nothing, and the level climbs back once it lifts", function()
	local g = Governor.new(3, 3)
	local function seconds(s)
		for _ = 1, math.floor(s * 60) do
			g:step(1 / 60)
		end
	end
	seconds(20)
	check(g.level == 3, "at the top first: " .. g.level)
	g:setCeiling(1)
	check(g.level == 1, "held at once: " .. g.level)
	seconds(60)
	check(g.level == 1, "and stays under it, however well it runs: " .. g.level)
	check(next(g.lockedUntil) == nil, "nothing was locked for it")
	g:setCeiling(3)
	seconds(45)
	check(g.level == 3, "back at the top within 45 s of the ceiling lifting: " .. g.level)
end)

test("a phone that can't hold 48 anywhere stays at the bottom", function()
	local g, levels = run({ 30, 36, 44, 52 }, 300, 2, { unsynced = true, noise = 0.15 })
	check(g.level == 0, "level " .. g.level)
	check(levels[#levels - 100] == 0, "and was there long before the end")
end)

test("a device held to 30 isn't taken for a struggling one: it gets its level back", function()
	-- every level takes well under a 30th of a second: the rate never moves
	local g, levels = run({ 6, 8, 10, 12 }, 180, 2, { cap = 30, noise = 0.03 })
	check(g.level == 3, "level " .. g.level)
	check(math.abs(g.rate - 30) < 1.5, string.format("its rate is taken as %.1f", g.rate))
	check(levels[60] >= 2, "back within a minute: " .. levels[60])
	check(g.changes <= 5, "changes: " .. g.changes)
end)

test("held to 30 and struggling at the top, it still comes down", function()
	-- 50 ms at the top: under the cap, 20 fps; fine at level 2
	local g = run({ 8, 12, 20, 50 }, 300, 3, { cap = 30, noise = 0.03 })
	check(g.level == 2, "level " .. g.level)
end)

test("a phone that heats up after a while comes down then", function()
	local g, levels = run({ 6, 8, 11, 14 }, 400, 2, { unsynced = true, noise = 0.08, heatAfter = 150, heat = 1.9 })
	check(levels[140] == 3, "at the top while cool: " .. levels[140])
	-- hot, the top takes 26.6 ms (37 fps) and level 2 takes 20.9 (48 fps): level 1 holds
	check(g.level <= 2, "down once hot: " .. g.level)
end)

test("hitches say nothing about the rate", function()
	local g = run({ 6, 8, 10, 12 }, 200, 3, { hitchEvery = 4 })
	check(g.level == 3 and g.changes == 0, string.format("level %d after %d changes", g.level, g.changes))
end)

test("a level that didn't hold is left alone longer each time", function()
	-- level 2 is just too slow (45 fps), level 1 is fine: it tries 2 again now and then, not every 12 s
	local g = run({ 10, 14, 22, 30 }, 900, 3, { unsynced = true, noise = 0.05 })
	check(g.level == 1 or g.level == 2, "level " .. g.level)
	check(g.changes <= 12, "changes in 15 minutes: " .. g.changes)
end)

test("held to 30 with a stumble every couple of seconds, it still gets its level back", function()
	-- A frame of a tenth of a second every couple of seconds: the bottom is looked at again until the rate shows, so a
	-- stumble at the wrong moment doesn't leave a held device at the bottom for good. (It may not climb past where it
	-- started: a stumble every 2 s keeps the rate from looking sure enough to try the next level up.)
	for _, every in { 2, 2.3, 3.1 } do
		local g, levels = run({ 6, 8, 10, 12 }, 240, 2, { cap = 30, noise = 0.03, stumbleEvery = every })
		check(g.level >= 2, string.format("a stumble every %.1f s: level %d", every, g.level))
		check(math.abs(g.rate - 30) < 3.5, string.format("its rate is taken as %.1f", g.rate))
		check(levels[120] >= 2, "back within two minutes: " .. levels[120])
	end
end)

test("a device whose rate doesn't answer to the level keeps its looks, however the scene comes and goes", function()
	-- 45 fps at every level (its graphics chip is the limit, not this game's scripts), about 34 while the scene is heavy.
	-- Going down buys it nothing, so it should be at the top most of the time, and not be taken down and back each time.
	for _, spell in { { 60, 20 }, { 90, 40 }, { 30, 10 }, { 25, 6 } } do
		local g, levels = run(
			{ 22, 22, 22, 22 },
			900,
			3,
			{ unsynced = true, noise = 0.04, heavyEvery = spell[1], heavyFor = spell[2], heavy = 1.35 }
		)
		local top = 0
		for _, level in levels do
			top += if level == 3 then 1 else 0
		end
		local what = string.format("heavy for %d s in every %d", spell[2], spell[1])
		check(top >= 0.6 * #levels, string.format("%s: at the top %d%% of the time", what, 100 * top / #levels))
		-- Each time down and back is four changes; unthrottled, that's most heavy spells.
		check(g.changes <= 24, string.format("%s: %d changes in 15 minutes", what, g.changes))
	end
	-- and with nothing changing, one look down and it's back for good
	local g, levels = run({ 22, 22, 22, 22 }, 300, 3, { unsynced = true, noise = 0.04 })
	check(g.level == 3 and g.changes <= 4, string.format("steady: level %d after %d changes", g.level, g.changes))
	check(math.abs(g.rate - 45) < 3, string.format("its rate is taken as %.1f", g.rate))
end)
