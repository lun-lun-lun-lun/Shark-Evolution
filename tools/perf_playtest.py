"""Plays the game in Studio with the frame probe on and measures what each scene costs: every system's share of a frame,
the whole frame, memory by kind, what the network brings in and what's drawn (wiki/systems/testing-and-performance.md,
The frame probe). It prints a table and writes the numbers to tools/perf/<tag>.json; `compare` prints two runs side by
side, which is how a change is shown to be faster.

    SE_STUDIO_NAME=Test1 python tools/perf_playtest.py run [--tag before] [--interpreted] [--bots 19] [--seconds 8]
                                                          [--scenes empty,fish,big,bots,swim,hunted] [--quality N]
                                                          [--fps 30]
    python tools/perf_playtest.py compare tools/perf/before.json tools/perf/after.json
    SE_STUDIO_NAME=Test1 python tools/perf_playtest.py profile [--scene bots] [--tag name] [--interpreted] [--seconds 8]
    SE_STUDIO_NAME=Test1 python tools/perf_playtest.py restore      put back --!native after an interrupted run

`profile` builds one scene and records it with Roblox's script profiler (the Developer Console's, at 10 kHz), into
tools/perf/profile-<tag>.json: every function's time, which the probe's per-system totals can't give.
`python tools/profile_report.py <file>` prints it.

The scenes build on each other, in the deep water of the test tank: `empty` (your shark, the sea and the HUD), `fish`
(about 170 small fish in view), `big` (NPC sharks, big creatures, boats, people and birds as well), `bots` (--bots more
player sharks with riders, and as many more faces on the depth meter, as a full server), `swim` (the same, swimming and boosting through it) and `hunted` (a grown
shark with hunters on it).

--quality N holds the client at quality level N (0 to 3, wiki/systems/rendering.md) through Workspace's DevQuality;
without it a PC runs at the top level, 3.

--fps N holds the client to N frames a second (a loop that waits out the rest of each frame, run from this playtest's
connection, so it works on any build and isn't counted as the game's time). A PC runs the game at 100 frames a second
and more, where everything that goes by the clock (substeps of the swimming body, level of detail by seconds, the HUD's
redraws) is spread over three frames or four; a phone at 30 does all of it in every frame. The milliseconds a frame at
30 are the ones a phone's frame has to fit, so compare builds there as well. Hold the level with --quality: left to
itself the governor reads 30 frames a second as a device in trouble, then as a device capped at 30.

--interpreted strips `--!native` from every script the client runs, for the run, and puts it back afterwards: iPhones
(and the live Windows client) interpret Luau, and Studio's play-mode client doesn't unless it's told. The scripts in the
place are changed in memory only; nothing is saved.

These are PC numbers. They compare one build with another on the same PC; a phone decides what's fast enough.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eat_playtest import ME, Driver, payload, wait_until  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

OUT = os.path.join(HERE, "perf")
SPOT = (0.0, -40.0, -150.0)  # open water in the test tank, facing -Z

# Scripts the client runs: marked so they can be put back.
STRIP = """
local roots = { game:GetService("StarterPlayer"), game:GetService("ReplicatedStorage"):FindFirstChild("Shared") }
local n = 0
for _, root in roots do
	if root then
		for _, d in root:GetDescendants() do
			if d:IsA("LuaSourceContainer") and string.find(d.Source, "--!native", 1, true) then
				d.Source = string.gsub(d.Source, "%-%-!native", "--!nativeOFF", 1)
				n += 1
			end
		end
	end
end
return "interpreted: " .. n .. " scripts"
"""
UNSTRIP = """
local roots = { game:GetService("StarterPlayer"), game:GetService("ReplicatedStorage"):FindFirstChild("Shared") }
local n = 0
for _, root in roots do
	if root then
		for _, d in root:GetDescendants() do
			if d:IsA("LuaSourceContainer") and string.find(d.Source, "--!nativeOFF", 1, true) then
				d.Source = string.gsub(d.Source, "%-%-!nativeOFF", "--!native", 1)
				n += 1
			end
		end
	end
