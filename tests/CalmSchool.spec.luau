--!nocheck
-- Specs for the calm schools and their records (wiki/systems/fish-simulation.md, Tier A: calm schools, Records).

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local test, check, near = Harness.test, Harness.check, Harness.near

local CalmSchool = Loader.require("src/shared/Fish/CalmSchool.luau")
local FishConfig = Loader.require("src/shared/Fish/FishConfig.luau")
local SchoolCodec = Loader.require("src/shared/Fish/SchoolCodec.luau")

local T0 = 1762000000.25 -- a server time like today's

local function record(species, count, speed)
	return {
		id = 7,
		species = species,
		count = count,
		seed = 0xC0FFEE,
		spawnTime = T0,
		center = Vector3.new(120, -30, -45),
		radiusX = 30,
		radiusZ = 22,
		rise = 3,
		yaw = 0.7,
		speed = speed or 5,
		alive = CalmSchool.fullMask(count),
	}
end

local function evaluate(school, t)
	local pos, dir = {}, {}
	CalmSchool.evaluate(school, t, pos, dir)
	return pos, dir
end

test("hash32 matches its golden values (a change here moves every fish on old clients)", function()
	-- From an independent implementation of MurmurHash3's finaliser over seed xor (i + 1) * 0x9E3779B1.
	local golden = {
		{ 0, 0, 301794027 },
		{ 1, 0, 2980047484 },
		{ 0, 1, 3140136926 },
		{ 20261101, 0, 3980059719 },
		{ 20261101, 63, 2245504966 },
		{ 0xFFFFFFFF, 5, 213818781 },
		{ 123456789, 1024, 3081064194 },
	}
	for _, g in golden do
		local h = CalmSchool.hash32(g[1], g[2])
		check(h == g[3], string.format("hash32(%d, %d) = %d, expected %d", g[1], g[2], h, g[3]))
	end
end)

test("draws are spread evenly over [0, 1)", function()
	local sum, lo, hi = 0, 1, 0
	local buckets = table.create(10, 0)
	for i = 0, 9999 do
		local u = CalmSchool.unit(0xC0FFEE, i, i % 16)
		sum += u
		lo, hi = math.min(lo, u), math.max(hi, u)
		local b = math.floor(u * 10) + 1
		buckets[b] += 1
	end
	near(sum / 10000, 0.5, 0.01, "mean")
	check(lo >= 0 and hi < 1, "out of range")
	for b = 1, 10 do
		check(math.abs(buckets[b] - 1000) < 120, "bucket " .. b .. " holds " .. buckets[b])
	end
end)

test("the same record gives the same fish, wherever and whenever it's asked", function()
	local a = CalmSchool.new(record("sardine", 5))
	local b = CalmSchool.new(record("sardine", 5))
	-- b is asked out of order and more often: there's no state to drift.
	for _, t in { T0 + 50, T0 + 3, T0 + 1000.5 } do
		evaluate(b, t + 7)
		local pa, da = evaluate(a, t)
		local pb, db = evaluate(b, t)
		for i = 1, 28 do
			check(pa[i] == pb[i] and da[i] == db[i], "fish " .. i .. " differs at t0 + " .. (t - T0))
		end
	end
end)

test("one fish asked alone is exactly the fish the whole school gives (eat claims ask alone)", function()
	for _, name in FishConfig.ORDER do
		local species = FishConfig.SPECIES[name]
		local count = math.min(species.count[2], FishConfig.MAX_COUNT)
		local school = CalmSchool.new(record(name, count, species.speed * species.length))
		for _, t in { T0, T0 + 3.7, T0 + 250.125 } do
			local pos, dir = evaluate(school, t)
			for i = 1, count do
				local p, d = CalmSchool.fish(school, i, t)
				check(p == pos[i] and d == dir[i], name .. " fish " .. i .. " differs alone at t0 + " .. (t - T0))
			end
		end
	end
end)

