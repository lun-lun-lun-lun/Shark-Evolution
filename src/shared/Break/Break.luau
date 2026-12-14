--!strict
-- Spec: wiki/systems/destruction.md
-- Breaking things, the part both sides work out alike. A thing is made of pieces, prefabricated: the parts it was
-- built from (the big blocks of some kinds cut smaller as the server starts), in groups. A shark that crashes into it
-- fast enough knocks pieces off, those in its way first, by how its impact (its body's volume times its speed
-- squared) compares with what the thing takes; what's then no longer joined to anything the world holds up comes
-- down too, and with nothing left in its way the shark goes through. Loose pieces fly, slow, and sink or float along a path that's a
-- closed form of the hit and the clock, so the server and every client have each piece in the same place without
-- anything being sent as it moves, and the server can judge a piece eaten where it was. Pure functions: no
-- Instances, nothing kept between calls.

local BreakConfig = require(script.Parent.BreakConfig)
local BreakProtocol = require(script.Parent.BreakProtocol)
local CalmSchool = require(script.Parent.Parent.Fish.CalmSchool)
local SectionData = require(script.Parent.Parent.Eating.SectionData)
local WaterConfig = require(script.Parent.Parent.Water.WaterConfig)

local C = BreakConfig

export type Piece = {
	centre: Vector3, -- its middle at rest, world space
	radius: number, -- of the ball that holds it, studs
	size: number, -- its solid size, studs: the cube root of its volume
	share: number, -- of the whole thing's volume; a thing's shares add up to 1
}

-- One hit's loose pieces: when, where the nose met the thing, the shark's velocity then, and the seed they scatter by.
export type Batch = {
	t0: number,
	point: Vector3,
	velocity: Vector3,
	seed: number,
}

export type Bucket = { tokens: number, at: number }

local Break = {}

local scratch = buffer.create(4)

-- x as a 32-bit float, which is what a message carries: both sides work from the numbers as sent.
function Break.f32(x: number): number
	buffer.writef32(scratch, 0, x)
	return buffer.readf32(scratch, 0)
end

-- A direction as a message carries it: three whole numbers, the unit vector times WAY_STEPS.
function Break.way(direction: Vector3): (number, number, number)
	local steps = BreakProtocol.WAY_STEPS
	local unit = if direction.Magnitude > 1e-6 then direction.Unit else Vector3.zAxis
	return math.round(unit.X * steps), math.round(unit.Y * steps), math.round(unit.Z * steps)
end

-- And back: the unit vector those three numbers stand for, or nil if they're all but nothing.
function Break.unway(x: number, y: number, z: number): Vector3?
	local v = Vector3.new(x, y, z)
	return if v.Magnitude >= 1 then v.Unit else nil
end

-- A crash's impact: the shark's body volume, studs³, times the square of its speed into the thing, studs a second.
function Break.impact(volume: number, speed: number): number
	return volume * speed * speed
end

-- The mask with a thing's `count` pieces all on.
function Break.full(count: number): number
	return if count >= 32 then 0xFFFFFFFF else bit32.lshift(1, count) - 1
end

function Break.has(mask: number, i: number): boolean
	return bit32.extract(mask, i - 1) == 1
end

-- How many pieces a mask holds.
function Break.count(mask: number): number
	local n = 0
	while mask ~= 0 do
		mask = bit32.band(mask, mask - 1)
		n += 1
	end
	return n
end

-- The share of a thing the pieces in `mask` make up.
function Break.shareOf(pieces: { Piece }, mask: number): number
	local share = 0
	for i, piece in pieces do
		if bit32.extract(mask, i - 1) == 1 then
			share += piece.share
		end
	end
	return share
end

-- The seed a hit's pieces scatter by, from the thing and the hit's time: nobody sends it.
function Break.seed(id: number, t0: number): number
	return CalmSchool.hash32(id, math.floor((t0 % 4096) * 1024))
end

-- Whether a shark `length` long can eat a piece of solid size `size`.
function Break.fits(size: number, length: number): boolean
	return size <= C.PIECE_FIT * length
end

-- How long after its hit a loose piece is there to eat, seconds: PIECE_TIME, or PIECE_TIME_SMALL for a small one.
function Break.pieceTime(piece: Piece): number
	return if piece.size < C.PIECE_SMALL then C.PIECE_TIME_SMALL else C.PIECE_TIME
end

-- How far a loose piece with `left` seconds to go has faded, in quarters (0: not at all; 3: all but gone), and how
-- long until that next changes: its next quarter, or its end. It fades over its last PIECE_FADE seconds. A client
-- shows a piece at rest by this alone: it looks at it again when that wait is up, and not before.
function Break.fade(left: number): (number, number)
	local span = C.PIECE_FADE
	local quarters = if left >= span then 0 else math.clamp(math.floor(4 * (1 - left / span)), 0, 3)
	return quarters, left - span * (3 - quarters) / 4
end

