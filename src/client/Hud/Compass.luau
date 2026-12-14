--!strict
-- Spec: wiki/systems/ui.md (HUD layout, The menu buttons)
-- The depth and the biome under the top centre's buttons. Until 2026-11-12 this was the compass at the top centre,
-- a strip of headings with the landmarks and the tracked quest or player marked on it, and the depth under it; at the
-- user's word the Aquarium button took its place ("have an aquarium button replace the navigator thing"). What's
-- tracked is still kept (Compass.track, trackedName), so a quest or player card says whether it is, but nothing on
-- the screen shows where it is.

local Theme = require(script.Parent.Theme)

local Compass = {}

local holder: Frame
local pill: Frame
local depthNumber: TextLabel
local depthUnit: TextLabel
local biomeName: TextLabel
local trackedName: string? = nil
-- What the line says now, so the dozen looks a second (Hud, VALUE_HZ) write, and make its words, only when the whole
-- metres or the biome change: the metres (-1: above the sea; -2: nothing yet) and the biome's name.
local shownMetres = -2
local shownBiome: string? = nil

-- Built again with the HUD. The depth (the mockup's .depthpill: the metres in 14 px black Nunito, "m" and the biome
-- in 11 px), outlined over the sea with no chip behind it (the user, 2026-11-08); the mockup's dot between them is
-- gone, as every middle dot is, at the user's word, 2026-11-07. Hud places the holder, its top middle under the
-- buttons' middle.
function Compass.build(parent: Instance): Frame
	holder = Theme.frame(parent, "Compass", UDim2.fromOffset(0, Theme.fs(14) + 7))
	holder.AnchorPoint = Vector2.new(0.5, 0)
	pill = Theme.frame(holder, "Depth", UDim2.fromOffset(0, Theme.fs(14) + 7), UDim2.fromScale(0.5, 0))
	pill.AnchorPoint = Vector2.new(0.5, 0)
	pill.AutomaticSize = Enum.AutomaticSize.X
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 10)
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = pill
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.Padding = UDim.new(0, 4)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = pill
	depthNumber = Theme.text(pill, "Metres", "0", 14, false, nil, 2)
	depthNumber.FontFace = Theme.BODY_BLACK
	depthNumber.AutomaticSize = Enum.AutomaticSize.X
	depthNumber.Size = UDim2.fromOffset(0, Theme.fs(14) + 2)
	local unit = Theme.text(pill, "Unit", "m", 9, false, Theme.C.inkDim, 1.5)
	unit.AutomaticSize = Enum.AutomaticSize.X
	unit.Size = UDim2.fromOffset(0, Theme.fs(11))
	unit.LayoutOrder = 1
	depthUnit = unit
	shownMetres, shownBiome = -2, nil
	biomeName = Theme.text(pill, "Biome", "", 11, false, Theme.C.inkDim, 1.5)
	biomeName.FontFace = Theme.BODY_BLACK
	biomeName.AutomaticSize = Enum.AutomaticSize.X
	biomeName.Size = UDim2.fromOffset(0, Theme.fs(11) + 2)
	biomeName.LayoutOrder = 3
	local gap = Instance.new("UIPadding")
	gap.PaddingLeft = UDim.new(0, 3)
	gap.Parent = biomeName
	return holder
end

-- Keep something as tracked, or nothing. Nothing on the screen shows it (see the top of the file).
function Compass.track(name: string?, where: (() -> Vector3?)?)
	trackedName = if name and where then name else nil
end

-- The name of what's tracked, if anything.
function Compass.trackedName(): string?
	return trackedName
end

function Compass.setDepth(metres: number, biome: string)
	if not depthNumber then
		return
	end
	local whole = if metres < 0 then -1 else math.floor(metres + 0.5)
	if whole ~= shownMetres then
		shownMetres = whole
		depthNumber.Text = if whole < 0 then "above" else tostring(whole)
		depthUnit.Visible = whole >= 0
	end
	if biome ~= shownBiome then
		shownBiome = biome
		biomeName.Text = biome
		biomeName.Visible = biome ~= ""
	end
end

return Compass
