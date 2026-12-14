--!strict
--!native
-- Spec: wiki/systems/water.md (FFT tile water, The sea)
-- The sea on the map since 2026-11-12: Swell.height hands gameplay this field once it's the ocean (Swell.setOcean),
-- and Swell's samplers answer from it too, so the swell patch can draw it where a client can't make the tiles.
-- The sea's waves as a field. A JONSWAP ocean spectrum is turned into heights and sideways shifts by an inverse FFT
-- (Tessendorf, "Simulating Ocean Water"), once for each snapshot of a loop: every wave's speed is rounded so it turns
-- a whole number of times in the loop, so the last snapshot runs into the first. Coarser copies of each snapshot
-- (mips) feed the far tiles, and a foam value marks where the surface has been squeezed into a crest.
--
-- Pure: the same config gives every client and the server the same sea at the same time. Nothing here touches the
-- engine, so Lune can test it.

local TAU = 2 * math.pi
-- Bytes and numbers a point, and what one step of a stored slope is worth.
local STRIDE = 12
local FIELDS = 6
local SLOPE_UNIT = 1 / 4096

local OceanField = {}

export type Field = {
	grid: number,
	cell: number,
	-- Studs the field repeats over.
	span: number,
	frames: number,
	loop: number,
	-- Studs one step of a stored height or shift is worth.
	unit: number,
	chop: number,
	-- Points a side for each mip; the last is a single point.
	sizes: { number },
	-- For each mip: frames × size × size points, each six int16: height, shift x, shift z, foam, and the drawn
	-- surface's slope along x and along z.
	data: { buffer },
	-- For each mip, the sea at the time last blended: six numbers a point (height, shift x, shift z in studs with
	-- the chop applied, foam from 0 to 1, slope x, slope z).
	now: { { number } },
	sigma: number,
	-- Studs from sea level down to the lowest the surface reaches anywhere in the loop: its deepest trough.
	deepest: number,
}

-- Park–Miller: the same numbers on every machine (a product stays under 2^53).
local function generator(seed: number): () -> number
	local state = seed % 2147483646 + 1
	return function(): number
		state = (state * 48271) % 2147483647
		return state / 2147483647
	end
end

-- An inverse FFT in place over `count` points starting at `start`, `stride` apart (a row or a column of a square).
local function transform(
	re: { number },
	im: { number },
	start: number,
	stride: number,
	count: number,
	reversed: { number },
	cosines: { number },
	sines: { number }
)
	for i = 0, count - 1 do
		local j = reversed[i + 1]
		if j > i then
			local a = start + i * stride
			local b = start + j * stride
			re[a], re[b] = re[b], re[a]
			im[a], im[b] = im[b], im[a]
		end
	end
	local length = 2
	while length <= count do
		local half = length // 2
		local step = count // length
		for i = 0, count - 1, length do
			for k = 0, half - 1 do
				local wr = cosines[k * step + 1]
				local wi = sines[k * step + 1]
				local a = start + (i + k) * stride
				local b = a + half * stride
				local xr = re[b] * wr - im[b] * wi
				local xi = re[b] * wi + im[b] * wr
				re[b] = re[a] - xr
				im[b] = im[a] - xi
				re[a] += xr
				im[a] += xi
			end
		end
		length *= 2
	end
end

local function transformSquare(
	re: { number },
	im: { number },
	size: number,
	reversed: { number },
	cosines: { number },
	sines: { number }
)
	for row = 0, size - 1 do
		transform(re, im, row * size + 1, 1, size, reversed, cosines, sines)
	end
	for column = 0, size - 1 do
		transform(re, im, column + 1, size, size, reversed, cosines, sines)
	end
end

local function clampStep(value: number): number
	local rounded = math.round(value)
	return if rounded > 32767 then 32767 elseif rounded < -32767 then -32767 else rounded
end

