--!strict
-- Spec: wiki/systems/ui.md (Colours for 10 to 15 year olds, Type and words, Alive glass)
-- The HUD's look, after the mockup (prototypes/hud-v2): the Reef palette, the fonts, and builders for its glass
-- panels, chips, round buttons, slots, buttons and outlined text. Everything is lit from above and darker below, with
-- a dark outline round it. Text sizes are the phone layout's; FS scales them for the layout in use.

local HudConfig = require(script.Parent.HudConfig)
local IconAtlas = require(script.Parent.IconAtlas)
local IconOutlined = require(script.Parent.IconOutlined)
local SwimFxConfig = require(script.Parent.Parent:WaitForChild("Look"):WaitForChild("SwimFxConfig"))
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Theme = {}

local rgb = Color3.fromRGB

Theme.C = {
	ink = rgb(255, 255, 255),
	inkDim = rgb(214, 242, 255),
	stroke = rgb(10, 47, 92), -- --stroke and --icl
	p1 = rgb(78, 200, 252), -- glass: 0.9, 0.91 and 0.95 opaque
	p2 = rgb(28, 132, 226),
	p3 = rgb(16, 82, 180),
	c1 = rgb(44, 156, 238), -- chips (compass, pills, cash, Settings, alerts, tips): 0.95 and 0.97 opaque
	c2 = rgb(14, 76, 172),
	win1 = rgb(74, 192, 250),
	win2 = rgb(30, 130, 224),
	win3 = rgb(16, 80, 178),
	edge = rgb(210, 250, 255), -- a glass edge's inner light line, half see-through
	s1 = rgb(98, 210, 255),
	s2 = rgb(36, 146, 232),
	s3 = rgb(21, 89, 194),
	empty = rgb(10, 52, 128), -- an empty slot, half see-through
	sel = rgb(255, 225, 77),
	selInk = rgb(74, 42, 0),
	go1 = rgb(156, 247, 122),
	go2 = rgb(47, 186, 75),
	goInk = rgb(6, 56, 15),
	x1 = rgb(255, 151, 166),
	x2 = rgb(232, 52, 79),
	b1 = rgb(130, 214, 255),
	b2 = rgb(26, 104, 204),
	coin1 = rgb(255, 243, 166),
	coin2 = rgb(255, 207, 46),
	coin3 = rgb(240, 160, 0),
	coinInk = rgb(58, 34, 0),
	tab1 = rgb(255, 242, 122),
	tab2 = rgb(255, 190, 26),
	tabInk = rgb(74, 42, 0),
	done1 = rgb(196, 255, 143),
	done2 = rgb(60, 200, 90),
	doneInk = rgb(11, 58, 18),
	well = rgb(6, 40, 110), -- half see-through
	aqua = rgb(69, 240, 255),
	kelp = rgb(102, 234, 111),
	sky = rgb(85, 189, 255),
	violet = rgb(201, 131, 255),
	gold = rgb(255, 210, 58),
	coral = rgb(255, 111, 145),
	danger = rgb(255, 61, 94),
	warn = rgb(255, 166, 43),
	-- the size ring
	water1 = rgb(198, 252, 255),
	water2 = rgb(56, 212, 255),
	water3 = rgb(23, 98, 218),
	wback = rgb(44, 159, 233),
	hurt = rgb(255, 122, 106),
	bz1 = rgb(255, 255, 255),
	bz2 = rgb(138, 222, 255),
	bz3 = rgb(21, 87, 186),
	dk1 = rgb(43, 118, 207),
	dk2 = rgb(21, 69, 146),
	dk3 = rgb(10, 38, 89),
	-- the size ring's steel (2026-11-14): polished, a little blue, from its glints to its deepest shade, and the dark
	-- seal round its glass
	steel0 = rgb(250, 253, 255),
	steel1 = rgb(206, 219, 232),
	steel2 = rgb(150, 167, 186),
	steel3 = rgb(92, 109, 130),
	steel4 = rgb(46, 58, 75),
	seal = rgb(12, 20, 32),
	-- polished brass, for the big buttons' rings, and gunmetal, for the top row's plates (2026-11-14)
	brass0 = rgb(255, 248, 206),
	brass1 = rgb(255, 214, 96),
	brass2 = rgb(212, 150, 36),
	brass3 = rgb(138, 86, 16),
	gun1 = rgb(118, 134, 154),
	gun2 = rgb(66, 80, 98),
	gun3 = rgb(32, 40, 54),
	-- smoked glass, for the tablets (2026-11-14): lit at its top left, deep blue at its bottom right
	slab1 = rgb(70, 128, 184),
	slab2 = rgb(30, 72, 130),
	slab3 = rgb(12, 34, 74),
	-- a window's deep ocean (2026-11-14): lit water under the surface at its top, deep blue below, and the light that
	-- comes down through it
	sea1 = rgb(28, 132, 196),
	sea2 = rgb(11, 68, 136),
	sea3 = rgb(4, 24, 62),
	seaLight = rgb(196, 246, 255),
	-- the glass's drifting colour
	blob1 = rgb(120, 255, 240),
	blob2 = rgb(120, 130, 255),
	blob3 = rgb(255, 160, 215),
	-- menu buttons' faces
	hue = rgb(31, 155, 232),
	bag = rgb(53, 201, 90),
	shop = rgb(255, 143, 38),
	sell = rgb(255, 191, 31),
	guide = rgb(157, 88, 255),
	gear = rgb(109, 140, 171),
}

Theme.RARITY = {
	common = rgb(255, 255, 255),
	uncommon = rgb(157, 255, 122),
	rare = rgb(143, 242, 255),
	epic = rgb(226, 168, 255),
	legendary = rgb(255, 225, 77),
} :: { [string]: Color3 }

-- Gotham Black for titles and names (Roblox draws it as Montserrat Black), Nunito for everything else.
Theme.DISP = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy)
Theme.BODY = Font.new("rbxasset://fonts/families/Nunito.json", Enum.FontWeight.ExtraBold)
Theme.BODY_BLACK = Font.new("rbxasset://fonts/families/Nunito.json", Enum.FontWeight.Heavy)

-- Text size, times the phone's (the layout's FS); Hud sets it before building.
Theme.FS = 1
-- Whether the glass moves (the reduce motion setting); Hud sets it.
Theme.reduce = false
-- The HUD's scale on the screen, mockup pixels to screen pixels. Hud sets it; UI outside the HUD (eat popups, the
-- hurt flash, Studio's dev panels) draws at the mockup's sizes times this, so it matches the HUD on every screen.
Theme.scale = 1

function Theme.fs(n: number): number
	return math.floor(n * Theme.FS * 2 + 0.5) / 2
end

-- Roblox's TextSize is a font's whole line, ascent to descent, where the mockup's CSS font-size is its em: Nunito's
-- line is 1.364 em and Montserrat's 1.219, so text the mockup sets at n px is drawn at n times that here. Box
-- heights stay in the mockup's pixels (Theme.fs).
Theme.NUNITO = 1.364
Theme.MONT = 1.219

-- The TextSize for text the mockup sets at `n` px in the layout in use (a whole number: Roblox drops fractions).
function Theme.size(n: number, disp: boolean?): number
	return math.floor(Theme.fs(n) * (if disp then Theme.MONT else Theme.NUNITO) + 0.5)
