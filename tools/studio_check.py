"""Run tests/studio/*.luau against the game's modules: in the ree emulator, or in real Roblox Studio, headless.

    python tools/studio_check.py [tests/studio/SharkLooksCheck.luau ...]             in ree: about 2 s, no Studio
    python tools/studio_check.py --studio [tests/studio/SharkLooksCheck.luau ...]    in Studio's RunScript task

Each script runs in edit mode, as the command bar runs code, and prints [CHECK] lines and a [RUNNER] TOTAL FAILURES
line, which this prints. Exits 1 if any check fails or a script errors.

In ree the script is the body of a harness, with src/shared and src/client mounted where the place has them. It
needs our build of ree (tools/ree_path.py). With --studio the place is built with Rojo into a temporary folder and
each script runs in Studio's RunScript task; it never touches an open Studio window, so it runs beside one. That
needs Studio installed and Rojo from Rokit (or ROJO set). Run both after changing how the looks work: ree is the
quick answer, Studio the real one.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

import ree_path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROJO = os.environ.get("ROJO") or os.path.expanduser("~/.rokit/bin/rojo")
WANTED = re.compile(r"\[CHECK\] (ok|FAIL)|\[RUNNER\] TOTAL")


def studio():
    versions = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe"))
    if not versions:
        sys.exit("Roblox Studio isn't installed")
    return max(versions, key=os.path.getmtime)


def in_studio(scripts, work):
    place = os.path.join(work, "SharkEvolutionCheck.rbxl")
    subprocess.run([ROJO, "build", os.path.join(ROOT, "default.project.json"), "-o", place], check=True, capture_output=True)
    failed = 0
    for script in scripts:
        out = os.path.join(work, os.path.basename(script) + ".log")
        try:
            subprocess.run([studio(), "--task", "RunScript", "--localPlaceFile", place, "--runScriptFile", script,
                            "--outputFile", out, "--quitAfterExecution"], timeout=300)
        except subprocess.TimeoutExpired:
            print("%s: Studio didn't finish in 5 minutes" % os.path.basename(script))
            failed += 1
            continue
        log = open(out, encoding="utf-8", errors="replace").read() if os.path.exists(out) else ""
        # The log echoes the script's source too: keep printed lines, not the string literals that print them.
        lines = [l for l in log.splitlines() if (WANTED.search(l) or re.search(r"Error:|error:", l)) and '"[' not in l]
        # A script that raised ends on its message and a stack, with no TOTAL line.
        if "[RUNNER] TOTAL" not in log and "Stack Begin" in log:
            lines.append(log[:log.rfind("Stack Begin")].strip().splitlines()[-1])
        print("%s (Studio)\n%s" % (os.path.basename(script), "\n".join(lines) or "(no output: see %s)" % out))
        if "[RUNNER] TOTAL FAILURES: 0" not in log:
            failed += 1
    return failed


def in_ree(scripts, work):
    ree = ree_path.find(ours=True)
    failed = 0
    for script in scripts:
        harness = os.path.join(work, os.path.basename(script))
        with open(script, encoding="utf-8") as f, open(harness, "w", encoding="utf-8") as out:
            out.write("return function(Context)\n" + f.read() + "\nend\n")
        result = subprocess.run(
            [ree, "run", "--harness", harness, "--mode", "edit", "--seconds", "120",
             "--mount", "ReplicatedStorage/Shared=" + os.path.join(ROOT, "src", "shared"),
             "--mount", "StarterPlayer/StarterPlayerScripts/Client=" + os.path.join(ROOT, "src", "client")],
            capture_output=True, text=True, encoding="utf-8", env={**os.environ, "REE_RANDOM_SEED": "1"},
        )
        try:
            output = json.loads(result.stdout).get("output", [])
        except ValueError:
            print("%s (ree): exited %d with no summary\n%s" % (os.path.basename(script), result.returncode, result.stderr[-1500:]))
            failed += 1
            continue
        lines = [l["message"] for l in output if WANTED.search(l["message"]) or l["kind"] == "error"]
        print("%s (ree)\n%s" % (os.path.basename(script), "\n".join(lines) or "(no output)"))
        if not any("[RUNNER] TOTAL FAILURES: 0" in l["message"] for l in output) or any(l["kind"] == "error" for l in output):
            failed += 1
    return failed


def main():
    args = sys.argv[1:]
    real = "--studio" in args
    scripts = [os.path.abspath(s) for s in args if s != "--studio"] or sorted(glob.glob(os.path.join(ROOT, "tests", "studio", "*.luau")))
    work = tempfile.mkdtemp(prefix="shark-evolution-check-")
    sys.exit(1 if (in_studio if real else in_ree)(scripts, work) else 0)


main()
