"""Runs a Studio playtest with no Studio: the whole game, server and client, in the ree engine emulator.

    python tools/offline.py all                                  every playtest in SUITE, three at a time
    python tools/offline.py eat_playtest.py [its arguments]      one of them (not the HUD's: tools/hud_check.py)
    python tools/offline.py playtest.py --device phone           as a touch device at a phone's prices
    python tools/offline.py perf_playtest.py run --fps 30        at 30 frames a second (ree's own clock, not a wait)
    python tools/offline.py land_playtest.py --map               on the saved place's map, not the stand-in world
    python tools/offline.py eat_playtest.py --profile DIR        with ree's profile of it in DIR (ree profile report DIR)
    python tools/offline.py playtest.py --record DIR             recorded in DIR, for ror to draw (tools/ror_shots.py)
    python tools/offline.py playtest.py --shots                  its screenshots too, drawn by ror when play stops
    python tools/offline.py eat_playtest.py --bare               with no mesh templates from the saved place
    python tools/offline.py rider_playtest.py --avatar dummy     riders as Roblox's default avatar (mine, dummy, block)
    SE_OFFLINE=1 python tools/eat_playtest.py                     the same thing

The playtests talk to Studio through tools/studio.py's Studio: run this Luau on the client or the server, start and
stop play, read the output, take a screenshot, and time.sleep between. With SE_OFFLINE set, Studio is the Offline class
here instead. It starts tests/ree/Session.luau in ree, which boots the game's own entry points on both sides in one
DataModel, and answers the same calls. time.sleep and time.time become the game's virtual clock, so a wait costs only
what the frames cost to run, and nothing moves while the test thinks: a run comes out the same every time.

What it can't do, and a playtest that needs it says so in its own FAIL lines:
- Screenshots, unless asked: with --shots the session is recorded and ror draws each shot() afterwards, through
  the camera the game had at that moment. It's ror's picture of the scene, not Studio's, and it has no HUD: ree
  lays nothing out, so the session's own HUD is left out of the recording. A playtest's phone_shot() gets the
  game's HUD for a phone laid over it, drawn by rur (tools/hud_overlay.py), with stand-in numbers in it.
- Physics. ree simulates no collisions, so nothing stops a shark at the seabed or a wall; the session's stand-in
  only moves a shark by its movers (tests/ree/Session/Game.luau).
- The place, beyond what was saved from it. With a copy of the place split into model files
  (tools/place_split.luau, .cache/place/Test1/), its imported mesh templates are mounted, so sharks and fish are their
  real rigs with their bones; --map plays on its map as the place has it, the map's own two scripts started too, so
  the sea is there (--no-water leaves its client out); --bare mounts nothing, as in a bare SharkEvolution.rbxl.
  Nothing draws while it plays: pictures come afterwards, from a recording (--shots).
- Roblox's web. Nothing can build an avatar from a description offline. A rider is a copy of an avatar kept on this
  PC by tools/avatar_pull.py: the developer's own, built by Studio (mine), else Roblox's default one (dummy), else
  ree's rig of plain blocks (block). --avatar picks one. Every player rides as the same avatar.
- Two VMs. Both sides share one, so a module both require is one module, and a remote's arguments are copied as a
  BindableEvent copies them. Blink's packets and NetGuard still run for real.

It needs our build of ree (--run-context both and the session's ReadLine are our additions): see
wiki/systems/offline-tools.md. SE_REE names another ree.exe.
"""
from __future__ import annotations

import json
import os
import runpy
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ree_path  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARNESS = os.path.join(ROOT, "tests", "ree", "Session.luau")
REPLY = "\x01REPLY "
# What one run() costs in virtual seconds. In Studio a call takes a few frames of real time, and the playtests' polling
# loops count on time passing between reads.
CALL_SECONDS = float(os.environ.get("SE_OFFLINE_CALL_SECONDS", "0.05"))
# The longest a session may play, in virtual seconds (ree sets aside room for every frame it may run).
SESSION_SECONDS = 36000
# Real seconds to wait for one answer before giving the run up for stuck.
ANSWER_SECONDS = float(os.environ.get("SE_OFFLINE_ANSWER_SECONDS", "600"))

