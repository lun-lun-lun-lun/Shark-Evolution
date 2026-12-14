--!nocheck
-- Specs for the FFT tile water's wave field (wiki/systems/water.md, FFT tile water), and for gameplay's surface
-- following it while it's on.

local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check, near = Harness.test, Harness.check, Harness.near

local OCEAN = "src/shared/Water/"
local shipped = Loader.require(OCEAN .. "OceanConfig")
local OceanField = Loader.require(OCEAN .. "OceanField")
local Swell = Loader.require(OCEAN .. "Swell")

-- A small sea, so a spec can afford the slow way of working things out.
local small = table.clone(shipped)
small.GRID = 16
small.FRAMES = 48
small.LOOP_SECONDS = 12

local started = os.clock()
local field = OceanField.bake(small)
local bakeSeconds = os.clock() - started

local function stored(f, mip, frame, a, b, channel)
	local size = f.sizes[mip + 1]
	return buffer.readi16(
		f.data[mip + 1],
		((frame * size + b % size) * size + a % size) * OceanField.STRIDE + channel * 2
	)
end

test("the inverse FFT matches the sum it stands for", function()
	local size = 8
	local re, im = {}, {}
	local seed = 7
	for i = 1, size * size do
		seed = (seed * 48271) % 2147483647
		re[i] = seed / 2147483647 - 0.5
		seed = (seed * 48271) % 2147483647
		im[i] = seed / 2147483647 - 0.5
	end
	local wantRe, wantIm = {}, {}
	for b = 0, size - 1 do
		for a = 0, size - 1 do
			local sr, si = 0, 0
			for m = 0, size - 1 do
				for n = 0, size - 1 do
					local angle = 2 * math.pi * (n * a + m * b) / size
					local c, s = math.cos(angle), math.sin(angle)
					sr += re[m * size + n + 1] * c - im[m * size + n + 1] * s
					si += re[m * size + n + 1] * s + im[m * size + n + 1] * c
				end
			end
			wantRe[b * size + a + 1] = sr
			wantIm[b * size + a + 1] = si
		end
	end
	local reversed, cosines, sines = {}, {}, {}
	for i = 0, size - 1 do
		local r = 0
		for bit = 0, 2 do
			if bit32.band(i, bit32.lshift(1, bit)) ~= 0 then
				r += bit32.lshift(1, 2 - bit)
			end
		end
		reversed[i + 1] = r
	end
	for k = 0, size / 2 - 1 do
		cosines[k + 1] = math.cos(2 * math.pi * k / size)
		sines[k + 1] = math.sin(2 * math.pi * k / size)
	end
	OceanField._transformSquare(re, im, size, reversed, cosines, sines)
	local worst = 0
	for i = 1, size * size do
		worst = math.max(worst, math.abs(re[i] - wantRe[i]), math.abs(im[i] - wantIm[i]))
	end
	check(worst < 1e-9, "worst difference " .. worst)
end)

test("heights are level on average and as tall as asked", function()
	local size = field.grid
	local sum, squares = 0, 0
	local count = 0
	for frame = 0, field.frames - 1, 5 do
		for b = 0, size - 1 do
			for a = 0, size - 1 do
				local h = stored(field, 0, frame, a, b, 0) * field.unit
				sum += h
				squares += h * h
				count += 1
			end
		end
	end
	near(sum / count, 0, 0.02, "mean height")
	near(math.sqrt(squares / count), small.HEIGHT_SIGMA, small.HEIGHT_SIGMA * 0.15, "deviation")
end)

test("the loop closes: the last snapshot runs into the first as any other two", function()
	local size = field.grid
	local function step(f0, f1)
		local total = 0
		for b = 0, size - 1 do
			for a = 0, size - 1 do
				total += (stored(field, 0, f1, a, b, 0) - stored(field, 0, f0, a, b, 0)) ^ 2
			end
		end
		return math.sqrt(total / (size * size)) * field.unit
	end
	local wrap = step(field.frames - 1, 0)
	local typical = 0
	for frame = 0, 9 do
		typical += step(frame, frame + 1) / 10
	end
	check(wrap < typical * 1.3 and wrap > typical * 0.7, ("wrap %.3f against a usual %.3f"):format(wrap, typical))
end)

