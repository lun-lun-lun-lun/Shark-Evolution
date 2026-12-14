"""Plays laps of everything a long session does, and after each lap counts what the session still holds, to find what
only ever grows: a leak (wiki/systems/testing-and-performance.md, The soak).

    python tools/offline.py soak_playtest.py [--map] [--laps 6] [--rest 40] [--tag name] [--only bots,bite]
    SE_STUDIO_NAME=MapLocal python tools/soak_playtest.py MapLocal [--laps 4]      the same laps in Studio
    python tools/soak_playtest.py compare tools/perf/soak-before.json tools/perf/soak-after.json

A lap: fish and big creatures spawned and eaten, a swim with a boost, a server's worth of other sharks with riders
arriving and leaving, a bite that tears a creature apart, hunters, something broken and repaired, a change of shark
and back, growing and shrinking, every quality level, the HUD's windows opened and closed, a death and, on the map, a
flop on the beach. Then everything is cleared and the lap rests for --rest seconds, long enough for idle pools to be
freed (FishConfig.POOL_IDLE 30 s), so what's left is what the game keeps.

Offline the count is ree's census (tools/offline.py's census()): after a full collection, every live thread, connection
and pending timer by the Luau line that made it, every instance by class and top-level parent, and the Luau heap
that's left. Both sides share one VM there, so it's the client's and the server's together. In Studio it's every
instance by class and place, on each side, and the client's memory by Roblox's own tags, which only Studio and a
device have (and Studio's carry Studio itself: only differences between laps mean anything).

A line is reported when it's higher after the last lap than after the first and rose in at least half the laps
between: one lap's worth of warm-up (pools filling, things made once) isn't a leak, something that climbs every lap is.
Numbers go to tools/perf/soak-<tag>.json.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from bite_playtest import bite, spawn_near  # noqa: E402
from break_playtest import Breaker  # noqa: E402
from eat_playtest import ME, Driver, payload, wait_until  # noqa: E402
from hud_playtest import CONTEXT  # noqa: E402
from perf_playtest import BIG, FISH  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

OUT = os.path.join(HERE, "perf")
SNIPPET = re.compile(r"^\(nil\) ModuleScript (Client|Server|Edit)\d+$")
SPOT = (0.0, -40.0, -150.0)  # open water in the test tank and the dev world, facing -Z
STEPS = ["fish", "eat", "big", "swim", "bots", "bite", "hunters", "break", "sharks", "grow", "quality", "hud", "reset",
         "land"]

# Every instance by class and place, and (on the client) memory by Roblox's tags: the count where there's no census.
COUNT = """
local H = game:GetService("HttpService")
local Players = game:GetService("Players")
local out = { instances = {}, memory = {} }
local function count(root, name)
	local n = {}
	for _, d in root:GetDescendants() do
		n[d.ClassName] = (n[d.ClassName] or 0) + 1
	end
	for class, c in n do
		out.instances[class .. " @ " .. name] = c
	end
end
for _, child in workspace:GetChildren() do
	count(child, "Workspace/" .. child.Name)
end
for _, service in { "ReplicatedStorage", "Lighting", "SoundService", "ServerStorage", "ReplicatedFirst" } do
	local ok, s = pcall(game.GetService, game, service)
	if ok and s then
		for _, child in s:GetChildren() do
			count(child, service .. "/" .. child.Name)
		end
	end
end
local me = Players.LocalPlayer
if me then
	for _, holder in { "PlayerGui", "PlayerScripts" } do
		local h = me:FindFirstChild(holder)
		if h then
			for _, child in h:GetChildren() do
				count(child, holder .. "/" .. child.Name)
			end
		end
	end
	local Stats = game:GetService("Stats")
	for _, tag in Enum.DeveloperMemoryTag:GetEnumItems() do
		local ok, mb = pcall(Stats.GetMemoryUsageMbForTag, Stats, tag)
		if ok and type(mb) == "number" then
			out.memory[tag.Name] = mb
		end
	end
	local ok, total = pcall(Stats.GetTotalMemoryUsageMb, Stats)
	out.memory.Total = if ok then total else 0