end
return "native again: " .. n .. " scripts"
"""

# Holds the frame rate: waits out the rest of each frame on Heartbeat. Run from the playtest's connection (its own
# VM), so the frame probe doesn't count it and an old build can be held the same way.
HOLD_FPS = """
local RunService = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local id = %d
me:SetAttribute("PerfHold", id)
local period = 1 / %f
local last = os.clock()
local conn
conn = RunService.Heartbeat:Connect(function()
	if me:GetAttribute("PerfHold") ~= id then
		conn:Disconnect()
		return
	end
	local till = last + period
	while os.clock() < till do
	end
	last = os.clock()
end)
return "held to %g frames a second"
"""

# What the client receives, from the engine's own counters, a sample a second for %d seconds (Stats.DataReceiveKbps
# reads 0 on Studio's play-mode client; these don't, but only this connection can read them). ISR packets are physics.
NET_WATCH = """
local item = game:GetService("Stats").Network:FindFirstChild("ServerStatsItem")
local function v(parent, name)
	local c = parent and parent:FindFirstChild(name)
	local ok, value = pcall(function() return c:GetValue() end)
	return if ok and typeof(value) == "number" then value else 0
end
local n, recv, isr, isrBytes, data, dataBytes = 0, 0, 0, 0, 0, 0
for _ = 1, %d do
	task.wait(1)
	if item then
		n += 1
		recv += v(item, "Receive kBps")
		isr += v(item, "Received ISR Packets")
		isrBytes += v(item, "Received ISR Packets") * v(item:FindFirstChild("Received ISR Packets"), "Size")
		data += v(item, "Received Data Packets")
		dataBytes += v(item, "Received Data Packets") * v(item:FindFirstChild("Received Data Packets"), "Size")
	end
end
n = math.max(n, 1)
return string.format("NET %%.3f %%.3f %%.3f %%.3f %%.3f", recv / n, isr / n, isrBytes / n / 1000, data / n, dataBytes / n / 1000)
"""

SCENES = ["empty", "fish", "big", "bots", "swim", "hunted"]
FISH = ["sardine 10", "reef-fish 10", "tuna 10", "jellyfish 5", "squid 5"]
BIG = ["barracuda 5", "great-white 3", "tiger-shark 3", "bull-shark 3", "lemon-shark 3", "orca 2", "sea-turtle 3",
       "fishing-boat 2", "swimmer 3", "seagull 3", "stingray 3"]


class Perf:
    def __init__(self, s: Studio, d: Driver):
        self.s, self.d = s, d
        self.nonce = 0

    def command(self, word: str):
        self.nonce += 1
        self.d.client('%s:SetAttribute("PerfCommand", "%s#%d")' % (ME, word, self.nonce))
        self.d.server('local q = game:GetService("ServerStorage"):FindFirstChild("PerfQuery") '
                      'if q then q:SetAttribute("Ask", "%s#%d") end' % (word, self.nonce))

    def measure(self, seconds: float) -> dict:
        self.command("reset")
        # The engine's network counters, sampled while the scene runs: this call takes `seconds`.
        engine = {}
        try:
            words = self.d.client(NET_WATCH % max(1, round(seconds))).strip().split()
            at = len(words) - 1 - words[::-1].index("NET")
            recv, isr, isr_kb, data, data_kb = (float(w) for w in words[at + 1:at + 6])
            engine = {"recvKbps": recv, "physicsPackets": isr, "physicsKbps": isr_kb, "dataPackets": data,
                      "dataKbps": data_kb}
        except (ValueError, IndexError):
            time.sleep(seconds)
        before = self.d.client('return tostring(%s:GetAttribute("PerfReportId") or 0)' % ME).strip().split()[-1]
        self.command("report")
        client = wait_until(lambda: self._client(before), 10, 0.3) or {}
        if client:
            client["engineNet"] = engine
        server = tidy(payload(self.d.server(
            'local q = game:GetService("ServerStorage"):FindFirstChild("PerfQuery") return q and q:GetAttribute("Answer") or "{}"'
        )) or {})
        return {"client": client, "server": server}

    def _client(self, before: str):
        text = self.d.client(
            'local p = %s if tostring(p:GetAttribute("PerfReportId") or 0) == "%s" then return "{}" end '
            'return p:GetAttribute("PerfReport") or "{}"' % (ME, before))
        out = payload(text)
        return tidy(out) if out and out.get("frames") else None


def tidy(report: dict) -> dict:
    """An empty Luau table is encoded as a JSON list: make the report's maps maps again."""
    for key in ("slots", "counters", "memory", "game"):
        if isinstance(report.get(key), list):
            report[key] = {}
    return report


