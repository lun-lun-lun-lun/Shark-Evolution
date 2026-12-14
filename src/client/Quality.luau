--!strict
-- Spec: wiki/systems/rendering.md (Quality levels)
-- How much this device draws and animates, picked from the frame rate it actually holds (Shared.Perf.Governor). Four
-- levels: 3 is everything, as a PC or a strong phone shows it; each one down draws and moves less of what's cosmetic
-- (fewer fish at once, far sharks and riders animated less often, fewer creatures swimming on their bones, a simpler
-- sea), so a weak phone keeps its frame rate instead of every device paying for the best look. Nothing here changes
-- what happens in the game: what you can eat, how you move and what the server decides are the same at every level.
--
-- There are two levels, the same unless memory is short. `pace` is the one the frame rate picked (or a hand held): what
-- only costs time goes by it, how many fish and how often far sharks move, the effects, the HUD's motion. `level` is
-- the one what holds memory is drawn at (HOLDS_MEMORY: avatars, art loaded ahead and the sea): the
-- pace, or lower while the device's memory is over its line (MemoryWatch). Until 2026-11-23 there was one level and
-- memory held all of it down, so a phone over its line stopped animating its HUD and its sharks, which frees nothing
-- (the user, of their phone: "the bubble uis stop animating after a while, and the setting for graphics says Low (due
-- to memory)").
--
-- Systems read Quality.now (the numbers, each from its own level's row) each frame; it's the same table until either
-- level changes. The levels are also on the player as attributes, for scripts outside the game's own (the map's water
-- reads QualityNow and QualityWater): QualityNow (the level), QualityPace (the pace), QualityWater, QualityStart (why it
-- started where it did), QualityMemory (true while memory holds the level under the pace), QualityBlind (true where
-- memory can't be read: most Android phones) and QualityDevice (the kind of device memory's lines were set for).
-- Workspace's DevQuality attribute (0 to 3, Studio only) or the player's QualityLevel attribute (the HUD's graphics
-- setting) holds the pace at one level; without either the governor picks.
--
-- Since 2026-11-12 (the user: "add automatic graphics settings based on the players device and its performance, aiming
-- for constant 60fps and good memory"): it starts from the device (QualityStart), aims for a steady 60 (Governor),
-- stays under the device's memory budget (MemoryWatch, even when a level is held), and the lighting takes its part:
-- shadows go at the bottom level and bloom at the two lowest.

local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local UserInputService = game:GetService("UserInputService")

local Perf = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Perf")
local Probe = require(Perf:WaitForChild("Probe"))
local Governor = require(Perf:WaitForChild("Governor"))
local MemoryWatch = require(Perf:WaitForChild("MemoryWatch"))
local QualityStart = require(Perf:WaitForChild("QualityStart"))

export type Level = {
	level: number, -- the level what holds memory is drawn at (HOLDS_MEMORY, below)
	pace: number, -- the level everything else goes by: the same, or higher while memory holds the level down
	-- Fish (FishLooks, SchoolView)
	fishMax: number, -- fish drawn at once, at most
	fishRadius: number, -- times each species' draw radius
	fishLod: number, -- times LOD_NEAR and LOD_FAR: under 1, far schools start skipping frames nearer
	liveMax: number, -- big creatures swimming on their bones at once
	fishFar: number, -- studs: a school further off than this is neither drawn nor loaded ahead (far ships and giants)
	-- studs: a species' own mesh and map are loaded ahead once a school of it is this near to where the level draws it
	-- from (its own draw radius by fishRadius): a lead, the same for a sardine drawn from 260 studs and a ship from 2,500
	preload: number,
	warm: number, -- times FishConfig.WARM_APPARENT: over 1, a creature's parts mesh is loaded ahead only once it's nearer
	-- Sharks and riders (SharkLooks, RiderLooks)
	sharkFull: number, -- a shark this share of its distance long, or longer, swims every frame
	sharkMid: number, -- and from this share, at most once every sharkMidEvery seconds; smaller, every sharkFarEvery
	sharkMidEvery: number,
	sharkFarEvery: number,
	sharkSteps: number, -- the most substeps another shark's body takes in a frame
	ownSteps: number, -- and the most your own shark's takes
	finsFull: boolean, -- whether a shark that isn't swum every frame poses every fin (false: its tail's lobes only)
	sharksSwum: number, -- sharks whose bodies swim at once, biggest on screen first; the rest are drawn at rest
	faces: number, -- sharks whose faces move, biggest on screen first
	riders: number, -- riders drawn, biggest on screen first
	riderMidEvery: number, -- a rider under RiderConfig's FULL_APPARENT is posed at most once every this many seconds
	riderFarEvery: number, -- and one under its FAR_APPARENT, every this many
	-- What a swimming shark leaves in the water (SwimFx)
	fxSharks: number, -- sharks with effects at once, biggest on screen first (your own always has them)
	fxTrails: number, -- which fins trail a ribbon: 1 the tail lobes, 2 the pectoral fins too, 3 the second dorsal too
	fxBubbles: number, -- the share of the bubbles and streaks that come
	-- Other creatures
	carcasses: number, -- bitten creatures drawn at once, at most
	people: number, -- times PeopleConfig's cap on avatars
	peopleLooks: number, -- how many different avatars people are drawn from (PeopleConfig.TEMPLATES is the most)
	debris: number, -- loose pieces of broken things moving at once; past it they're put where they'll rest
	gore: number, -- the share of an eat's or a bite's flying bits that are thrown
	-- The sea (the map's water reads the player's QualityWater attribute)
	water: number, -- its tier, 0 to 2
	-- The camera
	cameraCast: number, -- frames between the camera's checks for something in its way
	-- The HUD
	hudEvery: number, -- seconds between paints of what moves slowly all the time (the size ring's water)
	markerEvery: number, -- seconds between the prey marker's looks for the nearest thing to eat (it follows it between)
	hudAmbient: boolean, -- whether the HUD's idle motion runs (the depth bar's stripes, a slot's glow, faces bobbing)
	-- The lighting, where the place has them on: Lighting.GlobalShadows, and every BloomEffect in Lighting
	shadows: boolean,
	bloom: boolean,
}

local Quality = {}

local TOP = 3
-- Which of a level's numbers hold memory, and so follow `level`; the rest follow `pace`. Avatars (each rider and
-- person is one, with its own textures), art loaded ahead of where it's drawn, far ships and giants, and the sea (its
-- tiles' and its foam layer's pools; the map's water follows QualityNow, which is the level). How many fish are drawn,
-- how often far things move, creatures on their bones, effects and the HUD's motion hold next to nothing: taking them
-- away frees no memory. Shadows and bloom were here on a guess (a shadow atlas, bloom's own picture) until a phone was
-- asked: on an iPhone 17 Pro Max its reading didn't move by one MB with the place's shadows off for half a minute, nor
-- at the bottom level for a minute, where bloom is off too (2026-11-23, the memory test). So they go by the pace.
local HOLDS_MEMORY = { "fishFar", "preload", "warm", "riders", "people", "peopleLooks", "water" }
-- The loop a phone's or tablet's age is told from (MemoryWatch.kind: its memory lines go by it): the entity bench's own
-- (prototypes/entity-bench/bench/PlainCheck.luau), which an iPhone 17 Pro Max steps in 14.3 ns, taken at every
-- PROBE_STRIDE-th of its two million steps so it's over in a fraction of a millisecond. A run can only come out slow (a
-- core just woken or a slow one, a hot phone, power saving: the bench's first two million steps took twice as long
-- as its second on that phone), never fast, so the best of all of them counts: run after run for PROBE_FIRST_MS as
-- the game starts (a core asked to work for a moment speeds up, which one short run never sees; the game is loading
-- then, and the pause is lost in it), one at each of the first PROBE_QUICK looks at memory, then one every PROBE_SLOW
-- of them. A run the clock was too coarse to time (0) says nothing.
--
-- In the game that same phone's runs read slower than its bench (2026-11-23, the memory test): 21.3 ns at best over
-- six minutes of them, and 27.7 at best in 30 ms on end, where the bench's second two million steps took 14.3. Low
-- Power Mode was on for that session (the developer, afterwards), and it slows the chip: that accounts for it. So a
-- phone saving power is taken for an older one than it is (that phone for "recent", not "newest"), which is the safe
-- way round, and the thresholds stay where a low-memory chip at its fastest can't cross them. A run after the mode
-- goes off puts it right, since the best of every run counts. Whether short runs read a phone slow with the mode off
-- as well isn't known (the bench's first two million steps did take twice as long as its second): the memory test's
-- readout of a 200 ms run is for that (Quality.timeLoop).
local PROBE_SPAN = 2000000
local PROBE_STRIDE = 331
local PROBE_FIRST_MS = 12
local PROBE_QUICK = 60
local PROBE_SLOW = 30
-- The most runs in one go, whatever the clock says, and how many in a row it may fail to time before it's given up on.
local PROBE_MOST = 4000
local PROBE_STILL = 3
local MEMORY_EVERY = 2 -- seconds between readings
-- Seconds between a small shark's or rider's poses. They sit between whole numbers of frames at 30, 60, 90, 120 and
-- 144 frames a second, never on one, so how many frames go by doesn't waver with a frame a hair long or short: 0.028
-- is every frame at 30 and every other at 60; 0.045 every other at 30 and every third at 60; 0.058 every other and
-- every fourth. None is longer than that: a pose is for all the time since the last, and the swimming body and the
-- rider's cut a step longer than their MAX_DT (1/15 s) short, so a longer gap would swim them slow. EVERY_FRAME is
-- every frame up to 50 a second, every other at 60 and 90, and every third at 120.
local EVERY_QUICK, EVERY_MID, EVERY_SLOW = 0.028, 0.045, 0.058
local EVERY_FRAME = 0.019
local GRACE = 10 -- seconds after the game starts before the frame rate is judged: loading stutters

