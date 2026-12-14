--!strict
-- Spec: wiki/systems/ui.md (HUD v2 in the game: the player board, the swap)
-- The player board, which the depth meter swaps to: Tab, a tap on the meter's bar, and Tab again or a tap on the
-- board's header to swap back. Everyone in the server, the biggest shark first, each on a row with their face, name,
-- shark, size and depth; yours lit in aqua, your colour. Tap a row, or its face, for that player's card: track them on
-- the compass, add them as a friend, block them, or look at their avatar.
--
-- The swap: the board's glass slides open out of the meter's bar like a drawer, growing from the bar's box to its own
-- on a spring (HudConfig.SWAP) and turning from clear to glass on the way. Its rows ride its left edge, cut off at its
-- right until it's all the way open, while every face flies from its depth into its row (DepthMeter) and each row's
-- words slide in after its face, the top row's first. Swapping back plays it the other way. The board and its rows are
-- built as it opens and go once it's shut, so a closed board costs nothing.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")

local Alerts = require(script.Parent.Alerts)
local Compass = require(script.Parent.Compass)
local Bubbles = require(script.Parent.Bubbles)
local HudConfig = require(script.Parent.HudConfig)
local Popups = require(script.Parent.Popups)
local Press = require(script.Parent.Press)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))
local Spring = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Ui"):WaitForChild("Spring"))

local Leaderboard = {}

-- What the board shows of a player. DepthMeter keeps one for each face and fills it at METER_HZ.
export type Info = {
	userId: number,
	display: string, -- the display name
	name: string, -- the username
	colour: Color3,
	shark: string, -- "lemon shark"
	size: string, -- the size class, "S" to "XXL" and on
	depth: number, -- metres, negative on land
	biome: string,
	mine: boolean,
	order: number, -- 1 for the biggest shark
	where: () -> Vector3?, -- the shark's position, for tracking
}

type Row = {
	frame: Frame,
	slot: Frame,
	words: Frame,
	name: TextLabel,
	shark: TextLabel,
	badge: Frame,
	size: TextLabel,
	depth: TextLabel,
	lit: Frame,
	info: Info,
	shown: number, -- the words' alpha as last drawn
	-- what its words say now, so the roster's four looks a second write only what has changed: its place down the list,
	-- its names, its size and its depth in whole metres (-1: on land)
	order: number,
	display: string,
	sharkName: string,
	sizeName: string,
	metres: number,
}

local meter: Frame? = nil
local barTop = 18
local boardTop = 0 -- how far under the meter's top the open board starts (Leaderboard.setTop)
local infos: { [number]: Info } = {}
local count = 0
local countShown = -1 -- the count its chip says
local rows: { [number]: Row } = {}
local panel: Frame? = nil
local inner: Frame
local list: ScrollingFrame
local countLabel: TextLabel
local header: Frame
-- Its glass's parts, faded in as it opens, where it's glass: a bubble has none of them
local glassStroke: UIStroke?
local edgeStroke: UIStroke?
local rim: UIStroke? -- the lit rim's light (Theme.rimStroke)
local sheen: Frame? -- the tablet's sheen, faded in with the rest of its glass
local corner: UICorner?
local bubble: Bubbles.Panel? -- the board as a bubble, where the bubble sheet is (ui.md, Bubble glass)
local mix = Spring.new(0, 0.0005)
local dirty = true -- the panel's box needs placing though the spring is at rest
-- os.clock() anything last moved a row on the meter: the swap, a scroll, a row come, gone or changed places, the screen.
-- The depth meter asks where the rows are only for MOVED_HOLD after (Leaderboard.moved): the layout settles a frame
-- or two behind what moves it.
local movedAt = -math.huge
local MOVED_HOLD = HudConfig.MOVED_HOLD
-- Who's your friend: asked of Roblox as each player is first seen (a web call each), so the answer is there before
-- their card can open, kept until they leave, and asked again as their card opens once the answer is FRIEND_EVERY
-- seconds old. friendOut is who a call is out for, and friendHear the newest card waiting to hear of its answer.
local friends: { [number]: boolean } = {}
local friendAsked: { [number]: number } = {}
local friendOut: { [number]: boolean } = {}
local friendHear: { [number]: () -> () } = {}
local FRIEND_EVERY = HudConfig.FRIEND_EVERY

