--!strict
-- Spec: wiki/systems/testing-and-performance.md (The memory test)
-- A phone's memory, read on the phone itself, for admins (the admin panel's "mem test" button): what the client holds
-- as a session goes on, and what the quality levels are worth in memory there. Nothing but a device can say either: a
-- script can't read how much memory a device has, Studio's reading is all of Studio's, and until 2026-11-23 memory's
-- lines were guesses that held the developer's own phone at the bottom level for good (MemoryWatch).
--
-- Two things:
--   - a log of the whole session, kept from the moment the game starts: the client's memory, the pace and the level,
--     every LOG_EVERY seconds. When it's full every other reading goes and the gap doubles, so it always covers the
--     session and never grows.
--   - the test, about three and a half minutes with the phone left alone (swimming on changes what's loaded): the game
--     as it's found, then the top level held, the bottom, the top again, the top with the place's shadows off, and
--     shadows back (PHASES). Memory is read every SAMPLE_EVERY seconds, and at the end of each phase Roblox's own
--     tags, the instances and the scripts' heap. What the bottom level gives back, and how fast, is what holding a
--     level down for memory is worth; "no shadows" says whether a phone keeps shadow maps at all.
-- The result is a few lines to take a picture of, and the same and more as text in a box to copy out (tap it, select
-- all, copy), which is how a phone's numbers get back to a PC.
--
-- The test holds levels through the player's QualityLevel attribute, as the HUD's graphics setting does, and puts back
-- what was there. It turns Lighting.GlobalShadows off itself for one phase and has Quality put the lighting back.
--
-- In Studio, Workspace's DevMemoryTestScale (a number, 0.05 say) plays the test that many times as fast, with every
-- reading it would take, so a playtest can run all of it (tools/admin_playtest.py).

local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local UserInputService = game:GetService("UserInputService")

local FishLooks = require(script.Parent.Parent:WaitForChild("Fish"):WaitForChild("FishLooks"))
local PeopleLooks = require(script.Parent.Parent:WaitForChild("People"):WaitForChild("PeopleLooks"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))
local TextHold = require(script.Parent.Parent:WaitForChild("Hud"):WaitForChild("TextHold"))

local MemoryTest = {}

local VERSION = 2
local LOG_EVERY = 15 -- seconds between the session log's readings, to start with
local LOG_MOST = 240 -- readings kept: an hour at 15 s, and as long as the session lasts once they thin
local SAMPLE_EVERY = 2 -- seconds between a phase's readings
local SERIES_EVERY = 4 -- seconds between the readings of a phase that the result keeps
local LOG_SHOWN = 16 -- readings of the session's log that the picture has room for (the box has them all)
-- Milliseconds the test times the loop for on end as it starts (Quality.timeLoop), and the slices it's read out by:
-- the game's own runs of it are a fraction of a millisecond each, and a core that has only just been asked to work may
-- not be at its speed in one. On the developer's phone the first test's 30 ms came out slower than the short runs'
-- best (27.7 ns against 21.3) and both slower than its bench (14.3). Low Power Mode was on, which accounts for that;
-- this one is long enough to see a core speed up part-way as well, if one does, and says when.
local BURST_MS = 200
local SLICE_MS = 20

type Phase = { name: string, seconds: number, hold: number?, shadows: boolean? }
-- `hold`: the level held (none: as the game has it). `shadows` false: the place's shadows turned off for the phase.
local PHASES: { Phase } = {
	{ name = "as found", seconds = 20 },
	{ name = "max", seconds = 40, hold = 3 },
	{ name = "low", seconds = 60, hold = 0 },
	{ name = "max again", seconds = 40, hold = 3 },
	{ name = "no shadows", seconds = 30, hold = 3, shadows = false },
	{ name = "shadows back", seconds = 20, hold = 3 },
}

local player = Players.LocalPlayer

-- The session's log: seconds since the game started, MB, the pace and the level.
local startedAt = os.clock()
local logEvery = LOG_EVERY
local logT: { number } = {}
local logMb: { number } = {}
local logPace: { number } = {}
local logLevel: { number } = {}
local firstMb, mostMb = 0, 0
local logging = false

-- The test: whether it's running, what it has found, and its window.
local running = false
local result: { [string]: any }? = nil
local gui: ScreenGui? = nil
local words: TextLabel? = nil
local box: TextBox? = nil
local run = 0 -- counts tests, so one closed part-way stops at its next look
local logShown = false -- the window shows the session's log, not a test (MemoryTest.log)
-- What the game's short runs of the loop had made of it when the last test started, and what that test's long one made
-- (nanoseconds a step; 0: none yet, or not timed).
local stepBefore, stepBurst = 0, 0
local stepSlices: { number } = {}

-- How many times as fast the test plays: 1, or Workspace's DevMemoryTestScale in Studio.
local function quick(): number
	local dev = if RunService:IsStudio() then workspace:GetAttribute("DevMemoryTestScale") else nil
	return if type(dev) == "number" and dev > 0 then math.min(dev, 1) else 1
end

local function totalMb(): number
	local ok, mb = pcall(Stats.GetTotalMemoryUsageMb, Stats)
	return if ok and type(mb) == "number" then mb else 0
end

-- Roblox's own memory tags of half a MB or more, in whole MB, and what they come to.
local function tags(): ({ [string]: number }, number)
	local out: { [string]: number } = {}
	local sum = 0
	for _, tag in Enum.DeveloperMemoryTag:GetEnumItems() do
		local ok, mb = pcall(Stats.GetMemoryUsageMbForTag, Stats, tag)
		if ok and type(mb) == "number" then
			sum += mb
			if mb >= 0.5 then
				out[tag.Name] = math.floor(mb + 0.5)
			end
		end
	end
	return out, sum
end

-- How many instances the client holds (Stats.InstanceCount), or -1 where the engine doesn't say.
local function instances(): number
	local ok, count = pcall(function()
		return (Stats :: any).InstanceCount
	end)
	return if ok and type(count) == "number" then count else -1
end

local function logOne()
	local mb = totalMb()
	if firstMb <= 0 then
		firstMb = mb
	end
	mostMb = math.max(mostMb, mb)
	if #logT >= LOG_MOST then
		-- full: every other reading goes, and they come half as often from here
		local kept = 0
		for i = 2, #logT, 2 do
			kept += 1
			logT[kept], logMb[kept], logPace[kept], logLevel[kept] = logT[i], logMb[i], logPace[i], logLevel[i]
		end
		for i = #logT, kept + 1, -1 do
			logT[i], logMb[i], logPace[i], logLevel[i] = nil, nil, nil, nil
		end
		logEvery *= 2
	end
	table.insert(logT, math.floor(os.clock() - startedAt + 0.5))
	table.insert(logMb, math.floor(mb + 0.5))
	table.insert(logPace, Quality.pace)
	table.insert(logLevel, Quality.level)
end

-- Starts the session's log. The admin panel calls it as the game starts.
function MemoryTest.start()
	if logging then
		return
	end
	logging = true
	startedAt = os.clock()
	task.spawn(function()
		logOne()
		while true do
			task.wait(logEvery)
			logOne()
		end
	end)
end

-- Each of `list` to a tenth.
local function roundAll(list: { number }): { number }
	local out: { number } = {}
	for i, v in list do
		out[i] = math.floor(v * 10 + 0.5) / 10
	end
	return out
end

-- What Roblox tells a script about the device, and what the quality levels made of it.
local function device(): { [string]: any }
	local camera = workspace.CurrentCamera
	local viewport = if camera then camera.ViewportSize else Vector2.zero
	local displaySize, preferredInput, saved = "?", "?", -1
	local tracking: any = nil
	pcall(function()
		displaySize = (GuiService :: any).ViewportDisplaySize.Name
	end)
	pcall(function()
		preferredInput = (UserInputService :: any).PreferredInput.Name
	end)
	pcall(function()
		saved = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	pcall(function()
		tracking = (Stats :: any).MemoryTrackingEnabled
	end)
	local kind, stepNs, soft, hard = Quality.device()
	return {
		points = { math.floor(viewport.X + 0.5), math.floor(viewport.Y + 0.5) },
		size = displaySize,
		input = preferredInput,
		touch = UserInputService.TouchEnabled,
		roblox = saved, -- Roblox's own graphics level: 0 is Automatic
		tracking = tracking,
		kind = kind,
		stepNs = math.floor(stepNs * 10 + 0.5) / 10,
		-- the short runs' best as the test started, and the best of the test's own long run of the loop
		stepBefore = math.floor(stepBefore * 10 + 0.5) / 10,
		stepBurst = math.floor(stepBurst * 10 + 0.5) / 10,
		-- that long run's best by each SLICE_MS of it, in turn
		stepSlices = roundAll(stepSlices),
		lines = { soft, hard },
		start = player:GetAttribute("QualityStart"),
		blind = player:GetAttribute("QualityBlind"),
		place = game.PlaceVersion,
	}
end

local function round1(v: number): number
	return math.floor(v * 10 + 0.5) / 10
end

-- A string of digits, one a reading: the session's paces and levels.
local function digits(list: { number }): string
	local out = table.create(#list)
	for i, v in list do
		out[i] = tostring(math.clamp(math.floor(v + 0.5), 0, 9))
	end
	return table.concat(out)
end

-- Everything found so far: the device, the session's log and the test's phases (none before a test has run).
local function gather(phases: { { [string]: any } }): { [string]: any }
	local fps = Quality.rates()
	local now = totalMb()
	mostMb = math.max(mostMb, now)
	return {
		v = VERSION,
		at = os.date("!%Y-%m-%d %H:%MZ"),
		device = device(),
		session = {
			seconds = math.floor(os.clock() - startedAt + 0.5),
			first = math.floor(firstMb + 0.5),
			most = math.floor(mostMb + 0.5),
			now = math.floor(now + 0.5),
			t = logT,
			mb = logMb,
			pace = digits(logPace),
			level = digits(logLevel),
			every = logEvery,
			instances = instances(),
			heap = round1(gcinfo() / 1024),
			tight = Quality.tight,
		},
		fps = round1(fps),
		phases = phases,
	}
end

-- Every tag of a phase, biggest first, in one line: "Internal 412, GraphicsTexture 310, ...".
local function tagLine(p: { [string]: any }): string
	local t: { [string]: number } = p.tags or {}
	local names: { string } = {}
	for name in t do
		table.insert(names, name)
	end
	table.sort(names, function(a: string, b: string): boolean
		if t[a] ~= t[b] then
			return t[a] > t[b]
		end
		return a < b
	end)
	local parts = table.create(#names)
	for i, name in names do
		parts[i] = string.format("%s %d", name, t[name])
	end
	return table.concat(parts, ", ")
end

-- The session's log in at most LOG_SHOWN readings, evenly taken, the last among them: enough to see which way it goes.
local function logLine(s: { [string]: any }): string
	local mb: { number } = s.mb
	local n = #mb
	if n == 0 then
		return "log: nothing yet"
	end
	local shown = math.min(n, LOG_SHOWN)
	local parts = table.create(shown)
	for i = 1, shown do
		local at = if shown == 1 then n else 1 + math.floor((i - 1) * (n - 1) / (shown - 1) + 0.5)
		parts[i] = tostring(mb[at])
	end
	local t: { number } = s.t
	return string.format(
		"log, %d readings from %d s to %d s, %d of them: %s",
		n,
		t[1],
		t[n],
		shown,
		table.concat(parts, " ")
	)
end

-- A phase's line of the picture: who, at what, from how much to how much, and where it is.
local function line(p: { [string]: any }): string
	local t = p.tags or {}
	local function tag(name: string): number
		local v = t[name]
		return if type(v) == "number" then v else 0
	end
	if p.skipped then
		return string.format("%-12s %s", p.name, p.skipped)
	end
	return string.format(
		"%-12s %d/%d  %4d > %4d  (%d-%d)  tex %d mesh %d snd %d inst %d lua %d int %d rest %d",
		p.name,
		p.pace,
		p.level,
		p.first,
		p.last,
		p.least,
		p.most,
		tag("GraphicsTexture") + tag("GraphicsTextureCharacter"),
		tag("GraphicsMeshParts"),
		tag("Sounds") + tag("StreamingSounds"),
		tag("Instances"),
		tag("LuaHeap"),
		tag("Internal"),
		p.rest
	)
end

-- The picture: a few lines that say it all, for a screenshot.
local function summary(r: { [string]: any }): string
	local d = r.device
	local s = r.session
	local lines = {
		string.format("MEMORY TEST %d   place version %s   %s", r.v, tostring(d.place), r.at),
		string.format(
			"%s screen %dx%d, %s, Roblox graphics %s, loop %.1f ns: %s, lines %d and %d MB%s%s",
			tostring(d.size),
			d.points[1],
			d.points[2],
			tostring(d.input),
			if d.roblox == 0 then "auto" else tostring(d.roblox),
			d.stepNs,
			tostring(d.kind),
			d.lines[1],
			d.lines[2],
			-- (tracking off doesn't mean nothing is read: the total may read all the same, as on the first phone)
			if d.tracking == false then ", memory tracking off" else "",
			if d.blind == true then ", NO MEMORY READING" else ""
		),
		string.format(
			"session %d min %02d s: %d MB at its start, %d now, %d at most; %.0f frames a second; %d instances, scripts %.1f MB%s",
			s.seconds // 60,
			s.seconds % 60,
			s.first,
			s.now,
			s.most,
			r.fps,
			s.instances,
			s.heap,
			if s.tight then "; memory tight" else ""
		),
		logLine(s),
	}
	if #d.stepSlices > 0 then
		local parts = table.create(#d.stepSlices)
		for i, v in d.stepSlices do
			parts[i] = string.format("%.1f", v)
		end
		table.insert(
			lines,
			2,
			string.format(
				"loop: short runs' best %.1f ns; %d ms on end, best of each %d ms: %s",
				d.stepBefore,
				BURST_MS,
				SLICE_MS,
				table.concat(parts, " ")
			)
		)
	end
	if #r.phases > 0 then
		table.insert(lines, "phase        pace/level  MB first > last (least-most)  by Roblox's tags, MB")
		for _, p in r.phases do
			table.insert(lines, line(p))
		end
		-- every tag at the top level and at the bottom, which the lines above only have six of
		for _, p in r.phases do
			if (p.name == "max again" or p.name == "low") and not p.skipped then
				table.insert(lines, string.format("%s: %s", p.name, tagLine(p)))
			end
		end
	end
	return table.concat(lines, "\n")
end

local function close()
	run += 1
	logShown = false
	if gui then
		gui:Destroy()
	end
	gui, words, box = nil, nil, nil
end

-- The window: the words, and under them "copy" (shows the box of text) and "close". Built when asked for, destroyed
-- when closed.
local function open()
	if gui then
		return
	end
	local made = Instance.new("ScreenGui")
	made.Name = "MemoryTest"
	made.ResetOnSpawn = false
	made.DisplayOrder = 60
	made.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	-- Roblox's Text Size setting would draw its words bigger than its box (TextHold)
	TextHold.watch(made)
	local panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel.Position = UDim2.new(0.5, 0, 0, 8)
	panel.Size = UDim2.new(1, -24, 0, 0)
	panel.AutomaticSize = Enum.AutomaticSize.Y
	panel.BackgroundColor3 = Color3.fromRGB(8, 18, 28)
	panel.BackgroundTransparency = 0 -- nothing under it shows through its words: it's there to be read in a picture
	panel.BorderSizePixel = 0
	panel.Parent = made
	local widest = Instance.new("UISizeConstraint")
	widest.MaxSize = Vector2.new(640, math.huge)
	widest.Parent = panel
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 8), UDim.new(0, 8)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
	pad.Parent = panel
	local stack = Instance.new("UIListLayout")
	stack.Padding = UDim.new(0, 6)
	stack.SortOrder = Enum.SortOrder.LayoutOrder
	stack.Parent = panel
	local label = Instance.new("TextLabel")
	label.Name = "Words"
	label.LayoutOrder = 1
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 0)
	label.AutomaticSize = Enum.AutomaticSize.Y
	label.Font = Enum.Font.Code
	label.TextSize = 10
	label.TextColor3 = Color3.fromRGB(210, 240, 255)
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextYAlignment = Enum.TextYAlignment.Top
	label.TextWrapped = true
	label.Text = ""
	label.Parent = panel
	local copy = Instance.new("TextBox")
	copy.Name = "Copy"
	copy.LayoutOrder = 2
	copy.Size = UDim2.new(1, 0, 0, 70)
	copy.BackgroundColor3 = Color3.fromRGB(20, 30, 40)
	copy.BorderSizePixel = 0
	copy.TextColor3 = Color3.fromRGB(200, 230, 255)
	copy.TextXAlignment = Enum.TextXAlignment.Left
	copy.TextYAlignment = Enum.TextYAlignment.Top
	copy.TextWrapped = true
	copy.ClearTextOnFocus = false
	copy.MultiLine = true
	copy.TextSize = 8
	copy.Font = Enum.Font.Code
	copy.Text = ""
	copy.ClipsDescendants = true
	copy.Visible = false
	copy.Parent = panel
	local row = Instance.new("Frame")
	row.Name = "Buttons"
	row.LayoutOrder = 3
	row.BackgroundTransparency = 1
	row.Size = UDim2.new(1, 0, 0, 24)
	row.Parent = panel
	local function button(name: string, text: string, at: number, act: () -> ())
		local b = Instance.new("TextButton")
		b.Name = name
		b.Position = UDim2.fromOffset(at, 0)
		b.Size = UDim2.fromOffset(84, 24)
		b.BackgroundColor3 = Color3.fromRGB(40, 90, 130)
		b.BorderSizePixel = 0
		b.Font = Enum.Font.Code
		b.TextSize = 11
		b.TextColor3 = Color3.new(1, 1, 1)
		b.Text = text
		b.Parent = row
		b.Activated:Connect(function()
			act()
		end)
	end
	button("CopyBox", "copy box", 0, function()
		copy.Visible = not copy.Visible
	end)
	button("Close", "close", 92, function()
		close()
	end)
	made.Parent = player:WaitForChild("PlayerGui")
	gui, words, box = made, label, copy
end

-- Shows what's found: the picture's lines, and the same and more as text in the box.
local function show(r: { [string]: any }, note: string?)
	open()
	local label, copy = words, box
	if label and copy then
		label.Text = summary(r) .. (if note then "\n" .. note else "")
		local ok, json = pcall(HttpService.JSONEncode, HttpService, r)
		copy.Text = if ok then json else "?"
	end
end

-- One phase: holds what it holds, reads memory through it, and says where it ended.
local function measure(phase: Phase, index: number, mine: number): { [string]: any }?
	if phase.hold ~= nil then
		player:SetAttribute("QualityLevel", phase.hold)
	end
	if phase.shadows == false then
		if not Lighting.GlobalShadows then
			-- the place has no shadows to turn off (or the level has them off): nothing to learn here
			return { name = phase.name, skipped = "skipped: shadows are off already" }
		end
		Lighting.GlobalShadows = false
	else
		Quality.relight()
	end
	local series: { number } = {}
	local first, last, most = 0, 0, 0
	local least: number = math.huge
	local elapsed = 0
	while elapsed < phase.seconds do
		if run ~= mine then
			return nil
		end
		local mb = totalMb()
		if elapsed == 0 then
			first = mb
		end
		last = mb
		least = math.min(least, mb)
		most = math.max(most, mb)
		if elapsed % SERIES_EVERY == 0 then
			table.insert(series, math.floor(mb + 0.5))
		end
		local label = words
		if label then
			label.Text = string.format(
				"MEMORY TEST: %s, %d s left of it (%d of %d). %d MB.\nLeave the phone as it is until this says it's done: swimming on changes what's loaded.",
				phase.name,
				phase.seconds - elapsed,
				index,
				#PHASES,
				math.floor(mb + 0.5)
			)
		end
		task.wait(SAMPLE_EVERY * quick())
		elapsed += SAMPLE_EVERY
	end
	local byTag, tagged = tags()
	local schools, fish = FishLooks.stats()
	return {
		name = phase.name,
		pace = Quality.pace,
		level = Quality.level,
		first = math.floor(first + 0.5),
		last = math.floor(last + 0.5),
		least = math.floor(least + 0.5),
		most = math.floor(most + 0.5),
		mb = series,
		tags = byTag,
		-- what no tag counts: the engine's own share, mostly
		rest = math.floor(math.max(last - tagged, 0) + 0.5),
		instances = instances(),
		heap = round1(gcinfo() / 1024),
		schools = schools,
		fish = fish,
		people = PeopleLooks.count(),
	}
end

-- Runs the test, or, while one runs or its result shows, closes it. The admin panel's "mem test" button.
function MemoryTest.toggle()
	if gui then
		close()
		return
	end
	if running then
		return
	end
	running = true
	run += 1
	logShown = false
	local mine = run
	open()
	task.spawn(function()
		local before = player:GetAttribute("QualityLevel")
		local phases: { { [string]: any } } = {}
		-- what the short runs of the loop had found, then a long one, which also counts for the device's kind
		local _, short = Quality.device()
		stepBefore = short
		stepBurst, stepSlices = Quality.timeLoop(BURST_MS, SLICE_MS)
		local ok, problem = pcall(function(): string?
			for index, phase in PHASES do
				local found = measure(phase, index, mine)
				if not found then
					return nil
				end
				table.insert(phases, found)
			end
			return nil
		end)
		-- whatever happened, the player's own setting and the place's lighting are as they were
		player:SetAttribute("QualityLevel", before)
		Quality.relight()
		running = false
		local found = gather(phases)
		result = found
		if run == mine then
			show(
				found,
				if ok then "Done. Take a picture of this, or copy the box." else "stopped: " .. tostring(problem)
			)
		end
	end)
end

-- Shows the session so far at once, with no test: its memory at the start, now and at most, and its log. The admin
-- panel's "mem log" button, for a look after a spell of ordinary play. While a test runs its window stays as it is;
-- over a result it shows the session as it is now; pressed again with the log up, it closes.
function MemoryTest.log()
	if running then
		return
	end
	if gui and logShown then
		close()
		return
	end
	logShown = true
	show(gather({}), 'The session so far. Take a picture of this; "mem test" reads the top and bottom levels too.')
end

-- The session so far with no test, or the last test's result: for a look at any time (the player's MemoryTestCommand).
function MemoryTest.report(): string
	local found = result or gather({})
	local ok, json = pcall(HttpService.JSONEncode, HttpService, found)
	return if ok then json else "{}"
end

-- For playtests, which can't click: the player's MemoryTestCommand takes "run" (the test), "log" (the session so far,
-- shown), "report" (what's found so far, into the player's MemoryTestReport as JSON) and "close"; anything after a
-- "#" is ignored, so a nonce repeats one.
player:GetAttributeChangedSignal("MemoryTestCommand"):Connect(function()
	local command = player:GetAttribute("MemoryTestCommand")
	local word = string.match(if type(command) == "string" then command else "", "^(%a+)")
	if word == "run" then
		if not gui and not running then
			MemoryTest.toggle()
		end
	elseif word == "log" then
		MemoryTest.log()
	elseif word == "report" then
		player:SetAttribute("MemoryTestReport", MemoryTest.report())
	elseif word == "close" then
		close()
	end
end)

return MemoryTest