end
return H:JSONEncode(out)
"""


def press_hud(d: Driver, action: str):
    d.client("local a = %s:FindFirstChild(%r) if a then a:Fire(true) task.wait(0.05) a:Fire(false) end" % (CONTEXT, action))


def nonce() -> str:
    nonce.n = getattr(nonce, "n", 0) + 1  # type: ignore[attr-defined]
    return "#%d" % nonce.n  # type: ignore[attr-defined]


def lap(s: Studio, d: Driver, b: Breaker, length: float, has_map: bool, only: set[str], rest: float) -> list[str]:
    """One lap of everything. `d` asks the eating side's questions and `b` the breaking side's. Returns what each
    step did, for the log."""
    said: list[str] = []

    def step(name: str) -> bool:
        return not only or name in only

    def note(name: str, text: str):
        said.append("%s: %s" % (name, text))

    d.teleport_to(*SPOT)
    time.sleep(1)
    if step("fish"):
        for command in FISH:
            d.spawn(command)
            time.sleep(0.4)
        time.sleep(2)
    if step("eat"):
        before = d.mine().get("DebugEaten", 0)
        for _ in range(10):
            fish = d.nearest(0)
            if not fish:
                break
            d.teleport_behind(fish, length * 0.3)
            time.sleep(0.8)
        note("eat", "ate %d" % (d.mine().get("DebugEaten", 0) - before))
    if step("big"):
        d.teleport_to(*SPOT)
        for command in BIG:
            d.spawn(command)
            time.sleep(0.4)
        time.sleep(2)
    if step("swim"):
        d.fire("Move", "Vector2.new(0.55, 1)")
        d.fire("Boost", "true")
        time.sleep(4)
        d.fire("Boost", "false")
        d.fire("Move", "Vector2.new(0, 0)")
        time.sleep(0.5)
    if step("bots"):
        d.teleport_to(*SPOT)
        d.server('workspace:SetAttribute("DevBots", 12)')
        d.client('%s:SetAttribute("DevEffectCommand", "ghosts 12 %s")' % (ME, nonce()))
        time.sleep(7)
        drawn = d.client('local f = workspace:FindFirstChild("SharkLooks") return f and #f:GetChildren() or 0').strip()
        d.server('workspace:SetAttribute("DevBots", 0)')
        d.client('%s:SetAttribute("DevEffectCommand", "ghosts 0 %s")' % (ME, nonce()))
        time.sleep(2)
        note("bots", "%s sharks drawn with 12 bots" % drawn.split()[-1] if drawn else "?")
    if step("bite"):
        d.dev("growth", "0")
        d.teleport_to(*SPOT)
        time.sleep(0.5)
        target = spawn_near(d, "barracuda 3", "barracuda")
        held = bite(d, "barracuda", length * 0.3) if target else None
        time.sleep(6)
        note("bite", "held %s" % (bool(held)))
    if step("hunters"):
        d.dev("growth", "0.95")
        time.sleep(1.5)
        for command in ("hunter barracuda 2", "hunter mini-sub 1"):
            d.spawn(command)
            time.sleep(0.5)
        time.sleep(6)
        d.dev("growth", "0")
        time.sleep(1)
    if step("break"):
        thing = b.nearest(None, SPOT)
        if thing and thing.get("aim"):
            broke = b.read().get("DebugBroke", 0)
            b.run_at(tuple(thing["aim"]), 24, 1, True, 1.6)
            time.sleep(1.5)
            note("break", "broke %d" % (b.read().get("DebugBroke", 0) - broke))
            b.query('ask.action = "repair"')
            time.sleep(1)
        else:
            note("break", "nothing to break near")
    if step("sharks"):
        for name in ("Next", "Next", "Next", "Back", "Back", "Back"):
            d.client('%s:SetAttribute("DevPanelPress", "%s%s")' % (ME, name, nonce()))
            time.sleep(1.6)
    if step("grow"):
        d.teleport_to(0, -300, -2000) if not has_map else d.teleport_to(*SPOT)
        d.dev("growth", "0.6")
        time.sleep(2.5)
        d.dev("growth", "0")
        time.sleep(2.5)
    if step("quality"):
        for level in ("0", "1", "2", "3", "nil"):
            d.client('workspace:SetAttribute("DevQuality", %s)' % level)
            time.sleep(1.5)
    if step("hud"):
        for action in ("Backpack", "Shop", "Sell", "Guide", "Guide", "Settings", "Settings", "Quests", "Quests"):
            press_hud(d, action)
            time.sleep(0.7)
        for word in ("ate", "ate", "ate", "hurt", "card", "ate"):
            d.client('%s:SetAttribute("DevEffectCommand", "%s %s")' % (ME, word, nonce()))
            time.sleep(0.4)
        time.sleep(1)
    if step("reset"):
        d.client('%s:SetAttribute("DevResetCommand", "%s")' % (ME, nonce()))
        time.sleep(3)
    if step("land") and has_map:
        beach = d.client(
            'local M = require(game:GetService("ReplicatedStorage").Shared.Map.MapData) local b = M.LANDMARKS '
            'and M.LANDMARKS.Beach if not b then return "none" end return string.format("%.1f,%.1f,%.1f", b.X, b.Y, b.Z)'
        ).strip().split()[-1]
        if "," in beach:
            bx, by, bz = [float(v) for v in beach.split(",")]
            b.place((bx, by + 3, bz + 22), (bx, by + 3, bz - 6))
            time.sleep(3)
            d.fire("Move", "Vector2.new(0, 1)")
            time.sleep(3)
            d.fire("Move", "Vector2.new(0, 0)")
        else:
            note("land", "no beach: " + beach[:80])
    # Everything away, and long enough at rest for idle pools to be freed.
    d.teleport_to(*SPOT)
    d.spawn("clear")
    d.dev("growth", "0")
    d.server('workspace:SetAttribute("DevBots", 0)')
    time.sleep(rest)
    return said


def take(s: Studio) -> dict:
    """What's held now, as { key: number }, with "heap KB" and the memory tags where there are any."""
    out: dict[str, float] = {}
    if hasattr(s, "census"):
        c = s.census()  # type: ignore[attr-defined]
        for cls, root, n in c.get("instances", []):
            if cls == "ModuleScript" and SNIPPET.match(root):
                continue  # the session's own: a call of this playtest's that left something connected
            out["inst  %s @ %s" % (cls, root)] = n
        for site, fn, signal, cls, n in c.get("connections", []):
            out["conn  %s.%s  by %s  fn %s" % (cls, signal, site, fn)] = n
        for site, fn, at, status, held, n in c.get("threads", []):
            out["thread  %s  fn %s  at %s (%s %s)" % (site, fn, at, status, held)] = n
        for row in c.get("timers", []):
            out["timer  %s %s" % (row[0], row[1])] = row[2]
        out["heap KB"] = c.get("heapKb", 0)
        return out
    for side in ("Client", "Server"):
        counted = payload(s.run(COUNT, side)) or {}
        for key, n in (counted.get("instances") or {}).items():
            out["inst  %s  [%s]" % (key, side.lower())] = n
        for tag, mb in (counted.get("memory") or {}).items():
            out["MB  %s" % tag] = round(mb, 2)
    return out


