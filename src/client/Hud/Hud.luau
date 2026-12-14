--!strict
-- Spec: wiki/systems/ui.md (HUD v2, Sizing on every screen)
-- Puts the HUD together: one ScreenGui inside the device's safe area, and a root frame under a UIScale holding the
-- mockup's layout for the screen (HudConfig: `phone`, drawn for 844 x 390, or `pc`, drawn for 1280 x 720), fitted
-- to the screen. Its top row sits in Roblox's top bar, beside Roblox's own buttons (GuiService.TopbarInset), and
-- everything under it starts below that bar. When the layout changes (a window resized across the line, or the
-- reduce motion setting) the HUD is built again, and when the set of image sheets it draws from does (chooseSheets:
-- the sharp ones or their half-size copies). Values from the shark are read at VALUE_HZ, the depth meter at
-- METER_HZ, and what a finger moves (the ring's water, the compass, windows) each frame. At the two lowest quality
-- levels the HUD is quiet: with nothing happening it writes nothing (quieten). Keys come in as Input
-- Action System actions (D11): 1 to 8 for the hotbar, B backpack, N shop, V sell, F Field Guide, Q quests, Tab the
-- player board.
--
-- In Studio, Workspace's HudDevice attribute draws the HUD as it would be on another screen, inside a frame of that
-- size: "844x390", with "safe=47,0,47,21" for a notch's insets (left, top, right, bottom), "bar=58,104" for
-- Roblox's top bar (its height and where its free space starts), "chat=8,70,475,192" for Roblox's chat open there
-- (left, top, width, height, from the screen's top left) and "touch" for a touch screen. tools/hud_playtest.py uses
-- it. Its HudTimeScale attribute (0.1) slows the HUD's motion down for screenshots.
--
-- While Roblox's chat is open in the top left (RobloxUi.chatBox), the menu rail and the quest list move down under it,
-- or out to the left where the rail wouldn't fit under it and on touch screens (HudConfig.CHAT_GAP, CHAT_MOVE), and
-- where chat reaches the depth under the compass (a narrow window) that moves right, clear of it.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local TextChatService = game:GetService("TextChatService")
local UserInputService = game:GetService("UserInputService")

local Alerts = require(script.Parent.Alerts)
local Bubbles = require(script.Parent.Bubbles)
local Compass = require(script.Parent.Compass)
local DepthMeter = require(script.Parent.DepthMeter)
local Leaderboard = require(script.Parent.Leaderboard)
local Haptics = require(script.Parent.Haptics)
local Hotbar = require(script.Parent.Hotbar)
local Flyers = require(script.Parent.Flyers)
local HudConfig = require(script.Parent.HudConfig)
local Panes = require(script.Parent.Panes)
local Popups = require(script.Parent.Popups)
local Press = require(script.Parent.Press)
local Quests = require(script.Parent.Quests)
local Rail = require(script.Parent.Rail)
local SizeRing = require(script.Parent.SizeRing)
local StandIn = require(script.Parent.StandIn)
local TextHold = require(script.Parent.TextHold)
local Theme = require(script.Parent.Theme)
local RobloxUi = require(script.Parent.RobloxUi)
local Windows = require(script.Parent.Windows)
local Input = require(script.Parent.Parent:WaitForChild("Movement"):WaitForChild("Input"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))

local EatConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Eating"):WaitForChild("EatConfig"))
local QualityStart = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("QualityStart"))
local Spring = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Ui"):WaitForChild("Spring"))

local Hud = {}

export type Hooks = {
	shark: () -> BasePart?, -- the local shark's root part
	boost: () -> (number, boolean), -- the boost meter (0 to 1) and whether it's boosting
}

local QUEST_PLACES: { [string]: Vector3 } = { -- where each stand-in quest points on the compass (map.md)
	q1 = Vector3.new(0, 0, 300), -- the lagoon and its reef
	q2 = Vector3.new(0, 0, -1300), -- the North Drop
	q3 = Vector3.new(0, 0, 1120), -- Studport
}
-- The boost meter's gradient: the first half of a stroke shows and the second doesn't, with a soft pixel between.
-- The line between them lies a pixel or two past the middle, so a half that is full is solid right up to where it
-- meets the other, with no faint line down the ring's top and bottom; a half with nothing lit is switched off, or
-- that pixel would show (stepBoost).
local BOOST_HALF = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0),
	NumberSequenceKeypoint.new(0.52, 0),
	NumberSequenceKeypoint.new(0.53, 1),
	NumberSequenceKeypoint.new(1, 1),
})
-- A chip's outline (Theme.stroke), drawn outside its box; a bubble's edge is inside its own (ui.md, Bubble buttons), so
-- a bubble pill fills the room an outlined chip and its outline did.
local OUTLINE = if Bubbles.on then 0 else 2
local gui: ScreenGui
local device: Frame? = nil -- Studio's stand-in screen (HudDevice)
local holder: Frame -- the safe area the root fills
local root: Frame
local uiScale: UIScale
local hooks: Hooks
local layoutName = ""
local builtReduce = false
local builtTouch = false
-- What the bubbles and icons are drawn from changed since the HUD was last built (chooseSheets): it's built again.
local sheetsStale = false
local reduce = false
local hudK = HudConfig.HUD_SIZE -- the HUD size setting, 0.85 to 1.15
local total = 1 -- the root's scale on the real screen
local boostOrb: Frame? = nil
local wasBoosting = false
-- The boost meter's two halves, right then left: each one's stroke and the gradient that hides part of it, and how
-- far the meter was last turned, in degrees, and whether it was low and whether the button was last drawn pressed.
local boostStrokes: { UIStroke } = {}
local boostTurns: { UIGradient } = {}
local boostTurned = -1
local boostLow = false
local boostPressed: boolean? = nil
local boostPaint: ((boolean) -> ())? = nil
local boostBinding: InputBinding? = nil
-- The shift lock button (touch screens), how it's drawn on or off, and whether it was last drawn on.
local shiftOrb: Frame? = nil
local shiftPaint: ((boolean) -> ())? = nil
local shiftShown: boolean? = nil
local tracking: { name: string, where: () -> Vector3? }? = nil
-- the menu rail's and quest list's places with chat closed, and how far chat moves them: down, and out to the left
local questsAt = Vector2.zero
local topRow = 0 -- the top row's top, in the root's pixels (fit)
local menuBottom = 0 -- the foot of the big buttons' names and the depth under them, in the root's pixels (placeTop)
local meterTop = 0 -- the depth meter's top, likewise
local placeTop: () -> ()
local placeBottom: () -> ()
local chatDrop = Spring.new(0, 0.05)
local chatAway = Spring.new(0, 0.001)
local chatNudge = Spring.new(0, 0.05) -- the depth under the compass, pushed right of chat on narrow screens
-- Chat's box as it was when last asked for (aimChat): nil while chat is shut. Hud.area reads it here, not from Roblox.
local chatA: Vector2? = nil
local chatB: Vector2? = nil
-- Ticks of VALUE_HZ still to skip before chat is asked about again. While chat is shut and nothing of the HUD is moving
-- for it, it's asked every CHAT_IDLE-th tick (HudConfig), 4 times a second; open, or with the HUD on its way, every tick.
local chatSkip = 0
-- The open water between the HUD's parts (Hud.area), as last worked out, and when (os.clock()). It's kept for
-- AREA_KEEP seconds (HudConfig), and worked out again at once after anything the HUD itself moves: a new fit to the
-- screen, chat moving the quest list, the player board on its way.
local areaCorner, areaSize = Vector2.zero, Vector2.zero
local areaAt = -math.huge

