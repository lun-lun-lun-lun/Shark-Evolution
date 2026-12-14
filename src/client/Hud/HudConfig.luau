--!strict
-- Spec: wiki/systems/ui.md (HUD v2)
-- The HUD's tunable numbers. The HUD has two layouts, the mockup's (prototypes/hud-v2): `phone`, drawn for an
-- 844 x 390 screen, and `pc`, drawn for 1280 x 720, with bigger slots, ring and windows, 4 + 4 slots and text 1.28
-- times bigger. Their numbers are design pixels at that screen size; the HUD's UIScale fits them to the real screen.
-- Hud picks the layout (ui.md, Sizing on every screen); `L` is the one in use, which modules read as they build.

export type Layout = {
	name: string,
	W: number, -- the screen the layout was drawn for
	H: number,
	MIN_W: number, -- the narrowest it still fits, with nothing overlapping (a 16:9 phone squeezes it this far)
	FS: number, -- text size, times the phone's
	EDGE: number, -- margin inside the safe area
	ORB: number, -- menu rail buttons
	SLOT: number, -- hotbar slots
	RING: number, -- the size ring
	WATER_STRIPS: number, -- columns drawing the ring's front wave (the back wave has half as many)
	SIDE: number, -- hotbar slots either side of the ring
	SLOT_GAP: number,
	HOTBAR_BOTTOM: number,
	SLOT_ART: { number }, -- the icon's inset in a slot: top, sides, bottom
	SLOT_LABELS: boolean, -- each slot shows its key and its item's name
	AV: number, -- faces on the depth meter
	AV_ME: number,
	TOP_Y: number, -- the top row (Settings, the Guide, the big buttons, cash) when nothing pushes it down
	TOP_H: number, -- Settings' and the Guide's height
	TOP_GAP: number, -- from Roblox's buttons to Settings
	SETTINGS_X: number, -- from the edge, beside the mockup's stand-ins for Roblox's buttons
	WALLET_H: number,
	MENU_ORB: number, -- Shop's and Sell's orbs at the top centre
	MENU_BIG: number, -- the Aquarium's, between them
	MENU_GAP: number, -- between them, and their least gap from the Guide
	RAIL_TOP: number, -- where Roblox's top bar pushes the quest list and the depth meter down from
	QUESTS_TOP: number,
	QUESTS_WIDTH: number,
	QUESTS_PAD: { number }, -- top, sides, bottom
	QUESTS_GAP: number,
	QUESTS_MAX: number, -- the list scrolls past this height
	METER_TOP: number,
	METER_BOTTOM: number,
	-- on a touch screen the meter ends higher, clear of the boost and shift lock buttons below it (the user, 2026-11-14:
	-- "Its okay to compress the leaderboard/depth sign to make it comfortable for mobile players")
	METER_BOTTOM_TOUCH: number,
	METER_WIDTH: number,
	BAR_W: number,
	BAR_RIGHT: number,
	TICKS_W: number,
	BOARD_W: number, -- the player board the depth meter swaps to, from the meter's right edge
	ROW_H: number, -- a player's row on it
	WINDOW_SIZE: Vector2,
	WINDOW_TOP: number,
	CLOSE_X: number, -- a window's X button
	MODAL_W: number,
	CARD_W: number,
	BOOST: number, -- the boost button (touch screens only), in Roblox's jump button's place
	BOOST_RIGHT: number,
	BOOST_BOTTOM: number,
	SHIFT_LOCK: number, -- the shift lock button (touch screens only)
	SHIFT_LOCK_AT: Vector2, -- its middle from the boost button's: up and to the left
}

