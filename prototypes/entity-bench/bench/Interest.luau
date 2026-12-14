--!nocheck
--!native
-- Who gets which streamed entity (tier B fish, tier C predators), and the cost of building every player's packet,
-- two ways (wiki/systems/networking.md, Interest management, Encode once):
--
--   naive  for each player, every entity's distance, and the near ones encoded into that player's buffer
--   cells  entities sorted into 128-stud columns (a counting sort every tick), each column's records encoded once into
--          a shared buffer, and each player's packet copied together from the columns round it with buffer.copy
--
-- Records are the stream's 10 bytes (u16 id, u16 × 3 position at 1/8 stud, u8 yaw, u8 pitch). Packets are capped at
-- 950 bytes (95 records); what doesn't fit is counted as deferred to the next tick, as a priority accumulator would.

local Interest = {}

local RADIUS = 200
local CELL = 128
local RECORD = 10
local CAP = 95 -- records in one 950-byte packet
local MAP_MIN = -4096
local PLAYERS = 20

function Interest.world(m, seed)
	local rng = Random.new(seed or 9)
	local players = {}
	-- Players in a few groups, as they gather round the start and the landmarks.
	local groups = {}
	for g = 1, 6 do
		groups[g] = Vector3.new(rng:NextNumber(-2500, 2500), -40, rng:NextNumber(-2500, 2500))
	end
	for p = 1, PLAYERS do
		local home = groups[(p - 1) % 6 + 1]
		players[p] = home + Vector3.new(rng:NextNumber(-150, 150), rng:NextNumber(-30, 30), rng:NextNumber(-150, 150))
	end
	-- Entities: most near the players (fish they disturbed, predators after them), the rest anywhere.
	local x, y, z = table.create(m, 0), table.create(m, 0), table.create(m, 0)
	local yaw = table.create(m, 0)
	for i = 1, m do
		local p
		if i % 4 ~= 0 then
			local home = players[(i - 1) % PLAYERS + 1]
			p = home + Vector3.new(rng:NextNumber(-180, 180), rng:NextNumber(-30, 30), rng:NextNumber(-180, 180))
		else
			p = Vector3.new(rng:NextNumber(-3000, 3000), rng:NextNumber(-300, -10), rng:NextNumber(-3000, 3000))
		end
		x[i], y[i], z[i], yaw[i] = p.X, p.Y, p.Z, rng:NextNumber(0, 2 * math.pi)
	end
	return { m = m, players = players, x = x, y = y, z = z, yaw = yaw }
end

local function writeRecord(b, o, id, x, y, z, yaw)
	buffer.writeu16(b, o, id)
	buffer.writeu16(b, o + 2, math.clamp((x - MAP_MIN) * 8 // 1, 0, 65535))
	buffer.writeu16(b, o + 4, math.clamp((y - MAP_MIN) * 8 // 1, 0, 65535))
	buffer.writeu16(b, o + 6, math.clamp((z - MAP_MIN) * 8 // 1, 0, 65535))
	buffer.writeu8(b, o + 8, (yaw / (2 * math.pi) * 256) // 1 % 256)
	buffer.writeu8(b, o + 9, 128)
end

function Interest.state(w)
	local s = {
		packets = {},
		shared = buffer.create(w.m * RECORD),
		cellOf = table.create(w.m, 0),
		order = table.create(w.m, 0),
		count = {},
		start = {},
		width = math.ceil(8192 / CELL),
	}
	for p = 1, PLAYERS do
		s.packets[p] = buffer.create(CAP * RECORD * 8) -- room for a few packets' worth
	end
	return s
end

-- Returns records sent and deferred over all players.
function Interest.naive(w, s)
	local m, x, y, z, yaw = w.m, w.x, w.y, w.z, w.yaw
	local r2 = RADIUS * RADIUS
	local sent, deferred = 0, 0
	for p = 1, PLAYERS do
		local pp = w.players[p]
		local px, py, pz = pp.X, pp.Y, pp.Z
		local b = s.packets[p]
		local n = 0
		for i = 1, m do
			local dx, dy, dz = x[i] - px, y[i] - py, z[i] - pz
			if dx * dx + dy * dy + dz * dz < r2 then
				if n < CAP then
					writeRecord(b, n * RECORD, i, x[i], y[i], z[i], yaw[i])
					n += 1
				else
					deferred += 1
				end
			end
		end
		sent += n
	end
	return sent, deferred
end

function Interest.cells(w, s)
	local m, x, y, z, yaw = w.m, w.x, w.y, w.z, w.yaw
	local width = s.width
	local cellOf, order, count, start = s.cellOf, s.order, s.count, s.start
	table.clear(count)
	-- Counting sort into columns.
	for i = 1, m do
		local c = ((x[i] - MAP_MIN) // CELL) * width + ((z[i] - MAP_MIN) // CELL)
		cellOf[i] = c
		count[c] = (count[c] or 0) + 1
	end
	local offset = 0
	table.clear(start)
	for c, n in count do
		start[c] = offset
		offset += n
	end
	local fill = {}
	for i = 1, m do
		local c = cellOf[i]
		local k = start[c] + (fill[c] or 0)
		fill[c] = (fill[c] or 0) + 1
		order[k + 1] = i
	end
	-- Encode every record once, column by column.
	local shared = s.shared
	for k = 1, m do
		local i = order[k]
		writeRecord(shared, (k - 1) * RECORD, i, x[i], y[i], z[i], yaw[i])
	end
	-- Each player's packet: the columns within RADIUS, copied whole.
	local sent, deferred = 0, 0
	local reach = math.ceil(RADIUS / CELL)
	for p = 1, PLAYERS do
		local pp = w.players[p]
		local ci, cj = (pp.X - MAP_MIN) // CELL, (pp.Z - MAP_MIN) // CELL
		local b = s.packets[p]
		local n = 0
		for di = -reach, reach do
			for dj = -reach, reach do
				-- Only columns whose nearest point is within RADIUS.
				local nx = math.clamp(pp.X, (ci + di) * CELL + MAP_MIN, (ci + di + 1) * CELL + MAP_MIN)
				local nz = math.clamp(pp.Z, (cj + dj) * CELL + MAP_MIN, (cj + dj + 1) * CELL + MAP_MIN)
				if (nx - pp.X) ^ 2 + (nz - pp.Z) ^ 2 > RADIUS * RADIUS then
					continue
				end
				local c = (ci + di) * width + (cj + dj)
				local have = count[c]
				if have then
					local fit = math.min(have, CAP - n)
					if fit > 0 then
						buffer.copy(b, n * RECORD, shared, start[c] * RECORD, fit * RECORD)
						n += fit
					end
					deferred += have - fit
				end
			end
		end
		sent += n
	end
	return sent, deferred
end

-- Entities move a little each tick.
function Interest.move(w, tick)
	local x, z = w.x, w.z
	for i = 1, w.m do
		x[i] += math.sin(tick * 0.1 + i) * 0.8
		z[i] += math.cos(tick * 0.1 + i) * 0.8
	end
end

return Interest
