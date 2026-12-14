--!strict
-- Spec: wiki/systems/hunters.md
-- Every tunable number for the hunters the game sends after sharks that grow: each kind's size, speed and bite, which
-- size classes it hunts, and how often and where they appear. Named as in the page's Constants table. All proposed.

export type Kind = {
	length: number, -- studs nose to tail, as built
	power: { number }, -- the eat classes (indexes into EatConfig.TIERS) it hunts: lowest, highest
	weight: number, -- how often it's picked among the kinds that hunt a shark
	military: boolean, -- for the look and the HUD
	damage: number, -- a bite takes this much of the growth fraction
	-- Whether its hit takes hold of the shark and shakes it, as a shark's bite does. A vehicle's doesn't: it rams, its hit
	-- landing the moment it touches (the user, 2026-11-13: "Vehicles dont BITE you").
	grips: boolean,
	stalk: number, -- cruising speed, times its target's swim speed
	charge: number, -- charging speed, times its target's swim speed (a boost is 1.8)
	turn: number, -- radians a second
	standIn: Vector3, -- the body's box in lengths: width, height, length. The stand-in block, and its hit sphere's size
	colour: Color3,
}

local function kind(t: Kind): Kind
	return t
end

local HunterConfig = {
	KINDS = {
		barracuda = kind({
			length = 10.1,
			power = { 1, 2 },
			weight = 3,
			military = false,
			damage = 0.08,
			grips = true,
			stalk = 0.8,
			charge = 1.3,
			turn = 2.6,
			standIn = Vector3.new(0.17, 0.22, 1),
			colour = Color3.fromRGB(150, 160, 172),
		}),
		["mini-sub"] = kind({
			length = 11.8,
			power = { 2, 3 },
			weight = 2,
			military = true,
			damage = 0.12,
			grips = false,
			stalk = 0.7,
			charge = 1.2,
			turn = 1.5,
			standIn = Vector3.new(0.73, 0.71, 1),
			colour = Color3.fromRGB(96, 104, 92),
		}),
		["attack-sub"] = kind({
			length = 40.9,
			power = { 4, 7 },
			weight = 2,
			military = true,
			damage = 0.15,
			grips = false,
			stalk = 0.65,
			charge = 1.15,
			turn = 0.9,
			standIn = Vector3.new(0.32, 0.17, 1),
			colour = Color3.fromRGB(70, 78, 86),
		}),
	} :: { [string]: Kind },

	-- The kinds in the order records name them by (HunterCodec): append, never reorder.
	ORDER = { "barracuda", "mini-sub", "attack-sub" },

	-- The server steps hunters HZ times a second and keeps HISTORY of their positions for bite checks: as far back as a
	-- claim can be (EatConfig.CLAIM_MAX_AGE; a spec holds these together).
	HZ = 15,
	HISTORY = 151,

	-- Heat: a shark whose growth fraction is HEAT_START or more is hunted. Hunters appear every SPAWN_INTERVAL seconds
	-- (at HEAT_START, at full growth), up to MAX_PER_SHARK at a time (same), MAX_TOTAL in the server. They appear
	-- SPAWN_DISTANCE studs away (nearest, farthest), behind the shark, with no shark within SPAWN_HIDE studs of the spot,
	-- trying SPAWN_TRIES spots: the first half behind it, the rest anywhere round it.
	HEAT_START = 0.2,
	SPAWN_INTERVAL = { 28, 9 },
	MAX_PER_SHARK = { 1, 4 },
	MAX_TOTAL = 20,
	SPAWN_DISTANCE = { 170, 230 },
	SPAWN_HIDE = 120,
	-- A hunter never swims through the world, so it appears with nothing of the world between it and its shark: a spot
	-- behind something is pulled in to this side of it. Where no such spot is SPAWN_HIDE from every shark (a lagoon, a
	-- tank), it takes the farthest that's SPAWN_NEAR off at least, and is seen coming; with none, no hunter comes.
	SPAWN_NEAR = 60,
	SPAWN_TRIES = 10,

	-- Behaviour. A hunter stalks straight at its target, charges from CHARGE_RANGE times the target's base length (plus
	-- its own length; speeds go mostly by the base too, so a charge reaches at any size) for up to CHARGE_TIME seconds, and
	-- bites when its nose is within BITE_REACH of the
	-- target's length plus half its own. After a bite or a missed charge it backs off for RETREAT_TIME seconds.
	-- It gives up when its target shrinks back to its base, or is more than GIVE_UP_DISTANCE studs away, or after
	-- LIFETIME seconds; then it swims off and vanishes LEAVE_TIME seconds later, or as soon as no shark is within
	-- SPAWN_HIDE studs.
	CHARGE_RANGE = 4,
	CHARGE_TIME = 1.4,
	BITE_REACH = 0.45,
	RETREAT_TIME = 1.6,
	GIVE_UP_DISTANCE = 450,
	LIFETIME = 150,
	LEAVE_TIME = 8,
	-- It keeps SURFACE_CLEARANCE studs under the swell and FLOOR_CLEARANCE over the seabed, checking the seabed
	-- FLOOR_CHECK times a second.
	SURFACE_CLEARANCE = 3,
	FLOOR_CLEARANCE = 3,
	FLOOR_CHECK = 2,
	-- It looks for a wall ahead WALL_CHECK times a second and thinks (sizes up its shark, decides to give up, checks
	-- whether it's out of sight once leaving) THINK_HZ times a second; it steers and bites every step. Each timer
	-- starts at a random phase, so hunters sent together don't all raycast or think on the same step.
	WALL_CHECK = 4,
	THINK_HZ = 3,

	-- Drawing (the client): hunters are drawn INTERP_DELAY seconds behind the server, between its snapshots.
	INTERP_DELAY = 0.2,
	-- The server streams every tick while there are hunters and once more, empty, when the last has gone. That last
	-- packet is unreliable like the rest: a client that hasn't had one for STREAM_STALE seconds takes it there are none,
	-- or the hunters in the newest one it holds would stay drawn, with their parts, until the next hunter came.
	STREAM_STALE = 2,
}

-- Each kind's number in records (1-based), from ORDER.
local index: { [string]: number } = {}
for i, name in HunterConfig.ORDER do
	index[name] = i
end
HunterConfig.INDEX = index

-- The radius of the sphere holding a hunter's whole body, studs.
function HunterConfig.bodyRadius(k: Kind): number
	return 0.5 * k.length * k.standIn.Magnitude
end

return HunterConfig