local PHONE: Layout = {
	name = "phone",
	W = 844,
	H = 390,
	MIN_W = 720,
	FS = 1,
	EDGE = 10,
	ORB = 56,
	SLOT = 56,
	RING = 78,
	WATER_STRIPS = 22,
	SIDE = 3,
	SLOT_GAP = 6,
	HOTBAR_BOTTOM = 8,
	SLOT_ART = { 7, 6, 9 },
	SLOT_LABELS = false,
	AV = 22,
	AV_ME = 28,
	TOP_Y = 8,
	TOP_H = 34,
	TOP_GAP = 6,
	SETTINGS_X = 80,
	WALLET_H = 34,
	MENU_ORB = 52,
	MENU_BIG = 58,
	MENU_GAP = 6,
	RAIL_TOP = 50,
	QUESTS_TOP = 50,
	QUESTS_WIDTH = 216,
	QUESTS_PAD = { 7, 9, 9 },
	QUESTS_GAP = 6,
	QUESTS_MAX = 226,
	METER_TOP = 50,
	METER_BOTTOM = 110,
	METER_BOTTOM_TOUCH = 170,
	METER_WIDTH = 150,
	BAR_W = 12,
	BAR_RIGHT = 26,
	TICKS_W = 24,
	BOARD_W = 236,
	ROW_H = 30,
	WINDOW_SIZE = Vector2.new(600, 288),
	WINDOW_TOP = 14,
	CLOSE_X = 34,
	MODAL_W = 320,
	CARD_W = 230,
	BOOST = 78,
	BOOST_RIGHT = 26,
	BOOST_BOTTOM = 20,
	SHIFT_LOCK = 58,
	SHIFT_LOCK_AT = Vector2.new(-69, -69),
}

local PC: Layout = {
	name = "pc",
	W = 1280,
	H = 720,
	MIN_W = 1020,
	FS = 1.28,
	EDGE = 16,
	ORB = 58,
	SLOT = 64,
	RING = 104,
	WATER_STRIPS = 24,
	SIDE = 4,
	SLOT_GAP = 8,
	HOTBAR_BOTTOM = 14,
	SLOT_ART = { 9, 8, 17 },
	SLOT_LABELS = true,
	AV = 30,
	AV_ME = 40,
	TOP_Y = 14,
	TOP_H = 40,
	TOP_GAP = 8,
	SETTINGS_X = 94,
	WALLET_H = 42,
	MENU_ORB = 62,
	MENU_BIG = 72,
	MENU_GAP = 14,
	RAIL_TOP = 84,
	QUESTS_TOP = 80,
	QUESTS_WIDTH = 300,
	QUESTS_PAD = { 10, 12, 12 },
	QUESTS_GAP = 9,
	QUESTS_MAX = 420,
	METER_TOP = 84,
	METER_BOTTOM = 150,
	METER_BOTTOM_TOUCH = 282,
	METER_WIDTH = 220,
	BAR_W = 16,
	BAR_RIGHT = 34,
	TICKS_W = 32,
	BOARD_W = 330,
	ROW_H = 40,
	WINDOW_SIZE = Vector2.new(880, 536),
	WINDOW_TOP = 64,
	CLOSE_X = 40,
	MODAL_W = 400,
	CARD_W = 280,
	BOOST = 118,
	BOOST_RIGHT = 48,
	BOOST_BOTTOM = 64,
	SHIFT_LOCK = 86,
	SHIFT_LOCK_AT = Vector2.new(-104, -104),
}