type View = {
	size: Vector2, -- the safe area, in pixels
	barLeft: number, -- where the free space in Roblox's top bar starts, from the safe area's left
	barHeight: number, -- how far down Roblox's top bar reaches, from the safe area's top (0: no bar)
	k: number, -- the stand-in screen's scale (1 on a real one)
	touch: boolean,
}

-- Studio's stand-in screen: "844x390 safe=47,0,47,21 bar=58,104 chat=8,70,475,192".
type DeviceSpec = { w: number, h: number, safe: { number }, bar: Vector2, touch: boolean, chat: { number }? }
local function deviceSpec(): DeviceSpec?
	if not RunService:IsStudio() then
		return nil
	end
	local text = workspace:GetAttribute("HudDevice")
	if type(text) ~= "string" then
		return nil
	end
	local w, h = string.match(text, "^(%d+)x(%d+)")
	if not w then
		return nil
	end
	local spec: DeviceSpec = {
		w = tonumber(w) :: number,
		h = tonumber(h) :: number,
		safe = { 0, 0, 0, 0 },
		bar = Vector2.new(58, 104),
		touch = string.find(text, "touch") ~= nil,
	}
	local l, t, r, b = string.match(text, "safe=(%d+),(%d+),(%d+),(%d+)")
	if l then
		spec.safe = { tonumber(l) :: number, tonumber(t) :: number, tonumber(r) :: number, tonumber(b) :: number }
	end
	local bh, bl = string.match(text, "bar=(%d+),(%d+)")
	if bh then
		spec.bar = Vector2.new(tonumber(bh) :: number, tonumber(bl) :: number)
	end
	local cx, cy, cw, ch = string.match(text, "chat=(%d+),(%d+),(%d+),(%d+)")
	if cx then
		spec.chat = { tonumber(cx) :: number, tonumber(cy) :: number, tonumber(cw) :: number, tonumber(ch) :: number }
	end
	return spec
end

-- Draws Studio's stand-in screen: black, the notch's insets darker, two grey rounds for Roblox's buttons, sized and
-- spaced as Roblox's (HudConfig.ROBLOX_BUTTON), and a grey box for Roblox's chat where the spec opens it.
local function makeDevice(spec: DeviceSpec): Frame
	if not gui:FindFirstChild("DeviceBack") then
		local outside = Theme.frame(gui, "DeviceBack", UDim2.fromScale(1, 1))
		outside.BackgroundColor3 = Color3.fromRGB(8, 10, 14)
		outside.BackgroundTransparency = 0.15
	end
	local d = Theme.frame(gui, "Device", UDim2.fromOffset(spec.w, spec.h))
	d.AnchorPoint = Vector2.new(0.5, 0.5)
	d.BackgroundColor3 = Color3.new(0, 0, 0)
	d.BackgroundTransparency = 1
	d.ClipsDescendants = true
	local k = Instance.new("UIScale")
	k.Parent = d
	-- Roblox's two buttons, ROBLOX_GAP apart, ending where the bar's free space starts
	local size = math.min(HudConfig.ROBLOX_BUTTON, spec.bar.X - HudConfig.ROBLOX_BOTTOM - 12)
	local gap = HudConfig.ROBLOX_GAP
	for i = 1, 2 do
		local b = Theme.frame(
			d,
			"RobloxButton" .. i,
			UDim2.fromOffset(size, size),
			UDim2.fromOffset(spec.bar.Y - (3 - i) * size - (2 - i) * gap, spec.bar.X - HudConfig.ROBLOX_BOTTOM - size)
		)
		b.BackgroundColor3 = Color3.fromRGB(10, 10, 14)
		b.BackgroundTransparency = 0.45
		b.ZIndex = 200
		Theme.corner(b)
	end
	if spec.chat then
		local c = spec.chat
		local chat = Theme.frame(d, "Chat", UDim2.fromOffset(c[3], c[4]), UDim2.fromOffset(c[1], c[2]))
		chat.BackgroundColor3 = Color3.fromRGB(10, 10, 14)
		chat.BackgroundTransparency = 0.45
		chat.ZIndex = 200
		Theme.corner(chat, 8)
	end
	local s = spec.safe
	for i, r in
		{
			{ 0, 0, s[1], spec.h },
			{ spec.w - s[3], 0, s[3], spec.h },
			{ 0, spec.h - s[4], spec.w, s[4] },
		}
	do
		if r[3] > 0 and r[4] > 0 then
			local n = Theme.frame(d, "Inset" .. i, UDim2.fromOffset(r[3], r[4]), UDim2.fromOffset(r[1], r[2]))
			n.BackgroundColor3 = Color3.new(0, 0, 0)
			n.BackgroundTransparency = 0.55
			n.ZIndex = 199
		end
	end
	return d
end

local function measure(): View
	local spec = deviceSpec()
	if spec then
		local real = gui.AbsoluteSize
		local barReal = GuiService.TopbarInset.Height
		local k = math.min(1, real.X / spec.w, (real.Y - barReal) / spec.h)
		local d = device
		if not d or d:GetAttribute("Spec") ~= workspace:GetAttribute("HudDevice") then
			if d then
				holder.Parent = gui -- out of the old screen before it goes
				d:Destroy()
			end
			d = makeDevice(spec);
			(d :: Frame):SetAttribute("Spec", workspace:GetAttribute("HudDevice"))
			device = d
		end
		local dev = d :: Frame
		dev.Position = UDim2.new(0.5, 0, 0, barReal + (real.Y - barReal) / 2);
		(dev:FindFirstChildOfClass("UIScale") :: UIScale).Scale = k
		holder.Parent = dev
		holder.Position = UDim2.fromOffset(spec.safe[1], spec.safe[2])
		holder.Size = UDim2.fromOffset(spec.w - spec.safe[1] - spec.safe[3], spec.h - spec.safe[2] - spec.safe[4])
		return {
			size = holder.Size.X.Offset * Vector2.xAxis + holder.Size.Y.Offset * Vector2.yAxis,
			barLeft = spec.bar.Y - spec.safe[1],
			barHeight = spec.bar.X - spec.safe[2],
			k = k,
			touch = spec.touch,
		}
	end
	if device then
		holder.Parent = gui
		device:Destroy()
		device = nil
		local back = gui:FindFirstChild("DeviceBack")
		if back then
			back:Destroy()
		end
	end
	holder.Parent = gui
	holder.Position = UDim2.new()
	holder.Size = UDim2.fromScale(1, 1)
	-- the safe area's top left on the screen: its position under the GUI inset, plus that inset
	local inset = GuiService:GetGuiInset()
	local origin = gui.AbsolutePosition + inset
	local bar = GuiService.TopbarInset
	return {
		size = gui.AbsoluteSize,
		barLeft = bar.Min.X - origin.X,
		barHeight = if bar.Height > 0 then bar.Max.Y - origin.Y else 0,
		k = 1,
		touch = UserInputService.TouchEnabled,
	}
end

local function trackQuest(q: StandIn.Quest?)
	if q then
		local place = QUEST_PLACES[q.id]
		tracking = {
			name = q.title,
			where = function(): Vector3?
				return place
			end,
		}
	else
		tracking = nil
	end
	Compass.track(if tracking then tracking.name else nil, if tracking then tracking.where else nil)
end

