--!strict
-- Spec: wiki/systems/ui.md (Size ring), wiki/systems/growth.md
-- The size ring in the middle of the hotbar. Water fills it as the shark grows towards its next size class: the
-- mockup's two waves, each two sine waves summed, a bright line on the front one and bubbles rising. It sloshes when
-- touched, when the shark eats or is bitten, and leans against a turn. Growth is health, so a bite drains it and it
-- flashes coral. Eating bounces the whole ring, as the mockup's shark bounces when it eats; growing a size pops it.
-- The letter is the size the shark eats as. One small CanvasGroup clips the water to the circle (ui.md, Alive glass).
-- In a quiet HUD (ui.md, A quiet HUD: the two lowest quality levels) the water's own swell doesn't
-- run: it moves while something moves it, comes to rest, and isn't painted again until something does.
-- Since 2026-11-14 it's a steel porthole gauge, a real thing (the user: "Realistic metal button/container, may be filled
-- with a fluid like water"): a polished bezel lit from the top left, an inner bevel lit the other way, eight rivets, a
-- dark seal round the glass, the glass's own glints, and bubbles in the water drawn as bright rims.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local EatConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Eating"):WaitForChild("EatConfig"))

local Alerts = require(script.Parent.Alerts)
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))
local HudConfig = require(script.Parent.HudConfig)
local Press = require(script.Parent.Press)
local Theme = require(script.Parent.Theme)

local SizeRing = {}

local SIZES = { "S", "M", "L", "XL", "XXL" }
local WAVE = HudConfig.WAVE
-- The share of growth one size class takes (SizeRing.set), worked out once: it's asked for a dozen times a second.
local CLASS_SHARE = math.log(EatConfig.TIER_STEP) / math.log(EatConfig.MAX_SCALE)

-- The water's well in the ring's 100-unit box: a circle of radius 35.5 round the middle.
local WELL_TOP = 14.5
local WELL = 71
local CREST = 1.3 -- the bright line on the front wave, half of it above the water
local CREST_COLOUR = Color3.fromRGB(213, 252, 255)
-- The gauge, in the same box: the outline (r 48), the bezel's face (r 46.5) with RIVETS round it at r 43.8, a groove
-- and the inner bevel (r 41.2), the seal (r 37.6), then the well (r 35.5). The polish runs along a line from the top left
-- (UIGradient rotation 45): bright, a glint, darker, a second reflection low on the right, darkest at the bottom right,
-- as a curved polished ring reflects a room. The bevel slopes in towards the glass, so it's lit the other way: dark at
-- the top left, bright at the bottom right.
local RIVETS = 8
local FACE: { { any } } = {
	{ 0, Theme.C.steel1 },
	{ 0.14, Theme.C.steel0 },
	{ 0.3, Theme.C.steel2 },
	{ 0.46, Theme.C.steel3 },
	{ 0.58, Theme.C.steel2 },
	{ 0.74, Theme.C.steel1 },
	{ 0.88, Theme.C.steel3 },
	{ 1, Theme.C.steel4 },
}
local BEVEL: { { any } } = {
	{ 0, Theme.C.steel4 },
	{ 0.3, Theme.C.steel3 },
	{ 0.62, Theme.C.steel2 },
	{ 0.84, Theme.C.steel0 },
	{ 1, Theme.C.steel1 },
}
local RIVET: { { any } } = { { 0, Theme.C.steel0 }, { 0.45, Theme.C.steel2 }, { 1, Theme.C.steel4 } }
-- The water's bubbles: rings of light over a faint fill, lit from above and darker below, so they show on the pale
-- water near the top and the deep water below. Frames of the swim effects' flipbook were tried first (Studio,
-- 2026-11-14): 4 to 7 px across, a frame is mostly see-through, and they vanished.
local BUBBLE_RIM = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(46, 128, 222) }
local BLUE = { Theme.C.water1, Theme.C.water2, Theme.C.water3 }
local HURT = { Color3.fromRGB(255, 194, 184), Theme.C.hurt, Color3.fromRGB(122, 30, 44) }
local GOLD = { Color3.fromRGB(255, 243, 192), Theme.C.gold, Color3.fromRGB(168, 100, 14) }