def place_shark(d: Driver):
    d.teleport_to(*SPOT)
    time.sleep(1.0)


def said(d: Driver) -> str:
    return d.client('return tostring(%s:GetAttribute("DevSpawned"))' % ME).strip()


def crowd(d: Driver, bots: int):
    """A full server's worth of other sharks: the bots, and as many stand-in players on the depth meter."""
    d.server('workspace:SetAttribute("DevBots", %d)' % bots)
    d.client('%s:SetAttribute("DevEffectCommand", "ghosts %d #%d")' % (ME, bots, int(time.time())))
    time.sleep(6)


def spawn_all(d: Driver, commands: list[str]):
    for command in commands:
        d.spawn(command)
        time.sleep(0.5)
        print("   %s -> %s" % (command, said(d).splitlines()[-1]), flush=True)


def run(s: Studio, d: Driver, args: dict) -> dict:
    me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("pos") else None)(d.mine()), 60, 1)
    if not me:
        raise SystemExit("the shark never arrived")
    d.user_id = me["userId"]
    perf = Perf(s, d)
    if not args["panel"]:
        perf.command("fold")
    on = d.client('return tostring(workspace:GetAttribute("PerfProbe"))').strip()
    if not on.endswith("true"):
        raise SystemExit("the probe is off in play: " + on)
    if args["fps"]:
        print(d.client(HOLD_FPS % (int(time.time()) % 100000, args["fps"], args["fps"])).strip().splitlines()[-1],
              flush=True)
    time.sleep(4)
    d.spawn("clear")
    out: dict = {}
    scenes = args["scenes"]
    seconds = args["seconds"]

    def scene(name: str):
        place_shark(d)
        time.sleep(args["settle"])
        if name != "swim":
            place_shark(d)
        result = perf.measure(seconds)
        out[name] = result
        line(name, result)

    if "empty" in scenes:
        scene("empty")
    if any(n in scenes for n in ("fish", "big", "bots", "swim", "hunted")):
        place_shark(d)
        spawn_all(d, FISH)
    if "fish" in scenes:
        scene("fish")
    if any(n in scenes for n in ("big", "bots", "swim", "hunted")):
        place_shark(d)
        spawn_all(d, BIG)
    if "big" in scenes:
        scene("big")
    if any(n in scenes for n in ("bots", "swim", "hunted")) and args["bots"] > 0:
        place_shark(d)
        crowd(d, args["bots"])
    if "bots" in scenes:
        scene("bots")
    if "swim" in scenes:
        place_shark(d)
        # round and round through the scene, boosting half the time
        d.fire("Move", "Vector2.new(0.55, 1)")
        d.fire("Boost", "true")
        time.sleep(args["settle"])
        result = perf.measure(seconds)
        d.fire("Boost", "false")
        d.fire("Move", "Vector2.new(0, 0)")
        out["swim"] = result
        line("swim", result)
    if "hunted" in scenes:
        place_shark(d)
        d.dev("growth", "0.95")
        time.sleep(1.5)
        for command in ("hunter barracuda 2", "hunter mini-sub 1", "hunter attack-sub 1"):
            d.spawn(command)
            time.sleep(0.5)
        scene("hunted")
    errors = script_errors(s.console())
    out["errors"] = errors[:8]
    if errors:
        print("script errors: " + " | ".join(errors[:4]), flush=True)
    if args["shot"]:
        try:
            print("  shot", s.shot(os.path.join(OUT, args["tag"] + ".png")), flush=True)
        except Exception as e:  # noqa: BLE001
            print("  shot failed", e)
    return out


