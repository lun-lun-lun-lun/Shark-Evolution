"""Plays the game in Studio and checks what a swimming shark leaves in the water (wiki/systems/swim-effects.md): no
ribbons at rest; ribbons off the fins when it swims, brighter when it boosts, with a burst where the boost starts;
bubbles from its jaws as it bites and from its rider's head; fewer ribbons at the lowest quality level; and none in
the air. Each check prints PASS or FAIL, and shots from behind and beside the shark go to tools/shots/.

    python tools/swimfx_playtest.py [window]     e.g. Test1, or a local copy's window; the default is the game's place

It drives the game like tools/eat_playtest.py (the Swim context's actions, the dev panel's attribute commands) and
reads the counts the effects write on the player in Studio (DebugFxRibbons, DebugFxStrength, DebugFxBursts,
DebugFxBites, DebugFxBreaths). Whether the ribbons and bubbles look right is for the shots and a person: this checks
they come and go when they should.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eat_playtest import ME, SWIM, Driver, check, results, wait_until  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

SHOTS = os.path.join(HERE, "shots")

READ = """local p = %s
local out = {}
for _, k in {"DebugFxRibbons", "DebugFxStrength", "DebugFxBursts", "DebugFxBites", "DebugFxBreaths", "DebugAirborne",
	"DebugSpeed", "DebugPosition", "DebugFxTrails"} do
	local v = p:GetAttribute(k)
	if typeof(v) == "Vector3" then v = {v.X, v.Y, v.Z} end
	out[k] = v
