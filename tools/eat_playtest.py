"""Plays the game in Studio and checks eating and growing (wiki/systems/eating-and-bites.md, growth.md, hunters.md):
suction eats small prey, growth rises and resizes the shark, hunger shrinks it, prey above it is held and torn, hunters
appear and hit, a hit at the base kills, and prey too small to notice isn't drawn. On a map that lays
out no life (the test tank), it spawns the prey it needs first. Screenshots go to tools/shots/, and each check prints
PASS or FAIL. Play stops at the end.

    python tools/eat_playtest.py           the window named like SE_STUDIO_NAME (default SharkEvolution)
    python tools/eat_playtest.py Place1    the map prototype's place, with the game installed (prototypes/map/tools/game.py)

The test runs in its own script VMs, so it drives the game through instances: the Swim context's actions
(InputAction:Fire), the dev panel's and the spawner's attribute commands (DevTeleportCommand, DevEatCommand,
DevSpawnCommand, DevJunkPacketCommand), which they send over the game's Blink events, the attributes of the server's
ServerStorage.DevEatQuery, and the Debug* attributes the game writes in Studio. Since Studio's 2026-11-04 update its MCP
can't invoke Bindables, require modules or fire remotes, so attributes are the way in.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from studio import Studio, script_errors  # noqa: E402

SHOTS = os.path.join(HERE, "shots")
ME = 'game:GetService("Players").LocalPlayer'
MOUTHFUL = 0.08  # the most growth one S prey gives a lemon shark at its base (a squid gives 0.067)
# The Swim context lives under the game's client script: Client in the game's place, SharkClient in Place1.
SWIM = (
    '(function() for _, c in %s.PlayerScripts:GetChildren() do local s = c:FindFirstChild("Swim") '
    'if s then return s end end end)()' % ME
)

# Writes the widest the drawn shark's jaw has opened, in degrees, to an attribute, every frame.
JAW_WATCH = """
local p = %s
local RS = game:GetService("RunService")
local widest = 0
p:SetAttribute("DebugJawWidest", 0)
RS:UnbindFromRenderStep("JawWatch")
RS:BindToRenderStep("JawWatch", Enum.RenderPriority.Last.Value + 1, function()
	local looks = workspace:FindFirstChild("SharkLooks")
	if not looks then return end
	for _, m in looks:GetChildren() do
		local jaw = m:FindFirstChild("Jaw", true)
		if jaw and jaw:IsA("Bone") then
			local _, angle = jaw.Transform:ToAxisAngle()
			local was = p:GetAttribute("DebugJawWidest") or 0
			if math.deg(angle) > was then p:SetAttribute("DebugJawWidest", math.deg(angle)) end
			return
		end
	end
end)
return "watching"
""" % ME

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = ""):
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + ("  (" + detail + ")" if detail else ""), flush=True)


def payload(text: str):
    start = text.find("{")
    if start < 0:
        return None
    try:
        return json.loads(text[start : text.rfind("}") + 1])
    except ValueError:
        return None


class Driver:
    def __init__(self, s: Studio):
        self.s = s
        self.user_id = 0

    def client(self, code: str) -> str:
        return self.s.run(code, "Client")

    def server(self, code: str) -> str:
        return self.s.run(code, "Server")

    def fire(self, action: str, value: str):
        self.client("%s.%s:Fire(%s)" % (SWIM, action, value))

    def teleport_to(self, x: float, y: float, z: float):
        self.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
                    % (ME, x, y, z, x, y, z - 1))

    def mine(self) -> dict:
        """The shark's attributes and the Debug* counters."""
        return payload(self.client("""
local p = %s
local H = game:GetService("HttpService")
local out = {}
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then
		for _, k in {"Length", "Growth", "EatClass", "BaseClass", "Hungry"} do out[k] = m:GetAttribute(k) end
		local r = m:FindFirstChild("Root")
		if r then out.rootZ = r.Size.Z; out.pos = {r.Position.X, r.Position.Y, r.Position.Z} end
	end
end
for k, v in p:GetAttributes() do if string.sub(k, 1, 5) == "Debug" and type(v) == "number" then out[k] = v end end
out.userId = p.UserId
return H:JSONEncode(out)""" % ME)) or {}

    def ask(self, fields: str) -> dict:
        """Asks the server's ServerStorage.DevEatQuery and waits for its answer. `fields` is Luau that fills the table `ask`."""
        self.asked = getattr(self, "asked", 0) + 1
        return payload(self.server("""
local H = game:GetService("HttpService")
local query = game:GetService("ServerStorage"):FindFirstChild("DevEatQuery")
if not query then return "{}" end
local ask = { id = %d }
%s
query:SetAttribute("Ask", H:JSONEncode(ask))
for _ = 1, 120 do
	local reply = query:GetAttribute("Answer")
	if reply and H:JSONDecode(reply).id == ask.id then return reply end
	task.wait()
end
return "{}" """ % (self.asked, fields))) or {}

    def state(self) -> dict:
        return self.ask('ask.action, ask.userId = "state", %d' % self.user_id)

    def nearest(self, max_class: int, species: str | None = None) -> dict | None:
        found = self.ask("""
local at = Vector3.zero
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == %d and m.PrimaryPart then at = m.PrimaryPart.Position end
end
ask.action, ask.at, ask.maxClass, ask.species = "nearest", { at.X, at.Y, at.Z }, %d, %s""" % (
            self.user_id, max_class, json.dumps(species) if species else "nil"))
        return found if "x" in found else None

    def teleport_behind(self, fish: dict, back: float):
        """Puts the shark `back` studs behind the fish (along -Z from it), facing it."""
        x, y, z = fish["x"], fish["y"], fish["z"]
        self.client(
            '%s:SetAttribute("DevTeleportCommand", '
            "CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))" % (ME, x, y, z + back, x, y, z)
        )

    def spawn(self, command: str):
        """A spawner command: "sardine 3", "hunter barracuda 1" or "clear". The nonce lets the same command repeat."""
        self.nonce = getattr(self, "nonce", 0) + 1
        self.client('%s:SetAttribute("DevSpawnCommand", "%s #%d")' % (ME, command, self.nonce))

    def dev(self, action: str, value: str = ""):
        """A dev panel command: ("growth", "0.75") or ("hunter",). The nonce lets the same command repeat."""
        self.nonce = getattr(self, "nonce", 0) + 1
        self.client('%s:SetAttribute("DevEatCommand", "%s %s #%d")' % (ME, action, value, self.nonce))

    def shot(self, name: str):
        try:
            print("  shot", self.s.shot(os.path.join(SHOTS, name + ".png")), flush=True)
        except Exception as e:  # noqa: BLE001
            print("  shot failed", name, e)

    def side_shot(self, name: str, at_hunter: bool = False):
        """A shot from beside the shark (or between it and the nearest hunter), overriding the chase camera."""
        self.client("""
local p = %s
local RS = game:GetService("RunService")
RS:BindToRenderStep("EatTestCam", Enum.RenderPriority.Last.Value + 1, function()
	local root
	for _, m in workspace.Sharks:GetChildren() do
		if m:GetAttribute("OwnerUserId") == p.UserId then root = m:FindFirstChild("Root") end
	end
	if not root then return end
	local L = root.Size.Z / 0.9
	local cf = root.CFrame
	local target = cf.Position + cf.LookVector * (0.35 * L)
	local hunters = workspace:FindFirstChild("HunterLooks")
	if %s and hunters and #hunters:GetChildren() > 0 then
		local h = hunters:GetChildren()[1]
		target = (cf.Position + h.Position) / 2
		local span = (h.Position - cf.Position).Magnitude
		workspace.CurrentCamera.CFrame = CFrame.lookAt(target + cf.RightVector * (span * 0.9 + L) + Vector3.yAxis * (0.3 * L), target)
	else
		workspace.CurrentCamera.CFrame = CFrame.lookAt(target + cf.RightVector * (1.4 * L) + Vector3.yAxis * (0.25 * L), target)
	end
end)""" % (ME, "true" if at_hunter else "false"))
        time.sleep(0.3)
        self.shot(name)
        self.client('game:GetService("RunService"):UnbindFromRenderStep("EatTestCam")')


