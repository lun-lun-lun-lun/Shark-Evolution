--!strict
-- The shark swim test place: every shark imported into Workspace swims with the swimming body
-- (wiki/systems/animation.md), steered by a stand-in for the game's movement. Hold the mouse or a finger where the
-- shark should go; Shift, Space or the Boost button boosts; keys 1-7 play the shark's moves (its signature first, as
-- in the swim viewer); right-drag turns the view and the wheel zooms. Crowd puts 20 copies in the water to measure the
-- cost, and Body turns the swimming body off to compare. Every 5 seconds a
-- SWIM| line in the output gives the swimming body's time per frame (mean and p95) for the phone measurements on
-- wiki/systems/testing-and-performance.md.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Swim = game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Swim")
local SharkRig = require(script:WaitForChild("Look"):WaitForChild("SharkRig"))
local SharkRigs = require(Swim:WaitForChild("SharkRigs"))
local SwimConfig = require(Swim:WaitForChild("SwimConfig"))
local Swimmer = require(script:WaitForChild("Tank"):WaitForChild("Swimmer"))

local CROWD = 20
local MATCH = 0.02 -- the most a model's bones may miss their rig's layout, as a share of its size
local MOVE_KEYS = {
	[Enum.KeyCode.One] = 1,
	[Enum.KeyCode.Two] = 2,
	[Enum.KeyCode.Three] = 3,
	[Enum.KeyCode.Four] = 4,
	[Enum.KeyCode.Five] = 5,
	[Enum.KeyCode.Six] = 6,
	[Enum.KeyCode.Seven] = 7,
}
local camera = workspace.CurrentCamera

-- A shark's moves, as the swim viewer's buttons list them: its signature first, then the moves every shark has.
local function movesFor(name: string): { string }
	local special = SwimConfig.profileFor(name).special
	if table.find(SwimConfig.BASIC_MOVES, special) then
		return SwimConfig.BASIC_MOVES
	end
	local list = { special }
	for _, move in SwimConfig.BASIC_MOVES do
		table.insert(list, move)
	end
	return list
end

-- ---------------------------------------------------------------- the HUD
local gui = Instance.new("ScreenGui")
gui.Name = "SwimHud"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = false
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

local stats = Instance.new("TextLabel")
stats.BackgroundTransparency = 0.35
stats.BackgroundColor3 = Color3.fromRGB(6, 34, 64)
stats.TextColor3 = Color3.fromRGB(238, 247, 253)
stats.Font = Enum.Font.GothamBold
stats.TextSize = 14
stats.TextXAlignment = Enum.TextXAlignment.Left
stats.TextYAlignment = Enum.TextYAlignment.Top
stats.Position = UDim2.fromOffset(12, 12)
stats.Size = UDim2.fromOffset(360, 112)
stats.Text = "Looking for sharks…"
stats.Parent = gui
local pad = Instance.new("UIPadding")
pad.PaddingLeft, pad.PaddingTop = UDim.new(0, 10), UDim.new(0, 8)
pad.Parent = stats

local bar = Instance.new("Frame")
bar.BackgroundTransparency = 1
bar.AnchorPoint = Vector2.new(0.5, 1)
bar.Position = UDim2.new(0.5, 0, 1, -16)
bar.Size = UDim2.fromOffset(440, 44)
bar.Parent = gui
local layout = Instance.new("UIListLayout")
layout.FillDirection = Enum.FillDirection.Horizontal
layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
layout.Padding = UDim.new(0, 8)
layout.Parent = bar

local function button(text: string): TextButton
	local b = Instance.new("TextButton")
	b.Size = UDim2.fromOffset(100, 44)
	b.BackgroundColor3 = Color3.fromRGB(6, 34, 64)
	b.BackgroundTransparency = 0.2
	b.TextColor3 = Color3.fromRGB(238, 247, 253)
	b.Font = Enum.Font.GothamBold
	b.TextSize = 15
	b.Text = text
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = b
	b.Parent = bar
	return b
end
local crowdButton, bodyButton, boostButton, nextButton =
	button("Crowd"), button("Body: on"), button("Boost"), button("Next")

