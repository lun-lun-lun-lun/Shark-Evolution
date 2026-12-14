--!nocheck
-- Specs for the swimming body's Luau port (wiki/systems/animation.md, Tests): it replays the reference
-- implementation's swims (tests/fixtures/swim-golden.json, written by prototypes/shark-swim/tools/golden.mjs from
-- prototypes/shark-viewer/swim.js) and compares every driven bone, its rotation and its head; and SwimConfig must hold
-- the reference's numbers. Rerun the tool whenever swim.js changes.
--
-- Luau's vectors are single precision and the reference's doubles, so the two drift apart by a little; the limits
-- below are far under anything visible and far over that drift.

local fs = require("@lune/fs")
local serde = require("@lune/serde")
local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local SwimBody = Loader.require("src/shared/Swim/SwimBody.luau")
local SwimConfig = Loader.require("src/shared/Swim/SwimConfig.luau")

local QUAT_LIMIT = 2e-3 -- largest difference in any quaternion component
local POS_LIMIT = 2e-3 -- largest difference in any bone's head, as a share of the body's length

local golden = serde.decode("json", fs.readFile("tests/fixtures/swim-golden.json"))

-- The reference names its tunables in camelCase, SwimConfig in UPPER_SNAKE; two are renamed.
local RENAME = { fin = "FINS", bend = "BEND_DEG" }
local function upper(key: string): string
	return RENAME[key] or string.upper((string.gsub(key, "(%l)(%u)", "%1_%2")))
end

-- Every value in the reference's table `js` against SwimConfig's `lua`, both ways. keys(k, depth) names a key in Luau.
local function same(js, lua, where: string, keys, depth: number, problems: { string })
	if type(js) ~= "table" then
		local ok = if type(js) == "number" and type(lua) == "number" then math.abs(js - lua) <= 1e-12 else js == lua
		if not ok then
			table.insert(problems, string.format("%s: reference %s, SwimConfig %s", where, tostring(js), tostring(lua)))
		end
		return
	end
	if type(lua) ~= "table" then
		table.insert(problems, where .. ": SwimConfig has no table here")
		return
	end
	local seen = {}
	for k, v in js do
		local key = if type(k) == "number" then k else keys(k, depth)
		seen[key] = true
		same(v, lua[key], where .. "." .. tostring(key), keys, depth + 1, problems)
	end
	for key in lua do
		if not seen[key] and type(lua[key]) ~= "function" then
			table.insert(problems, where .. "." .. tostring(key) .. ": only in SwimConfig")
		end
	end
end

