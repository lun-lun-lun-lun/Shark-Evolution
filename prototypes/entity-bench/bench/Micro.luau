--!nocheck
--!native
-- Single Luau operations the entity code is made of, in ns per call: vector math by method and by the `vector`
-- library, CFrame construction, reading positions from arrays of numbers, of Vector3, of tables and from a buffer,
-- and checking one eat claim against a calm school (CalmSchool.fish evaluates the whole school to answer for one
-- fish; `one fish` evaluates only the fish asked about).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CalmSchool = require(ReplicatedStorage.Shared.Fish.CalmSchool)
local FishConfig = require(ReplicatedStorage.Shared.Fish.FishConfig)
local Util = require(script.Parent.Util)

local Micro = {}

-- One fish of a school at t: evaluate's arithmetic for fish i alone.
local function oneFish(school, i, t)
	local anchor, velocity = CalmSchool.anchor(school, t)
	local speed = velocity.Magnitude
	local forward = if speed > 1e-6 then velocity / speed else Vector3.new(0, 0, -1)
	local rx, rz = -forward.Z, forward.X
	local level = math.sqrt(rx * rx + rz * rz)
	local right = if level > 1e-4 then Vector3.new(rx / level, 0, rz / level) else Vector3.new(1, 0, 0)
	local up = right:Cross(forward)
	local tau = t - school.record.spawnTime
	local w = school.wander
	local bob = if school.flat then 0 else 0.6 * w
	local ox = school.baseX[i] + w * math.sin(school.freqX[i] * tau + school.phaseX[i])
	local oy = school.baseY[i] + bob * math.sin(school.freqY[i] * tau + school.phaseY[i])
	local oz = school.baseZ[i] + w * math.sin(school.freqZ[i] * tau + school.phaseZ[i])
	return anchor + right * ox + up * oy + forward * oz
end

function Micro.run()
	local n = 4096
	local rng = Random.new(1)
	local vs = table.create(n)
	local xs, ys, zs = table.create(n, 0), table.create(n, 0), table.create(n, 0)
	local recs = table.create(n)
	local buf = buffer.create(n * 12)
	for i = 1, n do
		local v = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1))
		vs[i] = v
		xs[i], ys[i], zs[i] = v.X, v.Y, v.Z
		recs[i] = { p = v }
		buffer.writef32(buf, (i - 1) * 12, v.X)
		buffer.writef32(buf, (i - 1) * 12 + 4, v.Y)
		buffer.writef32(buf, (i - 1) * 12 + 8, v.Z)
	end
	local sink = 0
	local a = Vector3.new(0.3, 0.5, 0.7)
	local ops = {
		["v:Dot(a) (method)"] = function(i)
			sink += vs[(i - 1) % n + 1]:Dot(a)
		end,
		["vector.dot(v, a)"] = function(i)
			sink += vector.dot(vs[(i - 1) % n + 1], a)
		end,
		["v:Cross(a).X (method)"] = function(i)
			sink += vs[(i - 1) % n + 1]:Cross(a).X
		end,
		["vector.cross(v, a).X"] = function(i)
			sink += vector.cross(vs[(i - 1) % n + 1], a).X
		end,
		["v.Magnitude"] = function(i)
			sink += vs[(i - 1) % n + 1].Magnitude
		end,
		["vector.magnitude(v)"] = function(i)
			sink += vector.magnitude(vs[(i - 1) % n + 1])
		end,
		["v * 2 + a (arithmetic)"] = function(i)
			sink += (vs[(i - 1) % n + 1] * 2 + a).X
		end,
		["CFrame.fromMatrix(p, x, y)"] = function(i)
			local v = vs[(i - 1) % n + 1]
			sink += CFrame.fromMatrix(v, Vector3.xAxis, Vector3.yAxis).X
		end,
		["CFrame.lookAt(p, q)"] = function(i)
			local v = vs[(i - 1) % n + 1]
			sink += CFrame.lookAt(v, a).X
		end,
		["read x, y, z from 3 number arrays"] = function(i)
			local k = (i - 1) % n + 1
			sink += xs[k] + ys[k] + zs[k]
		end,
		["read a Vector3 from an array"] = function(i)
			local v = vs[(i - 1) % n + 1]
			sink += v.X + v.Y + v.Z
		end,
		["read t.p from a table per entity"] = function(i)
			local v = recs[(i - 1) % n + 1].p
			sink += v.X + v.Y + v.Z
		end,
		["read 3 f32 from a buffer"] = function(i)
			local o = ((i - 1) % n) * 12
			sink += buffer.readf32(buf, o) + buffer.readf32(buf, o + 4) + buffer.readf32(buf, o + 8)
		end,
		["math.sin"] = function(i)
			sink += math.sin(i * 0.001)
		end,
		["bit32 hash (CalmSchool.hash32)"] = function(i)
			sink += CalmSchool.hash32(12345, i)
		end,
	}
	local order = {}
	for name in ops do
		table.insert(order, name)
	end
	table.sort(order)
	for _, name in order do
		Util.emit("micro", name, { nsPerCall = Util.perCall(200000, 5, ops[name]) })
	end
	-- Eat claims: one fish of a 32-fish sardine school, as EatService asks for it, and alone.
	local record = {
		id = 1,
		species = "sardine",
		count = FishConfig.MAX_COUNT,
		seed = 99,
		spawnTime = 0,
		center = Vector3.new(0, -30, 0),
		radiusX = 30,
		radiusZ = 25,
		rise = 3,
		yaw = 0.4,
		speed = 5,
		alive = CalmSchool.fullMask(32),
	}
	local school = CalmSchool.new(record)
	Util.emit("micro", "claim check: CalmSchool.fish (whole school of 32)", {
		nsPerCall = Util.perCall(20000, 5, function(i)
			CalmSchool.fish(school, (i - 1) % 32 + 1, 100 + i * 0.01)
		end),
	})
	Util.emit("micro", "claim check: one fish alone", {
		nsPerCall = Util.perCall(20000, 5, function(i)
			oneFish(school, (i - 1) % 32 + 1, 100 + i * 0.01)
		end),
	})
	local p1 = CalmSchool.fish(school, 7, 123.4)
	local p2 = oneFish(school, 7, 123.4)
	Util.emit("micro", "claim check: one fish matches evaluate", { studsApart = (p1 - p2).Magnitude })
	local pos, dir = table.create(32, Vector3.zero), table.create(32, Vector3.zero)
	Util.emit("micro", "CalmSchool.evaluate, per fish (school of 32)", {
		nsPerCall = Util.perCall(4000, 5, function(i)
			CalmSchool.evaluate(school, 100 + i * 0.01, pos, dir)
		end) / 32,
	})
	return sink
end

return Micro