PROFILE_START = """
local SPS = game:GetService("ScriptProfilerService")
SPS:ClientStart(game:GetService("Players").LocalPlayer, 10000)
return "profiling"
"""
PROFILE_STOP = """
local SPS = game:GetService("ScriptProfilerService")
local me = game:GetService("Players").LocalPlayer
local got = nil
local conn = SPS.OnNewData:Connect(function(_, json) got = json end)
SPS:ClientStop(me)
SPS:ClientRequestData(me)
local t0 = os.clock()
while not got and os.clock() - t0 < 15 do task.wait(0.1) end
conn:Disconnect()
if not got then return "0" end
local n = math.ceil(#got / 50000)
for i = 1, n do
	me:SetAttribute("PerfProfile" .. i, string.sub(got, (i - 1) * 50000 + 1, i * 50000))
end
return tostring(n)
"""


def profile(s: Studio, d: Driver, args: dict) -> tuple[str, int]:
    """Builds the scenes up to args["scene"], then records it. Returns the profiler's JSON and the frames it covers."""
    me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("pos") else None)(d.mine()), 60, 1)
    if not me:
        raise SystemExit("the shark never arrived")
    d.user_id = me["userId"]
    perf = Perf(s, d)
    perf.command("fold")
    if args["fps"]:
        print(d.client(HOLD_FPS % (int(time.time()) % 100000, args["fps"], args["fps"])).strip().splitlines()[-1],
              flush=True)
    time.sleep(3)
    d.spawn("clear")
    scene = args["scene"]
    place_shark(d)
    order = SCENES.index(scene)
    if order >= SCENES.index("fish"):
        spawn_all(d, FISH)
    if order >= SCENES.index("big"):
        place_shark(d)
        spawn_all(d, BIG)
    if order >= SCENES.index("bots") and args["bots"] > 0:
        place_shark(d)
        crowd(d, args["bots"])
    if scene == "hunted":
        d.dev("growth", "0.95")
        time.sleep(1.5)
        for command in ("hunter barracuda 2", "hunter mini-sub 1", "hunter attack-sub 1"):
            d.spawn(command)
            time.sleep(0.5)
    place_shark(d)
    time.sleep(args["settle"])
    place_shark(d)
    if scene == "swim":
        d.fire("Move", "Vector2.new(0.55, 1)")
        d.fire("Boost", "true")
        time.sleep(2)
    perf.command("reset")
    print(d.client(PROFILE_START).strip().splitlines()[-1], flush=True)
    time.sleep(args["seconds"])
    chunks = d.client(PROFILE_STOP).strip().split()[-1]
    perf.command("report")
    time.sleep(1)
    report = payload(d.client('return %s:GetAttribute("PerfReport") or "{}"' % ME)) or {}
    if scene == "swim":
        d.fire("Boost", "false")
        d.fire("Move", "Vector2.new(0, 0)")
    data = ""
    for i in range(1, int(chunks) + 1 if chunks.isdigit() else 1):
        data += d.client('return %s:GetAttribute("PerfProfile%d")' % (ME, i))
    return data[data.find("{"):], int(report.get("frames", 0))


def top_slots(client: dict, n: int = 6) -> str:
    slots = sorted(client.get("slots", {}).items(), key=lambda kv: -kv[1][0])
    return "  ".join("%s %.3f" % (k, v[0]) for k, v in slots[:n])


