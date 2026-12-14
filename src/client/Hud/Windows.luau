--!strict
-- Spec: wiki/systems/ui.md (Windows, Motion; What closes what)
-- One window at a time over a dimmed screen, the hotbar and cash staying lit above it. A window grows out of the
-- button that opened it from nothing and shrinks back into it to nothing, on a spring that turns round if it's
-- interrupted. (The mockup scales it from 0.12 while fading it in; a window here can't fade as one piece, so it
-- scales all the way: from 0.12 it showed as a small window that then vanished.) Its top edge can
-- be pulled down: it follows the finger one to one, resists being pushed up, and on release goes where its speed
-- would carry it, thrown away past FLING_SHARE of its height, else springing back. The panes inside are in Panes.
--
-- What closes it: its X, a tap on the dimmed screen round it, a pull, its key or button again, and the HUD's back
-- (Esc, a gamepad's B, Roblox's menu opening: Hud.back). Nothing inside it closes it: a press that lands on the
-- window is the window's (Press.sink), so it never reaches the dimmed screen under it, which Roblox would otherwise
-- hand it to. A tap that only closed a card (Popups) doesn't close the window too. Opening it from somewhere that
-- means "show me" (an empty slot, cash's +, a card's "open") never closes it: only `toggle` does.
--
-- The window itself is built as one opens and destroyed once it has closed: with none open the HUD holds only the
-- dimmed screen (hidden) that goes behind one.

local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local HudConfig = require(script.Parent.HudConfig)
local Popups = require(script.Parent.Popups)
local Press = require(script.Parent.Press)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))
local Spring =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Ui"):WaitForChild("Spring"))

local Windows = {}

export type Pane = {
	title: string,
	icon: string,
	tabs: { string }?,
	build: (body: Frame, tab: string?) -> (),
	sub: (() -> string)?,
	-- what the window is (ui.md, Real things): "ocean", a deep-ocean menu with bubbles rising in it (the default), or
	-- "tablet", a minimal glass tablet (Settings)
	look: string?,
}

local root: Frame
local scrim: TextButton
local win: Frame
local grow: UIScale
local head: Frame
local titleLabel: TextLabel
local subLabel: TextLabel
local iconImage: ImageLabel
local tabRow: Frame
local body: Frame
local bodyAt = UDim2.new() -- the body's place; it rises into it when its contents change
local panes: { [string]: Pane } = {}
local current: string? = nil
-- Whether the window shows (open, or on its way shut): kept here, so a frame with no window asks the engine nothing.
local showing = false
-- Whether the window is there at all. Its frame, header and body are built as a window opens and destroyed once it
-- has closed (buildWindow), so with no window open the HUD holds only the dimmed screen that goes behind one: until
-- 2026-11-21 the empty window was built with the HUD and kept hidden, 47 instances for the whole session.
local built = false
local buildWindow: () -> ()
local from: GuiObject? = nil
local tab: string? = nil
local lastTab: { [string]: string } = {} -- each window opens on the tab it was left on, this session
local openness = Spring.new(0, 0.002)
local pull = Spring.new(0, 0.2)
local dragging = false
local flung = false
local onChange: (string?) -> () = function(_: string?) end
local scale = 1 -- the root's scale on the screen (Hud sets it)
local screen = Vector2.new(844, 390) -- the root's size, in its own pixels
local swipeStart: Vector2? = nil
local swipeBase = 0
local swipeHistory: { { number } } = {}
local swipeInput: InputObject? = nil
local scrimShade = 0.45 -- the dimmed screen's BackgroundTransparency, open
-- Under a glass tablet (Settings), which the HUD would show through, the screen is dimmed more.
local OCEAN_SHADE, TABLET_SHADE = 0.45, 0.22
local cardAtPress = false -- the press on the dimmed screen began with a card open, or on a part lit above it

function Windows.register(name: string, pane: Pane)
	panes[name] = pane
end

function Windows.current(): string?
	return current
end

function Windows.changed(f: (string?) -> ())
	onChange = f
end

