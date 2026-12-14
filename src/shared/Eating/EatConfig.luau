--!strict
-- Spec: wiki/systems/eating-and-bites.md, wiki/systems/growth.md
-- Every tunable number for eating and growing: what each prey is worth and which size category it's in, how prey of
-- each category is eaten (ignored, snapped up, swallowed, fought over and torn apart, or nicked; a vehicle never is,
-- only broken by a crash), the mouth's
-- reach, the server's checks, how fast a shark grows and shrinks, and how eaten fish come back. Named as in the pages'
-- Constants tables. All proposed: tune them by playing, then on phones.

export type Prey = {
	class: number, -- its size category, an index into TIERS (0: smaller than any shark), from its length (food-chain)
	mass: number, -- its weight, studs³: a tenth of its built bounding box, which matches the sharks' body volumes
	hazard: boolean?, -- it stings, shocks or blows up: a shark below `needs` can't bite it at all
	avatar: boolean?, -- a person: goes by its category alone, its real size next to the shark doesn't change that
	needs: number?, -- the eat class a shark must have to bite it at all, when that isn't about size: hazards and hunters
	fast: boolean?, -- too fast to hold on to: a shark that can't swallow it only takes a nick, or it would be towed past the speed check
	-- a vehicle: never sucked in, swallowed, bitten or nicked, only broken by a crash fast and heavy enough (destruction,
	-- Vehicles), and its loose chunks eaten. The same species as BreakConfig.WRECKS (a spec holds them to that).
	vehicle: boolean?,
}

local function prey(class: number, mass: number, flag: string?, needs: number?): Prey
	return {
		class = class,
		mass = mass,
		hazard = flag == "hazard" or nil,
		avatar = flag == "avatar" or nil,
		fast = flag == "fast" or nil,
		vehicle = flag == "vehicle" or nil,
		needs = needs,
	}
end