Quality.LEVELS = {
	[0] = {
		level = 0,
		pace = 0,
		fishMax = 110,
		fishRadius = 0.7,
		fishLod = 0.5,
		liveMax = 1,
		fishFar = 600,
		preload = 80,
		warm = 5,
		sharkFull = 0.14,
		sharkMid = 0.07,
		sharkMidEvery = EVERY_MID,
		sharkFarEvery = EVERY_SLOW,
		sharkSteps = 1,
		ownSteps = 1,
		finsFull = false,
		sharksSwum = 5,
		faces = 1,
		riders = 4,
		riderMidEvery = EVERY_MID,
		riderFarEvery = EVERY_SLOW,
		fxSharks = 1,
		fxTrails = 1,
		fxBubbles = 0.4,
		carcasses = 3,
		people = 0.5,
		peopleLooks = 4,
		debris = 12,
		gore = 0.5,
		water = 0,
		cameraCast = 3,
		hudEvery = EVERY_SLOW,
		markerEvery = 0.4,
		hudAmbient = false,
		shadows = false,
		bloom = false,
	},
	[1] = {
		level = 1,
		pace = 1,
		fishMax = 200,
		fishRadius = 0.85,
		fishLod = 0.7,
		liveMax = 2,
		fishFar = 1200,
		preload = 130,
		warm = 3,
		sharkFull = 0.1,
		sharkMid = 0.05,
		sharkMidEvery = EVERY_MID,
		sharkFarEvery = EVERY_SLOW,
		sharkSteps = 1,
		ownSteps = 1,
		finsFull = false,
		sharksSwum = 8,
		faces = 3,
		riders = 8,
		riderMidEvery = EVERY_MID,
		riderFarEvery = EVERY_SLOW,
		fxSharks = 3,
		fxTrails = 2,
		fxBubbles = 0.6,
		carcasses = 4,
		people = 0.75,
		peopleLooks = 8,
		debris = 24,
		gore = 0.75,
		water = 0,
		cameraCast = 2,
		hudEvery = EVERY_MID,
		markerEvery = 0.3,
		hudAmbient = false,
		shadows = true,
		bloom = false,
	},
	[2] = {
		level = 2,
		pace = 2,
		fishMax = 320,
		fishRadius = 1,
		fishLod = 0.85,
		liveMax = 4,
		fishFar = math.huge,
		preload = 190,
		warm = 1.5,
		sharkFull = 0.07,
		sharkMid = 0.035,
		sharkMidEvery = EVERY_QUICK,
		sharkFarEvery = EVERY_MID,
		sharkSteps = 2,
		ownSteps = 2,
		finsFull = true,
		sharksSwum = 14,
		faces = 6,
		riders = 14,
		riderMidEvery = EVERY_QUICK,
		riderFarEvery = EVERY_SLOW,
		fxSharks = 6,
		fxTrails = 3,
		fxBubbles = 1,
		carcasses = 6,
		people = 1,
		peopleLooks = 12,
		debris = 48,
		gore = 1,
		water = 1,
		cameraCast = 2,
		hudEvery = EVERY_QUICK,
		markerEvery = 0.2,
		hudAmbient = true,
		shadows = true,
		bloom = true,
	},
	[3] = {
		level = 3,
		pace = 3,
		fishMax = math.huge,
		fishRadius = 1,
		fishLod = 1,
		liveMax = math.huge,
		fishFar = math.huge,
		preload = 340,
		warm = 1,
		sharkFull = 0.04,
		sharkMid = 0.02,
		sharkMidEvery = EVERY_QUICK,
		sharkFarEvery = EVERY_MID,
		sharkSteps = math.huge,
		ownSteps = math.huge,
		finsFull = true,
		sharksSwum = math.huge,
		faces = math.huge,
		riders = math.huge,
		riderMidEvery = EVERY_QUICK,
		riderFarEvery = EVERY_SLOW,
		fxSharks = 12,
		fxTrails = 3,
		fxBubbles = 1,
		carcasses = math.huge,
		people = 1,
		peopleLooks = 16,
		debris = math.huge,
		gore = 1,
		water = 1,
		cameraCast = 1,
		hudEvery = EVERY_FRAME,
		markerEvery = 0.15,
		hudAmbient = true,
		shadows = true,
		bloom = true,
	},
} :: { [number]: Level }

