--!strict
-- Spec: wiki/systems/size-tiers.md
-- Every player shark's length as built, snout to tail tip in studs, read off its rig (SharkRigs), its volume (its
-- weight in water), and the sharks in order of length, smallest first.

local SharkRigs = require(script.Parent.SharkRigs)

local SharkSizes = {}

local lengths: { [string]: number } = {}
local order: { string } = {}
for name, rig in SharkRigs do
	local bones = rig.bones
	local tip = bones.Tail.tail[3]
	for _, tipBone in { "TailUpper", "TailLower", "TailWhip" } do
		local bone = bones[tipBone]
		if bone then
			tip = math.min(tip, bone.tail[3])
		end
	end
	lengths[name] = bones.Head.tail[3] - tip
	table.insert(order, name)
end
table.sort(order, function(a, b)
	return lengths[a] < lengths[b]
end)

SharkSizes.order = order

-- The shark's length as built, or nil if there's no shark by that name.
function SharkSizes.length(name: string): number?
	return lengths[name]
end

-- The body's volume in studs³ at `length` (as built if nil), without its fins: its weight in water, for splashes.
-- Nil if there's no shark by that name.
function SharkSizes.volume(name: string, length: number?): number?
	local rig = SharkRigs[name]
	local built = lengths[name]
	if not rig or not rig.volume or not built then
		return nil
	end
	return rig.volume * ((length or built) / built) ^ 3
end

-- Its body's box as shares of its length (width, height, 1), from its rig's bones, or nil if there's no shark by that name.
-- Within 5% of the imported meshes' half-diagonals, all but the goldfish within 3% (Place1, 2026-11-06).
function SharkSizes.proportions(name: string): Vector3?
	local rig = SharkRigs[name]
	local built = lengths[name]
	if not rig or not built then
		return nil
	end
	local minX: number, maxX: number = math.huge, -math.huge
	local minY: number, maxY: number = math.huge, -math.huge
	for _, bone in rig.bones do
		for _, p in { bone.head, bone.tail } do
			local x: number, y: number = p[1], p[2]
			minX, maxX = math.min(minX, x), math.max(maxX, x)
			minY, maxY = math.min(minY, y), math.max(maxY, y)
		end
	end
	return Vector3.new((maxX - minX) / built, (maxY - minY) / built, 1)
end

-- Its size tier (S to XXL, or ??? for the goldfish), from its rig.
function SharkSizes.tier(name: string): string?
	local rig = SharkRigs[name]
	return if rig then rig.tier else nil
end

return SharkSizes
