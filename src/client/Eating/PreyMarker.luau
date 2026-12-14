--!strict
-- Spec: wiki/systems/ui.md (The prey marker)
-- Four small corner brackets round the nearest thing your shark can eat whole (the UI's target lock), and an arrow at
-- the screen's edge pointing the way to it while it's out of view (the user's list, 2026-11-13: "Minimal indicator for
-- nearest whole eatable entity"). Brackets, not a ring: the swim effects' bubbles are white rings.
-- Whole is Growth.isWhole at your size now: sucked in or bitten and swallowed, never a fight, a nick or a vehicle.
--
-- It picks once every Quality's markerEvery seconds, from the schools SchoolView gathered this frame, only fish that
-- are drawn (their last evaluated positions: it never evaluates a school itself) and alive and not claimed, within
-- MARKER.RANGE of your mouth; a new one takes over only once it's nearer by MARKER.SWITCH. Between picks it follows
-- its fish every frame, after the camera's moved, so it never trails the view. It's drawn under the HUD (its own
-- ScreenGui, a lower DisplayOrder), the arrow kept inside the open water between the HUD's parts. Cosmetic only:
-- nothing that decides the game reads it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Probe = require(Shared:WaitForChild("Perf"):WaitForChild("Probe"))
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local Growth = require(Shared:WaitForChild("Eating"):WaitForChild("Growth"))
local Client = script.Parent.Parent
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local SchoolView = require(Client:WaitForChild("Fish"):WaitForChild("SchoolView"))
local FishLooks = require(Client:WaitForChild("Fish"):WaitForChild("FishLooks"))
local HudConfig = require(Client:WaitForChild("Hud"):WaitForChild("HudConfig"))
local Quality = require(Client:WaitForChild("Quality"))
local PreyPick = require(script.Parent:WaitForChild("PreyPick"))

local M = HudConfig.MARKER

local PreyMarker = {}

-- The open water between the HUD's parts, its corner and size in AbsolutePosition pixels (Hud.area; init.client.luau
-- sets it): the arrow stays inside it. Nil: the whole screen.
PreyMarker.area = nil :: (() -> (Vector2, Vector2))?
-- True while the marker should stand down (a fight in your jaws: Eating.busy; init.client.luau sets it).
PreyMarker.busy = nil :: (() -> boolean)?

local player = Players.LocalPlayer
local studio = RunService:IsStudio()

local gui: ScreenGui
local lock: Frame
local lockScale: UIScale
local arrow: Frame

-- What it points at: a school and a fish in it.
local heldSchool: CalmSchool.School? = nil
local heldIndex = 0
local pickedAt = -math.huge
local poppedAt = -math.huge
-- The arrow's box, the HUD's open water inset: asked for (Hud.area) only while the arrow shows, once a pick at the most.
local low, high = Vector2.zero, Vector2.zero
local boxStale = true
local shown = "none" -- what's drawn: "lock", "edge" or "none", for the Studio attribute
-- What's on the instances now, so a frame that changes nothing writes nothing: whether the brackets and the arrow show,
-- the brackets' box's side in whole pixels (PreyPick.whole), and its pop's scale.
local lockShown, arrowShown = false, false
local lockSide: number? = nil
local lockPop = 1
-- The ScreenGui's corner and size on the screen, read back from the engine at each pick, not each frame: they change
-- only with the screen.
local guiOrigin, guiSize = Vector2.zero, Vector2.zero

-- Each species' eat mode at your size, worked out once a size.
local modes: { [string]: string } = {}
local modeLength, modeVolume, modeClass = -1, -1, -1

local function number(model: Instance, name: string, default: number): number
	local value = model:GetAttribute(name)
	return if type(value) == "number" then value else default
end

local function modeFor(species: string, preyLength: number, length: number, volume: number, class: number): string
	if length ~= modeLength or volume ~= modeVolume or class ~= modeClass then
		modeLength, modeVolume, modeClass = length, volume, class
		table.clear(modes)
	end
	local known = modes[species]
	if known then
		return known
	end
	local prey = EatConfig.PREY[species]
	local mode: string = "ignore"
	if prey then
		mode = Growth.eatMode(length, volume, class, preyLength, prey)
	end
	modes[species] = mode
	return mode
end

-- Whether fish i of a school is still something to point at: alive, not claimed, its positions still kept.
local function still(school: CalmSchool.School, i: number): Vector3?
	if not CalmSchool.alive(school, i) or FishLooks.isHidden(school, i) then
		return nil
	end
	-- in view, only while it's being drawn (its positions fresh); out of view, where the last pick worked it out
	local pos = if SchoolView.visible(school) then SchoolView.fresh(school) else SchoolView.cached(school)
	return pos and pos[i]
end

-- The nearest fish your shark could eat whole within `range` studs of `mouth`, from the schools gathered this frame.
local function nearest(mouth: Vector3, range: number, length: number, volume: number, class: number)
	local bestSchool: CalmSchool.School? = nil
	local bestIndex, bestDistance = 0, range
	local near, count = SchoolView.near()
	for k = 1, count do
		local school = near[k]
		local record = school.record
		local bound = math.max(record.radiusX, record.radiusZ) + record.rise + school.spread + school.wander
		if (record.center - mouth).Magnitude - bound > bestDistance then
			continue
		end
		if not Growth.isWhole(modeFor(record.species, school.species.length, length, volume, class)) then
			continue
		end
		local pos = SchoolView.fresh(school)
		if not pos then
			-- Nothing is working it out, so it isn't being drawn. In view, there's nothing on screen to point at.
			-- Out of view (behind the camera) the arrow still has to point the way to it, so it's worked out
			-- here, at each pick: where it was when it was last drawn, or when the last pick found it, is not
			-- where it is. Until 2026-11-21 the world sounds' scan happened to work small shoals out, once; it no
			-- longer works any school out (found by review, as was the staleness of the first fix for it).
			if SchoolView.visible(school) then
				continue
			end
			pos = SchoolView.fish(school, false)
		end
		if not pos then
			continue
		end
		local places: { Vector3 } = pos
		for i = 1, school.count do
			if not CalmSchool.alive(school, i) or FishLooks.isHidden(school, i) then
				continue
			end
			local distance = (places[i] - mouth).Magnitude
			if distance < bestDistance then
				bestSchool, bestIndex, bestDistance = school, i, distance
			end
		end
	end
	return bestSchool, bestIndex, bestDistance
end

local function say(what: string)
	if shown == what then
		return
	end
	shown = what
	if studio then
		player:SetAttribute(
			"DevPreyMarker",
			if heldSchool and what ~= "none"
				then string.format("%s %d %s", heldSchool.record.species, heldIndex, what)
				else "none"
		)
	end
end

local function showLock(on: boolean)
	if on ~= lockShown then
		lockShown = on
		lock.Visible = on
	end
end

local function showArrow(on: boolean)
	if on ~= arrowShown then
		arrowShown = on
		arrow.Visible = on
	end
end

local function hide()
	showLock(false)
	showArrow(false)
	say("none")
end

-- The arrow's box: the HUD's open water, inset.
local function findBox()
	local area = PreyMarker.area
	if area then
		local corner, size = area()
		low, high = corner + Vector2.one * M.EDGE_INSET, corner + size - Vector2.one * M.EDGE_INSET
	else
		low, high = guiOrigin + Vector2.one * M.EDGE_INSET, guiOrigin + guiSize - Vector2.one * M.EDGE_INSET
	end
	if high.X < low.X or high.Y < low.Y then
		local middle = (low + high) / 2
		low, high = middle, middle
	end
end

local function pick(now: number, mouth: Vector3, length: number, volume: number, class: number)
	pickedAt = now
	guiOrigin, guiSize = gui.AbsolutePosition, gui.AbsoluteSize
	local range = math.clamp(M.RANGE_LENGTHS * length, M.RANGE_LEAST, M.RANGE_MOST)
	local school, index, distance = nearest(mouth, range, length, volume, class)
	-- the one held: still there, still eaten whole, and how far now
	local held: number? = nil
	if heldSchool then
		if not SchoolView.visible(heldSchool) then
			SchoolView.fish(heldSchool, false) -- out of view nothing else works it out: where it is at this pick
		end
		local at = still(heldSchool, heldIndex)
		local whole =
			Growth.isWhole(modeFor(heldSchool.record.species, heldSchool.species.length, length, volume, class))
		if at and whole and (at - mouth).Magnitude <= range then
			held = (at - mouth).Magnitude
		end
	end
	if school and (school ~= heldSchool or index ~= heldIndex) and PreyPick.takes(held, distance, M.SWITCH) then
		heldSchool, heldIndex = school, index
		poppedAt = now
		shown = "" -- say it afresh
	elseif not held then
		heldSchool, heldIndex = nil, 0
	end
	-- the arrow's box is found again the next time the arrow shows (until 2026-11-21 every pick asked the HUD for its
	-- open water, ten boxes read back from the engine, whether there was an arrow to place or not)
	boxStale = true
