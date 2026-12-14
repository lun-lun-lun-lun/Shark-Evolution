"""The automatic graphics settings in Studio's play mode (wiki/systems/rendering.md, Quality levels): where the level
starts and why, the lighting each level takes (shadows off at 0, bloom off at 0 and 1), the sea's foam layer gone at 0,
a level held by Workspace's DevQuality and by the player's QualityLevel (the HUD's graphics setting), and the memory
budget holding the level down while the pace stays, with Workspace's DevMemoryMb standing in for the client's memory
(Studio's own reading is all of Studio's) and DevPhoneStepNs for a phone of some age, whose lines go by it.

    SE_STUDIO_NAME=Test1 python tools/quality_playtest.py

Play mode only: it sets attributes in the play session, which Studio throws away when play stops. It takes about three
minutes, most of it waiting for memory's line to let a level back up.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from playtest import check, results  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

READ = """
local player = game:GetService("Players").LocalPlayer
local Lighting = game:GetService("Lighting")
local bloom = Lighting:FindFirstChildOfClass("BloomEffect")
local tiles = workspace:FindFirstChild("OceanTiles")
local foamPlaced = 0
if tiles then
	for _, part in tiles:GetChildren() do
		if string.find(part.Name, "^OceanFoam") and part.Position.Y > -1000 then
			foamPlaced += 1
		end
	end
