--!strict
-- Spec: wiki/systems/input-and-controls.md
-- The Input Action System's actions for swimming, and the camera's drags. Gameplay reads Move, Look and Boost here,
-- never devices. There's no Bite: sharks bite on their own (wiki/systems/eating-and-bites.md). The exceptions the page allows: the touch joystick (TouchControls) hands Move its value, and
-- the camera's mouse and touch drags, pinches and the mouse wheel are read from UserInputService, since they're deltas.
-- Shift toggles shift lock, as in Roblox: the cursor locks to the middle of the screen and the mouse turns the camera
-- without a button held.

local UserInputService = game:GetService("UserInputService")

local CameraConfig = require(script.Parent.CameraConfig)

local Input = {}

local context: InputContext
local moveAction: InputAction
local lookAction: InputAction
local boostAction: InputAction

local touchMove = Vector2.zero
local lookDrag = Vector2.zero -- radians dragged since the camera last took them
local zoomSteps = 0
local zoomFactor = 1 -- pinches since the camera last took them
local dragging = false
local touchHeld = false -- a finger on the camera's half of a touch screen
local shiftLock = false
local mouseBehavior = Enum.MouseBehavior.Default -- what Input last set, so it only changes the mouse on a change
local SHIFT_LOCK_ICON = "rbxasset://textures/MouseLockedCursor.png"

local function newAction(name: string, kind: Enum.InputActionType): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	action.Type = kind
	action.Parent = context
	return action
end

local function keyBinding(action: InputAction, key: Enum.KeyCode)
	local binding = Instance.new("InputBinding")
	binding.KeyCode = key
	binding.Parent = action
end

local function directionBinding(
	action: InputAction,
	up: Enum.KeyCode,
	down: Enum.KeyCode,
	left: Enum.KeyCode,
	right: Enum.KeyCode
)
	local binding = Instance.new("InputBinding")
	binding.Up = up
	binding.Down = down
	binding.Left = left
	binding.Right = right
	binding.Parent = action
end

function Input.start(parent: Instance)
	context = Instance.new("InputContext")
	context.Name = "Swim"
	context.Parent = parent

	-- Move: which way to swim, relative to the camera; in the air, flips and spins. [proposed bindings]
	moveAction = newAction("Move", Enum.InputActionType.Direction2D)
	directionBinding(moveAction, Enum.KeyCode.W, Enum.KeyCode.S, Enum.KeyCode.A, Enum.KeyCode.D)
	directionBinding(moveAction, Enum.KeyCode.Up, Enum.KeyCode.Down, Enum.KeyCode.Left, Enum.KeyCode.Right)
	keyBinding(moveAction, Enum.KeyCode.Thumbstick1)

	-- Look on a gamepad: a rate. Mouse and touch drags come in below as deltas.
	lookAction = newAction("Look", Enum.InputActionType.Direction2D)
	keyBinding(lookAction, Enum.KeyCode.Thumbstick2)

	-- Boost isn't on Shift, which is shift lock's (the user, 2026-11-03).
	boostAction = newAction("Boost", Enum.InputActionType.Bool)
	keyBinding(boostAction, Enum.KeyCode.Space)
	keyBinding(boostAction, Enum.KeyCode.ButtonA)
	keyBinding(boostAction, Enum.KeyCode.ButtonR2)

	-- The mouse turns the camera while the right button is held, as Roblox's own camera does, or always in shift
	-- lock; the wheel zooms.
	UserInputService.InputBegan:Connect(function(input, processed)
		if input.UserInputType == Enum.UserInputType.MouseButton2 and not processed then
			dragging = true
		elseif
			(input.KeyCode == Enum.KeyCode.LeftShift or input.KeyCode == Enum.KeyCode.RightShift)
			and UserInputService.MouseEnabled
			and not UserInputService:GetFocusedTextBox()
		then
			Input.setShiftLock(not shiftLock)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton2 then
			dragging = false
		end
	end)
	UserInputService.InputChanged:Connect(function(input, processed)
		if input.UserInputType == Enum.UserInputType.MouseMovement and (dragging or shiftLock) then
			lookDrag += Vector2.new(input.Delta.X, input.Delta.Y) * CameraConfig.MOUSE_SENSITIVITY
		elseif input.UserInputType == Enum.UserInputType.MouseWheel and not processed then
			zoomSteps -= input.Position.Z
		end
	end)
