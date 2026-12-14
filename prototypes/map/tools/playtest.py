"""Plays the prototype in Studio, drives the explorer through its ExploreCommand attribute and
screenshots each stop (shots/play_*.png) from behind the stand-in shark, then stops play.

    python tools/playtest.py          the tour
    python tools/playtest.py keep     leave Studio in play mode afterwards
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

# (label, commands, seconds to wait before the shot, camera distance in body lengths)
TOUR = [
    ("beach_walk", [], 1, None),
    ("lagoon_m", ["swim", "tier:4", "place:1"], 4, 3.0),
    ("reef_t", ["tier:1", "place:2"], 4, 4.0),
    ("reef_xl", ["tier:6"], 2, 2.2),
    ("bluehole", ["tier:4", "place:3"], 4, 3.0),
    ("grotto", ["place:4"], 5, 3.0),
    ("flats", ["place:5"], 4, 3.0),
    ("drowned_s", ["tier:3", "place:6"], 4, 3.0),
    ("kelp_l", ["tier:5", "place:7"], 4, 2.6),
    ("wrecks", ["place:8"], 4, 2.6),
    ("vents", ["place:9"], 4, 2.6),
    ("abyss_xxl", ["tier:7", "place:10"], 5, 2.4),
    ("rig", ["tier:5", "place:11"], 4, 2.6),
    ("lagoon_xxl", ["tier:7", "place:1"], 4, 2.4),
    ("lagoon_night", ["time", "time"], 3, 2.4),
    ("beach_night", ["walk"], 3, None),
    ("beach_dawn", ["time"], 2, None),
]

CAMERA = """
local cam = workspace.CurrentCamera
local shark = workspace:FindFirstChild("BrickShark")
if shark then
	local cf = shark:GetPivot()
	local L = shark:GetExtentsSize().Z
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = CFrame.lookAt(cf.Position - cf.LookVector * L * %f + Vector3.new(0, L * 0.6, 0), cf.Position + cf.LookVector * L * 3)
	return "camera behind the shark"
end
return "no shark"
"""


def command(s: Studio, n: int, cmd: str):
    s.run('game:GetService("Players").LocalPlayer:SetAttribute("ExploreCommand", %r)' % ("%s#%d" % (cmd, n)), "Client")


def main(argv):
    keep = "keep" in argv
    with Studio() as s:
        print(s.play(True))
        time.sleep(10)
        n = 0
        for label, cmds, wait, dist in TOUR:
            for c in cmds:
                n += 1
                command(s, n, c)
                time.sleep(0.4)
            time.sleep(wait)
            if dist:
                s.run(CAMERA % dist, "Client")
                time.sleep(0.6)
            else:
                s.run("workspace.CurrentCamera.CameraType = Enum.CameraType.Custom", "Client")
                time.sleep(0.6)
            try:
                print(s.shot(os.path.join(ROOT, "shots", "play_%s.png" % label)))
            except Exception as e:  # noqa: BLE001
                print("shot failed", label, e)
            if dist:
                s.run("workspace.CurrentCamera.CameraType = Enum.CameraType.Custom", "Client")
        out = s.console()
        errs = [l for l in out.splitlines() if "error" in l.lower() or "stack begin" in l.lower()]
        print("console errors:", json.dumps(errs[-12:], indent=1))
        if not keep:
            print(s.play(False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