_real_sleep = time.sleep
_real_time = time.time


# What a saved copy of the place adds (tools/place_split.luau writes these): the mesh templates, and with --map the map.
PLACE = os.path.join(ROOT, ".cache", "place", os.environ.get("SE_OFFLINE_PLACE", "Test1"))
TEMPLATES = ["SharkMeshes", "FishMeshes", "PartMeshes", "HunterMeshes", "PeopleAvatars"]
MAP_PIECES = ("Workspace.Map.rbxm", "ReplicatedStorage.Shared.Map.rbxm", "ReplicatedStorage.Shared.Water.rbxm",
              "ServerScriptService.MapServer.rbxm", "StarterPlayer.StarterPlayerScripts.MapClient.rbxm")


def mounts(src: str, bare: bool = False, with_map: bool = False) -> list[str]:
    import avatar_pull

    stubs = os.path.join(src, "stubs")
    found = [
        "--mount", "ReplicatedStorage/Shared=" + os.path.join(src, "shared"),
        "--mount", "ServerScriptService/Server=" + os.path.join(src, "server"),
        "--mount", "StarterPlayer/StarterPlayerScripts/Client=" + os.path.join(src, "client"),
        "--mount", "StarterPlayer/StarterPlayerScripts/PlayerModule=" + os.path.join(stubs, "PlayerModule.luau"),
    ]
    # The session's context: the avatars riders are copies of, and with --map the place's pieces.
    context: dict = {}
    choice = os.environ.get("SE_OFFLINE_AVATAR", "")
    if choice not in ("", "block") + avatar_pull.WHO:
        raise SystemExit("offline: --avatar is mine, dummy or block, not %r" % choice)
    who, avatars = avatar_pull.found(choice)
    if choice and choice != who:
        raise SystemExit("offline: no %s avatar is kept (SE_STUDIO_NAME=Test1 python tools/avatar_pull.py %s)" % (choice, choice))
    if avatars:
        context["Avatars"] = {rig: file.replace(os.sep, "/") for rig, file in avatars.items()}
    if bare:
        return found + (["--context", json.dumps(context)] if context else [])
    for name in TEMPLATES:
        file = os.path.join(PLACE, "ReplicatedStorage.%s.rbxm" % name)
        if os.path.isfile(file):
            found += ["--mount", "ReplicatedStorage/%s=%s" % (name, file)]
    if with_map:
        if not os.path.isfile(os.path.join(PLACE, "Workspace.Map.rbxm")):
            raise SystemExit("offline: --map needs %s (tools/place_split.luau writes it from a saved place)"
                             % os.path.join(PLACE, "Workspace.Map.rbxm"))
        # The session mounts these itself, in the place's order (tests/ree/Session/Game.luau): the map, its modules and
        # its copy of the water's shared code, its materials, Lighting and water models, and its two scripts.
        pieces = []
        for file in sorted(os.listdir(PLACE)):
            if not file.endswith(".rbxm"):
                continue
            path = file[:-5].split(".")
            if path[0] in ("MaterialService", "Lighting", "ServerStorage") or file in MAP_PIECES:
                # "ServerStorage.WaterFx-2" is a second child of that name: it keeps its number as its mount
                pieces.append(["/".join(path), file])
        context.update({"Map": True, "Place": PLACE.replace(os.sep, "/"), "Pieces": pieces,
                        "Water": os.environ.get("SE_OFFLINE_WATER") != "0"})
    if context:
        found += ["--context", json.dumps(context)]
    return found


