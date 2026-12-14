--!strict
-- Spec: wiki/systems/sound-effects.md
-- The world's sounds near the camera: a few sources, never one per fish. The nearest of each kind of thing gets the
-- loop or the calls: a school of small fish fluttering, a boat's outboard, a helicopter, a ship's drone, an eel's
-- crackle, Cthulhu asleep; whales and giants calling now and then, crabs ticking, divers breathing out, a mine's chain.
-- Hunters too: the mini-sub's propeller, the attack sub's hum and sonar, a barracuda's fin flicks and its dart when it
-- charges, told from its speed. Schools scattering, and a surge before a rogue wave comes. Nothing tells you a hunter has
-- spawned: they're only heard within their effects' reach (120 studs), like the music's `close` layer.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local HunterConfig = require(Shared:WaitForChild("Hunters"):WaitForChild("HunterConfig"))
local Rogue = require(Shared:WaitForChild("Water"):WaitForChild("Rogue"))
local Client = script.Parent.Parent
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local FishLooks = require(Client:WaitForChild("Fish"):WaitForChild("FishLooks"))
local SchoolView = require(Client:WaitForChild("Fish"):WaitForChild("SchoolView"))
local HunterLooks = require(Client:WaitForChild("Hunters"):WaitForChild("HunterLooks"))
local Sfx = require(script.Parent.Sfx)

local WorldSounds = {}

-- Loops that follow the nearest of their kind.
local LOOPS: { [string]: { string } } = {
	["world.outboard"] = { "fishing-boat", "shark-cage" },
	["world.heli"] = { "helicopter" },
	["world.ship"] = { "cruise-ship", "aircraft-carrier", "big-sub" },
	["world.electric"] = { "electric-eel", "volt-jelly" },
	["world.sleeper"] = { "cthulhu" },
}
-- Calls from the nearest of their kind every so often: seconds between, at random within the range.
local CALLS: { [string]: { species: { string }, every: { number } } } = {
	["world.orca"] = { species = { "orca" }, every = { 6, 15 } },
	["world.cachalot"] = { species = { "cachalot" }, every = { 8, 16 } },
	["world.whale"] = { species = { "moby" }, every = { 8, 20 } },
	["world.giant"] = {
		species = {
			"shark-brute",
			"umibozu",
			"kraken",
			"lyngbakr",
			"leviathan",
			"jormungandr",
			"scp-169",
			"scp-3000",
			"scp-1128",
			"scp-3700-1",
			"scp-3700-2",
		},
		every = { 10, 25 },
	},
	["world.crab"] = { species = { "hermit-crab", "giant-crab" }, every = { 1, 3 } },
	["world.diver"] = { species = { "diver" }, every = { 4, 6 } },
	["world.cage_creak"] = { species = { "shark-cage" }, every = { 3, 7 } },
	["world.chain"] = { species = { "sea-mine" }, every = { 6, 12 } },
	["world.jet"] = { species = { "fighter-jet" }, every = { 18, 30 } },
	["world.airliner"] = { species = { "airliner" }, every = { 35, 60 } },
}
-- Small fish in a school of at least this many, under this length, flutter (world.school).
local SCHOOL_COUNT, SCHOOL_LENGTH = 3, 4
-- A crab this close to your shark rasps at it, at most this often.
local CRAB_THREAT, CRAB_EVERY = 15, 4
-- A barracuda's fin flicks while it stalks, seconds apart.
local FLICK_EVERY = { 0.25, 0.5 }
-- The attack sub's sonar, seconds apart.
local PING_EVERY = { 5, 8 }
-- How often the nearest of each kind is looked for, in seconds; loops follow their pick every frame between.
local SCAN = 0.25
-- A rogue wave peaking within this many studs, ROGUE_LEAD seconds from now, is heard coming.
local ROGUE_RADIUS, ROGUE_LEAD = 60, { 2, 3 }

local kindOf: { [string]: string } = {}
for key, list in LOOPS do
	for _, species in list do
		kindOf[species] = key
	end
end
local callOf: { [string]: { string } } = {}
for key, call in CALLS do
	for _, species in call.species do
		callOf[species] = callOf[species] or {}
		table.insert(callOf[species], key)
	end
end

