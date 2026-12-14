"""Copy Roblox's own surface textures out of the installed Roblox client into art/roblox/surfaces.png.

    python .claude/skills/stud-model/scripts/roblox_surfaces.py           extract (or refresh) it
    python .claude/skills/stud-model/scripts/roblox_surfaces.py --check   say whether the copy still matches

Every Roblox client draws a Part's Studs, Weld, Inlet and Universal surfaces from one texture,
PlatformContent/pc/textures/studs.dds: a 128 x 2048 atlas of sixteen 128 px tiles, four of each kind in that
order, each tile 2 x 2 studs (64 px a stud) on a neutral grey of 128. The user asked that every model and build
with studs use one of Roblox's official stud textures (2026-11-01), so the stud-model toolkit (studkit.surfaces)
and the map's textures stamp their studs and inlets from this file. It's decoded once and kept in the repo, so a
build doesn't depend on which Roblox version is installed; art/PROVENANCE.md records where it came from.
"""
import glob
import hashlib
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "art", "roblox", "surfaces.png")


def newest_client():
    """The newest installed Roblox version folder that has the surface atlas."""
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions")
    found = glob.glob(os.path.join(base, "*", "PlatformContent", "pc", "textures", "studs.dds"))
    if not found:
        raise SystemExit("No Roblox client with PlatformContent/pc/textures/studs.dds under " + base)
    return max(found, key=os.path.getmtime)


def decode(path):
    img = Image.open(path).convert("RGB")
    if img.size != (128, 2048):
        raise SystemExit("%s is %dx%d, not the 128x2048 surface atlas this expects" % ((path,) + img.size))
    return img


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def main():
    src = newest_client()
    img = decode(src)
    if "--check" in sys.argv:
        if not os.path.exists(OUT):
            raise SystemExit("art/roblox/surfaces.png doesn't exist yet: run without --check")
        same = Image.open(OUT).convert("RGB").tobytes() == img.tobytes()
        print("art/roblox/surfaces.png %s the installed client's %s" % ("matches" if same else "DIFFERS FROM", src))
        sys.exit(0 if same else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, optimize=True)
    print("wrote %s from %s" % (os.path.relpath(OUT, ROOT), src))
    print("  studs.dds sha1 %s, surfaces.png pixels sha1 %s"
          % (sha1(open(src, "rb").read()), sha1(img.tobytes())))


main()
