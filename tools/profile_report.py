"""Reads a script profile saved by tools/perf_playtest.py profile (Roblox's ScriptProfilerService, as its Developer Console
tab shows) and prints where the Luau time went: by script, by function (its own time, without what it calls), and what
each frame signal carries.

    python tools/profile_report.py tools/perf/profile-bots.json [--top 40] [--frames 800] [--script FishLooks]
    python tools/profile_report.py tools/perf/profile-bots.json --callers BulkMoveTo       who calls it, and for how long

Durations are microseconds over the capture; --frames divides them into microseconds a frame.
"""
from __future__ import annotations

import json
import sys


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def analyse(profile: dict):
    nodes = profile["Nodes"]
    functions = profile["Functions"]
    self_by_function: dict[int, float] = {}
    total_by_function: dict[int, float] = {}
    by_category: dict[str, float] = {}

    def walk(node_id: int, function_id: int | None, stack: frozenset):
        node = nodes[node_id - 1]
        total = node.get("TotalDuration", 0)
        children = list(zip(node.get("FunctionIds", []), node.get("NodeIds", [])))
        inside = sum(nodes[c - 1].get("TotalDuration", 0) for _, c in children)
        if function_id is not None:
            self_by_function[function_id] = self_by_function.get(function_id, 0) + max(total - inside, 0)
            if function_id not in stack:  # not counted twice through recursion
                total_by_function[function_id] = total_by_function.get(function_id, 0) + total
                stack = stack | {function_id}
        for fid, cid in children:
            walk(cid, fid, stack)

    for category in profile.get("Categories", []):
        node = nodes[category["NodeId"] - 1]
        by_category[category["Name"]] = by_category.get(category["Name"], 0) + node.get("TotalDuration", 0)
        walk(category["NodeId"], None, frozenset())
    return functions, self_by_function, total_by_function, by_category


def callers(profile: dict, wanted: str) -> dict[str, float]:
    """Time spent in functions whose name contains `wanted`, by the function that called them."""
    nodes = profile["Nodes"]
    functions = profile["Functions"]
    out: dict[str, float] = {}

    def walk(node_id: int, parent: str):
        node = nodes[node_id - 1]
        for fid, cid in zip(node.get("FunctionIds", []), node.get("NodeIds", [])):
            script, name = label(functions[fid - 1])
            here = "%s %s" % (script, name)
            if wanted in name:
                out[parent] = out.get(parent, 0) + nodes[cid - 1].get("TotalDuration", 0)
            walk(cid, here)

    for category in profile.get("Categories", []):
        walk(category["NodeId"], category["Name"])
    return out


def label(fn: dict) -> tuple[str, str]:
    source = fn.get("Source") or "[engine]"
    script = source.split(".")[-1] if source != "[engine]" else source
    name = fn.get("Name") or "(anonymous)"
    line = fn.get("Line")
    return script, "%s%s" % (name, ":%d" % line if line else "")


def main(argv: list[str]):
    path = argv[0]
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else 40
    frames = int(argv[argv.index("--frames") + 1]) if "--frames" in argv else 0
    only = argv[argv.index("--script") + 1] if "--script" in argv else None
    profile = load(path)
    functions, self_time, total_time, by_category = analyse(profile)
    seconds = (profile.get("SessionEndTime", 0) - profile.get("SessionStartTime", 0)) / 1000
    scale = 1 / frames if frames else 1
    unit = "us a frame" if frames else "us"
    print("%s: %.1f s captured" % (path, seconds))
    if "--callers" in argv:
        wanted = argv[argv.index("--callers") + 1]
        print("\ncallers of %s (%s)" % (wanted, unit))
        for who, t in sorted(callers(profile, wanted).items(), key=lambda kv: -kv[1])[:top]:
            print("  %-60s %10.1f" % (who, t * scale))
        return

    print("\nby signal (%s)" % unit)
    for name, t in sorted(by_category.items(), key=lambda kv: -kv[1]):
        if t * scale >= 0.5:
            print("  %-34s %10.1f" % (name, t * scale))

    by_script: dict[str, float] = {}
    for fid, t in self_time.items():
        script, _ = label(functions[fid - 1])
        by_script[script] = by_script.get(script, 0) + t
    gc = profile.get("GCFuncId")
    print("\nby script, own time (%s)" % unit)
    grand = sum(by_script.values())
    for script, t in sorted(by_script.items(), key=lambda kv: -kv[1])[:top]:
        print("  %-34s %10.1f  %5.1f%%" % (script, t * scale, 100 * t / max(grand, 1)))
    print("  %-34s %10.1f" % ("all", grand * scale))
    if gc:
        print("  garbage collection: %.1f %s" % (self_time.get(gc, 0) * scale, unit))

    print("\nby function, own time (%s; with what it calls in brackets)" % unit)
    rows = sorted(self_time.items(), key=lambda kv: -kv[1])
    shown = 0
    for fid, t in rows:
        script, name = label(functions[fid - 1])
        if only and only not in script:
            continue
        print("  %-28s %-34s %10.1f  (%10.1f)" % (script[:28], name[:34], t * scale, total_time.get(fid, 0) * scale))
        shown += 1
        if shown >= top:
            break


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