end

local function update()
	local root = SharkController.root
	local model = root and root.Parent
	local camera = workspace.CurrentCamera
	if not root or not model or not camera or (PreyMarker.busy and PreyMarker.busy()) then
		heldSchool = nil
		hide()
		return
	end
	-- this frame's schools, whoever asks first (FishLooks, before the camera in Studio; not in every engine): what it
	-- follows is read from them
	SchoolView.refresh()
	local now = os.clock()
	if now - pickedAt >= Quality.now.markerEvery then
		-- your shark's size and where its mouth is are asked for only as it picks, not every frame between
		local length = number(model, "Length", 7.9)
		local mouth = Growth.mouth(root.CFrame, length)
		pick(now, mouth, length, number(model, "Volume", 11.5), number(model, "EatClass", 1))
	end
	local school = heldSchool
	local at = school and still(school, heldIndex)
	if not school or not at then
		hide()
		return
	end
	local origin, size = guiOrigin, guiSize
	local projected = camera:WorldToScreenPoint(at)
	local point = Vector2.new(projected.X, projected.Y)
	if PreyPick.onScreen(point - origin, projected.Z, size, M.SCREEN_MARGIN) then
		local radius = school.bodyRadius * school.scale[heldIndex]
		local across = PreyPick.ring(
			radius,
			projected.Z,
			camera.FieldOfView,
			camera.ViewportSize.Y,
			M.RING_PAD,
			M.RING_LEAST,
			M.RING_MOST
		)
		lock.Position = UDim2.fromOffset(point.X - origin.X, point.Y - origin.Y)
		-- its side in whole pixels, written only when that changes: its eight bars are laid out again each time it is
		local side = PreyPick.whole(across, lockSide, M.RING_SLACK)
		if side ~= lockSide then
			lockSide = side
			lock.Size = UDim2.fromOffset(side, side)
		end
		local t = math.clamp((now - poppedAt) / M.POP_TIME, 0, 1)
		local pop = 1 + M.POP_GROW * (1 - t) * (1 - t)
		if pop ~= lockPop then
			lockPop = pop
			lockScale.Scale = pop
		end
		showLock(true)
		showArrow(false)
		say("lock")
	else
		if boxStale then
			boxStale = false
			findBox()
		end
		local way = PreyPick.way(camera.CFrame:PointToObjectSpace(at))
		local edge = PreyPick.edge(way, (low + high) / 2, low, high)
		arrow.Position = UDim2.fromOffset(edge.X - origin.X, edge.Y - origin.Y)
		arrow.Rotation = math.deg(math.atan2(way.Y, way.X))
		showArrow(true)
		showLock(false)
		say("edge")
	end
