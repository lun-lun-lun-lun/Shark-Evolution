--!strict
-- Spec: wiki/systems/shark-movement.md (Camera)
-- The chase camera. Its rotation (the aim) is what Move is relative to. It only turns (yaw) and tilts up and down
-- (pitch, within PITCH_LIMIT), never rolls, so it's always upright. A while after the player lets go of it (no finger,
-- mouse button or stick holding it, and not in shift lock) it swings slowly round behind the shark on its own. It sits behind the shark along the aim and a little above, so the aim stays level while the
-- shark sits below the middle of the screen. The wheel and a pinch zoom it from first person to MAX_DISTANCE studs
-- away. First person looks out of your rider's head, its head hidden, with your shark and the rider's arms and legs
-- drawn round you; with no rider, from the shark's eyes with the shark faded out. It never sits inside the map: a sphere cast from the shark pulls it
-- in front of whatever is in the way at once, and it eases back out when the way clears.

local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local CameraConfig = require(script.Parent.CameraConfig)
local MovementConfig = require(
	game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Movement"):WaitForChild("MovementConfig")
)
local Input = require(script.Parent.Input)
local SharkController = require(script.Parent.SharkController)
local SharkLooks = require(script.Parent.Parent:WaitForChild("Look"):WaitForChild("SharkLooks"))
local RiderLooks = require(script.Parent.Parent:WaitForChild("Look"):WaitForChild("RiderLooks"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))

local C = CameraConfig

local SharkCamera = {}

local yaw = 0
local pitch = 0
local focus = Vector3.zero
local idle = math.huge -- seconds since the last Look input
local fov = C.FOV
local zoom = 1 -- a multiple of the default distance; 0 is first person
local shown = math.huge -- how far out the camera is drawn after the map pulls it in, as a share of where it wants to be
local shifted = 0 -- how far shift lock's push to the right has eased in, 0 to 1
local trauma = 0 -- how hard the view's being shaken, 0 to 1 (SharkCamera.kick)
local shakeClock = 0
local snapped = false