local holder: Frame
local letter: TextLabel
local pct: TextLabel
local front: { Frame } = {}
local frontGradients: { UIGradient } = {}
local frontX: { number } = {}
local back: { Frame } = {}
local backX: { number } = {}
local bubbles: { Frame } = {}
local bubbleY: { number } = {}
local bubbleX: { number } = {}
local pop: UIScale

local shown = 0 -- the water's level, 0 to 1
local level = 0 -- where it's heading
local amp = WAVE.AMP
local phase = 0
local tilt = 0
local hurtUntil = 0
local class = 0
local species = ""
local maxed = false
local colours = BLUE -- the front wave's colours now
local drawnColours: { Color3 }? = nil
local drawnDepth = -1 -- the strips' height last set, in whole units
local bounceAt = -math.huge -- when the shark last ate
local grewAt = -math.huge -- when it last grew a size
-- What's on the instances now, so a frame that changes nothing writes nothing.
local paintedAt = -math.huge
local paintedText = ""
local paintedBubbles: boolean? = nil
local paintedPop = 1
local paintedLetter = ""
local paintedPercent = -2 -- the share as last written, in whole percent (-1: MAX)
-- The water as it was last painted: its phase, height, lean and level. While none has moved since, the water is at
-- rest and isn't painted at all (ui.md, A quiet HUD).
local paintedPhase, paintedAmp, paintedTilt, paintedShown = 0 / 0, 0, 0, 0
-- Where the water counts as at rest, in a quiet HUD (HudConfig.WAVE: its height, its lean and its level).
local REST_AMP, REST_LEAN, REST_LEVEL = WAVE.REST_AMP, WAVE.REST_LEAN, WAVE.REST_LEVEL
local REST_SHOWN = WAVE.REST_SHOWN

local function slosh(by: number)
	amp = math.min(WAVE.AMP_MAX, amp + by)
end
SizeRing.slosh = slosh

