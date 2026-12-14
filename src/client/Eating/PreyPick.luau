--!strict
-- Spec: wiki/systems/ui.md (The prey marker)
-- The prey marker's rules, pure so the Lune specs run them: when it changes its mind, how big its brackets' box is on
-- the screen, and where on the screen's edge its arrow sits for prey out of view. Which prey it may point at is
-- Growth.isWhole's: what goes down whole at your size. PreyMarker reads the schools and the camera and draws.

local PreyPick = {}

-- Whether a candidate `distance` studs off should take over from the one held now, `held` studs off (nil: none held):
-- only once it's nearer by more than the share `switch`, so two fish about as near don't trade the marker every pick.
function PreyPick.takes(held: number?, distance: number, switch: number): boolean
	return held == nil or distance < held * (1 - switch)
end

-- The side in pixels of the box the brackets draw round a ball of `radius` studs `depth` studs in front of a camera of vertical field of
-- view `fov` degrees on a screen `height` pixels tall: the ball's own size and `pad` pixels round it, held between
-- `least` and `most`.
function PreyPick.ring(
	radius: number,
	depth: number,
	fov: number,
	height: number,
	pad: number,
	least: number,
	most: number
): number
	local focal = height / 2 / math.tan(math.rad(fov) / 2)
	local across = 2 * radius / math.max(depth, 1e-3) * focal + 2 * pad
	return math.clamp(across, least, most)
end

-- The box's side as it's drawn, in whole pixels, from the side worked out this frame (PreyPick.ring) and the one drawn
-- now (`held`; nil: none yet). A side that changes by a fraction of a pixel every frame, as the fish drifts nearer or
-- further, has Roblox lay the eight brackets' bars out again every frame for nothing anyone can see, so it's drawn
-- whole, and it keeps the size it has until the true one is `slack` or more of a pixel from it (0.75: more than the
-- half that rounding takes), so one that hovers between two whole sizes doesn't flicker between them.
function PreyPick.whole(across: number, held: number?, slack: number): number
	if held and math.abs(across - held) < slack then
		return held
	end
	return math.floor(across + 0.5)
end

-- Which way to turn towards `point`, in the camera's own space (x right, y up, looking down −z), as a unit
-- way on the screen (x right, y down). Behind the camera it's the same way round: something behind you and to the
-- right is found by turning right. Straight behind, down.
function PreyPick.way(point: Vector3): Vector2
	local way = Vector2.new(point.X, -point.Y)
	if way.Magnitude < 1e-4 then
		return Vector2.new(0, 1)
	end
	return way.Unit
end

-- Where the arrow sits: from `centre` along `way` (unit) to the edge of the box `low`..`high`, in pixels.
function PreyPick.edge(way: Vector2, centre: Vector2, low: Vector2, high: Vector2): Vector2
	local reach = math.huge
	if way.X > 1e-6 then
		reach = math.min(reach, (high.X - centre.X) / way.X)
	elseif way.X < -1e-6 then
		reach = math.min(reach, (low.X - centre.X) / way.X)
	end
	if way.Y > 1e-6 then
		reach = math.min(reach, (high.Y - centre.Y) / way.Y)
	elseif way.Y < -1e-6 then
		reach = math.min(reach, (low.Y - centre.Y) / way.Y)
	end
	if reach == math.huge then
		return centre
	end
	return centre + way * math.max(reach, 0)
end

-- Whether a point projected to `screen` (pixels, x right, y down) `depth` studs in front of the camera (negative behind
-- it) is on a screen `size` pixels big, `margin` pixels in from each edge.
function PreyPick.onScreen(screen: Vector2, depth: number, size: Vector2, margin: number): boolean
	return depth > 0
		and screen.X >= margin
		and screen.X <= size.X - margin
		and screen.Y >= margin
		and screen.Y <= size.Y - margin
end

return PreyPick
