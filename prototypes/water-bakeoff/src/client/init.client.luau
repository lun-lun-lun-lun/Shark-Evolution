--!strict
-- Water bake-off client: plays every variant along the scripted route and prints per-leg numbers,
-- which Studio also writes to its log file. Spec: wiki/systems/water.md#terrain-water-bake-off

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BakeoffConfig = require(Shared:WaitForChild("Bakeoff"):WaitForChild("BakeoffConfig"))
local Schedule = require(Shared.Bakeoff.Schedule)
local Route = require(Shared.Bakeoff.Route)

local Swell = require(Shared:WaitForChild("Water"):WaitForChild("Swell"))

local Hud = require(script.Bakeoff.Hud)
local Metrics = require(script.Bakeoff.Metrics)
local StandIns = require(script.Bakeoff.StandIns)
local Droplets = require(script.Water.Droplets)
local Flipbook = require(script.Water.Flipbook)
local Foam = require(script.Water.Foam)
local Look = require(script.Water.Look)
local Ripples = require(script.Water.Ripples)
local Shore = require(script.Water.Shore)
local Splashes = require(script.Water.Splashes)
local Surface = require(script.Water.Surface)
local UnderwaterFx = require(script.Water.UnderwaterFx)
local Whitecaps = require(script.Water.Whitecaps)

local VARIANT_TIER: { [string]: number } = { M0 = 0, M1 = 1, M2 = 2 }
-- Each part's milliseconds this frame, in Metrics.PARTS order.
local partMs: { number } = table.create(#Metrics.PARTS, 0)
-- Legs whose sharks swim just under the surface ride the swell, as a shark at the surface would.
-- Cameras near the surface ride it too, so they stay on their side of the water: a crest of the
-- bigger swell swamped the above-water camera at 9 studs (2026-10-30).
local RIDE_SHARK: { [string]: boolean } = { skim = true, above = true, boost = true, foam = true }
local RIDE_CAMERA: { [string]: boolean } = { skim = true, boost = true, above = true, watch = true }

local camera = Workspace.CurrentCamera
camera.CameraType = Enum.CameraType.Scriptable
camera.FieldOfView = 70

local function qualityText(): string
	local ok, value = pcall(function()
		return tostring(UserSettings():GetService("UserGameSettings").SavedQualityLevel)
	end)
	return if ok then value else "unreadable"
end

local function waitForStart(): number
	local start = Workspace:GetAttribute("BakeoffStart")
	while typeof(start) ~= "number" do
		Workspace:GetAttributeChangedSignal("BakeoffStart"):Wait()
		start = Workspace:GetAttribute("BakeoffStart")
	end
	return start :: number
end

-- Keep the recordings clear of the player list, chat and top bar.
StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false)
task.spawn(function()
	for _ = 1, 40 do
		if pcall(StarterGui.SetCore, StarterGui, "TopbarEnabled", false) then
			return
		end
		task.wait(0.25)
	end
end)

local assets = ReplicatedStorage:WaitForChild("BakeoffAssets", 15)
Flipbook.init()
Surface.init(if assets then assets:FindFirstChild("WaterPatch") else nil)
Splashes.init()
Droplets.init()
Foam.init()
Shore.init()
Whitecaps.init()
StandIns.init()
Look.init()
UnderwaterFx.init()
Hud.init()

local startTime = waitForStart()
print(("BAKEOFF_START|surface=%s|quality=%s"):format(Surface.describe(), qualityText()))

local pose = Route.newPose()
local currentSegment: Schedule.Segment? = nil
local currentVariant = ""
local tier = -1
local splashesOn = false

local function enterVariant(variant: string)
	Surface.stop()
	Splashes.reset()
	Foam.reset()
	Whitecaps.reset()
	Ripples.clear()
	currentVariant = variant
	tier = VARIANT_TIER[variant] or -1
	splashesOn = variant ~= "Off" and variant ~= ""
	if tier >= 0 then
		Surface.start(tier)
	end
	Splashes.setRipples(tier >= 1)
	Look.setMode(if variant == "T" then "terrain" else "fake")
	UnderwaterFx.setWindow(tier >= 0)
	-- Terrain water has no tier; its splashes get tier 1's foam.
	Foam.setTier(if tier >= 0 then tier else 1)
	-- Shore foam costs a draw call per segment, so it starts at tier 1, as whitecaps do.
	Shore.setEnabled(tier >= 1)
end