end

function Theme.mix(a: Color3, b: Color3, t: number): Color3
	return a:Lerp(b, t)
end

function Theme.corner(parent: GuiObject, radius: number?): UICorner
	local c = Instance.new("UICorner")
	c.CornerRadius = if radius then UDim.new(0, radius) else UDim.new(0.5, 0)
	c.Parent = parent
	return c
end

function Theme.stroke(parent: GuiObject, colour: Color3?, thickness: number?, transparency: number?): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = colour or Theme.C.stroke
	s.Thickness = thickness or 2
	s.Transparency = transparency or 0
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border -- round the box, not the text (Theme.text outlines text)
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = parent
	return s
end

-- A top-to-bottom gradient over a white fill: lit from above, darker below. `stops` places the colours (0 to 1).
function Theme.vertical(
	parent: GuiObject,
	colours: { Color3 },
	transparency: NumberSequence?,
	stops: { number }?
): UIGradient
	local g = Instance.new("UIGradient")
	local keys = {}
	for i, c in colours do
		local at = if stops then stops[i] else (i - 1) / math.max(1, #colours - 1)
		table.insert(keys, ColorSequenceKeypoint.new(at, c))
	end
	g.Color = ColorSequence.new(keys)
	g.Rotation = 90
	if transparency then
		g.Transparency = transparency
	end
	g.Parent = parent
	return g
end

-- See-through from top to bottom: alphas a (top) and b (bottom) as opacity, like the mockup's rgba colours.
function Theme.alpha(a: number, b: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 - a), NumberSequenceKeypoint.new(1, 1 - b) })
end

function Theme.frame(parent: Instance, name: string, size: UDim2, position: UDim2?): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.Size = size
	f.Position = position or UDim2.new()
	f.BackgroundTransparency = 1
	f.BorderSizePixel = 0
	f.Parent = parent
	return f
end

-- Text with an outline in the stroke colour round it. `disp` uses the title font. `size` is the phone's size.
-- With `drop`, a copy in the stroke colour sits `drop` pixels under it, as the mockup's names and titles have
-- (text-shadow 0 2px 0): the returned label is that copy, and its Text, TextSize, TextColor3, TextXAlignment and
-- TextTransparency pass to the face above it.
function Theme.text(
	parent: Instance,
	name: string,
	text: string,
	size: number,
	disp: boolean?,
	colour: Color3?,
	outline: number?,
	drop: number?
): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = name
	t.BackgroundTransparency = 1
	t.BorderSizePixel = 0
	t.FontFace = if disp then Theme.DISP else Theme.BODY
	t.Text = text
	t.TextSize = Theme.size(size, disp)
	t.TextColor3 = colour or Theme.C.ink
	t.Size = UDim2.new(1, 0, 0, Theme.fs(size) + 4)
	t.TextXAlignment = Enum.TextXAlignment.Left
	local o = outline or 1.5
	if o > 0 then
		local s = Instance.new("UIStroke")
		s.Color = Theme.C.stroke
		s.Thickness = o
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = t
	end
	if drop and drop > 0 then
		local face = t:Clone()
		face.Name = "Face"
		face.Size = UDim2.fromScale(1, 1)
		face.Position = UDim2.fromOffset(0, -drop)
		face.AutomaticSize = Enum.AutomaticSize.None
		face.Parent = t
		t.TextColor3 = Theme.C.stroke
		local function pass(prop: string)
			t:GetPropertyChangedSignal(prop):Connect(function()
				if prop == "TextColor3" then
					return
				end
				(face :: any)[prop] = (t :: any)[prop]
			end)
		end
		for _, prop in { "Text", "TextSize", "TextXAlignment", "TextYAlignment", "TextTransparency", "FontFace" } do
			pass(prop)
		end
		t:SetAttribute("Colour", colour or Theme.C.ink)
	end
	t.Parent = parent
	return t
end

-- Text shown whole, never cut short with an ellipsis (the user, 2026-11-14: "dont compress text with …, ever"). A
-- label is drawn at its own size while its words fit its box; too long, it steps down a size at a time until they fit
-- (TextFits), as far as WHOLE_LEAST of its own size, and past that wraps onto two lines where its box has room. It's
-- sized again when its words or its box change, or when something else gives it a new size of its own (a button's
-- words follow the button's). A label with a drop has its face sized with it (Theme.text passes TextSize on).
-- TextScaled was tried first: Roblox sizes scaled text to its box's height, line spacing and all, so words that always
-- fit came out a third smaller (Studio, 2026-11-14; rur doesn't do that, and passed).
-- Each step waits for the next frame: Roblox works out TextFits as it lays the frame out, so read at once it still
-- answered for the words before (an empty label's "fits"), and "Meg Tooth" stayed too big (Studio, 2026-11-14).
Theme.WHOLE_LEAST = 0.6
local function wrap(t: TextLabel, on: boolean)
	t.TextWrapped = on
	local face = t:FindFirstChild("Face")
	if face and face:IsA("TextLabel") then
		face.TextWrapped = on
	end
end
function Theme.whole(t: TextLabel)
	t.TextTruncate = Enum.TextTruncate.None
	t.TextScaled = false
	local face = t:FindFirstChild("Face")
	if face and face:IsA("TextLabel") then
		face.TextTruncate = Enum.TextTruncate.None
		face.TextScaled = false
	end
	wrap(t, false)
	local own = t.TextSize
	local mine = false -- the size being set here, not from outside
	local queued = false
	local settled = false
	local function step()
		queued = false
		if not t.Parent or t.AbsoluteSize.X < 1 then
			return -- not laid out yet: the box's first real size starts it (below)
		end
		-- while it's drawn at under half its size (a window still growing open) text is rounded to whole pixels too
		-- coarsely to judge: wait for the next change of its box
		local live = 1
		local at: Instance? = t
		while at do
			local scale = at:FindFirstChildOfClass("UIScale")
			if scale then
				live *= scale.Scale
			end
			at = at.Parent
		end
		if live < 0.5 then
			return
		end
		if t.TextFits then
			settled = true
			return
		end
		local least = math.max(1, math.floor(own * Theme.WHOLE_LEAST + 0.5))
		if t.TextSize > least then
			mine = true
			t.TextSize -= 1
			mine = false
		elseif not t.TextWrapped then
			wrap(t, true)
		else
			settled = true
			return
		end
		queued = true
		task.delay(0, step)
	end
	local function again()
		settled = false
		if t.TextSize ~= own then
			mine = true
			t.TextSize = own
			mine = false
		end
		wrap(t, false)
		if not queued then
			queued = true
			task.delay(0, step)
		end
	end
	t:GetPropertyChangedSignal("Text"):Connect(again)
	t:GetPropertyChangedSignal("Size"):Connect(again)
	t:GetPropertyChangedSignal("TextSize"):Connect(function()
		if not mine then
			own = t.TextSize
			again()
		end
	end)
	-- a scale changing (a window growing) changes the box and the words alike, so only the first real size counts
	t:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if not settled and not queued then
			queued = true
			task.delay(0, step)
		end
	end)
	again()
end

-- The colour of a label made by Theme.text, which goes to its face if it has a drop.
function Theme.setColour(t: TextLabel, colour: Color3)
	local face = t:FindFirstChild("Face")
	if face and face:IsA("TextLabel") then
		face.TextColor3 = colour
	else
		t.TextColor3 = colour
	end
end

-- A lit rim along a box's top edge (box-shadow inset 0 1.5px 0): a line of light just inside its outline and its
-- light line, following the box's own corners, brightest along its top and gone a little way down its sides, so a
-- round button's top arc is lit. Until 2026-11-14 it was a straight bar inset by a fixed margin, which poked out past
-- the curve of a round button (the user: "Fix the line bug on some ui (ex. the x button)"). `radius` is no longer
-- used: the box's own corner is. Its light is the stroke's (Theme.rimStroke), not a fill.
local RIM_FADE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0),
	NumberSequenceKeypoint.new(0.16, 0.3),
	NumberSequenceKeypoint.new(0.36, 1),
	NumberSequenceKeypoint.new(1, 1),
})
local function rim(f: GuiObject, _radius: number, thickness: number, alpha: number)
	local inset = 1 + thickness
	local r = Theme.frame(f, "Rim", UDim2.new(1, -2 * inset, 1, -2 * inset), UDim2.fromOffset(inset, inset))
	r.ZIndex = 2
	local corner = f:FindFirstChildOfClass("UICorner")
	if corner then
		local c = corner:Clone()
		if c.CornerRadius.Scale == 0 then
			c.CornerRadius = UDim.new(0, math.max(0, c.CornerRadius.Offset - inset))
		end
		c.Parent = r
	end
	-- a stroke lies outside its frame: this one lies over the band just inside the box's light line
	local s = Instance.new("UIStroke")
	s.Color = Color3.new(1, 1, 1)
	s.Thickness = thickness
	s.Transparency = 1 - alpha
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = r
	local fade = Instance.new("UIGradient")
	fade.Rotation = 90
	fade.Transparency = RIM_FADE
	fade.Parent = s
