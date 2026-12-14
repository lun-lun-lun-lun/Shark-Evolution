--!strict
-- Spec: wiki/systems/ui.md (Every input answers; What closes what)
-- The details card that a hold or a right-click opens beside what was held, and the confirm card before a purchase or
-- a sale, as the mockup's .ctx and .modal: window glass, alive. Both grow out of where they came from and shrink away
-- as they close.
--
-- The card isn't modal: a tap anywhere outside it closes it (and a tap on the open water still swims), as do its
-- anchor going away (its row refilled, its player gone), hiding, or scrolling out from under it. The confirm is: it
-- dims what's behind it and takes every tap, one outside it cancelling it and nothing else, so a purchase is only made
-- by its own button. Presses on either stay on it (Press.sink). The HUD's back (Esc) closes the card first, then the
-- confirm (Popups.back).

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Alerts = require(script.Parent.Alerts)
local Bubbles = require(script.Parent.Bubbles)
local HudConfig = require(script.Parent.HudConfig)
local Press = require(script.Parent.Press)
local StandIn = require(script.Parent.StandIn)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))

local Popups = {}

export type Action = {
	label: string,
	name: string?, -- the button's Instance name, if not its label
	kind: string, -- a Theme.ButtonKind
	tap: () -> (),
	holdTime: number?, -- hold to confirm instead of a tap
	-- with a hold: what a tap asks instead (a hold does it at once, a tap asks first), so every hold has a way that
	-- doesn't need holding
	ask: { title: string, text: string, yes: string }?,
}

-- What a details card shows: an item (its art, name, rarity, story and numbers), a player (their face beside the
-- title, and `sub` under it), or a title and lines; the size ladder for the size ring; and buttons, in a row or in
-- `columns`.
export type Card = {
	title: string?,
	titleColour: Color3?,
	avatar: number?, -- a player's userId
	sub: string?,
	columns: number?,
	item: string?,
	lines: { string }?,
	stats: { { string } }?,
	ladder: { sizes: { string }, at: number }?,
	actions: { Action }?,
}

local root: Frame
local scale = 1
local card: Frame? = nil
local cardWatch: { RBXScriptConnection } = {} -- what closes the card when its anchor goes
local confirm: Frame? = nil
local confirmBack: TextButton? = nil -- the confirm's dimmed screen

