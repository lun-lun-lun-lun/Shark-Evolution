"""Photographs the sea's see-through look on the game on the map (after push_playtest.py): your shark 30 and 12 studs
down from above the water, the island from under the surface, and the chase camera zoomed in close, where your shark
must stay solid. Screenshots go to shots/seethrough/. Play mode stops at the end.

    SE_STUDIO_NAME="Shark Playtest" python seethrough_playtest.py
"""
from __future__ import annotations

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
import studio as S  # noqa: E402

SHOTS = os.path.join(HERE, "shots", "seethrough")

TELEPORT = ('game:GetService("Players").LocalPlayer:SetAttribute("DevTeleportCommand", '
            'CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))')
CAMERA = """
local RunService = game:GetService("RunService")
RunService:UnbindFromRenderStep("TestCam")
local eye, target = Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)
RunService:BindToRenderStep("TestCam", Enum.RenderPriority.Last.Value + 1, function()
	workspace.CurrentCamera.CFrame = CFrame.lookAt(eye, target)
end)
"""
FREE = 'game:GetService("RunService"):UnbindFromRenderStep("TestCam")'
FADE = """
local looks = workspace:FindFirstChild("SharkLooks")
local most = 0
for _, d in (if looks then looks:GetDescendants() else {}) do
	if d:IsA("BasePart") then
		most = math.max(most, d.LocalTransparencyModifier)
	end
end
return tostring(most)
"""


def main() -> None:
    os.makedirs(SHOTS, exist_ok=True)
    with S.Studio() as s:
        print(s.play(True), flush=True)
        try:
            time.sleep(10)
            # Open water, the seabed 112 studs down; the shark 30 studs under the surface.
            s.run(TELEPORT % (0, -30, -768, 0, -30, -868), "Client")
            time.sleep(3)
            s.run(CAMERA % (0, 40, -720, 0, -30, -775), "Client")
            time.sleep(1)
            s.shot(os.path.join(SHOTS, "1_above_shark_30_deep.png"))
            s.run(TELEPORT % (0, -12, -768, 0, -12, -868), "Client")
            time.sleep(3)
            s.run(CAMERA % (0, 30, -725, 0, -12, -772), "Client")
            time.sleep(1)
            s.shot(os.path.join(SHOTS, "2_above_shark_12_deep.png"))
            # Under the surface by the spawn, looking up towards the island and the lighthouse.
            s.run(TELEPORT % (0, -10, 420, 0, -10, 320), "Client")
            time.sleep(3)
            s.run(CAMERA % (0, -8, 440, 40, 25, 300), "Client")
            time.sleep(1)
            s.shot(os.path.join(SHOTS, "3_below_looking_up.png"))
            # The chase camera zoomed in to about a body length: the shark stays solid.
            s.run(FREE, "Client")
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("DevZoomCommand", "0.4 close")', "Client")
            time.sleep(2)
            fade = s.run(FADE, "Client").strip()
            print("most faded part of your shark, zoomed in:", fade, flush=True)
            s.shot(os.path.join(SHOTS, "4_close_chase.png"))
        finally:
            print(s.play(False), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
