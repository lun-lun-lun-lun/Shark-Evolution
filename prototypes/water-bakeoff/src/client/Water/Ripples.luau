--!strict
--!native
-- Spec: wiki/systems/water.md (Ripples, tier 2)
-- Ring waves that big splashes add to the swell bones. Fixed-size arrays; nothing is allocated.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))

local TAU = 2 * math.pi
local MAX = WaterConfig.MAX_RIPPLES
local AMPLITUDE = WaterConfig.RIPPLE_AMPLITUDE
local WAVELENGTH = WaterConfig.RIPPLE_WAVELENGTH
local SPEED = WaterConfig.RIPPLE_SPEED
local DECAY = WaterConfig.RIPPLE_DECAY
local LIFETIME = WaterConfig.RIPPLE_LIFETIME

local centreX: { number } = table.create(MAX, 0)
local centreZ: { number } = table.create(MAX, 0)
local startTime: { number } = table.create(MAX, 0)
local strength: { number } = table.create(MAX, 0)
local alive: { boolean } = table.create(MAX, false)
local aliveCount = 0

local Ripples = {}

function Ripples.add(x: number, z: number, now: number, splashStrength: number)
	local slot = 0
	local weakest = math.huge
	for i = 1, MAX do
		if not alive[i] then
			slot = i
			break
		end
		local current = strength[i] * math.exp(-(now - startTime[i]) / DECAY)
		if current < weakest then
			weakest = current
			slot = i
		end
	end
	if not alive[slot] then
		aliveCount += 1
	end
	alive[slot] = true
	centreX[slot] = x
	centreZ[slot] = z
	startTime[slot] = now
	strength[slot] = splashStrength
end

function Ripples.prune(now: number)
	if aliveCount == 0 then
		return
	end
	for i = 1, MAX do
		if alive[i] and now - startTime[i] >= LIFETIME then
			alive[i] = false
			aliveCount -= 1
		end
	end
end

function Ripples.clear()
	for i = 1, MAX do
		alive[i] = false
	end
	aliveCount = 0
end

-- Summed ripple height at world (x, z), in studs.
function Ripples.sample(x: number, z: number, now: number): number
	if aliveCount == 0 then
		return 0
	end
	local sum = 0
	for i = 1, MAX do
		if alive[i] then
			local age = now - startTime[i]
			local front = SPEED * age
			local dx = x - centreX[i]
			local dz = z - centreZ[i]
			local r = math.sqrt(dx * dx + dz * dz)
			if r <= front then
				sum += AMPLITUDE * strength[i] * math.exp(-age / DECAY) * math.sin(TAU * (r - front) / WAVELENGTH)
			end
		end
	end
	return sum
end

return Ripples
