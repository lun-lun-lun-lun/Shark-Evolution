--!nocheck
-- Spec: wiki/systems/ui.md (HUD v2, Sizing on every screen)
-- The game's own HUD, started with no Studio in rur, the offline UI renderer (wiki/systems/offline-tools.md):
--
--   python tools/hud_check.py
--
-- A fixture: rur calls the function below once, with what `--controls` held. It starts src/client/Hud as
-- init.client.luau does, on a shark that stands in for the player's, then plays the list of timed steps
-- tools/hud_check.py wrote, on rur's virtual clock, and prints what each step read as a `DATA|` line. rur lays the
-- HUD out and draws it as Studio does, and hud_check.py makes the checks tools/hud_playtest.py makes in Studio.
--
-- Stand-ins, all kept out of the game's code:
-- - No server: the two remotes Blink's server module makes (the settings pane loads the music, which loads the
--   client's network module, which waits for them), and a model in workspace.Sharks with the attributes the server
--   gives a shark, owned by the local player, for the size ring, the compass and the depth meter to read.
-- - No Input Action System: rur makes InputContext, InputAction and InputBinding, but a key never presses an action
--   and InputAction:Fire does nothing. `press` here calls what Hud.luau's keys() connects to each action's Pressed,
--   so that table has to follow keys(): a press stops the run if the HUD made no action of that name, and the
--   `bound` step prints every action's key for hud_check.py to check. What stays unchecked offline is Pressed
--   reaching its handler, and its typing and Ctrl guards.
-- - No uploaded images: the icon sheets and the bubble sheets are read from art/ui (hud_icons.png,
--   hud_icons_outlined.png, hud_bubbles.png, hud_bubble_panels.png, hud_bubble_fills.png, and the three small sheets),
--   the files that were uploaded (their ASSETs are swapped for file:// addresses before Theme and Bubbles read them).
--   Players' faces don't draw.
-- - DevPanel isn't started (it needs the eat effects): `ghosts` calls Hud.ghosts, as its "ghosts 19" command does.
--
-- Steps, each `{ t = seconds, ... }` in order:
--   { device = "844x390 safe=47,0,47,21 bar=58,151 touch" }   Workspace's HudDevice attribute ("" clears it)
--   { press = "Backpack" }                                    an action of the HUD's "Hud" InputContext
--   { ghosts = 19 }                                           stand-in players (0 takes them away)
--   { backdrop = false }                                      hides the stand-in screen's dark backing (tools/hud_overlay.py)
--   { read = "boxes", as = "board" }                          prints DATA|board|<JSON>: "play", "boxes" or "window"
--   { bound = true }                                          prints DATA|bound|{ action = key name }
--   { open = "settings" }                                     opens a window by its name (one with no key)
--   { back = true }                                           the HUD's back (Esc, a gamepad's B): Hud.back
--   { menu = true }                                           Roblox's menu opening: Hud.closeAll
--   { cash = 50 }                                             the stand-in cash, as a sale or a purchase sets it
--   { say = "words", kind = "warn" }                          an alert, as the game's toasts send them (Hud.say)
--   { scroll = "Grid", y = 60 }                               scrolls a list in the open window to y
--   { hudSize = 1.1 }                                         the settings' HUD size
--   { progress = "eat", n = 3 }                               the stand-in quests' progress (StandIn.progress)
--   { watchAlerts = true }                                    from now on notes each alert as it shows (read "state")
--   { read = "state", as = "x" }                              what's open, asked, shown and held (readState)
--   { where = { "Hotbar.Slot3.Box" }, as = "w" }              prints where each part's middle is on the screen, by
--                                                             its path of names from the HUD's root, for a mouse
--                                                             to be moved there
--   { quality = 0 }                                           the client's quality level, as Quality shows one (the
--                                                             HUD's idle motion stops at 0 and 1: ui.md, A quiet HUD);
--                                                             with `memory = 0` that's the pace, and the level is held
--                                                             at `memory` or under, as memory's line holds it
--   { watch = true }                                          from now on counts every property written under the
--                                                             HUD's ScreenGui (read "changes" prints and clears it)
--   { read = "count", as = "c" }                              how many instances the HUD's ScreenGui holds, by class,
--                                                             and by part (`under = "Hotbar.SizeRing"` counts that
--                                                             part's own children instead of the root's)
--   { cool = "sonar", s = 3 }                                 an item cooling down for that long, as using it does
--   { reduce = true }                                         the settings' reduce motion switch, flipped
--   { read = "changes", as = "x" }                            what was written since `watch` or the last such read,
--                                                             how often TextHold fitted a text, what moves by itself
--                                                             (idle tweens, bubbles), cooldown shades, name tags
--   { read = "frames", as = "f" }                             which frame of its loop each bubble shows: its image's
--                                                             corner in its sheet, by its path from the HUD's root
--                                                             (to set two builds, or two moments, side by side)
--   { read = "heap", as = "h" }                               the scripts' heap in KB (gcinfo), for a long run's floor
--   { skip = "SizeRing,DepthMeter" }                          leaves those modules' frame work out from now on (their
--                                                             step and update do nothing), to find what a frame's
--                                                             garbage or writes are made of
--   { hudSheets = "small" }                                   the player's HudSheets attribute, as the settings' HUD
--                                                             images row sets it ("" clears it)
--   { placeSheets = true }                                    Workspace's HudSmallSheets attribute, the place's switch
--   { read = "images", as = "i" }                             which sheets the images under the HUD's ScreenGui name:
--                                                             how many a sharp one and how many its small one, by
--                                                             sheet, and how far into its sheet any rectangle reaches
--   { read = "sheets", as = "s" }                             the three sheets' places as the game's modules hold
--                                                             them, sharp and small, to check one is half the other
--   { read = "geometry", as = "g" }                           every GuiObject under the HUD's root in order: its box
--                                                             on the screen, and for an image its sheet, rectangle,
--                                                             slice and slice scale (to set a run drawn from the
--                                                             small sheets beside one drawn from the sharp ones)
--
-- `controls.bubbles`, `.panels` and `.fills` of "none" empty that sheet's ASSET instead, so the HUD draws what it
-- drew before the sheet went up (metal buttons, glass, a dark box for a cooldown): the fallbacks stay checked.
--
-- The small sheets (ui.md, Small sheets), which the game has since they went up (2026-11-21): `controls.small` gives
-- the file of each one that can be drawn in this run (`bubbles`, `panels`, `outlined`: its module's SMALL.ASSET is set
-- to it, as the big sheets' are), or "none" for one that can't, which empties its SMALL.ASSET as it was before that
-- sheet went up; one not named stays as its module has it. `controls.place` is Workspace's HudSmallSheets and
-- `controls.player` the player's HudSheets, both set before the HUD starts, as a place and a kept setting would have
-- them. `controls.phone` (true or false) stands in for the test of a phone or tablet (QualityStart.small), since rur
-- calls every screen Small: with it false a run is a computer, whatever rur says. `controls.dev` sets Workspace's
-- DevSmallSheets before the HUD's modules load, Studio's way to draw the small sheets from local copies with none
-- uploaded.
--
-- Taps, holds, right-clicks, drags, the wheel and keys come from rur's own pointer and keyboard, through --actions
-- (tools/hud_check.py's behaviour runs), at the same virtual times as these steps.
--
-- The three reads are tools/hud_playtest.py's READ, BOXES and WINDOW_BOX, which it runs in Studio's client, line for
-- line (a client can't loadstring, here or in Roblox, so they can't be sent in). Change them together.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

-- The HUD's actions, run as their keys would run them (Hud.action, which each action's Pressed calls, with its guards).
local function handlers(client: Instance): { [string]: () -> () }
	local Hud = require(client.Hud.Hud)
	local out = {}
	for _, name in
		{
			"Backpack",
			"Shop",
			"Sell",
			"Guide",
			"Quests",
			"Players",
			"Slot1",
			"Slot2",
			"Slot3",
			"Slot4",
			"Slot5",
			"Slot6",
		}
	do
		out[name] = function()
			Hud.action(name)
		end
	end
	for i = 7, 8 do
		out["Slot" .. i] = function()
			Hud.action("Slot" .. i)
		end
	end
	return out
end

-- The keys the HUD bound, by action, read from the InputContext keys() made: { Backpack = "B", ... }.
local function bound(client: Instance): { [string]: string }
	local out = {}
	local context = client.Hud.Hud:FindFirstChild("Hud")
	for _, action in (if context then context:GetChildren() else {}) do
		local binding = action:FindFirstChildOfClass("InputBinding")
		out[action.Name] = if binding then binding.KeyCode.Name else ""
	end
	return out
end

-- The limit that holds a text object: its size on the screen, under every UIScale over it, rounded up (TextHold.limit).
-- The reads allow one either way, for a scale that is on the move.
local function holdLimit(t: Instance): number
	local scale = 1
	local at: Instance? = t
	while at do
		local own = at:FindFirstChildOfClass("UIScale")
		if own then
			-- a scale that animates holds its text at the scale it rests at (TextHold.REST)
			local rest = own:GetAttribute("HoldAt")
			scale *= if type(rest) == "number" then rest else own.Scale
		end
		at = at.Parent
	end
	return math.max(1, math.ceil((t :: any).TextSize * scale - 1e-3))
end

local function hudGui(): ScreenGui?
	return Players.LocalPlayer.PlayerGui:FindFirstChild("Hud")
end

-- hud_playtest.py's READ: what the HUD shows.
local function readPlay(): { [string]: any }
	local gui = hudGui()
	local out: { [string]: any } = { gui = gui ~= nil }
	if gui then
		local root = gui:FindFirstChild("Root", true)
		out.parts = {}
		for _, c in (root and root:GetChildren() or {}) do
			if c:IsA("GuiObject") and c.Visible then
				table.insert(out.parts, c.Name)
			end
		end
		local win = root and root:FindFirstChild("Window")
		out.window = win and win.Visible or false
		-- whether the shift lock button shows it on (touch screens only)
		local shift = root and root:FindFirstChild("ShiftLock")
		out.shiftLock = if shift then shift:GetAttribute("On") == true else nil
		local title = win and win:FindFirstChild("Header") and win.Header:FindFirstChild("Title")
		out.title = title and title.Text or ""
		-- the settings window's rows: their names, and whether they scroll (a phone's window is shorter than them)
		local rows = win and win:FindFirstChild("Rows", true)
		if rows and rows:IsA("ScrollingFrame") then
			out.settingsScrolls = rows.AbsoluteCanvasSize.Y > rows.AbsoluteSize.Y + 1
			local names = {}
			for _, d in rows:GetDescendants() do
				if d:IsA("TextLabel") and d.Name == "Label" then
					table.insert(names, d.Text)
				end
			end
			out.settingsRows = names
		end
		-- what the water reads: how see-through the settings make the sea and its whitecaps
		out.seaTransparency = Players.LocalPlayer:GetAttribute("SeaTransparency")
		out.whitecapTransparency = Players.LocalPlayer:GetAttribute("WhitecapTransparency")
		local n = 0
		for _, d in gui:GetDescendants() do
			if d:IsA("GuiObject") then
				n += 1
			end
		end
		out.guiObjects = n
		local scale = root and root:FindFirstChildOfClass("UIScale")
		out.scale = scale and scale.Scale or 0
		local bar = root and root:FindFirstChild("Hotbar")
		local lifted = {}
		for _, d in (bar and bar:GetDescendants() or {}) do
			if d:IsA("Frame") and d.Name == "Box" and d.Position.Y.Offset < 0 then
				table.insert(lifted, d.Parent.Name)
			end
		end
		out.lifted = lifted
		-- text Roblox's Text Size setting could still resize (src/client/Hud/TextHold.luau)
		local loose, looseWhich = 0, ""
		for _, t in gui:GetDescendants() do
			if (t:IsA("TextLabel") or t:IsA("TextButton") or t:IsA("TextBox")) and not (t :: any).TextScaled then
				local c = t:FindFirstChildOfClass("UITextSizeConstraint")
				local ok = c ~= nil and math.abs(c.MaxTextSize - holdLimit(t)) <= 1
				if ok and (t :: any).RichText and string.find((t :: any).Text, "<font[^>]*size") then
					ok = false
				end
				if not ok then
					loose += 1
					if looseWhich == "" then
						looseWhich = t:GetFullName():sub(-60)
					end
				end
			end
		end
		out.loose = loose
		out.looseWhich = looseWhich
	end
	return out
