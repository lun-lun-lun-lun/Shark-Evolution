"""Runs the entity benchmarks in real Roblox Studio, headless (see README.md).

    python run.py [native|interpreted|both]   (default both)

For each build, copies the game's src/shared and this folder's bench/ into a temporary folder (the interpreted
build with every `--!native` line removed, as iPhones run all client code), builds a place with Rojo, runs
runner.luau in Studio's RunScript task (edit mode, as the command bar runs code), and writes the [BENCH] lines to
results/<build>.json. It never touches an open Studio window, so it runs beside one.
"""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ROJO = os.environ.get("ROJO") or os.path.expanduser("~/.rokit/bin/rojo")
RESULTS = os.path.join(HERE, "results")
# Section order: the default, or BENCH_ORDER="interest,predators,..." to load modules in another order.
ORDER = os.environ.get("BENCH_ORDER", "")


def studio() -> str:
    versions = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe"))
    if not versions:
        sys.exit("Roblox Studio isn't installed")
    return max(versions, key=os.path.getmtime)


def copy_tree(src: str, dst: str, native: bool) -> None:
    for folder, _, files in os.walk(src):
        out = os.path.join(dst, os.path.relpath(folder, src))
        os.makedirs(out, exist_ok=True)
        for name in files:
            text = open(os.path.join(folder, name), encoding="utf-8").read()
            if not native:
                text = re.sub(r"^--!native[ \t]*\r?\n", "", text, flags=re.M)
            open(os.path.join(out, name), "w", encoding="utf-8", newline="\n").write(text)


def build(work: str, native: bool) -> str:
    copy_tree(os.path.join(ROOT, "src", "shared"), os.path.join(work, "shared"), native)
    copy_tree(os.path.join(HERE, "bench"), os.path.join(work, "bench"), native)
    # The game's own SchoolView, for the experiments' shipped client frame.
    os.makedirs(os.path.join(work, "bench", "Client"), exist_ok=True)
    text = open(os.path.join(ROOT, "src", "client", "Fish", "SchoolView.luau"), encoding="utf-8").read()
    if not native:
        text = re.sub(r"^--!native[ \t]*\r?\n", "", text, flags=re.M)
    open(os.path.join(work, "bench", "Client", "SchoolView.luau"), "w", encoding="utf-8", newline="\n").write(text)
    project = {
        "name": "EntityBench",
        "tree": {
            "$className": "DataModel",
            "ReplicatedStorage": {"Shared": {"$path": "shared"}},
            "ServerStorage": {
                "EntityBench": {"$path": "bench"},
                "BenchOrder": {"$className": "StringValue", "$properties": {"Value": ORDER}},
            },
            "Workspace": {"$properties": {"StreamingEnabled": False}},
        },
    }
    with open(os.path.join(work, "default.project.json"), "w", encoding="utf-8") as f:
        json.dump(project, f)
    place = os.path.join(work, "EntityBench.rbxl")
    subprocess.run([ROJO, "build", os.path.join(work, "default.project.json"), "-o", place], check=True,
                   capture_output=True)
    return place


def run(build_name: str) -> None:
    work = tempfile.mkdtemp(prefix="entity-bench-%s-" % build_name)
    place = build(work, build_name == "native")
    log = os.path.join(work, "out.log")
    started = time.time()
    try:
        subprocess.run([studio(), "--task", "RunScript", "--localPlaceFile", place, "--runScriptFile",
                        os.path.join(HERE, "runner.luau"), "--outputFile", log, "--quitAfterExecution"], timeout=1500)
    except subprocess.TimeoutExpired:
        print("%s: Studio didn't finish in 25 minutes" % build_name)
    text = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else ""
    rows = []
    for line in text.splitlines():
        # The log echoes the runner's source too: keep printed lines only.
        if '"[BENCH' in line:
            continue
        m = re.search(r"\[BENCH\] (\{.*\})\s*$", line)
        if m:
            rows.append(json.loads(m.group(1)))
        elif any(tag in line for tag in ("[BENCH-ERROR]", "[BENCH-SECTION]", "[BENCH-DONE]", "[BENCH-ORDER]")):
            print(build_name, line.strip())
    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "%s%s.json" % (build_name, os.environ.get("BENCH_TAG", "")))
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"build": build_name, "date": time.strftime("%Y-%m-%d %H:%M"), "seconds": round(time.time() - started),
                   "rows": rows}, f, indent=1)
    print("%s: %d results in %.0f s -> %s" % (build_name, len(rows), time.time() - started, out))
    if not rows:
        print("(no results: see %s)" % log)
    else:
        shutil.rmtree(work, ignore_errors=True)


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for name in (["native", "interpreted"] if which == "both" else [which]):
        run(name)


main()