-- In from 0.7 with a little overshoot (the mockup's 0.7, 1.03, 1 over 260 ms), about its AnchorPoint.
local function grow(f: Frame)
	local s = Instance.new("UIScale")
	s.Scale = if Theme.reduce then 1 else 0.7
	s:SetAttribute("HoldAt", 1) -- its text is held at the card's resting size as it pops in (TextHold.REST)
	s.Parent = f
	Theme.popIn(s, 0.7, 0.26)
end

-- Out the way it came: shrinking to `to` (the mockup's 0.85 over 140 ms for the card, 0.9 over 150 for the confirm),
-- taking no more presses, then gone. Nothing can fade a whole panel without a CanvasGroup, so it shrinks only.
local function shrinkAway(f: Frame, to: number, time: number)
	f.Interactable = false
	local s = f:FindFirstChildOfClass("UIScale")
	if Theme.reduce or not s then
		f:Destroy()
		return
	end
	local t =
		TweenService:Create(s, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = to })
	t.Completed:Connect(function()
		f:Destroy()
	end)
	t:Play()
end

-- Whether a details card is open, and whether a confirm is.
function Popups.cardOpen(): boolean
	return card ~= nil
end

function Popups.confirming(): boolean
	return confirm ~= nil
end

-- The buttons along a card's foot. `since`: when the confirm they're on appeared; a tap on one sooner than
-- CONFIRM_GUARD after is the end of the tap that opened it, or a second tap of it, and does nothing.
local function actionRow(
	parent: Instance,
	actions: { Action },
	close: () -> (),
	centred: boolean,
	columns: number?,
	since: number?
)
	local h = Theme.fs(12.5) + 15
	local row = Theme.frame(parent, "Actions", UDim2.new(1, 0, 0, h))
	row.LayoutOrder = 20
	if columns then
		-- a grid, `columns` across, its buttons 6 apart
		local lines = math.ceil(#actions / columns)
		row.Size = UDim2.new(1, 0, 0, lines * h + (lines - 1) * 6)
		local grid = Instance.new("UIGridLayout")
		grid.CellSize = UDim2.new(1 / columns, -6 * (columns - 1) / columns, 0, h)
		grid.CellPadding = UDim2.fromOffset(6, 6)
		grid.SortOrder = Enum.SortOrder.LayoutOrder
		grid.Parent = row
	else
		local list = Instance.new("UIListLayout")
		list.FillDirection = Enum.FillDirection.Horizontal
		list.Padding = UDim.new(0, if centred then 8 else 6)
		list.HorizontalAlignment = if centred then Enum.HorizontalAlignment.Center else Enum.HorizontalAlignment.Left
		list.Parent = row
	end
	local w = 1 / #actions
	-- a button's press reaches past it, up and down into the card's margins (in a grid, only half the gap)
	local pad = if columns then Vector2.new(2, 3) else HudConfig.ACTION_PAD
	for i, a in actions do
		local b = Theme.button(
			row,
			a.name or a.label,
			a.label,
			a.kind :: Theme.ButtonKind,
			if centred
				then UDim2.new(0, math.max(84, #a.label * Theme.fs(7.4) + 28), 1, 0)
				else UDim2.new(w, -6 * (#actions - 1) / #actions, 1, 0)
		)
		b.LayoutOrder = i
		if a.holdTime then
			local fill = Theme.holdFill(b)
			Press.bind(b, {
				fill = fill,
				holdTime = a.holdTime,
				noRightClick = true,
				pad = pad,
				tap = function()
					local ask = a.ask
					if ask then
						-- a tap asks first; the hold does it at once
						close()
						Popups.confirm(ask.title, ask.text, ask.yes, a.tap, nil, a.kind == "close")
						return
					end
					-- a tap only says to hold: the fill starts and drains, the button shakes, the alert line says how
					Press.holdHint(b, fill)
					Alerts.show("keep holding to " .. (string.gsub(a.label, "^hold to ", "")), "warn")
				end,
				hold = function()
					close()
					a.tap()
				end,
			})
		else
			Press.bind(b, {
				pad = pad,
				tap = function()
					if since and os.clock() - since < HudConfig.CONFIRM_GUARD then
						return
					end
					-- confirm rises a fourth, cancel is one lower note (a held action ends in its own sound)
					Sfx.play(if a.kind == "plain" then "ui.cancel" else "ui.yes")
					close()
					a.tap()
				end,
			})
		end
	end
end

function Popups.hideCard()
	for _, c in cardWatch do
		c:Disconnect()
	end
	table.clear(cardWatch)
	local f = card
	if f then
		card = nil
		shrinkAway(f, 0.85, 0.14)
	end
end

-- The card's anchor going away, hiding or being scrolled closes the card: it would point at nothing.
local function watchAnchor(anchor: GuiObject)
	table.insert(
		cardWatch,
		anchor.AncestryChanged:Connect(function()
			if not anchor:IsDescendantOf(game) then
				Popups.hideCard()
			end
		end)
	)
	table.insert(
		cardWatch,
		anchor:GetPropertyChangedSignal("Visible"):Connect(function()
			if not anchor.Visible then
				Popups.hideCard()
			end
		end)
	)
	local at: Instance? = anchor.Parent
	while at and at ~= root do
		if at:IsA("ScrollingFrame") then
			local scroller = at
			table.insert(
				cardWatch,
				scroller:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
					Popups.hideCard()
				end)
			)
		end
		at = at.Parent
	end
end

local function body(f: Frame, pad: { number }, gap: number): Frame
	local c = Theme.content(f)
	local p = Instance.new("UIPadding")
	p.PaddingTop = UDim.new(0, pad[1])
	p.PaddingLeft = UDim.new(0, pad[2])
	p.PaddingRight = UDim.new(0, pad[2])
	p.PaddingBottom = UDim.new(0, pad[3])
	p.Parent = c
	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, gap)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = c
	return c
end

-- The panel's height follows its contents (its decorations are sized to it, so it can't size itself).
local function follow(f: Frame, c: Frame)
	local function fit()
		local grown = f:FindFirstChildOfClass("UIScale")
		local k = scale * (if grown then grown.Scale else 1)
		if k > 0 then
			f.Size = UDim2.new(f.Size.X, UDim.new(0, c.AbsoluteSize.Y / k))
		end
	end
	c:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
end

local function ladder(parent: Instance, sizes: { string }, at: number)
	local row = Theme.frame(parent, "Ladder", UDim2.new(1, 0, 0, 20 + Theme.fs(10) + 3))
	row.LayoutOrder = 3
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.Padding = UDim.new(0, 4)
	list.Parent = row
	for i, s in sizes do
		local cell = Theme.frame(row, s, UDim2.new(1 / #sizes, -4, 1, 0))
		cell.LayoutOrder = i
		local dot = Theme.frame(cell, "Dot", UDim2.fromOffset(20, 20), UDim2.new(0.5, -10, 0, 0))
		dot.BackgroundColor3 = Color3.new(1, 1, 1)
		dot.BackgroundTransparency = 0
		Theme.corner(dot)
		local colours = if i < at
			then { Color3.fromRGB(200, 251, 255), Color3.fromRGB(60, 198, 220), Color3.fromRGB(15, 108, 136) }
			elseif i == at then {
				Color3.fromRGB(255, 246, 200),
				Color3.fromRGB(255, 212, 92),
				Color3.fromRGB(201, 147, 28),
			}
			else { Color3.fromRGB(18, 58, 82), Color3.fromRGB(10, 37, 56), Color3.fromRGB(5, 24, 38) }
		Theme.vertical(dot, colours, nil, { 0, 0.6, 1 })
		Theme.stroke(dot, Color3.fromRGB(150, 230, 255), 1.5, if i < at or i == at then 1 else 0.8)
		local label = Theme.text(
			cell,
			"Size",
			s,
			10,
			false,
			if i < at then Theme.C.aqua elseif i == at then Theme.C.gold else Theme.C.inkDim,
			0
		)
		label.FontFace = Theme.BODY_BLACK
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.Position = UDim2.fromOffset(0, 23)
	end
end

-- A card beside `anchor`. Returns its frame (Popups.cardFrame says whether it's still the one up).
function Popups.card(anchor: GuiObject, spec: Card): Frame
	Popups.hideCard()
	local L = HudConfig.L
	-- a bubble, gold, where the bubble sheet is (ui.md, Bubble glass); else a minimal glass tablet (Real things)
	local f = Bubbles.tablet(root, "Card", UDim2.fromOffset(L.CARD_W, 60), "card", nil, true)
	f.ZIndex = 80
	Press.sink(f)
	local c = body(f, { 10, 12, 12 }, 6)
	local it = spec.item and StandIn.ITEMS[spec.item]
	if it and spec.item then
		local head = Theme.frame(c, "Head", UDim2.new(1, 0, 0, 42))
		local rc = Theme.RARITY[it.rarity] or Theme.C.ink
		local art = Theme.orb(head, "Art", 42, Theme.C.hue:Lerp(rc, 0.45), 0)
		local face = art:FindFirstChild("Face") :: Frame
		local ring = face:FindFirstChildOfClass("UIStroke") :: UIStroke
		ring.Color = rc
		ring.Thickness = 1.5
		ring.Transparency = 0.3
		local icon = Theme.icon(art, "Icon", it.icon)
		Theme.popOut(icon, 1)
		icon.ZIndex = 3
		if it.tint then
			icon.ImageColor3 = it.tint
		end
		local name = Theme.text(head, "Name", StandIn.name(spec.item), 14, true, rc, 1, 1.5)
		name.Position = UDim2.fromOffset(51, 4)
		name.Size = UDim2.new(1, -51, 0, Theme.fs(14) + 2)
		name.TextWrapped = true
		local rar = Theme.text(head, "Rarity", string.upper(StandIn.RARITY_NAMES[it.rarity] or ""), 9, false, rc, 0)
		rar.FontFace = Theme.BODY_BLACK
		rar.Position = UDim2.fromOffset(51, 8 + Theme.fs(14))
		rar.Size = UDim2.new(1, -51, 0, Theme.fs(9) + 4)
		local desc = Theme.text(c, "Story", it.desc, 11.5, false, Theme.C.inkDim, 1)
		desc.FontFace = Font.new("rbxasset://fonts/families/Nunito.json", Enum.FontWeight.Bold)
		desc.TextWrapped = true
		desc.AutomaticSize = Enum.AutomaticSize.Y
		desc.LayoutOrder = 2
	elseif spec.avatar and spec.title then
		-- a player: their face in a ring of their colour, their name beside it over `sub`
		local head = Theme.frame(c, "Head", UDim2.new(1, 0, 0, 42))
		local face = Instance.new("ImageLabel")
		face.Name = "Face"
		face.Size = UDim2.fromOffset(42, 42)
		face.BackgroundColor3 = Color3.fromRGB(7, 29, 49)
		face.Parent = head
		Theme.corner(face)
		local ring = Instance.new("UIStroke")
		ring.Color = spec.titleColour or Theme.C.ink
		ring.Thickness = 2.5
		ring.Parent = face
		local userId = spec.avatar
		task.spawn(function()
			local ok, image = pcall(function()
				return Players:GetUserThumbnailAsync(
					userId,
					Enum.ThumbnailType.HeadShot,
					Enum.ThumbnailSize.Size100x100
				)
			end)
			if ok and face.Parent then
				face.Image = image
			end
		end)
		local name = Theme.text(head, "Name", spec.title, 14, true, spec.titleColour, 1, 1.5)
		name.Position = UDim2.fromOffset(51, 4)
		name.Size = UDim2.new(1, -51, 0, Theme.fs(14) + 2)
		Theme.whole(name)
		if spec.sub then
			local sub = Theme.text(head, "Sub", spec.sub, 10, false, Theme.C.inkDim, 1)
			sub.FontFace = Theme.BODY_BLACK
			sub.Position = UDim2.fromOffset(51, 8 + Theme.fs(14))
			sub.Size = UDim2.new(1, -51, 0, Theme.fs(10) + 4)
			Theme.whole(sub)
		end
	elseif spec.title then
		local t = Theme.text(c, "Title", spec.title, 14, true, spec.titleColour, 1, 1.5)
		t.TextWrapped = true
		t.AutomaticSize = Enum.AutomaticSize.Y
	end
	if spec.ladder then
		ladder(c, spec.ladder.sizes, spec.ladder.at)
	end
	local lines: { string } = spec.lines or {}
	for i, line in lines do
		local l = Theme.text(c, "Line", line, 11.5, false, Theme.C.inkDim, 1)
		l.FontFace = Font.new("rbxasset://fonts/families/Nunito.json", Enum.FontWeight.Bold)
		l.TextWrapped = true
		l.AutomaticSize = Enum.AutomaticSize.Y
		l.LayoutOrder = 4 + i
	end
	if spec.stats and #spec.stats > 0 then
		local dl = Theme.frame(c, "Stats", UDim2.new(1, 0, 0, #spec.stats * (Theme.fs(11) * 1.4 + 2)))
		dl.LayoutOrder = 15
		for i, row in spec.stats do
			local y = (i - 1) * (Theme.fs(11) * 1.4 + 2)
			local k = Theme.text(dl, "Key", row[1], 11, false, Theme.C.inkDim, 1)
			k.Position = UDim2.fromOffset(0, y)
			local v = Theme.text(dl, "Value", row[2], 11, false, nil, 1)
			v.FontFace = Theme.BODY
			v.TextXAlignment = Enum.TextXAlignment.Right
			v.Position = UDim2.fromOffset(0, y)
		end
	end
	if spec.actions and #spec.actions > 0 then
		actionRow(c, spec.actions, Popups.hideCard, false, spec.columns)
	end
	follow(f, c)
	card = f
	watchAnchor(anchor)
	Sfx.play("ui.card")
	-- beside the anchor: above it, or below if there's no room, or to its side, kept on screen. It's placed once it has
	-- been laid out; until then it waits off the screen, where it doesn't flash in a corner.
	f.Position = UDim2.fromOffset(-4000, -4000)
	task.defer(function()
		if card ~= f then
			return
		end
		local a = (anchor.AbsolutePosition - root.AbsolutePosition) / scale
		local s = anchor.AbsoluteSize / scale
		local size = f.AbsoluteSize / scale
		local screen = root.AbsoluteSize / scale
		local x = a.X + s.X / 2 - size.X / 2
		local y = a.Y - size.Y - 10
		if y < 6 then
			y = a.Y + s.Y + 10
		end
		-- (a card wider or taller than the screen less its margins keeps to the top left one: math.clamp throws when its
		-- upper bound is under its lower, which a screen not laid out yet, or one smaller than the card, gave it)
		local mostX = math.max(6, screen.X - size.X - 6)
		local mostY = math.max(6, screen.Y - size.Y - 6)
		if y + size.Y > screen.Y - 6 then
			y = math.clamp(a.Y + s.Y / 2 - size.Y / 2, 6, mostY)
			x = if a.X + s.X + 10 + size.X < screen.X then a.X + s.X + 10 else a.X - size.X - 10
		end
		x = math.clamp(x, 6, mostX)
		y = math.clamp(y, 6, mostY)
		-- it grows out of the side that faces its anchor (the mockup's transform-origin): its pivot is the point of
		-- its edge nearest the anchor's middle
		local mid = a + s / 2
		local pivot = Vector2.new(
			math.clamp((mid.X - x) / size.X, 0, 1),
			if mid.Y >= y + size.Y then 1 elseif mid.Y <= y then 0 else math.clamp((mid.Y - y) / size.Y, 0, 1)
		)
		f.AnchorPoint = pivot
		f.Position = UDim2.fromOffset(x + pivot.X * size.X, y + pivot.Y * size.Y)
		grow(f)
	end)
	return f
end

-- The card that's up, if one is (what opened it may still have something to tell it: a player's card, whether
-- they're a friend, once Roblox answers).
function Popups.cardFrame(): Frame?
	return card
end

-- Closes the confirm without its yes. `quiet` for when what it was over is closing (its window).
function Popups.hideConfirm(quiet: boolean?)
	local f, back = confirm, confirmBack
	confirm, confirmBack = nil, nil
	if back then
		back.Interactable = false
		if Theme.reduce or quiet then
			back:Destroy()
		else
			local t = TweenService:Create(back, TweenInfo.new(0.15), { BackgroundTransparency = 1 })
			t.Completed:Connect(function()
				back:Destroy()
			end)
			t:Play()
		end
	end
	if f then
		shrinkAway(f, 0.9, 0.15)
	end
end

-- Cancels the confirm, as its own cancel button does: a tap outside it, or the HUD's back.
local function cancelConfirm()
	if confirm then
		Sfx.play("ui.cancel")
		Popups.hideConfirm()
	end
end

-- The HUD's back (Esc): closes the card if one's open, else cancels the confirm. Whether it closed anything.
function Popups.back(): boolean
	if card then
		Popups.hideCard()
		return true
	elseif confirm then
		cancelConfirm()
		return true
	end
	return false
end

-- The confirm card in the middle of the screen: a gold or green yes (red with `danger`: dropping a quest), and cancel,
-- over a dimmed screen that takes every other tap (one outside the card cancels it), so nothing behind it can be
-- pressed while it asks. Its yes says what it does and for how much ("buy $120"), and neither button takes a tap
-- in its first CONFIRM_GUARD.
function Popups.confirm(title: string, text: string, yes: string, onYes: () -> (), gold: boolean?, danger: boolean?)
	Popups.hideCard()
	Popups.hideConfirm(true)
	Press.hideTip()
	local L = HudConfig.L
	local back = Instance.new("TextButton")
	back.Name = "ConfirmBack"
	back.Text = ""
	back.AutoButtonColor = false
	back.Size = UDim2.fromScale(1, 1)
	back.BackgroundColor3 = Color3.fromRGB(2, 10, 20)
	back.BackgroundTransparency = 1
	back.ZIndex = 84
	back.Parent = root
	back.Activated:Connect(cancelConfirm)
	if Theme.reduce then
		back.BackgroundTransparency = HudConfig.CONFIRM_SHADE
	else
		TweenService:Create(back, TweenInfo.new(0.15), { BackgroundTransparency = HudConfig.CONFIRM_SHADE }):Play()
	end
	confirmBack = back
	local f = Bubbles.tablet(root, "Confirm", UDim2.fromOffset(L.MODAL_W, 100), "card", 16, true)
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.ZIndex = 85
	Press.sink(f)
	local c = body(f, { 14, 16, 14 }, 4)
	local t = Theme.text(c, "Title", title, 18, true, nil, 1, 1.5)
	t.TextXAlignment = Enum.TextXAlignment.Center
	local words = Theme.text(c, "Body", text, 13, false, Theme.C.inkDim, 1)
	words.TextXAlignment = Enum.TextXAlignment.Center
	words.TextWrapped = true
	words.AutomaticSize = Enum.AutomaticSize.Y
	words.LayoutOrder = 1
	local gap = Theme.frame(c, "Gap", UDim2.new(1, 0, 0, 8))
	gap.LayoutOrder = 2
	actionRow(c, {
		{
			label = yes,
			name = "Yes",
			kind = if danger then "close" elseif gold == false then "go" else "coin",
			tap = onYes,
		},
		{ label = "cancel", name = "Cancel", kind = "plain", tap = function() end },
	}, function()
		Popups.hideConfirm()
	end, true, nil, os.clock())
	follow(f, c)
	confirm = f
	Sfx.play("ui.card")
	grow(f)
end

function Popups.setScale(s: number)
	scale = s
end

-- Built again with the HUD.
function Popups.mount(hudRoot: Frame)
	root = hudRoot
	card = nil
	table.clear(cardWatch)
	confirm = nil
	confirmBack = nil
end

-- A tap anywhere outside the card closes it. Listens once.
function Popups.start()
	UserInputService.InputBegan:Connect(function(input: InputObject)
		local kind = input.UserInputType
		if kind ~= Enum.UserInputType.MouseButton1 and kind ~= Enum.UserInputType.Touch then
			return
		end
		local f = card
		if not f then
			return
		end
		local p = Vector2.new(input.Position.X, input.Position.Y)
		local a, s = f.AbsolutePosition, f.AbsoluteSize
		if p.X < a.X or p.Y < a.Y or p.X > a.X + s.X or p.Y > a.Y + s.Y then
			Popups.hideCard()
		end
	end)
end

return Popups
