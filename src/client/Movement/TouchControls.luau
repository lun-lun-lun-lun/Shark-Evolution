--!strict
-- Spec: wiki/systems/input-and-controls.md, wiki/systems/ui.md (phone HUD layout)
-- The on-screen controls for swimming on touch screens: a joystick that appears where the left thumb lands (the HUD
-- mockup's .joy: a 96 px dark well ringed in light, a 40 px round knob lit from above, 44 px of travel), and a drag
-- on the right half turns the camera. The Boost button is the HUD's (src/client/Hud/Hud.luau), with its meter.
--
-- A touch is followed from its TouchStarted to its TouchEnded, which Roblox doesn't always send. When one of
-- Roblox's own menus opens over the game (its menu, the avatar inspect menu the player board's "avatar" opens, a
-- friend or block prompt), the fingers already down are the menu's from then on, and their ends may never come
-- (the developer's phone, 2026-11-12: the joystick stuck, the shark swimming on by itself, after a tap on "avatar"
-- with a thumb on the stick). So everything held is let go when a menu opens (GuiService.MenuOpened, which the
-- inspect menu fires too: Studio, 2026-11-12), when the app loses focus, and when a touch ends in any way Roblox
-- reports, cancelled included. And a new touch on the stick's side always takes the stick, so a stick held by a
-- touch that's gone is freed by touching again.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local CameraConfig = require(script.Parent.CameraConfig)
local Input = require(script.Parent.Input)

local TouchControls = {}

local WELL = Color3.fromRGB(3, 14, 26)
local LINE = Color3.fromRGB(150, 230, 255)
local KNOB = Color3.fromRGB(31, 155, 232)
local JOYSTICK_TRAVEL = 44 -- pixels from the base's centre to full deflection

local function round(parent: GuiObject)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = parent
end

local function outline(parent: GuiObject, colour: Color3, thickness: number, transparency: number)
	local stroke = Instance.new("UIStroke")
	stroke.Color = colour
	stroke.Thickness = thickness
	stroke.Transparency = transparency
	stroke.Parent = parent
end

local function joystick(gui: ScreenGui): (Frame, Frame)
	local base = Instance.new("Frame")
	base.Name = "Joystick"
	base.AnchorPoint = Vector2.new(0.5, 0.5)
	base.Size = UDim2.fromOffset(96, 96)
	base.BackgroundColor3 = WELL
	base.BackgroundTransparency = 0.62
	base.Visible = false
	round(base)
	-- the light ring just inside its edge
	local ring = Instance.new("Frame")
	ring.Name = "Ring"
	ring.BackgroundTransparency = 1
	ring.Size = UDim2.new(1, -4, 1, -4)
	ring.Position = UDim2.fromOffset(2, 2)
	round(ring)
	outline(ring, LINE, 2, 0.65)
	ring.Parent = base
	local knob = Instance.new("Frame")
	knob.Name = "Knob"
	knob.AnchorPoint = Vector2.new(0.5, 0.5)
	knob.Position = UDim2.fromScale(0.5, 0.5)
	knob.Size = UDim2.fromOffset(40, 40)
	knob.BackgroundColor3 = Color3.new(1, 1, 1)
	round(knob)
	local lit = Instance.new("UIGradient")
	lit.Rotation = 90
	lit.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, KNOB:Lerp(Color3.new(1, 1, 1), 0.45)),
		ColorSequenceKeypoint.new(0.6, KNOB),
		ColorSequenceKeypoint.new(1, KNOB:Lerp(Color3.fromRGB(0, 32, 80), 0.45)),
	})
	lit.Parent = knob
	knob.Parent = base
	base.Parent = gui
	return base, knob
end

