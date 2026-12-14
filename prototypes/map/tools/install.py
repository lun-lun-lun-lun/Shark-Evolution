"""Copies the prototype's scripts into the open Studio place, matching default.project.json, for
when Studio's Rojo plugin is connected to another project (the files on disk stay the source of
truth; `rojo serve` in this folder and Connect does the same job). Also turns off the water
bake-off's own scripts, which would run their camera route over the map.

    python tools/install.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BAKEOFF = os.path.join(os.path.dirname(ROOT), "water-bakeoff")
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

SHARED_WATER = ["OceanConfig", "OceanField", "Rogue", "Swell", "WaterConfig"]
CLIENT_WATER = ["Droplets", "Flipbook", "Flow", "Foam", "FxTextures", "OceanTiles", "Ripples", "Splashes", "Surface",
                "UnderwaterFx", "Whitecaps"]

# (parent path, name, class, source file relative to this prototype, or None for a folder)
TREE = [
    ("ReplicatedStorage.Shared", "Water", "Folder", None),
] + [
    ("ReplicatedStorage.Shared.Water", n, "ModuleScript", "../water-bakeoff/src/shared/Water/%s.luau" % n)
    for n in SHARED_WATER
] + [
    ("ReplicatedStorage.Shared", "Map", "Folder", None),
    ("ReplicatedStorage.Shared.Map", "MapData", "ModuleScript", "src/shared/Map/MapData.luau"),
    ("ReplicatedStorage.Shared.Map", "MapLooks", "ModuleScript", "src/shared/Map/MapLooks.luau"),
    ("ReplicatedStorage.Shared.Map", "MapTextures", "ModuleScript", "src/shared/Map/MapTextures.luau"),
    ("ServerScriptService", "MapServer", "Script", "src/server/init.server.luau"),
    ("StarterPlayer.StarterPlayerScripts", "MapClient", "LocalScript", "src/client/init.client.luau"),
    ("StarterPlayer.StarterPlayerScripts.MapClient", "Explore", "ModuleScript", "src/client/Explore.luau"),
    ("StarterPlayer.StarterPlayerScripts.MapClient", "TimeOfDay", "ModuleScript", "src/client/TimeOfDay.luau"),
    ("StarterPlayer.StarterPlayerScripts.MapClient", "Water", "Folder", None),
] + [
    ("StarterPlayer.StarterPlayerScripts.MapClient.Water", n, "ModuleScript", "../water-bakeoff/src/client/Water/%s.luau" % n)
    for n in CLIENT_WATER
] + [
    ("StarterPlayer.StarterPlayerScripts.MapClient.Water", "Look", "ModuleScript", "src/client-water/Look.luau"),
]


def long_string(src: str) -> str:
    level = 1
    while ("]" + "=" * level + "]") in src:
        level += 1
    eq = "=" * level
    return "[" + eq + "[\n" + src + "]" + eq + "]"


FIND = "\n".join([
    "local function find(path)",
    "\tlocal node = game",
    '\tfor part in string.gmatch(path, "[^%.]+") do',
    "\t\tnode = if node == game then game:GetService(part) else node:FindFirstChild(part)",
    "\t\tif not node then return nil end",
    "\tend",
    "\treturn node",
    "end",
])


def check(rows: list[tuple]):
    """Stops before anything changes if a place lacks a script from `rows` (parent, name, class, ...) and Studio won't let
    this connection add it. Studio's MCP has refused to parent new scripts since its 2026-11-04 update (folders and setting
    Source are still fine). Updating the scripts a place has without the new ones they need would leave it hanging on a
    WaitForChild, so it's all or nothing; the new scripts have to come in through Rojo first."""
    code = "\n".join([
        FIND,
        "local missing = {}",
        "for _, w in { %s } do" % ", ".join("{%r, %r, %r}" % row[:3] for row in rows),
        '\tlocal inst = find(w[1] .. "." .. w[2])',
        '\tif w[3] ~= "Folder" and (not inst or inst.ClassName ~= w[3]) then',
        '\t\ttable.insert(missing, w[1] .. "." .. w[2])',
        "\tend",
        "end",
        'if #missing == 0 then return "ok" end',
        'local probe = Instance.new("ModuleScript")',
        'local ok, err = pcall(function() probe.Parent = game:GetService("ReplicatedStorage") end)',
        "probe:Destroy()",
        'if ok then return "ok" end',
        'return "BLOCKED: " .. table.concat(missing, ", ") .. ": " .. tostring(err)',
    ])
    with Studio() as s:
        answer = s.run(code)
    if "BLOCKED" in answer:
        raise SystemExit("Nothing changed: the place needs new scripts and Studio won't let this connection add them "
                         "(add them with Rojo, then run this again). " + answer)


def main():
    check(TREE)
    lines = [
        "local function resolve(path)",
        "\tlocal node = game",
        '\tfor part in string.gmatch(path, "[^%.]+") do',
        "\t\tnode = if node == game then game:GetService(part) else node:WaitForChild(part)",
        "\tend",
        "\treturn node",
        "end",
        "local made = {}",
        "local function put(parentPath, name, class, source)",
        "\tlocal parent = resolve(parentPath)",
        "\tlocal existing = parent:FindFirstChild(name)",
        "\tif existing and existing.ClassName ~= class then existing:Destroy() existing = nil end",
        "\tlocal inst = existing or Instance.new(class)",
        "\tinst.Name = name",
        "\tif source then inst.Source = source end",
        "\tinst.Parent = parent",
        "\ttable.insert(made, parentPath .. '.' .. name)",
        "end",
    ]
    for parent, name, cls, src in TREE:
        source = "nil"
        if src:
            with open(os.path.normpath(os.path.join(ROOT, src)), encoding="utf-8") as f:
                source = long_string(f.read())
        lines.append("put(%r, %r, %r, %s)" % (parent, name, cls, source))
    lines += [
        "-- The bake-off's scripts would run their camera route and scenery over the map.",
        "local off = {}",
        'for _, path in { "ServerScriptService.Server", "StarterPlayer.StarterPlayerScripts.Client" } do',
        "\tlocal ok, s = pcall(resolve, path)",
        "\tif ok and s and s:IsA('BaseScript') then s.Enabled = false table.insert(off, path) end",
        "end",
        'game:GetService("Players").CharacterAutoLoads = true',
        'return "installed " .. #made .. " · turned off " .. table.concat(off, ", ")',
    ]
    code = "\n".join(lines)
    with Studio() as s:
        print(s.run(code))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
