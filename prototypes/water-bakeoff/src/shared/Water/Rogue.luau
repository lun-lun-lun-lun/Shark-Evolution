--!strict
--!native
-- Spec: wiki/systems/water.md (Rogue waves)
-- Rogue waves: rare wave groups about twice the swell's height that build up out of it, peak and die away within
-- half a minute, as real ones do where wave groups focus. Pure, like the swell: the sea is cut into ROGUE_CELL-stud
-- squares, and in each ROGUE_PERIOD-second slot of server time each square gets a rogue wave with a chance of
-- ROGUE_CHANCE, at a focus, heading and peak time hashed from the square and the slot. Every client and the server
-- see the same wave at the same moment, and nothing is sent. Gameplay follows it: Swell.height adds it (D15).
--
-- A wave is a carrier under an envelope: A · G(τ) · E · cos(k (ξ − c τ)), where ξ and ζ are the distances along and
-- across its heading from its focus and τ the time from its peak. G(τ) = exp(−(τ / T)²) builds it up and dies it
-- away; E = exp(−((ξ − c τ / 2) / Lξ)² − (ζ / Lζ)²) is the group, which travels at half the carrier's speed, as a
-- wave group does in deep water, so crests rise at the back of the group, grow through it and die at its front. At
-- the peak the tallest crest stands on the focus, with a trough about 0.8 as deep either side. Like the swell it's
-- drawn as a Gerstner wave, shifted sideways towards its crest, so the crest comes out peaked.

local WaterConfig = require(script.Parent.WaterConfig)

local TAU = 2 * math.pi
local TWO_POW_32 = 4294967296

local CHANCE = WaterConfig.ROGUE_CHANCE
local PERIOD = WaterConfig.ROGUE_PERIOD
local CELL = WaterConfig.ROGUE_CELL
local AMPLITUDE = WaterConfig.ROGUE_AMPLITUDE
local K = TAU / WaterConfig.ROGUE_LENGTH
local SPEED = WaterConfig.ROGUE_SPEED
local GROUP_SPEED = 0.5 * SPEED
local GROWTH = WaterConfig.ROGUE_GROWTH
local ALONG = WaterConfig.ROGUE_ALONG * WaterConfig.ROGUE_LENGTH
local ACROSS = WaterConfig.ROGUE_ACROSS * WaterConfig.ROGUE_LENGTH
local STEEPNESS = WaterConfig.ROGUE_STEEPNESS
local REACH = STEEPNESS / K
local TURN = math.rad(WaterConfig.ROGUE_TURN)
local BASE_ANGLE = math.atan2(WaterConfig.WAVE_DIR_Z[1], WaterConfig.WAVE_DIR_X[1])
-- Two widths of the envelope out (in space and time, q = 4, under 2% of its height) a wave is gone: it tapers to
-- nothing there, so it fades out rather than stepping off. Farther tails cost every height query and showed nothing.
local WIDTHS = 2
local CUTOFF = WIDTHS * WIDTHS
local TAPER = math.exp(-CUTOFF)
local TAPER_SCALE = 1 / (1 - TAPER)
local LIFE = WIDTHS * GROWTH
-- How far from its focus a wave can reach, and so how many squares round a point can hold one that reaches it.
local WAVE_REACH = math.max(WIDTHS * ALONG + GROUP_SPEED * LIFE, WIDTHS * ACROSS)
local SPAN = math.ceil(WAVE_REACH / CELL)
assert(PERIOD > 2 * LIFE, "ROGUE_PERIOD must be over 4 × ROGUE_GROWTH, so a wave lives inside its slot")

local Rogue = {}

-- Whether rogue waves come at all (ROGUE_CHANCE above 0, or one forced in Studio). Callers skip the work when they
-- don't.
Rogue.ON = CHANCE > 0

-- In Studio, Workspace's DevRogue attribute ("x z headingX headingZ peakTime") forces one more wave, for tests and
-- demos; the server and every client read the same attribute, so gameplay and the drawn surface still agree.
local forced = false
local forcedX0, forcedZ0, forcedDX, forcedDZ, forcedT0 = 0, 0, 1, 0, 0

