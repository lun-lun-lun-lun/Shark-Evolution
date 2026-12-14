--!strict
-- Spec: wiki/systems/animation.md
-- The swimming body's constants, named as on the page's "Swimming body" section and in the reference implementation's
-- SWIM, STYLES, SHARKS and MOVES tables (prototypes/shark-viewer/swim.js). Change both together. Rates and frequencies
-- are a 7.9-stud lemon shark's: every clock is multiplied by the shark's clock (SIZE, below).

export type Style = {
	wavelength: number, -- the body wave's length, in total lengths
	sweep: number, -- the tail tip's sweep, peak to peak, in total lengths
	envelope: { number }, -- the wave's amplitude along the body, a + b·x + c·x², x from the snout (0) to the tail tip (1)
	stride: number, -- total lengths swum per beat
	bankDeg: number, -- the most it banks in a turn
	twistRate: number, -- per second: how fast a roll travels down the body...
	twistMaxDeg: number, -- ...and how far neighbouring segments twist apart
	trimDeg: number, -- nose up at slow speed
	lobeMaxDeg: number, -- how far the tail lobes flex
	headOscDeg: number, -- a hammerhead's extra head sweep
}

export type SharkEntry = {
	style: string?,
	flex: number?,
	special: string?,
	gapeDeg: number?,
	sideSwim: boolean?,
	walk: boolean?,
	scull: boolean?,
	-- Any Style field the shark sets differently.
	wavelength: number?,
	trimDeg: number?,
	lobeMaxDeg: number?,
	bankDeg: number?,
	headOscDeg: number?,
}

-- A shark's swimming profile: its style with its own settings laid over it.
export type Profile = {
	name: string,
	styleName: string,
	style: Style,
	flex: number,
	special: string,
	gapeDeg: number,
	sideSwim: boolean,
	walk: boolean,
	scull: boolean,
}

export type FinConfig = {
	HZ: number,
	BEATS: number,
	ZETA: number,
	MAX_DEG: number,
	SWEEP_DEG: number,
	SWEEP_MAX_DEG: number,
}