-- The level what holds memory is drawn at, the level everything else goes by, and their numbers together.
Quality.level = TOP
Quality.pace = TOP
Quality.now = Quality.LEVELS[TOP]
-- True while memory is tight (MemoryWatch): the fish pools free idle art sooner (FishConfig.POOL_IDLE_TIGHT).
Quality.tight = false
-- True where the client's memory can't be read at all: a phone or tablet whose reading is 0. Since 2025-12-04 Roblox
-- leaves memory tracking off on most Android phones (Stats.MemoryTrackingEnabled false), and readings there are said
-- to be 0. Memory's lines can't hold the level down on such a phone, so it's treated as tight for what's cheap to give
-- up: idle pools, hidden riders and silent sound banks are freed as soon as they would be under pressure. The level
-- itself is left to the frame rate. Tracking off isn't blind by itself: the one phone measured has it off and reads
-- its total (memoryStep).
Quality.blind = false

local listeners: { (Level) -> () } = {}
local governor = Governor.new(TOP, TOP)
local watch = MemoryWatch.new(MemoryWatch.LINES.computer[1], MemoryWatch.LINES.computer[2], TOP)
local forced: number? = nil
local age = 0
local memoryAge = 0
local memoryMb = 0
-- The most memory allows (MemoryWatch).
local memoryMost = TOP
local smallDevice = false -- a phone or tablet in the hand (QualityStart.handheld)
local displaySize: string? = nil -- GuiService.ViewportDisplaySize's name, where it can be read
-- The kind of device memory's lines are set for (MemoryWatch.kind), and what a phone's or tablet's is told from: the
-- least a step of the loop has taken here, in nanoseconds, and how many times memory has been looked at.
local deviceKind = "computer"
local stepNs = math.huge
local looks = 0

