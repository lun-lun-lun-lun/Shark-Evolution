--!nocheck
-- Behaviour specs for the swimming body (wiki/systems/animation.md, Tests), measured on the real rigs in the units the
-- research uses (reports/Shark swimming in life and games.md): the body follows the head's path and settles after a
-- snap turn at any frame rate, swims the same path alike at 30, 60 and 120 fps, holds each style's wavelength, tail
-- sweep and Strouhal number, side-swims and shoots its jaws where a shark should, and every move on every shark stays
-- finite. TL is total length, snout to the farthest tail tip; L the body's length, snout to the tail base.

local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local SwimBody = Loader.require("src/shared/Swim/SwimBody.luau")
local SwimConfig = Loader.require("src/shared/Swim/SwimConfig.luau")
local SharkRigs = Loader.require("src/shared/Swim/SharkRigs.luau")

local DEG = math.pi / 180
local UP = vector.create(0, 1, 0)
local FPS = { 30, 60, 120 }

local function make(name: string)
	return SwimBody.new(SharkRigs[name].bones, SwimConfig.profileFor(name))
end

local function norm(v)
	return v / vector.magnitude(v)
end

local function facing(forward, up)
	return SwimBody.frameQuat(forward, norm(up - forward * vector.dot(up, forward)))
end

-- Segment s's direction, snout to tail (1 Head ... 7 Tail).
local function seg(body, s)
	return norm(body.X[s + 1] - body.X[s])
end

-- The angle from a to b about world up, in degrees.
local function yawBetween(a, b): number
	return math.atan2(vector.dot(vector.cross(a, b), UP), vector.dot(a, b)) / DEG
end

-- A driven bone's drawn tail: its head plus its rest vector carried by its change.
local function tipOf(body, rig, name: string)
	local i = body.index[name]
	local o = 4 * (i - 1)
	local b = rig.bones[name]
	local rest = vector.create(b.tail[1] - b.head[1], b.tail[2] - b.head[2], b.tail[3] - b.head[3])
	return body.headPos[i]
		+ SwimBody.rotate(body.outQ[o + 1], body.outQ[o + 2], body.outQ[o + 3], body.outQ[o + 4], rest)
end

local function finite(body): boolean
	for _, x in body.outQ do
		if x ~= x or math.abs(x) == math.huge then
			return false
		end
	end
	for _, h in body.headPos do
		for _, x in { h.x, h.y, h.z } do
			if x ~= x or math.abs(x) == math.huge then
				return false
			end
		end
	end
	return true
end

-- A steady circle of radius R body lengths at U body lengths a second: how much the body bends from the chest to the
-- tail segment, as a share of how much the path turns over the same stretch.
local function follow(name: string, U: number, R: number, dt: number): number
	local body = make(name)
	local L = body.length
	local w = U / R
	local function lead(t)
		local a = w * t
		local pos = vector.create(R * L * math.sin(a), 0, R * L * math.cos(a) - R * L)
		return pos, facing(vector.create(math.cos(a), 0, -math.sin(a)), UP)
	end
	local pos, qx, qy, qz, qw = lead(0)
	body:reset(pos, qx, qy, qz, qw)
	local sum, n = 0, 0
	for i = 1, math.floor(14 / dt + 0.5) do
		local t = i * dt
		pos, qx, qy, qz, qw = lead(t)
		body:step(dt, pos, qx, qy, qz, qw, U, 0)
		if t > 10 then
			sum += math.abs(yawBetween(seg(body, 2), seg(body, 7)))
			n += 1
		end
	end
	local len = body.len
	local arc = 0.5 * len[2] + len[3] + len[4] + len[5] + len[6] + 0.5 * len[7]
	return 100 * (sum / n) * DEG / (arc / (R * L))
end

