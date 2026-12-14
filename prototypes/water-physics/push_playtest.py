"""Puts the water code from prototypes/water-bakeoff (and the map's client) into a copy of the game on the map that's
open in Studio, without the Rojo plugin, for the rogue-wave and droplet tests (see README.md). Edit mode only; it
doesn't save or publish anything.

    SE_STUDIO_NAME="Shark Playtest" python push_playtest.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import studio as S  # noqa: E402

BAKEOFF = os.path.join(ROOT, "prototypes", "water-bakeoff", "src")
MAP = os.path.join(ROOT, "prototypes", "map", "src")

# (file, parent path in the place, name, class)
SCRIPTS = [
    (os.path.join(BAKEOFF, "shared", "Water", "WaterConfig.luau"), "ReplicatedStorage.Shared.Water", "WaterConfig", "ModuleScript"),
    (os.path.join(BAKEOFF, "shared", "Water", "Rogue.luau"), "ReplicatedStorage.Shared.Water", "Rogue", "ModuleScript"),
    (os.path.join(BAKEOFF, "shared", "Water", "Swell.luau"), "ReplicatedStorage.Shared.Water", "Swell", "ModuleScript"),
    (os.path.join(BAKEOFF, "client", "Water", "Surface.luau"), "StarterPlayer.StarterPlayerScripts.MapClient.Water", "Surface", "ModuleScript"),
    (os.path.join(BAKEOFF, "client", "Water", "Droplets.luau"), "StarterPlayer.StarterPlayerScripts.MapClient.Water", "Droplets", "ModuleScript"),
    (os.path.join(BAKEOFF, "client", "Water", "Flow.luau"), "StarterPlayer.StarterPlayerScripts.MapClient.Water", "Flow", "ModuleScript"),
    (os.path.join(BAKEOFF, "client", "Water", "Splashes.luau"), "StarterPlayer.StarterPlayerScripts.MapClient.Water", "Splashes", "ModuleScript"),
    (os.path.join(MAP, "client", "init.client.luau"), "StarterPlayer.StarterPlayerScripts", "MapClient", "LocalScript"),
]

PUT = """
local parent = game
for part in string.gmatch(%s, "[^%%.]+") do
	parent = parent:FindFirstChild(part) or parent:WaitForChild(part, 5)
end
local script = parent:FindFirstChild(%s)
if not script then
	script = Instance.new(%s)
	script.Name = %s
	script.Parent = parent
end
script.Source = [=====[%s]=====]
return script:GetFullName() .. " " .. #script.Source
"""


def main() -> None:
    with S.Studio() as s:
        for file, parent, name, cls in SCRIPTS:
            source = open(file, encoding="utf-8").read()
            assert "]=====]" not in source
            q = lambda v: '"' + v + '"'  # noqa: E731
            print(s.run(PUT % (q(parent), q(name), q(cls), q(name), source), "Edit").strip())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
