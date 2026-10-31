--!strict
-- Spec: wiki/systems/water.md (Crossing the surface) and wiki/systems/rendering.md (Depth zones)
-- Switches between the above-water look and three underwater depth zones. Zone changes tween over
-- a second; crossing the surface switches at once, with a short blur pulse, and moves the sun to
-- where it looks from under water and back. The underwater values
-- were tuned on PC stills for colours that stay vibrant; tune them again on a phone screenshot.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))

type Preset = {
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
}

-- Above water: the place template's own Atmosphere values, the look every bake-off round so far was
-- judged with (the presets used to go to a second Atmosphere, which Roblox ignored).
local ABOVE: Preset = {
	density = 0.3,
	offset = 0.25,
	colour = Color3.fromRGB(199, 199, 199),
	decay = Color3.fromRGB(106, 112, 125),
	glare = 0,
	haze = 0,
	tint = Color3.new(1, 1, 1),
	saturation = 0.05,
	contrast = 0.02,
	brightness = 0,
	ambient = Color3.fromRGB(60, 64, 72),
	outdoorAmbient = Color3.fromRGB(128, 132, 140),
}

-- Fog targets step down in lightness by zone and never reach black. The fog takes its colour only
-- with Haze and Offset above 0: at 0 it stayed the sky's pale grey whatever its Color, and even a red
-- Color showed nothing (Studio, 2026-10-30). The grade stays close to neutral and adds saturation,
-- and the ambient light is only lightly blue, so sharks, fish and the seabed keep their colours up
-- close while the distance fades to turquoise and blue. A strong blue tint and blue ambient dyed
-- everything blue (2026-10-30).
local SUNLIT: Preset = {
	density = 0.36,
	offset = 0.2,
	colour = Color3.fromRGB(59, 184, 216),
	decay = Color3.fromRGB(30, 125, 184),
	glare = 0,
	haze = 1.6,
	tint = Color3.new(0.97, 1, 1),
	saturation = 0.18,
	contrast = 0.08,
	brightness = 0.03,
	ambient = Color3.fromRGB(95, 120, 130),
	outdoorAmbient = Color3.fromRGB(150, 175, 185),
}

local MIDDLE: Preset = {
	density = 0.4,
	offset = 0.25,
	colour = Color3.fromRGB(42, 155, 203),
	decay = Color3.fromRGB(24, 106, 166),
	glare = 0,
	haze = 1.8,
	tint = Color3.new(0.93, 0.98, 1),
	saturation = 0.12,
	contrast = 0.08,
	brightness = 0,
	ambient = Color3.fromRGB(70, 95, 115),
	outdoorAmbient = Color3.fromRGB(115, 145, 165),
}

local DEEP: Preset = {
	density = 0.45,
	offset = 0.3,
	colour = Color3.fromRGB(28, 111, 168),
	decay = Color3.fromRGB(15, 68, 121),
	glare = 0,
	haze = 2,
	tint = Color3.new(0.85, 0.93, 1),
	saturation = 0.05,
	contrast = 0.06,
	brightness = -0.02,
	ambient = Color3.fromRGB(45, 65, 90),
	outdoorAmbient = Color3.fromRGB(75, 100, 130),
}

