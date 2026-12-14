--!strict
-- Spec: wiki/systems/eating-and-bites.md (Messages)
-- The numbers the eating messages carry, shared so the server and clients agree.
--
-- They travel as Blink events (net.blink):
--   EatClaim   client → server  (u8 kind, u16 a, u16 b, f64 time, 3 f32 position, 3 i8 look)
--                                                                    a claim: what it is, its target, when it was seen,
--                                                                    where the shark was then and which way it faced
--   EatResult  server → eater   (u8 code, u16 a, u16 b, f32 value)    what the server made of it, and hits on the eater
--   Wounded    server → all     (a bitten creature's record)          one's state changed (Tug.Record)
--   FishAlive  server → all     (u16 school, u32 mask, f64 eater)     a school's alive mask changed; a UserId or 0
--   DevEat     client → server  (u8 action, f32 value)                Studio tools

local EatProtocol = {
	-- Claim kinds. a, b: the school's id and the fish's index for fish; the hunter's id for hunters; the bitten creature's
	-- id for one already bitten.
	SUCK = 1, -- prey small enough to suck in
	BITE = 2, -- prey too big to suck in: swallowed, fought over or nicked, by its size
	BITE_HUNTER = 3,
	BITE_WOUNDED = 5, -- a creature already bitten
	-- A claim's look goes as three whole numbers, its LookVector times this.
	LOOK_STEPS = 127,

	-- Result codes, with what a, b and value carry.
	EATEN = 1, -- school, fish, the growth fraction gained
	GRABBED = 2, -- school, fish (0, hunter for a hunter), the bitten creature's id it became
	TORE = 3, -- bitten creature, how many chunks came off, the growth fraction gained: you're free of it, and flung off
	RELEASED = 4, -- bitten creature, 0: your hold ended with no bite: you were hit or moved, or another shark ate it
	REJECTED = 5, -- school, fish (or hunter, 0; or bitten creature, 0)
	TOO_BIG = 6, -- school, fish (or hunter, 0; or bitten creature, 0), the eat class it needs
	HUNTER_KILLED = 8, -- hunter, 0, the growth fraction gained
	HURT = 9, -- 0, what hit it (its kind's number in HunterConfig.ORDER, or NAME_SPECIES + its species' in FishConfig.ORDER), 0
	KILLED = 10, -- 0, what killed it, 0
	NAME_SPECIES = 256, -- what HURT and KILLED add to a species' number, so it can't be taken for a hunter kind's
	FINISHED = 11, -- bitten creature, 0, the growth fraction gained: the last of it is eaten
	NICKED = 12, -- bitten creature, how many chunks came off, the growth fraction gained: a bite without holding on
	LATCHED = 13, -- bitten creature, 0, the gap: you've got hold of a creature already bitten
	GRIP_TORE = 14, -- what had hold of you (GRIP_*), its id, the bite's damage: a piece of you came away, and you're thrown off

	-- What has hold of a shark (EnemyGrip, EatResult GRIP_TORE): a bitten creature fighting back, or a hunter.
	GRIP_CREATURE = 1,
	GRIP_HUNTER = 2,

	-- The flags on a Wounded record (WoundCodec).
	FLAG_HELD = 1, -- its frame hangs from its holder's mouth
	FLAG_DEAD = 2,
	FLAG_SCHOOL = 4, -- it carries on along its school's path, too big to care
	FLAG_GONE = 8, -- forget it: healed and back in its school, or eaten
	FLAG_THROWN = 16, -- it's just been thrown out of a mouth: its path starts with a fling, and it tumbles
	FLAG_SWALLOWED = 32, -- with FLAG_GONE: what was left of it went down whole, so no bones are left either
	-- It's going after the shark it fights, or turning away from it, on a steered path: turning toward the record's `aim` and
	-- speeding up to its `top` no better than a player's shark its length (Tug.pathAt).
	FLAG_STEERED = 64,

	-- DevEat's actions (Studio only).
	DEV_GROWTH = 1, -- set your growth fraction to the value
	DEV_HUNTER = 2, -- send a hunter after you now
}

return EatProtocol
