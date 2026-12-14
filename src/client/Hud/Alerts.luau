--!strict
-- Spec: wiki/systems/ui.md (Alerts, Type and words)
-- One alert line under the depth, one at a time, the most urgent first, at most three waiting. Sentences start in
-- lowercase; names keep their capitals. Each kind outlines the pill in its own colour. Over an open window it hangs
-- from the window's top edge, so what it says about the window (a purchase, a refusal) is seen.

local TweenService = game:GetService("TweenService")

local HudConfig = require(script.Parent.HudConfig)
local TextHold = require(script.Parent.TextHold)
local Theme = require(script.Parent.Theme)
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))

local Alerts = {}

export type Kind = "info" | "good" | "warn" | "danger" | "gold"

local COLOURS: { [string]: Color3 } = {
	info = Theme.C.aqua,
	good = Theme.C.kelp,
	warn = Theme.C.warn,
	danger = Theme.C.danger,
	gold = Theme.C.gold,
}

-- Words that keep their capital at the start of a sentence: places, people and names in the game.
local PROPER = {
	Rainbow = true,
	Kelpwood = true,
	North = true,
	Abyss = true,
	Lagoon = true,
	Turtle = true,
	Drowned = true,
	Studport = true,
	Brimstud = true,
	Rusty = true,
	Ada = true,
	Pell = true,
	Wren = true,
	Ilsa = true,
	Okafor = true,
	["Dr."] = true,
	Harbour = true,
	Keeper = true,
	Fishmonger = true,
	Old = true,
	Megalodon = true,
	Field = true,
	HUD = true,
}

local function lcWord(w: string): string
	local bare = string.gsub(w, "[^%a%.]", "")
	if PROPER[bare] or string.find(string.sub(w, 2), "%u") or string.find(w, "[_%d]") then
		return w
	end
	return string.lower(string.sub(w, 1, 1)) .. string.sub(w, 2)
end

-- Sentences start in lowercase (the user, 2026-11-07); names keep their capitals.
function Alerts.lc(text: string): string
	local out = string.gsub(text, "^(%u%S*)", lcWord)
	local after = function(gap: string, w: string): string
		return gap .. lcWord(w)
	end
	out = string.gsub(out, "([%.!%?]%s+)(%u%S*)", after :: any)
	return out
end

local pill: Frame
local label: TextLabel
local stroke: UIStroke
local bumpScale: UIScale
local top = 62
local lifted: number? = nil -- while a window is open, the line hangs over its top edge, this far down, above it
-- How much each kind matters: a more urgent alert goes ahead of those waiting and cuts short a lesser one showing.
local RANK: { [string]: number } = { info = 0, good = 1, gold = 1, warn = 2, danger = 3 }
type Entry = { text: string, kind: Kind, time: number, rank: number }
local queue: { Entry } = {}
local busy = false
local showing: Entry? = nil
local shownAt = 0
local token = 0 -- the timer that ends the alert showing: a newer one replaces it
-- the pill fades as one: its fill, outline, ring and text follow this
local opacity = Instance.new("NumberValue")
local fades: { (number) -> () } = {}
opacity.Changed:Connect(function(v: number)
	for _, f in fades do
		f(v)
	end
end)

local function y(): number
	return lifted or top
end

local nextAlert: () -> ()

-- Ends the alert showing in `after` seconds: it fades and the next one comes.
local function endIn(after: number)
	token += 1
	local this = token
	task.delay(after, function()
		if this ~= token or not pill.Parent then
			return
		end
		token += 1
		local out = TweenService:Create(
			opacity,
			TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ Value = 0 }
		)
		local ended = token
		out.Completed:Connect(function()
			if ended ~= token then
				return
			end
			pill.Visible = false
			showing = nil
			task.delay(HudConfig.ALERT_GAP, nextAlert)
		end)
		out:Play()
	end)
end

function nextAlert()
	local a = table.remove(queue, 1)
	if not a then
		busy = false
		showing = nil
		return
	end
	busy = true
	showing = a
	shownAt = os.clock()
	label.Text = a.text
	stroke.Color = COLOURS[a.kind] or Theme.C.aqua
	-- just words since 2026-11-14 (ui.md, Real things: "Text"): white for news, the kind's colour for the rest
	Theme.setColour(label, if a.kind == "info" then Theme.C.ink else (COLOURS[a.kind] or Theme.C.ink))
	-- heard when it shows, not when it's queued. Spending, growth, quests and death are silent here: what they
	-- answer has its own sound, or the music owns it.
	if a.kind == "info" then
		Sfx.play("ui.info")
	elseif a.kind == "warn" and not Sfx.recent("ui.refuse", 0.6) then
		Sfx.play("ui.warn")
	elseif a.kind == "gold" and string.find(a.text, "field guide", 1, true) then
		Sfx.play("ui.guide")
	end
	pill.Visible = true
	pill.Position = UDim2.new(0.5, 0, 0, y() - 6)
	opacity.Value = 0
	TweenService:Create(pill, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Position = UDim2.new(0.5, 0, 0, y()),
	}):Play()
	TweenService:Create(opacity, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = 1 })
		:Play()
	endIn(a.time)