test("a scattered school: alone or whole the same, and untouched before and after its scatter", function()
	for _, name in FishConfig.ORDER do
		local species = FishConfig.SPECIES[name]
		local count = math.min(species.count[2], FishConfig.MAX_COUNT)
		local speed = species.speed * species.length
		local plain = CalmSchool.new(record(name, count, speed))
		local school = CalmSchool.new(record(name, count, speed))
		local at = T0 + 40
		local origin = CalmSchool.anchor(school, at) + Vector3.new(-12, 2, 5)
		CalmSchool.scatter(school, at, origin, 0xBEEF, CalmSchool.scatterDistance(species))
		for _, u in { -0.5, 0, 0.05, 0.3, 1.1, 2.5, 3.9, FishConfig.SCATTER_TIME, FishConfig.SCATTER_TIME + 2 } do
			local t = at + u
			local pos, dir = evaluate(school, t)
			for i = 1, count do
				local p, d = CalmSchool.fish(school, i, t)
				check(p == pos[i] and d == dir[i], name .. " scattered fish " .. i .. " differs alone at u " .. u)
			end
			if u <= 0 or u >= FishConfig.SCATTER_TIME then
				local base = evaluate(plain, t)
				for i = 1, count do
					check(
						pos[i] == base[i],
						name .. " fish " .. i .. " is off its place outside its scatter, at u " .. u
					)
				end
			end
		end
	end
end)

test("scattering fish dart sideways away from the shark, keep away, and ease back", function()
	local sardine = FishConfig.SPECIES.sardine
	local plain = CalmSchool.new(record("sardine", 5))
	local school = CalmSchool.new(record("sardine", 5))
	local at = T0 + 12
	local mouth = CalmSchool.anchor(school, at) + Vector3.new(6, 1, -2)
	local distance = CalmSchool.scatterDistance(sardine)
	CalmSchool.scatter(school, at, mouth, 77, distance)
	local least = distance * (1 - FishConfig.SCATTER_JITTER)
	local base, out = evaluate(plain, at + 1), evaluate(school, at + 1)
	local _, heading = evaluate(school, at + 0.1)
	local baseSoon, outSoon = evaluate(plain, at + 0.1), evaluate(school, at + 0.1)
	for i = 1, 5 do
		local moved = out[i] - base[i]
		near(moved.Y, 0, 1e-9, "fish " .. i .. " darts sideways")
		check(moved.Magnitude > 0.9 * least, "fish " .. i .. " darts far: " .. moved.Magnitude)
		check((out[i] - mouth).Magnitude > (base[i] - mouth).Magnitude, "fish " .. i .. " ends up further off")
		local way = outSoon[i] - baseSoon[i]
		check(heading[i]:Dot(way.Unit) > 0.5, "fish " .. i .. " faces where it darts")
	end
	-- Still away near the end of the hold, a little; back in place at the end, and widened bounds only meanwhile.
	local held = evaluate(school, at + FishConfig.SCATTER_HOLD)
	local heldBase = evaluate(plain, at + FishConfig.SCATTER_HOLD)
	check((held[1] - heldBase[1]).Magnitude > 0.9 * least, "keeps away through the hold")
	check(CalmSchool.scatterReach(school, at + 1) >= least, "reach while it lasts")
	check(CalmSchool.scatterReach(school, at - 0.1) == 0 and CalmSchool.scatterReach(school, at + 5) == 0, "none after")
	-- The share it's out, and how fast that changes, agree with each other.
	for _, u in { 0.2, 1, 2.5, 3.3, 4.2 } do
		local k1 = CalmSchool.burst(u - 1e-4)
		local k2 = CalmSchool.burst(u + 1e-4)
		local _, dk = CalmSchool.burst(u)
		near((k2 - k1) / 2e-4, dk, 1e-3, "burst's rate at " .. u)
	end
end)

test("the anchor laps its path in one period", function()
	local school = CalmSchool.new(record("tuna", 4, -9))
	local period = 2 * math.pi / math.abs(school.omega)
	local a = CalmSchool.anchor(school, T0 + 10)
	local b = CalmSchool.anchor(school, T0 + 10 + period)
	check((a - b).Magnitude < 1e-3, "missed by " .. (a - b).Magnitude)
end)

