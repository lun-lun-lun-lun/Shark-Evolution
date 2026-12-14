"""Builds the FFT tile water's test place, opens it in Studio and plays it through Studio's MCP server.

    python run.py open [--interpreted] [--lace local|none|ID]
                                            build the place and (re)open it in its own Studio window. The foam lace
                                            (assets/ocean_lace.png) goes on the ripple frames as their colour map:
                                            by an asset id, or `none` without it. The default is the id in
                                            assets/lace_id.txt, or none. (`local` points the frames at a copy in
                                            Studio's content folder, which a material refuses to load; it's only
                                            there for previewing the lace as a part's own texture.)
    python run.py push [--interpreted]      put the scripts on disk into the open place (edit mode; no new scripts)
    python run.py shots [--name NAME] [--time T]   play, photograph the sea from the set views into shots/NAME/
    python run.py perf [--seconds N]        play, and print the tiles' cost at each quality level and frozen
    python run.py close [--interpreted]     end that Studio window

The place is built in a temporary folder and never saved or published. `--interpreted` removes every `--!native`
line, which is how iPhones run all client code. The window is named WaterFft (WaterFftInterpreted).
"""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROTO))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import studio as S  # noqa: E402

ROJO = os.environ.get("ROJO") or os.path.expanduser("~/.rokit/bin/rojo")
WORK = os.path.join(tempfile.gettempdir(), "water-fft")

# Each script on disk (from the repository's root) and where it sits in the place. The wave field and the tiles are the
# game's own: src/shared/Water and the map's water client.
SCRIPTS = {
    "src/shared/Water/OceanConfig.luau": "ReplicatedStorage.Shared.Water.OceanConfig",
    "src/shared/Water/OceanField.luau": "ReplicatedStorage.Shared.Water.OceanField",
    "prototypes/water-fft/src/client/init.client.luau": "StarterPlayer.StarterPlayerScripts.Client",
    "prototypes/water-bakeoff/src/client/Water/OceanTiles.luau": "StarterPlayer.StarterPlayerScripts.Client.OceanTiles",
}

# Camera and target for each photograph: low over the sea towards the sun as the reference video flies, across the
# wind, steeply down, from high up, and from under the surface.
VIEWS = {
    "low_sun": ((0, 26, 0), (200, -6, 90)),
    "low_cross": ((40, 22, -30), (120, -8, -260)),
    "crest": ((-60, 34, 40), (60, -4, 90)),
    "down": ((0, 70, 0), (40, 0, 30)),
    "high": ((0, 420, 0), (900, 0, 500)),
    "horizon": ((0, 12, 0), (1000, 6, -400)),
    "under": ((0, -30, 0), (120, 10, 60)),
}


def name_for(interpreted: bool) -> str:
    return "WaterFftInterpreted" if interpreted else "WaterFft"


def source(path: str, interpreted: bool) -> str:
    text = open(os.path.join(ROOT, path), encoding="utf-8").read()
    return re.sub(r"^--!native[ \t]*\r?\n", "", text, flags=re.M) if interpreted else text


def studio_exe() -> str:
    return max(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe")),
               key=os.path.getmtime)


def lace_map(lace: str | None) -> str | None:
    """The colour map for the ripple frames: the foam lace from Studio's own content folder (`local`), an uploaded
    asset, or nothing."""
    if lace is None:
        saved = os.path.join(PROTO, "assets", "lace_id.txt")
        lace = open(saved, encoding="utf-8").read().strip() if os.path.exists(saved) else "none"
    if lace == "none":
        return None
    if lace == "local":
        import hashlib

        source = os.path.join(PROTO, "assets", "ocean_lace.png")
        digest = hashlib.sha1(open(source, "rb").read()).hexdigest()[:10]
        folder = os.path.join(os.path.dirname(studio_exe()), "content", "textures", "se_water_fft")
        os.makedirs(folder, exist_ok=True)
        shutil.copyfile(source, os.path.join(folder, "ocean_lace_%s.png" % digest))
        return "rbxasset://textures/se_water_fft/ocean_lace_%s.png" % digest
    return "rbxassetid://" + lace.replace("rbxassetid://", "")


