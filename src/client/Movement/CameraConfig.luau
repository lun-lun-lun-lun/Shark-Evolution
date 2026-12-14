--!strict
-- Spec: wiki/systems/shark-movement.md (Camera)
-- The chase camera's tunable numbers, named as in the page's Constants table. All proposed.

local CameraConfig = {
	-- A bite shakes the view: trauma from 0 to 1 fades at KICK_FADE a second, and the camera moves by trauma² × KICK_SHAKE of the
	-- shark's length (or at least KICK_SHAKE_MIN studs) at KICK_HZ, sideways and up only, so it never turns what the stick
	-- steers by. The field of view jumps out by KICK_FOV degrees at full trauma.
	KICK_FADE = 2.6,
	KICK_SHAKE = 0.08,
	KICK_SHAKE_MIN = 0.3,
	KICK_HZ = 11,
	KICK_FOV = 7,
	-- Where it sits: DISTANCE body lengths plus DISTANCE_BASE studs behind the shark along the aim, and HEIGHT body
	-- lengths above the aim line, so the shark sits below the middle of the screen and the aim stays level. Zoom
	-- multiplies both.
	DISTANCE = 2.4,
	DISTANCE_BASE = 6,
	HEIGHT = 0.55,
	-- How tightly it tracks the shark, per second; the small lag reads as speed.
	FOCUS_RATE = 14,

	-- Field of view, widening while boosting.
	FOV = 70,
	BOOST_FOV = 82,
	RING_FOV = 10, -- degrees more at a speed ring's full surge, easing back with it
	FOV_RATE = 5,

	-- Look: radians per pixel dragged, and radians a second at full right stick. The camera never rolls, and tilts up
	-- or down at most PITCH_LIMIT, so it's never upside down (the user, 2026-11-03).
	MOUSE_SENSITIVITY = 0.0045,
	TOUCH_SENSITIVITY = 0.007,
	GAMEPAD_LOOK_RATE = 3.2,
	PITCH_LIMIT = math.rad(80),

	-- Following: FOLLOW_DELAY seconds after the player lets go of the camera (no Look input, and nothing holding it:
	-- a finger, the right mouse button, the right stick or shift lock) it starts swinging round behind the shark,
	-- easing in over FOLLOW_RAMP seconds, at FOLLOW_RATE per second. Slowed on 2026-11-03 from 0.8 s, 0.6 s and 2.2
	-- (the user: "the camera tries to reset itself too fast, and also tries to resets itself even while im holding it in
	-- place"). With the stick let go it follows fully; with the
	-- stick held it follows by how far the shark swims away from it, at least FOLLOW_SIDE when it swims across.
	-- Nothing follows in the air, so flips don't spin the camera.
	FOLLOW_DELAY = 2.5,
	FOLLOW_RAMP = 1.5,
	FOLLOW_RATE = 1,
	FOLLOW_SIDE = 0.2,

	-- Zoom: each wheel notch multiplies the distance by 1 + ZOOM_STEP, and a pinch by how far the fingers spread.
	-- Closer than FIRST_PERSON body lengths it snaps into first person, at EYE_FORWARD lengths ahead of the shark's
	-- middle and EYE_UP above it; the first notch out leaves it FIRST_PERSON_EXIT lengths away. It goes out to
	-- MAX_DISTANCE studs, or the default distance for a shark so big that's further.
	ZOOM_STEP = 0.15,
	FIRST_PERSON = 0.45,
	FIRST_PERSON_EXIT = 0.6,
	EYE_FORWARD = 0.32,
	EYE_UP = 0.06,
	-- With a rider, first person looks out of its head: RIDER_EYE_FORWARD of the head's depth ahead of its middle and
	-- RIDER_EYE_UP of its height above it, where a face's eyes are (the head and what's worn on it are hidden).
	RIDER_EYE_FORWARD = 0.25,
	RIDER_EYE_UP = 0.1,
	MAX_DISTANCE = 1000,

	-- Shift lock pushes the camera to the right, as Roblox's own does (the user, 2026-11-06), so the shark sits left of the
	-- crosshair: Roblox's is 1.75 studs at its default 12.5 away, so here it's SHIFT_LOCK_OFFSET of the camera's default
	-- distance, which goes with the shark's size, and the same studs whatever the zoom, as Roblox's is (the user,
	-- 2026-11-07: it moved as the camera zoomed). It eases in and out at SHIFT_LOCK_RATE a second.
	SHIFT_LOCK_OFFSET = 0.14,
	SHIFT_LOCK_RATE = 12,

	-- Not clipping: a sphere COLLISION_RADIUS studs across is cast from the shark to where the camera wants to be,
	-- against the map; the camera stops short of what it hits at once, and eases back out at POP_OUT_RATE per second.
	COLLISION_RADIUS = 0.6,
	POP_OUT_RATE = 6,

	-- Your own shark stays solid however close the camera zooms (the user, 2026-11-03: "Seeing through own shark"); it
	-- only fades when the map pushes the camera inside its body, from FADE_START body lengths from its middle to
	-- FADE_END, to at most FADE_MAX, and in first person it's hidden.
	FADE_START = 0.5,
	FADE_END = 0.3,
	FADE_MAX = 1,
}

return CameraConfig
