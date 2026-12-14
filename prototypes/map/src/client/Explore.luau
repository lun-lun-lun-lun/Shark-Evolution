--!strict
-- Spec: wiki/systems/map.md (Exploring the prototype)
-- A way to look round the map at every size the game has. The player walks as their avatar on
-- land, or swims as a brick stand-in for a shark of any size from S to XXL, to judge whether the
-- map's spaces fit each size. This is not the game's shark movement (wiki/systems/shark-movement.md).
--
-- Keys: F walk or swim. 1-7 size S (8, 12, 19 studs)..XXL. W swim towards where the camera looks, S slow, Space up,
-- Ctrl (or C) down, Shift boost. G jumps to the next place to see. T changes the time of day.
--
-- With Workspace's SharkGame attribute on (tools/game.py), the game's own sharks swim instead: no avatar
-- and no stand-in, just G (which asks the game's server to move your shark, Studio only), T and the HUD.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local MapData = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Map"):WaitForChild("MapData"))

local Explore = {}

-- Built lengths of each tier's sharks (wiki/systems/size-tiers.md), studs. S comes at its three sizes.
type Tier = { name: string, length: number }
local TIERS: { Tier } = {
	{ name = "S", length = 8 },
	{ name = "S", length = 12 },
	{ name = "S", length = 19 },
	{ name = "M", length = 25 },
	{ name = "L", length = 40 },
	{ name = "XL", length = 55 },
	{ name = "XXL", length = 78 },
}

-- Places worth seeing, each a spot to swim to and a direction to face.
type Place = { name: string, at: Vector3, face: Vector3 }
-- Where G jumps to: each map's generator lists its own (tools/mapgen.py, tools/testmap.py).
local PLACES: { Place } = MapData.PLACES

local player = Players.LocalPlayer
local camera = Workspace.CurrentCamera
local look: any = nil
local timeOfDay: any = nil
local sharkGame = Workspace:GetAttribute("SharkGame") == true

-- Your shark's physics root in the game's workspace.Sharks, while the game runs on the map.
local function sharkRoot(): BasePart?
	local sharks = Workspace:FindFirstChild("Sharks")
	if not sharks then
		return nil
	end
	for _, model in sharks:GetChildren() do
		if model:GetAttribute("OwnerUserId") == player.UserId then
			local root = model:FindFirstChild("Root")
			if root and root:IsA("BasePart") then
				return root
			end
		end
	end
	return nil
end

local swimming = false
local tier = 3
local shark: Model? = nil
local body: BasePart? = nil
local pos = MapData.SPAWN
local heading = CFrame.new()
local velocity = Vector3.zero
local placeIndex = 0
local hud: TextLabel
local rayParams = RaycastParams.new()

local function brickShark(length: number): (Model, BasePart)
	local m = Instance.new("Model")
	m.Name = "BrickShark"
	local L = length
	local back = Color3.fromRGB(104, 136, 170)
	local belly = Color3.fromRGB(236, 228, 210)
	local function part(size: Vector3, cf: CFrame, colour: Color3, wedge: boolean?): BasePart
		local p: BasePart = if wedge then Instance.new("WedgePart") else Instance.new("Part")
		p.Size = size
		p.CFrame = cf
		p.Color = colour
		p.Material = Enum.Material.Plastic
		p.MaterialVariant = "SE_Studs"
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Parent = m
		return p
	end
	-- forward is -Z
	local root = part(Vector3.new(0.26 * L, 0.24 * L, 0.5 * L), CFrame.new(), back)
	part(Vector3.new(0.24 * L, 0.06 * L, 0.48 * L), CFrame.new(0, -0.12 * L, 0), belly)
	part(Vector3.new(0.22 * L, 0.2 * L, 0.18 * L), CFrame.new(0, 0.01 * L, -0.33 * L), back)
	part(Vector3.new(0.18 * L, 0.12 * L, 0.12 * L), CFrame.new(0, 0.03 * L, -0.47 * L), back, true)
	part(Vector3.new(0.14 * L, 0.12 * L, 0.24 * L), CFrame.new(0, 0, 0.36 * L), back)
	part(Vector3.new(0.03 * L, 0.24 * L, 0.14 * L), CFrame.new(0, 0.16 * L, 0.55 * L), back, true)
	part(
		Vector3.new(0.03 * L, 0.14 * L, 0.1 * L),
		CFrame.new(0, -0.1 * L, 0.53 * L) * CFrame.Angles(math.pi, 0, 0),
		back,
		true
	)
	part(Vector3.new(0.03 * L, 0.18 * L, 0.18 * L), CFrame.new(0, 0.2 * L, -0.02 * L), back, true)
	for _, s in { -1, 1 } do
		part(
			Vector3.new(0.2 * L, 0.02 * L, 0.12 * L),
			CFrame.new(s * 0.2 * L, -0.08 * L, -0.12 * L) * CFrame.Angles(0, 0, math.rad(s * -20)),
			back
		)
		part(
			Vector3.new(0.02 * L, 0.05 * L, 0.05 * L),
			CFrame.new(s * 0.112 * L, 0.05 * L, -0.38 * L),
			Color3.new(1, 1, 1)
		)
		part(
			Vector3.new(0.02 * L, 0.03 * L, 0.03 * L),
			CFrame.new(s * 0.122 * L, 0.05 * L, -0.39 * L),
			Color3.fromRGB(24, 24, 30)
		)
	end
	m.PrimaryPart = root
	m.Parent = Workspace
	return m, root
end

local function setTier(i: number)
	tier = math.clamp(i, 1, #TIERS)
	local length = TIERS[tier].length
	if shark then
		shark:Destroy()
	end
	if swimming then
		local m, root = brickShark(length)
		shark, body = m, root
		m:PivotTo(CFrame.new(pos) * heading)
		camera.CameraSubject = root
		player.CameraMinZoomDistance = length * 1.1
		player.CameraMaxZoomDistance = length * 8
		rayParams.FilterDescendantsInstances = { m, player.Character :: Instance }
	end
end

local function character(): (Model?, BasePart?)
	local c = player.Character
	local root = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
	return c, root
end

-- Hides the avatar while swimming. Transparency, not LocalTransparencyModifier: the camera
-- scripts reset that every frame.
local hiddenParts: { [Instance]: number } = {}
local function setCharacterHidden(hidden: boolean)
	local c, root = character()
	if not c or not root then
		return
	end
	root.Anchored = hidden
	if hidden then
		for _, d in c:GetDescendants() do
			if (d:IsA("BasePart") or d:IsA("Decal")) and hiddenParts[d] == nil then
				hiddenParts[d] = (d :: any).Transparency;
				(d :: any).Transparency = 1
			end
		end
	else
		for d, t in hiddenParts do
			if d.Parent then
				(d :: any).Transparency = t
			end
		end
		table.clear(hiddenParts)
	end
end

local function setSwimming(on: boolean)
	swimming = on
	if on then
		local _, root = character()
		local start = if root and root.Position.Y < MapData.SEA_LEVEL_Y - 2 then root.Position else MapData.SPAWN
		pos = start
		velocity = Vector3.zero
		setCharacterHidden(true)
		setTier(tier)
	else
		if shark then
			shark:Destroy()
			shark = nil
			body = nil
		end
		setCharacterHidden(false)
		local c, root = character()
		if c and root then
			root.CFrame = CFrame.new(MapData.AVATAR_SPAWN + Vector3.new(0, 5, 0))
			local humanoid = c:FindFirstChildOfClass("Humanoid")
			camera.CameraSubject = humanoid
		end
		player.CameraMinZoomDistance = 0.5
		player.CameraMaxZoomDistance = 128
	end
end

local function goToNextPlace()
	placeIndex = placeIndex % #PLACES + 1
	local target = PLACES[placeIndex]
	if sharkGame then
		-- Sharks stay in the sea, so places on land are skipped. The game's server moves the shark.
		if target.at.Y >= MapData.SEA_LEVEL_Y then
			placeIndex = placeIndex % #PLACES + 1
			target = PLACES[placeIndex]
		end
		-- The game's dev panel sends it to the server over the game's Blink events.
		Players.LocalPlayer:SetAttribute("DevTeleportCommand", CFrame.lookAt(target.at, target.face))
		return
	end
	if not swimming and target.at.Y < 0 then
		setSwimming(true)
	end
	if swimming then
		pos = target.at
		heading = CFrame.lookAt(target.at, target.face).Rotation
		velocity = Vector3.zero
	else
		local _, root = character()
		if root then
			root.CFrame = CFrame.lookAt(target.at, target.face)
		end
	end
end

local function makeHud()
	local gui = Instance.new("ScreenGui")
	gui.Name = "ExploreHud"
	gui.ResetOnSpawn = false
	gui.Parent = player:WaitForChild("PlayerGui")
	hud = Instance.new("TextLabel")
	hud.BackgroundTransparency = 0.35
	hud.BackgroundColor3 = Color3.fromRGB(20, 24, 34)
	hud.TextColor3 = Color3.new(1, 1, 1)
	hud.Font = Enum.Font.GothamMedium
	hud.TextSize = 14
	hud.TextXAlignment = Enum.TextXAlignment.Left
	hud.TextYAlignment = Enum.TextYAlignment.Top
	hud.Size = UDim2.fromOffset(330, 112)
	hud.Position = UDim2.fromOffset(12, 64)
	hud.Parent = gui
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 8)
	pad.PaddingTop = UDim.new(0, 6)
	pad.Parent = hud
end

function Explore.init(lookModule: any, timeModule: any)
	look = lookModule
	timeOfDay = timeModule
	rayParams.FilterType = Enum.RaycastFilterType.Exclude
	makeHud()
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed then
			return
		end
		local key = input.KeyCode
		if sharkGame then
			-- The game reads its own keys (its HUD: 1-8, B, N, V, F, Q; Ctrl+1-7 moves in Studio); only the map's own stay here.
			if key == Enum.KeyCode.G then
				goToNextPlace()
			elseif key == Enum.KeyCode.T then
				timeOfDay.next()
			end
			return
		end
		if key == Enum.KeyCode.F then
			setSwimming(not swimming)
		elseif key == Enum.KeyCode.G then
			goToNextPlace()
		elseif key == Enum.KeyCode.T then
			timeOfDay.next()
		else
			local digits = {
				Enum.KeyCode.One,
				Enum.KeyCode.Two,
				Enum.KeyCode.Three,
				Enum.KeyCode.Four,
				Enum.KeyCode.Five,
				Enum.KeyCode.Six,
				Enum.KeyCode.Seven,
			}
			for i, k in digits do
				if key == k then
					setTier(i)
				end
			end
		end
	end)
	-- The same commands through an attribute, for tools/playtest.py: "swim", "walk", "next",
	-- "time", "tier:N" or "place:N". Each new value runs once.
	player:GetAttributeChangedSignal("ExploreCommand"):Connect(function()
		local command = tostring(player:GetAttribute("ExploreCommand") or "")
		local verb, arg = string.match(command, "^(%a+):?(%d*)")
		if sharkGame and (verb == "swim" or verb == "walk" or verb == "tier") then
			return
		end
		if verb == "swim" then
			setSwimming(true)
		elseif verb == "walk" then
			setSwimming(false)
		elseif verb == "next" then
			goToNextPlace()
		elseif verb == "time" then
			timeOfDay.next()
		elseif verb == "tier" and arg ~= "" then
			setTier(tonumber(arg) :: number)
		elseif verb == "place" and arg ~= "" then
			placeIndex = (tonumber(arg) :: number) - 1
			goToNextPlace()
		end
	end)