-- A 90° heading change in 0.2 s at 1 body length a second: seconds until the tail segment stays within 5° of the new
-- heading.
local function settle(name: string, dt: number): number
	local body = make(name)
	local L = body.length
	local px, pz, last, heading = 0, 0, 0, 0
	local function lead(t)
		heading = if t < 3 then 0 else math.min(1, (t - 3) / 0.2) * 90 * DEG
		px += math.sin(heading) * L * (t - last)
		pz += math.cos(heading) * L * (t - last)
		last = t
		return vector.create(px, 0, pz), facing(vector.create(math.sin(heading), 0, math.cos(heading)), UP)
	end
	local pos, qx, qy, qz, qw = lead(0)
	body:reset(pos, qx, qy, qz, qw)
	local lastOut = 0 -- the last time the tail was more than 5° off
	for i = 1, math.floor(9 / dt + 0.5) do
		local t = i * dt
		pos, qx, qy, qz, qw = lead(t)
		body:step(dt, pos, qx, qy, qz, qw, 1, 0)
		if t >= 3 then
			local back = vector.create(-math.sin(heading), 0, -math.cos(heading))
			if math.abs(yawBetween(back, seg(body, 7))) >= 5 then
				lastOut = t - 3
			end
		end
	end
	return lastOut
end

test("the body follows its head's path round a tight circle at any frame rate", function()
	for _, name in { "great-white", "lemon-shark", "frilled-shark", "megalodon" } do
		local got = {}
		for _, fps in FPS do
			local f = follow(name, 1, 0.5, 1 / fps)
			table.insert(got, string.format("%d fps %.0f%%", fps, f))
			check(f >= 80 and f <= 120, string.format("%s at %d fps follows %.0f%% of the path", name, fps, f))
		end
		print(string.format("     %s, radius 0.5 L at 1 L/s: %s", name, table.concat(got, ", ")))
	end
end)

test("after a snap turn the tail settles within a second and a half at any frame rate", function()
	for _, name in { "great-white", "lemon-shark", "frilled-shark", "megalodon" } do
		local got = {}
		for _, fps in FPS do
			local s = settle(name, 1 / fps)
			table.insert(got, string.format("%d fps %.2f s", fps, s))
			check(s < 1.6, string.format("%s at %d fps settles in %.2f s", name, fps, s))
		end
		print(string.format("     %s, 90° in 0.2 s: within 5° from %s", name, table.concat(got, ", ")))
	end
end)

test("one path swum at 30, 60 and 120 fps lands on the same pose", function()
	local BONES = { "Tail", "Spine3", "PectoralL", "TailUpper", "Dorsal" }
	local function run(name, fps)
		local rig = SharkRigs[name]
		local body = make(name)
		local L = body.length
		local dt = 1 / fps
		local function P(t)
			return vector.create(0.6 * L * math.sin(1.3 * t), 0.25 * L * math.sin(2.1 * t), 0.6 * L * math.cos(0.9 * t))
		end
		local function lead(t)
			local v = P(t + 1e-3) - P(t - 1e-3)
			local qx, qy, qz, qw = facing(norm(v), UP)
			return P(t), qx, qy, qz, qw, vector.magnitude(v) / 2e-3 / L, if t > 1.5 and t < 2.6 then 1 else 0
		end
		local pos, qx, qy, qz, qw = lead(0)
		body:reset(pos, qx, qy, qz, qw)
		local samples = {}
		local every = fps // 2
		for i = 1, 6 * fps do
			local speed, boost
			pos, qx, qy, qz, qw, speed, boost = lead(i * dt)
			body:step(dt, pos, qx, qy, qz, qw, speed, boost)
			if i % every == 0 then
				local dirs = {}
				for _, bone in BONES do
					dirs[bone] = norm(tipOf(body, rig, bone) - body.headPos[body.index[bone]])
				end
				table.insert(samples, dirs)
			end
		end
		return samples
	end
	for _, name in { "great-white", "frilled-shark" } do
		local base = run(name, 60)
		local worst = {}
		for _, fps in { 30, 120 } do
			local other = run(name, fps)
			local w = 0
			for i, dirs in base do
				for bone, d in dirs do
					w = math.max(w, math.acos(math.clamp(vector.dot(d, other[i][bone]), -1, 1)) / DEG)
				end
			end
			worst[fps] = w
			check(w < 8, string.format("%s at %d fps lands %.1f° from 60 fps", name, fps, w))
		end
		print(
			string.format(
				"     %s: worst bone direction from 60 fps, 30 fps %.1f°, 120 fps %.1f°",
				name,
				worst[30],
				worst[120]
			)
		)
	end
end)

