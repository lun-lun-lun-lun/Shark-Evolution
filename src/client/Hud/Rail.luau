--!strict
-- Spec: wiki/systems/ui.md (HUD v2: layout, Icons; The menu buttons)
-- The HUD's menu buttons (the user, 2026-11-12, moving them off the rail down the left edge):
--   - Shop, Aquarium and Sell at the top centre, where the compass was: big orbs in their own colours, ringed in gold
--     and lit by a glow, their names under them, so they read as the main buttons (bubbles since 2026-11-14);
--   - Settings at the top left with its name beside its cog (the Guide was beside it until 2026-11-14, when it went
--     into the backpack as its last tab);
--   - the Backpack, an orb just left of the hotbar;
--   - the cash counter at the top right, whose + opens the shop. Cash is STAND-IN (StandIn).
-- Hud places them all (Hud.fit, placeTop, placeBottom). The Aquarium's window is a stand-in too (Panes).

local TweenService = game:GetService("TweenService")

local Bubbles = require(script.Parent.Bubbles)
local Flyers = require(script.Parent.Flyers)
local HudConfig = require(script.Parent.HudConfig)
local Popups = require(script.Parent.Popups)
local Press = require(script.Parent.Press)
local StandIn = require(script.Parent.StandIn)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))

local Rail = {}

-- The HUD sets these: a button's tap opens its window or closes it if it's open (`open`); "show me" only opens it.
Rail.open = function(_name: string, _from: GuiObject) end
Rail.show = function(_name: string, _from: GuiObject) end

type MenuItem = { key: string, label: string, icon: string, hue: Color3, big: boolean? }

local buttons: { [string]: GuiObject } = {}
local pip: Frame
local cashLabel: TextLabel
local wallet: GuiObject
local shownCash = StandIn.cash
local cashValue = Instance.new("NumberValue")

-- the Aquarium's orb: a sea teal between the shop's orange and the sell's gold
local AQUARIUM = Color3.fromRGB(22, 190, 200)

local MENU: { MenuItem } = {
	{ key = "shop", label = "Shop", icon = "shop", hue = Theme.C.shop },
	{ key = "aquarium", label = "Aquarium", icon = "reef-fish", hue = AQUARIUM, big = true },
	{ key = "sell", label = "Sell", icon = "cash", hue = Theme.C.sell },
}

