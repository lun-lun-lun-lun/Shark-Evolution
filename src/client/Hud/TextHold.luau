--!strict
-- Spec: wiki/systems/ui.md (Roblox's Text Size setting)
-- Keeps text the size it was laid out for.
--
-- Roblox's Text Size setting (GuiService.PreferredTextSize; in every player's menu and the app's settings since
-- 2025-08-25) adds a fixed number of pixels to all text as it is drawn, whatever its TextSize says: 14 at its
-- largest, on the screen, after every UIScale (Studio, 2026-11-12). Boxes don't grow with it. On the developer's
-- phone (2026-11-12) every label was drawn about 12 pixels bigger than laid out, 14 as 26, and ran over its box, its
-- neighbours and the screen's edge, while every frame was the size the tests had checked. No test showed it: nothing
-- in rur or ree draws text with the setting on, and in Studio it has to be turned up by hand in Roblox's own menu.
--
-- Text with a UITextSizeConstraint is drawn no bigger than its MaxTextSize, and that limit is counted in pixels on
-- the screen, after every UIScale over the text (Studio, 2026-11-12: under a scale of 0.83 a limit of 20 let text
-- of 19 be drawn at 20 on the screen, which is 24 as laid out). So every text object under a watched root gets a
-- constraint at its own TextSize times every scale over it, rounded up, and the limit follows when the TextSize or
-- any of those scales changes. Rounded up, never down: a limit under the text's own size shrinks it, setting or no
-- setting. So with the setting on a word can be drawn up to a pixel bigger than laid out, and no more.
--
-- The player's wish for bigger text isn't followed here; the HUD size setting is what makes the whole HUD, words
-- included, bigger.
--
-- Text of two sizes is two labels, never `<font size>` in RichText: a constraint is one limit for the whole label.
--
-- Two things the engine doesn't do by itself (Studio, 2026-11-12). A limit changed on a constraint already in place
-- isn't taken up until the text is laid out again, so a new limit goes in by taking the constraint off and putting
-- it back. And a frame that sizes itself to its children (AutomaticSize) keeps the width it worked out before a
-- child's text was limited: a label with a drop holds a copy of itself, the copy got its limit a moment after the
-- label was laid out, and the label stayed as wide as the unlimited words. Changing the child's Size and putting it
-- back makes the frame measure again.

local GuiService = game:GetService("GuiService")

local TextHold = {}

local NAME = "HoldSize"

type Text = TextLabel | TextButton | TextBox

-- Text objects already being kept in step, so one cloned with its constraint is taken up and none is connected twice.
local held: { [Instance]: UITextSizeConstraint } = setmetatable({}, { __mode = "k" }) :: any

-- The classes that draw text (none has a subclass), so one look at an instance's ClassName says whether it's one:
-- every instance added under a watched root is asked, and four IsA calls each was most of what that cost.
local TEXT: { [string]: boolean } = { TextLabel = true, TextButton = true, TextBox = true }

local function isText(instance: Instance): boolean
	return TEXT[instance.ClassName] == true
end

-- A scale that animates all the time it moves (a window growing open, a card popping in) can name the scale it comes
-- to rest at in its HoldAt attribute: the text under it is held as if it were there, and isn't fitted again on every
-- frame of the motion. Each fit lays every text object under the scale out again, which a window's few hundred
-- descendants can't afford 60 times a second on a phone. On the way the text is held at its resting size: a pixel or
-- so short of the box at a spring's overshoot, and only ever smaller than its limit while the scale is under it.
TextHold.REST = "HoldAt"

local function scaleOf(own: UIScale): number
	local rest = own:GetAttribute(TextHold.REST)
	return if type(rest) == "number" then rest else own.Scale
end

-- Names the scale a UIScale's text is held at (written only when it changes: each change fits the text under it once).
function TextHold.holdAt(scale: UIScale, at: number)
	if scale:GetAttribute(TextHold.REST) ~= at then
		scale:SetAttribute(TextHold.REST, at)
	end
end

-- For a scale about to be tweened to `to` by `tween` (a press, a hover, a bump settling): its text is held at the
-- biggest it is on the way, so it grows and shrinks with the scale as it would with no limit, and is fitted at most
-- twice, where each frame of the tween fitted it again (the 0.36 s of every press, until 2026-11-21). Going up, it's
-- held at `to` from now; coming down, where it's held now until the tween is done, then at `to`. Never under 1: text
-- under a scale smaller than that is only ever drawn smaller than its limit. A tween cut short by another leaves the
-- hold to that one.
function TextHold.ride(scale: UIScale, to: number, tween: Tween)
	local rest = math.max(1, to)
	local held = scale:GetAttribute(TextHold.REST)
	if type(held) ~= "number" or rest > held then
		scale:SetAttribute(TextHold.REST, rest)
	elseif rest < held then
		tween.Completed:Once(function(state: Enum.PlaybackState)
			if state == Enum.PlaybackState.Completed then
				TextHold.holdAt(scale, rest)
			end
		end)
	end
end

