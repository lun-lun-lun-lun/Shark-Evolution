"""Run tests/studio/*.luau in real Roblox Studio, headless, against a place built from this folder.

    python prototypes/shark-swim/tools/studio_check.py [tests/studio/SharkRigCheck.luau ...]

Builds the place with Rojo, then runs each script in Studio's RunScript task (edit mode, as the command bar runs
code), the way SMASH runs its specs, and prints the [CHECK] lines. Exits 1 if any check fails. Needs Studio installed
and Rojo on the PATH (or ROJO set).
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE_DIR = os.path.dirname(HERE)
ROJO = os.environ.get("ROJO", "rojo")


def studio():
    versions = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe"))
    if not versions:
        sys.exit("Roblox Studio isn't installed")
    return max(versions, key=os.path.getmtime)


def main():
    scripts = [os.path.abspath(s) for s in sys.argv[1:]] or sorted(glob.glob(os.path.join(PLACE_DIR, "tests", "studio", "*.luau")))
    work = tempfile.mkdtemp(prefix="shark-swim-check-")
    place = os.path.join(work, "SharkSwimCheck.rbxl")
    subprocess.run([ROJO, "build", os.path.join(PLACE_DIR, "default.project.json"), "-o", place], check=True,
                   capture_output=True)
    failed = 0
    for script in scripts:
        out = os.path.join(work, os.path.basename(script) + ".log")
        try:
            subprocess.run([studio(), "--task", "RunScript", "--localPlaceFile", place, "--runScriptFile", script,
                            "--outputFile", out, "--quitAfterExecution"], timeout=240)
        except subprocess.TimeoutExpired:
            print("%s: Studio didn't finish in 4 minutes" % os.path.basename(script))
            failed += 1
            continue
        log = open(out, encoding="utf-8", errors="replace").read() if os.path.exists(out) else ""
        # The log echoes the script's source too: keep printed lines, not the string literals that print them.
        lines = [l for l in log.splitlines()
                 if re.search(r"\[CHECK\] (ok|FAIL)|\[RUNNER\] TOTAL|Error:|error:", l) and '"[' not in l]
        print("%s\n%s" % (os.path.basename(script), "\n".join(lines) or "(no output: see %s)" % out))
        if "[RUNNER] TOTAL FAILURES: 0" not in log:
            failed += 1
    sys.exit(1 if failed else 0)


main()
