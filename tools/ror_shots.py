"""Draws the game's models, map and recorded sessions with ror, the offline 3D renderer, with no Studio open.

    python tools/ror_shots.py model lemon-shark tuna            each model from four sides, into tools/shots/ror/model/
    python tools/ror_shots.py model --all sharks                 every template in SharkMeshes (or fish, parts)
    python tools/ror_shots.py place                              the saved map from above and from its spawn
    python tools/ror_shots.py cost [--sweep 5]                   what the saved map costs Roblox to draw (draw calls)
    python tools/ror_shots.py session DIR --at 4,8.5,12          stills of a recorded session through the game's camera
    python tools/ror_shots.py session DIR --every 2 [--from 3]   one every 2 s

Models and the map come from a saved copy of the place split into model files (wiki/systems/offline-tools.md:
Studio's Download a Copy, then tools/place_split.luau). Their meshes and images come from .cache/ror, which
tools/asset_pull.py fills from an open Studio once; what isn't there draws as nothing and is listed. A session is
what `python tools/offline.py <playtest>.py --record DIR` leaves.

ror aims at what Studio draws at its highest graphics quality, on this PC's GPU. It isn't a phone's picture, and a
session's own HUD isn't in it (a moment can ask for the HUD for one screen laid over it: tools/hud_overlay.py). A
session recorded with --map has the sea in it, drawn by the map's own scripts. Set beside Studio's (2026-11-10) the
picture is close above the water and paler and bluer under it, and the water's underside has no ripple. A picture
here says what the models and the scene are and where things are, not exactly how the game's light looks.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ror_path  # noqa: E402

ROOT = os.path.dirname(HERE)
PLACE = os.path.join(ROOT, ".cache", "place", os.environ.get("SE_OFFLINE_PLACE", "Test1"))
SHOTS = os.path.join(HERE, "shots", "ror")
FOLDERS = {"sharks": "SharkMeshes", "fish": "FishMeshes", "parts": "PartMeshes"}


def ror(args: list[str]) -> tuple[int, str]:
    done = subprocess.run([ror_path.find()] + args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=ror_path.env())
    return done.returncode, done.stderr


def missing(out: str) -> list[str]:
    try:
        with open(os.path.join(out, "summary.json"), encoding="utf-8") as f:
            summary = json.load(f)
    except (OSError, ValueError):
        return ["no summary"]
    found = (summary.get("stats") or {}).get("missing") or []
    return sorted(set(found))


def need(file: str) -> str:
    path = os.path.join(PLACE, file)
    if not os.path.isfile(path):
        sys.exit("No %s: save the place and split it first (wiki/systems/offline-tools.md)." % path)
    return path


def names_in(folder: str) -> list[str]:
    """The templates in a folder of the saved place, read with Lune."""
    lune = os.path.join(os.path.expanduser("~"), ".rokit", "bin", "lune.exe")
    script = os.path.join(ROOT, ".cache", "place", "names_in.luau")
    with open(script, "w", encoding="utf-8") as f:
        f.write('local fs = require("@lune/fs")\nlocal roblox = require("@lune/roblox")\n'
                'local process = require("@lune/process")\n'
                "for _, root in roblox.deserializeModel(fs.readFile(process.args[1])) do\n"
                "\tfor _, child in root:GetChildren() do\n\t\tprint(child.Name)\n\tend\nend\n")
    done = subprocess.run([lune, "run", script, need("ReplicatedStorage.%s.rbxm" % folder)], capture_output=True,
                          text=True, encoding="utf-8", cwd=ROOT)
    return [line.strip() for line in done.stdout.splitlines() if line.strip()]


def model(argv: list[str]):
    folder = "SharkMeshes"
    names = [a for a in argv if not a.startswith("--")]
    if "--all" in argv:
        kind = names[0] if names else "sharks"
        folder = FOLDERS.get(kind, kind)
        names = names_in(folder)
    elif "--folder" in argv:
        folder = FOLDERS.get(argv[argv.index("--folder") + 1], argv[argv.index("--folder") + 1])
        names = [n for n in names if n != argv[argv.index("--folder") + 1]]
    if not names:
        sys.exit("Which models? Names from %s, or --all sharks|fish|parts." % folder)
    file = need("ReplicatedStorage.%s.rbxm" % folder)
    bad = 0
    for name in names:
        out = os.path.join(SHOTS, "model", folder, name)
        started = time.time()
        code, err = ror(["render", file, "--select", "%s.%s" % (folder, name), "--views", "iso,left,front,top",
                         "--size", "768x768", "--out", out])
        gone = missing(out) if code == 0 else [err.strip()[-300:]]
        bad += 1 if gone else 0
        print("%-24s %s  %.1f s%s" % (name, out, time.time() - started, "".join("\n    missing: " + m[:200] for m in gone)))
    sys.exit(1 if bad else 0)


def spawn_camera() -> dict:
    """A view of the map from behind where sharks start, a little above."""
    return {"mode": "lookAt", "eye": [60, 20, 140], "target": [0, -6, 40], "fov": 70}


def place(argv: list[str]):
    file = os.path.join(os.path.dirname(PLACE), os.path.basename(PLACE) + ".rbxl")
    if not os.path.isfile(file):
        sys.exit("No %s: save the place first (Studio's File, Download a Copy)." % file)
    out = os.path.join(SHOTS, "place")
    started = time.time()
    for name, extra in (("top", ["--views", "top,iso"]), ("spawn", ["--camera", json.dumps(spawn_camera())])):
        code, err = ror(["render", file, "--select", "Workspace.Map", "--lighting-from", file, "--materials-from", file,
                         "--size", "1280x720", "--out", os.path.join(out, name)] + extra)
        if code != 0:
            sys.exit(err.strip()[-600:])
        gone = missing(os.path.join(out, name))
        print("%s: %s%s" % (name, os.path.join(out, name), "".join("\n    missing: " + m[:200] for m in gone[:12])))
    print("%.1f s" % (time.time() - started))


def cost(argv: list[str]):
    out = os.path.join(SHOTS, "cost")
    args = argv or ["--sweep", "5"]
    # its report goes straight to the terminal
    done = subprocess.run([ror_path.find(), "cost", need("Workspace.Map.rbxm"), "--out", out] + args, env=ror_path.env())
    print(out)
    sys.exit(done.returncode)


def camera_at(track: list[dict], t: float) -> dict:
    best = track[0]
    for key in track:
        if key["at"] > t:
            break
        best = key
    return {"mode": "cFrame", "components": best["cframe"], "fov": best.get("fov", 70)}


def session_stills(folder: str, moments: list[tuple], size: str = "1280x720") -> int:
    """Draws each (seconds, file) of a recorded session through the camera the game had then. Returns how many failed.
    A moment may carry a third thing, {"size": "1688x780", "hud": <a screen's spec>}: its own size, and the game's HUD
    for that screen laid over it (tools/hud_overlay.py: a session can't draw its own)."""
    scene, playback = os.path.join(folder, "scene.rbxm"), os.path.join(folder, "playback.json")
    if not os.path.isfile(scene) or not os.path.isfile(playback):
        sys.exit("No recording in %s (python tools/offline.py <playtest>.py --record %s)" % (folder, folder))
    with open(os.path.join(folder, "camera.json"), encoding="utf-8") as f:
        track = json.load(f)
    # each screen's HUD once, before the stills
    huds: dict[str, str] = {}
    for moment in moments:
        spec = (moment[2] if len(moment) > 2 else {}).get("hud")
        if spec and spec not in huds:
            import hud_overlay

            huds[spec] = os.path.join(folder, "hud-%d.png" % len(huds))
            hud_overlay.draw(huds[spec], spec)

    def one(moment: tuple) -> tuple[bool, str]:
        t, target = moment[0], moment[1]
        extra = moment[2] if len(moment) > 2 else {}
        out = target[:-4] + ".ror"
        code, err = ror(["render", scene, "--playback", playback, "--time", repr(t), "--camera",
                         json.dumps(camera_at(track, t)), "--size", extra.get("size", size), "--out", out])
        drawn = os.path.join(out, "render.png")
        if code != 0 or not os.path.isfile(drawn):
            return False, "  %.2f s: not drawn: %s" % (t, err.strip()[-300:])
        os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
        os.replace(drawn, target)
        if extra.get("hud"):
            import hud_overlay

            hud_overlay.over(target, huds[extra["hud"]])
        gone = missing(out)
        shutil.rmtree(out, ignore_errors=True)
        return True, "  %.2f s: %s%s" % (t, target, "  (%d things missing: asset_pull.py)" % len(gone) if gone else "")

    # each still reads the whole recording, so a few at once
    from concurrent.futures import ThreadPoolExecutor

    bad = 0
    again = []
    with ThreadPoolExecutor(max_workers=max(1, int(os.environ.get("SE_ROR_JOBS", "3")))) as pool:
        for moment, (ok, line) in zip(moments, pool.map(one, moments)):
            if ok:
                print(line, flush=True)
            else:
                again.append(moment)
    # ror's render service now and then drops a job when several come at once: those go again, one at a time
    for moment in again:
        ok, line = one(moment)
        bad += 0 if ok else 1
        print(line + ("" if ok else "  (tried twice)"), flush=True)
    return bad


def session(argv: list[str]):
    folder = os.path.abspath(argv[0])
    if "--at" in argv:
        times = [float(x) for x in argv[argv.index("--at") + 1].split(",")]
    else:
        with open(os.path.join(folder, "summary.json"), encoding="utf-8") as f:
            length = json.load(f).get("frames", 0) / 60
        every = float(argv[argv.index("--every") + 1]) if "--every" in argv else 2.0
        t = float(argv[argv.index("--from") + 1]) if "--from" in argv else every
        times = []
        while t < length:
            times.append(round(t, 3))
            t += every
    out = os.path.join(SHOTS, "session", os.path.basename(folder))
    sys.exit(1 if session_stills(folder, [(t, os.path.join(out, "%07.2f.png" % t)) for t in times]) else 0)


def main(argv: list[str]):
    commands = {"model": model, "place": place, "cost": cost, "session": session}
    if len(argv) < 2 or argv[1] not in commands:
        sys.exit(__doc__)
    commands[argv[1]](argv[2:])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
