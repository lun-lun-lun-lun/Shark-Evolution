--!nocheck
-- Specs for the bite rules (wiki/systems/eating-and-bites.md, wiki/systems/sections-and-skeletons.md): how prey of each
-- size is eaten, what a bite takes, and the tug between a shark and what's in its jaws.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local test, check, near = Harness.test, Harness.check, Harness.near

local EatConfig = Loader.require("src/shared/Eating/EatConfig.luau")
local Growth = Loader.require("src/shared/Eating/Growth.luau")
local Sections = Loader.require("src/shared/Eating/Sections.luau")
local BreakConfig = Loader.require("src/shared/Break/BreakConfig.luau")
local SectionData = Loader.require("src/shared/Eating/SectionData.luau")
local Tug = Loader.require("src/shared/Eating/Tug.luau")
local FishConfig = Loader.require("src/shared/Fish/FishConfig.luau")
local SharkSizes = Loader.require("src/shared/Swim/SharkSizes.luau")
local SwimStep = Loader.require("src/shared/Movement/SwimStep.luau")
local MovementConfig = Loader.require("src/shared/Movement/MovementConfig.luau")
local Swell = Loader.require("src/shared/Water/Swell.luau")
local WaterConfig = Loader.require("src/shared/Water/WaterConfig.luau")

local function waterTop(pos, t)
	return WaterConfig.SEA_LEVEL_Y + Swell.height(pos.X, pos.Z, t)
end

local C = EatConfig

-- A shark by its size: a lemon at S, grown, and a few others.
local function shark(name, class, scale)
	scale = scale or 1
	local length = SharkSizes.length(name) * scale
	return length, SharkSizes.volume(name, length), class
end

local function modeOf(sharkName, class, scale, species)
	local length, volume, c = shark(sharkName, class, scale)
	return Growth.eatMode(length, volume, c, FishConfig.SPECIES[species].length, C.PREY[species])
end

test("prey in a lower size category is devoured whole", function()
	-- A starter at its base and what it was always meant to eat.
	for _, species in { "reef-fish", "sardine", "shrimp-swarm", "hermit-crab", "squid", "seagull" } do
		local mode, gap = modeOf("lemon-shark", 1, 1, species)
		check(gap < 0, species .. " is below a starter: gap " .. gap)
		check(mode == "snap" or mode == "swallow", species .. " goes down whole: " .. mode)
	end
	-- A great white on a bull shark (M) and a barracuda.
	local mode, gap = modeOf("great-white", 3, 1, "bull-shark")
	check(gap < 0 and mode == "swallow", "a bull shark down a great white: " .. mode .. " " .. gap)
	mode, gap = modeOf("great-white", 3, 1, "barracuda")
	check(gap < 0, "a barracuda down a great white: " .. gap)
end)

test("what's smaller than the biggest shark on a shark's rung goes down whole", function()
	-- The user's rule, on each shark's own size: a great white takes anything up to about 43 studs.
	for _, species in { "orca", "lionfish", "mini-sub", "shark-brute", "giant-squid", "bull-shark" } do
		local mode, gap = modeOf("great-white", 3, 1, species)
		check(gap < 0 and mode ~= "tussle", species .. " down a great white: " .. mode .. " " .. gap)
	end
	-- A starter takes what's shorter than it, and grown past 10.4 studs what's up to 13.
	for _, species in { "tuna", "ocean-sunfish", "squid" } do
		local mode, gap = modeOf("lemon-shark", 1, 1, species)
		check(gap < 0 and mode ~= "tussle", species .. " down a starter: " .. mode .. " " .. gap)
	end
	local mode, gap = modeOf("lemon-shark", 2, 1.46, "barracuda")
	check(gap < 0, "a barracuda down a lemon at 1.46 times: " .. mode .. " " .. gap)
	-- Sized for each shark, not its letter: an 18-stud S shark swallows an orca, and a 7.8-stud one doesn't.
	mode, gap = modeOf("leopard-shark", 1, 1, "stingray")
	check(gap < 0, "a stingray down a leopard shark: " .. mode .. " " .. gap)
	mode, gap = modeOf("lemon-shark", 1, 1, "orca")
	check(mode == "tussle" and gap >= 1, "an orca isn't down a lemon shark: " .. mode .. " " .. gap)
end)

test("about its own size or the next rung up is a fight for a large portion", function()
	local mode, gap = modeOf("great-white", 3, 1, "tiger-shark")
	check(mode == "tussle" and gap == 0, "great white and tiger shark: " .. mode .. " " .. gap)
	mode, gap = modeOf("lemon-shark", 1, 1, "lemon-shark")
	check(mode == "tussle" and gap == 0, "lemon and lemon: " .. mode .. " " .. gap)
	mode, gap = modeOf("lemon-shark", 1, 1, "barracuda")
	check(mode == "tussle" and gap == 0, "a starter and a barracuda, a rung up: " .. mode .. " " .. gap)
	mode, gap = modeOf("great-white", 3, 1, "whale-shark")
	check(mode == "tussle" and gap == 0, "a great white and a whale shark, a rung up: " .. mode .. " " .. gap)
end)

test("the bigger the prey, the more the struggle and the less it takes", function()
	local mode, gap = modeOf("great-white", 3, 1, "megalodon")
	check(mode == "tussle" and gap >= 1, "great white and megalodon: " .. mode .. " " .. gap)
	local _, huge = modeOf("great-white", 3, 1, "cachalot")
	check(huge > gap, "a cachalot is further up than a megalodon: " .. huge)
	for g = 0, 6 do
		check(Growth.byGap(C.PORTION, g + 1) <= Growth.byGap(C.PORTION, g), "less at gap " .. g)
	end
	for g = 0, 2 do
		check(Growth.byGap(C.TEAR_TIME, g + 1) >= Growth.byGap(C.TEAR_TIME, g), "longer at gap " .. g)
		check(Growth.byGap(C.TEAR_TIME, g) <= 2, "the thrashing is short at gap " .. g)
	end
	-- A starter against a giant takes a nick, or can't bite at all.
	local giant = modeOf("lemon-shark", 1, 1, "moby")
	check(giant == "nick" or giant == "needs", "a starter and Moby: " .. giant)
end)

