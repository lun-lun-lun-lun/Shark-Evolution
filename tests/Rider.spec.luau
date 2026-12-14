--!nocheck
-- Specs for the rider (wiki/systems/riders.md, Tests): any R6 or R15 rig is measured and seated on every shark's back,
-- its joints solve back to the pose (Part0 · C0 · Transform == Part1 · C1), its legs clear the back, its hands reach their
-- grips, and it moves in proportion: it lags back as a boost kicks in and then leans into it, pitches forward on a
-- sudden stop, leans into turns, rides out a huge knock within its limits, and behaves alike at 30, 60 and 144 fps.

local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local RiderBody = Loader.require("src/shared/Ride/RiderBody.luau")
local RiderConfig = Loader.require("src/shared/Ride/RiderConfig.luau")
local RiderSeat = Loader.require("src/shared/Ride/RiderSeat.luau")
local SharkSeats = Loader.require("src/shared/Swim/SharkSeats.luau")

local DEG = math.pi / 180
local X0, Y0, Z0 = vector.create(1, 0, 0), vector.create(0, 1, 0), vector.create(0, 0, 1)

-- CFrame components (x, y, z, then the rotation by rows) for a translation and a rotation given as columns.
local function cf(x, y, z, cx, cy, cz)
	cx, cy, cz = cx or X0, cy or Y0, cz or Z0
	return { x, y, z, cx.x, cy.x, cz.x, cx.y, cy.y, cz.y, cx.z, cy.z, cz.z }
end

-- Roblox's classic R6 joints, as every R6 avatar has them.
local function r6Rig()
	local root = { -1, 0, 0, 0, 0, 1, 0, 1, 0 }
	local function rot(x, y, z, m)
		return { x, y, z, m[1], m[2], m[3], m[4], m[5], m[6], m[7], m[8], m[9] }
	end
	local right = { 0, 0, 1, 0, 1, 0, -1, 0, 0 }
	local left = { 0, 0, -1, 0, 1, 0, 1, 0, 0 }
	return {
		rig = "R6",
		joints = {
			{
				name = "RootJoint",
				part0 = "HumanoidRootPart",
				part1 = "Torso",
				c0 = rot(0, 0, 0, root),
				c1 = rot(0, 0, 0, root),
			},
			{ name = "Neck", part0 = "Torso", part1 = "Head", c0 = rot(0, 1, 0, root), c1 = rot(0, -0.5, 0, root) },
			{
				name = "Right Shoulder",
				part0 = "Torso",
				part1 = "Right Arm",
				c0 = rot(1, 0.5, 0, right),
				c1 = rot(-0.5, 0.5, 0, right),
			},
			{
				name = "Left Shoulder",
				part0 = "Torso",
				part1 = "Left Arm",
				c0 = rot(-1, 0.5, 0, left),
				c1 = rot(0.5, 0.5, 0, left),
			},
			{
				name = "Right Hip",
				part0 = "Torso",
				part1 = "Right Leg",
				c0 = rot(1, -1, 0, right),
				c1 = rot(0.5, 1, 0, right),
			},
			{
				name = "Left Hip",
				part0 = "Torso",
				part1 = "Left Leg",
				c0 = rot(-1, -1, 0, left),
				c1 = rot(-0.5, 1, 0, left),
			},
		},
		sizes = {
			HumanoidRootPart = vector.create(2, 2, 1),
			Torso = vector.create(2, 2, 1),
			Head = vector.create(2, 1, 1),
			["Left Arm"] = vector.create(1, 2, 1),
			["Right Arm"] = vector.create(1, 2, 1),
			["Left Leg"] = vector.create(1, 2, 1),
			["Right Leg"] = vector.create(1, 2, 1),
		},
	}
end

-- An R15 rig with axis-aligned joints, scaled: s overall, legs and arms by their own factors, the body widened by w.
local function r15Rig(s, legs, arms, w)
	s, legs, arms, w = s or 1, legs or 1, arms or 1, w or 1
	local L, A = s * legs, s * arms
	local joints = {
		{ name = "Root", part0 = "HumanoidRootPart", part1 = "LowerTorso", c0 = cf(0, -0.8 * s, 0), c1 = cf(0, 0, 0) },
		{ name = "Waist", part0 = "LowerTorso", part1 = "UpperTorso", c0 = cf(0, 0.2 * s, 0), c1 = cf(0, -0.8 * s, 0) },
		{ name = "Neck", part0 = "UpperTorso", part1 = "Head", c0 = cf(0, 0.8 * s, 0), c1 = cf(0, -0.6 * s, 0) },
	}
	local sizes = {
		HumanoidRootPart = vector.create(2 * s * w, 2 * s, s),
		LowerTorso = vector.create(2 * s * w, 0.4 * s, s),
		UpperTorso = vector.create(2 * s * w, 1.6 * s, s),
		Head = vector.create(1.2 * s, 1.2 * s, 1.2 * s),
	}
	for _, side in { { "Left", -1 }, { "Right", 1 } } do
		local n, x = side[1], side[2]
		table.insert(joints, {
			name = n .. "Shoulder",
			part0 = "UpperTorso",
			part1 = n .. "UpperArm",
			c0 = cf(x * 1 * s * w, 0.56 * s, 0),
			c1 = cf(-x * 0.5 * s, 0.42 * A, 0),
		})
		table.insert(joints, {
			name = n .. "Elbow",
			part0 = n .. "UpperArm",
			part1 = n .. "LowerArm",
			c0 = cf(0, -0.4 * A, 0),
			c1 = cf(0, 0.3 * A, 0),
		})
		table.insert(joints, {
			name = n .. "Wrist",
			part0 = n .. "LowerArm",
			part1 = n .. "Hand",
			c0 = cf(0, -0.5 * A, 0),
			c1 = cf(0, 0.1 * A, 0),
		})
		table.insert(joints, {
			name = n .. "Hip",
			part0 = "LowerTorso",
			part1 = n .. "UpperLeg",
			c0 = cf(x * 0.5 * s * w, -0.2 * s, 0),
			c1 = cf(0, 0.6 * L, 0),
		})
		table.insert(joints, {
			name = n .. "Knee",
			part0 = n .. "UpperLeg",
			part1 = n .. "LowerLeg",
			c0 = cf(0, -0.65 * L, 0),
			c1 = cf(0, 0.55 * L, 0),
		})
		table.insert(joints, {
			name = n .. "Ankle",
			part0 = n .. "LowerLeg",
			part1 = n .. "Foot",
			c0 = cf(0, -0.6 * L, 0),
			c1 = cf(0, 0.1 * L, 0),
		})
		sizes[n .. "UpperArm"] = vector.create(s, 1.4 * A, s)
		sizes[n .. "LowerArm"] = vector.create(s, 1.1 * A, s)
		sizes[n .. "Hand"] = vector.create(s, 0.3 * A, s)
		sizes[n .. "UpperLeg"] = vector.create(s, 1.4 * L, s)
		sizes[n .. "LowerLeg"] = vector.create(s, 1.3 * L, s)
		sizes[n .. "Foot"] = vector.create(s, 0.3 * L, s)
	end
	return { rig = "R15", joints = joints, sizes = sizes }