def build(interpreted: bool, lace: str | None = None) -> str:
    name = name_for(interpreted)
    work = os.path.join(WORK, name)
    shutil.rmtree(work, ignore_errors=True)
    for path in SCRIPTS:
        target = os.path.join(work, path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, "w", encoding="utf-8", newline="\n").write(source(path, interpreted))
    project = json.load(open(os.path.join(PROTO, "default.project.json"), encoding="utf-8"))
    project["name"] = name
    # The copies made above (with --interpreted, without their native lines), in place of the files in the repository.
    project["tree"]["ReplicatedStorage"]["Shared"]["Water"] = {
        "$className": "Folder",
        "OceanConfig": {"$path": "src/shared/Water/OceanConfig.luau"},
        "OceanField": {"$path": "src/shared/Water/OceanField.luau"},
    }
    scripts = project["tree"]["StarterPlayer"]["StarterPlayerScripts"]
    scripts["Client"] = {
        "$path": "prototypes/water-fft/src/client",
        "OceanTiles": {"$path": "prototypes/water-bakeoff/src/client/Water/OceanTiles.luau"},
    }
    for stub in ("PlayerModule", "PlayerScriptsLoader"):
        scripts[stub]["$path"] = os.path.abspath(os.path.join(PROTO, scripts[stub]["$path"])).replace("\\", "/")
    # The ripple frames the current water plays, MaterialVariants over textures already on the developer's account,
    # here without their colour maps (light streaks for the lowest graphics level), since these tiles are coloured by
    # their vertices. Nothing is uploaded.
    flipbook = json.load(open(os.path.join(ROOT, "prototypes", "water-bakeoff", "assets", "WaterFlipbook.model.json"),
                              encoding="utf-8"))
    variants = []
    colour_map = lace_map(lace)
    for child in flipbook["children"]:
        if child["name"].startswith("WaterTop"):
            props = {k: v for k, v in child["properties"].items() if k != "ColorMap"}
            if colour_map:
                props["ColorMap"] = colour_map
            variants.append({"name": child["name"].replace("WaterTop", "OceanRipple"), "className": "MaterialVariant",
                             "properties": props})
    with open(os.path.join(work, "OceanRipples.model.json"), "w", encoding="utf-8") as f:
        json.dump({"className": "Folder", "children": variants}, f)
    project["tree"]["MaterialService"] = {"WaterFlipbook": {"$path": "OceanRipples.model.json"}}
    with open(os.path.join(work, "default.project.json"), "w", encoding="utf-8") as f:
        json.dump(project, f, indent=1)
    place = os.path.join(work, name + ".rbxl")
    subprocess.run([ROJO, "build", os.path.join(work, "default.project.json"), "-o", place], check=True,
                   capture_output=True)
    return place


def studios() -> list[dict]:
    class Lister(S.Studio):
        def _pick(self, name):
            return ""

    s = Lister()
    try:
        return json.loads(s.text("list_roblox_studios"))["studios"]
    finally:
        s.close()


def is_open(name: str) -> bool:
    return any((x.get("name") or "").lower() == name.lower() + ".rbxl" for x in studios())


def close(name: str) -> None:
    """Ends the Studio process that was started on this place's file. Only that one: other windows are left alone."""
    script = (
        "Get-CimInstance Win32_Process -Filter \"Name='RobloxStudioBeta.exe'\" | "
        "Where-Object { $_.CommandLine -like '*\\%s.rbxl*' } | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force; $_.ProcessId }" % name
    )
    out = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True).stdout
    if out.strip():
        print("closed Studio process", out.split(), flush=True)
        time.sleep(4)
        for lock in glob.glob(os.path.join(WORK, name, "*.lock")):
            os.remove(lock)


def open_place(interpreted: bool, lace: str | None = None) -> None:
    name = name_for(interpreted)
    close(name)
    place = build(interpreted, lace)
    subprocess.Popen([studio_exe(), place])
    deadline = time.time() + 240
    while time.time() < deadline:
        time.sleep(5)
        try:
            if is_open(name):
                time.sleep(6)
                print("opened", place, flush=True)
                return
        except Exception:  # noqa: BLE001
            pass
    raise SystemExit(name + " didn't open")


def push(s: S.Studio, interpreted: bool) -> None:
    for path, where in SCRIPTS.items():
        text = source(path, interpreted)
        assert "]=====]" not in text
        print(where, s.run("game.%s.Source = [=====[%s]=====] return 'ok'" % (where, text), "Edit").strip(), flush=True)


def wait_ready(s: S.Studio) -> None:
    deadline = time.time() + 120
    while time.time() < deadline:
        try:
            if "true" in s.run('return tostring(workspace:GetAttribute("OceanReady"))', "Client"):
                print(s.run('return workspace:GetAttribute("OceanBake")', "Client").strip(), flush=True)
                return
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    print(s.console()[-3000:])
    raise SystemExit("the sea didn't start")