-- Whether a point (AbsolutePosition pixels) is on one of the HUD's parts that stay lit over the dimmed screen (the
-- hotbar, the Backpack, cash: Hud sets it). A press there is theirs: the dimmed screen under them doesn't close the
-- window for it. (Their own layouts lay out every child, so they can't hold a catcher as the window does.)
Windows.raised = function(_point: Vector2): boolean
	return false
end

-- The open window's tab, if it has tabs.
function Windows.tab(): string?
	return if current then tab else nil
end

-- The open window's frame, for the HUD to place things round it (the alert line).
function Windows.frame(): Frame?
	return if current and win then win else nil
end

-- Where each scrolling list in the body was scrolled to, by its place in the body, so a refill (a purchase, a row
-- picked) leaves the list where the player had it.
local function scrolls(): { [string]: Vector2 }
	local out = {}
	for _, d in body:GetDescendants() do
		if d:IsA("ScrollingFrame") then
			out[d:GetFullName()] = d.CanvasPosition
		end
	end
	return out
end

local function rescroll(saved: { [string]: Vector2 })
	local function put()
		for _, d in body:GetDescendants() do
			if d:IsA("ScrollingFrame") then
				local at = saved[d:GetFullName()]
				if at and d.CanvasPosition ~= at then
					-- the canvas is sized as it's laid out: reading it lays it out, so the place isn't cut short
					local _ = d.AbsoluteCanvasSize
					d.CanvasPosition = at
				end
			end
		end
	end
	put()
	-- and once more after the layout has settled, in case the canvas was still growing
	task.defer(put)
end

-- The body rises a few pixels into its place as new contents come in (another window's, another tab's), the mockup's
-- swap. Not with reduce motion.
local function riseIn()
	if Theme.reduce then
		body.Position = bodyAt
		return
	end
	body.Position = bodyAt + UDim2.fromOffset(0, HudConfig.BODY_RISE)
	TweenService:Create(
		body,
		TweenInfo.new(HudConfig.BODY_RISE_TIME, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Position = bodyAt }
	):Play()
end

-- Fills the body for the open window's tab. `keep` keeps each list's scroll (a refill of the same tab).
local function fill(keep: boolean?)
	local saved = if keep then scrolls() else nil
	for _, c in body:GetChildren() do
		c:Destroy()
	end
	local pane = panes[current :: string]
	pane.build(body, tab)
	subLabel.Text = if pane.sub then pane.sub() else ""
	if saved then
		rescroll(saved)
	end
end

local function buildTabs(pane: Pane)
	for _, c in tabRow:GetChildren() do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	if not pane.tabs then
		return
	end
	for i, name in pane.tabs do
		local b = Theme.button(
			tabRow,
			name,
			name,
			if name == tab then "tabOn" else "tab",
			UDim2.fromOffset(#name * Theme.fs(6.6) + 22, Theme.fs(12) + 11)
		)
		b.LayoutOrder = i
		b.TextSize = 12
		Press.bind(b, {
			-- a pill 23 px tall: its press reaches to a thumb's size, filling the header's height
			pad = HudConfig.TAB_PAD,
			tap = function()
				if tab == name then
					return
				end
				tab = name
				if current then
					lastTab[current] = name
				end
				buildTabs(pane)
				fill()
				riseIn()
			end,
		})
	end
end

-- Refill the open window (after a purchase or a sale), keeping where its lists are scrolled.
function Windows.refresh()
	if current then
		fill(true)
	end
end

local basePosition = UDim2.new()
local drift = Vector2.zero -- from the window's pivot to the button it grows out of
local moved = false -- its place changed under it (a new fit to the screen): it's to be placed though nothing moves it

local function rootScale(): number
	return scale
end

function Windows.setScale(s: number)
	scale = s
end

-- Roblox's own buttons in its top bar, in the root's pixels: how far down they reach and how far across (none: no bar).
local barBottom, barRight = 0, 0
local BAR_GAP = 6

-- The window's top: WINDOW_TOP down, or, where the window would reach under Roblox's own buttons at the top left (a
-- phone's window does: the user, 2026-11-14, "Fix the overlap between the roblox ui and the menus"), BAR_GAP below
-- them.
local function topOf(left: number): number
	local top = HudConfig.L.WINDOW_TOP
	if barBottom > 0 and left < barRight + BAR_GAP and top < barBottom + BAR_GAP then
		top = barBottom + BAR_GAP
	end
	return top
end

-- Where the window sits for the screen and its pivot (AnchorPoint): centred across the root, its top topOf.
local function place()
	local size = HudConfig.L.WINDOW_SIZE
	local anchor = win.AnchorPoint
	local left = (screen.X - size.X) / 2
	local top = topOf(left)
	basePosition = UDim2.fromOffset(left + anchor.X * size.X, top + anchor.Y * size.Y)
end

-- The window's top, in the root's pixels (the alert line hangs over it).
function Windows.top(): number
	return topOf((screen.X - HudConfig.L.WINDOW_SIZE.X) / 2)
end

-- The root's size in its own pixels: the window stays centred on it, open or not (the HUD size changed under it); and
-- where Roblox's own buttons end, down and across, in the same pixels.
function Windows.fit(w: number, h: number, bottom: number?, right: number?)
	screen = Vector2.new(w, h)
	barBottom, barRight = bottom or 0, right or 0
	if showing then
		place()
		moved = true -- the next step puts it there, though its springs are at rest
	end
end

-- The window's pivot: the middle of the button it came from, in the window's own space, so it grows out of it.
local function pivotOn(gui: GuiObject?)
	local k = rootScale()
	local size = HudConfig.L.WINDOW_SIZE
	local left = (screen.X - size.X) / 2
	local top = topOf(left)
	-- the pivot is the window's point nearest the button (Roblox keeps an AnchorPoint inside 0 to 1); the window
	-- also moves from the button to its place as it grows, so it seems to come out of it
	local anchor = Vector2.new(0.5, 0.5)
	drift = Vector2.zero
	if gui and gui.Parent then
		local centre = (gui.AbsolutePosition + gui.AbsoluteSize / 2 - root.AbsolutePosition) / k
		local raw = Vector2.new((centre.X - left) / size.X, (centre.Y - top) / size.Y)
		anchor = Vector2.new(math.clamp(raw.X, 0, 1), math.clamp(raw.Y, 0, 1))
		drift = centre - Vector2.new(left + anchor.X * size.X, top + anchor.Y * size.Y)
	end
	win.AnchorPoint = anchor
	place()
	win.Position = basePosition
end

-- The window's size and place for where its springs are now.
local function apply()
	grow.Scale = math.max(0, openness.x)
	local y = pull.x -- screen pixels
	local away = 1 - math.clamp(openness.x, 0, 1)
	win.Position = basePosition + UDim2.fromOffset(drift.X * away, drift.Y * away + y / rootScale())
end

-- The dimmed screen fades in and out (SCRIM_TIME) rather than snapping; it takes no taps once its window is closing.
local function shade(on: boolean)
	scrim.Interactable = on
	if on then
		scrim.Visible = true
	end
	local goal = if on then scrimShade else 1
	if Theme.reduce then
		scrim.BackgroundTransparency = goal
		scrim.Visible = on
		return
	end
	local t = TweenService:Create(
		scrim,
		TweenInfo.new(HudConfig.SCRIM_TIME, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ BackgroundTransparency = goal }
	)
	if not on then
		t.Completed:Connect(function(state: Enum.PlaybackState)
			if state == Enum.PlaybackState.Completed and not current then
				scrim.Visible = false
			end
		end)
	end
	t:Play()
end

-- Opens a window from `button`, or shows it if it's already open, or swaps the open one for it. Never closes it
-- (`toggle` does). `instant` opens it with no motion (the HUD rebuilt).
function Windows.open(name: string, button: GuiObject?, instant: boolean?)
	Popups.hideCard()
	Press.hideTip()
	if current == name then
		return
	end
	if not built then
		buildWindow()
	end
	local pane = panes[name]
	local swap = current ~= nil
	current = name
	from = button
	tab = if pane.tabs then (lastTab[name] or pane.tabs[1]) else nil
	titleLabel.Text = pane.title
	Theme.setIcon(iconImage, pane.icon)
	buildTabs(pane)
	fill()
	win.Interactable = true
	win.Visible = true
	showing = true
	-- a deep ocean behind its contents, with real bubbles rising through it, or a glass tablet (ui.md, Real things)
	local tablet = pane.look == "tablet"
	Theme.tabletLook(win, tablet, true)
	scrimShade = if tablet then TABLET_SHADE else OCEAN_SHADE
	if swap and scrim.Visible then
		scrim.BackgroundTransparency = scrimShade
	end
	local alive = win:FindFirstChild("Alive")
	if tablet and alive then
		alive:Destroy()
	elseif not tablet and not alive then
		Theme.ocean(win)
	end
	if swap then
		riseIn()
	else
		-- drawn from its first frame at the size its spring is at, not the UIScale's own 1 until the next step: the
		-- first open of a window flashed it whole for a frame before it grew out of its button
		if openness.x < 0.05 then
			pivotOn(button)
		end
		flung = false
		if instant then
			Spring.set(openness, 1)
			Spring.set(pull, 0)
			scrim.Interactable = true
			scrim.Visible = true
			scrim.BackgroundTransparency = scrimShade
		else
			Spring.to(openness, 1, HudConfig.OPEN.response, HudConfig.OPEN.damping)
			Spring.to(pull, 0, HudConfig.BACK.response, HudConfig.BACK.damping)
			shade(true)
			-- its second note lands with the spring's peak; a swap and a rebuild's instant reopening stay silent
			Sfx.play("ui.open")
		end
		apply()
	end
	onChange(current)
end

-- The window's key or button: opens it, or closes it if it's the one open.
-- Opens a window on one of its tabs, or turns the open one to it, or (`toggle`) closes it if it's already open there:
-- the Field Guide is the backpack's last tab since 2026-11-14 (the user: "Move the guide into the backpack").
function Windows.showTab(name: string, tabName: string, button: GuiObject?, toggle: boolean?)
	local pane = panes[name]
	if current == name then
		if tab == tabName then
			if toggle then
				Windows.close()
			end
			return
		end
		tab = tabName
		lastTab[name] = tabName
		buildTabs(pane)
		fill()
		riseIn()
		return
	end
	lastTab[name] = tabName
	Windows.open(name, button)
end

function Windows.toggle(name: string, button: GuiObject?)
	if current == name then
		Windows.close()
	else
		Windows.open(name, button)
	end
end

-- `quiet`: no sound, for the HUD closing its window to rebuild.
function Windows.close(flingSpeed: number?, quiet: boolean?)
	if not current then
		return
	end
	Popups.hideCard()
	Popups.hideConfirm()
	Press.hideTip()
	current = nil
	-- a closing window takes no more presses: they go to whatever is under it
	win.Interactable = false
	if quiet then
		scrim.Visible = false
		scrim.Interactable = false
		scrim.BackgroundTransparency = 1
	else
		shade(false)
		Sfx.play(if flingSpeed then "ui.pull" else "ui.close")
	end
	if flingSpeed then
		flung = true
		Spring.to(pull, root.AbsoluteSize.Y, 0.5, 1, math.max(flingSpeed, 400))
	else
		if openness.x > 0.95 then
			pivotOn(from)
		end
		Spring.to(openness, 0, HudConfig.CLOSE.response, HudConfig.CLOSE.damping)
	end
	onChange(nil)
end

function Windows.step(dt: number)
	-- with no window showing there's nothing to move: until 2026-11-21 it read the window's Visible and Parent back
	-- from the engine every frame to find that out
	if not showing then
		return
	end
	-- an open window at rest is where it belongs: it's placed only while a spring or a finger moves it, or its place
	-- changed under it (until 2026-11-21 its scale and place were written, and two UDim2s made, every frame it was open)
	local moving = dragging or moved or not (openness.rest and pull.rest)
	moved = false
	Spring.step(openness, dt)
	if not dragging then
		Spring.step(pull, dt)
	end
	if moving then
		apply()
	end
	local y = pull.x
	if not current and ((openness.rest and openness.target == 0) or (flung and y > root.AbsoluteSize.Y * 0.5)) then
		showing = false
		Spring.set(openness, 0)
		Spring.set(pull, 0)
		flung = false
		-- the window goes, with what the pane built, its tabs and its moving glass: a closed window costs nothing, and
		-- the next one to open is built afresh
		built = false
		win:Destroy()
	end
end

-- The header's pull. Input is heard once, for every window the HUD builds.
local function listenSwipe()
	UserInputService.InputChanged:Connect(function(i: InputObject)
		local start = swipeStart
		if not dragging or not start then
			return
		end
		if i ~= swipeInput and i.UserInputType ~= Enum.UserInputType.MouseMovement then
			return
		end
		local raw = swipeBase + (i.Position.Y - start.Y)
		pull.x = if raw >= 0 then raw else -Spring.rubber(-raw, HudConfig.RUBBER)
		table.insert(swipeHistory, { os.clock(), raw })
		if #swipeHistory > 6 then
			table.remove(swipeHistory, 1)
		end
	end)
	UserInputService.InputEnded:Connect(function(i: InputObject)
		if not dragging or (i ~= swipeInput and i.UserInputType ~= Enum.UserInputType.MouseButton1) then
			return
		end
		dragging = false
		swipeStart = nil
		local v = 0
		if #swipeHistory > 1 then
			local a, b = swipeHistory[1], swipeHistory[#swipeHistory]
			v = (b[2] - a[2]) / math.max(0.008, b[1] - a[1])
			if os.clock() - b[1] > 0.09 then
				v = 0
			end
		end
		if not current then
			return
		end
		local height = win.AbsoluteSize.Y
		if pull.x + Spring.project(v) > height * HudConfig.FLING_SHARE and pull.x > 6 then
			Windows.close(v)
			return
		end
		local back = if math.abs(v) > HudConfig.FAST_FLICK then HudConfig.BACK_FAST else HudConfig.BACK
		Spring.to(pull, 0, back.response, back.damping, v)
	end)
end

local listening = false

-- Built again with the HUD: the dimmed screen that goes behind a window, and no window (buildWindow makes it as one
-- opens).
function Windows.build(hudRoot: Frame)
	root = hudRoot
	current = nil
	dragging = false
	-- whatever the last window was doing as the HUD was built again went with the old HUD
	built = false
	showing = false
	flung = false
	Spring.set(openness, 0)
	Spring.set(pull, 0)
	scrim = Instance.new("TextButton")
	scrim.Name = "Scrim"
	scrim.Text = ""
	scrim.AutoButtonColor = false
	scrim.Size = UDim2.fromScale(1, 1)
	scrim.BackgroundColor3 = Color3.fromRGB(2, 10, 20)
	scrim.BackgroundTransparency = 1
	scrim.Interactable = false
	scrim.ZIndex = 50
	scrim.Visible = false
	scrim.Parent = root
	-- A tap that began while a card was open closed the card (Popups); it doesn't close the window as well, one thing
	-- a tap. The scrim hears the press before the card's own listener does.
	scrim.InputBegan:Connect(function(input: InputObject)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch then
			cardAtPress = Popups.cardOpen() or Windows.raised(Vector2.new(input.Position.X, input.Position.Y))
		end
	end)
	scrim.Activated:Connect(function()
		if cardAtPress then
			cardAtPress = false
			return
		end
		Windows.close()
	end)
	if not listening then
		listening = true
		listenSwipe()
	end
end

-- The window, built as one opens (Windows.open) and destroyed once it has closed (Windows.step). The mockup's .win:
-- window glass, alive, 18 px corners; its header (a grab bar, the icon, the title in 21 px Gotham with its shadow, a
-- count, tabs as pills, and the red X) over its body.
function buildWindow()
	local L = HudConfig.L
	built = true
	local size = L.WINDOW_SIZE
	win = Theme.oceanGlass(root, "Window", UDim2.fromOffset(size.X, size.Y), nil, 18)
	win.ZIndex = 60
	win.Visible = false
	-- presses on the window are the window's, not the dimmed screen's under it
	Press.sink(win)
	grow = Instance.new("UIScale")
	grow.Scale = 0
	-- its text is held at the open window's size, not fitted again on every frame of the spring (TextHold.REST)
	grow:SetAttribute("HoldAt", 1)
	grow.Parent = win

	local titleH = Theme.fs(21)
	local headH = 11 + math.max(34, titleH) + 7
	head = Theme.frame(win, "Header", UDim2.new(1, 0, 0, headH))
	head.ZIndex = 3
	local grab = Theme.frame(head, "Grab", UDim2.fromOffset(40, 4), UDim2.new(0.5, -20, 0, 4))
	grab.BackgroundColor3 = Color3.fromRGB(234, 248, 255)
	grab.BackgroundTransparency = 0.78
	grab.ZIndex = 3
	Theme.corner(grab, 2)
	iconImage = Theme.icon(head, "Icon", nil, UDim2.fromOffset(34, 34))
	iconImage.Position = UDim2.new(0, 10, 0.5, -15)
	iconImage.ZIndex = 3
	titleLabel = Theme.text(head, "Title", "", 21, true, nil, 1.2, 2)
	titleLabel.Position = UDim2.new(0, 50, 0.5, -titleH / 2 + 2)
	titleLabel.AutomaticSize = Enum.AutomaticSize.X
	titleLabel.Size = UDim2.fromOffset(0, titleH + 2)
	titleLabel.ZIndex = 3
	subLabel = Theme.text(head, "Count", "", 11, false, Theme.C.inkDim, 1)
	subLabel.FontFace = Theme.BODY
	subLabel.AutomaticSize = Enum.AutomaticSize.X
	subLabel.Size = UDim2.fromOffset(0, Theme.fs(11) + 2)
	subLabel.ZIndex = 3
	tabRow = Theme.frame(head, "Tabs", UDim2.fromOffset(320, Theme.fs(12) + 11))
	tabRow.ZIndex = 3
	local tabs = Instance.new("UIListLayout")
	tabs.FillDirection = Enum.FillDirection.Horizontal
	tabs.Padding = UDim.new(0, 4)
	tabs.SortOrder = Enum.SortOrder.LayoutOrder
	tabs.Parent = tabRow
	-- the title's width in the window's own pixels: on the screen it's scaled by the HUD and by the window's growth
	local function placeHead()
		local k = rootScale() * grow.Scale
		if k < 0.05 then
			return
		end
		local w = titleLabel.AbsoluteSize.X / k
		subLabel.Position = UDim2.new(0, 50 + w + 8, 0.5, -Theme.fs(11) / 2 + 3)
		local subW = if subLabel.Text ~= "" then subLabel.AbsoluteSize.X / k + 8 else 0
		tabRow.Position = UDim2.new(0, 50 + w + 8 + subW + 10, 0.5, -(Theme.fs(12) + 11) / 2 + 2)
	end
	titleLabel:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeHead)
	subLabel:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeHead)
	local x = Theme.button(head, "Close", "", "close", UDim2.fromOffset(L.CLOSE_X, L.CLOSE_X))
	x.AnchorPoint = Vector2.new(1, 0.5)
	x.Position = UDim2.new(1, -10, 0.5, 2)
	x.ZIndex = 3
	Theme.cross(x, L.CLOSE_X * 0.42)
	Press.bind(x, {
		pad = HudConfig.CLOSE_PAD,
		tip = function()
			return "Close"
		end,
		-- under a mouse it turns a quarter as it grows (the mockup's .x:hover)
		hover = function(over: boolean)
			if Theme.reduce then
				return
			end
			TweenService:Create(
				x,
				TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ Rotation = if over then 90 else 0 }
			):Play()
		end,
		tap = function()
			Windows.close()
		end,
	})
	body = Theme.frame(win, "Body", UDim2.new(1, -28, 1, -(headH + 4 + 14)), UDim2.fromOffset(14, headH + 4))
	body.ZIndex = 3
	bodyAt = body.Position
	head.InputBegan:Connect(function(i: InputObject)
		if
			current
			and (i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch)
		then
			swipeInput = i
			swipeStart = Vector2.new(i.Position.X, i.Position.Y)
			swipeBase = pull.x
			swipeHistory = {}
			dragging = true
			pull.v = 0
		end
	end)
end

return Windows
