"""Plays the open place and checks the music follows what happens: a song starts with its layers together, calm while
swimming, a chime when the shark grows a tier, the hunter layers rising as hunters come, and the cut and return when the
shark is eaten. On a place with the map, it also swims to deep water and checks the song changes to the Abyss's.

The music plays from its uploads (src/shared/Music/MusicIds.luau), or from Studio's own content folder after
`python tools/sfx_local.py on`. In Studio the player keeps its state on SoundService.SharkMusic's attributes (Song,
State, Calm, Tense, Full, Drift, Chimes, Deaths, Playing), which this reads. It can't tell how anything sounds.

    python tools/music_playtest.py           SE_STUDIO_NAME picks the window (default SharkEvolution)
"""
from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from eat_playtest import Driver, check, payload, results, wait_until  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

READ = """
local g = game:GetService("SoundService"):FindFirstChild("SharkMusic")
local out = g and g:GetAttributes() or {}
local ids = {}
if g then
	for _, s in g:GetChildren() do
		if s:IsA("Sound") then ids[s.Name] = s.IsLoaded end
	end
end
out.sounds = ids
local map = game:GetService("ReplicatedStorage").Shared:FindFirstChild("Map")
out.map = map ~= nil and map:FindFirstChild("MapData") ~= nil
return game:GetService("HttpService"):JSONEncode(out)
"""


def music(d: Driver) -> dict:
    return payload(d.client(READ)) or {}


def run(s: Studio, d: Driver):
    me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("EatClass") else None)(d.mine()), 40, 1)
    check("the shark arrives", bool(me))
    if not me:
        return
    d.user_id = me["userId"]

    # A song starts, its layers loaded and playing together, calm while swimming.
    m = wait_until(lambda: (lambda x: x if x.get("Playing") else None)(music(d)), 20, 0.5) or music(d)
    check("a song plays", bool(m.get("Playing")), "song %s, sounds %s" % (m.get("Song"), m.get("sounds")))
    time.sleep(4)
    m = music(d)
    check("its layers play together", m.get("Drift", 999) <= 30, "drift %s ms" % m.get("Drift"))
    check("calm while swimming", m.get("State") == "swim" and m.get("Calm", 0) > 0.8 and m.get("Full", 1) < 0.05,
          "state %s, calm %s, tense %s, full %s" % (m.get("State"), m.get("Calm"), m.get("Tense"), m.get("Full")))
    loaded = m.get("sounds", {})
    check("every file of the song loaded", bool(loaded) and all(loaded.values()),
          ", ".join(k for k, v in loaded.items() if not v) or "%d files" % len(loaded))

    # Growing a tier: a chime.
    before = music(d).get("Chimes", 0)
    d.dev("growth", "0.75")
    chimed = wait_until(lambda: music(d).get("Chimes", 0) > before or None, 6, 0.3)
    check("growing a tier chimes", bool(chimed), "chimes %s -> %s" % (before, music(d).get("Chimes", 0)))

    # Hunters: the music rises as they come, to the full layer when one charges or has hold.
    d.teleport_to(0, -60, -2000)
    time.sleep(1)
    d.dev("growth", "0.75")
    for _ in range(2):
        d.dev("hunter")
    close = wait_until(lambda: (lambda x: x if x.get("State") in ("close", "charge") and x.get("Tense", 0) > 0.5 else None)(music(d)), 25, 0.5)
    check("a hunter near raises the music", bool(close), "state %s, tense %s" % ((close or {}).get("State"), (close or {}).get("Tense")))
    charge = wait_until(lambda: (lambda x: x if x.get("State") == "charge" and x.get("Full", 0) > 0.5 else None)(music(d)), 25, 0.3)
    check("a charge or a bite brings the full layer", bool(charge),
          "state %s, full %s" % ((charge or {}).get("State"), (charge or {}).get("Full")))

    # Eaten: the layers cut, and come back calm after the hold.
    deaths = music(d).get("Deaths", 0)
    killed_before = d.mine().get("DebugKilled", 0)
    d.dev("growth", "0.02")

    def eaten():
        if music(d).get("Deaths", 0) > deaths:
            return True
        d.dev("growth", "0.02")
        if d.mine().get("DebugKilled", 0) == killed_before:
            d.dev("hunter")
        return None

    died = wait_until(eaten, 40, 1)
    check("being eaten plays the fall", bool(died), "deaths %s, killed %s" % (music(d).get("Deaths", 0), d.mine().get("DebugKilled", 0)))
    if died:
        time.sleep(1.5)
        cut = music(d)
        check("the layers cut out", max(cut.get("Calm", 1), cut.get("Tense", 1), cut.get("Full", 1)) < 0.1,
              "calm %s, tense %s, full %s" % (cut.get("Calm"), cut.get("Tense"), cut.get("Full")))
        back = wait_until(lambda: (lambda x: x if x.get("Calm", 0) > 0.5 else None)(music(d)), 14, 0.5)
        check("and come back calm", bool(back) and (back or {}).get("State") == "swim",
              "state %s (%s), calm %s" % ((back or {}).get("State"), (back or {}).get("Why"), (back or {}).get("Calm")))

    # With the map: deep water plays the Abyss's song (the test tank's drop and abyss cells).
    if music(d).get("map"):
        d.dev("growth", "0")
        d.teleport_to(-224, -40, -192)
        song = wait_until(lambda: (lambda x: x if x.get("Song") == "the-abyss" else None)(music(d)), 20, 0.5)
        check("the deep plays the Abyss", bool(song), "song %s" % music(d).get("Song"))

    final = music(d)
    print("music:", {k: final.get(k) for k in ("Song", "State", "Why", "Songs", "Chimes", "Deaths", "Rests", "Drift")}, flush=True)
    check("its layers still together", final.get("Drift", 999) <= 30, "drift %s ms" % final.get("Drift"))
    errors = script_errors(s.console())
    check("no script errors", not errors, "; ".join(errors[:4]))


def main(argv: list[str]):
    with Studio() as s:
        d = Driver(s)
        print(s.play(True), flush=True)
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
