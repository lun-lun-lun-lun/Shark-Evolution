--!nocheck
-- Specs for growth and eating by size (wiki/systems/growth.md, wiki/systems/eating-and-bites.md) and the hunters'
-- stream (wiki/systems/hunters.md).

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local test, check, near = Harness.test, Harness.check, Harness.near

local EatConfig = Loader.require("src/shared/Eating/EatConfig.luau")
local Growth = Loader.require("src/shared/Eating/Growth.luau")
local HunterConfig = Loader.require("src/shared/Hunters/HunterConfig.luau")
local HunterCodec = Loader.require("src/shared/Hunters/HunterCodec.luau")
local FishConfig = Loader.require("src/shared/Fish/FishConfig.luau")
local SharkSizes = Loader.require("src/shared/Swim/SharkSizes.luau")

local C = EatConfig
local LEMON = 7.9
local body = Growth.body(LEMON, 11.5, 1)

test("tripling the length is two size classes up, and no more", function()
	check(Growth.classBonus(1) == 0, "base")
	check(Growth.classBonus(1.45) == 0, "just under one step")
	check(Growth.classBonus(C.TIER_STEP) == 1, "one step")
	check(Growth.classBonus(C.TIER_STEP ^ 2) == 2, "two steps")
	check(Growth.classBonus(C.MAX_SCALE) == 2, "the most")
	near(Growth.stepScale(body, C.GROWTH_STEPS), C.MAX_SCALE, 1e-9, "top step")
	near(Growth.stepScale(body, 0), 1, 1e-9, "bottom step")
end)

test("the growth fraction and mass round-trip, and stay in range", function()
	for _, g in { 0, 0.1, 0.5, 0.9, 1 } do
		near(Growth.fraction(body, Growth.massAt(body, g)), g, 1e-9, "g " .. g)
	end
	near(Growth.fraction(body, 0.5), 0, 1e-9, "below the base")
	near(Growth.fraction(body, 1000), 1, 1e-9, "above the cap")
	near(Growth.maxMass(body), 27, 1e-9, "cap")
end)

test("eating adds mass in proportion to the base, capped", function()
	local m = Growth.feed(body, 1, 11.5)
	near(m, 1 + C.FOOD_GAIN, 1e-9, "a meal of its own base mass")
	near(Growth.feed(body, 26.9, 1000), 27, 1e-9, "capped")
end)

test("the same prey is worth less to a bigger shark", function()
	local small = Growth.fraction(body, Growth.feed(body, 1, 0.085)) - Growth.fraction(body, 1)
	local bigMass = Growth.massAt(body, 0.7)
	local big = Growth.fraction(body, Growth.feed(body, bigMass, 0.085)) - 0.7
	check(small > 0 and big > 0, "both grow")
	check(big < small / 5, string.format("a reef fish at g 0.7 is worth %.5f against %.5f at the base", big, small))
end)

test("hunger takes a shark from the most to its base in HUNGER_TIME, and no further", function()
	local m = Growth.maxMass(body)
	local dt = 1 / C.HUNGER_HZ
	local t = 0
	while m > 1 + 1e-9 and t < 1000 do
		m = Growth.hunger(body, m, dt)
		t += dt
	end
	near(t, C.HUNGER_TIME, dt, "seconds to the base")
	near(Growth.hunger(body, 1, 10), 1, 1e-12, "never below the base")
end)

test("a hit bigger than the growth left kills", function()
	local m, killed = Growth.hurt(body, Growth.massAt(body, 0.5), 0.12)
	check(not killed, "survives")
	near(Growth.fraction(body, m), 0.38, 1e-9, "growth after the hit")
	local _, dead = Growth.hurt(body, Growth.massAt(body, 0.05), 0.08)
	check(dead, "a bigger hit kills")
	local _, deadAtBase = Growth.hurt(body, 1, 0.01)
	check(deadAtBase, "any hit kills at the base")
end)

test("reach: touching, in the cone, and not behind", function()
	local mouth, forward = Vector3.zero, Vector3.new(0, 0, -1)
	check(Growth.inReach(mouth, forward, LEMON, Vector3.new(0.5, 0, 0), 0.2, 0.5, 40), "touching from the side")
	check(Growth.inReach(mouth, forward, LEMON, Vector3.new(0, 0, -3), 0.2, 0.5, 40), "ahead")
	check(not Growth.inReach(mouth, forward, LEMON, Vector3.new(0, 0, -6), 0.2, 0.5, 40), "too far")
	check(not Growth.inReach(mouth, forward, LEMON, Vector3.new(3, 0, -1), 0.2, 0.5, 40), "outside the cone")
	check(not Growth.inReach(mouth, forward, LEMON, Vector3.new(0, 0, 3), 0.2, 0.5, 40), "behind")
end)

