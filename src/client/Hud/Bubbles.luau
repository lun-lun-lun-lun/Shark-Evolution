--!strict
-- Spec: wiki/systems/ui.md (Bubble buttons)
-- The HUD's bubble buttons (the user, 2026-11-14, of Settings and the Guide, Shop, Aquarium and Sell, cash and the
-- Backpack: "should be modelled after bubbles in a pretty close shape, with a unique looping flipbook for each"): each
-- is an air bubble played from its own loop in the bubble sheet (tools/hud_bubbles.py, BubbleSheet), round for the
-- round buttons and a capsule for the pills, which is stretched in its straight middle to the pill's width (a 9-slice)
-- so its round ends keep their shape. Their words and icons are over them as before. Each loop plays at its own rate
-- from its own place in it, so no two move together; with reduce motion or at the lowest quality level they stand
-- still, as the boost meter's sparks do.
--
-- The sheet went up on 2026-11-14 (BubbleSheet.ASSET). With that id empty the buttons are metal (`Bubbles.on` is
-- false); then, in Studio, Workspace's DevBubbleButtons, set before play, draws them from the copy
-- `tools/hud_bubbles.py local` puts in Studio's content folder.
--
-- Each of the two sheets here has a small one, the same loops at half its size, which the HUD draws from instead
-- where the small set is chosen (ui.md, Small sheets; Bubbles.setSmall).

local RunService = game:GetService("RunService")

local BubbleFills = require(script.Parent.BubbleFills)
local BubblePanels = require(script.Parent.BubblePanels)
local BubbleSheet = require(script.Parent.BubbleSheet)
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))
local Theme = require(script.Parent.Theme)

local Bubbles = {}

Bubbles.on = BubbleSheet.ASSET ~= ""
	or (RunService:IsStudio() and game:GetService("Workspace"):GetAttribute("DevBubbleButtons") == true)
-- The sheet the buttons' bubbles are drawn from and its loops: the sharp one's, or its small one's (Bubbles.setSmall).
local sheet = if BubbleSheet.ASSET ~= "" then BubbleSheet.ASSET else BubbleSheet.LOCAL
local loops = BubbleSheet.LOOPS
-- The glass's own sheet (tools/hud_bubble_panels.py), whose slots and panels warp all over (Bubbles.panel), uploaded on
-- 2026-11-14 (BubblePanels.ASSET). With that id empty the glass is the buttons' loops 9-sliced; then, in Studio,
-- Workspace's DevBubblePanels, set before play, draws it from the copy `tools/hud_bubble_panels.py local` puts in
-- Studio's content folder.
Bubbles.panelsOn = BubblePanels.ASSET ~= ""
	or (RunService:IsStudio() and game:GetService("Workspace"):GetAttribute("DevBubblePanels") == true)
local panelSheet = if BubblePanels.ASSET ~= "" then BubblePanels.ASSET else BubblePanels.LOCAL
local panelLoops = BubblePanels.LOOPS