class Offline:
    """The same calls as studio.Studio, answered by a ree session."""

    def __init__(self, name: str | None = None):
        self.proc: subprocess.Popen | None = None
        self.now = 0.0
        self.base = _real_time()
        self.summary = ""
        self.stderr: list[str] = []
        self.device = os.environ.get("SE_OFFLINE_DEVICE", "")
        self.src = os.environ.get("SE_OFFLINE_SRC") or os.path.join(ROOT, "src")
        self.extra = [a for a in os.environ.get("SE_OFFLINE_ARGS", "").split("\x1f") if a]
        self.before: list[str] = []
        self.shots: list[tuple[float, str]] | None = [] if os.environ.get("SE_OFFLINE_SHOTS") == "1" else None
        self.played = False
        self.fps = os.environ.get("SE_OFFLINE_FPS", "60")
        self.bare = os.environ.get("SE_OFFLINE_BARE") == "1"
        self.with_map = os.environ.get("SE_OFFLINE_MAP") == "1"
        self.real_started = 0.0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # The session ---------------------------------------------------------------------------

    def _start(self) -> dict:
        self.ree = ree_path.find(ours=True)
        # SE_OFFLINE_RECORD names a folder: the session is recorded there (ree record), for ror to draw afterwards.
        record = os.environ.get("SE_OFFLINE_RECORD")
        command = [self.ree] + (["record", "--out", record] if record else ["run"]) + [
            "--harness", HARNESS, "--run-context", "both", "--seconds", str(SESSION_SECONDS), "--fps", self.fps,
            "--max-wall-seconds", "0", "--script-timeout", "0",
        ] + mounts(self.src, self.bare, self.with_map)
        if self.device:
            command += ["--device", self.device]
        # SE_OFFLINE_PROFILE names a folder for ree's profile of the session: every function's and line's work on its
        # modelled clock, and what allocates. Not `all`: its CPU pass runs the command a second time, with no orders.
        profile = os.environ.get("SE_OFFLINE_PROFILE")
        if profile:
            command += ["--profile", "work,alloc,timeline", "--profile-out", profile]
        command += self.extra
        # A recording leaves the player's ScreenGuis out (our ree's switch): nothing is laid out in ree, so the HUD
        # there places itself for an 800 by 600 screen, and ror would draw it like that over every still.
        env = {**os.environ, "REE_RANDOM_SEED": os.environ.get("REE_RANDOM_SEED", "1"),
               "REE_RECORD_SCREEN_GUIS": os.environ.get("REE_RECORD_SCREEN_GUIS", "0")}
        self.real_started = _real_time()
        self.proc = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=ROOT
        )
        threading.Thread(target=self._drain, daemon=True).start()
        self.base = _real_time()
        # What the test ran in edit mode before pressing Play runs first, before the game starts.
        for code in self.before:
            reply = self._order({"run": code, "side": "Edit"})
            if "error" in reply:
                print("offline: an edit-mode call failed before play: " + str(reply["error"])[:300], flush=True)
        self.before = []
        if getattr(self, "census_first", None):
            self._order({"census": "start", "depth": self.census_first})
        time.sleep = self._sleep  # type: ignore[assignment]
        time.time = self._time  # type: ignore[assignment]
        return self._order({"boot": True})

    def _drain(self):
        assert self.proc and self.proc.stderr
        for raw in self.proc.stderr:
            self.stderr.append(raw.decode("utf-8", "replace").rstrip())

    def _answer(self) -> dict:
        """The next REPLY line. Anything else on stdout is the run's own summary."""
        assert self.proc and self.proc.stdout
        result: dict = {}
        found = threading.Event()

        def read():
            nonlocal result
            for raw in self.proc.stdout:  # type: ignore[union-attr]
                line = raw.decode("utf-8", "replace").rstrip("\r\n")
                if line.startswith(REPLY):
                    result = json.loads(line[len(REPLY):])
                    found.set()
                    return
                self.summary += line + "\n"
            found.set()

        threading.Thread(target=read, daemon=True).start()
        if not found.wait(ANSWER_SECONDS):
            self._kill()
            raise RuntimeError("offline: no answer from ree in %.0f s; it was stopped" % ANSWER_SECONDS)
        if not result:
            tail = "\n".join(self.stderr[-12:])
            raise RuntimeError("offline: ree ended without answering\n%s\n%s" % (self.summary[-1500:], tail))
        self.now = result.get("time", self.now)
        return result

    def _order(self, order: dict) -> dict:
        if not self.proc or self.proc.poll() is not None:
            raise RuntimeError("offline: nothing is playing (call play(True) first; there's no edit mode offline)")
        assert self.proc.stdin
        self.proc.stdin.write((json.dumps(order) + "\n").encode())
        self.proc.stdin.flush()
        return self._answer()

    def _sleep(self, seconds: float):
        if self.proc and self.proc.poll() is None:
            self._order({"advance": max(float(seconds), 0.0)})
        else:
            _real_sleep(seconds)

    def _time(self) -> float:
        return self.base + self.now

    def _kill(self):
        if self.proc:
            try:
                self.proc.kill()
            except Exception:  # noqa: BLE001
                pass

    def close(self):
        time.sleep = _real_sleep  # type: ignore[assignment]
        time.time = _real_time  # type: ignore[assignment]
        proc, self.proc = self.proc, None
        if not proc:
            return
        if proc.poll() is None:
            try:
                self.proc = proc
                self._order({"quit": True})
                proc.wait(timeout=30)
            except Exception:  # noqa: BLE001
                self._kill()
            self.proc = None
        for pipe in (proc.stdin, proc.stdout, proc.stderr):
            try:
                if pipe:
                    pipe.close()
            except OSError:
                pass

    # studio.Studio's calls ------------------------------------------------------------------

    def play(self, start: bool) -> str:
        if not start:
            virtual, real = self.now, _real_time() - self.real_started
            # Each different error once, with its stack and when it first came: a playtest prints only the message.
            try:
                lines = self.console().splitlines()
            except Exception:  # noqa: BLE001
                lines = []
            seen: dict[str, int] = {}
            stacks: dict[str, list[str]] = {}
            for i, line in enumerate(lines):
                if line.startswith("error: "):
                    seen[line] = seen.get(line, 0) + 1
                    if line not in stacks:
                        stack = []
                        for after in lines[i + 1:i + 12]:
                            if after.startswith(("error: ", "warning: ")) or "Stack End" in after:
                                break
                            stack.append(after.strip())
                        stacks[line] = stack
            for message, count in list(seen.items())[:8]:
                print("offline: %s  (x%d)" % (message, count))
                for frame in stacks[message]:
                    print("offline:     " + frame)
            self.close()
            if self.shots:
                import ror_shots

                print("offline: drawing %d shots with ror" % len(self.shots), flush=True)
                ror_shots.session_stills(os.environ["SE_OFFLINE_RECORD"], self.shots)
            return "offline: play stopped after %.1f virtual seconds in %.1f real" % (virtual, real)
        first = self._start()
        self.played = True
        for problem in first.get("problems") or []:
            print("offline: " + problem, flush=True)
        # SE_OFFLINE_START names a Luau file to run once the game is up, before the playtest's first call: a watcher
        # for chasing a failure down, say.
        hook = os.environ.get("SE_OFFLINE_START")
        if hook:
            with open(hook, encoding="utf-8") as f:
                print("offline: start hook: " + self.run(f.read(), "Client"), flush=True)
        return "offline: playing in ree (%s)" % self.ree

    def run(self, code: str, datamodel: str = "Edit", timeout: float = 900) -> str:
        if datamodel == "Edit":
            # Edit mode offline is the moment before the game starts: what's run then is kept and run first when play
            # starts. After play there's nothing to put back: a session ends with its process.
            if self.proc and self.proc.poll() is None:
                raise RuntimeError("offline: an edit-mode call while playing")
            if self.played:
                return "offline: nothing to put back after play"
            self.before.append(code)
            return "offline: kept for when play starts"
        reply = self._order({"run": code, "side": datamodel})
        if CALL_SECONDS > 0:
            self._order({"advance": CALL_SECONDS})
        if "error" in reply:
            return "error: " + str(reply["error"])
        return str(reply.get("value", ""))

    def state(self) -> str:
        return "offline: %s" % ("playing" if self.proc and self.proc.poll() is None else "stopped")

    def console(self) -> str:
        if not self.proc or self.proc.poll() is not None:
            return ""
        return "\n".join(self._order({"console": 0}).get("lines") or [])

    def shot(self, path: str, camera=None, look=None, timeout: float = 300) -> str:
        # With --shots the session is recorded and ror draws this moment afterwards, through the camera the game had.
        if self.shots is not None:
            # Half a frame back: the last frame that was drawn. This frame hasn't drawn yet, and whatever the playtest
            # does next (unbinding its camera, say) happens before it does.
            self.shots.append((max(self.now - 0.5 / float(self.fps), 0.0), os.path.abspath(path)))
            return "%s (ror draws it when play stops)" % path
        return "(no screenshot offline: %s; --shots draws them with ror)" % os.path.basename(path)

    def phone_shot(self, path: str, spec: str = "") -> str:
        """Not one of Studio's calls: the game's own camera as a phone shows it. The picture is drawn at that
        screen's shape, two pixels a point, with the game's HUD for that screen over it (tools/hud_overlay.py).
        A playtest that finds this here uses it in place of showing the session's own HUD, which ree can't lay out."""
        import hud_overlay

        spec = spec or hud_overlay.PHONE
        if self.shots is None:
            return self.shot(path)
        w, h = hud_overlay.points(spec)
        self.shots.append((max(self.now - 0.5 / float(self.fps), 0.0), os.path.abspath(path),
                           {"size": "%dx%d" % (2 * w, 2 * h), "hud": spec}))
        return "%s (ror draws it when play stops, with the HUD for %s)" % (path, spec.split()[0])

    def census(self, start: bool = False, depth: int = 2) -> dict:
        """Not one of Studio's calls: what the session holds now, by the Luau line behind it (ree's Context.Census):
        live threads, connections, pending timers and instances by class and top-level parent, after a full
        collection, and `heapKb`, the Luau heap that's left. `start` begins the count without answering one: asked
        before play, it runs before the game starts, so every thread and connection the game makes has its line."""
        if start and not (self.proc and self.proc.poll() is None):
            self.census_first = depth
            return {}
        reply = self._order({"census": "start" if start else True, "depth": depth})
        if start or "census" not in reply:
            return {}
        out = json.loads(reply["census"])
        out["heapKb"] = reply.get("heapKb", 0)
        return out

    def holders(self, filters: list[str], examples: int = 2):
        """Not one of Studio's calls: what keeps alive the trees outside the DataModel whose root reads "Class Name"
        starting with one of `filters` (ree's Context.Holders): for each, a property of a live instance, queued work,
        a pin, or the shortest Luau way to it from a module, a handler, a thread or the globals."""
        reply = self._order({"holders": filters, "examples": examples})
        return json.loads(reply["holders"]) if "holders" in reply else reply

    def text(self, tool: str, args: dict | None = None, timeout: float = 900) -> str:
        raise RuntimeError("offline: Studio's %s isn't available without Studio" % tool)

    call = text  # type: ignore[assignment]

    def upload_images(self, folder: str, names: list[str]) -> dict[str, str]:
        raise RuntimeError("offline: nothing uploads without Studio")


