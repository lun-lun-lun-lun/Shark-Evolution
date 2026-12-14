--!strict
-- Spec: wiki/systems/riders.md
-- The rider's tunable numbers, named as in the page's tables. All proposed until tuned by eye and on a phone.

local DEG = math.pi / 180

local RiderConfig = {
	-- Size. On a shark REF_LENGTH studs long (the lemon, the starter) an avatar rides at REF_SCALE of its own size, as
	-- in the user's sketch (2026-11-08: seated, a third of the shark's length). Smaller sharks keep it at REF_SCALE down
	-- to SMALL_LENGTH, then carry it in proportion. Bigger ones grow it as REF_SCALE · (length / REF_LENGTH) ^
	-- BIG_EXPONENT, so a rider still shows on a megalodon without dwarfing a starter: players
	-- hate being shrunk on mounts (World of Warcraft's 2019 mount resizes), and a full-size human on a 79-stud shark is
	-- a speck. Never taller than MAX_HEIGHT body lengths, standing. Rescaled when the wanted scale moves RESCALE_STEP.
	REF_LENGTH = 7.9,
	REF_SCALE = 0.7,
	SMALL_LENGTH = 6,
	BIG_EXPONENT = 0.5,
	MIN_SCALE = 0.35,
	MAX_SCALE = 6,
	MAX_HEIGHT = 0.8,
	-- (Rescaling an avatar refits its layered clothing and hair, which vanish for a moment while it does, so not often.)
	RESCALE_STEP = 0.1,
	-- A rider's legs are wrapped round the back of a shark of one size (the search that does it is what seating a rider
	-- costs: a millisecond or more on a PC, several on a phone). As its shark grows or shrinks, its seat, its grips and
	-- the back's shape are scaled with the body, exactly, and its legs are wrapped again only once the body is more than
	-- RESEAT_STEP from the size they were wrapped for: for the size the shark is on its way to when that's within
	-- RESEAT_STEP of where it is, and otherwise that far towards it. A growth step is 4% of a length (EatConfig), so a
	-- shark that grows a step and starves back is never seated again, and one that keeps growing is seated every second
	-- step. Until 2026-11-21 a rider was seated again every 1%: three times for every step.
	RESEAT_STEP = 0.045,

	-- The seat. The rider sits SEAT_SHOULDER of the way from the neck back to the centre (behind the head, on its
	-- shoulders), but at least SEAT_DORSAL_CLEAR of its pelvis's depth ahead of the first dorsal fin's root (the fin sweeps
	-- back as it rises, so the rider's back can sit at its root, as in the user's sketch), and never
	-- ahead of SEAT_MAX_AHEAD of the head's length past the neck. The pelvis takes SEAT_SLOPE of the back's slope there,
	-- and sinks SEAT_SINK of a leg's thickness into the skin, so no gap shows on the facets.
	SEAT_SHOULDER = 0.45,
	SEAT_DORSAL_CLEAR = 0.2,
	SEAT_MAX_AHEAD = 0.3,
	SEAT_SLOPE = 0.6,
	SEAT_SINK = 0.08,
	-- The crotch, where the rider meets the back: under the hips by CROTCH_DROP of a leg's thickness (R15; R6's legs
	-- hang from the torso's bottom corners, so its torso sits on the back).
	CROTCH_DROP = 0.2,

	-- Hands hold the shark's back ahead of the rider, GRIP_REACH of an arm's length from the shoulders when it sits up
	-- at REST_PITCH, GRIP_SPREAD of the shoulders' half width out to each side (at most GRIP_EDGE of the back's half
	-- width there), on the skin.
	GRIP_REACH = 0.8,
	GRIP_SPREAD = 0.75,
	GRIP_EDGE = 0.8,

	-- Legs wrap the back: each thigh goes out and down the side just clear of the skin (by LEG_CLEAR of its thickness),
	-- its knee THIGH_FORWARD ahead; each shin hangs down the side, SHIN_BACK behind. Relaxed they sit RELAX_OUT further
	-- out; holding on they squeeze in to GRIP_OUT and tuck like a jockey (THIGH_FORWARD_TIGHT, SHIN_BACK_TIGHT). Shins
	-- lean SHIN_IN in toward the body where there's room. Feet point PLANTAR down.
	-- R6: animators pose R6's limbs as a body's lower legs and forearms, not its thighs and upper arms (the user,
	-- 2026-11-08), and the developer's own R6 animations (234 favourites in their motion viewer, measured) aim every
	-- block along the lower segment (99.9% of frames within 1°) with its far face's middle on the virtual wrist or
	-- ankle, letting its top float off the shoulder or hip, then slide it back so the top ends within a fit's gap. So an
	-- R6 arm is the forearm of a virtual arm from its socket (its block's top middle at rest), split R6_ARM_UPPER above
	-- the elbow, and an R6 leg the shin of a virtual leg, split R6_LEG_UPPER (their 1.11 + 0.88 and 1.03 + 0.99 studs);
	-- each block's top ends at most R6_ARM_GAP or R6_LEG_GAP of its length from its socket.
	R6_ARM_UPPER = 0.557,
	R6_LEG_UPPER = 0.51,
	R6_ARM_GAP = 0.2,
	R6_LEG_GAP = 0.45, -- their leg blocks move off their sockets 0.85 studs at the median
	R6_TOP_GRAZE = 0.3, -- the top of a leg block (near the hip) may graze the back, as theirs sink into the torso
	LEG_CLEAR = 0.35,
	THIGH_FORWARD = 22 * DEG,
	THIGH_FORWARD_TIGHT = 52 * DEG,
	SHIN_BACK = 12 * DEG,
	SHIN_BACK_TIGHT = 48 * DEG,
	RELAX_OUT = 7 * DEG,
	GRIP_OUT = 1.5 * DEG,
	SHIN_IN = -6 * DEG,
	SHIN_IN_TIGHT = -14 * DEG,
	PLANTAR = 28 * DEG,
	-- A back the legs can't straddle (no way down its sides within THIGH_OUT_NATURAL, or only by sitting up more than
	-- KNEEL_RISE leg thicknesses) is ridden sitting with the legs out in front, as Roblox's own sit has them: FORWARD_LEGS
	-- ahead of straight down, FORWARD_OUT out. Kneeling (R15, chosen per species) puts the knees KNEEL_FORWARD ahead of
	-- straight down and KNEEL_OUT out (KNEEL_OUT_TIGHT holding on) on the skin, the shins folded back along the back
	-- (KNEEL_SHIN_BACK), sitting on the heels; R6 can't kneel, so it sits with its legs out.
	KNEEL_RISE = 0.6,
	KNEEL_FORWARD = 62 * DEG,
	KNEEL_OUT = 16 * DEG,
	KNEEL_OUT_TIGHT = 10 * DEG,
	KNEEL_SHIN_BACK = 80 * DEG,
	FORWARD_LEGS = 80 * DEG,
	FORWARD_OUT = 10 * DEG,
	-- Sitting with the legs out in front (on a back too broad to straddle): the torso leans FORWARD_PITCH, and the hands
	-- hold the back between the thighs, BETWEEN_AHEAD of a thigh ahead of the crotch and BETWEEN_OUT of the hips' half
	-- span out (the user's "sitting with your legs out and hands between them"). Kneeling, it sits up at KNEEL_PITCH.
	FORWARD_PITCH = 20 * DEG,
	BETWEEN_AHEAD = 0.55,
	BETWEEN_OUT = 0.45,
	KNEEL_PITCH = 4 * DEG,
	-- Lying on its stomach along the back ("prone"): the body pitched PRONE_PITCH forward (PRONE_SHARE of it at the
	-- pelvis), the front of the pelvis on the skin PRONE_BACK of the torso behind the seat, the legs stretched out behind
	-- PRONE_SPREAD apart, the head able to look up PRONE_HEAD_UP, and the hands either side of the head, PRONE_REACH of an
	-- arm ahead of the shoulders and PRONE_OUT of an arm out from them.
	PRONE_PITCH = 80 * DEG,
	PRONE_SHARE = 0.85,
	PRONE_BACK = 0.55,
	PRONE_SPREAD = 9 * DEG,
	PRONE_HEAD_UP = 75 * DEG,
	PRONE_REACH = 0.45,
	PRONE_OUT = 0.15,
	-- Per species, where its body suits another way of riding than the automatic one (pose: "astride", "forward",
	-- "kneel" or "prone"). The flat angel shark and wobbegong are ridden lying down like a sled, the eel-like frilled
	-- shark lying along it.
	SPECIES = {
		["angel-shark"] = { pose = "prone" },
		["wobbegong"] = { pose = "prone" },
		["frilled-shark"] = { pose = "prone" },
	} :: { [string]: { pose: string? } },
	-- Astride, a thigh never turns out further than THIGH_OUT_NATURAL from straight down: further reads as the splits (the
	-- user, 2026-11-08). On a broad back the thighs come further forward instead, up to THIGH_FORWARD_MAX, and the pelvis
	-- may rise a little (KNEEL_RISE); past that the shark is ridden with the legs out in front.
	THIGH_OUT_NATURAL = 45 * DEG,
	THIGH_FORWARD_MAX = 80 * DEG,

	-- Posture. Sitting up the torso leans REST_PITCH forward; at speed it crouches CROUCH_PITCH further (a jockey's
	-- crouch: the whole boost, CROUCH_BOOST, plus CROUCH_SPEED of the share of boost speed it swims at); holding on it
	-- lies HOLD_PITCH along the back. The pelvis takes PELVIS_SHARE of a lean, the waist the rest (R6 has no waist: its
	-- whole torso leans). A bite lunges LUNGE_PITCH forward. It breathes BREATH_DEG at BREATH_HZ.
	REST_PITCH = 6 * DEG,
	CROUCH_PITCH = 26 * DEG,
	CROUCH_BOOST = 0.8,
	CROUCH_SPEED = 0.25,
	HOLD_PITCH = 52 * DEG,
	PELVIS_SHARE = 0.35,
	LUNGE_PITCH = 14 * DEG,
	BREATH_DEG = 1.2 * DEG,
	BREATH_HZ = 0.25,

	-- Balance and inertia: the torso is a damped spring on the hips, at LEAN_HZ (slower on a bigger rider: × scale ^
	-- -0.5) and LEAN_DAMP. Felt acceleration is the seat's acceleration less gravity (GRAVITY studs/s², the sharks' own
	-- in the air, so a leap feels weightless). Its slow part (FELT_SLOW seconds) is what the rider balances against: it
	-- leans BALANCE of that tilt into it, up to BALANCE_FORWARD, BALANCE_BACK and BALANCE_SIDE: into turns, into a boost,
	-- up out of a roll. Its quick part, what changed faster than the rider can balance, jolts it the other way: JOLT
	-- radians a second squared per g, soft-capped at JOLT_MAX g. A landing folds it forward by FOLD per g of upward jolt.
	-- The lean stays within LEAN_FORWARD_MAX, LEAN_BACK_MAX and LEAN_SIDE_MAX.
	GRAVITY = 55,
	LEAN_HZ = 1.6,
	LEAN_DAMP = 0.6,
	FELT_SLOW = 0.45,
	FELT_FAST = 0.04, -- seconds: the seat's acceleration is smoothed this much
	TELEPORT_SPEED = 2000, -- studs a second: a seat moving faster has been teleported, and the rider starts afresh
	BALANCE = 0.5,
	BALANCE_FORWARD = 22 * DEG,
	BALANCE_BACK = 14 * DEG,
	BALANCE_SIDE = 26 * DEG,
	JOLT = 32,
	JOLT_MAX = 2.5,
	FOLD = 18,
	LEAN_FORWARD_MAX = 75 * DEG,
	LEAN_BACK_MAX = 35 * DEG,
	LEAN_SIDE_MAX = 40 * DEG,

	-- From riding: a motorbike rider hangs off to the inside of a turn as hard as the turn asks, so the pelvis slides
	-- HANG_OFF of the hips' span towards the turn at the full balance lean; a jockey crouches up off the seat at speed and
	-- lets the legs take the stride, so the crouch lifts the pelvis CROUCH_LIFT of a leg's thickness.
	HANG_OFF = 0.3,
	CROUCH_LIFT = 0.3,

	-- The pelvis lifts off the seat when the shark drops away under it (LIFT studs per g of downward jolt, times the
	-- leg's thickness), on a spring at LIFT_HZ and LIFT_DAMP; it never sinks in. It slides SLIDE of the pelvis's depth
	-- per g fore and aft, at most SLIDE_MAX of it.
	LIFT = 0.35,
	LIFT_HZ = 3,
	LIFT_DAMP = 0.45,
	SLIDE = 0.12,
	SLIDE_MAX = 0.18,

	-- Dangling legs swing on a spring at DANGLE_HZ and DANGLE_DAMP, DANGLE radians per g of quick felt acceleration,
	-- and hang SAG of the way toward the felt down, at most DANGLE_MAX, less (by HOLD_STILL) while holding on.
	DANGLE_HZ = 1.3,
	DANGLE_DAMP = 0.3,
	DANGLE = 0.5,
	SAG = 0.5,
	DANGLE_MAX = 22 * DEG,
	HOLD_STILL = 0.8,

	-- Holding on: the rider grips and lies along the back when the shark turns over faster than HOLD_SPIN radians a
	-- second, thrashes, spins in the air or plays a rolling move, easing in at HOLD_IN and out at HOLD_OUT a second.
	-- The crouch eases at CROUCH_RATE.
	HOLD_SPIN = 5,
	HOLD_IN = 10,
	HOLD_OUT = 2.5,
	CROUCH_RATE = 4,
	LUNGE_IN = 12,
	LUNGE_OUT = 4,

	-- The head looks where its player looks (your own) or at what its shark looks at (others), within HEAD_YAW and
	-- HEAD_UP / HEAD_DOWN of the chest, the waist taking WAIST_TWIST of the turn (R15). It keeps HEAD_LEVEL of its roll
	-- level with the felt up, as riders keep their gaze steady. It follows on a spring at HEAD_HZ and HEAD_DAMP. With
	-- nothing to look at it glances about every GLANCE_EVERY seconds by up to GLANCE_YAW and GLANCE_PITCH.
	HEAD_YAW = 70 * DEG,
	HEAD_UP = 40 * DEG,
	HEAD_DOWN = 35 * DEG,
	WAIST_TWIST = 0.25,
	HEAD_LEVEL = 0.6,
	HEAD_HZ = 3,
	HEAD_DAMP = 0.8,
	GLANCE_EVERY = { 1.5, 4 },
	GLANCE_YAW = 35 * DEG,
	GLANCE_PITCH = 10 * DEG,

	-- Turning: the head looks into a turn, TURN_LOOK seconds of the turn ahead (at most TURN_LOOK_MAX), as riders look
	-- where they're going. (The lean into it is the balance's, and the legs swing out with the felt acceleration.)
	TURN_LOOK = 0.3,
	TURN_LOOK_MAX = 40 * DEG,
	-- Spinning (a roll, a flip, a spin in the air): faster than FLING_FROM radians a second the legs fly out from the
	-- back, all the way (FLING_SPREAD each) by FLING_FULL, easing in at FLING_IN and out at FLING_OUT a second, while the
	-- hands hold on. Every turn spun past DIZZY_FROM radians a second leaves it 1 / DIZZY_TURNS dizzier (up to 1), and
	-- dizziness wears off over DIZZY_FADE seconds: once the spin stops its head and body wobble round, DIZZY_DEG at most,
	-- at DIZZY_HZ.
	FLING_FROM = 4,
	FLING_FULL = 12,
	FLING_SPREAD = 18 * DEG,
	FLING_IN = 8,
	FLING_OUT = 3,
	DIZZY_FROM = 5,
	DIZZY_TURNS = 2.5,
	DIZZY_FADE = 1.8,
	DIZZY_DEG = 14 * DEG,
	DIZZY_HZ = 0.9,

	-- Elbows point out (ELBOW_OUT), back (ELBOW_BACK) and down (ELBOW_DOWN) of the shoulder.
	ELBOW_OUT = 0.9,
	ELBOW_BACK = 0.5,
	ELBOW_DOWN = 0.35,

	-- Moments. In the air with no spin for AIR_DELAY seconds, a rider lets go with its right hand and waves it overhead
	-- like a rodeo rider (in at RODEO_IN, out at RODEO_OUT a second). Your own rider pumps a fist when your shark eats
	-- (CHEER_TIME seconds, alternate arms). An impact over FLAIL_FROM g knocks its hands off and its legs out, for as long
	-- as FLAIL_FADE a second takes to fade it; IMPACT radians a second per g jolt its torso (opposite the shark's push),
	-- soft-capped at IMPACT_MAX g. (Being thrown off is for later: wiki/systems/riders.md, Open questions.)
	AIR_DELAY = 0.15,
	RODEO_IN = 6,
	RODEO_OUT = 8,
	CHEER_TIME = 0.55,
	FLAIL_FROM = 0.6,
	FLAIL_FADE = 2.5,
	IMPACT = 4,
	IMPACT_MAX = 3,

	-- Drawing (RiderLooks). A rider smaller on screen than HIDE_APPARENT (its standing height over its distance from the
	-- camera) isn't drawn at all; under FULL_APPARENT it's posed at most once every so many seconds, and under
	-- FAR_APPARENT less often still (the client's quality level has both: riderMidEvery and riderFarEvery), and the
	-- frames between keep the last pose, carried by the seat, or by the shark's mesh on frames its body sits out.
	HIDE_APPARENT = 0.012,
	FULL_APPARENT = 0.05,
	FAR_APPARENT = 0.025,
	-- A rider that isn't drawn keeps its avatar, out of the world, for HIDDEN_KEEP seconds (HIDDEN_KEEP_TIGHT while
	-- memory is tight), so a shark that passes out of sight and back doesn't build one each time; then the avatar is
	-- destroyed, and built again from its template the next time it would be drawn. Until 2026-11-14 it was kept for as
	-- long as its shark was there: at the lowest quality level, 4 riders drawn and up to 15 more whole avatars held.
	HIDDEN_KEEP = 20,
	HIDDEN_KEEP_TIGHT = 6,

	-- A frame longer than MAX_DT (a hitch) is cut to it.
	MAX_DT = 1 / 15,
}

return RiderConfig
