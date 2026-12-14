--!strict
--!native
-- Spec: wiki/systems/water.md (Heave)
-- Splashes moving the swell mesh. An entry dents the water under the shark, along its whole body
-- for a belly flop; the dent rebounds into a hump and settles, and a ring runs out from its edge, a
-- crest with a trough behind, lower as it spreads. A leap lifts a mound instead. The surface adds
-- the height and slope to its bones; drawnHeight leaves them out, so a shark's own dent can't read
-- as it leaving the water. Fixed-size arrays; nothing is allocated. Since 2026-11-24 the tile sea draws it too
-- (OceanTiles.setHeave), on its nearest level.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))

local TAU = 2 * math.pi
local MAX = WaterConfig.MAX_RIPPLES
local REBOUND = WaterConfig.RIPPLE_REBOUND
local DECAY = WaterConfig.RIPPLE_DECAY
local RING_SHARE = WaterConfig.RIPPLE_RING_SHARE
local WAVELENGTH = WaterConfig.RIPPLE_WAVELENGTH
local SPEED = WaterConfig.RIPPLE_SPEED
local PATCH = WaterConfig.PATCH_SIZE
-- The dent forms in about three of these, seconds at the reference size: a slap, not a pop.
local FORM_TIME = 0.06
-- The ring's shape, sin(2πu) · sin²(πu) for u from 0 at its front to 1 a wavelength behind, peaks
-- at u = 1/3 at this, 3√3 / 8; its trough at u = 2/3 is as deep.
local RING_PEAK = 3 * math.sqrt(3) / 8
-- The ring outlives the dent by this much, so it reads as the dent's water running off.
local RING_DECAY = 2.2
-- The ring rises over this share of a bell width outside the bell.
local RING_EDGE = 0.5