-- ---------------------------------------------------------------- the sharks
type Found = { model: Model, name: string, err: number }
local found: { Found } = {}
for _, child in workspace:GetChildren() do
	local model: Model? = nil
	if child:IsA("Model") then
		model = child
	elseif child:IsA("BasePart") and child:FindFirstChild("Root", true) then
		local wrap = Instance.new("Model")
		wrap.Name = child.Name
		wrap.Parent = workspace
		child.Parent = wrap
		model = wrap
	end
	if model and model:FindFirstChild("Root", true) then
		local name, err = SharkRig.identify(model)
		if name and err < MATCH then
			table.insert(found, { model = model, name = name, err = err })
			print(string.format("SWIM|found %s as %s (fit miss %.4f)", model:GetFullName(), name, err))
		elseif name then
			warn(
				string.format(
					"SWIM|%s doesn't match any shark rig (closest %s, miss %.3f)",
					model:GetFullName(),
					name,
					err
				)
			)
		end
	end
end

if #found == 0 then
	stats.Size = UDim2.fromOffset(460, 110)
	stats.TextWrapped = true
	stats.Text = "No shark here yet. In Studio, import a shark's FBX (art/models/<name>/build/<name>.fbx) with the "
		.. "3D Importer into Workspace, then press Play again."
	return
end

local current = 1
local swimmers: { Swimmer.Swimmer } = {}
local crowdOn, bodyOn, boostHeld, steering = false, true, false, false
local steerTarget: Vector3? = nil
local home = Vector3.new(0, 20, 0)

local function clearSwimmers()
	for i, s in swimmers do
		if i > 1 then
			s.model:Destroy()
		else
			s.rig:clear()
		end
	end
	table.clear(swimmers)
end

local function setup()
	clearSwimmers()
	for i, f in found do
		f.model.Parent = if i == current then workspace else nil
	end
	local f = found[current]
	local main = Swimmer.new(f.model, f.name, home, 0)
	table.insert(swimmers, main)
	if crowdOn then
		local L = main.rig.length
		for k = 2, CROWD do
			local a = (k - 1) / (CROWD - 1) * 2 * math.pi
			local copy = f.model:Clone()
			copy.Parent = workspace
			local where = home + Vector3.new(math.cos(a) * 3.2 * L, (k % 5 - 2) * 0.6 * L, math.sin(a) * 3.2 * L)
			local s = Swimmer.new(copy, f.name, where, k * 7.3)
			s:setSwim(bodyOn)
			table.insert(swimmers, s)
		end
	end
	main:setSwim(bodyOn)
	crowdButton.Text = if crowdOn then "Crowd: " .. CROWD else "Crowd"
end

-- ---------------------------------------------------------------- the camera
local yaw, pitch, zoom = math.rad(35), math.rad(12), 1
local focus = home
camera.CameraType = Enum.CameraType.Scriptable

local function pointerTarget(screen: Vector2): Vector3?
	local main = swimmers[1]
	if not main then
		return nil
	end
	local ray = camera:ViewportPointToRay(screen.X, screen.Y)
	local normal = camera.CFrame.LookVector
	local centre = main.rig.part.Position
	local denom = ray.Direction:Dot(normal)
	if math.abs(denom) < 1e-6 then
		return nil
	end
	local t = (centre - ray.Origin):Dot(normal) / denom
	return ray.Origin + ray.Direction * t
end

-- ---------------------------------------------------------------- input
local function toggleCrowd()
	crowdOn = not crowdOn
	setup()
end

local function toggleBody()
	bodyOn = not bodyOn
	bodyButton.Text = if bodyOn then "Body: on" else "Body: off"
	for _, s in swimmers do
		s:setSwim(bodyOn)
	end
end

local function nextShark()
	current = current % #found + 1
	setup()
end

local function overButton(position: Vector3): boolean
	for _, b in { crowdButton, bodyButton, boostButton, nextButton } do
		local p, s = b.AbsolutePosition, b.AbsoluteSize
		if position.X >= p.X and position.X <= p.X + s.X and position.Y >= p.Y and position.Y <= p.Y + s.Y + 36 then
			return true
		end
	end
	return false
end

