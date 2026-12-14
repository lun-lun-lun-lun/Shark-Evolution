--!strict
-- Spec: wiki/systems/fish-simulation.md (The spawner)
-- Studio only: the spawner panel. P (the dev label says so) opens a list of everything that lives in the
-- sea, in sections (fish, the seabed, the surface, the air, people, NPC sharks, giants, ships and aircraft, hunters),
-- each with the size class it takes to eat it. Clicking one spawns it ahead of your shark, 1, 3 or 5 schools at a
-- time (hunters come after you), over the server's DevSpawn event; Clear all removes every school and hunter. The
-- server says what came of it in the player's DevSpawned attribute. It opens by itself on a map that lays out no life
-- (the test tank). It's a window of the HUD's glass with its buttons and type, sized with the HUD, at the right of the
-- open water between the HUD's parts (Hud.area), so it never covers them, and under the HUD's windows. The panel is
-- built as it's shown and destroyed once it has stayed shut for SHUT_KEEP seconds: shut, as it starts for an admin in
-- a live server, it's three empty instances and nothing runs for it.
--
-- For playtests, which can't reach the game's Blink module: set the player's DevSpawnCommand attribute to
-- "sardine 3", "hunter barracuda 1" or "clear" (anything after a "#" is ignored, so a nonce can repeat a command).

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local HunterConfig = require(Shared:WaitForChild("Hunters"):WaitForChild("HunterConfig"))
local P = require(Shared:WaitForChild("Fish"):WaitForChild("SpawnProtocol"))
local Net = require(script.Parent.Parent:WaitForChild("Net"):WaitForChild("Blink"))
local HudFolder = script.Parent.Parent:WaitForChild("Hud")
local Hud = require(HudFolder:WaitForChild("Hud"))
local Press = require(HudFolder:WaitForChild("Press"))
local Theme = require(HudFolder:WaitForChild("Theme"))

local Spawner = {}

local player = Players.LocalPlayer

local COUNTS = { 1, 3, 5 }
local WIDTH = 300 -- mockup pixels, at most
-- Seconds the panel may stay shut before what was built for it is destroyed again (it's built afresh the next time it
-- opens): an admin who has used it and shut it holds what a player holds, as before they opened it.
local SHUT_KEEP = 30

local SECTIONS = { "Fish", "Seabed", "Surface", "Air", "People", "NPC sharks", "Giants, ships and aircraft", "Hunters" }

local function sectionOf(species: FishConfig.Species): string
	if species.draw == "avatar" then
		return "People"
	elseif species.meshFrom == "SharkMeshes" then
		return "NPC sharks"
	elseif species.rare then
		return "Giants, ships and aircraft"
	elseif species.habitat == "surface" then
		return "Surface"
	elseif species.habitat == "air" then
		return "Air"
	elseif species.floor then
		return "Seabed"
	end
	return "Fish"
end

local function title(name: string): string
	if string.sub(name, 1, 4) == "scp-" then
		return "SCP-" .. string.sub(name, 5)
	end
	local words = string.gsub(name, "-", " ")
	return string.upper(string.sub(words, 1, 1)) .. string.sub(words, 2)
end

local function spawnSpecies(name: string, count: number)
	local index = table.find(FishConfig.ORDER, name)
	if index then
		Net.DevSpawn.Fire(P.SPAWN, index, math.clamp(count, 1, P.MAX_COUNT))
	end
end

local function sendHunter(kind: string, count: number)
	local index = table.find(HunterConfig.ORDER, kind)
	if index then
		Net.DevSpawn.Fire(P.HUNTER, index, math.clamp(count, 1, P.MAX_COUNT))
	end
end

local function clearAll()
	Net.DevSpawn.Fire(P.CLEAR, 0, 1)
end

-- Whether the map lays out no life by itself (MapData.SPAWNS false: the test tank).
local function emptyMap(): boolean
	local folder = Shared:FindFirstChild("Map")
	local module = folder and folder:FindFirstChild("MapData")
	if not (module and module:IsA("ModuleScript")) then
		return false
	end
	local ok, data = pcall(function()
		return (require :: any)(module)
	end)
	return ok and type(data) == "table" and data.SPAWNS == false
end

