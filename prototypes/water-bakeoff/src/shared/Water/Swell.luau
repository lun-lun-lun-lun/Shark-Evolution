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
-- Swell.sampleRow's state: each wave's sine and cosine at the row's current point, and of the
-- angle it turns by from one point to the next, for rows `turnStep` studs apart.
local rowSin: { number } = table.create(count, 0)
local rowCos: { number } = table.create(count, 0)
local turnSin: { number } = table.create(count, 0)
local turnCos: { number } = table.create(count, 0)
local turnStep = -1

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

-- The sideways shift towards the crests at the sea's point (x, z), as Swell.sample gives it, from
-- the waves' cosines alone: half a sample's trigonometry.
function Swell.shift(x: number, z: number, t: number): (number, number)
	local shiftX = 0
	local shiftZ = 0
	for i = 1, count do
		local angle = waveNumber[i] * (directionX[i] * x + directionZ[i] * z - speed[i] * t) + phase[i]
		local shift = reach[i] * math.cos(angle)
		shiftX += shift * directionX[i]
		shiftZ += shift * directionZ[i]
	end
	return shiftX, shiftZ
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

-- Swell.sample at n points along x from (x0, z), `step` studs apart, written to the out arrays at
-- 1..n. Each wave's sine and cosine are taken once for the row and carried from point to point by
-- the angle-sum formulas, so a row of points costs about one sample's trigonometry. They agree
-- with Swell.sample to within 3e-6, at server time or after it (Studio, 2026-10-31).
function Swell.sampleRow(
	x0: number,
	z: number,
	t: number,
	step: number,
	n: number,
	heights: { number },
	slopesX: { number },
	slopesZ: { number },
	shiftsX: { number },
	shiftsZ: { number }
)
	if step ~= turnStep then
		turnStep = step
		for i = 1, count do
			local turn = waveNumber[i] * directionX[i] * step
			turnSin[i] = math.sin(turn)
			turnCos[i] = math.cos(turn)
		end
	end
	for i = 1, count do
		local angle = waveNumber[i] * (directionX[i] * x0 + directionZ[i] * z - speed[i] * t) + phase[i]
		rowSin[i] = math.sin(angle)
		rowCos[i] = math.cos(angle)
	end
	for k = 1, n do
		local height = 0
		local slopeX = 0
		local slopeZ = 0
		local shiftX = 0
		local shiftZ = 0
		local squeeze = 0
		for i = 1, count do
			local s = rowSin[i]
			local c = rowCos[i]
			height += amplitude[i] * s
			local rise = amplitude[i] * waveNumber[i] * c
			slopeX += rise * directionX[i]
			slopeZ += rise * directionZ[i]
			local shift = reach[i] * c
			shiftX += shift * directionX[i]
			shiftZ += shift * directionZ[i]
			squeeze += steepness[i] * s
			-- On to the next point: sin(a + d) and cos(a + d).
			rowSin[i] = s * turnCos[i] + c * turnSin[i]
			rowCos[i] = c * turnCos[i] - s * turnSin[i]
		end
		local stretch = math.max(1 - squeeze, 0.3)
		heights[k] = height
		slopesX[k] = slopeX / stretch
		slopesZ[k] = slopeZ / stretch
		shiftsX[k] = shiftX
		shiftsZ[k] = shiftZ
	end
end

-- Gameplay's sea surface (decision D15): the swell's height above sea level at world (x, z) and
-- server time t, as the shifted surface draws it. The shift moves the sea's points sideways, so
-- the point that ends up over (x, z) is found by undoing the shift once. Client physics, the
-- server's position checks and the drawn surface all use this, so they agree.
function Swell.height(x: number, z: number, t: number): number
	local shiftX, shiftZ = Swell.shift(x, z, t)
	return Swell.offset(x - shiftX, z - shiftZ, t)
end

function Swell.amplitudeSum(): number
	return amplitudeSum
end

return Swell