-- Whether a piece come to rest, of solid size `size` with its ball at `centre` and `radius`, stops a shark `length`
-- long whose root is at `shark` (nil: there's no shark), given whether it does `now`: never one that shark can eat
-- (Break.fits), and it starts to only once the shark is clear of it (its root more than the piece's ball and
-- REST_CLEAR of its length off), so nothing it's in pushes it out.
function Break.restSolid(
	centre: Vector3,
	radius: number,
	size: number,
	now: boolean,
	shark: Vector3?,
	length: number
): boolean
	if not shark or Break.fits(size, length) then
		return false
	end
	return now or (shark - centre).Magnitude > radius + C.REST_CLEAR * length
end

-- Takes one from a leaky bucket of `burst` refilling at `rate` a second; false if it's empty. It goes by the claims'
-- own times, like eating's bucket: its clock never goes back, so however a client lies it refills no faster than
-- time passes.
function Break.take(bucket: Bucket, t: number, rate: number, burst: number): boolean
	local have = math.min(burst, bucket.tokens + math.max(t - bucket.at, 0) * rate)
	bucket.at = math.max(bucket.at, t)
	if have < 1 then
		bucket.tokens = have
		return false
	end
	bucket.tokens = have - 1
	return true
end

-- Whether a piece is in the way of a shark going `way` (a unit vector) from `point`, `radius` studs either side of
-- its line: not behind the point, and its solid middle (half its solid size round its middle) within reach of the line.
function Break.inWay(piece: Piece, point: Vector3, way: Vector3, radius: number): boolean
	local o = piece.centre - point
	local along = o:Dot(way)
	if along < -piece.radius then
		return false
	end
	local across = (o - way * along).Magnitude
	return across <= radius + 0.5 * piece.size
end

-- Which of the `standing` pieces are held up: joined (`links`, a mask of each piece's neighbours) through standing
-- pieces to one that the world holds up (`ground`). A thing the world never held up (afloat, or a wreck: `ground` 0)
-- keeps its biggest joined part, the first such by its pieces' order if two are as big. Returns the mask of those.
function Break.supported(pieces: { Piece }, links: { number }, ground: number, standing: number): number
	local function spread(from: number): number
		local reached, frontier = from, from
		while frontier ~= 0 do
			local nextFrontier = 0
			for i = 1, #pieces do
				if bit32.extract(frontier, i - 1) == 1 then
					nextFrontier = bit32.bor(nextFrontier, links[i] or 0)
				end
			end
			nextFrontier = bit32.band(nextFrontier, standing, bit32.bnot(reached))
			reached = bit32.bor(reached, nextFrontier)
			frontier = nextFrontier
		end
		return reached
	end
	if ground ~= 0 then
		local held = bit32.band(ground, standing)
		return if held == 0 then 0 else spread(held)
	end
	-- afloat: the biggest joined part stays
	local best, bestShare = 0, -1
	local seen = 0
	for i = 1, #pieces do
		if bit32.extract(standing, i - 1) == 1 and bit32.extract(seen, i - 1) == 0 then
			local part = spread(bit32.lshift(1, i - 1))
			seen = bit32.bor(seen, part)
			local share = Break.shareOf(pieces, part)
			if share > bestShare + 1e-9 then
				best, bestShare = part, share
			end
		end
	end
	return best
end

-- What a hit does to a thing. `standing` is the mask of its pieces still on; `impact` is the crash's (Break.impact)
-- and `point` where the nose met it, world space. Returns the pieces still standing, the ones this hit knocked off,
-- whether the shark goes through, and the share of its speed it keeps if so. How broken a thing is already is the
-- share of it that's off. Nothing comes off under DENT_MIN of what the kind takes. Otherwise that share of the thing
-- comes off on top of what's off already, always at least one piece: given the shark's `way` (a unit vector) and
-- `radius`, the pieces in its way first (Break.inWay), nearest the point along it, then the rest nearest the point.
-- Given the thing's `links` and `ground`, what's no longer held up comes down too (Break.supported), and the shark is
-- through once nothing in its way stands; without them, left with COLLAPSE of itself or less the rest comes down, and
-- it's through once nothing stands at all.
function Break.hit(
	def: BreakConfig.Kind,
	pieces: { Piece },
	standing: number,
	impact: number,
	point: Vector3,
	way: Vector3?,
	radius: number?,
	links: { number }?,
	ground: number?
): (number, number, boolean, number)
	local ratio = impact / def.tough
	if standing == 0 or not (ratio >= C.DENT_MIN) then
		return standing, 0, false, 0
	end
	if def.whole then
		-- whole or not at all
		if ratio < 1 then
			return standing, 0, false, 0
		end
		return 0, standing, true, math.max(math.sqrt(1 - 1 / ratio), C.THROUGH_KEEP_MIN)
	end
	-- the pieces in the shark's way
	local tunnel = 0
	if way then
		for i, piece in pieces do
			if bit32.extract(standing, i - 1) == 1 and Break.inWay(piece, point, way, radius or 0) then
				tunnel = bit32.replace(tunnel, 1, i - 1)
			end
		end
	end
	local before = 1 - Break.shareOf(pieces, standing)
	local goal = math.min(before + ratio, 1)
	local gone = before
	local left, off = standing, 0
	repeat
		local inTunnel = bit32.band(left, tunnel) ~= 0
		local best, bestGap = 0, math.huge
		for i, piece in pieces do
			if bit32.extract(left, i - 1) == 1 and (not inTunnel or bit32.extract(tunnel, i - 1) == 1) then
				local gap = if inTunnel
					then (piece.centre - point):Dot(way :: Vector3) - piece.radius
					else (piece.centre - point).Magnitude - piece.radius
				if gap < bestGap then
					best, bestGap = i, gap
				end
			end
		end
		left = bit32.replace(left, 0, best - 1)
		off = bit32.replace(off, 1, best - 1)
		gone += pieces[best].share
	until left == 0 or gone >= goal - 1e-6
	-- what the shark took off itself, for what that cost it
	local taken = gone - before
	if links and goal < 1 then
		-- what's no longer held up comes down with it
		local held = Break.supported(pieces, links, ground or 0, left)
		off = bit32.bor(off, bit32.band(left, bit32.bnot(held)))
		left = held
	elseif goal >= 1 or (not links and 1 - gone <= C.COLLAPSE) then
		-- all of it down, or (with no joins to go by) too little of it left to stand
		off = bit32.bor(off, left)
		left = 0
	end
	local through = left == 0 or (links ~= nil and tunnel ~= 0 and bit32.band(left, tunnel) == 0)
	if not through then
		return left, off, false, 0
	end
	-- Through it: what the thing took of the impact is gone from the shark's motion.
	local spent = math.min((if left == 0 then 1 - before else taken) * def.tough, impact)
	return left, off, true, math.max(math.sqrt(math.max(1 - spent / impact, 0)), C.THROUGH_KEEP_MIN)
end

-- How a loose piece sets off, and where it can come to rest: its velocity, its spin, the lowest and highest its
-- middle may lie, whether it starts in the air, and when and where it then lands (on the ground, or into the sea).
local function launch(
	batch: Batch,
	i: number,
	piece: Piece,
	floorY: number
): (Vector3, number, number, number, number, boolean)
	local seed = batch.seed
	local speed = batch.velocity.Magnitude
	local out = piece.centre - batch.point
	-- further from the hit than its own ball, it's knocked less hard (what comes down unheld mostly falls)
	local past = out.Magnitude - piece.radius
	local kick = if past <= 0 then 1 else math.max(1 - past / C.KICK_REACH, C.KICK_LEAST)
	out = if out.Magnitude > 1e-3 then out.Unit else Vector3.yAxis
	local v0 = (
		batch.velocity * (C.CARRY * (0.5 + CalmSchool.unit(seed, i, 0)))
		+ out * (speed * C.SCATTER * (0.4 + 0.6 * CalmSchool.unit(seed, i, 1)))
		+ Vector3.yAxis * (C.POP * CalmSchool.unit(seed, i, 2))
	) * kick
	if v0.Magnitude > C.DEBRIS_MAX then
		v0 = v0.Unit * C.DEBRIS_MAX
	end
	local spin = C.SPIN_MIN + (C.SPIN_MAX - C.SPIN_MIN) * CalmSchool.unit(seed, i, 3)
	local low = floorY + 0.5 * piece.size
	local high = WaterConfig.SEA_LEVEL_Y - 0.25 * piece.size
	-- In the air it falls: to the ground if that's above the sea there, else into the sea.
	local airborne = piece.centre.Y > high
	local hit = 0
	if airborne then
		local g = C.FALL_GRAVITY
		local drop = math.max(piece.centre.Y - math.max(low, high), 0)
		hit = (v0.Y + math.sqrt(v0.Y * v0.Y + 2 * g * drop)) / g
	end
	return v0, spin, low, high, hit, airborne
end

-- In the water from `from` at velocity `v`, `tau` seconds on: its motion dies away at DRAG while it comes to drift
-- at `float`, kept between `low` and `high`. Also how far it has turned.
local function inWater(
	from: Vector3,
	v: Vector3,
	spin: number,
	float: number,
	low: number,
	high: number,
	tau: number
): (Vector3, number)
	local k = C.DRAG
	local glide = (1 - math.exp(-k * tau)) / k
	local at = from + v * glide
	local y = at.Y + float * (tau - glide)
	y = if low > high then low else math.clamp(y, low, high)
	return Vector3.new(at.X, y, at.Z), spin * glide
end

-- How long after its hit a piece launched like that keeps moving, seconds: until its own motion is spent (down to a
-- fiftieth) and its drift up or down has arrived, with time to spare for what's left of its motion, or SETTLE if
-- that's sooner.
local function restAfter(
	v0: Vector3,
	y0: number,
	float: number,
	low: number,
	high: number,
	hit: number,
	airborne: boolean
): number
	if airborne and low >= high then
		return math.min(hit, C.SETTLE)
	end
	local k = C.DRAG
	local spent = 4 / k
	local y = if airborne then high else y0
	local vy = if airborne then (v0.Y - C.FALL_GRAVITY * hit) * C.SPLASH_KEEP else v0.Y
	local drift = spent
	if float > 0 then
		drift = math.max((high - y - vy / k) / float + 3 / k, spent)
	elseif float < 0 then
		drift = math.max((low - y - vy / k) / float + 3 / k, spent)
	end
	return math.min(hit + drift, C.SETTLE)
end

-- How long after its hit piece i of a batch keeps moving, seconds. After that it lies where Break.pieceAt has it,
-- for good, and nothing need move it again.
function Break.restTime(batch: Batch, i: number, piece: Piece, float: number, floorY: number): number
	local v0, _, low, high, hit, airborne = launch(batch, i, piece, floorY)
	return restAfter(v0, piece.centre.Y, float, low, high, hit, airborne)
end

-- Where the middle of piece i of a batch is at server time t, and how far it has turned about its axis (radians).
-- `float` is its kind's drift and `floorY` the ground under the thing. A closed form: the same on the server and
-- every client, at any time, with nothing stepped; from its rest time on it doesn't change.
function Break.pieceAt(
	batch: Batch,
	i: number,
	piece: Piece,
	float: number,
	floorY: number,
	t: number
): (Vector3, number)
	local v0, spin, low, high, hit, airborne = launch(batch, i, piece, floorY)
	local from = piece.centre
	local tau = math.clamp(t - batch.t0, 0, restAfter(v0, from.Y, float, low, high, hit, airborne))
	if not airborne then
		return inWater(from, v0, spin, float, low, high, tau)
	end
	local g = C.FALL_GRAVITY
	local fall = math.min(tau, hit)
	local at = Vector3.new(from.X + v0.X * fall, from.Y + v0.Y * fall - 0.5 * g * fall * fall, from.Z + v0.Z * fall)
	if tau < hit then
		return at, spin * fall
	end
	if low >= high then
		-- on the ground: it lies where it landed
		return Vector3.new(at.X, low, at.Z), spin * hit
	end
	-- into the sea: it keeps some of its speed, and carries on as anything in the water
	local landed = Vector3.new(at.X, high, at.Z)
	local v = Vector3.new(v0.X, v0.Y - g * hit, v0.Z) * C.SPLASH_KEEP
	local position, turned = inWater(landed, v, spin, float, low, high, tau - hit)
	return position, spin * hit + turned
end

-- The axis piece i of a batch tumbles about.
function Break.axis(batch: Batch, i: number): Vector3
	local seed = batch.seed
	local z = 2 * CalmSchool.unit(seed, i, 4) - 1
	local angle = 2 * math.pi * CalmSchool.unit(seed, i, 5)
	local r = math.sqrt(math.max(1 - z * z, 0))
	return Vector3.new(r * math.cos(angle), z, r * math.sin(angle))
end

-- Groups a thing's parts into at most `most` pieces, by where they are: the lowest part and then, each time, the
-- part furthest from those picked so far start a piece, and every part joins the nearest start. Returns each part's
-- piece, numbered from 1 in the order the starts were picked, and how many pieces there are. The same parts in the
-- same order always give the same pieces.
function Break.group(centres: { Vector3 }, most: number): ({ number }, number)
	local n = #centres
	local count = math.clamp(math.min(most, C.MAX_PIECES), 1, math.max(n, 1))
	local starts: { number } = {}
	local nearest: { number } = table.create(n, math.huge)
	local first, lowest = 1, math.huge
	for i, centre in centres do
		if centre.Y < lowest then
			first, lowest = i, centre.Y
		end
	end
	local pick = first
	for _ = 1, count do
		table.insert(starts, pick)
		local far, farGap = 0, -1
		for i, centre in centres do
			local gap = math.min(nearest[i], (centre - centres[pick]).Magnitude)
			nearest[i] = gap
			if gap > farGap then
				far, farGap = i, gap
			end
		end
		if farGap <= 1e-4 then
			break -- the rest sit on a start already
		end
		pick = far
	end
	local pieceOf: { number } = table.create(n, 1)
	for i, centre in centres do
		local best, bestGap = 1, math.huge
		for k, start in starts do
			local gap = (centre - centres[start]).Magnitude
			if gap < bestGap then
				best, bestGap = k, gap
			end
		end
		pieceOf[i] = best
	end
	return pieceOf, #starts
end

-- A thing's pieces, from its parts: each part's middle, its reach from its middle (half its box's diagonal), its
-- volume and the piece it belongs to. A piece's middle is its parts' by volume, its ball holds them all, and its
-- share is its volume over the thing's.
function Break.pieces(
	centres: { Vector3 },
	reaches: { number },
	volumes: { number },
	pieceOf: { number },
	count: number
): { Piece }
	local sums: { Vector3 } = table.create(count, Vector3.zero)
	local volume: { number } = table.create(count, 0)
	local total = 0
	for i, centre in centres do
		local p = pieceOf[i]
		local v = math.max(volumes[i], 1e-6)
		sums[p] += centre * v
		volume[p] += v
		total += v
	end
	local pieces: { Piece } = {}
	for p = 1, count do
		local v = math.max(volume[p], 1e-6)
		pieces[p] = { centre = sums[p] / v, radius = 0, size = v ^ (1 / 3), share = v / math.max(total, 1e-6) }
	end
	for i, centre in centres do
		local piece = pieces[pieceOf[i]]
		piece.radius = math.max(piece.radius, (centre - piece.centre).Magnitude + reaches[i])
	end
	return pieces
end

-- How far a box of `size` turned as `cf` reaches from its middle along each of the world's axes.
function Break.extent(cf: CFrame, size: Vector3): Vector3
	local right, up, look = cf.RightVector, cf.UpVector, cf.LookVector
	return Vector3.new(
		math.abs(right.X) * size.X + math.abs(up.X) * size.Y + math.abs(look.X) * size.Z,
		math.abs(right.Y) * size.X + math.abs(up.Y) * size.Y + math.abs(look.Y) * size.Z,
		math.abs(right.Z) * size.X + math.abs(up.Z) * size.Y + math.abs(look.Z) * size.Z
	) / 2
end

-- How many blocks a block of `size` is cut into along each of its axes, to make blocks about `fragment` studs on a
-- side (a side a quarter over that isn't cut, so no sliver is made).
function Break.cells(size: Vector3, fragment: number): (number, number, number)
	return math.max(1, math.ceil(size.X / fragment - 0.25)),
		math.max(1, math.ceil(size.Y / fragment - 0.25)),
		math.max(1, math.ceil(size.Z / fragment - 0.25))
end

-- How a thing's parts are cut (Kind.fragment): for each, how many blocks along each of its axes (Break.cells), at
-- `fragment` studs or, where that comes to more than `most` blocks in all, at the first size a seventh bigger each
-- time that doesn't. A part that can't be cut (`cuttable` false: not a plain block) stays whole and counts as one.
function Break.cutPlan(sizes: { Vector3 }, cuttable: { boolean }, fragment: number, most: number): { Vector3 }
	local f = fragment
	for _ = 1, 60 do
		local plan: { Vector3 } = {}
		local total = 0
		for i, size in sizes do
			local nx, ny, nz = 1, 1, 1
			if cuttable[i] then
				nx, ny, nz = Break.cells(size, f)
			end
			plan[i] = Vector3.new(nx, ny, nz)
			total += nx * ny * nz
		end
		if total <= most then
			return plan
		end
		f *= 8 / 7
	end
	local plan: { Vector3 } = {}
	for i in sizes do
		plan[i] = Vector3.one
	end
	return plan
end

-- Whether two boxes, each its frame and size, come within `gap` studs of each other: each grown by half the gap,
-- with no axis among the fifteen that can part two boxes parting them.
function Break.boxesTouch(a: CFrame, sizeA: Vector3, b: CFrame, sizeB: Vector3, gap: number): boolean
	local ha = sizeA / 2 + Vector3.one * (gap / 2)
	local hb = sizeB / 2 + Vector3.one * (gap / 2)
	local ax, ay, az = a.RightVector, a.UpVector, a.LookVector
	local bx, by, bz = b.RightVector, b.UpVector, b.LookVector
	local d = b.Position - a.Position
	local function apart(axis: Vector3): boolean
		local m = axis.Magnitude
		if m < 1e-6 then
			return false -- two edges side by side: the faces' axes decide
		end
		axis /= m
		local ra = ha.X * math.abs(ax:Dot(axis)) + ha.Y * math.abs(ay:Dot(axis)) + ha.Z * math.abs(az:Dot(axis))
		local rb = hb.X * math.abs(bx:Dot(axis)) + hb.Y * math.abs(by:Dot(axis)) + hb.Z * math.abs(bz:Dot(axis))
		return math.abs(d:Dot(axis)) > ra + rb
	end
	for _, axis in { ax, ay, az, bx, by, bz } do
		if apart(axis) then
			return false
		end
	end
	for _, u in { ax, ay, az } do
		for _, v in { bx, by, bz } do
			if apart(u:Cross(v)) then
				return false
			end
		end
	end
	return true
end

-- Which of a thing's pieces are joined: two with parts (each its frame and size) within `gap` studs of each other.
-- For each piece, the mask of those it's joined to.
function Break.links(
	frames: { CFrame },
	sizes: { Vector3 },
	pieceOf: { number },
	count: number,
	gap: number
): { number }
	local links: { number } = table.create(count, 0)
	for i = 1, #frames do
		for j = i + 1, #frames do
			local p, q = pieceOf[i], pieceOf[j]
			if p ~= q and bit32.extract(links[p], q - 1) == 0 then
				local near = (frames[i].Position - frames[j].Position).Magnitude
					<= (sizes[i].Magnitude + sizes[j].Magnitude) / 2 + gap
				if near and Break.boxesTouch(frames[i], sizes[i], frames[j], sizes[j], gap) then
					links[p] = bit32.replace(links[p], 1, q - 1)
					links[q] = bit32.replace(links[q], 1, p - 1)
				end
			end
		end
	end
	return links
end

-- A wreck's joins: two chunks whose balls, each solid CHUNK_SOLID of the way out, meet.
function Break.wreckLinks(pieces: { Piece }): { number }
	local links: { number } = table.create(#pieces, 0)
	for i = 1, #pieces do
		for j = i + 1, #pieces do
			if
				(pieces[i].centre - pieces[j].centre).Magnitude
				<= C.CHUNK_SOLID * (pieces[i].radius + pieces[j].radius)
			then
				links[i] = bit32.replace(links[i], 1, j - 1)
				links[j] = bit32.replace(links[j], 1, i - 1)
			end
		end
	end
	return links
end

-- A thing's joins as its Model's BreakLinks attribute carries them: each piece's mask in hex, by commas; and back.
function Break.encodeLinks(links: { number }): string
	local words: { string } = table.create(#links, "")
	for i, mask in links do
		words[i] = string.format("%x", mask)
	end
	return table.concat(words, ",")
end

function Break.decodeLinks(text: string, count: number): { number }
	local links: { number } = table.create(count, 0)
	local i = 0
	for word in string.gmatch(text, "[^,]+") do
		i += 1
		if i > count then
			break
		end
		links[i] = tonumber(word, 16) or 0
	end
	return links
end

-- The seed key of a vehicle's wreck: its school and its place in it, which both sides know before the wreck has an
-- id (a thing's seed key is its id). Past any id.
function Break.wreckKey(school: number, index: number): number
	return 100000 + school * 64 + index
end

-- A creature's frame from where its middle is and which way it's heading, as its chunks are placed in (Growth.bodyInReach).
function Break.wreckFrame(position: Vector3, heading: Vector3): CFrame
	local up = Vector3.yAxis - heading * heading.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	return CFrame.lookAt(position, position + heading, up)
end

-- A vehicle's pieces: its build's chunks (SectionData), placed at `frame` and `scale` times as built. A chunk is a
-- piece: its middle, its reach as its ball, its share of the body, and for its solid size the bigger of its reach
-- and the cube root of its share of `mass`, what the vehicle weighs, so a shark can't swallow a chunk longer than
-- it can bite.
function Break.wreckPieces(data: SectionData.Data, frame: CFrame, scale: number, mass: number): { Piece }
	local pieces: { Piece } = {}
	local total = 0
	for _, chunk in data.chunks do
		total += chunk.share
	end
	total = math.max(total, 1e-6)
	for i, chunk in data.chunks do
		if i > C.MAX_PIECES then
			break
		end
		local c = chunk.centre
		local share = chunk.share / total
		local reach = chunk.reach * scale
		pieces[i] = {
			centre = frame:PointToWorldSpace(Vector3.new(c[1], c[2], c[3]) * scale),
			radius = reach,
			size = math.max(reach, (share * mass * scale ^ 3) ^ (1 / 3)),
			share = share,
		}
	end
	return pieces
end

-- The box along the world's axes that holds every piece's ball: its middle and half its size.
function Break.bounds(pieces: { Piece }): (Vector3, Vector3)
	local lowX, lowY, lowZ = math.huge, math.huge, math.huge
	local highX, highY, highZ = -math.huge, -math.huge, -math.huge
	for _, piece in pieces do
		local c, r = piece.centre, piece.radius
		lowX, lowY, lowZ = math.min(lowX, c.X - r), math.min(lowY, c.Y - r), math.min(lowZ, c.Z - r)
		highX, highY, highZ = math.max(highX, c.X + r), math.max(highY, c.Y + r), math.max(highZ, c.Z + r)
	end
	local low, high = Vector3.new(lowX, lowY, lowZ), Vector3.new(highX, highY, highZ)
	return (low + high) / 2, (high - low) / 2
end

-- Where along a move from `from` by `step` a ball `radius` wide first meets a vehicle's chunks, each a ball solid
-- `solid` of the way out, CHUNK_SOLID if not given (taken as a box, a little generous at the corners): the share of
-- the move and the chunk, or nil.
function Break.sweepPieces(
	pieces: { Piece },
	from: Vector3,
	step: Vector3,
	radius: number,
	solid: number?
): (number?, number)
	local best: number? = nil
	local bestPiece = 0
	local share = solid or C.CHUNK_SOLID
	for i, piece in pieces do
		local o = from - piece.centre
		local h = share * piece.radius + radius
		local at = Break.segmentBox(o.X, o.Y, o.Z, step.X, step.Y, step.Z, h, h, h)
		if at and (not best or at < best) then
			best, bestPiece = at, i
		end
	end
	return best, bestPiece
end

-- The piece nearest `point`, by its ball: its place in `pieces`.
function Break.nearest(pieces: { Piece }, point: Vector3): number
	local best, bestGap = 1, math.huge
	for i, piece in pieces do
		local gap = (piece.centre - point).Magnitude - piece.radius
		if gap < bestGap then
			best, bestGap = i, gap
		end
	end
	return best
end

-- The next three say of a vehicle's chunks, placed at `frame` and `scale` times as built, what Break.sweepPieces,
-- Break.nearest and Break.bounds say of the pieces Break.wreckPieces makes of them, to the last bit, without making
-- the pieces: a client looks along its nose at every vehicle near it every frame, and a table a chunk for each was
-- 12 to 30 tables a vehicle a frame. The pieces themselves are made only for the vehicle that's met.

-- Where along a move from `from` by `step` a ball `radius` wide first meets a vehicle's chunks: as Break.sweepPieces.
function Break.sweepChunks(
	data: SectionData.Data,
	frame: CFrame,
	scale: number,
	from: Vector3,
	step: Vector3,
	radius: number,
	solid: number?
): (number?, number)
	local best: number? = nil
	local bestPiece = 0
	local share = solid or C.CHUNK_SOLID
	for i, chunk in data.chunks do
		if i > C.MAX_PIECES then
			break
		end
		local c = chunk.centre
		local o = from - frame:PointToWorldSpace(Vector3.new(c[1], c[2], c[3]) * scale)
		local h = share * (chunk.reach * scale) + radius
		local at = Break.segmentBox(o.X, o.Y, o.Z, step.X, step.Y, step.Z, h, h, h)
		if at and (not best or at < best) then
			best, bestPiece = at, i
		end
	end
	return best, bestPiece
end

-- The chunk nearest `point`, by its ball: as Break.nearest.
function Break.nearestChunk(data: SectionData.Data, frame: CFrame, scale: number, point: Vector3): number
	local best, bestGap = 1, math.huge
	for i, chunk in data.chunks do
		if i > C.MAX_PIECES then
			break
		end
		local c = chunk.centre
		local centre = frame:PointToWorldSpace(Vector3.new(c[1], c[2], c[3]) * scale)
		local gap = (centre - point).Magnitude - chunk.reach * scale
		if gap < bestGap then
			best, bestGap = i, gap
		end
	end
	return best
end

-- The box along the world's axes that holds every chunk's ball: as Break.bounds.
function Break.chunkBounds(data: SectionData.Data, frame: CFrame, scale: number): (Vector3, Vector3)
	local lowX, lowY, lowZ = math.huge, math.huge, math.huge
	local highX, highY, highZ = -math.huge, -math.huge, -math.huge
	for i, chunk in data.chunks do
		if i > C.MAX_PIECES then
			break
		end
		local at = chunk.centre
		local c = frame:PointToWorldSpace(Vector3.new(at[1], at[2], at[3]) * scale)
		local r = chunk.reach * scale
		lowX, lowY, lowZ = math.min(lowX, c.X - r), math.min(lowY, c.Y - r), math.min(lowZ, c.Z - r)
		highX, highY, highZ = math.max(highX, c.X + r), math.max(highY, c.Y + r), math.max(highZ, c.Z + r)
	end
	local low, high = Vector3.new(lowX, lowY, lowZ), Vector3.new(highX, highY, highZ)
	return (low + high) / 2, (high - low) / 2
end

-- A hit's velocity, shortened so its pieces aren't carried through the world. `cast(from, way)` says how far along
-- `way` (a vector: its length is how far to look) the world is from `from`, or nil if it isn't that near; the look
-- starts where the way leaves the thing's own box (`centre`, `half`), since the thing itself is part of the world,
-- and goes as far as the shark's motion can carry a piece. Both sides shorten it alike, from the world as they have it.
function Break.carried(
	point: Vector3,
	velocity: Vector3,
	centre: Vector3,
	half: Vector3,
	cast: (Vector3, Vector3) -> number?
): Vector3
	local speed = velocity.Magnitude
	if speed < 1e-3 then
		return velocity
	end
	local way = velocity / speed
	-- how far the furthest piece is carried: its share of the shark's velocity, dying away at DRAG
	local carry = math.min(speed * C.CARRY * 1.5, C.DEBRIS_MAX) / C.DRAG
	-- out of the thing's own box along the way
	local o = point - centre
	local out = 0
	for _, axis in { "X", "Y", "Z" } do
		local d = (way :: any)[axis] :: number
		if math.abs(d) > 1e-6 then
			local edge = (if d > 0 then (half :: any)[axis] else -(half :: any)[axis]) - (o :: any)[axis]
			local t = edge / d
			if t > 0 then
				out = if out == 0 then t else math.min(out, t)
			end
		end
	end
	local from = point + way * out
	local open = cast(from, way * carry)
	if not open or open >= carry then
		return velocity
	end
	return velocity * math.max(open / carry, 0.05)
end

-- Where the middle of a shark's nose is, for what it runs into: NOSE_AHEAD lengths ahead of its root.
function Break.nose(root: CFrame, length: number): Vector3
	return root.Position + root.LookVector * (C.NOSE_AHEAD * length)
end

-- How far `point` is from a box of half-size `half` round `centre`, its sides along the world's axes; 0 inside it.
function Break.boxGap(point: Vector3, centre: Vector3, half: Vector3): number
	local d = point - centre
	local x = math.max(math.abs(d.X) - half.X, 0)
	local y = math.max(math.abs(d.Y) - half.Y, 0)
	local z = math.max(math.abs(d.Z) - half.Z, 0)
	return math.sqrt(x * x + y * y + z * z)
end

-- Where along a move from (ox, oy, oz) by (dx, dy, dz) a point first comes inside a box of half-size (hx, hy, hz)
-- round the origin: a share of the move, 0 if it starts inside, or nil if it never does. For a ball, grow the box
-- by its radius first (a little generous at the corners).
function Break.segmentBox(
	ox: number,
	oy: number,
	oz: number,
	dx: number,
	dy: number,
	dz: number,
	hx: number,
	hy: number,
	hz: number
): number?
	local enter, leave = 0, 1
	-- x
	if math.abs(dx) < 1e-9 then
		if math.abs(ox) > hx then
			return nil
		end
	else
		local a, b = (-hx - ox) / dx, (hx - ox) / dx
		if a > b then
			a, b = b, a
		end
		enter, leave = math.max(enter, a), math.min(leave, b)
		if enter > leave then
			return nil
		end
	end
	-- y
	if math.abs(dy) < 1e-9 then
		if math.abs(oy) > hy then
			return nil
		end
	else
		local a, b = (-hy - oy) / dy, (hy - oy) / dy
		if a > b then
			a, b = b, a
		end
		enter, leave = math.max(enter, a), math.min(leave, b)
		if enter > leave then
			return nil
		end
	end
	-- z
	if math.abs(dz) < 1e-9 then
		if math.abs(oz) > hz then
			return nil
		end
	else
		local a, b = (-hz - oz) / dz, (hz - oz) / dz
		if a > b then
			a, b = b, a
		end
		enter, leave = math.max(enter, a), math.min(leave, b)
		if enter > leave then
			return nil
		end
	end
	return enter
end

-- A heap of things by when each is next `due`, the soonest first, each knowing its own place in it (`at`), so one can
-- be taken out, or put right once its time has changed, without being looked for. A client keeps its loose pieces at
-- rest in one: each needs looking at four times in its life (three quarters faded, then gone), and until the first of
-- them is due nothing looks at any of them.
export type Due = { due: number, at: number }

local function dueUp(heap: { Due }, k: number)
	local item = heap[k]
	local due = item.due
	while k > 1 do
		local parent = k // 2
		local above = heap[parent]
		if above.due <= due then
			break
		end
		heap[k] = above
		above.at = k
		k = parent
	end
	heap[k] = item
	item.at = k
end

local function dueDown(heap: { Due }, k: number)
	local n = #heap
	local item = heap[k]
	local due = item.due
	while true do
		local child = 2 * k
		if child > n then
			break
		end
		if child < n and heap[child + 1].due < heap[child].due then
			child += 1
		end
		local below = heap[child]
		if below.due >= due then
			break
		end
		heap[k] = below
		below.at = k
		k = child
	end
	heap[k] = item
	item.at = k
end

-- Puts `item` in the heap. The soonest due is then heap[1].
function Break.dueAdd<T>(heap: { T }, item: T)
	local list = (heap :: any) :: { Due }
	local n = #list + 1
	list[n] = (item :: any) :: Due
	dueUp(list, n)
end

-- Takes `item` out of the heap, wherever in it it is; false if it wasn't in it.
function Break.dueTake<T>(heap: { T }, item: T): boolean
	local list = (heap :: any) :: { Due }
	local it = (item :: any) :: Due
	local k = it.at
	if list[k] ~= it then
		return false
	end
	local n = #list
	local last = list[n]
	list[n] = nil
	if k < n then
		list[k] = last
		last.at = k
		dueDown(list, k)
		dueUp(list, last.at)
	end
	return true
end

-- Puts `item` where it belongs again, after its `due` changed.
function Break.dueMoved<T>(heap: { T }, item: T)
	local list = (heap :: any) :: { Due }
	local it = (item :: any) :: Due
	if list[it.at] ~= it then
		return
	end
	dueDown(list, it.at)
	dueUp(list, it.at)
end

return Break