-- What the camera may hit: the world only (the map, or the dev world), never sharks, fish or effects.
local castParams = RaycastParams.new()
castParams.FilterType = Enum.RaycastFilterType.Include
local castWorld: Instance? = nil
-- The world is looked up again this often, not every frame, and on weak devices the cast itself runs every second
-- or third frame (Quality's cameraCast), the frames between keeping its answer.
local WORLD_CHECK = 2
local worldAt = -math.huge
local castFrame = 0
local lastClear = 1

local function ease(rate: number, dt: number): number
	return 1 - math.exp(-rate * dt)
end

-- The yaw and pitch that look along `look`, the pitch within the limit.
local function anglesOf(look: Vector3): (number, number)
	local flat = math.sqrt(look.X * look.X + look.Z * look.Z)
	return math.atan2(-look.X, -look.Z), math.clamp(math.atan2(look.Y, flat), -C.PITCH_LIMIT, C.PITCH_LIMIT)
end

-- a − b as an angle between −π and π.
local function turnBetween(a: number, b: number): number
	return (a - b + math.pi) % (2 * math.pi) - math.pi
end

-- Puts the camera straight behind a shark at cframe.
function SharkCamera.snap(cframe: CFrame)
	yaw, pitch = anglesOf(cframe.LookVector)
	focus = cframe.Position
	idle = math.huge
	shown = math.huge
	snapped = true
end

-- How far along from `from` to `to` the camera can be before the world gets in the way, as a share of the way.
local function clearShare(from: Vector3, to: Vector3): number
	local clock = os.clock()
	if clock - worldAt >= WORLD_CHECK or (castWorld and not castWorld.Parent) then
		worldAt = clock
		local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
		if world ~= castWorld then
			castWorld = world
			castParams.FilterDescendantsInstances = if world then { world } else {}
		end
	end
	if not castWorld then
		return 1
	end
	castFrame += 1
	if castFrame % Quality.now.cameraCast ~= 0 then
		return lastClear
	end
	local way = to - from
	local length = way.Magnitude
	if length < 1e-3 then
		lastClear = 1
		return 1
	end
	local hit = workspace:Spherecast(from, C.COLLISION_RADIUS, way, castParams)
	lastClear = if hit then math.clamp(hit.Distance / length, 0, 1) else 1
	return lastClear
end

local function update(dt: number)
	local camera = workspace.CurrentCamera
	local root = SharkController.root
	local state = SharkController.state
	local stats = SharkController.stats
	if not root or not state or not stats then
		return
	end
	if not snapped then
		SharkCamera.snap(root.CFrame)
	end
	if camera.CameraType ~= Enum.CameraType.Scriptable then
		camera.CameraType = Enum.CameraType.Scriptable
	end
	Input.updateMouse()

	-- Look: drags (mouse, touch, shift lock) in radians, plus the right stick as a rate.
	local drag = Input.takeLookDrag()
	local rate = Input.lookRate() * (C.GAMEPAD_LOOK_RATE * dt)
	local turn = -(drag.X + rate.X)
	local tilt = -drag.Y + rate.Y
	if turn ~= 0 or tilt ~= 0 then
		yaw += turn
		pitch = math.clamp(pitch + tilt, -C.PITCH_LIMIT, C.PITCH_LIMIT)
	end
	-- Held still counts as held: the swing back waits until the player lets go.
	if turn ~= 0 or tilt ~= 0 or Input.holdingLook() then
		idle = 0
	else
		idle += dt
	end

	-- Swing round behind the shark a while after the player lets go, but not in the air, where it flips.
	if idle > C.FOLLOW_DELAY and not state.airborne then
		local ramp = math.clamp((idle - C.FOLLOW_DELAY) / C.FOLLOW_RAMP, 0, 1)
		local look = CFrame.fromEulerAnglesYXZ(pitch, yaw, 0).LookVector
		local weight = if Input.move().Magnitude < 0.12
			then 1
			else math.clamp(C.FOLLOW_SIDE + (1 - C.FOLLOW_SIDE) * state.forward:Dot(look), 0, 1)
		if weight > 0 then
			local goalYaw, goalPitch = anglesOf(state.forward)
			local k = ease(C.FOLLOW_RATE * weight * ramp, dt)
			yaw += turnBetween(goalYaw, yaw) * k
			pitch += (goalPitch - pitch) * k
		end
	end
	yaw %= 2 * math.pi
	local aim = CFrame.fromEulerAnglesYXZ(pitch, yaw, 0)

	-- Zoom: the wheel and pinches multiply the distance. Below FIRST_PERSON body lengths it snaps into first person,
	-- and the first step out leaves it at FIRST_PERSON_EXIT.
	local length = stats.length
	local base = C.DISTANCE * length + C.DISTANCE_BASE
	local factor = Input.takeZoom()
	if factor ~= 1 then
		if zoom == 0 then
			if factor > 1 then
				zoom = C.FIRST_PERSON_EXIT * length / base
			end
		else
			zoom *= factor
			if zoom * base < C.FIRST_PERSON * length then
				zoom = 0
			end
		end
		zoom = math.min(zoom, math.max(C.MAX_DISTANCE, base) / base)
	end

	local target = root.Position
	focus = if (focus - target).Magnitude > 40 * length then target else focus:Lerp(target, ease(C.FOCUS_RATE, dt))
	local position: Vector3
	local away: number
	local riding = zoom == 0 and RiderLooks.hasOwn()
	if zoom == 0 then
		-- First person, looking along the aim: out of your rider's head as it's drawn this frame (the user's list,
		-- 2026-11-13: "First person (can see arms, legs, and shark model still)"), or with no rider (or before it's
		-- drawn), at the shark's eyes, turned as the movement turns it (the root turns to it on the physics' own steps,
		-- which a frame samples unevenly: SharkLooks).
		local head, size = RiderLooks.ownHead()
		if riding and head then
			position = head.Position
				+ head.LookVector * (C.RIDER_EYE_FORWARD * size.Z)
				+ head.UpVector * (C.RIDER_EYE_UP * size.Y)
		else
			position = root.Position + state.forward * (C.EYE_FORWARD * length) + state.up * (C.EYE_UP * length)
		end
		shown = 0
		away = 0
	else
		-- In shift lock it's pushed to the right, as Roblox's is, along the same aim, so the shark sits left of the middle:
		-- by the same studs at any zoom, as Roblox's is, so zooming out doesn't swing it further over.
		shifted += ((if Input.shiftLock() then 1 else 0) - shifted) * ease(C.SHIFT_LOCK_RATE, dt)
		local wanted = (aim.UpVector * (C.HEIGHT * length) - aim.LookVector * base) * zoom
			+ aim.RightVector * (C.SHIFT_LOCK_OFFSET * base * shifted)
		-- In front of anything in the way at once; back out gently once it's clear.
		local clear = clearShare(focus, focus + wanted)
		if clear < shown then
			shown = clear
		else
			shown += (clear - shown) * ease(C.POP_OUT_RATE, dt)
		end
		local out = wanted * math.clamp(shown, 0, 1)
		-- Short of what's in the way by the cast's radius, so the near plane doesn't cut into it.
		if shown < 1 then
			local magnitude = out.Magnitude
			out = if magnitude > C.COLLISION_RADIUS
				then out * ((magnitude - C.COLLISION_RADIUS) / magnitude)
				else Vector3.zero
		end
		position = focus + out
		away = out.Magnitude
	end
	-- A bite's shake: it only ever moves the camera sideways and up, so it doesn't turn what Move is relative to.
	local kicked = trauma * trauma
	if trauma > 0 then
		trauma = math.max(trauma - C.KICK_FADE * dt, 0)
		shakeClock += dt
		local size = kicked * math.max(C.KICK_SHAKE * length, C.KICK_SHAKE_MIN)
		local p = 2 * math.pi * C.KICK_HZ * shakeClock
		position += aim.RightVector * (size * math.sin(p)) + aim.UpVector * (size * math.sin(1.37 * p + 1))
	end
	camera.CFrame = aim + position

	-- Your own shark fades out as the camera closes on it. In first person it's drawn round your rider, whose head is
	-- hidden; with no rider it's gone.
	RiderLooks.setFirstPerson(riding)
	SharkLooks.setOwnFade(
		if zoom == 0
			then (if riding then 0 else 1)
			else math.clamp((C.FADE_START * length - away) / ((C.FADE_START - C.FADE_END) * length), 0, C.FADE_MAX)
	)

	-- a boost widens the view, and a speed ring's surge more, by how hard it's still pushing
	local surged = C.RING_FOV * math.max(state.surge - 1, 0) / math.max(MovementConfig.RING_SURGE - 1, 1e-3)
	fov += ((if state.boosting then C.BOOST_FOV else C.FOV) + surged - fov) * ease(C.FOV_RATE, dt)
	camera.FieldOfView = fov + C.KICK_FOV * kicked
end

-- A bite shakes the view: `amount` from 0 to 1, up to which it jumps and from which it fades.
function SharkCamera.kick(amount: number)
	trauma = math.max(trauma, math.clamp(amount, 0, 1))
end

-- The camera's zoom, a multiple of its default distance (0 in first person), for tests.
function SharkCamera.zoom(): number
	return zoom
end

function SharkCamera.start()
	SharkController.teleported.Event:Connect(SharkCamera.snap)
	Probe.bind("SharkCamera", Enum.RenderPriority.Camera.Value, update)
end

return SharkCamera