end
local holder = workspace:FindFirstChild("SwimFx")
out.holder = holder ~= nil
local riders = workspace:FindFirstChild("Riders")
out.riders = riders and #riders:GetChildren() or 0
return game:GetService("HttpService"):JSONEncode(out)""" % ME

# A camera held behind and beside the shark for a shot, in body lengths.
SIDE = """
local p = %s
game:GetService("RunService"):BindToRenderStep("FxShot", Enum.RenderPriority.Last.Value + 1, function()
	for _, m in workspace.Sharks:GetChildren() do
		local root = m:GetAttribute("OwnerUserId") == p.UserId and m:FindFirstChild("Root")
		if root then
			local L = root.Size.Z / 0.9
			local frame = root.CFrame
			local eye = frame.Position + frame.RightVector * (1.4 * L) + frame.UpVector * (0.5 * L) - frame.LookVector * (1.8 * L)
			workspace.CurrentCamera.CFrame = CFrame.lookAt(eye, frame.Position)
		end
	end
end)
return "held"
""" % ME
RELEASE = 'game:GetService("RunService"):UnbindFromRenderStep("FxShot") return "released"'


def read(d: Driver) -> dict:
    text = d.client(READ)
    start = text.find("{")
    return json.loads(text[start:text.rfind("}") + 1]) if start >= 0 else {}


def fire(d: Driver, action: str, value: str):
    d.client("%s.%s:Fire(%s)" % (SWIM, action, value))


def side(d: Driver, name: str):
    d.client(SIDE)
    time.sleep(0.4)
    d.shot(name)
    d.client(RELEASE)


def run(s: Studio, d: Driver):
    first = wait_until(lambda: read(d).get("DebugPosition") and read(d), 150, 1) or {}
    check("the shark arrives, and the effects' holder is made", bool(first.get("holder")), json.dumps(first)[:200])
    if not first.get("holder"):
        return
    # Open water, a few lengths under the surface, heading along it.
    at = first["DebugPosition"]
    d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
             % (ME, at[0], -14, at[2], at[0], -14, at[2] - 100))
    d.client('%s:SetAttribute("DevInfiniteBoost", true)' % ME)
    time.sleep(2.5)
    rest = read(d)
    check("at rest under water: no ribbons", rest.get("DebugFxRibbons") == 0 and rest.get("DebugFxStrength") == 0, json.dumps(rest)[:200])

    fire(d, "Move", "Vector2.new(0, 1)")
    swim = wait_until(lambda: (lambda r: r.get("DebugFxRibbons", 0) >= 2 and r)(read(d)), 6, 0.2) or read(d)
    check("swimming: ribbons off its fins, faint", swim.get("DebugFxRibbons", 0) >= 2 and swim.get("DebugFxStrength") == 1,
          json.dumps(swim)[:200])
    trails = (swim.get("DebugFxTrails") or "").split(",")
    check("no ribbon off the first dorsal, in the middle of its back; one off the second",
          "Dorsal" not in trails and "Dorsal2" in trails, swim.get("DebugFxTrails"))
    side(d, "swimfx_01_swim")

    bursts = swim.get("DebugFxBursts") or 0
    fire(d, "Boost", "true")
    boost = wait_until(lambda: (lambda r: r.get("DebugFxStrength") == 3 and r)(read(d)), 5, 0.1) or read(d)
    check("boosting: the ribbons are bright, and a burst marks where it started",
          boost.get("DebugFxStrength") == 3 and (boost.get("DebugFxBursts") or 0) > bursts, json.dumps(boost)[:200])
    time.sleep(0.3)
    side(d, "swimfx_02_boost")
    fire(d, "Boost", "false")

    bites = read(d).get("DebugFxBites") or 0
    d.client('%s:SetAttribute("DevPlayMove", "bite#%d")' % (ME, int(time.time())))
    bitten = wait_until(lambda: (lambda r: (r.get("DebugFxBites") or 0) > bites and r)(read(d)), 4, 0.1) or read(d)
    check("a bite lets bubbles go from its jaws", (bitten.get("DebugFxBites") or 0) > bites, json.dumps(bitten)[:200])

    now = read(d)
    if now.get("riders", 0) > 0:
        breath = wait_until(lambda: (lambda r: (r.get("DebugFxBreaths") or 0) > 0 and r)(read(d)), 14, 0.5) or read(d)
        check("its rider breathes out bubbles", (breath.get("DebugFxBreaths") or 0) > 0, json.dumps(breath)[:200])
    else:
        print("  (no rider drawn here: its breath isn't checked)", flush=True)

    # The lowest quality level: only the tail's lobes trail.
    d.server('workspace:SetAttribute("DevQuality", 3)')
    time.sleep(0.8)
    full = read(d)
    d.server('workspace:SetAttribute("DevQuality", 0)')
    time.sleep(1.0)
    low = read(d)
    d.server('workspace:SetAttribute("DevQuality", nil)')
    check("quality 0 trails from fewer fins than quality 3",
          0 < low.get("DebugFxRibbons", 0) <= 2 and full.get("DebugFxRibbons", 0) > low.get("DebugFxRibbons", 0),
          "quality 3: %s, quality 0: %s" % (full.get("DebugFxRibbons"), low.get("DebugFxRibbons")))

    # Up and out: nothing trails in the air.
    fire(d, "Look", "Vector2.new(0, 1)")
    time.sleep(0.32)
    fire(d, "Look", "Vector2.new(0, 0)")
    fire(d, "Boost", "true")
    air = wait_until(lambda: (lambda r: r.get("DebugAirborne") and r)(read(d)), 8, 0.05)
    if air:
        time.sleep(0.25)
        up = read(d)
        if up.get("DebugAirborne"):
            check("in the air: no ribbons", up.get("DebugFxRibbons") == 0, json.dumps(up)[:200])
        else:
            print("  (back in the water before the air could be read)", flush=True)
        d.shot("swimfx_03_air")
    else:
        check("boosting upwards: leaps out of the water", False, json.dumps(read(d))[:200])
    fire(d, "Boost", "false")
    fire(d, "Move", "Vector2.new(0, 0)")
    time.sleep(1.5)

    errors = script_errors(s.console())
    check("no script errors", not errors, " | ".join(errors[:4]))


def main(argv: list[str]):
    name = argv[0] if argv else None
    with (Studio(name) if name else Studio()) as s:
        d = Driver(s)
        print(s.play(True), flush=True)
        try:
            run(s, d)
        finally:
            print(s.play(False), flush=True)
    failed = [r for r in results if not r[1]]
    print("\n%d passed, %d failed" % (len(results) - len(failed), len(failed)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
