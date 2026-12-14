--!strict
-- The FFT tile water's test place: bakes the wave field, starts the tiles and plays the ripple frames. The tools
-- drive it and read it through Workspace attributes, since Studio's MCP server can't call into a running script.
-- Spec: wiki/systems/water.md (FFT tile water)
--
-- Attributes read:  OceanQuality (0 to 3), OceanFreeze (stop moving the sea), OceanTime (hold the sea's clock at
--                   this many seconds), OceanFly (fly the camera over the sea, as the reference video does),
--                   OceanCam ("x y z  x y z": stand the camera here, looking there).
-- Attributes set:   OceanReady, OceanStats.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local Workspace = game:GetService("Workspace")

local Ocean = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water")
local OceanField = require(Ocean:WaitForChild("OceanField"))
local OceanTiles = require(script:WaitForChild("OceanTiles"))

-- The game's own numbers, with the taller sea of the reference video in place of the game's.
local OceanConfig = table.clone(require(Ocean:WaitForChild("OceanConfig")) :: { [string]: any })
OceanConfig.HEIGHT_SIGMA = 5.2

Workspace:SetAttribute("OceanReady", false)

-- Bake a few milliseconds at a time, so the place keeps drawing while it does.
local bakeStarted = os.clock()
local slice = os.clock()
local bakeWork = 0
local field = OceanField.bake(OceanConfig, function()
	if os.clock() - slice > 0.006 then
		bakeWork += os.clock() - slice
		task.wait()
		slice = os.clock()
	end
end)
bakeWork += os.clock() - slice
local bakeSeconds = os.clock() - bakeStarted

local poolStarted = os.clock()
local made, problem = OceanTiles.start(OceanConfig, field, Workspace)
if not made then
	error("the tiles couldn't be made: " .. tostring(problem))
end
local poolSeconds = os.clock() - poolStarted

local camera = Workspace.CurrentCamera :: Camera
local frameSmoothed = 0
local frameWorst = 0
local cpuSmoothed = 0
local gpuSmoothed = 0
-- Where the sun stands, level with the sea: the fly-over heads that way, and the tools aim a photograph at it.
local sun = Lighting:GetSunDirection()
local sunLevel = Vector3.new(sun.X, 0, sun.Z).Unit
Workspace:SetAttribute("OceanSun", ("%.3f %.3f %.3f"):format(sun.X, sun.Y, sun.Z))
local reported = os.clock()
local flyStarted = os.clock()

RunService:BindToRenderStep("Ocean", Enum.RenderPriority.Camera.Value + 1, function(delta: number)
	camera = Workspace.CurrentCamera :: Camera
	local held = Workspace:GetAttribute("OceanTime")
	local time = if typeof(held) == "number" then held else Workspace:GetServerTimeNow()

	local placed = Workspace:GetAttribute("OceanCam")
	if typeof(placed) == "string" then
		-- "x y z  x y z": where the camera stands and what it looks at, for the tools' photographs.
		local n = string.split(placed, " ")
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = CFrame.lookAt(
			Vector3.new(tonumber(n[1]) or 0, tonumber(n[2]) or 0, tonumber(n[3]) or 0),
			Vector3.new(tonumber(n[4]) or 0, tonumber(n[5]) or 0, tonumber(n[6]) or 0)
		)
	elseif Workspace:GetAttribute("OceanFly") == true then
		-- A slow glide a few wave heights up, turning a little, with the sun ahead and to the side.
		local t = os.clock() - flyStarted
		local across = Vector3.new(-sunLevel.Z, 0, sunLevel.X)
		local at = sunLevel * (t * 14)
			+ across * (60 * math.sin(t * 0.05))
			+ Vector3.new(0, 26 + 6 * math.sin(t * 0.21), 0)
		local heading = 0.35 * math.sin(t * 0.11)
		local ahead = sunLevel * math.cos(heading) + across * math.sin(heading)
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = CFrame.lookAt(at, at + ahead - Vector3.new(0, 0.16, 0))
	end

	local quality = Workspace:GetAttribute("OceanQuality")
	OceanTiles.setQuality(if typeof(quality) == "number" then quality else 3)
	if Workspace:GetAttribute("OceanFreeze") ~= true then
		OceanTiles.step(time, camera)
	end

	frameSmoothed += (delta * 1000 - frameSmoothed) * 0.05
	-- The engine gives these in seconds.
	cpuSmoothed += (Stats.RenderCPUFrameTime * 1000 - cpuSmoothed) * 0.05
	gpuSmoothed += (Stats.RenderGPUFrameTime * 1000 - gpuSmoothed) * 0.05
	frameWorst = math.max(frameWorst, delta * 1000)
	if os.clock() - reported > 0.5 then
		reported = os.clock()
		local stats = OceanTiles.stats()
		Workspace:SetAttribute(
			"OceanStats",
			("tiles=%d inView=%d written=%d vertices=%d ms=%.3f slow=%d starved=%d frame=%.2f worst=%.1f ripples=%d cpu=%.2f gpu=%.2f draws=%d triangles=%d"):format(
				stats.tiles,
				stats.inView,
				stats.written,
				stats.vertices,
				stats.milliseconds,
				stats.slow,
				stats.starved,
				frameSmoothed,
				frameWorst,
				OceanTiles.ripples(),
				cpuSmoothed,
				gpuSmoothed,
				Stats.SceneDrawcallCount,
				Stats.SceneTriangleCount
			)
		)
		frameWorst = 0
	end
end)

Workspace:SetAttribute(
	"OceanBake",
	("bake %.0f ms of work over %.2f s, pool %.2f s"):format(bakeWork * 1000, bakeSeconds, poolSeconds)
)
Workspace:SetAttribute("OceanReady", true)
