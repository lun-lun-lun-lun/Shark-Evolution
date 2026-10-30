--!strict
-- Spec: wiki/systems/water.md (Crossing the surface) and wiki/systems/rendering.md (Depth zones)
-- Switches between the above-water look and three underwater depth zones. Zone changes tween over
-- a second; crossing the surface switches at once, with a short blur pulse. The values are
-- untested starting points from the water research report, to tune on a phone screenshot.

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

local ABOVE: Preset = {
	density = 0.3,
	offset = 0.25,
	colour = Color3.fromRGB(199, 210, 225),
	decay = Color3.fromRGB(106, 120, 140),
	glare = 0.4,
	haze = 1.2,
	tint = Color3.new(1, 1, 1),
	saturation = 0.05,
	contrast = 0.02,
	brightness = 0,
	ambient = Color3.fromRGB(60, 64, 72),
	outdoorAmbient = Color3.fromRGB(128, 132, 140),
}

-- Fog targets step down in lightness by zone and never reach black; the tint cuts red first but
-- keeps it at 0.4 or more so blood and food fish still read.
local SUNLIT: Preset = {
	density = 0.4,
	offset = 0,
	colour = Color3.fromHex("2C9ED8"),
	decay = Color3.fromHex("1B5FAA"),
	glare = 0,
	haze = 0,
	tint = Color3.new(0.85, 0.97, 1),
	saturation = 0,
	contrast = 0.03,
	brightness = 0.02,
	ambient = Color3.fromRGB(40, 90, 120),
	outdoorAmbient = Color3.fromRGB(80, 140, 175),
}

local MIDDLE: Preset = {
	density = 0.46,
	offset = 0,
	colour = Color3.fromHex("1B5FAA"),
	decay = Color3.fromHex("123A78"),
	glare = 0,
	haze = 0,
	tint = Color3.new(0.6, 0.85, 1),
	saturation = -0.05,
	contrast = 0.04,
	brightness = 0,
	ambient = Color3.fromRGB(30, 65, 100),
	outdoorAmbient = Color3.fromRGB(60, 105, 150),
}

local DEEP: Preset = {
	density = 0.52,
	offset = 0,
	colour = Color3.fromHex("123A78"),
	decay = Color3.fromHex("0A1A3D"),
	glare = 0,
	haze = 0,
	tint = Color3.new(0.4, 0.65, 0.9),
	saturation = -0.15,
	contrast = -0.03,
	brightness = -0.02,
	ambient = Color3.fromRGB(20, 40, 70),
	outdoorAmbient = Color3.fromRGB(40, 70, 110),
}

local ZONE_PRESETS: { Preset } = { SUNLIT, MIDDLE, DEEP }
-- The floors of the sunlit and middle zones, in studs below sea level.
local ZONE_FLOORS = { 40, 100 }
local ZONE_HYSTERESIS = 3
local ZONE_TWEEN = TweenInfo.new(1, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
local BLUR_TWEEN = TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local atmosphere: Atmosphere
local grade: ColorCorrectionEffect
local blur: BlurEffect
local side = 0 -- 1 above, -1 below, 0 not yet known
local zone = 0 -- 0 above water, then 1 sunlit, 2 middle, 3 deep
local mode = "fake"

local Look = {}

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
	atmosphere = Instance.new("Atmosphere")
	atmosphere.Parent = Lighting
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
	apply(ABOVE, false)
end

-- 0 above water, then 1 sunlit, 2 middle, 3 deep. Tracked in every mode.
function Look.zone(): number
	return zone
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
		end
	end
	if crossing ~= 0 and mode == "fake" then
		blur.Size = 6
		TweenService:Create(blur, BLUR_TWEEN, { Size = 0 }):Play()
	end
	return if mode == "fake" then crossing else 0
end

return Look