local loops: { [string]: Sfx.Loop? } = {}
local schoolLoop: Sfx.Loop? = nil
local propSmall: Sfx.Loop? = nil
local propBig: Sfx.Loop? = nil
-- What each loop and call is following now: a position, refreshed every scan.
local loopAt: { [string]: Vector3? } = {}
local callAt: { [string]: Vector3? } = {}
local nextCall: { [string]: number } = {}
local schoolAt: Vector3? = nil
local crabNear = math.huge
local crabRaspAt = 0
local scanAt = 0
local rng = Random.new()
-- How many of an undrawn school's living fish a scan works out, each alone, for where its sound is.
local UNDRAWN_LOOKS = 5
local hunters: { [number]: { at: Vector3, seen: number, speed: number, charging: boolean, nextFlick: number } } = {}
local nextPing = 0
local rogueWarned = -math.huge
local rogueCheckAt = 0
-- reused every scan and frame, so nothing is made per frame
local bestLoop: { [string]: number } = {}
local bestCall: { [string]: number } = {}
local seen: { [number]: boolean } = {}

-- The nearest of each kind, from the schools gathered this frame. It never works out where a whole school's fish are:
-- one that's drawn has that already (SchoolView.cached), and one that isn't is taken to be where its first living fish
-- is, worked out alone (CalmSchool.fish), which for a boat, an eel or a chain of mines is the creature itself. (Until
-- 2026-11-21 a scan worked out every such school's fish the first time it met it, the spike in this system's frame,
-- and then went on using where they were that once; as first changed that day it used the school's path point, which
-- a lone creature can be a dozen studs from: found by review.)
local function scan(camera: Vector3, mine: Vector3?)
	local near, count = SchoolView.near()
	local now = SchoolView.time()
	table.clear(bestLoop)
	table.clear(bestCall)
	table.clear(loopAt)
	table.clear(callAt)
	schoolAt = nil
	crabNear = math.huge
	local bestSchool = math.huge
	for k = 1, count do
		local school = near[k]
		local species = school.record.species
		local loop, calls = kindOf[species], callOf[species]
		local small = school.count >= SCHOOL_COUNT
			and school.species.length < SCHOOL_LENGTH
			and not (EatConfig.PREY[species] and EatConfig.PREY[species].avatar)
		if not loop and not calls and not small then
			continue
		end
		if school.record.alive == 0 then
			continue -- none of it alive
		end
		-- the nearest living one of the school
		local closest, at = math.huge, nil :: Vector3?
		-- (only positions something is still working out: a school drawn and then out of view keeps where its fish
		-- were, and a loop left there was heard from a place the thing had left)
		local pos = SchoolView.fresh(school)
		if pos then
			for i = 1, school.count do
				if CalmSchool.alive(school, i) then
					local d = (pos[i] - camera).Magnitude
					if d < closest then
						closest, at = d, pos[i]
					end
				end
			end
		else
			-- its living fish, each worked out alone, the first few of them (a pair of whales can be 200 studs
			-- apart, against a call that reaches 250): the nearest. For a boat, an eel or a mine that's where
			-- the creature is.
			local looked = 0
			for i = 1, school.count do
				if CalmSchool.alive(school, i) then
					local one = CalmSchool.fish(school, i, now)
					local d = (one - camera).Magnitude
					if d < closest then
						closest, at = d, one
					end
					looked += 1
					if looked >= UNDRAWN_LOOKS then
						break
					end
				end
			end
		end
		if not at then
			continue
		end
		if loop and closest < (bestLoop[loop] or math.huge) then
			bestLoop[loop] = closest
			loopAt[loop] = at
		end
		if calls then
			for _, key in calls do
				if closest < (bestCall[key] or math.huge) then
					bestCall[key] = closest
					callAt[key] = at
				end
			end
		end
		if small and closest < bestSchool then
			bestSchool = closest
			schoolAt = at
		end
		if mine and (species == "hermit-crab" or species == "giant-crab") then
			crabNear = math.min(crabNear, ((at :: Vector3) - mine).Magnitude)
		end
	end
end

-- True once a frame with no hunter drawn has set their loops to nothing: until one's drawn, a frame asks no more.
local huntersQuiet = false

