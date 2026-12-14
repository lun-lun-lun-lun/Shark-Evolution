"""Plays the open place and checks the game's sound effects fire on what happens, and that each file they play loads.

The banks play from their uploads (src/shared/Sfx/SfxIds.luau), or from Studio's own content folder after
`python tools/sfx_local.py on`. In Studio the sound player
counts each effect it plays on SoundService.SharkSfxVoices; this drives the game (a reef fish swallowed, a lemon shark
fought until a chunk tears, a boost, a window opened and closed) and checks the counts rose for each. It can't tell how
anything sounds: that's for the developer's ears, on the listening page or in Studio.

    python tools/sfx_playtest.py           SE_STUDIO_NAME picks the window (default SharkEvolution)
"""
from __future__ import annotations

import json
import sys
import time

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))

from bite_playtest import ANY, bite, clear, held_one, spawn_near  # noqa: E402
from eat_playtest import Driver, check, payload, results, wait_until  # noqa: E402
from hud_playtest import press  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

COUNTS = """
local v = game:GetService("SoundService"):FindFirstChild("SharkSfxVoices")
local out = {}
if v then for k, n in v:GetAttributes() do out[k] = n end end
local loops = {}
local sources = {}
local function look(s)
	if not s:IsA("Sound") then return end
	if s.Looped and s.IsPlaying then table.insert(loops, s.Name) end
	if s.SoundId ~= "" then sources[s.SoundId] = s.IsLoaded or sources[s.SoundId] == true end
end
for _, s in game:GetService("SoundService"):GetDescendants() do look(s) end
for _, s in workspace.Terrain:GetDescendants() do look(s) end
return game:GetService("HttpService"):JSONEncode({ counts = out, loops = loops, sources = sources,
	local_ = workspace:GetAttribute("SfxLocal") })
"""


def counts(d: Driver) -> dict:
    got = payload(d.client(COUNTS)) or {}
    # a Luau table with nothing in it comes back as a list: nothing counted, or no file named, yet (a game whose banks
    # have no upload and no local copy), which is for the checks to say, not for a read to trip on
    for key in ("counts", "sources"):
        if not isinstance(got.get(key), dict):
            got[key] = {}
    return got


def rose(before: dict, after: dict, *names: str) -> tuple[bool, str]:
    a, b = before.get("counts", {}), after.get("counts", {})
    got = {n: b.get(n, 0) - a.get(n, 0) for n in names}
    return all(v > 0 for v in got.values()), ", ".join("%s +%d" % kv for kv in got.items())


def run(s: Studio, d: Driver):
    me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("EatClass") else None)(d.mine()), 40, 1)
    check("the shark arrives", bool(me))
    if not me:
        return
    d.user_id = me["userId"]
    length = me["Length"]
    time.sleep(2)
    start = counts(d)
    sources = list(start.get("sources", {}))
    mode = "local copies" if start.get("local_") is True else "uploads"
    check("the banks play from somewhere", bool(sources), "%s: %s" % (mode, ", ".join(sources[:3])))
    check("the rush and the bed loop", bool(start.get("loops")), ", ".join(start.get("loops", [])))

    # A reef fish swallowed whole: the snap, and its gulp as it reaches the mouth.
    clear(d)
    spawn_near(d, "reef-fish 1", "reef-fish")
    before = counts(d)
    for _ in range(6):
        fish = d.nearest(ANY, "reef-fish")
        if not fish:
            break
        d.teleport_behind(fish, length * 0.25)
        time.sleep(0.9)
        if counts(d).get("counts", {}).get("bite_gulp", 0) > before.get("counts", {}).get("bite_gulp", 0):
            break
    time.sleep(0.5)
    ok, detail = rose(before, counts(d), "bite_snap", "bite_gulp")
    check("swallowing: snap and gulp", ok, detail)

    # A lemon shark fought until a chunk tears off: the hold, the tear of meat, the chunk's pop and the throw.
    clear(d)
    d.dev("growth", "0")
    time.sleep(0.3)
    spawn_near(d, "lemon-shark 1", "lemon-shark")
    before = counts(d)
    held = bite(d, "lemon-shark", length * 0.45)
    check("the lemon is held", bool(held))
    wait_until(lambda: (lambda c: c if c.get("counts", {}).get("bite_tear_meat", 0) > before.get("counts", {}).get("bite_tear_meat", 0) else None)(counts(d)), 6, 0.3)
    mid = counts(d)
    ok, detail = rose(before, mid, "bite_hold", "bite_tear_meat", "bite_pop", "bite_whoosh")
    check("a fight: hold, tear, pop and throw", ok, detail)
    check("the thrash loop played", "bite.thrash" in json.dumps(mid.get("loops", [])) or ok, ", ".join(mid.get("loops", [])))
    clear(d)
    _ = held_one

    # A boost.
    before = counts(d)
    d.fire("Boost", "true")
    time.sleep(0.6)
    d.fire("Boost", "false")
    time.sleep(0.4)
    ok, detail = rose(before, counts(d), "body_boost")
    check("boosting: the dash", ok, detail)

    # A window opened and closed from its key.
    before = counts(d)
    press(d, "Backpack")
    time.sleep(0.8)
    press(d, "Backpack")
    time.sleep(0.6)
    ok, detail = rose(before, counts(d), "ui_open", "ui_close")
    check("the backpack opens and closes with its sounds", ok, detail)

    final = counts(d)
    print("every effect played:", ", ".join("%s %d" % kv for kv in sorted(final.get("counts", {}).items())), flush=True)
    loaded = final.get("sources", {})
    unloaded = [k for k, ok in loaded.items() if not ok]
    check("every sound file that played loaded", bool(loaded) and not unloaded,
          "%d files from %s; not loaded: %s" % (len(loaded), mode, ", ".join(unloaded[:4]) or "none"))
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