-- Touch buttons in the style of Roblox's own jump button (ui.md, Touch buttons; the user, 2026-11-14: "Remake the
-- boost and shiftlock buttons but in the style of the roblox jump button"): a dark disc, a thin light ring just inside
-- its edge and a flat light icon; pressed or on, turned over, light with the ring and icon dark, as Roblox's
-- JumpButtonRegular and JumpButtonPressed are (HudConfig.TOUCH_BUTTON). All frames and strokes: nothing uploaded.
-- `inks` are what's drawn in its ink, the icon's strokes or image; `paint` turns it over.
local function touchButton(name: string, size: number, inks: { Instance }): (Frame, (boolean) -> ())
	local T = HudConfig.TOUCH_BUTTON
	local f = Theme.frame(root, name, UDim2.fromOffset(size, size))
	local disc = Theme.frame(f, "Disc", UDim2.fromScale(1, 1))
	disc.BackgroundTransparency = T.DISC
	disc.BackgroundColor3 = Color3.new(0, 0, 0)
	disc.ZIndex = 1
	Theme.corner(disc)
	-- a stroke lies outside its frame: this one lies RING_INSET in from the disc's edge
	local inset = size * (T.RING_INSET + T.RING_WIDTH)
	local band = Theme.frame(f, "Ring", UDim2.new(1, -2 * inset, 1, -2 * inset), UDim2.fromOffset(inset, inset))
	band.ZIndex = 2
	Theme.corner(band)
	local ring = Instance.new("UIStroke")
	ring.Thickness = size * T.RING_WIDTH
	ring.Parent = band
	local function paint(on: boolean)
		local ink = if on then Color3.new(0, 0, 0) else Color3.new(1, 1, 1)
		disc.BackgroundColor3 = if on then Color3.new(1, 1, 1) else Color3.new(0, 0, 0)
		disc.BackgroundTransparency = if on then T.PRESSED_DISC else T.DISC
		ring.Color = ink
		ring.Transparency = if on then T.PRESSED_INK else T.RING
		local alpha = if on then T.PRESSED_INK else T.ICON
		for _, thing in inks do
			if thing:IsA("UIStroke") then
				thing.Color = ink
				thing.Transparency = alpha
			elseif thing:IsA("ImageLabel") then
				thing.ImageColor3 = ink
				thing.ImageTransparency = alpha
			end
		end
	end
	return f, paint
end

-- A ">" for the boost button's icon: a square's outline turned 45 degrees with its left half hidden, so it is one
-- line, its point as clean as its arms (two bars crossing at the point doubled the light there). `centre` is the
-- square's, from the button's middle; `arm` its side.
local CHEVRON_HALF = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.5, 1),
	NumberSequenceKeypoint.new(0.505, 0),
	NumberSequenceKeypoint.new(1, 0),
})
local function chevron(parent: Instance, centre: Vector2, arm: number, width: number): UIStroke
	local square = Theme.frame(parent, "Chevron", UDim2.fromOffset(arm, arm))
	square.AnchorPoint = Vector2.new(0.5, 0.5)
	square.Position = UDim2.new(0.5, centre.X, 0.5, centre.Y)
	square.Rotation = 45
	square.ZIndex = 3
	local line = Instance.new("UIStroke")
	line.Thickness = width
	line.LineJoinMode = Enum.LineJoinMode.Round
	line.Parent = square
	-- along the square's diagonal from its bottom left to its top right corner, which the turn makes its point
	local half = Instance.new("UIGradient")
	half.Rotation = -45
	half.Transparency = CHEVRON_HALF
	half.Parent = line
	return line
end

-- The boost button (touch screens): Roblox's jump button's look in the jump button's place (Roblox's own: 70 points
-- across, 25 in from the right and 20 up from the bottom of a phone; HudConfig's BOOST numbers are the HUD's units),
-- two chevrons on it, held to boost through the Boost input, turned over while boosting. Its ring is the meter (the
-- user: "keep the meter for the boost but make it fit the new style"): the boost left lit white over the ring, from
-- the top clockwise, red under a quarter. It was a steel orb ringed in burning lava until 2026-11-14.
local function buildBoost(L: HudConfig.Layout)
	local T = HudConfig.TOUCH_BUTTON
	boostStrokes, boostTurns = {}, {}
	boostTurned, boostLow, boostPressed = -1, false, nil
	local size = L.BOOST
	local holder = Theme.frame(root, "BoostIcon", UDim2.fromScale(1, 1))
	local arm = size * 0.24
	local width = size * 0.062
	local gap = size * 0.17
	local inks: { Instance } = {
		chevron(holder, Vector2.new(-gap / 2 - arm * 0.354, 0), arm, width),
		chevron(holder, Vector2.new(gap / 2 - arm * 0.354, 0), arm, width),
	}
	local orb, paint = touchButton("Boost", size, inks)
	holder.Parent = orb
	holder.ZIndex = 3
	orb.AnchorPoint = Vector2.new(1, 1)
	orb.Position = UDim2.new(1, -L.BOOST_RIGHT, 1, -L.BOOST_BOTTOM)
	paint(false)
	boostPaint = paint
	-- The meter: an arc over the ring, lit clockwise from the top. It is drawn as two halves, right then left. Each is
	-- a window over its half of the button onto a whole circle's stroke; a gradient on the stroke hides the half of it
	-- across the gradient's line, and turning the gradient brings more of the circle into the window (stepBoost).
	local thick = size * T.METER_WIDTH
	local r = size / 2 - size * T.RING_INSET - size * T.RING_WIDTH / 2
	for side = 1, 2 do
		-- each window reaches a pixel over the middle, so the halves' soft edges lie over each other and no line
		-- shows where they meet, at the top and bottom of the ring
		local window = Theme.frame(
			orb,
			"Meter",
			UDim2.new(0.5, 1, 1, 0),
			if side == 1 then UDim2.new(0.5, -1, 0, 0) else UDim2.new()
		)
		window.ClipsDescendants = true
		window.ZIndex = 3
		-- a stroke lies outside its frame, so the frame is the arc's inner edge
		local circle = Theme.frame(window, "Ring", UDim2.fromOffset(2 * r - thick, 2 * r - thick))
		circle.AnchorPoint = Vector2.new(0.5, 0.5)
		circle.Position = if side == 1 then UDim2.new(0, 1, 0.5, 0) else UDim2.new(1, -1, 0.5, 0)
		Theme.corner(circle)
		local stroke = Instance.new("UIStroke")
		stroke.Thickness = thick
		stroke.Color = Color3.new(1, 1, 1)
		stroke.Transparency = T.METER
		stroke.Parent = circle
		local turn = Instance.new("UIGradient")
		turn.Transparency = BOOST_HALF
		turn.Rotation = if side == 1 then 180 else 360
		turn.Parent = stroke
		boostStrokes[side] = stroke
		boostTurns[side] = turn
	end
	local button = Instance.new("TextButton")
	button.Name = "Press"
	button.Text = ""
	button.BackgroundTransparency = 1
	button.Size = UDim2.fromScale(1, 1)
	button.ZIndex = 5
	button.Parent = orb
	if boostBinding then
		boostBinding:Destroy()
	end
	boostBinding = Input.bindButton("Boost", button)
	boostOrb = orb
end

local function stepBoost()
	local orb = boostOrb
	if not orb or not orb.Visible then
		return
	end
	local T = HudConfig.TOUCH_BUTTON
	local meter, boosting = hooks.boost()
	-- The gradient hides what is across its line: turned 0 to 180 it lets the right half in from the top, clockwise;
	-- 180 to 360, the left half from the bottom. Written only when it has moved a quarter of a degree.
	local turned = math.clamp(meter, 0, 1) * 360
	if math.abs(turned - boostTurned) >= 0.25 and #boostTurns == 2 then
		boostTurned = turned
		boostTurns[1].Rotation = math.min(turned, 180)
		boostTurns[2].Rotation = math.max(turned, 180)
		boostStrokes[1].Enabled = turned > 0.25
		boostStrokes[2].Enabled = turned > 180.25
	end
	-- turned over while boosting, as Roblox's jump button is while held; the arc red under a quarter left, and dark on
	-- the light disc
	local low = meter < 0.25
	if low ~= boostLow or boosting ~= boostPressed then
		boostLow = low
		boostPressed = boosting
		if boostPaint then
			boostPaint(boosting)
		end
		for _, stroke in boostStrokes do
			stroke.Color = if low then T.LOW elseif boosting then Color3.new(0, 0, 0) else Color3.new(1, 1, 1)
			stroke.Transparency = if boosting and not low then T.PRESSED_INK else T.METER
		end
	end