local orbiting = false
UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
		if not processed and not overButton(input.Position) then
			steering = true
			steerTarget = pointerTarget(Vector2.new(input.Position.X, input.Position.Y))
		end
	elseif input.UserInputType == Enum.UserInputType.MouseButton2 then
		orbiting = true
	elseif input.KeyCode == Enum.KeyCode.LeftShift or input.KeyCode == Enum.KeyCode.Space then
		boostHeld = true
	elseif not processed and input.KeyCode == Enum.KeyCode.C then
		toggleCrowd()
	elseif not processed and input.KeyCode == Enum.KeyCode.B then
		toggleBody()
	elseif not processed and input.KeyCode == Enum.KeyCode.N then
		nextShark()
	elseif not processed and MOVE_KEYS[input.KeyCode] and swimmers[1] then
		local move = movesFor(found[current].name)[MOVE_KEYS[input.KeyCode]]
		if move then
			swimmers[1].rig:play(move)
		end
	end
end)
UserInputService.InputChanged:Connect(function(input: InputObject)
	if input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch then
		if orbiting and input.UserInputType == Enum.UserInputType.MouseMovement then
			yaw -= input.Delta.X * 0.008
			pitch = math.clamp(pitch + input.Delta.Y * 0.008, -1.2, 1.2)
		elseif steering then
			steerTarget = pointerTarget(Vector2.new(input.Position.X, input.Position.Y))
		end
	elseif input.UserInputType == Enum.UserInputType.MouseWheel then
		zoom = math.clamp(zoom * math.exp(-input.Position.Z * 0.12), 0.4, 3)
	end
end)
UserInputService.InputEnded:Connect(function(input: InputObject)
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
		steering, steerTarget = false, nil
	elseif input.UserInputType == Enum.UserInputType.MouseButton2 then
		orbiting = false
	elseif input.KeyCode == Enum.KeyCode.LeftShift or input.KeyCode == Enum.KeyCode.Space then
		boostHeld = false
	end
end)

crowdButton.Activated:Connect(toggleCrowd)
bodyButton.Activated:Connect(toggleBody)
nextButton.Activated:Connect(nextShark)
boostButton.MouseButton1Down:Connect(function()
	boostHeld = true
end)
boostButton.MouseButton1Up:Connect(function()
	boostHeld = false
end)
boostButton.MouseLeave:Connect(function()
	boostHeld = false
end)

-- ---------------------------------------------------------------- the loop and the numbers
local samples = table.create(300, 0)
local sampleCount, sampleNext = 0, 1
local frames, since, printed = 0, os.clock(), os.clock()
local mean, p95, fps = 0, 0, 0

local function summarise()
	local n = math.min(sampleCount, #samples)
	if n == 0 then
		return
	end
	local sorted = table.move(samples, 1, n, 1, table.create(n, 0))
	table.sort(sorted)
	local sum = 0
	for i = 1, n do
		sum += sorted[i]
	end
	mean, p95 = sum / n * 1000, sorted[math.max(1, math.ceil(0.95 * n))] * 1000
end

setup()
RunService.PreSimulation:Connect(function(dt)
	local total = 0
	for i, s in swimmers do
		s:update(dt, if i == 1 and steering then steerTarget else nil, i == 1 and boostHeld)
		total += s.cost
	end
	samples[sampleNext] = total
	sampleNext = sampleNext % #samples + 1
	sampleCount += 1
	frames += 1
	local now = os.clock()
	if now - since >= 1 then
		fps = frames / (now - since)
		frames, since = 0, now
		summarise()
		local f = found[current]
		stats.Text = string.format(
			"%s (tier %s), fit miss %.4f\n%d shark%s, body %s\nswimming body: %.3f ms a frame (p95 %.3f)\n%.0f fps"
				.. "\nkeys 1-7: %s",
			f.name,
			SharkRigs[f.name].tier,
			f.err,
			#swimmers,
			if #swimmers == 1 then "" else "s",
			if bodyOn then "on" else "off",
			mean,
			p95,
			fps,
			table.concat(movesFor(f.name), ", ")
		)
	end
	if now - printed >= 5 then
		printed = now
		print(
			string.format(
				"SWIM|shark=%s|sharks=%d|body=%s|mean_ms=%.3f|p95_ms=%.3f|fps=%.0f",
				found[current].name,
				#swimmers,
				if bodyOn then "on" else "off",
				mean,
				p95,
				fps
			)
		)
	end
end)

RunService.RenderStepped:Connect(function(dt)
	local main = swimmers[1]
	if not main then
		return
	end
	focus = focus:Lerp(main.rig.part.Position, 1 - math.exp(-4 * dt))
	local distance = 2.6 * main.rig.length * zoom
	local offset = Vector3.new(math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch))
	camera.CFrame = CFrame.lookAt(focus + offset * distance, focus)
end)
