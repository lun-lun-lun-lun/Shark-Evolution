--!nocheck
-- Specs for breaking things (wiki/systems/destruction.md): what a hit takes off, how loose pieces travel, how a
-- thing's parts become pieces, the nose's sweep, and the numbers the pages and the network guard lean on.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local CFrame = roblox.CFrame
local test, check, near = Harness.test, Harness.check, Harness.near

local Break = Loader.require("src/shared/Break/Break.luau")
local BreakConfig = Loader.require("src/shared/Break/BreakConfig.luau")
local BreakProtocol = Loader.require("src/shared/Break/BreakProtocol.luau")
local EatConfig = Loader.require("src/shared/Eating/EatConfig.luau")
local FishConfig = Loader.require("src/shared/Fish/FishConfig.luau")
local Sections = Loader.require("src/shared/Eating/Sections.luau")
local MovementConfig = Loader.require("src/shared/Movement/MovementConfig.luau")
local NetConfig = Loader.require("src/server/Net/NetConfig.luau")
local SfxBank = Loader.require("src/shared/Sfx/SfxBank.luau")
local SharkSizes = Loader.require("src/shared/Swim/SharkSizes.luau")
local SwimStep = Loader.require("src/shared/Movement/SwimStep.luau")
local WaterConfig = Loader.require("src/shared/Water/WaterConfig.luau")

local C = BreakConfig
local SEA = WaterConfig.SEA_LEVEL_Y

-- A row of n equal pieces along x, a stud apart, each a ball of radius 0.5.
local function row(n: number)
	local pieces = {}
	for i = 1, n do
		pieces[i] = { centre = Vector3.new(i, 0, 0), radius = 0.5, size = 1, share = 1 / n }
	end
	return pieces
end

local DEF = { tough = 1000, food = 1, pieces = 10, material = "wood", float = 3 }

-- A small deterministic stream of numbers in [0, 1).
local function stream(seed: number)
	local state = seed
	return function(): number
		state = (state * 1103515245 + 12345) % 2147483648
		return state / 2147483648
	end
end

test("a hit under DENT_MIN of what a thing takes does nothing", function()
	local pieces = row(10)
	local full = Break.full(10)
	local standing, off, through = Break.hit(DEF, pieces, full, (C.DENT_MIN - 0.01) * DEF.tough, Vector3.new(1, 0, 0))
	check(standing == full and off == 0 and not through, "a soft hit")
	standing, off = Break.hit(DEF, pieces, full, 0 / 0, Vector3.new(1, 0, 0))
	check(standing == full and off == 0, "an impact that isn't a number")
	standing, off = Break.hit(DEF, pieces, 0, 1e9, Vector3.new(1, 0, 0))
	check(standing == 0 and off == 0, "nothing left to hit")
end)

test("a hit takes its share of the thing, the pieces nearest it first", function()
	local pieces = row(10)
	local full = Break.full(10)
	-- 0.3 of what it takes: three tenths of it, from the end the hit is at
	local standing, off, through, keep = Break.hit(DEF, pieces, full, 0.3 * DEF.tough, Vector3.new(0, 0, 0))
	check(off == 0b0000000111, "the three nearest came off: " .. off)
	check(standing == bit32.band(full, bit32.bnot(off)), "the rest stand")
	check(not through and keep == 0, "it isn't through")
	-- from the other end
	_, off = Break.hit(DEF, pieces, full, 0.3 * DEF.tough, Vector3.new(11, 0, 0))
	check(off == 0b1110000000, "the three nearest the other end: " .. off)
	-- just over the least that dents: still a whole piece
	_, off = Break.hit(DEF, pieces, full, C.DENT_MIN * DEF.tough, Vector3.new(0, 0, 0))
	check(Break.count(off) == 2, "0.15 of it is two tenths, never a part of a piece: " .. Break.count(off))
end)

test("hits add up, and what's left with too little comes down too", function()
	local pieces = row(10)
	local full = Break.full(10)
	local standing = Break.hit(DEF, pieces, full, 0.3 * DEF.tough, Vector3.new(0, 0, 0))
	local off, through, keep
	standing, off, through = Break.hit(DEF, pieces, standing, 0.3 * DEF.tough, Vector3.new(0, 0, 0))
	check(Break.count(standing) == 4 and Break.count(off) == 3 and not through, "six tenths off after two")
	-- a third takes it to nine tenths: a tenth is left, under COLLAPSE, so it all comes down
	standing, off, through, keep = Break.hit(DEF, pieces, standing, 0.3 * DEF.tough, Vector3.new(0, 0, 0))
	check(standing == 0 and Break.count(off) == 4 and through, "the rest came down")
	near(keep, C.THROUGH_KEEP_MIN, 1e-9, "it took all the impact had, so the least speed is kept")
end)

test("through a whole thing, the shark keeps what the thing didn't take", function()
	local pieces = row(10)
	local full = Break.full(10)
	for _, times in { 1, 1.5, 2, 4, 10, 100 } do
		local standing, off, through, keep = Break.hit(DEF, pieces, full, times * DEF.tough, Vector3.new(5, 0, 0))
		check(standing == 0 and off == full and through, "through at " .. times)
		near(keep, math.max(math.sqrt(1 - 1 / times), C.THROUGH_KEEP_MIN), 1e-9, "kept at " .. times)
	end
	-- half broken already, it takes half as much
	local half = Break.hit(DEF, pieces, full, 0.5 * DEF.tough, Vector3.new(0, 0, 0))
	local _, _, through, keep = Break.hit(DEF, pieces, half, 2 * DEF.tough, Vector3.new(0, 0, 0))
	check(through, "through what's left")
	near(keep, math.sqrt(1 - 0.5 / 2), 1e-9, "kept")
end)

test("a harder hit never leaves more standing", function()
	local random = stream(7)
	for _ = 1, 200 do
		local n = 1 + math.floor(random() * 20)
		local pieces = {}
		local total = 0
		for i = 1, n do
			local share = 0.1 + random()
			total += share
			pieces[i] = {
				centre = Vector3.new(random() * 20, random() * 20, random() * 20),
				radius = 0.5 + random(),
				size = 1,
				share = share,
			}
		end
		for _, piece in pieces do
			piece.share /= total
		end
		local point = Vector3.new(random() * 20, random() * 20, random() * 20)
		local last = n
		for step = 0, 12 do
			local standing, off = Break.hit(DEF, pieces, Break.full(n), step * 0.1 * DEF.tough, point)
			local left = Break.count(standing)
			check(left <= last, "more standing after a harder hit")
			check(
				bit32.band(standing, off) == 0 and bit32.bor(standing, off) == Break.full(n),
				"every piece is one or the other"
			)
			check(step * 0.1 < C.DENT_MIN or off ~= 0, "a hit that dents takes a piece")
			last = left
		end
		check(last == 0, "1.2 times what it takes brings it all down")
	end
end)

