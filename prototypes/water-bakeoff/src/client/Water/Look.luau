--!strict
-- Spec: wiki/systems/water.md (Crossing the surface)
-- Switches between the above-water and underwater looks when the camera crosses the drawn surface.
-- Both presets are placeholders until the rendering page designs them.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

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

local BELOW: Preset = {
	density = 0.42,
	offset = 0,
	colour = Color3.fromRGB(20, 78, 108),
	decay = Color3.fromRGB(8, 40, 64),
	glare = 0,
	haze = 0,
	tint = Color3.fromRGB(170, 222, 255),
	saturation = -0.08,
	contrast = 0.06,
	brightness = 0.02,
	ambient = Color3.fromRGB(40, 80, 100),
	outdoorAmbient = Color3.fromRGB(70, 120, 150),
}

local atmosphere: Atmosphere
local grade: ColorCorrectionEffect
local side = 0 -- 1 above, -1 below, 0 not yet known
local mode = "fake"

local Look = {}

local function apply(preset: Preset)
	atmosphere.Density = preset.density
	atmosphere.Offset = preset.offset
	atmosphere.Color = preset.colour
	atmosphere.Decay = preset.decay
	atmosphere.Glare = preset.glare
	atmosphere.Haze = preset.haze
	grade.TintColor = preset.tint
	grade.Saturation = preset.saturation
	grade.Contrast = preset.contrast
	grade.Brightness = preset.brightness
	Lighting.Ambient = preset.ambient
	Lighting.OutdoorAmbient = preset.outdoorAmbient
end

function Look.init()
	atmosphere = Instance.new("Atmosphere")
	atmosphere.Parent = Lighting
	grade = Instance.new("ColorCorrectionEffect")
	grade.Parent = Lighting
	apply(ABOVE)
end

-- "fake" switches looks at the surface; "terrain" leaves the underwater look to Terrain water.
function Look.setMode(newMode: string)
	mode = newMode
	side = 0
	apply(ABOVE)
end

-- Returns -1 when the camera just went under, 1 when it just came up, otherwise 0.
function Look.update(cameraPosition: Vector3, surfaceY: number): number
	if mode ~= "fake" then
		return 0
	end
	local height = cameraPosition.Y - surfaceY
	if side == 0 then
		side = if height >= 0 then 1 else -1
		apply(if side > 0 then ABOVE else BELOW)
		return 0
	elseif side > 0 and height < -WaterConfig.CROSSING_HYSTERESIS then
		side = -1
		apply(BELOW)
		return -1
	elseif side < 0 and height > WaterConfig.CROSSING_HYSTERESIS then
		side = 1
		apply(ABOVE)
		return 1
	end
	return 0
end

return Look
