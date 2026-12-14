--!strict
-- Spec: wiki/systems/sound-effects.md
-- Plays the game's sound effects on this client. Every effect is made by script (prototypes/sfx), and a whole family of
-- one-shots lives in one audio file, a bank: a take is the stretch of its bank from `at` for `length` seconds, played
-- with Sound.PlaybackRegion. SfxBank.luau (generated) says where each take is; SfxIds.luau has each bank's uploaded id.
-- A bank with no upload plays only in Studio, from Studio's own content folder, once tools/sfx_local.py has put it there
-- and turned Workspace's SfxLocal attribute on. Otherwise its effects stay silent.
--
-- The player's own actions play here on the frame they happen, never waiting for the server (a sound 125 ms late is
-- noticed). World sounds play at a position and fade out by their effect's reach. Loops always exist once asked for, and
-- callers set the level they want every frame; the loop eases there and stops playing when it reaches silence.

local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local SoundService = game:GetService("SoundService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local SfxFolder = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Sfx")
local SfxBank = require(SfxFolder:WaitForChild("SfxBank"))
local SfxIds = require(SfxFolder:WaitForChild("SfxIds"))
local SfxConfig = require(script.Parent.SfxConfig)
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))

type Effect = SfxBank.Effect

type Voice = {
	sound: Sound,
	attachment: Attachment?,
	key: string,
	started: number,
	serial: number,
}

type Pool = { voices: { Voice }, size: number, world: boolean, bank: string, usedAt: number }

