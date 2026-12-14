--!strict
-- Spec: wiki/systems/ui.md (Hotbar)
-- The hotbar, bottom centre: slots either side of the size ring, 3 + 3 on phones and 4 + 4 on wide screens. Tapping a
-- slot selects and uses it; holding it (or a right-click) shows its details; dragging it onto another slot swaps
-- them, and off the bar clears it; the mouse wheel over the bar changes slot; keys 1 to 8 pick one. The items are
-- STAND-IN (StandIn).

local TweenService = game:GetService("TweenService")

local Alerts = require(script.Parent.Alerts)
local Bubbles = require(script.Parent.Bubbles)
local Haptics = require(script.Parent.Haptics)
local HudConfig = require(script.Parent.HudConfig)
local Popups = require(script.Parent.Popups)
local Press = require(script.Parent.Press)
local SizeRing = require(script.Parent.SizeRing)
local StandIn = require(script.Parent.StandIn)
local TextHold = require(script.Parent.TextHold)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))

local Hotbar = {}

type Slot = {
	holder: Frame,
	frame: Frame,
	icon: ImageLabel,
	qty: TextLabel,
	num: TextLabel?, -- PC only
	label: TextLabel?, -- PC only
	cool: Frame,
	shade: ImageLabel?, -- the cooldown's shade as the slot's bubble's silhouette, where that is (Bubbles.fill)
	cooling: boolean, -- its cooldown's shade shows
	bubble: Bubbles.Panel?, -- a bubble, where the bubble sheet is (ui.md, Bubble glass)
	-- Glass, where the bubble sheet isn't (a bubble has none of these): its outline, an empty slot's ring inside, and
	-- the picked slot's gold ring
	box: UIStroke?,
	hollow: Frame?,
	ring: Frame?,
}

local bar: Frame
local slots: { Slot } = {}
local shading = 0 -- how many slots' cooldown shades show (Hotbar.step)
-- A bubble slot picked, or under a dragged item, takes on this gold: the bubble itself is the ring, warping as it does
-- (the user, 2026-11-14: "Make the select indicator match the bubble and its movement")
local PICKED = Color3.fromRGB(255, 214, 92)

