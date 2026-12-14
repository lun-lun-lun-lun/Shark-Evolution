"""Play-mode render benchmark: real fish meshes drawn and moved in a Studio window (see ../README.md).

    python render.py               controller.luau -> ../results/render.json
    python render.py experiments   experiments.luau (Parallel Luau, hidden parts, shadows) -> ../results/render-experiments.json

Builds RenderBench.rbxl with Rojo, opens it in Studio if it isn't open, plays it through Studio's MCP server, runs the
controller in the Client datamodel, waits for its BenchResult attribute and writes the results. Play mode always stops
at the end, even on errors.
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import studio as S  # noqa: E402

NAME = "RenderBench"
PLACE = os.path.join(HERE, "RenderBench.rbxl")
ROJO = os.environ.get("ROJO") or os.path.expanduser("~/.rokit/bin/rojo")
WHICH = sys.argv[1] if len(sys.argv) > 1 else ""
CONTROLLER = os.path.join(HERE, (WHICH or "controller") + ".luau")
OUT = os.path.join(os.path.dirname(HERE), "results", "render%s.json" % ("-" + WHICH if WHICH else ""))


def studios() -> list[dict]:
    class Lister(S.Studio):
        def _pick(self, name):
            return ""

    s = Lister()
    try:
        return json.loads(s.text("list_roblox_studios"))["studios"]
    finally:
        s.close()


def is_open() -> bool:
    return any((x.get("name") or "").lower().startswith(NAME.lower()) for x in studios())


def open_place() -> None:
    if is_open():
        return
    subprocess.run([ROJO, "build", os.path.join(HERE, "default.project.json"), "-o", PLACE], check=True)
    # Rojo writes the Actors' worker scripts; Studio must open the place fresh to run them.
    exe = max(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe")),
              key=os.path.getmtime)
    subprocess.Popen([exe, PLACE])
    deadline = time.time() + 240
    while time.time() < deadline:
        time.sleep(5)
        try:
            if is_open():
                time.sleep(5)
                return
        except Exception:
            pass
    raise SystemExit(NAME + " didn't open")


def main() -> None:
    open_place()
    with S.Studio(NAME) as s:
        print(s.state(), flush=True)
        print(s.play(True), flush=True)
        try:
            deadline = time.time() + 90
            while time.time() < deadline:
                if "true" in s.run('return tostring(game:IsLoaded() and game:GetService("Players").LocalPlayer ~= nil)',
                                   "Client"):
                    break
                time.sleep(1)
            source = open(CONTROLLER, encoding="utf-8").read()
            print(s.run(source, "Client"), flush=True)
            deadline = time.time() + 600
            result = None
            while time.time() < deadline:
                time.sleep(4)
                text = s.run('local p = game:GetService("Players").LocalPlayer return (p:GetAttribute("BenchResult") '
                             'or "") .. "\\n" .. tostring(p:GetAttribute("BenchProgress"))', "Client")
                body, _, progress = text.rpartition("\n")
                print("progress:", progress, flush=True)
                a, b = body.find("{"), body.rfind("}")
                if a >= 0 and b > a:
                    result = json.loads(body[a:b + 1])
                    if result.get("done"):
                        break
            if not result:
                raise SystemExit("no result")
            result["date"] = time.strftime("%Y-%m-%d %H:%M")
            os.makedirs(os.path.dirname(OUT), exist_ok=True)
            with open(OUT, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=1)
            print("wrote", OUT)
        finally:
            print(s.play(False), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
