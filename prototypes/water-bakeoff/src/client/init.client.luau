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

local Hud = require(script.Bakeoff.Hud)
local Metrics = require(script.Bakeoff.Metrics)
local StandIns = require(script.Bakeoff.StandIns)
local Look = require(script.Water.Look)
local Ripples = require(script.Water.Ripples)
local Splashes = require(script.Water.Splashes)
local SurfaceTiles = require(script.Water.SurfaceTiles)
local UnderwaterFx = require(script.Water.UnderwaterFx)

-- The ripple drift runs at tier 2 only: in the first bake-off it was most of the water's script time.
local VARIANT_TIER: { [string]: number } = { M0 = 0, M1 = 1, M2 = 2 }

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
SurfaceTiles.init(if assets then assets:FindFirstChild("WaterTile") else nil)
Splashes.init()
StandIns.init()
Look.init()
UnderwaterFx.init()
Hud.init()

local startTime = waitForStart()
print(("BAKEOFF_START|tiles=%s|quality=%s"):format(SurfaceTiles.describe(), qualityText()))

local pose = Route.newPose()
local currentSegment: Schedule.Segment? = nil
local currentVariant = ""
local tier = -1
local splashesOn = false

local function enterVariant(variant: string)
	SurfaceTiles.stop()
	Splashes.reset()
	Ripples.clear()
	currentVariant = variant
	tier = VARIANT_TIER[variant] or -1
	splashesOn = variant ~= "Off" and variant ~= ""
	if tier >= 0 then
		SurfaceTiles.start(tier, tier >= 2)
	end
	Splashes.setRipples(tier >= 2)
	Look.setMode(if variant == "T" then "terrain" else "fake")
	UnderwaterFx.setWindow(tier >= 0)
end

local function enterSegment(segment: Schedule.Segment)
	Metrics.finish()
	Metrics.begin(segment.variant, segment.leg, segment.kind == "leg")
	print(("BAKEOFF_MARK|variant=%s|leg=%s|kind=%s"):format(segment.variant, segment.leg, segment.kind))
	if segment.kind == "intro" then
		Hud.showCard(
			"Water bake-off",
			"Variants: " .. table.concat(BakeoffConfig.VARIANTS, ", ") .. ". Tiles: " .. SurfaceTiles.describe(),
			true
		)
		Hud.setStatus("intro")
	elseif segment.kind == "gap" then
		Hud.showCard(segment.label, "Next: the same six-leg route as every other variant.", false)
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

RunService:BindToRenderStep("BakeoffCamera", Enum.RenderPriority.Camera.Value + 1, function()
	local segment, t = Schedule.locate(Workspace:GetServerTimeNow() - startTime)
	Route.evaluate(segment.leg, t, segment.duration, Lighting:GetSunDirection(), pose)
	camera.CFrame = pose.camera
	StandIns.place(pose)
end)

RunService.Heartbeat:Connect(function(dt)
	local now = Workspace:GetServerTimeNow()
	local segment = Schedule.locate(now - startTime)
	if segment.variant ~= currentVariant and segment.variant ~= "" then
		enterVariant(segment.variant)
	end
	if segment ~= currentSegment then
		currentSegment = segment
		enterSegment(segment)
	end

	local cameraPosition = camera.CFrame.Position
	local crossing =
		Look.update(cameraPosition, SurfaceTiles.drawnHeight(cameraPosition.X, cameraPosition.Z, now, cameraPosition))
	UnderwaterFx.update(cameraPosition, Look.zone())

	-- Water time covers the surface, splashes and ripples: the parts that differ by variant.
	local started = os.clock()
	if tier >= 0 then
		SurfaceTiles.update(now, cameraPosition)
	end
	if splashesOn then
		local sharks, count = StandIns.tracked()
		Splashes.update(dt, now, cameraPosition, sharks, count)
		if crossing < 0 then
			Splashes.cameraBubbles(cameraPosition, now)
		end
	end
	Ripples.prune(now)
	local waterMs = (os.clock() - started) * 1000

	Metrics.frame(dt, waterMs)
	local frameMs, runningWaterMs = Metrics.running()
	Hud.update(dt, frameMs, runningWaterMs)
end)
