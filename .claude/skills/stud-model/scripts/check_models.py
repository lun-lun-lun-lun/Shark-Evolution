"""Check that approved models still build exactly as approved.

    python .claude/skills/stud-model/scripts/check_models.py
    python .claude/skills/stud-model/scripts/check_models.py --approve <name> --note "v7"

Plain Python, outside Blender. With no options it rebuilds every model that has
an approved.json (headless, --no-render, into a temporary folder) and compares
the build's fingerprint (mesh, weights, UVs, rig, colour map) with the approved
one. Run it after any change to studkit: a change that alters an approved model
needs the user's say-so first. Exits with status 1 if a model changed or failed.

--approve <name> rebuilds that model the same way and records its fingerprint in
art/models/<name>/approved.json. Run it when the user approves a version.
Set BLENDER to the Blender executable if it isn't at the default path.
"""
import argparse
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
MODELS = os.path.join(ROOT, "art", "models")
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")


def build(name):
    """Build a model without renders into a temporary folder; return its report."""
    recipe = os.path.join(MODELS, name, "recipe.py")
    out = tempfile.mkdtemp(prefix="studkit-check-")
    try:
        cmd = [BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "build.py"),
               "--", recipe, "--no-render", "--out", out]
        run = subprocess.run(env=dict(os.environ, STUDKIT_NO_PARTS="1"), args=cmd, capture_output=True, text=True)
        report_path = os.path.join(out, "report.json")
        if not os.path.exists(report_path):
            tail = "\n".join((run.stdout + run.stderr).strip().splitlines()[-15:])
            raise RuntimeError("build of %s wrote no report:\n%s" % (name, tail))
        with open(report_path) as fh:
            return json.load(fh)
    finally:
        shutil.rmtree(out, ignore_errors=True)


def approve(name, note):
    report = build(name)
    if report["failed"]:
        raise SystemExit("%s has failing checks, so it can't be approved: %s" % (name, report["failed"]))
    record = dict(model=name, approved=datetime.date.today().isoformat(), note=note,
                  fingerprint=report["stats"]["fingerprint"],
                  triangles=report["stats"]["triangles"], bones=report["stats"]["bones"])
    path = os.path.join(MODELS, name, "approved.json")
    with open(path, "w") as fh:
        json.dump(record, fh, indent=2)
        fh.write("\n")
    print("APPROVED %s (%s): %s" % (name, note or "no note", path))


def check():
    paths = sorted(glob.glob(os.path.join(MODELS, "*", "approved.json")))
    if not paths:
        print("No approved models yet.")
        return 0
    bad = 0
    for path in paths:
        with open(path) as fh:
            want = json.load(fh)
        name = want["model"]
        try:
            got = build(name)["stats"]["fingerprint"]
        except Exception as exc:  # report every model, then fail
            print("FAILED  %s: %s" % (name, exc))
            bad += 1
            continue
        changed = [k for k in sorted(want["fingerprint"]) if got.get(k) != want["fingerprint"][k]]
        if changed:
            print("CHANGED %s (approved %s, %s): %s" % (name, want["approved"], want.get("note", ""), ", ".join(changed)))
            bad += 1
        else:
            print("OK      %s (approved %s, %s)" % (name, want["approved"], want.get("note", "")))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--approve", metavar="NAME", help="record NAME's current build as approved")
    ap.add_argument("--note", default="", help="what was approved, e.g. a version and the user's words")
    args = ap.parse_args()
    if not os.path.exists(BLENDER):
        raise SystemExit("Blender not found at %s; set BLENDER." % BLENDER)
    if args.approve:
        approve(args.approve, args.note)
        return 0
    return check()


if __name__ == "__main__":
    sys.exit(main())
