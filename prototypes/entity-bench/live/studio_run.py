"""Runs the live bench in Studio's play mode, to check it before publishing (see ../README.md).

    python studio_run.py

Builds LiveBench.rbxl with Rojo, opens it in Studio if it isn't open, plays it through Studio's MCP server, waits for
the client's status line to say DONE, reads the results box and writes ../results/live-studio.json. Play mode always
stops at the end.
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

NAME = "LiveBench"
PLACE = os.path.join(HERE, "LiveBench.rbxl")
ROJO = os.environ.get("ROJO") or os.path.expanduser("~/.rokit/bin/rojo")
OUT = os.path.join(os.path.dirname(HERE), "results", "live-studio.json")
GUI = 'game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("LiveBench")'


def studios() -> list[dict]:
    class Lister(S.Studio):
        def _pick(self, name):
            return ""

    s = Lister()
    try:
        return json.loads(s.text("list_roblox_studios"))["studios"]
    finally:
        s.close()


def open_place() -> None:
    if any((x.get("name") or "").lower().startswith(NAME.lower()) for x in studios()):
        return
    subprocess.run([ROJO, "build", os.path.join(HERE, "default.project.json"), "-o", PLACE], check=True)
    exe = max(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe")),
              key=os.path.getmtime)
    subprocess.Popen([exe, PLACE])
    deadline = time.time() + 240
    while time.time() < deadline:
        time.sleep(5)
        try:
            if any((x.get("name") or "").lower().startswith(NAME.lower()) for x in studios()):
                time.sleep(8)
                return
        except Exception:
            pass
    raise SystemExit(NAME + " didn't open")


def main() -> None:
    open_place()
    with S.Studio(NAME) as s:
        print(s.play(True), flush=True)
        try:
            deadline = time.time() + 1200
            status = ""
            while time.time() < deadline:
                time.sleep(10)
                status = s.run("local g = %s return g and g:FindFirstChildWhichIsA('TextLabel').Text or 'no gui'" % GUI,
                               "Client")
                print(status.strip()[:160], flush=True)
                if "DONE" in status or "failed" in status:
                    break
            text = s.run("local g = %s return g and g.Results.Text or ''" % GUI, "Client")
            a, b = text.find("{"), text.rfind("}")
            data = json.loads(text[a:b + 1]) if a >= 0 and b > a else {"raw": text[:2000], "status": status}
            data["date"] = time.strftime("%Y-%m-%d %H:%M")
            os.makedirs(os.path.dirname(OUT), exist_ok=True)
            with open(OUT, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1)
            print("wrote", OUT)
        finally:
            print(s.play(False), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