-- Bakes the loop. `pause`, if given, is called between snapshots, so a client can spread the work over frames.
function OceanField.bake(config: { [string]: any }, pause: (() -> ())?): Field
	local size: number = config.GRID
	local cell: number = config.CELL
	local frames: number = config.FRAMES
	local loop: number = config.LOOP_SECONDS
	local gravity: number = config.GRAVITY
	local chop: number = config.CHOP
	local span = size * cell
	local count = size * size
	local half = size // 2
	assert(bit32.band(size, size - 1) == 0 and size >= 4, "GRID must be a power of two")

	-- The spectrum: each wave's start, with its mirror's folded in, so a snapshot is two multiplies a wave.
	local startRe: { number } = table.create(count, 0)
	local startIm: { number } = table.create(count, 0)
	local turns: { number } = table.create(count, 0)
	local alongX: { number } = table.create(count, 0)
	local alongZ: { number } = table.create(count, 0)
	local random = generator(config.SEED)
	local windLength = math.sqrt(config.WIND_X ^ 2 + config.WIND_Z ^ 2)
	local windX: number, windZ: number = config.WIND_X / windLength, config.WIND_Z / windLength
	local peak = math.sqrt(gravity * TAU / config.PEAK_LENGTH)
	local small: number = config.SMALL_WAVE / TAU
	local turn = TAU / loop
	local energy = 0
	for m = 0, size - 1 do
		local mz = if m < half then m else m - size
		for n = 0, size - 1 do
			local nx = if n < half then n else n - size
			local index = m * size + n + 1
			local kx, kz = TAU * nx / span, TAU * mz / span
			local k = math.sqrt(kx * kx + kz * kz)
			-- Drawn for every point, so the sequence never depends on the settings.
			local u1, u2 = random(), random()
			if k > 0 then
				local omega = math.sqrt(gravity * k)
				-- JONSWAP: a Pierson–Moskowitz spectrum with its peak raised.
				local width = if omega <= peak then 0.07 else 0.09
				local raise = config.PEAK_SHARPNESS
					^ math.exp(-((omega - peak) ^ 2) / (2 * width * width * peak * peak))
				local bySpeed = math.exp(-1.25 * (peak / omega) ^ 4) / omega ^ 5 * raise
				-- From per speed to per wave vector: dω/dk = g / 2ω, spread round the ring of length k.
				local power = bySpeed * gravity / (2 * omega) / k
				local facing = (kx * windX + kz * windZ) / k
				local spread = math.abs(facing) ^ config.SPREAD
				if facing < 0 then
					spread *= config.OPPOSING
				end
				power *= (1 - config.CROSS) * spread + config.CROSS
				power *= math.exp(-(k * small) ^ 2)
				local radius = math.sqrt(-2 * math.log(u1)) * math.sqrt(power / 2)
				startRe[index] = radius * math.cos(TAU * u2)
				startIm[index] = radius * math.sin(TAU * u2)
				energy += startRe[index] ^ 2 + startIm[index] ^ 2
				turns[index] = math.max(1, math.round(omega / turn))
				-- The stretch at the grid's own limit has no mirror to pair with, so it gets no sideways shift.
				if n ~= half and m ~= half then
					alongX[index] = kx / k
					alongZ[index] = kz / k
				end
			end
		end
	end
	-- A wave and its mirror each give half the variance: scale so the heights' deviation is HEIGHT_SIGMA.
	local scale = config.HEIGHT_SIGMA / math.sqrt(2 * energy)
	local sumRe: { number } = table.create(count, 0)
	local sumIm: { number } = table.create(count, 0)
	local differenceRe: { number } = table.create(count, 0)
	local differenceIm: { number } = table.create(count, 0)
	for m = 0, size - 1 do
		for n = 0, size - 1 do
			local index = m * size + n + 1
			local mirror = ((size - m) % size) * size + (size - n) % size + 1
			sumRe[index] = (startRe[index] + startRe[mirror]) * scale
			sumIm[index] = (startIm[index] + startIm[mirror]) * scale
			differenceRe[index] = (startRe[index] - startRe[mirror]) * scale
			differenceIm[index] = (startIm[index] - startIm[mirror]) * scale
		end
	end

	-- Tables for the FFT and for a wave's turn at each snapshot.
	local reversed: { number } = table.create(size, 0)
	local bits = math.round(math.log(size, 2))
	for i = 0, size - 1 do
		local r = 0
		for bit = 0, bits - 1 do
			if bit32.band(i, bit32.lshift(1, bit)) ~= 0 then
				r += bit32.lshift(1, bits - 1 - bit)
			end
		end
		reversed[i + 1] = r
	end
	local cosines: { number } = table.create(half, 0)
	local sines: { number } = table.create(half, 0)
	for k = 0, half - 1 do
		cosines[k + 1] = math.cos(TAU * k / size)
		sines[k + 1] = math.sin(TAU * k / size)
	end
	local turnCos: { number } = table.create(frames, 0)
	local turnSin: { number } = table.create(frames, 0)
	for i = 0, frames - 1 do
		turnCos[i + 1] = math.cos(TAU * i / frames)
		turnSin[i + 1] = math.sin(TAU * i / frames)
	end

	local sizes: { number } = {}
	local data: { buffer } = {}
	local now: { { number } } = {}
	local mipSize = size
	while true do
		table.insert(sizes, mipSize)
		table.insert(data, buffer.create(frames * mipSize * mipSize * STRIDE))
		table.insert(now, table.create(mipSize * mipSize * FIELDS, 0))
		if mipSize == 1 then
			break
		end
		mipSize //= 2
	end

	-- Heights and shifts beyond six and a half deviations are clipped; they all but never happen.
	local unit = 6.5 * config.HEIGHT_SIGMA / 32767
	local heightRe: { number } = table.create(count, 0)
	local heightIm: { number } = table.create(count, 0)
	local shiftRe: { number } = table.create(count, 0)
	local shiftIm: { number } = table.create(count, 0)
	local finest = data[1]
	local foamStart: number, foamFull: number = config.FOAM_START, config.FOAM_FULL
	local slope = chop / (2 * cell)
	local lowest = 0
	for frame = 0, frames - 1 do
		for index = 1, count do
			local t = (turns[index] * frame) % frames + 1
			local c, s = turnCos[t], turnSin[t]
			local re = sumRe[index] * c - sumIm[index] * s
			local im = differenceRe[index] * s + differenceIm[index] * c
			heightRe[index] = re
			heightIm[index] = im
			-- The shift is the height turned a quarter and pointed along the wave, towards its crest; x goes in
			-- the real half and z in the imaginary half, so one transform gives both.
			local ax, az = alongX[index], alongZ[index]
			shiftRe[index] = -ax * im - az * re
			shiftIm[index] = ax * re - az * im
		end
		transformSquare(heightRe, heightIm, size, reversed, cosines, sines)
		transformSquare(shiftRe, shiftIm, size, reversed, cosines, sines)
		local base = frame * count * STRIDE
		local across = 2 * cell
		for m = 0, size - 1 do
			local up = ((m + size - 1) % size) * size
			local down = ((m + 1) % size) * size
			local row = m * size
			for n = 0, size - 1 do
				local left = (n + size - 1) % size + 1
				local right = (n + 1) % size + 1
				local index = row + n + 1
				-- How much of its area the shifted surface keeps here: under 1 where it's squeezed into a crest.
				local xx = 1 + (shiftRe[row + right] - shiftRe[row + left]) * slope
				local zz = 1 + (shiftIm[down + n + 1] - shiftIm[up + n + 1]) * slope
				local xz = (shiftRe[down + n + 1] - shiftRe[up + n + 1]) * slope
				local zx = (shiftIm[row + right] - shiftIm[row + left]) * slope
				local area = xx * zz - xz * zx
				local foam = math.clamp((foamStart - area) / (foamStart - foamFull), 0, 1)
				-- The drawn surface's normal, from the shifted points either side: every tile reads it from here, so
				-- two tiles light a shared edge alike, which normals worked out from each mesh alone don't.
				local ax = across + (shiftRe[row + right] - shiftRe[row + left]) * chop
				local ay = heightRe[row + right] - heightRe[row + left]
				local az = (shiftIm[row + right] - shiftIm[row + left]) * chop
				local bx = (shiftRe[down + n + 1] - shiftRe[up + n + 1]) * chop
				local by = heightRe[down + n + 1] - heightRe[up + n + 1]
				local bz = across + (shiftIm[down + n + 1] - shiftIm[up + n + 1]) * chop
				local normalX = by * az - bz * ay
				local normalY = math.max(bz * ax - bx * az, 0.05 * across * across)
				local normalZ = bx * ay - by * ax
				local offset = base + (index - 1) * STRIDE
				lowest = math.min(lowest, heightRe[index])
				buffer.writei16(finest, offset, clampStep(heightRe[index] / unit))
				buffer.writei16(finest, offset + 2, clampStep(shiftRe[index] / unit))
				buffer.writei16(finest, offset + 4, clampStep(shiftIm[index] / unit))
				buffer.writei16(finest, offset + 6, math.round(foam * 32767))
				buffer.writei16(finest, offset + 8, clampStep(normalX / normalY / SLOPE_UNIT))
				buffer.writei16(finest, offset + 10, clampStep(normalZ / normalY / SLOPE_UNIT))
			end
		end
		if pause then
			pause()
		end
	end

	-- Foam lingers: each point keeps the most it has had, fading over FOAM_FADE seconds. Two laps, so the loop's
	-- first snapshot carries what its last one left.
	local fade = 32767 * (loop / frames) / config.FOAM_FADE
	local held: { number } = table.create(count, 0)
	for lap = 1, 2 do
		for frame = 0, frames - 1 do
			local base = frame * count * STRIDE + 6
			for index = 0, count - 1 do
				local fresh = buffer.readi16(finest, base + index * STRIDE)
				local kept = math.max(fresh, held[index + 1] - fade)
				held[index + 1] = kept
				if lap == 2 then
					buffer.writei16(finest, base + index * STRIDE, math.round(kept))
				end
			end
		end
	end

	-- Mips: each point is its neighbourhood in the finer level, weighted 1 2 1 each way, so it stays where the
	-- finer point it replaces was. A plain 2 × 2 average would slide the waves half a cell at every level.
	for mip = 2, #sizes do
		local fineSize = sizes[mip - 1]
		local coarseSize = sizes[mip]
		local fine = data[mip - 1]
		local coarse = data[mip]
		for frame = 0, frames - 1 do
			local fineBase = frame * fineSize * fineSize * STRIDE
			local coarseBase = frame * coarseSize * coarseSize * STRIDE
			for b = 0, coarseSize - 1 do
				for a = 0, coarseSize - 1 do
					for channel = 0, FIELDS - 1 do
						local total = 0
						for dj = -1, 1 do
							local row = ((2 * b + dj) % fineSize) * fineSize
							local wj = if dj == 0 then 2 else 1
							for di = -1, 1 do
								local column = (2 * a + di) % fineSize
								local wi = if di == 0 then 2 else 1
								total += wi * wj * buffer.readi16(
									fine,
									fineBase + (row + column) * STRIDE + channel * 2
								)
							end
						end
						buffer.writei16(
							coarse,
							coarseBase + (b * coarseSize + a) * STRIDE + channel * 2,
							math.round(total / 16)
						)
					end
				end
			end
			if pause and mip == 2 and frame % 8 == 7 then
				pause()
			end
		end
	end

	return {
		grid = size,
		cell = cell,
		span = span,
		frames = frames,
		loop = loop,
		unit = unit,
		chop = chop,
		sizes = sizes,
		data = data,
		now = now,
		sigma = config.HEIGHT_SIGMA,
		-- As stored: no deeper than the clip.
		deepest = math.min(-lowest, 32767 * unit),
	}
