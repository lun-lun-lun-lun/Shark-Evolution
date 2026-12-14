--!strict
-- Spec: wiki/systems/map.md (Looks) and wiki/systems/water.md (Crossing the surface)
-- The map's version of the water look, with the bake-off Look's interface (init, setMode, zone,
-- sunlight, update), so UnderwaterFx and the rest of the water code use it unchanged.
--
-- Above water it shows the time of day's look. Under water it blends the looks of the four biome
-- cells round the camera (MapLooks.BIOMES), dims them with depth, and eases towards the result:
-- slowly across biomes, faster with depth. Atmosphere colour changes lag and show artefacts when
-- rushed (DevForum, 2026), so the look moves at most LOOK_HZ times a second and in small steps.
-- Crossing the surface switches at once behind a short blur, and moves the sun to where it looks
-- from under water, as the bake-off's Look does.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))
local MapData = require(Shared:WaitForChild("Map"):WaitForChild("MapData"))
local MapLooks = require(Shared.Map:WaitForChild("MapLooks"))

type LookRecord = MapLooks.Look

local LOOK_HZ = 12
local BIOME_TAU = 1.6 -- seconds for most of a change between biomes
local SEA_TAU = 2.5 -- seconds for most of a change in the sea's top colour
local CROSS_BLUR = TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local ZONE_FLOORS = { 40, 100 }
local ZONE_HYSTERESIS = 3
local WATER_INDEX = 1.33

local atmosphere: Atmosphere
local grade: ColorCorrectionEffect
local blur: BlurEffect
local side = 0
local zone = 0
local mode = "fake"
local current: LookRecord = MapLooks.ABOVE
local lastApply = 0
-- The look last written to Lighting. A blend eases towards its biome's look for ever and never quite arrives, so it
-- used to be written LOOK_HZ times a second however still the camera was: twelve properties of the Atmosphere, the
-- grade and Lighting, each of which has the engine light the scene again. One that's within LOOK_SAME of what's
-- already there (a quarter of one step of an 8-bit colour) isn't written; it's measured against what was written, not
-- the last blend, so a slow drift still goes out once it adds up.
local written: LookRecord? = nil
local LOOK_SAME = 0.001
local biomeName = "above"
-- The sea's top colour where the camera is, eased: Surface.setTopColour takes it.
local seaColour: Color3? = nil
local aboveLook: LookRecord = MapLooks.ABOVE
local nightScale = 1

local sunMoved = false
local realClock = 0
local realLatitude = 0
local realSun = Vector3.yAxis
local solvedClock: number? = nil
local solvedLatitude: number? = nil
local underClock = 0
local underLatitude = 0

local Look = {}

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

-- The biome code in the grid cell holding (x, z), as a name.
local rows = MapData.biomeRows
local cells = #rows
local function biomeCell(i: number, j: number): string
	i = math.clamp(i, 0, cells - 1)
	j = math.clamp(j, 0, cells - 1)
	return MapData.BIOMES[string.byte(rows[j + 1], i + 1) - 96] or "shelf"
end

local function inGrotto(p: Vector3): boolean
	local g = MapData.GROTTO
	local dx, dz = (p.X - g.x) / g.rx, (p.Z - g.z) / g.rz
	return dx * dx + dz * dz < 1 and p.Y < g.ceiling
end

-- The underwater look at a point: the four nearest biome cells blended by distance, then dimmed.
local function underwaterAt(p: Vector3): (LookRecord, string)
	local depth = MapData.SEA_LEVEL_Y - p.Y
	if inGrotto(p) then
		return MapLooks.dim(MapLooks.BIOMES.grotto, depth), "grotto"
	end
	local size = MapData.BIOME_CELL
	local fx = (p.X + MapData.HALF) / size - 0.5
	local fz = (p.Z + MapData.HALF) / size - 0.5
	local i, j = math.floor(fx), math.floor(fz)
	local tx, tz = fx - i, fz - j
	local names = { biomeCell(i, j), biomeCell(i + 1, j), biomeCell(i, j + 1), biomeCell(i + 1, j + 1) }
	local weights = { (1 - tx) * (1 - tz), tx * (1 - tz), (1 - tx) * tz, tx * tz }
	local best, bestW = names[1], -1
	local acc: LookRecord? = nil
	local total = 0
	for k = 1, 4 do
		local w = weights[k]
		if w > bestW then
			best, bestW = names[k], w
		end
		local l = MapLooks.BIOMES[names[k]] or MapLooks.BIOMES.shelf
		if acc == nil then
			acc = l
			total = w
		elseif w > 0 then
			total += w
			acc = MapLooks.lerp(acc, l, w / total)
		end
	end
	local result = MapLooks.dim(acc :: LookRecord, depth)
	return result, best
end

