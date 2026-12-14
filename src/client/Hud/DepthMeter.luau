--!strict
-- Spec: wiki/systems/ui.md (Depth meter; HUD v2 in the game: the player board, the swap)
-- Down the right edge: a bar in the biomes' colours from 0 to MAX_DEPTH metres on a square-root scale, so the
-- shallows get room, and every player's face at their shark's depth, with a line to the bar. Faces at close depths
-- step left into columns. Yours is bigger, ringed in the selected colour, with YOU under it. Hover or tap a face for
-- its name, depth and size; hold it for that player's card (track them on the compass, and more). Players whose
-- sharks are streamed out keep their last depth. Faces come from Players:GetUserThumbnailAsync, fetched once each.
-- Who's in the game and their sizes are read at METER_HZ; depths every frame, and each face glides to its place
-- (FACE_RATE), so nothing snaps when a shark dives or a face changes column.
--
-- Tab, or a tap on the bar, swaps the meter for the player board (Leaderboard), which slides open out of the bar like
-- a drawer. The same faces fly from their depths into their rows on the way, the top row's first (SWAP_STAGGER), and
-- the drawer carries them to its left edge; they fly back when it shuts. Under the open board the bar, its sand and
-- its depths hide, so they don't show through the glass.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local HudConfig = require(script.Parent.HudConfig)
local Leaderboard = require(script.Parent.Leaderboard)
local Press = require(script.Parent.Press)
local Theme = require(script.Parent.Theme)

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local WaterConfig = require(Shared:WaitForChild("Water"):WaitForChild("WaterConfig"))

local DepthMeter = {}

local LAND_CAP = 14 -- px of sand above the bar for players on land
local COLOURS = {
	Color3.fromRGB(123, 224, 138),
	Color3.fromRGB(108, 184, 255),
	Color3.fromRGB(255, 181, 71),
	Color3.fromRGB(255, 154, 213),
	Color3.fromRGB(255, 138, 122),
	Color3.fromRGB(233, 209, 138),
	Color3.fromRGB(187, 156, 255),
	Color3.fromRGB(211, 230, 238),
	Color3.fromRGB(246, 240, 160),
	Color3.fromRGB(182, 227, 106),
}