# Every playtest that runs offline, with what it needs: the land and the spawner's beach are on the saved place's map.
SUITE = [
    ("playtest.py", []),
    ("eat_playtest.py", []),
    ("bite_playtest.py", []),
    ("camera_playtest.py", []),
    ("rider_playtest.py", []),
    ("swimfx_playtest.py", []), ("admin_playtest.py", []),
    ("sfx_playtest.py", []),
    ("music_playtest.py", []),
    ("land_playtest.py", ["--map"]),
    ("spawner_playtest.py", ["--map"]),
    ("break_playtest.py", []),
    ("break_playtest.py", ["--map"]),
]


def run_all(rest: list[str]) -> int:
    """Every playtest in SUITE, each in its own ree, a few at a time. Prints a line each and the failures in full."""
    from concurrent.futures import ThreadPoolExecutor

    jobs = int(rest[rest.index("--jobs") + 1]) if "--jobs" in rest else 3
    passed_on = [a for a in rest if a not in ("--jobs", str(jobs))]
    have_map = os.path.isfile(os.path.join(PLACE, "Workspace.Map.rbxm"))

    def one(entry):
        name, flags = entry
        if "--map" in flags and not have_map:
            return name, None, 0.0, ""
        started = _real_time()
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__), name] + flags + passed_on,
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        return name, result.returncode, _real_time() - started, result.stdout + result.stderr

    started = _real_time()
    with ThreadPoolExecutor(max_workers=max(jobs, 1)) as pool:
        results = list(pool.map(one, SUITE))
    bad = 0
    total_pass = total_fail = 0
    for name, code, seconds, output in results:
        if code is None:
            print("%-22s skipped: it needs the saved place's map (tools/place_split.luau)" % name)
            continue
        lines = output.splitlines()
        passes = sum(line.startswith("PASS ") for line in lines)
        fails = [line for line in lines if line.startswith("FAIL ")]
        total_pass += passes
        total_fail += len(fails)
        ok = code == 0 and not fails and passes > 0
        bad += 0 if ok else 1
        print("%-22s %s %3d passed, %d failed, %5.1f s" % (name, "ok  " if ok else "FAIL", passes, len(fails), seconds))
        if not ok:
            for line in lines:
                if line.startswith(("FAIL ", "offline: error", "offline:     ", "Traceback", "RuntimeError", "offline: the ")):
                    print("    " + line[:400])
            if not fails and code != 0:
                for line in lines[-6:]:
                    print("    " + line[:400])
    print("%d playtests, %d checks passed, %d failed, %.0f s" % (len(results), total_pass, total_fail, _real_time() - started))
    return 1 if bad else 0