local centreX: { number } = table.create(MAX, 0)
local centreZ: { number } = table.create(MAX, 0)
local axisX: { number } = table.create(MAX, 1)
local axisZ: { number } = table.create(MAX, 0)
local reach: { number } = table.create(MAX, 0)
local startTime: { number } = table.create(MAX, 0)
local ends: { number } = table.create(MAX, 0)
local amplitude: { number } = table.create(MAX, 0)
local ringAmplitude: { number } = table.create(MAX, 0)
local radius: { number } = table.create(MAX, 1)
local formTime: { number } = table.create(MAX, 1)
local rebound: { number } = table.create(MAX, 1)
local decay: { number } = table.create(MAX, 1)
local wavelength: { number } = table.create(MAX, WAVELENGTH)
local speed: { number } = table.create(MAX, SPEED)
local alive: { boolean } = table.create(MAX, false)
local aliveCount = 0
-- What each heave is at one time, the same for every point: its bell's height at the middle, its
-- ring's height and how far out the ring's front is. Worked out once a frame, for the time sampled.
local bellNow: { number } = table.create(MAX, 0)
local ringNow: { number } = table.create(MAX, 0)
local frontNow: { number } = table.create(MAX, 0)
local factorsAt = -math.huge
-- When the last heave began, and an age to hold every heave at from then (Ripples.hold: Studio's pictures).
local latest = 0
local held: number? = nil

local Ripples = {}

local function refresh(now: number)
	factorsAt = now
	for i = 1, MAX do
		if alive[i] then
			local age = now - startTime[i]
			local formed = if age > 8 * formTime[i] then 1 else 1 - math.exp(-age / formTime[i])
			local swing = math.cos(TAU * math.max(0, age - 2 * formTime[i]) / rebound[i])
			bellNow[i] = amplitude[i] * formed * math.exp(-age / decay[i]) * swing
			local travelled = speed[i] * age
			ringNow[i] = ringAmplitude[i]
				* formed
				* math.exp(-age / (RING_DECAY * decay[i]))
				* math.sqrt(radius[i] / (radius[i] + travelled))
			frontNow[i] = radius[i] + wavelength[i] / 3 + travelled
		end
	end
end

-- A splash's heave at (x, z), its footprint reaching `along` studs either way along (dirX, dirZ),
-- the body's heading on the water (0 for a point). `height` is the dent's depth, negative, or a
-- mound's height, in studs; `size` how far across the dent's bell is; `timeScale` stretches its
-- times, the square root of the splash's size ratio; `length` is the ring's wavelength.
function Ripples.add(
	x: number,
	z: number,
	dirX: number,
	dirZ: number,
	along: number,
	now: number,
	height: number,
	size: number,
	timeScale: number,
	length: number
)
	-- A free slot, or the one ending soonest.
	local slot = 1
	for i = 1, MAX do
		if not alive[i] then
			slot = i
			break
		end
		if ends[i] < ends[slot] then
			slot = i
		end
	end
	if not alive[slot] then
		aliveCount += 1
	end
	local heading = math.sqrt(dirX * dirX + dirZ * dirZ)
	local ringSpeed = SPEED * math.sqrt(length / WAVELENGTH)
	alive[slot] = true
	centreX[slot] = x
	centreZ[slot] = z
	axisX[slot] = if heading > 1e-6 then dirX / heading else 1
	axisZ[slot] = if heading > 1e-6 then dirZ / heading else 0
	reach[slot] = if heading > 1e-6 then along else 0
	startTime[slot] = now
	latest = now
	amplitude[slot] = height
	ringAmplitude[slot] = math.abs(height) * RING_SHARE / RING_PEAK
	radius[slot] = size
	formTime[slot] = FORM_TIME * timeScale
	rebound[slot] = REBOUND * timeScale
	decay[slot] = DECAY * timeScale
	wavelength[slot] = length
	speed[slot] = ringSpeed
	-- Gone once faded, or once the ring's tail has left the patch.
	ends[slot] = now + math.min(4 * RING_DECAY * DECAY * timeScale, (PATCH + length + size + along) / ringSpeed)
	factorsAt = -math.huge
end

-- Holds every heave at `age` seconds after the last one began, or lets them go (nil): for a picture of one moment.
function Ripples.hold(age: number?)
	held = age
end

function Ripples.prune(now: number)
	if aliveCount == 0 or held then
		return
	end
	for i = 1, MAX do
		if alive[i] and now >= ends[i] then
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
	factorsAt = -math.huge
end

-- Whether any splash is heaving the water.
function Ripples.active(): boolean
	return aliveCount > 0
end

-- The box round every dent still forming, the part of a heave that moves too fast to draw a few
-- bones a frame: minX, minZ, maxX, maxZ, with minX > maxX when there's none. A dent forms in about
-- three FORM_TIMEs; its rebound and the ring are slow enough for the round-robin.
function Ripples.hotArea(now: number): (number, number, number, number)
	local minX, minZ, maxX, maxZ = math.huge, math.huge, -math.huge, -math.huge
	if aliveCount == 0 then
		return minX, minZ, maxX, maxZ
	end
	for i = 1, MAX do
		if alive[i] and now - startTime[i] < 4 * formTime[i] then
			-- Past one and a half widths the bell is a tenth of its middle, slow enough for the round-robin.
			local outX = math.abs(axisX[i]) * reach[i] + 1.5 * radius[i]
			local outZ = math.abs(axisZ[i]) * reach[i] + 1.5 * radius[i]
			minX = math.min(minX, centreX[i] - outX)
			maxX = math.max(maxX, centreX[i] + outX)
			minZ = math.min(minZ, centreZ[i] - outZ)
			maxZ = math.max(maxZ, centreZ[i] + outZ)
		end
	end
	return minX, minZ, maxX, maxZ
end

-- The box round everything any heave moves at `now`: minX, minZ, maxX, maxZ, with minX > maxX when there's none.
-- For whoever draws the heave to skip what it can't reach (the tile sea, tile by tile).
function Ripples.box(now: number): (number, number, number, number)
	local minX, minZ, maxX, maxZ = math.huge, math.huge, -math.huge, -math.huge
	if aliveCount == 0 then
		return minX, minZ, maxX, maxZ
	end
	if held then
		now = latest + held
	end
	if now ~= factorsAt then
		refresh(now)
	end
	for i = 1, MAX do
		if alive[i] then
			local out = math.max(frontNow[i], 3 * radius[i]) + reach[i]
			minX = math.min(minX, centreX[i] - out)
			maxX = math.max(maxX, centreX[i] + out)
			minZ = math.min(minZ, centreZ[i] - out)
			maxZ = math.max(maxZ, centreZ[i] + out)
		end
	end
	return minX, minZ, maxX, maxZ
end

-- Summed heave at world (x, z): its height in studs and its slope along x and z.
function Ripples.sample(x: number, z: number, now: number): (number, number, number)
	if aliveCount == 0 then
		return 0, 0, 0
	end
	if held then
		now = latest + held
	end
	if now ~= factorsAt then
		refresh(now)
	end
	local height = 0
	local slopeX = 0
	local slopeZ = 0
	for i = 1, MAX do
		if alive[i] then
			local dx = x - centreX[i]
			local dz = z - centreZ[i]
			-- From the nearest point of the footprint, a segment along the body.
			local along = math.clamp(dx * axisX[i] + dz * axisZ[i], -reach[i], reach[i])
			local px = dx - axisX[i] * along
			local pz = dz - axisZ[i] * along
			local r2 = px * px + pz * pz
			local size = radius[i]
			local front = frontNow[i]
			local bellReach = 3 * size
			-- Nothing beyond the ring's front or the bell's reach, whichever is further out.
			if r2 < front * front or r2 < bellReach * bellReach then
				local r = math.sqrt(r2)
				local rise = 0 -- the height's slope away from the footprint
				-- The dent or mound: a bell under the footprint that forms, then rebounds and settles.
				if r < bellReach then
					local q = r / size
					local w = bellNow[i] * math.exp(-q * q)
					height += w
					rise -= w * 2 * r / (size * size)
				end
				-- The ring: a crest that starts as the dent's rim and runs out, with a trough behind it,
				-- one wavelength in all. It rises only outside the bell, so it can't fill the dent in.
				local length = wavelength[i]
				local u = (front - r) / length
				local out = (r - size) / (RING_EDGE * size)
				if u > 0 and u < 1 and out > 0 then
					local a = ringNow[i]
					local edge = 1
					local edgeRise = 0
					if out < 1 then
						edge = out * out * (3 - 2 * out)
						edgeRise = 6 * out * (1 - out) / (RING_EDGE * size)
					end
					local s1 = math.sin(math.pi * u)
					local c1 = math.cos(math.pi * u)
					local s2 = 2 * s1 * c1
					local c2 = c1 * c1 - s1 * s1
					local shape = s2 * s1 * s1
					height += a * shape * edge
					-- d/du of sin(2πu) sin²(πu) is 2π cos(2πu) sin²(πu) + π sin²(2πu), and du/dr = −1/length.
					local shapeRise = -(TAU * c2 * s1 * s1 + math.pi * s2 * s2) / length
					rise += a * (shapeRise * edge + shape * edgeRise)
				end
				if r > 1e-4 then
					slopeX += rise * px / r
					slopeZ += rise * pz / r
				end
			end
		end
	end
	return height, slopeX, slopeZ
end

return Ripples
