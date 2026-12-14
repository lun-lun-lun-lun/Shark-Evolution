"""Runs the tag benchmark in Studio through its MCP server (see README.md).

    python bench.py open     open TagBench.rbxl in Studio (if it isn't open) and wait for it
    python bench.py probe    edit-mode checks: the particle Lifetime limit, the quality settings
    python bench.py perf     play mode: a screenshot of each method, the frozen-particle follow check,
                             then every method at 100, 300 and 1,000 tags, two rounds
    python bench.py vis      edit mode: one screenshot per Editor Quality Level of every method at 25-800 studs
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import studio as S  # noqa: E402

SHOTS = os.path.join(HERE, "shots")
RESULTS = os.path.join(HERE, "results", "results.json")
PLACE = os.path.join(HERE, "TagBench.rbxl")
NAME = "TagBench"
SPECIES = open(os.path.join(HERE, "species.json"), encoding="utf-8").read()
METHODS = ["none", "bb_text", "bb_image", "screen", "particle", "particle_frozen", "quad_decal", "quad_plain"]
COUNTS = [100, 300, 1000]
os.makedirs(SHOTS, exist_ok=True)


def parse(text: str):
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < 0:
        return None
    try:
        return json.loads(text[a : b + 1])
    except json.JSONDecodeError:
        return None


def lua_str(s: str) -> str:
    return "[==[" + s + "]==]"


def studios() -> list[dict]:
    class Lister(S.Studio):
        def _pick(self, name):
            return ""

    s = Lister()
    try:
        return json.loads(s.text("list_roblox_studios"))["studios"]
    finally:
        s.close()


def cmd_open():
    if any((x.get("name") or "").lower().startswith(NAME.lower()) for x in studios()):
        print(NAME, "already open")
        return
    exe = max(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe")), key=os.path.getmtime)
    subprocess.Popen([exe, PLACE])
    deadline = time.time() + 240
    while time.time() < deadline:
        time.sleep(5)
        try:
            names = [x.get("name") for x in studios()]
        except Exception as e:  # Studio may not answer while it loads
            names = [repr(e)]
        print("studios:", names, flush=True)
        if any((n or "").lower().startswith(NAME.lower()) for n in names):
            return
    raise SystemExit(NAME + " didn't open")


PROBE = r"""
local HttpService = game:GetService("HttpService")
local out = {}
local e = Instance.new("ParticleEmitter")
e.Lifetime = NumberRange.new(100000)
out.lifetime_max = e.Lifetime.Max
e.Squash = NumberSequence.new(-1)
out.squash = e.Squash.Keypoints[1].Value
e:Destroy()
out.edit_ok, out.edit_q = pcall(function() return tostring(settings().Rendering.EditQualityLevel) end)
out.saved_ok, out.saved = pcall(function() return tostring(UserSettings():GetService("UserGameSettings").SavedQualityLevel) end)
return HttpService:JSONEncode(out)
"""


def cmd_probe():
    with S.Studio(NAME) as s:
        print(s.state())
        print(s.run(PROBE, "Edit"))


SEQ = [0]


def command(s: S.Studio, op: str, wait: float = 0.0, timeout: float = 60, **kw) -> dict:
    """Sends a command to the controller through the BenchCmd attribute and waits for its result. A
    measurement waits `wait` seconds before polling, so polling never lands inside the window."""
    SEQ[0] += 1
    seq = SEQ[0]
    payload = json.dumps(dict(seq=seq, op=op, **kw))
    s.run('game:GetService("Players").LocalPlayer:SetAttribute("BenchCmd", %s) return "ok"' % lua_str(payload), "Client")
    if wait:
        time.sleep(wait)
    deadline = time.time() + timeout
    while time.time() < deadline:
        text = s.run('return game:GetService("Players").LocalPlayer:GetAttribute("BenchResult") or "{}"', "Client")
        result = parse(text)
        if result and result.get("seq") == seq:
            return result
        time.sleep(0.5)
    raise TimeoutError(op)


def cmd_perf(args: list[str]):
    lifetime = float(args[0]) if args else 100000
    rounds = int(args[1]) if len(args) > 1 else 2
    with S.Studio(NAME) as s:
        print(s.state(), flush=True)
        print(s.play(True), flush=True)
        try:
            deadline = time.time() + 60
            while time.time() < deadline:
                text = s.run('return tostring(game:IsLoaded() and game:GetService("Players").LocalPlayer ~= nil)', "Client")
                if "true" in text:
                    break
                time.sleep(1)
            source = open(os.path.join(HERE, "controller.luau"), encoding="utf-8").read()
            source = source.replace("__SPECIES__", SPECIES).replace("__LIFETIME__", repr(lifetime))
            print(s.run(source, "Client"), flush=True)
            time.sleep(2)

            # What each method looks like: 120 tags between 20 and 110 studs.
            for method in METHODS[1:] + ["particle_rate"]:
                command(s, "show", method=method, n=120, near=20, far=110)
                time.sleep(2.5)
                s.shot(os.path.join(SHOTS, "show_%s.png" % method))
            # Does a frozen particle (TimeScale 0) still follow a moving part? Two shots 0.6 s apart.
            for method in ["particle_frozen", "particle"]:
                command(s, "show", method=method, n=6, near=45, far=55, radius=14, speed=3)
                time.sleep(2)
                s.shot(os.path.join(SHOTS, "follow_%s_a.png" % method))
                time.sleep(0.6)
                s.shot(os.path.join(SHOTS, "follow_%s_b.png" % method))

            results = []
            for r in range(rounds):
                order = METHODS if r % 2 == 0 else list(reversed(METHODS))
                for n in COUNTS:
                    for method in order:
                        res = command(s, "measure", wait=5.6, method=method, n=n, warm=1.5, seconds=4)
                        res["round"] = r
                        results.append(res)
                        print("%-16s n=%4d  fps=%6.1f  ft_p50=%6.2f  ft_p95=%6.2f  tag_p95=%6.3f" % (
                            method, n, res["fps"], res["ft_p50"], res["ft_p95"], res["tag_p95"]), flush=True)
                        with open(RESULTS, "w", encoding="utf-8") as f:
                            json.dump(results, f, indent=1)
            command(s, "clear")
        finally:
            print(s.play(False), flush=True)


VIS = open(os.path.join(HERE, "visibility.luau"), encoding="utf-8").read() if os.path.exists(os.path.join(HERE, "visibility.luau")) else ""
LEVELS = [1, 2, 4, 6, 8, 10, 13, 16, 21]


def cmd_vis(args: list[str]):
    lifetime = float(args[0]) if args else 100000
    with S.Studio(NAME) as s:
        print(s.state(), flush=True)
        original = s.run('return tostring(settings().Rendering.EditQualityLevel)', "Edit")
        print("EditQualityLevel was", original, flush=True)
        print(s.run(VIS.replace("__SPECIES__", SPECIES).replace("__LIFETIME__", repr(lifetime)), "Edit"), flush=True)
        try:
            for level in LEVELS:
                s.run('settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level%02d return "ok"' % level, "Edit")
                time.sleep(3)
                s.shot(os.path.join(SHOTS, "vis_L%02d.png" % level), [0, 500, 0], [0, 500, -100])
                print("captured level", level, flush=True)
        finally:
            name = original.strip().split(".")[-1] if "QualityLevel" in original else "Automatic"
            s.run('settings().Rendering.EditQualityLevel = Enum.QualityLevel.%s return "ok"' % name, "Edit")
            s.run('for _, x in {workspace:FindFirstChild("TagBenchVis"), game:GetService("StarterGui"):FindFirstChild("TagBenchVis")} do x:Destroy() end return "ok"', "Edit")
            print("restored EditQualityLevel to", name, flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    rest = sys.argv[2:]
    if what == "open":
        cmd_open()
    elif what == "probe":
        cmd_probe()
    elif what == "perf":
        cmd_perf(rest)
    elif what == "vis":
        cmd_vis(rest)
    else:
        print(__doc__)