end
-- A box's rim's light, for what fades it.
function Theme.rimStroke(f: Instance): UIStroke?
	local r = f:FindFirstChild("Rim")
	return if r then r:FindFirstChildOfClass("UIStroke") else nil
end

-- The light line just inside a box's dark outline (box-shadow inset 0 0 0 1px var(--edge)).
local function edge(f: GuiObject, radius: number, colour: Color3?, alpha: number?): UIStroke
	local e = Theme.frame(f, "Edge", UDim2.new(1, -2, 1, -2), UDim2.fromOffset(1, 1))
	e.ZIndex = 2
	Theme.corner(e, math.max(0, radius - 1))
	return Theme.stroke(e, colour or Theme.C.edge, 1, 1 - (alpha or 0.5))
end

-- Things that would line up with a panel's contents in a list layout: the decorations made here.
local DECOR: { [string]: boolean } = { Rim = true, Edge = true, Alive = true, Sheen = true }
Theme.DECOR = DECOR

-- A glass panel: lighter at the top, darker below, a dark outline, a light line inside it and a lit rim along its
-- top. Put a list layout in Theme.content(panel), not in the panel, or it would line up the decorations too.
function Theme.glass(parent: Instance, name: string, size: UDim2, position: UDim2?, radius: number?): Frame
	local r = radius or 14
	local f = Theme.frame(parent, name, size, position)
	f.BackgroundColor3 = Color3.new(1, 1, 1)
	f.BackgroundTransparency = 0
	Theme.vertical(f, { Theme.C.p1, Theme.C.p2, Theme.C.p3 }, Theme.alpha(0.9, 0.95), { 0, 0.5, 1 })
	Theme.corner(f, r)
	Theme.stroke(f)
	edge(f, r)
	rim(f, r, 1.5, 0.6)
	return f
end

-- A window's or card's glass: the same, in the window colours.
function Theme.windowGlass(parent: Instance, name: string, size: UDim2, position: UDim2?, radius: number?): Frame
	local f = Theme.glass(parent, name, size, position, radius)
	local g = f:FindFirstChildOfClass("UIGradient") :: UIGradient
	g.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Theme.C.win1),
		ColorSequenceKeypoint.new(0.46, Theme.C.win2),
		ColorSequenceKeypoint.new(1, Theme.C.win3),
	})
	g.Transparency = Theme.alpha(0.98, 0.99)
	return f
end

-- A window's glass as deep water (ui.md, Real things): lit under the surface at its top, deep blue at its bottom.
function Theme.oceanGlass(parent: Instance, name: string, size: UDim2, position: UDim2?, radius: number?): Frame
	local f = Theme.windowGlass(parent, name, size, position, radius)
	local g = f:FindFirstChildOfClass("UIGradient") :: UIGradient
	g.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Theme.C.sea1),
		ColorSequenceKeypoint.new(0.42, Theme.C.sea2),
		ColorSequenceKeypoint.new(1, Theme.C.sea3),
	})
	return f
end

-- A polish along a line from the top left (UIGradient rotation 45, or `rotation`), its stops { place, colour }: a
-- curved or brushed metal face reflecting a room, bright, a glint, darker, a second reflection low on the right, darkest
-- at the bottom right (ui.md, Real things).
function Theme.polish(on: Instance, stops: { { any } }, rotation: number?): UIGradient
	local keys = {}
	for _, stop in stops do
		table.insert(keys, ColorSequenceKeypoint.new(stop[1], stop[2]))
	end
	local g = Instance.new("UIGradient")
	g.Rotation = rotation or 45
	g.Color = ColorSequence.new(keys)
	g.Parent = on
	return g
end
Theme.STEEL = {
	{ 0, rgb(206, 219, 232) },
	{ 0.14, rgb(250, 253, 255) },
	{ 0.3, rgb(150, 167, 186) },
	{ 0.46, rgb(92, 109, 130) },
	{ 0.58, rgb(150, 167, 186) },
	{ 0.74, rgb(206, 219, 232) },
	{ 0.88, rgb(92, 109, 130) },
	{ 1, rgb(46, 58, 75) },
} :: { { any } }
Theme.BRASS = {
	{ 0, rgb(255, 214, 96) },
	{ 0.16, rgb(255, 248, 206) },
	{ 0.34, rgb(212, 150, 36) },
	{ 0.5, rgb(138, 86, 16) },
	{ 0.64, rgb(212, 150, 36) },
	{ 0.8, rgb(255, 214, 96) },
	{ 1, rgb(138, 86, 16) },
} :: { { any } }