local function enterSegment(segment: Schedule.Segment)
	Metrics.finish()
	Metrics.begin(segment.variant, segment.leg, segment.kind == "leg")
	print(("BAKEOFF_MARK|variant=%s|leg=%s|kind=%s"):format(segment.variant, segment.leg, segment.kind))
	if segment.kind == "intro" then
		Hud.showCard(
			"Water bake-off",
			"Variants: " .. table.concat(BakeoffConfig.VARIANTS, ", ") .. ". Surface: " .. Surface.describe(),
			true
		)
		Hud.setStatus("intro")
	elseif segment.kind == "gap" then
		Hud.showCard(segment.label, "Next: the same route as every other variant.", false)
		Hud.setStatus(segment.variant .. " · getting ready")
	elseif segment.kind == "leg" then
		Hud.hideCard()
		Hud.setStatus(segment.variant .. " · " .. segment.label)
	else
		enterVariant("")
		Hud.showCard("Done", "Per-leg results are printed as BAKEOFF lines in the output and Studio's log.", false)
		Hud.setStatus("done")
		print("BAKEOFF_DONE")
	end
end

-- Lift `cframe` by gameplay's swell height under it (decision D15), which the drawn surface
-- matches near the camera.
local function onSwell(cframe: CFrame, now: number): CFrame
	local position = cframe.Position
	return cframe + Vector3.new(0, Swell.height(position.X, position.Z, now), 0)
end

-- Water time counts from the run's start, which every client shares (BakeoffStart), so every run
-- shows the same swell at the same moment and recordings compare frame by frame. It also keeps the
-- swell's angles small: at server time they pass 1e8 radians, whose sines cost more to take, and a
-- swell sample took 170 ns there against 108 ns counted from the start (Studio, 2026-10-31).
local function waterTime(): number
	return Workspace:GetServerTimeNow() - startTime
end

RunService:BindToRenderStep("BakeoffCamera", Enum.RenderPriority.Camera.Value + 1, function()
	local now = waterTime()
	local segment, t = Schedule.locate(now)
	Route.evaluate(segment.leg, t, segment.duration, Lighting:GetSunDirection(), pose)
	if Surface.hasSwell() then
		if RIDE_SHARK[segment.leg] then
			pose.hero = onSwell(pose.hero, now)
		end
		if RIDE_CAMERA[segment.leg] then
			pose.camera = onSwell(pose.camera, now)
		end
	end
	camera.CFrame = pose.camera
	StandIns.place(pose)
end)

RunService.Heartbeat:Connect(function(dt)
	local now = waterTime()
	local segment = Schedule.locate(now)
	if segment.variant ~= currentVariant and segment.variant ~= "" then
		enterVariant(segment.variant)
	end
	if segment ~= currentSegment then
		currentSegment = segment
		enterSegment(segment)
	end

	local cameraCFrame = camera.CFrame
	local cameraPosition = cameraCFrame.Position
	local fxStarted = os.clock()
	local surfaceY = Surface.drawnHeight(cameraPosition.X, cameraPosition.Z, now)
	local crossing = Look.update(cameraPosition, surfaceY)
	UnderwaterFx.update(cameraCFrame, Look.zone(), dt, now, surfaceY)

	-- Water time covers the surface, splashes and ripples: the parts that differ by variant.
	local started = os.clock()
	if tier >= 0 then
		Surface.update(now, cameraPosition, cameraCFrame.LookVector, surfaceY)
	end
	local surfaceDone = os.clock()
	local splashesDone = surfaceDone
	if splashesOn then
		local sharks, count = StandIns.tracked()
		Splashes.update(dt, now, cameraPosition, sharks, count)
		Droplets.update(dt, now)
		if crossing < 0 then
			Splashes.cameraBubbles(cameraPosition, now)
		end
		splashesDone = os.clock()
		Whitecaps.update(dt, now, cameraCFrame)
	end
	local whitecapsDone = os.clock()
	Foam.update(dt, now)
	local foamDone = os.clock()
	Shore.update(now, cameraPosition, surfaceY)
	Ripples.prune(now)
	local finished = os.clock()
	local waterMs = (finished - started) * 1000

	partMs[1] = (started - fxStarted) * 1000
	partMs[2] = (surfaceDone - started) * 1000
	partMs[3] = (splashesDone - surfaceDone) * 1000
	partMs[4] = (whitecapsDone - splashesDone) * 1000
	partMs[5] = (foamDone - whitecapsDone) * 1000
	partMs[6] = (finished - foamDone) * 1000
	Metrics.frame(dt, waterMs, partMs)
	local frameMs, runningWaterMs = Metrics.running()
	Hud.update(dt, frameMs, runningWaterMs)
end)
