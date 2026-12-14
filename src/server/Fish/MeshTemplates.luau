--!strict
-- Spec: wiki/systems/rendering.md (Imported models)
-- Trims what Studio's 3D Importer leaves in each imported model that the game never reads: its InitialPoses folder,
-- three CFrameValues a bone for the Animation Editor. Across the sharks, the other species and the parts meshes that's
-- about 12,400 instances of about 16,800 (Test1, 2026-11-09), which every joining client would otherwise be sent and
-- keep, and which every clone a client draws from would copy. Done as the server starts, before any player has the
-- models, and again for anything imported while it runs. tools/trim_imports.py does the same to the place itself in
-- Studio's edit mode, so a saved place doesn't carry them at all.
--
-- And, since 2026-11-21, the Bones and AnimationControllers of the models that are only ever drawn rigid: everything in
-- FishMeshes and HunterMeshes (wiki/systems/fish-simulation.md, Drawing). A pooled fish, a hunter's part and a
-- vehicle's solid body never bend: each client's copy has its Bones taken out as it's made (FishLooks.makePool,
-- HunterLooks), and what does bend is drawn from another folder (a creature swimming on its bones, a bitten one and a
-- wreck from PartMeshes; a shark, a player's or not, from SharkMeshes). So the templates' own, 580 Bones and 27
-- AnimationControllers in Test1, were sent to every client and kept there by each for nothing. Only here, as the server
-- starts: the place's own templates keep their bones (tools/trim_imports.py leaves them), for the day near fish are
-- skinned from them.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MeshTemplates = {}

local FOLDERS = { "SharkMeshes", "FishMeshes", "PartMeshes", "HunterMeshes" }
-- The folders whose models are only drawn rigid: they lose their skeletons too.
local RIGID: { [string]: boolean } = { FishMeshes = true, HunterMeshes = true }

-- Takes the importer's leftovers out of one model, and its skeleton too if it's only drawn `rigid`. Returns how many
-- instances went.
local function trimModel(model: Instance, rigid: boolean): number
	local gone = 0
	local poses = model:FindFirstChild("InitialPoses")
	if poses and poses:IsA("Folder") then
		gone += #poses:GetDescendants() + 1
		poses:Destroy()
	end
	if rigid then
		for _, d in model:GetDescendants() do
			-- (a bone under a bone went with it: what's destroyed has no parent)
			local parent = d.Parent
			if parent and (d:IsA("AnimationController") or (d:IsA("Bone") and not parent:IsA("Bone"))) then
				gone += #d:GetDescendants() + 1
				d:Destroy()
			end
		end
	end
	return gone
end

-- Trims every imported model now, and those that arrive later. Returns how many instances went now.
function MeshTemplates.trim(): number
	local gone = 0
	local function watch(folder: Instance)
		local rigid = RIGID[folder.Name] == true
		for _, model in folder:GetChildren() do
			gone += trimModel(model, rigid)
		end
		folder.ChildAdded:Connect(function(model)
			-- an import lands with its children a moment after it
			task.defer(trimModel, model, rigid)
		end)
	end
	for _, name in FOLDERS do
		local folder = ReplicatedStorage:FindFirstChild(name)
		if folder then
			watch(folder)
		end
	end
	ReplicatedStorage.ChildAdded:Connect(function(child)
		if table.find(FOLDERS, child.Name) then
			watch(child)
		end
	end)
	return gone
end

return MeshTemplates