local function touch()
	movedAt = os.clock()
end

local PAD = 7 -- the panel's padding, layout pixels
local HEAD_GAP = 4

local function headH(): number
	return math.ceil(Theme.fs(15) * 1.1) + 4
end

-- Whether the board is open, or opening.
function Leaderboard.isOpen(): boolean
	return mix.target == 1
end

-- How far the swap has gone: 0 the depth meter, 1 the board (the spring overshoots a little).
function Leaderboard.mix(): number
	return mix.x
end

-- The board's panel while any of it shows.
function Leaderboard.panel(): Frame?
	return panel
end

local function scale(): number
	local m = meter
	if not m then
		return 0
	end
	return m.AbsoluteSize.X / HudConfig.L.METER_WIDTH
end

-- The board's height when open, in layout pixels: its header and its rows, no taller than the meter.
local function boardHeight(meterH: number): number
	local L = HudConfig.L
	return math.min(meterH, 2 * PAD + headH() + HEAD_GAP + math.max(1, count) * L.ROW_H)
end

-- Asks Roblox whether a player in the server is your friend: a web call, on a thread of its own. `changed`, a card's,
-- hears of an answer that isn't the one kept; while a call is out the newest card to ask is the one told (a card
-- opened twice before the answer came had kept "add friend" on a button that unfriends: found by review, 2026-11-21,
-- the day asking moved to the card's opening alone; it's asked on sight again since, as it was before).
local function askFriend(userId: number, changed: (() -> ())?)
	if userId == Players.LocalPlayer.UserId then
		return
	end
	local out = friendOut[userId] == true
	if not out then
		local last = friendAsked[userId]
		if last and os.clock() - last < FRIEND_EVERY then
			return
		end
	end
	if changed then
		friendHear[userId] = changed
	end
	if out then
		return
	end
	friendAsked[userId] = os.clock()
	friendOut[userId] = true
	task.spawn(function()
		local ok, yes = pcall(function()
			return Players.LocalPlayer:IsFriendsWithAsync(userId)
		end)
		friendOut[userId] = nil
		local hear = friendHear[userId]
		friendHear[userId] = nil
		-- (one who left while Roblox was asked isn't kept)
		if ok and Players:GetPlayerByUserId(userId) then
			local was = friends[userId] == true
			friends[userId] = yes == true
			if hear and was ~= (yes == true) then
				hear()
			end
		end
	end)
end

-- A player who leaves takes their answer with them.
Players.PlayerRemoving:Connect(function(player: Player)
	friends[player.UserId] = nil
	friendAsked[player.UserId] = nil
	friendHear[player.UserId] = nil
end)

-- Track a player on the compass, or stop (nil): the HUD sets this, through DepthMeter.
Leaderboard.onTrack = function(_name: string?, _where: (() -> Vector3?)?) end

-- Called just before the board opens one of Roblox's own menus or prompts (the avatar inspect menu, friend and block
-- prompts), which take the fingers already on the screen: the touch controls let go of them (TouchControls).
Leaderboard.beforeRobloxMenu = function() end :: () -> ()