test("a loose piece starts where it stood and never leaves the water it's in", function()
	local random = stream(11)
	for case = 1, 300 do
		local floorY = -20 - random() * 80
		local piece = {
			centre = Vector3.new(random() * 50, floorY + 1 + random() * 15, random() * 50),
			radius = 0.5 + 2 * random(),
			size = 0.5 + 2 * random(),
			share = 0.1,
		}
		local float = if case % 2 == 0 then 3 else -8
		local batch = {
			t0 = 1000 + random() * 500,
			point = piece.centre + Vector3.new(random() - 0.5, random() - 0.5, random() - 0.5) * 6,
			velocity = Vector3.new(random() - 0.5, random() - 0.5, random() - 0.5) * 160,
			seed = math.floor(random() * 4294967295),
		}
		local start = Break.pieceAt(batch, 3, piece, float, floorY, batch.t0)
		check((start - piece.centre).Magnitude < 1e-3 or start.Y ~= piece.centre.Y, "it starts where it stood")
		local low, high = floorY + 0.5 * piece.size, SEA - 0.25 * piece.size
		local rest = Break.restTime(batch, 3, piece, float, floorY)
		check(rest > 0 and rest <= C.SETTLE, "it comes to rest in time: " .. rest)
		local reach = C.DEBRIS_MAX / C.DRAG + 1e-3
		for k = 0, 40 do
			local t = batch.t0 + k * 0.5
			local at, angle = Break.pieceAt(batch, 3, piece, float, floorY, t)
			check(at.X == at.X and at.Y == at.Y and at.Z == at.Z and angle == angle, "a real place")
			check(at.Y >= low - 1e-3 and at.Y <= high + 1e-3, "between the seabed and the surface: " .. at.Y)
			local across = Vector3.new(at.X - piece.centre.X, 0, at.Z - piece.centre.Z).Magnitude
			check(across <= reach, "no further across than its speed could take it: " .. across)
		end
		local a = Break.pieceAt(batch, 3, piece, float, floorY, batch.t0 + rest)
		local b = Break.pieceAt(batch, 3, piece, float, floorY, batch.t0 + rest + 30)
		check((a - b).Magnitude == 0, "from its rest time on it doesn't move")
		-- and before the hit it's where it stood
		check(
			(Break.pieceAt(batch, 3, piece, float, floorY, batch.t0 - 5) - start).Magnitude == 0,
			"nothing before the hit"
		)
	end
end)

test("what sinks ends on the seabed under the thing, and what floats under the surface", function()
	local piece = { centre = Vector3.new(0, -30, 0), radius = 1, size = 1, share = 1 }
	local batch = { t0 = 50, point = Vector3.new(0, -30, 2), velocity = Vector3.new(0, 0, -40), seed = 99 }
	local sunk = Break.pieceAt(batch, 1, piece, -10, -34, batch.t0 + C.SETTLE)
	near(sunk.Y, -34 + 0.5, 1e-6, "a sinker lies on the floor")
	local afloat = Break.pieceAt(batch, 1, piece, 3, -34, batch.t0 + C.SETTLE)
	near(afloat.Y, SEA - 0.25, 1e-6, "a floater lies just under the surface")
	check(Break.restTime(batch, 1, piece, -10, -34) < 4, "the floor's near: it's soon still")
	check(Break.restTime(batch, 1, piece, 3, -34) > 8, "the surface is 30 studs up at 3 a second")
	-- carried on with the shark's motion: north, as the shark was going
	check(sunk.Z < -3, "it went the way the shark was going: " .. sunk.Z)
end)

test("a piece in the air falls: onto the ground, or into the sea", function()
	-- on a beach: the ground's above the sea
	local piece = { centre = Vector3.new(0, 14, 0), radius = 1, size = 1, share = 1 }
	local batch = { t0 = 10, point = Vector3.new(0, 14, 2), velocity = Vector3.new(0, 10, -30), seed = 5 }
	local floorY = 6
	local rest = Break.restTime(batch, 1, piece, 3, floorY)
	check(rest > 0.3 and rest < 3, "it lands soon: " .. rest)
	local landed = Break.pieceAt(batch, 1, piece, 3, floorY, batch.t0 + 10)
	near(landed.Y, floorY + 0.5, 1e-6, "on the ground")
	local highest = -math.huge
	for k = 0, 60 do
		local at = Break.pieceAt(batch, 1, piece, 3, floorY, batch.t0 + k * 0.05)
		highest = math.max(highest, at.Y)
		check(at.Y >= floorY + 0.5 - 1e-6, "never under the ground")
	end
	check(highest > 14, "it's thrown up before it falls")
	-- over the water: into the sea, then a sinker goes on down and a floater stays at the top
	local over = { centre = Vector3.new(0, 8, 0), radius = 1, size = 1, share = 1 }
	local down = Break.pieceAt(batch, 1, over, -8, -20, batch.t0 + C.SETTLE)
	near(down.Y, -20 + 0.5, 1e-6, "a sinker falls in and sinks")
	local up = Break.pieceAt(batch, 1, over, 3, -20, batch.t0 + C.SETTLE)
	near(up.Y, SEA - 0.25, 1e-6, "a floater falls in and stays up")
	-- no jump where it meets the water
	local last = Break.pieceAt(batch, 1, over, -8, -20, batch.t0)
	for k = 1, 400 do
		local at = Break.pieceAt(batch, 1, over, -8, -20, batch.t0 + k * 0.01)
		check((at - last).Magnitude < 1.2, "no jump: " .. (at - last).Magnitude .. " at " .. k * 0.01)
		last = at
	end
end)

test("the same hit gives the same pieces the same paths, and different pieces different ones", function()
	local piece = { centre = Vector3.new(0, -30, 0), radius = 1, size = 1, share = 0.5 }
	local t0 = 123.456
	local a = { t0 = t0, point = Vector3.new(0, -30, 2), velocity = Vector3.new(3, 0, -40), seed = Break.seed(7, t0) }
	local b = { t0 = t0, point = Vector3.new(0, -30, 2), velocity = Vector3.new(3, 0, -40), seed = Break.seed(7, t0) }
	check(
		(Break.pieceAt(a, 2, piece, -5, -40, t0 + 1) - Break.pieceAt(b, 2, piece, -5, -40, t0 + 1)).Magnitude == 0,
		"the same"
	)
	check(
		(Break.pieceAt(a, 2, piece, -5, -40, t0 + 1) - Break.pieceAt(a, 3, piece, -5, -40, t0 + 1)).Magnitude > 0.1,
		"piece by piece"
	)
	check(
		Break.seed(7, t0) ~= Break.seed(8, t0) and Break.seed(7, t0) ~= Break.seed(7, t0 + 0.01),
		"the seed is the thing's and the hit's"
	)
	near(Break.axis(a, 2).Magnitude, 1, 1e-6, "it tumbles about a unit axis")
end)

test("a thing's parts group into pieces: every part in one, no more than asked, the same every time", function()
	local random = stream(3)
	for _ = 1, 100 do
		local n = 1 + math.floor(random() * 60)
		local centres, reaches, volumes = {}, {}, {}
		for i = 1, n do
			centres[i] = Vector3.new(random() * 20, random() * 30, random() * 20)
			reaches[i] = 0.5 + random() * 2
			volumes[i] = 0.5 + random() * 10
		end
		local most = 1 + math.floor(random() * 40)
		local pieceOf, count = Break.group(centres, most)
		check(
			count <= math.min(most, C.MAX_PIECES) and count <= n and count >= 1,
			"as many as asked at most: " .. count
		)
		local used = {}
		for i = 1, n do
			check(pieceOf[i] >= 1 and pieceOf[i] <= count, "each part has a piece")
			used[pieceOf[i]] = true
		end
		for p = 1, count do
			check(used[p] == true, "no piece without a part")
		end
		local again, countAgain = Break.group(centres, most)
		check(countAgain == count, "the same count")
		for i = 1, n do
			check(again[i] == pieceOf[i], "the same pieces")
		end
		local pieces = Break.pieces(centres, reaches, volumes, pieceOf, count)
		local share = 0
		for _, piece in pieces do
			share += piece.share
			check(piece.size > 0 and piece.radius > 0, "a piece has a size")
		end
		near(share, 1, 1e-9, "the shares add up to 1")
		for i = 1, n do
			local piece = pieces[pieceOf[i]]
			check(
				(centres[i] - piece.centre).Magnitude + reaches[i] <= piece.radius + 1e-6,
				"a piece's ball holds its parts"
			)
		end
	end
	-- the lowest part starts the first piece
	local pieceOf = Break.group({ Vector3.new(0, 5, 0), Vector3.new(0, -3, 0), Vector3.new(4, 9, 0) }, 3)
	check(pieceOf[2] == 1, "the lowest part is piece 1")
	-- parts on one spot are one piece
	local same, count = Break.group({ Vector3.new(1, 1, 1), Vector3.new(1, 1, 1), Vector3.new(1, 1, 1) }, 3)
	check(count == 1 and same[3] == 1, "parts on one spot are one piece")
end)