test("fish stay in their school and move smoothly", function()
	for _, name in FishConfig.ORDER do
		local species = FishConfig.SPECIES[name]
		local count = species.count[2]
		local speed = species.speed * species.length
		local school = CalmSchool.new(record(name, count, speed))
		local wander = school.wander
		local reach = (school.spread * FishConfig.STRETCH + wander) * math.sqrt(3)
		local dt = 1 / 60
		local spin = math.abs(school.omega) * (30 + 2 * 3 + 2 * reach)
		local limit = (spin + 2 * wander * FishConfig.WANDER_FREQ[2]) * dt * 1.5
		-- Species riding the swell are measured across the water; their height is the swell's (tested below).
		local flat = function(v)
			return if school.surface then Vector3.new(v.X, 0, v.Z) else v
		end
		local before = evaluate(school, T0)
		local worstReach, worstStep = 0, 0
		for k = 1, 600 do
			local t = T0 + k * dt
			local pos = evaluate(school, t)
			local anchor = CalmSchool.anchor(school, t)
			for i = 1, count do
				worstReach = math.max(worstReach, flat(pos[i] - anchor).Magnitude)
				worstStep = math.max(worstStep, flat(pos[i] - before[i]).Magnitude)
			end
			before = pos
		end
		check(worstReach <= reach, string.format("%s strays %.2f from its anchor, past %.2f", name, worstReach, reach))
		check(worstStep <= limit, string.format("%s jumps %.3f in a frame, past %.3f", name, worstStep, limit))
	end
end)

test("surface species ride the swell, level; beach species keep a flat formation", function()
	local Swell = Loader.require("src/shared/Water/Swell.luau")
	local WaterConfig = Loader.require("src/shared/Water/WaterConfig.luau")
	for _, name in { "fishing-boat", "swimmer", "seagull-resting" } do
		local species = FishConfig.SPECIES[name]
		local school = CalmSchool.new(record(name, species.count[2], species.speed * species.length))
		for _, t in { T0, T0 + 3.7, T0 + 11 } do
			local pos, dir = evaluate(school, t)
			for i = 1, school.count do
				local want = WaterConfig.SEA_LEVEL_Y + Swell.height(pos[i].X, pos[i].Z, t) + species.surface
				near(pos[i].Y, want, 1e-3, name .. " height")
				check(dir[i].Y == 0, name .. " tilts")
			end
		end
	end
	local walkers = CalmSchool.new(record("beach-walker", 4, 4))
	local pos = evaluate(walkers, T0 + 5)
	local anchor = CalmSchool.anchor(walkers, T0 + 5)
	for i = 1, 4 do
		near(pos[i].Y, anchor.Y, 1e-3, "a beach walker off the ground")
	end
end)

test("swimmers face where they swim; drifters face their own way, level", function()
	local school = CalmSchool.new(record("barracuda", 6, 8))
	local _, velocity = CalmSchool.anchor(school, T0 + 20)
	local _, dir = evaluate(school, T0 + 20)
	for i = 1, 6 do
		near(dir[i].Magnitude, 1, 1e-4, "length")
		check(dir[i]:Dot(velocity.Unit) > 0.7, "fish " .. i .. " faces away from the swim")
	end
	local jelly = CalmSchool.new(record("jellyfish", 10, 0.3))
	local _, drift = evaluate(jelly, T0 + 20)
	for i = 1, 10 do
		near(drift[i].Magnitude, 1, 1e-4, "length")
		check(drift[i].Y == 0, "a drifter tilts")
	end
end)

test("the alive mask holds a bit per fish", function()
	check(CalmSchool.fullMask(32) == 0xFFFFFFFF, "32 alive")
	check(CalmSchool.fullMask(3) == 7, "3 alive")
	local r = record("pufferfish", 4)
	r.alive = 0b1011
	local school = CalmSchool.new(r)
	check(CalmSchool.alive(school, 1) and CalmSchool.alive(school, 2), "1 and 2 alive")
	check(not CalmSchool.alive(school, 3) and CalmSchool.alive(school, 4), "3 eaten, 4 alive")
end)