end

-- The shift lock button on touch screens (the user, 2026-11-13: "Enable shift lock button on left side on mobile";
-- 2026-11-14: "Put the shift lock icon on the right"): Roblox's jump button's look, smaller, up and to the left of the
-- boost button, where Roblox's games put a second action button, with Roblox's own shift lock icon; turned over while
-- shift lock is on. A tap turns shift lock on or off, as Shift does on a keyboard (Input): the camera stays where the
-- player turned it and sits pushed to the right. A drag of the camera doesn't start on it (Hud.covers).
local function buildShiftLock(L: HudConfig.Layout)
	local icon = Instance.new("ImageLabel")
	icon.Name = "Icon"
	icon.BackgroundTransparency = 1
	icon.Image = HudConfig.SHIFT_LOCK_ICON
	icon.AnchorPoint = Vector2.new(0.5, 0.5)
	icon.Position = UDim2.fromScale(0.5, 0.5)
	icon.Size = UDim2.fromScale(0.62, 0.62)
	icon.ZIndex = 4
	local orb, paint = touchButton("ShiftLock", L.SHIFT_LOCK, { icon })
	icon.Parent = orb
	orb.AnchorPoint = Vector2.new(0.5, 0.5)
	-- its middle SHIFT_LOCK_AT from the boost button's
	local boostMiddle = Vector2.new(-L.BOOST_RIGHT - L.BOOST / 2, -L.BOOST_BOTTOM - L.BOOST / 2)
	local at = boostMiddle + L.SHIFT_LOCK_AT
	orb.Position = UDim2.new(1, at.X, 1, at.Y)
	paint(false)
	Press.bind(orb, {
		pad = HudConfig.SHIFT_LOCK_PAD,
		tip = function()
			return "Shift lock"
		end,
		tap = function()
			Input.setShiftLock(not Input.shiftLock())
			Haptics.click()
		end,
	})
	shiftOrb = orb
	shiftPaint = paint
	shiftShown = nil
end

-- Turns the shift lock button over while shift lock is on, however it was turned on.
local function stepShiftLock()
	local orb = shiftOrb
	if not orb then
		return
	end
	local on = Input.shiftLock()
	if on == shiftShown then
		return
	end
	shiftShown = on
	if shiftPaint then
		shiftPaint(on)
	end
	orb:SetAttribute("On", on)
end

-- Shop, Aquarium and Sell at the top centre of the screen, their tops on the top row's (the user, 2026-11-14: "make
-- sure the shop, aquarium, sell are center top on the screen for mobile and pc"; the Guide that pushed them right on
-- a phone went into the backpack), right of Settings on a screen too narrow for that, and further right while
-- Roblox's chat would reach them (chatNudge); the depth under the Aquarium, and the alert line under that. Where the
-- player board would reach under them, it starts below them. An outlined chip draws its outline outside its box.
function placeTop()
	if not root or total <= 0 then
		return
	end
	local L = HudConfig.L
	local settings = root:FindFirstChild("Settings") :: GuiObject?
	local menu = root:FindFirstChild("Menu") :: Frame?
	local cash = root:FindFirstChild("Cash") :: GuiObject?
	local depth = root:FindFirstChild("Compass") :: Frame?
	if not (settings and menu and cash and depth) then
		return
	end
	local W = root.Size.X.Offset
	local menuW = menu.AbsoluteSize.X / total
	local afterSettings = settings.Position.X.Offset + settings.AbsoluteSize.X / total + OUTLINE + L.MENU_GAP
	local menuX = math.max(W / 2 - menuW / 2, afterSettings) + chatNudge.x
	local menuH = menu.Size.Y.Offset
	menu.Position = UDim2.fromOffset(math.round(menuX), topRow)
	depth.Position = UDim2.fromOffset(math.round(menuX + menuW / 2), topRow + menuH + 2)
	local under = topRow + menuH + 2 + depth.Size.Y.Offset
	menuBottom = under
	Alerts.setTop(under + 4)
	local boardLeft = W - L.EDGE - L.BOARD_W
	Leaderboard.setTop(if boardLeft < menuX + menuW + L.MENU_GAP then math.max(0, under + 6 - meterTop) else 0)
end