-- The numbers for a pace and a level: the pace's row, with what holds memory from the level's. Each pair is made once.
local mixes: { [number]: Level } = {}
function Quality.mix(pace: number, level: number): Level
	if pace == level then
		return Quality.LEVELS[level]
	end
	local key = pace * (TOP + 1) + level
	local made = mixes[key]
	if not made then
		local row = table.clone(Quality.LEVELS[pace]) :: any
		local held = Quality.LEVELS[level] :: any
		for _, name in HOLDS_MEMORY do
			row[name] = held[name]
		end
		row.level = level
		made = row :: Level
		mixes[key] = made
	end
	return made
end

-- The place's own lighting, which the levels turn off and back on: never on where the place has it off.
local placeShadows: boolean? = nil
local blooms: { [BloomEffect]: boolean } = {}
local function light(level: Level)
	if placeShadows == nil then
		placeShadows = Lighting.GlobalShadows
		for _, child in Lighting:GetChildren() do
			if child:IsA("BloomEffect") then
				blooms[child] = child.Enabled
			end
		end
	end
	local shadows = placeShadows == true and level.shadows
	if Lighting.GlobalShadows ~= shadows then
		Lighting.GlobalShadows = shadows
	end
	for bloom, on in blooms do
		if bloom.Parent then
			bloom.Enabled = on and level.bloom
		end
	end
