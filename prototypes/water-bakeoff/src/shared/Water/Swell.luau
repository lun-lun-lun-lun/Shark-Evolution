--!strict
--!native
-- Spec: wiki/systems/water.md (Swell)
-- Pure: every client gets the same height for the same position and server time.

local WaterConfig = require(script.Parent.WaterConfig)
local Rogue = require(script.Parent.Rogue)
local OceanField = require(script.Parent.OceanField)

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
-- How much of the swell each point of the sea keeps, near land that stands above it (Swell.setCoasts): a byte (255 for
-- all of it) per grid point, CALM_CELL studs apart, across the map. Nil on a map without any, which costs one test.
local CALM_CELL = WaterConfig.CALM_CELL
local calmCells: buffer? = nil
local calmSize = 0
local calmHalf = 0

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

-- The FFT wave field while it's the sea (the map's since 2026-11-12, wiki/systems/water.md, The sea), nil for the
-- swell. Swell.height answers from it, so gameplay follows the sea that's drawn (D15), and so do the samplers below
-- (offset, shift, sample, sampleRow): the swell patch draws the same field from them where a client can't make the
-- tiles.
local ocean: OceanField.Field? = nil

function Swell.setOcean(field: OceanField.Field?)
	ocean = field
end

function Swell.ocean(): OceanField.Field?
	return ocean
end

-- How much of the swell the sea keeps at (x, z): 1 in open water, down to CALM_FLOOR at a shore.
local function calmAt(x: number, z: number): number
	local cells = calmCells
	if cells == nil then
		return 1
	end
	local u = (x + calmHalf) / CALM_CELL
	local v = (z + calmHalf) / CALM_CELL
	local i = u // 1
	local j = v // 1
	if i < 0 or j < 0 or i >= calmSize - 1 or j >= calmSize - 1 then
		return 1
	end
	local fu = u - i
	local fv = v - j
	local at = j * calmSize + i
	local a = buffer.readu8(cells, at)
	local b = buffer.readu8(cells, at + 1)
	local c = buffer.readu8(cells, at + calmSize)
	local d = buffer.readu8(cells, at + calmSize + 1)
	return (a + (b - a) * fu + (c - a) * fv + (a - b - c + d) * fu * fv) / 255
end

Swell.calm = calmAt

-- Calm the swell near the map's shores: MapData.COASTS and MapData.HALF, or nil for none. Reefs don't count, as the land has
-- to stand above the sea. The server and every client call this with the same data, so they get the same sea (D15).
function Swell.setCoasts(coasts: { any }?, half: number)
	calmCells = nil
	if coasts == nil then
		return
	end
	local reach = WaterConfig.CALM_REACH
	local floor = WaterConfig.CALM_FLOOR
	local size = math.ceil(2 * half / CALM_CELL) + 1
	local cells = buffer.create(size * size)
	buffer.fill(cells, 0, 255)
	local found = false
	for _, coast in coasts do
		if coast.kind == "shore" then
			local data = coast.points
			local points = #data // 6
			for index = 1, if coast.closed then points else points - 1 do
				found = true
				local ax, az = data[(index - 1) * 6 + 1], data[(index - 1) * 6 + 2]
				local other = index % points
				local bx, bz = data[other * 6 + 1], data[other * 6 + 2]
				local abx, abz = bx - ax, bz - az
				local squared = math.max(abx * abx + abz * abz, 1e-6)
				local i0 = math.max(math.floor((math.min(ax, bx) - reach + half) / CALM_CELL), 0)
				local i1 = math.min(math.ceil((math.max(ax, bx) + reach + half) / CALM_CELL), size - 1)
				local j0 = math.max(math.floor((math.min(az, bz) - reach + half) / CALM_CELL), 0)
				local j1 = math.min(math.ceil((math.max(az, bz) + reach + half) / CALM_CELL), size - 1)
				for j = j0, j1 do
					local pz = j * CALM_CELL - half
					for i = i0, i1 do
						local px = i * CALM_CELL - half
						local along = math.clamp(((px - ax) * abx + (pz - az) * abz) / squared, 0, 1)
						local dx = px - (ax + abx * along)
						local dz = pz - (az + abz * along)
						local x = math.clamp(math.sqrt(dx * dx + dz * dz) / reach, 0, 1)
						local keep = floor + (1 - floor) * x * x * (3 - 2 * x)
						local at = j * size + i
						local byte = math.round(255 * keep)
						if byte < buffer.readu8(cells, at) then
							buffer.writeu8(cells, at, byte)
						end
					end
				end
			end
		end
	end
	if found then
		calmCells = cells
		calmSize = size
		calmHalf = half
	end
end