-- Every UIScale over `instance`, its own included, multiplied together: how many pixels on the screen one of its
-- own is drawn as.
function TextHold.scale(instance: Instance): number
	local scale = 1
	local at: Instance? = instance
	while at do
		local own = at:FindFirstChildOfClass("UIScale")
		if own then
			scale *= scaleOf(own)
		end
		at = at.Parent
	end
	return scale
end

-- The limit that holds `text` at its size: its size on the screen, rounded up.
function TextHold.limit(text: Instance): number
	local size = (text :: any).TextSize * TextHold.scale(text)
	return math.max(1, math.ceil(size - 1e-3))
end

-- Has a frame that sizes itself to `text` measure it again (see the top of the file).
local function nudge(text: Instance)
	local parent = text.Parent
	if parent and parent:IsA("GuiObject") and parent.AutomaticSize ~= Enum.AutomaticSize.None then
		local object = (text :: any) :: GuiObject
		local size = object.Size
		object.Size = UDim2.new(size.X.Scale, size.X.Offset + 1, size.Y.Scale, size.Y.Offset)
		object.Size = size
	end
end

local function fit(text: Instance)
	local constraint = held[text]
	-- not one that has been taken out of the game: a destroyed constraint can't be moved
	if constraint and text:IsDescendantOf(game) then
		local limit = TextHold.limit(text)
		if constraint.MaxTextSize ~= limit or constraint.Parent ~= text then
			constraint.Parent = nil
			constraint.MaxTextSize = limit
			constraint.Parent = text
			nudge(text)
		end
	end
end

-- Fits again every held text object under `top`, itself included: a scale over them changed.
local function fitUnder(top: Instance)
	fit(top)
	for _, descendant in top:GetDescendants() do
		if held[descendant] then
			fit(descendant)
		end
	end
end

-- Holds one text object at its own TextSize. Text that scales to its box is left alone, as is text someone has
-- already given a constraint of their own.
function TextHold.hold(instance: Instance)
	if not isText(instance) or held[instance] then
		return
	end
	local text = (instance :: any) :: Text
	if text.TextScaled then
		return
	end
	local constraint = text:FindFirstChildOfClass("UITextSizeConstraint")
	if constraint and constraint.Name ~= NAME then
		return
	end
	local mine: UITextSizeConstraint
	if constraint then
		mine = constraint
	else
		mine = Instance.new("UITextSizeConstraint")
		mine.Name = NAME
		mine.MinTextSize = 1
	end
	held[instance] = mine
	fit(instance)
	text:GetPropertyChangedSignal("TextSize"):Connect(function()
		fit(instance)
	end)
	-- moved under other scales
	text.AncestryChanged:Connect(function()
		fit(instance)
	end)
end

-- A scale under the root: whatever it scales is fitted again when it changes, comes or goes.
local function follow(scale: UIScale)
	local function refit()
		local over = scale.Parent
		if over then
			fitUnder(over)
		end
	end
	scale:GetPropertyChangedSignal("Scale"):Connect(function()
		-- one with a resting scale isn't fitted again as it moves (TextHold.REST)
		if scale:GetAttribute(TextHold.REST) == nil then
			refit()
		end
	end)
	scale:GetAttributeChangedSignal(TextHold.REST):Connect(refit)
	local last = scale.Parent
	scale.AncestryChanged:Connect(function()
		if last and last ~= scale.Parent then
			fitUnder(last)
		end
		last = scale.Parent
		refit()
	end)
	refit()
end

-- Holds every text object under `root`, now and as they are added, and follows every scale there.
function TextHold.watch(root: Instance)
	local function added(instance: Instance)
		local class = instance.ClassName
		if class == "UIScale" then
			follow(instance :: UIScale)
		elseif TEXT[class] then
			TextHold.hold(instance)
		end
	end
	for _, descendant in root:GetDescendants() do
		added(descendant)
	end
	root.DescendantAdded:Connect(added)
	-- The player moved Roblox's setting: everything is laid out again, and frames sized to their text measure again.
	GuiService:GetPropertyChangedSignal("PreferredTextSize"):Connect(function()
		for _, descendant in root:GetDescendants() do
			if held[descendant] then
				nudge(descendant)
			end
		end
	end)
end

-- For tests: the text objects under `root` that Roblox's setting could still resize, by their paths from it. One is
-- safe if it scales to its box, or has a constraint at its size on the screen and no `<font size>` in its text.
function TextHold.loose(root: Instance): { string }
	local out: { string } = {}
	for _, descendant in root:GetDescendants() do
		if not isText(descendant) then
			continue
		end
		local text = (descendant :: any) :: Text
		if text.TextScaled then
			continue
		end
		local constraint = text:FindFirstChildOfClass("UITextSizeConstraint")
		local ok = constraint ~= nil and constraint.MaxTextSize == TextHold.limit(descendant)
		if ok and text.RichText and string.find(text.Text, "<font[^>]*size", 1) then
			ok = false
		end
		if not ok then
			local path = descendant.Name
			local parent = descendant.Parent
			while parent and parent ~= root do
				path = parent.Name .. "." .. path
				parent = parent.Parent
			end
			table.insert(out, path)
		end
	end
	return out
end

return TextHold
