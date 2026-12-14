"""Captures animation for review. Plays the open Studio place, sets up the subject (your shark's species, the rider's
rig), and for each moment (idle, swim, boost, turn, roll, bite, cheer, hurt, impact, air) freezes every drawn shark and
rider mid-motion and shoots the frozen pose from several angles with the HUD hidden, plus the game's own camera as a
phone shows it. Then it stitches one contact sheet per moment and a slow-motion filmstrip per move, and writes an
index.md listing them all. Everything lands in tools/shots/review/<name>/. Stops play at the end, even on errors.

    python tools/offline.py .claude/skills/animation-review/scripts/capture.py --shots --map --name riders
    SE_STUDIO_NAME=Test1 python .claude/skills/animation-review/scripts/capture.py --name riders
    ... --rigs R6,R15 --species lemon-shark,great-white,whale-shark --moments idle,boost,turn --strips roll,impact
    ... --angles left,front,back,close --no-phone

Moments: idle swim boost turn roll bite cheer hurt impact air spin (default: all). Strips: roll bite cheer hurt impact
(default: roll, impact). Angles: left right front back top low close (default: left right front back top close).
Rigs: your own avatar's (default), R6, R15. Species: any player shark (default: whatever you spawn as).

The first line needs no Studio: the game plays in the ree emulator on the saved test tank, the session is recorded,
and ror draws every frame afterwards through the camera this script set (wiki/systems/offline-tools.md). It shows the
game's own meshes, poses and sea. The rider is the developer's own avatar as Studio built it once
(tools/avatar_pull.py; --avatar dummy for Roblox's default one, block for plain blocks), and the phone view is drawn
at an iPhone 14's shape with the game's HUD for that screen over it (tools/hud_overlay.py: stand-in numbers). The
second line plays the open Studio place and is Studio's own picture, with the live HUD at the window's size.

It drives the game through Studio-only attributes: Workspace's DevFreezeLooks and DevLookTimeScale (SharkLooks),
DevRiderRig (RiderService), and the player's DevSharkSpecies (SharkService), DevPlayMove (SharkLooks), DevRiderEvent
(RiderLooks) and DevTeleportCommand (the dev panel); input goes in through the game's InputActions (tools/playtest.py).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(HERE))

from playtest import Driver, wait_for_shark  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

import sheet  # noqa: E402

MOMENTS = ["idle", "swim", "boost", "turn", "roll", "bite", "cheer", "hurt", "impact", "air", "spin"]
STRIPS = ["roll", "impact"]
ANGLES = ["left", "right", "front", "back", "top", "close"]

# Camera offsets in the subject's frame (+X its right, +Y up, +Z behind), in units of its size, and where to look
# (the subject, raised by that share of its size). "close" is in units of the rider's height, the rest of the larger of
# the rider's height and 0.6 of the shark's length.
VIEWS = {
    "left": ((-1.55, 0.25, -0.05), 0.12),
    "right": ((1.55, 0.25, -0.05), 0.12),
    "front": ((-0.85, 0.4, -1.3), 0.12),
    "back": ((0.15, 0.7, 1.55), 0.12),
    "top": ((0.05, 1.8, 0.25), 0.0),
    "low": ((0.75, -0.55, -1.15), 0.12),
    "close": ((-0.95, 0.35, -0.75), 0.25),
}

FIND_SUBJECT = """
local p = game:GetService("Players").LocalPlayer
local shark, root
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then
		shark, root = m, m:FindFirstChild("Root")
	end
end
local rider
local riders = workspace:FindFirstChild("Riders")
if riders then
	for _, m in riders:GetChildren() do
		if m:GetAttribute("OwnerUserId") == p.UserId then
			rider = m
		end
	end
end
"""

READ = FIND_SUBJECT + """
local out = {}
if root then
	out.length = shark:GetAttribute("Length")
	out.species = shark:GetAttribute("Species")
end
if rider then
	out.rig = rider:GetAttribute("Rig")
	out.height = rider:GetExtentsSize().Y
	out.hrp = rider:FindFirstChild("HumanoidRootPart") ~= nil
