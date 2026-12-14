"""The water-drawing race in play mode (see README.md).

    python race.py [native|interpreted|both]   (default both)
    python race.py sequence                    only the flow sequence, opaque, native, into shots/sequence/

For each build, copies the bake-off's shared Water, its Flow module, src/Race.luau and the swell patch into a
temporary folder (the interpreted build with every `--!native` line removed, as iPhones run all client code), builds
a place with Rojo, opens it in Studio, plays it through Studio's MCP server, starts the race in the Client datamodel,
screenshots every variant into shots/<build>/ and writes results/race-<build>.json. Play mode always stops at the end.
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
ROOT = os.path.dirname(os.path.dirname(HERE))
BAKEOFF = os.path.join(ROOT, "prototypes", "water-bakeoff", "src")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import studio as S  # noqa: E402

ROJO = os.environ.get("ROJO") or os.path.expanduser("~/.rokit/bin/rojo")


def strip(text: str, native: bool) -> str:
    return text if native else re.sub(r"^--!native[ \t]*\r?\n", "", text, flags=re.M)


def copy(src: str, dst: str, native: bool) -> None:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(strip(open(src, encoding="utf-8").read(), native))


def build(name: str, native: bool) -> str:
    work = tempfile.mkdtemp(prefix="water-race-")
    for file in glob.glob(os.path.join(BAKEOFF, "shared", "Water", "*.luau")):
        copy(file, os.path.join(work, "Water", os.path.basename(file)), native)
    copy(os.path.join(BAKEOFF, "client", "Water", "Flow.luau"), os.path.join(work, "Physics", "Flow.luau"), native)
    copy(os.path.join(HERE, "src", "Race.luau"), os.path.join(work, "Physics", "Race.luau"), native)
    shutil.copy(os.path.join(HERE, "assets", "WaterPatch.rbxm"), os.path.join(work, "WaterPatch.rbxm"))
    for stub in ("PlayerModule.luau", "PlayerScriptsLoader.client.luau"):
        shutil.copy(os.path.join(ROOT, "src", "stubs", stub), os.path.join(work, stub))
    project = {
        "name": name,
        "tree": {
            "$className": "DataModel",
            "ReplicatedStorage": {
                "Shared": {"$className": "Folder", "Water": {"$path": "Water"}},
                "WaterPhysics": {"$path": "Physics"},
                "WaterPatch": {"$path": "WaterPatch.rbxm"},
            },
            "StarterPlayer": {"StarterPlayerScripts": {
                "PlayerModule": {"$path": "PlayerModule.luau"},
                "PlayerScriptsLoader": {"$path": "PlayerScriptsLoader.client.luau"},
            }},
            "Players": {"$properties": {"CharacterAutoLoads": False}},
            "Workspace": {"$properties": {"StreamingEnabled": False}},
        },
    }
    with open(os.path.join(work, "default.project.json"), "w", encoding="utf-8") as f:
        json.dump(project, f)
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
    return any((x.get("name") or "").lower().startswith(name.lower() + ".rbxl") for x in studios())


def open_place(name: str, place: str) -> None:
    if is_open(name):
        return
    exe = max(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe")),
              key=os.path.getmtime)
    subprocess.Popen([exe, place])
    deadline = time.time() + 240
    while time.time() < deadline:
        time.sleep(5)
        try:
            if is_open(name):
                time.sleep(8)
                return
        except Exception:
            pass
    raise SystemExit(name + " didn't open")


def push(s: S.Studio, work: str) -> None:
    """Puts this build's scripts into a place already open in Studio, which still has the last build's."""
    for folder, parent in (("Water", "ReplicatedStorage.Shared.Water"), ("Physics", "ReplicatedStorage.WaterPhysics")):
        for file in glob.glob(os.path.join(work, folder, "*.luau")):
            module = os.path.splitext(os.path.basename(file))[0]
            source = open(file, encoding="utf-8").read()
            assert "]=====]" not in source
            s.run('local p = game.%s local m = p:FindFirstChild("%s") or Instance.new("ModuleScript") '
                  'm.Name = "%s" m.Source = [=====[%s]=====] m.Parent = p' % (parent, module, module, source), "Edit")


def race(build_name: str, only: str = "") -> None:
    name = "WaterRace" + ("" if build_name == "native" else "Interpreted")
    place = build(name, build_name == "native")
    was_open = is_open(name)
    open_place(name, place)
    shots = os.path.join(HERE, "shots", only or build_name)
    os.makedirs(shots, exist_ok=True)
    with S.Studio(name + ".rbxl") as s:
        if was_open:
            push(s, os.path.dirname(place))
        print(s.play(True), flush=True)
        try:
            deadline = time.time() + 90
            while time.time() < deadline:
                if "true" in s.run('return tostring(game:IsLoaded() and game:GetService("Players").LocalPlayer ~= nil)',
                                   "Client"):
                    break
                time.sleep(1)
            print(s.run('return require(game:GetService("ReplicatedStorage").WaterPhysics.Race).start(%s)'
                        % (json.dumps(only) if only else ""), "Client"), flush=True)
            deadline = time.time() + 900
            result = None
            shot_index = 0
            shot = set()
            while time.time() < deadline:
                time.sleep(0.5)
                progress = s.run('return tostring(game:GetService("Players").LocalPlayer:GetAttribute("RaceProgress"))',
                                 "Client").strip()
                if progress.endswith("|shoot") and progress not in shot:
                    shot.add(progress)
                    variant = progress[: -len("|shoot")]
                    shot_index += 1
                    file = "%02d_%s.png" % (shot_index, re.sub(r"[^a-z0-9]+", "_", variant.lower()).strip("_"))
                    try:
                        s.shot(os.path.join(shots, file))
                    except Exception as e:  # noqa: BLE001
                        print("  shot failed", variant, e, flush=True)
                    s.run('game:GetService("Players").LocalPlayer:SetAttribute("RaceShot", %s)' % json.dumps(variant),
                          "Client")
                    print("  ", variant, flush=True)
                elif progress.endswith("done"):
                    text = s.run('return game:GetService("Players").LocalPlayer:GetAttribute("RaceResult")', "Client")
                    a, b = text.find("{"), text.rfind("}")
                    result = json.loads(text[a:b + 1])
                    break
            if not result:
                raise SystemExit("no result")
            result["build"] = build_name
            result["date"] = time.strftime("%Y-%m-%d %H:%M")
            out = os.path.join(HERE, "results", "race-%s.json" % (only or build_name))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=1)
            print("wrote", out, flush=True)
        finally:
            print(s.play(False), flush=True)


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which == "sequence":
        race("native", "sequence")
        return
    for build_name in (["native", "interpreted"] if which == "both" else [which]):
        race(build_name)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