export type Loop = {
	key: string,
	effect: Effect,
	sound: Sound?,
	attachment: Attachment?,
	target: number, -- the level asked for, 0 to 1 (times the effect's own Volume)
	level: number, -- where it has eased to
	speed: number,
	at: Vector3?,
	quietAt: number?, -- os.clock() it fell silent with its Sound still made; that Sound goes SfxConfig.LOOP_IDLE later
	-- What its Sound's Volume and PlaybackSpeed and its Attachment's place were last set to: a loop holding steady
	-- writes none of them again.
	volume: number,
	pitch: number,
	placed: Vector3?,
}

local Sfx = {}

-- True while the camera is under the water. The camera's module sets it every frame (setUnder).
Sfx.under = true

local effects = SfxBank.effects
local banks = SfxBank.banks
local pools: { [string]: Pool } = {}
local loops: { Loop } = {}
local lastStart: { [string]: number } = {}
local lastTake: { [string]: number } = {}
local warned: { [string]: boolean } = {}
local folder: Folder? = nil
local groups: { [string]: SoundGroup } = {}
local aboveEq: EqualizerSoundEffect? = nil
local started = false
local studio = RunService:IsStudio()
local counts: { [string]: number } = {}

local function warnOnce(key: string, message: string)
	if not warned[key] and studio then
		warned[key] = true
		warn("[Sfx] " .. message)
	end
end

-- The SoundId a bank plays from, or nil while it has none: an upload whose hash matches, or in Studio with SfxLocal on,
-- the copy in Studio's content folder.
local function soundId(name: string): string?
	local bank = banks[name]
	if not bank then
		return nil
	end
	if studio and workspace:GetAttribute("SfxLocal") == true then
		return "rbxasset://sounds/" .. bank.file
	end
	local upload = SfxIds[name]
	if upload and upload.sha1 == bank.sha1 then
		return upload.id
	end
	return nil
end

local function groupFor(effect: Effect): SoundGroup
	if effect.space == "ui" then
		return groups.Interface
	elseif effect.above then
		return groups.Above
	end
	return groups.Effects
end

-- The PlaybackSpeed that pitches an effect for a shark `length` studs long (SfxConfig's size rule).
function Sfx.sizeSpeed(length: number): number
	local semitones = SfxConfig.SIZE_SEMITONES
		- SfxConfig.SIZE_PER_DOUBLING * math.log(math.max(length, 0.5) / SfxConfig.SIZE_LENGTH, 2)
	return 2 ^ (semitones / 12)
end

local function newVoice(pool: Pool): Voice
	local sound = Instance.new("Sound")
	sound.Name = pool.bank
	sound.PlaybackRegionsEnabled = true
	local attachment: Attachment? = nil
	if pool.world then
		local a = Instance.new("Attachment")
		a.Name = "Sfx_" .. pool.bank
		a.Parent = workspace.Terrain
		sound.RollOffMode = Enum.RollOffMode.InverseTapered
		sound.RollOffMinDistance = SfxConfig.ROLLOFF_MIN
		sound.Parent = a
		attachment = a
	else
		sound.Parent = folder
	end
	local voice: Voice = { sound = sound, attachment = attachment, key = "", started = -math.huge, serial = 0 }
	table.insert(pool.voices, voice)
	return voice
end

-- A voice for `key`: a free one, or if the effect already sounds as many times as it may, its oldest, or failing both
-- the oldest in the pool.
local function claim(pool: Pool, key: string, cap: number): Voice
	local free: Voice? = nil
	local oldest: Voice? = nil
	local oldestOfKey: Voice? = nil
	local count = 0
	for _, v in pool.voices do
		local playing = v.sound.IsPlaying
		if playing and v.key == key then
			count += 1
			if not oldestOfKey or v.started < oldestOfKey.started then
				oldestOfKey = v
			end
		end
		if not playing and not free then
			free = v
		end
		if not oldest or v.started < oldest.started then
			oldest = v
		end
	end
	if count >= cap and oldestOfKey then
		return oldestOfKey
	elseif free then
		return free
	elseif #pool.voices < pool.size or not oldest then
		return newVoice(pool)
	end
	return oldest :: Voice
end

local function poolFor(bank: string, world: boolean): Pool
	local name = bank .. (if world then "|3d" else "|2d")
	local pool = pools[name]
	if not pool then
		pool = {
			voices = {},
			size = if world then SfxConfig.VOICES_3D else SfxConfig.VOICES_2D,
			world = world,
			bank = bank,
			usedAt = os.clock(),
		}
		pools[name] = pool
	end
	return pool
end

-- Plays a one-shot. `at` places a world effect in the world (without it, it plays as the player's own); `size` is the
-- shark's length in studs, for effects pitched by size; `gain` scales its level; `semitones` shifts it further.
-- Returns the Sound playing it, or nil if it didn't play (too soon after the last, out of reach, or not loaded).
function Sfx.play(key: string, at: Vector3?, size: number?, gain: number?, semitones: number?): Sound?
	if not started then
		return nil
	end
	local effect = effects[key]
	if not effect then
		warnOnce(key, "no effect called " .. key)
		return nil
	end
	if effect.loop then
		warnOnce(key, key .. " is a loop: use Sfx.loop")
		return nil
	end
	local now = os.clock()
	if effect.gap > 0 and now - (lastStart[key] or -math.huge) < effect.gap then
		return nil
	end
	-- given a place, anything but the interface plays there: another shark's snap is the same effect as yours
	local world = at ~= nil and effect.space ~= "ui"
	if world then
		local camera = workspace.CurrentCamera
		if camera and (camera.CFrame.Position - (at :: Vector3)).Magnitude > effect.reach then
			return nil
		end
	end
	local id = soundId(effect.bank)
	if not id then
		warnOnce(effect.bank, "bank " .. effect.bank .. " has no upload; tools/sfx_local.py plays it in Studio")
		return nil
	end
	local count = #effect.takes
	local pick = 1
	if count > 1 then
		local last = lastTake[key]
		if last then
			pick = math.random(1, count - 1)
			if pick >= last then
				pick += 1
			end
		else
			pick = math.random(1, count)
		end
	end
	lastTake[key] = pick
	lastStart[key] = now
	local take = effect.takes[pick]
	local speed = if effect.sized and size then Sfx.sizeSpeed(size) else 1
	if count >= 4 then
		speed *= 2 ^ ((math.random() * 2 - 1) * SfxConfig.JITTER_SEMITONES / 12)
	end
	if semitones then
		speed *= 2 ^ (semitones / 12)
	end
	local pool = poolFor(effect.bank, world)
	pool.usedAt = now
	local voice = claim(pool, key, effect.voices)
	local sound = voice.sound
	sound:Stop()
	if sound.SoundId ~= id then
		sound.SoundId = id
	end
	sound.SoundGroup = groupFor(effect)
	sound.PlaybackRegion = NumberRange.new(take.at, take.at + take.length)
	sound.TimePosition = take.at
	sound.Volume = take.volume * (gain or 1) * SfxConfig.MASTER
	sound.PlaybackSpeed = speed
	if world and voice.attachment then
		voice.attachment.WorldPosition = at :: Vector3
		sound.RollOffMaxDistance = effect.reach
	end
	voice.key = key
	voice.started = now
	voice.serial += 1
	local serial = voice.serial
	sound:Play()
	if studio and folder then
		-- for the playtests: how many times each effect has played (tools/sfx_local.py check)
		local name = string.gsub(key, "%.", "_")
		counts[name] = (counts[name] or 0) + 1
		folder:SetAttribute(name, counts[name])
	end
	-- The region ends it; this frees the voice even if a region runs on
	task.delay(take.length / speed + 0.05, function()
		if voice.serial == serial then
			sound:Stop()
		end
	end)
	return sound
end

-- Whether `key` started within the last `seconds`: a refusal's knocks make its warning alert's own unneeded.
function Sfx.recent(key: string, seconds: number): boolean
	return os.clock() - (lastStart[key] or -math.huge) < seconds
end

-- A loop for `key`, silent until set. `world` places it in the world (setLoop's `at`).
function Sfx.loop(key: string, world: boolean?): Loop?
	local effect = effects[key]
	if not effect or not effect.loop then
		warnOnce(key, "no loop called " .. key)
		return nil
	end
	local loop: Loop = { key = key, effect = effect, target = 0, level = 0, speed = 1, at = nil, volume = 0, pitch = 1 }
	if world then
		local a = Instance.new("Attachment")
		a.Name = "SfxLoop_" .. key
		a.Parent = workspace.Terrain
		loop.attachment = a
	end
	table.insert(loops, loop)
	return loop
end

-- What a loop should do now: its level (0 to 1, eased), its speed, and where it is if it's in the world.
function Sfx.setLoop(loop: Loop?, level: number, speed: number?, at: Vector3?)
	if not loop then
		return
	end
	loop.target = math.clamp(level, 0, 4)
	loop.speed = speed or 1
	loop.at = at
end

local function makeLoopSound(loop: Loop): Sound?
	local id = soundId(loop.effect.bank)
	if not id then
		return nil
	end
	local sound = Instance.new("Sound")
	sound.Name = loop.key
	sound.SoundId = id
	sound.Looped = true
	sound.SoundGroup = groupFor(loop.effect)
	sound.Volume = 0
	loop.volume, loop.pitch = 0, 1 -- as a new Sound has them
	if loop.attachment then
		sound.RollOffMode = Enum.RollOffMode.InverseTapered
		sound.RollOffMinDistance = SfxConfig.ROLLOFF_MIN
		sound.RollOffMaxDistance = loop.effect.reach
		sound.Parent = loop.attachment
	else
		sound.Parent = folder
	end
	loop.sound = sound
	return sound
end

-- A bank is decoded whole into memory while any Sound has its id, and comes out again when the last one is destroyed
-- (measured in Studio, 2026-11-14: four banks, 70 s of audio, were 4.4 MB loaded, and 3.3 MB came back within 6 s of
-- their Sounds being destroyed; all 30 banks are 20 to 27 MB). So a bank's voices go once none of them has played for
-- VOICE_IDLE seconds, sooner while memory is tight, and are made again by the next effect from that bank; its file is
-- still in the client's disk cache from the preload at the start, so it's back within the frame or two a first play
-- takes anyway.
local trimAt = 0
local function trimVoices(clock: number)
	trimAt = clock + SfxConfig.IDLE_CHECK
	local idle = if Quality.tight then SfxConfig.VOICE_IDLE_TIGHT else SfxConfig.VOICE_IDLE
	for _, pool in pools do
		if #pool.voices == 0 or clock - pool.usedAt < idle then
			continue
		end
		local busy = false
		for _, voice in pool.voices do
			if voice.sound.IsPlaying then
				busy = true
				break
			end
		end
		if not busy then
			for _, voice in pool.voices do
				voice.serial += 1
				voice.sound:Destroy()
				if voice.attachment then
					voice.attachment:Destroy()
				end
			end
			table.clear(pool.voices)
		end
	end
end

-- Every loop, every frame: its level eased to what's asked of it. A loop with no Sound costs a few sums here; one
-- holding steady (a level within LOOP_SETTLED of what's asked is given it) writes nothing to its Sound; and the
-- camera is asked where it is once, and only if a loop in the world has a place.
local function stepLoops(dt: number)
	local ease = 1 - math.exp(-SfxConfig.LOOP_EASE * dt)
	local eye: Vector3?, looked = nil, false
	local clock = os.clock()
	if clock >= trimAt then
		trimVoices(clock)
	end
	local loopIdle = if Quality.tight then SfxConfig.LOOP_IDLE_TIGHT else SfxConfig.LOOP_IDLE
	local settled = SfxConfig.LOOP_SETTLED
	for _, loop in loops do
		local target = loop.target
		local at = loop.at
		local attachment = loop.attachment
		if attachment and at then
			if at ~= loop.placed then
				loop.placed = at
				attachment.WorldPosition = at
			end
			if not looked then
				looked = true
				local camera = workspace.CurrentCamera
				eye = if camera then camera.CFrame.Position else nil
			end
			if eye and (eye - at).Magnitude > loop.effect.reach then
				target = 0
			end
		end
		local level = loop.level
		if level ~= target then
			level += (target - level) * ease
			if math.abs(target - level) < settled then
				level = target
			end
			loop.level = level
		end
		local sound = loop.sound
		if loop.level < 0.002 and target == 0 then
			loop.level = 0
			if sound and sound.IsPlaying then
				sound:Stop()
			end
			if sound then
				-- silent long enough: its Sound goes, and its bank's audio with it, until it's wanted again
				local quietAt = loop.quietAt or clock
				loop.quietAt = quietAt
				if clock - quietAt >= loopIdle then
					sound:Destroy()
					loop.sound = nil
					loop.quietAt = nil
				end
			end
		else
			loop.quietAt = nil
			if not sound then
				sound = makeLoopSound(loop)
			end
			if sound then
				local volume = loop.effect.takes[1].volume * loop.level * SfxConfig.MASTER
				if volume ~= loop.volume then
					loop.volume = volume
					sound.Volume = volume
				end
				if loop.speed ~= loop.pitch then
					loop.pitch = loop.speed
					sound.PlaybackSpeed = loop.speed
				end
				if not sound.IsPlaying then
					sound:Play()
				end
			end
		end
	end
end

-- The camera's module says each frame whether the camera is under the water: sounds from above it are then muffled.
function Sfx.setUnder(under: boolean)
	if under == Sfx.under then
		return
	end
	Sfx.under = under
	local eq = aboveEq
	if eq then
		eq.Enabled = under
	end
	local above = groups.Above
	if above then
		above.Volume = if under then SfxConfig.ABOVE_UNDER_GAIN else 1
	end
end

-- The player's own volumes for effects and the interface, 0 to 1.
function Sfx.setVolumes(effectsVolume: number, interfaceVolume: number)
	if groups.Effects then
		groups.Effects.Volume = math.clamp(effectsVolume, 0, 1)
	end
	if groups.Interface then
		groups.Interface.Volume = math.clamp(interfaceVolume, 0, 1)
	end
end

local function makeGroups()
	local root = Instance.new("SoundGroup")
	root.Name = "SharkSfx"
	root.Parent = SoundService
	local effectsGroup = Instance.new("SoundGroup")
	effectsGroup.Name = "Effects"
	effectsGroup.Parent = root
	local interface = Instance.new("SoundGroup")
	interface.Name = "Interface"
	interface.Parent = root
	local above = Instance.new("SoundGroup")
	above.Name = "Above"
	above.Parent = effectsGroup
	local eq = Instance.new("EqualizerSoundEffect")
	eq.LowGain = 0
	eq.MidGain = SfxConfig.ABOVE_UNDER_MID_DB
	eq.HighGain = SfxConfig.ABOVE_UNDER_HIGH_DB
	eq.Enabled = Sfx.under
	eq.Parent = above
	above.Volume = if Sfx.under then SfxConfig.ABOVE_UNDER_GAIN else 1
	aboveEq = eq
	groups.Effects = effectsGroup
	groups.Interface = interface
	groups.Above = above
	Sfx.setVolumes(SfxConfig.EFFECTS_VOLUME, SfxConfig.INTERFACE_VOLUME)
end

-- Every bank's SoundId, for preloading.
function Sfx.ids(): { string }
	local out = {}
	for name in banks do
		local id = soundId(name)
		if id then
			table.insert(out, id)
		end
	end
	return out
end

function Sfx.start()
	if started then
		return
	end
	started = true
	local f = Instance.new("Folder")
	f.Name = "SharkSfxVoices"
	f.Parent = SoundService
	folder = f
	makeGroups()
	Probe.connect(RunService.Heartbeat, "Sfx", stepLoops)
	task.spawn(function()
		local ids = Sfx.ids()
		if #ids > 0 then
			pcall(function()
				game:GetService("ContentProvider"):PreloadAsync(ids)
			end)
		end
	end)
	-- tools/sfx_local.py turns local files on and off while Studio is open: start again from them
	workspace:GetAttributeChangedSignal("SfxLocal"):Connect(function()
		for _, loop in loops do
			if loop.sound then
				loop.sound:Destroy()
				loop.sound = nil
			end
		end
		table.clear(warned)
	end)
end

return Sfx