end
return game:GetService("HttpService"):JSONEncode(out)
"""

CAMERA = FIND_SUBJECT + """
local RunService = game:GetService("RunService")
RunService:UnbindFromRenderStep("ReviewCam")
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld") or workspace.Terrain }
local offset, lift, close = Vector3.new(%f, %f, %f), %f, %s
RunService:BindToRenderStep("ReviewCam", Enum.RenderPriority.Last.Value + 1, function()
	if not root then
		return
	end
	local L = shark:GetAttribute("Length") or 7.9
	local hrp = rider and rider:FindFirstChild("HumanoidRootPart")
	local H = if rider then rider:GetExtentsSize().Y else 0.5 * L
	local size = if close then H else math.max(H, 0.6 * L)
	local at = if hrp then hrp.Position else root.Position + root.CFrame.UpVector * (0.3 * L)
	-- level with the horizon, facing where the shark heads, so leans and rolls read against the world
	local look = workspace:GetAttribute("ReviewLook") or root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.new(0, 0, -1)
	local frame = CFrame.lookAt(at, at + flat)
	local target = frame:PointToWorldSpace(Vector3.new(0, lift * size, 0))
	-- stop short of the map, as the game's camera does, so a wall never fills the shot
	local want = frame:PointToWorldSpace(offset * size)
	local hit = workspace:Raycast(target, want - target, params)
	if hit then
		want = hit.Position + (target - hit.Position).Unit * math.min(1, 0.1 * size)
	end
	workspace.CurrentCamera.CFrame = CFrame.lookAt(want, target, frame.UpVector)
end)
"""

UNBIND = 'game:GetService("RunService"):UnbindFromRenderStep("ReviewCam")'

HIDE_HUD = """
local gui = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
for _, g in gui:GetChildren() do
	if g:IsA("ScreenGui") and g.Enabled then
		g.Enabled = false
		g:SetAttribute("ReviewHidden", true)
	end
end
pcall(function() game:GetService("StarterGui"):SetCore("TopbarEnabled", false) end)
"""

SHOW_HUD = """
local gui = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
for _, g in gui:GetChildren() do
	if g:GetAttribute("ReviewHidden") then
		g.Enabled = true
		g:SetAttribute("ReviewHidden", nil)
	end
