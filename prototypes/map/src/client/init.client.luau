--!strict
-- Spec: wiki/systems/map.md
-- Brickwater Bay prototype, client: the water from the bake-off (tier 1 surface, splashes, foam,
-- whitecaps, the underwater dressing) with the map's biome-aware look, the time-of-day presets
-- and the explorer (walk as an avatar, or swim as a stand-in shark of any tier).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Water = script:WaitForChild("Water")
local Droplets = require(Water:WaitForChild("Droplets"))
local Flipbook = require(Water:WaitForChild("Flipbook"))
local Foam = require(Water:WaitForChild("Foam"))
local Look = require(Water:WaitForChild("Look"))
local OceanTiles = require(Water:WaitForChild("OceanTiles"))
local Ripples = require(Water:WaitForChild("Ripples"))
local Splashes = require(Water:WaitForChild("Splashes"))
local Surface = require(Water:WaitForChild("Surface"))
local UnderwaterFx = require(Water:WaitForChild("UnderwaterFx"))
local Whitecaps = require(Water:WaitForChild("Whitecaps"))
local Explore = require(script:WaitForChild("Explore"))
local TimeOfDay = require(script:WaitForChild("TimeOfDay"))

local WATER_TIER = 1 -- without the game, or until it says otherwise

-- The game picks the water's tier from the frame rate the device holds (its Quality module, wiki/systems/
-- rendering.md): the player's QualityWater attribute, 0 to 2.
local function waterTier(): number
	local player = Players.LocalPlayer
	local wanted = if player then player:GetAttribute("QualityWater") else nil
	return if type(wanted) == "number" then math.clamp(math.floor(wanted + 0.5), 0, 2) else WATER_TIER
end
local tierNow = waterTier()

-- The see-through sea that marks sea level in the edit view goes; the water code draws the sea.
local function clearEditOnly(root: Instance)
	for _, d in root:GetDescendants() do
		if d:GetAttribute("EditOnly") then
			d:Destroy()
		end
	end
end
clearEditOnly(Workspace)
Workspace.DescendantAdded:Connect(function(d)
	if d:GetAttribute("EditOnly") then
		task.defer(d.Destroy, d)
	end
end)

-- The swell stills towards the map's shores, here as on the server, so gameplay's sea is the one that's drawn (D15).
do
	local Shared = ReplicatedStorage:WaitForChild("Shared")
	local coastData = require(Shared:WaitForChild("Map"):WaitForChild("MapData")) :: any
	local Swell = require(Shared:WaitForChild("Water"):WaitForChild("Swell")) :: any
	Swell.setCoasts(coastData.COASTS, coastData.HALF)
end