return {
	LAYOUTS = { phone = PHONE, pc = PC },
	L = PHONE, -- the layout in use (Hud sets it)
	-- The PC layout is used while it would be drawn at least this big (its scale on the screen); else the phone's.
	PC_FROM = 0.75,
	-- How small and big each layout is drawn: never under 0.85 on a phone, so its smallest words stay readable
	SCALE_RANGE = { phone = Vector2.new(0.85, 1.3), pc = Vector2.new(0.75, 2) } :: { [string]: Vector2 },
	-- The settings' HUD size to start with (85% to 115% in steps of 5, scaling the fitted size above): 90% (the user,
	-- 2026-11-14: "Make 90% hud size the default"; it was 100%, then 95% that day)
	HUD_SIZE = 0.9,

	-- Every input answers (ui.md, "Every input answers")
	-- A press pulls an element in by PRESS_IN layout pixels and a mouse lifts it out by HOVER_OUT, whatever its size, so
	-- a slot dips to PRESS_SCALE and grows to HOVER_SCALE while a whole row gives no more than PRESS_LEAST and
	-- HOVER_LEAST: a big thing pressed by a finger barely moves.
	HOVER_SCALE = 1.06,
	HOVER_OUT = 3,
	HOVER_LEAST = 1.015,
	PRESS_SCALE = 0.9,
	PRESS_IN = 6,
	PRESS_LEAST = 0.97,
	PRESS_IN_TIME = 0.08, -- in at once on touch-down
	PRESS_OUT_TIME = 0.28, -- back with a little overshoot on release
	TIP_DELAY = 0.38,
	TIP_IN = 0.12, -- a tooltip fades in and slides the last 4 px towards what it names
	HOLD_SHOW = 0.12, -- a hold's fill bar and sound start after this
	HOLD_TIME = 0.52,
	SLOP = 28, -- a press holds while the finger stays this close to the button
	HYSTERESIS = 10, -- moving this far cancels a hold, or starts a drag
	SHAKE_TIME = 0.38, -- a refusal's shake
	HINT_TIME = 0.45, -- a tap on a hold-to-confirm button fills it a third of the way and drains it, over this long
	CONFIRM_SHADE = 0.55, -- the confirm's dimmed screen, over the window behind it (BackgroundTransparency)
	CONFIRM_GUARD = 0.15, -- a confirm's buttons take no tap this soon after it appears (the tap that opened it)
	-- Small targets take presses this far past their edges, in layout pixels across and down (an invisible button over
	-- them), towards Apple's 44 pt and Android's 48 dp even at a phone's smallest scale (0.85): a window's tabs, 23 px
	-- pills, reach 49 px, most of the header's height; its X, 34 px, reaches 52; a card's and the confirm's buttons,
	-- 28 px tall, 48.
	TAB_PAD = Vector2.new(2, 13),
	CLOSE_PAD = Vector2.new(9, 9),
	-- The shift lock button, 52 px on a phone, reaches 4 px past its edge all round: 51 px at a phone's smallest scale.
	SHIFT_LOCK_PAD = Vector2.new(4, 4),
	-- how far past the quest list's header its press reaches, across and down: out to the panel's edge and a little
	-- beyond (the user, 2026-11-14: "Make the touchbox for quests slightly bigger")
	QUESTS_PAD_TAP = Vector2.new(10, 8),
	-- Its icon, Roblox's own shift lock switch (a padlock in a ring), which every Roblox client carries: nothing is
	-- uploaded. It's white, and lit in the HUD's aqua while shift lock is on.
	SHIFT_LOCK_ICON = "rbxasset://textures/ui/mouseLock_off@2x.png",
	ACTION_PAD = Vector2.new(3, 10),
	-- A window's contents rise this far into place as they change (another window's, another tab's) over this long.
	BODY_RISE = 10,
	BODY_RISE_TIME = 0.22,
	SCRIM_TIME = 0.2, -- the dimmed screen behind a window fades in and out
	SWITCH_TIME = 0.18, -- a settings switch's knob slides across, and what it does follows

	-- Motion (ui.md, Motion): Apple's response (s) and damping. A window opened by a tap settles with barely an
	-- overshoot (1%), as Apple (start at 1, 0.8 only for a gesture with momentum) and Material 3 (0.8 for something
	-- covering part of the screen) ask; it was 0.42 s at 0.72, a 4% bounce, until 2026-11-12.
	OPEN = { response = 0.34, damping = 0.82 },
	CLOSE = { response = 0.3, damping = 1 },
	BACK = { response = 0.38, damping = 1 },
	BACK_FAST = { response = 0.38, damping = 0.72 },
	FAST_FLICK = 250, -- px a second above which a window springs back with a little bounce
	FLING_SHARE = 0.45, -- a flick that would coast past this share of the window's height throws it away
	RUBBER = 60, -- px: pushed up past its place, a window moves at most this far

	VALUE_HZ = 12, -- HUD values (ui.md, Engine and budgets)
	-- Roblox's own top-bar buttons, measured in Studio (2026-11-07): 44 px tall, their bottoms 2 px above the top bar's
	-- (GuiService.TopbarInset), 8 px apart. The HUD's top row takes the same top, bottom and gap.
	ROBLOX_BUTTON = 44,
	ROBLOX_BOTTOM = 2,
	ROBLOX_GAP = 8,
	METER_HZ = 4, -- the depth meter's roster and sizes (depths are read every frame)
	FACE_RATE = 10, -- the depth meter's faces glide to their places at this rate a second
	-- The swap between the depth meter and the player board (Tab, or a tap on the bar): the board slides open out of
	-- the bar on this spring like a drawer, its rows riding its left edge, while each face drops into its row, the
	-- first row's first and the last one SWAP_STAGGER of the way later.
	SWAP = { response = 0.5, damping = 0.86 },
	SWAP_STAGGER = 0.3,
	-- The open board at rest: the depth meter asks the layout where each face's row is only for MOVED_HOLD seconds after
	-- anything moved the rows (the swap, a scroll, a row come, gone or changed places, the screen: the layout settles a
	-- frame or two behind what moves it), and every SLOTS_EVERY seconds besides, in case something else did.
	MOVED_HOLD = 0.25,
	SLOTS_EVERY = 0.5,
	-- Whether a player is your friend is asked of Roblox as they're first seen (a web call), and again as their card
	-- opens once the answer is FRIEND_EVERY seconds old.
	FRIEND_EVERY = 20,
	-- Roblox's chat opens in the top left. While it's open the menu rail and quest list move down under it, CHAT_GAP
	-- layout pixels clear, on this spring; where the rail wouldn't fit under it (or on a touch screen, whose bottom left
	-- is the thumbstick's) they slide out to the left instead, and where it reaches the depth under the compass (a
	-- narrow window) the depth moves right, CHAT_GAP clear of it. Chat is asked where it is at VALUE_HZ.
	CHAT_GAP = 8,
	CHAT_MOVE = { response = 0.45, damping = 0.86 },
	-- While chat is shut and nothing of the HUD is moving for it, only every CHAT_IDLE-th tick of VALUE_HZ asks where
	-- it is: 4 times a second. Open, or with the HUD on its way, every tick does.
	CHAT_IDLE = 3,
	-- The open water between the HUD's parts (Hud.area: the prey marker's arrow, the admin panel and the spawner ask for
	-- it) is kept for this many seconds, and worked out afresh at once after anything the HUD itself moves.
	AREA_KEEP = 0.2,
	WATER_RATE = 3.2, -- the ring's water eases to its level at this rate a second
	-- What moves slowly all the time isn't drawn more often than it shows, however fast the screen is: the ring's water
	-- (a slow swell 60 pixels wide) at most once every so many seconds, which the client's quality level says
	-- (Quality's hudEvery: 0.019 at the top, 0.058 at the bottom), and the depth meter's depths are read and its faces
	-- laid out once every DEPTH_EVERY (they glide between, and a face that's where it belongs isn't touched). Each write
	-- to a GuiObject has Roblox lay it out and draw it again, on phones that have little to spare. The gaps sit between
	-- whole numbers of frames at 30, 60, 90, 120 and 144 frames a second, never on one, so the frames skipped don't
	-- waver: DEPTH_EVERY is every other frame at 30 and every fourth at 60. The compass turns with the camera, so it's
	-- drawn every frame the camera turns.
	DEPTH_EVERY = 0.06,
	-- The prey marker (ui.md, The prey marker): four corner brackets round the nearest thing your shark eats whole, an
	-- arrow at the screen's edge while it's out of view. Screen pixels, not the HUD's layout pixels: it isn't under the
	-- HUD's UIScale.
	MARKER = {
		RANGE_LENGTHS = 25, -- it looks this many of your lengths from your mouth...
		RANGE_LEAST = 60, -- ...but never less than this many studs, nor more than RANGE_MOST
		RANGE_MOST = 250,
		SWITCH = 0.25, -- a new nearest takes over once it's this share nearer than the one held
		RING_PAD = 5, -- the brackets' box sits this far outside the fish's drawn size...
		RING_LEAST = 18, -- ...and is never smaller across than this, nor bigger than RING_MOST
		RING_MOST = 90,
		-- the box is drawn in whole pixels, and keeps its size until the true one is this far from it (PreyPick.whole)
		RING_SLACK = 0.75,
		RING_THICK = 2, -- each bracket's bars, with SHADE_THICK of dark edge
		CORNER = 0.3, -- each bar's length, a share of the box's side
		POP_TIME = 0.22, -- a new one pops in: from POP_GROW bigger, easing out
		POP_GROW = 0.5,
		SCREEN_MARGIN = 4, -- nearer the screen's edge than this, it's out of view: the arrow shows instead
		EDGE_INSET = 18, -- the arrow stays this far inside the open water between the HUD's parts
		ARROW_BAR = 16, -- the chevron's two bars: long, thick, and how far each leans
		ARROW_THICK = 4,
		ARROW_ANGLE = 40,
		COLOUR = Color3.fromRGB(69, 240, 255), -- the HUD's aqua (Theme.C.aqua)
		TRANSPARENCY = 0,
		SHADE = Color3.fromRGB(8, 24, 40),
		SHADE_TRANSPARENCY = 0.15,
		SHADE_THICK = 1.5, -- the dark edge round every bar, so aqua reads on bright aqua water
	},
	BOUNCE = { 1, 1.08, 0.97, 1 }, -- the ring's scale through an eat's bounce (the mockup's shark: 300 ms)
	BOUNCE_TIME = 0.3,
	-- A window as a deep-ocean menu (ui.md, Real things; Theme.ocean): BUBBLES real bubbles rising behind its contents,
	-- SIZE px across (in the window's own pixels), the smallest taking the slower end of RISE seconds from its bottom to
	-- its top, changing shape at FPS frames a second, BUBBLE see-through; RAYS shafts of sun from the surface, RAY
	-- see-through at their brightest; the surface's glow SURFACE see-through; SNOW specks sinking.
	OCEAN = {
		BUBBLES = 9,
		SIZE = { 16, 44 },
		RISE = { 8, 16 },
		FPS = 5,
		BUBBLE = 0,
		RAYS = 4,
		RAY = 0.72,
		SURFACE = 0.7,
		SNOW = 6,
	},
	-- Touch buttons in the style of Roblox's own jump button (ui.md, Touch buttons; Hud.luau), measured from Studio's
	-- JumpButtonRegular and JumpButtonPressed: a disc of black DISC see-through, a white ring RING see-through,
	-- RING_WIDTH of the button wide and RING_INSET in from its edge, the icon white ICON see-through (Roblox's arrow is
	-- 0.6; a little brighter here, to read at a glance); pressed or on, a white disc PRESSED_DISC see-through with the
	-- ring and icon black PRESSED_INK see-through. The boost meter is an arc METER_WIDTH wide over the ring, white METER
	-- see-through (black while boosting), LOW under a quarter left. The boost meter was a ring of burning lava until
	-- 2026-11-14.
	TOUCH_BUTTON = {
		DISC = 0.5,
		RING = 0.6,
		RING_WIDTH = 0.03,
		RING_INSET = 0.035,
		ICON = 0.35,
		PRESSED_DISC = 0.6,
		PRESSED_INK = 0.5,
		METER = 0.05,
		METER_WIDTH = 0.055,
		LOW = Color3.fromRGB(255, 96, 72),
	},
	WAVE = { -- the ring's waves, in the ring's 100-unit box (ui.md, Size ring)
		AMP = 1.2, -- height of the wave at rest
		AMP_REDUCED = 0.6, -- with reduce motion
		AMP_MAX = 7, -- sloshes add to it up to this
		AMP_RATE = 1.6, -- it settles back at this rate a second
		TILT = 7, -- a full turn lifts the water's edge this much
		TILT_RATE = 4,
		HURT_TIME = 0.8, -- seconds the water stays coral after a bite
		-- Where the water counts as at rest, in a quiet HUD (ui.md, A quiet HUD: the quality level's hudAmbient off),
		-- and isn't painted: its height within REST_AMP of where it settles (it lands on it, as its lean does), a lean
		-- the camera's turn asks for under REST_LEAN (a turn under 4.5 degrees a second: a third of a pixel at the
		-- ring's edge), its level within REST_LEVEL of the last painted (a share of the ring: a tenth of a pixel on a
		-- phone's), and its level landing on where it's going once it's within REST_SHOWN of it: anything smaller than
		-- a hit (EatConfig.RING_HIT), so a step of hunger's drain (0.004, twice a second for any grown shark) lands in
		-- one paint. At a ten-thousandth, as it first was, each such step was eased over five paints and a hungry
		-- shark's quiet HUD was repainted ten times a second (found by review).
		REST_AMP = 0.01,
		REST_LEAN = 0.35,
		REST_LEVEL = 0.002,
		REST_SHOWN = 0.02,
	},
	ALERT_TIME = 2.2,
	ALERT_GAP = 0.26,
	ALERT_LEAST = 0.6, -- a more urgent alert cuts short one showing once it has been up this long
	COIN_STEP = 2, -- semitones each coin's tink climbs over the last as cash rolls up

	MAX_DEPTH = 320, -- metres at the bottom of the depth meter
	METRES_PER_STUD = 0.28,
	DEPTH_TICKS = { 0, 10, 25, 50, 100, 200, 300 },
	BIOMES = { -- stand-in bands by depth until the map's biomes reach the client (ui.md, Depth meter)
		{ name = "The Lagoon", to = 7, colour = Color3.fromRGB(111, 245, 230) },
		{ name = "Rainbow Reef", to = 23, colour = Color3.fromRGB(255, 143, 184) },
		{ name = "Kelpwood", to = 45, colour = Color3.fromRGB(102, 234, 111) },
		{ name = "North Drop", to = 200, colour = Color3.fromRGB(74, 130, 255) },
		{ name = "The Abyss", to = 320, colour = Color3.fromRGB(138, 92, 255) },
	},
}