def line(name: str, result: dict):
    c, sv = result.get("client", {}), result.get("server", {})
    if not c:
        print("%-7s no client report" % name, flush=True)
        return
    f, sc = c["frameMs"], c["scriptMs"]
    print("%-7s frame p50 %.2f p95 %.2f p99 %.2f ms | script mean %.3f p95 %.3f ms | alloc %.0f KB/s | draws %s tris %s | %s"
          % (name, f[1], f[2], f[3], sc[0], sc[2], c.get("allocKbps", 0), c["drawn"]["drawcalls"],
             c["drawn"]["triangles"], top_slots(c)), flush=True)
    if sv.get("frames"):
        ss = sv["scriptMs"]
        print("        server script mean %.3f p95 %.3f ms, send %.2f KB/s, heap %d KB"
              % (ss[0], ss[2], sv.get("sendKbps", 0), sv.get("heapKb", 0)), flush=True)


def table(run_: dict):
    scenes = [n for n in SCENES if n in run_["scenes"]]
    held = " held to %g fps" % run_["fps"] if run_.get("fps") else ""
    print("\n%s  (%s%s, %s)" % (run_["tag"], "interpreted" if run_["interpreted"] else "native", held, run_["when"]))
    names: dict[str, float] = {}
    for n in scenes:
        for k, v in run_["scenes"][n].get("client", {}).get("slots", {}).items():
            names[k] = max(names.get(k, 0), v[0])
    order = sorted(names, key=lambda k: -names[k])
    print("%-16s" % "ms a frame, mean" + "".join("%10s" % n for n in scenes))
    for k in order:
        print("%-16s" % k + "".join(
            "%10.3f" % run_["scenes"][n].get("client", {}).get("slots", {}).get(k, [0])[0] for n in scenes))

    def row(label: str, f):
        cells = []
        for n in scenes:
            try:
                cells.append("%10s" % f(run_["scenes"][n]))
            except (KeyError, IndexError, TypeError):
                cells.append("%10s" % "-")
        print("%-16s" % label + "".join(cells))

    row("script mean", lambda r: "%.3f" % r["client"]["scriptMs"][0])
    row("script p95", lambda r: "%.3f" % r["client"]["scriptMs"][2])
    row("frame p50", lambda r: "%.2f" % r["client"]["frameMs"][1])
    row("frame p95", lambda r: "%.2f" % r["client"]["frameMs"][2])
    row("frame p99", lambda r: "%.2f" % r["client"]["frameMs"][3])
    row("alloc KB/s", lambda r: "%.0f" % r["client"]["allocKbps"])
    row("lua heap MB", lambda r: "%.1f" % (r["client"]["heapKb"] / 1024))
    row("memory MB", lambda r: "%d" % r["client"]["memoryMb"])
    for tag in ("Instances", "GraphicsTexture", "GraphicsMeshParts", "GraphicsTextureCharacter", "Sounds", "Gui",
                "GraphicsParticles", "Animation", "PhysicsParts"):
        row(" " + tag[:15], lambda r, tag=tag: "%.1f" % r["client"]["memory"].get(tag, 0))
    row("recv KB/s", lambda r: "%.2f" % r["client"]["engineNet"]["recvKbps"])
    row(" physics KB/s", lambda r: "%.2f" % r["client"]["engineNet"]["physicsKbps"])
    row(" physics pkts", lambda r: "%.1f" % r["client"]["engineNet"]["physicsPackets"])
    row(" data KB/s", lambda r: "%.2f" % r["client"]["engineNet"]["dataKbps"])
    row(" blink B/s", lambda r: "%.0f" % r["client"]["counters"].get("recvBlinkBytes", 0))
    row(" hunters B/s", lambda r: "%.0f" % r["client"]["counters"].get("recvHunterBytes", 0))
    row("send KB/s", lambda r: "%.2f" % r["client"]["net"]["sendKbps"])
    row("draw calls", lambda r: r["client"]["drawn"]["drawcalls"])
    row("triangles", lambda r: r["client"]["drawn"]["triangles"])
    row("instances", lambda r: r["client"]["drawn"]["instances"])
    row("moving parts", lambda r: r["client"]["drawn"]["moving"])
    row("fish drawn", lambda r: r["client"]["game"].get("fishDrawn", 0))
    row("sharks", lambda r: r["client"]["game"].get("sharks", 0))
    row("riders shown", lambda r: r["client"]["game"].get("ridersShown", 0))
    row("sharks swum", lambda r: r["client"]["game"].get("sharksSwimming", 0))
    row("quality", lambda r: r["client"]["game"].get("quality", "-"))
    row(" its frame rate", lambda r: "%.0f" % r["client"]["game"]["qualityFps"])
    row(" device's rate", lambda r: "%.0f" % r["client"]["game"]["qualityRate"])
    row("server script", lambda r: "%.3f" % r["server"]["scriptMs"][0])
    row("server p95", lambda r: "%.3f" % r["server"]["scriptMs"][2])
    row("server send", lambda r: "%.2f" % r["server"]["sendKbps"])