local SwimConfig = {
	-- Frames longer than MAX_STEP run in equal substeps; a frame longer than MAX_DT (a hitch) is cut to it.
	MAX_STEP = 1 / 60,
	MAX_DT = 1 / 15,
	-- The game's own, not the reference's: how far over a substep a frame may run before the game splits it
	-- (SwimBody.stepsFor). The reference splits it the moment it's over, so a frame a hair long at 60 frames a second
	-- takes two substeps and at 30 three, half as much work again for the same look; with this, one substep is up to
	-- 20 ms and two up to 37.
	STEP_SLACK = 0.2,
	-- One-shot moves playing at once, mixed; one started past this isn't played.
	MAX_MOVES = 4,
	-- A thrash, its jaws in something and tearing: set by the caller each frame, 0 to 1. The head whips from side to side HZ
	-- times a second (times the clock) by HEAD_DEG, the whole body bends against it by BEND_DEG, rolls by ROLL_DEG at half the
	-- rate and bobs by LIFT_DEG; the tail sweeps wider and beats faster, and the jaw clamps to JAW_DEG.
	THRASH = {
		HZ = 4.2,
		HEAD_DEG = 36,
		BEND_DEG = 16,
		ROLL_DEG = 20,
		LIFT_DEG = 8,
		SWEEP = 0.5,
		BEATS = 1.6,
		JAW_DEG = 14,
	},

	-- Size: clock = (total length / REF)^EXPONENT, kept within MIN..MAX, so a shark 10 times the lemon shark's length runs
	-- every clock at about a third of the speed and reads as big: its beat's floor and cap, its fin springs, its spine's
	-- spring-back, its twist and its easing. Moves last clock^-MOVES times as long. The water's drag isn't a clock: it
	-- holds every size to its path alike.
	SIZE = { REF = 7.9, EXPONENT = -0.5, MIN = 0.25, MAX = 1.25, MOVES = 0.5 },

	-- The spine, one entry per segment from the head back (Head, Chest, Spine1-4, Tail). The water damps each joint's
	-- momentum weakly along the body's line there (DRAG_ALONG, per second) and strongly across it (DRAG_SIDE), so the
	-- body follows the head's path instead of skidding outward. Each joint springs back towards its rest angle against
	-- the segment in front (STIFF, per second) without that spring-back turning into momentum, and bends at most
	-- BEND_DEG.
	DRAG_ALONG = 3.2,
	DRAG_SIDE = 25, -- 15 keeps more swing; 40 follows the head almost exactly
	STIFF = { 0, 6, 4.5, 4, 3.5, 3.5, 3.5 },
	BEND_DEG = { 0, 28, 34, 38, 42, 44, 46 },

	-- Set pieces loosen each style's twist to this, so a roll corkscrews down the body.
	TWIST = { LOOSE_RATE = 9, LOOSE_MAX_DEG = 26 },

	-- Curled into a spin's wheel, the fins hold to their pose: each fin's spring lets go of its swing at this rate a
	-- second for each radian the wheel curls, times the clock (SwimBody's fin).
	WHEEL_FIN_HOLD = 12,

	BEAT = {
		MIN_HZ = 0.35, -- the beat's floor: slow sharks make big, lazy sweeps
		MAX_HZ = 3.2, -- its cap (a 30 fps phone draws 9 frames a beat here)
		BOOST_BEATS = 0.2, -- more beats for the same speed while boosting: a shorter stride
		BOOST_SWEEP = 0.25, -- a wider sweep while boosting
		KICK = 0.35, -- the first beat of a boost, a dodge or a breach sweeps this much wider...
		MAX_SWEEP = 1.5, -- and nothing makes the sweep more than this many times the style's
		KICK_RATE = 2.5, -- ...fading at this rate per second
		AMP_RATE = 20, -- the sweep eases to what it should be at this rate per second, so a kick or a move never jolts the tail
		HEAD_MAX_DEG = 10, -- the wave turns the head at most this far either way, so the camera and the bite stay steady
		HEAD_OSC_RATIO = 1.5, -- a hammerhead sweeps its head this many times per tail beat
	},

	-- Nose up by the style's trimDeg below SLOW body lengths a second, level by LEVEL, eased at RATE per second.
	TRIM = { SLOW = 0.5, LEVEL = 1.75, RATE = 2 },

	GLIDE = {
		DESCENT_DEG = 10, -- diving steeper than this without boosting glides...
		FULL_DEG = 20, -- ...fully by this
		RESIDUAL = 0.25, -- the sweep left while gliding
		SLOW_BEAT = 0.5, -- and the beat slows by this share
		RATE = 2.5, -- eased in and out at this rate per second
		LONG_BOOST = 1.5, -- after boosting this long...
		COAST = 0.8, -- ...coast this long before beating again
		FLICK_EVERY = 2.5, -- a long glide flicks the tail this often, so the shark never looks as if it floats
	},

	-- Fins. HZ: the spring (damped relative to where the fin is carried), and never under BEATS times the tail beat, so
	-- the beat can't set it ringing; ZETA: its damping ratio; MAX_DEG: the most it flexes from its pose (0: the style's
	-- lobeMaxDeg); SWEEP_DEG: swept back per total length a second of speed, up to SWEEP_MAX_DEG.
	FINS = {
		Pectoral = { HZ = 3.2, BEATS = 2.5, ZETA = 0.6, MAX_DEG = 30, SWEEP_DEG = 6, SWEEP_MAX_DEG = 12 },
		Pectoral2 = { HZ = 3.8, BEATS = 2.5, ZETA = 0.6, MAX_DEG = 24, SWEEP_DEG = 3, SWEEP_MAX_DEG = 6 },
		Dorsal = { HZ = 6, BEATS = 6, ZETA = 0.7, MAX_DEG = 7, SWEEP_DEG = 1.5, SWEEP_MAX_DEG = 3 },
		Dorsal2 = { HZ = 3.6, BEATS = 2.5, ZETA = 0.6, MAX_DEG = 15, SWEEP_DEG = 2, SWEEP_MAX_DEG = 5 },
		TailUpper = { HZ = 7, BEATS = 3, ZETA = 0.7, MAX_DEG = 0, SWEEP_DEG = 0, SWEEP_MAX_DEG = 0 },
		TailLower = { HZ = 7, BEATS = 3, ZETA = 0.7, MAX_DEG = 0, SWEEP_DEG = 0, SWEEP_MAX_DEG = 0 },
		TailWhip = { HZ = 4.5, BEATS = 2, ZETA = 0.55, MAX_DEG = 40, SWEEP_DEG = 0, SWEEP_MAX_DEG = 0 },
	} :: { [string]: FinConfig },

	-- The pectoral fins' jobs, in degrees. The inside fin swings forward, down and rotates to brake a turn of TURN_REF
	-- radians a second; trailing edges flip up to climb and down to dive at PITCH_REF radians a second; both spread
	-- forward when slowing at BRAKE_REF body lengths a second squared and tuck back while boosting; the angel shark rows
	-- with them, with the beat; the epaulette walks on them below WALK_BELOW body lengths a second.
	PECTORAL = {
		TURN_FWD_DEG = 13,
		TURN_DOWN_DEG = 20,
		TURN_TWIST_DEG = 5,
		TURN_REF = 2.5,
		CLIMB_DEG = 14,
		DIVE_DEG = 22,
		PITCH_REF = 1,
		BRAKE_DEG = 25,
		BRAKE_REF = 1.5,
		TUCK_DEG = 18,
		SCULL_DEG = 12,
		WALK_DEG = 25,
		WALK_HZ = 1.1,
		WALK_BELOW = 0.4,
	},

	-- The mouth hangs a little open, more while boosting, easing at RATE per second.
	JAW = { CRUISE_DEG = 2, BOOST_DEG = 10, RATE = 6 },

	-- The drawn head rolls into turns like a plane: up tips towards the turn's centre by GAIN per body length per second
	-- squared of sideways acceleration, eased in at RATE per second; each style caps it (bankDeg).
	BANK = { GAIN = 0.3, RATE = 5 },

	-- The great hammerhead's side-swimming: after AFTER quiet seconds of cruising (turning slower than QUIET_TURN
	-- radians a second, not boosting), it rolls DEG onto one side at RATE per second, switching sides after HOLD seconds.
	SIDE = { DEG = 55, AFTER = 4, QUIET_TURN = 0.35, RATE = 0.8, HOLD = 40 },

	GAPE_DEG = 55, -- a bite's gape, unless the shark sets its own

	-- Swim styles, from the measured species (reports/Shark swimming in life and games.md).
	STYLES = {
		lamnid = {
			wavelength = 1.15,
			sweep = 0.17,
			envelope = { 0.2, -0.825, 1.625 },
			stride = 0.8,
			bankDeg = 18,
			twistRate = 30,
			twistMaxDeg = 11,
			trimDeg = 0,
			lobeMaxDeg = 12,
			headOscDeg = 0,
		},
		requiem = {
			wavelength = 0.95,
			sweep = 0.2,
			envelope = { 0.25, -0.65, 1.4 },
			stride = 0.7,
			bankDeg = 38,
			twistRate = 30,
			twistMaxDeg = 11,
			trimDeg = 8,
			lobeMaxDeg = 20,
			headOscDeg = 0,
		},
		hammerhead = {
			wavelength = 0.95,
			sweep = 0.2,
			envelope = { 0.25, -0.65, 1.4 },
			stride = 0.7,
			bankDeg = 10,
			twistRate = 30,
			twistMaxDeg = 11,
			trimDeg = 6,
			lobeMaxDeg = 20,
			headOscDeg = 4,
		},
		bottom = {
			wavelength = 0.75,
			sweep = 0.21,
			envelope = { 0.31, -0.16, 0.85 },
			stride = 0.55,
			bankDeg = 40,
			twistRate = 30,
			twistMaxDeg = 12,
			trimDeg = 10,
			lobeMaxDeg = 22,
			headOscDeg = 0,
		},
		eel = {
			wavelength = 0.65,
			sweep = 0.2,
			envelope = { 0.367, 0.323, 0.31 },
			stride = 0.5,
			bankDeg = 45,
			twistRate = 9,
			twistMaxDeg = 26,
			trimDeg = 4,
			lobeMaxDeg = 24,
			headOscDeg = 0,
		},
		giant = {
			wavelength = 1,
			sweep = 0.18,
			envelope = { 0.25, -0.65, 1.4 },
			stride = 0.75,
			bankDeg = 25,
			twistRate = 30,
			twistMaxDeg = 11,
			trimDeg = 3,
			lobeMaxDeg = 16,
			headOscDeg = 0,
		},
	} :: { [string]: Style },

	-- Each player shark: its style and anything it sets differently. flex multiplies the bend limits and divides the
	-- stiffness (eel-like and slender sharks above 1, heavy and stiff-bodied ones below). special: its signature move.
	-- sideSwim, walk, scull: behaviours (the great hammerhead, the epaulette, the angel shark). Unlisted sharks swim as
	-- requiem sharks.
	SHARKS = {
		["mako-shark"] = { style = "lamnid", flex = 0.85, special = "slap" },
		["great-white"] = { style = "lamnid", flex = 0.85, special = "slap" },
		["megalodon"] = { style = "lamnid", flex = 0.8, special = "slap", gapeDeg = 65 },
		["cretoxyrhina"] = { style = "lamnid", flex = 0.85, special = "slap" },
		["lemon-shark"] = { style = "requiem" },
		["blacktip-reef-shark"] = { style = "requiem" },
		["bull-shark"] = { style = "requiem", flex = 0.9 },
		["blue-shark"] = { style = "requiem", flex = 1.2 },
		["tiger-shark"] = { style = "requiem", flex = 0.9 },
		["sand-tiger"] = { style = "requiem", trimDeg = 0, lobeMaxDeg = 30 },
		["thresher-shark"] = { style = "requiem", flex = 1.2, special = "whip", bankDeg = 25, trimDeg = 0 },
		["helicoprion"] = { style = "requiem" },
		["goldfish"] = { style = "requiem" },
		["bonnethead"] = { style = "hammerhead", flex = 1.15, headOscDeg = 5, special = "corkscrew" },
		["great-hammerhead"] = {
			style = "hammerhead",
			flex = 1.15,
			headOscDeg = 3,
			sideSwim = true,
			special = "corkscrew",
		},
		["nurse-shark"] = { style = "bottom", flex = 1.1 },
		["bamboo-shark"] = { style = "bottom", flex = 1.25 },
		["epaulette-shark"] = { style = "bottom", flex = 1.3, walk = true },
		["zebra-shark"] = { style = "bottom", flex = 1.15 },
		["wobbegong"] = { style = "bottom", flex = 1.1 },
		["leopard-shark"] = { style = "bottom", flex = 1.15, wavelength = 0.77 },
		["horn-shark"] = { style = "bottom" },
		["swell-shark"] = { style = "bottom", flex = 0.9 },
		["sawshark"] = { style = "bottom", flex = 1.1 },
		["spiny-dogfish"] = { style = "bottom", flex = 1.1 },
		["dwarf-lanternshark"] = { style = "bottom", flex = 1.1 },
		["cookiecutter-shark"] = { style = "bottom", special = "spin" },
		["sixgill-shark"] = { style = "bottom", flex = 1.1 },
		["angel-shark"] = { style = "bottom", flex = 0.8, scull = true, special = "strike" },
		["goblin-shark"] = { style = "bottom", special = "slingshot", gapeDeg = 60 },
		["frilled-shark"] = { style = "eel", flex = 1.55 },
		["whale-shark"] = { style = "giant", flex = 0.75, special = "feed" },
		["basking-shark"] = { style = "giant", flex = 0.75, special = "feed" },
		["greenland-shark"] = { style = "giant", flex = 0.85 },
		["ptychodus"] = { style = "giant", flex = 0.8 },
	} :: { [string]: SharkEntry },

	-- One-shot moves and how long each lasts on the lemon shark, in seconds. Every shark has BASIC_MOVES; a shark's special
	-- names its signature, one of the rest.
	MOVES = {
		bite = 0.42, -- the head lifts as the jaw opens, gape peaks fast, the jaw snaps shut as the head drops
		shake = 1, -- hold and shake: a saw-bite's head-shaking, compressed to a second
		dodge = 0.32, -- a C-start: the body bends 60° in 0.15 s, counter-bends and is done in a third of a second
		roll = 0.7, -- a barrel roll that corkscrews down the body
		breach = 1.3, -- a burst: the beat triples, the body pitches up and rolls as it goes
		hunch = 3.5, -- the threat display: snout up, back arched, fins down, exaggerated swimming
		slap = 1.1, -- a white shark's side-roll tail slap
		whip = 1.9, -- a thresher's overhead tail slap: fins in, the rear lifts, the tail flies over the head in 0.4 s
		strike = 0.5, -- an angel shark's ambush: the head snaps up and the jaws open in under a tenth of a second
		slingshot = 1.4, -- a goblin shark's jaws shoot out and snap shut
		spin = 1.3, -- a cookiecutter's spinning bite
		corkscrew = 1.8, -- a hammerhead's corkscrew display
		feed = 4, -- a filter feeder's open-mouthed cruise
	} :: { [string]: number },
	BASIC_MOVES = { "bite", "shake", "dodge", "roll", "breach", "hunch" },
}

-- A shark's swimming profile: its style with its own settings laid over it. A new table each call: call it once per
-- shark, not per frame.
function SwimConfig.profileFor(name: string): Profile
	local s: SharkEntry = SwimConfig.SHARKS[name] or {}
	local styleName = s.style or "requiem"
	local base = SwimConfig.STYLES[styleName]
	local style = table.clone(base)
	for key in (base :: any) :: { [string]: any } do
		local value = (s :: any)[key]
		if value ~= nil then
			(style :: any)[key] = value
		end
	end
	return {
		name = name,
		styleName = styleName,
		style = style,
		flex = s.flex or 1,
		special = s.special or "shake",
		gapeDeg = s.gapeDeg or SwimConfig.GAPE_DEG,
		sideSwim = s.sideSwim == true,
		walk = s.walk == true,
		scull = s.scull == true,
	}
end

return SwimConfig