-- The small sheets (ui.md, Small sheets; the user, 2026-11-21: "lemme turn on the smaller sheets on mobile as a
-- setting"). Roblox doesn't stream a HUD's images, so a device holds each sheet whole; each of these two has a copy at
-- half its size (its module's SMALL: the same loops, every size, corner and slice halved), a quarter of its pixels,
-- drawn into the same boxes, less sharp. A small sheet can be drawn once its id is there (SMALL.ASSET, empty until it's
-- uploaded); until then, in Studio, Workspace's DevSmallSheets, set before play, draws it from the copy its tool's
-- `small local` puts in Studio's content folder. Each sheet goes its own way: one whose small sheet can't be drawn
-- stays sharp. The slot's silhouettes (BubbleFills, 272 px) have no small sheet.
local devSmall = RunService:IsStudio() and game:GetService("Workspace"):GetAttribute("DevSmallSheets") == true
local smallButtons, smallPanels = false, false -- which of the two are drawn from their small sheet

-- Whether either of the bubbles' sheets has a small one that can be drawn here.
function Bubbles.hasSmall(): boolean
	return (Bubbles.on and (BubbleSheet.SMALL.ASSET ~= "" or devSmall))
		or (Bubbles.panelsOn and (BubblePanels.SMALL.ASSET ~= "" or devSmall))
end

-- Draws bubbles from the small sheets (`small`, each where it can be drawn) or the sharp ones: every bubble made from
-- now on. One already made keeps the sheet it was made from, with its own loop, so Hud builds the HUD again when this
-- says what's drawn from changed. Nothing of a sheet that isn't chosen is asked for.
function Bubbles.setSmall(small: boolean): boolean
	local buttons = small and Bubbles.on and (BubbleSheet.SMALL.ASSET ~= "" or devSmall)
	local panels = small and Bubbles.panelsOn and (BubblePanels.SMALL.ASSET ~= "" or devSmall)
	if buttons == smallButtons and panels == smallPanels then
		return false
	end
	smallButtons, smallPanels = buttons, panels
	if buttons then
		local set = BubbleSheet.SMALL
		sheet = if set.ASSET ~= "" then set.ASSET else set.LOCAL
		loops = set.LOOPS
	else
		sheet = if BubbleSheet.ASSET ~= "" then BubbleSheet.ASSET else BubbleSheet.LOCAL
		loops = BubbleSheet.LOOPS
	end
	if panels then
		local set = BubblePanels.SMALL
		panelSheet = if set.ASSET ~= "" then set.ASSET else set.LOCAL
		panelLoops = set.LOOPS
	else
		panelSheet = if BubblePanels.ASSET ~= "" then BubblePanels.ASSET else BubblePanels.LOCAL
		panelLoops = BubblePanels.LOOPS
	end
	return true
end

-- The slot's silhouettes (tools/hud_bubble_panels.py fills), the cooldown's shade (Bubbles.fill), uploaded on 2026-11-14
-- (BubbleFills.ASSET). With that id empty the cooldown is a dark rounded box; then, in Studio, Workspace's
-- DevBubbleFills, set before play, draws them from the copy `tools/hud_bubble_panels.py fills local` puts in Studio's
-- content folder.
Bubbles.fillsOn = BubbleFills.ASSET ~= ""
	or (RunService:IsStudio() and game:GetService("Workspace"):GetAttribute("DevBubbleFills") == true)
local fillSheet = if BubbleFills.ASSET ~= "" then BubbleFills.ASSET else BubbleFills.LOCAL

type Steps = { size: Vector2, fps: number, frames: { Vector2 } }
-- A bubble that plays: where in its loop it started (so what follows it, a slot's cooldown shade, keeps in step), the
-- frame it shows, and its place among the ones stepped (0 while it rests: Bubbles.rest).
type Live = { label: ImageLabel, loop: Steps, start: number, shown: number, at: number }
-- The bubbles stepped each frame, and every bubble there is by its image. One leaves both when its image is destroyed
-- (a window's cells as it closes or refills, the whole HUD built again), so nothing is walked to find the dead.
local live: { Live } = {}
local entries: { [ImageLabel]: Live } = {}
local alive = 0 -- how many there are, playing or resting
local clock = 0

-- The frame of its loop a bubble shows now.
local function frameOf(l: Live): number
	return (l.start + math.floor(clock * l.loop.fps)) % #l.loop.frames + 1
end

local function sleep(l: Live)
	local at = l.at
	if at == 0 then
		return
	end
	local last = live[#live]
	live[at] = last
	last.at = at
	live[#live] = nil
	l.at = 0
end

local function wake(l: Live)
	if l.at ~= 0 then
		return
	end
	table.insert(live, l)
	l.at = #live
	-- back in step at once, not at its loop's next frame
	local k = frameOf(l)
	if k ~= l.shown then
		l.shown = k
		l.label.ImageRectOffset = l.loop.frames[k]
	end
end

local function makeFrom(parent: Instance, name: string, loop: Steps, image: string, from: number?): ImageLabel
	local b = Instance.new("ImageLabel")
	b.Name = name
	b.BackgroundTransparency = 1
	b.Image = image
	b.ImageRectSize = loop.size
	-- each starts at its own place in its loop (by how many bubbles there are as it's made), or (`from`) at another's,
	-- to keep in step with it
	local start = if from then from else (alive * 7 + 3) % #loop.frames
	alive += 1
	local l: Live = { label = b, loop = loop, start = start, shown = 0, at = 0 }
	l.shown = frameOf(l)
	b.ImageRectOffset = loop.frames[l.shown]
	b.Parent = parent
	entries[b] = l
	table.insert(live, l)
	l.at = #live
	b.Destroying:Once(function()
		sleep(l)
		entries[b] = nil
		alive -= 1
	end)
	return b
end

local function make(parent: Instance, name: string, key: string): ImageLabel
	local loop = loops[key]
	assert(loop, "no bubble loop named " .. key)
	return makeFrom(parent, name, loop, sheet)
end

-- A round button's bubble, filling `holder` (the button's circle, which keeps its size, its press and what's on it).
function Bubbles.round(holder: GuiObject, key: string): ImageLabel
	local b = make(holder, "Bubble", key)
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Position = UDim2.fromScale(0.5, 0.5)
	-- a little bigger than the circle: the bubble's navy line sits just inside its frame
	b.Size = UDim2.new(1, 4, 1, 4)
	b.ZIndex = 1
	return b
end

-- A pill that is a bubble: the bubble is the pill's own image, so what a list layout lines up in it is only what's on
-- it. Its round ends are the slice's corners, above and below a middle row 2 px tall, so they keep their shape at any
-- width and height (SliceScale follows its height). A slice with no corners, its middle the frame's whole height, is
-- cut off in a pill shorter than the frame, not squashed into it (Studio and rur alike, 2026-11-14).
function Bubbles.pill(parent: Instance, name: string, key: string, size: UDim2): ImageLabel
	local b = make(parent, name, key)
	-- the loop of the sheet in use: its frame's size, and with it the slice and its scale, follow the sheet, so the
	-- pill is as big on the screen from the small sheet as from the sharp one
	local loop = loops[key]
	local half = loop.size.Y / 2
	b.Size = size
	b.ScaleType = Enum.ScaleType.Slice
	b.SliceCenter = loop.slice or Rect.new(half, half - 1, loop.size.X - half, half + 1)
	local function fit()
		b.SliceScale = math.max(0.01, b.Size.Y.Offset / loop.size.Y)
	end
	b:GetPropertyChangedSignal("Size"):Connect(fit)
	fit()
	return b
end

-- The HUD's glass as bubbles (ui.md, Bubble glass; the user, 2026-11-14: "Make anythign currently semitransparent into
-- a bubble background like before. I think each of the different ones should have different slight tints, so maybe
-- item slots can be one slight tint colour, leaderboard another"): a bubble 9-sliced round a slot or a panel from one
-- of the bubble buttons' own loops, its corners the loop's round ends and its edges and middle stretched, tinted a
-- little by its kind (`tint`, the image's colour), over the water in it (`water`, `fill` see-through), so its words
-- read over the world, in place of the glass's fill, outline, light line, rim and sheen. A kind's `corner` is its
-- corners' radius in the HUD's units; nothing new was uploaded for it.
export type Kind = { loop: string, tint: Color3, water: Color3, fill: number, corner: number }
local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end
Bubbles.KINDS = {
	-- item slots, the hotbar's and the backpack's: aqua
	slot = { loop = "settings", tint = rgb(212, 244, 255), water = rgb(24, 104, 146), fill = 0.8, corner = 16 },
	-- the player board: lavender
	board = { loop = "guide", tint = rgb(234, 224, 255), water = rgb(52, 40, 120), fill = 0.66, corner = 18 },
	-- the quest list: mint
	quests = { loop = "cash", tint = rgb(220, 255, 234), water = rgb(18, 92, 70), fill = 0.66, corner = 18 },
	-- a card and the confirm, over the HUD itself, so with more water in them: gold
	card = { loop = "sell", tint = rgb(255, 240, 204), water = rgb(10, 48, 88), fill = 0.28, corner = 18 },
} :: { [string]: Kind }

export type Panel = {
	frame: GuiObject,
	bubble: ImageLabel,
	-- the water in it, where it's a button's loop sliced: the glass's own bubbles are clear and have none
	water: Frame?,
	waterCorner: UICorner?,
	kind: Kind,
	half: number, -- the loop's frame's half height: a corner of `corner` is a slice scale of corner / half
	own: BubblePanels.Loop?, -- its own loop on the glass's sheet, where that is
	clips: boolean, -- its frame clips what's in it (the player board), so the bubble stays inside its box
}

-- Sets a panel's corners' radius (the player board's grows as it opens).
function Bubbles.setCorner(p: Panel, corner: number)
	local own = p.own
	if own then
		if not own.slice then
			return -- a slot's square is stretched over it, its sizes set as it's made
		end
		-- a slice scale that makes the outline's corners `corner` round; the bubble reaches out past its box so its
		-- outline at rest lies a pixel inside it (not where its box clips)
		local k = math.max(0.01, corner / own.radius)
		p.bubble.SliceScale = k
		local out = if p.clips then 0 else math.max(0, own.margin * k - 1)
		p.bubble.Size = UDim2.new(1, 2 * out, 1, 2 * out)
		p.bubble.Position = UDim2.fromOffset(-out, -out)
		return
	end
	local k = math.max(0.01, corner / p.half)
	p.bubble.SliceScale = k
	-- the water lies inside the bubble's navy line
	local water, waterCorner = p.water, p.waterCorner
	if water and waterCorner then
		local inset = math.ceil(p.half * BubbleSheet.MARGIN * k) + 1
		water.Size = UDim2.new(1, -2 * inset, 1, -2 * inset)
		water.Position = UDim2.fromOffset(inset, inset)
		waterCorner.CornerRadius = UDim.new(0, math.max(0, corner - inset))
	end
end

-- How much of it shows, 0 to 1 (the player board fades in as it opens; an empty slot is fainter).
function Bubbles.fade(p: Panel, shown: number)
	p.bubble.ImageTransparency = 1 - shown
	local water = p.water
	if water then
		water.BackgroundTransparency = 1 - shown * (1 - p.kind.fill)
	end
end

-- Whether glass of this kind is a bubble here. Where it is, none of the glass itself is built: its fill, outline,
-- light line, rim and sheen would all be hidden under the bubble, 14 instances a panel and 20 a hotbar slot that were
-- made and never drawn until 2026-11-21 (Bubbles.slot and Bubbles.tablet build one or the other).
function Bubbles.glass(kindName: string): boolean
	return Bubbles.on or (Bubbles.panelsOn and panelLoops[kindName] ~= nil)
end

-- Makes a bare frame (no fill, outline or decorations of its own) a bubble of `kind`: the bubble, behind what's put in
-- the frame after, and under it the water where the bubble is one of the buttons' loops sliced. Nil while the sheets
-- aren't there (`Bubbles.glass`): the caller builds glass.
function Bubbles.panel(f: GuiObject, kindName: string): Panel?
	local own = if Bubbles.panelsOn then panelLoops[kindName] else nil
	if not (own or Bubbles.on) then
		return nil
	end
	local kind = Bubbles.KINDS[kindName]
	local loop = loops[kind.loop]
	local half = loop.size.Y / 2
	local water: Frame? = nil
	local waterCorner: UICorner? = nil
	local b: ImageLabel
	if own then
		-- its own loop, its colours painted in, and clear, as the buttons are: water inside it, kept clear of the warping
		-- rim, showed as a grey box (the user, 2026-11-14: "remove that grey background rectangle i can just about see
		-- there in the bubble"), so none is made
		b = makeFrom(f, "Bubble", own, panelSheet)
		if own.slice then
			-- a panel: its round corners the slice's corners, its sides (which bow and ripple) stretched along it
			b.ScaleType = Enum.ScaleType.Slice
			b.SliceCenter = own.slice
		else
			-- a slot: the square drawn whole, so all of it warps, stretched over the slot a little bigger than it, so
			-- its outline at rest lies a fiftieth of the slot inside the slot's edge
			local m = own.margin / own.size.X
			local grow = (m - 0.02) / (1 - 2 * m)
			b.AnchorPoint = Vector2.new(0.5, 0.5)
			b.Position = UDim2.fromScale(0.5, 0.5)
			b.Size = UDim2.fromScale(1 + 2 * grow, 1 + 2 * grow)
		end
	else
		local pool = Instance.new("Frame")
		pool.Name = "Water"
		pool.BorderSizePixel = 0
		pool.BackgroundColor3 = kind.water
		pool.BackgroundTransparency = kind.fill
		pool.ZIndex = 0
		local corner = Instance.new("UICorner")
		corner.Parent = pool
		pool.Parent = f
		water, waterCorner = pool, corner
		b = make(f, "Bubble", kind.loop)
		b.Size = UDim2.fromScale(1, 1)
		b.ScaleType = Enum.ScaleType.Slice
		-- the loop's round ends are the corners, its straight middle (none on a round one) and a middle row 2 px tall
		-- the edges: with no corners Roblox cuts a frame off instead of squashing it (Bubbles.pill)
		b.SliceCenter = Rect.new(half - 1, half - 1, loop.size.X - half + 1, half + 1)
		b.ImageColor3 = kind.tint
	end
	b.ZIndex = 1
	local p: Panel = {
		frame = f,
		bubble = b,
		water = water,
		waterCorner = waterCorner,
		kind = kind,
		half = half,
		own = own,
		clips = f.ClipsDescendants,
	}
	Bubbles.setCorner(p, kind.corner)
	return p
end

-- An item slot `size` across, the hotbar's or a backpack cell's: a bubble on a bare frame where the sheets are, with
-- (`edge`) the light line a backpack cell wears in its rarity's colour; else Theme.slot's glass, and no panel.
function Bubbles.slot(parent: Instance, name: string, size: number, radius: number?, edge: boolean?): (Frame, Panel?)
	if not Bubbles.glass("slot") then
		return Theme.slot(parent, name, size, radius), nil
	end
	local f = Theme.frame(parent, name, UDim2.fromOffset(size, size))
	if edge then
		-- what's drawn round the inside of the slot follows the bubble's rounder corners
		Theme.lightEdge(f, Bubbles.KINDS.slot.corner)
	end
	return f, Bubbles.panel(f, "slot")
end

-- A panel of `kind` (the quest list, the player board, a card, the confirm): a bubble on a bare frame where the sheets
-- are, else Theme.tablet's glass (`radius`, `solid`) and no panel. `clips`: the frame cuts off what's in it.
function Bubbles.tablet(
	parent: Instance,
	name: string,
	size: UDim2,
	kindName: string,
	radius: number?,
	solid: boolean?,
	clips: boolean?
): (Frame, Panel?)
	local f = if Bubbles.glass(kindName)
		then Theme.frame(parent, name, size)
		else Theme.tablet(parent, name, size, nil, radius, solid)
	f.ClipsDescendants = clips == true
	return f, Bubbles.panel(f, kindName)
end

-- A slot's cooldown shade shaped as its bubble (the user, 2026-11-14: "also make the cooldowns match the bubble too"):
-- the slot loop's silhouette, frame for frame with the slot's own bubble (the same start in a loop as long, at the same
-- rate), as big as the slot's bubble and centred on the slot, in `parent`, which cuts it off at the cooldown's level.
-- `size` is the slot's side in the HUD's units. Nil while the silhouettes aren't there, or the slot isn't a bubble of
-- the glass's own sheet. It's made resting: nothing shows of it until its slot cools (Bubbles.rest).
function Bubbles.fill(p: Panel, parent: Instance, size: number): ImageLabel?
	local own = p.own
	if not (Bubbles.fillsOn and own and not own.slice) then
		return nil
	end
	local m = BubbleFills.margin
	local grow = (m - 0.02) / (1 - 2 * m)
	local slot = entries[p.bubble]
	local f = makeFrom(parent, "Shade", BubbleFills, fillSheet, if slot then slot.start else nil)
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromOffset(size / 2, size / 2)
	f.Size = UDim2.fromOffset(size * (1 + 2 * grow), size * (1 + 2 * grow))
	Bubbles.rest(f, true)
	return f
end

-- A bubble that isn't showing rests: its loop isn't stepped (a slot's cooldown shade between cooldowns, which until
-- 2026-11-21 stepped unseen, a write a frame each). Woken, it shows its loop's frame of the moment at once.
function Bubbles.rest(image: ImageLabel, resting: boolean)
	local l = entries[image]
	if not l then
		return
	end
	if resting then
		sleep(l)
	else
		wake(l)
	end
end

-- How many bubbles there are and how many are stepped, for tests.
function Bubbles.count(): (number, number)
	return alive, #live
end

-- Steps every bubble's loop; the HUD's frame handler calls it. Nothing is made here. While nothing animates (reduce
-- motion, or the lowest quality level) it returns at once: every bubble keeps the frame it shows. The level is the
-- pace, the one the frame rate picked: a loop holds no memory, so memory's line never stops one (until 2026-11-23 it
-- did, on every phone that reads its memory).
function Bubbles.step(dt: number)
	if Theme.reduce or Quality.now.pace < 1 then
		return
	end
	clock += dt
	for _, l in live do
		local k = (l.start + math.floor(clock * l.loop.fps)) % #l.loop.frames + 1
		if k ~= l.shown then
			l.shown = k
			l.label.ImageRectOffset = l.loop.frames[k]
		end
	end
end

return Bubbles
