"""Plays the game in Studio and checks the chase camera: it stays upright however far Look turns it, zooms from first
person (out of your rider's head, its head hidden, your shark and its arms and legs drawn) out to MAX_DISTANCE, stays
out of the seabed, and shift lock locks the mouse to the middle of the screen. Screenshots go to tools/shots/camera_*.png; a PASS/FAIL line per check, then play stops.

    python tools/camera_playtest.py               SharkEvolution.rbxl open in Studio
    SE_STUDIO_NAME="Shark Playtest" python tools/camera_playtest.py      the game on the bay
    SE_STUDIO_NAME=Place1 python tools/camera_playtest.py                the game on the test tank

Zoom and shift lock go in through the dev panel's DevZoomCommand and DevShiftLockCommand attributes (Studio only),
since a playtest can't turn the mouse wheel or press Shift; Look goes in through its InputAction, as in playtest.py.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from playtest import ACTIONS, SHOTS, check, results, Driver, wait_for_shark  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

# Whether the map reaches the bay's deep open water. Asked on the server, which has all of a streamed map.
REACHES_BAY_SPOT = """
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace.Map }
return tostring(workspace:Raycast(Vector3.new(0, 50, -768), Vector3.new(0, -3000, 0), params) ~= nil)
"""

CAMERA = """
local p = game:GetService("Players").LocalPlayer
local cam = workspace.CurrentCamera.CFrame
local root
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then
		root = m:FindFirstChild("Root")
	end
end
local hidden, parts = 0, 0
local looks = workspace:FindFirstChild("SharkLooks")
if looks then
	for _, d in looks:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
			if d.LocalTransparencyModifier >= 0.99 then
				hidden += 1
			end
		end
	end
end
-- your rider: its head (and what's on it) and the rest of it, drawn or not
local head, headSize, headHidden, limbs, limbsShown
local riders = workspace:FindFirstChild("Riders")
if riders then
	for _, avatar in riders:GetChildren() do
		if avatar:GetAttribute("OwnerUserId") == p.UserId then
			local h = avatar:FindFirstChild("Head")
			if h and h:IsA("BasePart") then
				head = { h.Position.X, h.Position.Y, h.Position.Z }
				headSize = math.max(h.Size.X, h.Size.Y, h.Size.Z)
				headHidden = h.LocalTransparencyModifier >= 0.99
			end
			limbs, limbsShown = 0, 0
			for _, name in { "RightUpperArm", "LeftUpperArm", "RightUpperLeg", "LeftUpperLeg", "Right Arm", "Left Arm", "Right Leg", "Left Leg" } do
				local part = avatar:FindFirstChild(name)
				if part and part:IsA("BasePart") then
					limbs += 1
					if part.LocalTransparencyModifier < 0.99 then
						limbsShown += 1
					end
				end
			end
		end
	end
end
local uis = game:GetService("UserInputService")
local floor
if root then
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld") }
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -400, 0), params)
	floor = hit and hit.Position.Y
end
local out = {
	position = { cam.Position.X, cam.Position.Y, cam.Position.Z },
	look = { cam.LookVector.X, cam.LookVector.Y, cam.LookVector.Z },
	up = { cam.UpVector.X, cam.UpVector.Y, cam.UpVector.Z },
	right = { cam.RightVector.X, cam.RightVector.Y, cam.RightVector.Z },
	root = root and { root.Position.X, root.Position.Y, root.Position.Z },
	rootLook = root and { root.CFrame.LookVector.X, root.CFrame.LookVector.Y, root.CFrame.LookVector.Z },
	length = root and root.Parent:GetAttribute("Length"),
	hidden = hidden,
	parts = parts,
	head = head,
	headSize = headSize,
	headHidden = headHidden,
	limbs = limbs,
	limbsShown = limbsShown,
	mouse = uis.MouseBehavior.Name,
	icon = uis.MouseIcon,
	floor = floor,
}
return game:GetService("HttpService"):JSONEncode(out)
"""

BOOST_KEYS = """
local swim = %s
local keys = {}
for _, b in swim.Boost:GetChildren() do
	if b:IsA("InputBinding") then
		table.insert(keys, b.KeyCode.Name)
	end
