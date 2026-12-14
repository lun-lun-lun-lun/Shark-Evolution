"""Run the server's eating, growth, bites and hunters with no Studio, in the ree engine emulator.

    python tools/ree_check.py [-v] [--src DIR]
    python tools/ree_check.py --network [--src DIR]

Runs tests/ree/ServerEat.luau twice on the game's own modules: as a server in Studio (RunService:IsStudio() true), then
as a live server, where the Studio-only branches are off. ree runs on a virtual clock, so minutes of hunger and
respawns take under a second. Exits 1 if a check fails or a script errors.

--network instead runs tests/ree/EatNetwork.luau, about 2 minutes: how many of an honest player's claims the server
rejects on each simulated connection. It measures and prints a table; it has no pass mark.

ree isn't part of this repository: Rokit installs the release, and our build sits beside the repository
(tools/ree_path.py, wiki/systems/offline-tools.md). Either runs this; SE_REE names another ree.exe. --src points at
another copy of src/, for trying the test against changed code.
"""
import json
import os
import subprocess
import sys

import ree_path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REE = ree_path.find()
HARNESS = os.path.join(ROOT, "tests", "ree", "ServerEat.luau")
SECONDS = 900  # the longest it may run, in virtual seconds; the harness ends it when it's done


def run(studio, src, verbose):
    command = [
        REE, "run", "--harness", HARNESS, "--run-context", "server", "--seconds", str(SECONDS),
        "--studio", "true" if studio else "false",
        "--mount", "ReplicatedStorage/Shared=" + os.path.join(src, "shared"),
        "--mount", "ServerScriptService/Server=" + os.path.join(src, "server"),
    ]
    # One seed, so a failure comes back the same way.
    result = subprocess.run(
        command, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "REE_RANDOM_SEED": "1"}
    )
    name = "Studio server" if studio else "live server"
    try:
        summary = json.loads(result.stdout)
    except ValueError:
        print(f"{name}: ree exited {result.returncode} with no summary\n{result.stderr[-2000:]}")
        return False

    output = summary.get("output", [])
    failures = [line["message"] for line in output if line["message"].startswith("FAIL|")]
    errors = [line["message"] for line in output if line["kind"] == "error"]
    passes = sum(line["message"].startswith("PASS|") for line in output)
    finished = summary.get("done") is True
    if verbose:
        for line in output:
            if line["message"].startswith(("PASS|", "INFO|")):
                print(f"  {line['time']:7.1f} s  {line['message']}")
    for message in failures:
        print("  FAIL " + message[len("FAIL|"):])
    for message in errors:
        print("  ERROR " + message)
    if not finished:
        print(f"  the harness didn't finish in {SECONDS} virtual seconds (status {summary.get('status')})")
    print(f"{name}: {passes} passed, {len(failures)} failed, {len(errors)} script errors; {result.stderr.strip()}")
    return finished and not failures and not errors


def network(src):
    result = subprocess.run(
        [
            REE, "run", "--harness", os.path.join(ROOT, "tests", "ree", "EatNetwork.luau"), "--run-context", "server",
            "--seconds", "90000", "--studio", "false", "--max-wall-seconds", "550",
            "--mount", "ReplicatedStorage/Shared=" + os.path.join(src, "shared"),
            "--mount", "ServerScriptService/Server=" + os.path.join(src, "server"),
        ],
        capture_output=True, text=True, encoding="utf-8", env={**os.environ, "REE_RANDOM_SEED": "1"},
    )
    try:
        summary = json.loads(result.stdout)
    except ValueError:
        sys.exit(f"ree exited {result.returncode} with no summary\n{result.stderr[-2000:]}")
    rows, nets, scenarios, fights = {}, [], [], []
    for line in summary.get("output", []):
        message = line["message"]
        if line["kind"] == "error":
            print("ERROR " + message)
        elif message.startswith(("NOTE|", "VIOLATIONS|")):
            print(message)
        elif message.startswith("ROW|"):
            _, net, scenario, claims, _passed, rejected, silent, _delay = message.split("|")
            rows[net, scenario] = (int(claims), int(rejected) + int(silent))
            nets += [net] if net not in nets else []
            scenarios += [scenario] if scenario not in scenarios else []
        elif message.startswith("CHAIN|"):
            fights.append(message.split("|")[1:])
    print("% of honest claims rejected (of how many), one shark at its base unless it says grown")
    print(" " * 28 + "".join(f"{s[:17]:>19}" for s in scenarios))
    for net in nets:
        cells = ""
        for scenario in scenarios:
            claims, lost = rows.get((net, scenario), (0, 0))
            cells += f"{f'{100 * lost / max(claims, 1):.1f}% ({claims})':>19}"
        print(f"{net:28}{cells}")
    print("whole fights, every bite: claims, rejected, chunks torn off; hits the prey fought back with, fights it won")
    for net, _chains, _done, claims, rejected, tears, _took, *rest in fights:
        hits, kills = (rest + ["0", "0"])[:2]
        print(f"{net:28}{claims:>6}{rejected:>6} ({100 * int(rejected) / max(int(claims), 1):.1f}%){tears:>6}{hits:>6}{kills:>6}")


def main():
    args = sys.argv[1:]
    verbose = "-v" in args
    src = args[args.index("--src") + 1] if "--src" in args else os.path.join(ROOT, "src")
    if "--network" in args:
        network(src)
        return
    ok = [run(True, src, verbose), run(False, src, verbose)]
    sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    main()
