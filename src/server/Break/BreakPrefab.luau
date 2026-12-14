--!strict
-- Spec: wiki/systems/destruction.md (Prefabricating)
-- Makes the world's things ready to break, as the server starts. A thing is a Model with a `Break` attribute naming
-- its kind (BreakConfig.KINDS), holding the parts it's built from. The dev world builds its own that way. The map
-- prototype's builder doesn't: it leaves every prop's parts loose in one folder per kind (Map.Props.palm holds
-- every palm's parts). So this gathers them into one Model per prop.
--
-- A part says which prop it's of with a `Prop` number attribute, counting within its kind: the builder sets it as it
-- builds, and prototypes/map/tools/tag_props.py sets it on a map built before that. Parts with the same number make
-- one prop, whatever order the folder hands them over in. Once it's read the tag is taken off the part, on the running
-- server only (the place keeps its tags): nothing reads it again, and it's one attribute fewer on every prop part for
-- every client to be sent and to hold.
--
-- A part with no `Prop` is told by the order of the folder's children, as all were until 2026-11-12: each prop's
-- parts one after another in the order it was built, cut by count where a kind is always built from the same number
-- of parts, and otherwise a part within the kind's `link` of its prop's first part, across the ground, belongs to
-- that prop. That order is the build's only in a place opened from a file. A place opened from Roblox with Team
-- Create on handed the parts over in another order (Test1, 2026-11-12), and every prop came out as parts of several,
-- so a map that's played from Roblox needs its tags.
--
-- What's already a Model is left as it is, so a map built with its props as Models needs nothing from here.
--
-- A kind built from a few big blocks (its `fragment`: the rocks, the beach hut) has them cut into smaller blocks
-- before it's registered (BreakPrefab.cut), so it breaks into pieces instead of whole slabs (2026-11-13).

local Shared = game:GetService("ReplicatedStorage").Shared
local Break = require(Shared.Break.Break)
local BreakConfig = require(Shared.Break.BreakConfig)

local BreakPrefab = {}

-- The same parts always go into a Model in the same order, so its pieces come out the same every time.
local function before(a: BasePart, b: BasePart): boolean
	local p, q = a.Position, b.Position
	if p.X ~= q.X then
		return p.X < q.X
	elseif p.Z ~= q.Z then
		return p.Z < q.Z
	elseif p.Y ~= q.Y then
		return p.Y < q.Y
	end
	return a.Size.Magnitude < b.Size.Magnitude
end

-- Gathers the loose parts under world.Props into Models, one per prop. Returns how many it made, and how many of
-- those it had to tell by the order of their folder's children because their parts carry no `Prop`.
function BreakPrefab.adopt(world: Instance): (number, number)
	local props = world:FindFirstChild("Props")
	if not props then
		return 0, 0
	end
	local made, byOrder = 0, 0
	-- (the builder tags the town's and the landmarks' parts as well, and nothing reads those)
	for _, name in { "Town", "Landmarks" } do
		local other = world:FindFirstChild(name)
		if other then
			for _, d in other:GetDescendants() do
				if d:IsA("BasePart") and d:GetAttribute("Prop") ~= nil then
					d:SetAttribute("Prop", nil)
				end
			end
		end
	end
	for _, folder in props:GetChildren() do
		local def = BreakConfig.KINDS[folder.Name]
		if not folder:IsA("Folder") then
			continue
		end
		if not def then
			-- A kind that doesn't break (kelp, a lamp, a bench on the bay): nothing reads its parts' tags, so no
			-- client is sent them either.
			for _, child in folder:GetChildren() do
				if child:IsA("BasePart") and child:GetAttribute("Prop") ~= nil then
					child:SetAttribute("Prop", nil)
				end
			end
			continue
		end
		local function close(group: { BasePart })
			if #group == 0 then
				return
			end
			local model = Instance.new("Model")
			model.Name = folder.Name
			model:SetAttribute("Break", folder.Name)
			for _, part in group do
				part.Parent = model
			end
			model.Parent = folder
			made += 1
		end

		local tagged: { [number]: { BasePart } } = {}
		local numbers: { number } = {}
		local untagged: { BasePart } = {}
		for _, child in folder:GetChildren() do
			if not child:IsA("BasePart") then
				continue
			end
			local prop = child:GetAttribute("Prop")
			if type(prop) == "number" then
				local group = tagged[prop]
				if not group then
					group = {}
					tagged[prop] = group
					table.insert(numbers, prop)
				end
				table.insert(group, child)
				-- Read, it has done all it's for: its Model says which prop it's of from here on. Left on, every
				-- client was sent it and kept it on every prop part of the map, and every block a part is cut into
				-- copied it (BreakPrefab.cut).
				child:SetAttribute("Prop", nil)
			else
				table.insert(untagged, child)
			end
		end

		table.sort(numbers)
		for _, prop in numbers do
			local group = tagged[prop]
			table.sort(group, before)
			close(group)
		end

		local group: { BasePart } = {}
		local first = Vector3.zero
		for _, child in untagged do
			local at = child.Position
			if #group > 0 then
				local across = Vector3.new(at.X - first.X, 0, at.Z - first.Z).Magnitude
				local full = if def.parts then #group >= def.parts else across > (def.link or math.huge)
				if full then
					close(group)
					byOrder += 1
					group = {}
				end
			end
			if #group == 0 then
				first = at
			end
			table.insert(group, child)
		end
		if #group > 0 then
			close(group)
			byOrder += 1
		end
	end
	return made, byOrder
end

-- Cuts a thing's big blocks into blocks about `fragment` studs on a side (Break.cutPlan, at most FRAGMENT_MOST in
-- all), before it's registered: each a copy of its block (colour, material, collisions and attributes) filling a
-- share of the block's box, so the thing looks as it did. Only plain blocks with nothing in them are cut. Returns
-- the thing's parts, cut, in the order a Model's parts are sorted (`before`), and how many it had before.
function BreakPrefab.cut(model: Model, fragment: number): ({ BasePart }, number)
	local parts: { BasePart } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(parts, d)
		end
	end
	table.sort(parts, before)
	local sizes: { Vector3 } = {}
	local cuttable: { boolean } = {}
	for i, part in parts do
		sizes[i] = part.Size
		cuttable[i] = part.ClassName == "Part"
			and (part :: Part).Shape == Enum.PartType.Block
			and #part:GetChildren() == 0
	end
	local plan = Break.cutPlan(sizes, cuttable, fragment, BreakConfig.FRAGMENT_MOST)
	local out: { BasePart } = {}
	for i, part in parts do
		local n = plan[i]
		if n.X * n.Y * n.Z <= 1 then
			table.insert(out, part)
			continue
		end
		local size = part.Size
		local cell = Vector3.new(size.X / n.X, size.Y / n.Y, size.Z / n.Z)
		local frame = part.CFrame
		for ix = 0, n.X - 1 do
			for iy = 0, n.Y - 1 do
				for iz = 0, n.Z - 1 do
					local block = part:Clone()
					block.Size = cell
					block.CFrame = frame
						* CFrame.new(
							(ix + 0.5) * cell.X - size.X / 2,
							(iy + 0.5) * cell.Y - size.Y / 2,
							(iz + 0.5) * cell.Z - size.Z / 2
						)
					block.Parent = part.Parent
					table.insert(out, block)
				end
			end
		end
		part:Destroy()
	end
	return out, #parts
end

return BreakPrefab
