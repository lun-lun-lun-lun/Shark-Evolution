--!strict
-- Runs a benchmark file twice through @lune/luau: once with native code generation off, once on,
-- to tell interpreted cost from compiled cost.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")

local path = process.args[1]
local source = fs.readFile(path)

for _, native in { false, true } do
	print(string.format("=== codegenEnabled = %s ===", tostring(native)))
	local bytecode = luau.compile(source, { optimizationLevel = 1, debugLevel = 1 })
	local fn = luau.load(bytecode, { debugName = "bench", codegenEnabled = native })
	fn()
end