test("the shift squeezes crests and opens troughs", function()
	-- Where the sea is high its points are pulled together: the shift's divergence is negative there.
	local size = field.grid
	local product = 0
	for frame = 0, field.frames - 1, 7 do
		for b = 0, size - 1 do
			for a = 0, size - 1 do
				local divergence = stored(field, 0, frame, a + 1, b, 1)
					- stored(field, 0, frame, a - 1, b, 1)
					+ stored(field, 0, frame, a, b + 1, 2)
					- stored(field, 0, frame, a, b - 1, 2)
				product += divergence * stored(field, 0, frame, a, b, 0)
			end
		end
	end
	check(product < 0, "the shift points away from crests")
end)

test("foam sits on high water and lingers", function()
	local size = field.grid
	local high, highCount, low, lowCount = 0, 0, 0, 0
	for frame = 0, field.frames - 1, 3 do
		for b = 0, size - 1 do
			for a = 0, size - 1 do
				local foam = stored(field, 0, frame, a, b, 3) / 32767
				check(foam >= 0 and foam <= 1, "foam out of range")
				if stored(field, 0, frame, a, b, 0) * field.unit > small.HEIGHT_SIGMA then
					high += foam
					highCount += 1
				elseif stored(field, 0, frame, a, b, 0) < 0 then
					low += foam
					lowCount += 1
				end
			end
		end
	end
	check(
		highCount > 0 and high / highCount > 2 * (low / lowCount),
		("foam %.3f on crests, %.3f in troughs"):format(high / math.max(highCount, 1), low / math.max(lowCount, 1))
	)
end)