def compare(a_path: str, b_path: str):
    a, b = json.load(open(a_path)), json.load(open(b_path))
    print("%s -> %s" % (a["tag"], b["tag"]))
    for n in SCENES:
        if n not in a["scenes"] or n not in b["scenes"]:
            continue
        ca, cb = a["scenes"][n].get("client", {}), b["scenes"][n].get("client", {})
        if not ca or not cb:
            continue
        print("\n%s" % n)

        def show(label: str, x: float, y: float, unit: str = ""):
            change = "" if x == 0 else "  (%+.0f%%)" % (100 * (y - x) / x)
            print("  %-22s %10.3f -> %10.3f %s%s" % (label, x, y, unit, change))

        show("script mean", ca["scriptMs"][0], cb["scriptMs"][0], "ms")
        show("script p95", ca["scriptMs"][2], cb["scriptMs"][2], "ms")
        # Only the systems both runs timed: a build that doesn't time something (the map's water, before 2026-11-09)
        # would otherwise look cheaper by it.
        both = sorted(set(ca["slots"]) & set(cb["slots"]))
        only = sorted(set(ca["slots"]) ^ set(cb["slots"]))
        show("timed by both, mean", sum(ca["slots"][k][0] for k in both), sum(cb["slots"][k][0] for k in both), "ms")
        if only:
            print("  (timed by one run only: %s)" % ", ".join(only))
        show("frame p50", ca["frameMs"][1], cb["frameMs"][1], "ms")
        show("frame p95", ca["frameMs"][2], cb["frameMs"][2], "ms")
        show("frame p99", ca["frameMs"][3], cb["frameMs"][3], "ms")
        show("alloc", ca["allocKbps"], cb["allocKbps"], "KB/s")
        show("lua heap", ca["heapKb"] / 1024, cb["heapKb"] / 1024, "MB")
        show("draw calls", ca["drawn"]["drawcalls"], cb["drawn"]["drawcalls"])
        show("triangles", ca["drawn"]["triangles"], cb["drawn"]["triangles"])
        ea, eb = ca.get("engineNet") or {}, cb.get("engineNet") or {}
        if ea and eb:
            show("recv", ea["recvKbps"], eb["recvKbps"], "KB/s")
            show("recv, physics", ea["physicsKbps"], eb["physicsKbps"], "KB/s")
        names = sorted(set(ca["slots"]) | set(cb["slots"]),
                       key=lambda k: -max(ca["slots"].get(k, [0])[0], cb["slots"].get(k, [0])[0]))
        for k in names:
            x, y = ca["slots"].get(k, [0])[0], cb["slots"].get(k, [0])[0]
            if max(x, y) >= 0.002:
                show(" " + k, x, y, "ms")
        sa, sb = a["scenes"][n].get("server", {}), b["scenes"][n].get("server", {})
        if sa.get("frames") and sb.get("frames"):
            show("server script", sa["scriptMs"][0], sb["scriptMs"][0], "ms")
            show("server send", sa["sendKbps"], sb["sendKbps"], "KB/s")