end
pcall(function() game:GetService("StarterGui"):SetCore("TopbarEnabled", true) end)
"""

# Where moments are shot: the test tank's pit (about 600 studs of water under it, so swimming never meets the seabed).
OPEN_WATER = "CFrame.lookAt(Vector3.new(-200, -45, -170), Vector3.new(-100, -45, -170))"


class Review:
    def __init__(self, s: Studio, out: Path, angles: list[str], phone: bool):
        self.s, self.d, self.out, self.angles, self.phone = s, Driver(s), out, angles, phone
        self.sheets: list[tuple[str, str]] = []
        # Stitching waits until play has stopped: offline, the frames are only drawn then (tools/offline.py --shots).
        self.later: list = []
        self.counter = 0
        self.before_leap = 0.0

    def client(self, code: str) -> str:
        return self.d.client(code)

    def server(self, code: str) -> str:
        return self.d.server(code)

    def read(self) -> dict:
        text = self.client(READ)
        return json.loads(text[text.find("{"):text.rfind("}") + 1])

    def tag(self) -> str:
        self.counter += 1
        return "#%d" % self.counter

    def player_attr(self, name: str, value: str, server: bool = False):
        code = 'game:GetService("Players"):GetPlayers()[1]:SetAttribute(%r, %s)' % (name, value)
        if server:
            self.server(code)
        else:
            self.client(code.replace('game:GetService("Players"):GetPlayers()[1]', 'game:GetService("Players").LocalPlayer'))

    def move(self, name: str):
        self.player_attr("DevPlayMove", repr(name + self.tag()))

    def event(self, name: str):
        self.player_attr("DevRiderEvent", repr(name + self.tag()))

    def teleport(self, cframe: str):
        # An attribute only tells its listeners when its value changes, so going back to the same spot did nothing:
        # every moment after the first started wherever the last one ended. Each one differs by a hair now.
        self.counter += 1
        self.player_attr("DevTeleportCommand", "%s + Vector3.new(0, %g, 0)" % (cframe, 0.001 * (self.counter % 50 + 1)))

    def shoot(self, name: str, view: str | None) -> str:
        """One screenshot into the review folder, from `view` (a VIEWS name) or, with None, the game's own camera."""
        path = str(self.out / (name + ".png"))
        if view:
            (x, y, z), lift = VIEWS[view]
            self.client(CAMERA % (x, y, z, lift, "true" if view == "close" else "false"))
            time.sleep(0.12)
        try:
            self.s.shot(path)
        except Exception as e:  # noqa: BLE001
            print("  shot failed", name, e)
        return path

    def freeze(self, on: bool):
        # With the looks, the heading the cameras are set by: the physics body turns on under a frozen look, and
        # cameras that followed it swung round the shark from one angle to the next in any moment that turns.
        if on:
            self.client(FIND_SUBJECT + 'workspace:SetAttribute("ReviewLook", if root then root.CFrame.LookVector else nil) '
                        'workspace:SetAttribute("DevFreezeLooks", true)')
        else:
            self.client('workspace:SetAttribute("DevFreezeLooks", nil) workspace:SetAttribute("ReviewLook", nil)')

    def moment(self, prefix: str, name: str, setup):
        """Sets the moment up from the same open-water spot, freezes it, shoots every angle (and the phone view),
        unfreezes, settles."""
        self.teleport(OPEN_WATER)
        time.sleep(1.0)
        setup(self)
        self.freeze(True)
        shots: list[tuple[str, str]] = []
        chase: tuple[str, str] | None = None
        try:
            # The game's own camera first. It follows the shark's physics body, which swims on under a frozen look, so
            # shot after the angles it had left the shark behind in every moment that moves.
            if self.phone:
                phone_shot = getattr(self.s, "phone_shot", None)
                if phone_shot:
                    # Offline the session's own HUD can't be drawn (ree lays nothing out), so the picture is drawn
                    # at a phone's shape with the game's HUD for that phone over it (tools/offline.py).
                    raw = str(self.out / ("%s_%s_chase.png" % (prefix, name)))
                    phone_shot(raw)
                else:
                    self.client(SHOW_HUD)
                    time.sleep(0.05)
                    raw = self.shoot("%s_%s_chase" % (prefix, name), None)
                    self.client(HIDE_HUD)
                small = str(Path(raw).with_name(Path(raw).stem + "_phone.png"))
                self.later.append(lambda raw=raw, small=small: sheet.phone(raw, small))
                chase = (small, "chase, at phone size")
            for view in self.angles:
                shots.append((self.shoot("%s_%s_%s" % (prefix, name, view), view), view))
            self.client(UNBIND)
            if chase:
                shots.append(chase)
        finally:
            self.client(UNBIND)
            self.freeze(False)
        out = str(self.out / ("%s_%s_sheet.png" % (prefix, name)))
        self.later.append(lambda: sheet.grid(out, "%s: %s" % (prefix, name), shots,
                                             note="frozen at one instant; HUD hidden but in the phone view"))
        self.sheets.append((out, "%s, %s" % (prefix, name)))
        self.settle()

    def filmstrip(self, prefix: str, name: str, trigger, frames: int = 10, scale: float = 0.2, view: str = "left"):
        """A move in slow motion (DevLookTimeScale) from one angle, frame by frame."""
        (x, y, z), lift = VIEWS[view]
        self.client(CAMERA % (x, y, z, lift, "false"))
        self.client('workspace:SetAttribute("DevLookTimeScale", %f)' % scale)
        paths = []
        try:
            time.sleep(0.3)
            trigger(self)
            for i in range(frames):
                paths.append(self.shoot("%s_%s_strip_%02d" % (prefix, name, i + 1), None))
                time.sleep(0.12)
        finally:
            self.client('workspace:SetAttribute("DevLookTimeScale", nil)')
            self.client(UNBIND)
        out = str(self.out / ("%s_%s_strip.png" % (prefix, name)))
        self.later.append(lambda: sheet.strip(out, "%s: %s, slowed to %d%%, from the %s" % (prefix, name, scale * 100, view),
                                              paths))
        self.sheets.append((out, "%s, %s (filmstrip)" % (prefix, name)))
        self.settle()

    def settle(self):
        self.d.move(0, 0)
        self.d.boost(False)
        time.sleep(1.2)

    def pitch(self) -> float:
        """How far up the game's camera looks: its look vector's Y."""
        return float((self.d.read().get("CamLook") or [0, 0, 0])[1])

    def level(self, want: float):
        """Brings the camera's pitch back to `want` after a moment that tilted it (the leap), a nudge at a time."""
        for _ in range(8):
            off = self.pitch() - want
            if abs(off) < 0.04:
                return
            self.d.look(0, -1 if off > 0 else 1)
            time.sleep(min(0.3, max(0.03, abs(off) * 0.3)))
            self.d.look(0, 0)
            time.sleep(0.15)