test("a mip keeps the waves where they were", function()
	-- A coarse point lies on the fine point it replaces, so the two levels agree there far better than a level
	-- slid half a cell would.
	local size = field.sizes[2]
	local same, slid, power = 0, 0, 0
	for frame = 0, field.frames - 1, 6 do
		for b = 0, size - 1 do
			for a = 0, size - 1 do
				local coarse = stored(field, 1, frame, a, b, 0)
				same += (coarse - stored(field, 0, frame, 2 * a, 2 * b, 0)) ^ 2
				slid += (coarse - stored(field, 0, frame, 2 * a + 1, 2 * b + 1, 0)) ^ 2
				power += coarse ^ 2
			end
		end
	end
	check(same < slid, "the mip is nearer the point beside it than its own")
	check(same < 0.35 * power, ("a mip differs from the fine level by %.2f of its power"):format(same / power))
	check(field.sizes[#field.sizes] == 1, "the last mip is one point")
end)

test("the blend steps between snapshots and gameplay's height matches the drawn points", function()
	local time = 3.21
	OceanField.blend(field, time, 0, #field.sizes - 1)
	local size = field.grid
	local now = field.now[1]
	local worst = 0
	local off = 0
	local judged = 0
	for b = 0, size - 1 do
		for a = 0, size - 1 do
			local slot = (b * size + a) * OceanField.FIELDS
			local h, sx, sz = OceanField.point(field, a * field.cell, b * field.cell, time)
			worst =
				math.max(worst, math.abs(h - now[slot + 1]), math.abs(sx - now[slot + 2]), math.abs(sz - now[slot + 3]))
			-- The drawn vertex stands at its rest point plus its shift; gameplay's height over that spot is its height.
			-- Not where the shift has squeezed the surface into a crest (foam): there it nears folding over, and one
			-- spot has more than one height.
			if now[slot + 4] == 0 then
				local over =
					OceanField.height(field, a * field.cell + now[slot + 2], b * field.cell + now[slot + 3], time)
				off = math.max(off, math.abs(over - now[slot + 1]))
				judged += 1
			end
		end
	end
	check(worst < 1e-6, "point and blend differ by " .. worst)
	check(judged > size * size / 2, ("only %d points were clear of foam"):format(judged))
	check(off < 0.75, ("gameplay's height over a drawn vertex is off by up to %.3f studs"):format(off))
	-- A whole loop later the sea is the same, and a whole span away.
	near(
		OceanField.height(field, 31, -77, time + small.LOOP_SECONDS),
		OceanField.height(field, 31, -77, time),
		1e-6,
		"loop"
	)
	near(
		OceanField.height(field, 31 + field.span, -77 - field.span, time),
		OceanField.height(field, 31, -77, time),
		1e-6,
		"span"
	)
end)

test("the stored slope is the drawn surface's", function()
	-- Against the slope between the shifted points two cells apart, worked out here from the blended sea.
	local time = 7.4
	OceanField.blend(field, time, 0, 0)
	local size = field.grid
	local now = field.now[1]
	local n = OceanField.FIELDS
	local function at(a, b)
		local slot = ((b % size) * size + a % size) * n
		return a * field.cell + now[slot + 2], now[slot + 1], b * field.cell + now[slot + 3]
	end
	local worst = 0
	for b = 0, size - 1, 2 do
		for a = 0, size - 1, 2 do
			local x1, y1, z1 = at(a + 1, b)
			local x0, y0, z0 = at(a - 1, b)
			local x3, y3, z3 = at(a, b + 1)
			local x2, y2, z2 = at(a, b - 1)
			local ax, ay, az = x1 - x0, y1 - y0, z1 - z0
			local bx, by, bz = x3 - x2, y3 - y2, z3 - z2
			local ny = bz * ax - bx * az
			if ny > 0.3 * (2 * field.cell) ^ 2 then
				local slot = (b * size + a) * n
				worst = math.max(
					worst,
					math.abs((by * az - bz * ay) / ny - now[slot + 5]),
					math.abs((bx * ay - by * ax) / ny - now[slot + 6])
				)
			end
		end
	end
	check(worst < 0.12, ("slope off by up to %.3f"):format(worst))
end)

test("gameplay's surface is the field while it's on, and the swell again after", function()
	local swell = Swell.height(120, -40, 9.5)
	Swell.setOcean(field)
	near(Swell.height(120, -40, 9.5), OceanField.height(field, 120, -40, 9.5), 1e-9, "the field")
	check(math.abs(Swell.height(120, -40, 9.5) - swell) > 1e-6, "the field and the swell agree by chance")
	near(OceanField.height(field, 120, -40, 9.5, 0), 0, 1e-9, "no sea left")
	Swell.setOcean(nil)
	near(Swell.height(120, -40, 9.5), swell, 1e-12, "the swell")
end)

test("the swell's samplers answer from the field while it's the sea, so the patch draws the same waves", function()
	local x, z, t = 77.25, -301.5, 4.125
	local swellOffset = Swell.offset(x, z, t)
	Swell.setOcean(field)
	local h, sx, sz, hx, hz = OceanField.sample(field, x, z, t)
	local ph, px, pz = OceanField.point(field, x, z, t)
	near(h, ph, 1e-9, "sample and point heights")
	near(hx, px, 1e-9, "sample and point shift x")
	near(hz, pz, 1e-9, "sample and point shift z")
	local a, b, c, d, e = Swell.sample(x, z, t)
	near(a, h, 1e-9, "height")
	near(b, sx, 1e-9, "slope x")
	near(c, sz, 1e-9, "slope z")
	near(d, hx, 1e-9, "shift x")
	near(e, hz, 1e-9, "shift z")
	near(Swell.offset(x, z, t), h, 1e-9, "offset")
	local ox, oz = Swell.shift(x, z, t)
	near(ox, hx, 1e-9, "shift")
	near(oz, hz, 1e-9, "shift")
	-- A row is the same points one at a time.
	local heights, slopesX, slopesZ, shiftsX, shiftsZ = {}, {}, {}, {}, {}
	Swell.sampleRow(x, z, t, 24, 9, heights, slopesX, slopesZ, shiftsX, shiftsZ)
	for k = 1, 9 do
		local rh, rsx, rsz, rhx, rhz = OceanField.sample(field, x + (k - 1) * 24, z, t)
		near(heights[k], rh, 1e-9, "row height " .. k)
		near(slopesX[k], rsx, 1e-9, "row slope x " .. k)
		near(slopesZ[k], rsz, 1e-9, "row slope z " .. k)
		near(shiftsX[k], rhx, 1e-9, "row shift x " .. k)
		near(shiftsZ[k], rhz, 1e-9, "row shift z " .. k)
	end
	Swell.setOcean(nil)
	near(Swell.offset(x, z, t), swellOffset, 1e-12, "the swell again")
	check(math.abs(swellOffset - h) > 1e-6, "the field and the swell agree by chance")
end)

test("a sample's slope is the rise of the surface it draws", function()
	-- At each rest point clear of foam: the drawn surface stands at the rest point plus its shift, and the slope the
	-- sample gives there is the rise of gameplay's height across that spot, as Swell.sample's is for the swell.
	local time = 5.6
	local agree, judged, worst = 0, 0, 0
	local size = field.grid
	OceanField.blend(field, time, 0, 0)
	for b = 0, size - 1 do
		for a = 0, size - 1 do
			local x, z = a * field.cell + 0.37, b * field.cell - 0.61
			local _, slopeX, slopeZ, shiftX, shiftZ = OceanField.sample(field, x, z, time)
			local slot = (b * size + a) * OceanField.FIELDS
			if field.now[1][slot + 4] == 0 then
				local wx, wz = x + shiftX, z + shiftZ
				local d = 2
				local riseX = (OceanField.height(field, wx + d, wz, time) - OceanField.height(field, wx - d, wz, time))
					/ (2 * d)
				local riseZ = (OceanField.height(field, wx, wz + d, time) - OceanField.height(field, wx, wz - d, time))
					/ (2 * d)
				judged += 1
				worst = math.max(worst, math.abs(riseX - slopeX), math.abs(riseZ - slopeZ))
				if riseX * slopeX >= 0 or math.abs(riseX) < 0.03 then
					agree += 1
				end
			end
		end
	end
	check(judged > size * size / 2, ("only %d points were clear of foam"):format(judged))
	check(agree >= judged * 0.97, ("the slope's sign agrees with the rise at %d of %d points"):format(agree, judged))
	check(worst < 0.2, ("a slope is off its rise by up to %.3f"):format(worst))
end)

test("the field keeps its deepest trough, and the lowest the surface can be counts it", function()
	check(field.deepest > field.sigma and field.deepest <= 6.5 * field.sigma + 1e-9, "deepest " .. field.deepest)
	local lowest = 0
	for frame = 0, field.frames - 1 do
		for point = 0, field.grid * field.grid - 1 do
			lowest = math.min(
				lowest,
				buffer.readi16(field.data[1], (frame * field.grid * field.grid + point) * OceanField.STRIDE)
			)
		end
	end
	near(field.deepest, -lowest * field.unit, field.unit + 1e-9, "deepest against the stored heights")
	local swellSum = Swell.amplitudeSum()
	Swell.setOcean(field)
	check(Swell.amplitudeSum() >= field.deepest and Swell.amplitudeSum() >= swellSum, "the lowest misses the field")
	for i = 1, 200 do
		local h = OceanField.height(field, i * 13.7, -i * 7.3, i * 0.37)
		check(
			h >= -Swell.amplitudeSum() - 1e-9,
			("a height of %.2f under the lowest %.2f"):format(h, -Swell.amplitudeSum())
		)
	end
	Swell.setOcean(nil)
	near(Swell.amplitudeSum(), swellSum, 1e-12, "the swell's own again")
end)

test("the same config bakes the same sea", function()
	local again = OceanField.bake(small)
	local same = true
	for mip = 1, #field.data do
		if buffer.tostring(field.data[mip]) ~= buffer.tostring(again.data[mip]) then
			same = false
		end
	end
	check(same, "two bakes differ")
end)

-- The tiles that draw this field have their specs in a file of their own, run from here so they run wherever these do.
require("./OceanTiles.spec")
