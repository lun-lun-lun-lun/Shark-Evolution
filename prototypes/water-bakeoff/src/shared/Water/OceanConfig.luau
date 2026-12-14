--!strict
-- Spec: wiki/systems/water.md (FFT tile water, The sea)
-- Every tunable number of the FFT tile water: the sea on the map, sunlit, since 2026-11-12 (where the place has its
-- ripple frames), drawn in place of the swell patch. The wiki page names each beside its value.

return {
	-- The wave field (OceanField) ----------------------------------------------------------------------------------
	-- Everything that draws from this seed is the same on every client and the server.
	SEED = 20261111,
	-- FFT points a side: a power of two. The field repeats every GRID × CELL studs.
	GRID = 32,
	-- Studs between FFT points, and between the vertices of the finest tiles.
	CELL = 8,
	-- The sea repeats after this many seconds: every wave turns a whole number of times in it.
	LOOP_SECONDS = 24,
	-- Snapshots baked across the loop; the sea between two is a blend of them.
	FRAMES = 192,
	-- Where the wind blows to (x, z); waves run that way.
	WIND_X = 0.94,
	WIND_Z = 0.34,
	-- Studs from crest to crest of the waves that carry the most energy (the JONSWAP spectrum's peak).
	PEAK_LENGTH = 150,
	-- How much the spectrum's peak is raised over a fully developed sea's: JONSWAP's gamma.
	PEAK_SHARPNESS = 3.3,
	-- Studs a second squared, for the waves' speeds: lower than Roblox's 196.2 on purpose, a heavy sea.
	GRAVITY = 46,
	-- How tightly waves follow the wind: 2 is the usual Phillips spectrum, lower is a more confused sea.
	SPREAD = 2,
	-- How much of a wave running against the wind is left.
	OPPOSING = 0.06,
	-- The share of the spectrum that ignores the wind's direction altogether.
	CROSS = 0.08,
	-- Waves shorter than about this many studs are faded out of the spectrum.
	SMALL_WAVE = 14,
	-- The heights' standard deviation, in studs. The tallest crests reach about three times this.
	HEIGHT_SIGMA = 3.4,
	-- How far points are pulled sideways towards crests, as a multiple of the FFT's own shift. 0 is round waves.
	CHOP = 1.15,
	-- Foam: where the surface is squeezed to less than FOAM_START of its area foam starts, full at FOAM_FULL.
	FOAM_START = 0.66,
	FOAM_FULL = 0.2,
	-- Seconds foam takes to fade once the squeeze has gone.
	FOAM_FADE = 2.2,

	-- The tiles (OceanTiles) -------------------------------------------------------------------------------------
	SEA_LEVEL_Y = 0,
	-- Quads a side on every tile: 8, so a tile has 9 × 9 vertices.
	TILE_QUADS = 8,
	-- Levels of detail. Level 0 tiles have a vertex every CELL studs; each level up doubles that.
	LEVELS = 6,
	-- A level's tiles are used out to this many of its own tile widths from the camera, by quality level 0 to 3.
	LEVEL_REACH = 2.3,
	LEVEL_REACH_BY_QUALITY = { 1.3, 1.6, 2.0, 2.3 },
	-- The share of a level's reach, at its far end, over which its vertices slide onto the next level's.
	MORPH_BAND = 0.3,
	-- How far the sea is drawn: DRAW_DISTANCE studs, or DRAW_PER_HEIGHT times the camera's height over the sea
	-- when that's further, so a camera zoomed far out doesn't see where the sea ends (2026-11-13).
	DRAW_DISTANCE = 3000,
	DRAW_PER_HEIGHT = 6,
	-- The see-through sea's last SEA_END_FADE of that fades to clear, so where it ends melts into the sky behind it
	-- instead of showing as a straight edge from a camera high over it (2026-11-13).
	SEA_END_FADE = 0.3,
	-- The tiles the pool holds, by quality level 0 to 3 (since 2026-11-21; 200 at every level until then): what each
	-- level's reach can ask for with the camera near the surface (104, 133, 147 and 181 at the most, replayed) and a
	-- margin, never more than POOL. They are made one at a time until a client's mesh budget says no (its create
	-- returns nil), POOL_BURST a frame as the sea starts and POOL_GROW a frame when the level rises; one that isn't
	-- needed waits out of sight, and spare ones are destroyed, POOL_GROW a frame, once the level has asked for fewer
	-- for POOL_SPARE_SECONDS (the quality governor leaves a level it had to give up alone for a minute or more).
	-- Short of tiles, the levels' reach shrinks to POOL_SQUEEZE_LEAST of its own; with fewer than POOL_LEAST in all,
	-- the swell patch draws the sea instead (about 50 tiles cover the shortest reach).
	POOL = 200,
	POOL_BY_QUALITY = { 120, 150, 168, 200 },
	POOL_BURST = 16,
	POOL_GROW = 4,
	POOL_SPARE_SECONDS = 30,
	POOL_LEAST = 56,
	POOL_SQUEEZE_LEAST = 0.5,
	-- How often a level's tiles are written while the tiles are within BUDGET_MS, by quality level 0 to 3: the
	-- nearest level every frame, the next every LEVEL_GAP-th, and each level out half as often again. At 1 that's
	-- every frame, every frame, every 2nd, 4th, 8th and 16th, as it was at every level until 2026-11-21; at 2 the
	-- second level, which starts 83, 102 or 128 studs out at quality levels 0 to 2, moves every other frame, where
	-- a frame of the waves' motion is under a pixel on a phone, and a quarter fewer tiles are written a frame (37
	-- to 27 at quality level 2, replayed). Over the budget every level keeps the gaps it had (see OceanTiles.step):
	-- there the levels can't share their turns, and longer gaps between them would show.
	LEVEL_GAP_BY_QUALITY = { 2, 2, 2, 1 },
	-- Within the budget, levels 0 to LEVEL_NEST share their turns, a level's being every nearer level's too, and so
	-- they meet exactly, whenever each was written; so do the levels beyond among themselves, on the frame before
	-- one of the near group's. With every level in one group (LEVEL_NEST = LEVELS - 1) every tile would meet its
	-- neighbours exactly, and the whole sea in view be written on the frames the furthest level has its turn: 67
	-- tiles at the most against 27 on an average frame (quality level 2, replayed), where two groups write 47 at
	-- the most and the sea before 2026-11-21 wrote 53 at the most and 37 on average. With two, where a near tile's
	-- vertices slide towards level LEVEL_NEST + 1, from 0.7 of level LEVEL_NEST's reach on (233, 287, 358 and 412
	-- studs by quality level), the two groups can stand apart for the one frame between the far group's turn and
	-- the near group's next: a crack 1.3 studs wide at the most at a boost's 45 studs a second, about a pixel on a
	-- phone, where tiles of any two levels stood up to 0.6 studs apart all the time before.
	LEVEL_NEST = 2,
	-- Between its turns a level goes by where the camera was at its last one, so that tiles written on different
	-- frames agree on every vertex they share. Once the camera is LEVEL_LAG of that level's own reach away from
	-- there (a jump, or a shark far faster than any), the level has its turn at once. A third is the most that
	-- still keeps neighbours three levels apart in agreement; a quarter leaves room.
	LEVEL_LAG = 0.25,
	-- A tile is written, and drawn, only while some of it can be in the camera's view: a view VIEW_MARGIN times as
	-- wide as the screen, round a box that reaches VIEW_REACH[1] deviations of the waves' height over and under the
	-- tile and VIEW_REACH[2] of them, times the chop, past its edges. No point of the baked sea stands further from
	-- where it rests: its tallest crest is 3.5 deviations, its deepest trough 3.8 and its widest shift 3.1.
	VIEW_MARGIN = 1.15,
	VIEW_REACH = { 4.0, 3.6 },
	-- Half the width, and the depth, of the box each tile claims with a triangle of no area, so the engine's distance
	-- culling at low graphics levels keeps the tile drawn (the mesh's bounds are what it measures). 1024 either way
	-- is the widest a part can be, and the widest tile's own half width.
	BOUNDS_HALF = 1024,
	BOUNDS_DEPTH = 220,
	-- Milliseconds of script time a frame the tiles aim to stay under, by quality level 0 to 3.
	BUDGET_MS = { 0.6, 1.0, 1.8, 2.6 },

	-- The look ----------------------------------------------------------------------------------------------------
	-- The tiles' material. Its ripples are the current water's own frames, MaterialService.WaterFlipbook, played by
	-- swapping the base material's variant; nothing else may use this material.
	MATERIAL = "Salt",
	RIPPLE_PREFIX = "OceanRipple",
	RIPPLE_FRAMES = 32,
	-- Ripple frames a second, about. Each frame is held for the same whole number of the frames the client draws,
	-- the number nearest this rate at the pace they're coming (4 at 60 a second, 2 at 30, 8 at 120), so the
	-- ripples step on an even beat on any display. Until 2026-11-24 it was 16 by the clock, and 60 / 16 = 3.75:
	-- frames were held for 4, 4, 4 and 3 of a 60 Hz display's, a wobble four times a second under the step (the
	-- developer's recording of that day, read frame by frame, and their "lag/frame skipping").
	RIPPLE_HZ = 15,
	-- How far, in frames, the hold may sit from what the pace asks for before it changes: over a half, so a frame
	-- rate half way between two holds settles on one of them, and not much over, so a slow device's hold of 1 or 2
	-- is the nearer one.
	RIPPLE_HOLD_SLACK = 0.6,
	-- Warming a set of frames up, the first time it is shown (OceanTiles.warmBegin). The engine makes a material
	-- ready only once something drawn wears it; a phone took about 0.7 s a frame (2026-11-12, the developer's
	-- recording), and until then drew the frame with no ripples. So one small part wearing each frame is held in the
	-- camera's view, RIPPLE_WARM_SIZE studs across, RIPPLE_WARM_DEPTH studs off and nearly clear, and the sea
	-- plays one frame more every RIPPLE_WARM_STEP seconds, there and back over those it has.
	RIPPLE_WARM_STEP = 0.75,
	RIPPLE_WARM_SIZE = 0.12,
	RIPPLE_WARM_DEPTH = 24,
	RIPPLE_WARM_TRANSPARENCY = 0.9,
	-- Studs one repeat of the ripple frames covers.
	RIPPLE_STUDS = 32,
	-- The water's colours: in a trough, on an open face, on a lit crest, and foam.
	-- By height, from the bottom of a trough (0) to the top of a crest (1): near-black teal low on a wave, mint over its
	-- upper half, as light comes through the thin water of a crest. COLOUR_STOPS says where each of COLOUR_RAMP is.
	COLOUR_STOPS = { 0, 0.34, 0.54, 0.74, 1 },
	COLOUR_RAMP = {
		Color3.fromRGB(3, 54, 56),
		Color3.fromRGB(16, 96, 96),
		Color3.fromRGB(92, 146, 138),
		Color3.fromRGB(164, 204, 188),
		Color3.fromRGB(212, 234, 224),
	},
	FOAM_COLOUR = Color3.fromRGB(228, 244, 236),
	-- Sunlit (OceanTiles.setRide): the water plays these frames, the ripple frames with no colour map, so nothing
	-- pale is multiplied over its glints.
	RIPPLE_PLAIN_PREFIX = "OceanPlain",
	-- Sunlit, the water's colours at COLOUR_STOPS, in place of COLOUR_RAMP: the swell's bright blue (the user,
	-- 2026-11-13: "Make water have the old waters vibrant base blue"), deep in a trough and pale on a lit crest, as the
	-- ramp is. Most of the sea sits about a third of the way up, which is the blue the swell read as from above, about
	-- (37, 114, 201) (wiki/systems/water.md). Until then it was COLOUR_RAMP times (0.44, 0.8, 0.84): a dark teal.
	RIDE_RAMP = {
		Color3.fromRGB(14, 62, 146),
		Color3.fromRGB(40, 114, 204),
		Color3.fromRGB(60, 144, 230),
		Color3.fromRGB(108, 190, 244),
		Color3.fromRGB(184, 230, 250),
	},
	-- Sunlit, light comes through the waves, after Sea of Thieves (reports/Sea of Thieves water in depth.md): a
	-- vertex moves up the colour ramp by how far the chop has pushed it sideways, which marks a wave's upper flanks,
	-- and by how nearly the camera looks at it along the sun's light.
	-- SUN_HEIGHT: how much of the ramp a vertex's height alone covers. SUN_SHIFT: how much of it the light adds.
	-- SUN_REACH: the sideways push, in deviations of it, that counts as a whole flank. SUN_BASE: the light's share
	-- whichever way the camera looks. SUN_TOWARD: its share by the square of the sun's direction along the view.
	-- SUN_AWAY: how much of the ramp a vertex moves down seen with the sun behind the camera, where the faces
	-- turned to the camera are the ones the sun lights, and the engine's own lighting has paled them already.
	SUN_HEIGHT = 0.62,
	SUN_SHIFT = 0.5,
	SUN_REACH = 1.6,
	SUN_BASE = 0.3,
	SUN_TOWARD = 2.6,
	SUN_AWAY = 0.2,
	-- The foam layer near the camera, sunlit: tiles lying FOAM_LIFT over the water (at the finest level; doubling a
	-- level), wearing a foam lace with clear pools on UVs that follow where each vertex rests, so the lace rides the
	-- water, and faded in and out by each vertex's alpha. This is ocean_foam.png (prototypes/water-fft/assets),
	-- uploaded 2026-11-12. With "" there is no layer: the foam is then the vertices' colour everywhere, as it is
	-- beyond the layer.
	FOAM_TEXTURE = "rbxassetid://136409291688957",
	-- How many tiles it has at the most and by quality level 0 to 3 (a view asks for 21, 38 and 41 at the most at
	-- levels 1 to 3), and which levels carry it: none at 0 since 2026-11-12, a second see-through layer being more
	-- than a struggling phone should draw (the foam is then the vertices' colour).
	FOAM_POOL = 56,
	FOAM_POOL_BY_QUALITY = { 0, 24, 50, 56 },
	FOAM_LEVELS = { 0, 1, 2, 2 },
	-- Marks (OceanTiles.mark): foam something left on the water, a splash's, drawn on tiles of the foam layer's pool,
	-- one for each water tile the mark lies over (so the pool above is the layer's 40 and theirs).
	-- MARK_PATCHES_BY_QUALITY is how many foam tiles marks may hold at once by quality level 0 to 3 (none at the two
	-- lowest, where whoever asks lays its foam as flat particles, as before 2026-11-24; a fast swimmer's wake
	-- holds them too, OceanTiles.wake, one for each water tile its foam lies on), and MARK_TILES how many
	-- water tiles one mark may lie over. A patch covers MARK_MARGIN times the mark's radius, for its ragged outline,
	-- lies MARK_LIFT over the foam layer, and its part sits MARK_SORT_LIFT over its water tile's (the layer's is
	-- FOAM_SORT_LIFT), so it's drawn after both. A mark shows whole out to MARK_FADE[1] of the first level's reach
	-- from the camera and is gone by MARK_FADE[2], short of where that level's vertices start to slide (1 -
	-- MORPH_BAND): past there the water under it isn't the first level's own, which is all a patch can follow.
	-- One laid within MARK_JOIN seconds of another, and near it, joins it. MARK_COVER is the most a mark's foam
	-- covers, 0 to 1.
	MARK_PATCHES_BY_QUALITY = { 0, 0, 10, 16 },
	MARK_TILES = 4,
	MARK_MARGIN = 1.4,
	MARK_LIFT = 0.1,
	MARK_SORT_LIFT = 2,
	MARK_FADE = { 0.48, 0.66 },
	MARK_JOIN = 0.8,
	MARK_COVER = 0.95,
	-- A young mark's colour between the lace's threads: thick foam, nearly white, thinning to the layer's own
	-- colour by a little under half its life.
	MARK_FRESH_COLOUR = Color3.fromRGB(232, 246, 244),
	-- A mark MARK_WIDE studs in radius or more is drawn by the tiles' own foam, not on patches: it is as coarse as
	-- the sea's vertices can show, and lies over more tiles than a mark may hold. By quality level 0 to 3: not at
	-- the lowest, where every vertex of every tile a big one covers would pay for it.
	MARK_WIDE = 14,
	MARK_WIDE_BY_QUALITY = { false, true, true, true },
	-- Heave (OceanTiles.setHeave): whether the tiles draw what a splash does to the water's shape, by quality level
	-- 0 to 3 (a vertex a heave reaches costs a square root and, in its dent or its ring, an exponential or two
	-- sines more, on every write while the heave lasts), and how much of its height they draw: over 1 it's
	-- exaggerated, as a real ring is a few hundredths of its dent by the time it has run a few dents out.
	HEAVE_BY_QUALITY = { false, false, true, true },
	HEAVE_GAIN = 1,
	-- From under the surface the layer is a second see-through sheet over water that's see-through itself, so on a
	-- weak device it's only made for a camera over the sea (since 2026-11-21): under FOAM_UNDER_FROM_QUALITY the
	-- camera counts as under once it's FOAM_SIDE_HYSTERESIS studs below the surface over it, and as over again as
	-- far above (the water's own crossing has the same, WaterConfig CROSSING_HYSTERESIS), and the layer eases out
	-- and in over FOAM_SIDE_FADE seconds, the vertices' own foam colour taking its place meanwhile. From that
	-- quality level up the layer stays, as it always did: the lace shows through the water from below.
	FOAM_SIDE_HYSTERESIS = 0.5,
	FOAM_SIDE_FADE = 0.35,
	FOAM_UNDER_FROM_QUALITY = 2,
	-- A tile whose vertices are sliding between levels has its layer's UVs worked out again once its level's camera
	-- has travelled this many studs (at the finest level, doubling a level): each time is 81 new Vector2. A vertex
	-- slides half a stud at the most for each stud the camera travels (0.55 at quality level 1, 0.38 at 3), so until
	-- then the lace at a sliding vertex is off by a stud at the most and a quarter of one on average, from 72 studs
	-- out at the nearest: four pixels on a phone at the most, about one on average.
	FOAM_UV_TRAVEL = 2,
	FOAM_LIFT = 0.15,
	-- A vertex's alpha: nothing up to FOAM_EDGE of cover, 0 to 1, easing to FOAM_LAYER_COVER by FOAM_EDGE_SPAN more.
	FOAM_EDGE = 0.1,
	FOAM_EDGE_SPAN = 0.5,
	FOAM_LAYER_COVER = 0.92,
	-- The layer's own colour, which shows in the lace's clear pools: thin foam between the threads. And how
	-- see-through its part is: a vertex's alpha only shows on a part that is a little see-through itself.
	FOAM_LAYER_COLOUR = Color3.fromRGB(150, 214, 208),
	FOAM_LAYER_TRANSPARENCY = 0.02,
	-- How much of the vertices' own foam colour stays on the water under the layer.
	FOAM_UNDER = 0.35,
	FOAM_BOUNDS_HALF = 96,
	FOAM_BOUNDS_DEPTH = 40,
	-- The layer also covers the hump of a tall crest: from the first of these heights, in deviations of the sea's
	-- height, to full at the second, times the strength.
	FOAM_CREST = { 0.8, 2.0 },
	FOAM_CREST_STRENGTH = 0.8,
	-- So the sea isn't the same everywhere: patches that don't repeat (smooth noise from a table, two scales, MACRO_LENGTH
	-- studs across, mixed MACRO_MIX of the first), that move a vertex up or down the ramp by up to PATCH_SHIFT of it,
	-- give it PATCH_FOAM more or less foam, and keep MACRO_DETAIL more or less of its waves' own detail: rougher
	-- water and calmer. The field repeats every GRID × CELL (256) studs, which a camera high over the sea saw as
	-- the same pattern over and over (the user, 2026-11-13: "You can also easily see the sea texture repeating
	-- unlike a real ocean"). Until then the patches were three crossed sines, PATCH_LENGTH { 430, 690, 1170 }.
	MACRO_LENGTH = { 1100, 420 },
	MACRO_MIX = 0.6,
	MACRO_DETAIL = 0.45,
	PATCH_SHIFT = 0.12,
	PATCH_FOAM = 0.45,
	-- Far off, a vertex keeps less of its waves' own detail: their height and light in its colour, its foam, and its
	-- slope, all of it up to DETAIL_LEVELS[1] levels of detail out (sliding vertices count part of a level) and
	-- DETAIL_LEAST of it from DETAIL_LEVELS[2] out, the light easing to the sea's average rather than to none. Its
	-- triangles are too big for that detail and its tile is written only every few frames, so from a camera high
	-- over the sea big triangles' shading jumped (the user, 2026-11-13: "triangles/polygons flickering when im
	-- zoomed out").
	DETAIL_LEVELS = { 1, 3.5 },
	DETAIL_LEAST = 0.3,
	-- Tiles of FAR_RIPPLE_LEVEL and out wear one ripple frame, still, at FAR_RIPPLE_SCALE times RIPPLE_STUDS: the
	-- frames repeat every RIPPLE_STUDS, which from far off was a grid of glints changing RIPPLE_HZ times a second.
	FAR_RIPPLE_LEVEL = 2,
	FAR_RIPPLE_SCALE = 4,
	-- The colour ramp runs from this many height deviations under sea level to as many over it.
	COLOUR_RANGE = 2.0,
	-- See-through (OceanTiles.setTransparency, the player's settings, 2026-11-12): each vertex's alpha is the water's
	-- with its whitecap's foam laid over it. A vertex's alpha shows only on a part a little see-through itself, so a
	-- see-through sea's tiles are CLEAR_PART_TRANSPARENCY. Water seen at a glancing angle mirrors the sky and hides
	-- what's under it (Fresnel), so a vertex is as see-through as the setting asks only seen from straight above, and
	-- less by one less (1 − cos)^CLEAR_FRESNEL of the angle down from the camera to it: about a twentieth less 30 studs
	-- off a camera 15 up, a half less at 100, nearly opaque by the horizon, where nothing is under the sea to see.
	-- CLEAR_STEPS steps of that, so a frame makes no numbers it hasn't made before.
	CLEAR_PART_TRANSPARENCY = 0.02,
	CLEAR_FRESNEL = 5,
	CLEAR_STEPS = 8,
	-- Where there's nothing under the sea to see, it isn't see-through (2026-11-13, the user: "water looks weird
	-- when zoomed out": the test tank showed through as a box, and the sky through the sea past the deep water's
	-- sheets). It fades to opaque over CLEAR_EDGE_FADE studs inside the map's edge (OceanTiles.setClearArea), from
	-- CLEAR_NEAR to CLEAR_FAR studs across from the camera (the deep water's sheets end 1,344 studs round the
	-- player), and as the camera rises from CLEAR_HIGH_FROM to CLEAR_HIGH_TO studs over the sea.
	CLEAR_EDGE_FADE = 48,
	CLEAR_NEAR = 600,
	CLEAR_FAR = 1000,
	CLEAR_HIGH_FROM = 250,
	CLEAR_HIGH_TO = 700,
	-- The foam layer's parts sit this much over their water tile's, its vertices as much lower: see-through things are
	-- drawn in the order of their centres' depth along the view, and a layer level with its tile drew under it or
	-- over it by chance.
	FOAM_SORT_LIFT = 1,
	-- Steps in the colour ramp vertices pick from, so a frame makes no Color3.
	COLOUR_STEPS = 48,
}