end

local RIGS = {
	{ "R6", r6Rig() },
	{ "R15", r15Rig() },
	{ "R15 tall, long legs", r15Rig(1.25, 1.35, 1.1) },
	{ "R15 small, short legs", r15Rig(0.8, 0.75, 0.9) },
	{ "R15 wide", r15Rig(1, 1, 1, 1.5) },
}
local SHARKS =
	{ "lemon-shark", "great-white", "whale-shark", "angel-shark", "frilled-shark", "megalodon", "cookiecutter-shark" }

local function sharkLength(seat)
	-- snout to tail tip isn't in the seat data: snout to centre is about half the length on these sharks
	return (seat.snout - seat.centre) * 2
end

-- A seated rider on `shark` (drawn at its built size), its seat at the origin facing -Z.
local function seated(spec, shark, scale, pose)
	local rig = RiderBody.measure(spec)
	local seat = SharkSeats[shark]
	local place = RiderSeat.place(seat, 1, rig)
	local body = RiderBody.new(rig, place.shape, scale, 1, pose)
	RiderSeat.grips(seat, 1, place, rig, body.pose)
	return body, rig, place
end

local function frame(input, p)
	input.seatP, input.seatX, input.seatY, input.seatZ = p, X0, Y0, Z0
	input.gripL = p + vector.create(-0.4, 0, -1.6)
	input.gripR = p + vector.create(0.4, 0, -1.6)
end

local function rotate(cx, cy, cz, v)
	return cx * v.x + cy * v.y + cz * v.z
end

test("every rig measures, and its standing height and limbs come out as built", function()
	for _, entry in RIGS do
		local rig = RiderBody.measure(entry[2])
		check(rig ~= nil, entry[1] .. " measures")
		check(rig.height > 3 and rig.height < 9, entry[1] .. " height " .. rig.height)
		for _, L in rig.arms do
			check(L.whole > 1, entry[1] .. " arm " .. L.whole)
		end
	end
	local r6 = RiderBody.measure(r6Rig())
	check(math.abs(r6.height - 5) < 1e-6, "R6 stands 5 studs: " .. r6.height)
	check(math.abs(r6.legs[1].whole - 2) < 1e-6, "an R6 leg is its 2-stud block")
	check(
		math.abs(r6.arms[1].a - 2 * RiderConfig.R6_ARM_UPPER) < 1e-6,
		"an R6 arm's virtual elbow, as the developer's viewer splits it"
	)
	check(
		vector.magnitude(r6.legs[2].socket - vector.create(0.5, -1, 0)) < 1e-6,
		"an R6 leg's socket is its block's top middle"
	)
	local missing = r6Rig()
	table.remove(missing.joints, 2)
	check(RiderBody.measure(missing) == nil, "a rig missing its neck is refused")
end)

test("each joint's Transform solves back to the pose: Part0 · C0 · Transform == Part1 · C1", function()
	for _, entry in RIGS do
		local body, rig = seated(entry[2], "lemon-shark")
		local input = RiderBody.newInput()
		frame(input, vector.create(3, 4, 5))
		input.boost, input.speed, input.lunge = 0.6, 0.8, 0.3
		for _ = 1, 30 do
			body:step(1 / 60, input)
		end
		local worst = 0
		for j, J in rig.joints do
			local p0, p1 = J.p0, J.p1
			-- Part0 · C0 · T · C1⁻¹ against Part1, both ways round
			local ax, ay, az = body.wX[p0], body.wY[p0], body.wZ[p0]
			local pivot = body.wP[p0] + rotate(ax, ay, az, J.c0P)
			local qx, qy, qz = rotate(ax, ay, az, J.c0X), rotate(ax, ay, az, J.c0Y), rotate(ax, ay, az, J.c0Z)
			local tx, ty, tz = body.tX[j], body.tY[j], body.tZ[j]
			local rx, ry, rz = rotate(qx, qy, qz, tx), rotate(qx, qy, qz, ty), rotate(qx, qy, qz, tz)
			-- child = pivot · T · C1⁻¹: rotation R·C1ᵀ, origin pivot - (R·C1ᵀ)·c1P
			local c1tx = vector.create(J.c1X.x, J.c1Y.x, J.c1Z.x)
			local c1ty = vector.create(J.c1X.y, J.c1Y.y, J.c1Z.y)
			local c1tz = vector.create(J.c1X.z, J.c1Y.z, J.c1Z.z)
			local cx, cy, cz = rotate(rx, ry, rz, c1tx), rotate(rx, ry, rz, c1ty), rotate(rx, ry, rz, c1tz)
			local origin = pivot + rotate(qx, qy, qz, body.tP[j]) - rotate(cx, cy, cz, J.c1P)
			worst = math.max(
				worst,
				vector.magnitude(origin - body.wP[p1]),
				vector.magnitude(cx - body.wX[p1]),
				vector.magnitude(cy - body.wY[p1]),
				vector.magnitude(cz - body.wZ[p1])
			)
			-- Transform is a rotation: unit, square columns
			worst = math.max(worst, math.abs(vector.magnitude(tx) - 1), math.abs(vector.dot(tx, ty)))
		end
		check(worst < 1e-4, entry[1] .. ": worst miss " .. worst)
	end
end)

