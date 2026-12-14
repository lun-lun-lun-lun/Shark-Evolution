--!strict
--!native
-- Spec: wiki/systems/water.md (Flowing water)
-- Water that moves to fill spaces: depths of water over ground on a square grid, stepped by the virtual-pipe model
-- (O'Brien and Hodgins 1995; Mei, Decaudin and Hu 2007). Each cell keeps its outflows to its four neighbours; each
-- step, gravity speeds an outflow by the difference in water surface across it and friction slows it (FLOW_FRICTION
-- of it is left after a second), a cell never
-- sends out more water than it holds, and each depth changes by what flows in less what flows out. So water runs
-- downhill, piles up against walls, fills a basin to a level surface, closes a crater dug into it, and sloshes as it
-- settles, with the total kept. Cells marked as sea follow a level the caller sets each step (the swell, a rogue
-- wave), so the sea can pour in over a shore and drain back out. Client-side decoration; nothing is sent.
-- Each pipe is a cell wide and as deep as the water across it, up to FLOW_PIPE_DEPTH, so waves run at about
-- √(g × depth) as in real shallow water, and never faster than √(g × FLOW_PIPE_DEPTH), which keeps a step stable.
-- Plain number arrays, indexed i + j × n + 1; nothing is allocated per step.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))

local GRAVITY = WaterConfig.FLOW_GRAVITY
local FRICTION = WaterConfig.FLOW_FRICTION
local PIPE_DEPTH = WaterConfig.FLOW_PIPE_DEPTH
local PIPE_MIN = WaterConfig.FLOW_PIPE_MIN
local SEEP = WaterConfig.FLOW_SEEP

local Flow = {}

export type Field = {
	n: number,
	cell: number,
	originX: number, -- world x and z of cell (0, 0)'s centre
	originZ: number,
	ground: { number },
	depth: { number },
	sea: { boolean }, -- cells that follow seaLevel
	seaLevel: { number },
	land: { boolean }, -- cells that seep (their ground is above sea level)
	east: { number }, -- outflows towards +x, −x, +z and −z, studs³ a second
	west: { number },
	south: { number },
	north: { number },
}

function Flow.new(n: number, cell: number, originX: number, originZ: number): Field
	local count = n * n
	return {
		n = n,
		cell = cell,
		originX = originX,
		originZ = originZ,
		ground = table.create(count, 0),
		depth = table.create(count, 0),
		sea = table.create(count, false),
		seaLevel = table.create(count, 0),
		land = table.create(count, false),
		east = table.create(count, 0),
		west = table.create(count, 0),
		south = table.create(count, 0),
		north = table.create(count, 0),
	}
end

-- Water up to `level` wherever the ground is below it.
function Flow.fill(field: Field, level: number)
	for i = 1, field.n * field.n do
		field.depth[i] = math.max(0, level - field.ground[i])
	end
end

-- The total water held, in studs³.
function Flow.volume(field: Field): number
	local sum = 0
	for i = 1, field.n * field.n do
		sum += field.depth[i]
	end
	return sum * field.cell * field.cell
end

