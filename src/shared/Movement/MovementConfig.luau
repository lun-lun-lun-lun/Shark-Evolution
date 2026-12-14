--!strict
-- Spec: wiki/systems/shark-movement.md
-- Every tunable number for swimming, boosting, leaping and the server's movement checks, named as in the page's
-- Constants table. Speeds and turn rates are the reference shark's (the lemon shark, the starter on T); SwimStep.stats
-- scales them to a shark's length. All proposed: tune them by feel, then on real phones.

local MovementConfig = {
	-- Size. A shark k times the reference's length swims k^SPEED_SIZE_EXPONENT times as fast and turns
	-- k^TURN_SIZE_EXPONENT times as fast, so big sharks are faster in studs but slower in body lengths.
	REFERENCE_LENGTH = 7.9,
	SPEED_SIZE_EXPONENT = 0.5,
	TURN_SIZE_EXPONENT = -0.3,
	-- Growing moves a shark GROWTH_MOVE_SHARE of the way to how a shark built that size moves, on a log scale: it swims as a
	-- shark base^(1 - share) × length^share long. So a grown shark isn't sluggish, and still isn't a big shark's match
	-- (the user, 2026-11-06). 0 is its base's speed at any size, 1 a shark built that size.
	GROWTH_MOVE_SHARE = 0.5,

	-- Speeds under water, studs per second: the stick let go, the stick all the way, Boost held, and the peak of the
	-- dash a Boost press gives. DASH_SPEED is also the most any shark ever moves, in water or out. The last three are
	-- 1.5 times the first guesses (20, 36, 52), the user's call after swimming on the map (2026-11-01). With the stick
	-- let go a shark glides to a stop, slowing at DECEL, rather than swimming on by itself (the user, same day).
	CRUISE_SPEED = 0,
	SWIM_SPEED = 30,
	BOOST_SPEED = 54,
	DASH_SPEED = 78,

	-- How fast speed changes, per second: the forward speed closes this share of its gap to the goal each second,
	-- at ACCEL when speeding up and DECEL when slowing (how long a dash lingers). Sideways slip dies away at GRIP,
	-- so turns carve rather than skid.
	ACCEL = 3,
	DECEL = 1.8,
	GRIP = 6,

	-- Turning under water. The heading closes on the stick's direction at TURN_RESPONSE per second, never faster than
	-- TURN_RATE radians a second. While boosting it turns much quicker, towards where the stick points from the camera
	-- (the user, 2026-11-13: "Boost makes you turn much quicker in movement key direction relative to camera"): up to
	-- BOOST_TURN_FACTOR times the rate, closing at BOOST_TURN_RESPONSE. Until then a boost turned at 0.75 of the rate,
	-- at the same response. TURN_RATE is 1.5 times the first guess
	-- (3.6), the user's call (2026-11-03). With the stick let go the nose eases back to level at LEVEL_RATE, and the
	-- body always rolls back upright at UPRIGHT_RATE. Wanted more than FLIP_ANGLE degrees away (turning round), it
	-- turns through a half loop: down, or up when the wanted way's height over its own level (the sine, along its up)
	-- is more than FLIP_LEVEL. The chase camera sits about 10 degrees above, so stick-back alone dives. Until it's
	-- within FLIP_END degrees of done, and its velocity (which lags the nose in a fast turn) within FLIP_SETTLE of its
	-- speed of the wanted climb, it keeps that way and holds its depth: FLIP_HOLD of the loop's rise or fall is
	-- cancelled (1, all of it), so it comes out at the depth it went in (the user, 2026-11-03).
	TURN_RATE = 5.4,
	FLIP_ANGLE = 150,
	FLIP_LEVEL = 0.35,
	FLIP_END = 8,
	FLIP_SETTLE = 0.1,
	FLIP_HOLD = 1,
	TURN_RESPONSE = 7,
	BOOST_TURN_FACTOR = 2,
	BOOST_TURN_RESPONSE = 14,
	-- While something drags it (a bite's tug, the yank as the piece comes off), the drag turns the nose by its share of the
	-- tug but never more than DRAG_NOSE_MAX of it, so the stick still steers, at DRAG_TURN of the turn rate (the user,
	-- 2026-11-07: "Let me turn a bit (albeit, with worse handling/turn speed) while biting").
	DRAG_NOSE_MAX = 0.5,
	DRAG_TURN = 0.45,
	LEVEL_RATE = 0.8,
	UPRIGHT_RATE = 4,
	STICK_DEADZONE = 0.12,

	-- The boost meter runs from 0 to 1. A press costs BOOST_DASH_COST and dashes; holding drains BOOST_DRAIN a
	-- second. It refills at BOOST_REFILL a second, starting BOOST_REFILL_DELAY seconds after boosting stops.
	BOOST_DASH_COST = 0.1,
	BOOST_DRAIN = 0.22,
	BOOST_REFILL = 0.2,
	BOOST_REFILL_DELAY = 1.2,

	-- Speed rings (shark-movement.md, Speed rings): swimming through one surges a shark to RING_SURGE times its top
	-- speed, easing back to it over RING_TIME seconds by the square of the time left; through another on the way, it
	-- starts again. It goes through when its middle crosses the ring's face within RING_REACH of the radius. The
	-- server's check allows RING_SURGE times the top speed from where it sees the shark go through one, within
	-- RING_REACH_SERVER of the radius (it sees the shark ten times a second, so a little more), for RING_TIME and
	-- RING_GRACE seconds more.
	RING_SURGE = 1.5,
	RING_TIME = 2.5,
	RING_REACH = 1,
	RING_REACH_SERVER = 1.3,
	RING_GRACE = 1.5,

	-- The surface. A shark rising at LEAP_MIN_RISE studs a second or more (scaled like the speeds) breaks the
	-- surface and leaps; a slower one is held SKIM_DEPTH body lengths under the swell, closing on it at SKIM_RATE.
	LEAP_MIN_RISE = 8,
	SKIM_DEPTH = 0.3,
	SKIM_RATE = 5,

	-- In the air: the step's own gravity, in studs/s² (the engine's is cancelled), and the spin rates at full stick,
	-- in radians a second (scaled like the turn rate), reached at AIR_SPIN_RESPONSE per second.
	AIR_GRAVITY = 55,
	AIR_PITCH_RATE = 6.5,
	AIR_ROLL_RATE = 7.5,
	AIR_SPIN_RESPONSE = 9,
	-- A spin (left or right in the air) held one way winds up: its rate grows by SPIN_BUILD times AIR_ROLL_RATE each
	-- second, to at most SPIN_MAX times it, and drops back the moment it's let go or turned the other way. The body
	-- curls into a wheel as it speeds up (SharkLooks) — the user, 2026-11-03.
	SPIN_BUILD = 1.5,
	SPIN_MAX = 4,

	-- On land (the user, 2026-11-03: hop and wiggle on its belly; 2026-11-13: "Land physics work like normal roblox",
	-- "more like a flopping body", "make the boost button, when on land, do a jump"): out of the water and touching the
	-- ground, a shark is a body the engine moves, with the engine's gravity, its collisions and LAND_GRIP of friction,
	-- held belly down and turned by a soft hold (LAND_HOLD_TORQUE times its mass times its length squared, at
	-- LAND_HOLD_RESPONSE), so it slides, tips off edges, flops and rights itself. It stays so, hopping or falling, until
	-- it's LAND_WET lengths under the swell. The controller looks for the ground under the whole of its belly (a box its
	-- width and length, LAND_REACH lengths down), and it touches the ground where that's within LAND_CONTACT lengths of
	-- its lowest point, or where its box grown by that much meets the world. Its hold levels it at LAND_LEVEL_RATE and
	-- turns along the ground at LAND_TURN_RATE radians a second (scaled like TURN_RATE). Touching, with the stick pushed
	-- and facing within LAND_HOP_FACING degrees of that way, it hops every LAND_HOP_INTERVAL seconds (times
	-- k^LAND_HOP_SIZE_EXPONENT for a shark k times the reference's length): LAND_HOP_HEIGHT lengths up and LAND_HOP_REACH
	-- lengths on at full stick, under the engine's gravity, flopping about its length at up to LAND_FLOP_ROLL radians a
	-- second. A Boost press jumps: LAND_JUMP_HEIGHT of its length up, LAND_JUMP_MIN studs at the least, and
	-- LAND_JUMP_REACH lengths on the stick's way, for BOOST_DASH_COST of the meter.
	LAND_REACH = 0.6,
	LAND_CONTACT = 0.08,
	LAND_LEVEL_RATE = 8,
	LAND_TURN_RATE = 2.4,
	LAND_HOP_FACING = 50,
	LAND_HOP_INTERVAL = 0.5,
	LAND_HOP_SIZE_EXPONENT = 0.5,
	LAND_HOP_HEIGHT = 0.25,
	LAND_HOP_REACH = 0.5,
	LAND_FLOP_ROLL = 3,
	LAND_JUMP_HEIGHT = 0.5,
	LAND_JUMP_MIN = 6,
	LAND_JUMP_REACH = 1,
	-- A press not on the ground (mid-hop) is kept LAND_JUMP_BUFFER seconds, and jumps as it touches down.
	LAND_JUMP_BUFFER = 0.25,
	LAND_GRIP = 0.5,
	LAND_HOLD_TORQUE = 6,
	LAND_HOLD_RESPONSE = 12,
	-- Carried by its ragdoll and off the ground, the hold is only this share of itself, so a hop can twist and throw
	-- the body about in the air; it rights itself once it's down (shark-movement.md, The ragdoll).
	LAND_HOLD_AIR = 0.12,
	LAND_WET = 0.15,

	-- A longer frame than this is stepped as this long, so a hitch can't fling the shark.
	MAX_DT = 0.1,

	-- The physics body: a box BODY_WIDTH by BODY_WIDTH by BODY_LENGTH body lengths. The thrust mover's force is
	-- capped at THRUST_MAX_ACCEL studs/s² times the body's mass, so it reaches the step's velocity within a frame
	-- but collisions still win.
	BODY_WIDTH = 0.3,
	BODY_LENGTH = 0.9,
	THRUST_MAX_ACCEL = 4000,

	-- Where a shark starts, and where reset puts it back.
	SPAWN_CFRAME = CFrame.new(0, -25, 0),
	RESET_COOLDOWN = 3,

	-- The server's checks, every CHECK_INTERVAL seconds. The speed allowance grows at the shark's top speed times
	-- CHECK_SPEED_SLACK, up to CHECK_BURST_SECONDS of it, which is also the longest stall of a bad connection it forgives at
	-- top speed. After the server moves a shark, for TELEPORT_GRACE seconds it may be near where it was, while positions
	-- from before the move drain out. Growing raises the top speed at once; shrinking
	-- lowers it CHECK_SHRINK_WAIT seconds later, when the client has eased down to it (growth.md).
	CHECK_INTERVAL = 0.1,
	CHECK_SPEED_SLACK = 1.3,
	CHECK_BURST_SECONDS = 6,
	TELEPORT_GRACE = 6,
	CHECK_SHRINK_WAIT = 3,
}

return MovementConfig