def _idle(r: Review):
    r.d.move(0, 0)
    time.sleep(1.5)


def _swim(r: Review):
    r.d.move(0, 1)
    time.sleep(1.4)


def _boost(r: Review):
    r.d.move(0, 1)
    time.sleep(0.6)
    r.d.boost(True)
    time.sleep(0.3)


def _turn(r: Review):
    r.d.move(0, 1)
    time.sleep(0.6)
    r.d.move(1, 0.5)
    time.sleep(0.7)


def _roll(r: Review):
    r.move("roll")
    time.sleep(0.3)


def _bite(r: Review):
    r.move("bite")
    time.sleep(0.12)


def _cheer(r: Review):
    r.event("cheer")
    time.sleep(0.25)


def _hurt(r: Review):
    r.event("hurt")
    time.sleep(0.12)


def _impact(r: Review):
    r.event("impact")
    time.sleep(0.15)


def _air(r: Review):
    # A real leap, as tools/playtest.py makes one: the camera pitched up, swimming up hard with the boost held. Only
    # a shark that leaves the water rising is in the air (SwimStep). Until 2026-11-10 this put it above the sea with
    # a teleport: that shark isn't airborne, and the swim step pulls it straight down to the surface (78 studs a
    # second from 24 up), so every air sheet, Studio's too, showed it landing in its own splash.
    r.before_leap = r.pitch()
    r.d.move(0, 1)
    time.sleep(0.6)
    r.d.look(0, 1)
    time.sleep(0.32)
    r.d.look(0, 0)
    r.d.boost(True)
    end = time.time() + 6
    left = False
    while time.time() < end:
        if r.d.read().get("DebugAirborne"):
            left = True
            break
        time.sleep(0.05)
    if not left:
        print("  the shark never left the water: the air moment shows it swimming")
    # clear of the water and still rising
    time.sleep(0.2)


def _spin(r: Review):
    # A spin held in the air: the leap above, then the stick held to one side, so the spin winds up and the body curls
    # towards a wheel (SharkLooks), the fins held to their pose as it does (SwimBody, 2026-11-13). Frozen a second in.
    _air(r)
    r.d.move(1, 0)
    time.sleep(1.0)


SETUPS = {"idle": _idle, "swim": _swim, "boost": _boost, "turn": _turn, "roll": _roll, "bite": _bite,
          "cheer": _cheer, "hurt": _hurt, "impact": _impact, "air": _air, "spin": _spin}
TRIGGERS = {"roll": lambda r: r.move("roll"), "bite": lambda r: r.move("bite"), "cheer": lambda r: r.event("cheer"),
            "hurt": lambda r: r.event("hurt"), "impact": lambda r: r.event("impact")}


def wait_for(r: Review, rig: str | None, species: str | None, timeout: float = 45) -> dict:
    end = time.time() + timeout
    got: dict = {}
    while time.time() < end:
        try:
            got = r.read()
            if got.get("hrp") and (not rig or got.get("rig") == rig) and (not species or got.get("species") == species):
                return got
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    return got


