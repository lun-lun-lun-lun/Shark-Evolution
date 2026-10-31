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
local steepness: { number } = table.create(count, 0)
-- How far a wave shifts the surface sideways at most: steepness / wave number.
local reach: { number } = table.create(count, 0)
local amplitudeSum = 0

for i = 1, count do
	amplitude[i] = WaterConfig.WAVE_AMPLITUDE[i]
	waveNumber[i] = TAU / WaterConfig.WAVE_LENGTH[i]
	directionX[i] = WaterConfig.WAVE_DIR_X[i]
	directionZ[i] = WaterConfig.WAVE_DIR_Z[i]
	speed[i] = WaterConfig.WAVE_SPEED[i]
	phase[i] = WaterConfig.WAVE_PHASE[i]
	steepness[i] = WaterConfig.WAVE_STEEPNESS[i]
	reach[i] = steepness[i] / waveNumber[i]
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

-- Everything the surface needs at the sea's point (x, z) at server time t, as a Gerstner wave:
-- the height, the slope and the sideways shift towards the nearest crests. Drawn shifted, the
-- surface gets peaked crests and wide troughs; near a crest the shift squeezes the surface, which
-- steepens its slopes. Returns height, slopeX, slopeZ, shiftX, shiftZ.
function Swell.sample(x: number, z: number, t: number): (number, number, number, number, number)
	local height = 0
	local slopeX = 0
	local slopeZ = 0
	local shiftX = 0
	local shiftZ = 0
	local squeeze = 0
	for i = 1, count do
		local angle = waveNumber[i] * (directionX[i] * x + directionZ[i] * z - speed[i] * t) + phase[i]
		local s = math.sin(angle)
		local c = math.cos(angle)
		height += amplitude[i] * s
		local rise = amplitude[i] * waveNumber[i] * c
		slopeX += rise * directionX[i]
		slopeZ += rise * directionZ[i]
		local shift = reach[i] * c
		shiftX += shift * directionX[i]
		shiftZ += shift * directionZ[i]
		squeeze += steepness[i] * s
	end
	local stretch = math.max(1 - squeeze, 0.3)
	return height, slopeX / stretch, slopeZ / stretch, shiftX, shiftZ
end

-- Gameplay's sea surface (decision D15): the swell's height above sea level at world (x, z) and
-- server time t, as the shifted surface draws it. The shift moves the sea's points sideways, so
-- the point that ends up over (x, z) is found by undoing the shift once. Client physics, the
-- server's position checks and the drawn surface all use this, so they agree.
function Swell.height(x: number, z: number, t: number): number
	local _, _, _, shiftX, shiftZ = Swell.sample(x, z, t)
	return (Swell.sample(x - shiftX, z - shiftZ, t))
end

function Swell.amplitudeSum(): number
	return amplitudeSum
end

return Swell
