"""Plays the game on the map in Studio (a place with the game and the bay's water, after push_playtest.py), forces a
rogue wave just ahead of the shark through Workspace's DevRogue attribute, photographs it building, peaking and
passing from a camera above the water, times the rogue-wave code and the frame, then makes the shark leap and
photographs the thrown droplets. Screenshots go to shots/bay/, numbers to results/bay.json. Play mode stops at the end.

    SE_STUDIO_NAME="Shark Playtest" python rogue_playtest.py            the rogue wave, then the leap
    SE_STUDIO_NAME="Shark Playtest" python rogue_playtest.py droplets   only the leap and its droplets
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import studio as S  # noqa: E402

SHOTS = os.path.join(HERE, "shots", "bay")
LEAD = 24  # seconds from forcing the wave to its peak (a wave builds over ROGUE_GROWTH × 3 = 24 s)

ACTIONS = (
    '(function() for _, c in game:GetService("Players").LocalPlayer.PlayerScripts:GetChildren() do '
    'local s = c:FindFirstChild("Swim") if s then return s end end end)()'
)

READ = """
local p = game:GetService("Players").LocalPlayer
local out = {}
for _, k in {"DebugSpeed", "DebugAirborne", "DebugPosition", "DebugForward"} do
	local v = p:GetAttribute(k)
	if typeof(v) == "Vector3" then
		v = {v.X, v.Y, v.Z}
	end
	out[k] = v
end
local d = workspace:FindFirstChild("WaterDroplets")
local n = 0
if d then
	for _, c in d:GetChildren() do
		if c.LocalTransparencyModifier == 0 then
			n += 1
		end
	end
end
out.droplets = n
out.now = workspace:GetServerTimeNow()
return game:GetService("HttpService"):JSONEncode(out)
"""

# A camera above the water, `back` studs behind the point and `up` above sea level, looking at `ahead` past it.
CAMERA = """
local RunService = game:GetService("RunService")
RunService:UnbindFromRenderStep("TestCam")
local at = Vector3.new(%f, 0, %f)
local f = Vector3.new(%f, 0, %f)
local side = Vector3.new(-f.Z, 0, f.X)
local eye = at - f * %f + side * %f + Vector3.new(0, %f, 0)
local target = at + f * %f + Vector3.new(0, %f, 0)
RunService:BindToRenderStep("TestCam", Enum.RenderPriority.Last.Value + 1, function()
	workspace.CurrentCamera.CFrame = CFrame.lookAt(eye, target)
end)
"""

TIMING = """
local Shared = game:GetService("ReplicatedStorage").Shared.Water
local Rogue = require(Shared.Rogue)
local Swell = require(Shared.Swell)
local x, z = %f, %f
local t = workspace:GetServerTimeNow()
local out = {on = Rogue.ON}
local t0 = os.clock()
for _ = 1, 200 do
	Rogue.near(x, z, t, 176)
end
out.nearUs = (os.clock() - t0) / 200 * 1e6
out.waves = Rogue.near(x, z, t, 176)
t0 = os.clock()
for i = 1, 20000 do
	Rogue.sampleNear(x + (i %% 13) * 32 - 192, z + (i %% 11) * 32 - 160, t)
end
out.sampleNearNs = (os.clock() - t0) / 20000 * 1e9
t0 = os.clock()
for i = 1, 20000 do
	Swell.height(x + (i %% 13) * 3, z + (i %% 7) * 3, t + i * 1e-5)