-- Opens or shuts the panel, as P does (the admin panel's spawner button). Set by start.
Spawner.toggle = function() end :: () -> ()

function Spawner.start()
	local count = COUNTS[1]

	local gui = Instance.new("ScreenGui")
	gui.Name = "Spawner"
	gui.ResetOnSpawn = false
	gui.ScreenInsets = Enum.ScreenInsets.None
	gui.DisplayOrder = -1 -- under the HUD, so its windows cover it
	gui.Parent = player:WaitForChild("PlayerGui")

	-- The panel's place: empty until the panel is first opened, when its glass, its search and a button for everything
	-- that lives in the sea are built in it (build, below). Until 2026-11-21 all of that was built as the game started,
	-- about a thousand instances kept by an admin who never opened it: the experience's owner measuring on a phone held
	-- them where no player does. Sized with the HUD (its UIScale), placed in the HUD's open water.
	local panel = Theme.frame(gui, "Panel", UDim2.fromOffset(WIDTH, 300))
	panel.AnchorPoint = Vector2.new(1, 0)
	panel.Visible = false
	local scale = Instance.new("UIScale")
	scale.Parent = panel

	-- right of the HUD's open water, as tall as it, as wide as it allows up to WIDTH; checked while open, as the
	-- quest list folds and the screen changes
	local function place()
		local at, size = Hud.area()
		local inset = GuiService:GetGuiInset()
		local k = Theme.scale
		scale.Scale = k
		panel.Size = UDim2.fromOffset(math.max(200, math.min(WIDTH, size.X / k)), math.max(160, size.Y / k))
		panel.Position = UDim2.fromOffset(at.X + size.X + inset.X, at.Y + inset.Y)
	end

	local status: TextLabel? = nil
	local setOpen: (boolean) -> ()
	local built = false
	-- Builds the panel, the first time it's shown: a window of the HUD's glass with its buttons and type.
	local function build()
		if built then
			return
		end
		built = true
		local glass = Theme.windowGlass(panel, "Glass", UDim2.fromScale(1, 1), nil, 18)
		local body = Theme.frame(glass, "Body", UDim2.new(1, -24, 1, -20), UDim2.fromOffset(12, 10))
		body.ZIndex = 3

		local heading = Theme.text(body, "Title", "spawn ahead of your shark", 14, true, nil, 1.2, 1.5)
		heading.Size = UDim2.new(1, -36, 0, 22)
		local close = Theme.button(body, "Close", "", "close", UDim2.fromOffset(26, 26))
		close.AnchorPoint = Vector2.new(1, 0)
		close.Position = UDim2.new(1, 0, 0, -2)
		Theme.cross(close, 11)

		-- the search pill, as the backpack's: a well with a magnifier and the box
		local field = Theme.frame(body, "Search", UDim2.new(1, 0, 0, 28), UDim2.fromOffset(0, 28))
		field.BackgroundColor3 = Theme.C.well
		field.BackgroundTransparency = 0.5
		Theme.corner(field, 14)
		local fieldStroke = Theme.stroke(field, Theme.C.edge, 1, 0.5)
		local lens = Theme.frame(field, "Lens", UDim2.fromOffset(9, 9), UDim2.new(0, 11, 0.5, -6))
		Theme.corner(lens)
		Theme.stroke(lens, Theme.C.inkDim, 2)
		local handle = Theme.frame(field, "Handle", UDim2.fromOffset(5, 2), UDim2.new(0, 18, 0.5, 3))
		handle.Rotation = 45
		handle.BackgroundColor3 = Theme.C.inkDim
		handle.BackgroundTransparency = 0
		local search = Instance.new("TextBox")
		search.Name = "Box"
		search.Size = UDim2.new(1, -36, 1, 0)
		search.Position = UDim2.fromOffset(30, 0)
		search.BackgroundTransparency = 1
		search.FontFace = Theme.BODY
		search.TextSize = Theme.size(12)
		search.TextColor3 = Theme.C.ink
		search.PlaceholderText = "search"
		search.PlaceholderColor3 = Theme.C.inkDim
		search.Text = ""
		search.ClearTextOnFocus = false
		search.TextXAlignment = Enum.TextXAlignment.Left
		search.Parent = field
		search.Focused:Connect(function()
			fieldStroke.Color = Theme.C.sel
			fieldStroke.Thickness = 2
			fieldStroke.Transparency = 0
		end)
		search.FocusLost:Connect(function()
			fieldStroke.Color = Theme.C.edge
			fieldStroke.Thickness = 1
			fieldStroke.Transparency = 0.5
		end)

		local schoolsLabel = Theme.text(body, "Schools", "schools", 11.5, false, Theme.C.inkDim, 1)
		schoolsLabel.Position = UDim2.fromOffset(0, 64)
		schoolsLabel.Size = UDim2.fromOffset(56, 26)
		schoolsLabel.TextYAlignment = Enum.TextYAlignment.Center
		local countButtons: { TextButton } = {}
		local function paintCounts()
			for j, other in countButtons do
				local on = COUNTS[j] == count
				local g = other:FindFirstChildOfClass("UIGradient") :: UIGradient
				g.Color =
					ColorSequence.new(if on then Theme.C.tab1 else Theme.C.b1, if on then Theme.C.tab2 else Theme.C.b2)
				g.Transparency = if on then NumberSequence.new(0) else Theme.alpha(0.95, 0.97)
				other.TextColor3 = if on then Theme.C.tabInk else Theme.C.ink
			end
		end
		for k, n in COUNTS do
			local b = Theme.button(body, "Count" .. n, tostring(n), "plain", UDim2.fromOffset(34, 26))
			b.Position = UDim2.fromOffset(56 + (k - 1) * 40, 64)
			b.Activated:Connect(function()
				count = n
				paintCounts()
				Press.flash(b)
			end)
			countButtons[k] = b
		end
		paintCounts()
		local clear = Theme.button(body, "Clear", "clear all", "close", UDim2.fromOffset(82, 26))
		clear.AnchorPoint = Vector2.new(1, 0)
		clear.Position = UDim2.new(1, 0, 0, 64)
		clear.Activated:Connect(function()
			Press.flash(clear)
			clearAll()
		end)

		-- what the server last said came of a spawn, if it has said anything (a playtest's commands may have run before
		-- the panel was ever opened)
		local said = player:GetAttribute("DevSpawned")
		local line = Theme.text(
			body,
			"Status",
			if type(said) == "string" and said ~= "" then said else "pick something to spawn",
			11,
			false,
			Theme.C.aqua,
			1
		)
		status = line
		-- whole, never cut short (Theme.whole); it isn't under the HUD's TextHold, so it holds itself to its size
		local most = Instance.new("UITextSizeConstraint")
		most.MaxTextSize = line.TextSize
		most.Parent = line
		Theme.whole(line)
		line.Position = UDim2.fromOffset(0, 96)
		line.Size = UDim2.new(1, 0, 0, 18)

		local list = Instance.new("ScrollingFrame")
		list.Name = "List"
		list.BackgroundTransparency = 1
		list.BorderSizePixel = 0
		list.Position = UDim2.fromOffset(0, 120)
		list.Size = UDim2.new(1, 0, 1, -120)
		list.CanvasSize = UDim2.new()
		list.AutomaticCanvasSize = Enum.AutomaticSize.Y
		list.ScrollBarThickness = 4
		list.ScrollBarImageColor3 = Theme.C.inkDim
		list.ScrollingDirection = Enum.ScrollingDirection.Y
		list.Parent = body
		local listLayout = Instance.new("UIListLayout")
		listLayout.Padding = UDim.new(0, 6)
		listLayout.SortOrder = Enum.SortOrder.LayoutOrder
		listLayout.Parent = list

		-- One header and one grid of buttons per section; each button remembers what it spawns, for the search.
		type Entry = { button: TextButton, words: string }
		type Section = { header: TextLabel, grid: Frame, entries: { Entry } }
		local sections: { [string]: Section } = {}
		for k, name in SECTIONS do
			local header = Theme.text(list, "Header", string.lower(name), 11.5, true, Theme.C.inkDim, 1)
			header.Size = UDim2.new(1, -8, 0, 18)
			header.LayoutOrder = 2 * k - 1
			local grid = Instance.new("Frame")
			grid.BackgroundTransparency = 1
			grid.Size = UDim2.new(1, -8, 0, 0)
			grid.AutomaticSize = Enum.AutomaticSize.Y
			grid.LayoutOrder = 2 * k
			grid.Parent = list
			local gridLayout = Instance.new("UIGridLayout")
			gridLayout.CellSize = UDim2.new(0.5, -3, 0, 28)
			gridLayout.CellPadding = UDim2.fromOffset(6, 6)
			gridLayout.SortOrder = Enum.SortOrder.LayoutOrder
			gridLayout.Parent = grid
			sections[name] = { header = header, grid = grid, entries = {} }
		end
		local function add(section: string, text: string, words: string, order: number, onPress: () -> ())
			local s = sections[section]
			local b = Theme.button(s.grid, "Spawn", text, "plain")
			b.TextSize = 11.5
			b.LayoutOrder = order
			local face = b:FindFirstChild("Label") :: TextLabel
			face.TextXAlignment = Enum.TextXAlignment.Left
			face.Position = UDim2.fromOffset(10, 0)
			face.Size = UDim2.new(1, -16, 1, 0)
			b.Activated:Connect(function()
				Press.flash(b)
				onPress()
			end)
			table.insert(s.entries, { button = b, words = string.lower(words) })
		end
		for k, name in FishConfig.ORDER do
			local species = FishConfig.SPECIES[name]
			local prey = EatConfig.PREY[name]
			local class = if prey then EatConfig.TIERS[prey.class] else nil
			local text = if class then string.format("%s (%s)", title(name), class) else title(name)
			add(sectionOf(species), text, name .. " " .. title(name), k, function()
				spawnSpecies(name, count)
			end)
		end
		for k, kind in HunterConfig.ORDER do
			add("Hunters", title(kind) .. " (hunter)", kind .. " hunter", k, function()
				sendHunter(kind, count)
			end)
		end

		search:GetPropertyChangedSignal("Text"):Connect(function()
			local query = string.lower(search.Text)
			for _, s in sections do
				local any = false
				for _, entry in s.entries do
					local show = query == "" or string.find(entry.words, query, 1, true) ~= nil
					entry.button.Visible = show
					any = any or show
				end
				s.header.Visible = any
				s.grid.Visible = any
			end
		end)

		close.Activated:Connect(function()
			setOpen(false)
		end)
	end

	-- While it's open its place is checked twice a second; shut, nothing of it runs, and once it has stayed shut for
	-- SHUT_KEEP seconds what was built for it is destroyed (what's made is unmade).
	local since = 0
	local placing: RBXScriptConnection? = nil
	local shuts = 0 -- counts every opening and shutting, so a wait to let go knows whether it's still the last
	local function watch(open: boolean)
		if open and not placing then
			shuts += 1
			since = 0
			placing = Probe.connect(RunService.Heartbeat, "Dev", function(dt)
				since += dt
				if since > 0.5 then
					since = 0
					place()
				end
			end)
		elseif not open and placing then
			placing:Disconnect()
			placing = nil
			shuts += 1
			local this = shuts
			task.delay(SHUT_KEEP, function()
				if this == shuts and built and not panel.Visible then
					local glass = panel:FindFirstChild("Glass")
					if glass then
						glass:Destroy()
					end
					built = false
					status = nil
				end
			end)
		end
	end
	function setOpen(open: boolean)
		if open then
			build()
			place()
		end
		panel.Visible = open
		watch(open)
	end
	-- whatever else shows the panel (a playtest sets its Visible) has it built and placed too
	panel:GetPropertyChangedSignal("Visible"):Connect(function()
		local open = panel.Visible
		if open then
			if not built then
				build()
			end
			-- (placed whenever it shows: one still built from an earlier opening kept its old place for half a second)
			place()
		end
		watch(open)
	end)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.P then
			setOpen(not panel.Visible)
		end
	end)
	Spawner.toggle = function()
		setOpen(not panel.Visible)
	end
	player:GetAttributeChangedSignal("DevSpawned"):Connect(function()
		local said = player:GetAttribute("DevSpawned")
		if status then
			status.Text = if type(said) == "string" then said else ""
		end
	end)
	-- open at the start where the map spawns nothing by itself, in Studio; folded for an admin in a live server, whose
	-- phone it would cover (the admin panel's spawner button opens it)
	setOpen(RunService:IsStudio() and emptyMap())

	-- The same through an attribute, for playtests.
	player:GetAttributeChangedSignal("DevSpawnCommand"):Connect(function()
		local command = player:GetAttribute("DevSpawnCommand")
		local text = string.match(if type(command) == "string" then command else "", "^[^#]*") or ""
		local words = {}
		for word in string.gmatch(text, "%S+") do
			table.insert(words, word)
		end
		if words[1] == "clear" then
			clearAll()
		elseif words[1] == "hunter" and words[2] then
			sendHunter(words[2], tonumber(words[3]) or 1)
		elseif words[1] then
			spawnSpecies(words[1], tonumber(words[2]) or 1)
		end
	end)
end

return Spawner