end

-- One more for the line. The same words already showing say it again from now, with a nudge, rather than queueing a
-- second time; the same words waiting aren't queued twice. A more urgent kind goes ahead of the waiting ones and cuts
-- short a lesser one showing, once that has had ALERT_LEAST to be read. At most three wait: the least urgent go.
function Alerts.show(text: string, kind: Kind?, time: number?)
	local said = Alerts.lc(text)
	local k: Kind = kind or "info"
	local entry: Entry = { text = said, kind = k, time = time or HudConfig.ALERT_TIME, rank = RANK[k] or 0 }
	local now = showing
	if busy and now and now.text == said and pill and pill.Visible then
		endIn(entry.time)
		opacity.Value = 1
		if not Theme.reduce then
			-- its words grow with the nudge: held at its size while it settles, then at their own (TextHold.ride)
			TextHold.holdAt(bumpScale, 1.08)
			bumpScale.Scale = 1.08
			local settle = TweenService:Create(
				bumpScale,
				TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ Scale = 1 }
			)
			TextHold.ride(bumpScale, 1, settle)
			settle:Play()
		end
		return
	end
	for _, a in queue do
		if a.text == said then
			return
		end
	end
	local at = #queue + 1
	for i, a in queue do
		if a.rank < entry.rank then
			at = i
			break
		end
	end
	table.insert(queue, at, entry)
	while #queue > 3 do
		table.remove(queue)
	end
	if not busy then
		nextAlert()
	elseif now and entry.rank > now.rank then
		endIn(math.max(0, HudConfig.ALERT_LEAST - (os.clock() - shownAt)))
	end
end

-- The words on the line now, if it shows (for tests).
function Alerts.current(): string?
	return if pill and pill.Visible and showing then showing.text else nil
end

-- Where the alert line sits (under the depth pill); Hud sets it as it places the top row.
function Alerts.setTop(at: number)
	top = at
	if pill and pill.Visible then
		pill.Position = UDim2.new(0.5, 0, 0, y())
	end
end

-- While a window is open the line would sit behind it, where "you need $50 more" or "bought a flare" couldn't be
-- seen, so it hangs over the window's top edge instead, above it (`at`, in the root's pixels); nil puts it back.
function Alerts.lift(at: number?)
	lifted = at
	if pill and pill.Visible then
		-- one showing glides to its new place
		if Theme.reduce then
			pill.Position = UDim2.new(0.5, 0, 0, y())
		else
			TweenService:Create(pill, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Position = UDim2.new(0.5, 0, 0, y()),
			}):Play()
		end
	end
end

-- The alert line, built again with the HUD. It was the mockup's .alert, a chip in a ring of its kind's colour; since
-- 2026-11-14 it's text, one of the user's real things (ui.md, Real things: "Text"), as the depth line and the
-- tooltips already were: 15 px bold words in the kind's colour (white for news) with a heavy dark outline, no chip and
-- no ring, readable over the sea and over a window. The chip and ring stay in place, unseen, so the words are laid out
-- and placed as before.
function Alerts.mount(root: Frame)
	pill = Theme.frame(root, "Alert", UDim2.fromOffset(0, 0))
	pill.AnchorPoint = Vector2.new(0.5, 0)
	pill.AutomaticSize = Enum.AutomaticSize.XY
	pill.Visible = false
	-- over everything but a dragged item and the tooltip, the window (60) and its cards (80, 85) included: siblings are
	-- drawn by ZIndex, each with all it holds
	pill.ZIndex = 95
	Theme.corner(pill)
	bumpScale = Instance.new("UIScale")
	bumpScale.Parent = pill
	stroke = Theme.stroke(pill, Theme.C.aqua, 3.5, 1)
	local chip = Theme.chip(pill, "Chip", UDim2.fromOffset(0, Theme.fs(13) * 1.1 + 11))
	Theme.fitX(chip)
	chip.ZIndex = 30
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 14)
	pad.PaddingRight = UDim.new(0, 14)
	pad.Parent = chip
	label = Theme.text(chip, "Text", "", 15, false, nil, 1.6)
	label.FontFace = Theme.BODY_BLACK
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromScale(0, 1)
	label.ZIndex = 31
	local fill = chip:FindFirstChildOfClass("UIGradient") :: UIGradient
	local line = chip:FindFirstChildOfClass("UIStroke") :: UIStroke
	local textLine = label:FindFirstChildOfClass("UIStroke") :: UIStroke
	local ring = stroke
	fades = {
		function(v: number)
			fill.Transparency = Theme.alpha(0, 0)
			line.Transparency = 1
			ring.Transparency = 1
			label.TextTransparency = 1 - v
			textLine.Transparency = 1 - v
		end,
	}
	busy = false
	showing = nil
	token += 1
	if lifted then
		Alerts.lift(lifted)
	end
	if #queue > 0 then
		nextAlert()
	end
end

return Alerts