test("records survive the trip to clients, rounded the same for everyone", function()
	local records = {}
	for k, name in FishConfig.ORDER do
		local r = record(name, FishConfig.SPECIES[name].count[1], (-1) ^ k * 3.3)
		r.id = k
		r.seed = CalmSchool.hash32(k, 99)
		r.yaw = k * 0.9
		r.radiusX, r.radiusZ, r.rise = 10 + k * 1.37, 8 + k * 2.11, 0.5 * k
		table.insert(records, r)
	end
	local payload = SchoolCodec.encode(records)
	check(buffer.len(payload) == #records * SchoolCodec.RECORD_SIZE, "size")
	local server = SchoolCodec.decode(payload)
	local client = SchoolCodec.decode(payload)
	check(#server == #records, "lost records")
	for k, r in records do
		local d = server[k]
		check(d.id == r.id and d.species == r.species and d.count == r.count and d.seed == r.seed, "fields " .. k)
		check(d.spawnTime == r.spawnTime and d.alive == r.alive, "time or mask " .. k)
		check((d.center - r.center).Magnitude < 1e-3, "centre " .. k)
		near(d.radiusX, r.radiusX, 1 / 32, "radius x " .. k)
		near(d.radiusZ, r.radiusZ, 1 / 32, "radius z " .. k)
		near(d.rise, r.rise, 1 / 128, "rise " .. k)
		near(math.cos(d.yaw), math.cos(r.yaw), 1e-4, "yaw " .. k)
		near(d.speed, r.speed, 1 / 128, "speed " .. k)
		local ps = evaluate(CalmSchool.new(d), T0 + 33)
		local pc = evaluate(CalmSchool.new(client[k]), T0 + 33)
		for i = 1, d.count do
			check(ps[i] == pc[i], "server and client disagree on " .. r.species .. " fish " .. i)
		end
	end
end)

test("bad payloads are refused before anything is read", function()
	local one = SchoolCodec.encode({ record("sardine", 5) })
	check(#SchoolCodec.decode(buffer.create(SchoolCodec.RECORD_SIZE - 1)) == 0, "a short payload")
	check(#SchoolCodec.decode(buffer.create(SchoolCodec.RECORD_SIZE * (FishConfig.MAX_SCHOOLS + 1))) == 0, "too many")
	local unknown = buffer.create(SchoolCodec.RECORD_SIZE)
	buffer.copy(unknown, 0, one)
	buffer.writeu8(unknown, 2, 200)
	check(#SchoolCodec.decode(unknown) == 0, "an unknown species")
	local empty = buffer.create(SchoolCodec.RECORD_SIZE)
	buffer.copy(empty, 0, one)
	buffer.writeu8(empty, 3, 0)
	check(#SchoolCodec.decode(empty) == 0, "no fish")
	buffer.writeu8(empty, 3, FishConfig.MAX_COUNT + 1)
	check(#SchoolCodec.decode(empty) == 0, "too many fish")
	check(#SchoolCodec.decode(one) == 1, "a good one")
end)

test("no school has more than five fish", function()
	check(FishConfig.MAX_COUNT == 5, "the cap is " .. FishConfig.MAX_COUNT)
	for name, species in FishConfig.SPECIES do
		local fewest, most = species.count[1], species.count[2]
		check(
			fewest >= 1 and fewest <= most and most <= FishConfig.MAX_COUNT,
			name .. " has " .. fewest .. " to " .. most
		)
	end
end)

test("small species are drawn bigger and keep their order, and a school makes room for what's drawn", function()
	local small = {}
	for name, species in FishConfig.SPECIES do
		if species.drawScale then
			check(species.drawScale > 1, name .. " is drawn smaller")
			table.insert(small, name)
		end
	end
	check(#small >= 8, "only " .. #small .. " species are drawn bigger")
	table.sort(small, function(a, b)
		return FishConfig.SPECIES[a].length < FishConfig.SPECIES[b].length
	end)
	-- Nearly the same length may come out a hair ahead after rounding the scale, within 2%.
	for k = 2, #small do
		local shorter, longer = FishConfig.SPECIES[small[k - 1]], FishConfig.SPECIES[small[k]]
		check(
			CalmSchool.drawnLength(shorter) <= 1.02 * CalmSchool.drawnLength(longer),
			small[k - 1] .. " is drawn longer than " .. small[k]
		)
		check(CalmSchool.drawnLength(longer) <= 5.7, small[k] .. " is drawn too long")
	end
	local sardine = FishConfig.SPECIES.sardine
	local school = CalmSchool.new(record("sardine", 5))
	near(CalmSchool.drawnLength(sardine), sardine.length * sardine.drawScale, 1e-9, "its drawn length")
	near(
		school.bodyRadius,
		0.5 * CalmSchool.drawnLength(sardine) * sardine.standIn.Magnitude,
		1e-5,
		"its body's sphere"
	)
	near(
		school.spread,
		0.5 * CalmSchool.drawnLength(sardine) * (1 + sardine.spacing * (5 ^ (1 / 3) - 1)),
		1e-9,
		"the room its school keeps"
	)
end)

test("crabs keep to one height, on the seabed", function()
	for _, name in { "hermit-crab", "giant-crab" } do
		local species = FishConfig.SPECIES[name]
		local school = CalmSchool.new(record(name, species.count[2], species.speed * species.length))
		check(school.flat, name .. " isn't flat")
		near(
			CalmSchool.height(species, species.count[2]),
			0.25 * CalmSchool.drawnLength(species),
			1e-9,
			name .. "'s height"
		)
		local pos = evaluate(school, T0 + 12.5)
		for i = 2, #pos do
			check(math.abs(pos[i].Y - pos[1].Y) < 1e-6, name .. " at more than one height")
		end
	end
end)

test("a shoved fish leaves its place, eases back, and is where the formula says all the way", function()
	local school = CalmSchool.new(record("fishing-boat", 1, 4))
	local t = T0 + 40
	local before = evaluate(school, t + 1)
	local zero, still = CalmSchool.pushed(school, 1, t)
	check(zero == Vector3.zero and still == Vector3.zero, "shoved before any shove")
	check(CalmSchool.scatterReach(school, t) == 0, "its school reaches further before any shove")

	local velocity = Vector3.new(12, 0, -5)
	CalmSchool.push(school, 1, t, Vector3.zero, velocity)
	local w = FishConfig.PUSH_RETURN
	-- at the start: on its place, moving at the shove
	local at0, moving0 = CalmSchool.pushed(school, 1, t)
	check(at0.Magnitude < 1e-9, "it starts on its place")
	check((moving0 - velocity).Magnitude < 1e-9, "moving at the shove")
	-- furthest at 1 / w seconds: v / (w e)
	local peak = CalmSchool.pushed(school, 1, t + 1 / w)
	near(peak.Magnitude, velocity.Magnitude / (w * math.exp(1)), 1e-6, "its furthest")
	near(peak.Unit:Dot(velocity.Unit), 1, 1e-9, "along the shove")
	for _, u in { 0.5, 2, 5, 9 } do
		local off, moving = CalmSchool.pushed(school, 1, t + u)
		local expected = velocity * u * math.exp(-w * u)
		check((off - expected).Magnitude < 1e-6, "off its place at " .. u)
		-- its velocity is the offset's slope
		local later = CalmSchool.pushed(school, 1, t + u + 0.01)
		check(((later - off) / 0.01 - moving).Magnitude < 0.1, "its speed at " .. u)
		check(off.Magnitude <= peak.Magnitude + 1e-9, "past its furthest at " .. u)
	end
	-- all but back in 13 s, and on its place again after PUSH_TIME
	check(CalmSchool.pushed(school, 1, t + 13).Magnitude < 0.15 * peak.Magnitude, "not nearly back in 13 s")
	local back = CalmSchool.pushed(school, 1, t + FishConfig.PUSH_TIME + 0.01)
	check(back == Vector3.zero, "still off its place after PUSH_TIME")

	-- where it's drawn: its place plus the shove, level (a boat rides the surface), by both ways of asking
	local pos = evaluate(school, t + 1)
	local off = CalmSchool.pushed(school, 1, t + 1)
	check(school.flat, "a boat isn't flat")
	near(pos[1].X - before[1].X, off.X, 1e-3, "drawn off its place, x")
	near(pos[1].Z - before[1].Z, off.Z, 1e-3, "drawn off its place, z")
	-- (it rides the swell where it is now, so its height is the sea's there: near what it was, not the same)
	check(off.Y == 0 and math.abs(pos[1].Y - before[1].Y) < 4, "a shove along the surface took it off the surface")
	local one = CalmSchool.fish(school, 1, t + 1)
	check((one - pos[1]).Magnitude < 1e-3, "fish() and evaluate() disagree about a shoved fish")
	-- its school is looked for as far out as the shove can take it
	near(
		CalmSchool.scatterReach(school, t + 1),
		velocity.Magnitude / (w * math.exp(1)),
		1e-6,
		"how far out its school is looked for"
	)
	check(CalmSchool.scatterReach(school, t + FishConfig.PUSH_TIME + 1) == 0, "and not after")
end)

test("a second shove takes over from the first, which still says where it was before", function()
	local school = CalmSchool.new(record("mini-sub", 1, 3))
	local t = T0 + 10
	CalmSchool.push(school, 1, t, Vector3.zero, Vector3.new(0, 0, 10))
	local from, moving = CalmSchool.pushed(school, 1, t + 2)
	CalmSchool.push(school, 1, t + 2, from, moving + Vector3.new(6, 0, 0))
	-- no jump where the second begins
	local after = CalmSchool.pushed(school, 1, t + 2)
	check((after - from).Magnitude < 1e-9, "it jumped as the second shove began")
	-- looking back before the second, it's as the first had it (a rewound bite or crash sees it where it was)
	local earlier = CalmSchool.pushed(school, 1, t + 1)
	local w = FishConfig.PUSH_RETURN
	check(
		(earlier - Vector3.new(0, 0, 10) * math.exp(-w)).Magnitude < 1e-6,
		"before the second shove it isn't where the first had it"
	)
	-- and before either, on its place
	check(CalmSchool.pushed(school, 1, t - 1) == Vector3.zero, "shoved before the first")
	-- a sub rises and dives with a shove: it isn't level
	CalmSchool.push(school, 1, t + 3, Vector3.zero, Vector3.new(0, 8, 0))
	local up = CalmSchool.pushed(school, 1, t + 4)
	check(up.Y > 5, "a sub shoved up didn't rise")
end)

test("a parts mesh is loaded ahead in time for a bite, at every quality level", function()
	-- Each level's `warm` (src/client/Quality.luau, read as text: the module itself needs the engine), from the bottom
	-- level up. A weak device loads a creature's parts mesh from nearer, but the load itself takes a second or two, and a
	-- boosting shark closes at 58 studs a second (MovementConfig's BOOST_SPEED 54 for the 7.9-stud starter, by the
	-- root of its length for one a little longer): whatever the level, loading starts at least 2.5 s of that off.
	local fs = require("@lune/fs")
	local factors = {}
	for factor in string.gmatch(fs.readFile("src/client/Quality.luau"), "%s+warm = ([%d%.]+),") do
		table.insert(factors, tonumber(factor))
	end
	check(#factors == 4, "found " .. #factors .. " quality levels' warm factors, not 4")
	local BOOST, LOAD = 58, 2.5
	for level, factor in factors do
		check(factor >= 1, "level " .. (level - 1) .. " warms from further than the top level's 1")
		for _, length in { FishConfig.WARM_LENGTH, 10.1, 30 } do
			local from = FishConfig.warmFrom(length, factor)
			check(
				from / BOOST >= LOAD,
				("level %d: a %.1f-stud creature's parts mesh loads from %.0f studs off, %.1f s ahead of a boosting shark"):format(
					level - 1,
					length,
					from,
					from / BOOST
				)
			)
			-- the rule itself: by how big it looks, and never from nearer than WARM_NEAR
			local byLooks = length / (FishConfig.WARM_APPARENT * factor)
			near(from, math.max(byLooks, FishConfig.WARM_NEAR), 1e-9, "warmFrom")
		end
	end
	-- and a weaker device never loads one from further than a stronger one
	for level = 2, #factors do
		check(
			factors[level] <= factors[level - 1],
			"level " .. (level - 1) .. " warms from nearer than the one under it"
		)
	end
end)
