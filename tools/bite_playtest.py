"""Plays the game in Studio and checks biting by size (wiki/systems/eating-and-bites.md, sections-and-skeletons.md,
people.md): smaller prey goes down whole; the same size is one bite at a time, each a thrash, a chunk coming off, the prey
thrown out of the mouth and the shark yanked away, over and over until it's dead; bone with nothing holding it falls off and
goes; bigger prey takes less and tows the shark; prey drags the shark; big creatures swim on their own bones near the camera;
and people lose limbs and parts of limbs on R15 and on R6. Screenshots go to tools/shots/, and each check prints PASS or FAIL.
Play stops at the end.

    python tools/bite_playtest.py Place1    the map prototype's place, with the game installed
    SE_STUDIO_NAME=BiteTest python tools/bite_playtest.py

It drives the game like tools/eat_playtest.py, through attributes. It needs the test tank (a map that lays out no life),
and spawns what it bites. In a place without the parts meshes (only Place1 has them), bitten creatures are drawn whole,
and every rule still runs; the checks on chunks read the server's masks, so they pass either way, and those on bones and
swimming are skipped.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eat_playtest import ME, Driver, check, payload, results, wait_until  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

ANY = 13
FLAG_HELD, FLAG_DEAD, FLAG_THROWN = 1, 2, 16


def wounded(d: Driver) -> list[dict]:
    return d.ask('ask.action = "wounded"').get("list", []) or []


def held_one(d: Driver) -> dict | None:
    for w in wounded(d):
        if w.get("holder") == d.user_id:
            return w
    return None


def clear(d: Driver):
    d.spawn("clear")
    time.sleep(0.6)


def spawn_near(d: Driver, command: str, species: str) -> dict | None:
    d.spawn(command)
    return wait_until(lambda: d.nearest(ANY, species), 8, 0.4)


def bite(d: Driver, species: str, back: float, tries: int = 12) -> dict | None:
    """Puts the shark right behind the nearest one, or what's left of it, until it's holding it. Returns its record."""
    for _ in range(tries):
        target = next(iter(wounded(d)), None) or d.nearest(ANY, species)
        if not target:
            found = held_one(d)
            if found:
                return found
            time.sleep(0.2)
            continue
        d.teleport_behind(target, back)
        found = wait_until(lambda: held_one(d), 0.5, 0.05)
        if found:
            return found
    return None


def moved(a: list[float], b: list[float]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


# The bones of what's drawn from a parts mesh: how many chunks are gone, and how far each ring is from where it should be.
RINGS = """
local H = game:GetService("HttpService")
local out = {}
for _, m in workspace.FishLooks:GetChildren() do
	local part = m:IsA("Model") and m:FindFirstChild("R01", true) and m:FindFirstChildWhichIsA("BasePart", true)
	if part then
		local away = {}
		local gone = 0
		for _, b in m:GetDescendants() do
			if b:IsA("Bone") then
				if string.match(b.Name, "^R%d") then
					away[b.Name] = (b.TransformedWorldCFrame.Position - part.Position).Magnitude
				elseif string.match(b.Name, "^S%d") and b.Transform.Position.Magnitude > 1000 then
					gone += 1
				end
			end
		end
		table.insert(out, { name = m.Name, gone = gone, away = away, length = part.Size.Magnitude })
	end