-- a × b mod 2^32, exactly: in 16-bit halves, so no product passes 2^53 (as CalmSchool's).
local function mul32(a: number, b: number): number
	local aLo, aHi = bit32.band(a, 0xFFFF), bit32.rshift(a, 16)
	local bLo, bHi = bit32.band(b, 0xFFFF), bit32.rshift(b, 16)
	local cross = bit32.band(aHi * bLo + aLo * bHi, 0xFFFF)
	return bit32.band(cross * 65536 + aLo * bLo, 0xFFFFFFFF)
end

-- MurmurHash3's finaliser.
local function fmix32(h: number): number
	h = bit32.bxor(h, bit32.rshift(h, 16))
	h = mul32(h, 0x85EBCA6B)
	h = bit32.bxor(h, bit32.rshift(h, 13))
	h = mul32(h, 0xC2B2AE35)
	return bit32.bxor(h, bit32.rshift(h, 16))
end

-- Draw k of square (cx, cz) in slot n, in [0, 1). Negative squares and slots wrap into 32 bits.
local function draw(cx: number, cz: number, n: number, k: number): number
	local h = fmix32(bit32.bxor(bit32.band(cx, 0xFFFFFFFF), mul32(bit32.band(cz, 0xFFFFFFFF), 0x9E3779B1)))
	h = fmix32(bit32.bxor(h, mul32(bit32.band(n, 0xFFFFFFFF), 0x85EBCA77)))
	return fmix32(bit32.bxor(h, k * 0x27D4EB2F)) / TWO_POW_32
end

-- Square (cx, cz)'s wave in slot n, if it has one: its focus, heading and peak time.
local function wave(cx: number, cz: number, n: number): (boolean, number, number, number, number, number)
	if draw(cx, cz, n, 0) >= CHANCE then
		return false, 0, 0, 0, 0, 0
	end
	local x0 = (cx + draw(cx, cz, n, 1)) * CELL
	local z0 = (cz + draw(cx, cz, n, 2)) * CELL
	local angle = BASE_ANGLE + (2 * draw(cx, cz, n, 3) - 1) * TURN
	-- It peaks where its whole life fits in the slot.
	local t0 = n * PERIOD + LIFE + draw(cx, cz, n, 4) * (PERIOD - 2 * LIFE)
	return true, x0, z0, math.cos(angle), math.sin(angle), t0
end

-- Up to this many waves at once in a gathered list: (2 × SPAN + 1)² squares, one each.
local MAX = (2 * SPAN + 1) * (2 * SPAN + 1)

local function newList()
	return {
		count = 0,
		x0 = table.create(MAX, 0) :: { number },
		z0 = table.create(MAX, 0) :: { number },
		dx = table.create(MAX, 0) :: { number },
		dz = table.create(MAX, 0) :: { number },
		t0 = table.create(MAX, 0) :: { number },
	}
end
type List = typeof(newList())

-- The waves of the squares within `span` of square (cx, cz) in slot n, hashed once and kept while the block and the
-- slot stay the same, so a frame only tests which of them reach.
type Candidates = { list: List, cx: number, cz: number, span: number, slot: number }

local function newCandidates(): Candidates
	return { list = newList(), cx = math.huge, cz = math.huge, span = -1, slot = math.huge }
end

local function candidates(cache: Candidates, cx: number, cz: number, span: number, n: number): List
	if cache.cx ~= cx or cache.cz ~= cz or cache.span ~= span or cache.slot ~= n then
		cache.cx, cache.cz, cache.span, cache.slot = cx, cz, span, n
		local list = cache.list
		local count = 0
		for i = cx - span, cx + span do
			for j = cz - span, cz + span do
				local has, x0, z0, dx, dz, t0 = wave(i, j, n)
				if has then
					count += 1
					list.x0[count] = x0
					list.z0[count] = z0
					list.dx[count] = dx
					list.dz[count] = dz
					list.t0[count] = t0
				end
			end
		end
		list.count = count
	end
	return cache.list
end

-- Whether a wave reaches within `radius` of (x, z) at time t: alive, with (x, z) inside two widths of its group,
-- plus the radius.
local function reaches(
	x0: number,
	z0: number,
	dx: number,
	dz: number,
	t0: number,
	x: number,
	z: number,
	radius: number,
	t: number
): boolean
	local tau = t - t0
	local ex = x - x0 - dx * GROUP_SPEED * tau
	local ez = z - z0 - dz * GROUP_SPEED * tau
	return math.abs(tau) < LIFE
		and math.abs(ex * dx + ez * dz) < WIDTHS * ALONG + radius
		and math.abs(ez * dx - ex * dz) < WIDTHS * ACROSS + radius
end

-- Fill `list` with the waves of the squares within `span` of square (cx, cz) that reach within `radius` of (x, z) at
-- time t, plus Studio's forced one.
local function gather(
	list: List,
	cache: Candidates,
	cx: number,
	cz: number,
	span: number,
	x: number,
	z: number,
	radius: number,
	t: number
)
	local count = 0
	if CHANCE > 0 then
		local found = candidates(cache, cx, cz, span, math.floor(t / PERIOD))
		for k = 1, found.count do
			local x0, z0, dx, dz, t0 = found.x0[k], found.z0[k], found.dx[k], found.dz[k], found.t0[k]
			if reaches(x0, z0, dx, dz, t0, x, z, radius, t) then
				count += 1
				list.x0[count] = x0
				list.z0[count] = z0
				list.dx[count] = dx
				list.dz[count] = dz
				list.t0[count] = t0
			end
		end
	end
	if forced and reaches(forcedX0, forcedZ0, forcedDX, forcedDZ, forcedT0, x, z, radius, t) then
		count += 1
		list.x0[count] = forcedX0
		list.z0[count] = forcedZ0
		list.dx[count] = forcedDX
		list.dz[count] = forcedDZ
		list.t0[count] = forcedT0
	end
	list.count = count
end

-- The sum of `list`'s waves at (x, z) and time t: height, slope (exact, the envelope's share included), sideways
-- shift and squeeze.
local function sum(list: List, x: number, z: number, t: number): (number, number, number, number, number, number)
	local height, slopeX, slopeZ, shiftX, shiftZ, squeeze = 0, 0, 0, 0, 0, 0
	for i = 1, list.count do
		local tau = t - list.t0[i]
		local ex = x - list.x0[i]
		local ez = z - list.z0[i]
		local dx = list.dx[i]
		local dz = list.dz[i]
		local along = ex * dx + ez * dz
		local across = ez * dx - ex * dz
		local g = (along - GROUP_SPEED * tau) / ALONG
		local a = across / ACROSS
		local s = tau / GROWTH
		local q = g * g + a * a + s * s
		if q < CUTOFF then
			local e = math.exp(-q)
			-- The envelope, tapered to 0 at the cutoff, and its gradient's weight.
			local envelope = (e - TAPER) * TAPER_SCALE
			local gradient = AMPLITUDE * e * TAPER_SCALE
			local angle = K * (along - SPEED * tau)
			local c = math.cos(angle)
			local sn = math.sin(angle)
			height += AMPLITUDE * envelope * c
			-- ∂h/∂ξ and ∂h/∂ζ, then into world axes: ξ runs along (dx, dz) and ζ along (−dz, dx).
			local riseAlong = -2 * g / ALONG * gradient * c - AMPLITUDE * K * envelope * sn
			local riseAcross = -2 * a / ACROSS * gradient * c
			slopeX += riseAlong * dx - riseAcross * dz
			slopeZ += riseAlong * dz + riseAcross * dx
			local shift = -REACH * envelope * sn
			shiftX += shift * dx
			shiftZ += shift * dz
			squeeze += STEEPNESS * envelope * c
		end
	end
	return height, slopeX, slopeZ, shiftX, shiftZ, squeeze