local ZONE_PRESETS: { Preset } = { SUNLIT, MIDDLE, DEEP }
-- The floors of the sunlit and middle zones, in studs below sea level.
local ZONE_FLOORS = { 40, 100 }
local ZONE_HYSTERESIS = 3
local ZONE_TWEEN = TweenInfo.new(1, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
local BLUR_TWEEN = TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local WATER_INDEX = 1.33

local atmosphere: Atmosphere
local grade: ColorCorrectionEffect
local blur: BlurEffect
local side = 0 -- 1 above, -1 below, 0 not yet known
local zone = 0 -- 0 above water, then 1 sunlit, 2 middle, 3 deep
local mode = "fake"
-- Under water the sun is moved to where refraction puts it (see moveSun). The real sun's settings
-- and direction are kept meanwhile, and the settings that put it where it looks from under water
-- are solved once for each real setting.
local sunMoved = false
local realClock = 0
local realLatitude = 0
local realSun = Vector3.yAxis
local solvedClock: number? = nil
local solvedLatitude: number? = nil
local underClock = 0
local underLatitude = 0

local Look = {}

-- Sunlight's direction under water: the sun's, bent towards straight down by refraction (Snell's
-- law), so even a sun on the horizon lights the water at most 48.6° off vertical.
local function refract(sun: Vector3): Vector3
	local x = -sun.X / WATER_INDEX
	local z = -sun.Z / WATER_INDEX
	return Vector3.new(x, -math.sqrt(math.max(1 - x * x - z * z, 0)), z)
end

local function sunAt(clock: number, latitude: number): Vector3
	Lighting.ClockTime = clock
	Lighting.GeographicLatitude = latitude
	return Lighting:GetSunDirection()
end

-- The ClockTime and GeographicLatitude that put the sun in direction `target`: Gauss-Newton steps
-- from the given ones, reading the engine's sun direction back rather than assuming its model.
local function solveSun(target: Vector3, clock: number, latitude: number): (number, number)
	for _ = 1, 8 do
		local here = sunAt(clock, latitude)
		local miss = target - here
		if miss.Magnitude < 1e-4 then
			break
		end
		local byClock = (sunAt(clock + 0.01, latitude) - here) / 0.01
		local byLatitude = (sunAt(clock, latitude + 0.1) - here) / 0.1
		local a = byClock:Dot(byClock)
		local b = byClock:Dot(byLatitude)
		local d = byLatitude:Dot(byLatitude)
		local det = a * d - b * b
		if math.abs(det) < 1e-12 then
			break
		end
		local e = byClock:Dot(miss)
		local f = byLatitude:Dot(miss)
		clock = (clock + (d * e - b * f) / det) % 24
		latitude = math.clamp(latitude + (a * f - b * e) / det, -89, 89)
	end
	return clock, latitude
end

-- From under water the sun looks higher than it is, as Snell's window squeezes the whole sky into
-- a cone overhead, and sunlight under water runs along the refracted direction. Moving the sun
-- there under water makes shadows fall along the sun rays and puts the engine's sun where
-- UnderwaterFx draws its glow: before, the rays met 23° above the sun (2026-10-31). Client-side
-- only; the server's settings come back on surfacing.
local function moveSun(under: boolean)
	if under == sunMoved then
		return
	end
	if not under then
		Lighting.ClockTime = realClock
		Lighting.GeographicLatitude = realLatitude
		sunMoved = false
		return
	end
	realClock = Lighting.ClockTime
	realLatitude = Lighting.GeographicLatitude
	realSun = Lighting:GetSunDirection()
	if realSun.Y <= 0 then
		return
	end
	if solvedClock ~= realClock or solvedLatitude ~= realLatitude then
		underClock, underLatitude = solveSun(-refract(realSun), realClock, realLatitude)
		solvedClock = realClock
		solvedLatitude = realLatitude
	end
	Lighting.ClockTime = underClock
	Lighting.GeographicLatitude = underLatitude
	sunMoved = true
end

local function apply(preset: Preset, tweened: boolean)
	local atmosphereGoal = {
		Density = preset.density,
		Offset = preset.offset,
		Color = preset.colour,
		Decay = preset.decay,
		Glare = preset.glare,
		Haze = preset.haze,
	}
	local gradeGoal = {
		TintColor = preset.tint,
		Saturation = preset.saturation,
		Contrast = preset.contrast,
		Brightness = preset.brightness,
	}
	local lightingGoal = { Ambient = preset.ambient, OutdoorAmbient = preset.outdoorAmbient }
	if tweened then
		TweenService:Create(atmosphere, ZONE_TWEEN, atmosphereGoal):Play()
		TweenService:Create(grade, ZONE_TWEEN, gradeGoal):Play()
		TweenService:Create(Lighting, ZONE_TWEEN, lightingGoal):Play()
		return
	end
	for property, value in atmosphereGoal do
		(atmosphere :: any)[property] = value
	end
	for property, value in gradeGoal do
		(grade :: any)[property] = value
	end
	Lighting.Ambient = preset.ambient
	Lighting.OutdoorAmbient = preset.outdoorAmbient
end

local function depthZone(depth: number, current: number): number
	local result = 1
	for index, floor in ZONE_FLOORS do
		-- Hysteresis: a zone boundary moves away from the side the camera is already on.
		local edge = if current > index then floor - ZONE_HYSTERESIS else floor + ZONE_HYSTERESIS
		if depth > edge then
			result = index + 1
		end
	end
	return result
end

function Look.init()
	-- Reuse the place's Atmosphere: Roblox renders only one, and the place template already has one,
	-- so a second one created here was ignored and none of the presets' fog applied (2026-10-30).
	local existing = Lighting:FindFirstChildOfClass("Atmosphere")
	if existing then
		atmosphere = existing
	else
		atmosphere = Instance.new("Atmosphere")
		atmosphere.Parent = Lighting
	end
	grade = Instance.new("ColorCorrectionEffect")
	grade.Parent = Lighting
	blur = Instance.new("BlurEffect")
	blur.Size = 0
	blur.Parent = Lighting
	apply(ABOVE, false)
end

-- "fake" draws the underwater zones itself; "terrain" leaves the underwater look to Terrain water.
function Look.setMode(newMode: string)
	mode = newMode
	side = 0
	zone = 0
	moveSun(false)
	apply(ABOVE, false)
end

-- 0 above water, then 1 sunlit, 2 middle, 3 deep. Tracked in every mode.
function Look.zone(): number
	return zone
end

-- Which way sunlight runs under water (refracted, pointing down), and how much sun there is, 0 once
-- it has set. Worked out from the real sun's direction, even while the sun is moved.
function Look.sunlight(): (Vector3, number)
	local sun = if sunMoved then realSun else Lighting:GetSunDirection()
	if sun.Y <= 0 then
		return -Vector3.yAxis, 0
	end
	return refract(sun), math.min(sun.Y / 0.15, 1)
end

-- Returns -1 when the camera just went under, 1 when it just came up, otherwise 0.
function Look.update(cameraPosition: Vector3, surfaceY: number): number
	local height = cameraPosition.Y - surfaceY
	local crossing = 0
	if side == 0 then
		side = if height >= 0 then 1 else -1
	elseif side > 0 and height < -WaterConfig.CROSSING_HYSTERESIS then
		side = -1
		crossing = -1
	elseif side < 0 and height > WaterConfig.CROSSING_HYSTERESIS then
		side = 1
		crossing = 1
	end

	local nextZone = if side > 0 then 0 else depthZone(WaterConfig.SEA_LEVEL_Y - cameraPosition.Y, zone)
	if nextZone ~= zone then
		local crossed = zone == 0 or nextZone == 0
		zone = nextZone
		if mode == "fake" then
			apply(if zone == 0 then ABOVE else ZONE_PRESETS[zone], not crossed)
			moveSun(zone > 0)
		end
	end
	if crossing ~= 0 and mode == "fake" then
		blur.Size = 6
		TweenService:Create(blur, BLUR_TWEEN, { Size = 0 }):Play()
	end
	return if mode == "fake" then crossing else 0
end

return Look