end
return H:JSONEncode({ list = out })"""


def drawn_rings(d: Driver) -> list[dict]:
    return (payload(d.client(RINGS)) or {}).get("list", []) or []


def run(s: Studio, d: Driver):
    me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("EatClass") else None)(d.mine()), 40, 1)
    check("the shark arrives", bool(me), json.dumps(me)[:160])
    if not me:
        print(s.console()[-3000:])
        return
    d.user_id = me["userId"]
    length = me["Length"]
    time.sleep(1)

    # The meter's gone: the eat effects' only screen is the hurt flash, four edge bands and nothing else (toasts go to
    # the HUD's alert line since HUD v2).
    screen = d.client(
        'local flash = game:GetService("Players").LocalPlayer.PlayerGui:WaitForChild("HurtFlash", 10) '
        'if not flash then return "no HurtFlash" end '
        'local other = 0 for _, c in flash:GetChildren() do if not string.match(c.Name, "^Edge%d$") then other += 1 end end '
        'return "edges " .. (#flash:GetChildren() - other) .. " other " .. other')
    check("there's no bite meter", screen.strip().endswith("edges 4 other 0"), screen[-80:])

    # 1. Smaller: a starter swallows a reef fish whole, nothing to fight.
    clear(d)
    spawn_near(d, "reef-fish 1", "reef-fish")
    before = d.mine()
    for _ in range(6):
        fish = d.nearest(ANY, "reef-fish")
        if not fish:
            break
        d.teleport_behind(fish, length * 0.25)
        time.sleep(0.8)
        if d.mine().get("DebugEaten", 0) > before.get("DebugEaten", 0):
            break
    after = d.mine()
    check("a lower category goes down whole", after.get("DebugEaten", 0) > before.get("DebugEaten", 0) and not wounded(d),
          "eaten %s, wounded %d" % (after.get("DebugEaten", 0), len(wounded(d))))

    # 2. The same: a lemon on a lemon. Back to its base first: the reef fish above made it bigger, and a lemon under 0.9 of
    # its size goes down whole.
    clear(d)
    d.dev("growth", "0")
    time.sleep(0.3)
    spawn_near(d, "lemon-shark 1", "lemon-shark")
    before = d.mine()
    w = bite(d, "lemon-shark", length * 0.45)
    check("the same category is held", bool(w) and bool(d.state().get("held")), json.dumps(w)[:200])
    if w:
        check("it's the same size: gap 0", w.get("gap") == 0, "gap %s" % w.get("gap"))
        start = time.time()
        d.side_shot("bite_01_same_held")
        # It thrashes for a moment, then a chunk comes off and it's thrown out of the mouth: not held any more.
        free = wait_until(lambda: not held_one(d) or None, 3, 0.05)
        hold = time.time() - start
        check("a bite is short, and lets go by itself", bool(free) and hold < 2.5, "%.2f s" % hold)
        thrown = next(iter(wounded(d)), None)
        check("a large portion comes off", bool(thrown) and thrown["left"] < 0.86, json.dumps(thrown)[:200])
        check("it's thrown out of the mouth", bool(thrown) and thrown["flags"] & FLAG_THROWN != 0 and thrown["flags"] & FLAG_HELD == 0,
              "flags %s" % (thrown or {}).get("flags"))
        d.side_shot("bite_02_same_thrown")
        here = d.mine()
        if thrown:
            first = [thrown[k] for k in "xyz"]
            time.sleep(0.5)
            later = next(iter(wounded(d)), None)
            check("and flies clear of the shark", bool(later) and moved([later[k] for k in "xyz"], here.get("pos", first)) > length,
                  "%.1f studs from it, %s long" % (moved([later[k] for k in "xyz"], here.get("pos", first)) if later else -1, length))
        # It doesn't come back on its own: it takes another bite.
        time.sleep(0.4)
        check("it needs biting again", not held_one(d), "still held")
        tore = d.mine().get("DebugTore", 0)
        check("that was one bite", tore - before.get("DebugTore", 0) == 1, "tore %s" % tore)
        # And so on, until it's dead, and the bare bone drops off it on the way.
        fell = False
        dead = False
        for _ in range(10):
            one = bite(d, "lemon-shark", length * 0.45, tries=4)
            if not one:
                break
            wait_until(lambda: not held_one(d) or None, 3, 0.05)
            left = next(iter(wounded(d)), None)
            if left and left["flags"] & FLAG_DEAD:
                dead = True
            for drawn in drawn_rings(d):
                fell = fell or any(v > 0.9 * drawn["length"] for v in drawn["away"].values())
            if dead or not left:
                break
            time.sleep(0.15)
        grown = d.mine()
        check("bite after bite, it dies", dead or not next(iter(wounded(d)), None),
              "tore %s, wounded %s" % (grown.get("DebugTore", 0), json.dumps(wounded(d))[:160]))
        check("each bite feeds the shark", grown.get("Growth", 0) > before.get("Growth", 0),
              "growth %s -> %s" % (before.get("Growth"), grown.get("Growth")))
        d.side_shot("bite_03_same_dead")
        # What's left of it is food; the last of it goes down, and nothing's left to draw soon after.
        for _ in range(6):
            carcass = next(iter(wounded(d)), None)
            if not carcass:
                break
            d.teleport_behind(carcass, length * 0.45)
            time.sleep(0.9)
        check("the last of it is eaten", not wounded(d), json.dumps(wounded(d))[:160])
        time.sleep(0.2)
        gone = wait_until(lambda: not drawn_rings(d) or None, 8, 0.5)
        check("and what's left of its bones goes", bool(gone), json.dumps(drawn_rings(d))[:200])

    # 3. Bone with nothing holding it falls: bitten at the tail, its last ring leaves the rest and falls, and is gone.
    d.dev("growth", "0")
    time.sleep(0.3)
    clear(d)
    spawn_near(d, "lemon-shark 1", "lemon-shark")
    w = bite(d, "lemon-shark", length * 0.45)
    if w:
        # Hold it at the mouth, tail first, by the record's own bite: chunks go from where the mouth is. Whichever end goes
        # first, a bare end falls within a few bites.
        fell_at = None
        for _ in range(6):
            wait_until(lambda: not held_one(d) or None, 3, 0.05)
            time.sleep(0.15)
            for drawn in drawn_rings(d):
                if any(v > 0.9 * drawn["length"] for v in drawn["away"].values()):
                    fell_at = drawn
            if fell_at or not next(iter(wounded(d)), None):
                break
            bite(d, "lemon-shark", length * 0.45, tries=4)
        if drawn_rings(d) or fell_at:
            check("bone with nothing holding it falls away", bool(fell_at), json.dumps(drawn_rings(d))[:220])

    # 4. It drags the shark: holding on with the stick let go, the shark moves anyway.
    d.dev("growth", "0")
    time.sleep(0.3)
    clear(d)
    spawn_near(d, "lemon-shark 1", "lemon-shark")
    w = bite(d, "lemon-shark", length * 0.45)
    if w:
        a = d.mine().get("pos", [0, 0, 0])
        time.sleep(0.3)
        b = d.mine().get("pos", [0, 0, 0])
        check("the prey drags the shark", moved(a, b) > 0.5, "moved %.1f studs in 0.3 s, stick let go" % moved(a, b))
    wait_until(lambda: not held_one(d) or None, 3, 0.1)
    # And the chunk coming off yanks it away, with the stick let go.
    w = bite(d, "lemon-shark", length * 0.45)
    if w:
        wait_until(lambda: not held_one(d) or None, 3, 0.03)
        a = d.mine().get("pos", [0, 0, 0])
        time.sleep(0.15)
        b = d.mine().get("pos", [0, 0, 0])
        check("the chunk coming off yanks the shark away", moved(a, b) > 1, "moved %.1f studs just after it" % moved(a, b))
    time.sleep(0.5)

    # 5. Bigger: a starter on an orca (two rungs up) takes less, and is flung off all the same.
    clear(d)
    d.dev("growth", "0")
    time.sleep(0.3)
    spawn_near(d, "orca 1", "orca")
    w = bite(d, "orca", length * 0.5)
    check("two rungs up is held too", bool(w) and w.get("gap", 0) >= 1, json.dumps(w)[:200])
    if w:
        free = wait_until(lambda: not held_one(d) or None, 4, 0.05)
        torn = next(iter(wounded(d)), None)
        share = 1 - torn["left"] if torn else -1
        check("and gives a smaller bite", 0 < share < 0.25, "took %.3f" % share)
        check("and lets go by itself", bool(free), "held %s" % bool(held_one(d)))
        d.side_shot("bite_04_higher")

    # 6. Much bigger: towed by a nurse shark, which goes its own way. (A mini-sub until 2026-11-13, when vehicles
    # stopped being bitten: the user, "Sharks wouldnt be biting vehicles".)
    clear(d)
    d.dev("growth", "0")
    time.sleep(0.3)
    spawn_near(d, "nurse-shark 1", "nurse-shark")
    w = bite(d, "nurse-shark", length * 0.6)
    if w:
        check("a heavy thing tows the shark", w.get("flags", 0) & FLAG_HELD == 0, "flags %s" % w.get("flags"))
        # The server moving the shark (a reset, a pull-back) lets go, or the tow would haul it straight back.
        d.teleport_to(0, -60, -2000)
        time.sleep(1.5)
        here = d.mine().get("pos", [0, 0, 0])
        away = moved(here, [0, -60, -2000])
        check("a server move lets go, and the tow doesn't haul it back", not held_one(d) and away < 40,
              "%.0f studs from where it was moved, held %s" % (away, bool(held_one(d))))
        d.side_shot("bite_05_towed")
        # Left 2,000 studs behind, the bitten nurse shark is far past where it could be drawn: its rig is put away and
        # it's looked at only every few frames (CarcassLooks, EatConfig.DOZE_*). Back beside it, it has to wake and be
        # drawn on its parts mesh again.
        far_rigs = drawn_rings(d)
        left = next(iter(wounded(d)), None)
        if left:
            d.teleport_to(left["x"] + 30, left["y"], left["z"] + 30)
            again = wait_until(lambda: drawn_rings(d) or None, 3, 0.1)
            check("left far behind it isn't drawn, and back beside it it's drawn again",
                  not far_rigs and bool(again), "far off %d drawn, back %d" % (len(far_rigs), len(again or [])))
            # (and back to the open water the rest of the playtest goes on from: a carrier needs the room)
            d.teleport_to(0, -60, -2000)
            time.sleep(0.5)
    else:
        check("a heavy thing is bitten", False, "not held")
    wait_until(lambda: not held_one(d) or None, 9, 0.3)

    # 7. Giants: a whale shark, five rungs up, takes a nick and no hold; a carrier is too big to bite at all.
    clear(d)
    d.dev("growth", "0")
    time.sleep(0.3)
    spawn_near(d, "whale-shark 1", "whale-shark")
    before = d.mine()
    got = False
    for _ in range(10):
        target = d.nearest(ANY, "whale-shark") or next(iter(wounded(d)), None)
        if target:
            d.teleport_behind(target, length * 0.4)
        time.sleep(0.5)
        if d.mine().get("DebugNicked", 0) > before.get("DebugNicked", 0):
            got = True
            break
    check("a giant takes a nick", got and not d.state().get("held"), json.dumps(wounded(d))[:220])
    clear(d)
    d.dev("growth", "0")
    time.sleep(0.3)
    spawn_near(d, "aircraft-carrier 1", "aircraft-carrier")
    target = d.nearest(ANY, "aircraft-carrier")
    if target:
        for _ in range(4):
            target = d.nearest(ANY, "aircraft-carrier") or target
            d.teleport_behind(target, length * 0.4)
            time.sleep(0.5)
        check("a far bigger giant can't be bitten at all", not wounded(d) and not d.state().get("held"), json.dumps(wounded(d))[:160])

    # 8. Big creatures near the camera swim on their own bones, and their rigid parts are hidden meanwhile.
    for name, bones in (("bull-shark", "Spine1"), ("orca", "R01")):
        clear(d)
        spawn_near(d, name + " 1", name)
        fish = d.nearest(ANY, name)
        if not fish:
            check(name + " is there", False, "not spawned")
            continue
        d.teleport_to(fish["x"] + 40, fish["y"], fish["z"] + 40)
        time.sleep(3.5)
        answer = payload(d.client("""
