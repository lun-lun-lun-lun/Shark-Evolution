--!strict
-- Spec: wiki/systems/fish-simulation.md (Laying out schools, Habitats)
-- Lays the calm schools out once as the server starts, each in its habitat (open water clear of the seabed, walls and
-- the swell; the seabed; the surface; the air; the beach), round the start and the landmarks, over a grid of the
-- whole sea, and the rare giants wherever they live, unless the map says not to (the test tank); adds the ones
-- Studio's spawner asks for; and sends every player all the records as they join, in chunks, nearest the start
-- first. Schools are never stepped. No school is laid on a path that takes any of its fish through the world: each
-- path is walked once, as it's laid, with the box its fish fill looked up in the world all the way round.
-- The server keeps the records it sent, unpacked from the same buffer, so it computes exactly what clients draw when
-- bites need checking.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CalmSchool = require(Shared.Fish.CalmSchool)
local FishConfig = require(Shared.Fish.FishConfig)
local SchoolCodec = require(Shared.Fish.SchoolCodec)
local SchoolGrid = require(Shared.Fish.SchoolGrid)
local MovementConfig = require(Shared.Movement.MovementConfig)
local WaterConfig = require(Shared.Water.WaterConfig)
local Net = require(script.Parent.Parent.Net.Blink)

local C = FishConfig
local SEA = WaterConfig.SEA_LEVEL_Y
local DEPTH_LIMIT = 2000 -- studs of ray under sea level to find a seabed by

local FishService = {}

