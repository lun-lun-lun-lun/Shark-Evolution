--!strict
-- Micro-benchmark: what one ripple source costs per vertex in interpreted Luau.
-- Run with: lune run ringbench.luau
-- Own measurement for research notes; a PC, not a phone.

local N = 2000
local REPS = 300

local xs = table.create(N, 0)
local zs = table.create(N, 0)
do
	local seed = 12345
	local function rnd(): number
		seed = (seed * 1103515245 + 12345) % 2147483648
		return seed / 2147483648
	end
	for i = 1, N do
		xs[i] = (rnd() - 0.5) * 256
		zs[i] = (rnd() - 0.5) * 256
	end
end

local outH = table.create(N, 0)
local outSx = table.create(N, 0)
local outSz = table.create(N, 0)

local sqrt, exp, cos, sin, floor = math.sqrt, math.exp, math.cos, math.sin, math.floor

-- A: the simple game ring: Gaussian envelope riding at speed c, a cosine inside it,
-- amplitude falling as 1/sqrt(r), with the exact slope.
local function ringSimple(t: number)
	local cx, cz = 3.0, -7.0
	local c, k, q, A, r0 = 30.0, 0.004, 0.3, 4.0, 8.0
	local front = c * t
	for i = 1, N do
		local dx = xs[i] - cx
		local dz = zs[i] - cz
		local r = sqrt(dx * dx + dz * dz) + 1e-3
		local u = r - front
		local env = exp(-k * u * u)
		local fall = sqrt(r0 / (r0 + r))
		local cs = cos(q * u)
		local sn = sin(q * u)
		local h = A * fall * env * cs
		-- dh/dr = A * [ fall' * env * cs + fall * env * (-2 k u) * cs - fall * env * q * sn ]
		local dfall = -0.5 * fall / (r0 + r)
		local dhdr = A * env * (dfall * cs - fall * (2 * k * u * cs + q * sn))
		local inv = 1 / r
		outH[i] = h
		outSx[i] = dhdr * dx * inv
		outSz[i] = dhdr * dz * inv
	end
end

-- B: Cauchy-Poisson far field for a Gaussian hump of height H and radius a:
-- eta = H a^2 g t^2 / (2^1.5 r^3) * exp(-(k0 a)^2 / 2) * cos(g t^2 / (4 r)),  k0 = g t^2 / (4 r^2)
local function ringCauchy(t: number)
	local cx, cz = 3.0, -7.0
	local g, a, H = 196.2, 5.0, 4.0
	local gt2 = g * t * t
	local C = H * a * a * gt2 / 2.8284271247461903
	local halfA2 = 0.5 * a * a
	for i = 1, N do
		local dx = xs[i] - cx
		local dz = zs[i] - cz
		local r2 = dx * dx + dz * dz + 1e-3
		local r = sqrt(r2)
		local inv = 1 / r
		local k0 = gt2 * 0.25 / r2
		local phase = k0 * r
		local env = C * inv * inv * inv * exp(-halfA2 * k0 * k0)
		local cs = cos(phase)
		local sn = sin(phase)
		-- d(phase)/dr = -k0 ; d(env)/dr = env * (-3/r + 2 a^2 k0^2 / r)
		local dhdr = env * ((-3 + 4 * halfA2 * k0 * k0) * inv * cs + k0 * sn)
		outH[i] = env * cs
		outSx[i] = dhdr * dx * inv
		outSz[i] = dhdr * dz * inv
	end
end

-- C: a precomputed radial profile (height and slope against distance from the ring's front),
-- read with linear interpolation; 1/sqrt(r) falloff applied outside the table.
local LUT_N = 256
local LUT_SPAN = 96.0 -- studs of profile, centred on the front
local lutH = table.create(LUT_N + 2, 0)
local lutS = table.create(LUT_N + 2, 0)
for j = 1, LUT_N + 2 do
	local u = ((j - 1) / LUT_N - 0.5) * LUT_SPAN
	local env = exp(-0.004 * u * u)
	lutH[j] = env * cos(0.3 * u)
	lutS[j] = env * (-0.008 * u * cos(0.3 * u) - 0.3 * sin(0.3 * u))
end
local function ringLut(t: number)
	local cx, cz = 3.0, -7.0
	local c, A, r0 = 30.0, 4.0, 8.0
	local front = c * t
	local scale = LUT_N / LUT_SPAN
	local half = LUT_SPAN * 0.5
	local lo = front - half
	local hi = front + half
	local lo2 = if lo > 0 then lo * lo else 0
	local hi2 = hi * hi
	for i = 1, N do
		local dx = xs[i] - cx
		local dz = zs[i] - cz
		local r2 = dx * dx + dz * dz
		if r2 > lo2 and r2 < hi2 then
			local r = sqrt(r2)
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
		else
			outH[i] = 0
			outSx[i] = 0
			outSz[i] = 0
		end
	end
end

-- D: the cull alone (every vertex outside the band).
local function cullOnly(_t: number)
	local cx, cz = 3000.0, -7000.0
	local lo2, hi2 = 100.0, 400.0
	local n = 0
	for i = 1, N do
		local dx = xs[i] - cx
		local dz = zs[i] - cz
		local r2 = dx * dx + dz * dz
		if r2 > lo2 and r2 < hi2 then
			n += 1
		end
	end
	return n
end

-- E: a dent and rebound: a bell exp(-(r/R)^2) with a time factor worked out once per frame.
local function dent(t: number)
	local cx, cz = 3.0, -7.0
	local R, depth = 12.0, 5.0
	local timeFactor = -depth * cos(6.28 * t / 0.9) * exp(-t / 0.7)
	local invR2 = 1 / (R * R)
	local cut2 = 9 * R * R
	for i = 1, N do
		local dx = xs[i] - cx
		local dz = zs[i] - cz
		local r2 = dx * dx + dz * dz
		if r2 < cut2 then
			local h = timeFactor * exp(-r2 * invR2)
			local s = -2 * invR2 * h
			outH[i] = h
			outSx[i] = s * dx
			outSz[i] = s * dz
		else
			outH[i] = 0
			outSx[i] = 0
			outSz[i] = 0
		end
	end
end

local function bench(name: string, fn: (number) -> any)
	-- warm up
	for rep = 1, 20 do
		fn(0.5 + rep * 0.01)
	end
	local best = math.huge
	for _ = 1, 5 do
		local t0 = os.clock()
		for rep = 1, REPS do
			fn(0.5 + rep * 0.005)
		end
		local dt = os.clock() - t0
		if dt < best then
			best = dt
		end
	end
	local perVertex = best / (REPS * N) * 1e9
	print(string.format("%-28s %7.1f ns per vertex   %6.3f ms per 1000 vertices", name, perVertex, perVertex * 1000 / 1e6))
end

bench("A simple ring (exp,cos,sin)", ringSimple)
bench("B Cauchy-Poisson ring", ringCauchy)
bench("C LUT profile ring", ringLut)
bench("D cull only (all rejected)", cullOnly)
bench("E dent bell (exp)", dent)
