--!strict
-- Studio only. Moves models made by Studio's 3D Importer out of Workspace into the folders the looks draw from: a
-- player shark (with bones, named for its species as its FBX is) into ReplicatedStorage.SharkMeshes, and a fish (its
-- `_rigid` export, named for its species with or without the suffix, or a species' puffed pose: its puff's `model`)
-- into ReplicatedStorage.FishMeshes, a hunter
-- that isn't a fish (a mini-sub, an attack sub) into ReplicatedStorage.HunterMeshes, and any model's sections and
-- skeleton (its `_parts` export) into ReplicatedStorage.PartMeshes. A newer import replaces an older one. The server runs it as it starts, so a fresh import shows on the next Play; tools can
-- run it in edit mode to keep the result. Returns what it moved.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FishConfig = require(Shared.Fish.FishConfig)
local HunterConfig = require(Shared.Hunters.HunterConfig)
local SharkRigs = require(Shared.Swim.SharkRigs)

local DevImports = {}

-- The meshes of species' puffed poses (FishConfig: a puff's `model`), which go with the fish.
local puffed: { [string]: boolean } = {}
for _, species in FishConfig.SPECIES do
	local puff = species.puff
	if puff and puff.model then
		puffed[puff.model] = true
	end
end

local function folder(name: string): Instance
	local found = ReplicatedStorage:FindFirstChild(name)
	if found then
		return found
	end
	local made = Instance.new("Folder")
	made.Name = name
	made.Parent = ReplicatedStorage
	return made
end

function DevImports.adopt(): { string }
	local moved = {}
	for _, child in workspace:GetChildren() do
		if not (child:IsA("Model") or child:IsA("BasePart")) then
			continue
		end
		local parts, isParts = string.gsub(child.Name, "_parts$", "")
		local name = if isParts > 0 then parts else string.gsub(child.Name, "_rigid$", "")
		local into = if isParts > 0
			then "PartMeshes"
			elseif SharkRigs[name] and child:FindFirstChildWhichIsA("Bone", true) then "SharkMeshes"
			elseif FishConfig.SPECIES[name] or puffed[name] then "FishMeshes"
			elseif HunterConfig.KINDS[name] then "HunterMeshes"
			else nil
		if into then
			local destination = folder(into)
			local old = destination:FindFirstChild(name)
			if old then
				old:Destroy()
			end
			child.Name = name
			child.Parent = destination
			table.insert(moved, into .. "." .. name)
		end
	end
	return moved
end

return DevImports