end

-- Point queries (Swell.height, from physics, surface creatures and the server, anywhere on the map) look up their
-- square's list: the waves that can reach that square at any time in the slot (a group swept over its whole life,
-- plus the square's half-diagonal), hashed once a slot and kept by square, so queries that jump between squares
-- don't hash again. A query then sums that short list; Studio's forced wave is summed apart.
local SQUARE_RADIUS = CELL * math.sqrt(0.5)
local squareLists: { [number]: List } = {}
local squareSlots: { [number]: number } = {}
local forcedList = newList()

local function squareList(x: number, z: number, t: number): List
	local cx = math.floor(x / CELL)
	local cz = math.floor(z / CELL)
	local n = math.floor(t / PERIOD)
	local key = cx * 65536 + cz
	local kept = squareLists[key]
	if kept and squareSlots[key] == n then
		return kept
	end
	local list: List = kept or newList()
	squareLists[key] = list
	squareSlots[key] = n
	local count = 0
	local mx = (cx + 0.5) * CELL
	local mz = (cz + 0.5) * CELL
	for i = cx - SPAN, cx + SPAN do
		for j = cz - SPAN, cz + SPAN do
			local has, x0, z0, dx, dz, t0 = wave(i, j, n)
			if has then
				local ex = mx - x0
				local ez = mz - z0
				if
					math.abs(ex * dx + ez * dz) < WIDTHS * ALONG + GROUP_SPEED * LIFE + SQUARE_RADIUS
					and math.abs(ez * dx - ex * dz) < WIDTHS * ACROSS + SQUARE_RADIUS
				then
					count += 1
					list.x0[count] = x0
					list.z0[count] = z0
					list.dx[count] = dx
					list.dz[count] = dz
					list.t0[count] = t0
				end
			end
		end
	end
	list.count = count
	return list