-- Whether a touch at this point (a touch's Position) is the HUD's; the HUD sets it (Hud.covers). Those touches don't
-- start the joystick or turn the camera, as the mockup's sea takes only touches on open water.
TouchControls.blocked = nil :: ((Vector2) -> boolean)?

-- Lets go of every touch held. Set by start on a touch screen; the HUD calls it before it opens one of Roblox's
-- menus or prompts itself, in case one doesn't say it opened.
TouchControls.releaseAll = function() end :: () -> ()

function TouchControls.start()
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

	if not UserInputService.TouchEnabled then
		return
	end

	-- The joystick lives in its own full-screen ScreenGui, so a touch's position maps straight onto it. It draws over
	-- the HUD's parts, as the mockup's (z 15 over the HUD's 10).
	local stickGui = Instance.new("ScreenGui")
	stickGui.Name = "SwimJoystick"
	stickGui.ResetOnSpawn = false
	stickGui.ScreenInsets = Enum.ScreenInsets.None
	stickGui.DisplayOrder = 1
	stickGui.Parent = playerGui
	local base, knob = joystick(stickGui)

	local stickTouch: InputObject? = nil
	local stickCentre = Vector2.zero
	local lookTouch: InputObject? = nil
	local lookLast = Vector2.zero
	-- A second finger on the camera's side pinches to zoom, and the drag waits until it lifts.
	local pinchTouch: InputObject? = nil
	local pinchLast = Vector2.zero
	local pinchGap = 0

	-- Where a touch is in the stick's own full-screen gui. Touch positions and a gui's AbsolutePosition are in the same
	-- space, so the gui's own corner is the offset between them, whatever insets the device has. Until 2026-11-14 this
	-- added GuiService:GetGuiInset(), which is only the top bar's: on a phone with a notch the stick came down the
	-- notch's width left of the thumb (the developer's phone, about 55 points: "Fix the position of the joystick
	-- relative to my finger").
	local function screenPoint(touch: InputObject): Vector2
		return Vector2.new(touch.Position.X, touch.Position.Y) - stickGui.AbsolutePosition
	end

	local function releaseStick()
		stickTouch = nil
		base.Visible = false
		Input.setTouchMove(Vector2.zero)
	end

	-- Lets go of every touch held: the stick, the camera drag and the pinch.
	local function releaseAll()
		if stickTouch then
			releaseStick()
		end
		if lookTouch or pinchTouch then
			lookTouch = nil
			pinchTouch = nil
			Input.setTouchLookHeld(false)
		end
	end
	TouchControls.releaseAll = releaseAll

	-- A touch Roblox has ended or cancelled without telling us.
	local function gone(touch: InputObject?): boolean
		if not touch then
			return false
		end
		local state = touch.UserInputState
		return state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel
	end

	local function ended(touch: InputObject)
		if touch == stickTouch then
			releaseStick()
		elseif touch == lookTouch then
			-- The pinching finger carries on as the drag.
			lookTouch = pinchTouch
			lookLast = pinchLast
			pinchTouch = nil
			Input.setTouchLookHeld(lookTouch ~= nil)
		elseif touch == pinchTouch then
			pinchTouch = nil
		end
	end

	UserInputService.TouchStarted:Connect(function(touch, processed)
		-- Before anything else, drop what Roblox has quietly ended.
		if gone(stickTouch) then
			ended(stickTouch :: InputObject)
		end
		if gone(pinchTouch) then
			ended(pinchTouch :: InputObject)
		end
		if gone(lookTouch) then
			ended(lookTouch :: InputObject)
		end
		if processed or GuiService.MenuIsOpen then
			return
		end
		local blocked = TouchControls.blocked
		if blocked and blocked(Vector2.new(touch.Position.X, touch.Position.Y)) then
			return
		end
		local point = screenPoint(touch)
		if point.X < workspace.CurrentCamera.ViewportSize.X / 2 then
			-- A new touch here takes the stick, held or not: one still held by a touch that has gone is freed by
			-- touching again.
			stickTouch = touch
			stickCentre = point
			base.Position = UDim2.fromOffset(point.X, point.Y)
			knob.Position = UDim2.fromScale(0.5, 0.5)
			base.Visible = true
			Input.setTouchMove(Vector2.zero)
		elseif not lookTouch then
			lookTouch = touch
			lookLast = point
			Input.setTouchLookHeld(true)
		elseif not pinchTouch then
			pinchTouch = touch
			pinchLast = point
			pinchGap = (point - lookLast).Magnitude
		end
	end)

	UserInputService.TouchMoved:Connect(function(touch)
		local point = screenPoint(touch)
		if touch == stickTouch then
			local offset = point - stickCentre
			if offset.Magnitude > JOYSTICK_TRAVEL then
				offset = offset.Unit * JOYSTICK_TRAVEL
			end
			knob.Position = UDim2.new(0.5, offset.X, 0.5, offset.Y)
			Input.setTouchMove(Vector2.new(offset.X, -offset.Y) / JOYSTICK_TRAVEL)
		elseif touch == lookTouch or touch == pinchTouch then
			if touch == lookTouch then
				if not pinchTouch then
					Input.addLookDrag((point - lookLast) * CameraConfig.TOUCH_SENSITIVITY)
				end
				lookLast = point
			else
				pinchLast = point
			end
			if pinchTouch then
				-- Fingers spreading zoom in, closing zoom out.
				local gap = (pinchLast - lookLast).Magnitude
				if pinchGap > 1 and gap > 1 then
					Input.addZoomFactor(pinchGap / gap)
				end
				pinchGap = gap
			end
		end
	end)

	UserInputService.TouchEnded:Connect(ended)
	-- A cancelled touch may come only this way.
	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch then
			ended(input)
		end
	end)
	-- Roblox's menus take the fingers already down (see the top of the file).
	GuiService.MenuOpened:Connect(releaseAll)
	GuiService:GetPropertyChangedSignal("MenuIsOpen"):Connect(function()
		if GuiService.MenuIsOpen then
			releaseAll()
		end
	end)
	UserInputService.WindowFocusReleased:Connect(releaseAll)
end

return TouchControls
