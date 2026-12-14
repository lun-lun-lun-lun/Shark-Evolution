--!nocheck
--!native
-- The planned tier-B step (wiki/systems/fish-simulation.md, Tier B): N reacting fish near 20 sharks, stepped at
-- 10 Hz. Each step rebuilds a spatial hash (8-stud 3D cells, integer keys, linked lists in arrays), then each fish
-- finds at most MAX_NEIGHBOURS neighbours within NEIGHBOUR_RADIUS in the 27 cells round it, steers (separation,
-- alignment, cohesion, fleeing the nearest shark within FLEE_RADIUS), moves, stays between the seabed and the swell,
-- and writes its position into a 16-slot history ring for bite checks.
--
-- Four layouts of the same step: parallel arrays of numbers (soa), parallel arrays of Vector3 (vec), a table per fish
-- (aos), and one f32 buffer (buf). Same rules, same neighbour order, so the same work.

local TierB = {}

local CELL = 8
local NEIGHBOUR_RADIUS = 8
local MAX_NEIGHBOURS = 7
local FLEE_RADIUS = 40
local MAX_SPEED = 14
local HISTORY = 16
local SHARKS = 20
local TOP, BOTTOM = -6, -300

local R2 = NEIGHBOUR_RADIUS * NEIGHBOUR_RADIUS
local F2 = FLEE_RADIUS * FLEE_RADIUS

local function key(cx, cy, cz)
	return ((cx + 512) * 1024 + (cy + 512)) * 1024 + (cz + 512)
end
local DX, DY, DZ = 1024 * 1024, 1024, 1

-- The 27 key offsets round a cell.
local OFFSETS = {}
for dx = -1, 1 do
	for dy = -1, 1 do
		for dz = -1, 1 do
			table.insert(OFFSETS, dx * DX + dy * DY + dz * DZ)
		end
	end
end