end

-- Binds an on-screen button to Boost.
function Input.bindButton(_name: "Boost", button: GuiButton): InputBinding
	local binding = Instance.new("InputBinding")
	binding.UIButton = button
	binding.Parent = boostAction
	return binding
end

-- The touch joystick's value, which stands in for Move while a thumb is on it. It isn't fired into the action:
-- InputAction:Fire is deprecated, and the Input Action System has no touch joystick of its own yet.
function Input.setTouchMove(value: Vector2)
	touchMove = value
end

-- Whether a finger is on the camera's half of the screen (TouchControls), held still or dragging.
function Input.setTouchLookHeld(held: boolean)
	touchHeld = held
end

-- Whether the player is holding the camera: the right mouse button down, shift lock on, a finger on the camera's
-- half of the screen, or the right stick pushed. The camera doesn't swing back behind the shark while it's held, even
-- held still.
function Input.holdingLook(): boolean
	return dragging or shiftLock or touchHeld or Input.lookRate().Magnitude > 0.15
end

-- A camera drag, in radians: x turns right, y turns down.
function Input.addLookDrag(radians: Vector2)
	lookDrag += radians
end

function Input.takeLookDrag(): Vector2
	local drag = lookDrag
	lookDrag = Vector2.zero
	return drag
end

-- A pinch: the zoom's distance multiplies by `factor` (above 1 zooms out).
function Input.addZoomFactor(factor: number)
	zoomFactor *= factor
end

-- What the distance multiplies by since the camera last asked: the wheel's notches and the pinches.
function Input.takeZoom(): number
	local factor = (1 + CameraConfig.ZOOM_STEP) ^ zoomSteps * zoomFactor
	zoomSteps = 0
	zoomFactor = 1
	return factor
end

-- Holds the cursor in the middle in shift lock, or where it is while the right button drags; the camera calls this
-- every frame, as Roblox's camera keeps the mouse's behaviour. A touch screen with no mouse has no cursor to hold:
-- there shift lock (the HUD's button) only moves the camera and keeps it where it was turned.
function Input.updateMouse()
	local want = if shiftLock and UserInputService.MouseEnabled
		then Enum.MouseBehavior.LockCenter
		elseif dragging then Enum.MouseBehavior.LockCurrentPosition
		else Enum.MouseBehavior.Default
	if want ~= mouseBehavior or want ~= Enum.MouseBehavior.Default then
		mouseBehavior = want
		UserInputService.MouseBehavior = want
	end
end

function Input.shiftLock(): boolean
	return shiftLock
end

-- Shift lock on or off: Shift toggles it, and on a touch screen the HUD's shift lock button; the dev panel's
-- DevShiftLockCommand sets it for playtests.
function Input.setShiftLock(on: boolean)
	shiftLock = on
	UserInputService.MouseIcon = if on then SHIFT_LOCK_ICON else ""
end

function Input.move(): Vector2
	if touchMove ~= Vector2.zero then
		return touchMove
	end
	local state = moveAction:GetState()
	return if typeof(state) == "Vector2" then state else Vector2.zero
end

function Input.lookRate(): Vector2
	local state = lookAction:GetState()
	return if typeof(state) == "Vector2" then state else Vector2.zero
end

function Input.boost(): boolean
	return boostAction:GetState() == true
end

function Input.actions(): { Move: InputAction, Look: InputAction, Boost: InputAction }
	return { Move = moveAction, Look = lookAction, Boost = boostAction }
end

return Input
