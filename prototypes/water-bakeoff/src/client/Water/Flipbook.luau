--!strict
-- Spec: wiki/systems/water.md (Look)
-- The surface's ripple loop, as Terrain water draws its own: one MaterialVariant per frame in
-- MaterialService.WaterFlipbook, for tops (FLIPBOOK_TOP_MATERIAL) and undersides
-- (FLIPBOOK_UNDER_MATERIAL). This module checks the frames exist, sets the tunable settings on this
-- client's copies, and says which frame is due; the surface puts it on its parts.

local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))

local FRAMES = WaterConfig.FLIPBOOK_FRAMES

local topNames: { string } = table.create(FRAMES, "")
local underNames: { string } = table.create(FRAMES, "")
local available = false
local interval = 1 / WaterConfig.FLIPBOOK_HZ[1]
local status = "not set up"

local Flipbook = {}

-- The variants come from the place, so these writes change only this client's copy.
function Flipbook.init(): boolean
	local folder = MaterialService:WaitForChild("WaterFlipbook", 10)
	if folder == nil then
		status = "MISSING MaterialService.WaterFlipbook"
		return false
	end
	local found = 0
	for index = 1, FRAMES do
		topNames[index] = ("%s%02d"):format(WaterConfig.FLIPBOOK_TOP_PREFIX, index)
		underNames[index] = ("%s%02d"):format(WaterConfig.FLIPBOOK_UNDER_PREFIX, index)
		local top = folder:FindFirstChild(topNames[index])
		local under = folder:FindFirstChild(underNames[index])
		if top and top:IsA("MaterialVariant") and under and under:IsA("MaterialVariant") then
			found += 1
			top.StudsPerTile = WaterConfig.FLIPBOOK_STUDS
			top.EmissiveStrength = WaterConfig.TOP_GLOW
			top.EmissiveTint = WaterConfig.TOP_GLOW_TINT
			under.StudsPerTile = WaterConfig.FLIPBOOK_STUDS
			under.EmissiveStrength = WaterConfig.UNDERSIDE_GLOW
			under.EmissiveTint = WaterConfig.UNDERSIDE_GLOW_TINT
		end
	end
	available = found == FRAMES
	status = if available
		then ("flipbook %d frames, %d studs"):format(FRAMES, WaterConfig.FLIPBOOK_STUDS)
		else ("MISSING flipbook frames, %d of %d found"):format(found, FRAMES)
	return available
end

function Flipbook.isAvailable(): boolean
	return available
end

function Flipbook.describe(): string
	return status
end

function Flipbook.setTier(tier: number)
	interval = 1 / WaterConfig.FLIPBOOK_HZ[tier + 1]
end

-- The frame follows the clock, not a counter, so a slow frame skips ahead instead of slowing the loop.
function Flipbook.frameAt(now: number): number
	return math.floor(now / interval) % FRAMES + 1
end

function Flipbook.topName(index: number): string
	return topNames[index]
end

function Flipbook.underName(index: number): string
	return underNames[index]
end

return Flipbook
