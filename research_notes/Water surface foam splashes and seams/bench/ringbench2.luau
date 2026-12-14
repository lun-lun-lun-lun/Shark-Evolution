--!strict
-- Fairer comparison: every variant evaluates ALL N vertices as accepted (no cull),
-- so the numbers are the cost of one covered vertex for one source.
-- Run with: lune run ringbench2.luau

local N = 2000
local REPS = 300

local xs = table.create(N, 0)
local zs = table.create(N, 0)
do
	local seed = 4242
	local function rnd(): number
		seed = (seed * 1103515245 + 12345) % 2147483648
		return seed / 2147483648
	end
	-- every vertex inside an annulus 40..100 studs from the source, so nothing is rejected
	for i = 1, N do
		local ang = rnd() * 6.283185307179586
		local rad = 40 + rnd() * 60
		xs[i] = math.cos(ang) * rad
		zs[i] = math.sin(ang) * rad
	end
end

local outH = table.create(N, 0)
local outSx = table.create(N, 0)
local outSz = table.create(N, 0)
local sqrt, exp, cos, sin, floor = math.sqrt, math.exp, math.cos, math.sin, math.floor
local PI = math.pi

-- 1: Gaussian envelope ring, height only
local function gaussHeight(t: number)
	local c, k, q, A, r0 = 30.0, 0.004, 0.3, 4.0, 8.0
	local front = 40 + c * t
	for i = 1, N do
		local dx = xs[i]
		local dz = zs[i]
		local r = sqrt(dx * dx + dz * dz)
		local u = r - front
		outH[i] = A * sqrt(r0 / (r0 + r)) * exp(-k * u * u) * cos(q * u)
	end
end

-- 2: Gaussian envelope ring, height and exact slope
local function gaussSlope(t: number)
	local c, k, q, A, r0 = 30.0, 0.004, 0.3, 4.0, 8.0
	local front = 40 + c * t
	for i = 1, N do
		local dx = xs[i]
		local dz = zs[i]
		local r = sqrt(dx * dx + dz * dz)
		local u = r - front
		local env = exp(-k * u * u)
		local fall = sqrt(r0 / (r0 + r))
		local cs = cos(q * u)
		local sn = sin(q * u)
		local dfall = -0.5 * fall / (r0 + r)
		local dhdr = A * env * (dfall * cs - fall * (2 * k * u * cs + q * sn))
		local inv = 1 / r
		outH[i] = A * fall * env * cs
		outSx[i] = dhdr * dx * inv
		outSz[i] = dhdr * dz * inv
	end
end

-- 3: raised-cosine pulse (the wave particle waveform as a ring), height and slope, amplitude ~ 1/r
local function raisedCosine(t: number)
	local c, rho, A, r0 = 30.0, 24.0, 4.0, 8.0
	local front = 40 + c * t
	local w = PI / rho
	for i = 1, N do
		local dx = xs[i]
		local dz = zs[i]
		local r = sqrt(dx * dx + dz * dz)
		local u = r - front
		if u > -rho and u < rho then
			local amp = A * r0 / (r0 + r)
			local h = 0.5 * amp * (cos(w * u) + 1)
			local dhdr = -0.5 * amp * w * sin(w * u) - h / (r0 + r)
			local inv = 1 / r
			outH[i] = h
			outSx[i] = dhdr * dx * inv
			outSz[i] = dhdr * dz * inv
		else
			outH[i] = 0
			outSx[i] = 0
			outSz[i] = 0
		end
	end
end

-- 4: radial profile lookup (height and slope tables, linear interpolation), 1/sqrt(r) falloff
local LUT_N = 256
local LUT_SPAN = 400.0
local lutH = table.create(LUT_N + 2, 0)
local lutS = table.create(LUT_N + 2, 0)
for j = 1, LUT_N + 2 do
	local u = ((j - 1) / LUT_N - 0.5) * LUT_SPAN
	local env = exp(-0.004 * u * u)
	lutH[j] = env * cos(0.3 * u)
	lutS[j] = env * (-0.008 * u * cos(0.3 * u) - 0.3 * sin(0.3 * u))
end
local function lut(t: number)
	local c, A, r0 = 30.0, 4.0, 8.0
	local front = 40 + c * t
	local scale = LUT_N / LUT_SPAN
	local lo = front - LUT_SPAN * 0.5
	for i = 1, N do
		local dx = xs[i]
		local dz = zs[i]
		local r = sqrt(dx * dx + dz * dz)
		local f = (r - lo) * scale
		local j = floor(f)
		local w = f - j
		local h0 = lutH[j + 1]
		local s0 = lutS[j + 1]
		local amp = A * sqrt(r0 / (r0 + r))
		local inv = amp / r
		local s = s0 + (lutS[j + 2] - s0) * w
		outH[i] = amp * (h0 + (lutH[j + 2] - h0) * w)
		outSx[i] = s * dx * inv
		outSz[i] = s * dz * inv
	end
end

-- 5: Cauchy-Poisson far field with slope
local function cauchy(t: number)
	local g, a, H = 196.2, 5.0, 4.0
	local tt = t + 1.5
	local gt2 = g * tt * tt
	local C = H * a * a * gt2 / 2.8284271247461903
	local halfA2 = 0.5 * a * a
	for i = 1, N do
		local dx = xs[i]
		local dz = zs[i]
		local r2 = dx * dx + dz * dz
		local r = sqrt(r2)
		local inv = 1 / r
		local k0 = gt2 * 0.25 / r2
		local phase = k0 * r
		local env = C * inv * inv * inv * exp(-halfA2 * k0 * k0)
		local cs = cos(phase)
		local sn = sin(phase)
		local dhdr = env * ((-3 + 4 * halfA2 * k0 * k0) * inv * cs + k0 * sn)
		outH[i] = env * cs
		outSx[i] = dhdr * dx * inv
		outSz[i] = dhdr * dz * inv
	end
end

-- 6: submerged-body hump a^3 h / (x^2 + z^2 + h^2)^1.5 with slope (no exp, no trig)
local function hump(_t: number)
	local a3h = 6 * 6 * 6 * 20
	local h2 = 20 * 20
	for i = 1, N do
		local dx = xs[i]
		local dz = zs[i]
		local q = dx * dx + dz * dz + h2
		local inv = 1 / q
		local e = a3h * inv * sqrt(inv)
		local s = -3 * e * inv
		outH[i] = e
		outSx[i] = s * dx
		outSz[i] = s * dz
	end
end

-- 7: baseline: the loop and three table writes with no maths
local function baseline(_t: number)
	for i = 1, N do
		local dx = xs[i]
		local dz = zs[i]
		outH[i] = dx
		outSx[i] = dz
		outSz[i] = dx
	end
end

local function bench(name: string, fn: (number) -> any)
	for rep = 1, 20 do
		fn(rep * 0.01)
	end
	local best = math.huge
	for _ = 1, 7 do
		local t0 = os.clock()
		for rep = 1, REPS do
			fn(rep * 0.004)
		end
		local dt = os.clock() - t0
		if dt < best then
			best = dt
		end
	end
	print(string.format("%-44s %6.1f ns a covered vertex", name, best / (REPS * N) * 1e9))
end

bench("7 baseline loop, reads and writes only", baseline)
bench("1 Gaussian ring, height only", gaussHeight)
bench("2 Gaussian ring, height + exact slope", gaussSlope)
bench("3 raised-cosine pulse ring, height + slope", raisedCosine)
bench("4 lookup-table ring, height + slope", lut)
bench("5 Cauchy-Poisson ring, height + slope", cauchy)
bench("6 submerged-body hump, height + slope", hump)