-- A player's card, beside `anchor`: who they are, their shark and where it is, and what you can do about them.
function Leaderboard.card(userId: number, anchor: GuiObject)
	local info = infos[userId]
	if not info then
		return
	end
	local player = Players:GetPlayerByUserId(userId)
	local where = if info.depth < 0
		then "on land"
		else string.format("in %s, %d m down", info.biome, math.floor(info.depth + 0.5))
	local lines = { string.format("%s, size %s", info.shark, info.size), where }
	local avatar: Popups.Action = {
		label = "avatar",
		kind = "plain",
		tap = function()
			Leaderboard.beforeRobloxMenu()
			pcall(function()
				GuiService:InspectPlayerFromUserId(userId)
			end)
		end,
	}
	if info.mine then
		Popups.card(anchor, {
			title = "You",
			titleColour = info.colour,
			avatar = userId,
			sub = "@" .. info.name,
			lines = lines,
			actions = { avatar },
		})
		return
	end
	local tracking = Compass.trackedName() == info.display
	local blocked = false
	pcall(function()
		local ids = StarterGui:GetCore("GetBlockedUserIds")
		blocked = type(ids) == "table" and table.find(ids, userId) ~= nil
	end)
	-- what's kept of whether they're your friend says it at once (asked as they were first seen); Roblox is asked
	-- again as the card opens if that's FRIEND_EVERY old (below)
	local function friendWords(): string
		return if friends[userId] == true then "unfriend" else "add friend"
	end
	local function prompt(what: string)
		if player then
			Leaderboard.beforeRobloxMenu()
			pcall(function()
				StarterGui:SetCore(what, player)
			end)
		end
	end
	local shown = Popups.card(anchor, {
		title = info.display,
		titleColour = info.colour,
		avatar = userId,
		sub = "@" .. info.name,
		lines = lines,
		columns = 2,
		actions = {
			{
				label = if tracking then "untrack" else "track",
				kind = if tracking then "plain" else "go",
				tap = function()
					if tracking then
						Leaderboard.onTrack(nil, nil)
					else
						Leaderboard.onTrack(info.display, info.where)
						Alerts.show("tracking " .. info.display, "info")
					end
				end,
			},
			{
				label = friendWords(),
				name = "Friend",
				kind = "plain",
				tap = function()
					prompt(if friends[userId] == true then "PromptUnfriend" else "PromptSendFriendRequest")
				end,
			},
			avatar,
			{
				label = if blocked then "unblock" else "block",
				kind = if blocked then "plain" else "close",
				tap = function()
					prompt(if blocked then "PromptUnblockPlayer" else "PromptBlockPlayer")
				end,
			},
		},
	})
	if player then
		askFriend(userId, function()
			-- the answer came while their card is still up: its button says so
			local button = if Popups.cardFrame() == shown then shown:FindFirstChild("Friend", true) else nil
			if button and button:IsA("TextButton") then
				button.Text = friendWords()
			end
		end)
	end
end