test("growing moves what a starter fights down to what it swallows", function()
	for _, species in { "barracuda", "stingray", "lionfish" } do
		local mode, gap = modeOf("lemon-shark", 1, 1, species)
		check(mode == "tussle" and gap == 0, species .. " at its base: " .. mode .. " " .. gap)
		_, gap = modeOf("lemon-shark", 3, 2.12, species)
		check(gap < 0, species .. " grown 2.12 times: " .. gap)
	end
end)

test("hazards can't be bitten below the class they need, whatever their size", function()
	for _, species in { "jellyfish", "pufferfish", "electric-eel", "volt-jelly", "sea-mine" } do
		check(modeOf("lemon-shark", 1, 1, species) == "needs", species .. " needs a class")
	end
	check(modeOf("lemon-shark", 2, 1.46, "jellyfish") ~= "needs", "M is enough for a jellyfish")
	check(modeOf("lemon-shark", 2, 1.46, "volt-jelly") == "needs", "but not for a volt jelly")
	check(modeOf("megalodon", 5, 1, "sea-mine") == "needs", "and nothing bites a sea mine")
end)

test("a person goes by its category alone", function()
	local mode, gap = modeOf("lemon-shark", 1, 1, "swimmer")
	check(mode == "tussle" and gap == 0, "a fight at S: " .. mode)
	mode, gap = modeOf("leopard-shark", 1, 1, "diver")
	check(mode == "tussle" and gap == 0, "for any S shark: " .. mode)
	mode, gap = modeOf("lemon-shark", 2, 1.46, "swimmer")
	check(gap < 0 and mode ~= "tussle", "swallowed whole at M: " .. mode)
	mode, gap = modeOf("great-white", 3, 1, "swimmer")
	check(gap < 0 and mode ~= "tussle", "and at L: " .. mode)
end)

