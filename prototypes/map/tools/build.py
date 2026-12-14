"""Builds the map in the open Studio place, from build/*.json: Brickwater Bay (tools/mapgen.py) or the test tank
(tools/testmap.py), whichever generator ran last.

    python tools/build.py all            setup, terrain, props, then landmarks and the town
    python tools/build.py setup          materials, lighting, a fresh Map folder, edit-only sea
    python tools/build.py terrain
    python tools/build.py props [kind ...]   only these kinds when given
    python tools/build.py sample         one of every prop on a test platform far from the map
    python tools/build.py clear-sample

The builder's Luau modules (builder/*.luau and src/shared/Map/*.luau) are bundled into one chunk
with a tiny module loader (`need`), and the data rides along as Luau table literals, a slice per
call so no single call freezes Studio for long. Spec: wiki/systems/map.md.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

MODULES = [
    ("MapTextures", "src/shared/Map/MapTextures.luau"),
    ("MapData", "src/shared/Map/MapData.luau"),
    ("MapLooks", "src/shared/Map/MapLooks.luau"),
    ("Kit", "builder/Kit.luau"),
    ("Props", "builder/Props.luau"),
    ("Town", "builder/Town.luau"),
    ("Landmarks", "builder/Landmarks.luau"),
    ("Terrain", "builder/Terrain.luau"),
    ("Setup", "builder/Setup.luau"),
    ("Build", "builder/Build.luau"),
]

SEED = 20261101


def luau(v) -> str:
    """A Python value as a Luau literal."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "nil"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return "0"
        return repr(round(v, 3))
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, (list, tuple)):
        return "{" + ",".join(luau(x) for x in v) + "}"
    if isinstance(v, dict):
        return "{" + ",".join("%s=%s" % (k, luau(x)) for k, x in v.items()) + "}"
    raise TypeError(type(v))


def bundle() -> str:
    out = [
        "local __mods, __cache = {}, {}",
        "local function need(name)",
        "\tlocal v = __cache[name]",
        "\tif v == nil then v = __mods[name](); __cache[name] = v end",
        "\treturn v",
        "end",
    ]
    for name, path in MODULES:
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            continue
        src = open(full, encoding="utf-8").read()
        src = src.replace("export type ", "type ")
        out.append("__mods[%s] = function()\n%s\nend" % (json.dumps(name), src))
    return "\n".join(out) + "\n"