-- A row: a slot its face flies into, and its words beside it, which slide in after the face.
local function newRow(info: Info): Row
	local L = HudConfig.L
	local f = Theme.frame(list, "Row" .. info.userId, UDim2.new(1, -4, 0, L.ROW_H))
	f.LayoutOrder = info.order
	local lit = Theme.frame(f, "Lit", UDim2.new(1, 0, 1, -2), UDim2.fromOffset(0, 1))
	lit.BackgroundColor3 = if info.mine then Theme.C.aqua else Color3.new(1, 1, 1)
	lit.BackgroundTransparency = if info.mine then 0.8 else 1
	Theme.corner(lit, 8)
	local av = L.AV
	local slot = Theme.frame(f, "Slot", UDim2.fromOffset(av, av), UDim2.new(0, 5, 0.5, -av / 2))
	local x = 5 + av + 7
	local words = Theme.frame(f, "Words", UDim2.new(1, -x - 6, 1, 0), UDim2.fromOffset(x, 0))
	words.ZIndex = 2
	local depthW = Theme.fs(10.5) * 3.6
	local badgeW = Theme.fs(10) * 2.6
	local nameH = math.ceil(Theme.fs(11.5) * 1.15)
	local sharkH = math.ceil(Theme.fs(9) * 1.2)
	local top = (L.ROW_H - nameH - sharkH) / 2
	local name = Theme.text(words, "Name", info.display, 11.5, false, info.colour, 1.5)
	name.FontFace = Theme.BODY_BLACK
	Theme.whole(name)
	name.Size = UDim2.new(1, -(depthW + badgeW + 8), 0, nameH)
	name.Position = UDim2.fromOffset(0, top)
	local shark = Theme.text(words, "Shark", info.shark, 9, false, Theme.C.inkDim, 1)
	Theme.whole(shark)
	shark.Size = UDim2.new(1, -(depthW + badgeW + 8), 0, sharkH)
	shark.Position = UDim2.fromOffset(0, top + nameH)
	-- the size class in a little well, as the ring's letter
	local badge = Theme.frame(words, "Size", UDim2.fromOffset(badgeW, Theme.fs(10) + 7))
	badge.AnchorPoint = Vector2.new(1, 0.5)
	badge.Position = UDim2.new(1, -(depthW + 4), 0.5, 0)
	badge.BackgroundColor3 = Theme.C.well
	badge.BackgroundTransparency = 0.45
	Theme.corner(badge)
	local size = Theme.text(badge, "Letter", info.size, 10, false, Theme.C.aqua, 1)
	size.FontFace = Theme.BODY_BLACK
	size.TextXAlignment = Enum.TextXAlignment.Center
	size.Size = UDim2.fromScale(1, 1)
	local depth = Theme.text(words, "Depth", "", 10.5, false, nil, 1.5)
	depth.FontFace = Theme.BODY_BLACK
	depth.TextXAlignment = Enum.TextXAlignment.Right
	depth.AnchorPoint = Vector2.new(1, 0.5)
	depth.Size = UDim2.fromOffset(depthW, Theme.fs(10.5) + 4)
	depth.Position = UDim2.fromScale(1, 0.5)
	local row: Row = {
		frame = f,
		slot = slot,
		words = words,
		name = name,
		shark = shark,
		badge = badge,
		size = size,
		depth = depth,
		lit = lit,
		info = info,
		shown = -1,
		order = info.order,
		display = info.display,
		sharkName = info.shark,
		sizeName = info.size,
		metres = -2,
	}
	Press.bind(f, {
		scale = lit,
		tap = function()
			Leaderboard.card(info.userId, f)
		end,
	})
	f.MouseEnter:Connect(function()
		if not info.mine then
			lit.BackgroundTransparency = 0.9
		end
	end)
	f.MouseLeave:Connect(function()
		if not info.mine then
			lit.BackgroundTransparency = 1
		end
	end)
	return row
end

-- A row's words, from what the depth meter keeps of its player: only what has changed is written (and only then are
-- its depth's words made), as the roster is looked at four times a second for as long as the board is open.
local function fillRow(row: Row)
	local info = row.info
	if info.order ~= row.order then
		row.order = info.order
		row.frame.LayoutOrder = info.order
		touch() -- the rows change places
	end
	if info.display ~= row.display then
		row.display = info.display
		row.name.Text = info.display
	end
	if info.shark ~= row.sharkName then
		row.sharkName = info.shark
		row.shark.Text = info.shark
	end
	if info.size ~= row.sizeName then
		row.sizeName = info.size
		row.size.Text = info.size
	end
	local metres = if info.depth < 0 then -1 else math.floor(info.depth + 0.5)
	if metres ~= row.metres then
		row.metres = metres
		row.depth.Text = if metres < 0 then "land" else string.format("%d m", metres)
	end
end

local function fade(label: TextLabel, t: number)
	label.TextTransparency = t
	local stroke = label:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Transparency = t
	end
end

-- The words' alpha: each row's slide in from the right after its face, the top row's first.
local function showRow(row: Row, a: number)
	if math.abs(a - row.shown) < 0.004 then
		return
	end
	row.shown = a
	local t = 1 - a
	row.words.Position = UDim2.fromOffset(5 + HudConfig.L.AV + 7 + t * 14, 0)
	fade(row.name, t)
	fade(row.shark, t)
	fade(row.size, t)
	fade(row.depth, t)
	row.badge.BackgroundTransparency = 0.45 + 0.55 * t
	row.lit.Visible = a > 0.5
