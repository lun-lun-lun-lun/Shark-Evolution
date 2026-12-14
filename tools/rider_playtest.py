"""Plays the game in Studio and checks the rider (wiki/systems/riders.md): your own avatar appears on your shark's back,
sits on it, is posed every frame, and reacts as the shark swims, boosts (and rolls), turns and stops; it carries no
Animator or joint limits, nor does its template; as its shark grows it stays on its back and is seated again only
seldom; then the same ride in the other rig (Workspace's DevRiderRig, Studio only). Screenshots from beside, ahead,
above and close go to tools/shots/rider_*.png; a PASS/FAIL line per check, then play stops.

    SE_STUDIO_NAME=Test1 python tools/rider_playtest.py            the main place
    SE_STUDIO_NAME=Test1 python tools/rider_playtest.py R6          start in R6 (then R15)
    SE_STUDIO_NAME=Test1 python tools/rider_playtest.py shots       only the shots, no rig swap
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from playtest import check, results, Driver, wait_for_shark  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

READ_RIDER = """
local p = game:GetService("Players").LocalPlayer
local shark, root
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then
		shark, root = m, m:FindFirstChild("Root")
	end
end
local folder = workspace:FindFirstChild("Riders")
local avatar = folder and folder:FindFirstChildWhichIsA("Model")
local out = { riders = folder and #folder:GetChildren() or 0 }
if avatar and root then
	local hrp = avatar:FindFirstChild("HumanoidRootPart")
	local pelvis = avatar:FindFirstChild("LowerTorso") or avatar:FindFirstChild("Torso")
	local head = avatar:FindFirstChild("Head")
	local cf = root.CFrame
	local function rel(part)
		local v = cf:PointToObjectSpace(part.Position)
		return { v.X, v.Y, v.Z }
	end
	out.rig = avatar:GetAttribute("Rig")
	out.length = shark:GetAttribute("Length")
	out.hrp = hrp and rel(hrp)
	out.pelvis = pelvis and rel(pelvis)
	out.head = head and rel(head)
	local moved, joints = 0, 0
	for _, d in avatar:GetDescendants() do
		if d:IsA("Motor6D") or d:IsA("AnimationConstraint") then
			joints += 1
			local t = (d :: any).Transform
			if t and (t.Position.Magnitude > 1e-4 or math.abs(t.LookVector.Z + 1) > 1e-4 or math.abs(t.UpVector.Y - 1) > 1e-4) then
				moved += 1
			end
		end
	end
	out.joints, out.moved = joints, moved
	local parts = 0
	local colliding = {}
	-- what a rider's template comes without since 2026-11-21 (AvatarTrim's `posed`): an Animator, and the Avatar
	-- Joint Upgrade's BallSocketConstraints
	local extras = 0
	for _, d in avatar:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
			if d.CanCollide and d.CollisionGroup ~= "Avatars" then
				table.insert(colliding, d.Name)
			end
		elseif d:IsA("Animator") or d:IsA("BallSocketConstraint") then
			extras += 1
		end
	end
	out.parts = parts
	out.colliding = colliding
	out.extras = extras
	out.instances = #avatar:GetDescendants() + 1
	out.seats = avatar:GetAttribute("Seats")
	out.depth = root.Position.Y
	out.height = avatar:GetExtentsSize().Y
end
local templates = game:GetService("ReplicatedStorage"):FindFirstChild("RiderAvatars")
local template = templates and templates:FindFirstChild(tostring(p.UserId))
if template then
	local extras = 0
	for _, d in template:GetDescendants() do
		if d:IsA("Animator") or d:IsA("BallSocketConstraint") then
			extras += 1
		end
	end
	out.template = #template:GetDescendants() + 1
	out.templateExtras = extras