end

local function show(pace: number, level: number)
	if pace == Quality.pace and level == Quality.level then
		return
	end
	Quality.pace, Quality.level = pace, level
	Quality.now = Quality.mix(pace, level)
	light(Quality.now)
	local player = Players.LocalPlayer
	if player then
		-- (the pace, and whether memory holds the level under it, first: what watches QualityNow reads them too)
		player:SetAttribute("QualityPace", pace)
		player:SetAttribute("QualityMemory", level < pace)
		player:SetAttribute("QualityNow", level)
		player:SetAttribute("QualityWater", Quality.now.water)
	end
	for _, fn in listeners do
		task.spawn(fn, Quality.now)
	end
end

-- The client's memory in MB, 0 where there's no reading. Studio's reading is the whole of Studio's, so there it's
-- Workspace's DevMemoryMb attribute, a stand-in for tests, or nothing.
local function readMemory(): number
	if RunService:IsStudio() then
		local dev = workspace:GetAttribute("DevMemoryMb")
		return if type(dev) == "number" then dev else 0
	end
	local ok, mb = pcall(Stats.GetTotalMemoryUsageMb, Stats)
	return if ok and type(mb) == "number" then mb else 0
end

-- One run of the loop a phone's or tablet's age is told from: the nanoseconds a step took.
local function loopStep(): number
	local sink = 0
	local t0 = os.clock()
	for i = 1, PROBE_SPAN, PROBE_STRIDE do
		sink += math.sin(i * 0.001) * 0.5 + (i % 7) * 0.25
	end
	local steps = (PROBE_SPAN - 1) // PROBE_STRIDE + 1
	return (os.clock() - t0) / steps * 1e9 + sink * 0
end