FishService.records = {} :: { CalmSchool.Record }
FishService.schools = {} :: { CalmSchool.School }
-- The school with each id (ids are 1 to #records, in payload order).
FishService.byId = {} :: { [number]: CalmSchool.School }
-- Whether life is laid out by itself, and hunters sent: false on a map whose MapData.SPAWNS is false (the test tank).
FishService.autoSpawn = true

-- What joining players are sent: every record, its alive mask kept current as fish are eaten and come back, and
-- the order records go out in (their ids, nearest where sharks start first). `generation` counts sets of schools,
-- so a send still under way stops when the set changes.
local payload: buffer = buffer.create(0)
local sendOrder: { number } = {}
local generation = 0
local cleared: { () -> () } = {}
-- The schools filed by where their fish can be (SchoolGrid), for finding the ones near a shark without looking at all.
local grid = SchoolGrid.new(C.VIEW_CELL)
local gridSeen: { number } = {}
local gridMark = 0
local scatterRng = Random.new()
local f32 = buffer.create(4)

-- The map prototype's data, when the place has the map (prototypes/map): its biomes, spawn and landmarks.
type MapInfo = {
	HALF: number,
	BIOME_CELL: number,
	BIOMES: { string },
	biomeRows: { string },
	SPAWN: Vector3,
	LANDMARKS: { [string]: Vector3 },
	SPAWNS: boolean?, -- false: lay out no life and send no hunters; the spawner adds them
}

local function mapInfo(): MapInfo?
	local folder = Shared:FindFirstChild("Map")
	local module = folder and folder:FindFirstChild("MapData")
	if module and module:IsA("ModuleScript") then
		local ok, data = pcall(function()
			return (require :: any)(module)
		end)
		if ok and type(data) == "table" and data.biomeRows then
			return data :: MapInfo
		end
	end
	return nil
end

-- The map's data, once the server has started (nil in a place without the map).
local currentMap: MapInfo? = nil

local function biomeAt(map: MapInfo?, x: number, z: number): string?
	if not map then
		return nil
	end
	local rows = map.biomeRows
	local i = math.clamp(math.floor((x + map.HALF) / map.BIOME_CELL), 0, #rows[1] - 1)
	local j = math.clamp(math.floor((z + map.HALF) / map.BIOME_CELL), 0, #rows - 1)
	return map.BIOMES[string.byte(rows[j + 1], i + 1) - 96]
end

local rayParams = RaycastParams.new()
local overlapParams = OverlapParams.new()
local walkPos: { Vector3 } = {}
local walkDir: { Vector3 } = {}

-- Whether anything of the world that stops a shark lies in a box.
local function solidIn(frame: CFrame, size: Vector3): boolean
	for _, part in workspace:GetPartBoundsInBox(frame, size, overlapParams) do
		if part.CanCollide then
			return true
		end
	end
	return false
end

-- The box a fish of a school fills, drawn `scale` times its species' size, at `position` heading `heading`: CLEAR_BODY
-- of its drawn body (brushing past something isn't going through it), grown by `margin` studs each way. One that
-- walks a beach stands on `position`, and is taken from CLEAR_STEP over the highest the ground along its path may be
-- (BEACH_BAND over its middle: a beach slopes, and what walks it isn't going through the sand).
local function bodyBox(
	school: CalmSchool.School,
	scale: number,
	position: Vector3,
	heading: Vector3,
	margin: Vector3
): (CFrame, Vector3)
	local species = school.species
	local drawn = CalmSchool.drawnLength(species) * scale
	local size = species.standIn * (drawn * C.CLEAR_BODY) + margin
	local way = heading
	if school.flat then
		local level = Vector3.new(heading.X, 0, heading.Z)
		way = if level.Magnitude > 1e-3 then level.Unit else Vector3.new(0, 0, -1)
	end
	local up = Vector3.yAxis - way * way.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	local at = position
	if species.habitat == "beach" then
		at += Vector3.new(0, 0.5 * size.Y + C.BEACH_BAND + C.CLEAR_STEP, 0)
	end
	return CFrame.lookAt(at, at + way, up), size
end

-- How many of `samples` looks round a school's lap find one of its fish in the world, and how many looks there
-- were: each fish's own box, where it is then. (For checking what's been laid out: laying out uses pathFree.)
function FishService.clipping(school: CalmSchool.School, samples: number): (number, number)
	local w = math.abs(school.omega)
	local lap = if w > 1e-6 then 2 * math.pi / w else 60
	local from = school.record.spawnTime
	local inside, looked = 0, 0
	for k = 0, samples - 1 do
		CalmSchool.evaluate(school, from + lap * k / samples, walkPos, walkDir)
		for i = 1, school.count do
			looked += 1
			if solidIn(bodyBox(school, school.scale[i], walkPos[i], walkDir[i], Vector3.zero)) then
				inside += 1
			end
		end
	end
	return inside, looked
end

-- Whether a school's path keeps every fish of it out of the world all the way round: walked at enough points that
-- a body overlaps the last, each fish's box there grown by what the walk can't see. Sideways: how far it wanders,
-- and how far its ends swing out between two looks as it turns with its path (half its length times the turn, plus
-- the path's own bow; looked at more often where that's more than a quarter of its width). Up and down: its
-- wander and how far its path climbs between looks, or for what rides the surface the whole swell, which has it
-- at a different height every lap. Along: how far it is to the next look.
local function pathFree(school: CalmSchool.School): boolean
	local record = school.record
	local species = school.species
	local drawn = CalmSchool.drawnLength(species)
	local rx, rz = record.radiusX, record.radiusZ
	local length = 2 * math.pi * math.sqrt(0.5 * (rx * rx + rz * rz))
	local samples = math.clamp(math.ceil(length / math.max(0.5 * drawn, 1)), C.PATH_SAMPLES, C.CLEAR_SAMPLES)
	local body = species.standIn * (drawn * C.CLEAR_BODY)
	-- (the tightest its path turns: an ellipse's least radius of curvature)
	local tight = math.max(math.min(rx, rz) ^ 2 / math.max(rx, rz, 1e-3), 1)
	local function swingAt(looks: number): number
		local step = length / looks
		return 0.25 * body.Z * step / tight + step * step / (8 * tight)
	end
	while samples < C.CLEAR_SAMPLES and swingAt(samples) > 0.25 * body.X + 0.5 do
		samples = math.min(2 * samples, C.CLEAR_SAMPLES)
	end
	local w = math.abs(school.omega)
	local lap = if w > 1e-6 then 2 * math.pi / w else 60
	-- (what the walk's own steps would miss along the way goes on the box's length)
	local gap = math.max(length / samples - 0.5 * drawn, 0)
	local wander = school.wander
	local lift = if school.surface
		then WaterConfig.SWELL_MAX_AMPLITUDE
		elseif school.flat then 0
		else 0.6 * wander + record.rise * math.pi / samples
	local margin = Vector3.new(2 * (wander + swingAt(samples)), 2 * lift, 2 * wander + gap)
	for k = 0, samples - 1 do
		CalmSchool.evaluate(school, record.spawnTime + lap * k / samples, walkPos, walkDir)
		for i = 1, school.count do
			if solidIn(bodyBox(school, school.scale[i], walkPos[i], walkDir[i], margin)) then
				return false
			end
		end
	end
	return true
end

-- The seabed's height under (x, z): the first thing a ray from just under the sea meets, or DEPTH_LIMIT down.
local function floorAt(x: number, z: number): number
	local hit = workspace:Raycast(Vector3.new(x, SEA - 0.5, z), Vector3.new(0, -DEPTH_LIMIT, 0), rayParams)
	return if hit then hit.Position.Y else SEA - DEPTH_LIMIT
end

local function habitatOf(species: FishConfig.Species): string
	return species.habitat or "sea"
end

-- A species of one of `habitats` that lives in `biome` (any, off the map), picked by weight. Rare species are placed
-- by their own pass.
local function pickSpecies(rng: Random, biome: string?, habitats: { [string]: boolean }): string?
	local total = 0
	for _, name in C.ORDER do
		local species = C.SPECIES[name]
		if not species.rare and habitats[habitatOf(species)] and (not biome or table.find(species.biomes, biome)) then
			total += species.weight
		end
	end
	if total <= 0 then
		return nil
	end
	local pick = rng:NextNumber() * total
	for _, name in C.ORDER do
		local species = C.SPECIES[name]
		if not species.rare and habitats[habitatOf(species)] and (not biome or table.find(species.biomes, biome)) then
			pick -= species.weight
			if pick <= 0 then
				return name
			end
		end
	end
	return nil
end

-- The ground under (x, z) from `from` down: the first thing a ray meets, or DEPTH_LIMIT under the sea.
local function groundAt(x: number, z: number, from: number): number
	local hit = workspace:Raycast(Vector3.new(x, from, z), Vector3.new(0, SEA - DEPTH_LIMIT - from, 0), rayParams)
	return if hit then hit.Position.Y else SEA - DEPTH_LIMIT
end

-- The point at angle a round a path's ellipse, at the centre's height.
local function pathPoint(center: Vector3, radiusX: number, radiusZ: number, yaw: number, a: number): Vector3
	local cy, sy = math.cos(yaw), math.sin(yaw)
	local lx, lz = radiusX * math.cos(a), radiusZ * math.sin(a)
	return center + Vector3.new(lx * cy - lz * sy, 0, lx * sy + lz * cy)
end

-- Whether a path round `center` stays in open water all the way: nothing between the centre and each sample, the
-- seabed far enough under it (or, for seabed schools, close enough), and the surface far enough over it.
local function pathClear(
	center: Vector3,
	radiusX: number,
	radiusZ: number,
	rise: number,
	yaw: number,
	height: number,
	hover: number?
): boolean
	local cy, sy = math.cos(yaw), math.sin(yaw)
	for k = 0, C.PATH_SAMPLES - 1 do
		local a = 2 * math.pi * k / C.PATH_SAMPLES
		local lx, lz = radiusX * math.cos(a), radiusZ * math.sin(a)
		local sample = center + Vector3.new(lx * cy - lz * sy, 0, lx * sy + lz * cy)
		if workspace:Raycast(center, sample - center, rayParams) then
			return false
		end
		if sample.Y + rise + height > SEA - C.SURFACE_CLEARANCE then
			return false
		end
		local floor = floorAt(sample.X, sample.Z)
		if hover then
			if math.abs(sample.Y - height - hover - floor) > C.FLOOR_BAND then
				return false
			end
		elseif floor > sample.Y - rise - height - C.FLOOR_CLEARANCE then
			return false
		end
	end
	return true
end

-- On the surface: nothing in the way at the waterline, and at least `need` studs of sea all the way round.
local function surfaceClear(center: Vector3, radiusX: number, radiusZ: number, yaw: number, need: number): boolean
	local waterline = Vector3.new(center.X, SEA - 1, center.Z)
	for k = 0, C.PATH_SAMPLES - 1 do
		local sample = pathPoint(waterline, radiusX, radiusZ, yaw, 2 * math.pi * k / C.PATH_SAMPLES)
		if workspace:Raycast(waterline, sample - waterline, rayParams) or floorAt(sample.X, sample.Z) > SEA - need then
			return false
		end
	end
	return true
end

-- In the air: nothing between the centre and the path, and the ground AIR_CLEARANCE under it all the way round.
local function airClear(center: Vector3, radiusX: number, radiusZ: number, yaw: number): boolean
	for k = 0, C.PATH_SAMPLES - 1 do
		local sample = pathPoint(center, radiusX, radiusZ, yaw, 2 * math.pi * k / C.PATH_SAMPLES)
		if
			workspace:Raycast(center, sample - center, rayParams)
			or groundAt(sample.X, sample.Z, sample.Y) > sample.Y - C.AIR_CLEARANCE
		then
			return false
		end
	end
	return true
end

-- On the beach: dry ground within BEACH_BAND of the centre's all the way round, and nothing to walk into.
local function beachClear(center: Vector3, radiusX: number, radiusZ: number, yaw: number): boolean
	local eye = center + Vector3.new(0, 2.5, 0)
	for k = 0, C.PATH_SAMPLES - 1 do
		local sample = pathPoint(center, radiusX, radiusZ, yaw, 2 * math.pi * k / C.PATH_SAMPLES)
		local ground = groundAt(sample.X, sample.Z, SEA + C.BEACH_PROBE)
		if math.abs(ground - center.Y) > C.BEACH_BAND or ground < SEA + C.BEACH_LOW then
			return false
		end
		if workspace:Raycast(eye, sample + Vector3.new(0, 2.5, 0) - eye, rayParams) then
			return false
		end
	end
	return true
end

-- Whether open sea lies within BEACH_REACH of (x, z) in any of eight directions.
local function nearWater(x: number, z: number): boolean
	for k = 0, 7 do
		local a = k * math.pi / 4
		if floorAt(x + C.BEACH_REACH * math.cos(a), z + C.BEACH_REACH * math.sin(a)) < SEA - 1 then
			return true
		end
	end
	return false
end

-- A school of `name` round (x, z) in its habitat, or nil if the spot doesn't suit it: in open water, on the seabed,
-- riding the surface, in the air, or on the beach.
local function place(rng: Random, name: string, x: number, z: number): CalmSchool.Record?
	local species = C.SPECIES[name]
	local habitat = habitatOf(species)
	local count = rng:NextInteger(species.count[1], species.count[2])
	local height = CalmSchool.height(species, count)
	local hover = species.floor
	local center: Vector3
	local top, bottom = 0, 0
	if habitat == "surface" then
		if floorAt(x, z) > SEA - math.max(C.SURFACE_WATER, 0.15 * species.length) then
			return nil
		end
		center = Vector3.new(x, SEA + (species.surface or 0), z)
	elseif habitat == "air" then
		local band = species.air or { 20, 60 }
		bottom, top = SEA + band[1], SEA + band[2]
		center = Vector3.new(x, bottom + (top - bottom) * rng:NextNumber(), z)
	elseif habitat == "beach" then
		local ground = groundAt(x, z, SEA + C.BEACH_PROBE)
		if ground < SEA + C.BEACH_LOW or ground > SEA + C.BEACH_HIGH or not nearWater(x, z) then
			return nil
		end
		center = Vector3.new(x, ground, z)
	else
		local floor = floorAt(x, z)
		if floor > SEA - C.MIN_WATER then
			return nil
		end
		top = SEA - math.max(species.depth[1], C.SURFACE_CLEARANCE) - height
		bottom = math.max(SEA - species.depth[2], floor + C.FLOOR_CLEARANCE + height)
		if hover then
			bottom = floor + hover + height
			top = math.min(top, bottom)
		end
		if bottom > top then
			return nil
		end
		center = Vector3.new(x, bottom + (top - bottom) * rng:NextNumber(), z)
	end
	local radius = species.path[1] + (species.path[2] - species.path[1]) * rng:NextNumber()
	local radiusX = radius * (0.75 + 0.5 * rng:NextNumber())
	local radiusZ = radius * (0.75 + 0.5 * rng:NextNumber())
	local yaw = 2 * math.pi * rng:NextNumber()
	local room = math.max(math.min(top - center.Y, center.Y - bottom), 0)
	for _ = 1, C.PATH_TRIES do
		local rise = 0
		local clear
		if habitat == "surface" then
			clear = surfaceClear(center, radiusX, radiusZ, yaw, math.max(C.SURFACE_WATER, 0.15 * species.length))
		elseif habitat == "air" then
			rise = math.min(C.RISE * math.max(radiusX, radiusZ), room)
			clear = airClear(center, radiusX, radiusZ, yaw)
		elseif habitat == "beach" then
			clear = beachClear(center, radiusX, radiusZ, yaw)
		else
			rise = if hover then 0 else math.min(C.RISE * math.max(radiusX, radiusZ), room)
			clear = pathClear(center, radiusX, radiusZ, rise, yaw, height, hover)
		end
		if clear then
			local speed = species.speed * species.length * (0.85 + 0.3 * rng:NextNumber())
			local record: CalmSchool.Record = {
				id = 0,
				species = name,
				count = count,
				seed = rng:NextInteger(0, 0xFFFFFFFF),
				spawnTime = workspace:GetServerTimeNow(),
				center = center,
				radiusX = radiusX,
				radiusZ = radiusZ,
				rise = rise,
				yaw = yaw,
				speed = if rng:NextNumber() < 0.5 then speed else -speed,
				alive = CalmSchool.fullMask(count),
			}
			-- And nothing of it goes through the world on the way round.
			if pathFree(CalmSchool.new(record)) then
				return record
			end
		end
		radiusX *= C.PATH_SHRINK
		radiusZ *= C.PATH_SHRINK
	end
	return nil
end

-- The habitats each pass places.
local WATER = { sea = true, surface = true }
local SEA_ONLY = { sea = true }
local SURFACE = { surface = true }
local AIR = { air = true }
local BEACH = { beach = true }
local EVERYWHERE = { sea = true, surface = true, air = true }

-- One school of one of `habitats` at a spot from `spot()`, trying `tries` spots; true if one was placed. Land takes
-- only beach and air life; the sea takes everything else.
local function fill(
	rng: Random,
	map: MapInfo?,
	out: { CalmSchool.Record },
	habitats: { [string]: boolean },
	tries: number,
	spot: () -> (number, number)
): boolean
	for _ = 1, tries do
		if #out >= C.MAX_SCHOOLS then
			return false
		end
		local x, z = spot()
		local biome = biomeAt(map, x, z)
		local onLand = biome == "land"
		if onLand and not (habitats.beach or habitats.air) or not onLand and habitats.beach then
			continue
		end
		local allowed = habitats
		if onLand then
			allowed = { beach = habitats.beach, air = habitats.air }
		end
		local name = pickSpecies(rng, biome, allowed)
		local record = name and place(rng, name, x, z)
		if record then
			record.id = #out + 1
			table.insert(out, record)
			return true
		end
	end
	return false
end

-- Up to `wanted` schools within `radius` of `around`.
local function layOut(
	rng: Random,
	map: MapInfo?,
	out: { CalmSchool.Record },
	around: Vector3,
	radius: number,
	wanted: number,
	habitats: { [string]: boolean }
)
	local function spot(): (number, number)
		local r = radius * math.sqrt(rng:NextNumber())
		local a = 2 * math.pi * rng:NextNumber()
		return around.X + r * math.cos(a), around.Z + r * math.sin(a)
	end
	local placed, tries = 0, 0
	while placed < wanted and tries < wanted * 8 do
		tries += 1
		if fill(rng, map, out, habitats, 1, spot) then
			placed += 1
		end
	end
end

-- Marks fish i (1-based) of school `id` alive or not, keeps joiners' payload current, and tells every client, with
-- the UserId of the shark that ate it (0 for none: it came back, or got away).
function FishService.setAlive(id: number, i: number, alive: boolean, eater: number?)
	local school = FishService.byId[id]
	if not school or i < 1 or i > school.count then
		return
	end
	local record = school.record
	local mask = bit32.replace(record.alive, if alive then 1 else 0, i - 1)
	if mask == record.alive then
		return
	end
	record.alive = mask
	buffer.writeu32(payload, (id - 1) * SchoolCodec.RECORD_SIZE + 38, mask)
	Net.FishAlive.FireAll(id, mask, eater or 0)
end

-- The schools that could have a fish within `radius` studs of (x, z) sideways, into out[1..n] as their places in
-- FishService.schools, each once: with those drawn from far off (SchoolGrid's wide schools) that could have one there
-- scattered or shoved, body and all, and the few drawn from furthest (helicopters, ships, giants), which every query
-- gives. Returns n. Callers check each school's real distance.
function FishService.nearby(x: number, z: number, radius: number, out: { number }): number
	gridMark += 1
	return SchoolGrid.query(grid, x, z, radius, gridSeen, gridMark, out, 0)
end

-- x as it arrives through an f32, so the server scatters from the very numbers its clients get.
local function asSent(x: number): number
	buffer.writef32(f32, 0, x)
	return buffer.readf32(f32, 0)
end

-- The ways a scattering school's room is looked for, radians either side of straight away from the shark: its fish
-- fan out by SCATTER_SPREAD.
local SCATTER_FAN = { 0, 0.5, -0.5, 1, -1 }

-- A copy of a school for trying a scatter or a shove on before it's given: as the school is now, its scatter and its
-- shoves with it (weak: it goes with its school).
local trials: { [CalmSchool.School]: CalmSchool.School } = setmetatable({}, { __mode = "k" }) :: any
local function trialOf(school: CalmSchool.School): CalmSchool.School
	local trial = trials[school]
	if not trial then
		trial = CalmSchool.new(school.record)
		trials[school] = trial
	end
	-- (each shove copied too: trying one on must not touch the school's own)
	local pushes = school.pushes
	local copies: { [number]: CalmSchool.Push }? = nil
	if pushes then
		local made: { [number]: CalmSchool.Push } = {}
		for i, push in pushes do
			made[i] = table.clone(push)
		end
		copies = made
	end
	trial.pushes = copies
	trial.pushReach, trial.pushUntil = school.pushReach, school.pushUntil
	trial.scatterAt, trial.scatterReach = school.scatterAt, school.scatterReach
	for i = 1, school.count do
		trial.scatterX[i], trial.scatterZ[i] = school.scatterX[i], school.scatterZ[i]
	end
	return trial
end

-- A scatter is tried at most this many times shorter, each half the last, before the school stays where it is.
local SCATTER_HALVES = 3

-- Whether a school scattering from server time `at` keeps every live fish of it out of the world: each one's box
-- when it's furthest out (SCATTER_RISE), while it keeps away (to SCATTER_HOLD) and on its way back (to SCATTER_TIME).
local function scatterFree(school: CalmSchool.School, at: number): boolean
	local rise, hold, back = C.SCATTER_RISE, C.SCATTER_HOLD, C.SCATTER_TIME
	for _, after in { rise, (rise + hold) / 2, hold, hold + (back - hold) / 3, hold + 2 * (back - hold) / 3 } do
		CalmSchool.evaluate(school, at + after, walkPos, walkDir)
		for i = 1, school.count do
			if
				CalmSchool.alive(school, i)
				and solidIn(bodyBox(school, school.scale[i], walkPos[i], walkDir[i], Vector3.zero))
			then
				return false
			end
		end
	end
	return true
end

-- Scatters school `id` away from `origin`, a shark's mouth (fish-simulation, Scatter), if its species flees, a fish of it
-- is alive and it hasn't begun a scatter for SCATTER_COOLDOWN: from SCATTER_LEAD seconds on, here and on every client
-- (FishScatter). Its fish dart CalmSchool.scatterDistance, or less where the world is in the way (looked for along the
-- way, then walked), as little as not at all.
-- Returns whether it scattered.
function FishService.scatter(id: number, origin: Vector3): boolean
	local school = FishService.byId[id]
	if not school or school.record.alive == 0 or C.temper(school.record.species) ~= "flee" then
		return false
	end
	local at = workspace:GetServerTimeNow() + C.SCATTER_LEAD
	if at - school.scatterAt < C.SCATTER_COOLDOWN then
		return false
	end
	local from = Vector3.new(asSent(origin.X), asSent(origin.Y), asSent(origin.Z))
	local anchor = CalmSchool.anchor(school, at)
	local away = Vector3.new(anchor.X - from.X, 0, anchor.Z - from.Z)
	local distance = CalmSchool.scatterDistance(school.species)
	if away.Magnitude > 1e-3 then
		-- Its fish fan out about that way, each from its own place: nothing may be in the way of any of them, so the
		-- way's looked down at the school's middle, its top and its bottom, and to either side.
		local room = school.spread + school.bodyRadius
		local height = if school.flat then 0 else CalmSchool.height(school.species, school.count)
		local way = away.Unit
		local open = distance
		for _, turn in SCATTER_FAN do
			local c, s = math.cos(turn), math.sin(turn)
			local ray = Vector3.new(way.X * c - way.Z * s, 0, way.X * s + way.Z * c) * (distance + room)
			for lift = -1, 1 do
				local hit = workspace:Raycast(anchor + Vector3.new(0, lift * height, 0), ray, rayParams)
				if hit then
					open = math.min(open, math.max(hit.Distance - room, 0))
				end
			end
		end
		distance = open
	end
	distance = asSent(distance)
	local seed = scatterRng:NextInteger(0, 0xFFFFFFFF)
	-- Then walked, as a path is: each fish's own box out along its dart and back, on a copy of the school. With the
	-- world in one of them they dart half as far, and so on, down to not at all.
	if distance > 0 then
		local trial = trialOf(school)
		for halving = 1, SCATTER_HALVES + 1 do
			CalmSchool.scatter(trial, at, from, seed, distance)
			if scatterFree(trial, at) then
				break
			end
			distance = if halving > SCATTER_HALVES then 0 else asSent(distance / 2)
		end
	end
	CalmSchool.scatter(school, at, from, seed, distance)
	Net.FishScatter.FireAll(id, at, from.X, from.Y, from.Z, seed, distance)
	return true
end

-- A shove is tried at most this many times weaker, each half the last, before it's refused.
local PUSH_HALVES = 2
-- When a shoved fish is looked at, seconds after the shove: out to its furthest (1 / PUSH_RETURN) and on its way back.
local PUSH_LOOKS = { 0.4, 0.9, 1.6, 2.4, 3.2, 4.5, 6, 8, 11, 15 }

-- Whether fish `index` of a school, shoved at server time `at` as the school has it, keeps out of the world all the
-- way out and back: its own box, where its course and the shove together have it.
local function pushFree(school: CalmSchool.School, index: number, at: number): boolean
	local scale = school.scale[index]
	for _, after in PUSH_LOOKS do
		local position, heading = CalmSchool.fish(school, index, at + after)
		if solidIn(bodyBox(school, scale, position, heading, Vector3.zero)) then
			return false
		end
	end
	return true
end

-- Shoves fish `index` of school `id` off its place from server time `at`, `velocity` studs a second on top of however
-- it's moving off it already, though never faster than the faster of the two, nor further out once it's PUSH_FAR
-- off its place (fish-simulation, Shoves; a vehicle a shark pushes, destruction). And never into the world: with
-- something within how far that would carry it, it's shoved only as far as there's room for its body, and then
-- the whole of where the shove would take it, out and back as its course carries it on, is walked on a copy; with
-- the world in the way it's shoved half as hard, and so on, or not at all. Here and on every client (FishPush),
-- from the numbers as the message carries them. Returns whether it was shoved.
function FishService.push(id: number, index: number, at: number, velocity: Vector3): boolean
	local school = FishService.byId[id]
	if not school or index < 1 or index > school.count then
		return false
	end
	local from, moving = CalmSchool.pushed(school, index, at)
	local total = moving + velocity
	local most = math.max(velocity.Magnitude, moving.Magnitude)
	if total.Magnitude > most and total.Magnitude > 1e-6 then
		total = total.Unit * most
	end
	if from.Magnitude >= C.PUSH_FAR then
		-- far enough off its place: no further out (round, or back, it can still be shoved)
		local out = from.Unit
		total -= out * math.max(total:Dot(out), 0)
	end
	local fast = total.Magnitude
	if fast > 1e-3 then
		local carry = fast / (C.PUSH_RETURN * math.exp(1))
		local reach = school.bodyRadius * school.scale[index]
		local hit = workspace:Raycast((CalmSchool.fish(school, index, at)), total / fast * (carry + reach), rayParams)
		if hit then
			total *= math.max(hit.Distance - reach, 0) / carry
		end
	end
	from = Vector3.new(asSent(from.X), asSent(from.Y), asSent(from.Z))
	total = Vector3.new(asSent(total.X), asSent(total.Y), asSent(total.Z))
	if total.Magnitude < 1e-3 then
		return false -- no room to be shoved: it's left as it is
	end
	for halving = 0, PUSH_HALVES do
		-- (the copy as the school is now, then with this shove)
		local trial = trialOf(school)
		CalmSchool.push(trial, index, at, from, total)
		if pushFree(trial, index, at) then
			CalmSchool.push(school, index, at, from, total)
			Net.FishPush.FireAll(id, index, at, from.X, from.Y, from.Z, total.X, total.Y, total.Z)
			return true
		end
		if halving < PUSH_HALVES then
			total = Vector3.new(asSent(total.X / 2), asSent(total.Y / 2), asSent(total.Z / 2))
		end
	end
	return false
end

-- Tells a joining player of every fish shoved off its place now, so it has them where everyone else does.
local function sendPushes(player: Player)
	local now = workspace:GetServerTimeNow()
	for _, school in FishService.schools do
		local pushes = if now < school.pushUntil then school.pushes else nil
		if pushes then
			for index, push in pushes do
				local f, v = push.from, push.velocity
				Net.FishPush.Fire(player, school.record.id, index, push.at, f.X, f.Y, f.Z, v.X, v.Y, v.Z)
			end
		end
	end
end

-- Every school the world starts with.
local function layOutWorld(rng: Random, map: MapInfo?): { CalmSchool.Record }
	-- Busiest round the start and the landmarks; then a grid over the whole sea so nowhere is empty of life (its
	-- water, its surface, its sky and its beaches); then the rare giants, ships and aircraft, wherever they live.
	local laid: { CalmSchool.Record } = {}
	local spawn = if map then map.SPAWN else MovementConfig.SPAWN_CFRAME.Position
	layOut(rng, map, laid, spawn, C.SPAWN_RADIUS, C.SCHOOLS_AT_SPAWN, WATER)
	if map then
		local names = {}
		for name in map.LANDMARKS do
			table.insert(names, name)
		end
		table.sort(names)
		for _, name in names do
			layOut(rng, map, laid, map.LANDMARKS[name], C.LANDMARK_RADIUS, C.SCHOOLS_PER_LANDMARK, EVERYWHERE)
		end
	end
	local half = if map then map.HALF else 700
	local cells = math.ceil(2 * half / C.FILL_CELL)
	for j = 0, cells - 1 do
		for i = 0, cells - 1 do
			local x0, z0 = -half + i * C.FILL_CELL, -half + j * C.FILL_CELL
			local function spot(): (number, number)
				return x0 + rng:NextNumber() * C.FILL_CELL, z0 + rng:NextNumber() * C.FILL_CELL
			end
			fill(rng, map, laid, SEA_ONLY, C.FILL_TRIES, spot)
			if rng:NextNumber() < C.FILL_SURFACE then
				fill(rng, map, laid, SURFACE, C.FILL_TRIES, spot)
			end
			if rng:NextNumber() < C.FILL_AIR then
				fill(rng, map, laid, AIR, C.FILL_TRIES, spot)
			end
			for _ = 1, C.BEACH_PER_CELL do
				fill(rng, map, laid, BEACH, C.FILL_TRIES * 3, spot)
			end
		end
	end
	-- Rare species, then every species still short of MIN_EACH, anywhere in its biomes.
	local placedOf: { [string]: number } = {}
	for _, record in laid do
		placedOf[record.species] = (placedOf[record.species] or 0) + 1
	end
	for _, name in C.ORDER do
		local species = C.SPECIES[name]
		local wanted = if species.rare then species.rare else math.max(C.MIN_EACH - (placedOf[name] or 0), 0)
		local placed = 0
		for _ = 1, if wanted > 0 then C.RARE_TRIES else 0 do
			if placed >= wanted or #laid >= C.MAX_SCHOOLS then
				break
			end
			local x, z = rng:NextNumber(-half, half), rng:NextNumber(-half, half)
			local biome = biomeAt(map, x, z)
			if biome and not table.find(species.biomes, biome) then
				continue
			end
			local record = place(rng, name, x, z)
			if record then
				record.id = #laid + 1
				table.insert(laid, record)
				placed += 1
			end
		end
	end
	return laid
end

-- Every record's id, nearest `point` first.
local function orderFrom(point: Vector3): { number }
	local order, distance = {}, {}
	for k, record in FishService.records do
		order[k] = k
		distance[k] = (record.center - point).Magnitude
	end
	table.sort(order, function(a, b)
		return distance[a] < distance[b]
	end)
	return order
end

-- Makes `laid` the records every client draws and the server checks bites against, kept as clients decode them
-- (positions quantized), with ids in payload order.
local function adopt(laid: { CalmSchool.Record })
	payload = SchoolCodec.encode(laid)
	local records = SchoolCodec.decode(payload)
	local schools = {}
	table.clear(FishService.byId)
	grid = SchoolGrid.new(C.VIEW_CELL)
	table.clear(gridSeen)
	for k, record in records do
		assert(record.id == k, "school ids must follow payload order")
		local school = CalmSchool.new(record)
		table.insert(schools, school)
		FishService.byId[record.id] = school
		SchoolGrid.add(grid, k, school)
	end
	FishService.records = records
	FishService.schools = schools
	-- Nearest where sharks start first, so the fish round a joining player arrive first.
	sendOrder = orderFrom(if currentMap then currentMap.SPAWN else MovementConfig.SPAWN_CFRAME.Position)
	generation += 1
end

-- Adds `new` to the records every client draws and the server checks bites against, with ids following on, kept as
-- clients decode them, and leaves the schools there are as they were: their fish, a scatter or shove under way, and
-- every hold on them elsewhere (a bite, a wreck). A send under way carries on: its chunks are cut from the same places.
-- Returns the new records as sent, for every client to add to what it draws (the user, 2026-11-13: "Fix entities
-- seemingly despawning or delayed spawning": every spawn had made a whole new set, so every client let go of all it
-- drew and took it all again, at most ACQUIRE_PER_FRAME parts a frame, and every scatter stopped).
local function append(new: { CalmSchool.Record }): buffer
	local first = #FishService.records
	for k, record in new do
		record.id = first + k
	end
	local extra = SchoolCodec.encode(new)
	local records = SchoolCodec.decode(extra)
	assert(#records == #new, "a new school didn't survive its own encoding")
	local grown = buffer.create(buffer.len(payload) + buffer.len(extra))
	buffer.copy(grown, 0, payload)
	buffer.copy(grown, buffer.len(payload), extra)
	payload = grown
	for k, record in records do
		local id = first + k
		assert(record.id == id, "school ids must follow payload order")
		local school = CalmSchool.new(record)
		FishService.records[id] = record
		FishService.schools[id] = school
		FishService.byId[id] = school
		SchoolGrid.add(grid, id, school)
	end
	sendOrder = orderFrom(if currentMap then currentMap.SPAWN else MovementConfig.SPAWN_CFRAME.Position)
	return extra
end

-- Records from..to of `order`, cut from the payload now, so their alive masks are current.
local function chunk(order: { number }, from: number, to: number): buffer
	local size = SchoolCodec.RECORD_SIZE
	local b = buffer.create(math.max(to - from + 1, 0) * size)
	for j = from, to do
		buffer.copy(b, (j - from) * size, payload, (order[j] - 1) * size, size)
	end
	return b
end

-- Sends `players` every record, SEND_CHUNK at a time, in `order` (nearest the start first, if not given): the
-- first chunk at once as FishSchools (a new set), the rest as FishSchoolsMore every SEND_INTERVAL seconds, so other
-- reliable events go between them and a slow link isn't blocked behind the whole payload. Each chunk is cut once for
-- everyone. Stops if the set changes meanwhile; players who left are skipped.
local function send(players: { Player }, order: { number }?)
	local gen = generation
	local list = order or sendOrder
	local total = #list
	local first = chunk(list, 1, math.min(C.SEND_CHUNK, total))
	for _, player in players do
		Net.FishSchools.Fire(player, first)
	end
	if total <= C.SEND_CHUNK then
		return
	end
	task.spawn(function()
		for from = C.SEND_CHUNK + 1, total, C.SEND_CHUNK do
			task.wait(C.SEND_INTERVAL)
			if generation ~= gen then
				return
			end
			local more = chunk(list, from, math.min(from + C.SEND_CHUNK - 1, total))
			for _, player in players do
				if player.Parent then
					Net.FishSchoolsMore.Fire(player, more)
				end
			end
		end
	end)
end

-- How a pinned loop that goes through the world is tried smaller.
local PIN_TRIES = 4
local PIN_SHRINK = 0.6

-- A school of `name` pinned to a loop as wide as it is long (SPAWNER_LOOP studs across at least and most) at `at`,
-- for the spawner when its own path fits nowhere near: in its habitat there (the water at height y, kept off the
-- seabed and under the swell where it fits; the surface; the middle of its band of sky), without the habitat's own
-- checks but walked like any path, so nothing of it goes through the world: a loop that does is tried smaller, and
-- if none is clear there's no room for it there (a giant in the test tank). None for beach life, which needs a beach.
local function pinned(rng: Random, name: string, at: Vector3, y: number): CalmSchool.Record?
	local species = C.SPECIES[name]
	local habitat = habitatOf(species)
	local count = rng:NextInteger(species.count[1], species.count[2])
	local height = CalmSchool.height(species, count)
	local center: Vector3
	if habitat == "beach" then
		return nil
	elseif habitat == "surface" then
		center = Vector3.new(at.X, SEA + (species.surface or 0), at.Z)
	elseif habitat == "air" then
		local band = species.air or { 20, 60 }
		center = Vector3.new(at.X, SEA + (band[1] + band[2]) / 2, at.Z)
	else
		local floor = floorAt(at.X, at.Z)
		local low, high = floor + C.FLOOR_CLEARANCE + height, SEA - C.SURFACE_CLEARANCE - height
		if species.floor then
			y = floor + species.floor + height
		elseif low <= high then
			y = math.clamp(y, low, high)
		else
			y = (floor + SEA) / 2
		end
		center = Vector3.new(at.X, y, at.Z)
	end
	local loop = math.clamp(0.5 * species.length, C.SPAWNER_LOOP[1] / 2, C.SPAWNER_LOOP[2] / 2)
	-- A smaller loop if that one goes through the world, down to PIN_SHRINK^PIN_TRIES of it; and if none is clear, none.
	for _ = 0, PIN_TRIES do
		local speed = math.min(species.speed * species.length, C.SPAWNER_LOOP_TURN * loop)
		local record: CalmSchool.Record = {
			id = 0,
			species = name,
			count = count,
			seed = rng:NextInteger(0, 0xFFFFFFFF),
			spawnTime = workspace:GetServerTimeNow(),
			center = center,
			radiusX = loop,
			radiusZ = loop,
			rise = 0,
			yaw = 2 * math.pi * rng:NextNumber(),
			speed = if rng:NextNumber() < 0.5 then speed else -speed,
			alive = CalmSchool.fullMask(count),
		}
		if pathFree(CalmSchool.new(record)) then
			return record
		end
		loop *= PIN_SHRINK
	end
	return nil
end

-- Studio's spawner (DevSpawner): up to `count` schools of species `name` ahead of a shark's root, each placed by its
-- habitat's rules at SPAWNER_TRIES spots, nearest first, within SPAWNER_REACH of a point SPAWNER_AHEAD +
-- SPAWNER_AHEAD_LENGTHS × its length ahead (at most SPAWNER_AHEAD_MAX), or pinned there if it fits nowhere. Beach
-- life tries four times the spots within SPAWNER_BEACH_REACH, only where the map's biomes say land. Sends every
-- client only the new records, which it adds to what it draws (append). Returns how many it placed.
function FishService.spawn(name: string, root: BasePart, count: number): number
	local species = C.SPECIES[name]
	if not species then
		return 0
	end
	local rng = Random.new()
	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.new(0, 0, -1)
	local ahead = math.min(C.SPAWNER_AHEAD + C.SPAWNER_AHEAD_LENGTHS * species.length, C.SPAWNER_AHEAD_MAX)
	local at = root.Position + flat * ahead
	local beach = habitatOf(species) == "beach"
	local reach = if beach then C.SPAWNER_BEACH_REACH else C.SPAWNER_REACH
	local tries = if beach then 4 * C.SPAWNER_TRIES else C.SPAWNER_TRIES
	local new: { CalmSchool.Record } = {}
	local placed = 0
	for _ = 1, count do
		if #FishService.records + #new >= C.MAX_SCHOOLS then
			break
		end
		local record: CalmSchool.Record? = nil
		-- Spots nearest first; beach life looks at many more, and tries only those on land.
		local samples = if beach then 40 * tries else tries
		local tried = 0
		local spotX: { number }, spotZ: { number } = {}, {}
		for k = 1, samples do
			if tried >= tries then
				break
			end
			local r = reach * math.sqrt((k - 1) / samples)
			local a = 2 * math.pi * rng:NextNumber()
			local x, z = at.X + r * math.cos(a), at.Z + r * math.sin(a)
			if beach and currentMap and biomeAt(currentMap, x, z) ~= "land" then
				continue
			end
			tried += 1
			spotX[tried], spotZ[tried] = x, z
			record = place(rng, name, x, z)
			if record then
				break
			end
		end
		if not record then
			-- It fits nowhere by its habitat's rules: pinned ahead of the shark, or, with no room there, at the
			-- nearest of the spots it looked at that has room.
			record = pinned(rng, name, at, root.Position.Y)
			for k = 1, tried do
				if record then
					break
				end
				record = pinned(rng, name, Vector3.new(spotX[k], at.Y, spotZ[k]), root.Position.Y)
			end
		end
		if record then
			table.insert(new, record)
			placed += 1
		end
	end
	if placed > 0 then
		Net.FishSchoolsMore.FireAll(append(new))
	end
	return placed
end

-- Removes every school (the spawner's Clear) and tells every client, then whatever listens (eating drops held prey
-- and fish waiting to come back).
function FishService.clear()
	adopt({})
	send(Players:GetPlayers())
	for _, fn in cleared do
		fn()
	end
end

-- Calls fn whenever the spawner clears every school.
function FishService.onCleared(fn: () -> ())
	table.insert(cleared, fn)
end

function FishService.start()
	local started = os.clock()
	local map = mapInfo()
	currentMap = map
	local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = if world then { world } else {}
	overlapParams.FilterType = Enum.RaycastFilterType.Include
	overlapParams.FilterDescendantsInstances = if world then { world } else {}
	local rng = Random.new(C.WORLD_SEED)

	-- The test tank lays out nothing: everything in it comes from the spawner.
	FishService.autoSpawn = not (map and map.SPAWNS == false)
	adopt(if FishService.autoSpawn then layOutWorld(rng, map) else {})
	local records = FishService.records
	local fish = 0
	for _, record in records do
		fish += record.count
	end

	Players.PlayerAdded:Connect(function(player)
		send({ player })
		sendPushes(player)
	end)
	send(Players:GetPlayers())

	if RunService:IsStudio() then
		local bySpecies: { [string]: number } = {}
		local byHabitat: { [string]: number } = {}
		for _, record in records do
			bySpecies[record.species] = (bySpecies[record.species] or 0) + 1
			local habitat = habitatOf(C.SPECIES[record.species])
			byHabitat[habitat] = (byHabitat[habitat] or 0) + 1
		end
		local parts = {}
		for _, name in C.ORDER do
			table.insert(parts, name .. "=" .. (bySpecies[name] or 0))
		end
		print(
			string.format(
				"FISH|schools=%d|fish=%d|bytes=%d|ms=%.0f|sea=%d|surface=%d|air=%d|beach=%d|%s",
				#records,
				fish,
				buffer.len(payload),
				(os.clock() - started) * 1000,
				byHabitat.sea or 0,
				byHabitat.surface or 0,
				byHabitat.air or 0,
				byHabitat.beach or 0,
				table.concat(parts, "|")
			)
		)
	end
end

return FishService