end

local function build()
	local m = meter :: Frame
	local L = HudConfig.L
	-- a bubble, lavender, on a bare frame that cuts off what's in it, where the bubble sheet is; else a glass tablet,
	-- whose parts fade in as it opens (none of them is built under a bubble)
	local p, made = Bubbles.tablet(m, "Board", UDim2.fromOffset(L.BAR_W, 10), "board", nil, nil, true)
	p.ZIndex = 3
	bubble = made
	glassStroke = p:FindFirstChildOfClass("UIStroke")
	corner = p:FindFirstChildOfClass("UICorner")
	local e = p:FindFirstChild("Edge")
	edgeStroke = if e then e:FindFirstChildOfClass("UIStroke") else nil
	rim = Theme.rimStroke(p)
	sheen = p:FindFirstChild("Sheen") :: Frame?
	inner = Theme.frame(p, "Inner", UDim2.fromOffset(L.BOARD_W, 10))
	inner.ZIndex = 3
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, PAD)
	pad.PaddingBottom = UDim.new(0, PAD)
	pad.PaddingLeft = UDim.new(0, PAD)
	pad.PaddingRight = UDim.new(0, PAD)
	pad.Parent = inner
	-- the header, as the quest list's: "Players" in 15 px Gotham, the count in an aqua chip, a chevron back
	local h = headH()
	header = Theme.frame(inner, "Header", UDim2.new(1, 0, 0, h))
	local line = Theme.frame(header, "Line", UDim2.new(1, -Theme.fs(14) - 6, 1, 0), UDim2.fromOffset(2, 0))
	local across = Instance.new("UIListLayout")
	across.FillDirection = Enum.FillDirection.Horizontal
	across.VerticalAlignment = Enum.VerticalAlignment.Center
	across.Padding = UDim.new(0, 6)
	across.SortOrder = Enum.SortOrder.LayoutOrder
	across.Parent = line
	local title = Theme.text(line, "Title", "Players", 15, true, nil, 1, 1.5)
	title.AutomaticSize = Enum.AutomaticSize.X
	title.Size = UDim2.fromOffset(0, h - 2)
	local chip = Theme.frame(line, "Count", UDim2.fromOffset(0, Theme.fs(10) + 6))
	chip.LayoutOrder = 1
	chip.AutomaticSize = Enum.AutomaticSize.X
	chip.BackgroundColor3 = Color3.fromRGB(95, 230, 240)
	chip.BackgroundTransparency = 0.84
	Theme.corner(chip)
	local cpad = Instance.new("UIPadding")
	cpad.PaddingLeft = UDim.new(0, 6)
	cpad.PaddingRight = UDim.new(0, 6)
	cpad.Parent = chip
	countLabel = Theme.text(chip, "Number", tostring(count), 10, false, Theme.C.aqua, 0)
	countShown = count
	countLabel.FontFace = Theme.BODY_BLACK
	countLabel.AutomaticSize = Enum.AutomaticSize.X
	countLabel.Size = UDim2.fromScale(0, 1)
	local chevron = Theme.frame(header, "Back", UDim2.fromOffset(Theme.fs(14), Theme.fs(14)))
	chevron.AnchorPoint = Vector2.new(1, 0.5)
	chevron.Position = UDim2.new(1, -2, 0.5, 0)
	chevron.Rotation = -90 -- pointing right, back into the meter
	for _, side in { -1, 1 } do
		local arm = Theme.frame(chevron, "Arm", UDim2.new(0.42, 0, 0, 2.2))
		arm.AnchorPoint = Vector2.new(0.5, 0.5)
		arm.Position = UDim2.fromScale(0.5 + side * 0.14, 0.5)
		arm.Rotation = side * -42
		arm.BackgroundColor3 = Theme.C.inkDim
		arm.BackgroundTransparency = 0
		Theme.corner(arm)
	end
	Press.bind(header, {
		tip = function()
			return "Depth meter [Tab]"
		end,
		tap = function()
			Leaderboard.toggle()
		end,
	})
	list = Instance.new("ScrollingFrame")
	list.Name = "List"
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.ScrollBarThickness = 3
	list.ScrollBarImageColor3 = Color3.fromRGB(150, 230, 255)
	list.ScrollBarImageTransparency = 0.7
	list.ScrollingDirection = Enum.ScrollingDirection.Y
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Position = UDim2.fromOffset(0, h + HEAD_GAP)
	list.Size = UDim2.new(1, 0, 1, -(h + HEAD_GAP))
	list.ZIndex = 3
	list.Parent = inner
	local layout = Instance.new("UIListLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list
	-- a scroll moves every row under its face
	list:GetPropertyChangedSignal("CanvasPosition"):Connect(touch)
	panel = p
	rows = {}
	for id, info in infos do
		local row = newRow(info)
		fillRow(row)
		showRow(row, 0)
		rows[id] = row
	end
	dirty = true
	touch()
end

local function destroy()
	if panel then
		panel:Destroy()
		panel = nil
	end
	bubble = nil
	rows = {}
end

-- Built again with the HUD, inside the depth meter; `top` is where its bar starts. An open board comes back open.
function Leaderboard.build(m: Frame, top: number)
	meter = m
	barTop = top
	panel = nil
	bubble = nil
	rows = {}
	if mix.target == 1 then
		Spring.set(mix, 1)
	else
		Spring.set(mix, 0)
	end
	dirty = true
	touch()
	m:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		dirty = true
		touch()
	end)