type Face = {
	frame: Frame,
	line: Frame,
	-- its name tag (a hover or a tap shows it), built the first time it's shown: 8 instances a face that most faces
	-- never need, 152 with 20 players
	tag: Frame?,
	tagWho: TextLabel?,
	tagWhere: TextLabel?,
	tagShown: boolean,
	you: TextLabel?,
	userId: number,
	name: string,
	mine: boolean,
	depth: number, -- metres; negative on land
	class: number,
	length: number,
	model: Model?,
	root: BasePart?,
	species: string, -- its shark's Species attribute as last read, so its name is made again only when it changes
	colour: Color3,
	base: number, -- its size on the meter
	drawn: number, -- its size as drawn (it grows or shrinks to its row's slot)
	x: number, -- where it is on the meter, in the meter's pixels (NaN until first placed)
	y: number,
	tx: number, -- where it's going on the meter
	ty: number,
	-- What's on its instances now, so a frame that changes nothing writes nothing: its place, its line's length, its
	-- ZIndex, and whether it, its line and its "YOU" show.
	px: number,
	py: number,
	pline: number,
	pz: number,
	pshown: boolean?,
	plineShown: boolean?,
	pyou: boolean?,
	-- its row's slot on the open board, as last asked (Leaderboard.slot): asked again only while the board moves
	sx: number,
	sy: number,
	ss: number,
	sview: boolean,
	slotted: boolean,
	info: Leaderboard.Info, -- what the board shows
}

local meter: Frame
local bar: Frame
local land: Frame
local ticks: { TextLabel } = {}
local barHidden = false
local laidAt = -math.huge -- os.clock() depths were last read and the faces laid out
local faces: { [number]: Face } = {}
local infos: { [number]: Leaderboard.Info } = {}
local order = 0
-- reused every frame: the faces in layout order, and each column's faces' heights; and at METER_HZ, the board's order
local sorted: { Face } = {}
local cols: { { number } } = {}
local ranked: { Face } = {}
local seen: { [number]: boolean } = {}
local players = 0
-- os.clock() the open board's slots were last asked for. They're asked again while the board moves (Leaderboard.moved)
-- and, in case something else moved them, every SLOTS_EVERY seconds.
local slotsAt = -math.huge
local SLOTS_EVERY = HudConfig.SLOTS_EVERY
-- Studio only: stand-in players, to try the board with a full server (DepthMeter.ghosts)
type Ghost = { name: string, depth: number, swing: number, phase: number, class: number, species: string }
local ghosts: { [number]: Ghost } = {}

-- Track a player on the compass, or nothing (nil): the HUD sets this.
DepthMeter.track = function(_name: string?, _where: (() -> Vector3?)?) end
Leaderboard.onTrack = function(name: string?, where: (() -> Vector3?)?)
	DepthMeter.track(name, where)
end

function DepthMeter.biomeAt(depth: number)
	for _, b in HudConfig.BIOMES do
		if depth < b.to then
			return b
		end
	end
	return HudConfig.BIOMES[#HudConfig.BIOMES]
end

function DepthMeter.depthOf(position: Vector3): number
	return (WaterConfig.SEA_LEVEL_Y - position.Y) * HudConfig.METRES_PER_STUD
end

local function barTop(): number
	return LAND_CAP + 4
end

local function yOf(depth: number, height: number): number
	if depth < 0 then
		return LAND_CAP / 2
	end
	return barTop() + math.sqrt(math.clamp(depth / HudConfig.MAX_DEPTH, 0, 1)) * (height - barTop())
end

local function rootOf(model: Model): BasePart?
	local p = model.PrimaryPart
	if p then
		return p
	end
	return model:FindFirstChildWhichIsA("BasePart")
end

local function nowhere(): Vector3?
	return nil
end

local function sizeName(class: number): string
	return EatConfig.TIERS[class] or "?"
end

-- Studio only: `n` stand-in players at made-up depths and sizes, drifting up and down, to try the meter and the board
-- with a full server (DevPanel's DevEffectCommand "ghosts 12"); 0 takes them away. Their faces are yours.
local GHOST_NAMES = {
	"reefrunner",
	"KelpKing",
	"bubble_byte",
	"Tidewatcher",
	"sandy_fin",
	"AbyssalAl",
	"coral_crush",
	"DriftwoodDan",
	"lanternfish99",
	"SaltySeal",
	"wave_wizard",
	"Barnacle_Bea",
	"deepdiver_x",
	"MantaMo",
	"urchin_ultra",
	"GillGlider",
	"pearl_pirate",
	"SquidSquad",
	"Krill_Kid",
}
local GHOST_SHARKS = { "lemon shark", "blue shark", "hammerhead", "tiger shark", "goblin shark", "bull shark" }
function DepthMeter.ghosts(n: number)
	if not RunService:IsStudio() then
		return
	end
	table.clear(ghosts)
	for i = 1, math.min(n, #GHOST_NAMES) do
		ghosts[-100 - i] = {
			name = GHOST_NAMES[i],
			depth = ((i * 37) % 23) ^ 2 * 0.55 - 6,
			swing = 2 + (i % 4) * 3,
			phase = i * 1.7,
			class = 1 + (i * 3) % 5,
			species = GHOST_SHARKS[(i - 1) % #GHOST_SHARKS + 1],
		}
	end
	DepthMeter.update()
end

-- A player's card, as a hold on their face opens it (DevPanel's DevEffectCommand "card", for playtests); the first
-- stand-in's if there are any, else yours.
function DepthMeter.card(userId: number?)
	local id = userId
	if not id then
		local first = next(ghosts)
		id = if first then first else Players.LocalPlayer.UserId
	end
	local face = faces[id :: number]
	if face then
		Leaderboard.card(face.userId, face.frame)
	end
end

-- Swap between the meter and the player board (Tab, or a tap on the bar).
function DepthMeter.swap()
	Leaderboard.toggle()
end

-- The player board's panel while any of it shows.
function DepthMeter.board(): Frame?
	return Leaderboard.panel()
end

-- A face's name tag, built the first time it's asked for: the name in their colour over a smaller line, right-aligned
-- to the face, with no chip behind it (as the tooltips, the user, 2026-11-07), outlined so it reads over the sea.
local function tagOf(face: Face): (Frame, TextLabel, TextLabel)
	local tag, who, small = face.tag, face.tagWho, face.tagWhere
	if tag and who and small then
		return tag, who, small
	end
	local height = Theme.fs(10.5) * 1.2 + Theme.fs(9.5) * 1.2 + 4
	local made = Theme.frame(face.frame, "Tag", UDim2.fromOffset(0, height))
	made.AutomaticSize = Enum.AutomaticSize.X
	made.AnchorPoint = Vector2.new(1, 0.5)
	made.Position = UDim2.new(0, -6, 0.5, 0)
	made.ZIndex = 20
	local list = Instance.new("UIListLayout")
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.HorizontalAlignment = Enum.HorizontalAlignment.Right
	list.Parent = made
	local name = Theme.text(made, "Name", "", 10.5, false, face.colour, 1.5)
	name.FontFace = Theme.BODY_BLACK
	name.AutomaticSize = Enum.AutomaticSize.X
	name.TextXAlignment = Enum.TextXAlignment.Right
	name.Size = UDim2.fromOffset(0, Theme.fs(10.5) * 1.2)
	name.ZIndex = 21
	local where = Theme.text(made, "Where", "", 9.5, false, Theme.C.ink, 1.5)
	where.AutomaticSize = Enum.AutomaticSize.X
	where.TextXAlignment = Enum.TextXAlignment.Right
	where.Size = UDim2.fromOffset(0, Theme.fs(9.5) * 1.2)
	where.LayoutOrder = 1
	where.ZIndex = 21
	face.tag, face.tagWho, face.tagWhere = made, name, where
	return made, name, where
end

-- Shows a face's name tag, saying where its shark is now.
local function showTag(face: Face)
	local tag, who, small = tagOf(face)
	local at = if face.depth < 0 then "on land" else string.format("%d m", math.floor(face.depth + 0.5))
	who.Text = if face.mine then "You" else face.name
	small.Text = string.format("%s, size %s", at, sizeName(face.class))
	tag.Visible = true
	face.tagShown = true
end

local function hideTag(face: Face)
	if face.tagShown then
		face.tagShown = false
		if face.tag then
			face.tag.Visible = false
		end
	end
end

-- A face, as the mockup's .av: the player's headshot in a ring of their colour, bobbing, with a line to the bar.
-- Yours is bigger, ringed in gold over the outline, with YOU under it in aqua. Its tag is words to its left (showTag).
local function newFace(userId: number, name: string, display: string, mine: boolean, picture: number?): Face
	local L = HudConfig.L
	order += 1
	local size = if mine then L.AV_ME else L.AV
	local colour = if mine then Theme.C.aqua else COLOURS[(order - 1) % #COLOURS + 1]
	local f = Theme.frame(meter, "Face" .. userId, UDim2.fromOffset(size, size))
	f.ZIndex = if mine then 6 else 4
	local line = Theme.frame(f, "Line", UDim2.fromOffset(10, 1.5), UDim2.new(1, 0, 0.5, -0.75))
	line.BackgroundColor3 = Color3.new(1, 1, 1)
	line.BackgroundTransparency = 0.15
	line.ZIndex = 3
	Theme.vertical(line, { colour, colour }, Theme.alpha(1, 0.4)).Rotation = 0
	local bob = Theme.frame(f, "Bob", UDim2.fromScale(1, 1))
	bob.ZIndex = f.ZIndex
	if mine then
		local outer = Theme.frame(bob, "Outline", UDim2.fromScale(1, 1))
		Theme.corner(outer)
		Theme.stroke(outer, Theme.C.stroke, 4.5)
	end
	local head = Instance.new("ImageLabel")
	head.Name = "Head"
	head.Size = UDim2.fromScale(1, 1)
	head.BackgroundColor3 = Color3.fromRGB(7, 29, 49)
	head.ZIndex = f.ZIndex
	Theme.corner(head)
	local ring = Instance.new("UIStroke")
	ring.Color = if mine then Theme.C.sel else colour
	ring.Thickness = if mine then 3 else 2
	ring.Parent = head
	head.Parent = bob
	if not mine then
		-- idle motion (Theme.idle): it plays only while the HUD isn't quiet, and goes when the face is destroyed
		Theme.idle(
			bob,
			TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, (order * 0.37) % 1.6),
			{ Position = UDim2.fromOffset(0, -2) }
		)
	end
	task.spawn(function()
		local ok, image = pcall(function()
			return Players:GetUserThumbnailAsync(
				picture or userId,
				Enum.ThumbnailType.HeadShot,
				Enum.ThumbnailSize.Size48x48
			)
		end)
		if ok then
			head.Image = image
		end
	end)
	local you: TextLabel? = nil
	if mine then
		local y = Theme.text(f, "You", "YOU", 8, false, Theme.C.aqua, 1)
		y.FontFace = Theme.BODY_BLACK
		y.TextXAlignment = Enum.TextXAlignment.Center
		y.Position = UDim2.new(-0.5, 0, 1, 2)
		y.Size = UDim2.new(2, 0, 0, Theme.fs(8) + 1)
		you = y
	end
	local face: Face = {
		frame = f,
		line = line,
		tag = nil,
		tagWho = nil,
		tagWhere = nil,
		tagShown = false,
		you = you,
		userId = userId,
		name = name,
		mine = mine,
		depth = 0,
		class = 1,
		length = 0,
		model = nil,
		root = nil,
		species = "",
		colour = colour,
		base = size,
		drawn = size,
		x = 0 / 0,
		y = 0 / 0,
		tx = 0,
		ty = 0,
		px = 0 / 0,
		py = 0 / 0,
		pline = -1,
		pz = -1,
		pshown = nil,
		plineShown = nil,
		pyou = nil,
		sx = 0,
		sy = 0,
		ss = size,
		sview = true,
		slotted = false,
		info = {
			userId = userId,
			display = display,
			name = name,
			colour = colour,
			shark = "shark",
			size = "S",
			depth = 0,
			biome = "",
			mine = mine,
			order = 1,
			where = nowhere,
		},
	}
	face.info.where = function(): Vector3?
		local r = face.root
		return if r and r.Parent then r.Position else nil
	end
	f.MouseEnter:Connect(function()
		if UserInputService:GetLastInputType() ~= Enum.UserInputType.Touch and not Leaderboard.isOpen() then
			showTag(face)
		end
	end)
	f.MouseLeave:Connect(function()
		hideTag(face)
	end)
	Press.bind(f, {
		tap = function()
			-- on the board, a face is its row
			if Leaderboard.isOpen() then
				Leaderboard.card(userId, f)
				return
			end
			if face.tagShown then
				hideTag(face)
			else
				showTag(face)
				task.delay(2.6, function()
					hideTag(face)
				end)
			end
		end,
		hold = function()
			hideTag(face)
			Leaderboard.card(userId, f)
		end,
	})
	return face
end

local me = Players.LocalPlayer.UserId
local function before(a: Face, b: Face): boolean
	if a == b then
		return false
	elseif a.userId == me then
		return true
	elseif b.userId == me then
		return false
	elseif a.depth ~= b.depth then
		return a.depth < b.depth
	end
	-- the same depth (everyone on land): always the same order, so faces don't swap columns from frame to frame
	return a.userId < b.userId
end

-- Where each face goes: at its depth, stepping left into a new column where it would cover a face already placed
-- (yours first). Sets the targets; DepthMeter.step glides the faces to them.
local function layout()
	local L = HudConfig.L
	local scale = meter.AbsoluteSize.X / L.METER_WIDTH
	if scale <= 0 then
		return
	end
	local h = meter.AbsoluteSize.Y / scale
	local barX = L.METER_WIDTH - L.BAR_RIGHT - L.BAR_W
	table.clear(sorted)
	for _, face in faces do
		table.insert(sorted, face)
	end
	table.sort(sorted, before)
	for _, c in cols do
		table.clear(c)
	end
	for _, face in sorted do
		local size = face.base
		local y = yOf(face.depth, h)
		local c = 1
		while cols[c] and #cols[c] > 0 do
			local clash = false
			for _, other in cols[c] do
				if math.abs(other - y) < (size + L.AV) / 2 + 1 then
					clash = true
					break
				end
			end
			if not clash then
				break
			end
			c += 1
		end
		if not cols[c] then
			cols[c] = {}
		end
		table.insert(cols[c], y)
		face.tx = barX - 7 - size - (c - 1) * L.AV * 0.78
		face.ty = y - size / 2
		local z = if face.userId == me then 6 else 5 - math.min(2, c - 1)
		if z ~= face.pz then
			face.pz = z
			face.frame.ZIndex = z
		end
	end
end

-- Draws a face where it is now, its line reaching the bar: `q` of the way from its place on the meter to its row's
-- slot on the board (left, top, size), bowing out to the left on the way.
local function draw(face: Face, barX: number, q: number, sx: number, sy: number, ss: number, shown: boolean)
	local size = face.base + (ss - face.base) * q
	local x = face.x + (sx - face.x) * q
	local y = face.y + (sy - face.y) * q
	-- Only what's changed is written: a face that's where it belongs costs nothing (a twentieth of a pixel is no move).
	if not (math.abs(x - face.px) < 0.05 and math.abs(y - face.py) < 0.05) then
		face.px, face.py = x, y
		face.frame.Position = UDim2.fromOffset(x, y)
	end
	if math.abs(size - face.drawn) > 0.05 then
		face.drawn = size
		face.frame.Size = UDim2.fromOffset(size, size)
	end
	local line = math.max(4, barX - x - size)
	if math.abs(line - face.pline) >= 0.05 then
		face.pline = line
		face.line.Size = UDim2.fromOffset(line, 1.5)
	end
	local lineShown = q < 0.6
	if lineShown ~= face.plineShown then
		face.plineShown = lineShown
		face.line.Visible = lineShown
	end
	if face.you then
		local youShown = q < 0.4
		if youShown ~= face.pyou then
			face.pyou = youShown
			face.you.Visible = youShown
		end
	end
	if shown ~= face.pshown then
		face.pshown = shown
		face.frame.Visible = shown
	end
end

local function biomeBands(): ColorSequence
	local keys = {}
	local prev = 0
	for i, b in HudConfig.BIOMES do
		local a = math.sqrt(prev / HudConfig.MAX_DEPTH)
		local z = math.sqrt(b.to / HudConfig.MAX_DEPTH)
		table.insert(keys, ColorSequenceKeypoint.new(if i == 1 then 0 else math.min(1, a + 0.012), b.colour))
		table.insert(keys, ColorSequenceKeypoint.new(if i == #HudConfig.BIOMES then 1 else z - 0.012, b.colour))
		prev = b.to
	end
	return ColorSequence.new(keys)
end

-- Built again with the HUD. The mockup's .depth: a cap of sand over the bar for players on land, the bar in the
-- biomes' colours lit along its top with stripes flowing down it, the depths beside it, and the faces.
function DepthMeter.build(parent: Instance): Frame
	local L = HudConfig.L
	faces = {}
	infos = {}
	order = 0
	slotsAt = -math.huge
	meter = Theme.frame(parent, "DepthMeter", UDim2.new(0, L.METER_WIDTH, 1, -(L.METER_TOP + L.METER_BOTTOM)))
	local right = L.BAR_RIGHT + L.BAR_W
	ticks = {}
	barHidden = false
	laidAt = -math.huge
	land = Theme.frame(meter, "Land", UDim2.fromOffset(L.BAR_W, LAND_CAP), UDim2.new(1, -right, 0, 0))
	land.BackgroundColor3 = Color3.new(1, 1, 1)
	land.BackgroundTransparency = 0
	Theme.vertical(land, { Color3.fromRGB(243, 226, 176), Color3.fromRGB(201, 164, 103) })
	Theme.corner(land, 6)
	Theme.stroke(land)
	bar = Theme.frame(meter, "Bar", UDim2.new(0, L.BAR_W, 1, -barTop()), UDim2.new(1, -right, 0, barTop()))
	bar.BackgroundColor3 = Color3.new(1, 1, 1)
	bar.BackgroundTransparency = 0
	bar.ClipsDescendants = true
	local bands = Instance.new("UIGradient")
	bands.Color = biomeBands()
	bands.Rotation = 90
	bands.Parent = bar
	Theme.corner(bar, 5)
	Theme.stroke(bar)
	local shine = Theme.frame(bar, "Shine", UDim2.fromScale(1, 0.3))
	shine.BackgroundColor3 = Color3.new(1, 1, 1)
	shine.BackgroundTransparency = 0
	Theme.vertical(shine, { Color3.new(1, 1, 1), Color3.new(1, 1, 1) }, Theme.alpha(0.18, 0))
	local side = Theme.frame(bar, "Side", UDim2.new(0, 3, 1, 0))
	side.BackgroundColor3 = Color3.new(1, 1, 1)
	side.BackgroundTransparency = 0.82
	-- the flow: soft light stripes every 44 px drifting down (4 s a stripe), enough for the bar's length
	for k = 0, math.ceil((L.H - L.METER_TOP - L.METER_BOTTOM) / 44) + 1 do
		local stripe = Theme.frame(bar, "Flow", UDim2.new(1, 0, 0, 8), UDim2.fromOffset(0, k * 44 - 44))
		stripe.BackgroundColor3 = Color3.new(1, 1, 1)
		stripe.BackgroundTransparency = 0
		local g = Theme.vertical(stripe, { Color3.new(1, 1, 1), Color3.new(1, 1, 1) })
		g.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0.84),
			NumberSequenceKeypoint.new(1, 1),
		})
		-- idle motion (Theme.idle): the stripes flow only while the HUD isn't quiet, and stand where they are otherwise
		Theme.idle(
			stripe,
			TweenInfo.new(4, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1),
			{ Position = UDim2.fromOffset(0, k * 44) }
		)
	end
	Press.bind(bar, {
		tap = DepthMeter.swap,
		tip = function()
			local mouse = UserInputService:GetMouseLocation() - GuiService:GetGuiInset()
			local share = math.clamp((mouse.Y - bar.AbsolutePosition.Y) / math.max(1, bar.AbsoluteSize.Y), 0, 1)
			local depth = share * share * HudConfig.MAX_DEPTH
			local b = DepthMeter.biomeAt(depth)
			local i = table.find(HudConfig.BIOMES, b) or 1
			local from = if i > 1 then HudConfig.BIOMES[i - 1].to else 0
			return string.format("%s, %d to %d m", b.name, from, b.to)
		end,
	})
	for _, d in HudConfig.DEPTH_TICKS do
		local t = Theme.text(meter, "Tick" .. d, tostring(d), 8.5, false, Theme.C.inkDim, 1)
		t.FontFace = Theme.BODY
		t.TextXAlignment = Enum.TextXAlignment.Right
		t.AnchorPoint = Vector2.new(1, 0.5)
		t.Size = UDim2.fromOffset(L.TICKS_W, Theme.fs(8.5) + 2)
		t.Position = UDim2.fromScale(1, 0)
		t:SetAttribute("Depth", d)
		table.insert(ticks, t)
	end
	meter:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		DepthMeter.placeTicks()
		layout()
		-- a new screen size puts every face straight in its place
		for _, face in faces do
			face.x = 0 / 0
		end
	end)
	DepthMeter.placeTicks()
	Leaderboard.build(meter, barTop())
	return meter
end

function DepthMeter.placeTicks()
	local scale = meter.AbsoluteSize.X / HudConfig.L.METER_WIDTH
	if scale <= 0 then
		return
	end
	local h = meter.AbsoluteSize.Y / scale
	for _, t in meter:GetChildren() do
		local d = t:GetAttribute("Depth")
		if t:IsA("TextLabel") and type(d) == "number" then
			t.Position = UDim2.new(1, 0, 0, yOf(d, h))
		end
	end
end

-- The board's order: the biggest shark first (its size class, then its length), the same order every time for equals.
local function bigger(a: Face, b: Face): boolean
	if a == b then
		return false
	elseif a.class ~= b.class then
		return a.class > b.class
	elseif a.length ~= b.length then
		return a.length > b.length
	end
	return a.userId < b.userId
end

-- Who's in the game, their sharks and sizes (METER_HZ), and what the board shows of them.
function DepthMeter.update()
	local sharks = workspace:FindFirstChild("Sharks")
	table.clear(seen)
	for _, player in Players:GetPlayers() do
		seen[player.UserId] = true
		if not faces[player.UserId] then
			local face = newFace(player.UserId, player.Name, player.DisplayName, player == Players.LocalPlayer)
			faces[player.UserId] = face
			infos[player.UserId] = face.info
			laidAt = -math.huge -- laid out before it's first drawn, or it would glide in from the corner
		end
	end
	for id, g in ghosts do
		seen[id] = true
		if not faces[id] then
			laidAt = -math.huge
		end
		local face = faces[id] or newFace(id, g.name, g.name, false, Players.LocalPlayer.UserId)
		faces[id] = face
		infos[id] = face.info
		face.class = g.class
		face.length = 2 * 1.4573 ^ g.class
		face.info.shark = g.species
	end
	if sharks then
		for _, m in sharks:GetChildren() do
			local owner = m:GetAttribute("OwnerUserId")
			if m:IsA("Model") and type(owner) == "number" and faces[owner] then
				local face = faces[owner]
				face.model = m
				face.root = rootOf(m)
				local class = m:GetAttribute("EatClass")
				if type(class) == "number" then
					face.class = class
				end
				local length = m:GetAttribute("Length")
				if type(length) == "number" then
					face.length = length
				end
				local species = m:GetAttribute("Species")
				if type(species) == "string" and species ~= face.species then
					face.species = species
					face.info.shark = (string.gsub(species, "-", " "))
				end
			end
		end
	end
	for id, face in faces do
		if not seen[id] then
			face.frame:Destroy()
			faces[id] = nil
			infos[id] = nil
		end
	end
	table.clear(ranked)
	for _, face in faces do
		table.insert(ranked, face)
	end
	table.sort(ranked, bigger)
	players = #ranked
	for i, face in ranked do
		local info = face.info
		info.order = i
		info.size = sizeName(face.class)
		info.depth = face.depth
		info.biome = DepthMeter.biomeAt(face.depth).name
	end
	Leaderboard.sync(infos, players)
end

-- Every frame: each shark's depth, the faces' places, and the faces gliding to them, or flying to their rows on the
-- board. A face keeps its last depth while its shark is streamed out or gone.
function DepthMeter.step(dt: number)
	if not meter then
		return
	end
	local mix = Leaderboard.step(dt)
	-- the board covers the bar once it's half open: hide the bar, its sand and its depths, so none shows through
	if (mix > 0.5) ~= barHidden then
		barHidden = mix > 0.5
		bar.Visible = not barHidden
		land.Visible = not barHidden
		for _, t in ticks do
			t.Visible = not barHidden
		end
	end
	-- Depths are read, and the faces laid out, once every DEPTH_EVERY seconds (HudConfig): they glide between (FACE_RATE).
	local now = os.clock()
	if now - laidAt >= HudConfig.DEPTH_EVERY then
		laidAt = now
		for _, face in faces do
			local r = face.root
			if r and r.Parent then
				face.depth = DepthMeter.depthOf(r.Position)
			end
		end
		if next(ghosts) then
			for id, g in ghosts do
				local face = faces[id]
				if face then
					face.depth = g.depth + math.sin(now * 0.25 + g.phase) * g.swing
				end
			end
		end
		layout()
	end
	local L = HudConfig.L
	local barX = L.METER_WIDTH - L.BAR_RIGHT - L.BAR_W
	local k = 1 - math.exp(-HudConfig.FACE_RATE * dt)
	local stagger = HudConfig.SWAP_STAGGER
	-- Where each face's row is on the open board is asked of the layout (eight reads from the engine a face) only while
	-- the board can have moved: the swap on its way, the list scrolling, a row come, gone or changed places, the screen
	-- changed (Leaderboard.moved), and every SLOTS_EVERY seconds besides. Between, each face keeps the place it was
	-- told: until 2026-11-21 an open board at rest asked for every face every frame, 160 reads with 20 players.
	local ask = false
	if mix > 0 and (Leaderboard.moved() or now - slotsAt >= SLOTS_EVERY) then
		ask = true
		slotsAt = now
	end
	for _, face in faces do
		if face.x ~= face.x then
			face.x, face.y = face.tx, face.ty
		else
			face.x += (face.tx - face.x) * k
			face.y += (face.ty - face.y) * k
		end
		local q, sx, sy, ss, shown = 0, 0, 0, face.base, true
		if mix > 0 then
			if ask or not face.slotted then
				local x, y, size, inView = Leaderboard.slot(face.userId)
				if x and y and size then
					face.sx, face.sy, face.ss, face.sview, face.slotted = x, y, size, inView == true, true
				else
					face.slotted = false
				end
			end
			if face.slotted then
				-- the top row's face first, the last one `stagger` of the way later, eased in and out
				local f = if players > 1 then (face.info.order - 1) / (players - 1) else 0
				local t = math.clamp((mix - stagger * f) / (1 - stagger), 0, 1)
				q = t * t * (3 - 2 * t)
				sx, sy, ss = face.sx, face.sy, face.ss
				-- a row scrolled out of the list's view hides its face once it's most of the way there
				shown = face.sview or q < 0.6
			end
			hideTag(face)
		elseif face.slotted then
			face.slotted = false
		end
		draw(face, barX, q, sx, sy, ss, shown)
	end
end

return DepthMeter