end

-- The rogue waves' height at the sea's point (x, z) and server time t, in studs above the swell, unshifted.
function Rogue.offset(x: number, z: number, t: number): number
	if not Rogue.ON then
		return 0
	end
	local height = 0
	if CHANCE > 0 then
		height = sum(squareList(x, z, t), x, z, t)
	end
	if forced then
		height += sum(forcedList, x, z, t)
	end
	return height
end

-- The rogue waves' sideways shift towards their crests at the sea's point (x, z).
function Rogue.shift(x: number, z: number, t: number): (number, number)
	if not Rogue.ON then
		return 0, 0
	end
	local shiftX, shiftZ = 0, 0
	if CHANCE > 0 then
		local _, _, _, sx, sz = sum(squareList(x, z, t), x, z, t)
		shiftX, shiftZ = sx, sz
	end
	if forced then
		local _, _, _, sx, sz = sum(forcedList, x, z, t)
		shiftX += sx
		shiftZ += sz
	end
	return shiftX, shiftZ
end

-- Everything at the sea's point (x, z): height, slope, shift and squeeze, as Swell.sample gives them for the swell.
function Rogue.sample(x: number, z: number, t: number): (number, number, number, number, number, number)
	if not Rogue.ON then
		return 0, 0, 0, 0, 0, 0
	end
	local h, gx, gz, sx, sz, q = 0, 0, 0, 0, 0, 0
	if CHANCE > 0 then
		h, gx, gz, sx, sz, q = sum(squareList(x, z, t), x, z, t)
	end
	if forced then
		local h2, gx2, gz2, sx2, sz2, q2 = sum(forcedList, x, z, t)
		h, gx, gz, sx, sz, q = h + h2, gx + gx2, gz + gz2, sx + sx2, sz + sz2, q + q2
	end
	return h, gx, gz, sx, sz, q
end

-- The drawn surface gathers once a frame the waves that reach within `radius` of (x, z) at time t (Rogue.near),
-- then samples its points against that list (Rogue.sampleNear), so a patch that spans two squares never
-- re-gathers point by point. Returns how many waves reach it.
local nearList = newList()
local nearCandidates = newCandidates()
local nearAt = -math.huge

