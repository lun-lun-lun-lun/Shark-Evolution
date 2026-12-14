--!strict
-- Spec: wiki/systems/ui.md (Quest list)
-- The quest list beside the rail, only while a quest is active. Tap the header to fold it. Each quest shows its title
-- over a rule and its objectives as boxes with counts; tap it to read its giver and story, hold it to track it on the
-- compass or drop it. A box fills and ticks when its objective is done; a finished quest turns gold, pays its cash
-- and folds away. The quests are STAND-IN (StandIn); eating and depth progress them for real.

local TweenService = game:GetService("TweenService")

local Alerts = require(script.Parent.Alerts)
local Flyers = require(script.Parent.Flyers)
local Haptics = require(script.Parent.Haptics)
local Bubbles = require(script.Parent.Bubbles)
local HudConfig = require(script.Parent.HudConfig)
local Popups = require(script.Parent.Popups)
local Press = require(script.Parent.Press)
local Rail = require(script.Parent.Rail)
local StandIn = require(script.Parent.StandIn)
local TextHold = require(script.Parent.TextHold)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))

local Quests = {}

-- The HUD sets this: track a quest on the compass (nil clears it).
Quests.track = function(_q: StandIn.Quest?) end

type Row = {
	frame: Frame,
	line: Frame, -- its title's row, where its pin goes
	objectives: { Frame },
	title: TextLabel,
	quest: StandIn.Quest,
	-- Built the first time each is needed, where every quest used to hold all three hidden (14 instances a quest): its
	-- giver and story (a hover or a tap opens them), its pin (while it's tracked) and "Complete" (once it's done)
	desc: TextLabel?,
	pin: Frame?,
	done: TextLabel?,
}

local panel: Frame
local content: Frame
local list: ScrollingFrame
local rowsBox: Frame
local countLabel: TextLabel
local chevron: Frame
local folded = false
local rows: { [string]: Row } = {}
local listening = false

-- The tick: two strokes, made when the box is first ticked.
local function makeTick(box: Frame): Frame
	local tick = Theme.frame(box, "Tick", UDim2.fromScale(1, 1))
	tick.ZIndex = 4
	local a = Theme.frame(tick, "Short", UDim2.fromOffset(4.5, 2), UDim2.fromOffset(1.5, 6))
	a.Rotation = 45
	a.BackgroundColor3 = Theme.C.doneInk
	a.BackgroundTransparency = 0
	a.ZIndex = 4
	local b = Theme.frame(tick, "Long", UDim2.fromOffset(8, 2), UDim2.fromOffset(3.5, 5))
	b.Rotation = -50
	b.BackgroundColor3 = Theme.C.doneInk
	b.BackgroundTransparency = 0
	b.ZIndex = 4
	return tick
end

local function check(box: Frame, done: boolean, animate: boolean)
	local fill = box:FindFirstChild("Fill") :: Frame
	local tick = box:FindFirstChild("Tick") :: Frame?
	if done and not tick then
		tick = makeTick(box)
	end
	local goal = UDim2.fromScale(1, if done then 1 else 0)
	if animate then
		TweenService:Create(fill, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = goal })
			:Play()
	else
		fill.Size = goal
	end
	if tick then
		tick.Visible = done
	end
end