-- One step of dt seconds.
function Flow.step(field: Field, dt: number)
	local n = field.n
	local cell = field.cell
	local area = cell * cell
	local ground = field.ground
	local depth = field.depth
	local sea = field.sea
	local seaLevel = field.seaLevel
	local east = field.east
	local west = field.west
	local south = field.south
	local north = field.north
	-- Each pipe passes g × (its cross-section / its length) × the drop across it, per second, per second; its
	-- cross-section is a cell wide and as deep as the water in it, so the cell size cancels.
	local push = dt * GRAVITY
	local keep = FRICTION ^ dt
	-- The sea's cells first take their level, so the flows below see it.
	for i = 1, n * n do
		if sea[i] then
			depth[i] = math.max(0, seaLevel[i] - ground[i])
		end
	end
	-- Outflows from the surfaces' differences.
	for j = 0, n - 1 do
		local row = j * n
		for k = 0, n - 1 do
			local i = row + k + 1
			local d = depth[i]
			if d <= 0 then
				east[i] = 0
				west[i] = 0
				south[i] = 0
				north[i] = 0
				continue
			end
			local h = ground[i] + d
			local e, w, s, no = 0, 0, 0, 0
			if k < n - 1 then
				local o = i + 1
				local drop = h - ground[o] - depth[o]
				local pipe = math.clamp(0.5 * (d + depth[o]), PIPE_MIN, PIPE_DEPTH)
				e = math.max(0, east[i] * keep + push * pipe * drop)
			end
			if k > 0 then
				local o = i - 1
				local drop = h - ground[o] - depth[o]
				local pipe = math.clamp(0.5 * (d + depth[o]), PIPE_MIN, PIPE_DEPTH)
				w = math.max(0, west[i] * keep + push * pipe * drop)
			end
			if j < n - 1 then
				local o = i + n
				local drop = h - ground[o] - depth[o]
				local pipe = math.clamp(0.5 * (d + depth[o]), PIPE_MIN, PIPE_DEPTH)
				s = math.max(0, south[i] * keep + push * pipe * drop)
			end
			if j > 0 then
				local o = i - n
				local drop = h - ground[o] - depth[o]
				local pipe = math.clamp(0.5 * (d + depth[o]), PIPE_MIN, PIPE_DEPTH)
				no = math.max(0, north[i] * keep + push * pipe * drop)
			end
			-- Never send out more than the cell holds.
			local out = (e + w + s + no) * dt
			local held = d * area
			if out > held then
				local scale = held / out
				e *= scale
				w *= scale
				s *= scale
				no *= scale
			end
			east[i] = e
			west[i] = w
			south[i] = s
			north[i] = no
		end
	end
	-- Depths from what flows in less what flows out.
	local perArea = dt / area
	local seep = SEEP * dt
	local land = field.land
	for j = 0, n - 1 do
		local row = j * n
		for k = 0, n - 1 do
			local i = row + k + 1
			local inflow = 0
			if k > 0 then
				inflow += east[i - 1]
			end
			if k < n - 1 then
				inflow += west[i + 1]
			end
			if j > 0 then
				inflow += south[i - n]
			end
			if j < n - 1 then
				inflow += north[i + n]
			end
			local d = depth[i] + (inflow - east[i] - west[i] - south[i] - north[i]) * perArea
			if land[i] then
				d -= seep
			end
			depth[i] = if d > 0 then d else 0
		end
	end
end

-- A splash's crater: water pushed out of a bell `radius` studs wide and up to `deep` studs deep at (x, z), heaped
-- into a ring round it, the total kept. The flow then fills it back in, overshoots into a hump and rings out.
function Flow.dent(field: Field, x: number, z: number, radius: number, deep: number)
	local n = field.n
	local cell = field.cell
	local reach = 2.2 * radius
	local k0 = math.max(0, math.floor((x - reach - field.originX) / cell))
	local k1 = math.min(n - 1, math.ceil((x + reach - field.originX) / cell))
	local j0 = math.max(0, math.floor((z - reach - field.originZ) / cell))
	local j1 = math.min(n - 1, math.ceil((z + reach - field.originZ) / cell))
	local depth = field.depth
	local moved = 0
	local ringWeight = 0
	for j = j0, j1 do
		for k = k0, k1 do
			local i = j * n + k + 1
			local dx = field.originX + k * cell - x
			local dz = field.originZ + j * cell - z
			local r = math.sqrt(dx * dx + dz * dz) / radius
			if r < 1.6 and not field.sea[i] then
				local take = math.min(deep * math.exp(-r * r), depth[i])
				depth[i] -= take
				moved += take
			end
			if r > 1 and r < 2.2 then
				local u = (r - 1.6) / 0.35
				ringWeight += math.exp(-u * u)
			end
		end
	end
	if moved <= 0 or ringWeight <= 0 then
		return
	end
	for j = j0, j1 do
		for k = k0, k1 do
			local i = j * n + k + 1
			local dx = field.originX + k * cell - x
			local dz = field.originZ + j * cell - z
			local r = math.sqrt(dx * dx + dz * dz) / radius
			if r > 1 and r < 2.2 then
				local u = (r - 1.6) / 0.35
				depth[i] += moved * math.exp(-u * u) / ringWeight
			end
		end
	end
end

-- The water surface over cell i, or the ground's if it's dry.
function Flow.surface(field: Field, i: number): number
	return field.ground[i] + field.depth[i]
end

return Flow
