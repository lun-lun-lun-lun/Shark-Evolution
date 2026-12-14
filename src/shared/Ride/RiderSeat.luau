--!strict
-- Spec: wiki/systems/riders.md (The seat)
-- Where a rider sits on a shark, and the shape of the back there, from the shark's seat data (SharkSeats, generated from
-- each recipe) at the size it's drawn. All lengths are in the swimming body's frame (studs; +Z towards the snout, +Y up,
-- the rig's origin as SharkRigs has it, scaled), which RiderLooks carries onto the drawn body.

local RiderBody = require(script.Parent.RiderBody)
local RiderConfig = require(script.Parent.RiderConfig)
local SharkSeats = require(script.Parent.Parent.Swim.SharkSeats)

local C = RiderConfig

local RiderSeat = {}

export type Placement = {
	z: number, -- the seat along the body
	top: number, -- the back's top there: the seat is (0, top, z)
	slope: number, -- how far the back rises towards the snout there, radians
	shape: RiderBody.Shape, -- the back's cross-section there
	gripZ: number, -- where the hands hold: (±gripX, gripY, gripZ), on the skin
	gripY: number,
	gripX: number,
}

-- The two sections either side of z (export units) and how far between them.
local function sectionAt(seat: SharkSeats.Seat, z: number): (SharkSeats.Section, SharkSeats.Section, number)
	local list = seat.sections
	if z <= list[1].z then
		return list[1], list[1], 0
	end
	for i = 1, #list - 1 do
		local a, b = list[i], list[i + 1]
		if z <= b.z then
			return a, b, (z - a.z) / (b.z - a.z)
		end
	end
	return list[#list], list[#list], 0
end

local function topAt(seat: SharkSeats.Seat, z: number): number
	local a, b, t = sectionAt(seat, z)
	return a.top + (b.top - a.top) * t
end

-- Where a rider of `rig` sits on a shark whose seat data is `seat`, drawn `k` times its built size (the grips come
-- after, from RiderSeat.grips, once the rider knows how it sits).
function RiderSeat.place(seat: SharkSeats.Seat, k: number, rig: RiderBody.Rig): Placement
	local neck, centre, dorsal, snout = seat.neck * k, seat.centre * k, seat.dorsal * k, seat.snout * k
	local far = seat.sections[#seat.sections].z * k
	-- Behind the head on its shoulders, ahead of the first dorsal fin, never far onto the head.
	local z = neck - C.SEAT_SHOULDER * (neck - centre)
	z = math.max(z, dorsal + C.SEAT_DORSAL_CLEAR * rig.pelvisDepth)
	z = math.min(z, neck + C.SEAT_MAX_AHEAD * (snout - neck), far)
	z = math.max(z, centre)
	local a, b, t = sectionAt(seat, z / k)
	local top = (a.top + (b.top - a.top) * t) * k
	local bottom = (a.bottom + (b.bottom - a.bottom) * t) * k
	local count = #a.x
	local dy: { number }, xs: { number } = table.create(count, 0), table.create(count, 0)
	for h = 1, count do
		dy[h] = -(top - bottom) * (h - 1) / (count - 1)
		xs[h] = (a.x[h] + (b.x[h] - a.x[h]) * t) * k
	end
	local d = 0.05 * (snout - centre)
	local slope = math.atan2((topAt(seat, (z + d) / k) - topAt(seat, (z - d) / k)) * k, 2 * d)
	return {
		z = z,
		top = top,
		slope = slope,
		shape = { dy = dy, x = xs },
		gripZ = z,
		gripY = top,
		gripX = 0,
	}
end

-- Where a rider sitting `pose` (RiderBody's choice) holds the back: fills the placement's gripX, gripY and gripZ, the
-- hands at (±gripX, gripY, gripZ) on the skin.
function RiderSeat.grips(seat: SharkSeats.Seat, k: number, place: Placement, rig: RiderBody.Rig, pose: string)
	local far = seat.sections[#seat.sections].z * k
	local ahead, out = RiderBody.gripSpot(rig, pose)
	local gz = math.min(place.z + ahead, far)
	local ga, gb, gt = sectionAt(seat, gz / k)
	local gTop = (ga.top + (gb.top - ga.top) * gt) * k
	local gBottom = (ga.bottom + (gb.bottom - ga.bottom) * gt) * k
	local count = #ga.x
	local edge = (ga.x[3] + (gb.x[3] - ga.x[3]) * gt) * k
	local gx = if pose == "prone" then out else math.min(out, C.GRIP_EDGE * edge)
	local gy = gTop
	for h = 1, count - 1 do
		local x0 = (ga.x[h] + (gb.x[h] - ga.x[h]) * gt) * k
		local x1 = (ga.x[h + 1] + (gb.x[h + 1] - ga.x[h + 1]) * gt) * k
		if gx <= x0 then
			break
		elseif gx <= x1 then
			local y0 = gTop - (gTop - gBottom) * (h - 1) / (count - 1)
			local y1 = gTop - (gTop - gBottom) * h / (count - 1)
			gy = y0 + (y1 - y0) * (gx - x0) / math.max(x1 - x0, 1e-6)
			break
		elseif h == count - 1 then
			-- out past the body's widest: the hand holds its side, halfway down
			gy = (gTop + gBottom) / 2
		end
	end
	place.gripX, place.gripY, place.gripZ = gx, gy, gz
end

-- How far apart two sizes of one body are, as a share of the smaller.
local function apart(a: number, b: number): number
	return math.max(a / b, b / a) - 1
end
RiderSeat.apart = apart

-- Whether a rider needs seating again: its legs are wrapped for its shark's body at `wrapped` times its build, and
-- the body is `k` times it now. Only once they're more than RESEAT_STEP apart; up to there its seat, its grips and
-- the back's shape are scaled with the body (RiderLooks, RiderBody.resize) and its legs keep their wrap.
function RiderSeat.outgrown(k: number, wrapped: number): boolean
	return apart(k, wrapped) > C.RESEAT_STEP + 1e-6
end

-- The size to wrap a rider's legs for, on a body `k` times its build that's on its way to `goal` times: where it's
-- going when that's within RESEAT_STEP of where it is, so the wrap fits exactly once it's there; otherwise that far
-- towards it, so a shark growing or shrinking a long way is seated again once for every two steps of its way.
function RiderSeat.wrapFor(k: number, goal: number): number
	local step = 1 + C.RESEAT_STEP
	return math.clamp(goal, k / step, k * step)
end

return RiderSeat
