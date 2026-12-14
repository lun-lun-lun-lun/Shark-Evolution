--!strict
-- Spec: wiki/systems/ui.md (Windows)
-- What's inside each window, as the mockup's: the backpack (search, a grid filled out to its capacity with blank
-- cells, and the picked item in a panel), the shop (cards; tap a price to confirm, hold it to buy at once), sell (pick
-- catches; hold to sell all), the Field Guide (found and unknown creatures) and settings (reduce motion, HUD size, and
-- the sound effects', interface's and music's volumes).
-- Items, cash and the shop are STAND-IN (StandIn).

local Players = game:GetService("Players")
local Admin =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Dev"):WaitForChild("Admin"))
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Alerts = require(script.Parent.Alerts)
local Flyers = require(script.Parent.Flyers)
local Haptics = require(script.Parent.Haptics)
local HudConfig = require(script.Parent.HudConfig)
local Popups = require(script.Parent.Popups)
local Press = require(script.Parent.Press)
local Rail = require(script.Parent.Rail)
local StandIn = require(script.Parent.StandIn)
local Bubbles = require(script.Parent.Bubbles)
local Theme = require(script.Parent.Theme)
local Windows = require(script.Parent.Windows)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))
local Music = require(script.Parent.Parent:WaitForChild("Music"):WaitForChild("Music"))

local Panes = {}

-- The HUD sets these: the settings' state and what changing it does.
Panes.reduceMotion = false
Panes.hudSize = HudConfig.HUD_SIZE -- 0.85 to 1.15
-- The sound effects' and the interface's own volumes, 0 to 1 (kept only while playing, like the rest of settings).
Panes.effectsVolume = 1
Panes.interfaceVolume = 1
Panes.musicVolume = 1
-- How see-through the sea and its whitecaps are, 0 to 1 (the user, 2026-11-12: "Make the sea 50% transparent (let me
-- change it on a slider, and lemme have an option for whitecap transparency too)", then, that night, "default 20% sea
-- transparency"). The water reads them from the player's SeaTransparency and WhitecapTransparency attributes
-- (wiki/systems/water.md).
Panes.seaTransparency = 0.2
Panes.whitecapTransparency = 0
-- Whether the HUD's images are wanted from the small sheets (ui.md, Small sheets): Hud says, as it chooses the set (the
-- player's HudSheets attribute, else the place's switch). The settings row shows it, and sets that attribute.
Panes.smallSheets = false
Panes.setReduceMotion = function(_on: boolean) end
Panes.setHudSize = function(_k: number) end

local picked = "tooth"
local search = ""
local sellPicked: { [string]: boolean? } = { tuna = true, squid = true }
local guideNote = ""
local BOLD = Font.new("rbxasset://fonts/families/Nunito.json", Enum.FontWeight.Bold)
local GOLD = Color3.fromRGB(255, 210, 58)

local function list(parent: Instance, gap: number, horizontal: boolean?): UIListLayout
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, gap)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	if horizontal then
		l.FillDirection = Enum.FillDirection.Horizontal
	end
	l.Parent = parent
	return l
end

local function scroller(parent: Instance, name: string, size: UDim2, position: UDim2?): ScrollingFrame
	local s = Instance.new("ScrollingFrame")
	s.Name = name
	s.Size = size
	s.Position = position or UDim2.new()
	s.BackgroundTransparency = 1
	s.BorderSizePixel = 0
	s.ScrollBarThickness = 4
	s.ScrollBarImageColor3 = Color3.fromRGB(150, 230, 255)
	s.ScrollBarImageTransparency = 0.7
	s.AutomaticCanvasSize = Enum.AutomaticSize.Y
	s.CanvasSize = UDim2.new()
	s.ScrollingDirection = Enum.ScrollingDirection.Y
	s.Parent = parent
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 2)
	pad.PaddingLeft = UDim.new(0, 2)
	pad.PaddingRight = UDim.new(0, 6)
	pad.PaddingBottom = UDim.new(0, 2)
	pad.Parent = s
	return s
end

-- A dark well with the light line inside its edge (the mockup's --well).
local function well(parent: Instance, name: string, size: UDim2, position: UDim2?, radius: number?): Frame
	local f = Theme.frame(parent, name, size, position)
	f.BackgroundColor3 = Theme.C.well
	f.BackgroundTransparency = 0.5
	Theme.corner(f, radius or 14)
	Theme.stroke(f, Theme.C.edge, 1, 0.5)
	return f
end

-- A card's fill (the mockup's --card1 to --card2): white at 0.22 to deep blue at 0.35.
local function cardFill(f: Frame)
	f.BackgroundColor3 = Color3.new(1, 1, 1)
	f.BackgroundTransparency = 0
	local g = Theme.vertical(f, { Color3.new(1, 1, 1), Color3.fromRGB(8, 50, 135) })
	g.Transparency = Theme.alpha(0.22, 0.35)
end

local function itemIcon(parent: Instance, id: string, size: UDim2): ImageLabel
	local it = StandIn.ITEMS[id]
	local i = Theme.icon(parent, "Icon", it.icon, size)
	i.ZIndex = 4
	if it.tint then
		i.ImageColor3 = it.tint
	end
	return i
end

-- An item's orb (the mockup's .c-orb and .d-orb): the item's art on a face of its rarity's colour.
local function itemOrb(parent: Instance, id: string, size: number): Frame
	local it = StandIn.ITEMS[id]
	local rc = Theme.RARITY[it.rarity] or Theme.C.ink
	local orb = Theme.orb(parent, "Orb", size, Theme.C.hue:Lerp(rc, 0.45), 0)
	local ring = (orb:FindFirstChild("Face") :: Frame):FindFirstChildOfClass("UIStroke") :: UIStroke
	ring.Color = rc
	ring.Thickness = 1.5
	ring.Transparency = 0.4
	local icon = itemIcon(orb, id, UDim2.fromScale(1, 1))
	Theme.popOut(icon, 1)
	return orb
end

