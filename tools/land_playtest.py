"""Plays the game in Studio and checks sharks on land (wiki/systems/shark-movement.md, On land): dropped on a beach a
shark lies level on its belly and stays put, carried by the ragdoll of its own body (since 2026-11-14), upright and
sunk into nothing; pushing the stick it flops forward, its body bending, staying upright, without spinning; a Boost
press jumps; it flops back into the water and swims, the ragdoll gone; and a leap onto the beach lands it on its belly. Side shots of it mid-hop go to
tools/shots/, and each check prints PASS or FAIL.

    python tools/land_playtest.py Place1    the map prototype's place with the test tank (its MapData.LANDMARKS.Beach)

It drives the game like tools/eat_playtest.py: the Swim context's actions, the dev panel's DevTeleportCommand, and the
Debug attributes the game writes in Studio.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eat_playtest import ME, SWIM, Driver, check, results, wait_until  # noqa: E402

# Since 2026-11-13 the engine moves a shark on land (its gravity, collisions and grip: wiki/systems/shark-movement.md,
# On land), which the ree emulator doesn't: offline, what needs it is noted, not checked. Studio checks it.
OFFLINE = bool(os.environ.get("SE_OFFLINE"))


def engine_check(name: str, ok: bool, detail: str = ""):
    if OFFLINE:
        print("NOTE %s: the engine's physics, checked in Studio only (offline %s)" % (name, "would pass" if ok else detail))
    else:
        check(name, ok, detail)
from studio import Studio, script_errors  # noqa: E402

SHOTS = os.path.join(HERE, "shots")

READ = """local p = %s
local out = {}
for _, k in {"DebugOnLand", "DebugAirborne", "DebugPosition", "DebugUp", "DebugForward", "DebugSpin"} do
	local v = p:GetAttribute(k)
	if typeof(v) == "Vector3" then v = {v.X, v.Y, v.Z} end
	out[k] = v
end
return game:GetService("HttpService"):JSONEncode(out)""" % ME

# Read from the source text: since Studio's 2026-11-04 update its MCP can't require modules.
BEACH = """local folder = game:GetService("ReplicatedStorage").Shared:FindFirstChild("Map")
local module = folder and folder:FindFirstChild("MapData")
local x, y, z
if module then
	x, y, z = string.match(module.Source, "Beach = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%)")
end
return if x then x .. "," .. y .. "," .. z else "none"
"""


# The ragdoll (SharkRagdoll): whether it's in the world, its pieces, how deep the deepest body's joint is under the
# ground's top below it, the Chest's up, and the bend between the Head and the Tail (their snout-ward axes, the parts'
# -LookVector: the rig's +Z).
RAGDOLL = """local p = %s
local out = { state = p:GetAttribute("DebugRagdoll") }
local folder = workspace:FindFirstChild("SharkRagdoll")
out.on = folder ~= nil
if folder then
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld") }
	out.parts = 0
	out.sunk = -math.huge
	for _, part in folder:GetChildren() do
		if part:IsA("BasePart") then
			out.parts += 1
			local hit = workspace:Raycast(part.Position + Vector3.new(0, 30, 0), Vector3.new(0, -60, 0), params)
			if hit then
				out.sunk = math.max(out.sunk, hit.Position.Y - part.Position.Y)
			end
		end
	end
	local chest, head, tail = folder:FindFirstChild("Chest"), folder:FindFirstChild("Head"), folder:FindFirstChild("Tail")
	if chest then
		out.chestUp = chest.CFrame.UpVector.Y
	end
	if head and tail then
		local a, b = -head.CFrame.LookVector, -tail.CFrame.LookVector
		out.bend = math.deg(math.acos(math.clamp(a:Dot(b), -1, 1)))
	end