-- A minimal realistic glass tablet (ui.md, Real things; the user, 2026-11-14: "Minimal realistic glass tablet"):
-- a slab of smoked glass the world shows through a little, lit at its top left and deep blue at its bottom right,
-- its edge catching the light (brightest at the top left, fainter round the far corner), and one soft sheen across
-- its top left corner, ending in a crisp line, as light sweeps off a glass screen. Nothing drifts or rises in it.
-- Theme.glass's parts are all there (the outline, Edge, Rim), so what fades a glass panel fades a tablet too, with
-- its Sheen.
-- Semi-transparent, as glass is (the user, 2026-11-14: "shouldnt glass be semitransparent… like glass?", then "Why are
-- the item slots not semitransparent like actual glass like I said?"): 45% opaque at its top left to 58% at its bottom
-- right, so the world shows clearly through it. It was 86 to 94% for a while that day, after words under the Settings
-- window showed through clearer glass (a window's dimmed screen now does that work), then 58 to 72%, which on the
-- small slots over bright sand read as grey tiles.
local TABLET_FILL = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0.42) })
-- An item slot is clearer still, 26 to 40% opaque: small, with art on it, it reads as glass only when the world plainly
-- shows through.
local SLOT_FILL = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.74), NumberSequenceKeypoint.new(1, 0.6) })
local TABLET_EDGE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0),
	NumberSequenceKeypoint.new(0.5, 0.75),
	NumberSequenceKeypoint.new(1, 0.4),
})
local TABLET_SHEEN = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.84),
	NumberSequenceKeypoint.new(0.2, 0.91),
	NumberSequenceKeypoint.new(0.29, 0.97),
	NumberSequenceKeypoint.new(0.3, 1),
	NumberSequenceKeypoint.new(1, 1),
})
-- A tablet that opens over the HUD itself (a window, a card, the confirm) is a little less clear, 70 to 82% opaque, with
-- the screen behind dimmed more (Windows' TABLET_SHADE), so the HUD under it is a faint ghost, not words to read.
local TABLET_SOLID = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 0.18) })
local OCEAN_FILL = Theme.alpha(0.98, 0.99)

-- Turns a panel built by Theme.glass (or windowGlass) into a tablet, or (`on` false) back to the ocean's water, for
-- the one window that is either. A `solid` one opens over the HUD.
function Theme.tabletLook(f: Frame, on: boolean, solid: boolean?)
	local g = f:FindFirstChildOfClass("UIGradient") :: UIGradient
	if on then
		g.Rotation = 35
		g.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, Theme.C.slab1),
			ColorSequenceKeypoint.new(0.5, Theme.C.slab2),
			ColorSequenceKeypoint.new(1, Theme.C.slab3),
		})
		g.Transparency = if solid then TABLET_SOLID else TABLET_FILL
	else
		g.Rotation = 90
		g.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, Theme.C.sea1),
			ColorSequenceKeypoint.new(0.42, Theme.C.sea2),
			ColorSequenceKeypoint.new(1, Theme.C.sea3),
		})
		g.Transparency = OCEAN_FILL
	end
	local e = f:FindFirstChild("Edge")
	local edge = if e then e:FindFirstChildOfClass("UIStroke") else nil
	if edge then
		local light = edge:FindFirstChildOfClass("UIGradient")
		if on and not light then
			local made = Instance.new("UIGradient")
			made.Rotation = 35
			made.Transparency = TABLET_EDGE
			made.Parent = edge
			light = made
		end
		if light then
			light.Enabled = on
		end
		edge.Color = if on then Color3.new(1, 1, 1) else Theme.C.edge
	end
	local sheen = f:FindFirstChild("Sheen") :: Frame?
	if on and not sheen then
		local s = Theme.frame(f, "Sheen", UDim2.fromScale(1, 1))
		s.BackgroundColor3 = Color3.new(1, 1, 1)
		s.BackgroundTransparency = 0
		s.ZIndex = 2
		local corner = f:FindFirstChildOfClass("UICorner")
		if corner then
			corner:Clone().Parent = s
		end
		local fade = Instance.new("UIGradient")
		fade.Rotation = 35
		fade.Transparency = TABLET_SHEEN
		fade.Parent = s
		sheen = s
	end
	if sheen then
		sheen.Visible = on
	end
end

function Theme.tablet(
	parent: Instance,
	name: string,
	size: UDim2,
	position: UDim2?,
	radius: number?,
	solid: boolean?
): Frame
	local f = Theme.glass(parent, name, size, position, radius)
	Theme.tabletLook(f, true, solid)
	return f
end

-- A glass box's light line alone (its Edge), catching the light as a tablet's does, on a box that has no glass of its
-- own: a backpack cell that is a bubble keeps only this of Theme.slot's glass, for its rarity's colour (Bubbles.slot).
-- Corners `radius` round, as the box's.
function Theme.lightEdge(f: GuiObject, radius: number): UIStroke
	local line = edge(f, radius, Color3.new(1, 1, 1))
	local light = Instance.new("UIGradient")
	light.Rotation = 35
	light.Transparency = TABLET_EDGE
	light.Parent = line
	return line
end

-- A chip: the darker, smaller glass of the compass, the depth pill, cash, Settings, alerts and tooltips.
function Theme.chip(parent: Instance, name: string, size: UDim2, position: UDim2?, radius: number?): Frame
	local r = radius or 999
	local f = Theme.frame(parent, name, size, position)
	f.BackgroundColor3 = Color3.new(1, 1, 1)
	f.BackgroundTransparency = 0
	Theme.vertical(f, { Theme.C.c1, Theme.C.c2 }, Theme.alpha(0.95, 0.97))
	Theme.corner(f, if r >= 999 then nil else r)
	Theme.stroke(f)
	rim(f, if r >= 999 then 14 else r, 1, 0.6)
	return f
end

-- A plate of gunmetal (ui.md, Real things: "Realistic metal button"): a chip lit from above, dark steel below, its
-- lit rim along the top; for the top row's Settings, Guide and cash, white words on it as before.
function Theme.metalChip(parent: Instance, name: string, size: UDim2, position: UDim2?, radius: number?): Frame
	local f = Theme.chip(parent, name, size, position, radius)
	local g = f:FindFirstChildOfClass("UIGradient") :: UIGradient
	g.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Theme.C.gun1),
		ColorSequenceKeypoint.new(0.45, Theme.C.gun2),
		ColorSequenceKeypoint.new(1, Theme.C.gun3),
	})
	g.Transparency = Theme.alpha(0.99, 1)
	return f
end

-- A box's children for a list layout: everything but its decorations.
function Theme.content(panel: Frame, name: string?): Frame
	local c = Theme.frame(panel, name or "Content", UDim2.fromScale(1, 0))
	c.AutomaticSize = Enum.AutomaticSize.Y
	c.ZIndex = 3
	return c
end

-- Drops the rim and edge of a box whose own children a list layout lines up (pills sized to their contents).
function Theme.noRim(f: GuiObject)
	for name in DECOR do
		local d = f:FindFirstChild(name)
		if d then
			d:Destroy()
		end
	end
end

-- A pill as wide as what's in it. No rim: one sized as a share of the pill's width would widen the pill it
-- measures, without end.
function Theme.fitX(f: GuiObject)
	Theme.noRim(f)
	f.AutomaticSize = Enum.AutomaticSize.X
end

-- The icons are models with blue outlines (ui.md, Real things; the user, 2026-11-14: "model Icon with blue outline"),
-- from the outlined sheet since it went up (IconOutlined.ASSET, 2026-11-14). With that id empty, the plain sheet,
-- whose rectangles match the image in use; then, in Studio, Workspace's DevIconOutline (set before play) tries the
-- outlined sheet from the copy `tools/hud_atlas.py outlined local` puts in Studio's content folder.
local outlined = IconOutlined.ASSET ~= ""
	or (RunService:IsStudio() and game:GetService("Workspace"):GetAttribute("DevIconOutline") == true)