-- A pill button sized to its words (the mockup's .btn: padding 7 14 8).
local function pill(parent: Instance, name: string, text: string, kind: Theme.ButtonKind, order: number?): TextButton
	local w = math.ceil(#text * Theme.fs(7.2) + 30)
	local b = Theme.button(parent, name, text, kind, UDim2.fromOffset(w, Theme.fs(12.5) + 15))
	b.LayoutOrder = order or 0
	return b
end

local holdFill = Theme.holdFill

-- Cash earned from `from` flies from it into the counter (Rail.earnFrom), said just before the cash goes up.
local function earnedAt(from: GuiObject?)
	if from and from.Parent then
		Rail.earnFrom(Flyers.centreOf(from))
	end
end

local function sellOne(id: string, from: GuiObject?)
	earnedAt(from)
	local made = StandIn.sell({ id })
	Haptics.done()
	Alerts.show(string.format("sold %s for $%s", StandIn.name(id), Rail.commas(made)), "gold")
	Windows.refresh()
end

-- Backpack -------------------------------------------------------------------------------------------------------

-- The picked item (the mockup's .detail): its orb, name, rarity, story, numbers and buttons.
local function detail(parent: Frame, id: string?, width: number)
	local L = HudConfig.L
	local phone = L.name == "phone"
	local d = well(parent, "Picked", UDim2.new(0, width, 1, 0), UDim2.new(1, -width, 0, 0))
	local pad = Instance.new("UIPadding")
	local p = if phone then 8 else 10
	pad.PaddingTop = UDim.new(0, p)
	pad.PaddingLeft = UDim.new(0, p)
	pad.PaddingRight = UDim.new(0, p)
	pad.PaddingBottom = UDim.new(0, p)
	pad.Parent = d
	local l = list(d, if phone then 4 else 6)
	l.HorizontalAlignment = Enum.HorizontalAlignment.Center
	if not id or not StandIn.ITEMS[id] then
		local none = Theme.text(d, "None", "pick an item to see it here.", 11.5, false, Theme.C.inkDim, 1)
		none.TextWrapped = true
		return
	end
	local it = StandIn.ITEMS[id]
	local rc = Theme.RARITY[it.rarity] or Theme.C.ink
	itemOrb(d, id, if phone then 54 else math.floor(L.RING * 0.95))
	local name = Theme.text(d, "Name", StandIn.name(id), 16, true, rc, 1, 2)
	name.TextXAlignment = Enum.TextXAlignment.Center
	name.TextWrapped = true
	name.AutomaticSize = Enum.AutomaticSize.Y
	name.Size = UDim2.fromScale(1, 0)
	name.LayoutOrder = 1
	if not phone then
		local rar = Theme.text(d, "Rarity", string.upper(StandIn.RARITY_NAMES[it.rarity] or ""), 9.5, false, rc, 0)
		rar.FontFace = Theme.BODY_BLACK
		rar.TextXAlignment = Enum.TextXAlignment.Center
		rar.LayoutOrder = 2
	end
	local desc = Theme.text(d, "Story", it.desc, if phone then 10.5 else 11.5, false, Theme.C.inkDim, 1)
	desc.FontFace = BOLD
	desc.TextXAlignment = Enum.TextXAlignment.Center
	desc.TextWrapped = true
	desc.AutomaticSize = Enum.AutomaticSize.Y
	desc.Size = UDim2.fromScale(1, 0)
	desc.LayoutOrder = 3
	local stats = StandIn.stats(id)
	if #stats > 0 then
		local rowH = Theme.fs(11) * 1.4
		local dl = Theme.frame(d, "Stats", UDim2.new(1, 0, 0, #stats * rowH))
		dl.LayoutOrder = 4
		for i, row in stats do
			local k = Theme.text(dl, "Key", row[1], 11, false, Theme.C.inkDim, 1)
			k.FontFace = BOLD
			k.Position = UDim2.fromOffset(0, (i - 1) * rowH)
			local v = Theme.text(dl, "Value", row[2], 11, false, nil, 1)
			v.TextXAlignment = Enum.TextXAlignment.Right
			v.Position = UDim2.fromOffset(0, (i - 1) * rowH)
		end
	end
	local row = Theme.frame(d, "Actions", UDim2.new(1, 0, 0, Theme.fs(12.5) + 15))
	row.LayoutOrder = 5
	local rl = list(row, 6, true)
	rl.HorizontalAlignment = Enum.HorizontalAlignment.Center
	local at = StandIn.slotOf(id)
	local put = pill(row, "Equip", if at then "in slot " .. at else "put on hotbar", "go", 1)
	Press.bind(put, {
		tap = function()
			StandIn.equip(id)
			Windows.refresh()
		end,
	})
	if it.kind == "catch" then
		local sell = pill(row, "Sell", "sell $" .. Rail.commas((it.value or 0) * (StandIn.bag[id] or 0)), "coin", 2)
		Press.bind(sell, {
			tap = function()
				local worth = Rail.commas((it.value or 0) * (StandIn.bag[id] or 0))
				Popups.confirm(
					"sell this catch?",
					string.format("sell %s for $%s?", StandIn.name(id), worth),
					"sell $" .. worth,
					function()
						sellOne(id, sell)
					end
				)
			end,
		})
	end
end

local function backpack(body: Frame, tab: string?)
	local L = HudConfig.L
	local detailW = math.floor(L.WINDOW_SIZE.X * 0.36)
	local left = Theme.frame(body, "Items", UDim2.new(1, -(detailW + 12), 1, 0))
	-- the search pill: a well with a magnifier and the box
	local field = well(left, "Search", UDim2.new(1, 0, 0, 30), nil, 15)
	local glass = Theme.frame(field, "Lens", UDim2.fromOffset(9, 9), UDim2.new(0, 11, 0.5, -6))
	Theme.corner(glass)
	Theme.stroke(glass, Theme.C.inkDim, 2)
	local handle = Theme.frame(field, "Handle", UDim2.fromOffset(5, 2), UDim2.new(0, 18, 0.5, 3))
	handle.Rotation = 45
	handle.BackgroundColor3 = Theme.C.inkDim
	handle.BackgroundTransparency = 0
	local box = Instance.new("TextBox")
	box.Name = "Box"
	box.Size = UDim2.new(1, -36, 1, 0)
	box.Position = UDim2.fromOffset(30, 0)
	box.BackgroundTransparency = 1
	box.FontFace = Theme.BODY
	box.TextSize = Theme.size(12.5)
	box.TextColor3 = Theme.C.ink
	box.PlaceholderText = "search your backpack"
	box.PlaceholderColor3 = Theme.C.inkDim
	box.Text = search
	box.ClearTextOnFocus = false
	box.TextXAlignment = Enum.TextXAlignment.Left
	box.Parent = field
	local stroke = field:FindFirstChildOfClass("UIStroke") :: UIStroke
	box.Focused:Connect(function()
		stroke.Color = Theme.C.sel
		stroke.Thickness = 2
		stroke.Transparency = 0
	end)
	box.FocusLost:Connect(function()
		stroke.Color = Theme.C.edge
		stroke.Thickness = 1
		stroke.Transparency = 0.5
	end)
	local grid = scroller(left, "Grid", UDim2.new(1, 0, 1, -38), UDim2.fromOffset(0, 38))
	local cell = math.floor(L.SLOT * 0.92)
	local g = Instance.new("UIGridLayout")
	g.CellPadding = UDim2.fromOffset(6, 6)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = grid
	-- columns as auto-fill does: as many of at least SLOT * 0.92 as fit, sharing the width
	do
		local w = (L.WINDOW_SIZE.X - 28) - (detailW + 12) - 8
		local n = math.max(1, math.floor((w + 6) / (cell + 6)))
		local size = math.floor((w - 6 * (n - 1)) / n)
		g.CellSize = UDim2.fromOffset(size, size)
	end
	local function fillGrid()
		for _, c in grid:GetChildren() do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		local q = string.lower(search)
		local n = 0
		for _, id in StandIn.order do
			local it = StandIn.ITEMS[id]
			local count = StandIn.bag[id] or 0
			local kindOk = tab == "all"
				or tab == nil
				or (tab == "catches" and it.kind == "catch")
				or (tab == "gear" and it.kind == "gear")
			if count > 0 and kindOk and (q == "" or string.find(string.lower(StandIn.name(id)), q, 1, true)) then
				n += 1
				local rc = Theme.RARITY[it.rarity] or Theme.C.ink
				-- a bubble, as the hotbar's slots are (ui.md, Bubble glass), keeping of its glass only the light line
				-- round its inner edge, in its rarity's colour (the rest was built under the bubble and never drawn, 12
				-- instances a cell, until 2026-11-21); glass where the bubble sheet isn't
				local c = Bubbles.slot(grid, id, cell, 10, true)
				c.LayoutOrder = n
				local edge = c:FindFirstChild("Edge")
				if edge then
					local es = (edge :: Frame):FindFirstChildOfClass("UIStroke") :: UIStroke
					es.Color = if id == picked then Theme.C.sel else rc
					es.Thickness = if id == picked then 2.5 else 1.5
					es.Transparency = if id == picked then 0 else 0.4
				end
				itemIcon(c, id, UDim2.new(1, -12, 1, -12)).Position = UDim2.fromOffset(6, 6)
				if count > 1 then
					local qty = Theme.text(c, "Count", "x" .. count, 9, false, nil, 1)
					qty.FontFace = Theme.BODY_BLACK
					qty.TextXAlignment = Enum.TextXAlignment.Right
					qty.Position = UDim2.new(0, 0, 1, -(Theme.fs(9) + 3))
					qty.Size = UDim2.new(1, -4, 0, Theme.fs(9))
					qty.ZIndex = 5
				end
				local slot = StandIn.slotOf(id)
				if slot then
					local b = Theme.text(c, "Slot", tostring(slot), 8, false, Theme.C.selInk, 0)
					b.FontFace = Theme.BODY_BLACK
					b.TextXAlignment = Enum.TextXAlignment.Center
					b.Size = UDim2.fromOffset(13, 13)
					b.Position = UDim2.fromOffset(3, 3)
					b.BackgroundColor3 = Theme.C.sel
					b.BackgroundTransparency = 0
					b.ZIndex = 5
					Theme.corner(b, 7)
				end
				Press.bind(c, {
					tip = function()
						return StandIn.name(id)
					end,
					tap = function()
						picked = id
						Windows.refresh()
					end,
					hold = function()
						local at = StandIn.slotOf(id)
						local actions: { Popups.Action } = {
							{
								label = if at then "in slot " .. at else "put on hotbar",
								kind = "go",
								tap = function()
									StandIn.equip(id)
									Windows.refresh()
								end,
							},
						}
						if it.kind == "catch" then
							table.insert(actions, {
								label = "sell for $" .. Rail.commas((it.value or 0) * count),
								kind = "coin",
								tap = function()
									sellOne(id, c)
								end,
							})
						end
						Popups.card(c, { item = id, stats = StandIn.stats(id), actions = actions })
					end,
					drag = function(): (any, string?)
						return { from = "bag", id = id }, it.icon
					end,
					dragMouseOnly = true,
				})
			end
		end
		if n == 0 then
			local none = Theme.text(
				grid,
				"None",
				if q ~= "" then "nothing in your backpack matches that." else "nothing here yet.",
				12,
				false,
				Theme.C.inkDim
			)
			none.FontFace = BOLD
			none.Size = UDim2.fromOffset(260, 40)
		elseif q == "" and (tab == "all" or tab == nil) then
			-- blank cells out to the backpack's size
			for k = n + 1, StandIn.CAPACITY do
				local blank = Theme.frame(grid, "Blank", UDim2.new())
				blank.LayoutOrder = k
				-- an empty space: a faint bubble, as an empty hotbar slot is, and nothing else; a dim well where the
				-- bubble sheet isn't
				local bubble = Bubbles.panel(blank, "slot")
				if bubble then
					Bubbles.fade(bubble, 0.55)
				else
					blank.BackgroundColor3 = Theme.C.empty
					blank.BackgroundTransparency = 0.5
					Theme.corner(blank, 10)
					Theme.stroke(blank, Theme.C.edge, 1, 0.5)
				end
			end
		end
	end
	fillGrid()
	box:GetPropertyChangedSignal("Text"):Connect(function()
		search = box.Text
		fillGrid()
	end)
	if (StandIn.bag[picked] or 0) <= 0 then
		for _, id in StandIn.order do
			if (StandIn.bag[id] or 0) > 0 then
				picked = id
				break
			end
		end
	end
	detail(body, if (StandIn.bag[picked] or 0) > 0 then picked else nil, detailW)
end

-- Shop -----------------------------------------------------------------------------------------------------------

local function buy(id: string, from: GuiObject)
	local it = StandIn.ITEMS[id]
	if not StandIn.buy(id) then
		Press.shake(from)
		Sfx.play("ui.refuse")
		Alerts.show(string.format("you need $%s more", Rail.commas((it.price or 0) - StandIn.cash)), "warn")
		return
	end
	-- the neutral confirm clack only: celebrate deeds, not purchases
	Sfx.play("ui.drop")
	Haptics.done()
	Alerts.show("bought " .. it.name, "good")
	-- what was bought flies from its card into the Backpack, which bumps as it lands (the mockup's fly)
	local bag = Rail.button("bag")
	if bag and from.Parent then
		Flyers.fly(Flyers.centreOf(from), bag, 1, it.icon, 40, function()
			Press.bump(bag)
		end)
	end
	Windows.refresh()
end

-- A card (the mockup's .card): its orb, name and story, and its price as a gold button across the bottom.
local function shop(body: Frame, _tab: string?)
	local L = HudConfig.L
	if not StandIn.shopSeen then
		StandIn.shopSeen = true
		Rail.refresh() -- the shop's badge goes
	end
	local gap = if L.name == "pc" then 12 else 6
	local grid = scroller(body, "Cards", UDim2.fromScale(1, 1))
	local g = Instance.new("UIGridLayout")
	g.CellPadding = UDim2.fromOffset(gap, gap)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = grid
	local orbSize = math.floor(L.ORB * 0.95)
	local priceH = Theme.fs(12.5) + 15
	local cardH = 8 + math.max(orbSize, Theme.fs(13) * 1.15 + 2 + Theme.fs(10.5) * 1.3 * 3) + 6 + priceH + 8
	g.CellSize = UDim2.new(1 / 3, -gap * 2 / 3 - 3, 0, cardH)
	for i, id in StandIn.SHOP do
		local it = StandIn.ITEMS[id]
		local owned = it.once and StandIn.owned[id]
		local rc = Theme.RARITY[it.rarity] or Theme.C.ink
		local card = Theme.frame(grid, id, UDim2.new())
		card.LayoutOrder = i
		cardFill(card)
		Theme.corner(card, 12)
		Theme.stroke(card)
		local ring = Theme.frame(card, "Ring", UDim2.new(1, -2, 1, -2), UDim2.fromOffset(1, 1))
		Theme.corner(ring, 11)
		Theme.stroke(ring, rc, 1.5, 0.55)
		local orb = itemOrb(card, id, orbSize)
		orb.Position = UDim2.fromOffset(8, 8)
		local textX = 8 + orbSize + 8
		local name = Theme.text(card, "Name", it.name, 13, true, rc, 1, 1.5)
		name.Position = UDim2.fromOffset(textX, 9)
		name.Size = UDim2.new(1, -(textX + 6), 0, Theme.fs(13) * 1.15)
		Theme.whole(name)
		local desc = Theme.text(card, "Story", it.desc, 10.5, false, Theme.C.inkDim, 1)
		desc.FontFace = BOLD
		desc.Position = UDim2.fromOffset(textX, 11 + Theme.fs(13) * 1.15)
		desc.Size = UDim2.new(1, -(textX + 6), 0, Theme.fs(10.5) * 1.3 * 3)
		desc.TextWrapped = true
		desc.TextYAlignment = Enum.TextYAlignment.Top
		if i == 3 and not StandIn.owned.deepsonar then
			local new = Theme.text(card, "New", "NEW", 8.5, false, Color3.fromRGB(42, 6, 6), 0)
			new.FontFace = Theme.BODY_BLACK
			new.TextXAlignment = Enum.TextXAlignment.Center
			new.AutomaticSize = Enum.AutomaticSize.X
			new.Size = UDim2.fromOffset(0, Theme.fs(8.5) + 4)
			new.Position = UDim2.fromOffset(5, 5)
			new.BackgroundColor3 = Theme.C.coral
			new.BackgroundTransparency = 0
			new.ZIndex = 6
			Theme.corner(new, 5)
			local np = Instance.new("UIPadding")
			np.PaddingLeft = UDim.new(0, 5)
			np.PaddingRight = UDim.new(0, 5)
			np.Parent = new
		end
		local cant = not owned and StandIn.cash < (it.price or 0)
		local price = Theme.button(
			card,
			"Price",
			if owned then "owned" else "$" .. Rail.commas(it.price or 0),
			if owned or cant then "plain" else "coin",
			UDim2.new(1, -16, 0, priceH)
		)
		price.Position = UDim2.new(0, 8, 1, -(priceH + 8))
		if cant then
			price.TextColor3 = Theme.C.coral
		end
		local fill = holdFill(price)
		-- a tap on the price asks first (or says what's missing); the whole card is as good as its price, a big target
		-- for a thumb, as a shop's tiles are in most phone games
		local function ask()
			if owned then
				Press.shake(price)
				Sfx.play("ui.refuse")
				Alerts.show("you already have the " .. it.name, "warn")
				return
			end
			if StandIn.cash < (it.price or 0) then
				buy(id, price)
				return
			end
			Popups.confirm(
				"buy this?",
				string.format("buy 1 %s for $%s?", it.name, Rail.commas(it.price or 0)),
				"buy $" .. Rail.commas(it.price or 0),
				function()
					buy(id, price)
				end
			)
		end
		Press.bind(card, {
			tap = ask,
			hold = function()
				Popups.card(card, { item = id, stats = { { "price", "$" .. Rail.commas(it.price or 0) } } })
			end,
		})
		if not owned then
			Press.bind(price, {
				fill = fill,
				holdTime = 0.9,
				noRightClick = true,
				pad = Vector2.new(0, 4),
				tap = ask,
				hold = function()
					buy(id, price)
				end,
			})
		end
	end
end

-- Sell -----------------------------------------------------------------------------------------------------------

-- A row (the mockup's .row): a box to pick it, its art, name over rarity and count, its weight, and its value.
local function sellPane(body: Frame, _tab: string?)
	local L = HudConfig.L
	local footH = Theme.fs(12.5) + 15
	local rows = scroller(body, "Catches", UDim2.new(1, 0, 1, -(footH + 10)))
	list(rows, 5)
	local total = 0
	local n = 0
	local rowH = math.max(L.SLOT * 0.6, Theme.fs(12.5) * 1.1 + Theme.fs(9.5) * 1.3) + 10
	for i, id in StandIn.order do
		local it = StandIn.ITEMS[id]
		local count = StandIn.bag[id] or 0
		if it.kind ~= "catch" or count <= 0 then
			sellPicked[id] = nil
			continue
		end
		n += 1
		local on = sellPicked[id] == true
		if on then
			total += (it.value or 0) * count
		end
		local rc = Theme.RARITY[it.rarity] or Theme.C.ink
		local row = Theme.frame(rows, id, UDim2.new(1, 0, 0, rowH))
		row.LayoutOrder = i
		row.BackgroundColor3 = if on then Theme.C.gold else Color3.new(1, 1, 1)
		row.BackgroundTransparency = if on then 0.78 else 0.88
		Theme.corner(row, 10)
		Theme.stroke(row, if on then Theme.C.gold else Theme.C.edge, if on then 2 else 1, if on then 0 else 0.5)
		local box = Theme.frame(row, "Box", UDim2.fromOffset(16, 16), UDim2.new(0, 7, 0.5, -8))
		box.BackgroundColor3 = Theme.C.gold
		box.BackgroundTransparency = if on then 0 else 1
		Theme.corner(box, 5)
		if not on then
			Theme.stroke(box, Color3.fromRGB(234, 248, 255), 1.5, 0.45)
		else
			local a = Theme.frame(box, "Short", UDim2.fromOffset(5, 2.2), UDim2.fromOffset(3, 8))
			a.Rotation = 45
			a.BackgroundColor3 = Color3.fromRGB(58, 42, 0)
			a.BackgroundTransparency = 0
			local b = Theme.frame(box, "Long", UDim2.fromOffset(9, 2.2), UDim2.fromOffset(5, 6.5))
			b.Rotation = -50
			b.BackgroundColor3 = Color3.fromRGB(58, 42, 0)
			b.BackgroundTransparency = 0
		end
		local artW, artH = L.SLOT * 0.72, L.SLOT * 0.6
		itemIcon(row, id, UDim2.fromOffset(artW, artH)).Position = UDim2.new(0, 31, 0.5, -artH / 2)
		local x = 31 + artW + 8
		local name = Theme.text(row, "Name", StandIn.name(id), 12.5, true, rc, 1, 1.5)
		name.Position = UDim2.new(0, x, 0.5, -(Theme.fs(12.5) * 1.1 + Theme.fs(9.5) * 1.3) / 2)
		name.Size = UDim2.new(1, -(x + 150), 0, Theme.fs(12.5) * 1.1)
		Theme.whole(name)
		local small = Theme.text(
			row,
			"Rarity",
			(StandIn.RARITY_NAMES[it.rarity] or "") .. (if count > 1 then ", x" .. count else ""),
			9.5,
			false,
			Theme.C.inkDim,
			1
		)
		small.Position = UDim2.new(0, x, 0.5, -(Theme.fs(12.5) * 1.1 + Theme.fs(9.5) * 1.3) / 2 + Theme.fs(12.5) * 1.1)
		small.Size = UDim2.new(1, -(x + 150), 0, Theme.fs(9.5) * 1.3)
		local kg = Theme.text(row, "Weight", string.format("%.1f kg", it.kg or 0), 10.5, false, Theme.C.inkDim, 1)
		kg.TextXAlignment = Enum.TextXAlignment.Right
		kg.AnchorPoint = Vector2.new(1, 0.5)
		kg.Position = UDim2.new(1, -100, 0.5, 0)
		kg.Size = UDim2.fromOffset(60, Theme.fs(10.5) + 2)
		local value = Theme.text(row, "Value", "$" .. Rail.commas((it.value or 0) * count), 12, false, Theme.C.gold, 1)
		value.FontFace = Theme.BODY_BLACK
		value.TextXAlignment = Enum.TextXAlignment.Right
		value.AnchorPoint = Vector2.new(1, 0.5)
		value.Position = UDim2.new(1, -10, 0.5, 0)
		value.Size = UDim2.fromOffset(84, Theme.fs(12) + 2)
		local coin = Theme.icon(row, "Coin", "cash", UDim2.fromOffset(22, 18))
		coin.AnchorPoint = Vector2.new(1, 0.5)
		coin.Position = UDim2.new(1, -10 - (#value.Text * Theme.fs(7.2)) - 4, 0.5, 0)
		Press.bind(row, {
			scale = row,
			quiet = true,
			tap = function()
				Sfx.play(if on then "ui.off" else "ui.on")
				sellPicked[id] = if on then nil else true
				Windows.refresh()
			end,
			hold = function()
				Popups.card(row, { item = id, stats = StandIn.stats(id) })
			end,
		})
	end
	if n == 0 then
		local none = Theme.text(rows, "None", "no catches to sell yet.", 12, false, Theme.C.inkDim)
		none.FontFace = BOLD
	end
	local foot = Theme.frame(body, "Footer", UDim2.new(1, 0, 0, footH), UDim2.new(0, 0, 1, -footH))
	local fl = list(foot, 8, true)
	fl.VerticalAlignment = Enum.VerticalAlignment.Center
	fl.HorizontalAlignment = Enum.HorizontalAlignment.Right
	local count = 0
	for _ in sellPicked do
		count += 1
	end
	-- "picked 2 for" and what they come to, bigger, bold and gold: two labels side by side, since text held at its
	-- size ignores a `<font size>` inside it (TextHold).
	local sum = Theme.frame(foot, "Total", UDim2.new(1, -300, 1, 0))
	sum.LayoutOrder = 0
	list(sum, 4, true).VerticalAlignment = Enum.VerticalAlignment.Center
	local picked = Theme.text(sum, "Picked", string.format("picked %d for", count), 12, false, Theme.C.inkDim, 1)
	picked.AutomaticSize = Enum.AutomaticSize.X
	picked.Size = UDim2.fromScale(0, 1)
	local worth = Theme.text(sum, "Worth", "$" .. Rail.commas(total), 14, false, GOLD, 1)
	worth.FontFace = BOLD
	worth.AutomaticSize = Enum.AutomaticSize.X
	worth.Size = UDim2.fromScale(0, 1)
	worth.LayoutOrder = 1
	local sellSome = pill(foot, "SellPicked", "sell picked", "coin", 1)
	if count == 0 then
		sellSome.BackgroundTransparency = 0.55
	end
	Press.bind(sellSome, {
		tap = function()
			local ids = {}
			for id in sellPicked do
				table.insert(ids, id)
			end
			if #ids == 0 then
				Sfx.play("ui.refuse")
				Press.shake(sellSome)
				Alerts.show("pick some catches first", "warn")
				return
			end
			Popups.confirm(
				"sell these?",
				string.format("sell %d catch%s for $%s?", #ids, if #ids == 1 then "" else "es", Rail.commas(total)),
				"sell $" .. Rail.commas(total),
				function()
					earnedAt(sellSome)
					local made = StandIn.sell(ids)
					table.clear(sellPicked)
					Haptics.done()
					Alerts.show(string.format("sold %d for $%s", #ids, Rail.commas(made)), "gold")
					Windows.refresh()
				end
			)
		end,
	})
	local sellAll = pill(foot, "SellAll", "hold to sell all", "close", 2)
	local fill = holdFill(sellAll)
	-- everything that can be sold, and what it comes to
	local function everything(): ({ string }, number)
		local ids, worth = {}, 0
		for _, id in StandIn.order do
			local it = StandIn.ITEMS[id]
			local n = StandIn.bag[id] or 0
			if it.kind == "catch" and n > 0 then
				table.insert(ids, id)
				worth += (it.value or 0) * n
			end
		end
		return ids, worth
	end
	local function sellEverything()
		local ids = everything()
		earnedAt(sellAll)
		local made = StandIn.sell(ids)
		table.clear(sellPicked)
		if made <= 0 then
			-- nothing sold: the sound follows the outcome, a refusal, not coins
			Sfx.play("ui.refuse")
		else
			Haptics.done()
		end
		Alerts.show(string.format("sold %d catches for $%s", #ids, Rail.commas(made)), "gold")
		Windows.refresh()
	end
	Press.bind(sellAll, {
		fill = fill,
		holdTime = 1.2,
		noRightClick = true,
		-- holding sells everything at once; a tap asks first, so selling all never needs a hold
		tap = function()
			local ids, worth = everything()
			if #ids == 0 then
				Press.shake(sellAll)
				Alerts.show("no catches to sell yet", "warn")
				return
			end
			Popups.confirm(
				"sell everything?",
				string.format("sell all %d catch%s for $%s?", #ids, if #ids == 1 then "" else "es", Rail.commas(worth)),
				"sell $" .. Rail.commas(worth),
				sellEverything
			)
		end,
		hold = sellEverything,
	})
end

-- Field Guide ----------------------------------------------------------------------------------------------------

-- The share found over a violet bar, the creatures as cards (unknown ones in black), and a note for the tapped one.
local function guide(body: Frame, _tab: string?)
	local L = HudConfig.L
	local known = 0
	for _, c in StandIn.GUIDE do
		if c.known then
			known += 1
		end
	end
	local topH = Theme.fs(12) + 4
	local top = Theme.frame(body, "Found", UDim2.new(1, 0, 0, topH))
	local label = Theme.text(
		top,
		"Share",
		string.format("%d%% found", math.floor(known / #StandIn.GUIDE * 100)),
		12,
		false,
		Theme.C.inkDim,
		1
	)
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, topH)
	local labelW = Theme.fs(12) * 6
	local track = well(top, "Bar", UDim2.new(1, -(labelW + 10), 0, 8), UDim2.new(0, labelW + 10, 0.5, -4), 4)
	track.ClipsDescendants = true
	local fill = Theme.frame(track, "Fill", UDim2.fromScale(known / #StandIn.GUIDE, 1))
	fill.BackgroundColor3 = Color3.new(1, 1, 1)
	fill.BackgroundTransparency = 0
	local fg = Theme.vertical(fill, { Color3.fromRGB(125, 99, 230), Theme.C.violet })
	fg.Rotation = 0
	Theme.corner(fill, 4)
	local noteH = math.ceil(Theme.fs(11.5) * 1.3 * 2)
	local grid = scroller(body, "Cards", UDim2.new(1, 0, 1, -(topH + 8 + noteH + 8)), UDim2.fromOffset(0, topH + 8))
	local g = Instance.new("UIGridLayout")
	g.CellPadding = UDim2.fromOffset(6, 6)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = grid
	local cellW = L.SLOT * 1.35
	local cellH = 6 + L.SLOT * 0.85 + 3 + Theme.fs(10.5) * 1.1 + 6
	do
		local w = (L.WINDOW_SIZE.X - 28) - 8
		local n = math.max(1, math.floor((w + 6) / (cellW + 6)))
		g.CellSize = UDim2.fromOffset(math.floor((w - 6 * (n - 1)) / n), cellH)
	end
	local note = Theme.text(body, "Note", guideNote, 11.5, false, Theme.C.inkDim, 1)
	note.FontFace = Theme.BODY_BLACK
	note.RichText = true
	note.Position = UDim2.new(0, 0, 1, -noteH)
	note.Size = UDim2.new(1, 0, 0, noteH)
	note.TextWrapped = true
	note.TextYAlignment = Enum.TextYAlignment.Top
	for i, c in StandIn.GUIDE do
		local card = Theme.frame(grid, c.key, UDim2.new())
		card.LayoutOrder = i
		cardFill(card)
		Theme.corner(card, 10)
		Theme.stroke(card)
		local ring = Theme.frame(card, "Ring", UDim2.new(1, -2, 1, -2), UDim2.fromOffset(1, 1))
		Theme.corner(ring, 9)
		Theme.stroke(ring, Theme.C.violet, 1.5, if c.fresh then 0 else 0.6)
		local icon = Theme.icon(card, "Icon", c.key, UDim2.new(0.88, 0, 0, L.SLOT * 0.85))
		icon.AnchorPoint = Vector2.new(0.5, 0)
		icon.Position = UDim2.new(0.5, 0, 0, 6)
		icon.ZIndex = 3
		if not c.known then
			icon.ImageColor3 = Color3.new(0, 0, 0)
			icon.ImageTransparency = 0.55
		end
		local name = Theme.text(
			card,
			"Name",
			if c.known then c.name else "???",
			10.5,
			false,
			if c.known then nil else Theme.C.inkDim,
			1
		)
		name.FontFace = Theme.BODY_BLACK
		name.TextXAlignment = Enum.TextXAlignment.Center
		name.Position = UDim2.new(0, 2, 1, -(6 + Theme.fs(10.5) * 1.1))
		name.Size = UDim2.new(1, -4, 0, Theme.fs(10.5) * 1.1)
		Theme.whole(name)
		c.fresh = false
		Press.bind(card, {
			tip = function()
				return if c.known then c.name else "???"
			end,
			tap = function()
				guideNote = if c.known
					then string.format('<font color="#FFFFFF">%s</font> %s', c.name, c.hint)
					else string.format('<font color="#FFFFFF">???</font> try %s', c.hint)
				note.Text = guideNote
			end,
			hold = function()
				Popups.card(card, { title = if c.known then c.name else "???", lines = { c.hint } })
			end,
		})
	end
end

-- Settings -------------------------------------------------------------------------------------------------------

-- Tells the water how see-through the sea and its whitecaps are, through the player's attributes.
local function seaLook()
	local player = Players.LocalPlayer
	if player then
		player:SetAttribute("SeaTransparency", Panes.seaTransparency)
		player:SetAttribute("WhitecapTransparency", Panes.whitecapTransparency)
	end
end

-- Rows (the mockup's .set-row): reduce motion and vibration as switches, and the HUD's size as a slider from 85 to
-- 115%, its images where there's a choice of them, then the sounds, the sea and the graphics. They scroll, as a
-- phone's window is shorter than eight rows.
local function settings(body: Frame, _tab: string?)
	local wrap = scroller(body, "Rows", UDim2.fromScale(1, 1))
	local size = Instance.new("UISizeConstraint")
	size.MaxSize = Vector2.new(520, math.huge)
	size.Parent = wrap
	wrap.AnchorPoint = Vector2.new(0.5, 0)
	wrap.Position = UDim2.fromScale(0.5, 0)
	list(wrap, 8)
	local nameH, valueH = Theme.fs(13) * 1.2, Theme.fs(11) * 1.3
	local rowH = 16 + math.max(24, nameH + valueH)
	-- A row: its name on the left and, with `valued`, its value under the name, smaller and dimmer. Two labels, not
	-- one with a smaller `<font size>` in it: text held at its size ignores that (TextHold).
	local function row(name: string, order: number, valued: boolean?): (Frame, TextLabel, TextLabel?)
		local r = Theme.frame(wrap, if valued then "" else name, UDim2.new(1, 0, 0, rowH))
		r.LayoutOrder = order
		r.BackgroundColor3 = Color3.new(1, 1, 1)
		r.BackgroundTransparency = 0.88
		Theme.corner(r, 12)
		Theme.stroke(r, Theme.C.edge, 1, 0.5)
		local t = Theme.text(r, "Label", name, 13, false, nil, 1)
		t.Position = UDim2.fromOffset(12, 0)
		t.Size = UDim2.fromScale(0.5, 1)
		local v: TextLabel? = nil
		if valued then
			local top = (rowH - nameH - valueH) / 2
			t.Position = UDim2.fromOffset(12, top)
			t.Size = UDim2.new(0.5, 0, 0, nameH)
			local value = Theme.text(r, "Value", "", 11, false, Theme.C.inkDim, 1)
			value.Position = UDim2.fromOffset(12, top + nameH)
			value.Size = UDim2.new(0.5, 0, 0, valueH)
			v = value
		end
		return r, t, v
	end
	-- A switch row: the whole row is its button. Its knob slides across and its track lights green as it's flipped
	-- (SWITCH_TIME), and what it does follows once the knob is there, as the reduce-motion switch builds the whole HUD
	-- again.
	local function switchRow(name: string, key: string, order: number, get: () -> boolean, set: (boolean) -> ())
		local r = row(name, order)
		r.Name = key
		local track = Theme.frame(r, "Switch", UDim2.fromOffset(42, 24), UDim2.new(1, -54, 0.5, -12))
		track.BackgroundColor3 = Theme.C.well
		track.BackgroundTransparency = 0.5
		Theme.corner(track)
		Theme.stroke(track, Color3.fromRGB(150, 230, 255), 1, 0.8)
		local lit = Theme.frame(track, "On", UDim2.fromScale(1, 1))
		lit.BackgroundColor3 = Color3.new(1, 1, 1)
		lit.BackgroundTransparency = if get() then 0 else 1
		Theme.vertical(lit, { Theme.C.go1, Theme.C.go2 })
		Theme.corner(lit)
		local knob = Theme.frame(track, "Knob", UDim2.fromOffset(18, 18), UDim2.fromOffset(if get() then 21 else 3, 3))
		knob.BackgroundColor3 = Color3.new(1, 1, 1)
		knob.BackgroundTransparency = 0
		knob.ZIndex = 2
		Theme.vertical(knob, { Color3.new(1, 1, 1), Color3.fromRGB(185, 216, 227) })
		Theme.corner(knob)
		Press.bind(r, {
			scale = track,
			quiet = true,
			tap = function()
				local on = not get()
				Sfx.play(if on then "ui.on" else "ui.off")
				Haptics.click()
				local info = TweenInfo.new(HudConfig.SWITCH_TIME, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
				if Theme.reduce then
					knob.Position = UDim2.fromOffset(if on then 21 else 3, 3)
					lit.BackgroundTransparency = if on then 0 else 1
					set(on)
					return
				end
				TweenService:Create(knob, info, { Position = UDim2.fromOffset(if on then 21 else 3, 3) }):Play()
				TweenService:Create(lit, info, { BackgroundTransparency = if on then 0 else 1 }):Play()
				task.delay(HudConfig.SWITCH_TIME, function()
					if get() ~= on then
						set(on)
					end
				end)
			end,
		})
		return r
	end
	switchRow("reduce motion", "ReduceMotion", 1, function(): boolean
		return Panes.reduceMotion
	end, function(on: boolean)
		Panes.reduceMotion = on
		Panes.setReduceMotion(on)
	end)
	switchRow("vibration", "Vibration", 2, function(): boolean
		return Haptics.on
	end, function(on: boolean)
		Haptics.on = on
		if on then
			Haptics.click()
		end
	end)
	local pct = math.floor(Panes.hudSize * 100 + 0.5)
	local sizeRow, _, sizeValue = row("HUD size", 3, true)
	local function caption(p: number)
		(sizeValue :: TextLabel).Text = string.format("%d%%", p)
	end
	caption(pct)
	-- the slider: a track, its filled part and a knob, dragged or tapped along
	local track = Theme.frame(sizeRow, "Slider", UDim2.new(0.42, 0, 0, 6), UDim2.new(0.58, -12, 0.5, -3))
	track.BackgroundColor3 = Theme.C.well
	track.BackgroundTransparency = 0.3
	Theme.corner(track)
	local filled = Theme.frame(track, "Filled", UDim2.fromScale((pct - 85) / 30, 1))
	filled.BackgroundColor3 = Theme.C.aqua
	filled.BackgroundTransparency = 0
	Theme.corner(filled)
	local thumb = Theme.frame(track, "Knob", UDim2.fromOffset(16, 16))
	thumb.AnchorPoint = Vector2.new(0.5, 0.5)
	thumb.Position = UDim2.fromScale((pct - 85) / 30, 0.5)
	thumb.BackgroundColor3 = Color3.new(1, 1, 1)
	thumb.BackgroundTransparency = 0
	Theme.corner(thumb)
	Theme.stroke(thumb, Theme.C.stroke, 1.5)
	local hit = Instance.new("TextButton")
	hit.Name = "Hit"
	hit.Text = ""
	hit.BackgroundTransparency = 1
	hit.Size = UDim2.new(1, 16, 0, 28)
	hit.Position = UDim2.new(0, -8, 0.5, -14)
	hit.Parent = track
	local sliding: InputObject? = nil
	local function at(x: number)
		local share = math.clamp((x - track.AbsolutePosition.X) / math.max(1, track.AbsoluteSize.X), 0, 1)
		local p = 85 + math.floor(share * 6 + 0.5) * 5
		filled.Size = UDim2.fromScale((p - 85) / 30, 1)
		thumb.Position = UDim2.fromScale((p - 85) / 30, 0.5)
		caption(p)
		if p / 100 ~= Panes.hudSize then
			Panes.hudSize = p / 100
			Sfx.play("ui.notch")
			Haptics.click()
			Panes.setHudSize(Panes.hudSize)
		end
	end
	hit.InputBegan:Connect(function(input: InputObject)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch then
			sliding = input
			at(input.Position.X)
		end
	end)
	local moved = UserInputService.InputChanged:Connect(function(input: InputObject)
		if sliding and (input == sliding or input.UserInputType == Enum.UserInputType.MouseMovement) then
			at(input.Position.X)
		end
	end)
	local ended = UserInputService.InputEnded:Connect(function(input: InputObject)
		if sliding and (input == sliding or input.UserInputType == Enum.UserInputType.MouseButton1) then
			sliding = nil
		end
	end)
	track.Destroying:Connect(function()
		moved:Disconnect()
		ended:Disconnect()
	end)

	-- A stepper on a row, where a slider would be: what's chosen in the middle of a dark well, and an arrow at each end
	-- to step through the choices (the graphics row's, and the HUD images').
	local function stepperOn(r: Frame): (Frame, TextLabel, TextLabel, TextLabel)
		local stepper = Theme.frame(r, "Stepper", UDim2.new(0.42, 0, 0, 28), UDim2.new(0.58, -12, 0.5, -14))
		stepper.BackgroundColor3 = Theme.C.well
		stepper.BackgroundTransparency = 0.3
		Theme.corner(stepper)
		Theme.stroke(stepper, Color3.fromRGB(150, 230, 255), 1, 0.8)
		local choiceText = Theme.text(stepper, "Choice", "", 12, false, nil, 1)
		choiceText.Size = UDim2.new(1, -56, 1, 0)
		choiceText.Position = UDim2.fromOffset(28, 0)
		choiceText.TextXAlignment = Enum.TextXAlignment.Center
		local function arrow(name: string, glyph: string, left: boolean): TextLabel
			local a = Theme.text(stepper, name, glyph, 15, true, nil, 1)
			a.Size = UDim2.new(0, 28, 1, 0)
			a.Position = if left then UDim2.fromOffset(0, 0) else UDim2.new(1, -28, 0, 0)
			a.TextXAlignment = Enum.TextXAlignment.Center
			return a
		end
		return stepper, choiceText, arrow("Less", "‹", true), arrow("More", "›", false)
	end

	-- HUD images (2026-11-21, the user: "lemme turn on the smaller sheets on mobile as a setting"): sharp, the sheets
	-- the HUD's bubbles and icons were drawn for, or small, the same sheets at half their size, a quarter of the memory
	-- and less sharp (ui.md, Small sheets). The row is here only where a small sheet can be drawn (one is uploaded):
	-- with none there's nothing to choose. It sets the player's HudSheets attribute, which Hud watches: the HUD is built
	-- again from the other set, this window with it. A set already drawn stays in memory until Roblox lets it go, and
	-- the setting isn't kept between sessions, so what this saves in the session it's flipped in isn't known.
	if Bubbles.hasSmall() or Theme.hasSmall() then
		local SETS = { "sharp", "small" }
		local SAYS = { "full detail", "less detail, for memory" }
		local own = Players.LocalPlayer
		local imagesRow, _, imagesValue = row("HUD images", 4, true)
		imagesRow.Name = "HudImages"
		local stepper, choiceText, less, more = stepperOn(imagesRow)
		-- (its words are short and fixed, and fit their boxes whole at every size the rows are drawn, as the graphics
		-- row's longer ones do: nothing is cut short)
		local value = imagesValue :: TextLabel
		-- 1 is sharp, 2 small: what the player's own attribute says, else what Hud chose from the place's
		local function choice(): number
			local held = if own then own:GetAttribute("HudSheets") else nil
			if held == "small" then
				return 2
			elseif held == "sharp" then
				return 1
			end
			return if Panes.smallSheets then 2 else 1
		end
		local function say()
			local c = choice()
			choiceText.Text = SETS[c]
			value.Text = SAYS[c]
			less.TextTransparency = if c == 1 then 0.6 else 0
			more.TextTransparency = if c == #SETS then 0.6 else 0
		end
		say()
		local function step(by: number)
			local c = choice()
			local wanted = math.clamp(c + by, 1, #SETS)
			if wanted == c then
				Press.shake(stepper)
				return
			end
			if own then
				own:SetAttribute("HudSheets", SETS[wanted])
			end
			Sfx.play("ui.notch")
			Haptics.click()
			say()
		end
		Press.bind(less, {
			tap = function()
				step(-1)
			end,
			pad = HudConfig.ACTION_PAD,
		})
		Press.bind(more, {
			tap = function()
				step(1)
			end,
			pad = HudConfig.ACTION_PAD,
		})
	end

	-- Sound: three more sliders like it, 0 to 100% in tenths, one tick a notch; the sea's two in twentieths.
	local function volume(label: string, order: number, get: () -> number, set: (number) -> (), notches: number?)
		local steps = notches or 10
		local r, _, v = row(label, order, true)
		local function say(p: number)
			(v :: TextLabel).Text = string.format("%d%%", p)
		end
		local p0 = math.floor(get() * 100 + 0.5)
		say(p0)
		local bar = Theme.frame(r, "Slider", UDim2.new(0.42, 0, 0, 6), UDim2.new(0.58, -12, 0.5, -3))
		bar.BackgroundColor3 = Theme.C.well
		bar.BackgroundTransparency = 0.3
		Theme.corner(bar)
		local done = Theme.frame(bar, "Filled", UDim2.fromScale(p0 / 100, 1))
		done.BackgroundColor3 = Theme.C.aqua
		done.BackgroundTransparency = 0
		Theme.corner(done)
		local knob = Theme.frame(bar, "Knob", UDim2.fromOffset(16, 16))
		knob.AnchorPoint = Vector2.new(0.5, 0.5)
		knob.Position = UDim2.fromScale(p0 / 100, 0.5)
		knob.BackgroundColor3 = Color3.new(1, 1, 1)
		knob.BackgroundTransparency = 0
		Theme.corner(knob)
		Theme.stroke(knob, Theme.C.stroke, 1.5)
		local area = Instance.new("TextButton")
		area.Name = "Hit"
		area.Text = ""
		area.BackgroundTransparency = 1
		area.Size = UDim2.new(1, 16, 0, 28)
		area.Position = UDim2.new(0, -8, 0.5, -14)
		area.Parent = bar
		local dragging: InputObject? = nil
		local function to(x: number)
			local share = math.clamp((x - bar.AbsolutePosition.X) / math.max(1, bar.AbsoluteSize.X), 0, 1)
			local p = math.floor(share * steps + 0.5) * 100 // steps
			done.Size = UDim2.fromScale(p / 100, 1)
			knob.Position = UDim2.fromScale(p / 100, 0.5)
			say(p)
			if p / 100 ~= get() then
				set(p / 100)
				Sfx.play("ui.notch")
				Haptics.click()
			end
		end
		area.InputBegan:Connect(function(input: InputObject)
			local kind = input.UserInputType
			if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch then
				dragging = input
				to(input.Position.X)
			end
		end)
		local changed = UserInputService.InputChanged:Connect(function(input: InputObject)
			if dragging and (input == dragging or input.UserInputType == Enum.UserInputType.MouseMovement) then
				to(input.Position.X)
			end
		end)
		local stopped = UserInputService.InputEnded:Connect(function(input: InputObject)
			if dragging and (input == dragging or input.UserInputType == Enum.UserInputType.MouseButton1) then
				dragging = nil
			end
		end)
		bar.Destroying:Connect(function()
			changed:Disconnect()
			stopped:Disconnect()
		end)
	end
	local function apply()
		Sfx.setVolumes(Panes.effectsVolume, Panes.interfaceVolume)
	end
	volume("sound effects", 5, function(): number
		return Panes.effectsVolume
	end, function(v: number)
		Panes.effectsVolume = v
		apply()
	end)
	volume("interface sounds", 6, function(): number
		return Panes.interfaceVolume
	end, function(v: number)
		Panes.interfaceVolume = v
		apply()
	end)
	volume("music", 7, function(): number
		return Panes.musicVolume
	end, function(v: number)
		Panes.musicVolume = v
		Music.setVolume(v)
	end)
	-- The sea: how see-through its water and its whitecaps are.
	volume("sea transparency", 8, function(): number
		return Panes.seaTransparency
	end, function(v: number)
		Panes.seaTransparency = v
		seaLook()
	end, 20)
	volume("whitecap transparency", 9, function(): number
		return Panes.whitecapTransparency
	end, function(v: number)
		Panes.whitecapTransparency = v
		seaLook()
	end, 20)

	-- Graphics (2026-11-12, the user: "add automatic graphics settings based on the players device and its
	-- performance"): auto, where the game picks its quality level from the device, its frame rate and its memory
	-- (Quality, wiki/systems/rendering.md), or one of the four levels held, stepped through with the arrows. The
	-- player's QualityLevel attribute holds a level, and nil is auto. The line under the name says what auto has
	-- picked (the pace, which the frame rate picks: the player's QualityPace), and when memory holds part of it lower
	-- ("saving memory": avatars, far art, the sea and shadows drawn at a lower level, while everything still moves at
	-- the one named; until 2026-11-23 memory held the whole level down and the line named that one, "for memory").
	local player = Players.LocalPlayer
	-- admins only: the admin panel and its button in the top row, shown or not (the user, 2026-11-14: "let admins have a
	-- setting to disable seeing it"; the player's AdminHidden, which the panel watches)
	if Admin.allowed(Players.LocalPlayer) then
		switchRow("admin panel", "AdminPanel", 11, function(): boolean
			return Players.LocalPlayer:GetAttribute("AdminHidden") ~= true
		end, function(on: boolean)
			Players.LocalPlayer:SetAttribute("AdminHidden", not on)
		end)
	end
	local CHOICES = { "auto", "low", "medium", "high", "max" }
	local graphicsRow, _, graphicsValue = row("graphics", 10, true)
	graphicsRow.Name = "Graphics"
	local stepper, choiceText, less, more = stepperOn(graphicsRow)
	-- 1 is auto; 2 to 5 are levels 0 to 3.
	local function choice(): number
		local held = if player then player:GetAttribute("QualityLevel") else nil
		return if type(held) == "number" then math.clamp(math.floor(held + 0.5), 0, 3) + 2 else 1
	end
	local function say()
		local c = choice()
		choiceText.Text = CHOICES[c]
		local pace: any = if player then player:GetAttribute("QualityPace") else nil
		if type(pace) ~= "number" then
			pace = if player then player:GetAttribute("QualityNow") else nil
		end
		local level = if type(pace) == "number" then math.clamp(pace, 0, 3) else 3
		local memory = player ~= nil and player:GetAttribute("QualityMemory") == true
		local value = graphicsValue :: TextLabel
		if c == 1 then
			value.Text = "picking " .. CHOICES[level + 2] .. (if memory then ", saving memory" else "")
		else
			value.Text = if memory then "held, saving memory" else "held"
		end
		less.TextTransparency = if c == 1 then 0.6 else 0
		more.TextTransparency = if c == #CHOICES then 0.6 else 0
	end
	say()
	if player then
		local watching = {
			player:GetAttributeChangedSignal("QualityNow"):Connect(say),
			player:GetAttributeChangedSignal("QualityPace"):Connect(say),
			player:GetAttributeChangedSignal("QualityMemory"):Connect(say),
			player:GetAttributeChangedSignal("QualityLevel"):Connect(say),
		}
		graphicsRow.Destroying:Connect(function()
			for _, connection in watching do
				connection:Disconnect()
			end
		end)
	end
	local function step(by: number)
		local c = choice()
		local wanted = math.clamp(c + by, 1, #CHOICES)
		if wanted == c then
			Press.shake(stepper)
			return
		end
		if player then
			player:SetAttribute("QualityLevel", if wanted == 1 then nil else wanted - 2)
		end
		Sfx.play("ui.notch")
		Haptics.click()
		say()
	end
	Press.bind(less, {
		tap = function()
			step(-1)
		end,
		pad = HudConfig.ACTION_PAD,
	})
	Press.bind(more, {
		tap = function()
			step(1)
		end,
		pad = HudConfig.ACTION_PAD,
	})
end

-- The Aquarium (STAND-IN until it's designed; the user asked for its button on 2026-11-12): a tank of the fish among
-- your catches, each where a seed from its id puts it, and a line saying what's to come.
local function aquarium(body: Frame)
	local L = HudConfig.L
	local noteH = Theme.fs(11.5) * 1.3 + 4
	local tank = Theme.frame(body, "Tank", UDim2.new(1, 0, 1, -(noteH + 8)))
	tank.BackgroundColor3 = Color3.new(1, 1, 1)
	tank.BackgroundTransparency = 0
	tank.ClipsDescendants = true
	Theme.vertical(tank, { Color3.fromRGB(70, 214, 236), Color3.fromRGB(16, 102, 178), Color3.fromRGB(8, 46, 112) })
	Theme.corner(tank, 14)
	Theme.stroke(tank)
	-- the sand along its floor
	local sand = Theme.frame(tank, "Sand", UDim2.fromScale(1, 0.14), UDim2.fromScale(0, 0.86))
	sand.BackgroundColor3 = Color3.fromRGB(226, 208, 160)
	sand.BackgroundTransparency = 0.15
	local fish = {}
	for _, id in StandIn.order do
		local it = StandIn.ITEMS[id]
		if it and it.kind == "catch" and (StandIn.bag[id] or 0) > 0 and id ~= "tooth" then
			table.insert(fish, id)
		end
	end
	local size = L.SLOT * 0.95
	local perRow = math.max(1, math.ceil(#fish / 2))
	for i, id in fish do
		local it = StandIn.ITEMS[id]
		-- two loose rows, each fish nudged by a seed from its name, so it's in the same spot each time
		local seed = 0
		for k = 1, #id do
			seed = (seed * 31 + string.byte(id, k)) % 9973
		end
		local col, row = (i - 1) % perRow, (i - 1) // perRow
		local x = (col + 0.5) / perRow + 0.035 * ((seed % 21) / 10 - 1)
		local y = 0.24 + 0.34 * row + (if col % 2 == 0 then -0.05 else 0.05) + 0.03 * (((seed // 21) % 11) / 5 - 1)
		local icon = Theme.icon(tank, id, it.icon or id, UDim2.fromOffset(size, size))
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(x, y)
		icon.ZIndex = 3 + i
	end
	local note = Theme.text(
		body,
		"Note",
		if #fish > 0
			then string.format("%d fish from your catches. keeping and showing them off comes later.", #fish)
			else "no fish yet. keeping and showing off your catches comes later.",
		11.5,
		false,
		Theme.C.inkDim,
		1
	)
	note.FontFace = Theme.BODY_BLACK
	note.Position = UDim2.new(0, 0, 1, -noteH)
	note.Size = UDim2.new(1, 0, 0, noteH)
	note.TextWrapped = true
end

function Panes.register()
	seaLook()
	-- the Field Guide is the backpack's last tab (the user, 2026-11-14: "Move the guide into the backpack"); it was its
	-- own window, opened from a button beside Settings
	Windows.register("bag", {
		title = "Backpack",
		icon = "backpack",
		tabs = { "all", "catches", "gear", "guide" },
		build = function(body: Frame, tab: string?)
			if tab == "guide" then
				guide(body, nil)
			else
				backpack(body, tab)
			end
		end,
		sub = function()
			return string.format("%d / %d", StandIn.count(), StandIn.CAPACITY)
		end,
	})
	Windows.register("shop", { title = "Shop", icon = "shop", build = shop })
	Windows.register("sell", { title = "Sell", icon = "cash", build = sellPane })
	Windows.register("aquarium", { title = "Aquarium", icon = "reef-fish", build = aquarium })
	-- deep ocean, as the other windows (the user, 2026-11-14: "make the settings menu have the ocean"); it was a glass
	-- tablet that day
	Windows.register("settings", { title = "Settings", icon = "gear", build = settings })
end

return Panes