-- The shark ate: the ring bounces (HudConfig.BOUNCE). An eat while the last bounce is still rising to its peak rides
-- on that one, or a feeding frenzy (more than three eats a second) would restart it before it rose and flutter it.
function SizeRing.bounce()
	local t = os.clock() - bounceAt
	if t >= 0 and t < HudConfig.BOUNCE_TIME / (#HudConfig.BOUNCE - 1) then
		return
	end
	bounceAt = os.clock()
end

-- The ring's scale t seconds into a bounce: the keyframes evenly spaced, straight between them, as the mockup's
-- animate() with no easing.
local function bounceScale(t: number): number
	local keys = HudConfig.BOUNCE
	local u = t / HudConfig.BOUNCE_TIME
	if u < 0 or u >= 1 then
		return 1
	end
	local x = u * (#keys - 1)
	local i = math.floor(x)
	return keys[i + 1] + (keys[i + 2] - keys[i + 1]) * (x - i)
end

-- Its scale t seconds after growing a size: from 1.25 back to 1 over 0.5 s, overshooting a little (Back out).
local function grewScale(t: number): number
	local u = t / 0.5
	if u < 0 or u >= 1 then
		return 1
	end
	local c1 = 1.70158
	local e = 1 + (c1 + 1) * (u - 1) ^ 3 + c1 * (u - 1) ^ 2
	return 1.25 - 0.25 * e
end

local function name(): string
	return (string.gsub(species, "-", " "))
end

-- The mockup's wavePath: the surface's height at x, all in the ring's 100-unit box, for a wave at mean height y.
local function surface(x: number, y: number, a: number, ph: number, lean: number, ripple: number): number
	return y + math.sin(x * 0.085 + ph) * a + math.sin(x * 0.19 - ph * 1.3) * a * 0.35 * ripple + (x - 50) / 50 * lean
end

-- The front wave's strips run from just above its surface to below the ring, each with the same gradient: the bright
-- line, then the water's colours stretched from the top of the wave to the ring's bottom, as the mockup's gradient
-- fills its path's box. Set again only when the water's depth (in whole units) or its colours change.
local function paintWater(depth: number)
	if depth == drawnDepth and drawnColours == colours then
		return
	end
	drawnDepth = depth
	drawnColours = colours
	local h = depth + 2.25
	local sequence = ColorSequence.new({
		ColorSequenceKeypoint.new(0, CREST_COLOUR),
		ColorSequenceKeypoint.new(CREST / h, colours[1]),
		ColorSequenceKeypoint.new((0.65 + 0.3 * (h - 0.65)) / h, colours[2]),
		ColorSequenceKeypoint.new(1, colours[3]),
	})
	local size = UDim2.new(1 / #front, 1, h / WELL, 0)
	for i, f in front do
		f.Size = size
		frontGradients[i].Color = sequence
	end
	local backSize = UDim2.new(1 / #back, 1, h / WELL, 0)
	for _, b in back do
		b.Size = backSize
	end
end

-- Built again with the HUD. In its 100-unit box: the steel gauge (above), the water's dark disc (r 35.5, lit round a
-- point a quarter down) with the water in it, the glass's gloss and glints, and a shadow round its edge. The mockup's five size arcs over the top are gone (the user, 2026-11-07). The
-- holder is the ring's width plus 4 a side and 4 short, so the ring sits 4 below the slots (margin 0 4 -4). The bounce
-- and pop scale the ring round its middle; a press and hover scale the ring inside that, on their own UIScale.
function SizeRing.build(parent: Instance, size: number): Frame
	front = {}
	frontGradients = {}
	frontX = {}
	back = {}
	backX = {}
	bubbles = {}
	bubbleY = {}
	bubbleX = {}
	drawnDepth = -1
	drawnColours = nil
	paintedAt, paintedText, paintedBubbles, paintedPop = -math.huge, "", nil, 1
	paintedLetter, paintedPercent, paintedPhase = "", -2, 0 / 0
	local u = size / 100
	bounceAt = -math.huge
	grewAt = -math.huge
	holder = Theme.frame(parent, "SizeRing", UDim2.fromOffset(size + 8, size - 4))
	local outer = Theme.frame(holder, "Bounce", UDim2.fromOffset(size, size), UDim2.fromOffset(4 + size / 2, size / 2))
	outer.AnchorPoint = Vector2.new(0.5, 0.5)
	pop = Instance.new("UIScale")
	-- its text is held at the ring's resting size as it bounces (TextHold.REST): without this every frame of every
	-- eat's bounce fitted every text under the ring again, a table of its 145 descendants each time
	pop:SetAttribute("HoldAt", 1)
	pop.Parent = outer
	local inner = Theme.frame(outer, "Inner", UDim2.fromScale(1, 1), UDim2.fromScale(0.5, 0.5))
	inner.AnchorPoint = Vector2.new(0.5, 0.5)

	local function disc(name: string, r: number, colour: Color3?): Frame
		local d = Theme.frame(inner, name, UDim2.fromScale(r / 50, r / 50))
		d.AnchorPoint = Vector2.new(0.5, 0.5)
		d.Position = UDim2.fromScale(0.5, 0.5)
		d.BackgroundColor3 = colour or Color3.new(1, 1, 1)
		d.BackgroundTransparency = 0
		Theme.corner(d)
		return d
	end

	local shadow = Theme.icon(inner, "Shadow", "glow", UDim2.fromScale(1.25, 1.25))
	shadow.ScaleType = Enum.ScaleType.Stretch
	shadow.AnchorPoint = Vector2.new(0.5, 0.5)
	shadow.Position = UDim2.new(0.5, 0, 0.5, 5)
	shadow.ImageColor3 = Color3.new(0, 0, 0)
	shadow.ImageTransparency = 0.55
	-- A gradient along a line from the top left (rotation 45), its stops as { place, colour }.
	local function polish(on: Instance, stops: { { any } })
		local keys = {}
		for _, stop in stops do
			table.insert(keys, ColorSequenceKeypoint.new(stop[1], stop[2]))
		end
		local g = Instance.new("UIGradient")
		g.Rotation = 45
		g.Color = ColorSequence.new(keys)
		g.Parent = on
	end
	disc("Rim", 48, Theme.C.seal)
	local face = disc("Bezel", 46.5)
	polish(face, FACE)
	-- rivets round the face, a dome each, lit from the top left, between the compass points
	local thin = math.max(1, 0.6 * u)
	for k = 1, RIVETS do
		local angle = math.rad(22.5 + (k - 1) * 360 / RIVETS)
		local rivet = Theme.frame(inner, "Rivet", UDim2.fromScale(0.036, 0.036))
		rivet.AnchorPoint = Vector2.new(0.5, 0.5)
		rivet.Position = UDim2.fromScale(0.5 + 0.438 * math.sin(angle), 0.5 - 0.438 * math.cos(angle))
		rivet.BackgroundColor3 = Color3.new(1, 1, 1)
		rivet.BackgroundTransparency = 0
		Theme.corner(rivet)
		polish(rivet, RIVET)
		Theme.stroke(rivet, Theme.C.seal, thin, 0.25)
	end
	-- the groove round the bevel, and the bevel sloping in to the glass
	local bevel = disc("Bevel", 41.2)
	polish(bevel, BEVEL)
	Theme.stroke(bevel, Theme.C.seal, math.max(1, 0.9 * u), 0.3)
	disc("Seal", 37.6, Theme.C.seal)

	-- The well. A UIGradient on a CanvasGroup tints everything in it, so the well is plain dk3 and its light is the
	-- glow cell tinted dk1: the mockup's radial gradient (dk1 at a point a quarter down, dk2 at 0.55 of 0.9 of the
	-- well, dk3 at its edge) is close to a cone of dk1 over dk3 reaching 0.83 of the well's width from that point.
	local well = Instance.new("CanvasGroup")
	well.Name = "Well"
	well.AnchorPoint = Vector2.new(0.5, 0.5)
	well.Position = UDim2.fromScale(0.5, 0.5)
	well.Size = UDim2.fromScale(WELL / 100, WELL / 100)
	well.BackgroundColor3 = Theme.C.dk3
	well.BorderSizePixel = 0
	Theme.corner(well)
	well.Parent = inner
	local light = Theme.icon(well, "Light", "glow", UDim2.fromScale(1.66, 1.66))
	light.ScaleType = Enum.ScaleType.Stretch
	light.AnchorPoint = Vector2.new(0.5, 0.5)
	light.Position = UDim2.fromScale(0.5, 0.25)
	light.ImageColor3 = Theme.C.dk1

	-- The waves are columns side by side, each standing on the surface's height at its middle: the back wave's (the
	-- mockup's wback at 0.7 over the dark, made solid so the columns' 1 px overlaps don't show) behind the front's.
	local strips = HudConfig.L.WATER_STRIPS
	local backStrips = math.ceil(strips / 2)
	local backColour = Theme.C.wback:Lerp(Theme.C.dk2, 0.3)
	for i = 1, backStrips do
		local b = Theme.frame(well, "BackWave", UDim2.new(1 / backStrips, 1, 1, 0))
		b.Position = UDim2.fromScale((i - 1) / backStrips, 1)
		b.BackgroundColor3 = backColour
		b.BackgroundTransparency = 0
		b.ZIndex = 2
		table.insert(back, b)
		table.insert(backX, WELL_TOP + (i - 0.5) / backStrips * WELL)
	end
	for i = 1, strips do
		local f = Theme.frame(well, "Water", UDim2.new(1 / strips, 1, 1, 0))
		f.Position = UDim2.fromScale((i - 1) / strips, 1)
		f.BackgroundColor3 = Color3.new(1, 1, 1)
		f.BackgroundTransparency = 0
		f.ZIndex = 3
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Parent = f
		table.insert(front, f)
		table.insert(frontGradients, g)
		table.insert(frontX, WELL_TOP + (i - 0.5) / strips * WELL)
	end
	for k = 1, 5 do
		local d = (3 + (k * 37 % 10) / 10 * 3) * u
		local b = Theme.frame(well, "Bubble", UDim2.fromOffset(d, d))
		b.AnchorPoint = Vector2.new(0.5, 0.5)
		b.BackgroundColor3 = Color3.new(1, 1, 1)
		b.BackgroundTransparency = 0.72
		b.ZIndex = 4
		Theme.corner(b)
		local rim = Theme.stroke(b, Color3.new(1, 1, 1), math.max(1, 0.7 * u), 0.05)
		local lit = Instance.new("UIGradient")
		lit.Rotation = 90
		lit.Color = ColorSequence.new(BUBBLE_RIM[1], BUBBLE_RIM[2])
		lit.Parent = rim
		table.insert(bubbles, b)
		table.insert(bubbleY, 60 + k * 6)
		table.insert(bubbleX, 25 + 10 * k)
	end

	-- the glass: a soft dome of light over its top (an ellipse 44 by 20 centred 27 down, white fading out) and a crisp
	-- glint along its rim at the top left, with a fainter one at the bottom right (a ring of light, hidden elsewhere
	-- by a gradient along a line from the top left)
	local gloss = Theme.frame(inner, "Gloss", UDim2.fromScale(0.44, 0.2))
	gloss.AnchorPoint = Vector2.new(0.5, 0.5)
	gloss.Position = UDim2.fromScale(0.5, 0.27)
	gloss.BackgroundColor3 = Color3.new(1, 1, 1)
	gloss.BackgroundTransparency = 0
	Theme.corner(gloss)
	Theme.vertical(gloss, { Color3.new(1, 1, 1), Color3.new(1, 1, 1) }, Theme.alpha(0.3, 0))
	local glint = disc("Glint", 32.6)
	glint.BackgroundTransparency = 1
	local glintStroke = Theme.stroke(glint, Color3.new(1, 1, 1), math.max(1, 1.3 * u), 0)
	local glintFade = Instance.new("UIGradient")
	glintFade.Rotation = 45
	glintFade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(0.3, 1),
		NumberSequenceKeypoint.new(0.84, 1),
		NumberSequenceKeypoint.new(1, 0.55),
	})
	glintFade.Parent = glintStroke
	-- the shadow the bezel casts round the water's edge (2 wide on r 35.5), deeper at the top
	local edge = disc("Edge", 34.5)
	edge.BackgroundTransparency = 1
	local edgeStroke = Theme.stroke(edge, Color3.new(0, 0, 0), 2 * u, 0)
	local edgeFade = Instance.new("UIGradient")
	edgeFade.Rotation = 90
	edgeFade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.3),
		NumberSequenceKeypoint.new(1, 0.75),
	})
	edgeFade.Parent = edgeStroke

	-- the letter (Gotham, 36% of the ring, lit, its shadow under it) and the share (11.5%, Nunito)
	letter = Theme.text(inner, "Letter", "S", size * 0.36 / Theme.FS, true, nil, 1.2, 1.5)
	letter.TextXAlignment = Enum.TextXAlignment.Center
	letter.TextYAlignment = Enum.TextYAlignment.Center
	letter.AnchorPoint = Vector2.new(0.5, 0.5)
	letter.Position = UDim2.fromScale(0.5, 0.46)
	letter.Size = UDim2.fromScale(1, 0.4)
	letter.ZIndex = 4
	pct = Theme.text(inner, "Percent", "0%", size * 0.115 / Theme.FS, false, Color3.fromRGB(233, 253, 255), 1)
	pct.FontFace = Theme.BODY_BLACK
	pct.TextXAlignment = Enum.TextXAlignment.Center
	pct.TextYAlignment = Enum.TextYAlignment.Top
	pct.Position = UDim2.fromScale(0, 0.69)
	pct.Size = UDim2.fromScale(1, 0.14)
	pct.ZIndex = 4

	-- a pointer coming over the ring sloshes it, and moving across it more with its speed (the mockup's enter and
	-- hoverMove)
	local lastX: number? = nil
	holder.MouseEnter:Connect(function(x: number)
		lastX = x
		slosh(1.5)
	end)
	holder.MouseMoved:Connect(function(x: number)
		if lastX then
			slosh(math.min(0.6, math.abs(x - lastX) * 0.05))
		end
		lastX = x
	end)
	holder.MouseLeave:Connect(function()
		lastX = nil
	end)
	Press.bind(holder, {
		scale = inner,
		tip = function()
			return string.format("%s, size %s", name(), SIZES[class] or "?")
		end,
		tap = function()
			slosh(4)
		end,
		-- no hold: its card (the size ladder) is gone for now, at the user's word, 2026-11-12
	})
	SizeRing.paint()
	return holder