end

-- hud_playtest.py's BOXES: every part's box on the stand-in screen, in its pixels, and the smallest text drawn.
local function readBoxes(): { [string]: any }
	local gui = hudGui() :: ScreenGui
	local device = gui:FindFirstChild("Device")
	local root = gui:FindFirstChild("Root", true)
	local k = device:FindFirstChildOfClass("UIScale").Scale
	local origin = device.AbsolutePosition
	local function box(g)
		if not g or not g:IsA("GuiObject") or not g.Visible then
			return nil
		end
		local p = (g.AbsolutePosition - origin) / k
		local s = g.AbsoluteSize / k
		return { p.X, p.Y, s.X, s.Y }
	end
	local out = {
		boxes = {},
		layout = root:FindFirstChildOfClass("UIScale").Scale,
		chipOutline = root:GetAttribute("ChipOutline"),
	}
	local safe = device:FindFirstChild("Safe")
	out.safe = box(safe)
	for name, g in
		{
			Settings = root:FindFirstChild("Settings"),
			Cash = root:FindFirstChild("Cash"),
			Menu = root:FindFirstChild("Menu"),
			Depth = root:FindFirstChild("Compass") and root.Compass:FindFirstChild("Depth"),
			Backpack = root:FindFirstChild("Backpack"),
			Quests = root:FindFirstChild("Quests"),
			Meter = root:FindFirstChild("DepthMeter"),
			Ring = root:FindFirstChild("Hotbar")
				and root.Hotbar:FindFirstChild("SizeRing")
				and root.Hotbar.SizeRing:FindFirstChild("Inner", true),
			Boost = root:FindFirstChild("Boost"),
			ShiftLock = root:FindFirstChild("ShiftLock"),
			Board = root:FindFirstChild("DepthMeter") and root.DepthMeter:FindFirstChild("Board"),
			Roblox1 = device:FindFirstChild("RobloxButton1"),
			Roblox2 = device:FindFirstChild("RobloxButton2"),
			Chat = device:FindFirstChild("Chat"),
		}
	do
		out.boxes[name] = box(g)
	end
	-- each slot as it's drawn (a picked one raised), not the bar round them
	for i = 1, 8 do
		local holder = root:FindFirstChild("Hotbar") and root.Hotbar:FindFirstChild("Slot" .. i)
		out.boxes["Slot" .. i] = holder and holder.Visible and box(holder:FindFirstChild("Box")) or nil
	end
	local smallest, which = 99, ""
	for _, t in root:GetDescendants() do
		if t:IsA("TextLabel") and t.Text ~= "" then
			local shown = true
			local a = t
			while a and a ~= root do
				if a:IsA("GuiObject") and not a.Visible then
					shown = false
					break
				end
				a = a.Parent
			end
			if shown and t.TextTransparency < 1 then
				local line = if string.find(t.FontFace.Family, "Montserrat") then 1.219 else 1.364
				local px = t.TextSize / line * out.layout
				if px < smallest then
					smallest, which = px, t:GetFullName():sub(-40) .. " " .. t.Text
				end
			end
		end
	end
	out.smallest = smallest
	out.which = which
	-- text Roblox's Text Size setting could still resize (src/client/Hud/TextHold.luau)
	local loose, looseWhich = 0, ""
	for _, t in gui:GetDescendants() do
		if (t:IsA("TextLabel") or t:IsA("TextButton") or t:IsA("TextBox")) and not (t :: any).TextScaled then
			local c = t:FindFirstChildOfClass("UITextSizeConstraint")
			local ok = c ~= nil and math.abs(c.MaxTextSize - holdLimit(t)) <= 1
			if ok and (t :: any).RichText and string.find((t :: any).Text, "<font[^>]*size") then
				ok = false
			end
			if not ok then
				loose += 1
				if looseWhich == "" then
					looseWhich = t:GetFullName():sub(-60)
				end
			end
		end
	end
	out.loose = loose
	out.looseWhich = looseWhich
	local n = 0
	for _, g in gui:GetDescendants() do
		if g:IsA("GuiObject") and not g:IsDescendantOf(device) or (g:IsA("GuiObject") and g:IsDescendantOf(root)) then
			n += 1
		end
	end
	out.objects = n
	return out