end

-- Moves the stand-in. Returns it for splashes, and the camera's position.
function Explore.step(dt: number, surfaceY: number): BasePart?
	if sharkGame then
		-- The game moves and draws the shark; its physics root makes the splashes.
		-- The game's HUD shows the depth and the biome, and its dev label (Studio) lists G and T, so this label hides:
		-- it sat over the HUD's menu rail.
		hud.Visible = false
		return sharkRoot()
	end
	local _, root = character()
	local text: string
	if swimming and body and shark then
		local length = TIERS[tier].length
		local cruise = 18 + 0.9 * length
		local want = Vector3.zero
		local lookDir = camera.CFrame.LookVector
		if UserInputService:IsKeyDown(Enum.KeyCode.W) then
			want += lookDir
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.S) then
			want -= lookDir * 0.5
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.A) then
			want -= camera.CFrame.RightVector
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.D) then
			want += camera.CFrame.RightVector
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.Space) then
			want += Vector3.yAxis
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) or UserInputService:IsKeyDown(Enum.KeyCode.C) then
			want -= Vector3.yAxis
		end
		local speed = cruise * (if UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) then 2.2 else 1)
		local target = if want.Magnitude > 0 then want.Unit * speed else Vector3.zero
		local inAir = pos.Y > surfaceY + 1
		if inAir then
			velocity += Vector3.new(0, -60 * dt, 0)
		else
			velocity = velocity:Lerp(target, 1 - math.exp(-dt * 3))
		end
		-- Don't swim through the map: stop at whatever is ahead, and slide along it.
		local move = velocity * dt
		if move.Magnitude > 1e-3 then
			local hit = Workspace:Raycast(pos, move.Unit * (move.Magnitude + length * 0.35), rayParams)
			if hit then
				local n = hit.Normal
				move -= n * math.min(move:Dot(n), 0)
				velocity -= n * math.min(velocity:Dot(n), 0)
			end
		end
		pos += move
		if velocity.Magnitude > 2 then
			local flat = if inAir then velocity else velocity
			heading = heading:Lerp(CFrame.lookAt(Vector3.zero, flat.Unit).Rotation, 1 - math.exp(-dt * 4))
		end
		shark:PivotTo(CFrame.new(pos) * heading)
		if root then
			root.CFrame = CFrame.new(pos + Vector3.new(0, length, 0))
		end
		text = string.format(
			"SWIM as a %s shark (%d studs)\nBiome: %s   Depth: %d studs\nTime: %s\n1-7 size, W swim, Space/Ctrl up/down, Shift boost\nG next place, T time of day, F walk",
			TIERS[tier].name,
			length,
			look.biome(),
			math.max(0, math.floor(-pos.Y)),
			timeOfDay.name()
		)
		hud.Text = text
		return body
	end
	local depth = if root then math.max(0, math.floor(-root.Position.Y)) else 0
	text = string.format(
		"WALK as your avatar (about 5 studs tall)\nBiome: %s   Depth: %d\nTime: %s\nF swim as a shark, G next place, T time of day",
		look.biome(),
		depth,
		timeOfDay.name()
	)
	hud.Text = text
	return nil
end

return Explore