local function info(key: string): string
	if key == "bag" then
		local known = 0
		for _, c in StandIn.GUIDE do
			if c.known then
				known += 1
			end
		end
		return string.format(
			"%d of %d spaces used, %d of %d creatures found",
			StandIn.count(),
			StandIn.CAPACITY,
			known,
			#StandIn.GUIDE
		)
	elseif key == "shop" then
		return if StandIn.shopSeen then "bait, gear and looks" else "new stock today"
	elseif key == "sell" then
		local v = StandIn.sellValue()
		return if v > 0 then string.format("your catches are worth $%d", v) else "no catches to sell"
	elseif key == "aquarium" then
		return "the catches you keep, to look at"
	end
	local known = 0
	for _, c in StandIn.GUIDE do
		if c.known then
			known += 1
		end
	end
	return string.format("%d of %d creatures found", known, #StandIn.GUIDE)
end

function Rail.button(key: string): GuiObject?
	return buttons[key]
end

local function commas(n: number): string
	local s = tostring(math.floor(n + 0.5))
	local out = string.reverse((string.gsub(string.reverse(s), "(%d%d%d)", "%1,")))
	return (string.gsub(out, "^,", ""))
end
Rail.commas = commas
cashValue.Changed:Connect(function(v: number)
	if cashLabel then
		cashLabel.Text = commas(v)
	end
end)

-- A tap opens its window; a hold (or a right-click) shows what's in it, with a button to open it. With `sink`, an
-- invisible button over it hears its presses, so none reaches the dimmed screen under it: the Backpack, lit with the
-- hotbar over an open window.
local function bindOpen(gui: GuiObject, key: string, label: string, scale: GuiObject?, sink: boolean?)
	Press.bind(gui, {
		scale = scale,
		pad = if sink then Vector2.zero else nil,
		tip = function()
			return label
		end,
		tap = function()
			Rail.open(key, gui)
		end,
		hold = function()
			Popups.card(gui, {
				title = label,
				lines = { info(key) },
				actions = {
					{
						label = "open",
						kind = "go",
						tap = function()
							Rail.show(key, gui)
						end,
					},
				},
			})
		end,
	})
end

-- One of the three big buttons at the top centre (Shop, Aquarium, Sell): an orb in its own colour with its icon
-- popping out and its name under it, as the rail's were, but bigger, ringed in gold and lit by a glow behind it, so
-- they read as the HUD's main buttons (the user, 2026-11-12: "Shop, sell, and aquarium need to look more important
-- than the other buttons").
local function menuButton(parent: Instance, r: MenuItem, order: number): Frame
	local L = HudConfig.L
	local size = if r.big then L.MENU_BIG else L.MENU_ORB
	local labelH = math.ceil(Theme.fs(12.5) * 1.1)
	local holder = Theme.frame(parent, r.label, UDim2.fromOffset(size + 14, size + 2 + labelH))
	holder.LayoutOrder = order
	local glow = Theme.icon(holder, "Glow", "glow", UDim2.fromOffset(size * 1.6, size * 1.6))
	glow.ScaleType = Enum.ScaleType.Stretch
	glow.AnchorPoint = Vector2.new(0.5, 0.5)
	glow.Position = UDim2.fromOffset((size + 14) / 2, size / 2)
	glow.ImageColor3 = r.hue:Lerp(Color3.new(1, 1, 1), 0.35)
	glow.ImageTransparency = 0.3
	glow.ZIndex = 0
	local orb: GuiObject
	if Bubbles.on then
		-- a bubble, its glow showing through it (ui.md, Bubble buttons)
		orb = Theme.frame(holder, "Orb", UDim2.fromOffset(size, size))
		Bubbles.round(orb, r.key)
	else
		orb = Theme.orb(holder, "Orb", size, r.hue)
		-- the gold ring, just outside the orb's dark outline: polished brass since 2026-11-14
		local ring = Theme.frame(orb, "Gold", UDim2.new(1, 2, 1, 2), UDim2.fromOffset(-1, -1))
		Theme.corner(ring)
		local gold = Instance.new("UIStroke")
		gold.Color = Color3.new(1, 1, 1)
		gold.Thickness = 2.5
		gold.Parent = ring
		Theme.polish(gold, Theme.BRASS)
		ring.ZIndex = 2
	end
	orb.Position = UDim2.fromOffset(7, 0)
	local icon = Theme.icon(orb, "Icon", r.icon)
	Theme.popOut(icon, 1 - 10 / size)
	icon.ZIndex = 3
	local name = Theme.text(holder, "Name", r.label, 12.5, true, nil, 1, 1.5)
	name.TextXAlignment = Enum.TextXAlignment.Center
	name.Position = UDim2.fromOffset(-10, size + 2)
	name.Size = UDim2.new(1, 20, 0, labelH)
	buttons[r.key] = holder
	bindOpen(holder, r.key, r.label, orb)
	return holder
end

-- A chip in the top row (the mockup's .topbtn: its icon and its name, 12 px): Settings, and the Guide beside it. A
-- bubble where the bubble sheet is (ui.md, Bubble buttons), a gunmetal plate otherwise.
local function topChip(parent: Instance, name: string, icon: string, label: string): GuiObject
	local L = HudConfig.L
	local chip: GuiObject = if Bubbles.on
		then Bubbles.pill(parent, name, string.lower(name), UDim2.fromOffset(0, L.TOP_H))
		else Theme.metalChip(parent, name, UDim2.fromOffset(0, L.TOP_H))
	Theme.fitX(chip)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 7)
	pad.PaddingRight = UDim.new(0, 11)
	pad.Parent = chip
	local row = Instance.new("UIListLayout")
	row.FillDirection = Enum.FillDirection.Horizontal
	row.VerticalAlignment = Enum.VerticalAlignment.Center
	row.Padding = UDim.new(0, 5)
	row.SortOrder = Enum.SortOrder.LayoutOrder
	row.Parent = chip
	Theme.icon(chip, "Icon", icon, UDim2.fromOffset(26, 26))
	local text = Theme.text(chip, "Label", label, 12, true, nil, 1, 1.5)
	text.AutomaticSize = Enum.AutomaticSize.X
	text.Size = UDim2.fromOffset(0, Theme.fs(12) + 2)
	text.LayoutOrder = 1
	return chip
end

-- Built again with the HUD, for the layout in use (HudConfig.L). Hud places everything here.
function Rail.build(parent: Instance)
	local L = HudConfig.L
	buttons = {}

	-- Shop, Aquarium and Sell, side by side, their tops on the top row's
	local menu = Theme.frame(parent, "Menu", UDim2.fromOffset(0, L.MENU_BIG + 2 + math.ceil(Theme.fs(12.5) * 1.1)))
	menu.AutomaticSize = Enum.AutomaticSize.X
	menu.ZIndex = 2
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.Padding = UDim.new(0, L.MENU_GAP)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.VerticalAlignment = Enum.VerticalAlignment.Top
	list.Parent = menu
	for i, r in MENU do
		local holder = menuButton(menu, r, i)
		if r.key == "shop" then
			local orb = holder:FindFirstChild("Orb") :: Frame
			pip = Theme.frame(orb, "New", UDim2.fromOffset(13, 13), UDim2.new(1, -13, 0, 1))
			pip.BackgroundColor3 = Theme.C.coral
			pip.BackgroundTransparency = 0
			pip.ZIndex = 4
			Theme.corner(pip)
			Theme.stroke(pip)
		end
	end

	-- the Backpack, left of the hotbar: an orb as tall as the slots, its name across its foot as the slots' are
	local bag = Theme.frame(parent, "Backpack", UDim2.fromOffset(L.SLOT, L.SLOT))
	bag.AnchorPoint = Vector2.new(0, 1)
	local bagOrb: GuiObject
	if Bubbles.on then
		bagOrb = Theme.frame(bag, "Orb", UDim2.fromOffset(L.SLOT, L.SLOT))
		Bubbles.round(bagOrb, "bag")
	else
		bagOrb = Theme.orb(bag, "Orb", L.SLOT, Theme.C.bag)
	end
	local bagIcon = Theme.icon(bagOrb, "Icon", "backpack")
	Theme.popOut(bagIcon, 1 - 10 / L.SLOT)
	bagIcon.ZIndex = 3
	local bagName = Theme.text(bag, "Name", "Backpack", 10.5, true, nil, 1, 1.5)
	bagName.TextXAlignment = Enum.TextXAlignment.Center
	bagName.AnchorPoint = Vector2.new(0.5, 1)
	bagName.Position = UDim2.new(0.5, 0, 1, 2)
	bagName.Size = UDim2.new(1, 16, 0, math.ceil(Theme.fs(10.5) * 1.1))
	bagName.ZIndex = 4
	local face = bagName:FindFirstChild("Face")
	if face and face:IsA("TextLabel") then
		face.ZIndex = 5
	end
	buttons.bag = bag
	bindOpen(bag, "bag", "Backpack", bagOrb, true)

	-- Settings, in the top row. The Guide beside it went into the backpack, as its last tab (the user, 2026-11-14:
	-- "Move the guide into the backpack")
	local settings = topChip(parent, "Settings", "gear", "Settings")
	buttons.settings = settings
	Press.bind(settings, {
		tip = function()
			return "Settings"
		end,
		tap = function()
			Rail.open("settings", settings)
		end,
	})

	-- Cash, top right (the mockup's .wallet: a chip, its bills, the sum in 17 px Gotham, and a green + that opens
	-- the shop)
	wallet = if Bubbles.on
		then Bubbles.pill(parent, "Cash", "cash", UDim2.fromOffset(0, L.WALLET_H))
		else Theme.metalChip(parent, "Cash", UDim2.fromOffset(0, L.WALLET_H))
	wallet.AnchorPoint = Vector2.new(1, 0)
	Theme.fitX(wallet)
	local wpad = Instance.new("UIPadding")
	wpad.PaddingLeft = UDim.new(0, 2)
	wpad.PaddingRight = UDim.new(0, 5)
	wpad.Parent = wallet
	local wrow = Instance.new("UIListLayout")
	wrow.FillDirection = Enum.FillDirection.Horizontal
	wrow.VerticalAlignment = Enum.VerticalAlignment.Center
	wrow.Padding = UDim.new(0, 6)
	wrow.SortOrder = Enum.SortOrder.LayoutOrder
	wrow.Parent = wallet
	Theme.icon(wallet, "Icon", "cash", UDim2.fromOffset(34, 30))
	cashLabel = Theme.text(wallet, "Amount", commas(StandIn.cash), 17, true, nil, 1, 2)
	cashLabel.AutomaticSize = Enum.AutomaticSize.X
	cashLabel.Size = UDim2.fromOffset(0, Theme.fs(17) + 2)
	cashLabel.TextXAlignment = Enum.TextXAlignment.Right
	cashLabel.LayoutOrder = 1
	local plus = Theme.button(wallet, "More", "", "go", UDim2.fromOffset(24, 24))
	plus.LayoutOrder = 2
	for _, size in { Vector2.new(11, 2.6), Vector2.new(2.6, 11) } do
		local b = Theme.frame(plus, "Bar", UDim2.fromOffset(size.X, size.Y))
		b.AnchorPoint = Vector2.new(0.5, 0.5)
		b.Position = UDim2.fromScale(0.5, 0.5)
		b.BackgroundColor3 = Theme.C.goInk
		b.BackgroundTransparency = 0
		b.ZIndex = 3
		Theme.corner(b, 1)
	end
	Press.bind(wallet, {
		tip = function()
			return "Cash"
		end,
		tap = function()
			-- shows the shop: never closes it, if it's the window open
			Rail.show("shop", wallet)
		end,
	})
	cashValue.Value = StandIn.cash
	shownCash = StandIn.cash
	Rail.listen()
	Rail.refresh()
end

function Rail.walletGui(): GuiObject
	return wallet
end

local registered = false
function Rail.listen()
	if not registered then
		registered = true
		StandIn.changed(Rail.refresh)
	end
end

-- Where the next cash earned comes from (the root's pixels), so it flies from there into the counter: a sale's button,
-- a finished quest's row. Said just before the cash goes up; forgotten after a second.
local earnFrom: Vector2? = nil
local earnAt = 0
function Rail.earnFrom(point: Vector2)
	earnFrom, earnAt = point, os.clock()
end

-- Rolls the counter to the cash StandIn holds, golden when it rises and coral when it falls.
function Rail.refresh()
	pip.Visible = not StandIn.shopSeen
	if StandIn.cash ~= shownCash then
		local up = StandIn.cash > shownCash
		local gain = StandIn.cash - shownCash
		local target = StandIn.cash
		shownCash = target
		local function roll()
			Theme.setColour(cashLabel, if up then Theme.C.gold else Theme.C.coral)
			TweenService:Create(
				cashValue,
				TweenInfo.new(0.65, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out),
				{ Value = shownCash }
			):Play()
			-- the counter grows and settles as the sum changes (the mockup's .wallet.bump), rather than a press's dip
			Press.bump(wallet)
			task.delay(1.1, function()
				if shownCash == target then
					Theme.setColour(cashLabel, Theme.C.ink)
				end
			end)
		end
		local from = if earnFrom and os.clock() - earnAt < 1 then earnFrom else nil
		earnFrom = nil
		local icon = wallet:FindFirstChild("Icon") :: GuiObject?
		if up and from and icon and not Theme.reduce then
			-- earned somewhere on the screen: coins fly from there into the counter (Flyers), a tink a step higher
			-- than the last as each lands (COIN_STEP semitones, as a combo's sounds climb), the counter rolling from
			-- the first, and a warm pair after the last
			local coins = math.clamp(math.floor(math.log10(gain + 1) * 2 + 0.5), 3, 9)
			Flyers.fly(from, icon, coins, "cash", 28, function(i: number)
				Sfx.play("ui.coin", nil, nil, nil, (i - 1) * HudConfig.COIN_STEP)
				if i == 1 then
					roll()
				end
			end, function()
				Sfx.play("ui.coins")
			end)
			return
		end
		if up then
			-- earned: coins land with soft tinks as the counter rolls (slowing with its Cubic Out), each a step higher
			-- than the last, as a combo's sounds climb (COIN_STEP semitones), then a warm pair
			local coins = math.clamp(math.floor(math.log(gain + 1, 2) / 2), 2, 6)
			for k = 1, coins do
				task.delay(0.65 * (1 - (1 - k / coins) ^ (1 / 3)), function()
					Sfx.play("ui.coin", nil, nil, nil, (k - 1) * HudConfig.COIN_STEP)
				end)
			end
			task.delay(0.72, function()
				Sfx.play("ui.coins")
			end)
		else
			-- spent: one neutral thup, never a jingle, and what went rising from under the counter
			Sfx.play("ui.spend")
			Flyers.say(wallet, "-$" .. commas(-gain), Theme.C.coral)
		end
		roll()
	end
end

return Rail