end

-- Fills `field.now` for mips `first` to `last` (counting the finest as 0) with the sea at `time` seconds.
function OceanField.blend(field: Field, time: number, first: number, last: number)
	local frames = field.frames
	local phase = (time / field.loop) % 1 * frames
	local early = phase // 1
	local weight = phase - early
	if early >= frames then
		early = 0
	end
	local late = (early + 1) % frames
	local unit = field.unit
	local shift = unit * field.chop
	for mip = first, last do
		local size = field.sizes[mip + 1]
		local source = field.data[mip + 1]
		local out = field.now[mip + 1]
		local points = size * size
		local a = early * points * STRIDE
		local b = late * points * STRIDE
		for point = 0, points - 1 do
			local h = buffer.readi16(source, a)
			local x = buffer.readi16(source, a + 2)
			local z = buffer.readi16(source, a + 4)
			local f = buffer.readi16(source, a + 6)
			local p = buffer.readi16(source, a + 8)
			local q = buffer.readi16(source, a + 10)
			local slot = point * FIELDS
			out[slot + 1] = (h + (buffer.readi16(source, b) - h) * weight) * unit
			out[slot + 2] = (x + (buffer.readi16(source, b + 2) - x) * weight) * shift
			out[slot + 3] = (z + (buffer.readi16(source, b + 4) - z) * weight) * shift
			out[slot + 4] = (f + (buffer.readi16(source, b + 6) - f) * weight) / 32767
			out[slot + 5] = (p + (buffer.readi16(source, b + 8) - p) * weight) * SLOPE_UNIT
			out[slot + 6] = (q + (buffer.readi16(source, b + 10) - q) * weight) * SLOPE_UNIT
			a += STRIDE
			b += STRIDE
		end
	end
