--!nocheck
-- Whether this module runs as native code: the same loop as NativeCheck (which has --!native), timed. Compare the two.
local PlainCheck = {}

function PlainCheck.run(): number
	local sink = 0
	local t0 = os.clock()
	for i = 1, 2000000 do
		sink += math.sin(i * 0.001) * 0.5 + (i % 7) * 0.25
	end
	local ns = (os.clock() - t0) / 2000000 * 1e9
	return ns + sink * 0
end

return PlainCheck
