"""Takes what Studio's 3D Importer leaves in each imported model, and the game never reads, out of the open place: the
InitialPoses folder of every model in ReplicatedStorage's SharkMeshes, FishMeshes, PartMeshes and HunterMeshes (three
CFrameValues a bone, for the Animation Editor), and of the sea's own imported templates in ServerStorage (WaterPatch,
WaterPatch192 and WaterTile, where the place has them: 1,314 instances between the three in Test1's saved copy). The
server trims the models' as it starts anyway (src/server/Fish/MeshTemplates.luau), so no client is sent them; this
takes them out of the place itself, which makes the saved place smaller and saves the server holding and deleting them
every time it starts. Edit mode only; nothing is uploaded. Run it after importing models, then save the place.

    SE_STUDIO_NAME=Test1 python tools/trim_imports.py          trim, and say how many instances went
    SE_STUDIO_NAME=Test1 python tools/trim_imports.py --dry    only count them

It leaves every Bone where it is. The server takes the Bones out of FishMeshes and HunterMeshes as it starts, whose
models are only ever drawn rigid, but the place keeps them: they're the only copy of those skeletons in Roblox.

It can't be undone from here (Studio's own undo covers it until the place is closed): importing a model again brings
its folder back.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

CODE = """
local dry = %s
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local lines = {}
local total = 0
-- One model's InitialPoses folder: how many instances it is (0 without one), taken out unless this is a dry run.
local function poses(model)
	local folder = model:FindFirstChild("InitialPoses")
	if not folder or not folder:IsA("Folder") then
		return 0
	end
	local n = #folder:GetDescendants() + 1
	if not dry then
		folder:Destroy()
	end
	return n
end
for _, name in { "SharkMeshes", "FishMeshes", "PartMeshes", "HunterMeshes" } do
	local folder = RS:FindFirstChild(name)
	if folder then
		local models, gone = 0, 0
		for _, model in folder:GetChildren() do
			local n = poses(model)
			if n > 0 then
				models += 1
				gone += n
			end
		end
		local bones = 0
		for _, d in folder:GetDescendants() do
			if d:IsA("Bone") then
				bones += 1
			end
		end
		total += gone
		table.insert(lines, string.format("%%s: %%d models, %%d instances %%s, %%d left (%%d of them Bones, kept)", name,
			models, gone, if dry then "to go" else "gone", #folder:GetDescendants() - (if dry then gone else 0), bones))
	end
end
-- The sea's imported templates (the swell patch at two sizes and the tile): the map's server clones them as it starts.
for _, name in { "WaterPatch", "WaterPatch192", "WaterTile" } do
	local model = SS:FindFirstChild(name)
	if model then
		local gone = poses(model)
		total += gone
		table.insert(lines, string.format("ServerStorage.%%s: %%d instances %%s, %%d left", name, gone,
			if dry then "to go" else "gone", #model:GetDescendants() - (if dry then gone else 0)))
	end
end
table.insert(lines, string.format("%%d instances %%s in all", total, if dry then "would go" else "gone"))
return table.concat(lines, "\\n")
"""


def main(argv: list[str]):
    dry = "--dry" in argv
    with Studio() as s:
        print(s.run(CODE % ("true" if dry else "false"), "Edit"))
    if not dry:
        print("Save the place to keep it.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
