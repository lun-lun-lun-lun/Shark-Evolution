"""Prints the entity benchmark results as Markdown tables (see README.md).

    python analyze.py
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")


def load(name: str) -> list[dict]:
    path = os.path.join(RESULTS, name + ".json")
    return json.load(open(path, encoding="utf-8"))["rows"] if os.path.exists(path) else []


def key(r: dict) -> tuple:
    return tuple(r.get(k) for k in ("group", "name", "leg", "shark", "variant", "withBulkMoveTo", "layout", "fish",
                                    "parts", "class", "predators", "entities", "way", "calm", "round"))


def main() -> None:
    native, interp = load("native"), load("interpreted")
    n = {key(r): r for r in native}

    print("## Client frame (µs per frame, mean / p95)\n")
    print("| Swim | Shark | Way | Luau, native | Luau, interpreted | + BulkMoveTo, native | + BulkMoveTo, interpreted | Fish moved | Schools evaluated |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in interp:
        if r["group"] != "client" or r["name"] != "frame" or r["withBulkMoveTo"]:
            continue
        a = n.get(key(r))
        rb = dict(r, withBulkMoveTo=True)
        ib = next((x for x in interp if key(x) == key(rb)), None)
        nb = n.get(key(rb))
        print("| %s | %s | %s | %.0f / %.0f | %.0f / %.0f | %.0f / %.0f | %.0f / %.0f | %.0f | %.1f |" % (
            r["leg"], r["shark"].split(" (")[0], r["variant"], a["mean"], a["p95"], r["mean"], r["p95"],
            nb["mean"], nb["p95"], ib["mean"], ib["p95"], r["fishMovedPerFrame"], r["evaluationsPerFrame"]))

    print("\n## Tier-B step (µs per step, p50, the faster of two rounds; µs per fish)\n")
    print("| Fish | Schools | Layout | Native | Interpreted | µs per fish, native / interpreted | Neighbours | Rounds agree (native) |")
    print("|---|---|---|---|---|---|---|---|")

    def best(rows, **want):
        found = [r for r in rows if r["group"] == "tierb" and all(r.get(k) == v for k, v in want.items())]
        return (min(found, key=lambda r: r["p50"]) if found else None), found

    for calm in (False, True):
        for fish in (300, 1000, 2000, 4000):
            for layout in ("soa", "vec", "aos", "buf"):
                a, both = best(native, fish=fish, layout=layout, calm=calm)
                b, _ = best(interp, fish=fish, layout=layout, calm=calm)
                if not a or not b:
                    continue
                spread = max(r["p50"] for r in both) / min(r["p50"] for r in both)
                nb = next((r.get("meanNeighbours") for r in both if r.get("meanNeighbours") is not None), None)
                print("| %d | %s | %s | %.0f | %.0f | %.2f / %.2f | %s | within %.0f%% |" % (
                    fish, "tight, still (worst case)" if calm else "fleeing 20 sharks", layout, a["p50"], b["p50"],
                    a["p50"] / fish, b["p50"] / fish, "%.1f" % nb if nb is not None else "", (spread - 1) * 100))

    print("\n## Predators (µs per step at 15 Hz, p50 / p95)\n")
    print("| Predators | Way | Native | Interpreted | µs per predator, native (mean) |")
    print("|---|---|---|---|---|")
    for r in interp:
        if r["group"] == "predators":
            a = n.get(key(r))
            print("| %d | %s | %.0f / %.0f | %.0f / %.0f | %.2f |" % (
                r["predators"], r["variant"], a["p50"], a["p95"], r["p50"], r["p95"], a["usPerPredator"]))

    print("\n## Interest (µs per tick for 20 players, p50 / p95)\n")
    print("| Entities | Way | Native | Interpreted | Records a player a tick | Deferred | B/s a player at 10 Hz |")
    print("|---|---|---|---|---|---|---|")
    for r in interp:
        if r["group"] == "interest":
            a = n.get(key(r))
            print("| %d | %s | %.0f / %.0f | %.0f / %.0f | %.0f | %.0f | %.0f |" % (
                r["entities"], r["way"], a["p50"], a["p95"], r["p50"], r["p95"], a["recordsPerPlayerPerTick"],
                a["deferredPerPlayerPerTick"], a["bytesPerPlayerPerSecondAt10Hz"]))

    print("\n## Engine moves (ns per part, p50 frame)\n")
    print("| Parts | Class | BulkMoveTo FireCFrameChanged | BulkMoveTo FireAllEvents | CFrame each | Building the CFrames |")
    print("|---|---|---|---|---|---|")
    for count in (450, 1000, 2000, 4000):
        for cls in ("Part", "MeshPart"):
            row = {r["name"]: r for r in native if r["group"] == "engine" and r.get("parts") == count
                   and (r.get("class") == cls or (r.get("class") is None and cls == "Part"))}
            if not row:
                continue
            b = row.get("build CFrames (fromMatrix + Vector3 math)")
            print("| %d | %s | %.0f | %.0f | %.0f | %s |" % (
                count, cls, row["move BulkMoveTo:FireCFrameChanged"]["nsPerPart"],
                row["move BulkMoveTo:FireAllEvents"]["nsPerPart"], row["move CFrame each"]["nsPerPart"],
                "%.0f" % b["nsPerPart"] if b and cls == "Part" else ""))

    print("\n## Single calls (ns)\n")
    print("| Call | Native | Interpreted |")
    print("|---|---|---|")
    for r in interp:
        if "nsPerCall" in r:
            a = n.get(key(r))
            print("| %s | %.0f | %.0f |" % (r["name"], a["nsPerCall"] if a else -1, r["nsPerCall"]))
    for r in native:
        if r["name"] in ("height field error vs rays", "claim check: one fish matches evaluate", "layout"):
            print("\n%s: %s" % (r["name"], {k: v for k, v in r.items() if k not in ("group", "name")}))

    render = os.path.join(RESULTS, "render.json")
    if os.path.exists(render):
        data = json.load(open(render, encoding="utf-8"))
        print("\n## Render, play mode (ms)\n")
        print("meshes loaded: %s %s\n" % (data.get("loaded"), data.get("loadErrors") or ""))
        print("| Variant | Fish | Frame p50 / p95 / p99 | Script p50 / p95 | Render CPU / GPU p50 | Draw calls | Triangles | Instances MB |")
        print("|---|---|---|---|---|---|---|---|")
        for v in data["variants"]:
            def f(x, fmt="%.2f"):
                return fmt % x if isinstance(x, (int, float)) else "–"
            print("| %s | %d | %s / %s / %s | %s / %s | %s / %s | %s | %s | %s |" % (
                v["name"], v["fish"], f(v.get("frameP50")), f(v.get("frameP95")), f(v.get("frameP99")),
                f(v.get("scriptP50")), f(v.get("scriptP95")), f(v.get("renderCpuP50")), f(v.get("renderGpuP50")),
                f(v.get("drawCalls"), "%.0f"), f(v.get("triangles"), "%.0f"), f(v.get("memoryInstancesMb"), "%.1f")))
        if data.get("error"):
            print("\nerror:", data["error"])


def experiments() -> None:
    """The further candidates (bench/Experiments.luau, render/experiments.luau), native and interpreted side by side."""
    def rows(build):
        path = os.path.join(RESULTS, build + "-experiments.json")
        return json.load(open(path, encoding="utf-8"))["rows"] if os.path.exists(path) else []
    native, interp = rows("native"), rows("interpreted")
    labels = {"client frame": ("leg", "variant"), "update schedule": ("schedule",), "grid cell": ("cell",),
              "fish CFrame": ("way",), "CFrame on the heap": (), "Vector3 on the heap": (),
              "BulkMoveTo batching": ("parts", "way"), "hide a pooled part": ("way",),
              "bones instead of parts": ("way",), "tier-B variant": ("fish", "variant"), "packets": ("entities", "way"),
              "predator turn": ("way",), "sorting near schools": ("schools",)}
    skip = {"group", "name", "n", "max"}
    for name, keys in labels.items():
        print("\n## %s\n" % name)
        for r in native:
            if r["name"] != name:
                continue
            twin = next((x for x in interp if x["name"] == name and all(x.get(k) == r.get(k) for k in keys)), {})
            label = ", ".join(str(r.get(k)) for k in keys) or name
            values = []
            for k, v in r.items():
                if k in skip or k in keys or not isinstance(v, (int, float)):
                    continue
                w = twin.get(k)
                values.append("%s %s / %s" % (k, "%.3g" % v, "%.3g" % w if isinstance(w, (int, float)) else "-"))
            print("- %s: %s (native / interpreted)" % (label, "; ".join(values)))
    path = os.path.join(RESULTS, "render-experiments.json")
    if os.path.exists(path):
        print("\n## Play mode\n")
        for v in json.load(open(path, encoding="utf-8"))["variants"]:
            print("- %s, %s, %d fish: frame p50 %.2f, p95 %.2f, p99 %.2f ms; script p50 %.2f ms" % (
                v["group"], v["name"], v["fish"], v["frameP50"], v["frameP95"], v["frameP99"], v["scriptP50"]))


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    if len(sys.argv) > 1 and sys.argv[1] == "experiments":
        experiments()
    else:
        main()