local ICONS = (if outlined then IconOutlined.ICONS else IconAtlas.ICONS) :: { [string]: Rect }
local sheet = if outlined
	then (if IconOutlined.ASSET ~= "" then IconOutlined.ASSET else IconOutlined.LOCAL)
	elseif IconAtlas.ASSET ~= "" then IconAtlas.ASSET
	elseif RunService:IsStudio() then IconAtlas.LOCAL
	else ""

-- The icons' small sheet (ui.md, Small sheets; the user, 2026-11-21: "lemme turn on the smaller sheets on mobile as a
-- setting"): the outlined sheet at half its size (IconOutlined.SMALL, tools/hud_atlas.py outlined small), a quarter of
-- its pixels in a device's memory, drawn into the same boxes, less sharp. It can be drawn once its id is there
-- (SMALL.ASSET, empty until it's uploaded); until then, in Studio, Workspace's DevSmallSheets, set before play, draws
-- it from the copy `tools/hud_atlas.py outlined small local` puts in Studio's content folder. The plain sheet has no
-- small one.
local devSmall = RunService:IsStudio() and game:GetService("Workspace"):GetAttribute("DevSmallSheets") == true
local smallIcons = false -- the icons are drawn from the small sheet
-- Each of the small sheet's rectangles' sharp one's size, by the small one's corner (x * 4096 + y), made as the small
-- sheet is first chosen: what's placed by an icon's shape (Theme.popOut) goes by the sharp sheet's, whose odd sides
-- the small one's round up, so it sits where it does with the sharp set, to the pixel.
local sharpSize: { [number]: Vector2 }? = nil

-- Whether the icons' small sheet can be drawn here.
function Theme.hasSmall(): boolean
	return outlined and (IconOutlined.SMALL.ASSET ~= "" or devSmall)
end

-- Draws icons from the small sheet (`small`, where it can be drawn) or the sharp one: every icon set from now on. One
-- already set keeps the sheet it was set from, so Hud builds the HUD again when this says what's drawn from changed.
-- Nothing of the sheet not chosen is asked for.
function Theme.setSmall(small: boolean): boolean
	local use = small and Theme.hasSmall()
	if use == smallIcons then
		return false
	end
	smallIcons = use
	if use then
		local set = IconOutlined.SMALL
		ICONS = set.ICONS :: { [string]: Rect }
		sheet = if set.ASSET ~= "" then set.ASSET else set.LOCAL
		if not sharpSize then
			local sizes: { [number]: Vector2 } = {}
			for name, rect in ICONS do
				local sharp = (IconOutlined.ICONS :: { [string]: Rect })[name]
				if sharp then
					sizes[rect.Min.X * 4096 + rect.Min.Y] = sharp.Max - sharp.Min
				end
			end
			sharpSize = sizes
		end
	else
		-- (only the outlined sheet has a small one, so the sharp one it goes back to is the outlined sheet)
		ICONS = IconOutlined.ICONS :: { [string]: Rect }
		sheet = if IconOutlined.ASSET ~= "" then IconOutlined.ASSET else IconOutlined.LOCAL
	end
	return true
end

function Theme.setIcon(i: ImageLabel, icon: string?)
	local at = icon and ICONS[icon]
	if at and sheet ~= "" then
		i.Image = sheet
		i.ImageRectOffset = at.Min
		i.ImageRectSize = at.Max - at.Min
		i.Visible = true
	else
		i.Image = ""
		i.Visible = false
	end
end

-- An icon from the HUD's sheet. On a server with the sheet uploaded it uses the asset; in Studio before that, the
-- copy tools/hud_atlas.py puts in Studio's content folder; otherwise nothing, and the button's own colour shows.
function Theme.icon(parent: Instance, name: string, icon: string?, size: UDim2?): ImageLabel
	local i = Instance.new("ImageLabel")
	i.Name = name
	i.BackgroundTransparency = 1
	i.Size = size or UDim2.fromScale(1, 1)
	i.ScaleType = Enum.ScaleType.Fit
	Theme.setIcon(i, icon)
	i.Parent = parent
	return i
end

-- An icon popping out of its circle (the user, 2026-11-07: "make the icons pop out slightly of their circles"):
-- POP_SIZE times the circle's face, its middle POP_RISE of the face above the face's, so the art's top breaks over the
-- rim. `face` is the face's share of the icon's parent (Theme.orb's face sits inside its dark track).
Theme.POP_SIZE = 1.12
Theme.POP_RISE = 0.08
-- Wide, flat art (the bills, a squid) fills its box's width but not its height, so lifted it only looked off centre
-- (the user, 2026-11-14: "the cash icon looks slightly raised from the center"): the lift fades as the art gets wider,
-- all of it up to POP_FLAT[1] times as wide as tall, none from POP_FLAT[2]. The bills are 1.5, the shop and the
-- Aquarium's fish about 1.
Theme.POP_FLAT = { 1.1, 1.4 }
function Theme.popOut(i: ImageLabel, face: number)
	local k = Theme.POP_SIZE * face
	i.AnchorPoint = Vector2.new(0.5, 0.5)
	i.Size = UDim2.fromScale(k, k)
	local rect = i.ImageRectSize
	if smallIcons and sharpSize then
		-- an icon from the small sheet is lifted by its sharp one's shape, so it sits where the sharp one does
		local at = i.ImageRectOffset
		rect = sharpSize[at.X * 4096 + at.Y] or rect
	end
	local wide = if rect.Y > 0 then rect.X / rect.Y else 1
	local lift = 1 - math.clamp((wide - Theme.POP_FLAT[1]) / (Theme.POP_FLAT[2] - Theme.POP_FLAT[1]), 0, 1)
	i.Position = UDim2.fromScale(0.5, 0.5 - Theme.POP_RISE * face * lift)
end

-- A tween that repeats for good. One started with a repeat count of -1 never ends by itself, and while it plays the
-- engine keeps both it and what it moves: a window's bubbles went on rising, unseen, after the window was closed and
-- destroyed, another set for every time it had been opened (30 tweens and 27 instances a time, found by the soak on
-- 2026-11-14). So every endless tween in the HUD is started here, and is cancelled when what it moves is destroyed
-- (Destroying fires for everything under what's destroyed too).
function Theme.loop(target: Instance, info: TweenInfo, goal: { [string]: any }): Tween
	local tween = TweenService:Create(target, info, goal)
	tween:Play()
	target.Destroying:Once(function()
		tween:Cancel()
		tween:Destroy()
	end)
	return tween
end

-- The HUD's idle motion (ui.md, A quiet HUD): what moves all the time with nothing happening, the depth bar's stripes,
-- the picked slot's glow, each other player's bob. Each is an endless tween kept here, and plays only while the HUD
-- isn't quiet (Theme.setQuiet: the quality level's hudAmbient, and reduce motion) and its owner wants it (Theme.want:
-- the glow, only while it shows). One that stops is cancelled and what it moves is put back as it was made, so a quiet
-- HUD writes nothing between events and Roblox can keep the ScreenGui as it last drew it; it starts over from there.
-- Its Tween is made as it first plays and destroyed as the HUD goes quiet, so a quiet HUD holds none, and it leaves
-- here, its Tween destroyed, when what it moves is destroyed (as Theme.loop's do).
export type Idle = {
	target: Instance,
	info: TweenInfo,
	goal: { [string]: any },
	rest: { [string]: any }, -- what it moves, as it was when this was made
	tween: Tween?,
	wanted: boolean,
	playing: boolean,
	gone: boolean, -- what it moves was destroyed
}
local idles: { [Idle]: boolean } = {}
local quiet = false

local function settle(idle: Idle)
	local play = idle.wanted and not quiet and not idle.gone
	if play == idle.playing then
		return
	end
	idle.playing = play
	if play then
		local tween = idle.tween or TweenService:Create(idle.target, idle.info, idle.goal)
		idle.tween = tween
		tween:Play()
		return
	end
	local tween = idle.tween
	if tween then
		tween:Cancel()
		if quiet then
			-- a quiet HUD keeps no Tween: one that's only unwanted for now (the glow, hidden) keeps its own to play again
			tween:Destroy()
			idle.tween = nil
		end
	end
	if not idle.gone then
		local target = idle.target :: any
		for property, value in idle.rest do
			target[property] = value
		end
	end
end

-- An endless tween of the HUD's idle motion. `wanted` false: made, but not played until Theme.want says so.
function Theme.idle(target: Instance, info: TweenInfo, goal: { [string]: any }, wanted: boolean?): Idle
	local rest: { [string]: any } = {}
	for property in goal do
		rest[property] = (target :: any)[property]
	end
	local idle: Idle = {
		target = target,
		info = info,
		goal = goal,
		rest = rest,
		tween = nil,
		wanted = wanted ~= false,
		playing = false,
		gone = false,
	}
	idles[idle] = true
	target.Destroying:Once(function()
		idles[idle] = nil
		idle.gone = true
		idle.playing = false
		local tween = idle.tween
		if tween then
			tween:Cancel()
			tween:Destroy()
			idle.tween = nil
		end
	end)
	settle(idle)
	return idle
end

-- Whether its owner wants it playing now (the picked slot's glow: only while the glow shows).
function Theme.want(idle: Idle, on: boolean)
	if idle.wanted ~= on then
		idle.wanted = on
		settle(idle)
	end
end

-- Stops (true) or starts all the HUD's idle motion; Hud says which, as the quality level and reduce motion change.
function Theme.setQuiet(on: boolean)
	if quiet == on then
		return
	end
	quiet = on
	for idle in idles do
		settle(idle)
		-- one that wasn't playing as the HUD went quiet (the glow, hidden) still held its cancelled Tween to play
		-- again: a quiet HUD holds none (found by review, 2026-11-21)
		local tween = idle.tween
		if on and tween then
			tween:Destroy()
			idle.tween = nil
		end
	end
end

-- How much idle motion there is and how much of it plays now, for tests and the soak.
function Theme.idling(): (number, number)
	local all, playing = 0, 0
	for idle in idles do
		all += 1
		if idle.playing then
			playing += 1
		end
	end
	return all, playing
end

-- The glass is alive (ui.md, Alive glass): three soft blobs of colour drift behind its contents, and motes rise
-- through it, as the mockup's .alive::before and ::after. All tweens, no Lua a frame; none with reduce motion.
function Theme.alive(panel: Frame, motes: number?)
	local box = Theme.frame(panel, "Alive", UDim2.fromScale(1, 1))
	box.ClipsDescendants = true
	box.ZIndex = 1
	local radius = panel:FindFirstChildOfClass("UICorner")
	if radius then
		local c = radius:Clone()
		c.Parent = box
	end
	local blobs = {
		{ colour = Theme.C.blob1, alpha = 0.38, size = Vector2.new(0.76, 0.66), at = Vector2.new(0.3, 0.4) },
		{ colour = Theme.C.blob2, alpha = 0.3, size = Vector2.new(0.66, 0.57), at = Vector2.new(0.7, 0.6) },
		{ colour = Theme.C.blob3, alpha = 0.26, size = Vector2.new(0.57, 0.57), at = Vector2.new(0.55, 0.25) },
	}
	for i, b in blobs do
		local g = Theme.icon(box, "Blob" .. i, "glow", UDim2.fromScale(b.size.X, b.size.Y))
		g.ScaleType = Enum.ScaleType.Stretch
		g.AnchorPoint = Vector2.new(0.5, 0.5)
		g.ImageColor3 = b.colour
		g.ImageTransparency = 1 - b.alpha
		g.Position = UDim2.fromScale(b.at.X - 0.1, b.at.Y - 0.06)
		g.Rotation = -4
		if not Theme.reduce then
			Theme.loop(
				g,
				TweenInfo.new(16, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, i * 0.7),
				{ Position = UDim2.fromScale(b.at.X + 0.09, b.at.Y + 0.07), Rotation = 6 }
			)
		end
	end
	for i = 1, motes or 0 do
		local m =
			Theme.frame(box, "Mote", UDim2.fromOffset(if i % 3 == 0 then 1.6 else 2, if i % 3 == 0 then 1.6 else 2))
		m.BackgroundColor3 = Color3.new(1, 1, 1)
		m.BackgroundTransparency = if i % 3 == 0 then 0.75 else 0.5
		Theme.corner(m)
		local x = ((i * 47 + 3) % 97) / 100
		local y = ((i * 29 + 7) % 100) / 100
		m.Position = UDim2.fromScale(x, y)
		if not Theme.reduce then
			local t = 11 * (1 - y)
			local up = TweenService:Create(
				m,
				TweenInfo.new(t, Enum.EasingStyle.Linear),
				{ Position = UDim2.fromScale(x, -0.02) }
			)
			up.Completed:Connect(function()
				if not m.Parent then
					return
				end
				m.Position = UDim2.fromScale(x, 1.02)
				Theme.loop(m, TweenInfo.new(11, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), {
					Position = UDim2.fromScale(x, -0.02),
				})
			end)
			up:Play()
		end
	end
	return box
end

-- The bubbles' flipbook: the swim effects' own uploaded sheet, 64 frames of 128 px in an 8 x 8 grid, its frames'
-- corners made once.
local BUBBLE_RECT = Vector2.new(128, 128)
local BUBBLE_FRAMES: { Vector2 } = {}
for k = 0, 63 do
	BUBBLE_FRAMES[k + 1] = Vector2.new(k % 8 * 128, k // 8 * 128)
end

-- A window as a deep-ocean menu (ui.md, Real things; the user, 2026-11-14: "pretty deep ocean menu with actual bubbles
-- floating in it"), behind its contents: light at the surface along its top, shafts of sun slanting down through the
-- water and swaying, marine snow sinking, and real bubbles rising through all of it, drawn from the swim effects'
-- bubble flipbook, each swaying and changing shape as it rises, the bigger rising faster (HudConfig.OCEAN). Tweens,
-- and one loop stepping the bubbles' frames while it's open. With reduce motion it all stands still.
function Theme.ocean(panel: Frame): Frame
	local O = HudConfig.OCEAN
	local box = Theme.frame(panel, "Alive", UDim2.fromScale(1, 1))
	box.ClipsDescendants = true
	box.ZIndex = 1
	local radius = panel:FindFirstChildOfClass("UICorner")
	if radius then
		local c = radius:Clone()
		c.Parent = box
	end
	local still = Theme.reduce
	local sine = Enum.EasingStyle.Sine
	local both = Enum.EasingDirection.InOut

	-- the light at the surface, a wide soft glow along the top, drifting
	local surface = Theme.icon(box, "Surface", "glow", UDim2.fromScale(1.3, 0.5))
	surface.ScaleType = Enum.ScaleType.Stretch
	surface.AnchorPoint = Vector2.new(0.5, 0.5)
	surface.Position = UDim2.fromScale(0.45, 0)
	surface.ImageColor3 = Theme.C.seaLight
	surface.ImageTransparency = O.SURFACE
	if not still then
		Theme.loop(surface, TweenInfo.new(9, sine, both, -1, true), { Position = UDim2.fromScale(0.55, 0.02) })
	end

	-- shafts of sun: soft glows drawn long and thin, slanting down from the surface and fading as they go, each swaying
	-- and brightening slowly, out of step with the rest
	for i = 1, O.RAYS do
		local x = 0.16 + (i - 1) * 0.68 / math.max(1, O.RAYS - 1)
		local ray = Theme.icon(box, "Ray", "glow", UDim2.fromScale(0.1 + (i * 37 % 10) / 100 * 0.6, 1.5))
		ray.ScaleType = Enum.ScaleType.Stretch
		ray.AnchorPoint = Vector2.new(0.5, 0.2)
		ray.Position = UDim2.fromScale(x, 0)
		ray.Rotation = 14 + (i % 2) * 7
		ray.ImageColor3 = Theme.C.seaLight
		ray.ImageTransparency = O.RAY
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.45, 0.45),
			NumberSequenceKeypoint.new(1, 1),
		})
		fade.Parent = ray
		if not still then
			Theme.loop(
				ray,
				TweenInfo.new(7 + i * 1.3, sine, both, -1, true, i * 0.9),
				{ Rotation = ray.Rotation - 5, ImageTransparency = math.min(0.95, O.RAY + 0.12) }
			)
		end
	end

	-- marine snow: specks sinking slowly
	for i = 1, O.SNOW do
		local d = if i % 2 == 0 then 1.5 else 2
		local speck = Theme.frame(box, "Snow", UDim2.fromOffset(d, d))
		speck.AnchorPoint = Vector2.new(0.5, 0.5)
		speck.BackgroundColor3 = Theme.C.seaLight
		speck.BackgroundTransparency = 0.55 + (i % 3) * 0.12
		Theme.corner(speck)
		local x = ((i * 41 + 9) % 97) / 100
		local y = ((i * 23 + 5) % 100) / 100
		speck.Position = UDim2.fromScale(x, y)
		if not still then
			local fall = 22 + (i % 4) * 3
			local first = TweenService:Create(
				speck,
				TweenInfo.new(fall * (1 - y), Enum.EasingStyle.Linear),
				{ Position = UDim2.fromScale(x + 0.02, 1.02) }
			)
			first.Completed:Connect(function()
				if not speck.Parent then
					return
				end
				speck.Position = UDim2.fromScale(x, -0.02)
				Theme.loop(
					speck,
					TweenInfo.new(fall, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1),
					{ Position = UDim2.fromScale(x + 0.02, 1.02) }
				)
			end)
			first:Play()
		end
	end

	-- the bubbles: each starts somewhere in the water, rises out of the top and comes back in under the bottom
	local bubbles: { ImageLabel } = {}
	local frames: { number } = {}
	local small, big = O.SIZE[1], O.SIZE[2]
	for i = 1, O.BUBBLES do
		local share = ((i * 53) % 100) / 100
		local size = small + share * (big - small)
		local b = Instance.new("ImageLabel")
		b.Name = "Bubble"
		b.BackgroundTransparency = 1
		b.Size = UDim2.fromOffset(size, size)
		b.AnchorPoint = Vector2.new(0.3, 0.5)
		b.Image = SwimFxConfig.TEXTURE_BUBBLE_FLIP
		b.ImageRectSize = BUBBLE_RECT
		local frame = (i * 23) % 64
		b.ImageRectOffset = BUBBLE_FRAMES[frame + 1]
		b.ImageColor3 = Theme.C.seaLight
		b.ImageTransparency = O.BUBBLE
		local x = 0.07 + ((i * 47 + 11) % 87) / 100
		local y = ((i * 31 + 17) % 100) / 100
		b.Position = UDim2.fromScale(x, y)
		b.Parent = box
		bubbles[i] = b
		frames[i] = frame
		if not still then
			-- from the slowest for the smallest to the fastest for the biggest
			local rise = O.RISE[2] - share * (O.RISE[2] - O.RISE[1])
			local top = UDim2.new(x, 0, 0, -size)
			local first = TweenService:Create(b, TweenInfo.new(rise * y, Enum.EasingStyle.Linear), { Position = top })
			first.Completed:Connect(function()
				if not b.Parent then
					return
				end
				b.Position = UDim2.new(x, 0, 1, size)
				Theme.loop(
					b,
					TweenInfo.new(rise, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1),
					{ Position = top }
				)
			end)
			first:Play()
			-- it sways across its way up, by its anchor, the bigger the slower
			Theme.loop(
				b,
				TweenInfo.new(1.3 + share * 1.4 + (i % 3) * 0.2, sine, both, -1, true),
				{ AnchorPoint = Vector2.new(0.7, 0.5) }
			)
		end
	end
	-- each changes shape as it rises: its frame steps on, O.FPS a second, while the window is open
	if not still then
		task.spawn(function()
			while box.Parent do
				for i, b in bubbles do
					local f = (frames[i] + 1) % 64
					frames[i] = f
					b.ImageRectOffset = BUBBLE_FRAMES[f + 1]
				end
				task.wait(1 / O.FPS)
			end
		end)
	end
	return box
end

-- A round button: its face inset in a dark track (the mockup's .orb with its .arc), lit from above with a gloss
-- cap over its top. `hue` is the face's colour. The face is the returned frame's "Face".
function Theme.orb(parent: Instance, name: string, size: number, hue: Color3, inset: number?): Frame
	local f = Theme.frame(parent, name, UDim2.fromOffset(size, size))
	local k = size / 56
	local i = inset or 5
	local face = Theme.frame(f, "Face", UDim2.new(1, -2 * i, 1, -2 * i), UDim2.fromOffset(i, i))
	face.BackgroundColor3 = Color3.new(1, 1, 1)
	face.BackgroundTransparency = 0
	-- f1 = hue 55% toward white, f2 = hue, f3 = hue 55% toward deep blue
	Theme.vertical(face, {
		hue:Lerp(Color3.new(1, 1, 1), 0.45),
		hue,
		hue:Lerp(rgb(0, 32, 80), 0.45),
	})
	Theme.corner(face)
	-- the track round it, from the face's edge out to the track's (a circle of r 46 of 50, 7 wide): since 2026-11-14 a
	-- polished steel bezel (ui.md, Real things: "Realistic metal button"), with a dark edge round the outside
	local bezel = Theme.stroke(face, Color3.new(1, 1, 1), i - size * 0.005)
	Theme.polish(bezel, Theme.STEEL)
	if i > 0 then
		Theme.corner(f)
		Theme.stroke(f, Theme.C.seal, math.max(1, size * 0.02), 0.15)
	end
	local gloss = Theme.frame(face, "Gloss", UDim2.fromScale(0.66, 0.4), UDim2.fromScale(0.17, 0.05))
	gloss.BackgroundColor3 = Color3.new(1, 1, 1)
	gloss.BackgroundTransparency = 0
	Theme.corner(gloss)
	Theme.vertical(gloss, { Color3.new(1, 1, 1), Color3.new(1, 1, 1) }, Theme.alpha(0.34 + 0.06 * k, 0))
	return f
end

-- A hotbar or backpack slot: a rounded square lit from above, with the light line inside its outline.
function Theme.slot(parent: Instance, name: string, size: number, radius: number?): Frame
	local r = radius or 12
	local f = Theme.frame(parent, name, UDim2.fromOffset(size, size))
	f.BackgroundColor3 = Color3.new(1, 1, 1)
	f.BackgroundTransparency = 0
	-- glass, as the tablets are (ui.md, Real things; the user, 2026-11-14: "I think the item slots should be glass"; it
	-- was brushed steel for a few hours that day): Theme.tabletLook makes this gradient smoked glass the sea shows
	-- through, with its edge catching the light and its sheen
	local fill = Instance.new("UIGradient")
	fill.Parent = f
	Theme.corner(f, r)
	Theme.stroke(f)
	edge(f, r)
	rim(f, r, 1.5, 0.6)
	Theme.tabletLook(f, true)
	fill.Transparency = SLOT_FILL
	return f
end

export type ButtonKind = "go" | "coin" | "close" | "plain" | "tab" | "tabOn"

-- A pill button, as the mockup's .btn: "plain" is blue, "go" green, "coin" gold, "close" red; "tab" and "tabOn"
-- are a window's tabs. Its text is a label over it (a UIGradient would tint the button's own text too), kept in
-- step with the button's Text, TextSize (the phone's size) and TextColor3.
function Theme.button(parent: Instance, name: string, text: string, kind: ButtonKind, size: UDim2?): TextButton
	local b = Instance.new("TextButton")
	b.Name = name
	b.AutoButtonColor = false
	b.BackgroundColor3 = Color3.new(1, 1, 1)
	b.BorderSizePixel = 0
	b.Size = size or UDim2.fromOffset(110, 30)
	b.FontFace = Theme.BODY_BLACK
	b.TextSize = 12.5
	b.Text = text
	local colours: { Color3 }, ink: Color3
	local alpha: NumberSequence? = nil
	if kind == "go" then
		colours, ink = { Theme.C.go1, Theme.C.go2 }, Theme.C.goInk
	elseif kind == "coin" then
		colours, ink = { Theme.C.coin1, Theme.C.coin2, Theme.C.coin3 }, Theme.C.coinInk
	elseif kind == "close" then
		colours, ink = { Theme.C.x1, Theme.C.x2 }, Theme.C.ink
	elseif kind == "tabOn" then
		colours, ink = { Theme.C.tab1, Theme.C.tab2 }, Theme.C.tabInk
	elseif kind == "tab" then
		colours, ink, alpha = { Color3.new(1, 1, 1), Color3.new(1, 1, 1) }, Theme.C.inkDim, Theme.alpha(0.12, 0.12)
	else
		colours, ink, alpha = { Theme.C.b1, Theme.C.b2 }, Theme.C.ink, Theme.alpha(0.95, 0.97)
	end
	b.TextColor3 = ink
	Theme.vertical(b, colours, alpha, if kind == "coin" then { 0, 0.6, 1 } else nil)
	Theme.corner(b)
	if kind == "tab" then
		Theme.stroke(b, Theme.C.edge, 1, 0.5)
	else
		Theme.stroke(b)
		rim(b, 12, 1, if kind == "plain" then 0.4 else 0.7)
	end
	b.TextTransparency = 1
	local light = kind == "close" or kind == "plain"
	local label = Theme.text(b, "Label", text, 12.5, false, ink, if light then 1 else 0)
	label.FontFace = b.FontFace
	label.Size = UDim2.fromScale(1, 1)
	label.TextXAlignment = Enum.TextXAlignment.Center
	Theme.whole(label)
	label.ZIndex = 3
	b:GetPropertyChangedSignal("Text"):Connect(function()
		label.Text = b.Text
	end)
	b:GetPropertyChangedSignal("TextSize"):Connect(function()
		label.TextSize = Theme.size(b.TextSize)
	end)
	b:GetPropertyChangedSignal("TextColor3"):Connect(function()
		label.TextColor3 = b.TextColor3
	end)
	b.Parent = parent
	return b
end

-- In from `from` to a 3% overshoot and back to 1 over `time` (the mockup's card and confirm: 0.7, 1.03 at 70%, 1),
-- two tweens, the second taking over from the first. Roblox's Back ease overshoots about 10%, bouncier than Apple's
-- and Material's springs for something a tap opened.
function Theme.popIn(s: UIScale, from: number, time: number)
	if Theme.reduce then
		s.Scale = 1
		return
	end
	s.Scale = from
	local up = TweenService:Create(
		s,
		TweenInfo.new(time * 0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Scale = 1.03 }
	)
	up.Completed:Connect(function(state: Enum.PlaybackState)
		if state == Enum.PlaybackState.Completed then
			TweenService
				:Create(s, TweenInfo.new(time * 0.3, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), { Scale = 1 })
				:Play()
		end
	end)
	up:Play()
end

-- A hold-to-confirm button's fill: the button's own pill shape over it, lit from the left up to how far the hold has
-- gone and clear past that (a gradient's step, moved by Press's setFill), so the lit part always lies inside the
-- pill's rounded ends, as a bar growing inside a clipped button didn't at its start. Light, lighter at the top.
function Theme.holdFill(b: GuiObject): Frame
	local fill = Theme.frame(b, "Fill", UDim2.fromScale(1, 1))
	fill.BackgroundColor3 = Color3.new(1, 1, 1)
	fill.BackgroundTransparency = 0.45
	fill.Visible = false
	fill.ZIndex = 2
	Theme.corner(fill)
	local step = Instance.new("UIGradient")
	step.Name = "Step"
	step.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(0.501, 1),
		NumberSequenceKeypoint.new(1, 1),
	})
	step.Offset = Vector2.new(-0.5, 0)
	step.Parent = fill
	return fill
end

-- The cross on a close button: two bars, as the mockup's X icon.
function Theme.cross(parent: GuiObject, size: number, colour: Color3?)
	for _, angle in { 45, -45 } do
		local bar = Theme.frame(parent, "Bar", UDim2.fromOffset(size, math.max(2, size * 0.2)))
		bar.AnchorPoint = Vector2.new(0.5, 0.5)
		bar.Position = UDim2.fromScale(0.5, 0.5)
		bar.Rotation = angle
		bar.BackgroundColor3 = colour or Theme.C.ink
		bar.BackgroundTransparency = 0
		bar.ZIndex = 3
		Theme.corner(bar)
	end
end

return Theme