function Rogue.near(x: number, z: number, t: number, radius: number): number
	nearAt = t
	if not Rogue.ON then
		nearList.count = 0
		return 0
	end
	local span = SPAN + math.ceil(radius / CELL)
	gather(nearList, nearCandidates, math.floor(x / CELL), math.floor(z / CELL), span, x, z, radius, t)
	return nearList.count
end

function Rogue.sampleNear(x: number, z: number, t: number): (number, number, number, number, number, number)
	if nearList.count == 0 then
		return 0, 0, 0, 0, 0, 0
	end
	assert(t == nearAt, "Rogue.sampleNear at another time than Rogue.near")
	return sum(nearList, x, z, t)
end

-- The next rogue wave whose focus is within `radius` of (x, z), peaking after time t, looking up to `slots` slots
-- ahead: its peak time, focus and heading, or nil. For tests, and for anything that warns players.
function Rogue.nextNear(
	x: number,
	z: number,
	t: number,
	radius: number,
	slots: number
): (number?, number, number, number, number)
	if not Rogue.ON then
		return nil, 0, 0, 0, 0
	end
	local span = math.ceil(radius / CELL)
	local cx = math.floor(x / CELL)
	local cz = math.floor(z / CELL)
	local first = math.floor(t / PERIOD)
	for n = first, first + slots do
		local bestT: number? = nil
		local bx, bz, bdx, bdz = 0, 0, 0, 0
		for i = cx - span, cx + span do
			for j = cz - span, cz + span do
				local has, x0, z0, dx, dz, t0 = wave(i, j, n)
				local ox, oz = x0 - x, z0 - z
				if has and t0 > t and ox * ox + oz * oz <= radius * radius and (bestT == nil or t0 < bestT) then
					bestT, bx, bz, bdx, bdz = t0, x0, z0, dx, dz
				end
			end
		end
		if bestT then
			return bestT, bx, bz, bdx, bdz
		end
	end
	return nil, 0, 0, 0, 0
end

-- The tallest a rogue wave stands above the swell, for anything that sizes room for the surface.
function Rogue.amplitude(): number
	return if Rogue.ON then AMPLITUDE else 0
end

-- Force one wave (Studio's DevRogue, below), or none with nil.
function Rogue.force(x0: number?, z0: number?, dx: number?, dz: number?, t0: number?)
	forced = x0 ~= nil and z0 ~= nil and dx ~= nil and dz ~= nil and t0 ~= nil
	if forced then
		local length = math.sqrt((dx :: number) ^ 2 + (dz :: number) ^ 2)
		forcedX0, forcedZ0 = x0 :: number, z0 :: number
		forcedDX, forcedDZ = (dx :: number) / length, (dz :: number) / length
		forcedT0 = t0 :: number
	end
	Rogue.ON = CHANCE > 0 or forced
	forcedList.count = if forced then 1 else 0
	forcedList.x0[1], forcedList.z0[1] = forcedX0, forcedZ0
	forcedList.dx[1], forcedList.dz[1] = forcedDX, forcedDZ
	forcedList.t0[1] = forcedT0
end

-- Lune has no game; Roblox only listens in Studio.
local okStudio, isStudio = pcall(function()
	return game:GetService("RunService"):IsStudio()
end)
if okStudio and isStudio then
	local function read()
		local value = workspace:GetAttribute("DevRogue")
		if type(value) == "string" then
			local x0, z0, dx, dz, t0 = string.match(value, "^(%S+) (%S+) (%S+) (%S+) (%S+)$")
			Rogue.force(tonumber(x0), tonumber(z0), tonumber(dx), tonumber(dz), tonumber(t0))
		else
			Rogue.force(nil, nil, nil, nil, nil)
		end
	end
	workspace:GetAttributeChangedSignal("DevRogue"):Connect(read)
	read()
end

return Rogue