end

-- Whether the board, open, may have moved on the meter since its rows were last asked where they are
-- (Leaderboard.slot): the swap is on its way, the panel's box is to be placed, or something moved its rows in the last
-- MOVED_HOLD seconds. Shut, there's nothing of it to move.
function Leaderboard.moved(): boolean
	if not panel then
		return false
	end
	return not mix.rest or dirty or os.clock() - movedAt < MOVED_HOLD
end

-- How far under the meter's top the open board starts: 0, or as far as clears the big buttons at the top centre,
-- where a narrow screen puts them over it (Hud.placeTop).
function Leaderboard.setTop(y: number)
	if math.abs(y - boardTop) > 0.5 then
		boardTop = y
		dirty = true
		touch()
	end
end

-- Swap between the depth meter and the board.
function Leaderboard.toggle()
	local open = mix.target ~= 1
	Popups.hideCard()
	if Theme.reduce then
		Spring.set(mix, if open then 1 else 0)
		dirty = true
	else
		local s = HudConfig.SWAP
		Spring.to(mix, if open then 1 else 0, s.response, s.damping)
	end
	Sfx.play(if open then "ui.open" else "ui.close")
end

-- Who's in the game (DepthMeter, at METER_HZ): `all` holds every player's Info, which DepthMeter keeps filled.
function Leaderboard.sync(all: { [number]: Info }, n: number)
	infos = all
	if n ~= count then
		dirty = true
	end
	count = n
	for _, info in all do
		-- (asked once on sight; a card asks again later)
		if friendAsked[info.userId] == nil then
			askFriend(info.userId, nil)
		end
	end
	if not panel then
		return
	end
	if n ~= countShown then
		countShown = n
		countLabel.Text = tostring(n)
	end
	for id, info in all do
		local row = rows[id]
		if not row then
			local made = newRow(info)
			showRow(made, 0)
			rows[id] = made
			dirty = true
			touch()
			row = made
		end
		fillRow(row)
	end
	for id, row in rows do
		if not all[id] then
			row.frame:Destroy()
			rows[id] = nil
			touch()
		end
	end
end