end
return table.concat(keys, ",")
""" % ACTIONS


def read(d: Driver) -> dict:
    text = d.client(CAMERA)
    return json.loads(text[text.find("{"):text.rfind("}") + 1])


def dist(a, b) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def upright(c: dict) -> tuple[bool, str]:
    pitch = math.degrees(math.asin(max(-1, min(1, c["look"][1]))))
    ok = c["up"][1] > 0 and abs(c["right"][1]) < 1e-3 and abs(pitch) <= 80.5
    return ok, "pitch %.1f°, up.y %.3f, right.y %.4f" % (pitch, c["up"][1], c["right"][1])


def main(argv: list[str]):
    with Studio() as s:
        d = Driver(s)
        print(s.play(True))
        try:
            time.sleep(6)
            first = wait_for_shark(d)
            check("the shark arrives", bool(first))
            if not first:
                return

            # Deep open water on the map; in the dev world the start is open water already. The test tank stops at
            # -400: its spot is by the north edge, facing in, so the zoom's line out behind the shark crosses nothing.
            if "true" in d.client('return tostring(workspace:FindFirstChild("Map") ~= nil)'):
                at, face = ("-768", "-868") if "true" in d.server(REACHES_BAY_SPOT) else ("-300", "-200")
                d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevTeleportCommand", '
                         'CFrame.lookAt(Vector3.new(0, -6, %s), Vector3.new(0, -6, %s)))' % (at, face))
                time.sleep(3)

            # Look up hard for 1.5 s: the gamepad rate would turn it 270°, past straight up and over.
            d.look(0, 1)
            time.sleep(1.5)
            c = read(d)
            d.look(0, 0)
            ok, detail = upright(c)
            check("looking up as far as it goes: upright, pitch held at 80°", ok and c["look"][1] > 0.97, detail)
            d.shot("camera_up")
            d.look(0, -1)
            time.sleep(2.5)
            c = read(d)
            ok, detail = upright(c)
            check("looking down as far as it goes: upright, pitch held at −80°", ok and c["look"][1] < -0.97, detail)
            d.look(1, 0.4)
            time.sleep(1.5)
            c = read(d)
            d.look(0, 0)
            ok, detail = upright(c)
            check("turning and tilting at once: never rolls", ok, detail)

            # Zoom out as far as it goes, once the camera has swung back level behind the shark (pitched, the line out
            # would run into the seabed, and the camera would rightly stop there). The swing back waits 2.5 s, then
            # eases in.
            time.sleep(9)
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevZoomCommand", "1000 out")')
            time.sleep(1.5)
            c = read(d)
            far = dist(c["position"], c["root"])
            check("zooms out to about 1,000 studs", 900 < far < 1100, "%.0f studs from the shark" % far)
            d.shot("camera_far")

            # Zoom in as far as it goes: first person, out of your rider's head (the shark's eyes, the shark hidden,
            # with no rider). Put level first (a teleport snaps the camera to the shark's heading), as a player swims.
            r, f = c["root"], c["rootLook"]
            flat = math.hypot(f[0], f[2]) or 1.0
            ahead = (f[0] / flat, f[2] / flat)
            teleport = ('game:GetService("Players").LocalPlayer:SetAttribute("DevTeleportCommand", '
                        'CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))')
            d.client(teleport % (r[0], r[1], r[2], r[0] + ahead[0], r[1], r[2] + ahead[1]))
            time.sleep(1)
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevZoomCommand", "0.00001 in")')
            time.sleep(1)
            c = read(d)
            L = c["length"] or 7.9
            near = dist(c["position"], c["root"])
            if c.get("head"):
                eye = dist(c["position"], c["head"])
                check("zooms into first person, at your rider's eyes", eye < 0.6 * c["headSize"] and near < L,
                      "%.2f studs from its head (%.2f across), %.2f from the shark's root, length %.1f"
                      % (eye, c["headSize"], near, L))
                check("in first person your shark is drawn", c["hidden"] == 0,
                      "%d of %d drawn parts hidden" % (c["hidden"], c["parts"]))
                check("and your rider's head is hidden, its arms and legs drawn",
                      c["headHidden"] and c["limbs"] > 0 and c["limbsShown"] == c["limbs"],
                      "head hidden %s, %d of %d limbs drawn" % (c["headHidden"], c["limbsShown"], c["limbs"]))
            else:
                check("zooms into first person, at the shark's head (no rider)", near < 0.5 * L,
                      "%.2f studs from the root, length %.1f" % (near, L))
                check("in first person with no rider your shark is hidden", c["hidden"] > 0,
                      "%d of %d drawn parts hidden" % (c["hidden"], c["parts"]))
            d.shot("camera_first_person")
            # looking down (the camera alone, about 40°): the rider's own arms and legs and the shark's head
            d.look(0, -1)
            time.sleep(0.2)
            d.look(0, 0)
            time.sleep(0.5)
            d.shot("camera_first_person_down")
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevZoomCommand", "1.2 exit")')
            time.sleep(1.5)
            c = read(d)
            out = dist(c["position"], c["root"])
            check("one step out leaves first person", 0.4 * L < out < 1.2 * L and c["hidden"] == 0
                  and not c.get("headHidden"),
                  "%.2f studs from the root, %d parts hidden, rider's head hidden %s"
                  % (out, c["hidden"], c.get("headHidden")))
            # Back to the default distance: 0.6 lengths out times this is 2.4 lengths plus 6 studs.
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevZoomCommand", "%f back")'
                     % ((2.4 * L + 6) / (0.6 * L)))
            time.sleep(1)

            # Down by the seabed, looking up: the camera would sit under the floor.
            c = read(d)
            if c.get("floor") is not None:
                r = c["root"]
                d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevTeleportCommand", '
                         'CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
                         % (r[0], c["floor"] + 2.5, r[2], r[0], c["floor"] + 2.5, r[2] - 100))
                time.sleep(3)
                d.look(0, 1)
                time.sleep(0.6)
                d.look(0, 0)
                time.sleep(0.3)
                c = read(d)
                floor = c.get("floor")
                check("by the seabed looking up: the camera stays above the floor",
                      floor is not None and c["position"][1] > floor + 0.3,
                      "camera y %.2f, floor %s, shark y %.2f" % (c["position"][1], floor, c["root"][1]))
                d.shot("camera_seabed")
            else:
                check("by the seabed looking up: the camera stays above the floor", False, "no seabed found")

            # Held, the camera stays where it's put; let go, it waits FOLLOW_DELAY (2.5 s) before swinging back. Shift
            # lock stands in for a finger held still, which a playtest can't do.
            d.look(1, 0)
            time.sleep(0.5)
            d.look(0, 0)
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevShiftLockCommand", true)')
            before = read(d)
            time.sleep(5)
            held = read(d)
            same = sum(x * y for x, y in zip(before["look"], held["look"]))
            check("held still, the camera doesn't swing back", same > 0.999, "dot(before, after 5 s) %.4f" % same)
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevShiftLockCommand", false)')
            time.sleep(1.8)
            early = read(d)
            same = sum(x * y for x, y in zip(held["look"], early["look"]))
            check("let go, it waits before swinging back", same > 0.995, "dot(held, 1.8 s after letting go) %.4f" % same)
            time.sleep(7)
            late = read(d)
            f = late["rootLook"]
            flat = math.hypot(f[0], f[2]) or 1
            cam = math.hypot(late["look"][0], late["look"][2]) or 1
            behind = (f[0] * late["look"][0] + f[2] * late["look"][2]) / (flat * cam)
            check("then it swings round behind the shark", behind > 0.9, "camera along the shark %.3f" % behind)

            # Shift lock.
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevShiftLockCommand", true)')
            time.sleep(0.5)
            c = read(d)
            check("shift lock locks the mouse to the middle", c["mouse"] == "LockCenter" and "MouseLocked" in c["icon"],
                  "%s, icon %s" % (c["mouse"], c["icon"]))

            def right_share(state: dict) -> float:
                away = [state["position"][k] - state["root"][k] for k in range(3)]
                right = sum(away[k] * state["right"][k] for k in range(3))
                behind = -sum(away[k] * state["look"][k] for k in range(3))
                return right / behind if behind > 1e-3 else 0.0

            pushed = right_share(c)
            check("shift lock pushes the camera right, as Roblox's does", 0.11 < pushed < 0.17,
                  "%.3f of its distance (Roblox's: 0.14)" % pushed)

            def right_studs(state: dict) -> float:
                return sum((state["position"][k] - state["root"][k]) * state["right"][k] for k in range(3))

            near = right_studs(c)
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevZoomCommand", "2.5 shifted")')
            time.sleep(1.2)
            zoomed = right_studs(read(d))
            check("by the same studs zoomed out", abs(zoomed - near) < 0.1 * max(abs(near), 0.1),
                  "%.2f studs at the default zoom, %.2f zoomed out 2.5 times" % (near, zoomed))
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevZoomCommand", "0.4 unshifted")')
            time.sleep(1)
            d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevShiftLockCommand", false)')
            time.sleep(0.8)
            c = read(d)
            check("shift lock off frees the mouse", c["mouse"] == "Default" and c["icon"] == "", "%s" % c["mouse"])
            check("and centres the camera again", abs(right_share(c)) < 0.02, "%.3f of its distance" % right_share(c))
            keys = d.client(BOOST_KEYS).strip()
            check("Boost is off Shift", "LeftShift" not in keys and "Space" in keys, keys)

            errors = script_errors(s.console())
            check("no script errors in the output", not errors, json.dumps(errors[-6:]))
        finally:
            print(s.play(False))
    failed = [r for r in results if not r[1]]
    print("\n%d passed, %d failed" % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