end

-- hud_playtest.py's WINDOW_BOX: the open window's box on the stand-in screen, and whether it shows.
local function readWindow(): { any }
	local gui = hudGui() :: ScreenGui
	local device = gui:FindFirstChild("Device")
	local root = gui:FindFirstChild("Root", true)
	local k = device:FindFirstChildOfClass("UIScale").Scale
	local w = root:FindFirstChild("Window")
	if not w then
		-- (the window is built as one opens, since 2026-11-21: none up is a failed check, not an error)
		return { 0, 0, 0, 0, false }
	end
	local p = (w.AbsolutePosition - device.AbsolutePosition) / k
	local s = w.AbsoluteSize / k
	return { p.X, p.Y, s.X, s.Y, w.Visible }
end

-- Every alert that has shown since `watchAlerts`, in order.
local seenAlerts: { string } = {}

-- What's open, asked, shown and held: the behaviour runs' read (tools/hud_check.py).
local function readState(): { [string]: any }
	local client = StarterPlayer.StarterPlayerScripts.Client
	local H = client.Hud
	local Windows = require(H.Windows)
	local Popups = require(H.Popups)
	local Alerts = require(H.Alerts)
	local StandIn = require(H.StandIn)
	local Leaderboard = require(H.Leaderboard)
	local Theme = require(H.Theme)
	local gui = hudGui() :: ScreenGui
	local root = gui:FindFirstChild("Root", true) :: Frame
	local out: { [string]: any } = {}
	out.window = Windows.current()
	local win = root:FindFirstChild("Window") :: Frame?
	out.windowShown = win ~= nil and win.Visible
	-- what's built only when it's needed: the window (as one opens, gone once it has closed) and the tooltip (as one
	-- first shows)
	out.windowBuilt = win ~= nil
	out.tipBuilt = root:FindFirstChild("Tooltip") ~= nil
	out.tab = Windows.tab()
	local title = win and win:FindFirstChild("Header") and (win :: any).Header:FindFirstChild("Title")
	out.title = title and title.Text or ""
	out.confirm = Popups.confirming()
	out.card = Popups.cardOpen()
	local confirm = root:FindFirstChild("Confirm")
	local yes = confirm and confirm:FindFirstChild("Yes", true)
	out.yes = yes and (yes :: any).Text or nil
	out.alert = Alerts.current()
	local pill = root:FindFirstChild("Alert") :: GuiObject?
	out.alertZ = pill and pill.ZIndex or nil
	out.alertsSeen = table.clone(seenAlerts)
	local tipBox = root:FindFirstChild("Tooltip") :: GuiObject?
	local tipText = tipBox and tipBox:FindFirstChild("Text") :: TextLabel?
	out.tip = if tipBox and tipBox.Visible and tipText then tipText.Text else nil
	out.cash = StandIn.cash
	-- the counter as drawn, and the coins and items flying into it or the Backpack (Flyers)
	local amount = root:FindFirstChild("Cash") and (root :: any).Cash:FindFirstChild("Amount")
	out.cashShown = amount and tonumber((string.gsub(amount.Text, ",", ""))) or nil
	local flying = 0
	for _, c in root:GetChildren() do
		if c.Name == "Flyer" then
			flying += 1
		end
	end
	out.flyers = flying
	out.bar = table.clone(StandIn.bar)
	out.selected = StandIn.selected
	out.bag = table.clone(StandIn.bag)
	out.quests = #StandIn.quests
	local quests = root:FindFirstChild("Quests")
	local list = quests and quests:FindFirstChild("List", true) :: GuiObject?
	out.questsFolded = list ~= nil and not list.Visible
	out.board = Leaderboard.isOpen()
	out.reduce = Theme.reduce
	-- Every scale whose text is held somewhere other than where the scale is now (TextHold.ride: at rest a hold is the
	-- scale's own size, never under 1). A hold left up after a bump, or never raised for a hover, shows here; while a
	-- press or a bump is on its way there's one, and none once it has settled.
	local holds = {}
	for _, d in gui:GetDescendants() do
		if d:IsA("UIScale") then
			local held = d:GetAttribute("HoldAt")
			if type(held) == "number" and math.abs(held - math.max(1, d.Scale)) > 0.01 then
				local parent = d.Parent
				table.insert(
					holds,
					string.format("%s at %.3f held at %.3f", if parent then parent.Name else "?", d.Scale, held)
				)
			end
		end
	end
	out.holds = holds
	-- the window's lists: how far each is scrolled, and how far it could be
	out.scroll = {}
	out.scrollRoom = {}
	if win then
		for _, d in win:GetDescendants() do
			if d:IsA("ScrollingFrame") then
				out.scroll[d.Name] = d.CanvasPosition.Y
				out.scrollRoom[d.Name] = d.AbsoluteCanvasSize.Y - d.AbsoluteSize.Y
			end
		end
		-- the picked item in the backpack, and how many catches the sell window has picked
		local picked = win:FindFirstChild("Picked", true)
		local name = picked and picked:FindFirstChild("Name")
		out.picked = name and (name :: any).Text or nil
		local foot = win:FindFirstChild("Footer", true)
		local count = foot and foot:FindFirstChild("Picked", true)
		out.sellPicked = count and (count :: any).Text or nil
		-- from the root's middle to the window's, across, in the root's pixels
		local k = (root:FindFirstChildOfClass("UIScale") :: UIScale).Scale
		out.offCentre = (
			(win.AbsolutePosition.X + win.AbsoluteSize.X / 2) - (root.AbsolutePosition.X + root.AbsoluteSize.X / 2)
		) / k
	end
	local scrim = root:FindFirstChild("Scrim") :: TextButton?
	out.scrim = scrim and scrim.Visible and scrim.Interactable or false
	local motion = win and win:FindFirstChild("Switch", true)
	local knob = motion and motion:FindFirstChild("Knob")
	out.switchOn = knob and (knob :: any).Position.X.Offset > 10 or nil
	-- the graphics setting: what its stepper shows, the line under its name, and the level it holds (nil: auto)
	local graphics = win and win:FindFirstChild("Graphics", true)
	local stepper = graphics and graphics:FindFirstChild("Stepper")
	local choice = stepper and stepper:FindFirstChild("Choice")
	local said = graphics and graphics:FindFirstChild("Value")
	out.graphics = choice and (choice :: any).Text or nil
	out.graphicsSays = said and (said :: any).Text or nil
	-- how far the line's words end short of the stepper: they're never cut, so they must stay clear of it
	if said and stepper then
		out.graphicsRoom = (stepper :: any).AbsolutePosition.X
			- ((said :: any).AbsolutePosition.X + (said :: any).TextBounds.X)
	end
	out.qualityLevel = Players.LocalPlayer:GetAttribute("QualityLevel")
	-- the HUD images setting: whether Settings has its row, what its stepper shows and the line under its name, and
	-- the player's attribute it sets (nil: never chosen here)
	local images = win and win:FindFirstChild("HudImages", true)
	local imagesStepper = images and images:FindFirstChild("Stepper")
	local imagesChoice = imagesStepper and imagesStepper:FindFirstChild("Choice")
	local imagesSaid = images and images:FindFirstChild("Value")
	out.hudImages = imagesChoice and (imagesChoice :: any).Text or nil
	out.hudImagesSays = imagesSaid and (imagesSaid :: any).Text or nil
	out.hudSheets = Players.LocalPlayer:GetAttribute("HudSheets")
	return out
end

-- Which sheet an image's address is, of the three that have a small one: { address = { sheet, "sharp" or "small" } },
-- by the addresses the game's modules hold in this run (a file's, where the run gave one).
local function sheetOf(): { [string]: { string } }
	local H = StarterPlayer.StarterPlayerScripts.Client.Hud
	local out = {}
	for name, module in { buttons = H.BubbleSheet, panels = H.BubblePanels, icons = H.IconOutlined } do
		local held = require(module)
		for _, address in { held.ASSET, held.LOCAL } do
			if address ~= "" then
				out[address] = { name, "sharp" }
			end
		end
		for _, address in { held.SMALL.ASSET, held.SMALL.LOCAL } do
			if address ~= "" then
				out[address] = { name, "small" }
			end
		end
	end
	return out