-- The slot a player's face flies to, in the meter's layout pixels: its left, top and size, and whether it's in the
-- list's view (not scrolled away). Nil while the board isn't built.
function Leaderboard.slot(userId: number): (number?, number?, number?, boolean?)
	local row = rows[userId]
	local m = meter
	local k = scale()
	if not (row and m and panel) or k <= 0 then
		return nil, nil, nil, nil
	end
	local at = (row.slot.AbsolutePosition - m.AbsolutePosition) / k
	local s = row.slot.AbsoluteSize.X / k
	local mid = row.slot.AbsolutePosition.Y + row.slot.AbsoluteSize.Y / 2
	local top = list.AbsolutePosition.Y
	local inView = mid >= top - 1 and mid <= top + list.AbsoluteSize.Y + 1
	return at.X, at.Y, s, inView
end

-- Every frame: the spring, the panel's box and glass, and the rows' words. Returns the swap's mix.
function Leaderboard.step(dt: number): number
	local moving = not mix.rest
	Spring.step(mix, dt)
	if mix.rest and mix.target == 0 then
		-- shut: nothing to place, and nothing asked of the engine
		if panel then
			destroy()
		end
		return 0
	end
	local m = meter
	if not m or not m.Parent then
		return mix.x
	end
	if not panel then
		build()
	end
	if not (moving or dirty) then
		return mix.x
	end
	dirty = false
	touch() -- the panel's box is written below, and its rows move with it
	local k = scale()
	if k <= 0 then
		return mix.x
	end
	local L = HudConfig.L
	local x = mix.x
	local e = math.clamp(x, 0, 1)
	local H = m.AbsoluteSize.Y / k
	local W = L.METER_WIDTH
	-- from the bar's box to the board's, its right edge on the meter's; the rows ride its left edge
	local fx, fy, fw, fh = W - L.BAR_RIGHT - L.BAR_W, barTop, L.BAR_W, H - barTop
	local tx, ty, tw, th = W - L.BOARD_W, boardTop, L.BOARD_W, boardHeight(H - boardTop)
	local px = math.round(fx + (tx - fx) * x)
	local py = math.round(fy + (ty - fy) * x)
	local pw = math.round(math.max(1, fw + (tw - fw) * x))
	local ph = math.round(math.max(1, fh + (th - fh) * x))
	local p = panel :: Frame
	p.Position = UDim2.fromOffset(px, py)
	p.Size = UDim2.fromOffset(pw, ph)
	inner.Position = UDim2.fromOffset(0, ty - py)
	inner.Size = UDim2.fromOffset(tw, th)
	-- clear to glass over the first part of the way, so the bar's colours give way to it
	local a = math.clamp(e / 0.35, 0, 1)
	local b = bubble
	if b then
		-- a bubble fades in the same way, its corners growing round as it opens
		Bubbles.fade(b, a)
		Bubbles.setCorner(b, math.min(Bubbles.KINDS.board.corner, math.max(2, 5 + 13 * e), pw / 2, ph / 2))
	else
		p.BackgroundTransparency = 1 - a
		if glassStroke then
			glassStroke.Transparency = 1 - a
		end
		if edgeStroke then
			edgeStroke.Transparency = 1 - 0.5 * a
		end
		if rim then
			rim.Transparency = 1 - 0.6 * a
		end
		if sheen then
			sheen.BackgroundTransparency = 1 - a
		end
		if corner then
			corner.CornerRadius = UDim.new(0, math.round(5 + 9 * e))
		end
	end
	header.Visible = e > 0.2
	-- each row's words after its face: the top row's from 0.3 of the way, the last's STAGGER later
	local n = math.max(1, count)
	for _, row in rows do
		local f = if n > 1 then (row.info.order - 1) / (n - 1) else 0
		local start = 0.3 + HudConfig.SWAP_STAGGER * f
		showRow(row, math.clamp((e - start) / 0.4, 0, 1))
	end
	return x
end

return Leaderboard