test("the crotch sits on the seat, the legs clear the back, and the hands reach their grips", function()
	for _, entry in RIGS do
		for _, shark in SHARKS do
			local body, rig, place = seated(entry[2], shark)
			local input = RiderBody.newInput()
			local seatP = vector.create(0, place.top, place.z)
			input.seatP, input.seatX, input.seatY, input.seatZ = seatP, X0, Y0, Z0
			-- the seat faces -Z here; the grips are ahead of it
			input.gripL = vector.create(-place.gripX, place.gripY, place.z - (place.gripZ - place.z))
			input.gripR = vector.create(place.gripX, place.gripY, place.z - (place.gripZ - place.z))
			for _ = 1, 120 do
				body:step(1 / 60, input)
			end
			local name = entry[1] .. " on " .. shark
			-- the crotch
			local pv = rig.pelvis
			local crotch = body.wP[pv] + rotate(body.wX[pv], body.wY[pv], body.wZ[pv], rig.crotch)
			local sink = RiderConfig.SEAT_SINK * rig.legThick
			local miss = vector.magnitude(crotch - (seatP + vector.create(0, body.rise - sink, 0)))
			check(miss < 0.15 * rig.legThick + 0.25, name .. " sits on the seat: off by " .. miss)
			-- it sits up off a wide back only as far as its legs need
			check(body.rise <= 2 * rig.legThick, name .. " rises " .. body.rise)
			-- the legs: points along each thigh (past its root, which sits on the back) and shin keep clear of the back
			local worst = math.huge
			local function pivot(j)
				local J = rig.joints[j]
				return body.wP[J.p0] + rotate(body.wX[J.p0], body.wY[J.p0], body.wZ[J.p0], J.c0P)
			end
			for _, L in rig.legs do
				local hip = pivot(L.upper)
				local segments
				if rig.r6 then
					-- the block itself, top middle to far face's middle
					local p1 = rig.joints[L.upper].p1
					local top = body.wP[p1] + rotate(body.wX[p1], body.wY[p1], body.wZ[p1], vector.create(0, 1, 0))
					local tip = body.wP[p1] + rotate(body.wX[p1], body.wY[p1], body.wZ[p1], vector.create(0, -1, 0))
					segments = { { top, tip, 0.3 } }
				else
					local knee, ankle = pivot(L.mid), pivot(L.last)
					segments = { { hip, knee, 0.3 }, { knee, ankle, 0 } }
				end
				for _, s in segments do
					for k = 0, 10 do
						local t = s[3] + (1 - s[3]) * k / 10
						local p = s[1] + (s[2] - s[1]) * t - seatP
						if RiderBody.touches(place.shape, p.x, p.y, 0.3 * L.thick) then
							worst = math.min(worst, t)
						end
					end
				end
			end
			check(worst == math.huge, name .. ": a leg touches the back " .. tostring(worst) .. " of the way along")
			-- the hands
			if not rig.r6 then
				for _, L in rig.arms do
					local hand = rig.joints[L.last].p1
					local grip = if L.side < 0 then input.gripL else input.gripR
					local shoulder = body.wP[rig.joints[L.upper].p0]
						+ rotate(
							body.wX[rig.joints[L.upper].p0],
							body.wY[rig.joints[L.upper].p0],
							body.wZ[rig.joints[L.upper].p0],
							rig.joints[L.upper].c0P
						)
					local reachable = vector.magnitude(grip - shoulder) < L.whole * 0.99
					local miss = vector.magnitude(body.wP[hand] - grip)
					check(not reachable or miss < 0.05, name .. ": a hand misses its grip by " .. miss)
				end
			end
		end
	end
end)