end

-- Which sheets the images under the HUD's ScreenGui name: how many a sharp sheet and how many its small one (`by`
-- says which sheet), the first few that name a sharp one, and how far into its sheet any image's rectangle reaches
-- (`most`: the furthest right and bottom edges, to set against the sheet's size). With what's wanted beside it.
local function readImages(): { [string]: any }
	local gui = hudGui()
	local known = sheetOf()
	local out: { [string]: any } = { sharp = 0, small = 0, other = 0, none = 0, by = {}, most = {}, sharpWhich = {} }
	for _, d in (if gui then gui:GetDescendants() else {}) do
		if d:IsA("ImageLabel") or d:IsA("ImageButton") then
			local what = known[d.Image]
			if what then
				local key = what[1] .. "." .. what[2]
				out[what[2]] += 1
				out.by[key] = (out.by[key] or 0) + 1
				local reach = d.ImageRectOffset + d.ImageRectSize
				local most = out.most[key] or { 0, 0 }
				most[1], most[2] = math.max(most[1], reach.X), math.max(most[2], reach.Y)
				out.most[key] = most
				if what[2] == "sharp" and #out.sharpWhich < 6 then
					table.insert(out.sharpWhich, d:GetFullName():sub(-50))
				end
			elseif d.Image == "" then
				out.none += 1
			else
				out.other += 1
			end
		end
	end
	out.hudSheets = Players.LocalPlayer:GetAttribute("HudSheets")
	out.placeSheets = workspace:GetAttribute("HudSmallSheets")
	out.wanted = require(StarterPlayer.StarterPlayerScripts.Client.Hud.Panes).smallSheets
	return out
end

-- The three sheets' places as the game's modules hold them, the sharp set's and the small one's: each loop's frame
-- size, rate, frames' corners, slice and (the glass's) margin, radius and push; each icon's rectangle.
local function readSheets(): { [string]: any }
	local H = StarterPlayer.StarterPlayerScripts.Client.Hud
	local function loops(set: { [string]: any }): { [string]: any }
		local out = {}
		for key, loop in set do
			local frames = {}
			for i, corner in loop.frames do
				frames[i] = { corner.X, corner.Y }
			end
			local slice = loop.slice
			out[key] = {
				size = { loop.size.X, loop.size.Y },
				fps = loop.fps,
				frames = frames,
				slice = if slice then { slice.Min.X, slice.Min.Y, slice.Max.X, slice.Max.Y } else nil,
				margin = loop.margin,
				radius = loop.radius,
				push = loop.push,
			}
		end
		return out
	end
	local function icons(set: { [string]: Rect }): { [string]: any }
		local out = {}
		for name, rect in set do
			out[name] = { rect.Min.X, rect.Min.Y, rect.Max.X, rect.Max.Y }
		end
		return out
	end
	local buttons, panels, outlined = require(H.BubbleSheet), require(H.BubblePanels), require(H.IconOutlined)
	return {
		buttons = { sharp = loops(buttons.LOOPS), small = loops(buttons.SMALL.LOOPS) },
		panels = { sharp = loops(panels.LOOPS), small = loops(panels.SMALL.LOOPS) },
		icons = { sharp = icons(outlined.ICONS), small = icons(outlined.SMALL.ICONS) },
	}
