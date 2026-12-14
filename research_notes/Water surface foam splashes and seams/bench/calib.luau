--!strict
-- Calibration: what the loop itself, plain arithmetic, a table access and a maths call cost here.
local M = 5000000
local sqrt, exp, cos = math.sqrt, math.exp, math.cos

local function time(name: string, fn: () -> number)
	fn()
	local best = math.huge
	for _ = 1, 3 do
		local t0 = os.clock()
		fn()
		local dt = os.clock() - t0
		if dt < best then
			best = dt
		end
	end
	print(string.format("%-34s %6.1f ns an iteration", name, best / M * 1e9))
end

time("empty for loop", function()
	local s = 0
	for i = 1, M do
	end
	return s
end)

time("1 add", function()
	local s = 0
	for i = 1, M do
		s += i
	end
	return s
end)

time("11 adds and multiplies", function()
	local s = 0
	for i = 1, M do
		local a = i * 0.5
		local b = a + 3
		local c = b * a
		local d = c + b
		local e = d * 0.25
		local f = e + a
		local g = f * b
		local h = g + c
		local k = h * 0.125
		local l = k + d
		s += l
	end
	return s
end)

time("1 add + sqrt", function()
	local s = 0
	for i = 1, M do
		s += sqrt(i)
	end
	return s
end)

time("1 add + exp", function()
	local s = 0
	for i = 1, M do
		s += exp(-i * 1e-7)
	end
	return s
end)

time("1 add + cos", function()
	local s = 0
	for i = 1, M do
		s += cos(i * 1e-3)
	end
	return s
end)

local arr = table.create(1024, 1.5)
time("1 add + table read", function()
	local s = 0
	for i = 1, M do
		s += arr[i % 1024 + 1]
	end
	return s
end)

time("table write", function()
	for i = 1, M do
		arr[i % 1024 + 1] = i
	end
	return 0
end)
