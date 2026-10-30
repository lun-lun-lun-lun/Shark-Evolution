--!strict
--!native
-- Spec: wiki/systems/water.md (Swell)
-- Pure: every client gets the same height for the same position and server time.

local WaterConfig = require(script.Parent.WaterConfig)

local TAU = 2 * math.pi

local count = #WaterConfig.WAVE_AMPLITUDE
local amplitude: { number } = table.create(count, 0)
local waveNumber: { number } = table.create(count, 0)
local directionX: { number } = table.create(count, 0)
local directionZ: { number } = table.create(count, 0)
local speed: { number } = table.create(count, 0)
local phase: { number } = table.create(count, 0)
local amplitudeSum = 0

for i = 1, count do
	amplitude[i] = WaterConfig.WAVE_AMPLITUDE[i]
	waveNumber[i] = TAU / WaterConfig.WAVE_LENGTH[i]
	directionX[i] = WaterConfig.WAVE_DIR_X[i]
	directionZ[i] = WaterConfig.WAVE_DIR_Z[i]
	speed[i] = WaterConfig.WAVE_SPEED[i]
	phase[i] = WaterConfig.WAVE_PHASE[i]
	amplitudeSum += amplitude[i]
end

local Swell = {}

-- Height of the swell above sea level, in studs, at world (x, z) and server time t.
-- Takes plain numbers: Vector3 components are single precision, too coarse for server time.
function Swell.offset(x: number, z: number, t: number): number
	local sum = 0
	for i = 1, count do
		sum += amplitude[i] * math.sin(
			waveNumber[i] * (directionX[i] * x + directionZ[i] * z - speed[i] * t) + phase[i]
		)
	end
	return sum
end

-- The swell's slope (∂h/∂x, ∂h/∂z) at world (x, z) and server time t. Tilting bones to it lets
-- the swell catch the light; moving them only up and down leaves the surface lit as if flat.
function Swell.slope(x: number, z: number, t: number): (number, number)
	local slopeX = 0
	local slopeZ = 0
	for i = 1, count do
		local k = waveNumber[i]
		local c = amplitude[i] * k * math.cos(k * (directionX[i] * x + directionZ[i] * z - speed[i] * t) + phase[i])
		slopeX += c * directionX[i]
		slopeZ += c * directionZ[i]
	end
	return slopeX, slopeZ
end

function Swell.amplitudeSum(): number
	return amplitudeSum
end

return Swell
