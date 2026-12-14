"""Times Roblox's own spatial queries against our own collision tests limited to spheres, boxes and slopes.

    python prototypes/collision-bench/tools/run.py            build a place, run it in Studio (headless), print the table
    python prototypes/collision-bench/tools/run.py --json F   and write the rows to F
    python prototypes/collision-bench/tools/run.py --keep     keep the built place and Studio's log (prints where)

It builds a throwaway place with Rojo: the saved test tank's map (.cache/place/Test1/Workspace.Map.rbxm, from
tools/place_split.luau) and src/Collide.luau twice, once as it is and once with `--!native` on top. Then Studio's
RunScript task runs run/Run.luau in it, beside any open Studio window, and this reads the [BENCH] lines out of its
log. Nothing touches an open place, and nothing is uploaded.

The numbers are this PC's, in Studio's edit-mode DataModel. They say how our Luau compares with the engine's own
queries here, interpreted and compiled. They aren't a phone's, and a query's cost isn't the physics step's.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(BENCH))
ROJO = os.environ.get("ROJO") or os.path.expanduser("~/.rokit/bin/rojo")
MAP = os.path.join(ROOT, ".cache", "place", os.environ.get("SE_OFFLINE_PLACE", "Test1"), "Workspace.Map.rbxm")
TAG = "[BENCH] "


def studio() -> str:
    versions = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe"))
    if not versions:
        sys.exit("Roblox Studio isn't installed")
    return max(versions, key=os.path.getmtime)


def build(work: str) -> str:
    source = open(os.path.join(BENCH, "src", "Collide.luau"), encoding="utf-8").read()
    os.makedirs(os.path.join(work, "native"), exist_ok=True)
    with open(os.path.join(work, "native", "Collide.luau"), "w", encoding="utf-8", newline="\n") as f:
        f.write("--!native\n" + source)
    tree: dict = {
        "$className": "DataModel",
        "ReplicatedStorage": {
            "CollisionBench": {
                "$className": "Folder",
                "Bench": {"$path": os.path.join(BENCH, "src", "Bench.luau")},
                "Native": {"$className": "Folder", "Collide": {"$path": os.path.join(work, "native", "Collide.luau")}},
                "Plain": {"$className": "Folder", "Collide": {"$path": os.path.join(BENCH, "src", "Collide.luau")}},
            },
        },
    }
    if os.path.isfile(MAP):
        tree["Workspace"] = {"Map": {"$path": MAP}}
    else:
        print("no saved map at %s: the map's rows are skipped (tools/place_split.luau writes it)" % MAP)
    project = os.path.join(work, "bench.project.json")
    with open(project, "w", encoding="utf-8") as f:
        json.dump({"name": "CollisionBench", "tree": tree}, f)
    place = os.path.join(work, "CollisionBench.rbxl")
    done = subprocess.run([ROJO, "build", project, "-o", place], capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit("rojo build failed: " + done.stderr.strip()[-600:])
    return place


def run(place: str, work: str) -> tuple[list[dict], str]:
    log = os.path.join(work, "bench.log")
    try:
        subprocess.run([studio(), "--task", "RunScript", "--localPlaceFile", place, "--runScriptFile",
                        os.path.join(BENCH, "run", "Run.luau"), "--outputFile", log, "--quitAfterExecution"], timeout=900)
    except subprocess.TimeoutExpired:
        print("Studio didn't finish in 15 minutes")
    text = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else ""
    rows = []
    for line in text.splitlines():
        at = line.find(TAG + "{")
        if at >= 0:
            try:
                rows.append(json.loads(line[at + len(TAG):]))
            except ValueError:
                pass
    return rows, text


def number(v) -> str:
    if not isinstance(v, (int, float)):
        return "-"
    return "%.0f" % v if v >= 100 else "%.1f" % v if v >= 10 else "%.2f" % v


def show(rows: list[dict]):
    print("%-58s %-11s %9s %9s %9s  %s" % ("job", "unit", "Roblox", "compiled", "interp.", "against Roblox"))
    for r in rows:
        if "roblox" not in r and "native" not in r:
            continue
        extra = []
        if isinstance(r.get("roblox"), (int, float)) and isinstance(r.get("native"), (int, float)) and r["native"] > 0:
            extra.append("compiled %.1fx, interpreted %.1fx as fast" % (r["roblox"] / r["native"], r["roblox"] / r["plain"]))
        if "agree" in r:
            extra.append("same answer %.1f%%" % (100 * r["agree"]))
        if "robloxHits" in r:
            extra.append("hits %s and %s" % (r["robloxHits"], r["ourHits"]))
        if "robloxBounds" in r:
            extra.append("by bounds %s" % number(r["robloxBounds"]))
        print("%-58s %-11s %9s %9s %9s  %s" % (r["job"][:58], r.get("unit", ""), number(r.get("roblox")),
                                                number(r.get("native")), number(r.get("plain")), "; ".join(extra)))


def main(argv: list[str]):
    keep = "--keep" in argv
    work = tempfile.mkdtemp(prefix="shark-evolution-collide-")
    place = build(work)
    rows, text = run(place, work)
    if not any(r.get("job") == "done" for r in rows):
        tail = "\n".join(l for l in text.splitlines()[-25:] if "Bench" in l or "rror" in l or "Stack" in l)
        print("the benchmark didn't finish. Studio's log: %s\n%s" % (os.path.join(work, "bench.log"), tail))
    show(rows)
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1)
        print("wrote", out)
    if keep:
        print("kept", work)
    else:
        shutil.rmtree(work, ignore_errors=True)
    sys.exit(0 if any(r.get("job") == "done" for r in rows) else 1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