test("no rider does the splits on any shark: astride, its thighs stay within 55° of straight down", function()
	local SharkSizes = Loader.require("src/shared/Swim/SharkSizes.luau")
	local worst, where = 0, ""
	local poses = {}
	for _, entry in RIGS do
		for _, shark in SharkSizes.order do
			local body, rig, place = seated(entry[2], shark)
			poses[body.pose] = (poses[body.pose] or 0) + 1
			local input = RiderBody.newInput()
			local seatP = vector.create(0, place.top, place.z)
			input.seatP, input.seatX, input.seatY, input.seatZ = seatP, X0, Y0, Z0
			input.gripL = vector.create(-place.gripX, place.gripY, place.z - (place.gripZ - place.z))
			input.gripR = vector.create(place.gripX, place.gripY, place.z - (place.gripZ - place.z))
			for _ = 1, 60 do
				body:step(1 / 60, input)
			end
			if body.pose == "astride" then
				for _, L in rig.legs do
					local J = rig.joints[L.upper]
					local hip = body.wP[J.p0] + rotate(body.wX[J.p0], body.wY[J.p0], body.wZ[J.p0], J.c0P)
					local p1 = J.p1
					local d = if rig.r6
						then rotate(body.wX[p1], body.wY[p1], body.wZ[p1], vector.create(0, -1, 0)) -- the block, along the shin
						else body.wP[rig.joints[L.mid].p1] - hip
					local out = math.asin(math.min(1, math.abs(d.x) / vector.magnitude(d)))
					if out > worst then
						worst, where = out, entry[1] .. " on " .. shark
					end
				end
			end
		end
	end
	check(worst < 55 * DEG, ("the widest thigh: %.0f° (%s)"):format(worst / DEG, where))
	check((poses.astride or 0) > 0 and (poses.forward or 0) > 0, "both astride and legs out are chosen somewhere")
end)

test("every pose keeps the legs clear of the back and holds on, on narrow, wide and flat sharks", function()
	for _, pose in { "astride", "forward", "kneel", "prone" } do
		for _, entry in RIGS do
			for _, shark in { "lemon-shark", "great-white", "angel-shark", "frilled-shark", "whale-shark" } do
				local body, rig, place = seated(entry[2], shark, 1, pose)
				local input = RiderBody.newInput()
				local seatP = vector.create(0, place.top, place.z)
				input.seatP, input.seatX, input.seatY, input.seatZ = seatP, X0, Y0, Z0
				input.gripL = vector.create(-place.gripX, place.gripY, place.z - (place.gripZ - place.z))
				input.gripR = vector.create(place.gripX, place.gripY, place.z - (place.gripZ - place.z))
				for _ = 1, 90 do
					body:step(1 / 60, input)
				end
				local name = ("%s %s on %s (as %s)"):format(pose, entry[1], shark, body.pose)
				local finite = true
				for j = 1, #body.tX do
					local t = body.tX[j]
					finite = finite and t.x == t.x and t.y == t.y and t.z == t.z
				end
				check(finite, name .. ": finite")
				-- the legs' far ends (knee and ankle, or an R6 leg's end) aren't inside the back
				for _, L in rig.legs do
					local ends = {}
					if rig.r6 then
						local p1 = rig.joints[L.upper].p1
						table.insert(
							ends,
							body.wP[p1] + rotate(body.wX[p1], body.wY[p1], body.wZ[p1], vector.create(0, -1, 0))
						)
					else
						table.insert(ends, body.wP[rig.joints[L.mid].p1])
						table.insert(ends, body.wP[rig.joints[L.last].p1])
					end
					for _, e in ends do
						local p = e - seatP
						check(
							not RiderBody.touches(place.shape, p.x, p.y, 0.15 * L.thick),
							name .. ": a leg is inside the back"
						)
					end
				end
			end
		end
	end
end)

-- Runs the rider along a path: pos(t) gives the seat; returns its pitch and roll, sampled every 1/60 s of time.
local function ride(spec, fps, seconds, pos, impactAt)
	local body = seated(spec, "lemon-shark")
	local input = RiderBody.newInput()
	local pitches, rolls = {}, {}
	local dt = 1 / fps
	local t = 0
	local nextSample = 0
	while t < seconds do
		t += dt
		local p, x, y, z = pos(t)
		input.seatP, input.seatX, input.seatY, input.seatZ = p, x or X0, y or Y0, z or Z0
		input.gripL = p + (x or X0) * -0.4 - (z or Z0) * 1.6
		input.gripR = p + (x or X0) * 0.4 - (z or Z0) * 1.6
		if impactAt and t >= impactAt and t - dt < impactAt then
			body:impact(Z0, 2)
		end
		body:step(dt, input)
		while nextSample <= t do
			table.insert(pitches, body.pitch)
			table.insert(rolls, body.roll)
			nextSample += 1 / 60
		end
	end
	return pitches, rolls
end

local R15 = r15Rig()