end
return game:GetService("HttpService"):JSONEncode(out)
"""

# A camera fixed to the shark's root: at `offset` (in its body lengths, in its frame: +X its right, +Y up, -Z ahead),
# looking at `target`.
CAMERA = """
local p = game:GetService("Players").LocalPlayer
game:GetService("RunService"):BindToRenderStep("RiderCam", Enum.RenderPriority.Last.Value + 1, function()
	for _, m in workspace.Sharks:GetChildren() do
		local root = m:GetAttribute("OwnerUserId") == p.UserId and m:FindFirstChild("Root")
		if root then
			local L = m:GetAttribute("Length") or 7.9
			local cf = root.CFrame
			workspace.CurrentCamera.CFrame = CFrame.lookAt(cf:PointToWorldSpace(Vector3.new(%f, %f, %f) * L),
				cf:PointToWorldSpace(Vector3.new(%f, %f, %f) * L), cf.UpVector)
		end
	end
end)"""

VIEWS = {
    "side": ((-1.0, 0.3, -0.25), (0, 0.12, -0.2)),
    "front": ((0.7, 0.35, -1.2), (0, 0.12, -0.2)),
    "above": ((-0.35, 1.0, 0.45), (0, 0.1, -0.2)),
    "close": ((-0.55, 0.28, -0.45), (0, 0.15, -0.2)),
    "behind": ((0.25, 0.45, 1.1), (0, 0.15, -0.3)),
}


def rider(d: Driver) -> dict:
    text = d.client(READ_RIDER)
    return json.loads(text[text.find("{"):text.rfind("}") + 1])


def view(d: Driver, name: str, shot: str, settle: float = 0.25):
    (ox, oy, oz), (tx, ty, tz) = VIEWS[name]
    d.client(CAMERA % (ox, oy, oz, tx, ty, tz))
    time.sleep(settle)
    d.shot(shot)
    d.client('game:GetService("RunService"):UnbindFromRenderStep("RiderCam")')


def wait_for_rider(d: Driver, rig: str | None, timeout: float = 40) -> dict:
    end = time.time() + timeout
    r: dict = {}
    while time.time() < end:
        try:
            r = rider(d)
            if r.get("hrp") and (rig is None or r.get("rig") == rig):
                return r
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    return r


def ride(d: Driver, label: str, rig: str | None, only_shots: bool) -> str | None:
    """Checks the rider through a ride; returns the rig it rode in."""
    r = wait_for_rider(d, rig)
    check("%s: a rider sits on your shark" % label, bool(r.get("hrp")), json.dumps(r))
    if not r.get("hrp"):
        return None
    L = r.get("length") or 7.9
    pelvis = r["pelvis"]
    # the seat is ahead of the root (towards the snout, -Z) and on top of the back (+Y)
    check("%s: it sits on top of the back, ahead of the middle" % label,
          pelvis[1] > 0.05 * L and pelvis[1] < 0.6 * L and -0.5 * L < pelvis[2] < 0.1 * L,
          "pelvis at %s, length %.1f" % (["%.2f" % v for v in pelvis], L))
    check("%s: its head is above its pelvis" % label, r["head"][1] > pelvis[1], "")
    check("%s: its joints are posed" % label, r.get("moved", 0) >= 4, "%s of %s joints moved" % (r.get("moved"), r.get("joints")))
    # A Humanoid turns its torso's collisions back on whatever CanCollide was set to, and a rider that collides shoves
    # the shark it sits in: an idle shark sank 4.6 studs a second under an R6 rider and rose 39 under an R15 one
    # (Studio, 2026-11-10), until riders went into the Avatars collision group. Only real physics shows the push:
    # offline nothing collides with a rider either way.
    check("%s: none of it can collide" % label, not r.get("colliding"), "collidable: %s" % r.get("colliding"))
    # Its Animator and its joints' limits went from the template (2026-11-21): every copy had been rid of them anyway.
    check("%s: neither it nor its template carries an Animator or joint limits" % label,
          r.get("extras") == 0 and r.get("templateExtras") == 0,
          "%s on the rider (%s instances), %s on its template (%s)"
          % (r.get("extras"), r.get("instances"), r.get("templateExtras"), r.get("template")))
    started = time.time()
    time.sleep(2.0)
    later = rider(d)
    rate = (later.get("depth", 0) - r.get("depth", 0)) / max(time.time() - started, 1e-3)
    check("%s: it doesn't push its shark: idle, the shark holds its depth" % label, abs(rate) < 0.5,
          "drifting %.2f studs a second" % rate)
    name = (rig or r.get("rig") or "rig").lower()
    for v in ("side", "front", "above", "close"):
        view(d, v, "rider_%s_%s_idle" % (name, v))
    if only_shots:
        pass
    # swim ahead
    d.move(0, 1)
    time.sleep(1.5)
    view(d, "side", "rider_%s_side_swim" % name, 0.05)
    # boost: the shark rolls; the rider holds on
    d.boost(True)
    time.sleep(0.25)
    view(d, "close", "rider_%s_close_boost_roll" % name, 0.0)
    time.sleep(0.6)
    view(d, "side", "rider_%s_side_boost" % name, 0.0)
    d.boost(False)
    # turn hard right
    d.move(1, 0.4)
    time.sleep(0.6)
    view(d, "behind", "rider_%s_behind_turn" % name, 0.0)
    view(d, "front", "rider_%s_front_turn" % name, 0.0)
    # stop
    d.move(0, 0)
    time.sleep(0.25)
    view(d, "side", "rider_%s_side_stopping" % name, 0.0)
    time.sleep(2)
    after = rider(d)
    check("%s: still seated after the ride" % label, bool(after.get("hrp")), json.dumps(after))
    return r.get("rig")


def press(d: Driver, name: str):
    """Presses one of the admin panel's buttons by its name (DevPanel's DevPanelPress)."""
    d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevPanelPress", %r)' % (name + "#" + str(time.time())))


def grow(d: Driver, label: str):
    """Grows the shark a fifth of its growth range (five or six growth steps of 4%) and back down a tenth, and checks
    the rider stays on its back and is seated again only seldom (RiderConfig.RESEAT_STEP): until 2026-11-21 it was
    seated again for every 1% the body moved, three times a step."""
    before = rider(d)
    if not before.get("hrp") or before.get("seats") is None:
        check("%s: the rider counts its seats (its avatar's Seats attribute)" % label, False, json.dumps(before))
        return
    press(d, "Grow")
    time.sleep(0.4)
    press(d, "Grow")
    time.sleep(3.0)
    grown = rider(d)
    L0, L1 = before.get("length") or 7.9, grown.get("length") or 7.9
    check("%s: its shark grew" % label, L1 > L0 * 1.1, "%.2f -> %.2f studs" % (L0, L1))
    # (a growth step is MAX_SCALE 3 over GROWTH_STEPS 28 of a length: EatConfig)
    steps = math.log(L1 / L0) / math.log(3 ** (1 / 28)) if L1 > L0 else 0.0
    seats = (grown.get("seats") or 0) - (before.get("seats") or 0)
    check("%s: growing %.1f steps seats it again seldom: no more than once for two steps and once for its avatar's size"
          % (label, steps), bool(grown.get("hrp")) and 0 <= seats <= steps / 2 + 2,
          "seated again %d times (three a step, before: about %d)" % (seats, round(3 * steps)))
    if grown.get("hrp"):
        pelvis = grown["pelvis"]
        check("%s: grown, it still sits on top of the back, ahead of the middle" % label,
              pelvis[1] > 0.05 * L1 and pelvis[1] < 0.6 * L1 and -0.5 * L1 < pelvis[2] < 0.1 * L1,
              "pelvis at %s, length %.1f" % (["%.2f" % v for v in pelvis], L1))
        check("%s: and has grown with it" % label, grown.get("height", 0) > before.get("height", 0),
              "%.2f -> %.2f studs tall" % (before.get("height", 0), grown.get("height", 0)))
    press(d, "Shrink")
    time.sleep(3.0)
    shrunk = rider(d)
    L2 = shrunk.get("length") or 7.9
    less = (shrunk.get("seats") or 0) - (grown.get("seats") or 0)
    back = math.log(L1 / L2) / math.log(3 ** (1 / 28)) if L1 > L2 > 0 else 0.0
    check("%s: shrinking %.1f steps seats it again seldom too" % (label, back),
          bool(shrunk.get("hrp")) and 0 <= less <= back / 2 + 2, "seated again %d times" % less)


def main(argv: list[str]):
    first = "R6" if "R6" in argv else None
    only_shots = "shots" in argv
    with Studio() as s:
        d = Driver(s)
        print(s.play(True))
        try:
            time.sleep(6)
            shark = wait_for_shark(d)
            check("the shark arrives", bool(shark))
            if not shark:
                return
            if first:
                d.server('workspace:SetAttribute("DevRiderRig", "R6")')
            # open water in the test tank
            if "true" in d.client('return tostring(workspace:FindFirstChild("Map") ~= nil)'):
                d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevTeleportCommand", '
                         'CFrame.lookAt(Vector3.new(0, -12, -300), Vector3.new(0, -12, -200)))')
                time.sleep(3)
            rode = ride(d, first or "your rig", first, only_shots)
            if not only_shots:
                grow(d, first or "your rig")
                other = "R15" if (first or rode) == "R6" else "R6"
                d.server('workspace:SetAttribute("DevRiderRig", "%s")' % other)
                time.sleep(2)
                ride(d, other, other, only_shots)
            errors = [e for e in script_errors(s.console()) if "Rider" in e or "Ride" in e or "SharkLooks" in e]
            check("no rider errors in the output", not errors, " | ".join(errors[:5]))
        finally:
            try:
                d.server('workspace:SetAttribute("DevRiderRig", nil)')
            except Exception:  # noqa: BLE001
                pass
            print(s.play(False))
    failed = [r for r in results if not r[1]]
    print("%d checks, %d failed" % (len(results), len(failed)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
