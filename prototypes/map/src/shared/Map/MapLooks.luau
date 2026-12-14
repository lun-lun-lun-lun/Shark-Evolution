--!strict
-- Spec: wiki/systems/map.md (Looks)
-- The map's looks: the above-water day and one underwater record per biome, after Subnautica's
-- per-biome water settings (reports/Wuthering Waves and Subnautica environments.md). Each biome
-- has one fog hue, distinct in lightness as well as hue so it reads on a dim phone. Deep places
-- are dark because their ambient light is low and their fog is dim, not because the fog is thick,
-- and no fog reaches black except the Edge's, which is a warning. The grade stays near neutral
-- (TintColor scales every pixel, the player's shark too); depth reads from fog and ambient.
--
-- Atmosphere takes its Color and Decay only with Haze and Offset above 0 (Studio, 2026-10-30), and
-- Roblox documents Decay as needing Glare above 0, so every underwater record has a little glare.

export type Look = {
	density: number,
	offset: number,
	colour: Color3,
	decay: Color3,
	glare: number,
	haze: number,
	tint: Color3,
	saturation: number,
	contrast: number,
	brightness: number,
	ambient: Color3,
	outdoorAmbient: Color3,
	-- The sea's top colour from above in this biome (Surface.setTopColour), and how much it breaks into whitecaps,
	-- 1 being open sea.
	surface: Color3,
	rough: number,
}

local rgb = Color3.fromRGB

local function look(t: { [string]: any }): Look
	return {
		density = t.density,
		offset = t.offset or 0.22,
		colour = t.colour,
		decay = t.decay,
		glare = t.glare or 0.08,
		haze = t.haze or 1.6,
		tint = t.tint or Color3.new(0.98, 1, 1),
		saturation = t.saturation or 0.14,
		contrast = t.contrast or 0.06,
		brightness = t.brightness or 0,
		ambient = t.ambient,
		outdoorAmbient = t.outdoorAmbient,
		surface = t.surface or rgb(46, 132, 238),
		rough = t.rough or 1,
	}
end

local MapLooks = {}

-- Above water: a clear tropical afternoon with a light blue haze that fades far islands into the sky.
MapLooks.ABOVE = look({
	density = 0.24,
	offset = 0.12,
	colour = rgb(198, 226, 246),
	decay = rgb(126, 168, 214),
	glare = 0.3,
	haze = 1.1,
	tint = Color3.new(1, 1, 1),
	saturation = 0.1,
	contrast = 0.05,
	brightness = 0.01,
	ambient = rgb(92, 100, 116),
	outdoorAmbient = rgb(152, 158, 172),
})

-- The painted skies, by time of day: tools/make_sky.py writes this block.
-- SKIES BEGIN
MapLooks.SKIES = {
	["Day"] = {
		Bk = "rbxassetid://84246692378043",
		Ft = "rbxassetid://118033268323161",
		Lf = "rbxassetid://95916616522539",
		Rt = "rbxassetid://95086768211603",
		Up = "rbxassetid://123884826618148",
		Dn = "rbxassetid://122008753835127",
	},
	["Golden hour"] = {
		Bk = "rbxassetid://82576997617104",
		Ft = "rbxassetid://138354541863287",
		Lf = "rbxassetid://89704456346472",
		Rt = "rbxassetid://121289886847015",
		Up = "rbxassetid://139155693332934",
		Dn = "rbxassetid://76857875561179",
	},
	["Night"] = {
		Bk = "rbxassetid://101162471899415",
		Ft = "rbxassetid://130215560825271",
		Lf = "rbxassetid://100643226800979",
		Rt = "rbxassetid://118981907887230",
		Up = "rbxassetid://136501859634676",
		Dn = "rbxassetid://85427416922003",
	},
	["Dawn"] = {
		Bk = "rbxassetid://93479119784538",
		Ft = "rbxassetid://78317470428932",
		Lf = "rbxassetid://100630830003151",
		Rt = "rbxassetid://114240632039786",
		Up = "rbxassetid://95845215041236",
		Dn = "rbxassetid://90289344655830",
	},
}
-- SKIES END

-- Lighting settings that don't change with the look.
MapLooks.STATIC = {
	Brightness = 2.6,
	ClockTime = 14.3,
	GeographicLatitude = 18,
	EnvironmentDiffuseScale = 0.55,
	-- 1, as the bake-off that matched Terrain water used: at 0.25 the sea reflected a quarter of the sky.
	EnvironmentSpecularScale = 1,
	ExposureCompensation = 0.08,
	GlobalShadows = true,
	ShadowSoftness = 0.25,
	ColorShift_Top = rgb(18, 12, 0),
	ColorShift_Bottom = rgb(0, 0, 0),
}

-- Underwater, one record per biome at its own depth. Order of lightness, lightest first:
-- lagoon, reef, flats, shelf, kelp, sunken, wrecks, volcano, drop, grotto, abyss, edge.
MapLooks.BIOMES = {
	lagoon = look({
		density = 0.3,
		offset = 0.26,
		colour = rgb(98, 224, 228),
		decay = rgb(44, 174, 204),
		haze = 1.4,
		saturation = 0.22,
		contrast = 0.08,
		brightness = -0.02,
		ambient = rgb(104, 136, 140),
		outdoorAmbient = rgb(136, 172, 176),
		surface = rgb(34, 214, 226),
		rough = 0.06, -- sheltered behind the reef
	}),
	reef = look({
		density = 0.33,
		offset = 0.24,
		colour = rgb(62, 198, 232),
		decay = rgb(30, 142, 204),
		haze = 1.5,
		saturation = 0.24,
		contrast = 0.08,
		brightness = -0.02,
		ambient = rgb(96, 128, 140),
		outdoorAmbient = rgb(128, 162, 174),
		surface = rgb(40, 190, 238),
		rough = 1.8, -- swells break on it
	}),
	flats = look({
		density = 0.36,
		offset = 0.22,
		colour = rgb(92, 202, 178),
		decay = rgb(42, 152, 142),
		haze = 1.6,
		saturation = 0.18,
		brightness = -0.02,
		ambient = rgb(96, 128, 120),
		outdoorAmbient = rgb(128, 162, 152),
		surface = rgb(46, 190, 188),
		rough = 0.5,
	}),
	shelf = look({
		density = 0.38,
		offset = 0.22,
		colour = rgb(50, 152, 212),
		decay = rgb(24, 100, 172),
		haze = 1.7,
		saturation = 0.14,
		brightness = -0.02,
		ambient = rgb(74, 100, 120),
		outdoorAmbient = rgb(108, 138, 158),
	}),
	south = look({
		density = 0.38,
		offset = 0.22,
		colour = rgb(56, 156, 200),
		decay = rgb(28, 104, 160),
		haze = 1.7,
		saturation = 0.14,
		ambient = rgb(80, 106, 122),
		outdoorAmbient = rgb(124, 152, 168),
	}),
	kelp = look({
		density = 0.42,
		offset = 0.2,
		colour = rgb(122, 178, 108),
		decay = rgb(62, 122, 70),
		haze = 1.8,
		tint = Color3.new(1, 1, 0.96),
		saturation = 0.12,
		ambient = rgb(104, 116, 84),
		outdoorAmbient = rgb(150, 160, 116),
		surface = rgb(52, 150, 186),
	}),
	sunken = look({
		density = 0.4,
		offset = 0.22,
		colour = rgb(112, 148, 216),
		decay = rgb(60, 90, 172),
		haze = 1.7,
		saturation = 0.1,
		ambient = rgb(94, 104, 132),
		outdoorAmbient = rgb(136, 146, 180),
		surface = rgb(62, 128, 232),
	}),
	wrecks = look({
		density = 0.46,
		offset = 0.18,
		colour = rgb(82, 138, 152),
		decay = rgb(40, 90, 110),
		haze = 2,
		saturation = 0,
		contrast = 0.1,
		brightness = -0.03,
		ambient = rgb(66, 84, 92),
		outdoorAmbient = rgb(92, 114, 122),
		surface = rgb(54, 116, 172),
	}),
	volcano = look({
		density = 0.48,
		offset = 0.18,
		colour = rgb(124, 94, 78),
		decay = rgb(92, 42, 22),
		haze = 2,
		tint = Color3.new(1, 0.97, 0.93),
		saturation = 0.08,
		contrast = 0.1,
		ambient = rgb(96, 72, 62),
		outdoorAmbient = rgb(128, 98, 84),
		surface = rgb(68, 108, 168),
	}),
	drop = look({
		density = 0.44,
		offset = 0.2,
		colour = rgb(40, 102, 170),
		decay = rgb(16, 56, 120),
		haze = 1.9,
		saturation = 0.1,
		brightness = -0.01,
		ambient = rgb(62, 80, 112),
		outdoorAmbient = rgb(84, 106, 142),
		surface = rgb(36, 108, 226),
	}),
	grotto = look({
		density = 0.48,
		offset = 0.2,
		colour = rgb(56, 42, 108),
		decay = rgb(26, 16, 66),
		haze = 2,
		saturation = 0.2,
		brightness = -0.01,
		ambient = rgb(60, 52, 100),
		outdoorAmbient = rgb(76, 66, 120),
	}),
	abyss = look({
		density = 0.48,
		offset = 0.2,
		colour = rgb(26, 46, 98),
		decay = rgb(10, 20, 54),
		haze = 2,
		saturation = 0.18,
		brightness = -0.02,
		ambient = rgb(52, 58, 96),
		outdoorAmbient = rgb(66, 74, 116),
		surface = rgb(30, 90, 212),
	}),
	edge = look({
		density = 0.62,
		offset = 0.12,
		colour = rgb(6, 9, 18),
		decay = rgb(2, 3, 8),
		haze = 2.4,
		saturation = -0.1,
		brightness = -0.06,
		ambient = rgb(16, 18, 28),
		outdoorAmbient = rgb(20, 22, 34),
		surface = rgb(28, 72, 176),
	}),
}
MapLooks.BIOMES.land = table.clone(MapLooks.BIOMES.lagoon)
MapLooks.BIOMES.land.rough = 0

-- The water itself is muted: every biome's fog colours go UNDER_MUTE of the way to a grey as light, so the creatures
-- in it, whose colours the grade leaves as they were, stand out more (the user, 2026-11-07: "You can also make the
-- undersea more muted if you want", with "a bit more colour variance to each species while keeping them easily visible").
MapLooks.UNDER_MUTE = 0.25

local function mute(c: Color3, k: number): Color3
	local grey = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
	return Color3.new(c.R + (grey - c.R) * k, c.G + (grey - c.G) * k, c.B + (grey - c.B) * k)
end

for _, l in MapLooks.BIOMES do
	l.colour = mute(l.colour, MapLooks.UNDER_MUTE)
	l.decay = mute(l.decay, MapLooks.UNDER_MUTE)
end

-- How far a look dims with depth below its biome's usual depth: ambient and fog lightness
-- scale by this, and never drop below FLOOR.
MapLooks.DIM_START = 40 -- studs below sea level where dimming starts
MapLooks.DIM_FULL = 600 -- studs below sea level where it reaches FLOOR
MapLooks.FLOOR = 0.62

function MapLooks.lerp(a: Look, b: Look, t: number): Look
	local function n(x: number, y: number): number
		return x + (y - x) * t
	end
	return {
		density = n(a.density, b.density),
		offset = n(a.offset, b.offset),
		colour = a.colour:Lerp(b.colour, t),
		decay = a.decay:Lerp(b.decay, t),
		glare = n(a.glare, b.glare),
		haze = n(a.haze, b.haze),
		tint = a.tint:Lerp(b.tint, t),
		saturation = n(a.saturation, b.saturation),
		contrast = n(a.contrast, b.contrast),
		brightness = n(a.brightness, b.brightness),
		ambient = a.ambient:Lerp(b.ambient, t),
		outdoorAmbient = a.outdoorAmbient:Lerp(b.outdoorAmbient, t),
		surface = a.surface:Lerp(b.surface, t),
		rough = n(a.rough, b.rough),
	}
end

function MapLooks.dim(l: Look, depth: number): Look
	local t = math.clamp((depth - MapLooks.DIM_START) / (MapLooks.DIM_FULL - MapLooks.DIM_START), 0, 1)
	local f = 1 - (1 - MapLooks.FLOOR) * t
	local function scale(c: Color3): Color3
		return Color3.new(c.R * f, c.G * f, c.B * f)
	end
	return {
		density = l.density,
		offset = l.offset,
		colour = scale(l.colour),
		decay = scale(l.decay),
		glare = l.glare,
		haze = l.haze,
		tint = l.tint,
		saturation = l.saturation,
		contrast = l.contrast,
		brightness = l.brightness,
		ambient = scale(l.ambient),
		outdoorAmbient = scale(l.outdoorAmbient),
		surface = l.surface,
		rough = l.rough,
	}
end

-- The place's one Atmosphere (Roblox renders only one) and the map's grade, made if missing.
function MapLooks.targets(lighting: Instance): (Atmosphere, ColorCorrectionEffect)
	local atmosphere = lighting:FindFirstChildOfClass("Atmosphere")
	if not atmosphere then
		local a = Instance.new("Atmosphere")
		a.Parent = lighting
		atmosphere = a
	end
	local grade = lighting:FindFirstChild("MapGrade") :: ColorCorrectionEffect?
	if not grade then
		local g = Instance.new("ColorCorrectionEffect")
		g.Name = "MapGrade"
		g.Parent = lighting
		grade = g
	end
	return atmosphere :: Atmosphere, grade :: ColorCorrectionEffect
end

function MapLooks.apply(lighting: Lighting, atmosphere: Atmosphere, grade: ColorCorrectionEffect, l: Look)
	atmosphere.Density = l.density
	atmosphere.Offset = l.offset
	atmosphere.Color = l.colour
	atmosphere.Decay = l.decay
	atmosphere.Glare = l.glare
	atmosphere.Haze = l.haze
	grade.TintColor = l.tint
	grade.Saturation = l.saturation
	grade.Contrast = l.contrast
	grade.Brightness = l.brightness
	lighting.Ambient = l.ambient
	lighting.OutdoorAmbient = l.outdoorAmbient
end

-- Sets the static lighting and a look, for edit mode and for play's first frame.
function MapLooks.applyStatic(lighting: Lighting, l: Look)
	for property, value in MapLooks.STATIC do
		(lighting :: any)[property] = value
	end
	pcall(function()
		(lighting :: any).PrioritizeLightingQuality = false -- decision D8: not Future lighting
	end)
	local atmosphere, grade = MapLooks.targets(lighting)
	MapLooks.apply(lighting, atmosphere, grade, l)
end

return MapLooks
