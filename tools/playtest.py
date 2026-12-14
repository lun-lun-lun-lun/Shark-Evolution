"""Plays the game in Studio and drives a shark through the movement: cruising, swimming, a dash and a
held boost, camera-relative turns, a leap with flips and spins, reset, and the server pulling back a
teleport. It reads the shark's numbers from the Debug* attributes SharkController writes in Studio,
screenshots each stop into tools/shots/, prints a PASS/FAIL line per check and stops play.

    python tools/playtest.py          open SharkEvolution.rbxl in Studio first (see AGENTS.md, Commands)
    python tools/playtest.py keep     leave Studio in play mode afterwards

Input goes in through the Input Action System's actions (InputAction:Fire, which is deprecated but is
the only way in from outside the game's scripts), so it exercises the same path a keyboard does.
Play mode lasts only as long as one Studio MCP connection, so everything runs in one session.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from studio import Studio, script_errors  # noqa: E402

SHOTS = os.path.join(HERE, "shots")

# The Swim context lives under the game's client script: Client in the game's place, SharkClient where
# prototypes/map/tools/game.py installed the game (Place1 and its copies).
ACTIONS = (
    '(function() for _, c in game:GetService("Players").LocalPlayer.PlayerScripts:GetChildren() do '
    'local s = c:FindFirstChild("Swim") if s then return s end end end)()'
)

READ = """
local p = game:GetService("Players").LocalPlayer
local out = {}
for _, k in {"DebugSpeed", "DebugAirborne", "DebugBoosting", "DebugMeter", "DebugPosition", "DebugForward", "DebugUp", "DebugSpin", "DebugSurge", "DebugRings"} do
	local v = p:GetAttribute(k)
	if typeof(v) == "Vector3" then
		v = {v.X, v.Y, v.Z}
	end
	out[k] = v
end
local cam = workspace.CurrentCamera.CFrame
out.CamLook = {cam.LookVector.X, cam.LookVector.Y, cam.LookVector.Z}
return game:GetService("HttpService"):JSONEncode(out)
"""

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = ""):
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + ("  (" + detail + ")" if detail else ""))


class Driver:
    def __init__(self, s: Studio):
        self.s = s

    def client(self, code: str) -> str:
        return self.s.run(code, "Client")

    def server(self, code: str) -> str:
        return self.s.run(code, "Server")

    def read(self) -> dict:
        text = self.client(READ)
        start = text.find("{")
        return json.loads(text[start:text.rfind("}") + 1]) if start >= 0 else {}

    def fire(self, action: str, value: str):
        self.client("%s.%s:Fire(%s)" % (ACTIONS, action, value))

    def move(self, x: float, y: float):
        self.fire("Move", "Vector2.new(%f, %f)" % (x, y))

    def look(self, x: float, y: float):
        self.fire("Look", "Vector2.new(%f, %f)" % (x, y))

    def boost(self, held: bool):
        self.fire("Boost", "true" if held else "false")

    def shot(self, name: str):
        try:
            print("  shot", self.s.shot(os.path.join(SHOTS, name + ".png")))
        except Exception as e:  # noqa: BLE001
            print("  shot failed", name, e)

    def side_shot(self, name: str):
        """A shot from beside the shark, overriding the chase camera for a moment."""
        self.client("""
local p = game:GetService("Players").LocalPlayer
game:GetService("RunService"):BindToRenderStep("TestCam", Enum.RenderPriority.Last.Value + 1, function()
	for _, m in workspace.Sharks:GetChildren() do
		local root = m:GetAttribute("OwnerUserId") == p.UserId and m:FindFirstChild("Root")
		if root then
			local L = root.Size.Z / 0.9
			local at = root.Position
			workspace.CurrentCamera.CFrame = CFrame.lookAt(at + Vector3.new(1.6 * L, 0.3 * L, 0.4 * L), at)
		end
	end
end)""")
        time.sleep(0.15)
        self.shot(name)
        self.client('game:GetService("RunService"):UnbindFromRenderStep("TestCam")')

    def watch(self, seconds: float, every: float = 0.15) -> list[dict]:
        samples = []
        end = time.time() + seconds
        while time.time() < end:
            samples.append(self.read())
            time.sleep(every)
        return samples


def wait_for_shark(d: Driver, timeout: float = 30) -> dict:
    end = time.time() + timeout
    while time.time() < end:
        try:
            r = d.read()
            if r.get("DebugPosition"):
                return r
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    return {}


# Every speed ring: its middle, the way through and its radius.
RINGS = """
local out = {}
local folder = workspace:FindFirstChild("SpeedRings")
if folder then
	for _, m in folder:GetChildren() do
		local p = m:GetPivot()
		table.insert(out, { p.Position.X, p.Position.Y, p.Position.Z, p.LookVector.X, p.LookVector.Y, p.LookVector.Z,
			m:GetAttribute("Radius") })
	end
