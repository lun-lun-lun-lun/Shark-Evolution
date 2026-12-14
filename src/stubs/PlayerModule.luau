--!strict
-- Replaces Roblox's default PlayerModule, so its camera and its touch thumbstick never run: sharks have no Humanoid,
-- the camera is our own (src/client/Movement/SharkCamera.luau) and so is the touch joystick
-- (src/client/Movement/TouchControls.luau). Roblox only inserts its default when nothing by this name exists.

return {}