-- How many item slots the bar shows: the Backpack takes the first place in the row (the user, 2026-11-14: "Replace
-- the first item slot with the backpack button, the rest are the new 1-5"), so SIDE - 1 left of the ring and SIDE
-- right of it: 5 on a phone, 7 on a PC. The stand-in bar holds 8; those past the count aren't shown.
local function count(): number
	return 2 * HudConfig.L.SIDE - 1
end
local glow: ImageLabel -- one glow, behind the picked slot
local glowBreath: Theme.Idle? = nil -- its breathing, only while it shows (Theme.want)
local nameLabel: TextLabel
local nameToken = 0
local showOffCard: Frame? = nil
local root: Frame

-- Hooks the HUD fills in: open the backpack, count fish nearby (for the sonar).
Hotbar.openBackpack = function(_from: GuiObject) end
Hotbar.fishNearby = function(): number
	return 0
end

-- The name over the bar fades in as it rises 6 px into place, and fades out where it is (the mockup's .itemname).
local nameShown = Instance.new("NumberValue")
nameShown.Changed:Connect(function(v: number)
	if nameLabel and nameLabel.Parent then
		-- its words (which pass to the face over the shadow), and each one's outline
		nameLabel.TextTransparency = 1 - v
		local function outline(t: Instance?)
			local line = t and t:FindFirstChildOfClass("UIStroke")
			if line then
				line.Transparency = 1 - v
			end
		end
		outline(nameLabel)
		outline(nameLabel:FindFirstChild("Face"))
	end
end)

local function flashName(id: string)
	if id == "" then
		return
	end
	local it = StandIn.ITEMS[id]
	nameLabel.Text = StandIn.name(id)
	Theme.setColour(nameLabel, Theme.RARITY[it.rarity] or Theme.C.ink)
	nameLabel.Visible = true
	nameToken += 1
	local token = nameToken
	local at = nameLabel:GetAttribute("At") :: UDim2
	if Theme.reduce then
		nameShown.Value = 1
		nameLabel.Position = at
	else
		nameLabel.Position = at + UDim2.fromOffset(0, 6)
		local info = TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(nameLabel, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
			Position = at,
		}):Play()
		TweenService:Create(nameShown, info, { Value = 1 }):Play()
	end
	task.delay(1.4, function()
		if token ~= nameToken then
			return
		end
		if Theme.reduce then
			nameLabel.Visible = false
			return
		end
		local out = TweenService:Create(nameShown, TweenInfo.new(0.25), { Value = 0 })
		out.Completed:Connect(function()
			if token == nameToken then
				nameLabel.Visible = false
			end
		end)
		out:Play()
	end)
end

local function showOff(id: string)
	if showOffCard then
		showOffCard:Destroy()
	end
	local it = StandIn.ITEMS[id]
	local f = Theme.frame(root, "ShowOff", UDim2.fromOffset(160, 150))
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.42)
	f.ZIndex = 40
	local icon = Theme.icon(f, "Icon", it.icon, UDim2.fromOffset(110, 110))
	icon.AnchorPoint = Vector2.new(0.5, 0)
	icon.Position = UDim2.fromScale(0.5, 0)
	if it.tint then
		icon.ImageColor3 = it.tint
	end
	local t = Theme.text(f, "Name", StandIn.name(id), 18, true, Theme.RARITY[it.rarity], 2)
	t.TextXAlignment = Enum.TextXAlignment.Center
	t.Position = UDim2.fromOffset(0, 112)
	local kg = Theme.text(f, "Weight", string.format("%.1f kg", it.kg or 0), 12, false, Theme.C.inkDim)
	kg.TextXAlignment = Enum.TextXAlignment.Center
	kg.Position = UDim2.fromOffset(0, 134)
	local s = Instance.new("UIScale")
	s.Scale = 0.6
	-- its words are held at its resting size as it pops in, not fitted again on each frame of it (TextHold.REST)
	s:SetAttribute(TextHold.REST, 1)
	s.Parent = f
	TweenService:Create(s, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	Sfx.play("ui.catch")
	showOffCard = f
	task.delay(2, function()
		if showOffCard == f then
			f:Destroy()
			showOffCard = nil
		end
	end)
end

-- Uses what's in a slot. STAND-IN: gear only says what it would do, except the sonar, which counts real schools.
local function use(i: number)
	local id = StandIn.bar[i]
	if id == "" then
		return
	end
	local it = StandIn.ITEMS[id]
	if it.kind == "catch" then
		showOff(id)
		return
	end
	local ready = StandIn.cooling[id]
	if ready and os.clock() < ready then
		Sfx.play("ui.refuse")
		Alerts.show(string.format("the %s is getting ready", string.lower(it.name)), "warn")
		Press.shake(slots[i].frame)
		return
	end
	if (id == "chum" or id == "flare") and (StandIn.bag[id] or 0) <= 0 then
		Sfx.play("ui.refuse")
		Alerts.show(string.format("out of %ss. buy more in the shop", string.lower(it.name)), "warn")
		Press.shake(slots[i].frame)
		return
	end
	StandIn.cooling[id] = os.clock() + (it.cooldown or 0)
	if id == "sonar" then
		local n = Hotbar.fishNearby()
		-- the ping goes out, and one faint return comes back for each school found, up to five: the count by ear
		Sfx.play("ui.sonar")
		for k = 1, math.min(n, 5) do
			task.delay(0.3 + 0.18 * k, function()
				Sfx.play("ui.echo", nil, nil, 0.85 ^ k)
			end)
		end
		Alerts.show(string.format("sonar found %d school%s nearby", n, if n == 1 then "" else "s"), "info")
	elseif id == "chum" or id == "flare" then
		StandIn.bag[id] -= 1
		Sfx.play(if id == "chum" then "ui.chum" else "ui.flare")
		Alerts.show(if id == "chum" then "chum tipped out (stand-in)" else "flare lit (stand-in)", "info")
	end
	SizeRing.slosh(2)
	StandIn.fire()
end

local function choose(i: number)
	if StandIn.selected ~= i then
		StandIn.selected = i
		flashName(StandIn.bar[i])
		Sfx.play("ui.slot")
		Haptics.click()
		Hotbar.refresh()
	end
end

function Hotbar.tap(i: number)
	if StandIn.bar[i] == "" then
		Hotbar.openBackpack(slots[i].frame)
		return
	end
	choose(i)
	use(i)
end

local function details(i: number)
	local id = StandIn.bar[i]
	if id == "" then
		Popups.card(slots[i].frame, {
			title = string.format("empty slot %d", i),
			lines = { "drag an item here from your backpack" },
			actions = {
				{
					label = "open backpack",
					kind = "go",
					tap = function()
						Hotbar.openBackpack(slots[i].frame)
					end,
				},
			},
		})
		return
	end
	local it = StandIn.ITEMS[id]
	Popups.card(slots[i].frame, {
		item = id,
		stats = StandIn.stats(id),
		actions = {
			{
				label = if it.kind == "catch" then "hold it up" else "use",
				kind = "go",
				tap = function()
					Hotbar.tap(i)
				end,
			},
			{
				label = "off the hotbar",
				kind = "plain",
				tap = function()
					StandIn.clear(i)
				end,
			},
		},
	})
end

-- A slot, as the mockup's .slot: lit glass, the item's art inset in it, its count top right in its rarity's colour
-- (without the mockup's rarity bar along its bottom: the user took it off); on PC also its key in small words under it
-- (the user, 2026-11-14: "On pc, show the item numbers below with small text"; it was top left inside) and its name
-- along the bottom. Empty, it's a dim well (a fainter bubble). Selected, it rises 6 px, rings itself in gold inside (a
-- bubble turns gold) and glows.
local function makeSlot(i: number): Slot
	local L = HudConfig.L
	-- the slot sits in a holder, so a selected slot can rise out of the row the layout keeps
	local holder = Theme.frame(bar, "Slot" .. i, UDim2.fromOffset(L.SLOT, L.SLOT))
	-- after the Backpack's place (0), the ring between the two sides (SIDE)
	holder.LayoutOrder = if i < L.SIDE then i else i + 1
	-- a bubble on a bare frame where the bubble sheet is, else glass: a bubble has none of the glass's fill, outline,
	-- light line, rim and sheen, nor the two rings below, which were all built under it and never drawn (20 of a slot's
	-- 31 instances) until 2026-11-21
	local f, bubble = Bubbles.slot(holder, "Box", L.SLOT)
	f.ZIndex = 2
	-- what's drawn round the inside of the slot follows the bubble's rounder corners
	local inner = if bubble then Bubbles.KINDS.slot.corner else 12
	local art = L.SLOT_ART
	local icon = Theme.icon(f, "Icon", nil, UDim2.new(1, -2 * art[2], 1, -(art[1] + art[3])))
	icon.Position = UDim2.fromOffset(art[2], art[1])
	icon.ZIndex = 3
	local qty = Theme.text(f, "Count", "", 9.5, false, nil, 1)
	qty.FontFace = Theme.BODY_BLACK
	qty.TextXAlignment = Enum.TextXAlignment.Right
	qty.Position = UDim2.fromOffset(0, 2)
	qty.Size = UDim2.new(1, -4, 0, Theme.fs(9.5) + 2)
	qty.ZIndex = 4
	-- on PC, its key top left and its item's name along its bottom
	local num, label = nil, nil
	if L.SLOT_LABELS then
		-- under the slot, on its holder, so it stays put while a picked slot rises
		num = Theme.text(holder, "Key", tostring(i), 9, false, Theme.C.inkDim, 1)
		num.FontFace = Theme.BODY_BLACK
		num.TextXAlignment = Enum.TextXAlignment.Center
		num.Position = UDim2.new(0, 0, 1, 1)
		num.Size = UDim2.new(1, 0, 0, Theme.fs(9) + 2)
		num.ZIndex = 4
		label = Theme.text(f, "Name", "", 9, false, nil, 1)
		label.TextXAlignment = Enum.TextXAlignment.Center
		Theme.whole(label)
		label.Position = UDim2.new(0, 3, 1, -(4 + Theme.fs(9) + 1))
		label.Size = UDim2.new(1, -6, 0, Theme.fs(9) + 1)
		label.ZIndex = 4
	end
	local hollow: Frame? = nil
	local ring: Frame? = nil
	if not bubble then
		-- an empty slot's ring inside (the mockup's dashed one, solid and faint); a bubble has none, its fainter self
		-- says it's empty (the user, 2026-11-14: the "outlined gray background SQUARE" in the slots)
		local faint = Theme.frame(f, "Hollow", UDim2.new(1, -16, 1, -16), UDim2.fromOffset(8, 8))
		faint.ZIndex = 3
		Theme.corner(faint, inner - 5)
		Theme.stroke(faint, Color3.fromRGB(150, 230, 255), 1.5, 0.82)
		hollow = faint
		-- the selected slot's gold ring, inside its outline (a bubble turns gold instead)
		local gold = Theme.frame(f, "Selected", UDim2.new(1, -4, 1, -4), UDim2.fromOffset(2, 2))
		gold.ZIndex = 4
		Theme.corner(gold, inner - 2)
		Theme.stroke(gold, Theme.C.sel, 2)
		ring = gold
	end
	-- the cooldown's shade, down from the top as far as the cooldown has left to go (Hotbar.step): shaped as the slot's
	-- bubble, warping with it, where its silhouettes are (Bubbles.fill: the user, 2026-11-14, "also make the cooldowns
	-- match the bubble too"), else a dark rounded box
	local cool = Theme.frame(f, "Cooldown", UDim2.fromScale(1, 0))
	cool.ZIndex = 5
	local shade = if bubble then Bubbles.fill(bubble, cool, L.SLOT) else nil
	if shade then
		cool.ClipsDescendants = true
		shade.ImageColor3 = Color3.fromRGB(2, 10, 20)
		shade.ImageTransparency = 0.28
		shade.ZIndex = 5
	else
		cool.BackgroundColor3 = Color3.fromRGB(2, 10, 20)
		cool.BackgroundTransparency = 0.28
		Theme.corner(cool, inner)
	end
	local box = f:FindFirstChildOfClass("UIStroke")
	local s: Slot = {
		holder = holder,
		frame = f,
		icon = icon,
		qty = qty,
		num = num,
		label = label,
		cool = cool,
		shade = shade,
		cooling = false,
		bubble = bubble,
		box = box,
		hollow = hollow,
		ring = ring,
	}
	Press.bind(f, {
		tip = function()
			local id = StandIn.bar[i]
			return if id == "" then "empty slot" else StandIn.name(id)
		end,
		tap = function()
			Hotbar.tap(i)
		end,
		hold = function()
			details(i)
		end,
		drag = function(): (any, string?)
			local id = StandIn.bar[i]
			if id == "" then
				return nil, nil
			end
			return { from = "slot", slot = i }, StandIn.ITEMS[id].icon
		end,
	})
	Press.target(f, function(payload: any): boolean
		if payload.from == "slot" then
			if payload.slot ~= i then
				StandIn.swap(payload.slot, i)
			end
		elseif payload.from == "bag" then
			StandIn.equip(payload.id, i)
		end
		flashName(StandIn.bar[i])
		-- it lands: the slot pops in from 0.7 (the mockup's .slot.popin)
		Press.bump(f, 0.75)
		return true
	end, function(over: boolean)
		-- under a dragged item it lights gold and lifts towards it (the mockup's .slot.drop-on); a bubble turns gold
		if bubble then
			bubble.bubble.ImageColor3 = if over or (i == StandIn.selected and StandIn.bar[i] ~= "")
				then PICKED
				else Color3.new(1, 1, 1)
		elseif box then
			box.Color = if over then Theme.C.gold else Theme.C.stroke
			box.Thickness = if over then 3 else 2
		end
		if not Theme.reduce then
			local lift = if over then 1.1 else 1
			local scale = Press.scaleOf(f)
			local tween = TweenService:Create(
				scale,
				TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ Scale = lift }
			)
			-- its words are held where it comes to rest, not fitted again on each frame of the lift (TextHold.ride)
			TextHold.ride(scale, lift, tween)
			tween:Play()
		end
	end)
	return s
end

local function shown(i: number): boolean
	return i <= count()
end

function Hotbar.refresh()
	for i, s in slots do
		local id = StandIn.bar[i]
		local it = if id ~= "" then StandIn.ITEMS[id] else nil
		local rc = if it then Theme.RARITY[it.rarity] or Theme.C.ink else Theme.C.ink
		s.holder.Visible = shown(i)
		Theme.setIcon(s.icon, if it then it.icon else nil)
		s.icon.ImageColor3 = if it and it.tint then it.tint else Color3.new(1, 1, 1)
		if it and it.kind == "catch" then
			s.qty.Text = string.format("%.1fkg", it.kg or 0)
		elseif it and (id == "chum" or id == "flare") then
			s.qty.Text = "x" .. (StandIn.bag[id] or 0)
		else
			s.qty.Text = ""
		end
		s.qty.TextColor3 = rc
		if s.label then
			s.label.Text = if it then it.short or it.name else ""
		end
		local selected = i == StandIn.selected and it ~= nil
		if s.ring then
			s.ring.Visible = selected
		end
		if selected then
			glow.Parent = s.holder
		end
		if s.hollow then
			s.hollow.Visible = it == nil
		end
		local box = s.box
		if s.bubble then
			-- a bubble, fainter while empty (ui.md, Bubble glass), gold while picked
			Bubbles.fade(s.bubble, if it then 1 else 0.55)
			s.bubble.bubble.ImageColor3 = if selected then PICKED else Color3.new(1, 1, 1)
		elseif box then
			local fill = s.frame:FindFirstChildOfClass("UIGradient") :: UIGradient
			fill.Enabled = it ~= nil
			s.frame.BackgroundColor3 = if it then Color3.new(1, 1, 1) else Theme.C.empty
			s.frame.BackgroundTransparency = if it then 0 else 0.5
			local edge = s.frame:FindFirstChild("Edge")
			local rim = s.frame:FindFirstChild("Rim")
			if edge then
				(edge :: Frame).Visible = it ~= nil
			end
			if rim then
				(rim :: Frame).Visible = it ~= nil
			end
			box.Color = if it then Theme.C.stroke else Color3.fromRGB(150, 230, 255)
			box.Thickness = if it then 2 else 1.5
			-- a glass slot's outline is soft, so the world through it reads as glass, not a tile (ui.md, Real things)
			box.Transparency = if it then 0.4 else 0.84
		end
		-- the picked slot rises 6 px with a little overshoot, and the one let go sinks back (not with reduce motion)
		local rise = UDim2.fromOffset(0, if selected then -6 else 0)
		if s.frame.Position ~= rise and s.frame:GetAttribute("Rise") ~= rise.Y.Offset then
			s.frame:SetAttribute("Rise", rise.Y.Offset)
			if Theme.reduce or not s.frame:IsDescendantOf(game) then
				s.frame.Position = rise
			else
				TweenService:Create(
					s.frame,
					TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
					{ Position = rise }
				):Play()
			end
		end
	end
	local picked = StandIn.bar[StandIn.selected]
	local glows = picked ~= nil and picked ~= "" and shown(StandIn.selected)
	glow.Visible = glows
	-- it breathes only while it shows (and the HUD isn't quiet: Theme.setQuiet)
	if glowBreath then
		Theme.want(glowBreath, glows)
	end
end

local registered = false

-- Built again with the HUD, for the layout in use. Hud places nothing here: the bar sits bottom centre.
function Hotbar.build(parent: Frame, hudRoot: Frame): Frame
	local L = HudConfig.L
	root = hudRoot
	slots = {}
	shading = 0
	bar = Theme.frame(parent, "Hotbar", UDim2.fromOffset(0, L.RING - 4))
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Position = UDim2.new(0.5, 0, 1, -L.HOTBAR_BOTTOM)
	bar.AutomaticSize = Enum.AutomaticSize.X
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.VerticalAlignment = Enum.VerticalAlignment.Bottom
	list.Padding = UDim.new(0, L.SLOT_GAP)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = bar
	-- the Backpack's place, first in the row: Hud puts the Backpack over it (placeBottom)
	local space = Theme.frame(bar, "BagSpace", UDim2.fromOffset(L.SLOT, L.SLOT))
	space.LayoutOrder = 0
	for i = 1, count() do
		table.insert(slots, makeSlot(i))
	end
	glow = Theme.icon(slots[1].holder, "Glow", "glow", UDim2.new(1, 34, 1, 34))
	glow.ScaleType = Enum.ScaleType.Stretch
	glow.AnchorPoint = Vector2.new(0.5, 0.5)
	glow.Position = UDim2.new(0.5, 0, 0.5, -6)
	glow.ImageColor3 = Theme.C.sel
	glow.ImageTransparency = 0.5
	-- the selected slot's glow breathes (the mockup's breathe, 2.6 s): idle motion (Theme.idle), played only while the
	-- glow shows (refresh), where until 2026-11-21 it ran for the session whether there was a glow to see or not
	glowBreath = Theme.idle(
		glow,
		TweenInfo.new(1.3, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
		{ ImageTransparency = 0.25 },
		false
	)
	local ring = SizeRing.build(bar, L.RING)
	ring.LayoutOrder = L.SIDE
	-- the item's name over the bar as it's picked (.itemname: 14 px Gotham, its shadow under it)
	nameLabel = Theme.text(parent, "ItemName", "", 14, true, nil, 1, 2)
	nameLabel.TextXAlignment = Enum.TextXAlignment.Center
	nameLabel.AnchorPoint = Vector2.new(0.5, 1)
	nameLabel.Position = UDim2.new(0.5, 0, 1, -(L.HOTBAR_BOTTOM + L.RING + 20))
	nameLabel.Size = UDim2.fromOffset(300, Theme.fs(14) + 2)
	nameLabel.Visible = false
	nameLabel:SetAttribute("At", nameLabel.Position)
	-- off the bar clears a slot: the whole screen behind is a drop target that takes only slots
	local behind = Theme.frame(hudRoot, "OffBar", UDim2.fromScale(1, 1))
	behind.ZIndex = 0
	Press.target(behind, function(payload: any): boolean
		if payload.from == "slot" then
			StandIn.clear(payload.slot)
			return true
		end
		return false
	end)
	-- the wheel over the bar changes slot
	bar.InputChanged:Connect(function(input: InputObject)
		if input.UserInputType ~= Enum.UserInputType.MouseWheel then
			return
		end
		local visible = {}
		for i = 1, count() do
			table.insert(visible, i)
		end
		local at = table.find(visible, StandIn.selected) or 1
		local step = if input.Position.Z < 0 then 1 else -1
		choose(visible[(at - 1 + step) % #visible + 1])
	end)
	if not registered then
		registered = true
		StandIn.changed(Hotbar.refresh)
	end
	Hotbar.refresh()
	return bar
end

-- Keys 1 to 8 (the HUD's input actions).
function Hotbar.key(i: number)
	if not shown(i) then
		return
	end
	Press.flash(slots[i].frame)
	Hotbar.tap(i)
end

-- The cooldown shade over each slot, a frame. With nothing cooling and no shade showing it returns at once: it read
-- every slot's shade back from the engine each frame until 2026-11-21, where it now keeps whether each one shows.
function Hotbar.step()
	if shading == 0 and next(StandIn.cooling) == nil then
		return
	end
	local now = os.clock()
	for i, s in slots do
		local id = StandIn.bar[i]
		local it = if id ~= "" then StandIn.ITEMS[id] else nil
		local ready = if id ~= "" then StandIn.cooling[id] else nil
		if it and ready and now < ready and it.cooldown then
			if not s.cooling then
				s.cooling = true
				shading += 1
				-- its silhouette steps with the slot's bubble only while it shows (Bubbles.rest)
				if s.shade then
					Bubbles.rest(s.shade, false)
				end
			end
			s.cool.Size = UDim2.fromScale(1, (ready - now) / it.cooldown)
		elseif s.cooling then
			s.cooling = false
			shading -= 1
			s.cool.Size = UDim2.fromScale(1, 0)
			if s.shade then
				Bubbles.rest(s.shade, true)
			end
			if ready then
				StandIn.cooling[id] = nil
				Press.flash(s.frame)
				Sfx.play("ui.ready")
			end
		end
	end
	-- what's done cooling off the bar (or with no cooldown at all) is forgotten, so the next frame has nothing to do
	for id, ready in StandIn.cooling do
		if now >= ready then
			StandIn.cooling[id] = nil
		end
	end
end

return Hotbar