def stats(s: S.Studio) -> dict[str, float]:
    text = s.run('return workspace:GetAttribute("OceanStats")', "Client")
    return {k: float(v) for k, v in re.findall(r"(\w+)=([-\d.]+)", text)}


def errors(s: S.Studio) -> list[str]:
    return [e for e in S.script_errors(s.console()) if "Ocean" in e or "Client" in e or "attempt" in e]


def shots(name: str, interpreted: bool, hold: float | None) -> None:
    out = os.path.join(PROTO, "shots", name)
    os.makedirs(out, exist_ok=True)
    with S.Studio(name_for(interpreted) + ".rbxl") as s:
        print(s.play(True), flush=True)
        try:
            wait_ready(s)
            if hold is not None:
                s.run('workspace:SetAttribute("OceanTime", %f)' % hold, "Client")
            time.sleep(2.0)
            sun = [float(v) for v in s.run('return workspace:GetAttribute("OceanSun")', "Client").split()[-3:]]
            views = dict(VIEWS)
            # Towards the sun, low over the sea, as the reference video's glitter shots are.
            views["low_sun"] = ((0, 26, 0), (sun[0] * 300, -14, sun[2] * 300))
            views["horizon"] = ((0, 12, 0), (sun[0] * 800 - sun[2] * 500, 6, sun[2] * 800 + sun[0] * 500))
            for view, (camera, look) in views.items():
                # The place's own script stands the camera there: Studio's capture can move it too, but only for
                # the frame it photographs, before the tiles have followed.
                s.run('workspace:SetAttribute("OceanCam", "%s")' % " ".join(str(v) for v in camera + look), "Client")
                time.sleep(1.2)
                s.shot(os.path.join(out, view + ".png"))
                print(view, stats(s), flush=True)
            for e in errors(s):
                print("ERROR", e, flush=True)
        finally:
            print(s.play(False), flush=True)


def perf(interpreted: bool, seconds: float) -> None:
    rows = []
    with S.Studio(name_for(interpreted) + ".rbxl") as s:
        print(s.play(True), flush=True)
        try:
            wait_ready(s)
            s.run('workspace:SetAttribute("OceanFly", true)', "Client")
            for label, quality, frozen in (("frozen", 3, True), ("quality 3", 3, False), ("frozen", 3, True),
                                           ("quality 2", 2, False), ("quality 1", 1, False), ("frozen", 0, True),
                                           ("quality 0", 0, False), ("frozen", 0, True)):
                s.run('workspace:SetAttribute("OceanQuality", %d) workspace:SetAttribute("OceanFreeze", %s)'
                      % (quality, "true" if frozen else "false"), "Client")
                time.sleep(2.5)
                samples = []
                until = time.time() + seconds
                while time.time() < until:
                    time.sleep(0.5)
                    samples.append(stats(s))
                row = {k: sum(x[k] for x in samples) / len(samples) for k in samples[0]}
                row["label"] = label
                rows.append(row)
                print("%-10s tiles %3.0f  in view %3.0f  written %5.1f  vertices %6.0f  script %.3f ms  frame %.2f ms"
                      "  render cpu %.2f  gpu %.2f  draws %.0f  slow %.1f  starved %.0f"
                      % (label, row["tiles"], row["inView"], row["written"], row["vertices"], row["ms"], row["frame"],
                         row.get("cpu", 0), row.get("gpu", 0), row.get("draws", 0), row["slow"], row["starved"]),
                      flush=True)
            for e in errors(s):
                print("ERROR", e, flush=True)
        finally:
            print(s.play(False), flush=True)
    out = os.path.join(PROTO, "results")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "perf-%s.json" % ("interpreted" if interpreted else "native"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"date": time.strftime("%Y-%m-%d %H:%M"), "rows": rows}, f, indent=1)
    print("wrote", path)


def main() -> None:
    args = sys.argv[1:]
    command = args[0] if args else "open"
    interpreted = "--interpreted" in args

    def option(flag: str, default: str | None = None) -> str | None:
        return args[args.index(flag) + 1] if flag in args else default

    if command == "open":
        open_place(interpreted, option("--lace"))
    elif command == "close":
        close(name_for(interpreted))
    elif command == "push":
        with S.Studio(name_for(interpreted) + ".rbxl") as s:
            push(s, interpreted)
    elif command == "shots":
        hold = option("--time")
        shots(option("--name", "latest") or "latest", interpreted, float(hold) if hold else None)
    elif command == "perf":
        perf(interpreted, float(option("--seconds", "6") or 6))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
