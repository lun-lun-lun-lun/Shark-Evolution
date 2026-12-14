--!strict
-- A stand-in sea surface until the water system moves over from prototypes/water-bakeoff: a grid of flat tiles round
-- the camera, each at gameplay's surface height (the swell, D15) under its centre, so leaps and skimming can be seen
-- against the surface the movement actually uses. Under water a murky atmosphere closes in and the picture turns blue.
-- Dev only: it makes a CFrame per tile per frame, which the real water must not.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SwimStep = require(Shared:WaitForChild("Movement"):WaitForChild("SwimStep"))

local DevSurface = {}

local TILES = 24 -- per side
local TILE = 8 -- studs
local TOP = Color3.fromRGB(67, 154, 248)
-- How see-through it is without the player's setting: the HUD's default, 20% (the user, 2026-11-12).
local CLEAR = 0.2

function DevSurface.start()
	-- The map prototype's place draws its own sea (prototypes/map, the water bake-off's surface).
	if workspace:FindFirstChild("Map") then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "DevSurface"
	local parts: { BasePart } = {}
	local cframes: { CFrame } = {}
	for i = 1, TILES * TILES do
		local tile = Instance.new("Part")
		tile.Anchored = true
		tile.CanCollide = false
		tile.CanQuery = false
		tile.CanTouch = false
		tile.CastShadow = false
		tile.Size = Vector3.new(TILE, 0.6, TILE)
		tile.Color = TOP
		tile.Material = Enum.Material.SmoothPlastic
		tile.Transparency = CLEAR
		tile.Parent = folder
		parts[i] = tile
		cframes[i] = CFrame.identity
	end
	folder.Parent = workspace
	-- As see-through as the player's settings say (their SeaTransparency attribute, the HUD's slider), as the map's sea.
	local player = game:GetService("Players").LocalPlayer
	local function clear()
		local wanted = if player then player:GetAttribute("SeaTransparency") else nil
		local t = if type(wanted) == "number" then math.clamp(wanted, 0, 1) else CLEAR
		for _, tile in parts do
			tile.Transparency = t
		end
	end
	clear()
	if player then
		player:GetAttributeChangedSignal("SeaTransparency"):Connect(clear)
	end

	local tint = Instance.new("ColorCorrectionEffect")
	tint.Name = "DevUnderwater"
	tint.Enabled = false
	tint.TintColor = Color3.fromRGB(150, 205, 235)
	tint.Saturation = -0.1
	tint.Parent = Lighting
	-- Under water, an Atmosphere rather than fog: Lighting's fog leaves the sky clear, and the sky showed past the
	-- edge of the tiles.
	local murk = Instance.new("Atmosphere")
	murk.Name = "DevUnderwater"
	murk.Density = 0.62
	murk.Offset = 0
	murk.Color = Color3.fromRGB(40, 110, 150)
	murk.Decay = Color3.fromRGB(16, 52, 80)
	murk.Glare = 0
	murk.Haze = 2.5
	local underwater = false

	Probe.bind("DevSurface", Enum.RenderPriority.Camera.Value + 1, function()
		local eye = workspace.CurrentCamera.CFrame.Position
		local t = workspace:GetServerTimeNow()
		local cx = math.floor(eye.X / TILE + 0.5) * TILE
		local cz = math.floor(eye.Z / TILE + 0.5) * TILE
		local k = 0
		for ix = 0, TILES - 1 do
			local x = cx + (ix - TILES / 2 + 0.5) * TILE
			for iz = 0, TILES - 1 do
				local z = cz + (iz - TILES / 2 + 0.5) * TILE
				k += 1
				cframes[k] = CFrame.new(x, SwimStep.surfaceY(x, z, t) - 0.3, z)
			end
		end
		workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)

		local below = eye.Y < SwimStep.surfaceY(eye.X, eye.Z, t)
		if below ~= underwater then
			underwater = below
			tint.Enabled = below
			murk.Parent = if below then Lighting else nil
		end
	end)
end

return DevSurface