def wait_until(fn, timeout: float, every: float = 0.5):
    end = time.time() + timeout
    last = None
    while time.time() < end:
        last = fn()
        if last:
            return last
        time.sleep(every)
    return last


def main(argv: list[str]):
    name = argv[0] if argv else None
    with (Studio(name) if name else Studio()) as s:
        d = Driver(s)
        print(s.play(True), flush=True)
        try:
            run(s, d)
        finally:
            print(s.play(False), flush=True)
    failed = [r for r in results if not r[1]]
    print("\n%d passed, %d failed" % (len(results) - len(failed), len(failed)))


def run(s: Studio, d: Driver):
    me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("EatClass") else None)(d.mine()), 40, 1)
    check("the shark arrives with growth attributes", bool(me), json.dumps(me)[:200])
    if not me:
        print(s.console()[-3000:])
        return
    d.user_id = me["userId"]
    base_length = me["Length"]
    console = s.console()
    fish_line = [line for line in console.splitlines() if line.startswith("FISH|")]
    schools = int(fish_line[-1].split("schools=")[1].split("|")[0]) if fish_line else -1
    if schools == 0:
        # A map that lays out no life (the test tank): the spawner adds the prey the checks below need.
        for command in ("reef-fish 3", "shrimp-swarm 2", "sardine 2", "barracuda 3", "stingray 2"):
            d.spawn(command)
            time.sleep(0.4)
        spawned = wait_until(lambda: (d.nearest(3, "barracuda") and d.nearest(0)) or None, 15, 1)
        said = d.client('return tostring(%s:GetAttribute("DevSpawned"))' % ME).strip()
        check("an empty map gets its prey from the spawner", bool(spawned), said)
    else:
        check("more schools, with shrimp swarms", bool(fish_line) and "shrimp-swarm=" in fish_line[-1] and schools > 75,
              fish_line[-1] if fish_line else "no FISH line")
    time.sleep(2)

    # 1. Suction: put the mouth on the nearest small prey a shark at its base can eat; it goes in on its own.
    eaten = 0
    for attempt in range(6):
        fish = d.nearest(0)  # below S: what any shark swallows
        if not fish:
            break
        d.teleport_behind(fish, base_length * 0.3)
        time.sleep(1.2)
        eaten = d.mine().get("DebugEaten", 0)
        if eaten >= 2:
            break
    after = d.mine()
    check("suction eats small prey", eaten >= 1, "eaten %s, rejected %s" % (eaten, after.get("DebugRejected", 0)))
    check("eating grows the shark", after.get("Growth", 0) > 0, "growth %s" % after.get("Growth"))
    d.shot("eat_01_suction")

    # 2. Growth: set three quarters of the way; the shark is two classes up and resized. Out in the open Abyss, where
    # nothing near is food, so a grown shark can't eat on and grow past it. Whatever it got hold of above comes along in its
    # jaws and goes on feeding it, so it has to be done with that first.
    wait_until(lambda: not d.state().get("held") or None, 12, 0.3)
    d.teleport_to(0, -300, -2000)
    time.sleep(1.0)
    d.dev("growth", "0.75")
    time.sleep(3.0)  # the body eases to the new length: about 90% there in a second, all there in about 2.5 s
    grown = d.mine()
    want = base_length * 3 ** (round(0.75 * 28) / 28)
    check("growth resizes the shark", abs(grown.get("Length", 0) - want) < 0.05 * want
          and abs(grown.get("rootZ", 0) - 0.9 * grown.get("Length", 0)) < 0.1,
          "length %.2f (want %.2f), root %.2f" % (grown.get("Length", 0), want, grown.get("rootZ", 0)))
    check("two size classes up at 2.12x", grown.get("EatClass") == grown.get("BaseClass", 1) + 2,
          "class %s base %s" % (grown.get("EatClass"), grown.get("BaseClass")))
    d.shot("eat_02_grown")

    # 3. Hunger: with nothing eaten for a few seconds, it shrinks. Out in the open Abyss, where nothing near is food
    # for an L shark, so it can't eat by itself.
    d.teleport_to(0, -300, -2000)
    d.dev("growth", "0.75")
    time.sleep(0.5)
    g0 = d.mine().get("Growth", 0)
    time.sleep(6)
    hungry = d.mine()
    check("hunger shrinks it", hungry.get("Hungry") is True and hungry.get("Growth", 1) < g0 - 0.01,
          "growth %.3f -> %.3f, hungry %s" % (g0, hungry.get("Growth", 0), hungry.get("Hungry")))

    # 4. A fight: at its base, a starter holds on to a barracuda, a category up, and a bite comes away by itself. The rest
    # of what bites do is in tools/bite_playtest.py.
    d.dev("growth", "0")
    time.sleep(0.5)
    target = None
    for species in ("barracuda", "stingray"):
        target = d.nearest(3, species)
        if target:
            break
    if not target:
        check("a barracuda or stingray to hold", False, "none in the server")
    else:
        length = d.mine().get("Length", 8)
        before = d.mine()
        held = False
        for _ in range(6):
            found = d.nearest(3, target["species"]) or target
            d.teleport_behind(found, length * 0.5)
            end = time.time() + 1
            while time.time() < end and not held:
                held = bool(d.state().get("held"))
                time.sleep(0.05)
            if held:
                break
        grabbed = d.mine()
        check("it grabs prey above it by itself", grabbed.get("DebugGrabbed", 0) > before.get("DebugGrabbed", 0) and held,
              "%s, grabbed %s, held %s" % (target["species"], grabbed.get("DebugGrabbed", 0), held))
        d.side_shot("eat_03_held")
        tore = wait_until(lambda: d.mine().get("DebugTore", 0) > before.get("DebugTore", 0) or None, 5, 0.2)
        check("and tears a bite off by itself", bool(tore), "tore %s" % d.mine().get("DebugTore", 0))
        wait_until(lambda: not d.state().get("held") or None, 10, 0.3)
    d.dev("growth", "0.75")
    time.sleep(0.5)

    # 5. Hunters: two are sent now, out in open water with nothing else to eat (a grown shark eats prey round it, and
    # can eat a lone barracuda hunter); they're drawn, come, and bite.
    d.teleport_to(0, -60, -2000)
    time.sleep(1)
    d.dev("growth", "0.75")
    for _ in range(2):
        d.dev("hunter")
    time.sleep(1.5)
    st = d.state()
    drawn = d.client('return #workspace.HunterLooks:GetChildren()')
    time.sleep(3)
    d.side_shot("eat_04a_hunter_side", at_hunter=True)
    check("a hunter appears for a grown shark", st.get("hunters", 0) >= 1 and drawn.strip().endswith(("1", "2", "3", "4", "5")),
          "server %s, drawn %s" % (st.get("hunters"), drawn.strip()))
    before = d.mine()
    hit = wait_until(lambda: d.mine().get("DebugHurt", 0) > before.get("DebugHurt", 0) or None, 25, 1)
    after = d.mine()
    check("the hunter bites and takes growth", bool(hit) and after.get("Growth", 1) < before.get("Growth", 0),
          "growth %.3f -> %.3f" % (before.get("Growth", 0), after.get("Growth", 0)))
    d.shot("eat_04_hunter")

    # 6. Death: almost at the base, the next hit kills, and the shark starts again, back at the start. It can eat what
    # swims there at once, so its growth is at most what it has eaten since: none eaten, none grown.
    d.dev("growth", "0.02")
    eaten = d.mine().get("DebugEaten", 0)
    torn = sum(d.mine().get(k, 0) for k in ("DebugTore", "DebugNicked"))
    for _ in range(2):
        d.dev("hunter")

    # Hunger would take that little growth before a hunter got there, and a hunter gives up on a shark at its base: keep
    # it topped up until the kill (a hunter that has hold of a shark takes a bite's time to tear).
    def kill_seen():
        if d.mine().get("DebugKilled", 0) > before.get("DebugKilled", 0):
            return True
        d.dev("growth", "0.02")
        return None

    killed = wait_until(kill_seen, 30, 1)
    dead = d.mine()
    ate = dead.get("DebugEaten", 0) - eaten
    back = abs(dead.get("pos", [0, 0, -2000])[2] + 2000) > 1000
    # (A top-up sent in the instant before the kill can land just after it, so the shark may have that much again. And
    # back at the start its jaws go on working: what it eats there feeds it, and so does a piece torn off something
    # bigger, which is worth more than a mouthful.)
    bit = sum(dead.get(k, 0) for k in ("DebugTore", "DebugNicked")) - torn
    check("a hit bigger than the growth left kills, and the shark starts over",
          bool(killed) and back and (dead.get("Growth", 1) <= 0.02 + MOUTHFUL * ate or bit > 0),
          "killed %s, back at the start %s, growth %s, %s eaten and %s bitten there"
          % (dead.get("DebugKilled", 0), back, dead.get("Growth"), ate, bit))
    d.shot("eat_05_killed")

    # 7. Too small to notice: at full growth, shrimp swarms aren't drawn.
    d.dev("growth", "1")

    # (growth eases in, so a swarm in view goes as the shark passes the size that ignores it: watched for a while)
    def shrimp_drawn():
        return d.client("""local n = 0
for _, c in workspace.FishLooks:GetChildren() do if c.Name == "shrimp-swarm" and c.Transparency < 1 then n += 1 end end
return n""").strip().split()[-1]

    time.sleep(1.0)
    gone = wait_until(lambda: shrimp_drawn() == "0" or None, 6, 0.5)
    check("prey too small to notice isn't drawn", bool(gone), "shrimp drawn: %s, length %s" % (shrimp_drawn(), d.mine().get("Length")))
    d.shot("eat_06_full")

    # The guard in front of Blink's decoder: nothing the game sent was dropped; junk fired at the remote is.
    dropped = d.client("return tostring(%s:GetAttribute(\"NetDropped\"))" % ME).strip().split()[-1]
    check("the guard dropped none of the game's packets", dropped == "nil", "NetDropped %s" % dropped)
    d.client('%s:SetAttribute("DevJunkPacketCommand", os.clock())' % ME)
    time.sleep(1.0)
    dropped = d.client("return tostring(%s:GetAttribute(\"NetDropped\"))" % ME).strip().split()[-1]
    check("an oversized packet is dropped before Blink decodes it", dropped == "1", "NetDropped %s" % dropped)
    # A burst of junk: every packet is counted, but the attribute (which goes to every client) is written at most once
    # a second (NetConfig.TELL_EVERY), so the burst shows once its second is up, with the count exact.
    d.client('local p = %s for i = 1, 5 do p:SetAttribute("DevJunkPacketCommand", os.clock() + i) end' % ME)
    time.sleep(0.3)
    soon = d.client("return tostring(%s:GetAttribute(\"NetDropped\"))" % ME).strip().split()[-1]
    time.sleep(1.3)
    later = d.client("return tostring(%s:GetAttribute(\"NetDropped\"))" % ME).strip().split()[-1]
    check("a burst of junk is counted to the last packet, and told once its second is up",
          soon in ("1", "2") and later == "6", "NetDropped %s at once, %s after the second" % (soon, later))

    # Every eat bites, even prey that's tiny next to a grown shark: its jaw bone opens as it eats. A reef fish is less than a
    # tenth of a shark at growth 0.6, which used to go down with no bite. On a cleared sea, so it eats only what's asked.
    d.spawn("clear")
    time.sleep(0.6)
    wait_until(lambda: not d.state().get("held") or None, 12, 0.3)
    d.teleport_to(0, -30, -100)
    time.sleep(0.5)
    d.dev("growth", "0.6")
    time.sleep(2.5)
    d.client(JAW_WATCH)
    time.sleep(0.6)
    resting = float(d.client('return tostring(%s:GetAttribute("DebugJawWidest"))' % ME).strip() or 0)
    d.client('%s:SetAttribute("DebugJawWidest", 0)' % ME)
    before_eat = d.mine().get("DebugEaten", 0)
    length_now = d.mine().get("Length", base_length)
    d.spawn("reef-fish 2")
    fish = wait_until(lambda: d.nearest(0, "reef-fish"), 8, 0.5)
    ate = False
    for attempt in range(6):
        fish = d.nearest(0, "reef-fish")
        if not fish:
            break
        d.teleport_behind(fish, length_now * 0.3)
        time.sleep(1.0)
        if d.mine().get("DebugEaten", 0) > before_eat:
            ate = True
            break
    widest = float(d.client('return tostring(%s:GetAttribute("DebugJawWidest"))' % ME).strip() or 0)
    d.client('game:GetService("RunService"):UnbindFromRenderStep("JawWatch")')
    check("it bites as it eats, even prey tiny next to it", ate and widest > 2 * resting and widest > 12,
          "ate %s, jaw %.0f degrees at most against %.0f swimming, at %.1f studs" % (ate, widest, resting, length_now))

    errors = script_errors(s.console())
    check("no script errors", not errors, " | ".join(errors[:4]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
