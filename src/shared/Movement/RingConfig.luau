--!strict
-- Spec: wiki/systems/shark-movement.md (Speed rings)
-- Where the speed rings go and how they look. How fast one sends a shark is MovementConfig's (RING_SURGE, RING_TIME).

return {
	SEED = 20261113, -- the same rings in every server of a place
	-- One ring for every AREA_PER_RING square studs of the map (the dev world: its seabed), between COUNT_LEAST and
	-- COUNT_MOST, at least SPACING studs apart, tried at most TRIES times.
	AREA_PER_RING = 80000,
	COUNT_LEAST = 4,
	COUNT_MOST = 16,
	SPACING = 110,
	TRIES = 600,
	EDGE = 60, -- no nearer the map's edge than this
	DEV_HALF = 900, -- the dev world's rings go within this of its middle (its seabed is 2,048 studs across)
	RADII = { 12, 12, 16, 22 }, -- a ring's radius, picked from these: most fit a starter, some a grown shark...
	RADIUS_LEAST = 8, -- ...or less where the water isn't that deep, down to this
	TILT = math.rad(12), -- tipped up or down by up to this
	-- In open water: SURFACE_CLEAR studs and the swell's height under the sea's lowest, FLOOR_CLEAR over the seabed,
	-- nothing within CLEAR studs of the ring's edge, and a clear run of APPROACH studs into it from either side.
	SURFACE_CLEAR = 5,
	FLOOR_CLEAR = 6,
	CLEAR = 4,
	APPROACH = 45,
	DEPTH_BAND = { 0.25, 0.8 }, -- its height between the lowest and highest it may be, picked in this band
	-- The look: SEGMENTS neon blocks round the ring, THICK of its radius thick (at least THICK_LEAST studs).
	SEGMENTS = 16,
	THICK = 0.11,
	THICK_LEAST = 1.2,
	COLOUR = Color3.fromRGB(255, 214, 92),
	FLASH = Color3.fromRGB(255, 255, 255), -- what it flashes as your shark goes through...
	FLASH_TIME = 0.35, -- ...fading back over this long
}