end
return game:GetService("HttpService"):JSONEncode({
	now = player:GetAttribute("QualityNow"),
	pace = player:GetAttribute("QualityPace"),
	device = player:GetAttribute("QualityDevice"),
	water = player:GetAttribute("QualityWater"),
	start = player:GetAttribute("QualityStart"),
	memory = player:GetAttribute("QualityMemory"),
	held = player:GetAttribute("QualityLevel"),
	shadows = Lighting.GlobalShadows,
	bloom = if bloom then bloom.Enabled else nil,
	foamPlaced = foamPlaced,
	drawn = player:GetAttribute("SeaDrawn"),
})
"""

# Over the open sea, where there's foam for the layer to carry: the tiles follow the camera they find.
ABOVE = """
local RunService = game:GetService("RunService")
local camera = workspace.CurrentCamera
RunService:BindToRenderStep("QualityShot", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = CFrame.lookAt(Vector3.new(0, 30, 120), Vector3.new(160, -6, -60))
end)
return "held"
"""
RELEASE = 'game:GetService("RunService"):UnbindFromRenderStep("QualityShot") return "released"'


def read(s: Studio) -> dict:
    text = s.run(READ, "Client")
    return json.loads(text[text.find("{"):text.rfind("}") + 1])


def wait_for(s: Studio, test, timeout: float) -> dict:
    deadline = time.time() + timeout
    r: dict = {}
    while time.time() < deadline:
        try:
            r = read(s)
            if test(r):
                return r
        except Exception:  # noqa: BLE001
            pass
        time.sleep(0.5)
    return r


def main() -> None:
    with Studio() as s:
        print(s.play(True), flush=True)
        try:
            first = wait_for(s, lambda r: r.get("now") is not None and r.get("drawn") == "tiles", 120)
            check("the level starts from the device, and says why", isinstance(first.get("start"), str)
                  and len(first["start"]) > 0 and first.get("now") is not None, json.dumps(first))
            s.run(ABOVE, "Client")
            s.run('workspace:SetAttribute("DevQuality", 3)', "Server")
            top = wait_for(s, lambda r: r.get("now") == 3, 10)
            time.sleep(1.5)
            top = read(s)
            check("at the top level the place's shadows and bloom are on, and the sea has its foam layer",
                  top.get("now") == 3 and top.get("shadows") is True and top.get("bloom") is not False
                  and top.get("foamPlaced", 0) > 0, json.dumps(top))
            s.run('workspace:SetAttribute("DevQuality", 0)', "Server")
            wait_for(s, lambda r: r.get("now") == 0, 10)
            time.sleep(2.5)
            bottom = read(s)
            check("at the bottom level shadows and bloom are off, the water tier 0, and no foam layer on the sea",
                  bottom.get("now") == 0 and bottom.get("shadows") is False and bottom.get("bloom") is not True
                  and bottom.get("water") == 0 and bottom.get("foamPlaced") == 0, json.dumps(bottom))
            s.run('workspace:SetAttribute("DevQuality", 1)', "Server")
            one = wait_for(s, lambda r: r.get("now") == 1, 10)
            check("at level 1 shadows are back and bloom still off", one.get("now") == 1
                  and one.get("shadows") is True and one.get("bloom") is not True, json.dumps(one))
            s.run('workspace:SetAttribute("DevQuality", nil)', "Server")
            s.run(RELEASE, "Client")

            # The HUD's graphics setting holds a level through the player's QualityLevel.
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("QualityLevel", 2)', "Client")
            held = wait_for(s, lambda r: r.get("now") == 2, 10)
            check("the player's QualityLevel (the HUD's graphics setting) holds a level", held.get("now") == 2,
                  json.dumps(held))
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("QualityLevel", 3)', "Client")
            wait_for(s, lambda r: r.get("now") == 3, 10)

            # Memory over the hard line (a computer's is 4,500 MB): to the bottom, even with a level held.
            s.run('workspace:SetAttribute("DevMemoryMb", 5000)', "Server")
            tight = wait_for(s, lambda r: r.get("now") == 0 and r.get("memory") is True, 15)
            check("memory over the hard line holds the level at the bottom, a level held by hand too",
                  tight.get("now") == 0 and tight.get("memory") is True and tight.get("held") == 3, json.dumps(tight))
            # (shadows and bloom go by the pace since a phone's reading didn't move with them off: as at the top level)
            check("and only the level: the pace stays where it was held, and shadows and bloom with it; the sea is at "
                  "the level's tier", tight.get("pace") == 3 and tight.get("shadows") == top.get("shadows")
                  and tight.get("bloom") == top.get("bloom") and tight.get("water") == 0, json.dumps(tight))
            # Back well under the soft line: not at once, then a level a minute.
            s.run('workspace:SetAttribute("DevMemoryMb", 800)', "Server")
            time.sleep(20)
            still = read(s)
            check("back under, it isn't let up at once", still.get("now") == 0 and still.get("memory") is True,
                  json.dumps(still))
            eased = wait_for(s, lambda r: (r.get("now") or 0) >= 1, 75)
            check("after a minute under, a level more is let up", (eased.get("now") or 0) >= 1, json.dumps(eased))

            # A phone's lines go by how new it is (2026-11-23): Workspace's DevPhoneStepNs stands in for a phone or
            # tablet whose loop steps in that many nanoseconds. 1,250 MB was over every phone's hard line until then.
            # An old phone first: whatever kind the client was, its lines change, which starts the watch afresh.
            s.run('workspace:SetAttribute("DevPhoneStepNs", 40) workspace:SetAttribute("DevMemoryMb", 1250)', "Server")
            old = wait_for(s, lambda r: r.get("memory") is True
                           and str(r.get("device") or "").startswith("older"), 25)
            check("an old phone reading 1,250 MB is held down, over its soft line of 1,150, and only its level",
                  str(old.get("device") or "").startswith("older 1150/1300") and old.get("memory") is True
                  and (old.get("now") if old.get("now") is not None else 9) < 3 and old.get("pace") == 3,
                  json.dumps(old))
            s.run('workspace:SetAttribute("DevPhoneStepNs", 14)', "Server")
            back = wait_for(s, lambda r: r.get("memory") is False and r.get("now") == 3, 10)
            check("a phone that turns out newer than it looked gets back at once what the old lines held",
                  back.get("memory") is False and back.get("now") == 3, json.dumps(back))
            time.sleep(9)
            new = read(s)
            check("and a new phone at the same reading stays held at nothing: its lines are 1,700 and 2,100",
                  str(new.get("device") or "").startswith("newest 1700/2100") and new.get("memory") is False
                  and new.get("now") == 3 and new.get("pace") == 3, json.dumps(new))
            s.run('workspace:SetAttribute("DevPhoneStepNs", nil)', "Server")
            s.run('workspace:SetAttribute("DevMemoryMb", nil)', "Server")
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("QualityLevel", nil)', "Client")
        finally:
            errors = [e for e in script_errors(s.console()) if "Quality" in e or "Ocean" in e or "Hud" in e]
            check("no script errors from the quality levels, the sea or the HUD", not errors, "; ".join(errors)[:500])
            print(s.play(False), flush=True)
    failed = [n for n, ok, _ in results if not ok]
    for name, ok, detail in results:
        print("%s %s  (%s)" % ("PASS" if ok else "FAIL", name, detail))
    print("%d passed, %d failed" % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
