--!strict
-- Spec: wiki/systems/water.md
-- The proposed values from the page's Constants table.

local WaterConfig = {
	SEA_LEVEL_Y = 0,
	SURFACE_MAX_OFFSET = 4,
	SWELL_MAX_AMPLITUDE = 3,

	-- The surface: one skinned PATCH_SIZE patch with bones BONE_SPACING apart, stepping with the
	-- camera in whole FLIPBOOK_STUDS, framed by plain parts out to WATER_EXTENT from it. The patch
	-- must reach past SWELL_ZERO_RADIUS from a camera up to half a step off its centre.
	PATCH_SIZE = 192,
	BONE_SPACING = 16,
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
	-- Terrain water's fade with depth, and show only while the camera is above water. From
	-- below, the sky is so much brighter than the water that the underside lets less through.
	SURFACE_TRANSPARENCY = 0.5,
	UNDERSIDE_TRANSPARENCY = 0.15,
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

	SWELL_FULL_RADIUS = 40,
	SWELL_ZERO_RADIUS = 72,
	-- The fog distance: deeper than this below sea level, nobody can see the surface.
	HIDE_DEPTH = 160,

	-- Swell waves, one entry per wave, all at least 4 × BONE_SPACING long so the bones can draw
	-- them. The speeds are slower than deep-water physics on purpose: a heavy, calm swell.
	WAVE_AMPLITUDE = { 1.2, 0.6, 0.3 },
	WAVE_LENGTH = { 131, 89, 67 },
	WAVE_SPEED = { 12, 9, 7 },
	WAVE_DIR_X = { 1, 0.6, -0.8 },
	WAVE_DIR_Z = { 0, 0.8, 0.6 },
	WAVE_PHASE = { 0, 2.1, 4.2 },

	CROSSING_HYSTERESIS = 0.5,
	SPLASH_MIN_SPEED = 8,
	SPLASH_FULL_SPEED = 60,
	SPLASH_COOLDOWN = 0.3,
	SPLASH_POOL = 9,
	SPLASH_CHECK_HZ = 30,
	-- Probes along the body (snout, middle, tail), as fractions of half the body length. A long
	-- shark re-entering throws a run of splashes; the probes share one splash's particle budget.
	SPLASH_PROBES = { 0.8, 0, -0.8 },
	SPLASH_FOAM_LIFETIME = 4,
	WAKE_DEPTH = 4,
	WAKE_MIN_SPEED = 10,
	WAKE_OUTER_HALF_WIDTH = 2.6,
	WAKE_INNER_HALF_WIDTH = 0.8,
	WAKE_FOAM_SPACING = 3,

	-- Seen from below, the sky squeezes into a bright window of radius depth × tan(48.6°).
	SNELL_WINDOW_FACTOR = 1.13,
	SNELL_WINDOW_MIN_DEPTH = 6,
	SNELL_WINDOW_MAX_RADIUS = 150,

	RIPPLE_MIN_STRENGTH = 0.5,
	MAX_RIPPLES = 4,
	RIPPLE_AMPLITUDE = 1.5,
	RIPPLE_WAVELENGTH = 64,
	RIPPLE_SPEED = 24,
	RIPPLE_DECAY = 1,
	RIPPLE_LIFETIME = 3,
}

return WaterConfig
