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

	-- See-through like Terrain water. Opaque sheets DEPTH_SHEET_DEPTH studs down stand in for
	-- Terrain water's fade with depth, and show only while the camera is above water. The
	-- underside is opaque: outside Snell's window real water mirrors the depths, and a see-through
	-- underside was sorted after everything see-through beneath it, so it covered the sun rays
	-- near the surface (Studio, 2026-10-31). The window and the sun are drawn under it instead.
	SURFACE_TRANSPARENCY = 0.5,
	UNDERSIDE_TRANSPARENCY = 0,
	DEPTH_SHEET_DEPTH = 28,
	DEPTH_SHEET_COLOUR = Color3.fromRGB(50, 92, 128),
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
	-- Whitecaps: WHITECAP_HZ random points a second, out to WHITECAP_RADIUS ahead of a camera above
	-- water, each break with a chance of WHITECAP_CHANCE × c², where c runs from 0 in a deep trough
	-- to 1 on a crest 0.6 of the summed amplitudes high (the sea's own height, Swell.height). That
	-- gives about 1.9 whitecaps a second in view, 60% of them on crests.
	WHITECAP_CHANCE = 0.18,
	WHITECAP_HZ = 40,
	WHITECAP_RADIUS = 150,

	-- Foam that rides the swell (whitecaps and splashes): FOAM_ANCHORS anchors at water tiers 0, 1
	-- and 2, each laying a few patches FOAM_LIFT over the drawn surface that drift downwind at
	-- FOAM_DRIFT studs a second, at tier 2 over a turquoise glow FOAM_GLOW_DEPTH under the surface.
	-- FOAM_ZOFFSET draws the patches in front of the half see-through surface they lie on.
	FOAM_ANCHORS = { 8, 24, 36 },
	FOAM_LIFT = 0.3,
	FOAM_DRIFT = 0.6,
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

	CROSSING_HYSTERESIS = 0.5,
	SPLASH_MIN_SPEED = 8,
	SPLASH_FULL_SPEED = 60,
	SPLASH_COOLDOWN = 0.3,
	SPLASH_POOL = 9,
	SPLASH_CHECK_HZ = 30,
	-- Probes along the body (snout, middle, tail), as fractions of half the body length. A long
	-- shark re-entering throws a run of splashes; the probes share one splash's particle budget.
	SPLASH_PROBES = { 0.8, 0, -0.8 },
	-- Wakes, for a shark within WAKE_DEPTH of the surface. From WAKE_MIN_SPEED a fin leaves a V of
	-- ridges that opens to WAKE_V_HALF_WIDTH; from WAKE_FOAM_SPEED the wake turns white, with a
	-- foam strip, foam patches every WAKE_FOAM_SPACING studs and spray off the bow.
	WAKE_DEPTH = 4,
	WAKE_MIN_SPEED = 6,
	WAKE_V_HALF_WIDTH = 9,
	WAKE_V_LIFETIME = 1.6,
	WAKE_FOAM_SPEED = 30,
	WAKE_FOAM_HALF_WIDTH = 2.4,
	WAKE_FOAM_SPACING = 3,
	-- Underwater, a shark faster than BUBBLE_TRAIL_SPEED trails bubbles.
	BUBBLE_TRAIL_SPEED = 25,

	-- Seen from below, the sky squeezes into a bright window of radius depth × tan(48.6°).
	SNELL_WINDOW_FACTOR = 1.13,
	SNELL_WINDOW_MIN_DEPTH = 12,
	SNELL_WINDOW_MAX_RADIUS = 150,

	-- Ring waves from big splashes (tier 2). The bones are 32 studs apart, so a ring must be at
	-- least 128 studs long to draw: a heave of the water more than a ripple.
	RIPPLE_MIN_STRENGTH = 0.5,
	MAX_RIPPLES = 4,
	RIPPLE_AMPLITUDE = 1.2,
	RIPPLE_WAVELENGTH = 128,
	RIPPLE_SPEED = 32,
	RIPPLE_DECAY = 1,
	RIPPLE_LIFETIME = 3,
}

return WaterConfig