-- Fish start as the schools they were promoted from: balls of 24 fish 5 studs across (about 3 studs apart, as a
-- sardine school's spacing puts them), each within 60 studs of one of the 20 sharks. `calm` moves the sharks far
-- away, so nothing flees and the schools stay tight: every fish then has its full MAX_NEIGHBOURS, the costliest case.
function TierB.world(n: number, seed: number?, calm: boolean?)
	local rng = Random.new(seed or 7)
	local sharks = {}
	for k = 1, SHARKS do
		sharks[k] = Vector3.new(rng:NextNumber(-2500, 2500), rng:NextNumber(-150, -20), rng:NextNumber(-2500, 2500))
	end
	local away = if calm then Vector3.new(20000, 0, 0) else Vector3.zero
	local p, v = {}, {}
	local centre, heading
	for i = 1, n do
		if (i - 1) % 24 == 0 then
			local home = sharks[((i - 1) // 24) % SHARKS + 1]
			centre = home + Vector3.new(rng:NextNumber(-60, 60), rng:NextNumber(-20, 20), rng:NextNumber(-60, 60))
			heading = Vector3.new(rng:NextNumber(-3, 3), rng:NextNumber(-0.5, 0.5), rng:NextNumber(-3, 3))
		end
		local offset
		repeat
			offset = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1))
		until offset.Magnitude <= 1
		p[i] = centre + offset * 5
		v[i] = heading + Vector3.new(rng:NextNumber(-0.5, 0.5), rng:NextNumber(-0.2, 0.2), rng:NextNumber(-0.5, 0.5))
	end
	for k = 1, SHARKS do
		sharks[k] += away
	end
	return { n = n, sharks = sharks, p = p, v = v }
end

-- Sharks wander a little each step, so fish keep fleeing.
local function moveSharks(sharks, step)
	for k = 1, #sharks do
		local s = sharks[k]
		sharks[k] = s + Vector3.new(math.sin(step * 0.3 + k) * 3, 0, math.cos(step * 0.3 + k) * 3)
	end
end

-- ---------------------------------------------------------------------------------------------------------------
-- soa: numbers in parallel arrays.

function TierB.soa(w)
	local n = w.n
	local s = {
		n = n,
		px = table.create(n, 0),
		py = table.create(n, 0),
		pz = table.create(n, 0),
		vx = table.create(n, 0),
		vy = table.create(n, 0),
		vz = table.create(n, 0),
		nextOf = table.create(n, 0),
		head = {},
		hx = table.create(n * HISTORY, 0),
		hy = table.create(n * HISTORY, 0),
		hz = table.create(n * HISTORY, 0),
		ring = 0,
		sx = table.create(SHARKS, 0),
		sy = table.create(SHARKS, 0),
		sz = table.create(SHARKS, 0),
		sharks = table.clone(w.sharks),
	}
	for i = 1, n do
		s.px[i], s.py[i], s.pz[i] = w.p[i].X, w.p[i].Y, w.p[i].Z
		s.vx[i], s.vy[i], s.vz[i] = w.v[i].X, w.v[i].Y, w.v[i].Z
	end
	return s
end

function TierB.stepSoa(s, dt, step)
	local n = s.n
	local px, py, pz, vx, vy, vz = s.px, s.py, s.pz, s.vx, s.vy, s.vz
	local nextOf, head = s.nextOf, s.head
	moveSharks(s.sharks, step)
	local sx, sy, sz = s.sx, s.sy, s.sz
	for k = 1, SHARKS do
		local p = s.sharks[k]
		sx[k], sy[k], sz[k] = p.X, p.Y, p.Z
	end
	table.clear(head)
	for i = 1, n do
		local k = key(px[i] // CELL, py[i] // CELL, pz[i] // CELL)
		nextOf[i] = head[k] or 0
		head[k] = i
	end
	local ring = s.ring % HISTORY + 1
	s.ring = ring
	local hx, hy, hz = s.hx, s.hy, s.hz
	for i = 1, n do
		local x, y, z = px[i], py[i], pz[i]
		local base = key(x // CELL, y // CELL, z // CELL)
		local sepX, sepY, sepZ, aliX, aliY, aliZ, cohX, cohY, cohZ = 0, 0, 0, 0, 0, 0, 0, 0, 0
		local count = 0
		for o = 1, 27 do
			local j = head[base + OFFSETS[o]]
			while j and j ~= 0 do
				if j ~= i then
					local dx, dy, dz = x - px[j], y - py[j], z - pz[j]
					local d2 = dx * dx + dy * dy + dz * dz
					if d2 < R2 and d2 > 1e-6 then
						sepX += dx / d2
						sepY += dy / d2
						sepZ += dz / d2
						aliX += vx[j]
						aliY += vy[j]
						aliZ += vz[j]
						cohX += px[j]
						cohY += py[j]
						cohZ += pz[j]
						count += 1
						if count >= MAX_NEIGHBOURS then
							break
						end
					end
				end
				j = nextOf[j]
			end
			if count >= MAX_NEIGHBOURS then
				break
			end
		end
		local ax, ay, az = 0, 0, 0
		if count > 0 then
			local inv = 1 / count
			ax = sepX * 6 + (aliX * inv - vx[i]) * 0.8 + (cohX * inv - x) * 0.4
			ay = sepY * 6 + (aliY * inv - vy[i]) * 0.8 + (cohY * inv - y) * 0.4
			az = sepZ * 6 + (aliZ * inv - vz[i]) * 0.8 + (cohZ * inv - z) * 0.4
		end
		-- Flee the nearest shark in range.
		local best, bx, by, bz = F2, 0, 0, 0
		for k = 1, SHARKS do
			local dx, dy, dz = x - sx[k], y - sy[k], z - sz[k]
			local d2 = dx * dx + dy * dy + dz * dz
			if d2 < best then
				best, bx, by, bz = d2, dx, dy, dz
			end
		end
		if best < F2 then
			local inv = 30 / math.sqrt(best + 1)
			ax += bx * inv
			ay += by * inv
			az += bz * inv
		end
		local nvx, nvy, nvz = vx[i] + ax * dt, vy[i] + ay * dt, vz[i] + az * dt
		local speed2 = nvx * nvx + nvy * nvy + nvz * nvz
		if speed2 > MAX_SPEED * MAX_SPEED then
			local k = MAX_SPEED / math.sqrt(speed2)
			nvx, nvy, nvz = nvx * k, nvy * k, nvz * k
		end
		x, y, z = x + nvx * dt, y + nvy * dt, z + nvz * dt
		if y > TOP then
			y, nvy = TOP, 0
		elseif y < BOTTOM then
			y, nvy = BOTTOM, 0
		end
		px[i], py[i], pz[i], vx[i], vy[i], vz[i] = x, y, z, nvx, nvy, nvz
		local h = (i - 1) * HISTORY + ring
		hx[h], hy[h], hz[h] = x, y, z
	end
end

-- ---------------------------------------------------------------------------------------------------------------
-- vec: Vector3 in parallel arrays.

function TierB.vec(w)
	local n = w.n
	return {
		n = n,
		p = table.clone(w.p),
		v = table.clone(w.v),
		nextOf = table.create(n, 0),
		head = {},
		hist = table.create(n * HISTORY, Vector3.zero),
		ring = 0,
		sharks = table.clone(w.sharks),
	}
end

function TierB.stepVec(s, dt, step)
	local n = s.n
	local p, v, nextOf, head, sharks = s.p, s.v, s.nextOf, s.head, s.sharks
	moveSharks(sharks, step)
	table.clear(head)
	for i = 1, n do
		local q = p[i]
		local k = key(q.X // CELL, q.Y // CELL, q.Z // CELL)
		nextOf[i] = head[k] or 0
		head[k] = i
	end
	local ring = s.ring % HISTORY + 1
	s.ring = ring
	local hist = s.hist
	for i = 1, n do
		local q = p[i]
		local base = key(q.X // CELL, q.Y // CELL, q.Z // CELL)
		local sep, ali, coh = Vector3.zero, Vector3.zero, Vector3.zero
		local count = 0
		for o = 1, 27 do
			local j = head[base + OFFSETS[o]]
			while j and j ~= 0 do
				if j ~= i then
					local d = q - p[j]
					local d2 = d:Dot(d)
					if d2 < R2 and d2 > 1e-6 then
						sep += d / d2
						ali += v[j]
						coh += p[j]
						count += 1
						if count >= MAX_NEIGHBOURS then
							break
						end
					end
				end
				j = nextOf[j]
			end
			if count >= MAX_NEIGHBOURS then
				break
			end
		end
		local a = Vector3.zero
		if count > 0 then
			a = sep * 6 + (ali / count - v[i]) * 0.8 + (coh / count - q) * 0.4
		end
		local best, away = F2, Vector3.zero
		for k = 1, SHARKS do
			local d = q - sharks[k]
			local d2 = d:Dot(d)
			if d2 < best then
				best, away = d2, d
			end
		end
		if best < F2 then
			a += away * (30 / math.sqrt(best + 1))
		end
		local nv = v[i] + a * dt
		local speed = nv.Magnitude
		if speed > MAX_SPEED then
			nv *= MAX_SPEED / speed
		end
		q += nv * dt
		if q.Y > TOP then
			q, nv = Vector3.new(q.X, TOP, q.Z), Vector3.new(nv.X, 0, nv.Z)
		elseif q.Y < BOTTOM then
			q, nv = Vector3.new(q.X, BOTTOM, q.Z), Vector3.new(nv.X, 0, nv.Z)
		end
		p[i], v[i] = q, nv
		hist[(i - 1) * HISTORY + ring] = q
	end
end

-- ---------------------------------------------------------------------------------------------------------------
-- aos: a table per fish.

function TierB.aos(w)
	local n = w.n
	local fish = table.create(n)
	for i = 1, n do
		fish[i] = { p = w.p[i], v = w.v[i], nextOf = 0, hist = table.create(HISTORY, w.p[i]) }
	end
	return { n = n, fish = fish, head = {}, ring = 0, sharks = table.clone(w.sharks) }
end

function TierB.stepAos(s, dt, step)
	local n = s.n
	local fish, head, sharks = s.fish, s.head, s.sharks
	moveSharks(sharks, step)
	table.clear(head)
	for i = 1, n do
		local f = fish[i]
		local q = f.p
		local k = key(q.X // CELL, q.Y // CELL, q.Z // CELL)
		f.nextOf = head[k] or 0
		head[k] = i
	end
	local ring = s.ring % HISTORY + 1
	s.ring = ring
	for i = 1, n do
		local f = fish[i]
		local q = f.p
		local base = key(q.X // CELL, q.Y // CELL, q.Z // CELL)
		local sep, ali, coh = Vector3.zero, Vector3.zero, Vector3.zero
		local count = 0
		for o = 1, 27 do
			local j = head[base + OFFSETS[o]]
			while j and j ~= 0 do
				local other = fish[j]
				if j ~= i then
					local d = q - other.p
					local d2 = d:Dot(d)
					if d2 < R2 and d2 > 1e-6 then
						sep += d / d2
						ali += other.v
						coh += other.p
						count += 1
						if count >= MAX_NEIGHBOURS then
							break
						end
					end
				end
				j = other.nextOf
			end
			if count >= MAX_NEIGHBOURS then
				break
			end
		end
		local a = Vector3.zero
		if count > 0 then
			a = sep * 6 + (ali / count - f.v) * 0.8 + (coh / count - q) * 0.4
		end
		local best, away = F2, Vector3.zero
		for k = 1, SHARKS do
			local d = q - sharks[k]
			local d2 = d:Dot(d)
			if d2 < best then
				best, away = d2, d
			end
		end
		if best < F2 then
			a += away * (30 / math.sqrt(best + 1))
		end
		local nv = f.v + a * dt
		local speed = nv.Magnitude
		if speed > MAX_SPEED then
			nv *= MAX_SPEED / speed
		end
		q += nv * dt
		if q.Y > TOP then
			q, nv = Vector3.new(q.X, TOP, q.Z), Vector3.new(nv.X, 0, nv.Z)
		elseif q.Y < BOTTOM then
			q, nv = Vector3.new(q.X, BOTTOM, q.Z), Vector3.new(nv.X, 0, nv.Z)
		end
		f.p, f.v = q, nv
		f.hist[ring] = q
	end
end

-- ---------------------------------------------------------------------------------------------------------------
-- buf: one f32 buffer, 24 bytes a fish (position, velocity).

function TierB.buf(w)
	local n = w.n
	local b = buffer.create(n * 24)
	for i = 1, n do
		local o = (i - 1) * 24
		buffer.writef32(b, o, w.p[i].X)
		buffer.writef32(b, o + 4, w.p[i].Y)
		buffer.writef32(b, o + 8, w.p[i].Z)
		buffer.writef32(b, o + 12, w.v[i].X)
		buffer.writef32(b, o + 16, w.v[i].Y)
		buffer.writef32(b, o + 20, w.v[i].Z)
	end
	return {
		n = n,
		b = b,
		nextOf = table.create(n, 0),
		head = {},
		hist = buffer.create(n * HISTORY * 12),
		ring = 0,
		sx = table.create(SHARKS, 0),
		sy = table.create(SHARKS, 0),
		sz = table.create(SHARKS, 0),
		sharks = table.clone(w.sharks),
	}
end

function TierB.stepBuf(s, dt, step)
	local n = s.n
	local b, nextOf, head = s.b, s.nextOf, s.head
	local rf, wf = buffer.readf32, buffer.writef32
	moveSharks(s.sharks, step)
	local sx, sy, sz = s.sx, s.sy, s.sz
	for k = 1, SHARKS do
		local p = s.sharks[k]
		sx[k], sy[k], sz[k] = p.X, p.Y, p.Z
	end
	table.clear(head)
	for i = 1, n do
		local o = (i - 1) * 24
		local k = key(rf(b, o) // CELL, rf(b, o + 4) // CELL, rf(b, o + 8) // CELL)
		nextOf[i] = head[k] or 0
		head[k] = i
	end
	local ring = s.ring % HISTORY + 1
	s.ring = ring
	local hist = s.hist
	for i = 1, n do
		local o = (i - 1) * 24
		local x, y, z = rf(b, o), rf(b, o + 4), rf(b, o + 8)
		local base = key(x // CELL, y // CELL, z // CELL)
		local sepX, sepY, sepZ, aliX, aliY, aliZ, cohX, cohY, cohZ = 0, 0, 0, 0, 0, 0, 0, 0, 0
		local count = 0
		for q = 1, 27 do
			local j = head[base + OFFSETS[q]]
			while j and j ~= 0 do
				if j ~= i then
					local oj = (j - 1) * 24
					local jx, jy, jz = rf(b, oj), rf(b, oj + 4), rf(b, oj + 8)
					local dx, dy, dz = x - jx, y - jy, z - jz
					local d2 = dx * dx + dy * dy + dz * dz
					if d2 < R2 and d2 > 1e-6 then
						sepX += dx / d2
						sepY += dy / d2
						sepZ += dz / d2
						aliX += rf(b, oj + 12)
						aliY += rf(b, oj + 16)
						aliZ += rf(b, oj + 20)
						cohX += jx
						cohY += jy
						cohZ += jz
						count += 1
						if count >= MAX_NEIGHBOURS then
							break
						end
					end
				end
				j = nextOf[j]
			end
			if count >= MAX_NEIGHBOURS then
				break
			end
		end
		local vx0, vy0, vz0 = rf(b, o + 12), rf(b, o + 16), rf(b, o + 20)
		local ax, ay, az = 0, 0, 0
		if count > 0 then
			local inv = 1 / count
			ax = sepX * 6 + (aliX * inv - vx0) * 0.8 + (cohX * inv - x) * 0.4
			ay = sepY * 6 + (aliY * inv - vy0) * 0.8 + (cohY * inv - y) * 0.4
			az = sepZ * 6 + (aliZ * inv - vz0) * 0.8 + (cohZ * inv - z) * 0.4
		end
		local best, bx, by, bz = F2, 0, 0, 0
		for k = 1, SHARKS do
			local dx, dy, dz = x - sx[k], y - sy[k], z - sz[k]
			local d2 = dx * dx + dy * dy + dz * dz
			if d2 < best then
				best, bx, by, bz = d2, dx, dy, dz
			end
		end
		if best < F2 then
			local inv = 30 / math.sqrt(best + 1)
			ax += bx * inv
			ay += by * inv
			az += bz * inv
		end
		local nvx, nvy, nvz = vx0 + ax * dt, vy0 + ay * dt, vz0 + az * dt
		local speed2 = nvx * nvx + nvy * nvy + nvz * nvz
		if speed2 > MAX_SPEED * MAX_SPEED then
			local k = MAX_SPEED / math.sqrt(speed2)
			nvx, nvy, nvz = nvx * k, nvy * k, nvz * k
		end
		x, y, z = x + nvx * dt, y + nvy * dt, z + nvz * dt
		if y > TOP then
			y, nvy = TOP, 0
		elseif y < BOTTOM then
			y, nvy = BOTTOM, 0
		end
		wf(b, o, x)
		wf(b, o + 4, y)
		wf(b, o + 8, z)
		wf(b, o + 12, nvx)
		wf(b, o + 16, nvy)
		wf(b, o + 20, nvz)
		local h = ((i - 1) * HISTORY + ring - 1) * 12
		wf(hist, h, x)
		wf(hist, h + 4, y)
		wf(hist, h + 8, z)
	end
end

-- Neighbours found per fish on average, for the record (soa layout, after a step).
function TierB.meanNeighbours(s)
	local n, px, py, pz, head, nextOf = s.n, s.px, s.py, s.pz, s.head, s.nextOf
	local total = 0
	for i = 1, n do
		local base = key(px[i] // CELL, py[i] // CELL, pz[i] // CELL)
		local count = 0
		for o = 1, 27 do
			local j = head[base + OFFSETS[o]]
			while j and j ~= 0 and count < MAX_NEIGHBOURS do
				if j ~= i then
					local dx, dy, dz = px[i] - px[j], py[i] - py[j], pz[i] - pz[j]
					if dx * dx + dy * dy + dz * dz < R2 then
						count += 1
					end
				end
				j = nextOf[j]
			end
		end
		total += count
	end
	return total / n
end

return TierB
