--!strict
-- Spec: wiki/systems/water.md
-- The proposed values from the page's Constants table.

local WaterConfig = {
	SEA_LEVEL_Y = 0,
	SURFACE_MAX_OFFSET = 4,
	SWELL_MAX_AMPLITUDE = 3,

	TILE_SIZE = 128,
	TILE_GRID = 5,
	TILE_STUDS = 32,
	BONE_SPACING = 16,
	BONES_PER_SIDE = 9,
	DRIFT_X = 1.5,
	DRIFT_Z = 0.7,

	SWELL_FULL_RADIUS = 40,
	SWELL_ZERO_RADIUS = 72,
	-- The fog distance: deeper than this below sea level, nobody can see the surface.
	HIDE_DEPTH = 160,

	-- Swell waves, one entry per wave.
	WAVE_AMPLITUDE = { 1.2, 0.6, 0.3 },
	WAVE_LENGTH = { 128, 96, 64 },
	WAVE_SPEED = { 12, 9, 7 },
	WAVE_DIR_X = { 1, 0.6, -0.8 },
	WAVE_DIR_Z = { 0, 0.8, 0.6 },
	WAVE_PHASE = { 0, 2.1, 4.2 },

	CROSSING_HYSTERESIS = 0.5,
	SPLASH_MIN_SPEED = 8,
	SPLASH_FULL_SPEED = 60,
	SPLASH_COOLDOWN = 0.3,
	SPLASH_POOL = 6,
	SPLASH_CHECK_HZ = 30,
	WAKE_DEPTH = 4,
	WAKE_MIN_SPEED = 10,

	RIPPLE_MIN_STRENGTH = 0.5,
	MAX_RIPPLES = 4,
	RIPPLE_AMPLITUDE = 1.5,
	RIPPLE_WAVELENGTH = 64,
	RIPPLE_SPEED = 24,
	RIPPLE_DECAY = 1,
	RIPPLE_LIFETIME = 3,
}

return WaterConfig