end
out.heightNs = (os.clock() - t0) / 20000 * 1e9
local dts = {}
local conn = game:GetService("RunService").Heartbeat:Connect(function(dt)
	table.insert(dts, dt * 1000)
end)
task.wait(3)
conn:Disconnect()
table.sort(dts)
out.frameP50 = dts[math.ceil(#dts * 0.5)]
out.frameP95 = dts[math.ceil(#dts * 0.95)]
out.frames = #dts
return game:GetService("HttpService"):JSONEncode(out)
"""


def parse(text: str) -> dict:
    a, b = text.find("{"), text.rfind("}")
    return json.loads(text[a:b + 1]) if a >= 0 else {}


def main() -> None:
    only_droplets = "droplets" in sys.argv[1:]
    os.makedirs(SHOTS, exist_ok=True)
    results: dict = {"date": time.strftime("%Y-%m-%d %H:%M")}
    with S.Studio() as s:
        print(s.play(True), flush=True)
        try:
            first: dict = {}
            deadline = time.time() + 60
            while time.time() < deadline and not first.get("DebugPosition"):
                time.sleep(1)
                try:
                    first = parse(s.run(READ, "Client"))
                except Exception:  # noqa: BLE001
                    pass
            if not first.get("DebugPosition"):
                raise SystemExit("no shark")
            # Deep open water (the seabed 112 studs down all round), facing −z.
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("DevTeleportCommand", '
                  'CFrame.lookAt(Vector3.new(0, -6, -768), Vector3.new(0, -6, -868)))', "Client")
            time.sleep(2.5)
            first = parse(s.run(READ, "Client"))
            p = first["DebugPosition"]
            f = first["DebugForward"]
            length = (f[0] ** 2 + f[2] ** 2) ** 0.5 or 1
            fx, fz = f[0] / length, f[2] / length
            print("shark at", p, "heading", fx, fz, flush=True)

            if only_droplets:
                leap(s, results, fx, fz)
                return
            # The camera 110 studs back and 40 up, looking past the shark; no wave yet.
            s.run(CAMERA % (p[0], p[2], fx, fz, 90, 25, 9, 40, 6), "Client")
            time.sleep(1)
            results["before"] = parse(s.run(TIMING % (p[0], p[2]), "Client"))
            print("before", results["before"], flush=True)
            s.shot(os.path.join(SHOTS, "00_calm.png"))

            # The wave peaks 40 studs ahead of the shark, running back towards it and the camera.
            now = parse(s.run(READ, "Client"))["now"]
            peak = now + LEAD
            fx0, fz0 = p[0] + fx * 40, p[2] + fz * 40
            s.run('workspace:SetAttribute("DevRogue", "%f %f %f %f %f")' % (fx0, fz0, -fx, -fz, peak), "Server")
            results["wave"] = {"x": fx0, "z": fz0, "dirX": -fx, "dirZ": -fz, "peak": peak}
            for tau in (-12, -8, -5, -3, -1.5, 0, 2, 4, 7):
                while parse(s.run(READ, "Client"))["now"] < peak + tau - 0.05:
                    time.sleep(0.05)
                name = "%s_%+.1fs.png" % ("rogue", tau)
                s.shot(os.path.join(SHOTS, name.replace("+", "p").replace("-", "m")))
                print("  shot", name, flush=True)
                if tau == 0:
                    results["peak"] = parse(s.run(TIMING % (p[0], p[2]), "Client"))
                    print("peak", results["peak"], flush=True)
            # A side view of the next crest, low over the water.
            s.run(CAMERA % (p[0], p[2], fx, fz, -40, 170, 6, -40, 8), "Client")
            time.sleep(0.4)
            s.shot(os.path.join(SHOTS, "rogue_side.png"))
            s.run('workspace:SetAttribute("DevRogue", nil)', "Server")
            leap(s, results, fx, fz)
        finally:
            print(s.play(False), flush=True)
            with open(os.path.join(HERE, "results", "bay-droplets.json" if only_droplets else "bay.json"), "w",
                      encoding="utf-8") as fh:
                json.dump(results, fh, indent=1)
            print(json.dumps(results, indent=1))


def leap(s: S.Studio, results: dict, fx: float, fz: float) -> None:
    if True:
        if True:
            # A leap: stick forward, the camera pitched up, boost, then let it fall back in.
            s.run('game:GetService("RunService"):UnbindFromRenderStep("TestCam")', "Client")
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("DevInfiniteBoost", true)', "Client")
            s.run("%s.Move:Fire(Vector2.new(0, 1))" % ACTIONS, "Client")
            time.sleep(1.5)
            s.run("%s.Look:Fire(Vector2.new(0, 1))" % ACTIONS, "Client")
            time.sleep(0.5)
            s.run("%s.Look:Fire(Vector2.new(0, 0))" % ACTIONS, "Client")
            s.run("%s.Boost:Fire(true)" % ACTIONS, "Client")
            air = None
            deadline = time.time() + 10
            while time.time() < deadline:
                r = parse(s.run(READ, "Client"))
                if r.get("DebugAirborne"):
                    air = r
                    break
                time.sleep(0.2)
            s.run("%s.Boost:Fire(false)" % ACTIONS, "Client")
            s.run("%s.Move:Fire(Vector2.new(0, 0))" % ACTIONS, "Client")
            results["leap"] = air is not None
            most = 0
            if air:
                deadline = time.time() + 8
                landed = False
                shots = 0
                while time.time() < deadline and shots < 3:
                    r = parse(s.run(READ, "Client"))
                    if not r.get("DebugAirborne"):
                        landed = True
                    if landed and r.get("droplets", 0) > 0:
                        most = max(most, r["droplets"])
                        q = r["DebugPosition"]
                        s.run(CAMERA % (q[0], q[2], fx, fz, 45, 20, 16, 0, 6), "Client")
                        time.sleep(0.1)
                        shots += 1
                        s.shot(os.path.join(SHOTS, "droplets_%d.png" % shots))
                    time.sleep(0.05)
            results["dropletsInFlight"] = most
            out = s.console()
            results["errors"] = [l for l in out.splitlines() if "error" in l.lower() and "rbxassetid" not in l][-8:]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