def main(argv: list[str]):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default=time.strftime("review-%Y%m%d-%H%M%S"))
    ap.add_argument("--rigs", default="")
    ap.add_argument("--species", default="")
    ap.add_argument("--moments", default=",".join(MOMENTS))
    ap.add_argument("--strips", default=",".join(STRIPS))
    ap.add_argument("--angles", default=",".join(ANGLES))
    ap.add_argument("--no-phone", action="store_true")
    ap.add_argument("--poses", default="", help="rider poses to review in turn (astride,forward,kneel,prone)")
    args = ap.parse_args(argv)
    out = ROOT / "tools" / "shots" / "review" / args.name
    out.mkdir(parents=True, exist_ok=True)
    rigs = [x for x in args.rigs.split(",") if x] or [None]
    poses = [x for x in args.poses.split(",") if x] or [None]
    species_list = [x for x in args.species.split(",") if x] or [None]
    moments = [m for m in args.moments.split(",") if m]
    strips = [m for m in args.strips.split(",") if m]
    angles = [a for a in args.angles.split(",") if a]
    for m in moments:
        if m not in SETUPS:
            raise SystemExit("no moment %r: %s" % (m, ", ".join(SETUPS)))
    for a in angles:
        if a not in VIEWS:
            raise SystemExit("no angle %r: %s" % (a, ", ".join(VIEWS)))
    notes: list[str] = []
    with Studio() as s:
        r = Review(s, out, angles, not args.no_phone)
        print(s.play(True))
        try:
            time.sleep(6)
            if not wait_for_shark(r.d):
                raise SystemExit("the shark never arrived")
            r.client(HIDE_HUD)
            for species in species_list:
                if species:
                    r.player_attr("DevSharkSpecies", repr(species), server=True)
                    time.sleep(2)
                for rig, pose in [(g, q) for g in rigs for q in poses]:
                    if rig:
                        r.server('workspace:SetAttribute("DevRiderRig", %r)' % rig)
                        time.sleep(1)
                    r.client('workspace:SetAttribute("DevRiderPose", %s)' % (repr(pose) if pose else "nil"))
                    r.teleport(OPEN_WATER)
                    got = wait_for(r, rig, species)
                    if not got.get("hrp"):
                        notes.append("no rider for %s %s: %s" % (species or "your shark", rig or "", json.dumps(got)))
                        print(notes[-1])
                        continue
                    prefix = "%s_%s" % (got.get("species") or "shark", (got.get("rig") or "rig").lower())
                    if pose:
                        prefix += "_" + pose
                    print("reviewing", prefix, "rider %.1f studs on %.1f" % (got.get("height", 0), got.get("length", 0)))
                    time.sleep(1.5)
                    for m in moments:
                        r.moment(prefix, m, SETUPS[m])
                        if m in ("air", "spin"):
                            # back under, the camera level again for what comes next
                            r.teleport(OPEN_WATER)
                            time.sleep(1.5)
                            r.level(r.before_leap)
                    for m in strips:
                        if m in TRIGGERS:
                            r.filmstrip(prefix, m, TRIGGERS[m])
            errors = [e for e in script_errors(s.console()) if any(k in e for k in ("Look", "Ride", "Shark"))]
            if errors:
                notes.append("script errors: " + " | ".join(errors[:6]))
        finally:
            try:
                r.client(UNBIND)
                r.client('workspace:SetAttribute("DevFreezeLooks", nil) workspace:SetAttribute("DevLookTimeScale", nil) '
                         'workspace:SetAttribute("ReviewLook", nil)')
                r.client(SHOW_HUD)
                r.server('workspace:SetAttribute("DevRiderRig", nil)')
                r.client('workspace:SetAttribute("DevRiderPose", nil)')
            except Exception:  # noqa: BLE001
                pass
            print(s.play(False))
    for job in r.later:
        try:
            job()
        except Exception as e:  # noqa: BLE001
            notes.append("a sheet wasn't stitched: %s" % e)
            print(notes[-1])
    index = out / "index.md"
    lines = ["# Animation review: %s" % args.name, ""]
    lines += ["- %s: `%s`" % (label, os.path.relpath(path, ROOT)) for path, label in r.sheets]
    if notes:
        lines += ["", "## Notes", ""] + ["- " + n for n in notes]
    index.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", index)
    for path, label in r.sheets:
        print(" ", label, "->", path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