def parse(argv: list[str]) -> dict:
    args = {"tag": time.strftime("run-%H%M%S"), "interpreted": False, "bots": 19, "seconds": 8.0, "settle": 5.0,
            "scenes": list(SCENES), "shot": True, "panel": False, "quality": None, "scene": "bots", "fps": None}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--tag":
            args["tag"] = argv[i + 1]; i += 1
        elif a == "--interpreted":
            args["interpreted"] = True
        elif a == "--bots":
            args["bots"] = int(argv[i + 1]); i += 1
        elif a == "--seconds":
            args["seconds"] = float(argv[i + 1]); i += 1
        elif a == "--settle":
            args["settle"] = float(argv[i + 1]); i += 1
        elif a == "--scenes":
            args["scenes"] = argv[i + 1].split(","); i += 1
        elif a == "--scene":
            args["scene"] = argv[i + 1]; i += 1
        elif a == "--no-shot":
            args["shot"] = False
        elif a == "--panel":
            args["panel"] = True
        elif a == "--quality":
            args["quality"] = int(argv[i + 1]); i += 1
        elif a == "--fps":
            args["fps"] = float(argv[i + 1]); i += 1
        else:
            raise SystemExit("unknown option " + a)
        i += 1
    return args


def probe_on(s: Studio, args: dict):
    quality = "nil" if args["quality"] is None else str(args["quality"])
    print(s.run('workspace:SetAttribute("PerfProbe", true) workspace:SetAttribute("DevQuality", %s) '
                'return "probe on, quality %s"' % (quality, quality)), flush=True)
    if args["interpreted"]:
        print(s.run(STRIP), flush=True)


def probe_off(s: Studio, args: dict):
    time.sleep(2)
    if args["interpreted"]:
        print(s.run(UNSTRIP), flush=True)
    print(s.run('workspace:SetAttribute("PerfProbe", nil) workspace:SetAttribute("DevQuality", nil) '
                'return "probe off"'), flush=True)


def main(argv: list[str]):
    command = argv[0] if argv else "run"
    if command == "compare":
        compare(argv[1], argv[2])
        return
    if command == "restore":
        with Studio() as s:
            print(s.run(UNSTRIP))
            print(s.run('workspace:SetAttribute("PerfProbe", nil) workspace:SetAttribute("DevQuality", nil) '
                        'return "probe off"'))
        return
    args = parse(argv[1:] if command in ("run", "profile") else argv)
    os.makedirs(OUT, exist_ok=True)
    if command == "profile":
        with Studio() as s:
            d = Driver(s)
            probe_on(s, args)
            print(s.play(True), flush=True)
            try:
                data, frames = profile(s, d, args)
            finally:
                print(s.play(False), flush=True)
                probe_off(s, args)
        path = os.path.join(OUT, "profile-%s.json" % args["tag"])
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        print("wrote %s (%d bytes, %d frames): python tools/profile_report.py %s --frames %d"
              % (path, len(data), frames, path, frames))
        return
    with Studio() as s:
        d = Driver(s)
        probe_on(s, args)
        print(s.play(True), flush=True)
        try:
            scenes = run(s, d, args)
        finally:
            print(s.play(False), flush=True)
            probe_off(s, args)
    errors = scenes.pop("errors", [])
    out = {"tag": args["tag"], "when": time.strftime("%Y-%m-%d %H:%M"), "interpreted": args["interpreted"],
           "bots": args["bots"], "seconds": args["seconds"], "quality": args["quality"], "fps": args["fps"],
           "scenes": scenes, "errors": errors}
    path = os.path.join(OUT, args["tag"] + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    table(out)
    print("\nwrote " + path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
