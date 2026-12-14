--!strict
-- The client's entry point.

local Players = game:GetService("Players")

-- The map prototype's place can be set to explore the map with an avatar instead (prototypes/map/tools/game.py off).
if workspace:GetAttribute("SharkGame") == false then
	return
end

local Input = require(script.Movement.Input)
local SharkCamera = require(script.Movement.SharkCamera)
local SharkController = require(script.Movement.SharkController)
local TouchControls = require(script.Movement.TouchControls)
local SharkLooks = require(script.Look.SharkLooks)
local RiderLooks = require(script.Look.RiderLooks)
local SwimFx = require(script.Look.SwimFx)
local FishLooks = require(script.Fish.FishLooks)
local HunterLooks = require(script.Hunters.HunterLooks)
local PeopleLooks = require(script.People.PeopleLooks)
local EatEffects = require(script.Eating.EatEffects)
local CarcassLooks = require(script.Eating.CarcassLooks)
local Eating = require(script.Eating.Eating)
local PreyMarker = require(script.Eating.PreyMarker)
local BreakLooks = require(script.Break.BreakLooks)
local Breaking = require(script.Break.Breaking)
local VehicleBodies = require(script.Break.VehicleBodies)
local Hud = require(script.Hud.Hud)
local Leaderboard = require(script.Hud.Leaderboard)
local RobloxUi = require(script.Hud.RobloxUi)
local Admin =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Dev"):WaitForChild("Admin"))
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
-- (The dev modules, script.Dev, aren't required here: each is required below, where it's started, and only on a
-- client that will use it. A player who isn't an admin, in a place with its map and no frame probe, loads none.)
local Sfx = require(script.Sfx.Sfx)
local SharkSounds = require(script.Sfx.SharkSounds)
local WorldSounds = require(script.Sfx.WorldSounds)
local Music = require(script.Music.Music)
local Quality = require(script.Quality)

-- Where our stubs (src/stubs) aren't installed, as in the map prototype's place, Roblox's own PlayerModule runs, and
-- its controls would read the same keys. Turn them off. Our stub is an empty table, so this fails quietly there.
-- Roblox's own shift lock goes too: the game's camera has its own on Shift (Input).
pcall(function()
	Players.LocalPlayer.DevEnableMouseLock = false
end)
task.spawn(function()
	local module = Players.LocalPlayer:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule", 10)
	if module and module:IsA("ModuleScript") then
		pcall(function()
			local playerModule: any = (require :: any)(module)
			playerModule:GetControls():Disable()
		end)
	end
end)

-- The frame probe closes each frame before anything else hears of it (Workspace's PerfProbe turns it on).
Probe.start()
-- How much this device draws, before anything that draws starts.
Quality.start()
-- the sound player first: everything below may play a sound as it starts
Sfx.start()
Input.start(script)
TouchControls.start()
SharkController.start()
SharkCamera.start()
SharkLooks.start()
RiderLooks.start()
SwimFx.start()
FishLooks.start()
HunterLooks.start()
PeopleLooks.start()
EatEffects.start()
CarcassLooks.start()
Eating.start()
BreakLooks.start()
VehicleBodies.start()
Breaking.start()
SharkSounds.start()
WorldSounds.start()
Music.start()
Hud.start({
	shark = function(): BasePart?
		return SharkController.root
	end,
	boost = function(): (number, boolean)
		local state = SharkController.state
		return if state then state.meter else 1, state ~= nil and state.boosting
	end,
})
RobloxUi.start()
-- touches on the HUD are the HUD's, not the joystick's or the camera's
TouchControls.blocked = Hud.covers
-- Roblox's own menus and prompts, which the player board opens, take the fingers already down: let go of them first
Leaderboard.beforeRobloxMenu = function()
	TouchControls.releaseAll()
end
-- the toasts go to the HUD's one alert line; your eats count for its (stand-in) quests and Field Guide
EatEffects.onToast = function(text: string)
	Hud.say(text, "danger")
end
Eating.onEaten = function(species: string?)
	Hud.ate(species)
	-- your rider cheers
	RiderLooks.cheer()
end
-- and flinches when your shark is bitten
EatEffects.onHurt = RiderLooks.hurt
-- a loose piece of something broken sloshes the ring like any eat; a whole thing eaten, and your rider cheers
Breaking.onEaten = function(_kind: string, whole: boolean)
	Hud.ate(nil)
	if whole then
		RiderLooks.cheer()
	end
end
-- the ring round the nearest thing your shark eats whole, its arrow kept in the open water between the HUD's parts,
-- standing down while you've something in your jaws
PreyMarker.area = Hud.area
PreyMarker.busy = Eating.busy
PreyMarker.start()
Hud.fishNearby(function(): number
	local root = SharkController.root
	if not root then
		return 0
	end
	local n = 0
	for _, school in FishLooks.schools() do
		if (school.record.center - root.Position).Magnitude < 220 then
			n += 1
		end
	end
	return n
end)
-- The stand-in sea, only in a place with no map (the map draws its own: DevSurface.start's own test, made here so a
-- place with a map doesn't load the module either).
if not workspace:FindFirstChild("Map") then
	local DevSurface = require(script.Dev.DevSurface)
	DevSurface.start()
end
-- The frame probe's panel, only with the probe on (Workspace's PerfProbe as the game starts: PerfPanel.start's own
-- test).
if Probe.on then
	local PerfPanel = require(script.Dev.PerfPanel)
	PerfPanel.counts = function(): { [string]: number }
		local schools, fish = FishLooks.stats()
		local sharks, swimming, riders = 0, 0, 0
		for model, look in SharkLooks.all() do
			sharks += 1
			if look.live then
				swimming += 1
			end
			local rider = RiderLooks.riderOf(model)
			if rider and rider.shown then
				riders += 1
			end
		end
		local hunters = 0
		for _ in HunterLooks.drawn() do
			hunters += 1
		end
		local carcasses = 0
		for _, entry in CarcassLooks.all() do
			if entry.rig or entry.rigid or entry.person then
				carcasses += 1
			end
		end
		local fps, rate = Quality.rates()
		local debris, debrisMoving = BreakLooks.stats()
		return {
			quality = Quality.level,
			qualityPace = Quality.pace,
			qualityFps = math.floor(fps * 10 + 0.5) / 10,
			qualityRate = math.floor(rate * 10 + 0.5) / 10,
			schools = schools,
			fishDrawn = fish,
			liveCreatures = #FishLooks.liveNow(),
			sharks = sharks,
			sharksSwimming = swimming,
			ridersShown = riders,
			hunters = hunters,
			carcasses = carcasses,
			people = PeopleLooks.count(),
			debris = debris,
			debrisMoving = debrisMoving,
		}
	end
	PerfPanel.start()
end
-- the admin panel and the spawner: in Studio, and for the experience's owner in a live server (Admin)
if Admin.allowed(Players.LocalPlayer) then
	local DevPanel = require(script.Dev.DevPanel)
	local Spawner = require(script.Dev.Spawner)
	DevPanel.start()
	Spawner.start()
end
