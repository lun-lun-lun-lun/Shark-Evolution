--!nocheck
-- Specs for where a device's quality level starts and for its memory budget (wiki/systems/rendering.md, Quality
-- levels): QualityStart against made-up devices' signals, and MemoryWatch against made-up memory over time.

local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local QualityStart = Loader.require("src/shared/Perf/QualityStart.luau")
local MemoryWatch = Loader.require("src/shared/Perf/MemoryWatch.luau")

local function device(overrides)
	local s = { displaySize = "Medium", preferredInput = "KeyboardAndMouse", touch = false, keyboard = true, saved = 0 }
	for k, v in overrides or {} do
		s[k] = v
	end
	return s
end

test("under Automatic, a computer starts at the top and a phone, tablet or TV one under it", function()
	local level, most = QualityStart.pick(device())
	check(level == 3 and most == 3, ("computer: %d, at most %d"):format(level, most))
	level, most =
		QualityStart.pick(device({ displaySize = "Small", preferredInput = "Touch", touch = true, keyboard = false }))
	check(level == 2 and most == 3, ("phone: %d, at most %d"):format(level, most))
	level = QualityStart.pick(device({ displaySize = "Large", preferredInput = "Gamepad", keyboard = false }))
	check(level == 2, "TV: " .. level)
	-- A laptop with a touch screen plays as a computer; a tablet with a keyboard still has a Small screen.
	level = QualityStart.pick(device({ touch = true }))
	check(level == 3, "touch laptop: " .. level)
	level = QualityStart.pick(device({ displaySize = "Small", touch = true, keyboard = true }))
	check(level == 2, "tablet with a keyboard: " .. level)
	-- Where the screen's kind can't be read: touch without a keyboard is a phone. (Built whole: a nil in an override
	-- table leaves the default in place.)
	level = QualityStart.pick({ touch = true, keyboard = false, saved = 0 })
	check(level == 2, "unknown screen, touch only: " .. level)
	level = QualityStart.pick({ touch = false, keyboard = true, saved = 0 })
	check(level == 3, "unknown screen, keyboard: " .. level)
end)

test("a Roblox graphics level set by hand picks the start and holds the level at most one over it", function()
	local want = { [1] = 0, [2] = 0, [3] = 0, [4] = 1, [5] = 1, [6] = 2, [7] = 2, [8] = 3, [9] = 3, [10] = 3 }
	for saved, level in want do
		for _, s in { device({ saved = saved }), device({ saved = saved, displaySize = "Small", touch = true }) } do
			local start, most = QualityStart.pick(s)
			check(start == level, ("graphics %d: started at %d"):format(saved, start))
			check(most == math.min(level + 1, 3), ("graphics %d: at most %d"):format(saved, most))
		end
	end
end)

test("a phone or tablet in the hand is more than a Small screen: a small window on a computer is a computer", function()
	local function handheld(overrides)
		return QualityStart.handheld(device(overrides))
	end
	check(handheld({ displaySize = "Small", touch = true, keyboard = false, motion = true }), "a phone")
	check(handheld({ displaySize = "Small", touch = true, keyboard = false }), "a phone whose sensors weren't read")
	check(handheld({ displaySize = "Small", touch = true, keyboard = true, motion = true }), "a tablet with a keyboard")
	-- Test1 in Studio, 2026-11-23: a Small viewport, a mouse and a keyboard
	check(not handheld({ displaySize = "Small" }), "a small window on a computer")
	check(not handheld({ displaySize = "Small", touch = true, keyboard = true, motion = false }), "a touch laptop's")
	check(not handheld({ displaySize = "Medium", touch = true, keyboard = true }), "a touch laptop")
	check(not handheld({ displaySize = "Large", touch = false, keyboard = false }), "a TV")
	-- where the screen's kind can't be read, touch without a keyboard is a phone, as it starts as one
	check(QualityStart.handheld({ touch = true, keyboard = false, saved = 0 }), "unknown screen, touch only")
	check(not QualityStart.handheld({ touch = false, keyboard = true, saved = 0 }), "unknown screen, keyboard")
end)

-- Feeds a watch `mb(t)` every two seconds for `seconds`, with the device drawing at the highest level it allows.
-- Returns the level it ends at, the lowest it went, and how many times the level changed.
local function feed(watch, seconds, mb)
	local level, t = watch.ceiling, 0
	local lowest = level
	local changes = 0
	while t < seconds do
		t += 2
		local allowed = watch:step(2, mb(t), level)
		if allowed ~= level then
			changes += 1
		end
		level = allowed
		lowest = math.min(lowest, level)
	end
	return level, lowest, changes
