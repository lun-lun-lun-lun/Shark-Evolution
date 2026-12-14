--!strict
-- The game's own device-timing loop (src/client/Quality.luau, loopStep), to compare this PC with the phone reading.
local PROBE_SPAN = 2000000
local PROBE_STRIDE = 331

local function loopStep(stride: number): number
	local sink = 0
	local t0 = os.clock()
	for i = 1, PROBE_SPAN, stride do
		sink += math.sin(i * 0.001) * 0.5 + (i % 7) * 0.25
	end
	local steps = (PROBE_SPAN - 1) // stride + 1
	return (os.clock() - t0) / steps * 1e9 + sink * 0
end

for _, stride in { PROBE_STRIDE, 1 } do
	local best = math.huge
	for _ = 1, 200 do
		local took = loopStep(stride)
		if took > 0 and took < best then
			best = took
		end
		if stride == 1 then
			break
		end
	end
	if stride == 1 then
		for _ = 1, 4 do
			local took = loopStep(1)
			if took < best then
				best = took
			end
		end
	end
	print(string.format("stride %3d: %5.1f ns a step", stride, best))
end
