--!strict
-- Spec: wiki/systems/sections-and-skeletons.md
-- Which chunks of a creature a bite takes. Pure, the server decides with it. A bite wears down the chunk nearest the
-- mouth, with a little chance in which of the near ones it picks, and when a chunk's worn through it comes off and the
-- rest of the bite goes on to the next nearest, so a big bite rips off a few neighbours and a small one only works at
-- one. The chunks come from the build (SectionData, generated from each model's <name>_parts.json); a person's are its
-- limbs and parts of limbs (the same for R6 and R15, AvatarLimbs draws them on each), and a limb's end comes away with
-- the part it hangs from.

local EatConfig = require(script.Parent.EatConfig)
local SectionData = require(script.Parent.SectionData)

local Sections = {}

export type Chunk = SectionData.Chunk
export type Data = SectionData.Data

-- A person: the limbs and parts of limbs a bite can rip off (bits 1 to 12, as AvatarLimbs maps them), and last the head
-- and body, which go down in one swallow.
local HUMANOID: Data = {
	length = 5,
	skull = nil,
	offset = { 0, 0, 0 },
	rings = {},
	chunks = {
		{ bone = "LeftHand", ring = 0, centre = { -1.5, -1.0, 0 }, reach = 0.5, share = 0.03, parent = 2 },
		{ bone = "LeftLowerArm", ring = 0, centre = { -1.5, -0.3, 0 }, reach = 0.7, share = 0.05, parent = 3 },
		{ bone = "LeftUpperArm", ring = 0, centre = { -1.5, 0.5, 0 }, reach = 0.7, share = 0.07, parent = 13 },
		{ bone = "RightHand", ring = 0, centre = { 1.5, -1.0, 0 }, reach = 0.5, share = 0.03, parent = 5 },
		{ bone = "RightLowerArm", ring = 0, centre = { 1.5, -0.3, 0 }, reach = 0.7, share = 0.05, parent = 6 },
		{ bone = "RightUpperArm", ring = 0, centre = { 1.5, 0.5, 0 }, reach = 0.7, share = 0.07, parent = 13 },
		{ bone = "LeftFoot", ring = 0, centre = { -0.5, -2.8, 0 }, reach = 0.5, share = 0.03, parent = 8 },
		{ bone = "LeftLowerLeg", ring = 0, centre = { -0.5, -2.1, 0 }, reach = 0.7, share = 0.05, parent = 9 },
		{ bone = "LeftUpperLeg", ring = 0, centre = { -0.5, -1.3, 0 }, reach = 0.7, share = 0.07, parent = 13 },
		{ bone = "RightFoot", ring = 0, centre = { 0.5, -2.8, 0 }, reach = 0.5, share = 0.03, parent = 11 },
		{ bone = "RightLowerLeg", ring = 0, centre = { 0.5, -2.1, 0 }, reach = 0.7, share = 0.05, parent = 12 },
		{ bone = "RightUpperLeg", ring = 0, centre = { 0.5, -1.3, 0 }, reach = 0.7, share = 0.07, parent = 13 },
		{ bone = "Body", ring = 0, centre = { 0, 0.3, 0 }, reach = 1.6, share = 0.4, head = true, core = true },
	},
}
Sections.HUMANOID = HUMANOID

-- A creature's chunks. A person, or any species with no build yet, is one lump unless it's an avatar.
local LUMP: Data = {
	length = 1,
	skull = nil,
	offset = { 0, 0, 0 },
	rings = {},
	chunks = { { bone = "", ring = 0, centre = { 0, 0, 0 }, reach = 1, share = 1, head = true } },
}

function Sections.of(species: string, avatar: boolean?): Data
	if avatar then
		return HUMANOID
	end
	return SectionData[species] or LUMP
end

-- Every chunk there, as a mask.
function Sections.full(data: Data): number
	local n = #data.chunks
	return if n >= 32 then 0xFFFFFFFF else 2 ^ n - 1
end

function Sections.has(mask: number, i: number): boolean
	return bit32.extract(mask, i - 1) == 1
end

-- The share of the body still on.
function Sections.left(data: Data, mask: number): number
	local total = 0
	for i, chunk in data.chunks do
		if Sections.has(mask, i) then
			total += chunk.share
		end
	end
	return total
end

-- Whether a chunk flagged as the head has gone (a person's never goes before its limbs).
function Sections.headGone(data: Data, mask: number): boolean
	for i, chunk in data.chunks do
		if chunk.head and not chunk.core and not Sections.has(mask, i) then
			return true
		end
	end
	return false
end

local limbOf: (data: Data, mask: number, i: number) -> { number }?

-- The mask without chunk i and whatever hangs from it, and the share of the body that took.
local function remove(data: Data, mask: number, i: number): (number, number)
	local taken = 0
	if Sections.has(mask, i) then
		mask = bit32.replace(mask, 0, i - 1)
		taken += data.chunks[i].share
	end
	for k, chunk in data.chunks do
		if chunk.parent == i and Sections.has(mask, k) then
			local m, t = remove(data, mask, k)
			mask, taken = m, taken + t
		end
	end
	return mask, taken
end

-- The chunks nearest a point in the creature's own frame, by distance from each one's middle less half its reach, a few of
-- the nearest in a random order when `random` is given. Only those a bite can reach: the last chunk of a person waits for its limbs.
local function nearest(data: Data, mask: number, point: Vector3, random: Random?): { number }
	local order: { number } = {}
	local gap: { [number]: number } = {}
	local limbs = false
	for i, chunk in data.chunks do
		if Sections.has(mask, i) and not chunk.core then
			limbs = true
		end
	end
	for i, chunk in data.chunks do
		if Sections.has(mask, i) and (not chunk.core or not limbs) then
			local c = chunk.centre
			gap[i] = (Vector3.new(c[1], c[2], c[3]) - point).Magnitude - 0.5 * chunk.reach
			table.insert(order, i)
		end
	end
	table.sort(order, function(a: number, b: number): boolean
		if gap[a] ~= gap[b] then
			return gap[a] < gap[b]
		end
		return a < b
	end)
	if random and #order >= 2 then
		-- The two or three nearest swap places now and then: bites don't eat along a tidy line.
		local spread = math.min(3, #order)
		local k = random:NextInteger(1, spread)
		order[1], order[k] = order[k], order[1]
	end
	return order
end

-- Whether a creature's chunks make a body: not one with no build yet, which is one lump.
function Sections.shaped(data: Data): boolean
	return #data.chunks > 1
end

-- The radius of a ball round the creature's middle (its own frame's origin, studs as built) that holds everything
-- Sections.gapTo measures to: no point further than that plus a gap is within the gap of its body, whatever's been
-- bitten off. Worked out once a creature.
local bounds: { [Data]: number } = {}
function Sections.bound(data: Data): number
	local known = bounds[data]
	if known then
		return known
	end
	local most = 0
	for _, chunk in data.chunks do
		local c = chunk.centre
		most = math.max(most, math.sqrt(c[1] * c[1] + c[2] * c[2] + c[3] * c[3]) + EatConfig.BODY_REACH * chunk.reach)
	end
	bounds[data] = most
	return most
end

-- How far `point`, in the creature's own frame (studs as built), is from its body: from the nearest chunk still on, its
-- middle less BODY_REACH of its reach (a chunk's reach takes in its farthest corner, so less of that is solid). Below
-- 0 it's inside. Returns the gap and that chunk's middle.
function Sections.gapTo(data: Data, mask: number, point: Vector3): (number, Vector3)
	local best, bestAt = math.huge, Vector3.zero
	for i, chunk in data.chunks do
		if Sections.has(mask, i) then
			local c = chunk.centre
			local at = Vector3.new(c[1], c[2], c[3])
			local gap = (at - point).Magnitude - EatConfig.BODY_REACH * chunk.reach
			if gap < best then
				best, bestAt = gap, at
			end
		end
	end
	return best, bestAt
end

-- The point nearest `point` that's on the body: within reach of the chunk nearest it.
function Sections.onBody(data: Data, mask: number, point: Vector3): Vector3
	local best: Vector3? = nil
	local bestGap = math.huge
	local bestReach = 0
	for i, chunk in data.chunks do
		if Sections.has(mask, i) then
			local c = chunk.centre
			local at = Vector3.new(c[1], c[2], c[3])
			local gap = (at - point).Magnitude - chunk.reach
			if gap < bestGap then
				best, bestGap, bestReach = at, gap, chunk.reach
			end
		end
	end
	if not best or bestGap <= -0.5 * bestReach then
		return point
	end
	local c = best :: Vector3
	local off = point - c
	return c + off.Unit * math.min(off.Magnitude, 0.5 * bestReach)
end

-- The chunks still on of the limb chunk i belongs to (a chunk with a parent or something hanging from it), or nil if it
-- isn't part of one.
function limbOf(data: Data, mask: number, i: number): { number }?
	local top = i
	while true do
		local up = data.chunks[top].parent
		if not up or data.chunks[up].core then
			break
		end
		top = up
	end
	local out: { number } = {}
	local function walk(k: number)
		if Sections.has(mask, k) then
			table.insert(out, k)
		end
		for j, chunk in data.chunks do
			if chunk.parent == k then
				walk(j)
			end
		end
	end
	walk(top)
	if #out <= 1 and not data.chunks[i].parent then
		return nil
	end
	return out
end

-- A bite of `portion` of the whole body at `point` in the creature's frame. `wear` holds how worn each chunk is, as a
-- share of the body, and is updated. Returns the new mask, how many chunks came off, and the share of the body the bite
-- ate. A person's bite goes for the limb nearest and takes the part of it that best fits what's left of the bite: a hand,
-- from the elbow down, or the whole arm. `aChunk`: a chunk comes off however small the bite, as a fight's bites do.
function Sections.take(
	data: Data,
	mask: number,
	wear: { [number]: number },
	point: Vector3,
	portion: number,
	random: Random?,
	aChunk: boolean?
): (number, number, number)
	local eaten = 0
	local off = 0
	local left = portion
	while left > 1e-6 and mask ~= 0 do
		local order = nearest(data, mask, point, random)
		local i = order[1]
		if not i then
			break
		end
		local chunk = data.chunks[i]
		local limb = limbOf(data, mask, i)
		if limb then
			-- A limb: the biggest part of it this bite can take whole, with what hangs from it: a hand, from the elbow down,
			-- or the whole arm. If it can't take even the end of it, it works at the end.
			local best, bestWhole = nil, 0
			local smallest, smallestWhole = limb[1], math.huge
			for _, k in limb do
				local _, whole = remove(data, mask, k)
				if whole <= left + 1e-6 and whole > bestWhole then
					best, bestWhole = k, whole
				end
				if whole < smallestWhole then
					smallest, smallestWhole = k, whole
				end
			end
			if best then
				local m = remove(data, mask, best)
				mask = m
				eaten += bestWhole
				left -= bestWhole
				wear[best] = nil
				off += 1
			else
				local worn = (wear[smallest] or 0) + left
				if worn + 1e-9 >= EatConfig.TEARS_AT * smallestWhole or (aChunk and off == 0) then
					eaten += smallestWhole - (wear[smallest] or 0)
					left = math.max(worn - smallestWhole, 0)
					local m = remove(data, mask, smallest)
					mask = m
					wear[smallest] = nil
					off += 1
				else
					wear[smallest] = worn
					eaten += left
					left = 0
				end
			end
		else
			local worn = (wear[i] or 0) + left
			-- Most of the way through, it tears the rest off with it.
			if worn + 1e-9 >= EatConfig.TEARS_AT * chunk.share or (aChunk and off == 0) then
				left = math.max(worn - chunk.share, 0)
				eaten += chunk.share - (wear[i] or 0)
				wear[i] = nil
				local m = remove(data, mask, i)
				mask = m
				off += 1
			else
				wear[i] = worn
				eaten += left
				left = 0
			end
		end
	end
	return mask, off, eaten
end

-- What's still holding a creature together, by its ring bones: a list with a number per ring, 0 for the rings still on the
-- body and otherwise the piece it falls with (the same number, the same piece). A ring has flesh if a chunk hanging from it
-- is still on; a ring with no chunks of its own lies under its neighbours' and goes by the nearest that has some.
-- Alive, the spine holds what's between two rings with flesh, so a bite out of its middle leaves bare bone; a bare ring past
-- the last of the flesh, at either end, has nothing to hold it and falls, each on its own. Dead, nothing holds: each bare ring
-- falls on its own, each stretch of flesh falls as one piece, and only the biggest stretch stays, as the carcass.
function Sections.pieces(data: Data, mask: number, dead: boolean): { number }
	local n = #data.rings
	local out = table.create(n, 0)
	if n == 0 then
		return out
	end
	local count: { number } = table.create(n, 0)
	local flesh: { number } = table.create(n, 0)
	for i, chunk in data.chunks do
		local k = chunk.ring
		if k >= 1 and k <= n then
			count[k] += 1
			if Sections.has(mask, i) then
				flesh[k] += math.max(chunk.share, 1e-6)
			end
		end
	end
	local held: { boolean } = table.create(n, false)
	for k = 1, n do
		if count[k] > 0 then
			held[k] = flesh[k] > 0
		else
			local before, after = k - 1, k + 1
			while before >= 1 and count[before] == 0 do
				before -= 1
			end
			while after <= n and count[after] == 0 do
				after += 1
			end
			held[k] = (before >= 1 and flesh[before] > 0) or (after <= n and flesh[after] > 0)
		end
	end
	local nextPiece = 0
	if not dead then
		local first, last = n + 1, 0
		for k = 1, n do
			if held[k] then
				first, last = math.min(first, k), k
			end
		end
		for k = 1, n do
			if k < first or k > last then
				nextPiece += 1
				out[k] = nextPiece
			end
		end
		return out
	end
	-- The stretches of flesh; the biggest stays.
	local best, bestFrom, bestTo = 0, 0, -1
	local k = 1
	while k <= n do
		if held[k] then
			local from, total = k, 0
			while k <= n and held[k] do
				total += flesh[k]
				k += 1
			end
			if total > best then
				best, bestFrom, bestTo = total, from, k - 1
			end
		else
			k += 1
		end
	end
	local inStretch = false
	for j = 1, n do
		if j >= bestFrom and j <= bestTo then
			inStretch = false
		elseif held[j] then
			if not inStretch then
				nextPiece += 1
				inStretch = true
			end
			out[j] = nextPiece
		else
			inStretch = false
			nextPiece += 1
			out[j] = nextPiece
		end
	end
	return out
end

-- The chunks left on a dead creature's carcass: only those on the stretch that stayed (Sections.pieces).
function Sections.carcass(data: Data, mask: number): number
	local n = #data.rings
	if n == 0 then
		return mask
	end
	local pieces = Sections.pieces(data, mask, true)
	local out = mask
	for i, chunk in data.chunks do
		local k = chunk.ring
		if k >= 1 and k <= n and pieces[k] ~= 0 then
			out = bit32.replace(out, 0, i - 1)
		end
	end
	return out
end

return Sections