local EatConfig = {
	-- The size ladder (size-tiers), smallest first. A shark's eat class is an index into it.
	TIERS = { "S", "M", "L", "XL", "XXL", "SP", "SPL", "H", "MG", "G", "C", "U", "???" },
	-- A shark eats one class up for each time its length grows this many times. It's also the size ladder's step, each
	-- tier's sharks this many times as long as the tier below's, from M up: 1.2 × 3.2^(1/6) (size-tiers).
	TIER_STEP = 1.4573,
	-- The ladder's rungs in studs, by the sharks' built lengths (size-tiers): S holds the first three, its three built sizes,
	-- and each tier from M up holds one. A rung's top is its biggest shark and its bottom its smallest. Past XXL there are
	-- no sharks yet, so those follow the page's lengths. Prey shorter than BELOW_S is smaller than any shark.
	RUNG_TOP = { 7.9, 13.1, 18.2, 27.1, 42.9, 58.3, 79.6, 123, 177, 257, 375, 546, 792, 1156, math.huge },
	RUNG_BOTTOM = { 0, 10.4, 15.3, 22.4, 35.8, 50.8, 73.5, 107, 153, 223, 325, 474, 688, 1004, 1465 },
	BELOW_S = 7.7,

	-- What each prey is worth and its size category, from its real length against the sharks': 0 is smaller than any shark,
	-- otherwise it's the first tier whose biggest shark is at least as long (Growth.classOfLength; a spec holds these to that).
	-- People are the exception: all S, so a shark at its base fights one and a bigger shark swallows one whole. `needs` is the
	-- eat class a shark must have to bite it at all, when that isn't about size: a hazard stings below it, and a hunter can't
	-- be bitten back below it (food-chain, hunters). A vehicle isn't bitten at all, by any shark: it's rammed (the user,
	-- 2026-11-13: "Sharks wouldnt be biting vehicles, they'd need speed and heaviness to ram and destroy them").
	PREY = {
		["shrimp-swarm"] = prey(0, 0.088),
		["reef-fish"] = prey(0, 0.085),
		sardine = prey(0, 0.070),
		squid = prey(0, 0.201),
		tuna = prey(0, 0.445),
		["hermit-crab"] = prey(0, 0.088),
		["seagull-resting"] = prey(0, 0.34),
		["seagull"] = prey(0, 0.34),
		["ocean-sunfish"] = prey(0, 6.49),
		["giant-crab"] = prey(0, 14.7),
		["sea-turtle"] = prey(0, 10.5),
		jellyfish = prey(0, 0.567, "hazard", 2),
		pufferfish = prey(0, 0.102, "hazard", 2),
		["volt-jelly"] = prey(0, 44.7, "hazard", 3),
		["sea-mine"] = prey(0, 104.8, "hazard", 13),
		stingray = prey(1, 6.42),
		barracuda = prey(1, 3.78, nil, 2),
		["mini-sub"] = prey(1, 85, "vehicle"),
		["electric-eel"] = prey(1, 1.41, "hazard", 2),
		["lionfish"] = prey(1, 35.3),
		["giant-squid"] = prey(1, 13.1),
		["orca"] = prey(1, 96.6),
		["leedsichthys"] = prey(1, 47.8),
		["shark-brute"] = prey(1, 130),
		["swimmer"] = prey(1, 1.5, "avatar"),
		["beach-walker"] = prey(1, 1.5, "avatar"),
		["beach-idler"] = prey(1, 1.5, "avatar"),
		["diver"] = prey(1, 2, "avatar"),
		["mermaid"] = prey(1, 1.5, "avatar"),
		["siren"] = prey(1, 1.5, "avatar"),
		["fishing-boat"] = prey(3, 1100, "vehicle"),
		["shark-cage"] = prey(3, 730, "vehicle"),
		["helicopter"] = prey(3, 1400, "vehicle"),
		["attack-sub"] = prey(3, 375, "vehicle"),
		["fighter-jet"] = prey(4, 2000, "vehicle"),
		["cachalot"] = prey(6, 12000),
		["airliner"] = prey(7, 46000, "vehicle"),
		["ancient-turtle"] = prey(7, 121000),
		["big-sub"] = prey(8, 65000, "vehicle"),
		["moby"] = prey(8, 194000),
		["cruise-ship"] = prey(9, 310000, "vehicle"),
		["cthulhu"] = prey(9, 12200000),
		["aircraft-carrier"] = prey(10, 815000, "vehicle"),
		["umibozu"] = prey(10, 7500000),
		["kraken"] = prey(10, 5700000),
		["lyngbakr"] = prey(11, 5100000),
		["scp-1128"] = prey(11, 17100000),
		["scp-3700-1"] = prey(11, 4400000),
		["leviathan"] = prey(12, 5100000),
		["jormungandr"] = prey(13, 1500000),
		["scp-169"] = prey(13, 175000000),
		["scp-3000"] = prey(13, 6200000),
		["scp-3700-2"] = prey(13, 15800000),
	} :: { [string]: Prey },

	-- Growth (growth.md). A shark's mass runs from 1 (its base) to MAX_SCALE³: it's MAX_SCALE times as long at most,
	-- which on the tier ladder is two size classes up. Eating adds FOOD_GAIN times the prey's mass, over the shark's
	-- base mass. Hunger burns mass in proportion, starting HUNGER_DELAY seconds after the last eat, at the rate that
	-- takes a shark from MAX_SCALE back to its base in HUNGER_TIME seconds. The length moves in GROWTH_STEPS even steps
	-- of the growth fraction (4% of length each).
	MAX_SCALE = 3,
	FOOD_GAIN = 14,
	HUNGER_TIME = 120,
	HUNGER_DELAY = 3,
	GROWTH_STEPS = 28,
	HUNGER_HZ = 4, -- the server's hunger ticks a second
	-- What clients are told of a shark's growth (its Growth attribute, which every client near it receives): to
	-- GROWTH_SHOWN when it eats or is hit, and while hunger drains it only once it has lost GROWTH_HUNGER_SHOWN since
	-- they were last told (Growth.told), a new value twice a second for a hungry shark instead of 4. The HUD's ring
	-- eases between them, and takes a drop of more than RING_HIT of the way through a size class at once for a hit
	-- (the water flashes): 0.0069 of growth in a whole class, 0.0063 in the shorter top one. A hunger tick loses
	-- 0.0021, so the steps told are 0.004 or 0.005 and stay under that; tests/Growth.spec.luau holds them there.
	GROWTH_SHOWN = 0.001,
	GROWTH_HUNGER_SHOWN = 0.004,
	RING_HIT = 0.02,
	SPAWN_SAFE = 3, -- seconds after a respawn when nothing can hurt the shark
	-- A new length comes on slowly: every client eases what it draws (and the owner its physics body and camera) to it, on
	-- a critically damped spring at GROW_EASE a second, about 90% there in 1 s, with no jump at either end
	-- (Growth.easeLength). Meshes and bodies are resized whenever they're GROW_SCALE_STEP of a length from their last size,
	-- too little to see. Within GROW_ARRIVED of a length and hardly moving, it's there, and easing costs nothing again.
	GROW_EASE = 4,
	GROW_SCALE_STEP = 0.0025,
	GROW_ARRIVED = 0.0005,

	-- The mouth: MOUTH_AHEAD body lengths ahead of the physics root (which sits mid-body), MOUTH_RADIUS lengths
	-- across. What the shark has to fight has a reach of PREY_RADIUS of its length.
	MOUTH_AHEAD = 0.42,
	MOUTH_RADIUS = 0.12,
	PREY_RADIUS = 0.25,
	-- What it has to fight goes by its real body where it has a build (the user, 2026-11-07: "if your shark is up against
	-- an enemy at the same tier or higher then the hitbox should probably be more accurate to the size"): its chunks, each
	-- solid BODY_REACH of the way to its farthest point, bitten when the mouth touches it or it's within FIGHT_REACH lengths
	-- of the mouth and in the cone (Growth.bodyInReach). Bigger than the shark, the mouth must be on it (LATCH_REACH).
	BODY_REACH = 0.6,
	-- A bitten creature swimming free looks this many seconds ahead for the world in its way, once a second.
	WALL_AHEAD = 1.5,
	FIGHT_REACH = 0.2,
	-- Whatever a shark can devour whole is hit as a sphere round its middle, with DEVOUR_SPHERE times the radius of the
	-- sphere holding its whole drawn body (the user: "The sphere must cover 1.2x the whole body").
	DEVOUR_SPHERE = 1.2,

	-- How prey is eaten: the user's rules, by the gap in ladder rungs between its length and the shark's own length
	-- (Growth.sizeGap). What's no longer than the biggest shark on the rung this shark has reached goes down whole (the user:
	-- "Usually if its smaller than the biggest shark in the tier it can be swallowed whole"), unless it's at least WHOLE_RATIO
	-- of the shark's own real size: that's a fight, as is the next rung up, for a large portion. From there each rung up is
	-- more struggle for less. Real size is the geometric mean of length and the cube root of weight, so long thin things
	-- count for less than their length and heavy things for more. A person goes by its class alone.
	WHOLE_RATIO = 0.9,
	-- One swallow adds at most this share of the shark's own mass, so one big meal can't take it up a class at once.
	SWALLOW_GAIN = 0.35,
	-- From NO_GRIP_GAP up the shark can't hold on: it takes a nick and bounces off. From BOUNCE_GAP up, not even that.
	NO_GRIP_GAP = 4,
	BOUNCE_GAP = 7,
	-- Prey swallowed whole, by its length over the shark's (the ratio r):
	--   r < IGNORE_RATIO     too small to notice: not drawn for that shark, and it can't eat it
	--   r < BITE_RATIO       sucked in with a quick snap
	--   r ≥ BITE_RATIO       bitten and swallowed
	IGNORE_RATIO = 0.05,
	BITE_RATIO = 0.35,

	-- Tearing, by the gap (index gap + 1; the last entry goes for anything higher). A bite is one go: you reach it, thrash
	-- for TEAR_TIME seconds, a chunk comes off, it's thrown out of your mouth and you're yanked away, and you go back for
	-- the next (the user, 2026-11-06). PORTION, from the research report: the share of the whole body one bite takes,
	-- 0.25 / r² for a prey r times the shark's size, so at equal size a quarter of it and four bites to finish. It always
	-- takes at least one chunk. TEAR_TIME grows with the gap and by (length / 7.9) ^ TEAR_SIZE. CHUNK: the most one bite can
	-- feed, a share of the shark's own mass: a real stomach takes about 12%, and a real chunk from a far bigger animal is
	-- about 1.5%. A nick is worth so little that nibbling a giant only about holds a shark's size against hunger.
	PORTION = { 0.25, 0.118, 0.056, 0.026, 0.012, 0.0058, 0.0027 },
	TEAR_TIME = { 0.8, 0.95, 1.1, 1.25, 0.45, 0.45, 0.45 },
	CHUNK = { 0.03, 0.03, 0.015, 0.015, 0.002, 0.002, 0.002 },
	TEAR_SIZE = 0.2,
	-- A dead body doesn't fight: a bite on one takes TEAR_DEAD seconds. Bitten down to DEATH_SHARE of its body, or with
	-- its head gone, prey dies. A person dies sooner, DEATH_SHARE_AVATAR, so it's never long.
	TEAR_DEAD = 0.35,
	DEATH_SHARE = 0.35,
	DEATH_SHARE_AVATAR = 0.55,
	-- After a bite a shark can't bite that same prey again for REBITE seconds. A fight stays a fight until the prey's dead,
	-- however the bites feed the shark, unless it's grown FIGHT_GROWN times as long since it began.
	REBITE = 0.8,
	FIGHT_GROWN = 1.4573,
	-- Thrown out of the mouth: it flies THROW_SPEED of its own lengths a second (between THROW_MIN and THROW_MAX studs a
	-- second, THROW_DEAD of that if it's dead), slowing over THROW_TIME seconds, on top of its flight, and tumbles once over
	-- THROW_SPIN_TIME seconds. Something too heavy to throw carries on, and only the shark's thrown off. Tug.
	THROW_SPEED = 3,
	THROW_MIN = 18,
	THROW_MAX = 80,
	THROW_TIME = 0.4,
	THROW_DEAD = 0.5,
	THROW_SPIN_TIME = 0.9,
	-- Yanked away as the chunk comes off: for RECOIL_TIME seconds the shark is shoved at RECOIL_SPEED times its swim speed, to
	-- the side the prey wasn't thrown and RECOIL_BACK as far back, RECOIL_SHARE of its motion at first and none at the end
	-- (never past its top speed). A nick's push is NICK_RECOIL of that.
	RECOIL_SPEED = 1.6,
	RECOIL_TIME = 0.45,
	RECOIL_SHARE = 0.85,
	RECOIL_BACK = 0.55,
	NICK_RECOIL = 0.6,
	-- How hard the view shakes (SharkCamera.kick): THRASH_SHAKE all through a bite's hold, TEAR_KICK as the piece comes off,
	-- NICK_KICK for a nick, each times the bite's weight: the square root of the piece it takes over BITE_SHAKE_FULL of the
	-- shark's own mass (Growth.biteSize), from BITE_SHAKE_MIN to 1. So a big bite shakes harder than a small one or a
	-- nibble at what's left (the user, 2026-11-07: "Turn down the base screenshake for biting. And make it vary in
	-- strength based on how much you're gonna bite off").
	THRASH_SHAKE = 0.45,
	TEAR_KICK = 0.75,
	NICK_KICK = 0.45,
	BITE_SHAKE_FULL = 0.5,
	BITE_SHAKE_MIN = 0.3,
	-- A second shark biting prey another holds takes its bite at once, SCAVENGE of the usual portion, without holding on.
	SCAVENGE = 0.5,

	-- The tug (Tug). Each one's pull is mass^(2/3) × its speed: stronger and faster, as the user asked, and bite force goes
	-- with mass^(2/3) in real sharks, so a step up the ladder pulls 2.56 times as hard. Prey flees at FLEE_SPEED times its
	-- cruising speed (at least FLEE_MIN, at most FLEE_MAX studs a second), its way wandering at up to FLEE_WANDER radians
	-- a second and thrashing THRASH_DEG degrees either way THRASH_HZ times a second. It pulls by what's left of it. A shark
	-- with under 1 - TOW_AT of the say hangs on and is towed: the prey goes its own way and the shark's mouth is held to
	-- the bite (closing at TOW_CATCH a second), and it pulls at TOW_PULL. Prey that's dead pulls nothing, and drags at
	-- DEAD_DRAG of its strength.
	FLEE_SPEED = 2.2,
	FLEE_MIN = 10,
	FLEE_MAX = 60,
	FLEE_WANDER = 0.9,
	THRASH_DEG = 26,
	THRASH_HZ = 2.2,
	TOW_AT = 0.55,
	TOW_CATCH = 9,
	TOW_PULL = 0.94,
	-- Towing, what's drawn makes up what the shark can't follow of the spot it bit swinging (faster than a shark may move),
	-- pivoting so that spot stays in its jaws: up to TOW_SLACK of its length off its path (CarcassLooks).
	TOW_SLACK = 0.5,
	DEAD_DRAG = 0.6,

	-- After it gets away: prey dashes off, slowing over FLEE_DASH seconds to CRUISE of its flee speed in a slow arc. Too
	-- big to care (gap at least UNFAZED_GAP), it just carries on along its school's path. If no shark has bitten it for
	-- HEAL_TIME seconds and none is within RESPAWN_CLEAR studs, it's back in its school whole. A carcass sinks at
	-- SINK_SPEED lengths a second and stays CARCASS_TIME seconds; when the last flesh goes, what's drawn of it goes
	-- BONES_TIME later.
	FLEE_DASH = 2.5,
	CRUISE = 0.3,
	-- What lives under the water never comes up out of it as it gets away (Tug.pathAt): no nearer the water's top than
	-- UNDER_TOP of its length, or than it was let go if that was nearer. Let go in the air, it falls back in and swims on
	-- heading down DIVE for each stud along.
	UNDER_TOP = 0.3,
	DIVE = 0.35,
	UNFAZED_GAP = 2,
	-- Fight back (WoundService): a creature that fights (FishConfig.TEMPERS) turns on the shark that bit it for FIGHT_TIME
	-- seconds after its last bite (the user, 2026-11-07: "Make others fight back, like the enemy sharks"). Free of the
	-- jaws, it swims off for FIGHT_BACK seconds, then charges the shark, turning toward it and speeding up to FIGHT_PACE
	-- times what a shark its length swims (at least its flee speed, at most FIGHT_PACE_MAX studs a second) for up to
	-- FIGHT_CHARGE seconds, aiming FIGHT_LEAD seconds ahead of it and re-aimed (one Wounded record to everyone) when it's off
	-- by FIGHT_AIM_DEG degrees, no more often than FIGHT_AIM_EVERY, looked at FIGHT_HZ times a second. Its nose within FIGHT_BITE_REACH of the shark's length plus half its own, it bites:
	-- FIGHT_DAMAGE of the growth fraction, by the gap (index gap + 1), and swims off to come again. From FIGHT_LETHAL_GAP up
	-- a bite can kill; an equal can only take a shark down to its base. It gives up past FIGHT_GIVE_UP studs.
	FIGHT_TIME = 15,
	FIGHT_BACK = 1.2,
	FIGHT_PACE = 1.1,
	FIGHT_PACE_MAX = 90,
	-- What goes after a shark handles a little worse than a player's shark (the user, 2026-11-07: "Give the enemies fair
	-- actual turning and movement. Make it somewhat worse handling than players so it feels fair"): a creature fighting back
	-- turns at ENEMY_TURN of the turn rate a player's shark its length has, and speeds up and slows at ENEMY_ACCEL of a
	-- player's ACCEL, on a steered path (Tug.handling, FLAG_STEERED); it charges at FIGHT_PACE of that shark's swim speed,
	-- under the player's boost. A hunter turns no faster than ENEMY_TURN of its shark's turn rate either.
	ENEMY_TURN = 0.7,
	ENEMY_ACCEL = 0.7,
	FIGHT_CHARGE = 2.5,
	FIGHT_LEAD = 0.3,
	FIGHT_AIM_DEG = 8,
	FIGHT_AIM_EVERY = 0.5, -- seconds between re-aims at the most, now that it turns on its own path between them
	FIGHT_HZ = 10,
	FIGHT_BITE_REACH = 0.45,
	FIGHT_DAMAGE = { 0.05, 0.08, 0.12, 0.15, 0.2 },
	FIGHT_LETHAL_GAP = 1,
	FIGHT_GIVE_UP = 200,
	-- What bites a shark bites it as a shark bites (the user, 2026-11-07: "let the enemies work with the exact same biting
	-- thing I do"): a fighter or a hunter that reaches it takes hold of the nearest point of its body (Sections.onBody, on the
	-- shark's own build) and holds on for the TEAR_TIME of the gap, as it sees the shark, thrashing its head GRIP_WOBBLE_DEG
	-- either way GRIP_WOBBLE_HZ times a second; the two drag each other by who's stronger and faster (Tug.share), the shark
	-- shaken by its pull. Then a piece of the shark comes away (its bite's damage, of the growth), and the shark's thrown
	-- off, GRIP_THROW times its swim speed for RECOIL_TIME, the way the creature last swung.
	GRIP_WOBBLE_DEG = 24,
	GRIP_WOBBLE_HZ = 2.6,
	GRIP_THROW = 1.4,
	-- In its jaws a shark can't bite it back, but a bite claimed up to GRIP_GRACE seconds after it took hold still counts,
	-- for a client the news hadn't reached (it then lets go).
	GRIP_GRACE = 0.5,
	-- A bite stays on what it bit as that moves: the spot bitten on a creature goes with its ring as the body bends (the user,
	-- 2026-11-07: "make sure that when I bite, Im actually attached to and swing with the part that is moving"), and the two
	-- throw each other about by size and strength (Tug.throwShare): the spot swinging moves the shark by the prey's share,
	-- the shark's head thrashing moves the prey by the shark's, and something with hold of a shark shakes it by its share and
	-- flails about the bite by the rest. How fast the spot swings is smoothed at SWING_EASE a second.
	SWING_EASE = 20,
	HEAL_TIME = 30,
	SINK_SPEED = 0.12,
	CARCASS_TIME = 25,
	BONES_TIME = 5.5,
	-- At most this many bitten creatures on the server at once: past it, new ones are refused (the bite bounces).
	MAX_WOUNDED = 40,
	-- A chunk worn this far through tears off whole (Sections).
	TEARS_AT = 0.6,

	-- Drawing bitten creatures on a client (CarcassLooks, wiki/systems/sections-and-skeletons.md).
	CARCASS_MAX_DRAWN = 8, -- at most this many at once, nearest first
	CARCASS_RADIUS = 400, -- studs from the camera, at the least: big creatures go by their own draw radius
	-- One far past where it could be drawn, not drawn and not in this player's jaws, is looked at every DOZE_EVERY
	-- frames; far past is DOZE_MARGIN studs beyond its draw radius, from the camera and from this player's shark.
	DOZE_EVERY = 10,
	DOZE_MARGIN = 100,
	CARCASS_FAR = 1e5, -- studs a gone chunk's bone is moved: far past the camera's reach
	CARCASS_FOLLOW = 22, -- per second: how fast the drawn frame closes on where it should be
	CARCASS_HELD_FOLLOW = 40, -- the same, in a shark's jaws
	RING_FAR = 2e4, -- studs a ring bone that's fallen and gone is moved: nearer than a chunk's, as rings behind it hang from it
	RIP_TIME = 0.16, -- seconds a chunk takes to come away, to the mouth that took it
	RIP_HOLD = 0.34, -- and how long it's in the jaws after that, before it's swallowed
	-- Each ring bone bends this far either way, the most at the tail: swimming, fleeing after a bite (for FLEE_DASH) and
	-- struggling in a shark's jaws, this many times a second, times its size's clock. It eases between them at WAVE_EASE a
	-- second; WAVE_HEAD is how much of it the head end has. A chunk coming off makes it spasm: SPASM times more on top,
	-- fading at SPASM_RATE a second.
	BEND_SWIM_DEG = 7,
	BEND_SWIM_HZ = 1.1,
	BEND_FLEE_DEG = 14,
	BEND_FLEE_HZ = 3,
	-- Swimming, each ring is WAVE_LAG radians behind the one in front, an S down the body. Struggling in a shark's jaws it's
	-- STRUGGLE_LAG, so the whole body curls one way and then the other, and it twists about its length STRUGGLE_TWIST_DEG
	-- either way (CarcassLooks' target), held or towing the shark (the user, 2026-11-07: "Include an animation for the
	-- enemy struggling when bitten ... im not seeing it": a quick S of 20 degrees a ring read as stiff).
	STRUGGLE_DEG = 22,
	STRUGGLE_HZ = 3.2,
	WAVE_LAG = 1.1,
	STRUGGLE_LAG = 0.35,
	STRUGGLE_TWIST_DEG = 30,
	WAVE_EASE = 10,
	WAVE_HEAD = 0.35,
	SPASM = 1,
	SPASM_RATE = 6,
	BEND_MIN_APPARENT = 0.012, -- shorter than this share of its distance from the camera, it isn't bent at all
	ROLL_TIME = 2.2, -- seconds a dead creature takes to roll over
	-- Bone with nothing holding it falls on its own (Sections.pieces) and is gone BONE_FALL_TIME seconds later: it sinks at
	-- BONE_SINK of the creature's length a second (BONE_SINK_MIN to BONE_SINK_MAX studs), reached at BONE_DRAG a second, and
	-- tumbles at BONE_SPIN radians a second (slowest, fastest, times its size's clock). When all that's left of a creature
	-- is falling, it fades out over the last BONE_FADE seconds.
	BONE_FALL_TIME = 5,
	BONE_SINK = 0.9,
	BONE_SINK_MIN = 6,
	BONE_SINK_MAX = 30,
	BONE_DRAG = 2.5,
	BONE_SPIN = { 1, 3 },
	BONE_FADE = 1,
	BLEED_EVERY = 0.45, -- seconds between a wounded creature's trickles of blood
	BLEED_FRESH = 0.12, -- and for BLEED_FRESH_TIME seconds after a chunk comes off
	BLEED_FRESH_TIME = 1.5,
	SPURT_EVERY = 0.12, -- seconds between spurts from where the teeth are in, while it's held
	BLOOD_NEAR = 160, -- studs from the camera, at the most, for those
	-- What spills from something that isn't red inside (the rest bleed blocky red). A ship spills sparks and grey, a
	-- monster its own colours; from the research report's notes.
	SPILL = {
		["mini-sub"] = Color3.fromRGB(150, 156, 160),
		["attack-sub"] = Color3.fromRGB(150, 156, 160),
		["big-sub"] = Color3.fromRGB(150, 156, 160),
		["fishing-boat"] = Color3.fromRGB(150, 118, 84),
		["shark-cage"] = Color3.fromRGB(150, 156, 160),
		["cruise-ship"] = Color3.fromRGB(150, 156, 160),
		["aircraft-carrier"] = Color3.fromRGB(150, 156, 160),
		["helicopter"] = Color3.fromRGB(255, 176, 64),
		["fighter-jet"] = Color3.fromRGB(255, 176, 64),
		["airliner"] = Color3.fromRGB(255, 176, 64),
		["giant-crab"] = Color3.fromRGB(90, 130, 200),
		["hermit-crab"] = Color3.fromRGB(90, 130, 200),
		["squid"] = Color3.fromRGB(63, 111, 181),
		["giant-squid"] = Color3.fromRGB(63, 111, 181),
		["kraken"] = Color3.fromRGB(63, 111, 181),
		["jellyfish"] = Color3.fromRGB(190, 225, 245),
		["volt-jelly"] = Color3.fromRGB(120, 220, 255),
		["cthulhu"] = Color3.fromRGB(125, 186, 62),
		["jormungandr"] = Color3.fromRGB(124, 255, 90),
		["leviathan"] = Color3.fromRGB(255, 122, 31),
		["umibozu"] = Color3.fromRGB(14, 18, 32),
		["scp-3700-1"] = Color3.fromRGB(62, 134, 200),
		["scp-3700-2"] = Color3.fromRGB(79, 179, 255),
		["scp-1128"] = Color3.fromRGB(74, 126, 194),
		["scp-169"] = Color3.fromRGB(6, 14, 24),
	} :: { [string]: Color3 },

	-- Suction: prey small enough to suck in, inside SUCK_CONE degrees of the nose and SUCK_REACH lengths of the mouth,
	-- is pulled in over SUCK_TIME seconds. Every eat plays the bite move, at most once every BITE_MOVE_COOLDOWN seconds.
	SUCK_REACH = 0.4,
	SUCK_CONE = 40,
	SUCK_TIME = 0.18,
	BITE_MOVE_COOLDOWN = 0.3,

	-- Biting, on its own: the nearest edible prey too big to suck in, within BITE_CONE degrees and BITE_REACH lengths
	-- of the mouth, at most once every BITE_COOLDOWN seconds. Prey too big for the shark that touches its mouth says
	-- what class it needs, at most once every NEEDS_COOLDOWN seconds.
	BITE_REACH = 0.6,
	BITE_CONE = 50,
	-- Prey above the shark takes the mouth touching it, within LATCH_REACH lengths: swimming past a whale doesn't stick you
	-- to it.
	LATCH_REACH = 0.15,
	-- SchoolView gathers the schools that could reach within this many studs past the farthest reach, for the
	-- longest prey the school grid files (NPC sharks up to about 43 studs) and the mouth moving within a frame.
	MOUTH_GATHER = 60,
	BITE_COOLDOWN = 0.4,
	NEEDS_COOLDOWN = 1.5,

	-- The server's checks (D7). A claim says when it saw its prey and where the shark was then, and the server judges it
	-- from there: the prey at that time, within the reach plus TOLERANCE lengths and SERVER_CONE degrees of the nose. A claim
	-- older than CLAIM_MAX_AGE seconds is refused, and so is one from further off than that many seconds at the shark's top
	-- speed from where the server has it: the longest stall that loses no bites, and all that holds a modified client back.
	-- Eats per player are a leaky bucket of EAT_BURST, refilling at EATS_PER_SECOND.
	CLAIM_MAX_AGE = 10,
	TOLERANCE = 0.3,
	SERVER_CONE = 75,
	EATS_PER_SECOND = 15,
	EAT_BURST = 20,

	-- Eaten fish come back RESPAWN_TIME seconds later, up to RESPAWN_JITTER more, once no shark is within RESPAWN_CLEAR
	-- studs of where it would appear.
	RESPAWN_TIME = 40,
	RESPAWN_JITTER = 15,
	RESPAWN_CLEAR = 60,
}

-- NPC sharks (FishConfig): each is in its own tier's category, and weighs its body volume.
local SharkSizes = require(script.Parent.Parent.Swim.SharkSizes)
for _, name in SharkSizes.order do
	local tier = SharkSizes.tier(name)
	local class = tier and table.find(EatConfig.TIERS, tier)
	if class and tier ~= "???" and not EatConfig.PREY[name] then
		EatConfig.PREY[name] = prey(class, SharkSizes.volume(name) or 1)
	end
end

-- The eat class a shark must have to bite this at all: its own `needs` if it has one, otherwise its size category.
function EatConfig.needsClass(p: Prey): number
	return p.needs or p.class
end

-- The eat class with letters `badge` (an index into TIERS), or nil.
function EatConfig.classOf(badge: string): number?
	return table.find(EatConfig.TIERS, badge)
end

return EatConfig