-- An objective, as the mockup's .obj: a box that fills from the bottom and ticks, its words (11.5 px), and its count.
local function objectiveRow(parent: Frame, o: StandIn.Objective, i: number): Frame
	local h = math.ceil(Theme.fs(11.5) * 1.25) + 2
	local f = Theme.frame(parent, "Objective" .. i, UDim2.new(1, 0, 0, h))
	f.AutomaticSize = Enum.AutomaticSize.Y
	f.LayoutOrder = 10 + i
	local box = Theme.frame(f, "Box", UDim2.fromOffset(12, 12), UDim2.fromOffset(0, (h - 12) / 2))
	box.ClipsDescendants = true
	Theme.corner(box, 3)
	local ring = Theme.frame(box, "Ring", UDim2.new(1, -3, 1, -3), UDim2.fromOffset(1.5, 1.5))
	ring.ZIndex = 3
	Theme.corner(ring, 2)
	Theme.stroke(ring, Color3.fromRGB(234, 248, 255), 1.5, 0.4)
	local fill = Theme.frame(box, "Fill", UDim2.fromScale(1, 0))
	fill.AnchorPoint = Vector2.new(0, 1)
	fill.Position = UDim2.fromScale(0, 1)
	fill.BackgroundColor3 = Color3.new(1, 1, 1)
	fill.BackgroundTransparency = 0
	Theme.vertical(fill, { Theme.C.done1, Theme.C.done2 })
	local text = Theme.text(f, "Text", o.text, 11.5, false, nil, 1)
	text.Position = UDim2.fromOffset(18, 1)
	text.Size = UDim2.new(1, -46, 0, h - 2)
	text.TextWrapped = true
	text.AutomaticSize = Enum.AutomaticSize.Y
	text.LineHeight = 0.92
	local prog = Theme.text(f, "Progress", "", 10.5, false, Theme.C.inkDim, 1)
	prog.TextXAlignment = Enum.TextXAlignment.Right
	prog.Size = UDim2.fromOffset(36, h)
	prog.Position = UDim2.new(1, -36, 0, 0)
	return f
end

local function setObjective(f: Frame, o: StandIn.Objective, animate: boolean)
	local done = o.have >= o.need
	check(f:FindFirstChild("Box") :: Frame, done, animate)
	local prog = f:FindFirstChild("Progress") :: TextLabel
	prog.Text = string.format("%d/%d", o.have, o.need)
	local text = f:FindFirstChild("Text") :: TextLabel
	text.TextTransparency = if done then 0.45 else 0
	local line = text:FindFirstChildOfClass("UIStroke")
	if line then
		line.Transparency = if done then 0.45 else 0
	end
	if animate then
		-- the count jumps up and flashes aqua, and settles (the mockup's bumpTxt). Its words are held at the jump's size
		-- for the jump and at their own once it has settled (TextHold.ride), where each frame of it fitted them again:
		-- every eat that counts jumps one
		if not Theme.reduce then
			local s = prog:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
			s:SetAttribute(TextHold.REST, 1.35)
			s.Scale = 1.35
			s.Parent = prog
			local settle = TweenService:Create(
				s,
				TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ Scale = 1 }
			)
			TextHold.ride(s, 1, settle)
			settle:Play()
		end
		prog.TextColor3 = Theme.C.aqua
		TweenService:Create(prog, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			TextColor3 = Theme.C.inkDim,
		}):Play()
	end
end

-- A tracked quest's pin, beside its title: the mockup's i-pin, a red pin with a white dot, outlined.
local function pinOf(row: Row): Frame
	local made = row.pin
	if made then
		return made
	end
	local pin = Theme.frame(row.line, "Tracked", UDim2.fromOffset(9, 11))
	pin.LayoutOrder = 1
	local tip = Theme.frame(pin, "Tip", UDim2.fromOffset(5, 5), UDim2.new(0.5, -2.5, 1, -6))
	tip.Rotation = 45
	tip.BackgroundColor3 = Color3.fromRGB(255, 77, 94)
	tip.BackgroundTransparency = 0
	Theme.stroke(tip, Color3.fromRGB(11, 42, 79), 1.2)
	local head = Theme.frame(pin, "Head", UDim2.fromOffset(9, 9))
	head.BackgroundColor3 = Color3.fromRGB(255, 77, 94)
	head.BackgroundTransparency = 0
	Theme.corner(head)
	Theme.stroke(head, Color3.fromRGB(11, 42, 79), 1.2)
	local dot = Theme.frame(head, "Dot", UDim2.fromOffset(3.4, 3.4), UDim2.new(0.5, -1.7, 0.5, -1.7))
	dot.BackgroundColor3 = Color3.new(1, 1, 1)
	dot.BackgroundTransparency = 0
	Theme.corner(dot)
	row.pin = pin
	return pin