-- A straight swim along +Z: the beat, the tail tip's sweep, the rear body's wavelength and the Strouhal number.
local function straight(name: string, U: number)
	local rig = SharkRigs[name]
	local body = make(name)
	local L, TL = body.length, body.TL
	body:reset(vector.create(0, 0, 0), 0, 0, 0, 1)
	-- The farthest tail tip.
	local tipName, tipX = "TailUpper", -1
	for _, f in body.fins do
		if f.x1 > tipX then
			tipName, tipX = body.names[f.index], f.x1
		end
	end
	local xs = { 0, body.xj[3], body.xj[4], body.xj[5], body.xj[6], body.xj[7], body.xj[8], tipX }
	local points = {
		function()
			return tipOf(body, rig, "Head")
		end,
		function()
			return body.headPos[body.index.Chest]
		end,
	}
	for _, bone in { "Spine1", "Spine2", "Spine3", "Spine4", "Tail", tipName } do
		table.insert(points, function()
			return tipOf(body, rig, bone)
		end)
	end
	local dt, t = 1 / 60, 0
	for _ = 1, 8 * 60 do
		t += dt
		body:step(dt, vector.create(0, 0, U * L * t), 0, 0, 0, 1, U, 0)
	end
	local hz = body.hz
	local period = math.max(4, math.floor(hz * 6 + 0.5)) / hz
	local acc = {}
	for k = 1, #points do
		acc[k] = { s = 0, c = 0, lo = math.huge, hi = -math.huge }
	end
	local t0 = t
	for _ = 1, math.floor(period / dt + 0.5) do
		t += dt
		body:step(dt, vector.create(0, 0, U * L * t), 0, 0, 0, 1, U, 0)
		local w = 2 * math.pi * hz * (t - t0)
		for k, point in points do
			local x = point().x / TL
			local a = acc[k]
			a.s += x * math.sin(w) * dt
			a.c += x * math.cos(w) * dt
			a.lo = math.min(a.lo, x)
			a.hi = math.max(a.hi, x)
		end
	end
	-- The wavelength from the phase gradient over the rear body (Spine1's end to the tail base).
	local phases = {}
	for k = 3, 7 do
		table.insert(phases, math.atan2(acc[k].c, acc[k].s))
	end
	for k = 2, #phases do
		local d = phases[k] - phases[k - 1]
		while d > math.pi do
			d -= 2 * math.pi
		end
		while d < -math.pi do
			d += 2 * math.pi
		end
		phases[k] = phases[k - 1] + d
	end
	local wavelength = math.abs(2 * math.pi * (xs[7] - xs[3]) / (phases[5] - phases[1]))
	local sweep = acc[8].hi - acc[8].lo
	local speedTL = U * L / TL
	local cap = SwimConfig.BEAT.MAX_HZ * body.clock
	return { hz = hz, cap = cap, sweep = sweep, wavelength = wavelength, strouhal = hz * sweep / speedTL }
end

test("each swim style holds its wavelength, a steady tail sweep and a real Strouhal number", function()
	for _, name in { "great-white", "lemon-shark", "bonnethead", "nurse-shark", "frilled-shark", "whale-shark" } do
		local style = SwimConfig.profileFor(name).style
		for _, U in { 1, 1.6 } do
			local r = straight(name, U)
			local capped = r.hz >= r.cap * 0.999
			print(
				string.format(
					"     %s at %.1f L/s: beat %.2f Hz%s, wavelength %.2f TL (style %.2f), tip sweep %.2f TL, Strouhal %.2f",
					name,
					U,
					r.hz,
					if capped then " (its size's cap)" else "",
					r.wavelength,
					style.wavelength,
					r.sweep,
					r.strouhal
				)
			)
			check(
				math.abs(r.wavelength / style.wavelength - 1) < 0.05,
				string.format(
					"%s at %.1f L/s: wavelength %.3f TL against %.3f",
					name,
					U,
					r.wavelength,
					style.wavelength
				)
			)
			check(
				r.sweep >= 0.15 and r.sweep <= 0.27,
				string.format("%s at %.1f L/s: tip sweep %.3f TL", name, U, r.sweep)
			)
			-- Below its cap the beat follows the speed, holding the Strouhal number in the real band. A big shark swum
			-- faster than its tempo allows beats at its cap instead, so it strides further and the number falls.
			if capped then
				check(
					math.abs(r.hz - r.cap) < 1e-6,
					string.format("%s at %.1f L/s: beat %.3f Hz over its cap", name, U, r.hz)
				)
			else
				check(
					r.strouhal >= 0.18 and r.strouhal <= 0.45,
					string.format("%s at %.1f L/s: Strouhal %.3f", name, U, r.strouhal)
				)
			end
		end
	end
end)

-- The user, 2026-11-13: "Fix animation choppiness happens on shark when spinning horizontally for too long". A spin
-- held in the air winds up to 4 times its shark's base rate and curls the body into a wheel (SharkLooks: from 1.3
-- times the base rate to all of 150 degrees at 3.5 times, easing at 6 a second). Without its fins held to their pose
-- there, a spin past their ring drove them to their limit, where they chattered every frame: up to 40 times rougher
-- than a calm spin at 144 frames a second. This holds the roughest bone at 3 and 4 times the base rate within a
-- calm spin's roughness, at 60 and 144 frames a second.
test("a held spin curled into its wheel stays smooth at 60 and 144 frames a second", function()
	local function lengthOf(bones)
		local low, high = math.huge, -math.huge
		for _, b in bones do
			for _, p in { b.head, b.tail } do
				low, high = math.min(low, p[3]), math.max(high, p[3])
			end
		end
		return high - low
	end
	-- The roughest any bone moves frame to frame in the spin's own frame, over the second half of 6 s, as the second
	-- difference of its place over the body's length, scaled to 60 frames a second.
	local function roughness(name: string, spun: number, fps: number): number
		local bones = SharkRigs[name].bones
		local studs = lengthOf(bones)
		local body = SwimBody.new(bones, SwimConfig.profileFor(name), { length = studs })
		local rate = spun * 7.5 * (studs / 7.9) ^ -0.3 -- MovementConfig AIR_ROLL_RATE, scaled like the turn rate
		local dt = 1 / fps
		local angle, wheel = 0, 0
		local pos = vector.create(0, 0, 0)
		body:reset(pos, 0, 0, 0, 1)
		local prev, prev2
		local worst = 0
		local n = math.floor(6 * fps + 0.5)
		for f = 1, n do
			angle += rate * dt
			local qz, qw = math.sin(angle / 2), math.cos(angle / 2)
			pos += vector.create(0, 0, 1.5 * studs * dt)
			local goal = math.rad(150) * math.clamp((spun - 1.3) / (3.5 - 1.3), 0, 1)
			wheel += (goal - wheel) * (1 - math.exp(-6 * dt))
			body.wheel = wheel
			body:step(dt, pos, 0, 0, qz, qw, 1.5, 0, 0)
			local now = {}
			for i, h in body.headPos do
				now[i] = SwimBody.rotate(0, 0, -qz, qw, h - pos) / studs
			end
			if prev2 and f > n / 2 then
				for i = 1, #now do
					worst = math.max(worst, vector.magnitude(now[i] - 2 * prev[i] + prev2[i]))
				end
			end
			prev2, prev = prev, now
		end
		return worst * (fps / 60) ^ 2
	end
	for _, name in { "lemon-shark", "great-white", "megalodon" } do
		local calm = roughness(name, 1, 60)
		for _, spun in { 3, 4 } do
			for _, fps in { 60, 144 } do
				local r = roughness(name, spun, fps)
				check(
					r <= 1.5 * calm,
					string.format("%s at %g times, %d fps: %.4f against a calm spin's %.4f", name, spun, fps, r, calm)
				)
			end
		end
	end
end)

