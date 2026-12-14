"""Plays the game in Studio and checks the spawner (wiki/systems/fish-simulation.md, The spawner): on a map that lays
out no life (the test tank) nothing comes by itself, not even hunters, and the panel opens; a species spawns ahead of
the shark, beach life on the beach, a giant that fits nowhere pinned in place, a hunter the game picks gives up on a
shark at its base, one of the kind asked for stays and kills it and then goes, and Clear all removes everything. And
what's drawn of what's spawned: pufferfish puffing up, people's animations stopped while the camera can't see them (and
far off at the lowest quality level), and a far giant not drawn at the lowest level.
Screenshots go to tools/shots/, and each check prints PASS or FAIL.

    python tools/spawner_playtest.py Place1    the map prototype's place with the test tank (prototypes/map/tools/testmap.py)
    python tools/spawner_playtest.py           the window named like SE_STUDIO_NAME (default SharkEvolution)

It drives the game like tools/eat_playtest.py: the spawner's DevSpawnCommand attribute, which the panel sends over the
game's DevSpawn event, and the attributes of the server's ServerStorage.DevEatQuery.
"""
from __future__ import annotations

import os
import sys
import json
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eat_playtest import ME, SWIM, Driver, check, results, wait_until  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

ANY = 13  # the biggest eat class: DevEatQuery's "nearest" finds anything


def said(d: Driver) -> str:
    return d.client('return tostring(%s:GetAttribute("DevSpawned"))' % ME).strip()


def spawn_and_wait(d: Driver, command: str, species: str) -> dict | None:
    d.spawn(command)
    return wait_until(lambda: d.nearest(ANY, species), 8, 0.5)


def hunters(d: Driver) -> int:
    return int(d.state().get("hunters", -1))


