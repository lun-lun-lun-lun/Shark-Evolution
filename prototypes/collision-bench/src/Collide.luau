--!strict
-- Spec: prototypes/collision-bench/README.md
-- Collision tests for a world limited to three shapes, written to be timed against Roblox's own queries: spheres,
-- oriented boxes and slopes (a box cut by the plane a WedgePart's slope lies on). A static world sits in a tree of
-- bounding boxes; rays, swept spheres and sphere overlaps walk it. Moving boxes (hurtboxes) are plain arrays, tested
-- one against all. Nothing here allocates per query. tools/run.py builds a second copy of this file with `--!native`
-- on top, so the same code is timed interpreted (as iPhones run Luau) and compiled (as servers and Android do).

local Collide = {}

local sqrt, abs, min, max, huge = math.sqrt, math.abs, math.min, math.max, math.huge

local SPHERE, BOX, WEDGE = 1, 2, 3
local LEAF = 4 -- shapes a leaf of the tree holds at most

export type World = {
	count: number,
	kind: { number },
	center: { Vector3 },
	ax: { Vector3 },
	ay: { Vector3 },
	az: { Vector3 },
	half: { Vector3 },
	radius: { number },
	slope: { Vector3 }, -- a wedge's slope, its outward unit normal in the wedge's own frame
	lo: { Vector3 },
	hi: { Vector3 },
	nodes: number,
	nodeMin: { Vector3 },
	nodeMax: { Vector3 },
	nodeLeft: { number }, -- 0 for a leaf
	nodeRight: { number },
	nodeFirst: { number },
	nodeCount: { number },
	order: { number },
	stack: { number },
}

function Collide.newWorld(): World
	return {
		count = 0,
		kind = {},
		center = {},
		ax = {},
		ay = {},
		az = {},
		half = {},
		radius = {},
		slope = {},
		lo = {},
		hi = {},
		nodes = 0,
		nodeMin = {},
		nodeMax = {},
		nodeLeft = {},
		nodeRight = {},
		nodeFirst = {},
		nodeCount = {},
		order = {},
		stack = table.create(128, 0),
	}
end

function Collide.addSphere(w: World, center: Vector3, radius: number)
	local i = w.count + 1
	w.count = i
	w.kind[i] = SPHERE
	w.center[i] = center
	w.ax[i], w.ay[i], w.az[i] = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis
	w.half[i] = Vector3.new(radius, radius, radius)
	w.radius[i] = radius
	w.slope[i] = Vector3.zero
	w.lo[i] = center - Vector3.new(radius, radius, radius)
	w.hi[i] = center + Vector3.new(radius, radius, radius)
end

local function addOriented(w: World, kind: number, cframe: CFrame, size: Vector3)
	local i = w.count + 1
	w.count = i
	local ax, ay, az = cframe.XVector, cframe.YVector, cframe.ZVector
	local h = size / 2
	local reach = Vector3.new(
		abs(ax.X) * h.X + abs(ay.X) * h.Y + abs(az.X) * h.Z,
		abs(ax.Y) * h.X + abs(ay.Y) * h.Y + abs(az.Y) * h.Z,
		abs(ax.Z) * h.X + abs(ay.Z) * h.Y + abs(az.Z) * h.Z
	)
	w.kind[i] = kind
	w.center[i] = cframe.Position
	w.ax[i], w.ay[i], w.az[i] = ax, ay, az
	w.half[i] = h
	w.radius[i] = h.Magnitude
	-- A WedgePart is its box under the plane from its bottom front edge (-Z) to its top back edge (+Z), which
	-- passes through the box's middle. This is that plane's normal, pointing out of the wedge.
	w.slope[i] = if kind == WEDGE then Vector3.new(0, size.Z, -size.Y).Unit else Vector3.zero
	w.lo[i] = cframe.Position - reach
	w.hi[i] = cframe.Position + reach
end

function Collide.addBox(w: World, cframe: CFrame, size: Vector3)
	addOriented(w, BOX, cframe, size)
end

function Collide.addWedge(w: World, cframe: CFrame, size: Vector3)
	addOriented(w, WEDGE, cframe, size)
end

local function along(v: Vector3, axis: number): number
	return if axis == 1 then v.X elseif axis == 2 then v.Y else v.Z
end

-- Builds the tree of bounding boxes over every shape added: split at the middle of the longest side of the shapes'
-- middles, halved by count where that leaves a side empty.
function Collide.build(w: World)
	local n = w.count
	local order = table.create(n, 0)
	for i = 1, n do
		order[i] = i
	end
	w.order = order
	local lo, hi, center = w.lo, w.hi, w.center
	local nodeMin, nodeMax = w.nodeMin, w.nodeMax
	local nodeLeft, nodeRight, nodeFirst, nodeCount = w.nodeLeft, w.nodeRight, w.nodeFirst, w.nodeCount
	local nodes = 0
	local function make(first: number, count: number): number
		nodes += 1
		local id = nodes
		local s = order[first]
		local mn, mx = lo[s], hi[s]
		local cmin, cmax = center[s], center[s]
		for k = first + 1, first + count - 1 do
			s = order[k]
			mn, mx = mn:Min(lo[s]), mx:Max(hi[s])
			cmin, cmax = cmin:Min(center[s]), cmax:Max(center[s])
		end
		nodeMin[id], nodeMax[id] = mn, mx
		if count <= LEAF then
			nodeLeft[id], nodeRight[id], nodeFirst[id], nodeCount[id] = 0, 0, first, count
			return id
		end
		local spread = cmax - cmin
		local axis = if spread.X >= spread.Y and spread.X >= spread.Z then 1 elseif spread.Y >= spread.Z then 2 else 3
		local middle = (along(cmin, axis) + along(cmax, axis)) / 2
		local i, j = first, first + count - 1
		while i <= j do
			if along(center[order[i]], axis) < middle then
				i += 1
			else
				order[i], order[j] = order[j], order[i]
				j -= 1
			end
		end
		local left = i - first
		if left == 0 or left == count then
			left = count // 2
		end
		nodeFirst[id], nodeCount[id] = 0, 0
		nodeLeft[id] = make(first, left)
		nodeRight[id] = make(first + left, count - left)
		return id
	end
	if n > 0 then
		make(1, n)
	end
	w.nodes = nodes
end

-- A ray, or with `pad` a sphere of that radius swept along it: how far it gets (maxT if nothing's in the way) and
-- what stopped it (0 for nothing). `dir` is a unit vector. A swept sphere is the ray against every shape grown by
-- its radius, flat faces moved out and corners left square, so near an edge it stops a little early: the safe side.
-- A start inside a shape doesn't count, as Roblox's casts ignore what they start in.
function Collide.cast(w: World, origin: Vector3, dir: Vector3, maxT: number, pad: number): (number, number)
	if w.nodes == 0 then
		return maxT, 0
	end
	local ox, oy, oz = origin.X, origin.Y, origin.Z
	local dx, dy, dz = dir.X, dir.Y, dir.Z
	local ix = if dx ~= 0 then 1 / dx else huge
	local iy = if dy ~= 0 then 1 / dy else huge
	local iz = if dz ~= 0 then 1 / dz else huge
	local kind, center, axs, ays, azs = w.kind, w.center, w.ax, w.ay, w.az
	local half, radius, slope, order = w.half, w.radius, w.slope, w.order
	local nodeMin, nodeMax, nodeLeft, nodeRight = w.nodeMin, w.nodeMax, w.nodeLeft, w.nodeRight
	local nodeFirst, nodeCount = w.nodeFirst, w.nodeCount
	local stack = w.stack
	local best, bestIndex = maxT, 0
	local top = 1
	stack[1] = 1
	while top > 0 do
		local node = stack[top]
		top -= 1
		local mn, mx = nodeMin[node], nodeMax[node]
		local t1 = (mn.X - pad - ox) * ix
		local t2 = (mx.X + pad - ox) * ix
		local near = min(t1, t2)
		local far = max(t1, t2)
		t1 = (mn.Y - pad - oy) * iy
		t2 = (mx.Y + pad - oy) * iy
		near = max(near, min(t1, t2))
		far = min(far, max(t1, t2))
		t1 = (mn.Z - pad - oz) * iz
		t2 = (mx.Z + pad - oz) * iz
		near = max(near, min(t1, t2))
		far = min(far, max(t1, t2))
		if far >= 0 and near <= far and near <= best then
			local left = nodeLeft[node]
			if left ~= 0 then
				top += 1
				stack[top] = left
				top += 1
				stack[top] = nodeRight[node]
			else
				local first = nodeFirst[node]
				for k = first, first + nodeCount[node] - 1 do
					local s = order[k]
					local c = center[s]
					local rx, ry, rz = ox - c.X, oy - c.Y, oz - c.Z
					local shape = kind[s]
					if shape == SPHERE then
						local r = radius[s] + pad
						local b = rx * dx + ry * dy + rz * dz
						local disc = b * b - (rx * rx + ry * ry + rz * rz - r * r)
						if disc >= 0 then
							local t = -b - sqrt(disc)
							if t > 0 and t < best then
								best, bestIndex = t, s
							end
						end
					else
						-- into the shape's own frame, then the three pairs of faces
						local a = axs[s]
						local lox = rx * a.X + ry * a.Y + rz * a.Z
						local ldx = dx * a.X + dy * a.Y + dz * a.Z
						a = ays[s]
						local loy = rx * a.X + ry * a.Y + rz * a.Z
						local ldy = dx * a.X + dy * a.Y + dz * a.Z
						a = azs[s]
						local loz = rx * a.X + ry * a.Y + rz * a.Z
						local ldz = dx * a.X + dy * a.Y + dz * a.Z
						local h = half[s]
						local t0, tEnd = 0, best
						local inv = if ldx ~= 0 then 1 / ldx else huge
						local ta = (-h.X - pad - lox) * inv
						local tb = (h.X + pad - lox) * inv
						t0 = max(t0, min(ta, tb))
						tEnd = min(tEnd, max(ta, tb))
						inv = if ldy ~= 0 then 1 / ldy else huge
						ta = (-h.Y - pad - loy) * inv
						tb = (h.Y + pad - loy) * inv
						t0 = max(t0, min(ta, tb))
						tEnd = min(tEnd, max(ta, tb))
						inv = if ldz ~= 0 then 1 / ldz else huge
						ta = (-h.Z - pad - loz) * inv
						tb = (h.Z + pad - loz) * inv
						t0 = max(t0, min(ta, tb))
						tEnd = min(tEnd, max(ta, tb))
						if shape == WEDGE then
							-- and under the slope: n.(o + t d) <= pad
							local nrm = slope[s]
							local av = nrm.Y * loy + nrm.Z * loz - pad
							local bv = nrm.Y * ldy + nrm.Z * ldz
							if bv > 1e-9 then
								tEnd = min(tEnd, -av / bv)
							elseif bv < -1e-9 then
								t0 = max(t0, -av / bv)
							elseif av > 0 then
								tEnd = -1
							end
						end
						if t0 > 0 and t0 <= tEnd and t0 < best then
							best, bestIndex = t0, s
						end
					end
				end
			end
		end
	end
	return best, bestIndex
end

-- How many shapes a sphere touches, and the first of them (0 for none). Against a slope it's the box test and the
-- slope's plane, which says yes a little early past the slope's top edge.
function Collide.overlapSphere(w: World, at: Vector3, r: number): (number, number)
	if w.nodes == 0 then
		return 0, 0
	end
	local cx, cy, cz = at.X, at.Y, at.Z
	local rr = r * r
	local kind, center, axs, ays, azs = w.kind, w.center, w.ax, w.ay, w.az
	local half, radius, slope, order = w.half, w.radius, w.slope, w.order
	local nodeMin, nodeMax, nodeLeft, nodeRight = w.nodeMin, w.nodeMax, w.nodeLeft, w.nodeRight
	local nodeFirst, nodeCount = w.nodeFirst, w.nodeCount
	local stack = w.stack
	local count, found = 0, 0
	local top = 1
	stack[1] = 1
	while top > 0 do
		local node = stack[top]
		top -= 1
		local mn, mx = nodeMin[node], nodeMax[node]
		local qx = max(mn.X - cx, 0, cx - mx.X)
		local qy = max(mn.Y - cy, 0, cy - mx.Y)
		local qz = max(mn.Z - cz, 0, cz - mx.Z)
		if qx * qx + qy * qy + qz * qz <= rr then
			local left = nodeLeft[node]
			if left ~= 0 then
				top += 1
				stack[top] = left
				top += 1
				stack[top] = nodeRight[node]
			else
				local first = nodeFirst[node]
				for k = first, first + nodeCount[node] - 1 do
					local s = order[k]
					local c = center[s]
					local rx, ry, rz = cx - c.X, cy - c.Y, cz - c.Z
					local shape = kind[s]
					local hit
					if shape == SPHERE then
						local reach = r + radius[s]
						hit = rx * rx + ry * ry + rz * rz <= reach * reach
					else
						local a = axs[s]
						local lx = rx * a.X + ry * a.Y + rz * a.Z
						a = ays[s]
						local ly = rx * a.X + ry * a.Y + rz * a.Z
						a = azs[s]
						local lz = rx * a.X + ry * a.Y + rz * a.Z
						local h = half[s]
						local ex = max(abs(lx) - h.X, 0)
						local ey = max(abs(ly) - h.Y, 0)
						local ez = max(abs(lz) - h.Z, 0)
						hit = ex * ex + ey * ey + ez * ez <= rr
						if hit and shape == WEDGE then
							local nrm = slope[s]
							hit = nrm.Y * ly + nrm.Z * lz <= r
						end
					end
					if hit then
						count += 1
						if found == 0 then
							found = s
						end
					end
				end
			end
		end
	end
	return count, found
end

-- The same, many at a time, so the loop is timed in this module's own code. Returns how many hit and the summed
-- distances (so nothing is optimised away); `out`, if given, takes each cast's distance (-1 for a miss).
function Collide.castMany(
	w: World,
	origins: { Vector3 },
	dirs: { Vector3 },
	n: number,
	maxT: number,
	pad: number,
	out: { number }?
): (number, number)
	local hits, total = 0, 0
	local cast = Collide.cast
	for i = 1, n do
		local t, what = cast(w, origins[i], dirs[i], maxT, pad)
		if what ~= 0 then
			hits += 1
			total += t
		end
		if out then
			out[i] = if what ~= 0 then t else -1
		end
	end
	return hits, total
end

function Collide.overlapMany(w: World, centers: { Vector3 }, n: number, r: number, out: { number }?): number
	local total = 0
	local overlap = Collide.overlapSphere
	for i = 1, n do
		local count = overlap(w, centers[i], r)
		total += count
		if out then
			out[i] = count
		end
	end
	return total
end

-- Moving boxes: hurtboxes kept as arrays, no Instances.
export type Boxes = {
	n: number,
	center: { Vector3 },
	ax: { Vector3 },
	ay: { Vector3 },
	az: { Vector3 },
	half: { Vector3 },
	bound: { number },
}

function Collide.newBoxes(n: number, size: Vector3): Boxes
	local h = size / 2
	return {
		n = n,
		center = table.create(n, Vector3.zero),
		ax = table.create(n, Vector3.xAxis),
		ay = table.create(n, Vector3.yAxis),
		az = table.create(n, Vector3.zAxis),
		half = table.create(n, h),
		bound = table.create(n, h.Magnitude),
	}
end

-- Puts every box where its CFrame says: what a frame's worth of movement costs when hurtboxes are data.
function Collide.setBoxes(b: Boxes, cframes: { CFrame })
	local center, ax, ay, az = b.center, b.ax, b.ay, b.az
	for i = 1, b.n do
		local cf = cframes[i]
		center[i] = cf.Position
		ax[i], ay[i], az[i] = cf.XVector, cf.YVector, cf.ZVector
	end
end

-- How many boxes a sphere touches, leaving out box `skip`.
function Collide.sphereVsBoxes(b: Boxes, at: Vector3, r: number, skip: number): number
	local cx, cy, cz = at.X, at.Y, at.Z
	local rr = r * r
	local center, axs, ays, azs, half, bound = b.center, b.ax, b.ay, b.az, b.half, b.bound
	local count = 0
	for i = 1, b.n do
		local c = center[i]
		local rx, ry, rz = cx - c.X, cy - c.Y, cz - c.Z
		local reach = r + bound[i]
		if i ~= skip and rx * rx + ry * ry + rz * rz <= reach * reach then
			local a = axs[i]
			local lx = rx * a.X + ry * a.Y + rz * a.Z
			a = ays[i]
			local ly = rx * a.X + ry * a.Y + rz * a.Z
			a = azs[i]
			local lz = rx * a.X + ry * a.Y + rz * a.Z
			local h = half[i]
			local ex = max(abs(lx) - h.X, 0)
			local ey = max(abs(ly) - h.Y, 0)
			local ez = max(abs(lz) - h.Z, 0)
			if ex * ex + ey * ey + ez * ez <= rr then
				count += 1
			end
		end
	end
	return count
end

-- Every box's mouth, a sphere `ahead` of its middle along its nose (-Z), against every other box: a server tick's
-- worth of bites between sharks.
function Collide.mouthsVsBodies(b: Boxes, ahead: number, r: number): number
	local center, az = b.center, b.az
	local total = 0
	local test = Collide.sphereVsBoxes
	for i = 1, b.n do
		total += test(b, center[i] - az[i] * ahead, r, i)
	end
	return total
end

-- Whether boxes i and j overlap: the separating axis test, fifteen axes.
local function boxesTouch(b: Boxes, i: number, j: number): boolean
	local d = b.center[j] - b.center[i]
	local reach = b.bound[i] + b.bound[j]
	if d.X * d.X + d.Y * d.Y + d.Z * d.Z > reach * reach then
		return false
	end
	local a0, a1, a2 = b.ax[i], b.ay[i], b.az[i]
	local b0, b1, b2 = b.ax[j], b.ay[j], b.az[j]
	local ea, eb = b.half[i], b.half[j]
	local ea0, ea1, ea2 = ea.X, ea.Y, ea.Z
	local eb0, eb1, eb2 = eb.X, eb.Y, eb.Z
	local r00, r01, r02 = a0:Dot(b0), a0:Dot(b1), a0:Dot(b2)
	local r10, r11, r12 = a1:Dot(b0), a1:Dot(b1), a1:Dot(b2)
	local r20, r21, r22 = a2:Dot(b0), a2:Dot(b1), a2:Dot(b2)
	local t0, t1, t2 = d:Dot(a0), d:Dot(a1), d:Dot(a2)
	local e = 1e-6
	local q00, q01, q02 = abs(r00) + e, abs(r01) + e, abs(r02) + e
	local q10, q11, q12 = abs(r10) + e, abs(r11) + e, abs(r12) + e
	local q20, q21, q22 = abs(r20) + e, abs(r21) + e, abs(r22) + e
	if abs(t0) > ea0 + eb0 * q00 + eb1 * q01 + eb2 * q02 then
		return false
	end
	if abs(t1) > ea1 + eb0 * q10 + eb1 * q11 + eb2 * q12 then
		return false
	end
	if abs(t2) > ea2 + eb0 * q20 + eb1 * q21 + eb2 * q22 then
		return false
	end
	if abs(t0 * r00 + t1 * r10 + t2 * r20) > ea0 * q00 + ea1 * q10 + ea2 * q20 + eb0 then
		return false
	end
	if abs(t0 * r01 + t1 * r11 + t2 * r21) > ea0 * q01 + ea1 * q11 + ea2 * q21 + eb1 then
		return false
	end
	if abs(t0 * r02 + t1 * r12 + t2 * r22) > ea0 * q02 + ea1 * q12 + ea2 * q22 + eb2 then
		return false
	end
	if abs(t2 * r10 - t1 * r20) > ea1 * q20 + ea2 * q10 + eb1 * q02 + eb2 * q01 then
		return false
	end
	if abs(t2 * r11 - t1 * r21) > ea1 * q21 + ea2 * q11 + eb0 * q02 + eb2 * q00 then
		return false
	end
	if abs(t2 * r12 - t1 * r22) > ea1 * q22 + ea2 * q12 + eb0 * q01 + eb1 * q00 then
		return false
	end
	if abs(t0 * r20 - t2 * r00) > ea0 * q20 + ea2 * q00 + eb1 * q12 + eb2 * q11 then
		return false
	end
	if abs(t0 * r21 - t2 * r01) > ea0 * q21 + ea2 * q01 + eb0 * q12 + eb2 * q10 then
		return false
	end
	if abs(t0 * r22 - t2 * r02) > ea0 * q22 + ea2 * q02 + eb0 * q11 + eb1 * q10 then
		return false
	end
	if abs(t1 * r00 - t0 * r10) > ea0 * q10 + ea1 * q00 + eb1 * q22 + eb2 * q21 then
		return false
	end
	if abs(t1 * r01 - t0 * r11) > ea0 * q11 + ea1 * q01 + eb0 * q22 + eb2 * q20 then
		return false
	end
	if abs(t1 * r02 - t0 * r12) > ea0 * q12 + ea1 * q02 + eb0 * q21 + eb1 * q20 then
		return false
	end
	return true
end

Collide.boxesTouch = boxesTouch

-- How many of the other boxes box i overlaps.
function Collide.boxVsBoxes(b: Boxes, i: number): number
	local count = 0
	for j = 1, b.n do
		if j ~= i and boxesTouch(b, i, j) then
			count += 1
		end
	end
	return count
end

-- Every box against every other: how many touching pairs, each counted from both sides.
function Collide.allBoxPairs(b: Boxes): number
	local total = 0
	for i = 1, b.n do
		total += Collide.boxVsBoxes(b, i)
	end
	return total
end

return Collide