end

-- The letter: the size the shark eats as. Written only when it changes (it's asked for at VALUE_HZ).
function SizeRing.paint()
	local text = SIZES[class] or "S"
	if letter and text ~= paintedLetter then
		paintedLetter = text
		letter.Text = text
	end
end

-- From the shark's attributes: growth (0 to 1, from its base size to the most it can grow), the class it eats as,
-- its base class and its species. Called at HUD rate.
function SizeRing.set(growth: number, eatClass: number, baseClass: number, speciesName: string, maxClass: number)
	species = speciesName
	-- the share of the way through the current class: each class up is TIER_STEP times bigger, and growth runs to
	-- MAX_SCALE, so each class is ln(TIER_STEP) / ln(MAX_SCALE) of growth
	local step = CLASS_SHARE
	local up = eatClass - baseClass
	local lower = up * step
	local upper = math.min(1, (up + 1) * step)
	local within = if upper > lower then math.clamp((growth - lower) / (upper - lower), 0, 1) else 1
	if growth < 0.0001 then
		within = 0
	end
	if eatClass > class and class > 0 then
		-- grew a class: the water fills, bursts and drains to the new level, and the ring pops
		slosh(6)
		grewAt = os.clock()
		Alerts.show(string.format("you grew to %s", SIZES[eatClass] or "?"), "gold", 3)
		shown = 1
	elseif within < level - EatConfig.RING_HIT and eatClass == class then
		hurtUntil = os.clock() + WAVE.HURT_TIME
		slosh(5)
	end
	class = eatClass
	level = within
	maxed = eatClass >= maxClass and growth >= 0.999
	SizeRing.paint()
end

function SizeRing.step(dt: number, steer: number, reduce: boolean)
	if not holder then
		return
	end
	local now = os.clock()
	-- The ring's pop is quick: every frame while it's on, and not at all while it isn't.
	local scale = 1
	if now - bounceAt < HudConfig.BOUNCE_TIME or now - grewAt < 0.5 then
		scale = (if reduce then 1 else bounceScale(now - bounceAt)) * grewScale(now - grewAt)
	end
	if scale ~= paintedPop then
		paintedPop = scale
		pop.Scale = scale
	end
	-- In a quiet HUD (the quality level's hudAmbient off: the two lowest levels) the water's own swell doesn't run: it
	-- moves only while something moves it (a slosh, a lean, its level), and comes to rest where it is. Reduce motion
	-- at the top two levels keeps the small running swell it always had (AMP_REDUCED): as first written it rested
	-- there too, a change to how those levels look (found by review, 2026-11-21).
	local quiet = not Quality.now.hudAmbient
	local restAmp = if reduce then WAVE.AMP_REDUCED else WAVE.AMP
	local lean = -steer * WAVE.TILT
	if quiet and math.abs(lean) < REST_LEAN then
		lean = 0
	end
	-- Each eases to where it's going. In a quiet HUD it lands there, so the water can come to rest and a settled one
	-- costs a comparison; where the swell runs it only ever nears it, as it always has (the same numbers, so the same
	-- picture, as before 2026-11-21).
	if shown ~= level then
		shown += (level - shown) * (1 - math.exp(-HudConfig.WATER_RATE * dt))
		if quiet and math.abs(level - shown) < REST_SHOWN then
			shown = level
		end
	end
	if amp ~= restAmp then
		amp += (restAmp - amp) * (1 - math.exp(-WAVE.AMP_RATE * dt))
		if quiet and math.abs(restAmp - amp) < REST_AMP then
			amp = restAmp
		end
	end
	if tilt ~= lean then
		tilt += (lean - tilt) * (1 - math.exp(-WAVE.TILT_RATE * dt))
		if quiet and math.abs(lean - tilt) < REST_AMP then
			tilt = lean
		end
	end
	colours = if now < hurtUntil then HURT elseif maxed then GOLD else BLUE

	-- the mockup's water: its mean line from 86 (empty) to 14 (full) in the ring's box, the back wave 1.6 above
	local y = 86 - (if maxed then 1 else shown) * 72
	local visible = shown > 0.06
	local percent = if maxed then -1 else math.floor(shown * 100 + 0.5)
	if not quiet or amp ~= restAmp or tilt ~= 0 then
		phase += dt * (2.2 + amp * 0.25)
		-- bubbles rise 6 to 14 units a second, wobbling, and start again low when they reach the surface
		for i in bubbles do
			bubbleY[i] -= dt * (6 + i * 1.6)
			if bubbleY[i] < y + 3 then
				bubbleY[i] = 84 + (i * 3) % 8
				bubbleX[i] = 26 + ((i * 37 + math.floor(now * 10)) % 48)
			end
		end
	elseif
		phase == paintedPhase
		and amp == paintedAmp
		and tilt == paintedTilt
		and math.abs(shown - paintedShown) < REST_LEVEL
		and percent == paintedPercent
		and colours == drawnColours
		and visible == paintedBubbles
	then
		-- at rest, and drawn as it is: nothing to paint until something moves it. Until 2026-11-21 it was painted 17 to
		-- 52 times a second for the session, each paint a write to every column, which had Roblox draw the whole HUD
		-- again (ui.md, A quiet HUD).
		return
	else
		-- At rest, but its level has moved with nothing sloshing it (hunger draining it): a bubble the surface has
		-- sunk past starts again low, as it does when it rises to it, or it would hang in the glass above the water
		-- until the next eat (found by review, 2026-11-21).
		for i in bubbles do
			if bubbleY[i] < y + 3 then
				bubbleY[i] = 84 + (i * 3) % 8
				bubbleX[i] = 26 + ((i * 37 + math.floor(now * 10)) % 48)
			end
		end
	end
	-- The water itself is drawn at most once every so many seconds (the quality level's hudEvery): it's a slow swell.
	if now - paintedAt < Quality.now.hudEvery then
		return
	end
	paintedAt = now
	paintedPhase, paintedAmp, paintedTilt, paintedShown = phase, amp, tilt, shown
	paintWater(math.floor(100 - y + 0.5))
	for i, f in front do
		local top = surface(frontX[i], y, amp, phase, tilt, 1) - CREST / 2
		f.Position = UDim2.fromScale((i - 1) / #front, (top - WELL_TOP) / WELL)
	end
	for i, b in back do
		local top = surface(backX[i], y - 1.6, amp * 0.8, phase + 1.9, tilt * 0.7, 0.6)
		b.Position = UDim2.fromScale((i - 1) / #back, (top - WELL_TOP) / WELL)
	end
	for i, b in bubbles do
		if visible then
			local x = bubbleX[i] + math.sin(phase * 1.3 + i) * 1.5
			b.Position = UDim2.fromScale((x - WELL_TOP) / WELL, (bubbleY[i] - WELL_TOP) / WELL)
		end
		if visible ~= paintedBubbles then
			b.Visible = visible
		end
	end
	paintedBubbles = visible
	-- its words are made only when the number changes
	if percent ~= paintedPercent then
		paintedPercent = percent
		paintedText = if maxed then "MAX" else string.format("%d%%", percent)
		pct.Text = paintedText
	end
end

return SizeRing
