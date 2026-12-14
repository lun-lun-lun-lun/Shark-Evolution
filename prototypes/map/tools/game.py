"""Puts the game's own sharks and fish on the map in the open Studio place, or goes back to the explorer.

    python tools/game.py          the game: installs the map's scripts (install.py) and the game's (../../src),
                                  updating the ones the place has, and turns Workspace's SharkGame attribute on
                                  (models imported into Workspace move to where the game draws them from on Play)
    python tools/game.py off      back to the explorer: SharkGame off (the game's scripts stay, idle)

With SharkGame on, Play starts you as the game's shark in the lagoon: the game's movement, camera and swimming
body, its sharks drawn with their imported meshes (or stand-ins), calm schools of fish, and the map's water,
looks and time of day. The map's explorer keeps G (next place) and T (time of day); N and B change shark.

The game's scripts go in as SharkServer and SharkClient, so they don't meet the water bake-off's old Server and
Client (install.py turns those off by name). Two parts of the game stay out: its Shared.Water, because the map's
copy from the bake-off has the same swell and more besides, and its PlayerModule stubs, because the explorer's
avatar needs Roblox's own. The game turns Roblox's controls off itself.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GAME = os.path.normpath(os.path.join(ROOT, "..", "..", "src"))
sys.path.insert(0, HERE)

import install  # noqa: E402
from studio import Studio  # noqa: E402

# (folder under ../../src, parent path in the place, instance name)
MOUNTS = [
    ("shared/Movement", "ReplicatedStorage.Shared", "Movement"),
    ("shared/Swim", "ReplicatedStorage.Shared", "Swim"),
    ("shared/Fish", "ReplicatedStorage.Shared", "Fish"),
    ("shared/Eating", "ReplicatedStorage.Shared", "Eating"),
    ("shared/Hunters", "ReplicatedStorage.Shared", "Hunters"),
    ("shared/People", "ReplicatedStorage.Shared", "People"),
    ("shared/Ride", "ReplicatedStorage.Shared", "Ride"),
    ("shared/Ui", "ReplicatedStorage.Shared", "Ui"),
    ("shared/Sfx", "ReplicatedStorage.Shared", "Sfx"),
    ("shared/Music", "ReplicatedStorage.Shared", "Music"),
    ("shared/Perf", "ReplicatedStorage.Shared", "Perf"),
    ("shared/Break", "ReplicatedStorage.Shared", "Break"),
    ("shared/Dev", "ReplicatedStorage.Shared", "Dev"),
    ("server", "ServerScriptService", "SharkServer"),
    ("client", "StarterPlayer.StarterPlayerScripts", "SharkClient"),
]
INITS = [("init.server.luau", "Script"), ("init.client.luau", "LocalScript"), ("init.luau", "ModuleScript")]


def read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def node(path: str, name: str) -> tuple:
    """(name, class, source or None, children) for a file or folder, by Rojo's rules."""
    if os.path.isdir(path):
        init = next(((f, c) for f, c in INITS if os.path.exists(os.path.join(path, f))), None)
        children = [
            node(os.path.join(path, child), child)
            for child in sorted(os.listdir(path))
            if child not in [f for f, _ in INITS]
            and (child.endswith(".luau") or os.path.isdir(os.path.join(path, child)))
        ]
        if init:
            return (name, init[1], read(os.path.join(path, init[0])), children)
        return (name, "Folder", None, children)
    base = name[: -len(".luau")]
    for suffix, cls in ((".server", "Script"), (".client", "LocalScript")):
        if base.endswith(suffix):
            return (base[: -len(suffix)], cls, read(path), [])
    return (base, "ModuleScript", read(path), [])


def flatten(tree: tuple, parent: str, out: list[tuple]):
    """A node() tree as (parent path, name, class, source or None), parents first."""
    name, cls, source, children = tree
    out.append((parent, name, cls, source))
    for child in children:
        flatten(child, parent + "." + name, out)


def wanted() -> list[tuple]:
    items: list[tuple] = []
    for folder, parent, name in MOUNTS:
        flatten(node(os.path.join(GAME, *folder.split("/")), name), parent, items)
    return items


def on(with_map: bool = True):
    items = wanted()
    install.check(items)
    if with_map:
        install.main()
    lines = [
        install.FIND,
        "local function resolve(path) return assert(find(path), 'no ' .. path) end",
        "local kept = {}",
        "local count = 0",
        "local function put(parentPath, name, class, source)",
        "\tlocal parent = resolve(parentPath)",
        "\tlocal inst = parent:FindFirstChild(name)",
        "\tif inst and inst.ClassName ~= class then inst:Destroy() inst = nil end",
        "\tif not inst then",
        "\t\tinst = Instance.new(class)",
        "\t\tinst.Name = name",
        "\t\tif source then inst.Source = source end",
        "\t\tinst.Parent = parent",
        "\telseif source and inst.Source ~= source then",
        "\t\tinst.Source = source",
        "\tend",
        "\tkept[inst] = true",
        "\tcount += 1",
        "end",
    ]
    for parent, name, cls, source in items:
        lines.append("put(%r, %r, %r, %s)" % (
            parent, name, cls, install.long_string(source) if source is not None else "nil"))
    lines.append("-- Whatever else is under the game's folders has gone from src.")
    for _, parent, name in MOUNTS:
        lines.append("for _, d in resolve(%r):GetDescendants() do if not kept[d] then d:Destroy() end end" % (
            parent + "." + name))
    lines += [
        'workspace:SetAttribute("SharkGame", true)',
        "-- The map reaches 2,432 studs down; Roblox deletes unanchored parts (a shark's physics body) under this.",
        "workspace.FallenPartsDestroyHeight = -5000",
        "-- Read from the source text: Studio's MCP can't require modules since its 2026-11-04 update.",
        "local mapSource = resolve('ReplicatedStorage.Shared.Map.MapData').Source",
        'local x, y, z = string.match(mapSource, "MapData%.SPAWN = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%)")',
        "assert(x, 'no SPAWN in MapData')",
        "local spawn = Vector3.new(tonumber(x), tonumber(y), tonumber(z))",
        'local map = workspace:FindFirstChild("Map")',
        "if map then",
        '\tmap:SetAttribute("SharkSpawn", CFrame.lookAt(spawn, spawn + Vector3.new(0, 0, -1)))',
        "end",
        'return "game on: " .. count .. " scripts and folders, spawn " .. tostring(spawn)',
    ]
    with Studio() as s:
        print(s.run("\n".join(lines)))


def off():
    with Studio() as s:
        print(s.run('workspace:SetAttribute("SharkGame", false) return "game off: the explorer is back"'))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    off() if sys.argv[1:] == ["off"] else on()