test("the nose's sweep meets a box where it should", function()
	near(Break.segmentBox(-5, 0, 0, 10, 0, 0, 1, 1, 1), 0.4, 1e-9, "straight in: a share of the move")
	check(Break.segmentBox(-5, 0, 0, 3, 0, 0, 1, 1, 1) == nil, "it stops short")
	check(Break.segmentBox(-5, 3, 0, 10, 0, 0, 1, 1, 1) == nil, "it passes over")
	check(Break.segmentBox(0.5, 0, 0, 10, 0, 0, 1, 1, 1) == 0, "it starts inside")
	check(Break.segmentBox(5, 0, 0, 10, 0, 0, 1, 1, 1) == nil, "it's going away")
	near(Break.segmentBox(-3, -3, 0, 4, 4, 0, 1, 1, 1), 0.5, 1e-9, "at a slant")
	check(Break.segmentBox(-5, 0, 0, 0, 0, 0, 1, 1, 1) == nil, "not moving, outside")
	check(Break.segmentBox(0, 0, 0, 0, 0, 0, 1, 1, 1) == 0, "not moving, inside")
	near(Break.boxGap(Vector3.new(5, 0, 0), Vector3.zero, Vector3.new(1, 1, 1)), 4, 1e-9, "off a face")
	near(Break.boxGap(Vector3.new(4, 5, 0), Vector3.zero, Vector3.new(1, 1, 1)), 5, 1e-9, "off an edge")
	check(Break.boxGap(Vector3.new(0.5, 0.2, -0.9), Vector3.zero, Vector3.new(1, 1, 1)) == 0, "inside")
	-- a turned box reaches further along the world's axes
	local reach = Break.extent(CFrame.Angles(0, math.pi / 4, 0), Vector3.new(2, 2, 2))
	near(reach.X, math.sqrt(2), 1e-5, "a cube turned 45 degrees")
	near(reach.Y, 1, 1e-5, "and its height the same")
end)

test("a claim's numbers come back as they were sent", function()
	local random = stream(5)
	for _ = 1, 200 do
		local v = Vector3.new(random() - 0.5, random() - 0.5, random() - 0.5)
		local x, y, z = Break.way(v)
		check(
			math.abs(x) <= 127 and math.abs(y) <= 127 and math.abs(z) <= 127 and x % 1 == 0,
			"whole numbers an i8 holds"
		)
		local back = Break.unway(x, y, z)
		check(back ~= nil and back:Dot(v.Unit) > math.cos(math.rad(1)), "within a degree")
	end
	check(Break.unway(0, 0, 0) == nil, "no way at all is refused")
	check(Break.f32(0.1) ~= 0.1 and Break.f32(Break.f32(0.1)) == Break.f32(0.1), "a 32-bit float stays one")
	check(Break.full(1) == 1 and Break.full(8) == 255 and Break.full(32) == 0xFFFFFFFF, "masks")
	check(Break.count(0) == 0 and Break.count(0xFFFFFFFF) == 32 and Break.count(0b1011) == 3, "counts")
end)

test("the bucket lets a burst through, then refills no faster than time passes", function()
	local bucket = { tokens = 3, at = 0 }
	check(Break.take(bucket, 0, 2, 3) and Break.take(bucket, 0, 2, 3) and Break.take(bucket, 0, 2, 3), "the burst")
	check(not Break.take(bucket, 0, 2, 3), "then it's empty")
	check(not Break.take(bucket, 0.4, 2, 3), "0.8 of one back")
	check(Break.take(bucket, 0.6, 2, 3), "one back after half a second")
	-- a claim that says it's from the past doesn't refill it again
	check(not Break.take(bucket, 0.1, 2, 3), "an earlier time adds nothing")
	check(not Break.take(bucket, 0.6, 2, 3), "and the clock didn't go back")
	check(
		Break.take(bucket, 100, 2, 3) and Break.take(bucket, 100, 2, 3) and Break.take(bucket, 100, 2, 3),
		"full again"
	)
	check(not Break.take(bucket, 100, 2, 3), "and no fuller than its burst")
end)

