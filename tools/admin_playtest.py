"""Plays the game and presses each of the admin panel's buttons (src/client/Dev/DevPanel.luau; wiki/systems/
architecture.md, Admin commands), checking what each does: the next and previous shark, grow and shrink (the
server's growth), infinite boost on and off, a move, a hunter now, the spawner opening and shutting, and the panel
folding. The map prototype's "next place" and "time" when its map is in the place. And the memory test (its "mem test"
button): the whole of it played fast, its result, and everything put back.

    python tools/admin_playtest.py [window]      e.g. Test1, or a local copy's window; the default is the game's place

Playtests can't click, so it presses a button by its name through the player's DevPanelPress attribute, which runs
the same function the button does. That the buttons are on the screen, three to a row, is for the shots and a person.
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

PANEL = """local p = %s
local gui = p.PlayerGui:FindFirstChild("DevPanel")
local chip = gui and gui:FindFirstChild("Chip")
local grid = chip and chip:FindFirstChild("Buttons")
-- open: its buttons are up (its fold button is its own, in the HUD's top row, since 2026-11-14); shown: the panel's
-- on the screen, which needs the HUD laid out (ree lays nothing out)
local out = { panel = chip ~= nil, open = grid ~= nil and grid.Visible, buttons = {} }
out.shown = chip ~= nil and chip.Visible
local toggle = gui and gui:FindFirstChild("AdminToggle")
local hud = p.PlayerGui:FindFirstChild("Hud")
local cash = hud and hud:FindFirstChild("Cash", true)
out.toggleShown = toggle ~= nil and toggle.Visible
if toggle and cash then
	-- its middle on the top row's, right of it left of cash
	local tm = toggle.AbsolutePosition.Y + toggle.AbsoluteSize.Y / 2
	local cm = cash.AbsolutePosition.Y + cash.AbsoluteSize.Y / 2
	out.toggleRow = math.abs(tm - cm)
	out.toggleLeftOfCash = toggle.AbsolutePosition.X + toggle.AbsoluteSize.X <= cash.AbsolutePosition.X + 1
end
for _, b in (grid and grid:GetChildren() or {}) do
	if b:IsA("TextButton") and b.Visible then
		out.buttons[b.Name] = b.Text
	end
end
local model
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then model = m end
end
out.species = model and model:GetAttribute("Species")
out.boost = p:GetAttribute("DevInfiniteBoost")
out.move = p:GetAttribute("DevPlayMove")
local spawner = p.PlayerGui:FindFirstChild("Spawner")
local sp = spawner and spawner:FindFirstChild("Panel")
out.spawner = sp ~= nil and sp.Visible
out.explore = p:GetAttribute("ExploreCommand")
out.clock = game:GetService("Lighting").ClockTime
out.map = workspace:FindFirstChild("Map") ~= nil
return game:GetService("HttpService"):JSONEncode(out)""" % ME


MEMTEST = """local p = %s
local gui = p.PlayerGui:FindFirstChild("MemoryTest")
local words = gui and gui:FindFirstChild("Words", true)
local copy = gui and gui:FindFirstChild("Copy", true)
return game:GetService("HttpService"):JSONEncode({
	open = gui ~= nil,
	words = words and words.Text or nil,
	json = copy and copy.Text or nil,
	held = p:GetAttribute("QualityLevel"),
	shadows = game:GetService("Lighting").GlobalShadows,
})""" % ME


def press(d: Driver, name: str):
    d.client('%s:SetAttribute("DevPanelPress", %r)' % (ME, name + "#" + str(time.time())))


def run(s: Studio, d: Driver):
    first = wait_until(lambda: (d.mine().get("userId") and d.mine()) or None, 30, 0.5)
    d.user_id = int((first or {}).get("userId", 0))
    time.sleep(2)
    panel = payload(d.client(PANEL)) or {}
    want = {"Back", "Next", "Hunter", "Shrink", "Grow", "Boost", "Move1", "Spawner"}
    have = set(panel.get("buttons", {}))
    check("the admin panel is up, with its buttons", panel.get("panel") and want <= have,
          "missing %s, have %s" % (sorted(want - have), sorted(have)))

    # sharks: next, then back to where it was
    start = panel.get("species")
    press(d, "Next")
    after = wait_until(lambda: (lambda r: r if r.get("species") and r["species"] != start else None)(
        payload(d.client(PANEL)) or {}), 8, 0.3) or {}
    check("next shark swaps the shark", bool(after) and after.get("species") != start,
          "%s -> %s" % (start, after.get("species")))
    time.sleep(1.2)  # clear of the server's swap cooldown (SharkService, DEV_SWAP_COOLDOWN), with room
    press(d, "Back")
    back = wait_until(lambda: (lambda r: r if r.get("species") == start else None)(
        payload(d.client(PANEL)) or {}), 8, 0.3) or {}
    check("previous shark swaps it back", back.get("species") == start, "%s" % back.get("species"))

    # growth: two steps up go on from each other, one down
    time.sleep(1.5)
    g0 = d.state().get("growth", 0)
    press(d, "Grow")
    time.sleep(0.4)
    press(d, "Grow")
    time.sleep(1.0)
    g1 = d.state().get("growth", 0)
    check("grow twice: the server's growth goes up two steps", g1 >= g0 + 0.18, "%.3f -> %.3f" % (g0, g1))
    press(d, "Shrink")
    time.sleep(1.0)
    g2 = d.state().get("growth", 0)
    check("shrink: down a step", g2 <= g1 - 0.08, "%.3f -> %.3f" % (g1, g2))

    # infinite boost toggles
    b0 = (payload(d.client(PANEL)) or {}).get("boost")
    press(d, "Boost")
    time.sleep(0.4)
    b1 = (payload(d.client(PANEL)) or {}).get("boost")
    press(d, "Boost")
    time.sleep(0.4)
    b2 = (payload(d.client(PANEL)) or {}).get("boost")
    check("the boost button toggles infinite boost", b1 is not None and b1 != b2,
          "%s -> %s -> %s" % (b0, b1, b2))

    # a move
    press(d, "Move1")
    time.sleep(0.5)
    r = payload(d.client(PANEL)) or {}
    first_move = (r.get("buttons") or {}).get("Move1", "")
    check("a move button plays that move", isinstance(r.get("move"), str) and r["move"].split("#")[0] == first_move,
          "DevPlayMove %s, the button says %r" % (r.get("move"), first_move))

    # a hunter now
    h0 = d.state().get("hunters", 0)
    press(d, "Hunter")
    h1 = wait_until(lambda: (lambda n: n if n > h0 else None)(d.state().get("hunters", 0)), 6, 0.4) or 0
    check("the hunter button sends a hunter after you", h1 > h0, "%s -> %s" % (h0, h1))

    # the spawner opens and shuts
    s0 = (payload(d.client(PANEL)) or {}).get("spawner")
    press(d, "Spawner")
    time.sleep(0.4)
    s1 = (payload(d.client(PANEL)) or {}).get("spawner")
    press(d, "Spawner")
    time.sleep(0.4)
    s2 = (payload(d.client(PANEL)) or {}).get("spawner")
    check("the spawner button opens and shuts the spawner", s1 != s0 and s2 == s0, "%s -> %s -> %s" % (s0, s1, s2))

    # the map's own, where its map is in the place
    if panel.get("map"):
        press(d, "Time")
        time.sleep(0.6)
        r = payload(d.client(PANEL)) or {}
        check("time asks the map for the next time of day", r.get("explore") == "time", "ExploreCommand %s" % r.get("explore"))

    # the memory test (src/client/Dev/MemoryTest.luau): the whole of it, thirty times as fast as a phone plays it
    d.server('workspace:SetAttribute("DevMemoryTestScale", 0.03)')
    time.sleep(0.5)
    m0 = payload(d.client(MEMTEST)) or {}
    press(d, "MemTest")
    done = wait_until(lambda: (lambda r: r if "Done." in str(r.get("words") or "") or "stopped" in str(
        r.get("words") or "") else None)(payload(d.client(MEMTEST)) or {}), 40, 0.5) or {}
    words = str(done.get("words") or "")
    try:
        found = json.loads(done.get("json") or "{}")
    except ValueError:
        found = {}
    phases = found.get("phases") or []
    by_name = {p.get("name"): p for p in phases if isinstance(p, dict)}
    check("the mem test button runs the memory test through its six phases and shows the result",
          "Done." in words and "MEMORY TEST" in words and len(phases) == 6
          and all(name in words for name in ("as found", "max again", "shadows back")),
          "%d phases; it says: %s" % (len(phases), words[:300].replace("\n", " | ")))
    low, top = by_name.get("low") or {}, by_name.get("max") or {}
    check("it holds the top level, then the bottom, and reads memory through each",
          top.get("pace") == 3 and low.get("pace") == 0 and low.get("level") == 0
          and len(low.get("mb") or []) >= 10 and isinstance((found.get("device") or {}).get("kind"), str)
          and len(((found.get("session") or {}).get("mb")) or []) >= 1,
          "max at pace %s, low at %s/%s with %d readings; device %s; %d readings in the session's log"
          % (top.get("pace"), low.get("pace"), low.get("level"), len(low.get("mb") or []),
             (found.get("device") or {}).get("kind"), len(((found.get("session") or {}).get("mb")) or [])))
    check("and puts back the graphics setting and the place's shadows as they were",
          done.get("held") == m0.get("held") and done.get("shadows") == m0.get("shadows"),
          "QualityLevel %s -> %s, shadows %s -> %s" % (m0.get("held"), done.get("held"), m0.get("shadows"),
                                                       done.get("shadows")))
    press(d, "MemTest")
    time.sleep(0.4)
    shut = payload(d.client(MEMTEST)) or {}
    check("the button again closes it", done.get("open") is True and shut.get("open") is False,
          "%s -> %s" % (done.get("open"), shut.get("open")))
    # the session so far, with no test (2026-11-23, after the first phone's test: for a look after ordinary play)
    press(d, "MemLog")
    time.sleep(0.5)
    log = payload(d.client(MEMTEST)) or {}
    said = str(log.get("words") or "")
    press(d, "MemLog")
    time.sleep(0.4)
    gone = payload(d.client(MEMTEST)) or {}
    check("the mem log button shows the session's memory so far at once, and again closes it",
          log.get("open") is True and "session " in said and "log, " in said and "phase " not in said
          and gone.get("open") is False,
          "%s -> %s; it says: %s" % (log.get("open"), gone.get("open"), said[:260].replace("\n", " | ")))
    d.server('workspace:SetAttribute("DevMemoryTestScale", nil)')

    # folding
    press(d, "Toggle")
    time.sleep(0.4)
    folded = (payload(d.client(PANEL)) or {}).get("open")
    press(d, "Toggle")
    time.sleep(0.4)
    unfolded = (payload(d.client(PANEL)) or {}).get("open")
    check("the admin button folds the panel and opens it again", folded is False and unfolded is True,
          "%s, %s" % (folded, unfolded))

    # its button in the top row, left of cash (the user, 2026-11-14: "Move the admin menu to the top bar")
    r = payload(d.client(PANEL)) or {}
    check("the admin button sits in the top row, left of cash",
          r.get("toggleShown") is True and (r.get("toggleRow") if r.get("toggleRow") is not None else 99) < 3 and r.get("toggleLeftOfCash") is True,
          "shown %s, off the row's middle by %s px, left of cash %s"
          % (r.get("toggleShown"), r.get("toggleRow"), r.get("toggleLeftOfCash")))
    # the settings' "admin panel" switch hides the button and the panel, and shows them again (AdminHidden)
    d.client('%s:SetAttribute("AdminHidden", true)' % ME)
    time.sleep(0.5)
    hidden = payload(d.client(PANEL)) or {}
    d.client('%s:SetAttribute("AdminHidden", nil)' % ME)
    time.sleep(0.5)
    shown = payload(d.client(PANEL)) or {}
    check("the settings' admin switch hides the button and the panel, and brings them back",
          hidden.get("toggleShown") is False and hidden.get("shown") is False and shown.get("toggleShown") is True,
          "hidden: button %s panel %s; back: button %s"
          % (hidden.get("toggleShown"), hidden.get("shown"), shown.get("toggleShown")))

    errors = [e for e in script_errors(s.console()) if "Dev" in e or "Admin" in e]
    check("no admin panel script errors", not errors, "; ".join(errors)[:600])


def main(argv: list[str]):
    name = argv[0] if argv else None
    with (Studio(name) if name else Studio()) as s:
        d = Driver(s)
        print(s.play(True), flush=True)
        time.sleep(6)
        try:
            run(s, d)
        finally:
            print(s.play(False), flush=True)
    failed = [r for r in results if not r[1]]
    print("\n%d passed, %d failed" % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