end

-- One channel of the finest level at a point between grid points and between snapshots.
local function read(
	field: Field,
	channel: number,
	u: number,
	v: number,
	early: number,
	late: number,
	weight: number
): number
	local size = field.grid
	local source = field.data[1]
	local i = u // 1
	local j = v // 1
	local fu = u - i
	local fv = v - j
	local i0 = i % size
	local j0 = j % size
	local i1 = (i0 + 1) % size
	local j1 = (j0 + 1) % size
	local points = size * size * STRIDE
	local c = channel * 2
	local a00 = (j0 * size + i0) * STRIDE + c
	local a10 = (j0 * size + i1) * STRIDE + c
	local a01 = (j1 * size + i0) * STRIDE + c
	local a11 = (j1 * size + i1) * STRIDE + c
	local e = early * points
	local l = late * points
	local first = (buffer.readi16(source, e + a00) * (1 - fu) + buffer.readi16(source, e + a10) * fu) * (1 - fv)
		+ (buffer.readi16(source, e + a01) * (1 - fu) + buffer.readi16(source, e + a11) * fu) * fv
	local second = (buffer.readi16(source, l + a00) * (1 - fu) + buffer.readi16(source, l + a10) * fu) * (1 - fv)
		+ (buffer.readi16(source, l + a01) * (1 - fu) + buffer.readi16(source, l + a11) * fu) * fv
	return first + (second - first) * weight