end

-- A quest's giver and story, under its title while it's open. Made hidden.
local function descOf(row: Row): TextLabel
	local made = row.desc
	if made then
		return made
	end
	local q = row.quest
	local desc = Theme.text(
		row.frame,
		"Story",
		string.format('<font color="#45F0FF">%s</font>. %s', q.giver, q.desc),
		11,
		false,
		Theme.C.inkDim,
		1
	)
	desc.FontFace = Theme.BODY_BLACK
	desc.RichText = true
	desc.LayoutOrder = 2
	desc.TextWrapped = true
	desc.AutomaticSize = Enum.AutomaticSize.Y
	desc.Size = UDim2.fromScale(1, 0)
	desc.Visible = false
	row.desc = desc
	return desc
end

-- "Complete", on a finished quest.
local function doneOf(row: Row): TextLabel
	local made = row.done
	if made then
		return made
	end
	local done = Theme.text(row.frame, "Complete", "Complete", 11, false, Theme.C.gold, 1)
	done.FontFace = Theme.BODY_BLACK
	done.TextXAlignment = Enum.TextXAlignment.Right
	row.done = done
	return done
end

-- A quest, as the mockup's .q: its title (12.5 px Gotham, its shadow under it) over a fading rule, the pin while
-- it's tracked, its giver and story while open, and its objectives.
local function questRow(q: StandIn.Quest, order: number): Row
	local f = Theme.frame(rowsBox, q.id, UDim2.fromScale(1, 0))
	f.AutomaticSize = Enum.AutomaticSize.Y
	f.LayoutOrder = order
	f.BackgroundColor3 = Color3.new(1, 1, 1)
	f.BackgroundTransparency = 0.88
	Theme.corner(f, 9)
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 5)
	pad.PaddingBottom = UDim.new(0, 6)
	pad.PaddingLeft = UDim.new(0, 7)
	pad.PaddingRight = UDim.new(0, 7)
	pad.Parent = f
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 0)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = f
	local titleH = math.ceil(Theme.fs(12.5) * 1.2)
	local head = Theme.frame(f, "Head", UDim2.new(1, 0, 0, titleH + 3))
	local line = Theme.frame(head, "Row", UDim2.new(1, 0, 0, titleH))
	local rl = Instance.new("UIListLayout")
	rl.FillDirection = Enum.FillDirection.Horizontal
	rl.VerticalAlignment = Enum.VerticalAlignment.Center
	rl.Padding = UDim.new(0, 5)
	rl.SortOrder = Enum.SortOrder.LayoutOrder
	rl.Parent = line
	local title = Theme.text(line, "Title", q.title, 12.5, true, nil, 1, 2)
	title.AutomaticSize = Enum.AutomaticSize.X
	title.Size = UDim2.fromOffset(0, titleH)
	local rule = Theme.frame(head, "Rule", UDim2.new(1, 0, 0, 1), UDim2.new(0, 0, 1, -1))
	rule.BackgroundColor3 = Color3.fromRGB(234, 248, 255)
	rule.BackgroundTransparency = 0
	local fade = Instance.new("UIGradient")
	fade.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) })
	fade.Parent = rule
	local gap = Theme.frame(f, "Gap", UDim2.new(1, 0, 0, 3))
	gap.LayoutOrder = 1
	local objectives = {}
	for i, o in q.objectives do
		local of = objectiveRow(f, o, i)
		setObjective(of, o, false)
		table.insert(objectives, of)
	end
	local row: Row = {
		frame = f,
		line = line,
		objectives = objectives,
		title = title,
		quest = q,
		desc = nil,
		pin = nil,
		done = nil,
	}
	f.MouseEnter:Connect(function()
		descOf(row).Visible = true
		f.BackgroundTransparency = 0.78
	end)
	f.MouseLeave:Connect(function()
		if row.desc then
			row.desc.Visible = false
		end
		f.BackgroundTransparency = 0.88
	end)
	Press.bind(f, {
		scale = f,
		tip = function()
			return string.format("$%d reward", q.reward)
		end,
		tap = function()
			local desc = descOf(row)
			desc.Visible = not desc.Visible
		end,
		hold = function()
			local tracked = StandIn.tracked == q.id
			local actions: { Popups.Action } = {
				{
					label = if tracked then "stop tracking" else "track",
					kind = "go",
					tap = function()
						StandIn.tracked = if tracked then nil else q.id
						Quests.track(if tracked then nil else q)
						Quests.refresh()
						Alerts.show(if tracked then "stopped tracking" else "tracking " .. q.title, "info")
					end,
				},
				{
					label = "hold to drop",
					name = "Drop",
					kind = "close",
					holdTime = 1,
					-- a hold drops it at once; a tap asks first, so dropping never needs a hold
					ask = {
						title = "drop this quest?",
						text = string.format("drop %s? what you've done of it is lost.", q.title),
						yes = "drop it",
					},
					tap = function()
						Sfx.play("ui.swish")
						Alerts.show("dropped " .. q.title, "info")
						Quests.remove(q.id)
					end,
				},
			}
			Popups.card(f, {
				title = q.title,
				lines = { string.format("%s. %s $%d reward.", q.giver, q.desc, q.reward) },
				actions = actions,
			})
		end,
	})
	return row
