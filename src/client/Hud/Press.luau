--!strict
-- Spec: wiki/systems/ui.md (Every input answers, Motion)
-- How every HUD element answers input. A mouse hover lifts it and, after a moment, names it in a tooltip. A press
-- shrinks it at once on touch-down and acts on release; sliding the finger more than SLOP away lets it go. Holding
-- it does its hold action, as does a right-click: a button with a fill bar fills it as the hold goes, and others show
-- nothing but the press and the hold's rising sound (the ring of studs that filled round them went at the user's
-- word, 2026-11-12: "i dislike that indicator it feels unnatural"). A drag lifts a copy of its icon that drops onto
-- drop targets and springs home otherwise.

local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Haptics = require(script.Parent.Haptics)
local HudConfig = require(script.Parent.HudConfig)
local TextHold = require(script.Parent.TextHold)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))

local Press = {}

export type Handlers = {
	tap: (() -> ())?,
	hold: (() -> ())?,
	holdTime: number?,
	fill: GuiObject?, -- hold to confirm: this bar fills across as the hold goes
	tip: (() -> string)?,
	down: (() -> ())?, -- a button held for as long as it's pressed (Boost)
	up: (() -> ())?,
	drag: (() -> (any, string?))?, -- the payload and its icon, or nil to refuse
	dragMouseOnly: boolean?, -- touch scrolls instead (items in a scrolling list)
	noRightClick: boolean?,
	scale: GuiObject?, -- what grows and shrinks, if not the element itself
	quiet: boolean?, -- its own sound (a switch's tick) replaces the press and tap clicks
	-- The press reaches this far past the element, in layout pixels across and down: a small target (a window's tab or
	-- its X, a card's buttons) gets a thumb-sized one without looking bigger. An invisible button over it takes them.
	pad: Vector2?,
	hover: ((boolean) -> ())?, -- a mouse came over it (true) or left (false), for an element's own hover look
}

type Pressing = {
	gui: GuiObject,
	h: Handlers,
	input: InputObject,
	start: Vector2,
	t0: number,
	held: boolean,
	slid: boolean,
	outside: boolean,
	dragging: boolean,
	payload: any,
	ghost: ImageLabel?,
	grab: Vector2,
	filling: boolean, -- its hold fill has started (and its sound)
	scrolls: boolean, -- it's in a scrolling list: a slide is the list scrolling, not a press that wanders
}

type Target = { gui: GuiObject, accept: (any) -> boolean, hover: ((boolean) -> ())? }

local root: Frame
local scale = 1
local bound: { [GuiObject]: Handlers } = {}
local targets: { Target } = {}
local pressing: Pressing? = nil
local hovered: GuiObject? = nil
local hoverToken = 0
local tip: TextLabel? = nil -- the tooltip's words and its box, once one has shown (tipOf)
local tipBox: Frame? = nil
local overTarget: Target? = nil
local dimmed: { [GuiObject]: ImageLabel } = {} -- a dragged element's art, faint while its copy is out
-- Where each finger came down (UserInputService.TouchStarted), so a press starts only under a finger that came down on
-- the element. Roblox sends an element InputBegan for a finger already down that slides onto it too, so a thumb
-- steering the joystick or turning the camera pressed whatever it crossed (the user, 2026-11-14: "my thumb
-- accidentally dragging onto an item slot while im trying to move makes me press it"). Weak: a touch's object goes
-- with it.
local touchedAt: { [InputObject]: Vector2 } = setmetatable({}, { __mode = "k" }) :: any

local function local2(v: Vector2): Vector2
	return (v - root.AbsolutePosition) / scale
end

local function pressScale(gui: GuiObject): UIScale
	local target = (bound[gui] and bound[gui].scale) or gui
	local s = target:FindFirstChild("PressScale")
	if s and s:IsA("UIScale") then
		return s
	end
	local n = Instance.new("UIScale")
	n.Name = "PressScale"
	-- The text under it is held at the scale it rests at (TextHold.REST), 1 unless something lifts it (a hover, a bump:
	-- TextHold.ride), so a press fits no text at all: until 2026-11-21 every frame of the 0.36 s of every tap fitted
	-- every text object under what was pressed again.
	n:SetAttribute(TextHold.REST, 1)
	n.Parent = target
	return n
end

local function scaleTo(gui: GuiObject, to: number, fast: boolean)
	local info = if fast
		then TweenInfo.new(HudConfig.PRESS_IN_TIME, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		else TweenInfo.new(HudConfig.PRESS_OUT_TIME, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	local s = pressScale(gui)
	local tween = TweenService:Create(s, info, { Scale = to })
	TextHold.ride(s, to, tween)
	tween:Play()
end

-- How far a press and a hover scale an element: the same few pixels for every size (PRESS_IN, HOVER_OUT), so a slot
-- dips to PRESS_SCALE while a quest row or a window's row barely gives, as a big thing pushed in by a finger does.
local function sizeOf(gui: GuiObject): number
	local target = (bound[gui] and bound[gui].scale) or gui
	local s = target.AbsoluteSize / math.max(scale, 1e-3)
	return math.max(s.X, s.Y, 1)
end

local function pressedScale(gui: GuiObject): number
	return math.clamp(1 - HudConfig.PRESS_IN / sizeOf(gui), HudConfig.PRESS_SCALE, HudConfig.PRESS_LEAST)
end

local function hoverScale(gui: GuiObject): number
	return math.clamp(1 + HudConfig.HOVER_OUT / sizeOf(gui), HudConfig.HOVER_LEAST, HudConfig.HOVER_SCALE)
end

local function isTouch(): boolean
	return UserInputService:GetLastInputType() == Enum.UserInputType.Touch
end

local function rectHas(gui: GuiObject, p: Vector2, margin: number): boolean
	local a, s = gui.AbsolutePosition, gui.AbsoluteSize
	return p.X >= a.X - margin and p.X <= a.X + s.X + margin and p.Y >= a.Y - margin and p.Y <= a.Y + s.Y + margin
end

-- How far a hold-to-confirm button's fill has gone, 0 to 1: Theme.holdFill's gradient step, or a bar's width.
local function setFill(fill: GuiObject, share: number)
	local step = fill:FindFirstChild("Step")
	if step and step:IsA("UIGradient") then
		step.Offset = Vector2.new(math.clamp(share, 0, 1) - 0.5, 0)
		fill.Visible = share > 0
	else
		fill.Size = UDim2.fromScale(share, 1)
	end
end

-- A tap on a hold-to-confirm button: its fill starts and drains, and it shakes, so it shows what holding does.
function Press.holdHint(gui: GuiObject, fill: GuiObject)
	Sfx.play("ui.refuse")
	Press.shake(gui)
	if Theme.reduce then
		return
	end
	local t = Instance.new("NumberValue")
	t.Changed:Connect(function(v: number)
		-- up to a third and back down, over HINT_TIME
		setFill(fill, 0.33 * math.sin(math.pi * v))
	end)
	local tween = TweenService:Create(t, TweenInfo.new(HudConfig.HINT_TIME, Enum.EasingStyle.Linear), { Value = 1 })
	tween.Completed:Connect(function()
		setFill(fill, 0)
		t:Destroy()
	end)
	tween:Play()
end

-- Tooltips -------------------------------------------------------------------------------------------------------

-- The tooltip fades in as one: its words, their outline and the shadow under them follow this, 0 to 1.
local tipShown = Instance.new("NumberValue")
local tipParts: { TextLabel } = {}
local function fadeTip(v: number)
	for _, t in tipParts do
		if t.Parent then
			t.TextTransparency = 1 - v
			local line = t:FindFirstChildOfClass("UIStroke")
			if line then
				line.Transparency = 1 - v
			end
		end
	end
end
tipShown.Changed:Connect(fadeTip)

function Press.hideTip()
	hoverToken += 1
	if tipBox then
		tipBox.Visible = false
	end
end

-- The tooltip, built the first time one shows: the mockup's .tip, 11.5 px, but with no chip behind it (the user,
-- 2026-11-07: it "doesnt need a background"): the words outlined and with their shadow under them, as the rail's
-- names, so they read over the sea. Only a mouse at rest shows one, so a phone never builds it (it was built with
-- the HUD, 7 instances, until 2026-11-21).
local function tipOf(): (Frame, TextLabel)
	local box, words = tipBox, tip
	if box and words then
		return box, words
	end
	local made = Theme.frame(root, "Tooltip", UDim2.fromOffset(0, 24))
	made.ZIndex = 90
	made.Visible = false
	local label = Theme.text(made, "Text", "", 11.5, false, nil, 1.5, 1.5)
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.Size = UDim2.fromScale(1, 1)
	label.ZIndex = 91
	tipParts = { label }
	local face = label:FindFirstChild("Face")
	if face and face:IsA("TextLabel") then
		face.ZIndex = 92
		table.insert(tipParts, face)
	end
	-- as faint as the last one was left, so it fades in from there
	fadeTip(tipShown.Value)
	tipBox, tip = made, label
	return made, label
end

local function showTip(gui: GuiObject, text: string)
	local tipBox, tip = tipOf()
	tip.Text = text
	tipBox.Visible = true
	local a = local2(gui.AbsolutePosition)
	local s = gui.AbsoluteSize / scale
	local w = tip.TextBounds.X / scale + 18
	local h = Theme.fs(11.5) + 11
	local x = math.clamp(a.X + s.X / 2 - w / 2, 4, root.AbsoluteSize.X / scale - w - 4)
	local y = a.Y - h - 6
	local below = y < 4
	if below then
		y = a.Y + s.Y + 6
	end
	tipBox.Size = UDim2.fromOffset(w, h)
	-- it comes in from a few pixels nearer what it names, as it fades in (TIP_IN): not with reduce motion
	if Theme.reduce then
		tipBox.Position = UDim2.fromOffset(x, y)
		tipShown.Value = 1
		return
	end
	tipBox.Position = UDim2.fromOffset(x, y + (if below then -4 else 4))
	tipShown.Value = 0
	local info = TweenInfo.new(HudConfig.TIP_IN, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(tipBox, info, { Position = UDim2.fromOffset(x, y) }):Play()
	TweenService:Create(tipShown, info, { Value = 1 }):Play()
end

-- Pressing -------------------------------------------------------------------------------------------------------

local function endPress(p: Pressing, release: boolean)
	pressing = nil
	if p.h.fill then
		setFill(p.h.fill, 0)
	end
	scaleTo(p.gui, if hovered == p.gui then hoverScale(p.gui) else 1, false)
	if p.dragging then
		local art = dimmed[p.gui]
		if art then
			dimmed[p.gui] = nil
			TweenService:Create(art, TweenInfo.new(0.15), { ImageTransparency = 0 }):Play()
		end
	end
	if p.h.up then
		p.h.up()
	end
	if p.dragging then
		local ghost = p.ghost
		local accepted = false
		if overTarget then
			if overTarget.hover then
				overTarget.hover(false)
			end
			accepted = overTarget.accept(p.payload)
			overTarget = nil
		end
		Sfx.play(if accepted then "ui.drop" else "ui.swish")
		if accepted then
			Haptics.click()
		end
		if ghost then
			if accepted then
				ghost:Destroy()
			else
				local home = local2(p.gui.AbsolutePosition) + p.gui.AbsoluteSize / scale / 2
				local tween = TweenService:Create(
					ghost,
					TweenInfo.new(0.38, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
					{ Position = UDim2.fromOffset(home.X, home.Y) }
				)
				tween.Completed:Connect(function()
					ghost:Destroy()
				end)
				tween:Play()
			end
		end
		p.gui.Visible = true
		return
	end
	if release and not p.held and not p.outside and p.h.tap then
		if not p.h.quiet then
			Sfx.play("ui.tap")
		end
		p.h.tap()
	end
end

local function begin(gui: GuiObject, h: Handlers, input: InputObject)
	if pressing then
		return
	end
	Press.hideTip()
	local p: Pressing = {
		gui = gui,
		h = h,
		input = input,
		start = Vector2.new(input.Position.X, input.Position.Y),
		t0 = os.clock(),
		held = false,
		slid = false,
		outside = false,
		dragging = false,
		payload = nil,
		ghost = nil,
		grab = Vector2.zero,
		filling = false,
		scrolls = false,
	}
	-- a finger on a list that scrolls, under the HUD's root (a mouse doesn't drag a list: it scrolls with the wheel)
	local at: Instance? = if input.UserInputType == Enum.UserInputType.Touch then gui.Parent else nil
	while at and at ~= root do
		if at:IsA("ScrollingFrame") then
			p.scrolls = true
			break
		end
		at = at.Parent
	end
	pressing = p
	scaleTo(gui, pressedScale(gui), true)
	if not h.quiet then
		Sfx.play("ui.press")
	end
	if h.down then
		h.down()
	end
end

local function startDrag(p: Pressing, at: Vector2)
	local payload, icon = (p.h.drag :: () -> (any, string?))()
	if payload == nil then
		p.slid = true
		return
	end
	p.dragging = true
	p.payload = payload
	Sfx.play("ui.lift")
	Haptics.click()
	-- what it was lifted from shows faintly while its copy is out (the mockup's .is-dragged)
	local art = p.gui:FindFirstChild("Icon")
	if art and art:IsA("ImageLabel") then
		dimmed[p.gui] = art
		TweenService:Create(art, TweenInfo.new(0.12), { ImageTransparency = 0.65 }):Play()
	end
	local g = Theme.icon(root, "DragGhost", icon, UDim2.fromOffset(52, 52))
	g.Visible = true
	g.AnchorPoint = Vector2.new(0.5, 0.5)
	g.ZIndex = 100
	local centre = local2(p.gui.AbsolutePosition) + p.gui.AbsoluteSize / scale / 2
	p.grab = local2(at) - centre
	p.ghost = g
	local s = Instance.new("UIScale")
	s.Scale = 0.6
	-- no words under it, so TextHold isn't asked to fit any on each frame it grows
	s:SetAttribute(TextHold.REST, 1.08)
	s.Parent = g
	TweenService:Create(s, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.08 })
		:Play()
end

local function move(p: Pressing, at: Vector2)
	local dist = (at - p.start).Magnitude
	if p.dragging then
		local q = local2(at) - p.grab
		local ghost = p.ghost :: ImageLabel
		ghost.Position = UDim2.fromOffset(q.X, q.Y)
		local found: Target? = nil
		for _, t in targets do
			if t.gui.Visible and rectHas(t.gui, at, 0) then
				found = t
				break
			end
		end
		if found ~= overTarget then
			if overTarget and overTarget.hover then
				overTarget.hover(false)
			end
			if found and found.hover then
				found.hover(true)
			end
			if found then
				Sfx.play("ui.over")
			end
			overTarget = found
		end
		return
	end
	if p.held or dist <= HudConfig.HYSTERESIS * scale then
		return
	end
	local mouse = p.input.UserInputType == Enum.UserInputType.MouseButton1
	if p.h.drag and not p.slid and (mouse or not p.h.dragMouseOnly) then
		startDrag(p, at)
		return
	end
	if not p.slid then
		p.slid = true
		if p.h.fill then
			setFill(p.h.fill, 0)
		end
		-- a finger sliding on a scrolling list is scrolling it: the press is let go, as a phone's lists do, or picking
		-- a row would come with every scroll that started on one
		if p.scrolls then
			p.outside = true
			scaleTo(p.gui, 1, true)
			return
		end
	end
	if p.scrolls then
		return
	end
	local inside = rectHas(p.gui, at, HudConfig.SLOP * scale)
	if inside == p.outside then
		p.outside = not inside
		scaleTo(p.gui, if inside then pressedScale(p.gui) else 1, true)
	end
end

local function tick()
	local p = pressing
	if not p or p.held or p.slid or p.dragging or not p.h.hold then
		return
	end
	local total = p.h.holdTime or HudConfig.HOLD_TIME
	local t = os.clock() - p.t0
	if t < HudConfig.HOLD_SHOW then
		return
	end
	local share = math.clamp((t - HudConfig.HOLD_SHOW) / (total - HudConfig.HOLD_SHOW), 0, 1)
	if not p.filling then
		-- a soft rising fill, stretched to the hold: the rub is 0.4 s, slowed for longer holds but not under 0.7 speed
		p.filling = true
		local speed = math.clamp(0.4 / math.max(total - HudConfig.HOLD_SHOW, 0.05), 0.7, 1.3)
		Sfx.play("ui.hold", nil, nil, nil, 12 * math.log(speed, 2))
	end
	if p.h.fill then
		setFill(p.h.fill, share)
	end
	if t >= total then
		p.held = true
		if p.h.fill then
			setFill(p.h.fill, 0)
		end
		scaleTo(p.gui, 1, false)
		Sfx.play("ui.hold_done")
		Haptics.click();
		(p.h.hold :: () -> ())()
	end
end

-- Binding --------------------------------------------------------------------------------------------------------

-- An invisible button: it takes the presses that land on it (Roblox gives a press to the first button or text box
-- under the pointer; the frames over it see the press too but don't block it).
local function catcher(parent: Instance, name: string): ImageButton
	local b = Instance.new("ImageButton")
	b.Name = name
	b.Image = ""
	b.AutoButtonColor = false
	b.BackgroundTransparency = 1
	b.BorderSizePixel = 0
	b.Selectable = false
	b.Size = UDim2.fromScale(1, 1)
	b.Parent = parent
	return b
end

function Press.bind(gui: GuiObject, h: Handlers)
	bound[gui] = h
	gui.Active = true
	-- what hears the pointer: the element, or with `pad` an invisible button over it reaching past its edges
	local hears: GuiObject = gui
	if h.pad then
		local pad = h.pad
		local hit = catcher(gui, "Hit")
		hit.Size = UDim2.new(1, 2 * pad.X, 1, 2 * pad.Y)
		hit.Position = UDim2.fromOffset(-pad.X, -pad.Y)
		hit.ZIndex = 20
		hears = hit
	end
	hears.InputBegan:Connect(function(input: InputObject)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.Touch then
			-- a finger that came down somewhere else and slid here isn't a press (where it came down isn't known yet
			-- when Roblox tells the element first: then it came down here)
			local at = touchedAt[input]
			if at and not rectHas(hears, at, 2) then
				return
			end
		end
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch then
			begin(gui, h, input)
		elseif kind == Enum.UserInputType.MouseButton2 and h.hold and not h.noRightClick then
			Press.hideTip()
			Sfx.play("ui.hold_done")
			h.hold()
		end
	end)
	hears.MouseEnter:Connect(function()
		if isTouch() then
			return
		end
		hovered = gui
		if not pressing then
			scaleTo(gui, hoverScale(gui), false)
			Sfx.play("ui.hover")
		end
		if h.hover then
			h.hover(true)
		end
		hoverToken += 1
		local token = hoverToken
		if h.tip then
			task.delay(HudConfig.TIP_DELAY, function()
				if token == hoverToken and hovered == gui and not pressing and gui.Visible and gui.Parent then
					showTip(gui, (h.tip :: () -> string)())
				end
			end)
		end
	end)
	hears.MouseLeave:Connect(function()
		if hovered == gui then
			hovered = nil
			Press.hideTip()
			if not pressing or (pressing :: Pressing).gui ~= gui then
				scaleTo(gui, 1, false)
			end
			if h.hover then
				h.hover(false)
			end
		end
	end)
	gui.Destroying:Connect(function()
		bound[gui] = nil
		dimmed[gui] = nil
		-- what the pointer was over went (a window's contents as it closes, or a row refilled): so does its tooltip
		if hovered == gui then
			hovered = nil
			Press.hideTip()
		end
	end)
end

-- A panel that keeps the presses that land on it (a window, a card, the hotbar over a window's dimmed backdrop):
-- without it a press on the panel's frames would also reach a button under the panel, the backdrop that closes the
-- window. The catcher lies under the panel's own contents, which still hear the press.
function Press.sink(panel: GuiObject): ImageButton
	local b = catcher(panel, "Sink")
	b.ZIndex = 0
	return b
end

-- A refusal's shake (the mockup's .shake: 5 px left, right, 3 left, 2 right, home, over SHAKE_TIME): side to side, or
-- for something a list or grid holds in place, which owns its Position, a rock of a few degrees. Not with reduce
-- motion: the refusal's sound and its words on the alert line still say it.
local SHAKE = { 0, -5, 5, -3, 2, 0 }
local shaking: { [GuiObject]: boolean } = {}
function Press.shake(gui: GuiObject)
	Haptics.refuse()
	if Theme.reduce or shaking[gui] or not gui.Parent then
		return
	end
	local parent = gui.Parent :: Instance
	local laid = parent:FindFirstChildWhichIsA("UIGridStyleLayout") ~= nil
	shaking[gui] = true
	local base, turn = gui.Position, gui.Rotation
	local written = base
	local t = Instance.new("NumberValue")
	t.Changed:Connect(function(v: number)
		local at = v * (#SHAKE - 1)
		local i = math.min(math.floor(at), #SHAKE - 2)
		local x = SHAKE[i + 1] + (SHAKE[i + 2] - SHAKE[i + 1]) * (at - i)
		if laid then
			gui.Rotation = turn + x * 0.7
		else
			if gui.Position ~= written then
				base = gui.Position -- moved meanwhile: shake about where it is now
			end
			written = base + UDim2.fromOffset(x, 0)
			gui.Position = written
		end
	end)
	local tween = TweenService:Create(t, TweenInfo.new(HudConfig.SHAKE_TIME, Enum.EasingStyle.Linear), { Value = 1 })
	tween.Completed:Connect(function()
		if laid then
			gui.Rotation = turn
		elseif gui.Position == written then
			gui.Position = base
		end
		shaking[gui] = nil
		t:Destroy()
	end)
	tween:Play()
end

-- A grow and settle, for a number that changed (the cash count) or something that arrived (an item dropped into a
-- slot): to `peak` and back with a little overshoot (the mockup's bump and popIn).
function Press.bump(gui: GuiObject, peak: number?)
	if Theme.reduce then
		return
	end
	local s = pressScale(gui)
	local top = peak or 1.12
	-- its words grow with it: held at the bump's peak while it settles, then at rest again (TextHold.ride)
	if top > 1 then
		local held = s:GetAttribute(TextHold.REST)
		TextHold.holdAt(s, if type(held) == "number" then math.max(top, held) else top)
	end
	s.Scale = top
	local settle =
		TweenService:Create(s, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
	TextHold.ride(s, 1, settle)
	settle:Play()
end

-- A place a dragged item can be dropped. `accept` returns whether it took it; `hover` lights it while over it.
function Press.target(gui: GuiObject, accept: (any) -> boolean, hover: ((boolean) -> ())?)
	table.insert(targets, { gui = gui, accept = accept, hover = hover })
	gui.Destroying:Connect(function()
		for i, t in targets do
			if t.gui == gui then
				table.remove(targets, i)
				break
			end
		end
	end)
end

-- A quick press and spring back, for a key that did what a tap does.
function Press.flash(gui: GuiObject)
	scaleTo(gui, pressedScale(gui), true)
	task.delay(0.09, function()
		scaleTo(gui, 1, false)
	end)
end

function Press.setScale(s: number)
	scale = s
end

-- The UIScale a press, hover or bump moves on an element (made the first time it's asked for).
function Press.scaleOf(gui: GuiObject): UIScale
	return pressScale(gui)
end

-- Mounted again as the HUD is built: where the tooltip and a dragged item's copy go. The last HUD's tooltip went with
-- it; the next is built when one first shows (tipOf).
function Press.mount(hudRoot: Frame)
	root = hudRoot
	pressing = nil
	hovered = nil
	tipBox, tip = nil, nil
	tipParts = {}
end

-- Listens for input, once.
function Press.start()
	UserInputService.TouchStarted:Connect(function(touch: InputObject)
		touchedAt[touch] = Vector2.new(touch.Position.X, touch.Position.Y)
	end)
	UserInputService.TouchEnded:Connect(function(touch: InputObject)
		touchedAt[touch] = nil
	end)
	UserInputService.InputChanged:Connect(function(input: InputObject)
		local p = pressing
		if not p then
			return
		end
		local kind = input.UserInputType
		if
			(kind == Enum.UserInputType.MouseMovement and p.input.UserInputType == Enum.UserInputType.MouseButton1)
			or input == p.input
		then
			move(p, Vector2.new(input.Position.X, input.Position.Y))
		end
	end)
	UserInputService.InputEnded:Connect(function(input: InputObject)
		local p = pressing
		if p and (input == p.input or input.UserInputType == p.input.UserInputType) then
			endPress(p, input.UserInputState == Enum.UserInputState.End)
		end
	end)
	Probe.connect(RunService.RenderStepped, "Hud", tick)
end

return Press