class Builder:
    def __init__(self):
        self.studio = Studio()
        self.prefix = bundle()

    def run(self, body: str, label: str) -> str:
        t0 = time.time()
        code = self.prefix + body
        out = self.studio.run(code, "Edit", timeout=1800)
        print("[%s] %.1fs, %d KB: %s" % (label, time.time() - t0, len(code) // 1024, out.strip()[:400]))
        if "error" in out.lower() and "0 errors" not in out.lower():
            raise SystemExit("Studio reported an error in " + label)
        return out

    def close(self):
        self.studio.close()


def load(name):
    with open(os.path.join(ROOT, "build", name)) as f:
        return json.load(f)


def do_setup(b: Builder):
    b.run(
        'local Setup = need("Setup")\n'
        'local n = Setup.materials()\n'
        'Setup.clearPlace()\n'
        'Setup.lighting()\n'
        'local map = Setup.mapFolder(true)\n'
        'Setup.editWater(map)\n'
        'Setup.spawn(map, need("MapData").AVATAR_SPAWN)\n'
        'return "materials " .. n',
        "setup",
    )


def do_terrain(b: Builder):
    data = load("terrain.json")
    ground = data["ground"]
    boxes = data["boxes"]
    per = 3000
    total = 0
    for i in range(0, len(boxes), per):
        flat = [v for box in boxes[i:i + per] for v in box]
        out = b.run(
            'local map = workspace:WaitForChild("Map")\n'
            "local made = need(\"Terrain\").build(map, %s, %s, %d)\n"
            'return "terrain " .. made .. " parts so far " .. need("Kit").count' % (luau(ground), luau(flat), SEED + i),
            "terrain %d/%d" % (min(i + per, len(boxes)), len(boxes)),
        )
        total += per
    return total


def do_props(b: Builder, only: set[str] | None = None, exclude: set[str] | None = None):
    props = load("props.json")
    if only:
        props = [p for p in props if p["k"] in only]
    if exclude:
        props = [p for p in props if p["k"] not in exclude]
    # Heavy kinds go a few at a time.
    heavy = {"building", "drowned_building", "galleon", "lighthouse", "rig", "whale_fall", "church", "clock_tower", "harbour", "pier", "kelp"}
    light = [p for p in props if p["k"] not in heavy]
    big = [p for p in props if p["k"] in heavy]
    batches = [light[i:i + 700] for i in range(0, len(light), 700)] + [big[i:i + 60] for i in range(0, len(big), 60)]
    for n, batch in enumerate(batches):
        b.run(
            'local map = workspace:WaitForChild("Map")\n'
            "local made, missing = need(\"Build\").props(map, %s, %d)\n"
            'return "props " .. made .. (if #missing > 0 then " missing: " .. table.concat(missing, ",") else "") .. " parts " .. need("Kit").count'
            % (luau(batch), SEED + 7 * n),
            "props batch %d/%d" % (n + 1, len(batches)),
        )


def do_sample(b: Builder, kinds: list[str]):
    """One of each kind in rows on a flat test platform at x = 6000, for close-up screenshots."""
    records = []
    x0, z0 = 6000.0, 0.0
    for idx, kind in enumerate(kinds):
        col, row = idx % 8, idx // 8
        rec = {"k": kind, "p": [x0 + col * 40, 0.0, z0 + row * 40], "r": 30.0, "seed": 1234 + idx}
        extra = {
            "kelp": {"height": 60}, "building": {"w": 28, "d": 24, "floors": 3, "c": [232, 196, 96], "style": 0, "ivy": True, "awning": True, "roof": "flat"},
            "drowned_building": {"w": 30, "d": 26, "floors": 3, "c": [176, 120, 100], "style": 1, "collapsed": False},
            "galleon": {"length": 110, "tilt": 8, "masts": 3, "mast_h": 90, "broken": False},
        }.get(kind, {})
        rec.update(extra)
        records.append(rec)
    b.run(
        'local old = workspace:FindFirstChild("MapSample")\n'
        "if old then old:Destroy() end\n"
        'local root = Instance.new("Folder")\n'
        'root.Name = "MapSample"\n'
        "root.Parent = workspace\n"
        'local Kit = need("Kit")\n'
        'Kit.block(root, Vector3.new(360, 2, 360), CFrame.new(6150, -1, 150), Color3.fromRGB(226, 212, 170), "Sand")\n'
        "local made, missing = need(\"Build\").props(root, %s, 99)\n"
        'return "sample " .. made .. (if #missing > 0 then " missing: " .. table.concat(missing, ",") else "")' % luau(records),
        "sample",
    )


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    b = Builder()
    try:
        if cmd == "setup":
            do_setup(b)
        elif cmd == "terrain":
            do_terrain(b)
        elif cmd == "reterrain":
            b.run(
                'local map = workspace:WaitForChild("Map")\n'
                'for _, name in { "Terrain", "MtBrimstud", "StudpointIslet", "StudportIsland" } do\n'
                "\tlocal old = map:FindFirstChild(name) if old then old:Destroy() end\n"
                "end\n"
                'return "cleared terrain"',
                "clear terrain",
            )
            do_terrain(b)
        elif cmd == "props":
            do_props(b, set(argv[2:]) or None)
        elif cmd == "sample":
            kinds = argv[2:] or sorted({p["k"] for p in load("props.json")})
            do_sample(b, kinds)
        elif cmd == "clear-sample":
            b.run('local s = workspace:FindFirstChild("MapSample") if s then s:Destroy() end return "cleared"', "clear-sample")
        elif cmd == "all":
            do_setup(b)
            do_terrain(b)
            do_props(b)
        else:
            raise SystemExit("unknown command " + cmd)
    finally:
        b.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