-- The Backpack in the hotbar's first place (its BagSpace), its foot on the slots' feet (the user, 2026-11-14: "Replace
-- the first item slot with the backpack button"; it was left of the bar).
function placeBottom()
	if not root or total <= 0 then
		return
	end
	local L = HudConfig.L
	local bar = root:FindFirstChild("Hotbar") :: Frame?
	local bag = root:FindFirstChild("Backpack") :: Frame?
	if not (bar and bag) then
		return
	end
	local W, H = root.Size.X.Offset, root.Size.Y.Offset
	local barW = bar.AbsoluteSize.X / total
	bag.Position = UDim2.fromOffset(math.round(W / 2 - barW / 2), H - L.HOTBAR_BOTTOM)
end

-- A quiet HUD (ui.md, A quiet HUD): its idle motion (the depth bar's stripes, the picked slot's glow, every other
-- player's bob: Theme.idle) plays only where the quality level has hudAmbient (the top two) and reduce motion is off.
-- The bubbles' loops read the same two for themselves, each frame; the ring's water goes by the quality level alone,
-- and with reduce motion at the top two levels keeps the small running swell it always had. So on a weak phone
-- nothing in the HUD is written between events, and Roblox can keep the ScreenGui as it last drew it instead of
-- drawing all of it again every frame.
local function quieten()
	Theme.setQuiet(reduce or not Quality.now.hudAmbient)
end

-- The quality level changed (Quality.onChange calls this; the HUD's offline harness too).
function Hud.quality()
	quieten()
end

-- The HUD's image sheets (ui.md, Small sheets; the user, 2026-11-21: "lemme turn on the smaller sheets on mobile as a
-- setting"): the bubbles' two sheets and the icons' each have a copy at half its size, a quarter of its pixels in the
-- device's memory, which the HUD draws from instead where the small set is wanted. Which set is wanted:
-- - the player's HudSheets attribute, "small" or "sharp", if it's set (the Settings row sets it: Panes);
-- - else Workspace's HudSmallSheets, the place's own switch: "touch" starts phones and tablets on the small set, true
--   every device;
-- - else the sharp set.
-- It's chosen before the HUD is first built, so a device that starts on the small set never asks for the big sheets,
-- and again when either attribute changes, which builds the HUD again. A sheet already drawn stays in the device's
-- memory until Roblox lets it go, and settings aren't kept between sessions yet, so the saving is real only when the
-- choice is made at the start: by the place's attribute.

-- Whether the device is a phone or a tablet, by the test the quality level's start makes of it (QualityStart.pick's
-- own, on the signals Quality.start reads).
local function phoneOrTablet(): boolean
	local signals: QualityStart.Signals = {
		displaySize = nil,
		preferredInput = nil,
		touch = UserInputService.TouchEnabled,
		keyboard = UserInputService.KeyboardEnabled,
		saved = 0,
	}
	pcall(function()
		signals.displaySize = (GuiService :: any).ViewportDisplaySize.Name
	end)
	pcall(function()
		signals.preferredInput = (UserInputService :: any).PreferredInput.Name
	end)
	return QualityStart.small(signals) or signals.preferredInput == "Touch"
end

local function wantSmall(): boolean
	local own = Players.LocalPlayer:GetAttribute("HudSheets")
	if own == "small" then
		return true
	elseif own == "sharp" then
		return false
	end
	local place = workspace:GetAttribute("HudSmallSheets")
	if place == true then
		return true
	end
	return place == "touch" and phoneOrTablet()
end

-- Chooses the set and tells the bubbles and the icons; whether what they draw from changed, so that the HUD is to be
-- built again. Where a small sheet can't be drawn (it isn't uploaded yet) its sharp one stays, whatever is wanted.
local function chooseSheets(): boolean
	local small = wantSmall()
	Panes.smallSheets = small
	local bubbles = Bubbles.setSmall(small)
	local icons = Theme.setSmall(small)
	if bubbles or icons then
		sheetsStale = true
		return true
	end
	return false
end

-- Builds the whole HUD for a layout, replacing what was there; the boost button only where it shows.
local function build(L: HudConfig.Layout, touch: boolean)
	HudConfig.L = L
	Theme.FS = L.FS
	Theme.reduce = reduce
	quieten()
	layoutName = L.name
	builtReduce = reduce
	builtTouch = touch
	sheetsStale = false
	Popups.hideCard()
	Popups.hideConfirm(true)
	local open = Windows.current()
	if open then
		Windows.close(nil, true)
	end
	if root then
		root:Destroy()
	end
	root = Theme.frame(holder, "Root", UDim2.fromScale(1, 1))
	uiScale = Instance.new("UIScale")
	uiScale.Parent = root

	Press.mount(root)
	Popups.mount(root)
	Flyers.mount(root)
	Alerts.mount(root)
	Rail.build(root)
	-- for the playtests, which put the top row's outer edges on Roblox's buttons' line
	root:SetAttribute("ChipOutline", OUTLINE)
	Quests.build(root)
	DepthMeter.build(root)
	Compass.build(root)
	Hotbar.build(root, root)
	Windows.build(root)
	boostOrb = nil
	if touch or L.name == "phone" then
		buildBoost(L)
	end
	shiftOrb = nil
	if touch then
		buildShiftLock(L)
	end
	trackQuest(nil)
	if tracking then
		Compass.track(tracking.name, tracking.where)
	else
		for _, q in StandIn.quests do
			if q.id == StandIn.tracked then
				trackQuest(q)
			end
		end
	end
	DepthMeter.update()
	-- The hotbar, the Backpack beside it and a picked item's name stay lit above the dimmed screen and over an open
	-- window, and cash under it, so the window's X is never covered (the mockup's cash covered part of it on phones).
	-- Always, not only while a window is open: dropped back as a window closed, they dimmed for a frame or two under
	-- the dimmed screen still fading out. Nothing else of the HUD lies under them.
	local raised: { [string]: number } = { Hotbar = 70, Backpack = 70, ItemName = 71, Cash = 55 }
	for name, z in raised do
		local g = root:FindFirstChild(name) :: GuiObject?
		if g then
			g.ZIndex = z
		end
	end
	-- The top row's chips and the big buttons are as wide as what's in them, which is known only once they're drawn:
	-- they're placed again when it is (placeTop), as the Backpack is when the hotbar's width is (placeBottom).
	for _, name in { "Settings", "Menu", "Cash" } do
		local g = root:FindFirstChild(name) :: GuiObject
		g:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
			placeTop()
		end)
	end
	local bar = root:FindFirstChild("Hotbar") :: GuiObject
	bar:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		placeBottom()
	end)
	if open then
		Windows.open(open, nil, true)
	end
end

-- The box of one of the HUD's parts, in AbsolutePosition pixels (the space a touch's Position is in), if it shows.
local function box(name: string): (Vector2?, Vector2?)
	local f = root and root:FindFirstChild(name)
	if not (f and f:IsA("GuiObject") and f.Visible) then
		return nil, nil
	end
	return f.AbsolutePosition, f.AbsolutePosition + f.AbsoluteSize
end

-- The quest list at its place, moved by chat.
local function placeLeft()
	local quests = if root then root:FindFirstChild("Quests") :: Frame? else nil
	if not quests then
		return
	end
	local L = HudConfig.L
	-- out to the left past the screen's edge, the notch's inset left of the safe area too
	local screenLeft = if device then device.AbsolutePosition.X else 0
	local inset = if total > 0 then math.max(0, (root.AbsolutePosition.X - screenLeft) / total) else 0
	local away = -chatAway.x * (L.EDGE + L.QUESTS_WIDTH + 24 + inset)
	local drop = chatDrop.x
	quests.Position = UDim2.fromOffset(math.round(questsAt.X + away), math.round(questsAt.Y + drop))
end

-- Roblox's chat's box while it's open, in AbsolutePosition pixels: Studio's stand-in on a stand-in screen.
local function chatBox(): (Vector2?, Vector2?)
	if device then
		local c = device:FindFirstChild("Chat")
		if c and c:IsA("GuiObject") then
			return c.AbsolutePosition, c.AbsolutePosition + c.AbsoluteSize
		end
		return nil, nil
	end
	return RobloxUi.chatBox()
end

-- Where chat sends the quest list: how far down (layout pixels), and whether out to the left (0 or 1). Down under it,
-- CHAT_GAP clear, where the whole list still fits above the screen's bottom edge; out to the left where it doesn't,
-- and on touch screens, whose bottom left is the thumbstick's.
local function chatTargets(a: Vector2?, b: Vector2?): (number, number)
	if not (a and b) or not root then
		return 0, 0
	end
	local L = HudConfig.L
	local origin = root.AbsolutePosition
	local left = (a.X - origin.X) / total
	local bottom = (b.Y - origin.Y) / total
	local quests = root:FindFirstChild("Quests") :: Frame?
	if not (quests and quests.Visible) then
		return 0, 0
	end
	local right = questsAt.X + L.QUESTS_WIDTH
	local top = questsAt.Y
	if left >= right or bottom + HudConfig.CHAT_GAP <= top then
		return 0, 0
	end
	local drop = bottom + HudConfig.CHAT_GAP - top
	local questsH = quests.AbsoluteSize.Y / total
	if not builtTouch and top + drop + questsH <= root.Size.Y.Offset - L.EDGE then
		return drop, 0
	end
	return 0, 1
end

-- How far right the depth under the compass goes to clear chat, CHAT_GAP from it: on a window narrow enough that
-- Roblox's chat (475 px wide whatever the screen) reaches the middle.
local function chatNudgeTarget(a: Vector2?, b: Vector2?): number
	if not (a and b and root) then
		return 0
	end
	local menu = root:FindFirstChild("Menu") :: Frame?
	local depth = root:FindFirstChild("Compass") :: Frame?
	if not (menu and depth) then
		return 0
	end
	local origin = root.AbsolutePosition
	local top = (menu.AbsolutePosition.Y - origin.Y) / total
	local bottom = (depth.AbsolutePosition.Y + depth.AbsoluteSize.Y - origin.Y) / total
	if (a.Y - origin.Y) / total >= bottom or (b.Y - origin.Y) / total <= top then
		return 0
	end
	local left = (menu.AbsolutePosition.X - origin.X) / total - chatNudge.x
	return math.max(0, (b.X - origin.X) / total + HudConfig.CHAT_GAP - left)
end

local function stepChat(dt: number)
	local moving = not (chatDrop.rest and chatAway.rest and chatNudge.rest)
	Spring.step(chatDrop, dt)
	Spring.step(chatAway, dt)
	Spring.step(chatNudge, dt)
	if moving then
		placeLeft()
		placeTop()
		areaAt = -math.huge -- the open water moved with them
	end
end

