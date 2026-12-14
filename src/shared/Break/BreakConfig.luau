--!strict
-- Spec: wiki/systems/destruction.md
-- Every tunable number for breaking things: what each kind of thing takes to break, what it's worth eaten and what
-- it's made of, how a crash is judged, how loose pieces fly, sink or float, how long they last, and when a broken
-- thing is whole again. Named as in the page's Constants tables. All proposed: tune them by playing, then on phones.

local EatConfig = require(script.Parent.Parent.Eating.EatConfig)

export type Kind = {
	tough: number, -- the impact that breaks a whole one outright (Break.impact's units: studs³ × (studs/s)²)
	food: number, -- what all its pieces feed between them, studs³ (an eat's mass, growth.md)
	pieces: number, -- the most pieces it comes apart in
	material: string, -- what it's made of: its sounds and dust (MATERIALS)
	float: number, -- how its loose pieces drift, studs a second: up for what floats, down for what sinks
	parts: number?, -- the map builds every one from this many parts (BreakPrefab groups them by count)
	link: number?, -- or, where that varies, a part within this many studs of its thing's first part belongs to it
	name: string?, -- what popups call it, if not its key with spaces
	whole: boolean?, -- it comes down whole or not at all: an impact under its `tough` does nothing (what flies)
	fragment: number?, -- its block parts longer than this many studs are cut into blocks about this size as the
	-- server starts (Break.cells), so it breaks in smaller pieces than the slabs it's built from
}

local function kind(
	tough: number,
	food: number,
	pieces: number,
	material: string,
	float: number,
	parts: number?,
	link: number?
): Kind
	return {
		tough = tough,
		food = food,
		pieces = pieces,
		material = material,
		float = float,
		parts = parts,
		link = link,
	}
end

-- A vehicle: what it takes, what it's made of and how its pieces drift. Its food is what it's worth as prey, and its
-- pieces are its build's chunks (both set below).
local function wreck(tough: number, material: string, float: number, whole: boolean?): Kind
	return { tough = tough, food = 0, pieces = 32, material = material, float = float, whole = whole }
end

local BreakConfig = {
	-- What breaks, keyed by the name of its folder under Map.Props (the map builder's prop kinds) or of a stand-in
	-- the dev world builds. Impacts for scale: a lemon shark at its base hits with 10,000 swimming, 34,000 boosting
	-- and 71,000 at the peak of a dash; a bull shark (22.5 studs) 1.3, 4.1 and 8.6 million; a megalodon 170 million
	-- to 1.15 billion.
	KINDS = {
		-- on the beach
		towel = kind(600, 0.02, 2, "cloth", -2, 2),
		sandcastle = kind(2500, 0.05, 6, "sand", -9, 8),
		umbrella = kind(7000, 0.15, 6, "cloth", 2.5, 6),
		bush = kind(9000, 0.1, 4, "plant", 2, nil, 8),
		palm = kind(60000, 0.5, 10, "wood", 3, nil, 14.5),
		beach_hut = kind(150000, 1.2, 24, "wood", 3, 5),
		lifeguard = kind(120000, 1.0, 10, "wood", 3, 15),
		rock_land = kind(1500000, 0.6, 16, "stone", -12, nil, 12),
		-- in the lagoon and on the floor
		seagrass = kind(1200, 0.03, 4, "plant", 1.5, nil, 9),
		seagrass_patch = kind(2500, 0.08, 8, "plant", 1.5, nil, 20),
		starfish = kind(1500, 0.05, 3, "coral", -3, 6),
		clam = kind(4000, 0.08, 3, "stone", -6, 3),
		rock_small = kind(30000, 0.05, 8, "stone", -10, nil, 9),
		rock_big = kind(3000000, 2, 32, "stone", -12, nil, 32),
		-- the reef
		coral_brain = kind(40000, 0.3, 6, "coral", -6, 6),
		coral_branch = kind(8000, 0.1, 8, "coral", -5, nil, 7.5),
		coral_fan = kind(5000, 0.06, 4, "coral", -4, 8),
		coral_table = kind(25000, 0.15, 3, "coral", -6, nil, 7),
		coral_head = kind(20000, 0.12, 4, "coral", -6, 4),
		anemone = kind(3000, 0.06, 5, "plant", -2, 11),
		sponge = kind(6000, 0.08, 4, "plant", -3, nil, 8),
		-- the deep
		crystal = kind(80000, 0.3, 6, "crystal", -8, nil, 8),
		glow_coral = kind(10000, 0.12, 8, "coral", -5, nil, 10),
		glow_plant = kind(3000, 0.06, 5, "plant", -2, nil, 10),
		-- the dev world's stand-ins (DevWorld.build), so a place with no map has things to break
		hoop = kind(30000, 0.2, 14, "coral", -5),
		crate = kind(12000, 0.3, 8, "wood", 3),
	} :: { [string]: Kind },

	-- Vehicles, which break too (wiki/systems/destruction.md, Vehicles), keyed by species (FishConfig.SPECIES): one
	-- sailing or flying in a calm school that a shark swims into fast enough comes apart into the chunks its build
	-- already has (SectionData), and what's left of it lies dead in the water. Each takes about what a shark its own
	-- length hits with boosting. For scale, swimming, boosting and at a dash's peak: a bull shark (22.5 studs) hits
	-- with 1.3, 4.1 and 8.6 million, a great white (35.8) with 5, 17 and 35 million, a whale shark (53.8) with 27, 87
	-- and 181 million, a megalodon (78.6) with 170, 550 and 1,150 million, and a megalodon grown three times as long
	-- with 7.8, 25 and 52 billion. What flies comes down whole or not at all.
	WRECKS = {
		["mini-sub"] = wreck(1200000, "metal", -6),
		["shark-cage"] = wreck(40000000, "metal", -8),
		["fishing-boat"] = wreck(60000000, "wood", 3),
		["attack-sub"] = wreck(80000000, "metal", -6),
		helicopter = wreck(50000000, "metal", -8, true),
		["fighter-jet"] = wreck(120000000, "metal", -8, true),
		airliner = wreck(8000000000, "metal", -8, true),
		["big-sub"] = wreck(40000000000, "metal", -6),
		["cruise-ship"] = wreck(200000000000, "metal", -8),
		["aircraft-carrier"] = wreck(500000000000, "metal", -8),
	} :: { [string]: Kind },

	-- What each material sounds like when it breaks (an effect in SfxBank, standing in until breaking has its own),
	-- and the colour of the dust it throws.
	MATERIALS = {
		wood = { sound = "bite.tear.wood", dust = Color3.fromRGB(168, 124, 82) },
		stone = { sound = "bite.tear.shell", dust = Color3.fromRGB(150, 148, 142) },
		coral = { sound = "bite.tear.shell", dust = Color3.fromRGB(240, 170, 150) },
		crystal = { sound = "bite.tear.cage", dust = Color3.fromRGB(150, 220, 255) },
		metal = { sound = "bite.tear.cage", dust = Color3.fromRGB(120, 124, 130) },
		plant = { sound = "bite.pop", dust = Color3.fromRGB(110, 180, 96) },
		cloth = { sound = "bite.pop", dust = Color3.fromRGB(236, 232, 220) },
		sand = { sound = "bite.pop", dust = Color3.fromRGB(226, 208, 160) },
	} :: { [string]: { sound: string, dust: Color3 } },

	-- A crash. The impact is the shark's body volume times the square of how fast it's closing on the thing
	-- (Break.impact). Under MIN_SPEED of its swim speed nothing breaks, however small. An impact under DENT_MIN of
	-- what the thing takes does nothing; otherwise that share of it is knocked off, on top of what's off already: the
	-- pieces in the shark's way first (within TUNNEL_RADIUS lengths of its line, and half their own size), nearest
	-- the hit first, then the rest nearest the hit. With every piece in its way off, it's through, whatever stands
	-- either side. Then what's no longer held up comes down too (Break.supported): two of a thing's parts are joined
	-- where they come within LINK_GAP studs of each other, a part is held up where a ray down from its middle meets
	-- the world within GROUND_GAP studs past its bottom, and a piece stays while standing pieces join it to one held
	-- up; a thing nothing holds up (afloat, or a wreck) keeps its biggest joined part. Without joins (Break.hit given
	-- none) the old rule holds: left with COLLAPSE of itself or less, the rest comes down.
	MIN_SPEED = 0.4,
	DENT_MIN = 0.15,
	COLLAPSE = 0.25,
	TUNNEL_RADIUS = 0.2,
	LINK_GAP = 0.25,
	GROUND_GAP = 1,
	-- Cutting (Kind.fragment): a thing's cut blocks come to FRAGMENT_MOST parts at the most, fewer cuts on every part
	-- alike where its kind's size would make more.
	FRAGMENT_MOST = 48,
	-- The shark's nose, for what it hits: a ball NOSE_RADIUS lengths across its middle, NOSE_AHEAD lengths ahead of
	-- its root, looked for along its motion over the next LOOKAHEAD_FRAMES frames (at least LOOKAHEAD_MIN and at most
	-- LOOKAHEAD_MAX seconds), so a thing it will break is out of its way before the engine stops it against it.
	NOSE_AHEAD = 0.42,
	NOSE_RADIUS = 0.16,
	LOOKAHEAD_FRAMES = 2,
	LOOKAHEAD_MIN = 0.04,
	LOOKAHEAD_MAX = 0.12,
	-- Through it: the shark keeps √(1 − what it took / the impact) of its speed, never less than THROUGH_KEEP_MIN.
	THROUGH_KEEP_MIN = 0.35,
	-- Not through it: it's shoved back the way it came at BOUNCE_SPEED times its swim speed for BOUNCE_TIME seconds,
	-- BOUNCE_SHARE of its motion at first, and its view is kicked BOUNCE_KICK (a crash through kicks THROUGH_KICK).
	BOUNCE_SPEED = 0.7,
	BOUNCE_TIME = 0.3,
	BOUNCE_SHARE = 0.9,
	BOUNCE_KICK = 0.5,
	THROUGH_KICK = 0.35,
	-- A shark can't hit the same thing again for RAM_COOLDOWN seconds. Crashes per player are a leaky bucket of
	-- RAM_BURST, refilling at RAMS_PER_SECOND.
	RAM_COOLDOWN = 0.35,
	RAMS_PER_SECOND = 5,
	RAM_BURST = 10,
	-- The server takes a crash whose point (where the nose's middle met the thing) is within the nose's radius plus
	-- RAM_TOLERANCE lengths plus RAM_TOLERANCE_MIN studs of the thing's box; a hunting sub's, HUNTER_RAM_TOLERANCE of
	-- its own length more, as the server knows only its heading now, not when it was drawn.
	RAM_TOLERANCE = 0.3,
	RAM_TOLERANCE_MIN = 3,
	HUNTER_RAM_TOLERANCE = 0.25,
	-- A hunting sub your crash broke isn't drawn for HUNTER_HIDE seconds while the server answers: by then its stream
	-- has dropped it, or it said no and the sub is drawn again.
	HUNTER_HIDE = 2,

	-- Loose pieces. One takes CARRY of the shark's velocity (half to one and a half times that, by piece), SCATTER of
	-- its speed away from the hit and up to POP studs a second upward, no more than DEBRIS_MAX in all. In the water
	-- that dies away at DRAG a second while it comes to drift at its kind's `float`, to the seabed under the thing or
	-- to just under the surface. In the air it falls under FALL_GRAVITY to the ground, or into the sea, keeping
	-- SPLASH_KEEP of its speed. It tumbles at SPIN_MIN to SPIN_MAX radians a second, slowing with it. Once its motion
	-- is spent and it has drifted as far as it can, or after SETTLE seconds at most, nothing moves it again
	-- (Break.restTime).
	CARRY = 0.45,
	SCATTER = 0.3,
	POP = 4,
	-- A piece further from the hit than its own ball sets off with less of all that: KICK_LEAST of it from KICK_REACH
	-- studs past the hit's point on, so what comes down because it's no longer held up falls more than it flies.
	KICK_REACH = 10,
	KICK_LEAST = 0.12,
	DEBRIS_MAX = 70,
	DRAG = 2.2,
	FALL_GRAVITY = 55,
	SPLASH_KEEP = 0.35,
	SPIN_MIN = 1.5,
	SPIN_MAX = 5,
	SETTLE = 20,
	-- A loose piece is there to eat from PIECE_GRACE seconds after its hit, so it's seen to fly before the shark
	-- that knocked it off swallows it, for PIECE_TIME seconds, or PIECE_TIME_SMALL for one under PIECE_SMALL studs
	-- solid (Break.pieceTime), fading over the last PIECE_FADE. At rest, one REST_SOLID studs solid or more stops a
	-- shark again, on each client for its own shark, as it did standing: never one that shark can eat, and it starts to
	-- only once the shark's root is more than the piece's ball and REST_CLEAR of the shark's length from its middle
	-- (Break.restSolid).
	PIECE_GRACE = 0.3,
	PIECE_TIME = 45,
	PIECE_SMALL = 2.5,
	PIECE_TIME_SMALL = 20,
	PIECE_FADE = 1.5,
	REST_SOLID = 3,
	REST_CLEAR = 0.6,
	-- A piece at rest costs a client nothing a frame (BreakLooks): it's looked at when its next quarter of fading or
	-- its end is due (Break.fade), and whether it stops the shark is looked at again every REST_LOOK seconds, only
	-- while one is waiting for the shark to be clear of it or the shark has changed. Pieces at rest are filed by where
	-- they lie in a grid of REST_CELL studs a cell, so the mouth looks only at those round it.
	REST_LOOK = 0.25,
	REST_CELL = 32,
	-- A broken thing is whole again REPAIR_TIME seconds after its last hit (plus up to REPAIR_JITTER), once no shark
	-- is within REPAIR_CLEAR studs of it; a blocked one is tried again every REPAIR_RETRY seconds.
	REPAIR_TIME = 75,
	REPAIR_JITTER = 20,
	REPAIR_CLEAR = 80,
	REPAIR_RETRY = 5,

	-- Eating a piece: one whose solid size (the cube root of its volume) is at most PIECE_FIT of the shark's length
	-- goes down, when the ball round it (PIECE_SPHERE times its radius) reaches the mouth's cone of PIECE_CONE
	-- degrees and PIECE_REACH lengths, flying in over PIECE_SUCK seconds. A bigger one says so at most once every
	-- TOO_BIG_COOLDOWN seconds. Piece eats per player are a leaky bucket like eating's own.
	PIECE_FIT = 0.6,
	PIECE_SPHERE = 1.1,
	PIECE_REACH = 0.45,
	PIECE_CONE = 45,
	PIECE_SUCK = 0.2,
	TOO_BIG_COOLDOWN = 1.5,
	PIECES_PER_SECOND = 15,
	PIECE_BURST = 20,
	-- A client sends at most this many break claims in one frame, crashes and pieces together: Blink sends a frame's
	-- events as one packet, and with a full frame of eat claims beside them it has to stay under NetConfig.MAX_PACKET.
	CLAIMS_PER_FRAME = 6,

	-- A wreck, what a broken vehicle becomes, is gone WRECK_TIME seconds after its last hit (plus up to
	-- REPAIR_JITTER), once no shark is within REPAIR_CLEAR studs, or as soon as nothing of it is left; its vehicle then
	-- comes back to its school as eaten fish do; WRECK_MOST seconds after its last hit it goes even with a shark near.
	-- A chunk's ball is solid CHUNK_SOLID of the way out, for what the nose hits (a chunk's reach takes in its
	-- farthest corner), and two chunks are joined where their balls meet (Break.wreckLinks). With no seabed found
	-- under it, a wreck's pieces sink WRECK_DEPTH studs at most. The server keeps at most MAX_WRECKS; past that a
	-- crash that would make one is refused.
	WRECK_TIME = 60,
	WRECK_MOST = 150,
	CHUNK_SOLID = 0.6,
	WRECK_DEPTH = 400,
	MAX_WRECKS = 24,

	-- Pushing a vehicle (wiki/systems/destruction.md, Pushing): a shark against one that it isn't breaking shoves it
	-- off its course, at the shark's speed into it times the shark's share of the two's weight (PUSH_SHARE_MIN at
	-- the least, so the smallest shark still moves the biggest ship a little), PUSH_MAX studs a second at most, and
	-- never into the world. The client claims a push at most every PUSH_EVERY seconds a vehicle, once it wants to
	-- move at PUSH_MIN studs a second or more; pushes per player are a leaky bucket of PUSH_BURST, refilling at
	-- PUSHES_PER_SECOND.
	PUSH_SHARE_MIN = 0.15,
	PUSH_MIN = 2,
	-- (it's against something when it's making less than PUSH_BLOCKED of the speed it's swimming at, along its way)
	PUSH_BLOCKED = 0.5,
	PUSH_MAX = 40,
	PUSH_EVERY = 0.25,
	PUSHES_PER_SECOND = 6,
	PUSH_BURST = 8,
	-- A vehicle in its school is solid to the shark on its own client (Solid vehicles): the vehicles within
	-- BODY_RANGE studs plus BODY_LENGTHS of the shark's length of it, BODY_MAX at most, nearest first, each have a body
	-- there: the part it's drawn from, so its hull is the one you see. The nose meets that hull by a ray from the
	-- shark's middle along its way, as well as the chunks' boxes, which lie inside it.
	BODY_RANGE = 40,
	BODY_LENGTHS = 2,
	BODY_MAX = 6,

	-- A thing's pieces fit a u32 mask.
	MAX_PIECES = 32,
	-- A prop gathered from the map's loose parts (BreakPrefab) that reaches more than twice its kind's `link` from its
	-- middle, across the ground, or twice this for a kind with a fixed number of parts, holds parts of more than one
	-- prop: the server counts it as gathered wrongly. The widest fixed-count prop on the test tank reaches 8 studs.
	PROP_SPREAD = 12,
	-- The client files things in a grid of this many studs a cell, to find what's near the nose.
	GRID_CELL = 64,
}

-- Cut into smaller blocks as the server starts (Kind.fragment), studs: the rocks and the beach hut, each built from a
-- few big blocks that would otherwise break off as whole slabs (the user, 2026-11-13: "I dont like how, with current
-- rocks, when I break into them, they detach, but they dont break apart into pieces").
BreakConfig.KINDS.rock_big.fragment = 6
BreakConfig.KINDS.rock_land.fragment = 3.5
BreakConfig.KINDS.rock_small.fragment = 3
BreakConfig.KINDS.beach_hut.fragment = 4

-- A vehicle is worth eaten in pieces what it's worth as prey.
for species, def in BreakConfig.WRECKS do
	local prey = EatConfig.PREY[species]
	def.food = if prey then prey.mass else 1
end

-- A kind's numbers, a thing's or a vehicle's; nil if it's neither.
function BreakConfig.defOf(key: string): Kind?
	return BreakConfig.KINDS[key] or BreakConfig.WRECKS[key]
end

-- What popups call a kind: "beach hut", "fishing boat".
function BreakConfig.nameOf(key: string): string
	local k = BreakConfig.defOf(key)
	return if k and k.name then k.name else (string.gsub(key, "[_%-]", " "))
end

-- Every kind's key in a fixed order, things and vehicles together, and each one's place in it, for messages.
local order: { string } = {}
for key in BreakConfig.KINDS do
	table.insert(order, key)
end
for key in BreakConfig.WRECKS do
	table.insert(order, key)
end
table.sort(order)
local index: { [string]: number } = {}
for i, key in order do
	index[key] = i
end
BreakConfig.ORDER = order
BreakConfig.INDEX = index

return BreakConfig