local H = game:GetService("HttpService")
local out = { turned = 0, shown = 0, models = 0 }
for _, m in workspace.FishLooks:GetChildren() do
	if m.Name == %r then
		if m:IsA("Model") and m:FindFirstChild(%r, true) then
			out.models += 1
			for _, b in m:GetDescendants() do
				if b:IsA("Bone") then
					local _, angle = b.Transform:ToAxisAngle()
					if math.abs(angle) > 1e-3 then out.turned += 1 end
				end
			end
		elseif m:IsA("BasePart") and m.Transparency < 1 then
			out.shown += 1
		end
	end
end
return H:JSONEncode(out)""" % (name, bones))) or {}
        if d.client('return game:GetService("ReplicatedStorage"):FindFirstChild("SharkMeshes") ~= nil').strip().endswith("true"):
            check("a nearby " + name + " swims on its bones", answer.get("models", 0) >= 1 and answer.get("turned", 0) >= 4 and answer.get("shown", 1) == 0,
                  json.dumps(answer))

    # 9. People: R15, then R6. Limbs come off, the same list on both.
    for rig in ("R15", "R6"):
        clear(d)
        d.dev("growth", "0")
        d.server('workspace:SetAttribute("DevAvatarRig", "%s")' % rig)
        time.sleep(1.5)
        spawn_near(d, "swimmer 2", "swimmer")
        time.sleep(1.5)
        w = bite(d, "swimmer", length * 0.4)
        check(rig + ": a person is held", bool(w), json.dumps(w)[:160])
        if not w:
            continue
        def torn_one():
            for x in wounded(d):
                if x["mask"] != 8191:
                    return x
            return None
        torn = wait_until(torn_one, 6, 0.1)
        check(rig + ": a limb comes off", bool(torn), "mask %s" % (torn or {}).get("mask"))
        time.sleep(0.3)
        state = payload(d.client("""
local out = { rig = "?", gone = {}, short = {} }
local H = game:GetService("HttpService")
for _, m in workspace.PeopleLooks:GetChildren() do
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			if p.LocalTransparencyModifier >= 1 then table.insert(out.gone, p.Name) end
			if (p.Name == "Left Arm" or p.Name == "Right Arm" or p.Name == "Left Leg" or p.Name == "Right Leg") and p.Size.Y < 1.99 then
				table.insert(out.short, p.Name .. "=" .. string.format("%.2f", p.Size.Y))
			end
		end
	end
	out.rig = m:GetAttribute("Rig")
end
return H:JSONEncode(out)""")) or {}
        check(rig + ": it shows on the avatar", (state.get("gone") or state.get("short")) and state.get("rig") == rig,
              json.dumps(state)[:240])
        d.side_shot("bite_06_person_" + rig)
        wait_until(lambda: not held_one(d) or None, 9, 0.3)
    d.server('workspace:SetAttribute("DevAvatarRig", nil)')

    violations = d.server('return tostring(game:GetService("Players"):GetPlayers()[1]:GetAttribute("MovementViolations"))')
    check("the speed check let all of it through", "nil" in violations or violations.strip().endswith("0"), violations[-60:])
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
    _ = ME


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