-- Asks where chat is and sends the rail, quest list and depth there; with reduce motion, straight there. Called at
-- VALUE_HZ. While chat is shut and nothing is moving for it, only every CHAT_IDLE-th call asks (4 times a second): an
-- opening chat is answered a quarter of a second later at the most, and asking is the dear part (RobloxUi.chatBox).
local function aimChat()
	if chatA == nil and chatSkip > 0 and chatDrop.rest and chatAway.rest and chatNudge.rest then
		chatSkip -= 1
		return
	end
	chatSkip = HudConfig.CHAT_IDLE - 1
	-- one look at chat's box for all of it, kept for Hud.area
	local a, b = chatBox()
	chatA, chatB = a, b
	local drop, away = chatTargets(a, b)
	local nudge = chatNudgeTarget(a, b)
	local m = HudConfig.CHAT_MOVE
	local jump = false
	if math.abs(nudge - chatNudge.target) > 0.5 then
		if reduce then
			Spring.set(chatNudge, nudge)
			jump = true
		else
			Spring.to(chatNudge, nudge, m.response, m.damping)
		end
	end
	if math.abs(drop - chatDrop.target) > 0.5 then
		if reduce then
			Spring.set(chatDrop, drop)
			jump = true
		else
			Spring.to(chatDrop, drop, m.response, m.damping)
		end
	end
	if away ~= chatAway.target then
		if reduce then
			Spring.set(chatAway, away)
			jump = true
		else
			Spring.to(chatAway, away, m.response, m.damping)
		end
	end
	if jump then
		placeLeft()
		placeTop()
	end
end

-- Fits the HUD to the screen: picks the layout, scales it, and places its top row in Roblox's top bar.
local function fit()
	if not gui then
		return
	end
	local v = measure()
	if v.size.X <= 0 or v.size.Y <= 0 then
		return
	end
	-- a new screen: where chat is, and the open water, are asked for afresh
	chatSkip = 0
	areaAt = -math.huge
	local pcScale = math.min(v.size.Y / HudConfig.LAYOUTS.pc.H, v.size.X / HudConfig.LAYOUTS.pc.W)
	local L = if pcScale >= HudConfig.PC_FROM then HudConfig.LAYOUTS.pc else HudConfig.LAYOUTS.phone
	if L.name ~= layoutName or reduce ~= builtReduce or v.touch ~= builtTouch or sheetsStale then
		build(L, v.touch)
	end
	local range = HudConfig.SCALE_RANGE[L.name]
	-- as the mockup scales: to fit its screen, but no smaller than its range allows, squeezing its width instead
	local s = math.clamp(math.min(v.size.Y / L.H, v.size.X / L.W), range.X, range.Y)
	-- the size setting scales that, as far as the screen holds the whole layout, and never below the range's floor,
	-- where the smallest words stop being readable (at 95%, the size it starts at since 2026-11-14, the smallest phones'
	-- "YOU" fell to 6.5 px)
	s = math.min(math.max(s * hudK, range.X), v.size.X / L.MIN_W, v.size.Y / L.H)
	uiScale.Scale = s
	local W, H = v.size.X / s, v.size.Y / s
	root.Size = UDim2.fromOffset(W, H)
	total = s * v.k
	Theme.scale = total
	Press.setScale(total)
	Popups.setScale(total)
	Windows.setScale(total)

	-- The top row: in Roblox's top bar, on the line of its buttons and as tall (ROBLOX_BUTTON px, their bottoms
	-- ROBLOX_BOTTOM above the bar's), Settings ROBLOX_GAP right of them as they are from each other, whatever the
	-- HUD's scale. Settings and cash draw their outline outside their box, the compass inside its own, so each one's
	-- outer edge is on the line. With no bar, where the mockup puts it. Roblox keeps offsets whole, cutting off any
	-- fraction, so each edge is rounded to the nearest of the HUD's pixels on its own: within half of one of the line.
	local barH = v.barHeight / s
	local below = if barH > 0 then math.max(0, barH - L.RAIL_TOP) else 0
	local settings = root:FindFirstChild("Settings") :: Frame
	local cash = root:FindFirstChild("Cash") :: Frame
	local rowTop = L.TOP_Y
	if v.barHeight > 0 then
		local button = math.min(HudConfig.ROBLOX_BUTTON, v.barHeight - HudConfig.ROBLOX_BOTTOM - 12)
		local top = (v.barHeight - HudConfig.ROBLOX_BOTTOM - button) / s
		local bottom = (v.barHeight - HudConfig.ROBLOX_BOTTOM) / s
		rowTop = math.round(top)
		local chipTop = math.round(top + OUTLINE)
		local chipH = math.round(bottom - OUTLINE) - chipTop
		local left = math.round((v.barLeft + HudConfig.ROBLOX_GAP) / s + OUTLINE)
		settings.Position = UDim2.fromOffset(left, chipTop)
		settings.Size = UDim2.fromOffset(0, chipH)
		cash.Position = UDim2.new(1, -L.EDGE, 0, chipTop)
		cash.Size = UDim2.fromOffset(0, chipH)
	else
		settings.Position = UDim2.fromOffset(L.EDGE + L.SETTINGS_X, rowTop)
		settings.Size = UDim2.fromOffset(0, L.TOP_H)
		cash.Position = UDim2.new(1, -L.EDGE, 0, rowTop)
		cash.Size = UDim2.fromOffset(0, L.WALLET_H)
	end
	topRow = rowTop
	meterTop = L.METER_TOP + below
	questsAt = Vector2.new(L.EDGE, L.QUESTS_TOP + below)
	placeLeft()
	placeTop()
	placeBottom()
	local meter = root:FindFirstChild("DepthMeter") :: Frame
	meter.Position = UDim2.new(1, -(L.METER_WIDTH + L.EDGE), 0, L.METER_TOP + below)
	-- on a touch screen it ends higher, clear of the boost and shift lock buttons under it
	local meterBottom = if v.touch then L.METER_BOTTOM_TOUCH else L.METER_BOTTOM
	meter.Size = UDim2.new(0, L.METER_WIDTH, 1, -(L.METER_TOP + below + meterBottom))
	-- where Roblox's own buttons end, down and across, so a window that would reach under them starts below them
	local barBottom = if v.barHeight > 0 then (v.barHeight - HudConfig.ROBLOX_BOTTOM) / s else 0
	Windows.fit(W, H, barBottom, v.barLeft / s)
end

-- What each of the HUD's keys does, by its action's name (keys() binds them; Hud.action runs one as its key would).
local ACTIONS: { [string]: () -> () } = {}
local KEYS: { { string | Enum.KeyCode } } = {
	{ "Slot1", Enum.KeyCode.One },
	{ "Slot2", Enum.KeyCode.Two },
	{ "Slot3", Enum.KeyCode.Three },
	{ "Slot4", Enum.KeyCode.Four },
	{ "Slot5", Enum.KeyCode.Five },
	{ "Slot6", Enum.KeyCode.Six },
	{ "Slot7", Enum.KeyCode.Seven },
	{ "Slot8", Enum.KeyCode.Eight },
	{ "Backpack", Enum.KeyCode.B },
	{ "Shop", Enum.KeyCode.N },
	{ "Sell", Enum.KeyCode.V },
	{ "Guide", Enum.KeyCode.F }, -- not G: the map prototype's explorer has it
	{ "Quests", Enum.KeyCode.Q },
	{ "Players", Enum.KeyCode.Tab },
}