end

-- The sea's height over the world point (x, z) at `time`: gameplay's surface. The shift moves the sea's points
-- sideways, so the point drawn over (x, z) is found by undoing the shift, four times over: each pass leaves under
-- half the last one's error where the surface isn't squeezed into foam, and two passes left up to 2 studs.
-- `keep` is the share of the sea left at that point, 1 in open water (Swell.calm, for still water near land).
function OceanField.height(field: Field, x: number, z: number, time: number, keep: number?): number
	local share = keep or 1
	local frames = field.frames
	local phase = (time / field.loop) % 1 * frames
	local early = phase // 1
	local weight = phase - early
	if early >= frames then
		early = 0
	end
	local late = (early + 1) % frames
	local cell = field.cell
	local shift = field.unit * field.chop * share
	local u, v = x / cell, z / cell
	local su, sv = u, v
	for _ = 1, 4 do
		su = u - read(field, 1, su, sv, early, late, weight) * shift / cell
		sv = v - read(field, 2, su, sv, early, late, weight) * shift / cell
	end
	return read(field, 0, su, sv, early, late, weight) * field.unit * share
end

-- The height, shift x and shift z of the sea's own point (x, z), before it's shifted: what a vertex resting there
-- is given.
function OceanField.point(field: Field, x: number, z: number, time: number): (number, number, number)
	local frames = field.frames
	local phase = (time / field.loop) % 1 * frames
	local early = phase // 1
	local weight = phase - early
	if early >= frames then
		early = 0
	end
	local late = (early + 1) % frames
	local u, v = x / field.cell, z / field.cell
	local shift = field.unit * field.chop
	return read(field, 0, u, v, early, late, weight) * field.unit,
		read(field, 1, u, v, early, late, weight) * shift,
		read(field, 2, u, v, early, late, weight) * shift
end

-- Everything at the sea's point (x, z), as Swell.sample gives it for the swell: the height, the drawn surface's slope
-- along x and z (its rise over its run), and the sideways shift towards the crests. The swell patch draws the field
-- from these where a client can't make the tiles.
function OceanField.sample(field: Field, x: number, z: number, time: number): (number, number, number, number, number)
	local frames = field.frames
	local phase = (time / field.loop) % 1 * frames
	local early = phase // 1
	local weight = phase - early
	if early >= frames then
		early = 0
	end
	local late = (early + 1) % frames
	local u, v = x / field.cell, z / field.cell
	local shift = field.unit * field.chop
	-- What's stored is the surface's normal over its upright part, which is minus the rise along each axis.
	return read(field, 0, u, v, early, late, weight) * field.unit,
		-read(field, 4, u, v, early, late, weight) * SLOPE_UNIT,
		-read(field, 5, u, v, early, late, weight) * SLOPE_UNIT,
		read(field, 1, u, v, early, late, weight) * shift,
		read(field, 2, u, v, early, late, weight) * shift
end

OceanField._transformSquare = transformSquare
OceanField.STRIDE = STRIDE
OceanField.FIELDS = FIELDS

return OceanField