test("a boost kicking in jolts the torso back, then it leans into the boost", function()
	local accel = 60 -- studs/s², about 1.1 g
	local pitches = ride(R15, 60, 3, function(t)
		local s = math.max(0, t - 0.5)
		return vector.create(0, 0, -0.5 * accel * s * s)
	end)
	local rest = pitches[25]
	local least, settled = math.huge, pitches[#pitches]
	for i = 31, 60 do
		least = math.min(least, pitches[i])
	end
	check(least < rest - 4 * DEG, ("lags back: %.1f° from %.1f°"):format(least / DEG, rest / DEG))
	check(settled > rest + 2 * DEG, ("then leans in: %.1f° from %.1f°"):format(settled / DEG, rest / DEG))
end)

test("a sudden stop pitches it forward, in proportion to how hard", function()
	local function peak(speed)
		local pitches = ride(R15, 60, 2, function(t)
			-- swimming forward at `speed`, stopping dead over 0.05 s at 1 s
			local s = if t < 1
				then speed * t
				elseif t < 1.05 then speed * (1 + (t - 1) - (t - 1) ^ 2 / 0.1)
				else speed * 1.025
			return vector.create(0, 0, -s)
		end)
		local rest, most = pitches[55], -math.huge
		for i = 61, 100 do
			most = math.max(most, pitches[i])
		end
		return most - rest
	end
	local soft, hard = peak(8), peak(16)
	check(soft > 3 * DEG, ("a soft stop pitches it forward %.1f°"):format(soft / DEG))
	check(
		hard > soft * 1.4 and hard < soft * 2.6,
		("twice as hard, %.1f° against %.1f°"):format(hard / DEG, soft / DEG)
	)
end)

test("it leans into a turn", function()
	-- a circle to the right, radius 20 studs at 30 studs/s (45 studs/s² towards the centre), the seat turning with it
	local r, v = 20, 30
	local _, rolls = ride(R15, 60, 3, function(t)
		local a = v * t / r
		local p = vector.create(r - r * math.cos(a), 0, -r * math.sin(a))
		local forward = vector.create(math.sin(a), 0, -math.cos(a))
		local back = -forward
		local right = vector.create(math.cos(a), 0, math.sin(a))
		return p, right, Y0, back
	end)
	local late = rolls[#rolls]
	check(late > 5 * DEG, ("leans right into a right turn: %.1f°"):format(late / DEG))
end)

test("it moves alike at 30, 60 and 144 fps", function()
	local function path(t)
		local s = math.max(0, t - 0.3)
		return vector.create(math.sin(t * 3) * 2, math.sin(t * 5) * 0.5, -20 * s - 15 * s * s)
	end
	local a = ride(R15, 30, 2.5, path)
	local b = ride(R15, 60, 2.5, path)
	local c = ride(R15, 144, 2.5, path)
	local worst = 0
	for i = 1, math.min(#a, #b, #c) do
		worst = math.max(worst, math.abs(a[i] - b[i]), math.abs(c[i] - b[i]))
	end
	-- A frame learns of a push a frame late, so 30 fps jolts about 33 ms behind: 3.7° at most (2026-11-08), like the
	-- swimming body's 5° (SwimBehaviour.spec).
	check(worst < 4.5 * DEG, ("pitch within %.2f° of 60 fps"):format(worst / DEG))
end)

test("a huge knock or a teleport keeps it within its limits, and finite", function()
	for _, entry in RIGS do
		local body = seated(entry[2], "great-white")
		local input = RiderBody.newInput()
		local p = vector.create(0, 0, 0)
		for i = 1, 400 do
			-- a wild ride: jumps of 50 studs, flips, a knock every 50 frames
			if i % 37 == 0 then
				p += vector.create(50, -30, 20)
			end
			p += vector.create(math.sin(i) * 3, math.cos(i * 1.3) * 3, -2)
			local a = i * 0.3
			local x = vector.create(math.cos(a), math.sin(a), 0)
			local y = vector.create(-math.sin(a), math.cos(a), 0)
			input.seatP, input.seatX, input.seatY, input.seatZ = p, x, y, Z0
			input.gripL, input.gripR = p - Z0 * 1.5 - x * 0.4, p - Z0 * 1.5 + x * 0.4
			input.airborne = i % 90 > 60
			input.hold = (i % 120) / 120
			if i % 50 == 0 then
				body:impact(vector.create(0.6, 0.48, 0.64), 40)
			end
			body:step(1 / 60, input)
			check(body.pitch == body.pitch and body.roll == body.roll, entry[1] .. ": finite at frame " .. i)
			check(
				body.pitch <= RiderConfig.LEAN_FORWARD_MAX + 1e-9 and body.pitch >= -RiderConfig.LEAN_BACK_MAX - 1e-9,
				entry[1] .. ": pitch in its limits"
			)
			for j = 1, #body.tX do
				local t = body.tX[j]
				check(t.x == t.x and t.y == t.y and t.z == t.z, entry[1] .. ": joint finite")
			end
		end
	end
end)

test("in the air with no spin it waves its right arm overhead, and holding on keeps both hands down", function()
	local body, rig = seated(R15, "lemon-shark")
	local input = RiderBody.newInput()
	local p = vector.create(0, 0, 0)
	local v = vector.create(0, 30, -20)
	for _ = 1, 60 do
		p += v / 60
		v -= vector.create(0, RiderConfig.GRAVITY / 60, 0)
		frame(input, p)
		input.airborne = true
		body:step(1 / 60, input)
	end
	local right = rig.arms[2]
	local hand = body.wP[rig.joints[right.last].p1]
	local shoulder = body.wP[rig.joints[right.upper].p1]
	check(hand.y > shoulder.y + 0.5, ("the right hand is up: %.2f over the shoulder"):format(hand.y - shoulder.y))
	input.hold = 1
	for _ = 1, 60 do
		p += v / 60
		frame(input, p)
		body:step(1 / 60, input)
	end
	hand = body.wP[rig.joints[right.last].p1]
	check(vector.magnitude(hand - input.gripR) < 0.3, "holding on, it grips again")
end)

-- A seat turning about world `axis` at `rate` radians a second for `seconds`, then still: the rider after each frame.
local function spinAbout(axis, rate, seconds, after, each)
	local body, rig = seated(R15, "lemon-shark")
	local input = RiderBody.newInput()
	local t, angle = 0, 0
	while t < seconds + after do
		t += 1 / 60
		if t <= seconds then
			angle += rate / 60
		end
		local c, s = math.cos(angle), math.sin(angle)
		-- Rodrigues: each axis turned about `axis`
		local function turn(v)
			return v * c + vector.cross(axis, v) * s + axis * (vector.dot(axis, v) * (1 - c))
		end
		local x, y, z = turn(X0), turn(Y0), turn(Z0)
		input.seatP, input.seatX, input.seatY, input.seatZ = vector.create(0, 0, -10 * t), x, y, z
		input.gripL = input.seatP - z * 1.6 - x * 0.4
		input.gripR = input.seatP - z * 1.6 + x * 0.4
		body:step(1 / 60, input)
		each(t, body, rig)
	end
end

test("it looks into a turn", function()
	local most = 0
	spinAbout(Y0, -1.5, 1.5, 0, function(_, body)
		most = math.max(most, body.headYaw)
	end)
	check(most > 15 * DEG, ("its head turns right into a right turn: %.1f°"):format(most / DEG))
end)

test("a fast roll flings its legs out while its hands hold on, and leaves it dizzy", function()
	local flung, held = 0, 0
	local spreadAtRest, spreadSpinning = nil, 0
	local rolls = {}
	spinAbout(-Z0, 12, 2, 1.5, function(t, body, rig)
		local feet = {}
		for i, L in rig.legs do
			feet[i] = body.wP[rig.joints[L.last].p1]
		end
		-- how far apart the feet are, across the seat
		local spread = math.abs(vector.dot(feet[2] - feet[1], body.lastX))
		if t < 0.05 then
			spreadAtRest = spread
		end
		if t > 0.5 and t < 2 then
			flung = math.max(flung, body.fling)
			held = math.max(held, body.hold)
			spreadSpinning = math.max(spreadSpinning, spread)
		end
		if t > 2.3 then
			table.insert(rolls, body.headRoll)
		end
	end)
	check(flung > 0.8, ("its legs fly out: %.2f"):format(flung))
	check(held > 0.8, ("it holds on: %.2f"):format(held))
	check(spreadSpinning > spreadAtRest * 1.2, ("its feet spread: %.2f from %.2f"):format(spreadSpinning, spreadAtRest))
	local lo, hi = math.huge, -math.huge
	for _, r in rolls do
		lo, hi = math.min(lo, r), math.max(hi, r)
	end
	check(hi - lo > 4 * DEG, ("its head wobbles after: %.1f°"):format((hi - lo) / DEG))
end)

test(
	"a rider is drawn at REF_SCALE on the starter, keeps it on small sharks, shrinks on tiny ones and grows slowly",
	function()
		local ref = RiderConfig.REF_SCALE
		check(RiderBody.scaleFor(7.9, 5) == ref, "the starter")
		check(RiderBody.scaleFor(6.5, 5) == ref, "a small shark")
		check(math.abs(RiderBody.scaleFor(4, 3) - ref * 4 / 6) < 1e-9, "a tiny one carries it in proportion")
		check(
			math.abs(RiderBody.scaleFor(79, 5) - ref * math.sqrt(10)) < 1e-9,
			"a megalodon: the square root of ten as much"
		)
		check(RiderBody.scaleFor(5, 7) * 7 <= 0.8 * 5 + 1e-9, "never taller than 0.8 of the shark")
	end
)

-- Seating again (wiki/systems/riders.md, Seated seldom). A rider's legs are wrapped for a back of one size; as its
-- shark grows its seat, its grips and the back's shape are scaled with the body and its legs keep their wrap until the
-- body is RESEAT_STEP from the size they were wrapped for.

-- A rig's spec at `s` times its size, as an avatar scaled with Model:ScaleTo reads.
local function scaledSpec(spec, s)
	local joints = {}
	for i, j in spec.joints do
		local c0, c1 = table.clone(j.c0), table.clone(j.c1)
		for k = 1, 3 do
			c0[k] *= s
			c1[k] *= s
		end
		joints[i] = { name = j.name, part0 = j.part0, part1 = j.part1, c0 = c0, c1 = c1 }
	end
	local sizes = {}
	for name, v in spec.sizes do
		sizes[name] = v * s
	end
	return { rig = spec.rig, joints = joints, sizes = sizes }
end

-- A rider's rig at the size it's drawn on `shark` grown `grown` times its build, and that shark's seat data.
local function riderFor(spec, shark, grown)
	local SharkSizes = Loader.require("src/shared/Swim/SharkSizes.luau")
	local built = RiderBody.measure(spec)
	local scale = RiderBody.scaleFor((SharkSizes.length(shark) or 7.9) * grown, built.height)
	return RiderBody.measure(scaledSpec(spec, scale)), scale, SharkSeats[shark]
end

local function poseOf(shark)
	local override = RiderConfig.SPECIES[shark]
	return if override then override.pose else nil
end

-- Sits a seated body still on its seat for a second and a half.
local function sit(body, seatP, gripX, gripY, gripAhead)
	local input = RiderBody.newInput()
	input.seatP, input.seatX, input.seatY, input.seatZ = seatP, X0, Y0, Z0
	input.gripL = vector.create(-gripX, gripY, seatP.z - gripAhead)
	input.gripR = vector.create(gripX, gripY, seatP.z - gripAhead)
	for _ = 1, 90 do
		body:step(1 / 60, input)
	end
end

test(
	"carried a RESEAT_STEP from the size its legs were wrapped for, no knee, ankle or R6 leg end is inside the back",
	function()
		local SharkSizes = Loader.require("src/shared/Swim/SharkSizes.luau")
		local step = RiderConfig.RESEAT_STEP
		check(step > 0.04 and step < 0.06, "a growth step of 4% stays inside RESEAT_STEP: " .. step)
		local rides, worstShape, worstSeat = 0, 0, 0
		for r, entry in RIGS do
			for s, shark in SharkSizes.order do
				-- (built size and grown, by turns, so every shark is ridden at both by some rig)
				local grown = if (r + s) % 2 == 0 then 1 else 2.3
				local rig, scale, data = riderFor(entry[2], shark, grown)
				for _, way in { 1, -1 } do
					-- wrapped for the body at `grown`, drawn on it a step bigger or smaller
					local ratio = (1 + step) ^ way
					local place = RiderSeat.place(data, grown, rig)
					local body = RiderBody.new(rig, place.shape, scale, 1, poseOf(shark))
					RiderSeat.grips(data, grown, place, rig, body.pose)
					body:resize(ratio)
					local seatP = vector.create(0, place.top * ratio, place.z * ratio)
					sit(body, seatP, place.gripX * ratio, place.gripY * ratio, (place.gripZ - place.z) * ratio)
					-- the back as it truly is at that size: the scaled seat and shape are it
					local truth = RiderSeat.place(data, grown * ratio, rig)
					local thick = rig.legThick
					worstSeat =
						math.max(worstSeat, vector.magnitude(seatP - vector.create(0, truth.top, truth.z)) / thick)
					for h = 1, #truth.shape.dy do
						worstShape = math.max(
							worstShape,
							math.abs(truth.shape.dy[h] - body.shape.dy[h]) / thick,
							math.abs(truth.shape.x[h] - body.shape.x[h]) / thick
						)
					end
					rides += 1
					if body.pose == "prone" then
						continue -- lying down, its legs are laid on the back as it is every frame: nothing is carried
					end
					local name = ("%s on %s x%.1f, drawn %+.1f%%"):format(entry[1], shark, grown, 100 * (ratio - 1))
					for _, L in rig.legs do
						local ends = {}
						if rig.r6 then
							local p1 = rig.joints[L.upper].p1
							table.insert(
								ends,
								body.wP[p1]
									+ rotate(body.wX[p1], body.wY[p1], body.wZ[p1], vector.create(0, -L.half, 0))
							)
						else
							table.insert(ends, body.wP[rig.joints[L.mid].p1])
							table.insert(ends, body.wP[rig.joints[L.last].p1])
						end
						for _, e in ends do
							local p = e - vector.create(0, truth.top, truth.z)
							check(
								not RiderBody.touches(truth.shape, p.x, p.y, 0.15 * L.thick),
								name .. ": a leg is inside the back"
							)
						end
					end
				end
			end
		end
		check(worstSeat < 0.02, ("the scaled seat is %.4f leg thicknesses from a fresh one"):format(worstSeat))
		check(worstShape < 0.02, ("the scaled back is %.4f leg thicknesses from a fresh one"):format(worstShape))
		print(
			("     %d rides; the scaled seat within %.4f and the scaled back within %.4f leg thicknesses of fresh ones"):format(
				rides,
				worstSeat,
				worstShape
			)
		)
	end
)

test("seated again in place, its legs are a new rider's and everything it was doing carries on", function()
	for _, entry in { RIGS[1], RIGS[2], RIGS[5] } do
		local rig, scale, data = riderFor(entry[2], "great-white", 1)
		local place = RiderSeat.place(data, 1, rig)
		local body = RiderBody.new(rig, place.shape, scale, 7, nil)
		RiderSeat.grips(data, 1, place, rig, body.pose)
		-- mid-ride: boosting, turning, a cheer under way
		local input = RiderBody.newInput()
		local p = vector.create(0, place.top, place.z)
		for i = 1, 45 do
			p += vector.create(0.2 * math.sin(i * 0.2), 0, -0.6 - 0.01 * i)
			input.seatP, input.seatX, input.seatY, input.seatZ = p, X0, Y0, Z0
			input.gripL, input.gripR = p + vector.create(-0.4, 0, -1.6), p + vector.create(0.4, 0, -1.6)
			input.boost, input.speed = 1, 0.9
			body:step(1 / 60, input)
		end
		body:cheer()
		local keys =
			{ "pitch", "pitchV", "roll", "rollV", "headYaw", "crouch", "hold", "cheerLeft", "time", "fresh", "warm" }
		local before = {}
		for _, key in keys do
			before[key] = body[key]
		end
		local vel = body.vel
		-- its shark has grown 9%
		local bigger = RiderSeat.place(data, 1.09, rig)
		body:reseat(bigger.shape, nil)
		for _, key in keys do
			check(body[key] == before[key], entry[1] .. ": its " .. key .. " changed as it was seated again")
		end
		check(body.vel == vel and body.fresh == false, entry[1] .. ": it isn't started afresh")
		local fresh = RiderBody.new(rig, bigger.shape, scale, 7, nil)
		local worst = math.abs(fresh.rise - body.rise)
		for _, key in { "kneeRelax", "footRelax", "kneeTight", "footTight" } do
			for i = 1, 2 do
				worst = math.max(worst, vector.magnitude(fresh[key][i] - body[key][i]))
			end
		end
		check(worst == 0 and fresh.pose == body.pose, entry[1] .. ": its legs aren't a new rider's: off by " .. worst)
		-- and the next frame is an ordinary one: no jolt back to its rest lean
		p += vector.create(0, 0, -1)
		input.seatP = p
		body:step(1 / 60, input)
		check(
			math.abs(body.pitch - before.pitch) < 3 * DEG,
			("%s: its lean jumped %.1f° as it was seated again"):format(
				entry[1],
				math.abs(body.pitch - before.pitch) / DEG
			)
		)
	end
end)

test("a rider is seated again only as its shark outgrows RESEAT_STEP: never for a step and back", function()
	local EatConfig = Loader.require("src/shared/Eating/EatConfig.luau")
	local Growth = Loader.require("src/shared/Eating/Growth.luau")
	local step = RiderConfig.RESEAT_STEP
	check(RiderSeat.wrapFor(1, 1.04) == 1.04, "wrapped for where it's going, when that's near")
	check(math.abs(RiderSeat.wrapFor(1, 1.5) - (1 + step)) < 1e-12, "and a step towards it when it's far")
	check(math.abs(RiderSeat.wrapFor(1, 0.5) - 1 / (1 + step)) < 1e-12, "either way")
	check(not RiderSeat.outgrown(1 + step, 1) and not RiderSeat.outgrown(1, 1 + step), "a step off isn't outgrown")
	check(RiderSeat.outgrown(1.05, 1) and RiderSeat.outgrown(1, 1.05), "past a step is")
	-- A shark's drawn length eases to each new Length and its body is rescaled as SharkLooks rescales it; the rider
	-- follows as RiderLooks has it. `steps`: the growth steps it's on, one after another, each given time to arrive.
	local function ride(steps: { number }): (number, number, number)
		local base = 7.9
		local grow = EatConfig.MAX_SCALE ^ (1 / EatConfig.GROWTH_STEPS)
		local length, rate, scaled = base * grow ^ steps[1], 0, base * grow ^ steps[1]
		local wrapped = RiderSeat.wrapFor(scaled / base, scaled / base)
		local seats, worst, atRest = 0, 0, 0
		for i = 2, #steps do
			local goal = base * grow ^ steps[i]
			for _ = 1, 150 do
				length, rate = Growth.easeLength(length, rate, goal, 1 / 60)
				if length == goal or math.abs(length - scaled) >= EatConfig.GROW_SCALE_STEP * scaled then
					scaled = length
				end
				local k = scaled / base
				if RiderSeat.outgrown(k, wrapped) then
					wrapped = RiderSeat.wrapFor(k, k * goal / scaled)
					seats += 1
				end
				worst = math.max(worst, RiderSeat.apart(k, wrapped))
			end
			check(length == goal, "it arrives at each length")
			atRest = math.max(atRest, RiderSeat.apart(scaled / base, wrapped))
		end
		return seats, worst, atRest
	end
	local hover = { 6 }
	for _ = 1, 10 do
		table.insert(hover, 7)
		table.insert(hover, 6)
	end
	local seats, worst = ride(hover)
	check(seats == 0, "eating a step and starving it off, ten times: seated again " .. seats .. " times")
	check(worst <= step + 1e-6, "and never further from its wrap than a step: " .. worst)
	local up, down = {}, {}
	for n = 0, EatConfig.GROWTH_STEPS do
		table.insert(up, n)
		table.insert(down, EatConfig.GROWTH_STEPS - n)
	end
	local grew, worstUp, restUp = ride(up)
	local shrank, worstDown, restDown = ride(down)
	check(
		grew == EatConfig.GROWTH_STEPS / 2 and shrank == EatConfig.GROWTH_STEPS / 2,
		("growing all %d steps one at a time seats it again %d times, shrinking %d"):format(
			EatConfig.GROWTH_STEPS,
			grew,
			shrank
		)
	)
	check(math.max(worstUp, worstDown) <= step + 1e-6, "never further from its wrap than a step on the way")
	check(
		math.max(restUp, restDown) < 0.041,
		"and at rest within one growth step of it: " .. math.max(restUp, restDown)
	)
	local jumped, worstJump, restJump = ride({ 4, 12, 3 })
	check(
		jumped >= 2 and jumped <= 8,
		"eight steps in one bite and nine lost at once: seated again " .. jumped .. " times"
	)
	check(worstJump <= step + 1e-6 and restJump <= step + 1e-6, "still within a step throughout: " .. worstJump)
	print(
		("     a step and back: 0 seats; %d steps up %d seats, down %d; a jump of 8 and a drop of 9: %d seats"):format(
			EatConfig.GROWTH_STEPS,
			grew,
			shrank,
			jumped
		)
	)
end)

test(
	"a back too broad to straddle is given up on at KNEEL_RISE, and astride by name still looks all the way up",
	function()
		local SharkSizes = Loader.require("src/shared/Swim/SharkSizes.luau")
		local higher = 0
		for _, entry in RIGS do
			for _, shark in SharkSizes.order do
				local rig = RiderBody.measure(entry[2])
				local place = RiderSeat.place(SharkSeats[shark], 1, rig)
				local auto = RiderBody.new(rig, place.shape, 1, 1, nil)
				local limit = RiderConfig.KNEEL_RISE * rig.legThick
				check(
					auto.pose ~= "astride" or auto.rise <= limit,
					("%s on %s sits astride %.2f up, past KNEEL_RISE"):format(entry[1], shark, auto.rise)
				)
				local asked = RiderBody.new(rig, place.shape, 1, 1, "astride")
				check(asked.pose == "astride", "asked for, it's astride")
				if auto.pose == "astride" then
					check(asked.rise == auto.rise, entry[1] .. " on " .. shark .. ": the same rise either way")
				elseif asked.rise > limit then
					higher += 1
				end
			end
		end
		check(higher > 0, "somewhere astride by name sits higher than the automatic choice would look")
	end
)

test("a rider's step leaves no garbage", function()
	for _, entry in { RIGS[1], RIGS[2] } do
		local body = seated(entry[2], "lemon-shark", 0.7)
		local input = RiderBody.newInput()
		frame(input, vector.create(0, 0, 0))
		for _ = 1, 60 do
			body:step(1 / 60, input)
		end
		-- (no collection can be asked for here: the most any burst of steps grows the heap, which a collection in the
		-- middle of one can only make smaller. A function made in every step was 176 bytes of it.)
		local most = 0
		for burst = 1, 8 do
			local before = collectgarbage("count")
			for i = 1, 250 do
				frame(input, vector.create(0, 0, -0.3 * (i + 250 * burst)))
				input.boost = if i % 100 > 60 then 1 else 0
				body:step(1 / 60, input)
			end
			most = math.max(most, (collectgarbage("count") - before) * 1024 / 250)
		end
		check(most < 16, ("%s: a step leaves %.0f bytes"):format(entry[1], most))
	end
end)