test("SwimConfig holds the reference's numbers", function()
	local problems = {}
	local config = golden.config
	for k, v in config.SWIM do
		local key = upper(k)
		same(v, SwimConfig[key], key, function(name, depth)
			-- Fin names keep their case; everything else is UPPER_SNAKE.
			return if key == "FINS" and depth == 1 then name else upper(name)
		end, 1, problems)
	end
	local asIs = function(name)
		return name
	end
	same(config.STYLES, SwimConfig.STYLES, "STYLES", asIs, 1, problems)
	same(config.SHARKS, SwimConfig.SHARKS, "SHARKS", asIs, 1, problems)
	same(config.MOVES, SwimConfig.MOVES, "MOVES", asIs, 1, problems)
	same(config.BASIC_MOVES, SwimConfig.BASIC_MOVES, "BASIC_MOVES", asIs, 1, problems)
	check(#problems == 0, table.concat(problems, "\n     "))
end)

local names = {}
for name in golden.sharks do
	table.insert(names, name)
end
table.sort(names)

for _, name in names do
	local g = golden.sharks[name]
	test("the swimming body matches the reference: " .. name, function()
		local profile = SwimConfig.profileFor(name)
		local problems = {}
		same(g.profile, profile, "profile", function(key)
			return key
		end, 1, problems)
		check(#problems == 0, table.concat(problems, "\n     "))
		local body = SwimBody.new(g.bones, profile)
		check(math.abs(body.TL / g.TL - 1) < 1e-5, string.format("total length %.5f, reference %.5f", body.TL, g.TL))
		check(math.abs(body.clock - g.clock) < 1e-5, string.format("clock %.5f, reference %.5f", body.clock, g.clock))
		local p, q = g.reset.pos, g.reset.quat
		body:reset(vector.create(p[1], p[2], p[3]), q[1], q[2], q[3], q[4])
		local worstQ, worstP, checked = 0, 0, 0
		for _, f in g.frames do
			if f.play then
				body:play(f.play[1], f.play[2])
			end
			p, q = f.pos, f.quat
			body.thrash = f.thrash
			body:step(f.dt, vector.create(p[1], p[2], p[3]), q[1], q[2], q[3], q[4], f.speed, f.boost, f.coast)
			if f.out then
				checked += 1
				for bone, want in f.out do
					local i = body.index[bone]
					if not i then
						check(false, "the port doesn't drive " .. bone)
						continue
					end
					local o = 4 * (i - 1)
					local sameSign, flipped = 0, 0
					for k = 1, 4 do
						sameSign = math.max(sameSign, math.abs(body.outQ[o + k] - want[k]))
						flipped = math.max(flipped, math.abs(body.outQ[o + k] + want[k]))
					end
					worstQ = math.max(worstQ, math.min(sameSign, flipped))
					local h = body.headPos[i]
					local miss = math.max(math.abs(h.x - want[5]), math.abs(h.y - want[6]), math.abs(h.z - want[7]))
					worstP = math.max(worstP, miss / g.length)
				end
			end
		end
		check(
			worstQ <= QUAT_LIMIT and worstP <= POS_LIMIT,
			string.format("worst quaternion difference %.2e, worst head %.2e of the body", worstQ, worstP)
		)
		print(
			string.format(
				"     %d frames, %d compared: worst quaternion difference %.2e, worst head %.2e of the body",
				#g.frames,
				checked,
				worstQ,
				worstP
			)
		)
	end)
end

test("a body rescaled in place is the body built at that size", function()
	local k = 1.5
	for _, name in names do
		local g = golden.sharks[name]
		local profile = SwimConfig.profileFor(name)
		local grown = SwimBody.new(g.bones, profile)
		local bones = {}
		for bone, b in g.bones do
			bones[bone] = {
				parent = b.parent,
				head = { b.head[1] * k, b.head[2] * k, b.head[3] * k },
				tail = { b.tail[1] * k, b.tail[2] * k, b.tail[3] * k },
			}
		end
		local built = SwimBody.new(bones, profile)
		local p, q = g.reset.pos, g.reset.quat
		grown:reset(vector.create(p[1], p[2], p[3]), q[1], q[2], q[3], q[4])
		grown:rescale(k, built.TL)
		check(math.abs(grown.TL / built.TL - 1) < 1e-5, name .. " total length")
		check(math.abs(grown.length / built.length - 1) < 1e-5, name .. " length")
		check(math.abs(grown.clock - built.clock) < 1e-5, name .. " clock")
		check(math.abs(grown.moveScale - built.moveScale) < 1e-5, name .. " moves")
		-- The same swim k times as big: the same pose, k times as big.
		local start = vector.create(p[1], p[2], p[3]) * k
		grown:reset(start, q[1], q[2], q[3], q[4])
		built:reset(start, q[1], q[2], q[3], q[4])
		local worstQ, worstP = 0, 0
		for _, f in g.frames do
			if f.play then
				grown:play(f.play[1], f.play[2])
				built:play(f.play[1], f.play[2])
			end
			local at = vector.create(f.pos[1], f.pos[2], f.pos[3]) * k
			local c = f.quat
			grown:step(f.dt, at, c[1], c[2], c[3], c[4], f.speed, f.boost, f.coast)
			built:step(f.dt, at, c[1], c[2], c[3], c[4], f.speed, f.boost, f.coast)
			for i = 1, #grown.outQ do
				worstQ = math.max(worstQ, math.abs(grown.outQ[i] - built.outQ[i]))
			end
			for i = 1, #grown.headPos do
				local d = grown.headPos[i] - built.headPos[i]
				worstP = math.max(worstP, math.sqrt(vector.dot(d, d)) / built.TL)
			end
		end
		check(
			worstQ <= QUAT_LIMIT and worstP <= POS_LIMIT,
			string.format("%s: worst quaternion difference %.2e, worst head %.2e of the body", name, worstQ, worstP)
		)
	end
end)

test("growing mid-swim doesn't jump: the pose moves no faster than it does swimming, and a move plays on", function()
	local name = names[1]
	local g = golden.sharks[name]
	local body = SwimBody.new(g.bones, SwimConfig.profileFor(name))
	local x = 0
	local dt = 1 / 60
	local studs = 3 * body.TL -- studs a second, whatever size it is
	local function frame(): number
		local before = table.clone(body.outQ)
		x += studs * dt
		body:step(dt, vector.create(0, 0, x), 0, 0, 0, 1, studs / body.length, 0, 0)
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
	body:reset(vector.create(0, 0, 0), 0, 0, 0, 1)
	for _ = 1, 120 do
		frame()
	end
	local plain = 0
	for _ = 1, 60 do
		plain = math.max(plain, frame())
	end
	local startTL = body.TL
	body:play("bite")
	local growing, played = 0, 0
	for _ = 1, 60 do
		body:rescale(1.0025, body.TL * 1.0025)
		growing = math.max(growing, frame())
		played += if body.move == "bite" then 1 else 0
	end
	check(math.abs(body.TL / startTL - 1.0025 ^ 60) < 1e-3, "grew to " .. body.TL / startTL)
	check(played >= 5, "the move stopped after " .. played .. " frames")
	-- The bite itself turns the head, so allow for it; a snapped pose would be many times over.
	check(growing <= 3 * plain + 0.02, string.format("%.4f a frame while growing, %.4f swimming", growing, plain))
end)

-- The game takes a frame a hair over a substep in one (SwimBody.stepsFor), and below the top quality level gives
-- another shark's body one substep a frame. Both against the reference's stepping, on a swim with turns, dives, boosts
-- that start and stop at once, and a bite, at a phone's frame times.
test("a frame a hair over a substep, taken in one, swims as the reference's two do", function()
	local function quat(yaw: number, pitch: number)
		local cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
		local cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
		return cy * sp, sy * cp, -sy * sp, cy * cp
	end
	-- Every frame's bone heads, from the snout, as shares of the body's length; and the substeps a frame it took.
	local function swim(name: string, dt: number, stepsFor: ((number) -> number)?): ({ { any } }, number)
		local g = golden.sharks[name]
		local body = SwimBody.new(g.bones, SwimConfig.profileFor(name))
		local pos = vector.create(0, 0, 0)
		local qx, qy, qz, qw = quat(0.4 * math.sin(1), 0.35 * math.sin(0.5))
		body:reset(pos, qx, qy, qz, qw)
		local frames, taken = {}, 0
		local t = 0
		while t < 9 - 1e-9 do
			t += dt
			qx, qy, qz, qw = quat(0.9 * math.sin(1.7 * t) + 0.4 * math.sin(0.6 * t + 1), 0.35 * math.sin(1.1 * t + 0.5))
			local boost = if t % 4 > 3 then 1 else 0
			local speed = 2.2 + 2.5 * boost
			pos += SwimBody.rotate(qx, qy, qz, qw, vector.create(0, 0, 1)) * (speed * body.length * dt)
			if math.abs(t - 2.5) < dt / 2 then
				body:play("bite")
			end
			local n = if stepsFor then stepsFor(dt) else nil
			body:step(dt, pos, qx, qy, qz, qw, speed, boost, 0, n)
			taken += n or math.max(1, math.ceil(dt / SwimConfig.MAX_STEP - 1e-9))
			local heads = table.create(#body.headPos)
			for i, h in body.headPos do
				heads[i] = (h - pos) / body.length
			end
			table.insert(frames, heads)
		end
		return frames, taken / #frames
	end
	-- The share of bone-frames further than `far` apart, and each swim's biggest move of any bone in one frame.
	local function apart(a: { { any } }, b: { { any } }, far: number): (number, number, number)
		local over, total, jumpA, jumpB = 0, 0, 0, 0
		for k = 1, #a do
			for i = 1, #a[k] do
				local d = a[k][i] - b[k][i]
				total += 1
				over += if math.sqrt(vector.dot(d, d)) > far then 1 else 0
				if k > 1 then
					local da, db = a[k][i] - a[k - 1][i], b[k][i] - b[k - 1][i]
					jumpA = math.max(jumpA, math.sqrt(vector.dot(da, da)))
					jumpB = math.max(jumpB, math.sqrt(vector.dot(db, db)))
				end
			end
		end
		return over / total, jumpA, jumpB
	end
	check(SwimBody.stepsFor(1 / 60) == 1 and SwimBody.stepsFor(1.01 / 60) == 1, "a frame at 60 a second is one substep")
	check(SwimBody.stepsFor(1.01 / 30) == 2 and SwimBody.stepsFor(0.9 / 30) == 2, "a frame at 30 a second is two")
	check(SwimBody.stepsFor(1.25 / 60) == 2, "a frame a quarter over is split")
	check(SwimBody.stepsFor(1) == 4 and SwimBody.stepsFor(0) == 1, "a hitch is MAX_DT's four, and nothing is one")
	local one = function(): number
		return 1
	end
	for _, name in { "great-white", "angel-shark", "thresher-shark" } do
		if not golden.sharks[name] then
			check(false, "no " .. name .. " in the fixture")
			continue
		end
		for _, frame in { 1.01 / 60, 1.01 / 30 } do
			local reference, asked = swim(name, frame, nil)
			local slack, took = swim(name, frame, SwimBody.stepsFor)
			local over, jumpRef, jumpGot = apart(reference, slack, 0.02)
			check(
				took < asked - 0.9,
				string.format("%s: %.1f substeps a frame against the reference's %.1f", name, took, asked)
			)
			-- Within 2% of the body's length of the reference's, but for the moments a boost starts or stops at once, where a
			-- fin's jolt is gentler in one longer substep; never a bigger move in a frame than the reference makes.
			check(
				over < 0.02,
				string.format("%s at %.1f ms: %.2f%% of bone-frames over 2%% apart", name, 1000 * frame, 100 * over)
			)
			check(
				jumpGot <= 1.05 * jumpRef + 0.01,
				string.format(
					"%s at %.1f ms: moves %.3f in a frame, the reference %.3f",
					name,
					1000 * frame,
					jumpGot,
					jumpRef
				)
			)
		end
		-- One substep a frame at 30 frames a second (on weak devices: other sharks, and since 2026-11-21 your own at
		-- the two lowest quality levels, Quality's ownSteps).
		local reference = swim(name, 1.01 / 30, nil)
		local capped = swim(name, 1.01 / 30, one)
		local over, jumpRef, jumpGot = apart(reference, capped, 0.02)
		check(over < 0.04, string.format("%s, one substep: %.2f%% of bone-frames over 2%% apart", name, 100 * over))
		check(
			jumpGot <= 1.05 * jumpRef + 0.01,
			string.format("%s, one substep: moves %.3f in a frame, the reference %.3f", name, jumpGot, jumpRef)
		)
		-- And at 20, where a device that can't hold 30 gets to: one substep of 50 ms, and the two the level above
		-- allows. One is further from the reference's four, most on the thresher, whose long upper lobe swings 0.42 of
		-- the body's length in a frame where the reference's swings 0.30 as a boost stops dead (2026-11-21); two keep
		-- within the reference's own moves.
		local slow = swim(name, 1.01 / 20, nil)
		for _, most in { 1, 2 } do
			local got, took = swim(name, 1.01 / 20, function(): number
				return most
			end)
			local overSlow, jumpSlow, jumpTook = apart(slow, got, 0.02)
			check(took == most, string.format("%s at 20 a second: %.1f substeps a frame, not %d", name, took, most))
			check(
				overSlow < (if most == 1 then 0.06 else 0.02),
				string.format(
					"%s at 20 a second, %d a frame: %.2f%% of bone-frames over 2%% apart",
					name,
					most,
					100 * overSlow
				)
			)
			check(
				jumpTook <= (if most == 1 then 1.5 else 1.05) * jumpSlow + 0.01,
				string.format(
					"%s at 20 a second, %d a frame: moves %.3f in a frame, the reference %.3f",
					name,
					most,
					jumpTook,
					jumpSlow
				)
			)
		end
	end
end)

-- Below the top two quality levels a shark small on screen is swum with only its tail's lobes posed (step's
-- lobesOnly): its other fins ride rigid on their parents, at rest. Its spine, its jaw and its lobes must be exactly a
-- whole body's; a rigid fin exactly at rest on its parent, its head and tip kept for what hangs off them (SwimFx); and
-- a fin posed again must start at its pose and still, not whip in from wherever its spring was left.
test(
	"told to pose only its tail's lobes, a body swims the same spine and takes its other fins up again still",
	function()
		local function quat(yaw: number, pitch: number)
			local cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
			local cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
			return cy * sp, sy * cp, -sy * sp, cy * cp
		end
		for _, name in names do
			local g = golden.sharks[name]
			local profile = SwimConfig.profileFor(name)
			local whole = SwimBody.new(g.bones, profile)
			local lobes = SwimBody.new(g.bones, profile)
			local pos = vector.create(0, 0, 0)
			local qx, qy, qz, qw = quat(0.4, 0.2)
			whole:reset(pos, qx, qy, qz, qw)
			lobes:reset(pos, qx, qy, qz, qw)
			local dt, t = 1 / 60, 0
			local function frame(only: boolean?)
				t += dt
				qx, qy, qz, qw =
					quat(0.9 * math.sin(1.7 * t) + 0.4 * math.sin(0.6 * t + 1), 0.35 * math.sin(1.1 * t + 0.5))
				local boost = if t % 4 > 3 then 1 else 0
				local speed = 2.2 + 2.5 * boost
				pos += SwimBody.rotate(qx, qy, qz, qw, vector.create(0, 0, 1)) * (speed * whole.length * dt)
				if math.abs(t - 2.5) < dt / 2 then
					whole:play("bite")
					lobes:play("bite")
				end
				whole:step(dt, pos, qx, qy, qz, qw, speed, boost, 0)
				lobes:step(dt, pos, qx, qy, qz, qw, speed, boost, 0, nil, only)
			end
			-- The fins that aren't lobes, by their place in the driven bones.
			local rigid, count = {}, 0
			for _, f in lobes.fins do
				if f.kind ~= SwimBody.FIN_LOBE then
					rigid[f.index] = f
					count += 1
				end
			end
			check(count >= 3 and count < #lobes.fins, name .. " has " .. count .. " fins that aren't lobes")
			local L = lobes.length
			local worstSame, worstRigid, worstKept = 0, 0, 0
			for _ = 1, 300 do
				frame(true)
				local Q, W = lobes.outQ, whole.outQ
				for i = 1, #lobes.names do
					local o = 4 * (i - 1)
					local f = rigid[i]
					if f then
						-- its change from rest is its parent's, and its head and tip are where that puts them
						local op = 4 * (f.parent - 1)
						for c = 1, 4 do
							worstRigid = math.max(worstRigid, math.abs(Q[o + c] - Q[op + c]))
						end
						local tip = lobes.headPos[i]
							+ SwimBody.rotate(Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4], f.restDir) * f.len
						worstKept = math.max(
							worstKept,
							vector.magnitude(f.tip - tip) / L,
							vector.magnitude(f.head - lobes.headPos[i]) / L
						)
						if not rigid[f.parent] then
							-- (a fin on the spine starts where a whole body's does)
							worstSame = math.max(worstSame, vector.magnitude(lobes.headPos[i] - whole.headPos[i]) / L)
						end
					else
						for c = 1, 4 do
							worstSame = math.max(worstSame, math.abs(Q[o + c] - W[o + c]))
						end
						worstSame = math.max(worstSame, vector.magnitude(lobes.headPos[i] - whole.headPos[i]) / L)
					end
				end
			end
			check(
				worstSame < 1e-9,
				string.format("%s: its spine, jaw and lobes are %.2e from a whole body's", name, worstSame)
			)
			check(worstRigid == 0, string.format("%s: a rigid fin turns %.2e against its parent", name, worstRigid))
			check(
				worstKept < 1e-6,
				string.format("%s: a rigid fin's head or tip is %.2e of the body off", name, worstKept)
			)
			-- Posed whole again (it came nearer, or the quality level rose).
			frame(nil)
			local worstStart = 0
			for _, f in rigid do
				worstStart = math.max(worstStart, vector.magnitude(f.tip - f.goal) / L, vector.magnitude(f.off) / L)
			end
			check(
				worstStart < 1e-6,
				string.format("%s: a fin taken up again starts %.2e of the body off its pose", name, worstStart)
			)
			local function tips(body): { any }
				local out = {}
				for k, f in body.fins do
					out[k] = (f.tip - pos) / L
				end
				return out
			end
			local lastWhole, lastLobes = tips(whole), tips(lobes)
			local jumpWhole, jumpLobes = 0, 0
			for _ = 1, 90 do
				frame(nil)
				local nowWhole, nowLobes = tips(whole), tips(lobes)
				for k, f in lobes.fins do
					-- (the fins that were rigid: the lobes' tips are a whole body's throughout)
					if rigid[f.index] then
						jumpWhole = math.max(jumpWhole, vector.magnitude(nowWhole[k] - lastWhole[k]))
						jumpLobes = math.max(jumpLobes, vector.magnitude(nowLobes[k] - lastLobes[k]))
					end
				end
				lastWhole, lastLobes = nowWhole, nowLobes
			end
			local gap = 0
			for k = 1, #lastWhole do
				gap = math.max(gap, vector.magnitude(lastWhole[k] - lastLobes[k]))
			end
			check(
				jumpLobes <= 1.1 * jumpWhole + 0.002,
				string.format(
					"%s: taken up again, a fin tip moves %.4f in a frame, a whole body's %.4f",
					name,
					jumpLobes,
					jumpWhole
				)
			)
			check(
				gap < 0.01,
				string.format(
					"%s: a second and a half on, its fin tips are %.4f of the body from a whole body's",
					name,
					gap
				)
			)
			print(
				string.format(
					"     %s: %d of %d fins rigid; taken up again, tips move %.4f a frame at most (a whole body's %.4f) and end %.4f apart",
					name,
					count,
					#lobes.fins,
					jumpLobes,
					jumpWhole,
					gap
				)
			)
		end
	end
)
