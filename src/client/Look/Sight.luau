--!strict
--!native
-- Spec: wiki/systems/rendering.md (What isn't seen isn't animated)
-- What the camera can see this frame, for everything on the client that would otherwise animate things nobody's
-- looking at: sharks, their riders, big creatures swimming on their bones. Read once a frame, by whoever asks first:
-- the camera's place and axes and the cosines and sines of its half angles. Sight.sees says whether a ball could be in
-- view at all (inside the four sides of the view and not behind the camera); it never says no to something on screen.
-- Cosmetic only: nothing that decides the game asks this.

local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Sight = {}

local frame = 0 -- counts frames (Heartbeat), so every PreRender handler in a frame sees the same one
local refreshed = -1
local eye = Vector3.zero
local look, right, up = -Vector3.zAxis, Vector3.xAxis, Vector3.yAxis
local cosX, sinX, cosY, sinY = 1, 0, 1, 0
local counting = false -- frames are being counted (Sight.start)
-- For tests in edit mode, where no frames pass: a view to use instead of the camera's.
local fixed: CFrame? = nil
local fixedFov, fixedAspect = 70, 16 / 9

local dot = (vector.dot :: any) :: (Vector3, Vector3) -> number

-- Reads the camera, once a frame however many ask.
function Sight.refresh()
	if counting and refreshed == frame then
		return
	end
	refreshed = frame
	local cf: CFrame, fov: number, aspect: number
	if fixed then
		cf, fov, aspect = fixed, fixedFov, fixedAspect
	else
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		cf, fov = camera.CFrame, camera.FieldOfView
		local viewport = camera.ViewportSize
		-- no viewport (edit mode, a window not laid out yet): a wide one, so nothing's skipped by mistake
		aspect = if viewport.X >= 2 and viewport.Y >= 2 then viewport.X / viewport.Y else 2.4
	end
	eye = cf.Position
	look, right, up = cf.LookVector, cf.RightVector, cf.UpVector
	local halfY = math.rad(fov) / 2
	local halfX = math.atan(math.tan(halfY) * aspect)
	cosX, sinX, cosY, sinY = math.cos(halfX), math.sin(halfX), math.cos(halfY), math.sin(halfY)
end

-- Where the camera is this frame.
function Sight.eye(): Vector3
	Sight.refresh()
	return eye
end

-- Whether any of a ball of `radius` studs round `centre` could be on screen this frame.
function Sight.sees(centre: Vector3, radius: number): boolean
	local d = centre - eye
	local z = dot(d, look)
	if z < -radius then
		return false
	end
	local x = dot(d, right)
	if -x * cosX + z * sinX < -radius or x * cosX + z * sinX < -radius then
		return false
	end
	local y = dot(d, up)
	return -y * cosY + z * sinY >= -radius and y * cosY + z * sinY >= -radius
end

-- For tests: look from `cframe` (vertical field of view `fov` degrees, width over height `aspect`) instead of the
-- camera; nil goes back to the camera.
function Sight.setView(cframe: CFrame?, fov: number?, aspect: number?)
	fixed = cframe
	fixedFov, fixedAspect = fov or 70, aspect or 16 / 9
	refreshed = -1
end

function Sight.start()
	if counting then
		return
	end
	counting = true
	Probe.connect(RunService.Heartbeat, "Sight", function()
		frame += 1
	end)
end

return Sight