end

-- Every GuiObject under the HUD's root, in the order they were made: { name, class, x, y, width, height } on the
-- screen, and for an image those six and then its sheet ("buttons.small", "icons.sharp", "other" or ""), its rectangle
-- in the sheet { x, y, w, h }, its scale type, its slice { left, top, right, bottom } and its slice scale. A run drawn
-- from the small sheets is set beside one drawn from the sharp ones with it: every box the same, every image's
-- rectangle, slice and scale its sharp one's for a sheet half the size.
local function readGeometry(): { [string]: any }
	local gui = hudGui()
	local root = gui and gui:FindFirstChild("Root", true)
	local known = sheetOf()
	local objects = {}
	for _, d in (if root then root:GetDescendants() else {}) do
		if d:IsA("GuiObject") then
			local p, s = d.AbsolutePosition, d.AbsoluteSize
			local row: { any } = { d.Name, d.ClassName, p.X, p.Y, s.X, s.Y }
			if d:IsA("ImageLabel") or d:IsA("ImageButton") then
				local what = known[d.Image]
				local at, size, slice = d.ImageRectOffset, d.ImageRectSize, d.SliceCenter
				row[7] = if what then what[1] .. "." .. what[2] elseif d.Image == "" then "" else "other"
				row[8] = { at.X, at.Y, size.X, size.Y }
				row[9] = d.ScaleType.Name
				row[10] = { slice.Min.X, slice.Min.Y, slice.Max.X, slice.Max.Y }
				row[11] = d.SliceScale
			end
			table.insert(objects, row)
		end
	end
	return { objects = objects }
end

