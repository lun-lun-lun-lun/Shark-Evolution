--!nocheck
-- A stand-in for Brickwater Bay's calm-school layout without the map: about 790 schools of the game's own species
-- (FishConfig) over a 6,144-stud bay, as FishService lays them out on 2026-11-03 (540 in the water, 96 on the
-- surface, 124 in the air, 31 on beaches, plus every rare species), busiest round the start and a dozen landmarks.
-- Records go through SchoolCodec and back, as clients get them, then CalmSchool.new.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local FishConfig = require(Shared.Fish.FishConfig)
local CalmSchool = require(Shared.Fish.CalmSchool)
local SchoolCodec = require(Shared.Fish.SchoolCodec)
local WaterConfig = require(Shared.Water.WaterConfig)

local C = FishConfig
local SEA = WaterConfig.SEA_LEVEL_Y
local HALF = 3072

local Layout = {}

Layout.HALF = HALF
Layout.SPAWN = Vector3.new(0, SEA - 20, 0)

local function habitatOf(s)
	return s.habitat or "sea"
end

local function pick(rng, habitat)
	local total = 0
	for _, name in C.ORDER do
		local s = C.SPECIES[name]
		if not s.rare and habitatOf(s) == habitat then
			total += s.weight
		end
	end
	local r = rng:NextNumber() * total
	for _, name in C.ORDER do
		local s = C.SPECIES[name]
		if not s.rare and habitatOf(s) == habitat then
			r -= s.weight
			if r <= 0 then
				return name
			end
		end
	end
	return nil
end

local function record(rng, name, x, z)
	local s = C.SPECIES[name]
	local habitat = habitatOf(s)
	local count = rng:NextInteger(s.count[1], s.count[2])
	local y
	if habitat == "surface" then
		y = SEA + (s.surface or 0)
	elseif habitat == "air" then
		local band = s.air or { 20, 60 }
		y = SEA + rng:NextNumber(band[1], band[2])
	elseif habitat == "beach" then
		y = SEA + rng:NextNumber(1, 6)
	else
		y = SEA - rng:NextNumber(s.depth[1], math.min(s.depth[2], 400))
	end
	local radius = rng:NextNumber(s.path[1], s.path[2])
	local speed = s.speed * s.length * rng:NextNumber(0.85, 1.15)
	return {
		id = 0,
		species = name,
		count = count,
		seed = rng:NextInteger(0, 0xFFFFFFFF),
		spawnTime = 0,
		center = Vector3.new(x, y, z),
		radiusX = radius * rng:NextNumber(0.75, 1.25),
		radiusZ = radius * rng:NextNumber(0.75, 1.25),
		rise = if habitat == "sea" and not s.floor then 0.12 * radius else 0,
		yaw = rng:NextNumber(0, 2 * math.pi),
		speed = if rng:NextNumber() < 0.5 then speed else -speed,
		alive = CalmSchool.fullMask(count),
	}
end

-- Builds the layout; returns the decoded schools and the landmark points.
function Layout.build(seed: number?)
	local rng = Random.new(seed or 20261103)
	local laid = {}
	local function add(name, x, z)
		if name and #laid < C.MAX_SCHOOLS then
			local r = record(rng, name, x, z)
			r.id = #laid + 1
			table.insert(laid, r)
		end
	end
	local function around(center, radius)
		local r = radius * math.sqrt(rng:NextNumber())
		local a = rng:NextNumber(0, 2 * math.pi)
		return center.X + r * math.cos(a), center.Z + r * math.sin(a)
	end
	local landmarks = {}
	for k = 1, 12 do
		landmarks[k] = Vector3.new(rng:NextNumber(-HALF, HALF) * 0.8, SEA - 40, rng:NextNumber(-HALF, HALF) * 0.8)
	end
	local beaches = { Vector3.new(-900, SEA, 700), Vector3.new(1400, SEA, -300), Vector3.new(200, SEA, 1900) }
	-- 70 round the start, 10 round each landmark, the rest over the bay.
	for _ = 1, 70 do
		local x, z = around(Layout.SPAWN, 600)
		add(pick(rng, if rng:NextNumber() < 0.85 then "sea" else "surface"), x, z)
	end
	for _, mark in landmarks do
		for _ = 1, 10 do
			local x, z = around(mark, 350)
			local roll = rng:NextNumber()
			add(pick(rng, if roll < 0.7 then "sea" elseif roll < 0.85 then "surface" else "air"), x, z)
		end
	end
	local function spread(habitat, n)
		for _ = 1, n do
			add(pick(rng, habitat), rng:NextNumber(-HALF, HALF), rng:NextNumber(-HALF, HALF))
		end
	end
	spread("sea", 540 - 60 - 84)
	spread("surface", 96 - 10 - 18)
	spread("air", 124 - 18)
	for _ = 1, 31 do
		local x, z = around(beaches[rng:NextInteger(1, #beaches)], 260)
		add(pick(rng, "beach"), x, z)
	end
	for _, name in C.ORDER do
		local s = C.SPECIES[name]
		for _ = 1, s.rare or 0 do
			add(name, rng:NextNumber(-HALF, HALF), rng:NextNumber(-HALF, HALF))
		end
	end
	local payload = SchoolCodec.encode(laid)
	local schools = {}
	local fish = 0
	for _, r in SchoolCodec.decode(payload) do
		table.insert(schools, CalmSchool.new(r))
		fish += r.count
	end
	return schools, landmarks, { schools = #schools, fish = fish, bytes = buffer.len(payload) }
end

return Layout