end

test("memory under the soft line holds nothing down", function()
	local watch = MemoryWatch.new(1000, 1250, 3)
	local level = feed(watch, 300, function()
		return 800
	end)
	check(level == 3 and not watch:tight(), "level " .. level)
end)

test("over the soft line the level is held down a step at a time, and let up slowly once it's back under", function()
	local watch = MemoryWatch.new(1000, 1250, 3)
	-- 1,080 MB for two minutes: held down a level, then another every 20 s while it stays over
	local level, lowest = feed(watch, 120, function()
		return 1080
	end)
	check(lowest < 3 and watch:tight(), "held down: " .. lowest)
	check(level == 0, "and further while it stays over: " .. level)
	-- Back to 700: not at once, then a level a minute
	level = feed(watch, 30, function()
		return 700
	end)
	check(level == 0, "not let up at once: " .. level)
	level = feed(watch, 300, function()
		return 700
	end)
	check(level == 3, "back at the top in a few minutes: " .. level)
end)

test("over the hard line it's held at the bottom at once", function()
	local watch = MemoryWatch.new(1000, 1250, 3)
	local level = feed(watch, 20, function()
		return 1400
	end)
	check(level == 0, "level " .. level)
end)

test("a moment over the soft line isn't memory running out", function()
	local watch = MemoryWatch.new(1000, 1250, 3)
	-- one reading of 1,200 among 900s: smoothed, it never stays over for long
	local level = feed(watch, 120, function(t)
		return if t == 40 then 1200 else 900
	end)
	check(level == 3, "level " .. level)
end)

test("no reading holds nothing down", function()
	local watch = MemoryWatch.new(1000, 1250, 3)
	local level = feed(watch, 60, function()
		return 0
	end)
	check(level == 3 and not watch:tight(), "level " .. level)
end)

