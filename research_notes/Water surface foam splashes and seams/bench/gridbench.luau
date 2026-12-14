--!strict
-- Micro-benchmark: what a stateful ripple grid costs per step in interpreted Luau.
-- Two-buffer wave equation (4 neighbours) and an iWave-style 13x13 convolution.
-- Run with: lune run gridbench.luau

local function twoBuffer(n: number, steps: number): number
	local size = n * n
	local a = table.create(size, 0)
	local b = table.create(size, 0)
	a[(n // 2) * n + n // 2] = 1
	local damping = 0.985
	local t0 = os.clock()
	for _ = 1, steps do
		for y = 1, n - 2 do
			local row = y * n
			for x = 2, n - 1 do
				local i = row + x
				b[i] = ((a[i - 1] + a[i + 1] + a[i - n] + a[i + n]) * 0.5 - b[i]) * damping
			end
		end
		a, b = b, a
	end
	return (os.clock() - t0) / steps
end

local function iwave(n: number, steps: number): number
	local P = 6
	local size = n * n
	local h = table.create(size, 0)
	local prev = table.create(size, 0)
	local vd = table.create(size, 0)
	local kernel = table.create((2 * P + 1) * (2 * P + 1), 0)
	for k = -P, P do
		for l = -P, P do
			kernel[(k + P) * (2 * P + 1) + (l + P) + 1] = 1 / (1 + k * k + l * l)
		end
	end
	h[(n // 2) * n + n // 2] = 1
	local alpha, dt, g = 0.3, 1 / 30, 9.8
	local c1 = (2 - alpha * dt) / (1 + alpha * dt)
	local c2 = 1 / (1 + alpha * dt)
	local c3 = g * dt * dt / (1 + alpha * dt)
	local w = 2 * P + 1
	local t0 = os.clock()
	for _ = 1, steps do
		for y = P, n - P - 1 do
			for x = P + 1, n - P do
				local sum = 0
				local base = (y - P) * n + (x - P)
				local ki = 1
				for _k = 0, w - 1 do
					for l = 0, w - 1 do
						sum += kernel[ki] * h[base + l]
						ki += 1
					end
					base += n
				end
				vd[y * n + x] = sum
			end
		end
		for i = 1, size do
			local temp = h[i]
			h[i] = temp * c1 - prev[i] * c2 - vd[i] * c3
			prev[i] = temp
		end
	end
	return (os.clock() - t0) / steps
end

for _, n in { 32, 64, 128 } do
	twoBuffer(n, 20)
	local best = math.huge
	for _ = 1, 5 do
		local t = twoBuffer(n, 100)
		if t < best then
			best = t
		end
	end
	print(string.format("two-buffer %3dx%-3d  %7.3f ms a step   %5.1f ns a cell", n, n, best * 1000, best / (n * n) * 1e9))
end

for _, n in { 32, 64 } do
	iwave(n, 2)
	local best = math.huge
	for _ = 1, 3 do
		local t = iwave(n, 5)
		if t < best then
			best = t
		end
	end
	print(string.format("iWave 13x13 %3dx%-3d  %7.3f ms a step   %5.1f ns a cell", n, n, best * 1000, best / (n * n) * 1e9))
end