-- How many instances each of the game's ScreenGuis holds, by class, and how many of the HUD's are GuiObjects: what a
-- phone keeps in memory for it (ui.md, Engine and budgets).
local function readCount(step: { [string]: any }?): { [string]: any }
	local out: { [string]: any } = { guis = {} }
	for _, gui in Players.LocalPlayer.PlayerGui:GetChildren() do
		local classes: { [string]: number } = {}
		local all, objects = 1, 0
		for _, d in gui:GetDescendants() do
			classes[d.ClassName] = (classes[d.ClassName] or 0) + 1
			all += 1
			if d:IsA("GuiObject") then
				objects += 1
			end
		end
		out.guis[gui.Name] = { instances = all, guiObjects = objects, classes = classes }
	end
	local hud = out.guis.Hud
	out.instances = hud and hud.instances or 0
	out.guiObjects = hud and hud.guiObjects or 0
	-- the HUD alone, without Studio's stand-in screen round it (HudDevice): the ScreenGui, its safe area and all in it
	local gui = hudGui()
	local safe = gui and gui:FindFirstChild("Safe", true)
	if safe then
		local objects = 1
		for _, d in safe:GetDescendants() do
			if d:IsA("GuiObject") then
				objects += 1
			end
		end
		out.hud = 2 + #safe:GetDescendants()
		out.hudObjects = objects
		-- and where they are: each part of the HUD (a child of its root, or of the part `under` names by its path
		-- from there), as { instances, GuiObjects }
		local root = safe:FindFirstChild("Root", true)
		for name in string.gmatch(if step and step.under then step.under else "", "[^.]+") do
			root = root and root:FindFirstChild(name)
		end
		local parts: { [string]: { number } } = {}
		for _, part in (if root then root:GetChildren() else {}) do
			local held = parts[part.Name] or { 0, 0 }
			held[1] += 1
			held[2] += if part:IsA("GuiObject") then 1 else 0
			for _, d in part:GetDescendants() do
				held[1] += 1
				held[2] += if d:IsA("GuiObject") then 1 else 0
			end
			parts[part.Name] = held
		end
		out.parts = parts
	end
	return out
end

-- Every property written under the HUD's ScreenGui since `watch` (or the last read), by "Name.Property", and how many
-- instances came and went: a HUD at rest should write nothing (ui.md, A quiet HUD). Reading clears it. `fits` counts
-- the times TextHold worked out a text object's limit (each is a walk up every ancestor): a press should fit none.
local written: { [string]: number } = {}
local writes, arrivals, departures, fits, asks = 0, 0, 0, 0, 0
local watching = false
local function watch()
	local gui = hudGui()
	if watching or not gui then
		return
	end
	watching = true
	local TextHold = require(StarterPlayer.StarterPlayerScripts.Client.Hud.TextHold)
	local limit = TextHold.limit
	TextHold.limit = function(text: Instance): number
		fits += 1
		return limit(text)
	end
	-- and the times the depth meter asked the open player board where a face's row is (eight reads from the engine)
	local Leaderboard = require(StarterPlayer.StarterPlayerScripts.Client.Hud.Leaderboard)
	local slot = Leaderboard.slot
	Leaderboard.slot = function(userId: number)
		asks += 1
		return slot(userId)
	end
	local function hook(instance: Instance)
		instance.Changed:Connect(function(property: string)
			-- where something is on the screen follows what was written; it isn't a write
			if string.sub(property, 1, 8) == "Absolute" or property == "TextBounds" or property == "TextFits" then
				return
			end
			writes += 1
			local key = instance.Name .. "." .. property
			written[key] = (written[key] or 0) + 1
		end)
	end
	for _, d in gui:GetDescendants() do
		hook(d)
	end
	gui.DescendantAdded:Connect(function(d: Instance)
		arrivals += 1
		hook(d)
	end)
	gui.DescendantRemoving:Connect(function()
		departures += 1
	end)
end

