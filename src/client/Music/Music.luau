--!strict
-- Spec: wiki/systems/music.md
-- The music: seven songs, one for each part of the bay, each three layers looping together (calm, tense, full) whose
-- levels follow what the shark is going through, and a sheet of stings played by region (a chime per chord for growing
-- a tier, a fall for dying, a cadence for leaving the sea). Only the layers' levels change; they never seek, so they
-- stay together. All of it is decided here from what this client already knows: music sends nothing.
--
-- A file plays from its upload (MusicIds, while its hash matches MusicBank's) or, in Studio with Workspace's SfxLocal
-- on, from Studio's content folder (tools/sfx_local.py). A song with a file missing stays silent.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local SoundService = game:GetService("SoundService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local MusicFolder = Shared:WaitForChild("Music")
local MusicBank = require(MusicFolder:WaitForChild("MusicBank"))
local MusicIds = require(MusicFolder:WaitForChild("MusicIds"))
local HunterConfig = require(Shared:WaitForChild("Hunters"):WaitForChild("HunterConfig"))
local C = require(script.Parent.MusicConfig)
local Client = script.Parent.Parent
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local HunterLooks = require(Client:WaitForChild("Hunters"):WaitForChild("HunterLooks"))
local EatSounds = require(Client:WaitForChild("Sfx"):WaitForChild("EatSounds"))

type File = MusicBank.File
type SongData = MusicBank.Song
type Layer = {
	sound: Sound,
	file: File,
	level: number,
	target: number,
	tau: number,
	-- a change waiting for its grid point: { target, tau, from (os.clock) }
	next: { target: number, tau: number, from: number }?,
}
type Playing = {
	id: string,
	data: SongData,
	layers: { calm: Layer, tense: Layer, full: Layer },
	stings: { Sound },
	stingFile: File,
	nextSting: number,
	serial: number,
	started: boolean,
	fade: number, -- the song's own level: 1, falling to 0 over SONG_FADE once another song takes over
	lastPos: number,
}
type Levels = { calm: number, tense: number, full: number }

local Music = {}

local RANK: { [string]: number } = { swim = 0, close = 1, charge = 2 }
local SILENT: Levels = { calm = 0, tense = 0, full = 0 }
local studio = RunService:IsStudio()

local group: SoundGroup? = nil
local current: Playing? = nil
local pending: Playing? = nil
local outgoing: { Playing } = {}
local wanted = C.DEFAULT_SONG
local wantedSince = 0 -- os.clock() the camera came over the place whose song is wanted
local state = "swim"
local heldUntil = 0 -- a raised state holds until then
local quietUntil = 0 -- after a death or leaving the sea, the layers stay down until then
local resting = false
local restUntil = 0
local passes = 0
local nextLook = 0
local failedAt: { [string]: number } = {}
local warned: { [string]: boolean } = {}
local mapData: any = nil
local mapLookAt = 0
local tierModel: Instance? = nil
local tierClass = 0
local counts: { [string]: number } = {}
local driftAt = 0
local rng = Random.new()
-- What the shark is going through, the place under the camera and the song's own loop are looked at every C.LOOK
-- seconds, not every frame: `sinceLook` counts up to it (the first frame looks).
local sinceLook = math.huge
-- True while any layer is on its way somewhere: easing to a level, waiting for its grid point, or its song fading out.
-- Only then are levels eased and volumes written, every frame as ever; a song sitting at its levels costs a frame
-- nothing. Set wherever a level is asked for.
local moving = false

local function warnOnce(key: string, message: string)
	if studio and not warned[key] then
		warned[key] = true
		warn("[Music] " .. message)
	end
end

local function count(name: string)
	counts[name] = (counts[name] or 0) + 1
	if studio and group then
		group:SetAttribute(name, counts[name])
	end
end

local function levelsOf(name: string): Levels
	return (MusicBank.states :: any)[name] or SILENT
end

-- The SoundId a file plays from, or nil while it has none.
local function soundId(key: string, file: File): string?
	if studio and workspace:GetAttribute("SfxLocal") == true then
		return "rbxasset://sounds/" .. file.file
	end
	local upload = MusicIds[key]
	if upload and upload.sha1 == file.sha1 then
		return upload.id
	end
	return nil
end

local function newSound(name: string, id: string, looped: boolean): Sound
	local s = Instance.new("Sound")
	s.Name = name
	s.SoundId = id
	s.Looped = looped
	s.Volume = 0
	s.SoundGroup = group
	s.Parent = group
	return s
end

local function newLayer(sound: Sound, file: File): Layer
	return { sound = sound, file = file, level = 0, target = 0, tau = 1, next = nil }
end

-- A song's sounds, made so they start loading; nil if a file has neither an upload nor a local copy.
local function load(id: string): Playing?
	local data = MusicBank.songs[id]
	if not data then
		warnOnce(id, "no song " .. id)
		return nil
	end
	local ids = {
		calm = soundId(id .. "/calm", data.calm),
		tense = soundId(id .. "/tense", data.tense),
		full = soundId(id .. "/full", data.full),
		stings = soundId(id .. "/stings", data.stings),
	}
	if not (ids.calm and ids.tense and ids.full and ids.stings) then
		warnOnce(id, "song " .. id .. " has a file with no upload; tools/sfx_local.py plays it in Studio")
		return nil
	end
	local stings = {}
	for i = 1, 2 do
		local s = newSound(id .. "/stings" .. i, ids.stings :: string, false)
		s.PlaybackRegionsEnabled = true
		table.insert(stings, s)
	end
	return {
		id = id,
		data = data,
		layers = {
			calm = newLayer(newSound(id .. "/calm", ids.calm :: string, true), data.calm),
			tense = newLayer(newSound(id .. "/tense", ids.tense :: string, true), data.tense),
			full = newLayer(newSound(id .. "/full", ids.full :: string, true), data.full),
		},
		stings = stings,
		stingFile = data.stings,
		nextSting = 1,
		serial = 0,
		started = false,
		fade = 1,
		lastPos = 0,
	}
end

local function loaded(p: Playing): boolean
	return p.layers.calm.sound.IsLoaded
		and p.layers.tense.sound.IsLoaded
		and p.layers.full.sound.IsLoaded
		and p.stings[1].IsLoaded
		and p.stings[2].IsLoaded
end

local function destroy(p: Playing)
	p.serial += 1
	p.layers.calm.sound:Destroy()
	p.layers.tense.sound:Destroy()
	p.layers.full.sound:Destroy()
	for _, s in p.stings do
		s:Destroy()
	end
end

local function position(p: Playing): number
	return p.layers.calm.sound.TimePosition
end

-- Seconds until the next point on a grid of `step` seconds, at least LEAD away.
local function nextOn(p: Playing, step: number): number
	local pos = position(p)
	return math.ceil((pos + C.LEAD) / step) * step - pos
end

local function setLayer(layer: Layer, target: number, tau: number, wait: number)
	moving = true
	if wait <= 0 then
		layer.target, layer.tau, layer.next = target, tau, nil
	else
		layer.next = { target = target, tau = tau, from = os.clock() + wait }
	end
end

local function setLevels(p: Playing, levels: Levels, wait: number, tau: number)
	setLayer(p.layers.calm, levels.calm, tau, wait)
	setLayer(p.layers.tense, levels.tense, tau, wait)
	setLayer(p.layers.full, levels.full, tau, wait)
end

-- A region of the song's stings, `wait` seconds from now.
local function sting(p: Playing, at: number, length: number, wait: number, gain: number)
	local s = p.stings[p.nextSting]
	p.nextSting = p.nextSting % #p.stings + 1
	p.serial += 1
	local serial = p.serial
	task.delay(wait, function()
		if p.serial ~= serial or s.Parent == nil then
			return
		end
		s:Stop()
		s.PlaybackRegion = NumberRange.new(at, at + length)
		s.TimePosition = at
		s.Volume = p.stingFile.volume * gain * C.MASTER
		s:Play()
		task.delay(length + 0.25, function()
			if p.serial == serial and s.Parent then
				s:Stop()
			end
		end)
	end)
end

local function startSong(p: Playing)
	for _, layer in { p.layers.calm, p.layers.tense, p.layers.full } do
		layer.sound.TimePosition = 0
	end
	-- the three start in the same frame and loop the same length, so they stay together
	p.layers.calm.sound:Play()
	p.layers.tense.sound:Play()
	p.layers.full.sound:Play()
	p.started = true
	p.lastPos = 0
	passes = 0
	resting = false
	setLevels(p, if quietUntil > 0 then SILENT else levelsOf(state), 0, C.SONG_IN)
	count("Songs")
	if studio and group then
		group:SetAttribute("Song", p.id)
	end
end

-- The biome under (x, z), from the map's MapData, or nil with no map.
local function biomeAt(x: number, z: number): string?
	local clock = os.clock()
	if not mapData and clock >= mapLookAt then
		mapLookAt = clock + 5
		local folder = Shared:FindFirstChild("Map")
		local module = folder and folder:FindFirstChild("MapData")
		if module and module:IsA("ModuleScript") then
			local ok, data = pcall(function()
				return (require :: any)(module)
			end)
			if ok and type(data) == "table" and type(data.biomeRows) == "table" then
				mapData = data
			end
		end
	end
	local m = mapData
	if not m then
		return nil
	end
	local rows = m.biomeRows
	local cells = #rows
	local i = math.clamp(math.floor((x + m.HALF) / m.BIOME_CELL), 0, cells - 1)
	local j = math.clamp(math.floor((z + m.HALF) / m.BIOME_CELL), 0, cells - 1)
	local code = string.byte(rows[j + 1], i + 1)
	return if code then m.BIOMES[code - 96] else nil
end

local function songHere(): string
	local camera = workspace.CurrentCamera
	local biome = if camera then biomeAt(camera.CFrame.Position.X, camera.CFrame.Position.Z) else nil
	local song = (if biome then C.SONG_BY_BIOME[biome] else nil) or C.DEFAULT_SONG
	local clock = Lighting.ClockTime
	if C.NIGHT_REPLACES[song] and (clock >= C.NIGHT[1] or clock < C.NIGHT[2]) then
		song = C.NIGHT_SONG
	end
	return song
end

-- What the shark is going through, from what this client sees, and (for the playtests, so in Studio only: a device
-- makes no words nobody reads) why.
local function stateNow(): (string, string)
	local root = SharkController.root
	if not root then
		return "swim", "no shark"
	end
	if EatSounds.fighting() then
		return "charge", "fight"
	end
	local drawn = HunterLooks.drawn()
	if next(drawn) == nil then
		return "swim", ""
	end
	local stats = SharkController.stats
	local length = if stats then stats.length else 7.9
	local me = root.Position
	local found, why = "swim", ""
	for _, h in drawn do
		local d = (h.position - me).Magnitude
		local kind = HunterConfig.KINDS[h.kind]
		local charge = math.min(HunterConfig.CHARGE_RANGE * length + (if kind then kind.length else 0), C.CLOSE_RANGE)
		if d <= charge then
			return "charge", if studio then string.format("%s %d studs", h.kind, d) else ""
		elseif d <= C.CLOSE_RANGE then
			found = "close"
			if studio then
				why = string.format("%s %d studs", h.kind, d)
			end
		end
	end
	return found, why
end

local function updateState(clock: number)
	if quietUntil > 0 then
		return
	end
	local now, why = stateNow()
	if studio and group then
		group:SetAttribute("Why", why)
	end
	local nextState = state
	if RANK[now] >= RANK[state] then
		nextState = now
		heldUntil = clock + C.STATE_HOLD
	elseif clock >= heldUntil then
		nextState = now
	end
	if nextState == state then
		return
	end
	local rising = RANK[nextState] > RANK[state]
	state = nextState
	if studio and group then
		group:SetAttribute("State", state)
	end
	if rising then
		resting = false
		passes = 0
	end
	local p = current
	if p and p.started then
		setLevels(
			p,
			levelsOf(state),
			nextOn(p, if rising then p.data.slot else p.data.beat),
			if rising then C.RISE else C.FALL
		)
	end
end

local function updateSongs(clock: number)
	if clock >= nextLook then
		nextLook = clock + C.BIOME_EVERY
		local here = songHere()
		if here ~= wanted then
			wanted = here
			wantedSince = clock
		end
	end
	local p = current
	if p and p.id == wanted then
		if pending then
			destroy(pending)
			pending = nil
		end
		return
	end
	local q = pending
	if q and q.id ~= wanted then
		destroy(q)
		q = nil
		pending = nil
	end
	-- a chase never changes key: the music moves on only in `swim`, and never in the quiet after a death
	local free = p == nil or (state == "swim" and quietUntil == 0)
	-- ...so the next song isn't loaded before then either, nor until the camera has stayed over its place a moment
	-- (the first song loads at once)
	if not q and clock >= (failedAt[wanted] or 0) and (p == nil or (free and clock - wantedSince >= C.SONG_SETTLE)) then
		q = load(wanted)
		pending = q
		if not q then
			failedAt[wanted] = clock + 5
		end
	end
	if q and free and loaded(q) then
		if p then
			table.insert(outgoing, p)
		end
		current = q
		pending = nil
		startSong(q)
	end
end

-- One frame of a layer's level. Returns whether it's still on its way: not at its level yet, or a change waiting.
local function easeLayer(layer: Layer, fade: number, clock: number, dt: number): boolean
	local n = layer.next
	if n and clock >= n.from then
		layer.target, layer.tau, layer.next = n.target, n.tau, nil
	end
	layer.level += (layer.target - layer.level) * (1 - math.exp(-dt / math.max(layer.tau, 1e-3)))
	if math.abs(layer.target - layer.level) < 1e-4 then
		layer.level = layer.target
	end
	layer.sound.Volume = layer.level * layer.file.volume * fade * C.MASTER
	return layer.level ~= layer.target or layer.next ~= nil
end

local function easeSong(p: Playing, clock: number, dt: number): boolean
	local calm = easeLayer(p.layers.calm, p.fade, clock, dt)
	local tense = easeLayer(p.layers.tense, p.fade, clock, dt)
	local full = easeLayer(p.layers.full, p.fade, clock, dt)
	return calm or tense or full
end

-- Rests: after PASSES times round in `swim`, a rest of REST seconds, unless something rises first.
local function updateRest(p: Playing, clock: number)
	local pos = position(p)
	if pos < p.lastPos - 0.5 * p.data.loop and state == "swim" and not resting then
		passes += 1
	end
	p.lastPos = pos
	if state ~= "swim" or quietUntil > 0 then
		passes = 0
		return
	end
	if not resting and C.PASSES > 0 and passes >= C.PASSES then
		resting = true
		restUntil = clock + rng:NextNumber(C.REST[1], C.REST[2])
		setLevels(p, SILENT, 0, C.REST_FADE)
		count("Rests")
	elseif resting and clock >= restUntil then
		resting = false
		passes = 0
		setLevels(p, levelsOf("swim"), nextOn(p, p.data.beat), C.RETURN)
	end
end

-- Growing a tier: the shark's EatClass going up (going down, as after being eaten, plays nothing).
local function watchTier()
	local root = SharkController.root
	local model = root and root.Parent
	if not model then
		return
	end
	local class = model:GetAttribute("EatClass")
	if type(class) ~= "number" then
		return
	end
	if model ~= tierModel then
		tierModel, tierClass = model, class
		return
	end
	if class > tierClass then
		Music.tierUp()
	end
	tierClass = class
end

-- The slow look, every C.LOOK seconds: what the shark is going through, which song its place wants, the end of a
-- quiet, the song's passes and rests, and in Studio what the playtests read. Whatever it decides starts on the song's
-- own grid (a slot, a beat) as it always did, so looking a tenth of a second apart moves nothing that's heard.
local function look(clock: number)
	watchTier()
	updateState(clock)
	updateSongs(clock)
	local p = current
	if p and p.started then
		if quietUntil > 0 and clock >= quietUntil then
			quietUntil = 0
			state = "swim"
			heldUntil = 0
			if studio and group then
				group:SetAttribute("State", state)
			end
			setLevels(p, levelsOf("swim"), nextOn(p, p.data.beat), C.RETURN)
		end
		updateRest(p, clock)
	end
	if studio and group and p and clock >= driftAt then
		-- for the playtests: the levels, and how far apart the layers have drifted (ms)
		driftAt = clock + 0.5
		local a, b, c = p.layers.calm.sound, p.layers.tense.sound, p.layers.full.sound
		local drift = math.max(math.abs(a.TimePosition - b.TimePosition), math.abs(a.TimePosition - c.TimePosition))
		group:SetAttribute("Drift", math.floor(math.min(drift, p.data.loop - drift) * 1000 + 0.5))
		group:SetAttribute("Calm", math.floor(p.layers.calm.level * 100 + 0.5) / 100)
		group:SetAttribute("Tense", math.floor(p.layers.tense.level * 100 + 0.5) / 100)
		group:SetAttribute("Full", math.floor(p.layers.full.level * 100 + 0.5) / 100)
		group:SetAttribute("Resting", resting)
		group:SetAttribute("Playing", a.IsPlaying and a.IsLoaded)
	end
end

-- Every frame while a layer is on its way (`moving`): each one's level eased by the frame's own time, exactly as
-- before, and the songs fading out taken down in a straight line and destroyed.
local function ease(clock: number, dt: number)
	local busy = false
	local p = current
	if p and p.started then
		busy = easeSong(p, clock, dt)
	end
	for i = #outgoing, 1, -1 do
		local o = outgoing[i]
		o.fade -= dt / C.SONG_FADE
		if o.fade <= 0 then
			destroy(o)
			table.remove(outgoing, i)
		else
			easeSong(o, clock, dt)
			busy = true
		end
	end
	moving = busy
end

local function step(dt: number)
	local clock = os.clock()
	sinceLook += dt
	if sinceLook >= C.LOOK then
		sinceLook = 0
		look(clock)
	end
	if moving then
		ease(clock, dt)
	end
end

local function chordAt(data: SongData, at: number): number
	for i, finish in data.chords do
		if at < finish then
			return i
		end
	end
	return 1
end

-- A quiet chime from the chord playing, on the sting grid; too close to a chord change, the next chord's.
function Music.tierUp()
	local p = current
	if not p or not p.started then
		return
	end
	local d = p.data
	local wait = nextOn(p, d.grid)
	local at = (position(p) + wait) % d.loop
	local index = chordAt(d, at)
	local left = d.chords[index] - at
	if left < d.fit then
		wait += left
		index = index % #d.chords + 1
	end
	sting(p, d.tier[index], d.cell - 0.05, wait, C.TIER_GAIN[state] or 1)
	count("Chimes")
end

-- Eaten: on the next slot every layer cuts out under the song's fall, and the music comes back calm DIE_HOLD later.
function Music.died()
	local p = current
	if not p or not p.started then
		return
	end
	local wait = nextOn(p, p.data.slot)
	sting(p, p.data.die[1], p.data.die[2], wait, 1)
	setLevels(p, SILENT, wait, C.DIE_CUT)
	quietUntil = os.clock() + C.DIE_HOLD
	resting = false
	count("Deaths")
end

-- Out of the sea: the layers drain under a cadence on the sting grid. Nothing calls it yet; no mechanic leaves the sea.
function Music.left()
	local p = current
	if not p or not p.started then
		return
	end
	local wait = nextOn(p, p.data.grid)
	sting(p, p.data.leave[1], p.data.leave[2], wait, 1)
	setLevels(p, SILENT, wait, C.LEAVE_CUT)
	quietUntil = os.clock() + C.LEAVE_HOLD
	resting = false
	count("Leaves")
end

-- The Settings slider: 0 to 1.
function Music.setVolume(volume: number)
	if group then
		group.Volume = math.clamp(volume, 0, 1)
	end
end

function Music.state(): string
	return state
end

function Music.start()
	if group then
		return
	end
	local g = Instance.new("SoundGroup")
	g.Name = "SharkMusic"
	g.Volume = 1
	g.Parent = SoundService
	group = g
	if studio then
		g:SetAttribute("State", state)
	end
	Probe.connect(RunService.Heartbeat, "Music", step)
	-- tools/sfx_local.py turns the local files on and off while Studio is open: start again from them
	workspace:GetAttributeChangedSignal("SfxLocal"):Connect(function()
		for _, p in { current, pending } do
			if p then
				destroy(p)
			end
		end
		for _, o in outgoing do
			destroy(o)
		end
		table.clear(outgoing)
		table.clear(failedAt)
		current, pending = nil, nil
	end)
end

return Music