end

-- A bar of the marker's colour with a thin dark edge, so it reads on bright water and dark.
local function stroked(frame: Frame)
	frame.BackgroundColor3 = M.COLOUR
	frame.BackgroundTransparency = M.TRANSPARENCY
	frame.BorderSizePixel = 0
	local stroke = Instance.new("UIStroke")
	stroke.Color = M.SHADE
	stroke.Thickness = M.SHADE_THICK
	stroke.Transparency = M.SHADE_TRANSPARENCY
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Parent = frame
end

-- One corner bracket of the lock, at the corner (x, y) of its box (0 or 1 each): two bars meeting there, each
-- CORNER of the box long, so the brackets grow and shrink with it.
local function bracket(parent: Instance, x: number, y: number)
	for _, across in { true, false } do
		local frame = Instance.new("Frame")
		frame.Name = string.format("Corner%d%d%s", x, y, if across then "Across" else "Down")
		frame.AnchorPoint = Vector2.new(x, y)
		frame.Position = UDim2.fromScale(x, y)
		frame.Size = if across then UDim2.new(M.CORNER, 0, 0, M.RING_THICK) else UDim2.new(0, M.RING_THICK, M.CORNER, 0)
		stroked(frame)
		frame.Parent = parent
	end
end

-- One bar of the arrow's chevron, which points right (the arrow's Rotation turns it).
local function bar(parent: Instance, name: string, y: number, rotation: number)
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.new(0.5, 0, 0.5, y)
	frame.Size = UDim2.fromOffset(M.ARROW_BAR, M.ARROW_THICK)
	frame.Rotation = rotation
	stroked(frame)
	frame.Parent = parent
	return frame
end

function PreyMarker.start()
	gui = Instance.new("ScreenGui")
	gui.Name = "PreyMarker"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = -1 -- under the HUD: its windows and their dimmed screen go over it
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

	lock = Instance.new("Frame")
	lock.Name = "Lock"
	lock.AnchorPoint = Vector2.new(0.5, 0.5)
	lock.BackgroundTransparency = 1
	lock.Visible = false
	lockScale = Instance.new("UIScale")
	lockScale.Parent = lock
	for _, x in { 0, 1 } do
		for _, y in { 0, 1 } do
			bracket(lock, x, y)
		end
	end
	lock.Parent = gui

	arrow = Instance.new("Frame")
	arrow.Name = "Arrow"
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.Size = UDim2.fromOffset(M.ARROW_BAR + 4, M.ARROW_BAR + 4)
	arrow.BackgroundTransparency = 1
	arrow.Visible = false
	-- two bars meeting at a point on the right: ">"
	local reach = M.ARROW_BAR / 2 * math.sin(math.rad(M.ARROW_ANGLE))
	bar(arrow, "Upper", -reach, M.ARROW_ANGLE)
	bar(arrow, "Lower", reach, -M.ARROW_ANGLE)
	arrow.Parent = gui

	gui.Parent = player:WaitForChild("PlayerGui")
	-- after the camera has moved this frame, so the brackets sit on their fish however fast the view turns
	Probe.bind("PreyMarker", Enum.RenderPriority.Camera.Value + 1, function()
		update()
	end)
end

return PreyMarker
