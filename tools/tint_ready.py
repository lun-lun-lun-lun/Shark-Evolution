"""Makes every mesh template in the open place tintable for FishLooks.tint (wiki/systems/rendering.md, Enemy tints): a
SurfaceAppearance on the mesh's own colour map, tagged with the attribute Tint, on each MeshPart in FishMeshes,
SharkMeshes, PartMeshes and HunterMeshes that has a TextureID and no SurfaceAppearance yet. Nothing is uploaded: the map is
the one the mesh already has. A game script can't give a SurfaceAppearance a map (that needs the Plugin capability), so
this runs in Studio's edit mode, through its MCP server. Player sharks strip these again (SharkLooks), so only enemies are
tinted. Save the place afterwards to keep them; run it again after importing new meshes.

    SE_STUDIO_NAME=Place1 python tools/tint_ready.py          # add them
    SE_STUDIO_NAME=Place1 python tools/tint_ready.py --undo   # take the tagged ones out again
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from studio import Studio  # noqa: E402

CODE = r"""
local RS = game:GetService("ReplicatedStorage")
local UNDO = %s
local made, had, removed = 0, 0, 0
for _, name in { "FishMeshes", "SharkMeshes", "PartMeshes", "HunterMeshes" } do
	local folder = RS:FindFirstChild(name)
	if folder then
		for _, d in folder:GetDescendants() do
			if d:IsA("MeshPart") then
				local look = d:FindFirstChildWhichIsA("SurfaceAppearance")
				if UNDO then
					if look and look:GetAttribute("Tint") then
						look:Destroy()
						removed += 1
					end
				elseif look then
					had += 1
				elseif d.TextureID ~= "" then
					local fresh = Instance.new("SurfaceAppearance")
					fresh.ColorMap = d.TextureID
					fresh.AlphaMode = Enum.AlphaMode.Overlay
					fresh:SetAttribute("Tint", true)
					fresh.Parent = d
					made += 1
				end
			end
		end
	end
end
return string.format("made %%d, %%d had one already, took out %%d", made, had, removed)
"""


def main():
    undo = "--undo" in sys.argv[1:]
    with Studio(os.environ.get("SE_STUDIO_NAME", "SharkEvolution")) as s:
        state = s.state()
        if "Edit" not in state.split("Current Studio Mode:")[-1].splitlines()[0]:
            print("Studio isn't in edit mode:", state)
            sys.exit(1)
        print(s.run(CODE % ("true" if undo else "false"), "Edit"))
        print("Save the place to keep it." if not undo else "")


if __name__ == "__main__":
    main()
