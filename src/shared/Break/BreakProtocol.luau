--!strict
-- Spec: wiki/systems/destruction.md (Messages)
-- The numbers the breaking messages carry, shared so the server and clients agree.
--
-- They travel as Blink events (net.blink):
--   BreakClaim   client → server  (u8 kind, u16 thing, u8 piece, f64 time, 3 f32 point, 3 i8 way, f32 speed)
--                                   a crash into a thing, or a loose piece eaten: when, where the nose (or the mouth)
--                                   was, which way it was going (or facing) and how fast
--   BreakResult  server → claimer (u8 code, u16 thing, u8 piece, f32 value)
--   Broke        server → all     (u16 thing, u32 standing, u32 off, f64 time, 3 f32 point, 3 f32 velocity, f64 by)
--                                   a thing's state after a hit: the pieces still standing, the ones this hit knocked
--                                   off and how; or whole again (every piece standing, none off)
--   PiecesGone   server → all     (u16 thing, u32 loose, f64 eater)  its loose pieces still there to eat
--   Wrecked      server → all     (u16 thing, u16 species, u16 school, u8 index, f64 time, 3 f32 position,
--                                   3 f32 heading, f32 floor)        a vehicle left its school and became a thing
--                                   (school 0 and place 0: a hunting sub, which no school takes back)
--   WreckGone    server → all     (u16 thing)                        a wreck is gone

local BreakProtocol = {
	-- Claim kinds.
	RAM = 1, -- the shark crashed into the thing: the point is where its nose met it, the way its velocity's
	EAT = 2, -- the shark ate a loose piece: the point is its root, the way its look
	RAM_FISH = 3, -- the shark crashed into a vehicle in a school: `thing` is the school's id and `piece` its place in it
	PUSH = 4, -- the shark is pushing a vehicle in a school, too softly to break it: the same, the way it's pushing and how fast
	RAM_HUNTER = 5, -- the shark crashed into a hunting sub: `thing` is the hunter's id, the time when it was drawn there

	-- A claim's way goes as three whole numbers, a unit vector times this.
	WAY_STEPS = 127,

	-- Result codes, with what `piece` and `value` carry.
	BROKE = 1, -- how many pieces came off, the share of its speed the shark keeps (0: it didn't go through)
	REJECTED = 2, -- the crash didn't count: put the thing back as it was
	PIECE_EATEN = 3, -- the piece, the growth fraction gained
	PIECE_REFUSED = 4, -- the piece: it wasn't there to eat, or out of reach: show it again
	TOO_BIG = 5, -- the piece: it's too big for this shark
	WHOLE = 6, -- the kind's number (BreakConfig.ORDER), the growth fraction all its pieces gave: this shark ate every piece of it
	RAM_REFUSED = 7, -- a crash into a vehicle didn't count: the school's id and its place in it: put it back in its school
	HUNTER_REFUSED = 8, -- a crash into a hunting sub didn't count: the hunter's id: draw it again
}

return BreakProtocol