local function makeActions()
	for i = 1, 8 do
		ACTIONS["Slot" .. i] = function()
			Hotbar.key(i)
		end
	end
	local function window(name: string)
		return function()
			local b = Rail.button(name)
			if b then
				Press.flash(b)
			end
			Windows.toggle(name, b)
		end
	end
	ACTIONS.Backpack = window("bag")
	ACTIONS.Shop = window("shop")
	ACTIONS.Sell = window("sell")
	-- the Field Guide is the backpack's last tab: F opens the backpack there, or closes it if it's open there
	ACTIONS.Guide = function()
		local b = Rail.button("bag")
		if b then
			Press.flash(b)
		end
		Windows.showTab("bag", "guide", b, true)
	end
	ACTIONS.Quests = function()
		Quests.fold()
	end
	ACTIONS.Players = function()
		DepthMeter.swap()
	end
end

-- Runs one of the HUD's key actions as its key would: not while typing (a text box, or Roblox's chat), nor with
-- Ctrl, which Studio's dev keys use, nor while a confirm asks, which waits for its own buttons or back (Esc).
function Hud.action(name: string)
	local f = ACTIONS[name]
	if not f then
		return
	end
	local chat = TextChatService:FindFirstChildOfClass("ChatInputBarConfiguration")
	if UserInputService:GetFocusedTextBox() or (chat and chat.IsFocused) then
		return
	end
	if
		UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) or UserInputService:IsKeyDown(Enum.KeyCode.RightControl)
	then
		return
	end
	if Popups.confirming() then
		return
	end
	f()
end

-- Back: closes the one thing on top, one a press (the card, then the confirm, then the window, then the player
-- board), as B backs out one level on a console. Whether it closed anything.
function Hud.back(): boolean
	if Popups.back() then
		return true
	end
	if Windows.current() then
		Windows.close()
		return true
	end
	if Leaderboard.isOpen() then
		Leaderboard.toggle()
		return true
	end
	return false
end

-- Everything closes at once: Roblox's own menu opened over the game (Esc, or its button), and the player is leaving
-- for it. Roblox keeps Esc for that menu, so this is what Esc does to the HUD: it's all gone when the menu closes.
function Hud.closeAll()
	Popups.hideCard()
	Popups.hideConfirm(true)
	Windows.close()
	Press.hideTip()
end

local function keys()
	makeActions()
	local context = Instance.new("InputContext")
	context.Name = "Hud"
	context.Parent = script
	for _, k in KEYS do
		local name, key = k[1] :: string, k[2] :: Enum.KeyCode
		local a = Instance.new("InputAction")
		a.Name = name
		a.Type = Enum.InputActionType.Bool
		local b = Instance.new("InputBinding")
		b.KeyCode = key
		b.Parent = a
		a.Parent = context
		a.Pressed:Connect(function()
			Hud.action(name)
		end)
	end
	-- Back. Roblox keeps Esc for its own menu and tells the game only once the menu has opened (MenuOpened): then
	-- everything closes. A gamepad's B backs out one level; so would Esc, were it ever passed on to the game.
	UserInputService.InputBegan:Connect(function(input: InputObject)
		local code = input.KeyCode
		if code == Enum.KeyCode.ButtonB or code == Enum.KeyCode.Escape then
			if UserInputService:GetFocusedTextBox() then
				return
			end
			Hud.back()
		end
	end)
	GuiService.MenuOpened:Connect(Hud.closeAll)
end

