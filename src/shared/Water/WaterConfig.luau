--!strict
-- Spec: wiki/systems/water.md
-- The values gameplay's sea surface needs (decision D15), from the page's Constants table. The drawn water's
-- constants join this file when the water system moves over from prototypes/water-bakeoff.

local WaterConfig = {
	SEA_LEVEL_Y = 0,
	SWELL_MAX_AMPLITUDE = 9,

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
}

return WaterConfig