end

function Quests.remove(id: string)
	local row = rows[id]
	rows[id] = nil
	if row then
		local s = Instance.new("UIScale")
		-- its words shrink with it, never fitted again on the way (TextHold.REST)
		s:SetAttribute(TextHold.REST, 1)
		s.Parent = row.frame
		local t =
			TweenService:Create(s, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
		t.Completed:Connect(function()
			row.frame:Destroy()
		end)
		t:Play()
	end
	if StandIn.tracked == id then
		Quests.track(nil)
	end
	StandIn.removeQuest(id)
	task.delay(0.35, Quests.refresh)
end

-- The panel's height: its contents, the list no taller than QUESTS_MAX (it scrolls past that).
local function fitPanel()
	if not panel or not panel.Parent then
		return
	end
	local L = HudConfig.L
	local k = panel.AbsoluteSize.X / L.QUESTS_WIDTH
	if k <= 0 then
		return
	end
	local inner = rowsBox.AbsoluteSize.Y / k
	-- no taller than QUESTS_MAX, nor than reaches a raised hotbar slot (6 px clear)
	local rootH = (panel.Parent :: GuiObject).AbsoluteSize.Y / k
	local above = content.AbsoluteSize.Y / k - list.AbsoluteSize.Y / k
	local room = rootH - (L.HOTBAR_BOTTOM + L.SLOT + 6 + 6) - panel.Position.Y.Offset - above
	list.Size = UDim2.new(1, 0, 0, if folded then 0 else math.max(0, math.min(inner + 6, L.QUESTS_MAX, room)))
	list.CanvasSize = UDim2.fromOffset(0, inner + 6)
	panel.Size = UDim2.fromOffset(L.QUESTS_WIDTH, content.AbsoluteSize.Y / k)
end

function Quests.refresh()
	if not panel then
		return
	end
	for i, q in StandIn.quests do
		local row = rows[q.id]
		if not row then
			row = questRow(q, i)
			rows[q.id] = row
		end
		for k, o in q.objectives do
			setObjective(row.objectives[k], o, false)
		end
		-- its pin, built when it's first tracked
		if StandIn.tracked == q.id then
			pinOf(row).Visible = true
		elseif row.pin then
			row.pin.Visible = false
		end
	end
	countLabel.Text = tostring(#StandIn.quests)
	panel.Visible = #StandIn.quests > 0
	list.Visible = not folded
	-- the chevron turns to point along the folded list, or down the open one
	local turn = if folded then -90 else 0
	if chevron.Rotation ~= turn then
		if Theme.reduce or not chevron:IsDescendantOf(game) then
			chevron.Rotation = turn
		else
			TweenService
				:Create(
					chevron,
					TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
					{ Rotation = turn }
				)
				:Play()
		end
	end
	task.defer(fitPanel)
end

-- Built again with the HUD. The mockup's .quests: alive glass, a header (the scroll, "Quests" in 15 px Gotham,
-- the count in an aqua chip, a chevron that folds it) and the list.
function Quests.build(parent: Instance)
	local L = HudConfig.L
	rows = {}
	-- a bubble, mint, where the bubble sheet is (ui.md, Bubble glass; the user, 2026-11-14), else a minimal glass
	-- tablet (Real things); it was alive glass, colours drifting in it, until 2026-11-14
	panel = Bubbles.tablet(parent, "Quests", UDim2.fromOffset(L.QUESTS_WIDTH, 60), "quests")
	content = Theme.content(panel)
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, L.QUESTS_PAD[1])
	pad.PaddingBottom = UDim.new(0, L.QUESTS_PAD[3])
	pad.PaddingLeft = UDim.new(0, L.QUESTS_PAD[2])
	pad.PaddingRight = UDim.new(0, L.QUESTS_PAD[2])
	pad.Parent = content
	local layout = Instance.new("UIListLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = content
	local headH = math.ceil(Theme.fs(15) * 1.1) + 4
	local head = Theme.frame(content, "Header", UDim2.new(1, 0, 0, headH))
	local icon = Theme.icon(head, "Icon", "scroll", UDim2.fromOffset(22, 22))
	icon.Position = UDim2.new(0, 0, 0.5, -11)
	local title = Theme.text(head, "Title", "Quests", 15, true, nil, 1, 1.5)
	title.AutomaticSize = Enum.AutomaticSize.X
	title.Position = UDim2.new(0, 28, 0.5, -headH / 2 + 1)
	title.Size = UDim2.fromOffset(0, headH - 2)
	local chip = Theme.frame(head, "Count", UDim2.fromOffset(0, Theme.fs(10) + 6))
	chip.AutomaticSize = Enum.AutomaticSize.X
	chip.AnchorPoint = Vector2.new(0, 0.5)
	chip.Position = UDim2.new(0, 28 + Theme.fs(15) * 4.6 + 6, 0.5, 0)
	chip.BackgroundColor3 = Color3.fromRGB(95, 230, 240)
	chip.BackgroundTransparency = 0.84
	Theme.corner(chip)
	local cpad = Instance.new("UIPadding")
	cpad.PaddingLeft = UDim.new(0, 6)
	cpad.PaddingRight = UDim.new(0, 6)
	cpad.Parent = chip
	countLabel = Theme.text(chip, "Number", "0", 10, false, Theme.C.aqua, 0)
	countLabel.FontFace = Theme.BODY_BLACK
	countLabel.AutomaticSize = Enum.AutomaticSize.X
	countLabel.Size = UDim2.fromScale(0, 1)
	chevron = Theme.frame(head, "Fold", UDim2.fromOffset(Theme.fs(14), Theme.fs(14)))
	chevron.AnchorPoint = Vector2.new(1, 0.5)
	chevron.Position = UDim2.new(1, -2, 0.5, 0)
	for _, side in { -1, 1 } do
		local arm = Theme.frame(chevron, "Arm", UDim2.new(0.42, 0, 0, 2.2))
		arm.AnchorPoint = Vector2.new(0.5, 0.5)
		arm.Position = UDim2.fromScale(0.5 + side * 0.14, 0.5)
		arm.Rotation = side * -42
		arm.BackgroundColor3 = Theme.C.inkDim
		arm.BackgroundTransparency = 0
		Theme.corner(arm)
	end
	Press.bind(head, {
		-- its press reaches a little past the header, out to the bubble's edge (the user, 2026-11-14: "Make the
		-- touchbox for quests slightly bigger")
		pad = HudConfig.QUESTS_PAD_TAP,
		tip = function()
			return "Quests [Q]"
		end,
		tap = function()
			Quests.fold()
		end,
	})
	list = Instance.new("ScrollingFrame")
	list.Name = "List"
	list.LayoutOrder = 1
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.ScrollBarThickness = 3
	list.ScrollBarImageColor3 = Color3.fromRGB(150, 230, 255)
	list.ScrollBarImageTransparency = 0.7
	list.ScrollingDirection = Enum.ScrollingDirection.Y
	list.Size = UDim2.fromScale(1, 0)
	list.Parent = content
	rowsBox = Theme.frame(list, "Rows", UDim2.new(1, -2, 0, 0), UDim2.fromOffset(0, 6))
	rowsBox.AutomaticSize = Enum.AutomaticSize.Y
	local inner = Instance.new("UIListLayout")
	inner.Padding = UDim.new(0, L.QUESTS_GAP)
	inner.SortOrder = Enum.SortOrder.LayoutOrder
	inner.Parent = rowsBox
	rowsBox:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitPanel)
	content:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitPanel)
	-- moved down under Roblox's chat, it has less room above the hotbar
	panel:GetPropertyChangedSignal("Position"):Connect(fitPanel)

	if not listening then
		listening = true
		StandIn.questChanged(function(q: StandIn.Quest, o: StandIn.Objective?)
			local row = rows[q.id]
			if not row then
				return
			end
			if o then
				local k = table.find(q.objectives, o)
				if k then
					setObjective(row.objectives[k], o, true)
					Sfx.play(if o.have >= o.need then "ui.done" else "ui.tick")
				end
				return
			end
			-- finished: gold, a shine sweeping across it (the mockup's .q.complete), paid, folded away
			row.frame.BackgroundColor3 = Theme.C.gold
			row.frame.BackgroundTransparency = 0.88
			doneOf(row).Visible = true
			if not Theme.reduce then
				-- the row's gold wash, brighter, seen only through a band of a gradient that crosses it
				row.frame.BackgroundTransparency = 0.45
				local shine = Instance.new("UIGradient")
				shine.Rotation = 15
				shine.Color = ColorSequence.new({
					ColorSequenceKeypoint.new(0, Theme.C.gold),
					ColorSequenceKeypoint.new(0.5, Color3.fromRGB(255, 244, 196)),
					ColorSequenceKeypoint.new(1, Theme.C.gold),
				})
				shine.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 0.78),
					NumberSequenceKeypoint.new(0.38, 0.78),
					NumberSequenceKeypoint.new(0.5, 0),
					NumberSequenceKeypoint.new(0.62, 0.78),
					NumberSequenceKeypoint.new(1, 0.78),
				})
				shine.Offset = Vector2.new(-1, 0)
				shine.Parent = row.frame
				local sweep = TweenService:Create(
					shine,
					TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.1),
					{ Offset = Vector2.new(1, 0) }
				)
				sweep.Completed:Connect(function()
					shine:Destroy()
					if row.frame.Parent then
						row.frame.BackgroundTransparency = 0.88
					end
				end)
				sweep:Play()
			end
			Alerts.show("quest complete: " .. q.title, "gold", 2.6)
			Sfx.play("ui.quest")
			Haptics.done()
			-- its reward flies from the row into the cash counter
			Rail.earnFrom(Flyers.centreOf(row.frame))
			StandIn.fire()
			task.delay(1.7, function()
				Quests.remove(q.id)
			end)
		end)
	end
	Quests.refresh()
end

function Quests.fold()
	folded = not folded
	Quests.refresh()
end

return Quests