test("the great hammerhead rolls onto its side after a few quiet seconds of cruising", function()
	local body = make("great-hammerhead")
	local L = body.length
	body:reset(vector.create(0, 0, 0), 0, 0, 0, 1)
	local t = 0
	for _ = 1, 20 * 60 do
		t += 1 / 60
		body:step(1 / 60, vector.create(0, 0, L * t), 0, 0, 0, 1, 1, 0)
	end
	local roll = math.abs(body.sideRoll) / DEG
	print(string.format("     after 20 s straight: rolled %.0f° onto its side", roll))
	check(roll > 40 and roll < 60, string.format("rolled %.0f°", roll))
end)

test("the goblin shark's slingshot shoots its jaws about a tenth of its length forward", function()
	local body = make("goblin-shark")
	local L = body.length
	body:reset(vector.create(0, 0, 0), 0, 0, 0, 1)
	body:play("slingshot", 1)
	local most, t = 0, 0
	while body.move do
		t += 1 / 60
		body:step(1 / 60, vector.create(0, 0, L * t), 0, 0, 0, 1, 0.5, 0)
		most = math.max(most, vector.magnitude(body.jawShift) / body.TL)
	end
	print(
		string.format(
			"     jaws out by %.3f TL at most; back by the end: %s",
			most,
			tostring(vector.magnitude(body.jawShift) < 1e-6)
		)
	)
	check(most > 0.08 and most < 0.1, string.format("jaws out by %.3f TL", most))
	check(vector.magnitude(body.jawShift) < 1e-6 * body.TL, "the jaws come back")
end)

