--!strict
-- Spec: wiki/systems/architecture.md (Admin commands)
-- The admin panel, until growth and the shop exist: try every player shark. For admins only (Admin: anyone in Studio,
-- the experience's owner in a live server; the server checks every command again). A button for each command, and
-- the keys in Studio still work (the user, 2026-11-12: "let me press buttons to switch sharks and do the other admin
-- stuff"):
--   - "< shark" and "shark >" (Ctrl+B and Ctrl+N; N and B are the HUD's) swap your shark for the previous or next
--     species by length, at its length as built, where it is now (the server's DevShark event);
--   - "grow" and "shrink" (= and -) by a tenth of the growth range, and "hunter" (J) sends a hunter after you now (the
--     server's DevEat event);
--   - the boost button (I) turns infinite boost on and off (the player's DevInfiniteBoost attribute: in Studio on
--     unless it's false, live only while it's true; SharkController);
--   - a button for each of your shark's moves (Ctrl+1 to 7), "spawner" (P) opens the spawner panel, "mem test" runs
--     the memory test (MemoryTest: three and a half minutes of readings at the top and bottom levels, for a phone to
--     show), "mem log" shows the session's memory so far at once, and with the map prototype's map in the place,
--     "next place" (G) and "time" (T).
-- A line over them names your shark, says whether it's drawn with its imported mesh or a stand-in, and counts the
-- fish; a third says what the sea is doing (the map's client sets the player's SeaStatus), with the game's quality level
-- (its pace, and the level memory holds under it where it does) and Roblox's own graphics setting, so a phone shows
-- whether its sea is short of tiles or of ripple frames; a fourth the client's memory, and a fifth the lines memory
-- holds the level down at and the kind of device they were set for (the player's QualityDevice). It's a chip of the
-- HUD's glass in the HUD's type, sized with the HUD.
-- Its "admin" button sits in the HUD's top row, left of cash, and opens and folds it; open, it hangs under the big
-- buttons at the top right, left of the depth meter (Hud.adminSpot; the user, 2026-11-14: "Move the admin menu to the
-- top bar, let admins have a setting to disable seeing it": the settings' "admin panel" switch hides both, the
-- player's AdminHidden). It starts open in Studio and folded in a live server; it was in the bottom left of the open
-- water until 2026-11-14. The panel itself is built as it first opens and let go once it has stayed folded for
-- FOLD_KEEP, so folded it holds only its button, and its commands (DevPanelPress, the keys) never need it built.
--
-- Code outside the game's scripts (the map prototype's explorer, playtests in their own script VM) can't use the
-- game's Blink module, so it sets attributes on the player and this sends the events: DevSharkCommand ("next",
-- "back" or a species), DevTeleportCommand (a CFrame), DevEatCommand ("hunter" or "growth 0.5"; anything after is
-- ignored, so a nonce can repeat a command), and DevResetCommand (any change resets). The camera takes
-- DevZoomCommand ("factor nonce": multiplies the zoom's distance, as a pinch does) and DevShiftLockCommand (true or
-- false), since playtests can't turn a mouse wheel or press keys. DevJunkPacketCommand (any change) fires a packet too
-- big for the networking guard, since playtests can't fire remotes themselves after Studio's 2026-11-04 update.
-- DevEffectCommand shows the eat effects' UI with no bite: "pop aq +1.7%" (a popup of that kind, 30 studs ahead of
-- the camera), "hurt" (the hurt glow) or "ate" (the HUD's answer to an eat: the ring's slosh and bounce, and the
-- stand-in quests' eat count), "ghosts 12" (that many stand-in players on the depth meter and the player board; 0 for
-- none) or "card" (the first stand-in's player card, else yours); anything after a "#" is ignored.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SharkSizes = require(Shared:WaitForChild("Swim"):WaitForChild("SharkSizes"))
local FishLooks = require(script.Parent.Parent:WaitForChild("Fish"):WaitForChild("FishLooks"))
local SharkController = require(script.Parent.Parent:WaitForChild("Movement"):WaitForChild("SharkController"))
local Net = require(script.Parent.Parent:WaitForChild("Net"):WaitForChild("Blink"))
local Input = require(script.Parent.Parent:WaitForChild("Movement"):WaitForChild("Input"))
local EatEffects = require(script.Parent.Parent:WaitForChild("Eating"):WaitForChild("EatEffects"))
local EatProtocol = require(Shared:WaitForChild("Eating"):WaitForChild("EatProtocol"))
local Hud = require(script.Parent.Parent:WaitForChild("Hud"):WaitForChild("Hud"))
local Theme = require(script.Parent.Parent:WaitForChild("Hud"):WaitForChild("Theme"))
local TextHold = require(script.Parent.Parent:WaitForChild("Hud"):WaitForChild("TextHold"))
local SharkLooks = require(script.Parent.Parent:WaitForChild("Look"):WaitForChild("SharkLooks"))
local MemoryTest = require(script.Parent:WaitForChild("MemoryTest"))
local Spawner = require(script.Parent:WaitForChild("Spawner"))

local DevPanel = {}

-- The client's memory, for a phone to show (the fourth line): the total and what its sounds take where the device reads
-- them, and how many instances it holds and the scripts' own heap, which every device reads. A device whose total
-- reads 0 is said to read none. Memory tracking off (Stats.MemoryTrackingEnabled false: most Android phones since
-- 2025-12-04, and the developer's iPhone on 2026-11-23) is said beside the reading, not instead of it: that iPhone
-- reads its total all the same, and until then this line told it "not read on this device".
local function memoryLine(): string
	local Stats = game:GetService("Stats")
	local okTotal, total = pcall(Stats.GetTotalMemoryUsageMb, Stats)
	local okTracking, tracking = pcall(function()
		return (Stats :: any).MemoryTrackingEnabled
	end)
	local okCount, count = pcall(function()
		return (Stats :: any).InstanceCount
	end)
	local okSounds, sounds = pcall(Stats.GetMemoryUsageMbForTag, Stats, Enum.DeveloperMemoryTag.Sounds)
	local read = okTotal and type(total) == "number" and total > 0
	local memory = if read
		then string.format(
			"%d MB (sounds %d%s)",
			total,
			if okSounds and type(sounds) == "number" then math.floor(sounds + 0.5) else 0,
			if okTracking and tracking == false then "; tracking off" else ""
		)
		else "not read on this device"
	return string.format(
		"memory %s; %s instances, scripts %.1f MB",
		memory,
		if okCount and type(count) == "number" then tostring(count) else "?",
		gcinfo() / 1024
	)
end

local player = Players.LocalPlayer

local function currentModel(): Model?
	local root = SharkController.root
	local model = root and root.Parent
	return if model and model:IsA("Model") then model else nil
end

local WIDTH = 250 -- mockup pixels, at most
local BUTTON_H = 22
local COLUMNS = 3
-- A panel that has stayed folded this long is let go (seconds): folded and open again sooner, it's still there.
local FOLD_KEEP = 30

-- One of the panel's buttons: its name (what DevPanelPress presses it by), its words, and what it does. They're kept
-- apart from the buttons themselves, so a command works whether or not the panel is built.
type Act = { name: string, text: string, act: () -> () }

type Panel = {
	gui: ScreenGui,
	toggle: TextButton,
	toggleBox: Frame, -- the fold button's place in the top row
	toggleScale: UIScale,
	-- The panel itself: built as it's first opened and destroyed once it has stayed folded for FOLD_KEEP. In a live
	-- server it starts folded, so the experience's owner holds only its button, as near what a player holds as an
	-- admin can be (until 2026-11-21 its 180 instances were built with the game and kept hidden).
	chip: Frame?,
	label: TextLabel?,
	scale: UIScale?,
	grid: Frame?,
	boost: TextButton?,
	moves: { TextButton },
	-- What's on its instances now, so placing it four times a second writes only what has changed: whether its button
	-- and its panel show, the HUD's scale they're drawn at, the button's place, and the panel's place and width.
	toggleShown: boolean?,
	chipShown: boolean?,
	drawnScale: number,
	toggleAt: Vector2,
	chipAt: Vector2,
	chipWidth: number,
	-- what its words say now: its line, whether infinite boost shows on, and its moves' names
	said: string,
	infinite: boolean?,
	moveNames: { string },
}

-- A small button of the HUD's glass with its words, which does `act` when pressed.
local function button(parent: Instance, name: string, text: string, order: number, act: () -> ()): TextButton
	local b = Theme.button(parent, name, text, "plain", UDim2.fromOffset(0, BUTTON_H))
	b.TextSize = 10 -- the mockup's size: Theme.button sizes its words from it
	b.LayoutOrder = order
	b.Activated:Connect(function()
		act()
	end)
	return b
end

-- Its gui, full-screen so the panel can sit in the HUD's open water (Hud.area), and its fold button. The panel itself
-- is built as it opens (buildChip).
local function makePanel(): Panel
	local gui = Instance.new("ScreenGui")
	gui.Name = "DevPanel"
	gui.ResetOnSpawn = false
	gui.ScreenInsets = Enum.ScreenInsets.None
	-- under the HUD, as the spawner is, so a HUD window opened over it covers it (it drew over the backpack in Studio)
	gui.DisplayOrder = -1
	-- Roblox's Text Size setting would draw its words bigger than their buttons (TextHold)
	TextHold.watch(gui)
	gui.Parent = player:WaitForChild("PlayerGui")
	-- the fold button, its own in the HUD's top row (place)
	local toggleBox = Theme.frame(gui, "AdminToggle", UDim2.fromOffset(54, BUTTON_H))
	toggleBox.AnchorPoint = Vector2.new(1, 0.5)
	local toggleScale = Instance.new("UIScale")
	toggleScale.Parent = toggleBox
	local toggle = Theme.button(toggleBox, "Toggle", "admin", "coin", UDim2.fromScale(1, 1))
	toggle.TextSize = 10 -- the mockup's size: Theme.button sizes its words from it
	return {
		gui = gui,
		toggle = toggle,
		toggleBox = toggleBox,
		toggleScale = toggleScale,
		chip = nil,
		label = nil,
		scale = nil,
		grid = nil,
		boost = nil,
		moves = {},
		toggleShown = nil,
		chipShown = nil,
		drawnScale = 0,
		toggleAt = Vector2.new(-1, -1),
		chipAt = Vector2.new(-1, -1),
		chipWidth = -1,
		said = "",
		infinite = nil,
		moveNames = {},
	}
end

-- The panel: a chip of the HUD's glass with the line about your shark over a grid of its buttons, one for each of
-- `acts` in their order. Built hidden: `place` shows it where it goes.
local function buildChip(p: Panel, acts: { Act })
	local chip = Theme.chip(p.gui, "Chip", UDim2.fromOffset(WIDTH, 0), nil, 12)
	chip.AnchorPoint = Vector2.new(1, 0)
	chip.AutomaticSize = Enum.AutomaticSize.Y
	chip.Visible = false
	Theme.noRim(chip)
	local scale = Instance.new("UIScale")
	scale.Scale = if p.drawnScale > 0 then p.drawnScale else 1
	scale.Parent = chip
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 8)
	pad.PaddingRight = UDim.new(0, 8)
	pad.PaddingTop = UDim.new(0, 6)
	pad.PaddingBottom = UDim.new(0, 7)
	pad.Parent = chip
	local stack = Instance.new("UIListLayout")
	stack.Padding = UDim.new(0, 5)
	stack.SortOrder = Enum.SortOrder.LayoutOrder
	stack.Parent = chip
	-- the header: the line about your shark
	local head = Theme.frame(chip, "Head", UDim2.new(1, 0, 0, BUTTON_H))
	head.AutomaticSize = Enum.AutomaticSize.Y
	head.LayoutOrder = 1
	local label = Theme.text(head, "Text", "", 9, false, Theme.C.ink, 1)
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextYAlignment = Enum.TextYAlignment.Top
	label.TextWrapped = true
	label.AutomaticSize = Enum.AutomaticSize.Y
	label.Position = UDim2.fromOffset(0, 1)
	label.Size = UDim2.fromScale(1, 0)
	label.LineHeight = 1.05
	local grid = Theme.frame(chip, "Buttons", UDim2.fromScale(1, 0))
	grid.AutomaticSize = Enum.AutomaticSize.Y
	grid.LayoutOrder = 2
	local cells = Instance.new("UIGridLayout")
	cells.CellPadding = UDim2.fromOffset(4, 4)
	-- a little narrower than a third, so rounding never pushes the third to the next row
	cells.CellSize = UDim2.new(1 / COLUMNS, -4, 0, BUTTON_H)
	cells.FillDirectionMaxCells = COLUMNS
	cells.SortOrder = Enum.SortOrder.LayoutOrder
	cells.Parent = grid
	local moves: { TextButton } = {}
	local boost: TextButton? = nil
	for order, a in acts do
		local made = button(grid, a.name, a.text, order, a.act)
		if a.name == "Boost" then
			boost = made
		elseif string.match(a.name, "^Move%d+$") then
			table.insert(moves, made)
		end
	end
	p.chip, p.label, p.scale, p.grid, p.boost, p.moves = chip, label, scale, grid, boost, moves
	-- nothing on the new one is as the last one's was left
	p.chipShown = false
	p.chipAt = Vector2.new(-1, -1)
	p.chipWidth = -1
	p.said = ""
	p.infinite = nil
	p.moveNames = {}
end

-- Lets the panel go (it stayed folded): its button stays.
local function dropChip(p: Panel)
	local chip = p.chip
	if chip then
		chip:Destroy()
	end
	p.chip, p.label, p.scale, p.grid, p.boost, p.moves = nil, nil, nil, nil, nil, {}
	p.chipShown = false
end

-- The fold button in the HUD's top row, left of cash; open, the panel under the big buttons at the top right, left
-- of the depth meter (or the player board), as wide as that water allows up to WIDTH, sized with the HUD. The spawner,
-- open, takes the right of that water; the panel keeps left of it, and where that leaves it under MIN_WIDTH (phones)
-- it hides until the spawner closes. Neither shows while the settings' "admin panel" switch is off (AdminHidden).
local MIN_WIDTH = 160
local function show(p: Panel, toggle: boolean, chip: boolean)
	if toggle ~= p.toggleShown then
		p.toggleShown = toggle
		p.toggleBox.Visible = toggle
	end
	if chip ~= p.chipShown then
		p.chipShown = chip
		local made = p.chip
		if made then
			made.Visible = chip
		end
	end
end
-- Called four times a second, so it asks for and writes only what the panel as it is needs: hidden, nothing; folded,
-- its button's place; open, the panel's too. And it writes only what has changed.
local function place(p: Panel, open: boolean)
	if player:GetAttribute("AdminHidden") == true then
		show(p, false, false)
		return
	end
	local toggleAt, panelAt, room = Hud.adminSpot(not open)
	local inset = GuiService:GetGuiInset()
	local s = Theme.scale
	local chip, chipScale = p.chip, p.scale
	if s ~= p.drawnScale then
		p.drawnScale = s
		p.toggleScale.Scale = s
		if chipScale then
			chipScale.Scale = s
		end
	end
	local at = Vector2.new(toggleAt.X + inset.X, toggleAt.Y + inset.Y)
	if at ~= p.toggleAt then
		p.toggleAt = at
		p.toggleBox.Position = UDim2.fromOffset(at.X, at.Y)
	end
	if not (open and chip) then
		show(p, true, false)
		return
	end
	local right = panelAt.X
	local spawner = player.PlayerGui:FindFirstChild("Spawner")
	local sp = spawner and spawner:FindFirstChild("Panel")
	if sp and sp:IsA("GuiObject") and sp.Visible and sp.AbsolutePosition.X < right then
		room -= right - (sp.AbsolutePosition.X - 8 * s)
		right = sp.AbsolutePosition.X - 8 * s
	end
	show(p, true, room / s >= MIN_WIDTH)
	local width = math.min(WIDTH, room / s)
	if width ~= p.chipWidth then
		p.chipWidth = width
		chip.Size = UDim2.fromOffset(width, 0)
	end
	local chipAt = Vector2.new(right + inset.X, panelAt.Y + inset.Y)
	if chipAt ~= p.chipAt then
		p.chipAt = chipAt
		chip.Position = UDim2.fromOffset(chipAt.X, chipAt.Y)
	end
end

function DevPanel.start()
	-- Growth eases in on the shark (its Growth attribute), so a step from what's shown could land under where it was
	-- already going: steps a few seconds apart go on from the last one asked for, and only later from what's shown.
	local asked: number? = nil
	local askedAt = -math.huge
	local function grow(step: number)
		local model = currentModel()
		local g = if model then model:GetAttribute("Growth") else nil
		local from = if asked and os.clock() - askedAt < 4 then asked else (if type(g) == "number" then g else 0)
		local target = math.clamp(from + step, 0, 1)
		asked, askedAt = target, os.clock()
		Net.DevEat.Fire(EatProtocol.DEV_GROWTH, target)
	end
	local order = SharkSizes.order

	local function swap(step: number)
		local model = currentModel()
		local species = model and model:GetAttribute("Species")
		local at = if type(species) == "string" then table.find(order, species) or 0 else 0
		Net.DevShark.Fire((at - 1 + step) % #order + 1)
	end
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed then
			return
		end
		-- Ctrl+N and Ctrl+B, since N and B open the HUD's shop and backpack
		local ctrl = UserInputService:IsKeyDown(Enum.KeyCode.LeftControl)
			or UserInputService:IsKeyDown(Enum.KeyCode.RightControl)
		if input.KeyCode == Enum.KeyCode.N and ctrl then
			swap(1)
		elseif input.KeyCode == Enum.KeyCode.B and ctrl then
			swap(-1)
		elseif input.KeyCode == Enum.KeyCode.I then
			player:SetAttribute("DevInfiniteBoost", player:GetAttribute("DevInfiniteBoost") == false)
		elseif input.KeyCode == Enum.KeyCode.Equals then
			grow(0.1)
		elseif input.KeyCode == Enum.KeyCode.Minus then
			grow(-0.1)
		elseif input.KeyCode == Enum.KeyCode.J then
			Net.DevEat.Fire(EatProtocol.DEV_HUNTER, 0)
		end
	end)
	-- The same through an attribute, for playtests: set DevSharkCommand to "next", "back" or a species.
	player:GetAttributeChangedSignal("DevSharkCommand"):Connect(function()
		local command = player:GetAttribute("DevSharkCommand")
		if command == "next" then
			swap(1)
		elseif command == "back" then
			swap(-1)
		elseif type(command) == "string" and table.find(order, command) then
			Net.DevShark.Fire(table.find(order, command) :: number)
		end
	end)
	player:GetAttributeChangedSignal("DevTeleportCommand"):Connect(function()
		local cframe = player:GetAttribute("DevTeleportCommand")
		if typeof(cframe) == "CFrame" then
			local p, look = cframe.Position, cframe.LookVector
			Net.DevTeleport.Fire(p.X, p.Y, p.Z, look.X, look.Y, look.Z)
		end
	end)
	player:GetAttributeChangedSignal("DevEatCommand"):Connect(function()
		local command = player:GetAttribute("DevEatCommand")
		local word, value = string.match(if type(command) == "string" then command else "", "^(%a+)%s*([%d%.]*)")
		if word == "hunter" then
			Net.DevEat.Fire(EatProtocol.DEV_HUNTER, 0)
		elseif word == "growth" and tonumber(value) then
			Net.DevEat.Fire(EatProtocol.DEV_GROWTH, tonumber(value) :: number)
		end
	end)
	player:GetAttributeChangedSignal("DevResetCommand"):Connect(function()
		Net.RequestReset.Fire(nil)
	end)
	player:GetAttributeChangedSignal("DevJunkPacketCommand"):Connect(function()
		local remote = ReplicatedStorage:FindFirstChild("SHARK_BLINK_RELIABLE_REMOTE") :: RemoteEvent
		remote:FireServer(buffer.create(2000), {})
	end)
	player:GetAttributeChangedSignal("DevZoomCommand"):Connect(function()
		local command = player:GetAttribute("DevZoomCommand")
		local factor = tonumber(string.match(if type(command) == "string" then command else "", "^(%S+)"))
		if factor and factor > 0 then
			Input.addZoomFactor(factor)
		end
	end)
	player:GetAttributeChangedSignal("DevEffectCommand"):Connect(function()
		local command = player:GetAttribute("DevEffectCommand")
		local text = string.match(if type(command) == "string" then command else "", "^[^#]*") or ""
		if string.match(text, "^hurt") then
			EatEffects.hurt()
		elseif string.match(text, "^ate") then
			Hud.ate(nil)
		elseif string.match(text, "^ghosts") then
			Hud.ghosts(tonumber(string.match(text, "^ghosts%s+(%d+)")) or 12)
		elseif string.match(text, "^card") then
			Hud.playerCard(nil)
		end
	end)
	player:GetAttributeChangedSignal("DevShiftLockCommand"):Connect(function()
		Input.setShiftLock(player:GetAttribute("DevShiftLockCommand") == true)
	end)

	-- the session's memory log runs from here on, whether or not the test is ever asked for
	MemoryTest.start()
	local panel = makePanel()
	local open = RunService:IsStudio()
	local function playMove(i: number)
		local model = currentModel()
		local name = model and SharkLooks.moves(model)[i]
		if name then
			-- through the attribute SharkLooks listens to, a nonce so the same move plays again
			player:SetAttribute("DevPlayMove", name .. "#" .. tostring(os.clock()))
		end
	end
	local function explore(command: string)
		-- the map prototype's explorer runs a command each time its ExploreCommand changes
		player:SetAttribute("ExploreCommand", nil)
		player:SetAttribute("ExploreCommand", command)
	end
	-- what each button does, by its name, and the buttons in their order (buildChip makes one for each)
	local acts: { [string]: () -> () } = {}
	local listed: { Act } = {}
	local function add(name: string, text: string, act: () -> ())
		acts[name] = act
		table.insert(listed, { name = name, text = text, act = act })
	end
	add("Back", "< shark", function()
		swap(-1)
	end)
	add("Next", "shark >", function()
		swap(1)
	end)
	add("Hunter", "hunter", function()
		Net.DevEat.Fire(EatProtocol.DEV_HUNTER, 0)
	end)
	add("Shrink", "shrink", function()
		grow(-0.1)
	end)
	add("Grow", "grow", function()
		grow(0.1)
	end)
	add("Boost", "boost", function()
		local on = if RunService:IsStudio()
			then player:GetAttribute("DevInfiniteBoost") ~= false
			else player:GetAttribute("DevInfiniteBoost") == true
		player:SetAttribute("DevInfiniteBoost", not on)
	end)
	for i = 1, 7 do
		add("Move" .. i, "move", function()
			playMove(i)
		end)
	end
	add("Spawner", "spawner", function()
		Spawner.toggle()
	end)
	add("MemTest", "mem test", function()
		MemoryTest.toggle()
	end)
	add("MemLog", "mem log", function()
		MemoryTest.log()
	end)
	if workspace:FindFirstChild("Map") then
		add("NextPlace", "next place", function()
			explore("next")
		end)
		add("Time", "time", function()
			explore("time")
		end)
	end
	-- when it was last folded: one that stays folded for FOLD_KEEP is let go
	local foldedAt = os.clock()
	-- since its words were last brought up to date (four times a second, and at once as it opens)
	local elapsed = math.huge
	local function fold()
		if open and not panel.chip then
			buildChip(panel, listed)
		end
		local grid, words = panel.grid, panel.label
		if grid and words then
			grid.Visible = open
			words.Visible = open
		end
		panel.toggle.Text = if open then "admin" else "admin +"
		foldedAt = os.clock()
		elapsed = math.huge
	end
	acts.Toggle = function()
		open = not open
		fold()
		place(panel, open)
	end
	panel.toggle.Activated:Connect(function()
		acts.Toggle()
	end)
	fold()
	-- For playtests, which can't click: DevPanelPress set to a button's name (anything after a "#" is ignored, so a
	-- nonce can press it again) does what pressing it does (tools/admin_playtest.py).
	player:GetAttributeChangedSignal("DevPanelPress"):Connect(function()
		local value = player:GetAttribute("DevPanelPress")
		local name = if type(value) == "string" then string.match(value, "^[^#]+") else nil
		local act = name and acts[name]
		if act then
			act()
		end
	end)
	-- the settings' switch shows and hides it at once
	player:GetAttributeChangedSignal("AdminHidden"):Connect(function()
		place(panel, open)
	end)
	Probe.connect(RunService.Heartbeat, "Dev", function(dt)
		elapsed += dt
		if elapsed < 0.25 then
			return
		end
		elapsed = 0
		-- Its button keeps its place in the HUD's top row. Folded (as it starts in a live server) or hidden, that's all:
		-- the line about your shark, the fish counted and the buttons' words are for an open panel, and until
		-- 2026-11-21 were read and counted four times a second behind a folded one.
		place(panel, open)
		local label, boost = panel.label, panel.boost
		if not (open and label and boost) then
			-- folded for long enough, the panel goes; the next opening builds it again
			if not open and panel.chip and os.clock() - foldedAt >= FOLD_KEEP then
				dropChip(panel)
			end
			return
		end
		local model = currentModel()
		local species = if model then model:GetAttribute("Species") else nil
		local length = if model then model:GetAttribute("Length") else nil
		local name = if type(species) == "string" then species else "?"
		local g = if model then model:GetAttribute("Growth") else nil
		local growth = if type(g) == "number" then g else 0
		local meshes = ReplicatedStorage:FindFirstChild("SharkMeshes")
		local look = if meshes and meshes:FindFirstChild(name) then "imported mesh" else "stand-in"
		local schools, fish, meshed = FishLooks.stats()
		local fishMeshes = 0
		for _, has in meshed do
			if has then
				fishMeshes += 1
			end
		end
		local infinite = if RunService:IsStudio()
			then player:GetAttribute("DevInfiniteBoost") ~= false
			else player:GetAttribute("DevInfiniteBoost") == true
		local sea = player:GetAttribute("SeaStatus")
		-- the pace, and the level where memory holds it under that
		local pace = player:GetAttribute("QualityPace")
		local level = player:GetAttribute("QualityNow")
		local quality = if type(pace) ~= "number"
			then "?"
			elseif type(level) == "number" and level < pace then string.format("%d (memory holds %d)", pace, level)
			else tostring(pace)
		local device = player:GetAttribute("QualityDevice")
		local saved = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
		local said = string.format(
			"%s, %s, %.1f studs, %s (%d of %d)\ngrowth %.0f%%, fish %d schools, %d drawn, %d meshed\nsea %s; quality %s, Roblox %s\n%s\nmemory's lines %s",
			name,
			SharkSizes.tier(name) or "?",
			if type(length) == "number" then length else 0,
			look,
			table.find(SharkSizes.order, name) or 0,
			#SharkSizes.order,
			100 * growth,
			schools,
			fish,
			fishMeshes,
			if type(sea) == "string" and sea ~= "" then sea else "?",
			quality,
			if saved == 0 then "auto" else tostring(saved),
			memoryLine(),
			if type(device) == "string" then device else "?"
		)
		-- written only when it says something new (its memory line and its counts change most times)
		if said ~= panel.said then
			panel.said = said
			label.Text = said
		end
		-- "inf boost", gold while it's on and plain glass while the meter's in use (its longer words didn't fit)
		if infinite ~= panel.infinite then
			panel.infinite = infinite
			boost.Text = "inf boost"
			local fill = boost:FindFirstChildOfClass("UIGradient")
			if fill then
				fill.Color = if infinite
					then ColorSequence.new({
						ColorSequenceKeypoint.new(0, Theme.C.coin1),
						ColorSequenceKeypoint.new(0.6, Theme.C.coin2),
						ColorSequenceKeypoint.new(1, Theme.C.coin3),
					})
					else ColorSequence.new(Theme.C.b1, Theme.C.b2)
				fill.Transparency = if infinite then NumberSequence.new(0) else Theme.alpha(0.95, 0.97)
			end
			boost.TextColor3 = if infinite then Theme.C.coinInk else Theme.C.ink
			local words = boost:FindFirstChild("Label")
			local outline = words and words:FindFirstChildOfClass("UIStroke")
			if outline then
				-- dark words on gold need no outline
				outline.Enabled = not infinite
			end
		end
		local moves = if model then SharkLooks.moves(model) else {}
		for i, b in panel.moves do
			local move = moves[i] or ""
			if move ~= panel.moveNames[i] then
				panel.moveNames[i] = move
				b.Text = move
				b.Visible = move ~= ""
			end
		end
	end)
end

return DevPanel