-- The lines by kind of device (the user's phone, 2026-11-23: "the setting for graphics says Low (due to memory)").
test(
	"a phone's or tablet's memory lines go by how fast it steps the loop: a new one's are well over an old one's",
	function()
		local function linesOf(small, displaySize, ns)
			local kind = MemoryWatch.kind(small, displaySize, ns)
			local lines = MemoryWatch.LINES[kind]
			return kind, lines[1], lines[2]
		end
		-- measured: an iPhone 17 Pro Max, 14.3 ns a step
		local kind, soft, hard = linesOf(true, "Small", 14.3)
		check(kind == "newest" and soft >= 1700 and hard > soft, ("14.3 ns: %s, %d and %d"):format(kind, soft, hard))
		-- scaled from it: an A15 about 24, an A13 about 32, an A9 about 86
		kind, soft = linesOf(true, "Small", 24)
		check(kind == "recent" and soft >= 1350 and soft < 1700, ("24 ns: %s, %d"):format(kind, soft))
		local older, olderSoft, olderHard = linesOf(true, "Small", 32)
		check(older == "older", "32 ns: " .. older)
		kind = linesOf(true, "Small", 86)
		check(kind == "older", "86 ns: " .. kind)
		-- an old phone's hard line is at Roblox's own figure of 1.3 GB or under, and its soft line over what a phone
		-- reads in a nearly bare place (920 to 1,017 MB on the one measured)
		check(olderHard <= 1300 and olderSoft > 1017, ("older: %d and %d"):format(olderSoft, olderHard))
		-- a loop that couldn't be timed is an old phone's: the mistake is towards the strict lines
		for _, ns in { 0, -1 } do
			kind = linesOf(true, "Small", ns)
			check(kind == "older", ("%s ns: %s"):format(tostring(ns), kind))
		end
		-- anything else goes by its screen, whatever its loop
		kind = linesOf(false, "Large", 14)
		check(kind == "tv", "a TV: " .. kind)
		kind = linesOf(false, "Medium", 90)
		check(kind == "computer", "a computer: " .. kind)
		kind = linesOf(false, nil, 0)
		check(kind == "computer", "an unknown screen that isn't a phone: " .. kind)
		-- every kind has its lines, the hard one over the soft
		for name, lines in MemoryWatch.LINES do
			check(#lines == 2 and lines[2] > lines[1], name .. "'s lines")
		end
	end
)

test(
	"the developer's phone, as its memory test read it, is held at nothing where the old lines held it for good",
	function()
		-- Measured 2026-11-23 (tools/perf/phone-memtest-2026-11-23.json): 768 MB with the game at rest, and its loop timed
		-- at 21.3 ns at best in the game and 27.7 in one long run, which make it "recent" (its bench time, 14.3, would make
		-- it "newest": a phone is read as too old, never as too new).
		local kind = MemoryWatch.kind(true, "Small", 21.3)
		check(kind == "recent", "21.3 ns: " .. kind)
		check(MemoryWatch.kind(true, "Small", 27.7) == "recent", "27.7 ns, its slowest long run")
		check(MemoryWatch.kind(true, "Small", 14.3) == "newest", "14.3 ns, its bench")
		local lines = MemoryWatch.LINES[kind]
		local watch = MemoryWatch.new(lines[1], lines[2], 3)
		-- at rest: nothing held, and not tight
		local level, lowest = feed(watch, 600, function()
			return 768
		end)
		check(level == 3 and lowest == 3 and not watch:tight(), ("at rest: %d, lowest %d"):format(level, lowest))
		-- A spell of play: up over the old soft line (1,000 MB) to 1,200 in five minutes, ten minutes there, and then
		-- what play loaded stays loaded, 920 MB, over the old way back up (850).
		local function play(t)
			return if t < 300 then 768 + (1200 - 768) * t / 300 elseif t < 900 then 1200 else 920
		end
		level, lowest = feed(watch, 1800, play)
		check(level == 3 and lowest == 3 and not watch:tight(), ("through play: %d, lowest %d"):format(level, lowest))
		-- the lines every phone had until 2026-11-23: the same spell takes it to the bottom, and it never comes back
		local was = MemoryWatch.new(1000, 1250, 3)
		level = feed(was, 1800, play)
		check(level == 0, "the old lines left it at " .. level)
		-- an old phone through the same spell is held down while it's over its own line, and let back up after
		local older = MemoryWatch.LINES.older
		local old = MemoryWatch.new(older[1], older[2], 3)
		level, lowest = feed(old, 1800, play)
		check(lowest < 3 and level == 3, ("an old phone: lowest %d, ends at %d"):format(lowest, level))
	end
)

test("a device that turns out newer than it looked gets its new lines and back what the old ones held down", function()
	local older, newest = MemoryWatch.LINES.older, MemoryWatch.LINES.newest
	local watch = MemoryWatch.new(older[1], older[2], 3)
	local level = feed(watch, 60, function()
		return 1400
	end)
	check(level == 0, "held at the bottom on the old lines: " .. level)
	watch:setLines(newest[1], newest[2])
	check(watch.ceiling == 3 and not watch:tight(), "given back at once: " .. watch.ceiling)
	level = feed(watch, 120, function()
		return 1400
	end)
	check(level == 3, "and not held down again: " .. level)
	-- the same lines again change nothing
	level = feed(watch, 60, function()
		return 2700
	end)
	check(level == 0, "over its own hard line: " .. level)
	watch:setLines(newest[1], newest[2])
	check(watch.ceiling == 0, "the same lines give nothing back: " .. watch.ceiling)
end)

test("a level let back up that has to be held down again waits twice as long the next time", function()
	-- A level that costs more than the ease: at the bottom the device reads 850, well under the soft line of 1,000,
	-- and one level up turns on something of 200 MB (shadow maps, say), which puts it over. Let up, it's held down
	-- again within the half minute, and without the longer waits it would come and go every minute and a half.
	local watch = MemoryWatch.new(1000, 1250, 3)
	local level = 3
	local ups: { number } = {}
	local t = 0
	while t < 3600 do
		t += 2
		local allowed = watch:step(2, 850 + (if level >= 1 then 200 else 0) + 10 * level, level)
		if allowed > level then
			table.insert(ups, t)
		end
		level = allowed
	end
	check(#ups >= 2, "it was let up " .. #ups .. " times")
	-- the waits between one let-up and the next grow: each is at least as long as the last, and the last is long
	local grew = true
	for i = 3, #ups do
		if ups[i] - ups[i - 1] < ups[i - 1] - ups[i - 2] - 30 then
			grew = false
		end
	end
	check(grew, "the waits between let-ups shrank: " .. table.concat(ups, " "))
	check(#ups <= 12, "let up " .. #ups .. " times in an hour")
	-- and a level that lasts is let up at the ordinary pace again afterwards
	local calm = MemoryWatch.new(1000, 1250, 3)
	feed(calm, 60, function()
		return 1100
	end)
	local back, _, changes = feed(calm, 600, function()
		return 700
	end)
	check(back == 3 and changes == 3, ("back at %d in %d steps"):format(back, changes))
end)