local function scaled(l: LookRecord, f: number): LookRecord
	if f >= 0.999 then
		return l
	end
	local function s(c: Color3): Color3
		return Color3.new(c.R * f, c.G * f, c.B * f)
	end
	local out = table.clone(l)
	out.colour = s(l.colour)
	out.decay = s(l.decay)
	out.ambient = s(l.ambient)
	out.outdoorAmbient = s(l.outdoorAmbient)
	return out
end

local function coloursApart(a: Color3, b: Color3): boolean
	return math.abs(a.R - b.R) > LOOK_SAME or math.abs(a.G - b.G) > LOOK_SAME or math.abs(a.B - b.B) > LOOK_SAME
end

-- Whether look `l` would show any different from the one last written.
local function looksApart(l: LookRecord): boolean
	local w = written
	return w == nil
		or math.abs(l.density - w.density) > LOOK_SAME
		or math.abs(l.offset - w.offset) > LOOK_SAME
		or math.abs(l.glare - w.glare) > LOOK_SAME
		or math.abs(l.haze - w.haze) > LOOK_SAME
		or math.abs(l.saturation - w.saturation) > LOOK_SAME
		or math.abs(l.contrast - w.contrast) > LOOK_SAME
		or math.abs(l.brightness - w.brightness) > LOOK_SAME
		or coloursApart(l.colour, w.colour)
		or coloursApart(l.decay, w.decay)
		or coloursApart(l.tint, w.tint)
		or coloursApart(l.ambient, w.ambient)
		or coloursApart(l.outdoorAmbient, w.outdoorAmbient)
end

local function write(l: LookRecord)
	written = l
	MapLooks.apply(Lighting, atmosphere, grade, l)
end

function Look.init()
	atmosphere, grade = MapLooks.targets(Lighting)
	Lighting.EnvironmentSpecularScale = MapLooks.STATIC.EnvironmentSpecularScale
	blur = Instance.new("BlurEffect")
	blur.Size = 0
	blur.Parent = Lighting
	current = aboveLook
	write(current)
end

function Look.setMode(newMode: string)
	mode = newMode
	side = 0
	zone = 0
	moveSun(false)
	current = aboveLook
	write(current)
end

-- The time of day sets the look above water and how much the deep looks dim at night.
function Look.setTimeOfDay(above: LookRecord, underwaterScale: number)
	aboveLook = above
	nightScale = underwaterScale
	lastApply = 0
end

function Look.zone(): number
	return zone
end

function Look.biome(): string
	return biomeName
end

function Look.seaColour(): Color3?
	return seaColour
end

-- How much the sea at (x, z) breaks into whitecaps: the biome's, from its cell.
function Look.roughness(x: number, z: number): number
	local size = MapData.BIOME_CELL
	local l = MapLooks.BIOMES[biomeCell(math.floor((x + MapData.HALF) / size), math.floor((z + MapData.HALF) / size))]
	return if l then l.rough else 1
end

function Look.sunlight(): (Vector3, number)
	local sun = if sunMoved then realSun else Lighting:GetSunDirection()
	if sun.Y <= 0 then
		return -Vector3.yAxis, 0
	end
	return refract(sun), math.min(sun.Y / 0.15, 1)
end

local function depthZone(depth: number, cur: number): number
	local result = 1
	for index, floor in ZONE_FLOORS do
		local edge = if cur > index then floor - ZONE_HYSTERESIS else floor + ZONE_HYSTERESIS
		if depth > edge then
			result = index + 1
		end
	end
	return result
end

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
	zone = if side > 0 then 0 else depthZone(WaterConfig.SEA_LEVEL_Y - cameraPosition.Y, zone)

	local now = os.clock()
	if crossing ~= 0 or now - lastApply >= 1 / LOOK_HZ then
		local dt = if lastApply == 0 then 1 else math.min(now - lastApply, 0.5)
		lastApply = now
		local target: LookRecord
		local l, name = underwaterAt(cameraPosition)
		seaColour = if seaColour then seaColour:Lerp(l.surface, 1 - math.exp(-dt / SEA_TAU)) else l.surface
		if side > 0 then
			target = aboveLook
			biomeName = "above"
		else
			target = scaled(l, nightScale)
			biomeName = name
		end
		if crossing ~= 0 then
			current = target
		else
			current = MapLooks.lerp(current, target, 1 - math.exp(-dt / BIOME_TAU))
		end
		if mode == "fake" and (crossing ~= 0 or looksApart(current)) then
			write(current)
		end
	end
	if crossing ~= 0 and mode == "fake" then
		moveSun(side < 0)
		blur.Size = 6
		TweenService:Create(blur, CROSS_BLUR, { Size = 0 }):Play()
	end
	return if mode == "fake" then crossing else 0
end

return Look