def run(s: Studio, d: Driver):
    me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("pos") else None)(d.mine()), 40, 1)
    check("the shark arrives", bool(me))
    if not me:
        return
    d.user_id = me["userId"]
    fish_line = [line for line in s.console().splitlines() if line.startswith("FISH|")]
    schools = int(fish_line[-1].split("schools=")[1].split("|")[0]) if fish_line else -1
    empty = schools == 0
    print("map lays out %s schools" % schools, flush=True)
    if empty:
        open_now = d.client('local g = %s.PlayerGui:FindFirstChild("Spawner") return tostring(g and g.Panel.Visible)' % ME)
        check("on an empty map the spawner panel is open", open_now.strip().endswith("true"), open_now.strip())
        # Nothing comes by itself, not even hunters for a grown shark.
        d.dev("growth", "0.95")
        time.sleep(14)
        check("no hunters come by themselves on an empty map", hunters(d) == 0, "hunters %s" % hunters(d))
        d.dev("growth", "0")
        check("and no schools", d.nearest(ANY) is None)
    else:
        d.spawn("clear")
        time.sleep(1.5)

    # A species spawns ahead of the shark.
    pos = d.mine()["pos"]
    sardine = spawn_and_wait(d, "sardine 2", "sardine")
    message = said(d)
    near = bool(sardine) and ((sardine["x"] - pos[0]) ** 2 + (sardine["z"] - pos[2]) ** 2) ** 0.5 < 200
    check("a species spawns near the shark", near and "Spawned 2" in message, "%s, %s" % (message, sardine))

    # The prey marker rings the nearest thing the shark eats whole, or points the way to it (wiki/systems/ui.md, The
    # prey marker); the player's DevPreyMarker says which: "<species> <index> lock", "... edge" or "none".
    def marker() -> str:
        return d.client('return tostring(%s:GetAttribute("DevPreyMarker"))' % ME).strip().split("\n")[-1]

    time.sleep(1)
    shown = marker()
    check("the prey marker marks the nearest thing the shark eats whole", re.match(r"^\S+ \d+ (lock|edge)$", shown)
          is not None, shown)

    walker = spawn_and_wait(d, "beach-walker 1", "beach-walker")
    check("beach life lands on a beach", bool(walker) and walker["y"] >= 0.5, "%s, %s" % (said(d), walker))

    gull = spawn_and_wait(d, "seagull 1", "seagull")
    boat = spawn_and_wait(d, "fishing-boat 1", "fishing-boat")
    # A boat's middle sits its `surface` offset over the swell, whose crests reach 9 studs.
    check("air and surface life spawn above and on the water", bool(gull) and gull["y"] > 5 and bool(boat)
          and abs(boat["y"]) < 16, "gull %s, boat %s" % (gull and round(gull["y"]), boat and round(boat["y"])))
    shown = marker()
    check("and never at a vehicle", not shown.startswith("fishing-boat"), shown)

    giant = spawn_and_wait(d, "cthulhu 1", "cthulhu")
    check("a giant that fits nowhere is pinned in place", bool(giant), said(d))

    # Spawning more adds to what's drawn: no new set, so nothing drawn is let go and taken again (the user, 2026-11-13:
    # "Fix entities seemingly despawning or delayed spawning").
    sets_before = d.client('return tostring(%s:GetAttribute("DebugFishSets"))' % ME).strip().split()[-1]
    more = spawn_and_wait(d, "tuna 2", "tuna")
    sets_after = d.client('return tostring(%s:GetAttribute("DebugFishSets"))' % ME).strip().split()[-1]
    still = d.nearest(ANY, "sardine")
    check("spawning more adds to what's drawn: no new set, the sardines still there", bool(more) and bool(still)
          and sets_before == sets_after and sets_before != "nil", "sets %s then %s, tuna %s, sardine %s"
          % (sets_before, sets_after, bool(more), bool(still)))

    # More fish about than the lowest graphics level draws: as the shark swims, the schools let go to keep to the budget
    # are mostly ones out of sight, not one in view for another only a little nearer (FishLooks' budget order,
    # 2026-11-13). Offline here, 16 drawn schools in view went in these 18 s before it, 6 with it.
    d.server('workspace:SetAttribute("DevQuality", 0)')
    for command in ("sardine 10", "tuna 10", "reef-fish 10"):
        d.spawn(command)
        time.sleep(1.5)
    seen = 'return tostring(%s:GetAttribute("DebugFishDroppedSeen") or 0)' % ME
    seen_before = int(d.client(seen).strip().split()[-1])
    for move in ("Vector2.new(0, 0.6)", "Vector2.new(0.7, 0.5)", "Vector2.new(-0.7, 0.5)"):
        d.client("%s.Move:Fire(%s)" % (SWIM, move))
        time.sleep(6)
    d.client("%s.Move:Fire(Vector2.new(0, 0))" % SWIM)
    seen_after = int(d.client(seen).strip().split()[-1])
    d.server('workspace:SetAttribute("DevQuality", nil)')
    check("past the lowest level's budget, few drawn schools in view are let go for nearer ones",
          seen_after - seen_before < 10, "%d let go in view in 18 s of swimming" % (seen_after - seen_before))

    # At its base a shark isn't hunted: a hunter the game picks gives up, gone in LEAVE_TIME 8 s at the latest.
    d.dev("growth", "0")
    time.sleep(1)
    d.dev("hunter")
    time.sleep(10)
    check("a hunter the game picks gives up on a shark at its base", hunters(d) == 0, "hunters %s" % hunters(d))

    # A hunter asked for by name stays on it (wiki/systems/hunters.md).
    d.spawn("hunter attack-sub 1")
    sent = wait_until(lambda: hunters(d) >= 1 or None, 8, 0.5)
    time.sleep(3)
    stayed = hunters(d)
    drawn = d.client('local h = workspace:FindFirstChild("HunterLooks") return h and #h:GetChildren() or 0').strip().split()[-1]
    check("a hunter asked for by name comes and stays on a shark at its base", bool(sent) and stayed >= 1 and drawn != "0"
          and "attack-sub" in said(d), "%s, server %s, drawn %s" % (said(d), stayed, drawn))

    # The panel, with some of it spawned, for the eye.
    d.client('%s.PlayerGui.Spawner.Panel.Visible = true' % ME)
    time.sleep(1)
    d.shot("spawner_01_panel")

    # It hunts until it kills the shark, then goes, and doesn't kill it again. A sub 41 studs long charges a still shark
    # 8 long for CHARGE_TIME 1.4 s at a time and often passes it: watched on 2026-11-09, the kill came 24 to 47 s after
    # the sub was sent, so the wait is long. And a shark that sucks in a passing sardine as it starts over is above its
    # base again, which a hunter rightly stays on: put it back at its base before asking whether the hunter goes.
    before = d.mine().get("DebugKilled", 0)
    killed = wait_until(lambda: d.mine().get("DebugKilled", 0) > before or None, 90, 1)
    check("it hunts the shark down and kills it", bool(killed), "killed %s" % d.mine().get("DebugKilled", 0))
    d.dev("growth", "0")
    left = wait_until(lambda: hunters(d) == 0 or None, 14, 0.5)
    check("and then it goes", bool(left), "hunters %s" % hunters(d))

    # Pufferfish puff up in danger (since 2026-11-13; the user: "Make pufferfish actually puff up when in danger"): a
    # shark beside them, even one too small to bite them, scatters their school, and they're drawn swollen while it
    # does (FishConfig's `puff`). Away from any shark first, until a puff from the spawn has gone down.
    sizes = ('local out = {} for _, c in workspace.FishLooks:GetChildren() do if c:IsA("BasePart") and (c.Name == '
             '"pufferfish" or c.Name == "pufferfish_puffed") and c.Transparency < 1 then '
             'table.insert(out, c.Size.Magnitude) end end return game:GetService("HttpService"):JSONEncode(out)')
    # how many pufferfish are drawn with each mesh
    meshes = ('local calm, puffed = 0, 0 for _, c in workspace.FishLooks:GetChildren() do if c:IsA("BasePart") and '
              'c.Transparency < 1 then if c.Name == "pufferfish" then calm += 1 elseif c.Name == "pufferfish_puffed" '
              'then puffed += 1 end end end return calm .. " " .. puffed')
    d.spawn("pufferfish 1")
    time.sleep(2)
    puffer = d.nearest(ANY, "pufferfish")
    check("a pufferfish spawns", bool(puffer), said(d))
    if puffer:
        px, py, pz = puffer["x"], puffer["y"], puffer["z"]
        d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
                 % (ME, px + 60, py, pz + 60, px, py, pz))
        time.sleep(10)
        calm = json.loads(d.client(sizes).strip().split("\n")[-1] or "[]") or [0]
        puffer = d.nearest(ANY, "pufferfish") or puffer
        px, py, pz = puffer["x"], puffer["y"], puffer["z"]
        # Back at its base first: in the 10 s away it may have eaten enough of the schools spawned above to bite a
        # pufferfish, and then it eats them (offline on the map it had grown to 12 studs, eat class 2).
        d.dev("growth", "0")
        wait_until(lambda: (lambda m: m if m.get("EatClass") is not None and m.get("EatClass") == m.get("BaseClass")
                                       else None)(d.mine()), 4, 0.25)
        d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
                 % (ME, px, py, pz + 9, px, py, pz))
        puffed = [0.0]
        for _ in range(8):
            time.sleep(0.4)
            puffed = max(puffed, json.loads(d.client(sizes).strip().split("\n")[-1] or "[]") or [0.0], key=max)
        every = ('local out = {} for _, c in workspace.FishLooks:GetChildren() do if c:IsA("BasePart") and c.Name == '
                 '"pufferfish" then table.insert(out, {math.floor(c.Transparency * 100) / 100, math.floor((c.Position - '
                 'Vector3.new(%f, %f, %f)).Magnitude)}) end end return game:GetService("HttpService"):JSONEncode(out)'
                 % (px, py, pz))
        check("pufferfish puff up with a shark beside them, even one too small to bite them",
              max(puffed) > 1.35 * max(calm), "drawn sizes %s calm, %s with the shark beside them; parts %s; "
              "the nearest now %s; shark %s"
              % ([round(x, 2) for x in calm], [round(x, 2) for x in puffed], d.client(every).strip().split("\n")[-1][:300],
                 json.dumps(d.nearest(ANY, "pufferfish"))[:160], json.dumps(d.mine())[:300]))

        # Puffed, they're drawn with their own puffed pose where the place has that mesh (FishConfig's puff `model`).
        # Nothing's uploaded for it yet, so a stand-in here: the calm mesh under the puffed one's name, made on this
        # client only and taken out after. Away until they've gone down, beside them again, then away again.
        made = d.client('local f = game:GetService("ReplicatedStorage"):FindFirstChild("FishMeshes") '
                        'local m = f and f:FindFirstChild("pufferfish") if not m or f:FindFirstChild("pufferfish_puffed") '
                        'then return "none" end local c = m:Clone() c.Name = "pufferfish_puffed" '
                        'c:SetAttribute("PlaytestStandIn", true) c.Parent = f return "made"')
        if "made" in made:
            def counts() -> tuple[int, int]:
                calm_n, puffed_n = (d.client(meshes).strip().split("\n")[-1] or "0 0").split()[:2]
                return int(calm_n), int(puffed_n)

            d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), '
                     'Vector3.new(%f, %f, %f)))' % (ME, px + 60, py, pz + 60, px, py, pz))
            time.sleep(10)
            d.dev("growth", "0")
            d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), '
                     'Vector3.new(%f, %f, %f)))' % (ME, px, py, pz + 9, px, py, pz))
            most = (0, 0)
            for _ in range(8):
                time.sleep(0.4)
                now = counts()
                if now[1] > most[1]:
                    most = now
            check("puffed, they're drawn with their own puffed mesh (a stand-in here)", most[1] > 0,
                  "calm %d, puffed %d at the most" % most)
            d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), '
                     'Vector3.new(%f, %f, %f)))' % (ME, px + 60, py, pz + 60, px, py, pz))
            time.sleep(11)
            after = counts()
            check("and with their calm mesh again once they've gone down", after[1] == 0 and after[0] > 0,
                  "calm %d, puffed %d" % after)
            d.client('local f = game:GetService("ReplicatedStorage"):FindFirstChild("FishMeshes") '
                     'local c = f and f:FindFirstChild("pufferfish_puffed") '
                     'if c and c:GetAttribute("PlaytestStandIn") then c:Destroy() end')
        else:
            print("  (no pufferfish mesh in this place, or a real puffed one: the stand-in swap isn't checked)")

    def face(x: float, y: float, z: float, tx: float, ty: float, tz: float):
        """Puts the shark at a point, looking at another: the chase camera looks the same way from behind it."""
        d.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
                 % (ME, x, y, z, tx, ty, tz))

    def quality(level: int | None):
        d.server('workspace:SetAttribute("DevQuality", %s)' % ("nil" if level is None else level))

    # A person's animation plays only while the camera could see it, and on a weak device only near the camera
    # (wiki/systems/people.md, Draw; since 2026-11-21): stopped, the engine has no track to work out and no rig to pose.
    # Read off the avatars drawn near the swimmers spawned here: how many there are, and how many have a track playing.
    quality(3)
    d.dev("growth", "0")
    # (and no frame makes more than one new avatar: the most PeopleLooks' folder grows by in a frame, watched for 30 s)
    d.client('local folder = workspace:WaitForChild("PeopleLooks", 5) local player = %s '
             'local last, most = #folder:GetChildren(), 0 player:SetAttribute("DebugPeopleBurst", 0) '
             'local watch watch = game:GetService("RunService").PreRender:Connect(function() '
             'local n = #folder:GetChildren() if n - last > most then most = n - last '
             'player:SetAttribute("DebugPeopleBurst", most) end last = n end) '
             'task.delay(30, function() watch:Disconnect() end)' % ME)
    d.spawn("swimmer 2")
    swimmer = wait_until(lambda: d.nearest(ANY, "swimmer"), 8, 0.5)
    check("swimmers spawn", bool(swimmer), said(d))
    if swimmer:
        sx, sy, sz = swimmer["x"], swimmer["y"], swimmer["z"]

        def people() -> tuple[int, int]:
            out = d.client(
                'local drawn, playing = 0, 0 local folder = workspace:FindFirstChild("PeopleLooks") '
                'for _, m in (if folder then folder:GetChildren() else {}) do '
                'local h = m:FindFirstChildOfClass("Humanoid") local a = h and h:FindFirstChildOfClass("Animator") '
                'if a and (m:GetPivot().Position - Vector3.new(%f, %f, %f)).Magnitude < 90 then drawn += 1 '
                'if #a:GetPlayingAnimationTracks() > 0 then playing += 1 end end end '
                'return drawn .. " " .. playing' % (sx, sy, sz)).strip().split("\n")[-1]
            drawn_n, playing_n = (out or "0 0").split()[:2]
            return int(drawn_n), int(playing_n)

        face(sx, -12, sz + 150, sx, sy, sz)
        time.sleep(2.5)
        seen = people()
        check("people in view play their animation, at the top level from any distance",
              seen[0] >= 1 and seen[1] == seen[0], "%d drawn, %d playing, 150 studs off" % seen)
        face(sx, -12, sz + 150, sx, -12, sz + 400)
        time.sleep(2)
        unseen = people()
        check("and people the camera can't see have theirs stopped", unseen[0] >= 1 and unseen[1] == 0,
              "%d drawn behind the camera, %d playing" % unseen)
        quality(0)
        face(sx, -12, sz + 150, sx, sy, sz)
        time.sleep(2)
        far = people()
        check("at the lowest level so do people far off, in view or not", far[0] >= 1 and far[1] == 0,
              "%d drawn 150 studs off, %d playing" % far)
        face(sx, -12, sz + 45, sx, sy, sz)
        time.sleep(2)
        close = people()
        check("and they play again near the camera", close[0] >= 1 and close[1] == close[0],
              "%d drawn 45 studs off, %d playing" % close)
        burst = d.client('return tostring(%s:GetAttribute("DebugPeopleBurst"))' % ME).strip().split()[-1]
        check("no frame made more than one new avatar", burst == "1", "%s at the most in a frame, of %d drawn"
              % (burst, close[0]))
    quality(None)

    # Far ships, aircraft and giants aren't drawn on a weak device (the quality level's fishFar; wiki/systems/
    # fish-simulation.md, Drawing; since 2026-11-21): not once the nearest any of its body could be is 600 studs off
    # at the lowest level. Cthulhu, pinned above, is drawn from 2,500 studs at the top level, and its body reaches
    # about 450 studs from its middle: 1,500 studs off it's drawn at the top level and not at the lowest, and 700
    # studs off it's drawn at both.
    giant = d.nearest(ANY, "cthulhu")
    if giant:
        gx, gy, gz = giant["x"], giant["y"], giant["z"]
        shown = ('local n = 0 for _, c in workspace.FishLooks:GetChildren() do if c:IsA("BasePart") and c.Name == '
                 '"cthulhu" and c.Transparency < 1 then n += 1 end end return n')

        def giants() -> int:
            return int(d.client(shown).strip().split()[-1])

        quality(3)
        face(gx, -40, gz + 1500, gx, gy, gz)
        time.sleep(2.5)
        top = giants()
        quality(0)
        time.sleep(2.5)
        low = giants()
        check("a giant 1,500 studs off is drawn at the top level and not at the lowest", top >= 1 and low == 0,
              "drawn %d at the top level, %d at the lowest" % (top, low))
        face(gx, -40, gz + 700, gx, gy, gz)
        time.sleep(2.5)
        near_low = giants()
        check("and at the lowest level again from nearer", near_low >= 1, "drawn %d, 700 studs off" % near_low)
        quality(None)
        # back to the tank for what follows
        d.teleport_to(pos[0], pos[1], pos[2])
        time.sleep(1)
    else:
        print("  (no Cthulhu here: the far check isn't made)")

    # Nothing that was spawned swims, sails, flies or walks through the map: every school walked round its lap, each
    # fish's own box against the world (wiki/systems/fish-simulation.md, Out of the world).
    clip = d.ask('ask.action, ask.samples = "clipping", 32')
    check("nothing that was spawned passes through the map", clip.get("looked", 0) > 0 and clip.get("inside") == 0,
          "%s of %s looks at %s schools found a fish in the map: %s"
          % (clip.get("inside"), clip.get("looked"), clip.get("schools"), json.dumps(clip.get("worst"))[:200]))

    d.spawn("clear")
    cleared = wait_until(lambda: (d.nearest(ANY) is None and hunters(d) == 0) or None, 8, 0.5)
    # Pooled parts stay parented and hidden (Transparency 1): count the ones drawn.
    drawn_fish = d.client('local n = 0 for _, c in workspace.FishLooks:GetChildren() do if c:IsA("BasePart") and c.Transparency < 1 then n += 1 end end return n').strip()
    check("Clear all removes every school and hunter", bool(cleared) and "Cleared" in said(d),
          "%s, fish parts drawn %s" % (said(d), drawn_fish))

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