def orphans(s: Studio, row: dict[str, float], top: int = 14) -> list:
    """What holds the biggest trees outside the DataModel (offline only): the roots the census files under "(nil)"."""
    trees: dict[str, float] = {}
    for key, n in row.items():
        if key.startswith("inst  ") and " @ (nil) " in key:
            root = key.split(" @ (nil) ", 1)[1].replace(" (pinned)", "")
            trees[root] = trees.get(root, 0) + n
    biggest = sorted(trees.items(), key=lambda item: -item[1])[:top]
    if not biggest:
        return []
    found = s.holders([root for root, _ in biggest])  # type: ignore[attr-defined]
    groups = found.get("groups", []) if isinstance(found, dict) else []
    print("\nheld outside the game's tree, biggest first: what holds each")
    for group in groups:
        print("  %6d instances in %d of %r (%s)" % (group.get("instances", 0), group.get("roots", 0), group.get("filter"),
                                                   ", ".join("%s %s" % (n, how) for how, n in (group.get("explained") or {}).items())))
        for way in (group.get("ways") or [])[:3]:
            print("          x%d  %s" % (way.get("roots", 0), str(way.get("way"))[:260]))
        for holder in (group.get("otherHolders") or [])[:3]:
            print("          x%d  held by %s" % (holder.get("references", 0), str(holder.get("holder"))[:200]))
    return groups


def totals(row: dict[str, float]) -> dict[str, float]:
    kinds = {"inst": 0.0, "conn": 0.0, "thread": 0.0, "timer": 0.0}
    for key, n in row.items():
        kind = key.split("  ", 1)[0]
        if kind in kinds:
            kinds[kind] += n
    return kinds


