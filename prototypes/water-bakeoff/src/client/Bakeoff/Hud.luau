--!strict
-- On-screen labels for the water bake-off, plus the magenta corner markers that tools/record.py
-- uses to find the viewport during the intro.

local Players = game:GetService("Players")

local Hud = {}

local status: TextLabel
local card: Frame
local title: TextLabel
local detail: TextLabel
local markers: { Frame } = {}
local refresh = 0
local current = ""

local function label(parent: Instance, size: UDim2, position: UDim2, textSize: number): TextLabel
	local text = Instance.new("TextLabel")
	text.BackgroundTransparency = 1
	text.Size = size
	text.Position = position
	text.Font = Enum.Font.GothamMedium
	text.TextSize = textSize
	text.TextColor3 = Color3.new(1, 1, 1)
	text.TextStrokeTransparency = 0.6
	text.TextXAlignment = Enum.TextXAlignment.Left
	text.Parent = parent
	return text
end

function Hud.init()
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	gui.Name = "BakeoffHud"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 10
	gui.Parent = playerGui

	status = label(gui, UDim2.fromOffset(620, 24), UDim2.new(0, 12, 1, -34), 15)
	status.BackgroundTransparency = 0.45
	status.BackgroundColor3 = Color3.new(0, 0, 0)
	status.BorderSizePixel = 0

	card = Instance.new("Frame")
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.Position = UDim2.fromScale(0.5, 0.42)
	card.Size = UDim2.fromOffset(780, 112)
	card.BackgroundColor3 = Color3.fromRGB(10, 20, 30)
	card.BackgroundTransparency = 0.2
	card.BorderSizePixel = 0
	card.Parent = gui
	title = label(card, UDim2.new(1, -32, 0, 44), UDim2.fromOffset(16, 12), 28)
	detail = label(card, UDim2.new(1, -32, 0, 44), UDim2.fromOffset(16, 58), 16)
	detail.TextWrapped = true
	detail.TextYAlignment = Enum.TextYAlignment.Top

	for index, corner in { Vector2.new(0, 0), Vector2.new(1, 0), Vector2.new(0, 1), Vector2.new(1, 1) } do
		local marker = Instance.new("Frame")
		marker.AnchorPoint = corner
		marker.Position = UDim2.fromScale(corner.X, corner.Y)
		marker.Size = UDim2.fromOffset(18, 18)
		marker.BackgroundColor3 = Color3.fromRGB(255, 0, 255)
		marker.BorderSizePixel = 0
		marker.Visible = false
		marker.Parent = gui
		markers[index] = marker
	end
end

function Hud.showCard(heading: string, body: string, withMarkers: boolean)
	title.Text = heading
	detail.Text = body
	card.Visible = true
	for _, marker in markers do
		marker.Visible = withMarkers
	end
end

function Hud.hideCard()
	card.Visible = false
	for _, marker in markers do
		marker.Visible = false
	end
end

function Hud.setStatus(text: string)
	current = text
	refresh = 0
end

function Hud.update(dt: number, frameMs: number, waterMs: number)
	refresh -= dt
	if refresh > 0 then
		return
	end
	refresh = 0.25
	status.Text = ("  %s    %d fps    water %.2f ms"):format(current, math.round(1000 / math.max(frameMs, 1)), waterMs)
end

return Hud