def main(argv: list[str]):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    script, rest = argv[1], argv[2:]
    if script == "all":
        sys.exit(run_all(rest))
    if os.path.basename(script) == "hud_playtest.py":
        # ree lays nothing out: every box would read 0 by 0 and most of its checks would pass on nothing.
        raise SystemExit("offline: the HUD needs layout, which ree doesn't do. Run python tools/hud_check.py (rur).")
    if "--device" in rest:
        at = rest.index("--device")
        os.environ["SE_OFFLINE_DEVICE"] = rest[at + 1]
        del rest[at:at + 2]
    if "--src" in rest:
        at = rest.index("--src")
        os.environ["SE_OFFLINE_SRC"] = os.path.abspath(rest[at + 1])
        del rest[at:at + 2]
    if "--fps" in rest:
        # the game's frames a second (ree's --fps): at 30 everything that goes by the clock lands in every frame
        at = rest.index("--fps")
        os.environ["SE_OFFLINE_FPS"] = str(int(round(float(rest[at + 1]))))
        del rest[at:at + 2]
    if "--avatar" in rest:
        # who rides: the developer's own avatar, Roblox's default one, or ree's blocks (tools/avatar_pull.py)
        at = rest.index("--avatar")
        os.environ["SE_OFFLINE_AVATAR"] = rest[at + 1]
        del rest[at:at + 2]
    if "--profile" in rest:
        at = rest.index("--profile")
        os.environ["SE_OFFLINE_PROFILE"] = os.path.abspath(rest[at + 1])
        del rest[at:at + 2]
    if "--shots" in rest:
        # every shot() the playtest takes, drawn by ror from a recording of the session, kept under .cache/rec
        rest.remove("--shots")
        os.environ["SE_OFFLINE_SHOTS"] = "1"
        os.environ.setdefault("SE_OFFLINE_RECORD", os.path.join(ROOT, ".cache", "rec", os.path.splitext(os.path.basename(script))[0]))
    if "--record" in rest:
        at = rest.index("--record")
        os.environ["SE_OFFLINE_RECORD"] = os.path.abspath(rest[at + 1])
        del rest[at:at + 2]
    if "--no-water" in rest:
        # the map without its client: no sea drawn, and far less to run each frame
        rest.remove("--no-water")
        os.environ["SE_OFFLINE_WATER"] = "0"
    for flag, name in (("--bare", "SE_OFFLINE_BARE"), ("--map", "SE_OFFLINE_MAP")):
        if flag in rest:
            rest.remove(flag)
            os.environ[name] = "1"
    os.environ["SE_OFFLINE"] = "1"
    path = script if os.path.isfile(script) else os.path.join(os.path.dirname(os.path.abspath(__file__)), script)
    if not os.path.isfile(path):
        raise SystemExit("offline: no playtest at " + script)
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.argv = [path] + rest
    runpy.run_path(path, run_name="__main__")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
