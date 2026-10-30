--!strict
-- Settings for the water bake-off test place (wiki/systems/water.md#terrain-water-bake-off).

export type Leg = {
	name: string,
	seconds: number,
	label: string,
}

local BakeoffConfig = {
	-- Seconds before the first variant; the recorder finds the viewport's corner markers here.
	INTRO_SECONDS = 6,
	-- Title card between variants.
	GAP_SECONDS = 3,
	-- Longer gap before variant T, so Terrain water can fill and stream in.
	TERRAIN_GAP_SECONDS = 12,

	-- Variants run in this order. Set ONLY to one variant's name to run just that one.
	VARIANTS = { "Off", "M0", "M1", "M1s", "M2", "T" },
	ONLY = nil :: string?,

	VARIANT_LABELS = {
		Off = "Off: no water surface (baseline)",
		M0 = "M0: mesh tiles, tier 0 (flat, ripple drift, splashes)",
		M1 = "M1: mesh tiles, tier 1 (adds the bone swell)",
		M1s = "M1s: tier 1 without ripple drift (tiles stay still)",
		M2 = "M2: mesh tiles, tier 2 (faster swell, adds ripples)",
		T = "T: Terrain water (built-in look, same splashes)",
	} :: { [string]: string },

	LEGS = {
		{ name = "deep", seconds = 8, label = "Deep cruise, 110 studs down" },
		{ name = "skim", seconds = 10, label = "Surface skim from below" },
		{ name = "watch", seconds = 12, label = "Breaches watched from above" },
		{ name = "follow", seconds = 10, label = "Following a breach through the surface" },
		{ name = "above", seconds = 10, label = "Above water, towards the sun" },
		{ name = "boost", seconds = 16, label = "Boost run near the surface" },
	} :: { Leg },

	SEABED_Y = -160,
	WATER_HALF_X = 3072,
	WATER_HALF_Z = 768,
	BOOST_SPEED = 160,
}

return BakeoffConfig
