--!strict
-- Spec: wiki/systems/shark-movement.md (Speed rings)
-- The speed rings' rules, the same on both sides and pure, so the Lune specs run them: whether a shark's move from one
-- point to the next went through a ring, how hard a ring's surge still pushes a while after, and the ring's frame for
-- building it. The server lays the rings out (RingService) and checks for them in the speed check (MovementGuard); the
-- client surges its own shark (SharkController) and draws them as the server built them.

local MovementConfig = require(script.Parent.MovementConfig)

export type Ring = {
	center: Vector3,
	axis: Vector3, -- unit: the way through (either way counts)
	radius: number,
}

local SpeedRings = {}

-- Whether moving from `from` to `to` went through `ring`: across the plane of its face, at a point within `reach`
-- times its radius of its middle.
function SpeedRings.crossed(ring: Ring, from: Vector3, to: Vector3, reach: number): boolean
	local a = (from - ring.center):Dot(ring.axis)
	local b = (to - ring.center):Dot(ring.axis)
	if (a > 0) == (b > 0) or a == b then
		return false
	end
	local at = from + (to - from) * (a / (a - b))
	return (at - ring.center).Magnitude <= ring.radius * reach
end

-- The first of `rings` that moving from `from` to `to` went through, or nil.
function SpeedRings.through(rings: { Ring }, from: Vector3, to: Vector3, reach: number): Ring?
	if from == to then
		return nil
	end
	for _, ring in rings do
		-- quick: neither end can be across it from further than the move is long
		local far = (from - to).Magnitude + ring.radius * reach
		if (from - ring.center).Magnitude <= far and SpeedRings.crossed(ring, from, to, reach) then
			return ring
		end
	end
	return nil
end

-- The surge `since` seconds after going through a ring: what the shark's top speed is multiplied by, from RING_SURGE
-- at once easing back to 1 at RING_TIME by the square of the time left. 1 before it (a negative `since`) or after.
function SpeedRings.surge(since: number): number
	local time = MovementConfig.RING_TIME
	if since < 0 or since >= time then
		return 1
	end
	local left = 1 - since / time
	return 1 + (MovementConfig.RING_SURGE - 1) * left * left
end

-- The ring's frame: at its middle, its LookVector the way through.
function SpeedRings.frame(ring: Ring): CFrame
	local up = if math.abs(ring.axis.Y) < 0.95 then Vector3.yAxis else Vector3.xAxis
	return CFrame.lookAt(ring.center, ring.center + ring.axis, up)
end

-- Where segment k of n goes round a ring (its middle), and its frame: its length (Z) along the ring.
function SpeedRings.segment(ring: Ring, k: number, n: number): CFrame
	local frame = SpeedRings.frame(ring)
	local angle = 2 * math.pi * (k - 0.5) / n
	local out = frame.RightVector * math.cos(angle) + frame.UpVector * math.sin(angle)
	local along = frame.UpVector * math.cos(angle) - frame.RightVector * math.sin(angle)
	local at = ring.center + out * ring.radius
	return CFrame.lookAt(at, at + along, out)
end

return SpeedRings