test("every move on every shark stays finite", function()
	local names = {}
	for name in SharkRigs do
		table.insert(names, name)
	end
	table.sort(names)
	local played = 0
	for _, name in names do
		local profile = SwimConfig.profileFor(name)
		local moves = table.clone(SwimConfig.BASIC_MOVES)
		if not table.find(moves, profile.special) then
			table.insert(moves, profile.special)
		end
		for _, move in moves do
			local body = make(name)
			local L = body.length
			body:reset(vector.create(0, 0, 0), 0, 0, 0, 1)
			local t, ok = 0, true
			local frames = math.floor((SwimConfig.MOVES[move] * body.moveScale + 1) * 60)
			for i = 1, frames do
				t += 1 / 60
				if i == 10 then
					body:play(move)
				end
				body:step(1 / 60, vector.create(0, 0, L * t), 0, 0, 0, 1, 1, 0)
				ok = ok and finite(body)
			end
			played += 1
			check(ok, string.format("%s's %s left a broken number", name, move))
		end
	end
	print(string.format("     %d moves on %d sharks", played, #names))
end)

-- A swimmer going straight on a steady 60 Hz, and how far its pose moved each frame: the biggest change in any driven
-- bone's rotation, as a quaternion component, so a pose that snaps shows however briefly it does.
local function swimmer(name: string, boost: number?)
	local body = make(name)
	local x = 0
	local speed = 3 * body.TL
	local before = table.create(#body.outQ, 0)
	body:reset(vector.create(0, 0, 0), 0, 0, 0, 1)
	local function frame(): number
		table.move(body.outQ, 1, #body.outQ, 1, before)
		x += speed / 60
		body:step(1 / 60, vector.create(0, 0, x), 0, 0, 0, 1, speed / body.length, boost or 0, 0)
		local worst = 0
		for i = 1, #before, 4 do
			local same, flipped = 0, 0
			for c = 0, 3 do
				same = math.max(same, math.abs(body.outQ[i + c] - before[i + c]))
				flipped = math.max(flipped, math.abs(body.outQ[i + c] + before[i + c]))
			end
			worst = math.max(worst, math.min(same, flipped))
		end
		return worst
	end
	for _ = 1, 90 do
		frame()
	end
	return body, frame
end

test("a bite during a spin cuts nothing off: the spin runs its course and the jaw still opens", function()
	local alone, stepAlone = swimmer("cookiecutter-shark")
	local both, stepBoth = swimmer("cookiecutter-shark")
	alone:play("spin", 1)
	both:play("spin", 1)
	local frames = math.floor(alone.moves[1].dur * 60)
	local widest, worstRoll = 0, 0
	for i = 1, frames do
		if i == 30 then
			both:play("bite", 1)
		end
		stepAlone()
		stepBoth()
		worstRoll = math.max(worstRoll, math.abs(both.mv.roll - alone.mv.roll))
		widest = math.max(widest, both.jaw - alone.jaw)
		if i == 35 then
			check(both:isPlaying("spin") and both:isPlaying("bite"), "both are playing")
		end
	end
	check(worstRoll < 1e-6, string.format("the bite moved the spin by %.3f radians", worstRoll))
	check(widest > 5 * DEG, string.format("the bite opened the jaw only %.1f degrees wider", widest / DEG))
end)

test("no pair of moves jolts the body, whichever starts over whichever", function()
	local names = {}
	for name in SwimConfig.MOVES do
		table.insert(names, name)
	end
	table.sort(names)
	local SHARK = "lemon-shark"
	-- Each move's own busiest frame, start to finish, as the yardstick.
	local solo = {}
	for _, name in names do
		local body, frame = swimmer(SHARK)
		body:play(name, 1)
		local worst = 0
		for _ = 1, math.floor(body.moves[1].dur * 60) + 15 do
			worst = math.max(worst, frame())
		end
		check(not body.move, name .. " is still playing past its end")
		solo[name] = worst
	end
	local _, plainFrame = swimmer(SHARK)
	local plain = 0
	for _ = 1, 60 do
		plain = math.max(plain, plainFrame())
	end
	local pairs_ = 0
	local worstShare, worstPair = 0, ""
	for _, first in names do
		for _, second in names do
			for _, share in { 0.25, 0.6 } do
				local body, frame = swimmer(SHARK)
				body:play(first, 1)
				for _ = 1, math.floor(body.moves[1].dur * share * 60) do
					frame()
				end
				body:play(second, 1)
				local worst = 0
				for _ = 1, 70 do
					worst = math.max(worst, frame())
				end
				pairs_ += 1
				local limit = solo[first] + solo[second] + plain
				if worst / limit > worstShare then
					worstShare, worstPair = worst / limit, first .. " then " .. second
				end
				check(
					worst <= limit,
					string.format(
						"%s then %s at %.0f%%: %.3f a frame, past %.3f",
						first,
						second,
						share * 100,
						worst,
						limit
					)
				)
			end
		end
	end
	print(
		string.format(
			"     %d overlaps; the closest to its limit used %.0f%% of it (%s)",
			pairs_,
			worstShare * 100,
			worstPair
		)
	)
end)

test("a bite starts from wherever the jaw hangs, and bites one after another run on", function()
	local body, frame = swimmer("lemon-shark", 1)
	for _ = 1, 120 do
		frame()
	end
	local gape = body.profile.gapeDeg * DEG
	local hanging = body.jaw
	body:play("bite", 1)
	frame()
	check(
		math.abs(body.jaw - hanging) < 0.15 * gape,
		string.format("the jaw jumped %.1f degrees", math.abs(body.jaw - hanging) / DEG)
	)
	-- As the game plays them on a stream of small fish: one every 0.3 s.
	local solo, soloFrame = swimmer("lemon-shark", 1)
	solo:play("bite", 1)
	local one = 0
	for _ = 1, 40 do
		one = math.max(one, soloFrame())
	end
	local worst, worstJaw, last = 0, 0, body.jaw
	for i = 1, 120 do
		if i % 18 == 0 then
			body:play("bite", 1)
		end
		worst = math.max(worst, frame())
		worstJaw = math.max(worstJaw, math.abs(body.jaw - last))
		last = body.jaw
	end
	check(worst < 2.5 * one, string.format("%.3f a frame, against %.3f for one bite", worst, one))
	check(worstJaw < 0.35 * gape, string.format("the jaw moved %.1f degrees in a frame", worstJaw / DEG))
end)

test("at most MAX_MOVES play at once, and one past that cuts none off", function()
	local body, frame = swimmer("lemon-shark")
	for _, name in { "hunch", "feed", "breach", "corkscrew" } do
		body:play(name, 1)
	end
	local count = 0
	for _, c in body.moves do
		count += if c.name then 1 else 0
	end
	check(count == SwimConfig.MAX_MOVES and count == 4, "playing " .. count)
	body:play("roll", 1)
	check(not body:isPlaying("roll"), "a fifth took a slot")
	check(body:isPlaying("hunch") and body:isPlaying("feed"), "and cut one off")
	for _ = 1, 400 do
		frame()
	end
	check(not body.move, "they all finish")
	body:play("roll", 1)
	check(body:isPlaying("roll") and body.move == "roll", "and a slot's free again")
end)

-- On weak devices a shark small on screen is swum once for all the time since its last, in one substep (45 or 58 ms),
-- with only its tail's lobes posed and its other fins rigid on their parents (SwimBody.step's maxSteps and lobesOnly,
-- the quality level's finsFull). On every shark's own rig, through a turning swim, a boost and two moves: its spine,
-- jaw and lobes are exactly those of a whole body stepped the same way, every fin still has its tip, and no number
-- breaks.
test("every shark swum as a small one on a weak device keeps a whole body's spine and lobes", function()
	local names = {}
	for name in SharkRigs do
		table.insert(names, name)
	end
	table.sort(names)
	local fewest, most = math.huge, 0
	for _, name in names do
		local whole, small = make(name), make(name)
		local L = whole.length
		local special = SwimConfig.profileFor(name).special
		local pos = vector.create(0, 0, 0)
		local qx, qy, qz, qw = facing(vector.create(0, 0, 1), UP)
		whole:reset(pos, qx, qy, qz, qw)
		small:reset(pos, qx, qy, qz, qw)
		local rigid, lobes = {}, 0
		for _, f in small.fins do
			if f.kind == SwimBody.FIN_LOBE then
				lobes += 1
			else
				rigid[f.index] = true
			end
		end
		check(lobes >= 1, name .. " has no tail lobe to pose")
		fewest, most = math.min(fewest, lobes), math.max(most, lobes)
		local dt, t = 0.058, 0
		local worst, ok, tipsOk = 0, true, true
		for i = 1, 200 do
			t += dt
			local yaw = 0.9 * math.sin(1.3 * t)
			local forward = vector.create(math.sin(yaw), 0.3 * math.sin(0.8 * t), math.cos(yaw))
			forward /= vector.magnitude(forward)
			qx, qy, qz, qw = facing(forward, UP)
			local boost = if t % 5 > 4 then 1 else 0
			local speed = 1.5 + 2 * boost
			pos += forward * (speed * L * dt)
			if i == 30 or i == 110 then
				local move = if i == 30 then special else "roll"
				whole:play(move, 1)
				small:play(move, 1)
			end
			whole:step(dt, pos, qx, qy, qz, qw, speed, boost, 0, 1)
			small:step(dt, pos, qx, qy, qz, qw, speed, boost, 0, 1, true)
			ok = ok and finite(small)
			for index = 1, #small.names do
				if not rigid[index] then
					local o = 4 * (index - 1)
					for c = 1, 4 do
						worst = math.max(worst, math.abs(small.outQ[o + c] - whole.outQ[o + c]))
					end
					worst = math.max(worst, vector.magnitude(small.headPos[index] - whole.headPos[index]) / L)
				end
			end
			for _, f in small.fins do
				local reach = vector.magnitude(f.tip - f.head)
				tipsOk = tipsOk and math.abs(reach - f.len) < 1e-4 * L
			end
		end
		check(ok, name .. " left a broken number")
		check(worst < 1e-9, string.format("%s: its spine, jaw or lobes are %.2e from a whole body's", name, worst))
		check(tipsOk, name .. ": a fin's tip isn't its length from its head")
	end
	print(string.format("     %d sharks, %d to %d tail lobes posed on each", #names, fewest, most))
end)