end
return game:GetService("HttpService"):JSONEncode(out)
"""


def main(argv: list[str]):
    keep = "keep" in argv
    with Studio() as s:
        d = Driver(s)
        print(s.play(True))
        time.sleep(6)
        first = wait_for_shark(d)
        check("the shark arrives and swims", bool(first), json.dumps(first)[:200])
        if not first:
            print(s.console()[-3000:])
            return

        # Cruise with everything let go.
        time.sleep(2.5)
        r = d.read()
        check("lets go: stays still (no swimming without the stick)", r["DebugSpeed"] <= 1, "speed %s" % r["DebugSpeed"])
        d.shot("01_cruise")

        # Full stick forward.
        d.move(0, 1)
        time.sleep(2.5)
        r = d.read()
        check("full stick: swims at about 30 studs/s", 27 <= r["DebugSpeed"] <= 32, "speed %s" % r["DebugSpeed"])

        # A Boost press dashes; holding keeps boosting and drains the meter (with Studio's infinite boost off).
        d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevInfiniteBoost", false)')
        d.boost(True)
        samples = d.watch(1.2, 0.05)
        top = max(x["DebugSpeed"] for x in samples)
        check("Boost press: dashes past 60 studs/s", top > 60, "top %s" % top)
        d.shot("02_boost")
        time.sleep(1.0)
        r = d.read()
        check("Boost held: about 54 studs/s and boosting", 49 <= r["DebugSpeed"] <= 59 and r["DebugBoosting"], json.dumps(r)[:160])
        check("Boost held: the meter drains", r["DebugMeter"] < 0.7, "meter %s" % r["DebugMeter"])
        d.boost(False)
        time.sleep(1.5)

        # Turn the camera right with the Look action; with the stick forward the shark follows it.
        before = d.read()
        d.look(1, 0)
        time.sleep(0.5)
        d.look(0, 0)
        time.sleep(1.5)
        r = d.read()
        f0, f1, cam = before["DebugForward"], r["DebugForward"], r["CamLook"]
        turned = f0[0] * f1[0] + f0[2] * f1[2]
        follows = f1[0] * cam[0] + f1[1] * cam[1] + f1[2] * cam[2]
        check("stick forward: swims where the camera looks", follows > 0.95 and turned < 0.9, "dot(cam)=%.3f dot(before)=%.3f" % (follows, turned))
        d.shot("03_turned")

        # Stick back: it turns round towards the camera, diving under through a half loop.
        d.move(0, -1)
        samples = d.watch(1.8, 0.03)
        r = d.read()
        f, cam = r["DebugForward"], r["CamLook"]
        facing = f[0] * cam[0] + f[1] * cam[1] + f[2] * cam[2]
        check("stick back: turns round to face the camera", facing < -0.8, "dot(cam)=%.3f" % facing)
        lowest = min(x["DebugForward"][1] for x in samples)
        check("stick back: dives under to turn round", lowest < -0.7, "lowest nose %.2f" % lowest)
        d.shot("04_facing_camera")

        # Pitch the camera up, swim up hard and leap.
        d.move(0, 1)
        time.sleep(1.2)
        d.look(0, 1)
        time.sleep(0.32)
        d.look(0, 0)
        d.boost(True)
        airborne = None
        end = time.time() + 6
        while time.time() < end:
            r = d.read()
            if r.get("DebugAirborne"):
                airborne = r
                break
            time.sleep(0.05)
        check("boosting upwards: leaps out of the water", airborne is not None, json.dumps(airborne)[:160] if airborne else "")
        if airborne:
            # In the air: stick up flips, stick right spins.
            d.move(0, 1)
            time.sleep(0.25)
            d.shot("05_flip")
            r = d.read()
            # Held right, the spin winds up, and the body curls into a wheel.
            d.move(1, 0)
            spins = []
            end = time.time() + 2.2
            shot = False
            while time.time() < end:
                x = d.read()
                if not x.get("DebugAirborne"):
                    break
                spins.append(abs(x.get("DebugSpin", 0)))
                if not shot and len(spins) > 1 and spins[-1] > 2.2 * 7.5:
                    d.side_shot("06_spin_wheel")
                    shot = True
                time.sleep(0.05)
            r2 = d.read()
            check("in the air: Move turns the shark", r["DebugForward"] != airborne["DebugForward"] and r2["DebugUp"] != r["DebugUp"], "")
            check("in the air: a held spin winds up", len(spins) > 3 and max(spins) > 2.2 * 7.5 and spins[-1] >= spins[0],
                  "spin %s" % ["%.1f" % v for v in spins[::4]])
        d.move(0, 0)
        d.boost(False)
        landed = None
        end = time.time() + 6
        while time.time() < end:
            r = d.read()
            if not r.get("DebugAirborne"):
                landed = r
                break
            time.sleep(0.1)
        check("comes back down into the water", landed is not None, "")
        time.sleep(2)
        r = d.read()
        check("back in the water: rolls upright", r["DebugUp"][1] > 0.9, "up %s" % r["DebugUp"])
        d.shot("07_after_leap")

        # A speed ring: through one the shark surges past its top speed, and the server's check lets it.
        text = d.client(RINGS)
        rings = json.loads(text[text.find("["):text.rfind("]") + 1]) if "[" in text else []
        check("the server lays out speed rings in open water", len(rings) >= 4, "%d rings" % len(rings))
        if rings:
            # the ring nearest the start, swum through from 30 studs out
            s0 = first["DebugPosition"]
            ring = min(rings, key=lambda q: (q[0] - s0[0]) ** 2 + (q[1] - s0[1]) ** 2 + (q[2] - s0[2]) ** 2)
            c, a = ring[:3], ring[3:6]
            start = [c[k] - 30 * a[k] for k in range(3)]
            violations = d.server('return game:GetService("Players"):GetPlayers()[1]:GetAttribute("MovementViolations")')
            before_v = (violations.split() or ["0"])[-1]
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevTeleportCommand", '
                     'CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
                     % (start[0], start[1], start[2], c[0], c[1], c[2]))
            time.sleep(1.5)
            d.shot("08_speed_ring_ahead")
            d.move(0, 1)
            reads = d.watch(2.5, 0.1)
            d.move(0, 0)
            passed = max((r.get("DebugRings") or 0) for r in reads)
            fastest = max(r["DebugSpeed"] for r in reads)
            surge = max((r.get("DebugSurge") or 1) for r in reads)
            check("through a speed ring: it surges past its top speed (78 studs/s)",
                  passed >= 1 and fastest > 90 and surge > 1.3,
                  "rings %s, fastest %.1f, surge %.2f" % (passed, fastest, surge))
            time.sleep(1.5)
            violations = d.server('return game:GetService("Players"):GetPlayers()[1]:GetAttribute("MovementViolations")')
            after_v = (violations.split() or ["0"])[-1]
            check("and the server's speed check lets it", after_v == before_v,
                  "violations %s before, %s after" % (before_v, after_v))
            d.shot("08_speed_ring")

        # Reset puts it back at the start.
        d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevResetCommand", os.clock())')
        time.sleep(1.5)
        r = d.read()
        p = r["DebugPosition"]
        # Back where it first arrived: the dev world's start, or the map's (Place1 and its copies).
        s0 = first["DebugPosition"]
        check("reset: back at the start", abs(p[0] - s0[0]) < 20 and abs(p[2] - s0[2]) < 20 and abs(p[1] - s0[1]) < 20,
              "position %s, start %s" % (p, s0))

        # A client-side teleport (what an exploit would do) gets pulled back by the server.
        d.client("""
local p = game:GetService("Players").LocalPlayer
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then
		m.PrimaryPart.CFrame = m.PrimaryPart.CFrame + Vector3.new(3000, 0, 0)
	end
end
""")
        time.sleep(2)
        r = d.read()
        p = r["DebugPosition"]
        violations = d.server('return game:GetService("Players"):GetPlayers()[1]:GetAttribute("MovementViolations")').strip()
        # The jump reaches the server over a few frames, and the guard accepts those up to its burst, so the last good
        # position it pulls back to can be anywhere from the start out to DASH_SPEED 78 x CHECK_SPEED_SLACK 1.3 x
        # CHECK_BURST_SECONDS 6 = 608 studs, and the allowance refills as it arrives.
        count = violations.split()[-1] if violations else ""
        check("a 3,000-stud teleport is pulled back", abs(p[0] - s0[0]) <= 660 and count.isdigit() and int(count) >= 1,
              "position %s, violations %s" % (p, violations))

        # The server's output should be clean.
        errors = script_errors(s.console())
        check("no script errors in the output", not errors, json.dumps(errors[-6:]))

        if not keep:
            print(s.play(False))
    failed = [r for r in results if not r[1]]
    print("\n%d passed, %d failed" % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