local function hunterSounds(camera: Camera)
	local drawn = HunterLooks.drawn()
	if next(drawn) == nil and huntersQuiet then
		return
	end
	local state = SharkController.state
	local stats = SharkController.stats
	local mySpeed = if state then state.velocity.Magnitude else 0
	local swimSpeed = if stats then stats.swimSpeed else 20
	local clock = os.clock()
	local nearestSmall, nearestBig = math.huge, math.huge
	local smallAt, bigAt, smallCharging = nil :: Vector3?, nil :: Vector3?, false
	local eye = camera.CFrame.Position
	table.clear(seen)
	for id, h in drawn do
		seen[id] = true
		local track = hunters[id]
		if not track then
			track = { at = h.position, seen = clock, speed = 0, charging = false, nextFlick = 0 }
			hunters[id] = track
		end
		local gap = clock - track.seen
		if gap > 0.05 then
			local speed = (h.position - track.at).Magnitude / gap
			track.speed += (speed - track.speed) * math.min(1, gap * 6)
			track.at, track.seen = h.position, clock
		end
		-- charging: faster than half way from its stalking pace to its charge, next to your speed
		local kind = HunterConfig.KINDS[h.kind]
		if kind then
			local ratio = track.speed / math.max(mySpeed, 0.5 * swimSpeed, 1)
			local was = track.charging
			track.charging = if was then ratio > kind.stalk + 0.05 else ratio > 0.5 * (kind.stalk + kind.charge)
			if track.charging and not was and h.kind == "barracuda" then
				Sfx.play("hunted.dart", h.position)
			end
		end
		local d = (h.position - eye).Magnitude
		if h.kind == "mini-sub" and d < nearestSmall then
			nearestSmall, smallAt, smallCharging = d, h.position, track.charging
		elseif h.kind == "attack-sub" and d < nearestBig then
			nearestBig, bigAt = d, h.position
		elseif h.kind == "barracuda" and not track.charging and clock >= track.nextFlick then
			track.nextFlick = clock + rng:NextNumber(FLICK_EVERY[1], FLICK_EVERY[2])
			Sfx.play("hunted.flick", h.position)
		end
	end
	for id in hunters do
		if not seen[id] then
			hunters[id] = nil
		end
	end
	Sfx.setLoop(propSmall, if smallAt then 1 else 0, if smallCharging then 2 ^ (4 / 12) else 1, smallAt)
	Sfx.setLoop(propBig, if bigAt then 1 else 0, 1, bigAt)
	if bigAt and clock >= nextPing then
		nextPing = clock + rng:NextNumber(PING_EVERY[1], PING_EVERY[2])
		Sfx.play("hunted.ping", bigAt)
	end
	huntersQuiet = next(drawn) == nil
end

-- Every frame, but most frames ask nothing of the engine past the camera itself: where the camera and your shark are
-- is read when the nearest of each kind is looked for (every SCAN seconds, which is also when the loops are told
-- where to be), hunters are followed every frame only while one is drawn, and a rogue wave is asked after twice a
-- second.
local function step()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local root = SharkController.root
	local clock = os.clock()
	if clock >= scanAt then
		scanAt = clock + SCAN
		local mine = if root then root.Position else nil
		scan(camera.CFrame.Position, mine)
		-- calls, each from the nearest of its kind
		for key, call in CALLS do
			local at = callAt[key]
			if at and clock >= (nextCall[key] or 0) then
				if nextCall[key] then
					Sfx.play(key, at, nil, nil, rng:NextNumber(-1, 1))
				end
				nextCall[key] = clock + rng:NextNumber(call.every[1], call.every[2])
			end
		end
		if crabNear < CRAB_THREAT and clock >= crabRaspAt then
			crabRaspAt = clock + CRAB_EVERY
			Sfx.play("world.crab_rasp", mine)
		end
		-- each loop follows what the scan found, until the next scan finds it again
		for key, loop in loops do
			local at = loopAt[key]
			Sfx.setLoop(loop, if at then 1 else 0, 1, at)
		end
		Sfx.setLoop(schoolLoop, if schoolAt then 1 else 0, 1, schoolAt)
	end
	hunterSounds(camera)
	-- a rogue wave on its way: heard 2-3 s before it peaks near you
	if root and clock >= rogueCheckAt then
		rogueCheckAt = clock + 0.5
		local mine = root.Position
		local now = workspace:GetServerTimeNow()
		local peak = Rogue.nextNear(mine.X, mine.Z, now, ROGUE_RADIUS, 2)
		if peak and peak ~= rogueWarned and peak - now >= ROGUE_LEAD[1] and peak - now <= ROGUE_LEAD[2] then
			rogueWarned = peak
			Sfx.play("world.rogue")
		end
	end
end

local function onScatter(species: string, origin: Vector3, delay: number)
	local prey = EatConfig.PREY[species]
	local key = if species == "seagull-resting"
		then "world.gulls_scatter"
		elseif prey and prey.avatar then "world.people_scatter"
		else "world.scatter"
	task.delay(math.max(delay, 0), function()
		Sfx.play(key, origin)
	end)
end

function WorldSounds.start()
	for key in LOOPS do
		loops[key] = Sfx.loop(key, true)
	end
	schoolLoop = Sfx.loop("world.school", true)
	propSmall = Sfx.loop("hunted.prop_small", true)
	propBig = Sfx.loop("hunted.prop_big", true)
	FishLooks.onScatter = onScatter
	Probe.connect(RunService.Heartbeat, "WorldSounds", step)
end

return WorldSounds
