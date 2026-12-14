--!strict
-- Spec: wiki/systems/map.md (Building the map)
-- Routes each prop record to its constructor: small props (Props), the town and the drowned
-- district (Town), and the one-off landmarks (Landmarks). Each kind gets a folder under its group.

local Kit = need("Kit")
local Props = need("Props")
local Town = need("Town")
local Landmarks = need("Landmarks")

local Build = {}

local GROUPS = {
	{ "Props", Props.make },
	{ "Town", Town.make },
	{ "Landmarks", Landmarks.make },
}

function Build.props(map: Instance, records: { { [string]: any } }, seed: number): (number, { string })
	local rng = Random.new(seed)
	local made = 0
	local unknown: { [string]: boolean } = {}
	for _, rec in records do
		local done = false
		for _, group in GROUPS do
			local f = group[2][rec.k]
			if f then
				local folder = Kit.folder(Kit.folder(map, group[1]), rec.k)
				local r = if rec.seed then Random.new(rec.seed) else rng
				-- Each part made for this record is tagged with the record's number within its kind (`Prop`), so
				-- the game can tell one prop's parts from the next whatever order a place hands them over in
				-- (src/server/Break/BreakPrefab.luau). tools/tag_props.py tags a map built before this.
				local had: { [Instance]: boolean } = {}
				for _, child in folder:GetChildren() do
					had[child] = true
				end
				f(folder, rec, r)
				local number = ((folder:GetAttribute("PropCount") :: number?) or 0) + 1
				folder:SetAttribute("PropCount", number)
				for _, child in folder:GetChildren() do
					if not had[child] and child:IsA("BasePart") then
						child:SetAttribute("Prop", number)
					end
				end
				made += 1
				done = true
				break
			end
		end
		if not done then
			unknown[rec.k] = true
		end
		Kit.breathe(120)
	end
	local missing = {}
	for k in unknown do
		table.insert(missing, k)
	end
	table.sort(missing)
	return made, missing
end

return Build
