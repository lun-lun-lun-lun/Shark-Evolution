--!strict
-- Spec: wiki/systems/water.md
-- The proposed values from the page's Constants table.

local WaterConfig = {
	SEA_LEVEL_Y = 0,
	SURFACE_MAX_OFFSET = 10,
	SWELL_MAX_AMPLITUDE = 9,

	-- The surface: one skinned PATCH_SIZE patch with bones BONE_SPACING apart, stepping with the
	-- camera in whole FLIPBOOK_STUDS, framed by plain parts out to WATER_EXTENT from it. The patch
	-- must reach past SWELL_ZERO_RADIUS from a camera up to half a step off its centre.
	PATCH_SIZE = 384,
	BONE_SPACING = 32,
	WATER_EXTENT = 1344,
	-- The ripples are a loop of FLIPBOOK_FRAMES normal-map frames that repeat every FLIPBOOK_STUDS,
	-- played at FLIPBOOK_HZ per water tier (0, 1, 2), so the loop takes 2 seconds as Terrain
	-- water's does. Tops and undersides use the two FLIPBOOK_*_MATERIAL materials; nothing else in
	-- the game may use them.
	FLIPBOOK_FRAMES = 32,
	FLIPBOOK_HZ = { 16, 16, 16 },
	FLIPBOOK_STUDS = 32,
	FLIPBOOK_TOP_MATERIAL = Enum.Material.Salt,
	FLIPBOOK_UNDER_MATERIAL = Enum.Material.Pebble,
	FLIPBOOK_TOP_PREFIX = "WaterTop",
	FLIPBOOK_UNDER_PREFIX = "WaterUnder",

	-- The sea paint: one big soft image laid over the ripples on the top's parts, so the sea isn't the same everywhere
	-- (tools/make_sea_paint.py says what's in it). It tiles every PAINT_STUDS, a whole number of the first wave's lengths,
	-- and travels with that wave, so its pale bands stay on the crests. Moved PAINT_HZ times a second, and only drawn from
	-- water tier PAINT_MIN_TIER up, as it costs a second pass over the patch.
	PAINT_TEXTURE = "rbxassetid://97728708582929",
	PAINT_STUDS = 2048,
	PAINT_HZ = 20,
	PAINT_MIN_TIER = 1,

	-- See-through like Terrain water, from above and from below (the user, 2026-11-03: "Sea not
	-- seethru from below or above"). Sheets under the surface stand in for Terrain water's fade
	-- with depth and show only while the camera is above water: one at each of DEPTH_SHEET_DEPTHS
	-- studs down, with DEPTH_SHEET_TRANSPARENCY, so things fade as they go deeper; the deepest is
	-- opaque, so nothing below it shows as if through air. Until 2026-11-03 one opaque sheet at
	-- 28 studs hid everything deeper, sharks included, and the underside was opaque: a see-through
	-- underside is sorted after everything see-through beneath it, so it dims the sun rays near
	-- the surface (Studio, 2026-10-31). Each sheet's top sits halfway between the map's terraces:
	-- level with one, as 48 and 160 were, the two z-fight (the terraces step every 8 studs round
	-- the first and every 16 round the second, wiki/systems/map.md).
	-- How see-through the sea is, the tiles and the patch alike: 0.2 since the night of 2026-11-12 (the user: "default
	-- 20% sea transparency"), 0.5 that day before it ("Make the sea 50% transparent (let me change it on a slider"),
	-- 0.6 until then for the swell patch, and the tile seas opaque. A player's SeaTransparency attribute, which the
	-- HUD's settings slider sets, takes its place (Surface, OceanTiles.setTransparency). The patch's underside's
	-- opacity is its top's times UNDERSIDE_OPACITY: 0.88 at 0.2.
	SURFACE_TRANSPARENCY = 0.2,
	UNDERSIDE_OPACITY = 1.1,
	-- How see-through whitecaps are over the water, 0 to 1: their foam's opacity is its own times one less this. At 1
	-- there are none. A player's WhitecapTransparency attribute (the settings' other slider) takes its place.
	WHITECAP_TRANSPARENCY = 0,
	-- See-through things draw in the order of their centres' depth along the view, so a sun ray drawn before the
	-- underside comes out at under half strength and foam drawn before the top comes out milky under its ripples. So
	-- that they draw after it, whichever way the camera turns: the patch's centre stays PATCH_LEAD studs ahead along
	-- whichever axis the camera most faces, so it's further along the view than the rays and near foam, and under
	-- water the frame, whose centres swing past the view's side, is opaque in FRAME_UNDER_COLOUR, which matches the
	-- patch's edge where the two meet.
	PATCH_LEAD = 128,
	FRAME_UNDER_COLOUR = Color3.fromRGB(108, 155, 196),
	DEPTH_SHEET_DEPTHS = { 52, 168 },
	DEPTH_SHEET_TRANSPARENCY = { 0.55, 0 },
	DEPTH_SHEET_COLOUR = Color3.fromRGB(22, 84, 156),
	-- The top's colour map darkens the part colour by 0.8–1 (0.83 on average) to draw the ripples
	-- where the lowest graphics level drops the normal map, so TOP_COLOUR is that much brighter
	-- than the water should look. A downward face gets only ambient light, so the underside's
	-- brightness comes mostly from glow.
	TOP_COLOUR = Color3.fromRGB(67, 154, 248),
	TOP_GLOW = 0,
	TOP_GLOW_TINT = Color3.fromRGB(120, 180, 230),
	UNDERSIDE_COLOUR = Color3.fromRGB(60, 120, 180),
	UNDERSIDE_GLOW = 0.25,
	UNDERSIDE_GLOW_TINT = Color3.fromRGB(120, 180, 225),

	SWELL_FULL_RADIUS = 56,
	SWELL_ZERO_RADIUS = 168,
	-- The fog distance: deeper than this below sea level, nobody can see the surface.
	HIDE_DEPTH = 160,

	-- Swell waves, one entry per wave, all at least 4 × BONE_SPACING long so the bones can draw
	-- them. The speeds are slower than deep-water physics on purpose: a heavy swell. Steepness
	-- (amplitude × wave number × the Gerstner Q) shifts the surface sideways towards each crest, so
	-- crests come out peaked and troughs wide; the steepnesses add up to under 1, so the surface
	-- never folds over itself.
	WAVE_AMPLITUDE = { 4.5, 2.2, 1.2, 1 },
	WAVE_LENGTH = { 256, 176, 128, 144 },
	WAVE_SPEED = { 14, 11, 9, 10 },
	WAVE_DIR_X = { 1, 0.8, 0.5, -0.3 },
	WAVE_DIR_Z = { 0, 0.6, -0.866, 0.954 },
	WAVE_PHASE = { 0, 2.1, 4.2, 1.3 },
	WAVE_STEEPNESS = { 0.35, 0.25, 0.15, 0.12 },
	-- Near land that stands above the sea (MapData.COASTS' shores) the swell eases down to CALM_FLOOR of itself over the last
	-- CALM_REACH studs, read from a grid with a point every CALM_CELL studs (Swell.setCoasts): water stills towards a shore.
	CALM_REACH = 200,
	CALM_FLOOR = 0.12,
	CALM_CELL = 32,
	-- Rogue waves (Rogue.luau): each ROGUE_CELL-stud square of the sea gets one with a chance of ROGUE_CHANCE in
	-- each ROGUE_PERIOD-second slot of server time; 0 turns them off. One stands up to ROGUE_AMPLITUDE above the
	-- swell, ROGUE_LENGTH long (at least 4 × BONE_SPACING, so the bones can draw it), its crests running at
	-- ROGUE_SPEED and its group at half that, slower than deep water as the swell is. It builds and dies over
	-- ROGUE_GROWTH seconds either side of its peak, its group is ROGUE_ALONG wavelengths long and ROGUE_ACROSS wide
	-- (1/e widths), it heads within ROGUE_TURN degrees of the first swell wave, and ROGUE_STEEPNESS peaks its crest.
	-- At these values one at least 5 studs tall reaches a given spot about every 3 minutes (the user: "turn on").
	ROGUE_CHANCE = 0.6,
	ROGUE_PERIOD = 60,
	ROGUE_CELL = 512,
	ROGUE_AMPLITUDE = 10,
	ROGUE_LENGTH = 224,
	ROGUE_SPEED = 16,
	ROGUE_GROWTH = 8,
	ROGUE_ALONG = 1,
	ROGUE_ACROSS = 1.2,
	ROGUE_TURN = 40,
	ROGUE_STEEPNESS = 0.3,
	-- The drawn surface fades rogue waves out from ROGUE_FULL_RADIUS to ROGUE_ZERO_RADIUS round the water's centre,
	-- further than the swell, so one shows rising from further off. ROGUE_ZERO_RADIUS stays inside the patch's
	-- edge from a centre half a step off its middle (PATCH_SIZE / 2 − FLIPBOOK_STUDS / 2).
	ROGUE_FULL_RADIUS = 112,
	ROGUE_ZERO_RADIUS = 176,
	-- Flowing water (Flow.luau): gravity in studs/s² (Roblox's default), the share of an outflow left after a second
	-- of friction, the deepest and shallowest a pipe between cells counts as (so waves run at up to
	-- √(FLOW_GRAVITY × FLOW_PIPE_DEPTH), about 28 studs a second, and thin films still creep), and how fast
	-- water left on land soaks away, in studs a second.
	FLOW_GRAVITY = 196.2,
	FLOW_FRICTION = 0.7,
	FLOW_PIPE_DEPTH = 4,
	FLOW_PIPE_MIN = 0.05,
	FLOW_SEEP = 0.05,
	-- Thrown water (Droplets.luau): a pool of DROPLET_POOL blobs; a full-strength splash of the reference size throws
	-- DROPLET_COUNT of them, at DROPLET_UP studs a second (the range), DROPLET_SIZE studs across, stretched
	-- DROPLET_STRETCH times along their flight, falling at DROPLET_GRAVITY (as the droplet particles do) for at most
	-- DROPLET_LIFE seconds.
	DROPLET_POOL = 64,
	DROPLET_COUNT = 14,
	DROPLET_UP = { 24, 52 },
	DROPLET_SIZE = { 0.45, 1.1 },
	DROPLET_STRETCH = 1.6,
	DROPLET_GRAVITY = 90,
	DROPLET_LIFE = 4,
	DROPLET_COLOUR = Color3.fromRGB(190, 226, 250),
	-- A droplet this near the camera is let go: flying at it, one filled the screen as a white oval (the developer's
	-- recording, 2026-11-24).
	DROPLET_NEAR = 7,
	-- A splash's mass (Droplets.luau, since 2026-11-24): solid shapes, opaque and lit like the world, where it was
	-- an upright card of spray that a camera looking down saw as a flat fan standing on the water. A crown, an open
	-- cup with a fingered rim, round a bulge of water, and a jet from the hole of a clean dive; each made by code
	-- (nothing uploaded), grown and sunk by its size and place, and gone when it has sunk. SHAPE_CROWNS, SHAPE_DOMES
	-- and SHAPE_COLUMNS are the pools; SHAPE_TIME is how long a splash of the reference size stands, in seconds,
	-- which goes by the square root of its size, as the time a real splash's hole takes to close does; nothing
	-- further than SHAPE_RANGE studs from the camera is given any, and the pool is destroyed once no splash has
	-- used it for SHAPE_IDLE seconds. A crown and a jet are SHAPE_LOW_COLOUR, the sea's own, where they leave the
	-- water and SHAPE_COLOUR where they're thrown highest, by their vertices; SHAPE_DOME_COLOUR is the bulge's.
	SHAPE_CROWNS = 8,
	SHAPE_DOMES = 6,
	SHAPE_COLUMNS = 4,
	SHAPE_TIME = 0.75,
	SHAPE_RANGE = 400,
	SHAPE_IDLE = 120,
	SHAPE_LOW_COLOUR = Color3.fromRGB(64, 146, 232),
	SHAPE_COLOUR = Color3.fromRGB(236, 248, 253),
	SHAPE_DOME_COLOUR = Color3.fromRGB(120, 190, 242),
	-- The upright sheets of spray are only for a camera low over the water: none where it looks down at the splash
	-- more steeply than this (the sine of the angle: 0.42 is 25 degrees), where they are flat fans.
	SHEET_PITCH = 0.42,
	-- A splash's foam on the tile sea is a mark in the water (OceanTiles.mark) where the sea can lay one: its
	-- radius in studs at the reference size, least to most by the splash's strength, how long it lasts in seconds
	-- the same way, and how long it takes to spread; sizes go by the splash's size and times by its square root.
	SPLASH_MARK_RADIUS = { 3.2, 8.7 },
	SPLASH_MARK_LIFE = { 3.5, 6 },
	SPLASH_MARK_SPREAD = 0.4,
	-- Whitecaps: WHITECAP_HZ random points a second, spread evenly over the sea from WHITECAP_NEAR to
	-- WHITECAP_RADIUS ahead of a camera above water, each break with a chance of WHITECAP_CHANCE × b²,
	-- where b runs from 0 at the height WHITECAP_CREST of the way up the swell (0 a deep trough, 1 a
	-- crest 0.6 of the summed amplitudes high, by the sea's own height, Swell.height) to 1 on that crest.
	-- Only breaking near the top left the sea round the camera bare while the one big crest in view was
	-- far off (Studio, 2026-11-05). For WHITECAP_SURFACING seconds after coming up, points come
	-- WHITECAP_SURFACING_RATE times as fast, so the sea has foam on it at once.
	WHITECAP_CHANCE = 0.14,
	WHITECAP_CREST = 0.3,
	WHITECAP_HZ = 40,
	WHITECAP_NEAR = 25,
	WHITECAP_RADIUS = 200,
	-- Whitecaps come in groups, as real breaking does: the chance swells along the wind, WHITECAP_GROUP_LENGTH studs
	-- from one surge to the next, each passing a spot about once a minute at half the first wave's speed, and falls to
	-- WHITECAP_GROUP_FLOOR of its average between them. It's a pure function of position and time, so it costs no network.
	WHITECAP_GROUP_LENGTH = 420,
	WHITECAP_GROUP_FLOOR = 0.3,
	WHITECAP_SURFACING = 1.5,
	WHITECAP_SURFACING_RATE = 4,
	-- A far whitecap needs fewer patches: WHITECAP_PATCHES[n] out to WHITECAP_PATCH_RANGE[n] studs, and
	-- the last beyond them, about half as many over the sea as a fixed 5.
	WHITECAP_PATCHES = { 4, 3, 2 },
	WHITECAP_PATCH_RANGE = { 70, 130 },
	-- Whether a crest's foam is laid as patches on the FFT tile sea too. Off since 2026-11-24: there the crests' foam
	-- is the tiles' own (each vertex's foam whitens it and shows the lace layer), which bends with the waves, and a
	-- patch is a flat board up to 47 studs long on the plane that best fits the water under it. On the tile sea's
	-- short, steep waves that plane swung through 20 degrees, about 30 degrees a second (Studio, that day), which
	-- the developer saw as "flat wave particles I can see turning weirdly". The swell patch keeps them. In Studio,
	-- Workspace's DevWhitecapPatches says instead, to compare.
	WHITECAP_ON_TILES = false,

	-- Foam that rides the swell (whitecaps and splashes): FOAM_ANCHORS anchors at water tiers 0, 1
	-- and 2, each laying a few patches FOAM_LIFT over the drawn surface that drift downwind at
	-- FOAM_DRIFT studs a second, at tier 2 over a turquoise glow FOAM_GLOW_DEPTH under the surface.
	-- FOAM_ZOFFSET draws the patches in front of the half see-through surface they lie on.
	FOAM_ANCHORS = { 8, 24, 36 },
	FOAM_LIFT = 0.3,
	FOAM_DRIFT = 0.6,
	-- A breaking crest's foam spills along it over FOAM_SPILL_TIME seconds, patch by patch, and rides the crest at
	-- the first wave's speed, easing off with a time constant of FOAM_CARRY_TIME so the crest moves on and leaves it
	-- behind. Anchors further than FOAM_CARRY_RANGE from the water's centre ride it in steps, where steps can't be seen.
	FOAM_SPILL_TIME = 0.9,
	FOAM_CARRY_TIME = 1.3,
	FOAM_CARRY_RANGE = 120,
	-- How the sun lights foam: at full light its texture's shading clipped to flat white (Studio, 2026-11-05).
	FOAM_LIGHT = 0.55,
	FOAM_EMISSION = 0.05,
	FOAM_GLOW_DEPTH = 1.2,
	FOAM_ZOFFSET = 2,
	-- A little under white, so sunlit foam keeps its shading instead of clipping to flat white.
	FOAM_COLOUR = Color3.fromRGB(236, 244, 247),
	FOAM_GLOW_COLOUR = Color3.fromRGB(95, 215, 205),
	-- Foam where the water meets something: a swash line SHORE_WIDTH studs wide around an island's
	-- waterline in SHORE_SEGMENTS flat Beams, its lace repeating every SHORE_TILE studs, and a ring
	-- around each sea stack and post. Drawn while the camera is above water within SHORE_RANGE.
	-- A crest more than SURF_HEIGHT over sea level reaching the shore breaks into surf, at most
	-- SURF_RATE foam patches a second per island.
	SHORE_SEGMENTS = 24,
	SHORE_WIDTH = 16,
	SHORE_TILE = 24,
	SHORE_RANGE = 320,
	SURF_HEIGHT = 2,
	SURF_RATE = 1.2,
	-- Foam along a real coast (Foam.luau, from MapData.COASTS): COAST_POOL strips follow the nearest stretches within
	-- SHORE_RANGE, fading out over the last COAST_FADE studs, while the camera is less than COAST_DEPTH under water. A swash
	-- line, SHORE_WIDTH wide, runs up and down the beach with the swell by at most COAST_RUN_UP studs. A reef's line is
	-- COAST_REEF_WIDTH wide where it faces the waves, and fresh while the surface over it is COAST_REEF_FRESH over sea level.
	-- The foam's pattern drifts along the strips at COAST_DRIFT.
	COAST_POOL = 40,
	COAST_FADE = 90,
	COAST_DEPTH = 60,
	COAST_RUN_UP = 10,
	COAST_REEF_WIDTH = 30,
	COAST_REEF_FRESH = 0.3,
	COAST_DRIFT = 0.03,

	CROSSING_HYSTERESIS = 0.5,
	SPLASH_MIN_SPEED = 8,
	SPLASH_FULL_SPEED = 60,
	SPLASH_COOLDOWN = 0.3,
	SPLASH_POOL = 12,
	SPLASH_CHECK_HZ = 30,
	-- Probes along the body (snout, middle, tail), as fractions of half the body length. A long
	-- shark re-entering throws a run of splashes; the probes share one splash's particle budget.
	SPLASH_PROBES = { 0.8, 0, -0.8 },
	-- Splashes by body. A splash is sized by the shark's weight, as the length of a typical shark that
	-- heavy: its Volume attribute (studs³), or SPLASH_BULK × length³ without one, over
	-- SPLASH_REFERENCE_LENGTH, the size of the stand-ins the splash was tuned on. Big sharks move
	-- √(length) faster (shark-movement's speeds), so a splash's speeds and times grow by the square
	-- root of that ratio and its sizes by the ratio, under the same gravity, and its strength is read
	-- against speeds scaled the same way.
	SPLASH_REFERENCE_LENGTH = 10,
	SPLASH_BULK = 0.014,
	-- How the body meets the water: the sine of the angle between its length and its path. Below
	-- SPLASH_CLEAN_SLAP it slides in through one hole, a clean dive; from SPLASH_FLOP_SLAP it slaps
	-- down broadside, a belly flop. A probe that follows a clean entry in within SPLASH_HOLE body
	-- lengths of its hole and SPLASH_ENTRY_TIME seconds goes in through it, trailing bubbles; when
	-- the tail has gone in, a jet of water shoots up from the hole SPLASH_JET_DELAY seconds later
	-- (both times × the square root of the size ratio).
	SPLASH_CLEAN_SLAP = 0.3,
	SPLASH_FLOP_SLAP = 0.85,
	SPLASH_HOLE = 0.3,
	SPLASH_ENTRY_TIME = 1.2,
	SPLASH_JET_DELAY = 0.3,
	SPLASH_JETS = 4,
	-- Wakes, for a shark whose middle is within WAKE_DEPTH of the surface: half a body length, so a
	-- shark held SKIM_DEPTH (0.3) body lengths under the swell leaves one. From WAKE_MIN_SPEED a fin
	-- leaves a V of ridges that opens to WAKE_V_HALF_WIDTH; from WAKE_FOAM_SPEED (between swimming
	-- and boosting) the wake turns white, with a foam strip, foam patches every WAKE_FOAM_SPACING
	-- studs and spray off the bow. All at the reference size: depths grow with the shark's length,
	-- widths and spacings with its weight as a length, speeds with the square root of its length, as
	-- splashes do.
	WAKE_DEPTH = 5,
	WAKE_MIN_SPEED = 6,
	WAKE_V_HALF_WIDTH = 9,
	WAKE_V_LIFETIME = 1.6,
	WAKE_FOAM_SPEED = 40,
	WAKE_FOAM_HALF_WIDTH = 2.4,
	WAKE_FOAM_SPACING = 3,
	-- On the tile sea a fast swimmer's foam is a ribbon in the water (OceanTiles.wake, since 2026-11-24) where the
	-- sea can draw one: WAKE_RIBBON_WIDTH times the foam strip's half width either side of its path (its foam is
	-- whole over the middle 45% of that and fades to nothing at its edges), a station left
	-- every WAKE_FOAM_SPACING (4 studs at the least), each lasting WAKE_RIBBON_LIFE seconds (times the wake's linger, as its other parts).
	WAKE_RIBBON_WIDTH = 2.4,
	WAKE_RIBBON_LIFE = 3,
	-- Underwater, a shark faster than BUBBLE_TRAIL_SPEED trails bubbles.
	BUBBLE_TRAIL_SPEED = 25,

	-- Seen from below, the sky squeezes into a bright window of radius depth × tan(48.6°).
	SNELL_WINDOW_FACTOR = 1.13,
	SNELL_WINDOW_MIN_DEPTH = 12,
	SNELL_WINDOW_MAX_RADIUS = 150,

	-- Sun rays (UnderwaterFx.luau): a jittered RAY_GRID × RAY_GRID grid of them over a square RAY_SPAN studs either side
	-- of the camera, RAY_SLICES frames to update them all. A ray's strength at full is RAY_BRIGHTNESS. It fades out with
	-- distance from the camera between RAY_FADE_START and RAY_FADE_END, gone before it wraps at RAY_SPAN, and near the
	-- camera from RAY_CLEAR + RAY_CLEAR_FADE down to RAY_CLEAR studs clear of its edge, both eased at the ends. However
	-- fast the camera moves, a ray takes at least RAY_FADE_TIME seconds to go from nothing to full.
	RAY_GRID = 7,
	RAY_SPAN = 106,
	RAY_SLICES = 5,
	RAY_BRIGHTNESS = 1.3,
	RAY_FADE_START = 26,
	RAY_FADE_END = 100,
	RAY_CLEAR = 3,
	RAY_CLEAR_FADE = 20,
	RAY_FADE_TIME = 1.2,
	-- Ambient bubbles (UnderwaterFx.luau): an emitter in a box of BUBBLE_BOX around the camera, emitting BUBBLE_BATCH at a
	-- time. Standing still it lets out BUBBLE_REST_RATE a second, each lasting BUBBLE_REST_LIFE seconds; a camera faster
	-- than BUBBLE_SWIM_SPEED leaves bubbles behind within a second, so they come BUBBLE_SWIM_RATE a second for
	-- BUBBLE_SWIM_LIFE seconds, about 48 alive either way. The box sits ahead of a moving camera by BUBBLE_LEAD_TIME
	-- seconds of travel, at most BUBBLE_LEAD_MAX studs, so the water it swims into already has bubbles. A camera that
	-- jumps more than BUBBLE_JUMP studs in a frame, or goes under, gets BUBBLE_FILL at once. The box's top stays
	-- BUBBLE_CEILING under sea level: more than the fastest bubble rises in the longest life (2.2 studs a second × 3.5 s).
	BUBBLE_BOX = Vector3.new(44, 24, 44),
	BUBBLE_BATCH = 3,
	BUBBLE_REST_RATE = 16,
	BUBBLE_REST_LIFE = { 2.5, 3.5 },
	BUBBLE_SWIM_RATE = 32,
	BUBBLE_SWIM_LIFE = { 1.2, 1.8 },
	BUBBLE_SWIM_SPEED = 12,
	BUBBLE_LEAD_TIME = 0.7,
	BUBBLE_LEAD_MAX = 22,
	BUBBLE_JUMP = 30,
	BUBBLE_FILL = 30,
	BUBBLE_CEILING = 9,
	-- Each ambient bubble comes from one of BUBBLE_BANDS, an emitter each, picked by its share (2026-11-14, the user:
	-- "make the ambient bubbles able to be different sizes", "make the bubbles rise at different speeds, just vary
	-- more in general", then "Make the possible max size of the ambient bubbles 4x bigger"). A band's `size` is studs
	-- across as a bubble appears, at 30% of its life and at its end, each give or take `vary` of itself; `rise` is how
	-- fast it rises, studs a second (the bigger, the faster); `life` its share of the lives above; `wobble` how far it's
	-- squeezed; `fps` how fast it changes shape. The biggest reach 3 studs, 4 times the 0.76 they topped out at before.
	-- A band's fastest rise over its longest life, and half its width, stay under BUBBLE_CEILING, so none reaches the
	-- air. Nothing on an emitter changes between bubbles: its size is every one of its bubbles' size at once.
	BUBBLE_BANDS = {
		{
			share = 0.5,
			size = { 0.2, 0.3, 0.36 },
			vary = 0.35,
			rise = { 0.9, 1.6 },
			life = 1,
			wobble = 0.16,
			fps = { 1, 3 },
		},
		{
			share = 0.3,
			size = { 0.3, 0.45, 0.55 },
			vary = 0.35,
			rise = { 1.3, 2 },
			life = 1,
			wobble = 0.22,
			fps = { 2, 5 },
		},
		{
			share = 0.15,
			size = { 0.5, 0.8, 0.95 },
			vary = 0.3,
			rise = { 1.6, 2.2 },
			life = 0.95,
			wobble = 0.26,
			fps = { 3, 7 },
		},
		{
			share = 0.05,
			size = { 1, 1.8, 2.25 },
			vary = 0.35,
			rise = { 1.9, 2.3 },
			life = 0.9,
			wobble = 0.3,
			fps = { 3, 8 },
		},
	},
	-- The ambient bubbles' flipbook: sixty-four frames of a lumpy bubble changing shape, 8 x 8, the swim effects' own
	-- (art/fx/bubble_flip.png, uploaded 2026-11-14 at the developer's word). Each bubble starts at a frame of its own.
	BUBBLE_FLIP = "rbxassetid://83836041024716",

	-- Heave: a splash moves the swell mesh (tiers 1 and 2). An entry dents the water under it,
	-- RIPPLE_HEAVE × the weight's length × strength deep (RIPPLE_DIVE_SHARE of that for a clean dive),
	-- across RIPPLE_CRATER weight lengths but at least BONE_SPACING, so a dent can't fall between the
	-- bones, and as long as the body for a flop; a leap lifts a mound RIPPLE_EXIT_SHARE as high. The
	-- dent rebounds into a hump RIPPLE_REBOUND seconds later and settles over RIPPLE_DECAY (both × the
	-- square root of the size ratio), and a ring RIPPLE_RING_SHARE as high runs out from it, at least
	-- RIPPLE_WAVELENGTH long, as the bones can draw nothing shorter, or RIPPLE_WAVELENGTH_PER_LENGTH
	-- weight lengths, at RIPPLE_SPEED × √(wavelength / RIPPLE_WAVELENGTH). A big shark's flop heaves
	-- the sea; a small one's dent is too shallow to see on bones 32 studs apart.
	-- On the tile sea (since 2026-11-24, where its first level draws the heave) the dent is at least
	-- RIPPLE_TILE_CRATER across and the ring RIPPLE_TILE_WAVELENGTH long: a vertex every 8 studs can draw a wave
	-- four of them long whole, where the patch's bones, 32 apart, need 128.
	RIPPLE_TILE_CRATER = 12,
	RIPPLE_TILE_WAVELENGTH = 32,
	-- and the dent is drawn RIPPLE_TILE_GAIN times as deep as the patch's, easing to RIPPLE_TILE_MOST studs for the
	-- biggest sharks: most × (1 − e^(−depth × gain / most)).
	RIPPLE_TILE_GAIN = 2,
	RIPPLE_TILE_MOST = 7,
	RIPPLE_MIN_STRENGTH = 0.15,
	MAX_RIPPLES = 4,
	RIPPLE_HEAVE = 0.15,
	RIPPLE_DIVE_SHARE = 0.35,
	RIPPLE_EXIT_SHARE = 0.4,
	RIPPLE_CRATER = 0.6,
	RIPPLE_REBOUND = 1.1,
	RIPPLE_DECAY = 1.2,
	RIPPLE_RING_SHARE = 0.7,
	RIPPLE_WAVELENGTH = 128,
	RIPPLE_WAVELENGTH_PER_LENGTH = 2.5,
	RIPPLE_SPEED = 32,

	-- The water's centre: the swell patch steps with the camera and the swell fades from it, unless
	-- the shark the camera follows is further than FOCUS_REACH, when both centre FOCUS_REACH short of
	-- the shark, so a big shark's far camera still sees the swell and its splashes heave it.
	FOCUS_REACH = 32,
}

return WaterConfig