-- Times the loop again and again for about `ms` milliseconds, once at least, and keeps the best: the least a step has
-- taken here. Returns the best of these runs alone (0 if none could be timed). With `slices` and `sliceMs`, the best of
-- each `sliceMs` milliseconds of them is added to `slices` in turn (0 for a slice with none timed): how the speed
-- changes as the run goes on.
local function timeLoop(ms: number, slices: { number }?, sliceMs: number?): number
	local best = math.huge
	local began = os.clock()
	local runs, still = 0, 0
	local sliceBest, sliceEnd = math.huge, sliceMs or math.huge
	repeat
		local took = loopStep()
		if took > 0 then
			best = math.min(best, took)
			sliceBest = math.min(sliceBest, took)
			still = 0
		else
			still += 1
		end
		runs += 1
		local elapsed = (os.clock() - began) * 1000
		if slices and sliceMs and elapsed >= sliceEnd then
			table.insert(slices, if sliceBest < math.huge then sliceBest else 0)
			sliceBest = math.huge
			sliceEnd += sliceMs
		end
	until elapsed >= ms or runs >= PROBE_MOST or still >= PROBE_STILL
	stepNs = math.min(stepNs, best)
	return if best < math.huge then best else 0
end

-- Sets memory's lines for the kind of device this is (MemoryWatch.kind), and says which on the player (QualityDevice:
-- the kind, its soft and hard lines, and a phone's or tablet's best time). A device that turns out newer than it
-- looked gets its new lines, and back what the old ones held down. In Studio, Workspace's DevPhoneStepNs (a number)
-- stands in for a phone or tablet whose loop steps in that many nanoseconds.
local function settleDevice()
	local small, ns = smallDevice, stepNs
	local dev = if RunService:IsStudio() then workspace:GetAttribute("DevPhoneStepNs") else nil
	if type(dev) == "number" then
		small, ns = true, dev
	end
	local timed = small and ns < math.huge
	deviceKind = MemoryWatch.kind(small, displaySize, if timed then ns else 0)
	local lines = MemoryWatch.LINES[deviceKind]
	watch:setLines(lines[1], lines[2])
	local said = string.format("%s %d/%d", deviceKind, lines[1], lines[2])
	if timed then
		said ..= string.format(" %.1f ns", ns)
	end
	local player = Players.LocalPlayer
	if player and player:GetAttribute("QualityDevice") ~= said then
		player:SetAttribute("QualityDevice", said)
	end
end