def growing(rows: list[dict[str, float]]) -> list[tuple[str, list[float]]]:
    """Lines higher after the last lap than after the first that rose in at least half the laps between."""
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    found = []
    for key in keys:
        series = [row.get(key, 0) for row in rows]
        rises = sum(1 for a, b in zip(series, series[1:]) if b > a)
        falls = sum(1 for a, b in zip(series, series[1:]) if b < a)
        if series[-1] > series[0] and rises >= max(2, (len(series) - 1 + 1) // 2) and rises > falls:
            found.append((key, series))
    found.sort(key=lambda item: -(item[1][-1] - item[1][0]))
    return found


def report(rows: list[dict[str, float]], top: int = 60):
    print("\nafter each lap:")
    for i, row in enumerate(rows):
        t = totals(row)
        extra = "  heap %.0f KB" % row["heap KB"] if "heap KB" in row else ""
        if "MB  Total" in row:
            extra += "  memory %.0f MB" % row["MB  Total"]
        print("  lap %d: %d instances, %d connections, %d threads, %d timers%s"
              % (i + 1, t["inst"], t["conn"], t["thread"], t["timer"], extra))
    found = growing(rows)
    print("\n%d lines grew lap after lap%s:" % (len(found), "" if found else " (nothing leaks that these laps reach)"))
    for key, series in found[:top]:
        print("  %+8.6g  %s   %s" % (series[-1] - series[0], key, " ".join("%g" % v for v in series)))
    return found


def compare(a_path: str, b_path: str):
    with open(a_path, encoding="utf-8") as f:
        a = json.load(f)
    with open(b_path, encoding="utf-8") as f:
        b = json.load(f)
    for name, run in (("before", a), ("after", b)):
        rows = run["laps"]
        first, last = totals(rows[0]), totals(rows[-1])
        print("%s (%s): %d laps" % (name, os.path.basename(a_path if run is a else b_path), len(rows)))
        for kind in ("inst", "conn", "thread", "timer"):
            print("   %-7s %8d -> %8d  (%+d)" % (kind, first[kind], last[kind], last[kind] - first[kind]))
        if "heap KB" in rows[0]:
            print("   heap    %8.0f -> %8.0f KB  (%+.0f)" % (rows[0]["heap KB"], rows[-1]["heap KB"],
                                                           rows[-1]["heap KB"] - rows[0]["heap KB"]))
        print("   lines that grew lap after lap: %d" % len(growing(rows)))


def main(argv: list[str]):
    if argv and argv[0] == "compare":
        return compare(argv[1], argv[2])

    def option(flag: str, default: str) -> str:
        if flag in argv:
            at = argv.index(flag)
            value = argv[at + 1]
            del argv[at:at + 2]
            return value
        return default

    laps = int(option("--laps", "6"))
    rest = float(option("--rest", "40"))
    tag = option("--tag", "run")
    only = {w for w in option("--only", "").split(",") if w}
    unknown = only - set(STEPS)
    if unknown:
        raise SystemExit("soak: no step called %s (%s)" % (", ".join(sorted(unknown)), ", ".join(STEPS)))
    name = argv[0] if argv else None
    rows: list[dict[str, float]] = []
    held: list = []
    with (Studio(name) if name else Studio()) as s:
        d, b = Driver(s), Breaker(s)
        b.asked = 100000  # (the two ask through different queries, but never with the same number)
        if hasattr(s, "census"):
            s.census(start=True)  # type: ignore[attr-defined]
        print(s.play(True), flush=True)
        try:
            me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("pos") else None)(d.mine()), 60, 1)
            if not me:
                raise SystemExit("the shark never arrived")
            d.user_id = b.user_id = me["userId"]
            has_map = d.server('return tostring(workspace:FindFirstChild("Map") ~= nil)').strip().endswith("true")
            time.sleep(5)
            for n in range(laps):
                started = time.time()
                said = lap(s, d, b, me["Length"], has_map, only, rest)
                row = take(s)
                rows.append(row)
                t = totals(row)
                print("lap %d (%.0f s): %d instances, %d connections, %d threads%s   %s"
                      % (n + 1, time.time() - started, t["inst"], t["conn"], t["thread"],
                         ", heap %.0f KB" % row["heap KB"] if "heap KB" in row else "", "; ".join(said)), flush=True)
            errors = script_errors(s.console())
            if errors:
                print("script errors: " + " | ".join(errors[:6]), flush=True)
            if hasattr(s, "holders"):
                held = orphans(s, rows[-1])
        finally:
            print(s.play(False), flush=True)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "soak-%s.json" % tag)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"laps": rows, "map": has_map, "only": sorted(only), "held": held}, f, indent=1)
    report(rows)
    print("\nwritten to " + os.path.relpath(path, os.path.dirname(HERE)))


if __name__ == "__main__":
    main(sys.argv[1:])
