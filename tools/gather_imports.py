"""Gathers every model the game draws into one folder, art/import/, so Studio's 3D Importer can take them all at once.

    python tools/gather_imports.py            every model the game draws, in art/import/
    python tools/gather_imports.py parts      every model's sections and skeleton, in art/import/parts/
    python tools/gather_imports.py parts lemon-shark tuna ...    just those

Each player shark's skinned export (art/models/<name>/build/<name>.fbx) and the model of every other species the
calm schools draw (fish, crabs, birds, boats, aircraft, subs and the giants: its rigid export, <name>_rigid.fbx, copied
as <name>.fbx, since D9 draws crowds rigid; or its only export, <name>.fbx, for models that have no rigid one) land
side by side. People are avatars and NPC sharks use the player sharks' meshes, so neither needs a file of its own. In Studio: File > Import 3D,
open art/import/, select every file (Ctrl+A) and Open, so they all go into the import queue, then Import. Each
model arrives in Workspace named for its file. On the next Play, the server moves them where the game draws them
from (src/server/Dev/DevImports.luau). The sharks are the ones in src/shared/Swim/SharkRigs.luau, the fish the
species in src/shared/Fish/FishConfig.luau. Build the models first (the stud-model skill).

`parts` does the same for each model's <name>_parts.fbx (wiki/systems/sections-and-skeletons.md), which the game moves
into ReplicatedStorage.PartMeshes. Until a species has one, it's drawn whole while it's bitten. The smallest prey is only
ever swallowed whole, so it's left out.

Don't import what `parts` gathers without the developer's yes: an earlier flesh disc in these maps got their Roblox account
banned on 2026-11-06. Importing anything uploads it to Roblox under their account, so read "Uploading to Roblox" in AGENTS.md first.
"""
from __future__ import annotations

import glob
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "art", "import")
# Never bitten apart: every shark, at every size it grows to, swallows them whole or can't bite them (Growth.eatMode,
# checked 2026-11-06). Every map left out is one less judged against the account (AGENTS.md).
ALWAYS_WHOLE = {
    "shrimp-swarm",
    "reef-fish",
    "sardine",
    "squid",
    "hermit-crab",
    "seagull",
    "tuna",
    "jellyfish",
    "pufferfish",
    "electric-eel",
    "volt-jelly",
}


def names(path: str, pattern: str) -> list[str]:
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return re.findall(pattern, f.read())


def gather_parts(only: list[str]):
    out = os.path.join(OUT, "parts")
    os.makedirs(out, exist_ok=True)
    for old in os.listdir(out):
        if old.endswith(".fbx"):
            os.remove(os.path.join(out, old))
        elif old.endswith(".fbm"):
            # Studio leaves each import's textures here, and a stale one could go up with the next import.
            shutil.rmtree(os.path.join(out, old))
    found = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "art", "models", "*", "build", "*_parts.fbx"))):
        name = os.path.basename(path)[: -len("_parts.fbx")]
        if (only and name not in only) or (not only and name in ALWAYS_WHOLE):
            continue
        shutil.copyfile(path, os.path.join(out, os.path.basename(path)))
        found += 1
    print("%d parts meshes in %s" % (found, os.path.relpath(out, ROOT)))
    print("Get the developer's yes before importing these: importing uploads them to Roblox under their account (AGENTS.md).")
    missing = [n for n in only if not os.path.exists(os.path.join(out, n + "_parts.fbx"))]
    if missing:
        print("missing (build them first): " + ", ".join(missing))
        sys.exit(1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "parts":
        gather_parts(sys.argv[2:])
        return
    sharks = names("src/shared/Swim/SharkRigs.luau", r'\n\t\["([a-z0-9-]+)"\] = \{')
    with open(os.path.join(ROOT, "src/shared/Fish/FishConfig.luau"), encoding="utf-8") as f:
        order = re.search(r"ORDER = \{(.*?)\}", f.read(), re.S)
    listed = re.findall(r'"([a-z0-9-]+)"', order.group(1)) if order else []
    # Models only: aliases (a resting seagull is a seagull), people and NPC sharks have none of their own.
    fish = []
    for name in listed:
        if name in sharks or name in fish:
            continue
        if os.path.isdir(os.path.join(ROOT, "art", "models", name)):
            fish.append(name)
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        if old.endswith(".fbx"):
            os.remove(os.path.join(OUT, old))
    missing = []
    for name, source in [(n, n + ".fbx") for n in sharks] + [(n, n + "_rigid.fbx") for n in fish]:
        path = os.path.join(ROOT, "art", "models", name, "build", source)
        if not os.path.exists(path) and source.endswith("_rigid.fbx"):
            source = name + ".fbx"
            path = os.path.join(ROOT, "art", "models", name, "build", source)
        if os.path.exists(path):
            shutil.copyfile(path, os.path.join(OUT, name + ".fbx"))
        else:
            missing.append(source)
    print("%d sharks and %d other models in %s" % (len(sharks), len(fish), os.path.relpath(OUT, ROOT)))
    if missing:
        print("missing (build them first): " + ", ".join(missing))
        sys.exit(1)


if __name__ == "__main__":
    main()
