"""How this project runs ror, the offline 3D renderer (wiki/systems/offline-tools.md).

ror keeps what it downloads in a state folder. This project gives it one of its own, .cache/ror, because Roblox
refuses the game's meshes and images to a download with no login (HTTP 401), and no login is ever used here
(offline-tools.md, Rules). tools/asset_pull.py fills that folder instead, from an open Studio: the game's own
uploads, read through Studio's editable copies. Everything here stays on this PC.
"""
import glob
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, ".cache", "ror")
ROR = os.environ.get("SE_ROR") or shutil.which("ror") or os.path.join(os.path.expanduser("~"), ".rokit", "bin", "ror.exe")


def find() -> str:
    if not os.path.isfile(ROR):
        sys.exit("ror isn't installed: run `rokit install` (SE_ROR names another ror).")
    return ROR


def env() -> dict:
    """The environment ror runs in for this project."""
    out = dict(os.environ)
    out["ROR_STATE_DIR"] = STATE
    # The uploaded image itself, which asset_pull.py keeps, not Roblox's transcode of it, which only a download gives.
    out.setdefault("ROR_TRANSCODES", "0")
    # ror waits until 4 GB of memory is free, to leave room for Studio. With Studio, Blender and an editor open this
    # PC rarely has that; half a gigabyte is enough for these scenes.
    out.setdefault("ROR_MEMORY_FLOOR_GB", "0.5")
    # GUIs in the world (a BillboardGui over what was eaten) are drawn by rur, which the installed ror only finds by
    # name: its checkout beside this repository, with its Node packages installed, driving the engine rokit
    # installed (the checkout would build its own otherwise). Without them ror draws no GUIs and says so.
    rur = os.path.join(os.path.dirname(ROOT), "roblox-ui-renderer")
    engines = sorted(glob.glob(os.path.join(os.path.expanduser("~"), ".rokit", "tool-storage", "anime-vanguards",
                                            "roblox-ui-renderer", "*", "roblox-ui-renderer.exe")))
    if os.path.isdir(os.path.join(rur, "node_modules")) and engines and shutil.which("node"):
        out.setdefault("ROR_RUR", rur)
        out.setdefault("RUR_NATIVE_ENGINE", engines[-1])
    return out