test("every fish species and hunter kind is prey with a class on the ladder, or below it", function()
	for _, name in FishConfig.ORDER do
		local p = C.PREY[name]
		check(p ~= nil, "no prey entry for " .. name)
		if p then
			check((p.class == 0 or C.TIERS[p.class] ~= nil) and p.mass > 0, name)
		end
	end
	for _, name in HunterConfig.ORDER do
		check(C.PREY[name] ~= nil, "no prey entry for hunter " .. name)
	end
end)

test("the ladder starts at S, and every shark's tier is on it", function()
	check(C.TIERS[1] == "S" and #C.TIERS == 13, "S first, 13 tiers")
	check(C.classOf("T") == nil and C.classOf("XS") == nil, "no T or XS")
	for _, name in SharkSizes.order do
		check(C.classOf(SharkSizes.tier(name)) ~= nil, name .. " is on the ladder")
	end
	check(SharkSizes.tier("lemon-shark") == "S" and SharkSizes.tier("spiny-dogfish") == "S", "T and XS sharks are S")
	near(SharkSizes.length("lemon-shark"), 7.76, 0.02, "and keep their built lengths")
end)

test("an S shark eats as M, then L, as it grows", function()
	local base = C.classOf("S")
	check(C.TIERS[base + Growth.classBonus(1)] == "S", "at its base")
	check(C.TIERS[base + Growth.classBonus(C.TIER_STEP)] == "M", "one step up")
	check(C.TIERS[base + Growth.classBonus(C.TIER_STEP ^ 2)] == "L", "two steps up")
	check(C.TIERS[base + Growth.classBonus(C.MAX_SCALE)] == "L", "at the most")
end)

test("every creature's size category comes from its length against the sharks", function()
	for name, p in C.PREY do
		local species = FishConfig.SPECIES[name]
		if species and not p.avatar and not SharkSizes.tier(name) then
			check(
				p.class == Growth.classOfLength(species.length),
				name .. " at " .. species.length .. " studs: " .. p.class
			)
		end
	end
	for _, name in { "shrimp-swarm", "reef-fish", "hermit-crab", "seagull", "sardine", "squid", "tuna", "sea-turtle" } do
		check(C.PREY[name].class == 0, name .. " is smaller than any shark")
	end
	for _, name in
		{
			"stingray",
			"barracuda",
			"lionfish",
			"orca",
			"swimmer",
			"beach-walker",
			"beach-idler",
			"diver",
			"mermaid",
			"siren",
		}
	do
		check(C.TIERS[C.PREY[name].class] == "S", name .. " is S")
	end
	check(C.TIERS[C.PREY["lemon-shark"].class] == "S", "an NPC shark is in its own tier")
	check(C.TIERS[C.PREY["great-white"].class] == "L", "and so is a bigger one")
end)

test("every shark sits on the rungs of its own tier", function()
	for _, name in SharkSizes.order do
		local tier = SharkSizes.tier(name)
		local length = SharkSizes.length(name)
		local rung = Growth.sharkRung(length)
		check(Growth.preyRung(length) == rung, name .. " is on one rung: " .. length)
		check(C.TIERS[math.max(rung - 2, 1)] == tier, name .. " (" .. tier .. ") on rung " .. rung)
	end
end)

test("one swallow can't take a shark up a class at once", function()
	local body = Growth.body(SharkSizes.length("lemon-shark"), SharkSizes.volume("lemon-shark"), 1)
	near(Growth.swallow(body, 1, C.PREY["ocean-sunfish"].mass), 1 + C.SWALLOW_GAIN, 1e-6, "a big meal is capped")
	near(
		Growth.swallow(body, 1, C.PREY["reef-fish"].mass),
		Growth.feed(body, 1, C.PREY["reef-fish"].mass),
		1e-6,
		"a small one isn't"
	)
	check(Growth.swallow(body, 1, 1e6) < C.TIER_STEP ^ 3, "under one class up")
end)

test("hunters: barracuda at S and M, mini-subs at M and L, and no class a shark can reach without one", function()
	local function hunts(letters: string): { string }
		local class, out = C.classOf(letters), {}
		for _, name in HunterConfig.ORDER do
			local power = HunterConfig.KINDS[name].power
			if class >= power[1] and class <= power[2] then
				table.insert(out, name)
			end
		end
		return out
	end
	check(table.concat(hunts("S"), " ") == "barracuda", "S")
	check(table.concat(hunts("M"), " ") == "barracuda mini-sub", "M")
	check(table.concat(hunts("L"), " ") == "mini-sub", "L")
	for _, letters in { "XL", "XXL", "SP", "SPL" } do
		check(table.concat(hunts(letters), " ") == "attack-sub", letters)
	end
	check(C.TIERS[C.needsClass(C.PREY.barracuda)] == "M", "a barracuda is eaten from M")
	-- the subs are vehicles: never bitten, only rammed (destruction, Vehicles; since 2026-11-13)
	check(C.PREY["mini-sub"].vehicle == true and C.PREY["attack-sub"].vehicle == true, "the subs are rammed")
end)

test("hunter snapshots round-trip, and bad packets are refused", function()
	local hunters = {
		{
			id = HunterCodec.id("mini-sub", 7),
			kind = "mini-sub",
			position = Vector3.new(-1200.3, -2400.6, 3071.9),
			forward = Vector3.new(0.6, -0.2, -0.77).Unit,
		},
		{
			id = HunterCodec.id("barracuda", 4095),
			kind = "barracuda",
			position = Vector3.new(5, -3, 2),
			forward = Vector3.new(0, 0, 1),
		},
	}
	local b = HunterCodec.encode(70000, 1234.5, hunters, 2)
	check(buffer.len(b) == HunterCodec.HEADER_SIZE + 2 * HunterCodec.RECORD_SIZE, "size")
	local s = HunterCodec.newSnapshot()
	check(HunterCodec.decode(b, s), "decodes")
	check(s.count == 2 and s.sequence == 70000 % 65536 and s.time == 1234.5, "header")
	for k, h in hunters do
		check(s.id[k] == h.id and s.kind[k] == h.kind, "id and kind " .. k)
		check((s.position[k] - h.position).Magnitude < 0.11, "position within 1/8 stud " .. k)
		check(s.forward[k]:Dot(h.forward) > 0.999, "heading " .. k)
	end
	local s2 = HunterCodec.newSnapshot()
	check(not HunterCodec.decode(buffer.create(15), s2), "a ragged packet")
	check(not HunterCodec.decode(buffer.create(5), s2), "a short packet")
	check(not HunterCodec.decode(buffer.create(10 + 10 * (HunterConfig.MAX_TOTAL + 1)), s2), "too many hunters")
	local nan = buffer.create(10)
	buffer.writef64(nan, 2, 0 / 0)
	check(not HunterCodec.decode(nan, s2), "a NaN time")
end)

test("a new size eases in: no jump, no overshoot, the same at any frame rate, and it arrives", function()
	local function run(from: number, to: number, fps: number, seconds: number): (number, number)
		local length, rate = from, 0
		for _ = 1, math.floor(seconds * fps + 0.5) do
			length, rate = Growth.easeLength(length, rate, to, 1 / fps)
		end
		return length, rate
	end
	local first = Growth.easeLength(10, 0, 12, 1 / 60)
	check(first - 10 < 0.01 * 2, string.format("the first frame jumped %.3f of the way", (first - 10) / 2))
	local atOne = run(10, 12, 60, 1)
	near((atOne - 10) / 2, 1 - (1 + C.GROW_EASE) * math.exp(-C.GROW_EASE), 0.01, "how far it's got in a second")
	check((atOne - 10) / 2 > 0.85, "most of the way in a second: " .. (atOne - 10) / 2)
	near(run(10, 12, 30, 0.5), run(10, 12, 240, 0.5), 1e-6, "the same at 30 and 240 frames a second")
	for _, goal in { 12, 8 } do
		local length, rate, t = 10, 0, 0
		local sign = if goal > 10 then 1 else -1
		while length ~= goal and t < 10 do
			local before = length
			length, rate = Growth.easeLength(length, rate, goal, 1 / 60)
			check(sign * (length - before) >= 0, "turned back at " .. length)
			check(sign * (goal - length) >= 0, "overshot to " .. length)
			t += 1 / 60
		end
		check(length == goal and rate == 0, "never arrived at " .. goal)
		check(t < 3, "took " .. t .. " s to " .. goal)
	end
end)

test("what's devoured whole is hit as a sphere: 1.2 times its body, as soon as any of it is in reach", function()
	near(Growth.devourRadius(2), 2.4, 1e-9, "the sphere's radius")
	local mouth, forward = Vector3.zero, Vector3.new(0, 0, -1)
	local function reaches(at: Vector3, radius: number): boolean
		return Growth.reachesSphere(mouth, forward, LEMON, at, radius, 0.4, 40)
	end
	check(reaches(Vector3.new(0, 0, -5), 2), "ahead, its near side in reach")
	check(not reaches(Vector3.new(0, 0, -6), 2), "ahead and too far")
	check(reaches(Vector3.new(2, 0, 2), 2), "touching the mouth, from behind")
	check(not reaches(Vector3.new(0, 0, 3.5), 2), "behind, not touching")
	-- Its middle is well outside the cone, but the sphere reaches into it: a spine's point wouldn't count.
	local beside = Vector3.new(3, 0, -1)
	check(reaches(beside, 2), "its middle beside the cone, the sphere in it")
	check(not Growth.inReach(mouth, forward, LEMON, beside, 2, 0.4, 40), "where a point's test says no")
	check(not reaches(beside, 1), "a smaller sphere doesn't reach")
	for _, mode in { "snap", "swallow" } do
		check(Growth.isWhole(mode), mode .. " is whole")
	end
	for _, mode in { "ignore", "tussle", "nick", "needs" } do
		check(not Growth.isWhole(mode), mode .. " isn't whole")
	end
end)

test("NPC sharks' hit spheres come from their own bodies", function()
	local white = FishConfig.SPECIES["great-white"].standIn
	near(white.X, 0.7, 0.02, "a great white's width")
	near(white.Y, 0.62, 0.02, "and height")
	local frilled = FishConfig.SPECIES["frilled-shark"].standIn
	near(frilled.X, 0.17, 0.02, "a frilled shark's width")
	check(
		HunterConfig.bodyRadius(HunterConfig.KINDS.barracuda) > 0.5 * HunterConfig.KINDS.barracuda.length,
		"a hunter's"
	)
end)

test("what's drawn bigger than it is is never torn, so no torn mesh has to match it", function()
	for name, species in FishConfig.SPECIES do
		if not species.drawScale then
			continue
		end
		local prey = C.PREY[name]
		for _, shark in SharkSizes.order do
			local base = SharkSizes.length(shark)
			for _, scale in { 1, 1.5, 3 } do
				local length = base * scale
				local class = (EatConfig.classOf(SharkSizes.tier(shark)) or 1) + Growth.classBonus(scale)
				local mode = Growth.eatMode(length, SharkSizes.volume(shark, length), class, species.length, prey)
				check(
					mode ~= "tussle" and mode ~= "nick",
					string.format("%s at %.1f studs would %s a %s", shark, length, mode, name)
				)
			end
		end
	end
end)

test("hunger's drain is told to clients in steps the ring never takes for a hit", function()
	-- The ring flashes for a drop of more than RING_HIT of the way through a size class at once (SizeRing.set). A class
	-- is ln(TIER_STEP) / ln(MAX_SCALE) of growth, and the last one is what's left over.
	local class = math.log(C.TIER_STEP) / math.log(C.MAX_SCALE)
	local shortest = math.min(class, 1 - math.floor(1 / class + 1e-9) * class)
	check(shortest > 0.2, "the shortest class is " .. shortest .. " of growth")
	local hit = C.RING_HIT * shortest
	local worst, told, ticks = 0, 0, 0
	for _, start in { 1, 0.93, 0.71, 0.4097, 0.333, 0.05 } do
		local mass = Growth.massAt(body, start)
		local shown = Growth.told(Growth.fraction(body, mass), -1, false) :: number
		for _ = 1, C.HUNGER_TIME * C.HUNGER_HZ do
			mass = Growth.hunger(body, mass, 1 / C.HUNGER_HZ)
			local g = Growth.fraction(body, mass)
			ticks += 1
			local now = Growth.told(g, shown, true)
			if now then
				if now > 0 then
					worst = math.max(worst, shown - now)
				end
				told += 1
				shown = now
			end
			if g <= 0 then
				check(shown == 0, "the bottom is told exactly: " .. shown)
				break
			end
		end
	end
	check(worst < hit, string.format("the biggest step told is %.4f; the ring takes %.4f for a hit", worst, hit))
	check(told <= 0.55 * ticks, string.format("told %d times in %d ticks", told, ticks))
	-- an eat or a hit is told at once, to the thousandth
	check(Growth.told(0.5004, 0.5, false) == nil and Growth.told(0.5006, 0.5, false) == 0.501, "a small eat is told")
	check(Growth.told(0.4, 0.5, true) == 0.4, "a big drop is told while draining too")
end)