local function memoryStep(elapsed: number)
	looks += 1
	if smallDevice and (looks <= PROBE_QUICK or looks % PROBE_SLOW == 0) then
		timeLoop(0)
	end
	settleDevice()
	local mb = readMemory()
	memoryMb = mb
	memoryMost = watch:step(elapsed, mb, Quality.level)
	-- Blind is a phone or tablet with no reading at all. Until 2026-11-23 one with Stats.MemoryTrackingEnabled false
	-- counted too, on the word that such a phone reads 0. The developer's iPhone has it false and reads its total all
	-- the same (768 MB, moving as the game does), so it was taken for blind, and so for tight, the whole session.
	-- (In Studio a reading of 0 is Studio's, not a phone's: Workspace's DevMemoryBlind stands in for one there.)
	Quality.blind = smallDevice
		and (if RunService:IsStudio() then workspace:GetAttribute("DevMemoryBlind") == true else mb <= 0)
	Quality.tight = watch:tight() or Quality.blind
	local player = Players.LocalPlayer
	if player and player:GetAttribute("QualityBlind") ~= Quality.blind then
		player:SetAttribute("QualityBlind", Quality.blind)
	end
end

-- Calls fn with the numbers whenever the level or the pace changes.
function Quality.onChange(fn: (Level) -> ())
	table.insert(listeners, fn)
end

-- The frame rate the governor has smoothed, and the rate it takes the device to run at when it isn't struggling.
function Quality.rates(): (number, number)
	return governor.fps, governor.rate
end

-- The client's memory in MB as last read (0 without a reading), and the highest level memory allows.
function Quality.memory(): (number, number)
	return memoryMb, memoryMost
end

-- The kind of device memory's lines are set for, the least a step of the loop has taken here in nanoseconds (0 where it
-- isn't timed: not a phone or tablet), and the soft and hard lines in MB.
function Quality.device(): (string, number, number, number)
	return deviceKind, if stepNs < math.huge then stepNs else 0, watch.soft, watch.hard
end

-- Times the loop for about `ms` milliseconds on end, on any device, and returns the best of those runs in nanoseconds
-- a step (0 if the clock couldn't time one), and the best of each `sliceMs` milliseconds of them in turn: for the
-- memory test, to set beside what the short runs made of the device and to show whether a core speeds up part-way
-- through a long run. A better time than any before counts for the device's kind, as any run's does.
function Quality.timeLoop(ms: number, sliceMs: number): (number, { number })
	local slices: { number } = {}
	local best = timeLoop(ms, slices, sliceMs)
	settleDevice()
	return best, slices
end

-- Puts the lighting back as the level has it, for a test that turned the place's shadows off itself (Dev.MemoryTest).
function Quality.relight()
	light(Quality.now)
end

local function step(dt: number)
	memoryAge += dt
	if memoryAge >= MEMORY_EVERY then
		memoryStep(memoryAge)
		memoryAge = 0
	end
	local pace: number
	if forced then
		pace = forced
	else
		age += dt
		-- (the frame rate isn't judged for the first GRACE seconds: loading stutters)
		pace = if age < GRACE then governor.level else governor:step(dt)
	end
	-- What holds memory is held under memory's line whatever the pace, one held by hand too: a crash is worse than any
	-- look. The pace itself is the frame rate's, or the hand's.
	show(pace, math.min(pace, memoryMost))
end

function Quality.start()
	local player = Players.LocalPlayer
	-- What Roblox tells a script about the device (QualityStart): each read on its own, as any may be missing.
	local signals: QualityStart.Signals = {
		displaySize = nil,
		preferredInput = nil,
		touch = UserInputService.TouchEnabled,
		keyboard = UserInputService.KeyboardEnabled,
		saved = 0,
	}
	pcall(function()
		signals.displaySize = (GuiService :: any).ViewportDisplaySize.Name
	end)
	pcall(function()
		signals.preferredInput = (UserInputService :: any).PreferredInput.Name
	end)
	pcall(function()
		signals.saved = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	pcall(function()
		signals.motion = UserInputService.AccelerometerEnabled or UserInputService.GyroscopeEnabled
	end)
	local start, most, why = QualityStart.pick(signals)
	-- (a phone or tablet in the hand, not just a Small screen: a small window on a computer is a computer)
	smallDevice = QualityStart.handheld(signals)
	displaySize = signals.displaySize
	governor = Governor.new(TOP, start)
	-- (a Roblox graphics level set by hand holds the pace at most one over it)
	governor:setCeiling(most)
	player:SetAttribute("QualityStart", why)
	-- Memory's lines, by the kind of device: a phone's or tablet's loop is timed for PROBE_FIRST_MS to start with,
	-- and again as memory is looked at (memoryStep).
	watch = MemoryWatch.new(MemoryWatch.LINES.computer[1], MemoryWatch.LINES.computer[2], TOP)
	if smallDevice then
		timeLoop(PROBE_FIRST_MS)
	end
	settleDevice()
	Quality.pace, Quality.level = -1, -1
	show(start, start)
	local function readForced()
		local dev = if RunService:IsStudio() then workspace:GetAttribute("DevQuality") else nil
		local setting = player:GetAttribute("QualityLevel")
		local level: any = if type(dev) == "number" then dev elseif type(setting) == "number" then setting else nil
		if type(level) == "number" then
			local held = math.clamp(math.floor(level + 0.5), 0, TOP)
			forced = held
			governor:jump(held)
			show(held, math.min(held, memoryMost))
		else
			forced = nil
		end
	end
	workspace:GetAttributeChangedSignal("DevQuality"):Connect(readForced)
	player:GetAttributeChangedSignal("QualityLevel"):Connect(readForced)
	readForced()
	Probe.connect(RunService.Heartbeat, "Quality", step)
end

return Quality
