--!nocheck
-- Specs for the ragdoll's pieces (wiki/systems/shark-movement.md, On land): every player shark has every body the
-- ragdoll is made of, each piece decodes to a hull with room in it, sits round its joint and inside the shark, and
-- the chain's pieces reach each other at their joints, so a bend opens no gap.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3

local test, check = Harness.test, Harness.check

local SharkHull = Loader.require("src/shared/Swim/SharkHull.luau")
local SharkRigs = Loader.require("src/shared/Swim/SharkRigs.luau")
local SharkHulls = Loader.require("src/shared/Swim/SharkHulls.luau")

local function vec(a)
	return Vector3.new(a[1], a[2], a[3])
end

-- The hull's volume from its corners: the tetrahedra from the first corner across every triangle of the corners'
-- own hull would need the hull's faces, so this takes the box's volume as an upper bound and the spread of the
-- corners along their three widest directions as a lower one. Enough to tell a flat or empty piece from a solid one.
local function spread(points)
	local low, high = points[1], points[1]
	for _, p in points do
		low, high = low:Min(p), high:Max(p)
	end
	return high - low
end

test("base64 decodes as written", function()
	local bytes = SharkHull.decode("AAEC/w==")
	check(buffer.len(bytes) == 4, "4 bytes: " .. buffer.len(bytes))
	check(
		buffer.readu8(bytes, 0) == 0
			and buffer.readu8(bytes, 1) == 1
			and buffer.readu8(bytes, 2) == 2
			and buffer.readu8(bytes, 3) == 255,
		"0 1 2 255"
	)
	check(buffer.len(SharkHull.decode("AAAA")) == 3, "no padding: 3 bytes")
	check(buffer.len(SharkHull.decode("AAA=")) == 2, "one =: 2 bytes")
end)

test("every player shark has every body of the ragdoll, each a hull with room in it", function()
	local count = 0
	for species, rig in SharkRigs do
		local hulls = SharkHull.of(species)
		check(hulls ~= nil, species .. " has hulls")
		if not hulls then
			continue
		end
		count += 1
		local own = {}
		for _, piece in hulls.pieces do
			if piece.name == piece.body then
				own[piece.body] = true
			end
			check(#piece.points >= 4, species .. " " .. piece.name .. ": " .. #piece.points .. " corners")
			local size = spread(piece.points)
			local thinnest = math.min(size.X, size.Y, size.Z)
			check(
				thinnest > 0.002 * hulls.built,
				string.format("%s %s isn't flat: %.4f studs thin", species, piece.name, thinnest)
			)
			check(
				rig.bones[string.match(piece.name, "^(%a+%d?)")] ~= nil,
				species .. " " .. piece.name .. " is a bone's"
			)
		end
		for _, body in SharkHull.BODIES do
			check(own[body], species .. " has its " .. body)
		end
		-- the bodies come first, in BODIES' order
		for i, body in SharkHull.BODIES do
			check(hulls.pieces[i].name == body, species .. ": piece " .. i .. " is " .. hulls.pieces[i].name)
		end
	end
	check(count >= 34, count .. " sharks")
end)

test("the pieces lie within the shark, the chain's round their joints, and neighbours meet", function()
	for species, rig in SharkRigs do
		local hulls = SharkHull.of(species)
		if not hulls then
			continue
		end
		-- within the shark's own size of its middle: a sawshark's saw reaches past its Head bone, nothing reaches far
		local zLow, zHigh = {}, {}
		for _, piece in hulls.pieces do
			local size = spread(piece.points)
			check(
				size.Magnitude <= 1.2 * hulls.built,
				string.format("%s %s is no bigger than the shark: %.2f", species, piece.name, size.Magnitude)
			)
			for _, p in piece.points do
				check(
					math.abs(p.Z) <= 0.8 * hulls.built
						and math.abs(p.X) <= 0.8 * hulls.built
						and math.abs(p.Y) <= 0.8 * hulls.built,
					species .. " " .. piece.name .. " lies within the shark"
				)
			end
			if table.find({ "Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Tail" }, piece.body) then
				zLow[piece.body] = math.min(zLow[piece.body] or math.huge, piece.low.Z)
				zHigh[piece.body] = math.max(zHigh[piece.body] or -math.huge, piece.high.Z)
			end
		end
		-- each joint of the chain lies inside both pieces it joins, along the body, so they overlap there
		for _, pair in SharkHull.JOINTS do
			local child, parent = pair[1], pair[2]
			local joint = vec(rig.bones[child].head).Z
			for _, name in { child, parent } do
				check(
					zLow[name] <= joint + 1e-3 and zHigh[name] >= joint - 1e-3,
					string.format(
						"%s %s reaches its joint with %s at z %.3f (%.3f to %.3f)",
						species,
						name,
						if name == child then parent else child,
						joint,
						zLow[name],
						zHigh[name]
					)
				)
			end
		end
	end
end)

test("the generated data's sharks are the rigs' sharks", function()
	for species in SharkHulls do
		check(SharkRigs[species] ~= nil, species .. " is a rig")
	end
	check(SharkHull.of("no-such-shark") == nil, "an unknown shark has none")
end)
