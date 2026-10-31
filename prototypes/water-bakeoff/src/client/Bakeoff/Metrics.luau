--!strict
-- Per-leg frame time, water code time and memory for the water bake-off. Each leg prints one
-- BAKEOFF| line, which Studio also writes to its log file for tools/record.py to collect. The
-- water code's time is also split by part (Metrics.PARTS), each printed as a mean and a p95.

local Stats = game:GetService("Stats")

local CAPACITY = 8192
local MEMORY_TAGS = { "TerrainVoxels", "GraphicsTerrain", "GraphicsMeshParts", "GraphicsParticles", "GraphicsTexture" }
local RENDER_STATS = { "SceneDrawcallCount", "RenderCPUFrameTime", "RenderGPUFrameTime" }

local frameMs: { number } = table.create(CAPACITY, 0)
local waterMs: { number } = table.create(CAPACITY, 0)
-- fx: the camera's surface height, the look and the underwater dressing, timed apart from water.
local PARTS = { "fx", "surface", "splashes", "whitecaps", "foam", "shore" }
local partMs: { { number } } = {}
for index = 1, #PARTS do
	partMs[index] = table.create(CAPACITY, 0)
end
local renderSums: { number } = table.create(#RENDER_STATS, 0)
local renderReadable: { boolean } = table.create(#RENDER_STATS, true)
local count = 0
local renderSamples = 0
local variant = ""
local leg = ""
local active = false
local runningFrame = 16.7
local runningWater = 0

local Metrics = {}

Metrics.PARTS = PARTS

local function readStat(name: string): number?
	local ok, value = pcall(function()
		return (Stats :: any)[name]
	end)
	if ok and typeof(value) == "number" then
		return value
	end
	return nil
end

local function memoryForTag(name: string): number
	local ok, value = pcall(function()
		return Stats:GetMemoryUsageMbForTag((Enum.DeveloperMemoryTag :: any)[name])
	end)
	return if ok and typeof(value) == "number" then value else -1
end

local function totalMemory(): number
	local ok, value = pcall(function()
		return Stats:GetTotalMemoryUsageMb()
	end)
	return if ok and typeof(value) == "number" then value else -1
end

local function percentile(values: { number }, n: number, p: number): number
	local sorted = table.create(n, 0)
	table.move(values, 1, n, 1, sorted)
	table.sort(sorted)
	return sorted[math.clamp(math.ceil(p * n), 1, n)]
end

function Metrics.begin(variantName: string, legName: string, isLeg: boolean)
	variant = variantName
	leg = legName
	active = isLeg
	count = 0
	renderSamples = 0
	for index = 1, #RENDER_STATS do
		renderSums[index] = 0
	end
end

local function mean(values: { number }, n: number): number
	local sum = 0
	for index = 1, n do
		sum += values[index]
	end
	return sum / n
end

-- parts: each part's milliseconds this frame, in Metrics.PARTS order.
function Metrics.frame(dt: number, waterMilliseconds: number, parts: { number })
	local ms = dt * 1000
	runningFrame += (ms - runningFrame) * 0.05
	runningWater += (waterMilliseconds - runningWater) * 0.05
	if not active or count >= CAPACITY then
		return
	end
	count += 1
	frameMs[count] = ms
	waterMs[count] = waterMilliseconds
	for index = 1, #PARTS do
		partMs[index][count] = parts[index]
	end
	if count % 10 == 0 then
		renderSamples += 1
		for index, name in RENDER_STATS do
			if renderReadable[index] then
				local value = readStat(name)
				if value then
					renderSums[index] += value
				else
					renderReadable[index] = false
				end
			end
		end
	end
end

function Metrics.finish()
	if not active then
		return
	end
	active = false
	if count == 0 then
		return
	end
	local totalMs = 0
	for index = 1, count do
		totalMs += frameMs[index]
	end
	local fields = {
		"BAKEOFF",
		"variant=" .. variant,
		"leg=" .. leg,
		("frames=%d"):format(count),
		("fps=%.1f"):format(count / (totalMs / 1000)),
		("ft_p50=%.2f"):format(percentile(frameMs, count, 0.5)),
		("ft_p95=%.2f"):format(percentile(frameMs, count, 0.95)),
		("ft_p99=%.2f"):format(percentile(frameMs, count, 0.99)),
		("water_p50=%.3f"):format(percentile(waterMs, count, 0.5)),
		("water_p95=%.3f"):format(percentile(waterMs, count, 0.95)),
		("water_max=%.3f"):format(percentile(waterMs, count, 1)),
		("water_mean=%.4f"):format(mean(waterMs, count)),
		("mem=%.0f"):format(totalMemory()),
	}
	for index, name in PARTS do
		table.insert(fields, ("%s_mean=%.4f"):format(name, mean(partMs[index], count)))
		table.insert(fields, ("%s_p95=%.4f"):format(name, percentile(partMs[index], count, 0.95)))
	end
	for _, name in MEMORY_TAGS do
		table.insert(fields, ("%s=%.1f"):format(name, memoryForTag(name)))
	end
	if renderSamples > 0 then
		for index, name in RENDER_STATS do
			if renderReadable[index] then
				table.insert(fields, ("%s=%.2f"):format(name, renderSums[index] / renderSamples))
			end
		end
	end
	print(table.concat(fields, "|"))
end

function Metrics.running(): (number, number)
	return runningFrame, runningWater
end

return Metrics
