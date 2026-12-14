"""Builds the sections and skeleton of many models at once, a few Blender runs at a time (build_parts.py).

    python .claude/skills/stud-model/scripts/build_all_parts.py [names...] [--no-render] [--jobs 4] [--out DIR]

With no names it builds every model whose recipe has INSIDES. A name may be written name=kind to try a kind of insides
on a recipe without any. Prints each model's one-line report, and which failed.
"""
import argparse
import concurrent.futures as cf
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")


def has_insides(name):
    path = os.path.join(ROOT, "art", "models", name, "recipe.py")
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as f:
        return re.search(r"^INSIDES\s*=", f.read(), re.M) is not None


def build(job):
    name, kind, render, out = job
    recipe = os.path.join(ROOT, "art", "models", name, "recipe.py")
    args = [BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "build_parts.py"), "--", recipe]
    if not render:
        args.append("--no-render")
    if kind:
        args += ["--kind", kind]
    if out:
        args += ["--out", os.path.join(out, name)]
    done = subprocess.run(args, capture_output=True, text=True, errors="replace")
    report = [line for line in done.stdout.splitlines() if line.startswith("STUDKIT_PARTS")]
    if done.returncode != 0 or not report:
        tail = "\n".join((done.stdout + done.stderr).splitlines()[-12:])
        return name, False, tail
    return name, True, report[-1][len("STUDKIT_PARTS "):]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.names:
        pairs = [(n.split("=") + [None])[:2] for n in a.names]
    else:
        pairs = [(n, None) for n in sorted(os.listdir(os.path.join(ROOT, "art", "models"))) if has_insides(n)]
    jobs = [(n, k, not a.no_render, a.out) for n, k in pairs]
    failed = []
    with cf.ThreadPoolExecutor(a.jobs) as pool:
        for name, ok, text in pool.map(build, jobs):
            print(("%-22s " % name) + (text if ok else "FAILED\n" + text), flush=True)
            if not ok:
                failed.append(name)
    print("%d built, %d failed%s" % (len(jobs) - len(failed), len(failed), ": " + ", ".join(failed) if failed else ""))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