test("every species has its sections or is an avatar", function()
	for name, species in FishConfig.SPECIES do
		local prey = C.PREY[name]
		check(prey ~= nil, name .. " has no prey entry")
		if species.draw == "avatar" then
			check(prey.avatar == true, name .. " is an avatar")
		elseif name ~= "sea-mine" and name ~= "shrimp-swarm" and name ~= "seagull-resting" then
			local data = SectionData[name]
			check(data ~= nil, name .. " has no sections")
			if data then
				check(#data.chunks >= 1 and #data.chunks <= 32, name .. " has " .. #data.chunks .. " chunks")
				local total = 0
				for _, chunk in data.chunks do
					total += chunk.share
				end
				near(total, 1, 0.02, name .. "'s shares")
			end
		end
	end
end)

test("sizes decide how many sections: fewer on small things, far more on giants", function()
	check(#SectionData["sardine"].chunks <= 4, "a sardine: " .. #SectionData["sardine"].chunks)
	check(math.abs(#SectionData["great-white"].chunks - 12) <= 1, "a great white")
	check(#SectionData["cruise-ship"].chunks >= 20, "a cruise ship")
	check(#SectionData["kraken"].chunks >= 20, "a kraken") -- arms in pieces, up to MAX_LIMB_PIECES, and a smaller body
	check(#SectionData["scp-169"].chunks >= 28, "the biggest thing there is")
end)

test("a same-size bite takes a large portion near the mouth", function()
	local data = SectionData["great-white"]
	local mask = Sections.full(data)
	local tail = data.chunks[#data.chunks]
	local point = Vector3.new(tail.centre[1], tail.centre[2], tail.centre[3])
	local wear = {}
	local after, off, eaten = Sections.take(data, mask, wear, point, Growth.byGap(C.PORTION, 0), nil)
	check(
		eaten >= Growth.byGap(C.PORTION, 0) - 0.02 and eaten <= Growth.byGap(C.PORTION, 0) + 0.16,
		"the portion: " .. eaten
	)
	check(off >= 1, "something came off: " .. off)
	check(not Sections.has(after, #data.chunks), "the chunk at the mouth went")
	near(Sections.left(data, after), 1 - eaten, 0.03, "what's left")
end)

test("a small bite wears a chunk down before it comes off", function()
	local data = SectionData["great-white"]
	local mask = Sections.full(data)
	local c = data.chunks[6]
	local point = Vector3.new(c.centre[1], c.centre[2], c.centre[3])
	local wear = {}
	local tiny = Growth.byGap(C.PORTION, 5)
	local after, off = Sections.take(data, mask, wear, point, tiny, nil)
	check(after == mask and off == 0, "nothing comes off at once")
	local bites = 1
	while after == mask and bites < 2000 do
		after, off = Sections.take(data, after, wear, point, tiny, nil)
		bites += 1
	end
	check(after ~= mask and bites > 3, "it wears through in the end: " .. bites .. " bites")
end)

test("eating to the end takes everything", function()
	for _, name in { "great-white", "barracuda", "sardine", "kraken" } do
		local data = SectionData[name]
		local mask = Sections.full(data)
		local wear = {}
		local bites = 0
		local total = 0
		while mask ~= 0 and bites < 200 do
			local after, _, eaten = Sections.take(data, mask, wear, Vector3.new(0, 0, 0), 0.3, nil)
			mask = after
			total += eaten
			bites += 1
		end
		check(mask == 0, name .. " is eaten in the end")
		near(total, 1, 0.05, name .. "'s total")
	end
end)

test("a person loses hands before arms, and its body last", function()
	local data = Sections.HUMANOID
	near(
		(function()
			local total = 0
			for _, chunk in data.chunks do
				total += chunk.share
			end
			return total
		end)(),
		1,
		1e-6,
		"shares"
	)
	local mask = Sections.full(data)
	local wear = {}
	-- A small bite near the left hand takes the hand alone.
	local hand = data.chunks[1]
	local point = Vector3.new(hand.centre[1], hand.centre[2], hand.centre[3])
	local after, off = Sections.take(data, mask, wear, point, 0.03, nil)
	check(off == 1, "one piece: " .. off)
	check(not Sections.has(after, 1) and Sections.has(after, 2), "the hand went, the forearm stayed")
	-- A bigger one rips the rest of that arm off at the shoulder: the forearm hangs from the upper arm.
	local whole
	whole, off = Sections.take(data, after, wear, point, 0.12, nil)
	check(not Sections.has(whole, 2) and not Sections.has(whole, 3), "the rest of the arm went")
	-- The body and head don't go until every limb has.
	local m = Sections.full(data)
	local w = {}
	local body = data.chunks[13]
	local at = Vector3.new(body.centre[1], body.centre[2], body.centre[3])
	local seenBodyGone = false
	while m ~= 0 do
		local before = m
		m = Sections.take(data, m, w, at, 0.12, nil)
		if not Sections.has(m, 13) then
			seenBodyGone = true
			for i = 1, 12 do
				check(not Sections.has(before, i) or not Sections.has(m, i), "a limb was left when the body went")
			end
		end
	end
	check(seenBodyGone, "it went in the end")
end)

test("a tug goes to the stronger, a little to the faster", function()
	-- A lemon holding a barracuda has its way, mostly; a lemon on a mini-sub is dragged.
	local lemon = SharkSizes.volume("lemon-shark")
	local swim = Tug.swimSpeed(7.9)
	near(swim, 30, 1e-6, "a lemon swims at 30")
	local fleeing = Tug.fleeSpeed("barracuda")
	local cuda = Tug.share(lemon, swim, C.PREY.barracuda.mass, fleeing, 1)
	check(cuda < 0.5, "a lemon outpulls a barracuda: " .. cuda)
	local sub = Tug.share(lemon, swim, C.PREY["mini-sub"].mass, Tug.fleeSpeed("mini-sub"), 1)
	check(sub > cuda and Tug.towed(sub), "a mini-sub tows a lemon: " .. sub)
	check(not Tug.towed(cuda), "a barracuda hangs from its jaws")
	local whale = Tug.share(lemon, swim, C.PREY.cachalot.mass, Tug.fleeSpeed("cachalot"), 1)
	check(whale > 0.95, "a whale doesn't notice: " .. whale)
	-- Eaten down, it weakens; going faster, the shark pulls harder; a stopped shark is dragged.
	check(Tug.share(lemon, swim, C.PREY.barracuda.mass, fleeing, 0.4) < cuda, "weaker as it's eaten")
	check(Tug.share(lemon, 54, C.PREY.barracuda.mass, fleeing, 1) < cuda, "going faster pulls harder")
	check(Tug.share(lemon, 2, C.PREY.barracuda.mass, fleeing, 1) > 0.5, "stopped, it's dragged")
	check(Tug.share(lemon, swim, C.PREY.barracuda.mass, fleeing, 0) == 0, "dead weight doesn't pull")
	-- One step up the ladder is 2.56 times the pull, at the speeds the game gives.
	local big = Tug.strength(3.09, 1.2) / Tug.strength(1, 1)
	near(big, 2.56, 0.1, "a step up")
end)

test("prey too fast to hold on to only takes a nick", function()
	-- (the fighter jet was, until vehicles stopped being bitten on 2026-11-13; no species is now, and the rule stays)
	local fast = { class = 4, mass = 2000, fast = true }
	local jet = FishConfig.SPECIES["fighter-jet"].length
	local length, volume, c = shark("horn-shark", 1)
	check(Growth.eatMode(length, volume, c, jet, fast) == "nick", "a small shark takes a nick")
	length, volume, c = shark("whale-shark", 4)
	check(Growth.eatMode(length, volume, c, jet, fast) ~= "tussle", "a big one swallows it")
end)

test("vehicles are never bitten: every shark, at any size, rams them", function()
	-- the user, 2026-11-13: "Sharks wouldnt be biting vehicles, they'd need speed and heaviness to ram and destroy them"
	local sharks = {
		{ "lemon-shark", 1, 1 },
		{ "lemon-shark", 3, 2.12 },
		{ "great-white", 4, 1 },
		{ "megalodon", 6, 1 },
		{ "megalodon", 9, 3 },
	}
	local vehicles = 0
	for species, prey in C.PREY do
		if not prey.vehicle then
			continue
		end
		vehicles += 1
		for _, s in sharks do
			local mode = modeOf(s[1], s[2], s[3], species)
			check(mode == "ram", s[1] .. " x" .. s[3] .. " and " .. species .. ": " .. mode)
		end
	end
	check(vehicles == 10, "ten vehicles: " .. vehicles)
	-- and nothing else is rammed
	for species, prey in C.PREY do
		if not prey.vehicle and FishConfig.SPECIES[species] then
			check(modeOf("megalodon", 6, 1, species) ~= "ram", species .. " isn't a vehicle")
		end
	end
end)

test("the vehicles are the species that wreck", function()
	for species in BreakConfig.WRECKS do
		check(C.PREY[species] ~= nil and C.PREY[species].vehicle == true, species .. " wrecks, so it's a vehicle")
	end
	for species, prey in C.PREY do
		if prey.vehicle then
			check(BreakConfig.WRECKS[species] ~= nil, species .. " is a vehicle, so it wrecks")
		end
	end
end)

test("a tow stays inside the server's speed check", function()
	-- Whatever tows a shark goes no faster than the check allows it, so a towed shark is never pulled back. It goes at its
	-- flee speed, or along its school's path if it doesn't care.
	local worst, who = 0, ""
	local towing = 0
	for _, name in SharkSizes.order do
		local base = table.find(C.TIERS, SharkSizes.tier(name))
		if base then
			for step = 0, 2 do
				local scale = C.TIER_STEP ^ step
				local length, volume = shark(name, base, scale)
				local limit = SwimStep.stats(length).maxSpeed * MovementConfig.CHECK_SPEED_SLACK
				for species, kind in FishConfig.SPECIES do
					local prey = C.PREY[species]
					if prey then
						local mode, gap = Growth.eatMode(length, volume, base + step, kind.length, prey)
						local share = Tug.share(volume, Tug.swimSpeed(length), prey.mass, Tug.fleeSpeed(species), 1)
						if mode == "tussle" and Tug.towed(share) then
							towing += 1
							local speed = if gap >= C.UNFAZED_GAP
								then math.max(kind.speed * kind.length, Tug.fleeSpeed(species))
								else Tug.fleeSpeed(species)
							if speed / limit > worst then
								worst, who = speed / limit, name .. " x" .. scale .. " on " .. species
							end
						end
					end
				end
			end
		end
	end
	print(string.format("     %d tows; the fastest takes %d%% of the limit (%s)", towing, worst * 100, who))
	check(towing > 0, "something tows")
	check(worst <= 1, "the fastest tow: " .. who .. " at " .. worst .. " of the limit")
end)

test("the way it pulls is a unit vector, the same everywhere", function()
	local dir = Vector3.new(0.6, 0, 0.8)
	for t = 0, 5, 0.37 do
		local a = Tug.pullDirection(dir, 12345, t)
		local b = Tug.pullDirection(dir, 12345, t)
		near(a.Magnitude, 1, 1e-4, "unit")
		near((a - b).Magnitude, 0, 1e-9, "same")
	end
	local c = Tug.pullDirection(dir, 54321, 1)
	check((c - Tug.pullDirection(dir, 12345, 1)).Magnitude > 1e-3, "another seed goes another way")
end)

test("a creature on its path dashes, slows and arcs, from where it was let go", function()
	local record = {
		species = "barracuda",
		flags = 0,
		seed = 777,
		t0 = 100,
		pos = Vector3.new(5, -20, 5),
		dir = Vector3.new(1, 0, 0),
	}
	local p0, h0 = Tug.pathAt(record, 100, false)
	near((p0 - record.pos).Magnitude, 0, 1e-6, "starts where it was")
	near((h0 - record.dir).Magnitude, 0, 1e-6, "heading as it was")
	local p1 = Tug.pathAt(record, 101, false)
	local p2 = Tug.pathAt(record, 102, false)
	local p9 = Tug.pathAt(record, 110, false)
	local p10 = Tug.pathAt(record, 111, false)
	check((p1 - p0).Magnitude > (p10 - p9).Magnitude, "it slows down")
	check((p2 - p1).Magnitude > 0, "it keeps going")
	local flat = Tug.pathAt(record, 103, true)
	near(flat.Y, record.pos.Y, 1e-6, "flat stays level")
end)

test("a carcass sinks to the floor and stays", function()
	local record = { flags = 0, t0 = 0, pos = Vector3.new(0, -10, 0), dir = Vector3.new(1, 0, 0) }
	local deep = Tug.sinkAt(record, 2, 10, -12)
	check(deep.Y < -10, "sinks")
	near(Tug.sinkAt(record, 1000, 10, -12).Y, -12, 1e-6, "stays on the floor")
end)

test("a creature thrown out of a mouth flies further than one let go, and then swims the same", function()
	local thrown = {
		species = "lemon-shark",
		flags = 16,
		seed = 777,
		t0 = 0,
		pos = Vector3.new(0, -20, 0),
		dir = Vector3.new(1, 0, 0),
	}
	local swum = table.clone(thrown)
	swum.flags = 0
	local speed = Tug.throwSpeed("lemon-shark")
	check(speed >= C.THROW_MIN and speed <= C.THROW_MAX, "within its limits: " .. speed)
	near((Tug.pathAt(thrown, 0, false) - thrown.pos).Magnitude, 0, 1e-6, "it starts where it left the mouth")
	local early = Tug.pathAt(thrown, 0.2, false).X - Tug.pathAt(swum, 0.2, false).X
	local later = Tug.pathAt(thrown, 5, false).X - Tug.pathAt(swum, 5, false).X
	check(early > 0, "it's flung ahead")
	near(later, speed * C.THROW_TIME, 0.5, "the fling comes to rest")
	-- A carcass thrown goes less far, then sinks.
	local dead = table.clone(thrown)
	dead.flags = 16 + 2
	local sunk = Tug.sinkAt(dead, 5, 8, -math.huge)
	near(sunk.X, speed * C.THROW_DEAD * C.THROW_TIME, 0.5, "a dead one goes half as far")
	check(sunk.Y < dead.pos.Y, "and sinks")
end)

test("let go in the air, a creature falls back into the water and never swims above it", function()
	local record = {
		species = "barracuda",
		flags = 16, -- thrown, from the jaws of a shark that leapt
		seed = 777,
		t0 = 0,
		pos = Vector3.new(0, 12, 0),
		dir = Vector3.new(1, 0.3, 0).Unit,
	}
	near((Tug.pathAt(record, 0, false) - record.pos).Magnitude, 0, 1e-6, "it starts where it left the mouth")
	check(Tug.pathAt(record, 0.6, false).Y < 12, "it falls")
	for k = 40, 400 do
		local t = k * 0.05
		local pos = Tug.pathAt(record, t, false)
		check(pos.Y <= waterTop(pos, t) + 1e-4, "in the air at " .. t .. " s: " .. pos.Y)
	end
	check((Tug.pathAt(record, 6, false) - record.pos).Magnitude > 20, "and swims on once it's in")
end)

test("let go under the water heading up, a creature doesn't come out of it", function()
	local record = {
		species = "barracuda",
		flags = 0,
		seed = 4242,
		t0 = 0,
		pos = Vector3.new(0, -5, 0),
		dir = Vector3.new(0.6, 0.8, 0),
	}
	for k = 0, 400 do
		local t = k * 0.05
		local pos = Tug.pathAt(record, t, false)
		check(pos.Y <= waterTop(pos, t) + 1e-4, "out of the water at " .. t .. " s: " .. pos.Y)
	end
	-- Deeper down, it keeps UNDER_TOP of its length under the top.
	record.pos = Vector3.new(0, -40, 0)
	local length = FishConfig.SPECIES.barracuda.length
	for k = 0, 400 do
		local t = k * 0.05
		local pos = Tug.pathAt(record, t, false)
		check(pos.Y <= waterTop(pos, t) - C.UNDER_TOP * length + 1e-4, "too near the top at " .. t .. " s")
	end
end)

test(
	"charging the shark it fights, a creature at its top speed and facing it goes straight on, and stays in the water",
	function()
		local pace = Tug.chargeSpeed("lemon-shark")
		local record = {
			species = "lemon-shark",
			flags = 64, -- steered
			seed = 31,
			t0 = 0,
			pos = Vector3.new(0, -40, 0),
			dir = Vector3.new(0.8, 0, 0.6),
			aim = Vector3.new(0.8, 0, 0.6),
			speed = pace,
			top = pace,
		}
		check(pace > Tug.fleeSpeed("lemon-shark"), "it charges faster than it flees: " .. pace)
		near(
			pace,
			C.FIGHT_PACE * Tug.swimSpeed(FishConfig.SPECIES["lemon-shark"].length),
			1e-6,
			"FIGHT_PACE of a shark its size's swim speed"
		)
		check(pace < MovementConfig.BOOST_SPEED, "slower than a player's boost")
		local pos, dir = Tug.pathAt(record, 0.5, false)
		near((pos - (record.pos + record.dir * pace * 0.5)).Magnitude, 0, 1e-6, "straight along its heading")
		near(dir:Dot(record.dir), 1, 1e-6, "facing it")
		-- Aimed at a shark at the top, it comes up no nearer than UNDER_TOP of its length.
		record.dir = Vector3.new(0.3, 0.95, 0).Unit
		record.aim = record.dir
		local length = FishConfig.SPECIES["lemon-shark"].length
		for k = 0, 100 do
			local t = k * 0.05
			local p = Tug.pathAt(record, t, false)
			check(p.Y <= waterTop(p, t) - C.UNDER_TOP * length + 1e-4, "charged out of the water at " .. t .. " s")
		end
		-- Even the biggest charges no faster than FIGHT_PACE_MAX.
		check(Tug.chargeSpeed("megalodon") <= C.FIGHT_PACE_MAX, "a megalodon's charge is capped")
	end
)

test("going after a shark, a creature turns and speeds up no better than a player's shark its length", function()
	local length = FishConfig.SPECIES["lemon-shark"].length
	local turn, accel = Tug.handling(length)
	local playerTurn = SwimStep.stats(length).turnRate
	check(
		turn < playerTurn,
		string.format("it turns slower than a player's shark: %.2f against %.2f", turn, playerTurn)
	)
	check(accel < MovementConfig.ACCEL, "and speeds up slower")
	local top = Tug.chargeSpeed("lemon-shark")
	for _, aim in { Vector3.new(0, 0, -1), Vector3.new(-1, 0, 0), Vector3.new(-0.6, 0.3, 0.74).Unit } do
		local record = {
			species = "lemon-shark",
			flags = 64,
			seed = 7,
			t0 = 0,
			pos = Vector3.new(0, -60, 0),
			dir = Vector3.new(1, 0, 0),
			aim = aim,
			speed = 5,
			top = top,
		}
		local angle = math.acos(math.clamp(record.dir:Dot(aim), -1, 1))
		-- Its heading turns at its rate, no faster, and ends facing the aim.
		for _, u in { 0.1, 0.3, 0.6, 1, 2 } do
			local _, heading = Tug.pathAt(record, u, false)
			local turned = math.acos(math.clamp(heading:Dot(record.dir), -1, 1))
			near(turned, math.min(turn * u, angle), 2e-3, "turned by " .. u .. " s")
		end
		local _, final = Tug.pathAt(record, angle / turn + 0.5, false)
		near(final:Dot(aim), 1, 1e-6, "facing the aim once it's turned")
		-- Its speed closes on its top from where it was, never past it.
		check(Tug.steeredSpeed(record, 0) == 5 and Tug.steeredSpeed(record, 0.5) < top, "speeding up")
		near(Tug.steeredSpeed(record, 10), top, 1e-3, "at its top in time")
		-- Where the closed form has it is where steering step by step would: no jumps, the same everywhere.
		local p, h, v, dt = record.pos, record.dir, record.speed, 1 / 2000
		local side = (aim - record.dir * record.dir:Dot(aim))
		side = if side.Magnitude > 1e-6 then side.Unit else Vector3.new(0, 0, 1)
		local turnedNow = 0
		for step = 1, 3000 do
			local u = (step - 0.5) * dt
			local a = math.min(turn * u, angle)
			h = if a < angle then record.dir * math.cos(a) + side * math.sin(a) else aim
			v = top - (top - record.speed) * math.exp(-accel * u)
			p += h * v * dt
			turnedNow = a
		end
		local closed = Tug.pathAt(record, 3000 * dt, false)
		near((closed - p).Magnitude, 0, 0.02, "the closed form matches steering step by step")
		check(turnedNow <= angle, "never past its aim")
	end
end)

test("something with hold of a shark is on the shark's body, and goes where the shark goes", function()
	local roblox = require("@lune/roblox")
	local CFrame = roblox.CFrame
	local victim = CFrame.new(10, -40, 5) * CFrame.Angles(0, 0.7, 0)
	local point, heading = Vector3.new(0.4, 0.2, 2.5), Vector3.new(-1, 0, 0)
	local length = 10.1
	local frame = Tug.gripFrame(victim, point, heading, length, 0)
	-- Its mouth, MOUTH_AHEAD of its length ahead of its middle, is on the point, and it faces the heading.
	local mouth = frame.Position + frame.LookVector * (C.MOUTH_AHEAD * length)
	near((mouth - victim:PointToWorldSpace(point)).Magnitude, 0, 1e-4, "its mouth is on the shark")
	near(frame.LookVector:Dot(victim:VectorToWorldSpace(heading)), 1, 1e-4, "facing where it bit from")
	-- The shark moves and turns: it goes with it, its mouth still on the same spot.
	local moved = victim * CFrame.new(3, 1, -7) * CFrame.Angles(0.2, -0.5, 0.1)
	local after = Tug.gripFrame(moved, point, heading, length, 0)
	near(
		((after.Position + after.LookVector * (C.MOUTH_AHEAD * length)) - moved:PointToWorldSpace(point)).Magnitude,
		0,
		1e-4,
		"still on the spot"
	)
	-- Its head whipping turns it about its mouth, which stays put.
	local whipped = Tug.gripFrame(victim, point, heading, length, 0.4)
	near(
		((whipped.Position + whipped.LookVector * (C.MOUTH_AHEAD * length)) - victim:PointToWorldSpace(point)).Magnitude,
		0,
		1e-4,
		"whipping about the bite"
	)
	check(math.abs(Tug.gripWobble(31, 1.3)) <= math.rad(C.GRIP_WOBBLE_DEG) + 1e-9, "the whip stays in its range")
end)

test("joined at a bite, the stronger throws the other about: by size and by strength", function()
	local length, volume = shark("lemon-shark", 1)
	local function share(species)
		return Tug.throwShare(volume, length, C.PREY[species].mass, species, 1)
	end
	near(share("lemon-shark"), 0.5, 0.02, "two lemon sharks throw each other about evenly")
	check(share("ocean-sunfish") < 0.15, "a sunfish hardly moves a shark: " .. share("ocean-sunfish"))
	check(share("cretoxyrhina") > 0.95, "a cretoxyrhina throws one about: " .. share("cretoxyrhina"))
	check(share("tuna") < share("barracuda"), "a small fish moves it less than a bigger one")
	-- Strength, not just size: the sunfish weighs more than a barracuda's share would say.
	check(Tug.power("ocean-sunfish") < Tug.power("barracuda"), "a sunfish is weaker than a barracuda")
	-- Grown, the same prey throws it about less; what's left of a bitten one, less again; a dead one, not at all.
	local grown, grownVolume = shark("lemon-shark", 1, 3)
	check(
		Tug.throwShare(grownVolume, grown, C.PREY["lemon-shark"].mass, "lemon-shark", 1) < share("lemon-shark"),
		"growing, less"
	)
	check(
		Tug.throwShare(volume, length, C.PREY["lemon-shark"].mass, "lemon-shark", 0.4) < share("lemon-shark"),
		"bitten down, less"
	)
	near(Tug.throwShare(volume, length, C.PREY["lemon-shark"].mass, "lemon-shark", 0), 0, 1e-9, "dead, none")
end)

test("what fights and what flees: every NPC shark fights; small fish flee; the rest carry on", function()
	check(FishConfig.temper("lemon-shark") == "fight" and FishConfig.temper("megalodon") == "fight", "sharks fight")
	check(FishConfig.temper("sardine") == "flee" and FishConfig.temper("tuna") == "flee", "small fish flee")
	check(FishConfig.temper("jellyfish") == nil and FishConfig.temper("cruise-ship") == nil, "drifters and ships don't")
	-- Nothing with an engine fights back: a fight ends in a bite (the user, 2026-11-13: "Vehicles dont BITE you").
	for _, vehicle in { "attack-sub", "mini-sub", "big-sub", "fishing-boat", "helicopter", "fighter-jet", "airliner" } do
		check(FishConfig.temper(vehicle) ~= "fight", vehicle .. " fights back")
	end
	for name, temper in FishConfig.TEMPERS do
		check(FishConfig.SPECIES[name] ~= nil, "a temper for a species that isn't one: " .. name)
		check(temper == "flee" or temper == "fight", name .. "'s temper is " .. tostring(temper))
	end
	-- Damage by the gap: an equal bites least, and the table goes up.
	for k = 2, #C.FIGHT_DAMAGE do
		check(C.FIGHT_DAMAGE[k] >= C.FIGHT_DAMAGE[k - 1], "FIGHT_DAMAGE goes up with the gap")
	end
end)

test("a carcass let go in the air falls to the water, then sinks", function()
	local record = { species = "barracuda", flags = 2, t0 = 0, pos = Vector3.new(0, 15, 0), dir = Vector3.new(1, 0, 0) }
	local falling = Tug.sinkAt(record, 0.3, 10, -math.huge)
	check(falling.Y < 15 and falling.Y > waterTop(falling, 0.3), "falling through the air: " .. falling.Y)
	-- Near the top a swell's trough can pass over it; ten seconds on it's well down.
	local sunk = Tug.sinkAt(record, 10, 10, -math.huge)
	check(sunk.Y < waterTop(sunk, 10) - 5, "sinking by then: " .. sunk.Y)
end)

test("a fight's prey is bitten by its real body, not a fat spine", function()
	local length = SharkSizes.length("lemon-shark")
	local data = SectionData["lemon-shark"]
	local full = Sections.full(data)
	local preyLength = FishConfig.SPECIES["lemon-shark"].length
	local at = Vector3.new(0, -30, 0)
	local dir = Vector3.new(0, 0, -1)
	local function bites(mouth, facing)
		return Growth.bodyInReach(mouth, facing, length, at, dir, preyLength, data, full, C.FIGHT_REACH, C.BITE_CONE)
	end
	local nose = at + dir * (0.5 * preyLength)
	check(bites(nose + dir * (0.1 * length), -dir), "a tenth of a length off its snout, facing it")
	check(not bites(nose + dir * (0.55 * length), -dir), "half a length off its snout")
	check(
		Growth.inReachOf(nose + dir * (0.55 * length), -dir, length, at, dir, preyLength, C.BITE_REACH, C.BITE_CONE),
		"where the old spine test reached"
	)
	local side = Vector3.new(1, 0, 0)
	check(not bites(at + side * (0.45 * preyLength), dir), "beside it, looking past it")
	check(bites(at + side * (0.12 * preyLength), -side), "on its flank, facing it")
	-- Bitten away, a chunk's no longer there to bite.
	local headless = bit32.replace(full, 0, 0)
	check(
		Growth.bodyInReach(
			nose + dir * (0.1 * length),
			-dir,
			length,
			at,
			dir,
			preyLength,
			data,
			headless,
			0.05,
			C.BITE_CONE
		) == false,
		"with its head bitten off, the snout's gone"
	)
	-- With no build it's one lump: that goes by its spine.
	check(not Sections.shaped(Sections.of("no-such-thing")), "no build, no body")
end)

test("a bite's shake goes with the piece it takes, next to the shark", function()
	local lemon, volume = shark("lemon-shark", 1)
	local same = Growth.biteShake(Growth.biteSize(volume, C.PREY["lemon-shark"].mass, 0, 1, 1))
	local scraps = Growth.biteShake(Growth.biteSize(volume, C.PREY["lemon-shark"].mass, 0, 0.05, 1))
	local scavenged = Growth.biteShake(Growth.biteSize(volume, C.PREY["lemon-shark"].mass, 0, 1, C.SCAVENGE))
	check(lemon > 0, "a lemon shark")
	check(scraps < same, "a bite at what's left of it shakes less: " .. scraps .. " against " .. same)
	check(scavenged < same, "a second shark's bite shakes less")
	check(scraps >= C.BITE_SHAKE_MIN and same <= 1, "within its limits")
end)

test("a fight's bite always takes a chunk, however small", function()
	local data = SectionData["great-white"]
	local c = data.chunks[6]
	local point = Vector3.new(c.centre[1], c.centre[2], c.centre[3])
	local tiny = Growth.byGap(C.PORTION, 3)
	local after, off = Sections.take(data, Sections.full(data), {}, point, tiny, nil, true)
	check(off == 1 and after ~= Sections.full(data), "a chunk came off: " .. off)
end)

-- Rings, as Sections.pieces sees them, on a made-up creature: five rings, the fourth with no chunk of its own.
local RINGED = {
	length = 10,
	offset = { 0, 0, 0 },
	rings = {
		{ bone = "R01", head = { 0, 0, -4 } },
		{ bone = "R02", head = { 0, 0, -2 } },
		{ bone = "R03", head = { 0, 0, 0 } },
		{ bone = "R04", head = { 0, 0, 2 } },
		{ bone = "R05", head = { 0, 0, 4 } },
	},
	chunks = {
		{ bone = "S01", ring = 1, centre = { 0, 0, -3 }, reach = 1, share = 0.2 },
		{ bone = "S02", ring = 2, centre = { 0, 0, -1 }, reach = 1, share = 0.2 },
		{ bone = "S03", ring = 3, centre = { 0, 0, 1 }, reach = 1, share = 0.2 },
		{ bone = "S04", ring = 5, centre = { 0, 0, 3 }, reach = 1, share = 0.4 },
	},
}

test("alive, the spine holds what's between flesh, and bare bone past it falls", function()
	local function pieces(mask)
		return Sections.pieces(RINGED, mask, false)
	end
	for k, p in pieces(15) do
		check(p == 0, "whole, ring " .. k .. " stays")
	end
	-- A bite out of its middle (ring 3): bare, but between flesh, so it stays.
	for k, p in pieces(11) do
		check(p == 0, "a bare middle stays, ring " .. k)
	end
	-- The tail end (chunk 4): ring 5 goes, and ring 4, with no chunk of its own, is still under ring 3's.
	local p = pieces(7)
	check(p[5] ~= 0, "bare at the end, ring 5 falls")
	check(p[4] == 0 and p[3] == 0, "ring 4 lies under ring 3's flesh")
	-- And ring 3's too: 3, 4 and 5 are all past the flesh, each on its own.
	p = pieces(3)
	check(p[3] ~= 0 and p[4] ~= 0 and p[5] ~= 0, "all three fall")
	check(p[3] ~= p[4] and p[4] ~= p[5], "separately")
	check(p[1] == 0 and p[2] == 0, "the rest stays")
	-- The head end goes the same way.
	p = pieces(14)
	check(p[1] ~= 0 and p[2] == 0, "bare at the head, ring 1 falls")
end)

test("dead, nothing holds: bare rings fall alone, stretches of flesh together, and the biggest stays", function()
	-- Rings 1 and 2, a gap at 3 (and 4, which lies under 3 and 5), then 5.
	local p = Sections.pieces(RINGED, 11, true)
	check(p[3] ~= 0, "ring 3 is bare: it falls")
	check(p[1] == p[2], "rings 1 and 2 go together")
	-- By share: 0.4 against 0.4, so the first found stays; and take a chunk off the front for the back to win.
	check(p[1] == 0 and p[5] ~= 0, "the first of two equal stretches stays")
	p = Sections.pieces(RINGED, 10, true)
	check(p[5] == 0 and p[2] ~= 0, "the bigger stays")
	check(p[1] ~= 0 and p[1] ~= p[2], "and ring 1, bare, goes on its own")
	-- What's left to eat is only what stayed.
	check(Sections.carcass(RINGED, 11) == 3, "only rings 1 and 2's chunks are left: " .. Sections.carcass(RINGED, 11))
	check(Sections.carcass(RINGED, 15) == 15, "whole, it's all there")
	-- Nothing left: every ring on its own.
	p = Sections.pieces(RINGED, 0, true)
	local seen = {}
	for k, id in p do
		check(id ~= 0 and not seen[id], "ring " .. k .. " falls alone")
		seen[id] = true
	end
	-- People have no rings.
	check(#Sections.pieces(Sections.HUMANOID, 1, true) == 0, "a person has nothing to fall")
	check(Sections.carcass(Sections.HUMANOID, 5) == 5, "and keeps its mask")
end)

test("what has a bone of its own says what holds it", function()
	local seen = 0
	for name, data in SectionData do
		if type(data) == "table" and data.loose then
			local names = {}
			check(#data.loose <= 12, name .. " has " .. #data.loose .. " loose bones")
			for _, loose in data.loose do
				seen += 1
				check(not names[loose.bone], name .. " has " .. loose.bone .. " twice")
				names[loose.bone] = true
				check(data.chunks[loose.chunk] ~= nil, name .. "'s " .. loose.bone .. " is held by no chunk")
				check(data.rings[loose.ring] ~= nil, name .. "'s " .. loose.bone .. " hangs from no ring")
				check(#loose.centre == 3, name .. "'s " .. loose.bone .. " has no middle")
			end
			check(#data.chunks + #data.rings + #data.loose + 2 <= 56, name .. " has too many bones")
		end
	end
	print("     " .. seen .. " loose bones in all")
	check(seen > 0, "something has a bone of its own")
end)

test("every species' rings hold together while it's whole", function()
	for name, data in SectionData do
		if type(data) == "table" and data.rings then
			local full = Sections.full(data)
			for k, p in Sections.pieces(data, full, false) do
				check(p == 0, name .. "'s ring " .. k .. " falls off whole")
			end
			for k, p in Sections.pieces(data, full, true) do
				check(p == 0, name .. "'s ring " .. k .. " falls off whole, dead")
			end
		end
	end
end)

test("the quick no for a body out of reach never disagrees with measuring its chunks", function()
	-- Growth.bodyInReach says no from one distance when the mouth is further from the creature's middle than a ball
	-- that holds its whole body plus the reach. Here's the long way round, for the same answer everywhere.
	local function slow(mouth, forward, length, position, dir, preyLength, data, mask, reach, coneDeg)
		local up = Vector3.yAxis - dir * dir.Y
		up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
		local frame = roblox.CFrame.lookAt(position, position + dir, up)
		local scale = preyLength / math.max(data.length, 1e-3)
		local gap, at = Sections.gapTo(data, mask, frame:PointToObjectSpace(mouth) / scale)
		gap *= scale
		if gap <= C.MOUTH_RADIUS * length then
			return true
		end
		if gap > reach * length then
			return false
		end
		local toward = frame:PointToWorldSpace(at * scale) - mouth
		return toward:Dot(forward) >= math.cos(math.rad(coneDeg)) * toward.Magnitude
	end
	local seed = 7
	local function random()
		seed = (seed * 1103515245 + 12345) % 2147483648
		return seed / 2147483648
	end
	local function unit()
		local v = Vector3.new(2 * random() - 1, 2 * random() - 1, 2 * random() - 1)
		return if v.Magnitude > 1e-3 then v.Unit else Vector3.new(0, 0, -1)
	end
	local tried, yes, wrong = 0, 0, 0
	for _, species in { "lemon-shark", "great-white", "barracuda", "orca", "fishing-boat", "megalodon" } do
		local data = SectionData[species]
		if data and Sections.shaped(data) then
			local full = Sections.full(data)
			local preyLength = FishConfig.SPECIES[species].length
			for _, sharkLength in { 7.9, 20, 60 } do
				for _ = 1, 400 do
					local position = Vector3.new(0, -50, 0)
					local dir = unit()
					local mask = if random() < 0.5 then full else bit32.band(full, math.floor(random() * 4294967295))
					-- mouths from inside the body to well past its reach
					local mouth = position + unit() * (random() * (0.9 * preyLength + 2 * sharkLength))
					local forward = unit()
					local reach = if random() < 0.5 then C.FIGHT_REACH else C.LATCH_REACH
					local fast = Growth.bodyInReach(
						mouth,
						forward,
						sharkLength,
						position,
						dir,
						preyLength,
						data,
						mask,
						reach,
						C.BITE_CONE
					)
					local long =
						slow(mouth, forward, sharkLength, position, dir, preyLength, data, mask, reach, C.BITE_CONE)
					tried += 1
					yes += if long then 1 else 0
					wrong += if fast ~= long then 1 else 0
				end
			end
		end
	end
	check(tried == 7200, "tried " .. tried)
	check(
		yes > 0.03 * tried and yes < 0.9 * tried,
		string.format("%d of %d in reach: both answers are tested", yes, tried)
	)
	check(wrong == 0, wrong .. " answers differ")
end)

-- The client's one pass over the schools (Eating.feed) keeps what a species' mode fixes for as long as the shark's
-- size holds, worked out from the first school of it that it meets, and passes over a school with none of its fish
-- alive. These hold what that counts on.
local CalmSchool = Loader.require("src/shared/Fish/CalmSchool.luau")
local HunterConfig = Loader.require("src/shared/Hunters/HunterConfig.luau")

test("every school of a species has its species' body radius, whatever its record", function()
	for name in FishConfig.SPECIES do
		local radii = {}
		for k, count in { 1, 3, FishConfig.MAX_COUNT } do
			local school = CalmSchool.new({
				id = k,
				species = name,
				count = count,
				seed = 1000 * k + 7,
				spawnTime = 5 * k,
				center = Vector3.new(10 * k, -20, 3),
				radiusX = 10 + 9 * k,
				radiusZ = 30 - 7 * k,
				rise = k,
				yaw = k,
				speed = 4 + k,
				alive = CalmSchool.fullMask(count),
			})
			radii[k] = school.bodyRadius
		end
		check(
			radii[1] == radii[2] and radii[2] == radii[3],
			string.format("%s: %.6f, %.6f and %.6f", name, radii[1], radii[2], radii[3])
		)
	end
end)

test("a hunter's kind is as long as the species of its name, so one mode serves both", function()
	local both = 0
	for name, kind in HunterConfig.KINDS do
		local species = FishConfig.SPECIES[name]
		if species then
			both += 1
			check(species.length == kind.length, name .. ": " .. species.length .. " as a species, " .. kind.length)
		end
	end
	check(both > 0, "no hunter kind is also a species")
end)

test("a school whose mask is empty has no fish alive, and a full one has them all", function()
	for count = 1, FishConfig.MAX_COUNT do
		local record = {
			id = 1,
			species = "sardine",
			count = count,
			seed = 9,
			spawnTime = 0,
			center = Vector3.new(0, -20, 0),
			radiusX = 20,
			radiusZ = 20,
			rise = 2,
			yaw = 0,
			speed = 5,
			alive = 0,
		}
		local school = CalmSchool.new(record)
		for i = 1, count do
			check(not CalmSchool.alive(school, i), "fish " .. i .. " of " .. count .. " alive with an empty mask")
		end
		record.alive = CalmSchool.fullMask(count)
		check(record.alive ~= 0, "a full mask of " .. count .. " is empty")
		for i = 1, count do
			check(CalmSchool.alive(school, i), "fish " .. i .. " of " .. count .. " dead with a full mask")
		end
	end
end)
