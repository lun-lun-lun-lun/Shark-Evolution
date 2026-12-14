"""Copies the scripts under src/ into the place open in Studio, by the paths in Rojo's sourcemap, for
when the Rojo plugin isn't connected. Edit mode only: stop play first. New scripts and folders are
created; nothing is deleted.

    python tools/sync.py          rebuilds sourcemap.json first
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

SYNC = """
local items = %s
local count = 0
for _, item in items do
	local node = game:GetService(item.path[1])
	for i = 2, #item.path do
		local child = node:FindFirstChild(item.path[i])
		if not child then
			child = Instance.new(item.classes[i])
			child.Name = item.path[i]
			child.Parent = node
		end
		node = child
	end
	if item.source then
		node.Source = item.source
		count += 1
	end
end
return "synced " .. count .. " scripts"
"""


def long_string(text: str) -> str:
    level = 0
    while ("]" + "=" * level + "]") in text:
        level += 1
    eq = "=" * level
    return "[" + eq + "[" + "\n" + text + "]" + eq + "]"


def walk(node: dict, path: list[str], classes: list[str], out: list[str]):
    path = path + [node["name"]]
    classes = classes + [node["className"]]
    files = [f for f in node.get("filePaths", []) if f.endswith(".luau")]
    if len(path) > 1:
        fields = ["path = {%s}" % ", ".join(json.dumps(p) for p in path[1:]),
                  "classes = {%s}" % ", ".join(json.dumps(c) for c in classes[1:])]
        if files:
            with open(os.path.join(ROOT, files[0]), encoding="utf-8") as f:
                fields.append("source = " + long_string(f.read()))
        out.append("{" + ", ".join(fields) + "}")
    for child in node.get("children", []):
        walk(child, path, classes, out)


def main():
    rojo = os.path.expanduser("~/.rokit/bin/rojo")
    subprocess.run([rojo, "sourcemap", "default.project.json", "-o", "sourcemap.json"], cwd=ROOT, check=True)
    with open(os.path.join(ROOT, "sourcemap.json"), encoding="utf-8") as f:
        tree = json.load(f)
    items: list[str] = []
    walk(tree, [], [], items)
    with Studio() as s:
        # Not into a place with the map installed: this project owns all of ReplicatedStorage.Shared, and the game's
        # small Water modules written over the map's own leave the map's client unable to load (2026-11-11).
        mapped = s.run('local shared = game:GetService("ReplicatedStorage"):FindFirstChild("Shared")\n'
                       'return tostring((shared and shared:FindFirstChild("Map") ~= nil) or workspace:FindFirstChild("Map") ~= nil)',
                       "Edit")
        if mapped.strip().endswith("true"):
            sys.exit("This place has the map installed: tools/sync.py would write the game's Water modules over the "
                     "map's own. Use prototypes/map/tools/game_scripts.py, or rebuild the local copy with "
                     "lune run tools/place_local.luau.")
        print(s.run(SYNC % ("{\n" + ",\n".join(items) + "\n}"), "Edit"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