test("every kind is whole: a material with a sound, a way to gather it, a place in the order", function()
	local seen = 0
	for key, def in C.KINDS do
		seen += 1
		check(def.tough > 0 and def.food > 0, key .. " has a toughness and a worth")
		check(def.pieces >= 1 and def.pieces <= C.MAX_PIECES, key .. " comes apart in 1 to 32 pieces")
		local material = C.MATERIALS[def.material]
		check(material ~= nil, key .. "'s material is listed")
		check(material ~= nil and SfxBank.effects[material.sound] ~= nil, key .. "'s sound is an effect")
		check(C.ORDER[C.INDEX[key]] == key, key .. " has its place in the order")
		check(def.parts == nil or def.link == nil, key .. " is gathered one way")
		check(C.nameOf(key) ~= "" and not string.find(C.nameOf(key), "_"), key .. " has a name to show")
	end
	local vehicles = 0
	for _ in C.WRECKS do
		vehicles += 1
	end
	check(seen + vehicles == #C.ORDER and #C.ORDER <= 255, "the order holds them all, and a u8 holds the order")
	-- every kind the map builds is gathered by a count or a reach; only the dev world's own are built ready
	for key, def in C.KINDS do
		if key ~= "hoop" and key ~= "crate" then
			check(def.parts ~= nil or def.link ~= nil, key .. " has a count or a link")
		end
	end
	for _, effect in { "body.whump", "bite.needs", "bite.gulp_dry", "ui.catch" } do
		check(SfxBank.effects[effect] ~= nil, effect .. " is an effect")
	end
end)

test("durabilities span the sharks: what a starter dents, breaks and can't touch", function()
	local stats = SwimStep.stats(7.76)
	local volume = 11.5
	local function ratio(kind: string, speed: number): number
		return Break.impact(volume, speed) / C.KINDS[kind].tough
	end
	check(ratio("towel", C.MIN_SPEED * stats.swimSpeed) >= 1, "the slowest crash that counts goes through a towel")
	check(
		ratio("seagrass", stats.swimSpeed) >= 1 and ratio("umbrella", stats.swimSpeed) >= 1,
		"a swim goes through soft things"
	)
	check(ratio("palm", stats.swimSpeed) >= C.DENT_MIN and ratio("palm", stats.swimSpeed) < 1, "a swim dents a palm")
	check(ratio("palm", stats.dashSpeed) >= 1, "a dash fells one")
	check(
		ratio("beach_hut", stats.dashSpeed) >= C.DENT_MIN and ratio("beach_hut", stats.dashSpeed) < 1,
		"a dash dents a hut"
	)
	check(ratio("rock_big", stats.dashSpeed) < C.DENT_MIN, "a starter can't mark a big rock")
	-- a great white as it's built: through a hut at a swim, and a big rock at a dash
	local white = SharkSizes.length("great-white")
	local big = SwimStep.stats(white)
	local bigVolume = SharkSizes.volume("great-white")
	check(Break.impact(bigVolume, big.swimSpeed) >= C.KINDS.beach_hut.tough, "a great white swims through a hut")
	check(Break.impact(bigVolume, big.dashSpeed) >= C.KINDS.rock_big.tough, "and dashes through a big rock")
	-- the hoop the playtests lean on: a soft bump, a dent, a dash through
	check(ratio("hoop", 0.55 * stats.swimSpeed) < C.DENT_MIN, "a slow swim bumps a hoop")
	check(
		ratio("hoop", stats.swimSpeed) >= C.DENT_MIN and ratio("hoop", stats.swimSpeed) < 1 - C.COLLAPSE,
		"a swim dents it"
	)
	check(ratio("hoop", stats.dashSpeed) >= 1, "a dash goes through")
	check(Break.fits(2.63, 7.76) and not Break.fits(5, 7.76), "a starter eats a hoop's blocks, not a five-stud lump")
end)

test("the network guard's limits hold what a client may send", function()
	local limit = NetConfig.LIMITS.BreakClaim
	check(limit ~= nil, "BreakClaim has a limit")
	local saved = EatConfig.CLAIM_MAX_AGE * (C.RAMS_PER_SECOND + C.PIECES_PER_SECOND) + C.RAM_BURST + C.PIECE_BURST
	check(limit.burst >= saved, "its burst holds what a stall saves up: " .. saved)
	check(limit.rate >= C.RAMS_PER_SECOND + C.PIECES_PER_SECOND, "its rate holds both buckets")
	-- a frame's packet: a full burst of eat claims and this frame's break claims, each an id byte and its body
	local frame = EatConfig.EAT_BURST * (1 + 28) + C.CLAIMS_PER_FRAME * (1 + 31)
	check(frame <= NetConfig.MAX_PACKET, "a frame's claims fit one packet: " .. frame)
	check(BreakProtocol.WAY_STEPS == 127, "a way fits an i8")
	check(C.LOOKAHEAD_MAX >= 2 / 30, "the look ahead covers two frames at 30 a second")
	check(C.NOSE_AHEAD <= MovementConfig.BODY_LENGTH / 2, "the nose is on the body")
end)

test("every vehicle is whole: a species with chunks to come apart in, worth what it's worth as prey", function()
	local seen = 0
	for species, def in C.WRECKS do
		seen += 1
		check(C.KINDS[species] == nil, species .. " isn't also a thing")
		check(FishConfig.SPECIES[species] ~= nil, species .. " is a species")
		local prey = EatConfig.PREY[species]
		check(prey ~= nil and def.food == prey.mass, species .. " is worth its prey's mass")
		local data = Sections.of(species)
		check(#data.chunks >= 2 and #data.chunks <= C.MAX_PIECES, species .. " has 2 to 32 chunks: " .. #data.chunks)
		check(C.MATERIALS[def.material] ~= nil, species .. "'s material is listed")
		check(
			C.ORDER[C.INDEX[species]] == species and C.defOf(species) == def,
			species .. " has its place in the order"
		)
		check(not string.find(C.nameOf(species), "[_%-]"), species .. " has a name to show: " .. C.nameOf(species))
		check(def.tough > 0 and def.float ~= 0, species .. " has a toughness and a drift")
		-- what flies comes down whole or not at all
		local flies = FishConfig.SPECIES[species].habitat == "air"
		check((def.whole == true) == flies, species .. " comes down whole if and only if it flies")
	end
	check(seen == 10, "ten vehicles: " .. seen)
	check(C.defOf("beach_hut") == C.KINDS.beach_hut and C.defOf("no-such-thing") == nil, "defOf finds things too")
end)

test("a vehicle's chunks become its pieces, where it is and as it's heading", function()
	local data = Sections.of("mini-sub")
	local mass = EatConfig.PREY["mini-sub"].mass
	local north = Break.wreckFrame(Vector3.new(100, -50, 200), Vector3.new(0, 0, -1))
	local pieces = Break.wreckPieces(data, north, 1, mass)
	check(#pieces == #data.chunks, "a piece a chunk")
	local share = 0
	for i, piece in pieces do
		share += piece.share
		local c = data.chunks[i].centre
		-- its frame's Z is back: heading north (-Z), a chunk at +Z as built lies to the south
		near(piece.centre.X, 100 + c[1], 1e-3, "x")
		near(piece.centre.Y, -50 + c[2], 1e-3, "y")
		near(piece.centre.Z, 200 + c[3], 1e-3, "z")
		near(piece.radius, data.chunks[i].reach, 1e-9, "its ball is its reach")
		check(piece.size >= piece.radius, "it's at least as big as its reach")
	end
	near(share, 1, 1e-9, "the shares add up to 1")
	-- heading east, what was ahead (north) is to the east
	local east = Break.wreckPieces(data, Break.wreckFrame(Vector3.new(100, -50, 200), Vector3.new(1, 0, 0)), 1, mass)
	for i in pieces do
		local c = data.chunks[i].centre
		near(east[i].centre.X, 100 - c[3], 1e-3, "turned east: x")
		near(east[i].centre.Z, 200 + c[1], 1e-3, "turned east: z")
	end
	-- twice as built: twice as far out, twice the reach
	local big = Break.wreckPieces(data, north, 2, mass)
	near((big[1].centre - north.Position).Magnitude, 2 * (pieces[1].centre - north.Position).Magnitude, 1e-3, "scaled")
	near(big[1].radius, 2 * pieces[1].radius, 1e-9, "its reach scaled")
	-- straight up or down, it still has a frame
	local up = Break.wreckFrame(Vector3.zero, Vector3.new(0, 1, 0))
	check(up.LookVector.Y > 0.99 and up.UpVector.Magnitude > 0.99, "a frame heading straight up")
	-- its box holds every chunk's ball (to what a 32-bit vector keeps)
	local centre, half = Break.bounds(pieces)
	for _, piece in pieces do
		local d = piece.centre - centre
		check(
			math.abs(d.X) + piece.radius <= half.X + 1e-3
				and math.abs(d.Y) + piece.radius <= half.Y + 1e-3
				and math.abs(d.Z) + piece.radius <= half.Z + 1e-3,
			"the box holds the ball"
		)
	end
	-- the seed key of a wreck is past any id, and its own
	check(Break.wreckKey(1, 1) > 65535 and Break.wreckKey(1, 1) ~= Break.wreckKey(1, 2), "wreck keys")
end)

test("the nose meets a vehicle's chunks, not the water round them", function()
	local data = Sections.of("attack-sub")
	local pieces = Break.wreckPieces(data, Break.wreckFrame(Vector3.zero, Vector3.new(0, 0, -1)), 1, 375)
	-- from 60 studs south of its middle, swimming north along its length: it meets a chunk
	local met, chunk = Break.sweepPieces(pieces, Vector3.new(0, 0, 60), Vector3.new(0, 0, -80), 2)
	check(met ~= nil and met > 0 and met < 1 and chunk >= 1 and chunk <= #pieces, "it's met")
	-- stopping short, or passing 40 studs over it: nothing
	check(Break.sweepPieces(pieces, Vector3.new(0, 0, 60), Vector3.new(0, 0, -20), 2) == nil, "short of it")
	check(Break.sweepPieces(pieces, Vector3.new(0, 40, 60), Vector3.new(0, 0, -120), 2) == nil, "over it")
	-- the first chunk met is the one nearest the start
	local first = pieces[chunk].centre.Z
	for _, piece in pieces do
		check(
			piece.centre.Z - C.CHUNK_SOLID * piece.radius <= first + C.CHUNK_SOLID * pieces[chunk].radius + 1e-6,
			"none before it"
		)
	end
end)

test("what flies comes down whole or not at all", function()
	local def = C.WRECKS.helicopter
	local pieces = row(12)
	local full = Break.full(12)
	local standing, off, through = Break.hit(def, pieces, full, 0.99 * def.tough, Vector3.new(0, 0, 0))
	check(standing == full and off == 0 and not through, "under what it takes: nothing")
	local keep
	standing, off, through, keep = Break.hit(def, pieces, full, 2 * def.tough, Vector3.new(0, 0, 0))
	check(standing == 0 and off == full and through, "over it: all of it")
	near(keep, math.sqrt(0.5), 1e-9, "and the shark keeps what it didn't take")
	-- a boat is dented like any thing
	standing, off, through =
		Break.hit(C.WRECKS["fishing-boat"], pieces, full, 0.3 * C.WRECKS["fishing-boat"].tough, Vector3.zero)
	check(off ~= 0 and standing ~= 0 and not through, "a boat is dented")
end)

test("vehicles' durabilities span the sharks", function()
	-- a shark of the roster at the length it's built, or `grown` times as long
	local function impact(name: string, speedOf: string, grown: number?): number
		local built = SharkSizes.length(name)
		local length = built * (grown or 1)
		return Break.impact(SharkSizes.volume(name, length), SwimStep.stats(length, built)[speedOf])
	end
	local W = C.WRECKS
	check(
		impact("lemon-shark", "dashSpeed") < C.DENT_MIN * W["mini-sub"].tough,
		"a starter's dash doesn't mark a mini-sub"
	)
	check(
		impact("lemon-shark", "dashSpeed", 3) >= W["mini-sub"].tough,
		"grown three times as long, its dash wrecks one"
	)
	check(impact("lemon-shark", "swimSpeed", 3) >= C.DENT_MIN * W["mini-sub"].tough, "and its swim dents one")
	check(impact("bull-shark", "swimSpeed") >= W["mini-sub"].tough, "a bull shark swims through one")
	check(
		impact("bull-shark", "dashSpeed") < C.DENT_MIN * W["fishing-boat"].tough,
		"but its dash doesn't mark a fishing boat"
	)
	check(
		impact("great-white", "boostSpeed") >= C.DENT_MIN * W["fishing-boat"].tough,
		"a great white's boost dents one"
	)
	check(impact("great-white", "dashSpeed") < W["fishing-boat"].tough, "and its dash doesn't smash one outright")
	check(impact("whale-shark", "boostSpeed") >= W["fishing-boat"].tough, "a whale shark's boost smashes one")
	check(impact("whale-shark", "boostSpeed") >= W["shark-cage"].tough, "and the shark cage")
	check(impact("whale-shark", "boostSpeed") >= W["attack-sub"].tough, "and an attack sub")
	check(impact("whale-shark", "boostSpeed") >= W.helicopter.tough, "and brings a helicopter down")
	check(impact("great-white", "dashSpeed") < W.helicopter.tough, "which a great white's dash doesn't")
	check(impact("megalodon", "swimSpeed") >= W["fighter-jet"].tough, "a megalodon swims through a fighter jet")
	check(impact("megalodon", "dashSpeed") < W.airliner.tough, "but its dash doesn't bring an airliner down")
	check(impact("megalodon", "dashSpeed") < C.DENT_MIN * W["cruise-ship"].tough, "nor mark a cruise ship")
	check(
		impact("megalodon", "dashSpeed", 3) >= W.airliner.tough,
		"grown three times as long it brings an airliner down"
	)
	check(impact("megalodon", "dashSpeed", 3) >= W["big-sub"].tough, "and goes through the big sub")
	check(impact("megalodon", "dashSpeed", 3) >= C.DENT_MIN * W["cruise-ship"].tough, "and dents a cruise ship")
	check(impact("megalodon", "dashSpeed", 3) < W["cruise-ship"].tough, "without sinking it in one")
	check(impact("megalodon", "dashSpeed", 3) < C.DENT_MIN * W["aircraft-carrier"].tough, "and can't mark a carrier")
	-- a megalodon eats an attack sub's chunks; a starter can't eat a fishing boat's
	local sub = Break.wreckPieces(Sections.of("attack-sub"), CFrame.new(), 1, EatConfig.PREY["attack-sub"].mass)
	local boat = Break.wreckPieces(Sections.of("fishing-boat"), CFrame.new(), 1, EatConfig.PREY["fishing-boat"].mass)
	local biggest, smallest = 0, math.huge
	for _, piece in sub do
		biggest = math.max(biggest, piece.size)
	end
	for _, piece in boat do
		smallest = math.min(smallest, piece.size)
	end
	check(
		Break.fits(biggest, SharkSizes.length("megalodon")),
		"a megalodon eats every chunk of an attack sub: " .. biggest
	)
	check(not Break.fits(smallest, 7.76), "a starter can't eat a chunk of a fishing boat: " .. smallest)
end)

test("pieces aren't carried through the world: a hit's velocity is cut to the room there is", function()
	local centre, half = Vector3.new(0, 0, 0), Vector3.new(2, 2, 2)
	local point = Vector3.new(0, 0, 1.5)
	local velocity = Vector3.new(0, 0, -40)
	local carry = math.min(40 * C.CARRY * 1.5, C.DEBRIS_MAX) / C.DRAG
	-- nothing in the way: as it was
	local asked = {}
	local open = Break.carried(point, velocity, centre, half, function(from, way)
		table.insert(asked, { from = from, way = way })
		return nil
	end)
	check(open == velocity, "open water changed it")
	-- the look starts where the way leaves the thing's own box, and goes as far as a piece is carried
	check(#asked == 1, "it looked " .. #asked .. " times")
	near(asked[1].from.Z, -2, 1e-6, "the look starts at the thing's far side")
	near(asked[1].way.Magnitude, carry, 1e-6, "and goes as far as a piece is carried")
	check(asked[1].way.Z < 0, "the way it's going")
	-- a wall half that far off: half the velocity
	local cut = Break.carried(point, velocity, centre, half, function()
		return carry / 2
	end)
	near(cut.Z, -20, 1e-6, "a wall half way cuts it in half")
	-- a wall right behind the thing: all but nothing, but still a way to go (the pieces drop where they are)
	local stopped = Break.carried(point, velocity, centre, half, function()
		return 0
	end)
	near(stopped.Magnitude, 0.05 * 40, 1e-6, "a wall against it leaves a twentieth")
	check(stopped.Z < 0, "still the way it was going")
	-- a wall further than pieces go: as it was
	local far = Break.carried(point, velocity, centre, half, function()
		return carry * 2
	end)
	check(far == velocity, "a wall out of reach changed it")
	-- no motion: nothing to ask
	local none = Break.carried(point, Vector3.zero, centre, half, function()
		error("looked for no motion")
	end)
	check(none == Vector3.zero, "no motion")
end)

test("the piece nearest a point, by its ball", function()
	local pieces = row(5)
	check(Break.nearest(pieces, Vector3.new(0, 0, 0)) == 1, "the first")
	check(Break.nearest(pieces, Vector3.new(3.2, 4, 0)) == 3, "the middle one")
	check(Break.nearest(pieces, Vector3.new(90, 0, 0)) == 5, "the last")
	-- a big piece further off is nearer by its ball than a small one close by
	local two = {
		{ centre = Vector3.new(0, 0, 0), radius = 0.5, size = 1, share = 0.5 },
		{ centre = Vector3.new(10, 0, 0), radius = 8, size = 9, share = 0.5 },
	}
	check(Break.nearest(two, Vector3.new(1.5, 0, 0)) == 2, "by its ball, not its middle")
end)

test("pushing a vehicle: what a shark's weight does to each", function()
	-- The shove is the shark's speed into it times its share of the two's weight (BreakService.pushFish).
	local function shove(shark: string, vehicle: string, speed: number): number
		local volume = SharkSizes.volume(shark)
		local share = math.max(volume / (volume + EatConfig.PREY[vehicle].mass), C.PUSH_SHARE_MIN)
		return math.min(speed * share, C.PUSH_MAX)
	end
	local function swim(shark: string): number
		return SwimStep.stats(SharkSizes.length(shark)).swimSpeed
	end
	-- how far a shove carries a vehicle before it eases back
	local carry = 1 / (FishConfig.PUSH_RETURN * math.exp(1))
	near(carry, 1.051, 1e-3, "a shove's reach, studs for each stud a second")
	local lemon, bull, meg = "lemon-shark", "bull-shark", "megalodon"
	local nudge = shove(lemon, "fishing-boat", swim(lemon)) * carry
	check(nudge > 2 and nudge < 8, "a starter's shove moves a fishing boat a few studs: " .. nudge)
	near(shove(lemon, "aircraft-carrier", swim(lemon)), C.PUSH_SHARE_MIN * swim(lemon), 1e-6, "the least share")
	check(
		shove(lemon, "mini-sub", swim(lemon)) >= shove(lemon, "fishing-boat", swim(lemon)),
		"a sub is lighter than a boat"
	)
	check(
		shove(bull, "fishing-boat", swim(bull)) > 1.5 * shove(lemon, "fishing-boat", swim(lemon)),
		"a bull shark shoves a fishing boat harder than a starter does"
	)
	check(shove(meg, "fishing-boat", swim(meg)) == C.PUSH_MAX, "a megalodon shoves one as hard as anything is shoved")
	check(
		shove(meg, "aircraft-carrier", swim(meg)) * carry < 0.1 * FishConfig.SPECIES["aircraft-carrier"].length,
		"and moves a carrier less than a tenth of its length"
	)
	check(FishConfig.PUSH_FAR > C.PUSH_MAX * carry, "one shove never takes a vehicle past PUSH_FAR")
	check(C.PUSH_MIN < C.MIN_SPEED * swim(lemon), "a push starts slower than the slowest crash")
	check(C.PUSH_BLOCKED > 0 and C.PUSH_BLOCKED < 1, "PUSH_BLOCKED is a share")
	check(C.PUSHES_PER_SECOND >= 1 / C.PUSH_EVERY, "the bucket refills as fast as one vehicle is pushed")
	check(C.BODY_MAX >= 1 and C.BODY_RANGE > 0, "vehicles have bodies")
	check(BreakProtocol.PUSH ~= BreakProtocol.RAM_FISH and BreakProtocol.PUSH <= 255, "a push is its own kind of claim")
end)

-- Support and the way through (2026-11-13): what's no longer held up comes down, a hit takes what's in the shark's
-- way first, and big blocks are cut smaller.

test("what's no longer held up comes down with a hit", function()
	-- a stack of three, the bottom on the ground: each joined to the next
	local pieces = {
		{ centre = Vector3.new(0, 0, 0), radius = 0.6, size = 1, share = 1 / 3 },
		{ centre = Vector3.new(0, 1, 0), radius = 0.6, size = 1, share = 1 / 3 },
		{ centre = Vector3.new(0, 2, 0), radius = 0.6, size = 1, share = 1 / 3 },
	}
	local links = { 0b010, 0b101, 0b010 }
	check(Break.supported(pieces, links, 0b001, 0b111) == 0b111, "a whole stack stands")
	check(Break.supported(pieces, links, 0b001, 0b101) == 0b001, "with its middle out, the top isn't held up")
	check(Break.supported(pieces, links, 0b001, 0b110) == 0, "with its bottom out, nothing is")
	-- a hit on the middle, from the side: the top comes down with it, the bottom stays
	local def = { tough = 1000, food = 1, pieces = 3, material = "wood", float = -3 }
	local way = Vector3.new(1, 0, 0)
	local standing, off, through = Break.hit(def, pieces, 0b111, 200, Vector3.new(-1, 1, 0), way, 0.3, links, 0b001)
	check(standing == 0b001 and off == 0b110, "the middle off takes the top with it: " .. standing .. " " .. off)
	check(through, "with nothing left in its way, the shark goes through")
	-- the same without joins is the old rule: a third off leaves two thirds, over COLLAPSE, standing
	standing, off = Break.hit(def, pieces, 0b111, 200, Vector3.new(-1, 1, 0))
	check(standing == 0b101 and off == 0b010, "without joins only the middle comes off")
end)

test("a thing nothing holds up keeps its biggest joined part", function()
	-- a ring of six, each joined to the next
	local pieces = {}
	local links = {}
	for i = 1, 6 do
		local angle = 2 * math.pi * i / 6
		local centre = Vector3.new(math.cos(angle), math.sin(angle), 0) * 3
		pieces[i] = { centre = centre, radius = 1.6, size = 1, share = 1 / 6 }
		local before, after = (i - 2) % 6 + 1, i % 6 + 1
		links[i] = bit32.bor(bit32.lshift(1, before - 1), bit32.lshift(1, after - 1))
	end
	local all = Break.full(6)
	check(Break.supported(pieces, links, 0, all) == all, "a whole ring stays")
	local two = bit32.band(all, bit32.bnot(0b000011))
	check(
		Break.supported(pieces, links, 0, two) == two,
		"with two side by side out, the arc left is one part and stays"
	)
	local apart = bit32.band(all, bit32.bnot(0b001001))
	local kept = Break.supported(pieces, links, 0, apart)
	check(Break.count(kept) == 2 and bit32.band(kept, apart) == kept, "with two apart out, one of the two arcs stays")
	check(kept == Break.supported(pieces, links, 0, apart), "the same one every time")
end)

test("a hit takes what's in the shark's way first, and it's through once that's gone", function()
	-- a row of five along z, and two either side of its second piece; each of the row a little over DENT_MIN of it
	local pieces = {}
	for k = 1, 5 do
		pieces[k] = { centre = Vector3.new(0, 0, -k), radius = 0.55, size = 1, share = 0.16 }
	end
	pieces[6] = { centre = Vector3.new(-1.2, 0, -2), radius = 0.55, size = 1, share = 0.1 }
	pieces[7] = { centre = Vector3.new(1.2, 0, -2), radius = 0.55, size = 1, share = 0.1 }
	local links = { 0b0000010, 0b1100101, 0b0001010, 0b0010100, 0b0001000, 0b0000010, 0b0000010 }
	local ground = Break.full(7) -- all on the ground
	local def = { tough = 1000, food = 1, pieces = 7, material = "stone", float = -3 }
	local way, point = Vector3.new(0, 0, -1), Vector3.new(0, 0, -0.4)
	check(
		Break.inWay(pieces[3], point, way, 0.4) and not Break.inWay(pieces[6], point, way, 0.4),
		"the row is in its way"
	)
	-- a little: the first of the row only
	local standing, off, through = Break.hit(def, pieces, Break.full(7), 160, point, way, 0.4, links, ground)
	check(off == 0b0000001 and not through, "a little takes the first in its way, and stops it")
	-- the row's share: the whole row, the sides still standing, and through
	standing, off, through = Break.hit(def, pieces, Break.full(7), 800, point, way, 0.4, links, ground)
	check(off == 0b0011111 and standing == 0b1100000, "the row in its way comes off first, the sides stand: " .. off)
	check(through, "with nothing in its way, it's through")
	-- nearest first without a way, as before
	standing, off = Break.hit(def, pieces, Break.full(7), 480, Vector3.new(0, 0, -2))
	check(Break.has(off, 2) and Break.count(off) == 3, "with no way given, the pieces nearest the point")
end)

test("what comes down far from a hit falls more than it flies", function()
	local close = { centre = Vector3.new(0, 0, -1), radius = 0.5, size = 1, share = 0.5 }
	local far = { centre = Vector3.new(0, 0, -30), radius = 0.5, size = 1, share = 0.5 }
	local batch = { t0 = 0, point = Vector3.new(0, 0, 0), velocity = Vector3.new(0, 0, -40), seed = 12345 }
	local floorY = SEA - 200
	local a = (Break.pieceAt(batch, 1, close, 0, floorY, 0.2) - close.centre).Magnitude
	local b = (Break.pieceAt(batch, 1, far, 0, floorY, 0.2) - far.centre).Magnitude
	check(b < 0.25 * a, "a piece 30 studs off moves a quarter as far or less: " .. a .. " " .. b)
	check(b > 0, "but it still moves")
end)

test("big blocks are cut into blocks about the kind's size, never more than FRAGMENT_MOST in all", function()
	local nx, ny, nz = Break.cells(Vector3.new(26, 14, 20), 6)
	check(nx == 5 and ny == 3 and nz == 4, "a 26 by 14 by 20 rock, at 6 studs: " .. nx .. " " .. ny .. " " .. nz)
	nx, ny, nz = Break.cells(Vector3.new(7, 2, 6.5), 6)
	check(nx == 1 and ny == 1 and nz == 1, "a side a quarter over the size isn't cut, so no sliver")
	local sizes = { Vector3.new(26, 14, 20), Vector3.new(20, 12, 16), Vector3.new(4, 4, 4) }
	local plan = Break.cutPlan(sizes, { true, true, true }, 6, C.FRAGMENT_MOST)
	local total = 0
	for _, n in plan do
		total += n.X * n.Y * n.Z
	end
	check(total <= C.FRAGMENT_MOST and total > 3, "a big rock's blocks come to at most FRAGMENT_MOST: " .. total)
	check(plan[1].X >= plan[2].X, "the biggest block is cut at least as much as the next")
	plan = Break.cutPlan(sizes, { false, true, true }, 6, C.FRAGMENT_MOST)
	check(plan[1] == Vector3.new(1, 1, 1), "what can't be cut stays whole")
	for kind, def in C.KINDS do
		if def.fragment then
			check(def.pieces <= C.MAX_PIECES and def.pieces >= 4, kind .. " breaks in more pieces than its blocks")
		end
	end
	check(C.KINDS.rock_big.fragment ~= nil and C.KINDS.rock_land.fragment ~= nil, "the rocks are cut")
end)

test("two boxes are joined where they touch, and a thing's joins go by its pieces", function()
	local unit = Vector3.new(1, 1, 1)
	check(Break.boxesTouch(CFrame.new(0, 0, 0), unit, CFrame.new(1.1, 0, 0), unit, 0.25), "a tenth apart: joined")
	check(not Break.boxesTouch(CFrame.new(0, 0, 0), unit, CFrame.new(1.4, 0, 0), unit, 0.25), "0.4 apart: not")
	local turned = CFrame.new(1.25, 0, 0) * CFrame.Angles(0, 0, math.pi / 4)
	check(Break.boxesTouch(CFrame.new(0, 0, 0), unit, turned, unit, 0.25), "a turned box's corner reaches it")
	local corner = CFrame.new(1.3, 1.3, 0) * CFrame.Angles(0, 0, 0.1)
	check(not Break.boxesTouch(CFrame.new(0, 0, 0), unit, corner, unit, 0.25), "corner to corner and apart: not")
	-- four parts in a row, the first and third one piece: that piece and the second are joined both ways
	local frames = { CFrame.new(0, 0, 0), CFrame.new(1, 0, 0), CFrame.new(2, 0, 0), CFrame.new(10, 0, 0) }
	local sizes = { unit, unit, unit, unit }
	local links = Break.links(frames, sizes, { 1, 2, 1, 3 }, 3, 0.25)
	check(links[1] == 0b010 and links[2] == 0b001 and links[3] == 0, "joins by piece: " .. table.concat(links, " "))
	local text = Break.encodeLinks({ 0xFFFFFFFF, 0, 5 })
	local back = Break.decodeLinks(text, 3)
	check(
		back[1] == 0xFFFFFFFF and back[2] == 0 and back[3] == 5,
		"joins come back as the Model carries them: " .. text
	)
	-- a wreck's chunks are joined where their balls meet
	local data = Sections.of("attack-sub")
	local wreck = Break.wreckPieces(data, CFrame.new(0, -50, 0), 1, 100)
	local wl = Break.wreckLinks(wreck)
	local joined = 0
	for _, mask in wl do
		if mask ~= 0 then
			joined += 1
		end
	end
	check(
		joined >= #wreck - 1,
		"an attack sub's chunks are nearly all joined to another: " .. joined .. " of " .. #wreck
	)
	check(Break.supported(wreck, wl, 0, Break.full(#wreck)) == Break.full(#wreck), "a whole wreck is one joined part")
end)

test("small loose pieces go sooner", function()
	local small = { centre = Vector3.zero, radius = 1, size = 1, share = 0.1 }
	local big = { centre = Vector3.zero, radius = 4, size = 5, share = 0.1 }
	check(Break.pieceTime(small) == C.PIECE_TIME_SMALL, "a small piece goes at PIECE_TIME_SMALL")
	check(Break.pieceTime(big) == C.PIECE_TIME, "a big one at PIECE_TIME")
	check(C.PIECE_TIME_SMALL < C.PIECE_TIME and C.WRECK_MOST > C.WRECK_TIME, "the times are in order")
	check(C.REST_SOLID >= C.PIECE_SMALL, "what stops a shark at rest is never a small piece")
end)

-- The memory and performance pass (2026-11-21): what a client no longer does every frame, shown to say the same.

test("a vehicle's chunks are swept, found and boxed where they are, as the pieces made of them would be", function()
	local random = stream(21)
	local cases = 0
	for species in C.WRECKS do
		local data = Sections.of(species)
		local mass = EatConfig.PREY[species].mass
		local long = FishConfig.SPECIES[species].length
		for _ = 1, 60 do
			local position = Vector3.new(random() - 0.5, random() - 0.5, random() - 0.5) * 4000
			local heading = Vector3.new(random() - 0.5, (random() - 0.5) * 0.6, random() - 0.5).Unit
			-- (as a claim carries them)
			position = Vector3.new(Break.f32(position.X), Break.f32(position.Y), Break.f32(position.Z))
			heading = Vector3.new(Break.f32(heading.X), Break.f32(heading.Y), Break.f32(heading.Z))
			local frame = Break.wreckFrame(position, heading)
			local scale = (0.6 + random()) * long / math.max(data.length, 1e-3)
			local pieces = Break.wreckPieces(data, frame, scale, mass)
			-- a nose coming at it from somewhere round it, sometimes past it
			local from = position + Vector3.new(random() - 0.5, random() - 0.5, random() - 0.5) * 2.4 * long
			local aim = position + Vector3.new(random() - 0.5, random() - 0.5, random() - 0.5) * 0.9 * long
			local step = (aim - from) * (0.2 + 1.2 * random())
			local radius = random() * 0.1 * long
			local solid = if random() < 0.3 then 0.3 + random() else nil
			local met, piece = Break.sweepPieces(pieces, from, step, radius, solid)
			local metNow, pieceNow = Break.sweepChunks(data, frame, scale, from, step, radius, solid)
			check(met == metNow and piece == pieceNow, species .. ": the sweep says the same, to the last bit")
			if met then
				cases += 1
			end
			check(
				Break.nearest(pieces, aim) == Break.nearestChunk(data, frame, scale, aim),
				species .. ": the nearest chunk is the nearest piece"
			)
			local centre, half = Break.bounds(pieces)
			local centreNow, halfNow = Break.chunkBounds(data, frame, scale)
			check(centre == centreNow and half == halfNow, species .. ": the box is the same box")
		end
	end
	check(cases > 100, "enough of the sweeps met something to mean anything: " .. cases)
end)

test("a loose piece fades in quarters over its last PIECE_FADE seconds, and says when it next changes", function()
	local span = C.PIECE_FADE
	local quarters, wait = Break.fade(30)
	check(quarters == 0, "with long to go it hasn't faded")
	near(wait, 30 - 0.75 * span, 1e-9, "and its first quarter is 0.75 of the fade from its end")
	check(Break.fade(span) == 0 and Break.fade(0.76 * span) == 0, "the first quarter of the fade shows nothing yet")
	check(Break.fade(0.75 * span) == 1 and Break.fade(0.51 * span) == 1, "then a quarter gone")
	check(Break.fade(0.5 * span) == 2 and Break.fade(0.26 * span) == 2, "then half")
	check(Break.fade(0.25 * span) == 3 and Break.fade(1e-6) == 3, "then all but gone, to its end")
	-- as it was worked out every frame until 2026-11-21
	local random = stream(31)
	for _ = 1, 1000 do
		local left = random() * span
		if left > 0 then
			check(Break.fade(left) == math.floor(4 * (1 - left / span)), "the same quarters as before: " .. left)
		end
	end
	-- looked at only when it next changes: four looks in its life at rest, each later than the last, ending at its end
	for _, start in { 44.9, 19.3, span, 1.2, 0.8, 0.3 } do
		local left = start
		local looks, last = 0, -1
		while left > 1e-9 and looks < 10 do
			local now, after = Break.fade(left)
			check(now > last or looks == 0, "each look finds it further faded: " .. now)
			check(after > 0, "and the next is later: " .. after)
			last = now
			left -= after
			looks += 1
		end
		near(left, 0, 1e-6, "the last look's wait ends at its end, from " .. start)
		check(looks <= 4 and looks >= 1, "at most four looks, from " .. start .. ": " .. looks)
	end
end)

test("a piece at rest stops a shark only once it's clear of it, and never one that can eat it", function()
	local centre = Vector3.new(100, -30, 40)
	local radius, size = 4, 5
	local length = 7.76 -- a starter: it eats up to 0.6 of its length, 4.7 studs solid
	check(not Break.fits(size, length), "a starter can't eat a five-stud lump")
	local clear = radius + C.REST_CLEAR * length
	local far = centre + Vector3.new(clear + 0.1, 0, 0)
	local close = centre + Vector3.new(clear - 0.1, 0, 0)
	check(Break.restSolid(centre, radius, size, false, far, length), "clear of it, it stops the shark")
	check(not Break.restSolid(centre, radius, size, false, close, length), "on it, it doesn't start to")
	check(Break.restSolid(centre, radius, size, true, close, length), "but one that stops it already goes on doing so")
	check(Break.restSolid(centre, radius, size, true, centre, length), "even with the shark at its middle")
	check(not Break.restSolid(centre, radius, size, true, nil, length), "with no shark, nothing stops anything")
	check(not Break.restSolid(centre, radius, size, false, nil, 0), "nor starts to")
	-- grown big enough to eat it, it stops it no more, wherever it is
	local grown = size / C.PIECE_FIT + 0.01
	check(Break.fits(size, grown), "a shark that long eats it")
	check(not Break.restSolid(centre, radius, size, true, far, grown), "so it doesn't stop it, though it did")
	check(not Break.restSolid(centre, radius, size, false, far + Vector3.new(500, 0, 0), grown), "from however far")
	check(C.REST_CLEAR > 0 and C.REST_LOOK > 0 and C.REST_LOOK <= 1, "it's looked at a few times a second at the least")
	check(C.REST_CELL > 0 and C.REST_CELL <= C.GRID_CELL, "pieces at rest are filed no coarser than things")
end)

test("the heap of what's due hands back the soonest, and each one knows its place in it", function()
	local random = stream(41)
	local function sound(heap)
		for k, item in heap do
			check(item.at == k, "each knows its place: " .. item.at .. " at " .. k)
			local parent = k // 2
			check(parent < 1 or heap[parent].due <= item.due, "none is due before the one over it")
		end
	end
	for round = 1, 30 do
		local heap, inside = {}, {}
		for step = 1, 300 do
			local roll = random()
			if roll < 0.5 or #inside == 0 then
				local item = { due = math.floor(random() * 50), at = 0, name = round * 1000 + step }
				Break.dueAdd(heap, item)
				table.insert(inside, item)
			elseif roll < 0.75 then
				-- one taken out from anywhere
				local k = 1 + math.floor(random() * #inside)
				local item = inside[k]
				inside[k] = inside[#inside]
				inside[#inside] = nil
				check(Break.dueTake(heap, item), "it was in it")
				check(not Break.dueTake(heap, item), "and isn't twice")
			else
				-- one whose time has changed, sooner or later
				local item = inside[1 + math.floor(random() * #inside)]
				item.due = math.floor(random() * 50)
				Break.dueMoved(heap, item)
			end
			check(#heap == #inside, "as many in it as were put in and not taken out")
			if step % 25 == 0 then
				sound(heap)
			end
		end
		sound(heap)
		-- emptied from the top, they come soonest first
		local last = -math.huge
		while heap[1] do
			local first = heap[1]
			check(first.due >= last, "the soonest first: " .. first.due .. " after " .. last)
			last = first.due
			check(Break.dueTake(heap, first), "the first comes out")
		end
		check(#heap == 0, "and it's empty")
	end
	-- one that was never in it, or is in another, isn't taken out of this one
	local a, b = {}, {}
	local one, other = { due = 1, at = 0 }, { due = 2, at = 0 }
	Break.dueAdd(a, one)
	Break.dueAdd(b, other)
	check(not Break.dueTake(a, other) and #a == 1 and a[1] == one, "one in another heap is left where it is")
	check(not Break.dueTake(a, { due = 0, at = 1 }), "nor one that was never in any")
end)