-- Height of the swell above sea level, in studs, at world (x, z) and server time t.
-- Takes plain numbers: Vector3 components are single precision, too coarse for server time.
function Swell.offset(x: number, z: number, t: number): number
	local field = ocean
	if field then
		local height = OceanField.point(field, x, z, t)
		return height * calmAt(x, z)
	end
	local sum = 0
	for i = 1, count do
		sum += amplitude[i] * math.sin(
			waveNumber[i] * (directionX[i] * x + directionZ[i] * z - speed[i] * t) + phase[i]
		)
	end
	return sum * calmAt(x, z)
end

-- The sideways shift towards the crests at the sea's point (x, z), as Swell.sample gives it, from
-- the waves' cosines alone: half a sample's trigonometry.
function Swell.shift(x: number, z: number, t: number): (number, number)
	local field = ocean
	if field then
		local _, fieldX, fieldZ = OceanField.point(field, x, z, t)
		local keep = calmAt(x, z)
		return fieldX * keep, fieldZ * keep
	end
	local shiftX = 0
	local shiftZ = 0
	for i = 1, count do
		local angle = waveNumber[i] * (directionX[i] * x + directionZ[i] * z - speed[i] * t) + phase[i]
		local shift = reach[i] * math.cos(angle)
		shiftX += shift * directionX[i]
		shiftZ += shift * directionZ[i]
	end
	local calm = calmAt(x, z)
	return shiftX * calm, shiftZ * calm
end

-- Everything the surface needs at the sea's point (x, z) at server time t, as a Gerstner wave:
-- the height, the slope and the sideways shift towards the nearest crests. Drawn shifted, the
-- surface gets peaked crests and wide troughs; near a crest the shift squeezes the surface, which
-- steepens its slopes. Returns height, slopeX, slopeZ, shiftX, shiftZ.
function Swell.sample(x: number, z: number, t: number): (number, number, number, number, number)
	local field = ocean
	if field then
		local fieldHeight, fieldSlopeX, fieldSlopeZ, fieldX, fieldZ = OceanField.sample(field, x, z, t)
		local keep = calmAt(x, z)
		return fieldHeight * keep, fieldSlopeX * keep, fieldSlopeZ * keep, fieldX * keep, fieldZ * keep
	end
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
	local calm = calmAt(x, z)
	local stretch = math.max(1 - squeeze * calm, 0.3)
	return height * calm, slopeX * calm / stretch, slopeZ * calm / stretch, shiftX * calm, shiftZ * calm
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
	local field = ocean
	if field then
		for k = 1, n do
			local x = x0 + (k - 1) * step
			local fieldHeight, fieldSlopeX, fieldSlopeZ, fieldX, fieldZ = OceanField.sample(field, x, z, t)
			local keep = calmAt(x, z)
			heights[k] = fieldHeight * keep
			slopesX[k] = fieldSlopeX * keep
			slopesZ[k] = fieldSlopeZ * keep
			shiftsX[k] = fieldX * keep
			shiftsZ[k] = fieldZ * keep
		end
		return
	end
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
		local calm = calmAt(x0 + (k - 1) * step, z)
		local stretch = math.max(1 - squeeze * calm, 0.3)
		heights[k] = height * calm
		slopesX[k] = slopeX * calm / stretch
		slopesZ[k] = slopeZ * calm / stretch
		shiftsX[k] = shiftX * calm
		shiftsZ[k] = shiftZ * calm
	end
end

-- Gameplay's sea surface (decision D15): the swell's height above sea level at world (x, z) and
-- server time t, as the shifted surface draws it. The shift moves the sea's points sideways, so
-- the point that ends up over (x, z) is found by undoing the shift once. Client physics, the
-- server's position checks and the drawn surface all use this, so they agree. Rogue waves (Rogue.luau)
-- count, when they're on.
function Swell.height(x: number, z: number, t: number): number
	local field = ocean
	if field then
		return OceanField.height(field, x, z, t, calmAt(x, z))
	end
	local shiftX, shiftZ = Swell.shift(x, z, t)
	if Rogue.ON then
		-- A rogue wave stands on the swell and shifts the surface towards its crest too. It dies down near land as well.
		local calm = calmAt(x, z)
		local rogueX, rogueZ = Rogue.shift(x, z, t)
		local sx = x - shiftX - rogueX * calm
		local sz = z - shiftZ - rogueZ * calm
		return Swell.offset(sx, sz, t) + Rogue.offset(sx, sz, t) * calm
	end
	return Swell.offset(x - shiftX, z - shiftZ, t)
end

-- How far the swell's waves reach from sea level at most, their amplitudes summed; while the wave field is the sea, as
-- far down as its deepest trough if that's further (SwimStep.surfaceFloor counts on nothing being lower).
function Swell.amplitudeSum(): number
	local field = ocean
	if field then
		return math.max(amplitudeSum, field.deepest)
	end
	return amplitudeSum
end

-- The x of one of the first wave's crests at time t, for a first wave that runs along +x. The sea paint's bands travel
-- with it.
function Swell.firstCrestX(t: number): number
	return (math.pi / 2 - phase[1]) / waveNumber[1] + speed[1] * t
end

return Swell
