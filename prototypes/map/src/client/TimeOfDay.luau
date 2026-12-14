--!strict
-- Spec: wiki/systems/map.md (Sky and time of day)
-- A few time-of-day presets instead of a running clock (the research report: ClockTime never
-- advances by itself, sun shadows step as it moves, and the underwater sun would need solving
-- again every frame). Each sets the sun, the light's tint and the above-water look, and how much
-- the underwater looks dim, so the deep's glow takes over at night.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MapLooks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Map"):WaitForChild("MapLooks"))

local rgb = Color3.fromRGB

type Preset = {
	name: string,
	clock: number,
	brightness: number,
	colorShiftTop: Color3,
	above: MapLooks.Look,
	underwater: number,
}

local function above(overrides: { [string]: any }): MapLooks.Look
	local l = table.clone(MapLooks.ABOVE)
	for k, v in overrides do
		(l :: any)[k] = v
	end
	return l
end

local PRESETS: { Preset } = {
	{
		name = "Day",
		clock = 14.3,
		brightness = 2.6,
		colorShiftTop = rgb(18, 12, 0),
		above = MapLooks.ABOVE,
		underwater = 1,
	},
	{
		name = "Golden hour",
		clock = 17.7,
		brightness = 2.2,
		colorShiftTop = rgb(70, 34, 0),
		above = above({
			colour = rgb(255, 210, 168),
			decay = rgb(226, 136, 104),
			glare = 0.7,
			haze = 1.4,
			ambient = rgb(112, 96, 92),
			outdoorAmbient = rgb(196, 160, 140),
			saturation = 0.14,
		}),
		underwater = 0.82,
	},
	{
		name = "Night",
		clock = 0.6,
		brightness = 1.1,
		colorShiftTop = rgb(0, 0, 10),
		above = above({
			colour = rgb(74, 96, 138),
			decay = rgb(46, 62, 104),
			glare = 0,
			haze = 0.3,
			density = 0.16,
			offset = 0.4,
			ambient = rgb(54, 60, 92),
			outdoorAmbient = rgb(64, 74, 116),
			saturation = -0.12,
			brightness = -0.02,
		}),
		underwater = 0.55,
	},
	{
		name = "Dawn",
		clock = 6.4,
		brightness = 1.8,
		colorShiftTop = rgb(44, 20, 30),
		above = above({
			colour = rgb(232, 200, 216),
			decay = rgb(150, 140, 194),
			glare = 0.45,
			haze = 1.3,
			ambient = rgb(98, 94, 112),
			outdoorAmbient = rgb(162, 150, 172),
		}),
		underwater = 0.8,
	},
}

local TimeOfDay = {}

local index = 1
local look: any = nil

function TimeOfDay.init(lookModule: any)
	look = lookModule
	TimeOfDay.apply(1)
end

-- The sky is half of how the sea looks, so each time of day has its own painted one.
local function setSky(name: string)
	local faces = MapLooks.SKIES[name]
	if not faces then
		return
	end
	local sky = Lighting:FindFirstChildOfClass("Sky")
	if not sky then
		local made = Instance.new("Sky")
		made.Parent = Lighting
		sky = made
	end
	assert(sky)
	sky.SkyboxBk = faces.Bk
	sky.SkyboxFt = faces.Ft
	sky.SkyboxLf = faces.Lf
	sky.SkyboxRt = faces.Rt
	sky.SkyboxUp = faces.Up
	sky.SkyboxDn = faces.Dn
end

function TimeOfDay.apply(i: number)
	index = (i - 1) % #PRESETS + 1
	local p = PRESETS[index]
	setSky(p.name)
	Lighting.ClockTime = p.clock
	Lighting.Brightness = p.brightness
	Lighting.ColorShift_Top = p.colorShiftTop
	if look then
		look.setTimeOfDay(p.above, p.underwater)
		look.setMode("fake") -- re-reads the sun from the new clock
	end
end

function TimeOfDay.next()
	TimeOfDay.apply(index + 1)
end

function TimeOfDay.name(): string
	return PRESETS[index].name
end

return TimeOfDay