end
return game:GetService("HttpService"):JSONEncode(out)""" % ME


def ragdoll(d: Driver) -> dict:
    text = d.client(RAGDOLL)
    start = text.find("{")
    return json.loads(text[start:text.rfind("}") + 1]) if start >= 0 else {}


def read(d: Driver) -> dict:
    text = d.client(READ)
    start = text.find("{")
    return json.loads(text[start:text.rfind("}") + 1]) if start >= 0 else {}


def fire(d: Driver, action: str, value: str):
    d.client("%s.%s:Fire(%s)" % (SWIM, action, value))


def teleport(d: Driver, at: tuple, toward: tuple):
    d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
             % (ME, *at, *toward))


def side(d: Driver, name: str):
    """A shot from beside the shark, overriding the chase camera for a moment."""
    d.client("""game:GetService("RunService"):BindToRenderStep("TestCam", Enum.RenderPriority.Last.Value + 1, function()
	for _, m in workspace.Sharks:GetChildren() do
		local root = m:GetAttribute("OwnerUserId") == %s.UserId and m:FindFirstChild("Root")
		if root then
			local L = root.Size.Z / 0.9
			local at = root.Position
			workspace.CurrentCamera.CFrame = CFrame.lookAt(at + Vector3.new(1.6 * L, 0.5 * L, 0.6 * L), at)
		end
	end
end)""" % ME)
    time.sleep(0.12)
    try:
        print("  shot", d.s.shot(os.path.join(SHOTS, name + ".png")), flush=True)
    except Exception as e:  # noqa: BLE001
        print("  shot failed", e)
    d.client('game:GetService("RunService"):UnbindFromRenderStep("TestCam")')


def watch(d: Driver, seconds: float) -> list[dict]:
    out = []
    end = time.time() + seconds
    while time.time() < end:
        out.append(read(d))
        time.sleep(0.1)
    return out


def run(s: Studio, d: Driver):
    me = wait_until(lambda: (lambda m: m if m.get("Length") else None)(d.mine()), 40, 1)
    check("the shark arrives", bool(me))
    if not me:
        return
    d.user_id = me["userId"]
    beach = d.client(BEACH).strip().split()[-1]
    if "," not in beach:
        check("the map has a beach (MapData.LANDMARKS.Beach)", False, beach)
        return
    bx, by, bz = [float(v) for v in beach.split(",")]

    # Dropped on the beach, facing the water (north, -Z).
    teleport(d, (bx, by + 3, bz + 22), (bx, by + 3, bz - 6))
    time.sleep(2)
    r = read(d)
    check("dropped on the beach it's on land, on its belly", r.get("DebugOnLand") is True
          and r["DebugUp"][1] > 0.95 and abs(r["DebugForward"][1]) < 0.05, json.dumps(r))
    still = watch(d, 1.0)
    moved = max(abs(a["DebugPosition"][2] - still[0]["DebugPosition"][2]) for a in still)
    check("with the stick let go it stays put", moved < 0.3, "moved %.2f" % moved)
    rag = ragdoll(d)
    length = me["Length"]
    engine_check("on land the ragdoll of its own body carries it", rag.get("on") is True and (rag.get("parts") or 0) >= 13
                 and rag.get("state") == "on", json.dumps(rag))
    engine_check("lying there it's upright and no body sinks into the ground",
                 (rag.get("chestUp") or 0) > 0.85 and (rag.get("sunk") if rag.get("sunk") is not None else 9) < 0.05 * length,
                 json.dumps(rag))
    side(d, "land_01_lying")

    # Hopping towards the water.
    fire(d, "Move", "Vector2.new(0, 1)")
    samples: list[dict] = []
    bodies: list[dict] = []
    for k in range(4):
        samples += watch(d, 0.35)
        bodies.append(ragdoll(d))
        side(d, "land_02_hop_%d" % k)
    end = time.time() + 1.0
    while time.time() < end:
        samples.append(read(d))
        bodies.append(ragdoll(d))
    fire(d, "Move", "Vector2.new(0, 0)")
    bends = [b.get("bend") or 0 for b in bodies if b.get("on")]
    ups = [b.get("chestUp") or 0 for b in bodies if b.get("on")]
    engine_check("flopping, its body bends and it stays upright", bends and max(bends) > 8 and min(ups) > 0.6,
                 "bend up to %.1f deg, chest up at least %.2f over %d looks" % (max(bends or [0]), min(ups or [0]),
                                                                               len(bends)))
    land = [x for x in samples if x.get("DebugOnLand")]
    ys = [x["DebugPosition"][1] for x in land] or [0]
    zs = [x["DebugPosition"][2] for x in samples]
    upright = min(x["DebugUp"][1] for x in land) if land else 0
    spin = max(abs(x.get("DebugSpin") or 0) for x in samples)
    engine_check("pushing the stick it hops forward, on its belly, without spinning",
          zs[-1] < zs[0] - 5 and max(ys) - min(ys) > 0.5 and upright > 0.95 and spin == 0,
          "z %.1f -> %.1f, hop %.2f, up %.3f, spin %s" % (zs[0], zs[-1], max(ys) - min(ys), upright, spin))

    # A Boost press jumps (since 2026-11-13; until then Boost held made each hop twice as big): about half its length
    # up, 6 studs at the least, even pressed mid-hop, as it touches down.
    fire(d, "Boost", "true")
    big = watch(d, 1.2)
    fire(d, "Boost", "false")
    rise = max(x["DebugPosition"][1] for x in big) - min(x["DebugPosition"][1] for x in big)
    engine_check("a Boost press jumps", rise > 3.5, "rose %.2f" % rise)

    # Hopping on until it's back in the water, swimming.
    fire(d, "Move", "Vector2.new(0, 1)")
    wet = wait_until(lambda: (lambda x: x if x.get("DebugOnLand") is False else None)(read(d)), 15, 0.2)
    fire(d, "Move", "Vector2.new(0, 0)")
    time.sleep(1)
    r = read(d)
    engine_check("it hops off the beach into the water and swims", bool(wet) and r.get("DebugOnLand") is False
          and r["DebugPosition"][1] < 1, json.dumps(r))
    rag = ragdoll(d)
    engine_check("back in the water the ragdoll is gone", rag.get("on") is False and rag.get("state") in ("off", None)
                 or (rag.get("state") or "").startswith("ready"), json.dumps(rag))
    side(d, "land_03_back_in_water")

    # A leap onto the beach: swim at it, pitch the camera up and boost.
    teleport(d, (bx, -10, bz - 96), (bx, -10, bz))
    time.sleep(1.5)
    fire(d, "Move", "Vector2.new(0, 1)")
    time.sleep(0.8)
    fire(d, "Look", "Vector2.new(0, 1)")
    time.sleep(0.3)
    fire(d, "Look", "Vector2.new(0, 0)")
    fire(d, "Boost", "true")
    ashore = wait_until(lambda: (lambda x: x if x.get("DebugOnLand") else None)(read(d)), 10, 0.1)
    fire(d, "Boost", "false")
    time.sleep(1.5)
    fire(d, "Move", "Vector2.new(0, 0)")
    time.sleep(1)
    r = read(d)
    check("a leap onto the beach lands it on its belly", bool(ashore)
          and r.get("DebugOnLand") is True and r["DebugUp"][1] > 0.95, json.dumps(r))
    side(d, "land_04_ashore")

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