local function readChanges(): { [string]: any }
	local which = {}
	for key, n in written do
		table.insert(which, { key, n })
	end
	table.sort(which, function(a, b)
		return if a[2] ~= b[2] then a[2] > b[2] else a[1] < b[1]
	end)
	local top = {}
	for i = 1, math.min(12, #which) do
		top[i] = which[i][1] .. " x" .. which[i][2]
	end
	-- the properties written, without the instances' names: { ImageRectOffset = 194 }
	local kinds: { [string]: number } = {}
	for key, n in written do
		local property = string.match(key, "%.([^%.]+)$") or key
		kinds[property] = (kinds[property] or 0) + n
	end
	local out = {
		writes = writes,
		added = arrivals,
		removed = departures,
		which = top,
		kinds = kinds,
		fits = fits,
		asks = asks,
		watching = watching,
	}
	-- what's set to move by itself: the HUD's idle tweens (all, playing) and its bubbles (all, stepped each frame)
	local H = StarterPlayer.StarterPlayerScripts.Client.Hud
	local Theme, Bubbles = require(H.Theme), require(H.Bubbles)
	if Theme.idling then
		out.idles = { Theme.idling() }
	end
	if Bubbles.count then
		out.bubbles = { Bubbles.count() }
	end
	-- each hotbar slot's cooldown shade: how far down it reaches (0: none), and each depth meter face's name tag
	local gui = hudGui()
	local root = gui and gui:FindFirstChild("Root", true)
	local bar = root and root:FindFirstChild("Hotbar")
	out.cooling = {}
	for _, holder in (if bar then bar:GetChildren() else {}) do
		local cool = holder:FindFirstChild("Cooldown", true)
		if cool then
			out.cooling[holder.Name] = cool.Size.Y.Scale
		end
	end
	local meter = root and root:FindFirstChild("DepthMeter")
	out.tags = {}
	for _, face in (if meter then meter:GetChildren() else {}) do
		local tag = face:FindFirstChild("Tag")
		if tag then
			local name = tag:FindFirstChild("Name")
			out.tags[face.Name] = { shown = tag.Visible, name = name and name.Text or "" }
		end
	end
	table.clear(written)
	writes, arrivals, departures, fits, asks = 0, 0, 0, 0, 0
	return out
end

-- Which frame of its loop each of the HUD's bubbles shows: its image's corner in its sheet, by its path from the root.
local function readFrames(): { [string]: any }
	local gui = hudGui()
	local root = gui and gui:FindFirstChild("Root", true)
	local out = {}
	for _, d in (if root then root:GetDescendants() else {}) do
		if d:IsA("ImageLabel") and (d.Name == "Bubble" or d.Name == "Shade" or d.ScaleType == Enum.ScaleType.Slice) then
			local path = d.Name
			local at = d.Parent
			while at and at ~= root do
				path = at.Name .. "." .. path
				at = at.Parent
			end
			out[path] = { d.ImageRectOffset.X, d.ImageRectOffset.Y }
		end
	end
	return out
end

-- The scripts' heap, in KB, as Luau counts it: read again and again over a long run, a HUD that keeps what it should
-- have let go shows as a floor that only rises.
local function readHeap(): { [string]: any }
	return { kb = gcinfo() }
end

local READS = {
	heap = readHeap,
	images = readImages,
	sheets = readSheets,
	geometry = readGeometry,
	frames = readFrames,
	play = readPlay,
	boxes = readBoxes,
	window = readWindow,
	state = readState,
	count = readCount,
	changes = readChanges,
}

return function(_target: Instance, controls: { [string]: any }?)
	local given = controls or {}
	local client = StarterPlayer:WaitForChild("StarterPlayerScripts"):WaitForChild("Client")
	local player = Players.LocalPlayer

	-- What the server would have made: Blink's two remotes, and the player's shark, a root part in a model in
	-- workspace.Sharks, 40 studs under the surface.
	local reliable = Instance.new("RemoteEvent")
	reliable.Name = "SHARK_BLINK_RELIABLE_REMOTE"
	reliable.Parent = ReplicatedStorage
	local unreliable = Instance.new("UnreliableRemoteEvent")
	unreliable.Name = "SHARK_BLINK_UNRELIABLE_REMOTE"
	unreliable.Parent = ReplicatedStorage
	local sharks = Instance.new("Folder")
	sharks.Name = "Sharks"
	sharks.Parent = workspace
	local model = Instance.new("Model")
	model.Name = "Shark" .. player.UserId
	model:SetAttribute("OwnerUserId", player.UserId)
	model:SetAttribute("Species", "lemon-shark")
	model:SetAttribute("Length", 7.9)
	model:SetAttribute("BaseLength", 7.9)
	model:SetAttribute("Growth", 0.35)
	model:SetAttribute("EatClass", 2)
	model:SetAttribute("BaseClass", 2)
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Anchored = true
	root.Size = Vector3.new(2, 2, 8)
	root.CFrame = CFrame.new(0, -40, 0)
	root.Parent = model
	model.PrimaryPart = root
	model.Parent = sharks

	-- The icon sheet from disk, before Theme picks its sheet.
	if type(given.icons) == "string" and given.icons ~= "" then
		require(client.Hud.IconAtlas).ASSET = given.icons
	end
	-- and the outlined one, which the game draws since it was uploaded (2026-11-14)
	if type(given.outlined) == "string" and given.outlined ~= "" then
		require(client.Hud.IconOutlined).ASSET = given.outlined
	end
	-- the bubble buttons' sheet from disk, which the game draws since it was uploaded (2026-11-14), before Bubbles
	-- reads it ("none": no sheet, so the buttons are metal and the glass is glass, as before it went up)
	local function sheet(module: ModuleScript, address: any)
		if address == "none" then
			require(module).ASSET = ""
		elseif type(address) == "string" and address ~= "" then
			require(module).ASSET = address
		end
	end
	sheet(client.Hud.BubbleSheet, given.bubbles)
	-- and the glass's own sheet, which the game draws since it was uploaded (2026-11-14)
	sheet(client.Hud.BubblePanels, given.panels)
	-- and the slot's silhouettes, the cooldown's shade, which the game draws since they were uploaded (2026-11-14)
	sheet(client.Hud.BubbleFills, given.fills)
	-- The small sheets (ui.md, Small sheets), which the game draws from since they went up (2026-11-21): each one the
	-- run gives a file for can be drawn (its module's SMALL.ASSET), and one it gives "none" for can't, as in the game
	-- before that sheet went up.
	local small = given.small
	if type(small) == "table" then
		for key, module in
			{ bubbles = client.Hud.BubbleSheet, panels = client.Hud.BubblePanels, outlined = client.Hud.IconOutlined }
		do
			local address = small[key]
			if address == "none" then
				require(module).SMALL.ASSET = ""
			elseif type(address) == "string" and address ~= "" then
				require(module).SMALL.ASSET = address
			end
		end
	end
	-- What chooses the set as the HUD starts: the place's switch (Workspace's HudSmallSheets: true, or "touch") and the
	-- player's own setting (their HudSheets), as a place and a kept setting would have them before the HUD starts.
	if given.place ~= nil then
		workspace:SetAttribute("HudSmallSheets", given.place)
	end
	if type(given.player) == "string" then
		player:SetAttribute("HudSheets", given.player)
	end
	-- Studio's way to draw the small sheets with none uploaded: Workspace's DevSmallSheets, set before play, which
	-- Theme and Bubbles read as they load (rur is Studio to them). The copies it names aren't there to draw here.
	if given.dev == true then
		workspace:SetAttribute("DevSmallSheets", true)
	end
	-- rur calls every screen Small, a phone's or tablet's (GuiService.ViewportDisplaySize), so "touch" would choose the
	-- small set on a computer's screen too: a run that says which it is stands in for the test of one.
	if given.phone ~= nil then
		require(ReplicatedStorage.Shared.Perf.QualityStart).small = function(): boolean
			return given.phone == true
		end
	end

	-- As init.client.luau starts them: the sound player, the swim input (the boost button binds to its action), the HUD.
	require(client.Sfx.Sfx).start()
	require(client.Movement.Input).start(client)
	-- Whoever asks Quality to tell them of a new level is kept here, so a step that changes the level tells them the
	-- way the game does: a HUD that stopped listening fails the quiet checks (it passed them while the step called the
	-- HUD itself: found by review, 2026-11-21).
	local Quality = require(client.Quality)
	local qualityListeners: { (any) -> () } = {}
	local onChange = Quality.onChange
	Quality.onChange = function(fn: (any) -> ())
		table.insert(qualityListeners, fn)
		onChange(fn)
	end
	local Hud = require(client.Hud.Hud)
	-- the boost meter and whether it's boosting, which a step can set (the lava ring's film)
	local boostMeter, boostOn = 1, false
	Hud.start({
		shark = function(): BasePart?
			return root
		end,
		boost = function(): (number, boolean)
			return boostMeter, boostOn
		end,
	})
	require(client.Hud.RobloxUi).start()

	local actions = handlers(client)
	task.spawn(function()
		local at = 0
		for _, step in given.steps or {} do
			local t = tonumber(step.t) or at
			if t > at then
				task.wait(t - at)
				at = t
			end
			if step.device ~= nil then
				workspace:SetAttribute("HudDevice", if step.device ~= "" then step.device else nil)
			elseif step.press then
				local f = actions[step.press]
				if not f or bound(client)[step.press] == nil then
					error("the HUD has no action " .. tostring(step.press) .. ": Hud.luau's keys() changed")
				end
				f()
			elseif step.open then
				-- a window that has no key: settings, which Settings in the top row opens
				require(client.Hud.Windows).open(step.open, nil)
			elseif step.backdrop ~= nil then
				-- the stand-in screen's dark backing, for a HUD drawn to lie over a picture of the world
				local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("Hud")
				local back = gui and gui:FindFirstChild("DeviceBack")
				if back then
					back.Visible = step.backdrop == true
				end
			elseif step.ghosts ~= nil then
				Hud.ghosts(step.ghosts)
			elseif step.back then
				Hud.back()
			elseif step.menu then
				Hud.closeAll()
			elseif step.boost ~= nil then
				boostMeter = step.boost
				boostOn = step.boosting == true
			elseif step.growth ~= nil then
				-- the stand-in shark's growth, for the size ring's water (0.34 is a whole class: tests/rur's shark eats as M)
				model:SetAttribute("Growth", step.growth)
			elseif step.cash ~= nil then
				local StandIn = require(client.Hud.StandIn)
				StandIn.cash = step.cash
				StandIn.fire()
			elseif step.say then
				Hud.say(step.say, step.kind)
			elseif step.scroll then
				local root = Players.LocalPlayer.PlayerGui:FindFirstChild("Root", true)
				local win = root and root:FindFirstChild("Window")
				local list = win and win:FindFirstChild(step.scroll, true)
				if list and list:IsA("ScrollingFrame") then
					local _ = list.AbsoluteCanvasSize
					list.CanvasPosition = Vector2.new(0, step.y or 0)
				else
					error("no list " .. tostring(step.scroll) .. " in the open window")
				end
			elseif step.hudSize then
				local Panes = require(client.Hud.Panes)
				Panes.hudSize = step.hudSize
				Panes.setHudSize(step.hudSize)
			elseif step.hudSheets ~= nil then
				-- the player's own setting for the HUD's images, as the settings row sets it
				player:SetAttribute("HudSheets", if step.hudSheets ~= "" then step.hudSheets else nil)
			elseif step.placeSheets ~= nil then
				-- the place's switch for them
				workspace:SetAttribute("HudSmallSheets", step.placeSheets)
			elseif step.progress then
				require(client.Hud.StandIn).progress(step.progress, step.n)
			elseif step.quality ~= nil then
				-- as Quality shows a level: its numbers, then everyone it tells (the HUD, through Quality.onChange).
				-- Quality itself isn't started here: it would pick a level from how fast rur draws. `memory`, where
				-- given, is the highest level memory allows: the pace stays `quality` and the level goes under it.
				local pace = step.quality
				local level = if type(step.memory) == "number" then math.min(step.memory, pace) else pace
				Quality.pace, Quality.level = pace, level
				Quality.now = Quality.mix(pace, level)
				player:SetAttribute("QualityPace", pace)
				player:SetAttribute("QualityMemory", level < pace)
				player:SetAttribute("QualityNow", level)
				for _, fn in qualityListeners do
					fn(Quality.now)
				end
			elseif step.reduce ~= nil then
				-- the settings' reduce motion switch, as it's flipped (the HUD is built again)
				local Panes = require(client.Hud.Panes)
				Panes.reduceMotion = step.reduce == true
				Panes.setReduceMotion(step.reduce == true)
			elseif step.skip then
				-- leaves a module's frame work out, to find what a frame's garbage or writes are made of
				for name in string.gmatch(step.skip, "[^,]+") do
					local module = require(client.Hud:FindFirstChild(name))
					module.step = function() end
					if module.update then
						module.update = function() end
					end
				end
			elseif step.watch then
				watch()
			elseif step.cool then
				-- an item cooling down, as using it sets it (Hotbar's use)
				require(client.Hud.StandIn).cooling[step.cool] = os.clock() + (step.s or 1)
			elseif step.where then
				local root = Players.LocalPlayer.PlayerGui:FindFirstChild("Root", true)
				local inset = game:GetService("GuiService"):GetGuiInset()
				local out = {}
				for _, path in step.where do
					local at: Instance? = root
					for name in string.gmatch(path, "[^%.]+") do
						at = at and at:FindFirstChild(name)
					end
					if at and at:IsA("GuiObject") then
						local c = at.AbsolutePosition + at.AbsoluteSize / 2 + inset
						out[path] = { c.X, c.Y }
					end
				end
				print("DATA|" .. (step.as or "where") .. "|" .. HttpService:JSONEncode(out))
			elseif step.watchAlerts then
				local Alerts = require(client.Hud.Alerts)
				task.spawn(function()
					local last: string? = nil
					while true do
						local now = Alerts.current()
						if now and now ~= last then
							table.insert(seenAlerts, now)
						end
						last = now
						task.wait(0.02)
					end
				end)
			elseif step.bound then
				print("DATA|bound|" .. HttpService:JSONEncode(bound(client)))
			elseif step.read then
				local ok, result = pcall(READS[step.read], step)
				local label = step.as or step.read
				if ok then
					print("DATA|" .. label .. "|" .. HttpService:JSONEncode(result))
				else
					print("DATA|" .. label .. "|" .. HttpService:JSONEncode({ failed = tostring(result) }))
				end
			end
		end
		print("DATA|done|" .. tostring(at))
	end)
end