local assets = ReplicatedStorage:WaitForChild("MapAssets", 15)
Flipbook.init()
Surface.init(if assets then assets:FindFirstChild("WaterPatch") else nil)
Splashes.init()
Droplets.init()
Foam.init()
Whitecaps.init()
Foam.initCoast(
	(require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Map"):WaitForChild("MapData")) :: any).COASTS
)
Whitecaps.setRoughness(Look.roughness)
Look.init()
UnderwaterFx.init()
Surface.start(tierNow)
Foam.setTier(tierNow)
UnderwaterFx.setTier(tierNow)
if Players.LocalPlayer then
	Players.LocalPlayer:GetAttributeChangedSignal("QualityWater"):Connect(function()
		local tier = waterTier()
		if tier ~= tierNow then
			tierNow = tier
			Surface.start(tier)
			Foam.setTier(tier)
			UnderwaterFx.setTier(tier)
		end
	end)
end
Splashes.setRipples(true)
UnderwaterFx.setWindow(true)
TimeOfDay.init(Look)
Explore.init(Look, TimeOfDay)

-- How see-through the sea and its whitecaps are, the tiles and the patch alike: the player's SeaTransparency and
-- WhitecapTransparency attributes, 0 to 1, which the game's settings sliders set (wiki/systems/water.md), or
-- WaterConfig's without them (20% and 0).
local function seaLook()
	local WaterConfig =
		require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig")) :: any
	local player = Players.LocalPlayer
	local sea: any = if player then player:GetAttribute("SeaTransparency") else nil
	local caps: any = if player then player:GetAttribute("WhitecapTransparency") else nil
	sea = if type(sea) == "number" then sea else WaterConfig.SURFACE_TRANSPARENCY
	caps = if type(caps) == "number" then caps else WaterConfig.WHITECAP_TRANSPARENCY
	Surface.setTransparency(sea)
	OceanTiles.setTransparency(sea, caps)
	Foam.setCapTransparency(caps)
	Whitecaps.setCapTransparency(caps)
end
seaLook()
if Players.LocalPlayer then
	Players.LocalPlayer:GetAttributeChangedSignal("SeaTransparency"):Connect(seaLook)
	Players.LocalPlayer:GetAttributeChangedSignal("WhitecapTransparency"):Connect(seaLook)
end

local start = Workspace:GetAttribute("MapStart")
while typeof(start) ~= "number" do
	Workspace:GetAttributeChangedSignal("MapStart"):Wait()
	start = Workspace:GetAttribute("MapStart")
end
local startTime = start :: number

local function waterTime(): number
	return Workspace:GetServerTimeNow() - startTime
end

local tracked: { BasePart } = {}
local camera = Workspace.CurrentCamera

-- The sea (wiki/systems/water.md, The sea): the sunlit FFT tile sea, where the place has its ripple frames, with no
-- choosing (the sea swap went on 2026-11-12). This client bakes the wave field from the seed the server bakes it from,
-- and its gameplay's surface goes over to it (Swell.setOcean) once the server's Workspace SeaKind says "ride", so
-- sharks swim in the sea the server judges, whatever this client can draw. The tiles draw it. A client that can't make
-- them (the experience's Mesh / Image APIs setting off, or no mesh budget left) keeps the swell patch, which then draws
-- the same field, as Swell's samplers answer from it. The player's SeaDrawn attribute says which: "tiles", "patch", or
-- "swell" before the sea is the field. In Studio, Workspace's DevSeaPatch on draws the patch, for testing that.
local seaField: any = nil
local tilesMade = false
local seaOn = false
local tilesOn = false

-- The tiles' reach, budget and foam layer follow the game's quality level (the player's QualityNow).
local function seaQuality()
	if not tilesMade then
		return
	end
	local player = Players.LocalPlayer
	local level = if player then player:GetAttribute("QualityNow") else nil
	OceanTiles.setQuality(if type(level) == "number" then level else 3)
end
if Players.LocalPlayer then
	Players.LocalPlayer:GetAttributeChangedSignal("QualityNow"):Connect(seaQuality)
end

local function applySea()
	local Swell = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("Swell")) :: any
	local wanted = seaField ~= nil and Workspace:GetAttribute("SeaKind") == "ride"
	local patchOnly = RunService:IsStudio() and Workspace:GetAttribute("DevSeaPatch") == true
	local useTiles = wanted and tilesMade and not patchOnly
	if wanted ~= seaOn then
		seaOn = wanted
		Swell.setOcean(if wanted then seaField else nil)
	end
	if useTiles ~= tilesOn then
		tilesOn = useTiles
		Surface.setTiles(useTiles)
		OceanTiles.show(useTiles)
	end
	-- With the tiles the sea for good, the swell patch isn't drawn again: it goes, and its skinned meshes and bones
	-- with it. In a live server nothing hands the sea back (SeaKind stays "ride"). In Studio DevSeaPatch does, so
	-- there the patch stays unless Workspace's DevSeaFree asks for what a live client does.
	if useTiles and (not RunService:IsStudio() or Workspace:GetAttribute("DevSeaFree") == true) then
		Surface.freePatch()
	end
	local player = Players.LocalPlayer
	if player then
		player:SetAttribute("SeaDrawn", if not wanted then "swell" elseif useTiles then "tiles" else "patch")
	end
end

task.spawn(function()
	local WaterShared = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water")
	local OceanConfig = require(WaterShared:WaitForChild("OceanConfig")) :: any
	local frames = game:GetService("MaterialService"):FindFirstChild("WaterFlipbook")
	if not (frames and frames:FindFirstChild(OceanConfig.RIPPLE_PLAIN_PREFIX .. "01")) then
		-- A place from before the sunlit sea: the swell, as the server has it.
		return
	end
	local OceanField = require(WaterShared:WaitForChild("OceanField")) :: any
	local WaterConfig = require(WaterShared:WaitForChild("WaterConfig")) :: any
	local Swell = require(WaterShared:WaitForChild("Swell")) :: any
	-- A few milliseconds a frame, so the game keeps running while it bakes.
	local slice = os.clock()
	local field = OceanField.bake(OceanConfig, function()
		if os.clock() - slice > 0.004 then
			task.wait()
			slice = os.clock()
		end
	end)
	local made, problem = OceanTiles.start(OceanConfig, field, Workspace, WaterConfig.SEA_LEVEL_Y, Swell.calm)
	if made then
		OceanTiles.setRide(true)
		-- There's a seabed to see through the sea only over the map (OceanConfig CLEAR_EDGE_FADE).
		local MapData =
			require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Map"):WaitForChild("MapData")) :: any
		local half = MapData.HALF
		if type(half) == "number" then
			OceanTiles.setClearArea(-half, -half, half, half)
		end
		OceanTiles.show(false)
		tilesMade = true
		seaQuality()
	else
		warn("The sea's tiles couldn't be made, so the swell patch draws it: " .. tostring(problem))
	end
	seaField = field
	applySea()
end)
Workspace:GetAttributeChangedSignal("SeaKind"):Connect(applySea)
Workspace:GetAttributeChangedSignal("DevSeaPatch"):Connect(applySea)
Workspace:GetAttributeChangedSignal("DevSeaFree"):Connect(applySea)

-- What the sea is doing, for the admin panel (the game's DevPanel), once a second in the player's SeaStatus: the tiles
-- it wants of the pool it has, how many of those it went without, its reach, and how many of its ripple frames it
-- plays. On a phone that's what says whether the sea is short of tiles or of frames (2026-11-13, the user: "water
-- not fully loading on mobile is back again").
task.spawn(function()
	local player = Players.LocalPlayer
	while player and player.Parent do
		local text = ""
		if tilesOn then
			local stats = OceanTiles.stats()
			text = string.format(
				"tiles %d of %d, short %d, reach %d%%, ripples %d of %d",
				stats.tiles,
				stats.pool,
				stats.starved,
				math.round(stats.squeeze * 100),
				stats.playing,
				stats.frames
			)
		else
			local drawn = player:GetAttribute("SeaDrawn")
			text = if type(drawn) == "string" then drawn else "swell"
		end
		if player:GetAttribute("SeaStatus") ~= text then
			player:SetAttribute("SeaStatus", text)
		end
		if tilesOn and RunService:IsStudio() then
			-- For Studio's measure of the far tiles' flicker: their colour steps changed, and vertices written.
			local stats = OceanTiles.stats()
			player:SetAttribute(
				"DevSeaJump",
				string.format("%d %d %.1f", stats.farJump, stats.farVertices, stats.farTurn)
			)
		end
		task.wait(1)
	end
end)

-- The game's frame probe, where the game is installed beside the map (its Shared.Perf): each part of the water is
-- timed under its own name. Off, or without the game, every one of these is the function it wraps.
local probe: any = nil
do
	local shared = ReplicatedStorage:FindFirstChild("Shared")
	local perf = shared and shared:FindFirstChild("Perf")
	local module = perf and perf:FindFirstChild("Probe")
	if module and module:IsA("ModuleScript") then
		probe = (require :: any)(module)
	end
end
local function part<F>(name: string, fn: F): F
	return if probe then probe.part(name, "Water", fn) else fn
end
local exploreStep = part("Explore", Explore.step)
local lookUpdate = part("WaterLook", Look.update)
local underwaterUpdate = part("UnderwaterFx", UnderwaterFx.update)
local surfaceUpdate = part("WaterSurface", Surface.update)
local splashesUpdate = part("Splashes", Splashes.update)
local dropletsUpdate = part("Droplets", Droplets.update)
local whitecapsUpdate = part("Whitecaps", Whitecaps.update)
local foamCoast = part("Foam", Foam.updateCoast)
local foamUpdate = part("Foam", Foam.update)
local tilesStep = part("OceanTiles", OceanTiles.step)

local function frame(dt: number)
	local now = waterTime()
	local cameraCFrame = camera.CFrame
	local cameraPosition = cameraCFrame.Position
	local surfaceY = Surface.drawnHeight(cameraPosition.X, cameraPosition.Z, now)
	local stand = exploreStep(dt, surfaceY)
	-- A big shark's camera sits far back, so the water centres short of the shark (WaterConfig.FOCUS_REACH).
	Surface.setFocus(if stand then stand.Position else nil)
	local crossing = lookUpdate(cameraPosition, surfaceY)
	local seaColour = Look.seaColour()
	if seaColour then
		Surface.setTopColour(seaColour)
	end
	underwaterUpdate(cameraCFrame, Look.zone(), dt, now, surfaceY)
	surfaceUpdate(now, cameraPosition, cameraCFrame.LookVector, surfaceY)
	if tilesOn then
		tilesStep(now, camera)
	end
	local count = 0
	if stand then
		tracked[1] = stand
		count = 1
	end
	splashesUpdate(dt, now, cameraPosition, tracked, count)
	dropletsUpdate(dt, now)
	if crossing < 0 then
		Splashes.cameraBubbles(cameraPosition, now)
	end
	whitecapsUpdate(dt, now, cameraCFrame)
	foamCoast(now, cameraPosition)
	foamUpdate(dt, now)
	Ripples.prune(now)
end
if probe then
	probe.connect(RunService.Heartbeat, "Water", frame)
else
	RunService.Heartbeat:Connect(frame)
end