function Hud.start(given: Hooks)
	hooks = given
	-- which image sheets the HUD draws from, before anything is built that asks for one
	chooseSheets()
	gui = Instance.new("ScreenGui")
	gui.Name = "Hud"
	gui.ResetOnSpawn = false
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	-- Roblox's Text Size setting would draw every word here bigger than its box (TextHold).
	TextHold.watch(gui)
	holder = Theme.frame(gui, "Safe", UDim2.fromScale(1, 1))
	Haptics.mount(gui)

	Press.start()
	Popups.start()
	-- a menu button opens its window or, if it's the one open, closes it; "show me" (a card's open, cash's +, an empty
	-- slot) only ever opens one
	Rail.open = function(name: string, from: GuiObject)
		Windows.toggle(name, from)
	end
	Rail.show = function(name: string, from: GuiObject)
		Windows.open(name, from)
	end
	Hotbar.openBackpack = function(from: GuiObject)
		Windows.open("bag", from)
	end
	-- presses on the parts lit over the dimmed screen are theirs, not a tap outside the window
	Windows.raised = function(point: Vector2): boolean
		for _, name in { "Hotbar", "Backpack", "Cash" } do
			local a, b = box(name)
			if a and b and point.X >= a.X and point.X <= b.X and point.Y >= a.Y and point.Y <= b.Y then
				return true
			end
		end
		return false
	end
	DepthMeter.track = function(name: string?, where: (() -> Vector3?)?)
		if name and where then
			tracking = { name = name, where = where }
			Compass.track(name, where)
		else
			trackQuest(nil)
		end
	end
	Quests.track = trackQuest
	Panes.setReduceMotion = function(on: boolean)
		reduce = on
		task.defer(fit)
	end
	-- Roblox's own Reduce Motion setting (in its menu and the app's) starts the HUD's on: a player who asked Roblox
	-- for less motion gets it here too, and can still change it in Settings.
	pcall(function()
		if GuiService.ReducedMotionEnabled then
			reduce = true
			Panes.reduceMotion = true
		end
	end)
	Panes.setHudSize = function(k: number)
		hudK = k
		fit()
	end
	-- the HUD images setting (the player's attribute, which the Settings row sets) or the place's switch changing: the
	-- set is chosen again, and the HUD built again where what it draws from changed (once whatever changed it is done)
	local function resheet()
		if chooseSheets() then
			task.defer(fit)
		end
	end
	Players.LocalPlayer:GetAttributeChangedSignal("HudSheets"):Connect(resheet)
	workspace:GetAttributeChangedSignal("HudSmallSheets"):Connect(resheet)
	-- the HUD's idle motion stops and starts with the quality level (and with reduce motion, as the HUD is built again)
	Quality.onChange(function()
		Hud.quality()
	end)
	Panes.register()
	-- the alert line hangs over an open window's top edge, where what it says about the window is seen; Roblox's chat
	-- steps aside from an open window it would cover (RobloxUi.clearFor) and comes back as it closes
	Windows.changed(function(open: string?)
		Alerts.lift(if open then math.max(4, Windows.top() - Theme.fs(13) * 0.55 - 5.5) else nil)
		if open and root then
			local L = HudConfig.L
			local size = L.WINDOW_SIZE
			local corner = Vector2.new((root.Size.X.Offset - size.X) / 2, Windows.top())
			local a = root.AbsolutePosition + corner * total
			RobloxUi.clearFor(a, a + size * total)
		else
			RobloxUi.clearFor(nil, nil)
		end
	end)
	StandIn.changed(function()
		if Windows.current() then
			Windows.refresh()
		end
	end)

	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	fit()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(fit)
	workspace:GetAttributeChangedSignal("HudDevice"):Connect(fit)
	keys()

	local valueClock, meterClock = 0, 0
	local lastHeading = 0
	local studio = RunService:IsStudio()
	Probe.connect(RunService.RenderStepped, "Hud", function(dt: number)
		-- Studio only: Workspace's HudTimeScale slows the HUD's motion down, for screenshots of it on the way
		if studio then
			local slow = workspace:GetAttribute("HudTimeScale")
			if type(slow) == "number" and slow > 0 then
				dt *= slow
			end
		end
		local camera = workspace.CurrentCamera
		local part = hooks.shark()
		local look = if camera then camera.CFrame.LookVector else Vector3.zAxis
		local heading = math.deg(math.atan2(look.X, -look.Z))
		local turn = ((heading - lastHeading + 540) % 360) - 180
		lastHeading = heading
		local steer = math.clamp(turn / math.max(dt, 1e-3) / 90, -1, 1)
		SizeRing.step(dt, steer, reduce)
		Bubbles.step(dt)
		Hotbar.step()
		Windows.step(dt)
		DepthMeter.step(dt)
		stepChat(dt)
		valueClock += dt
		meterClock += dt
		if valueClock >= 1 / HudConfig.VALUE_HZ then
			valueClock = 0
			stepBoost()
			stepShiftLock()
			aimChat()
			-- starting a boost sloshes the ring's water, as the mockup's
			local _, boosting = hooks.boost()
			if boosting and not wasBoosting then
				SizeRing.slosh(2)
			end
			wasBoosting = boosting
			local model = part and part.Parent
			if part and model then
				local growth = model:GetAttribute("Growth")
				local class = model:GetAttribute("EatClass")
				local base = model:GetAttribute("BaseClass")
				local species = model:GetAttribute("Species")
				SizeRing.set(
					if type(growth) == "number" then growth else 0,
					if type(class) == "number" then class else 1,
					if type(base) == "number" then base else 1,
					if type(species) == "string" then species else "shark",
					#EatConfig.TIERS
				)
				local depth = DepthMeter.depthOf(part.Position)
				Compass.setDepth(depth, if depth < 0 then "" else DepthMeter.biomeAt(depth).name)
				if depth > 0 then
					StandIn.depth(depth)
				end
			end
		end
		if meterClock >= 1 / HudConfig.METER_HZ then
			meterClock = 0
			DepthMeter.update()
		end
	end)
end

-- Your shark ate something: progress and the Field Guide (STAND-IN quests, real eats). A species new to the Guide is
-- marked new there, with no alert (the user, 2026-11-13: "No more unnecessary subtitles or 'quip' text ever. I notice
-- it when im eating fish").
function Hud.ate(species: string?)
	SizeRing.slosh(3.5)
	SizeRing.bounce()
	StandIn.ate(species)
end

-- Studio only, for playtests (DevPanel): stand-in players on the depth meter and the board, and a player's card.
function Hud.ghosts(n: number)
	DepthMeter.ghosts(n)
end

function Hud.playerCard(userId: number?)
	DepthMeter.card(userId)
end

-- A message for the alert line (EatEffects' toasts come here).
function Hud.say(text: string, kind: Alerts.Kind?)
	Alerts.show(text, kind)
end

function Hud.fishNearby(count: () -> number)
	Hotbar.fishNearby = count
end

local PARTS = {
	"Menu",
	"Backpack",
	"Quests",
	"DepthMeter",
	"Compass",
	"Hotbar",
	"Boost",
	"ShiftLock",
	"Settings",
	"Cash",
	"Alert",
}

-- The player board's box, while it shows (it reaches left of the depth meter's).
local function boardBox(): (Vector2?, Vector2?)
	local panel = DepthMeter.board()
	if not panel then
		return nil, nil
	end
	return panel.AbsolutePosition, panel.AbsolutePosition + panel.AbsoluteSize
end

-- Whether a touch at `point` (AbsolutePosition pixels) lands on the HUD: on one of its parts, or anywhere while a
-- window is open (its scrim takes the tap). The joystick and the camera leave those touches to the HUD, as the
-- mockup's sea takes only touches on itself.
function Hud.covers(point: Vector2): boolean
	if not root then
		return false
	end
	if Windows.current() then
		return true
	end
	for _, name in PARTS do
		local a, b = box(name)
		if a and b and point.X >= a.X and point.X <= b.X and point.Y >= a.Y and point.Y <= b.Y then
			return true
		end
	end
	local a, b = boardBox()
	return a ~= nil and b ~= nil and point.X >= a.X and point.X <= b.X and point.Y >= a.Y and point.Y <= b.Y
end

-- The open water between the HUD's parts, in AbsolutePosition pixels: right of the quest list and Roblox's chat
-- while it's open, left of the depth meter or the player board, under the top row, the big buttons, the depth and the
-- alert line, above the hotbar, the Backpack, boost and shift lock, 8 mockup pixels in. Other UI (Studio's dev panels) goes here, so it never covers the HUD.
-- Where the admin panel goes (the user, 2026-11-14: "Move the admin menu to the top bar"), in screen pixels as
-- AbsolutePosition has them: its fold button's right middle, on the top row left of cash; the open panel's top right,
-- under the big buttons and the depth under them, left of the depth meter (or the player board, open); and how wide the
-- panel may be, as far as the quest list.
-- With `folded`, only the button's place is worked out (the panel isn't showing): the rest are zero.
function Hud.adminSpot(folded: boolean?): (Vector2, Vector2, number)
	if not root or total <= 0 then
		return Vector2.zero, Vector2.zero, 0
	end
	local gap = 8 * total
	local origin, size = root.AbsolutePosition, root.AbsoluteSize
	local cash = root:FindFirstChild("Cash") :: GuiObject?
	local toggle = if cash
		then Vector2.new(cash.AbsolutePosition.X - gap, cash.AbsolutePosition.Y + cash.AbsoluteSize.Y / 2)
		else Vector2.new(origin.X + size.X - gap, origin.Y + topRow * total)
	if folded then
		return toggle, Vector2.zero, 0
	end
	local meter = root:FindFirstChild("DepthMeter") :: GuiObject?
	local right = if meter and meter.Visible then meter.AbsolutePosition.X - gap else origin.X + size.X - gap
	local board = Leaderboard.panel()
	if board and board.Visible and board.AbsoluteSize.X > 0 then
		right = math.min(right, board.AbsolutePosition.X - gap)
	end
	local quests = root:FindFirstChild("Quests") :: GuiObject?
	local left = if quests and quests.Visible
		then quests.AbsolutePosition.X + quests.AbsoluteSize.X + gap
		else origin.X + gap
	return toggle, Vector2.new(right, origin.Y + (menuBottom + 8) * total), math.max(0, right - left)
end

function Hud.area(): (Vector2, Vector2)
	-- Kept for AREA_KEEP seconds: the prey marker's arrow, the admin panel and the spawner each ask, and working it out
	-- reads ten of the HUD's parts' boxes back from the engine (and asked Roblox about chat again, until 2026-11-21).
	-- The player board on its way moves its edge, so nothing is kept while it does.
	local now = os.clock()
	if now - areaAt < HudConfig.AREA_KEEP and not Leaderboard.moved() then
		return areaCorner, areaSize
	end
	areaAt = now
	local screen = gui and gui.AbsoluteSize or Vector2.new(800, 400)
	local left, top, right, bottom = 0, 0, screen.X, screen.Y
	do
		local _, b = box("Quests")
		if b then
			left = math.max(left, b.X)
		end
	end
	-- chat's box as aimChat last found it: asking Roblox again is the dear part
	local chat = chatB
	if chat then
		left = math.max(left, chat.X)
	end
	for _, name in { "Menu", "Compass", "Settings", "Cash" } do
		local _, b = box(name)
		if b then
			top = math.max(top, b.Y)
		end
	end
	local alert = root and root:FindFirstChild("Alert")
	if alert and alert:IsA("GuiObject") then
		-- the alert line has no size while it's quiet; leave room for one
		top = math.max(top, alert.AbsolutePosition.Y + 30 * total)
	end
	local meter = box("DepthMeter")
	if meter then
		right = math.min(right, meter.X)
	end
	local board = boardBox()
	if board then
		right = math.min(right, board.X)
	end
	for _, name in { "Hotbar", "Boost", "Backpack", "ShiftLock" } do
		local a = box(name)
		if a then
			bottom = math.min(bottom, a.Y)
		end
	end
	local m = 8 * total
	areaCorner = Vector2.new(left + m, top + m)
	areaSize = Vector2.new(math.max(0, right - left - 2 * m), math.max(0, bottom - top - 2 * m))
	return areaCorner, areaSize
end

return Hud
