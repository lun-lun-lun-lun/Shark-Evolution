"""Plays the game and checks breaking things (wiki/systems/destruction.md): a soft bump does nothing, a harder one
knocks pieces off and throws the shark back, a dash goes right through, the loose pieces lie where the server has
them and go down when the mouth reaches them, eating every piece of a thing counts as a whole one, and a broken thing
is put back whole; and what a client makes to show a break is unmade: nothing runs each frame for pieces at rest, they
fade and go on a timer, a thing's parts are read only once the nose is at it and let go when it's whole and idle, and a
vehicle's spare bodies go. Each check prints PASS or FAIL. Play stops at the end.

    python tools/offline.py break_playtest.py          offline, in the dev world: its hoops and crates
    python tools/offline.py break_playtest.py --map    offline, on the saved place's map: its props, gathered into things
    python tools/break_playtest.py Test1               in Studio, on whichever the open place has

It drives the game like tools/eat_playtest.py: the Swim context's actions, the dev panel's DevTeleportCommand, the
Debug attributes the game writes in Studio, and the server's ServerStorage.DevBreakQuery (BreakService).
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eat_playtest import ME, Driver, check, payload, results, wait_until  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

READ = """local p = %s
local out = {}
for k, v in p:GetAttributes() do
	if string.sub(k, 1, 5) == "Debug" then
		if typeof(v) == "Vector3" then v = {v.X, v.Y, v.Z} end
		out[k] = v
	end
end
local cam = workspace.CurrentCamera.CFrame
out.CamLook = {cam.LookVector.X, cam.LookVector.Y, cam.LookVector.Z}
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then
		out.Length = m:GetAttribute("Length")
		out.Growth = m:GetAttribute("Growth")
	end
end
return game:GetService("HttpService"):JSONEncode(out)""" % ME

# What this client shows of thing %d: how many of its parts stop a shark, how many are hidden, and how many are
# part-way faded.
SHOWN = """local CS = game:GetService("CollectionService")
local out = { found = false }
for _, m in CS:GetTagged("Breakable") do
	if m:GetAttribute("BreakId") == %d then
		out.found = true
		out.parts, out.solid, out.hidden, out.hiddenSolid, out.fading = 0, 0, 0, 0, 0
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				out.parts += 1
				if d.CanCollide then out.solid += 1 end
				if d.LocalTransparencyModifier >= 1 then out.hidden += 1 end
				if d.LocalTransparencyModifier > 0 and d.LocalTransparencyModifier < 1 then out.fading += 1 end
				if d.LocalTransparencyModifier >= 1 and d.CanCollide then out.hiddenSolid += 1 end
			end
		end
	end
end
return game:GetService("HttpService"):JSONEncode(out)"""


class Breaker(Driver):
    def read(self) -> dict:
        return payload(self.client(READ)) or {}

    def query(self, fields: str) -> dict:
        """Asks the server's ServerStorage.DevBreakQuery. `fields` is Luau that fills the table `ask`."""
        self.asked = getattr(self, "asked", 0) + 1
        return payload(self.server("""
local H = game:GetService("HttpService")
local query = game:GetService("ServerStorage"):FindFirstChild("DevBreakQuery")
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

    def nearest(self, kind: str | None, at: tuple | None = None, run: float | None = None) -> dict | None:
        """The nearest whole thing of a kind; with `run`, one with that many clear studs to swim north at it."""
        at = at or tuple(self.read().get("DebugPosition") or (0, 0, 0))
        found = self.query('ask.action, ask.at, ask.kind, ask.run = "nearest", { %f, %f, %f }, %s, %s'
                           % (at[0], at[1], at[2], json.dumps(kind) if kind else "nil", run if run else "nil"))
        return found if "thing" in found else None

    def fish_near(self, species: str, at: tuple, ahead: float = 0) -> dict | None:
        """The live fish of a species, still in its school, nearest a point: { x, y, z, school, index }. With `ahead`,
        where each will be that many seconds from now."""
        found = self.ask('ask.action, ask.at, ask.maxClass, ask.species, ask.ahead = "nearest", { %f, %f, %f }, 99, "%s", %f'
                         % (at[0], at[1], at[2], species, ahead))
        return found if "x" in found else None

    def giant_gap(self, at: tuple) -> float:
        """How far the nearest giant (eat class 6 up: what a megalodon bites at rather than swallows) is from a point."""
        found = self.ask('ask.action, ask.at, ask.maxClass, ask.minClass = "nearest", { %f, %f, %f }, 99, 6' % at)
        return math.dist(at, (found["x"], found["y"], found["z"])) if "x" in found else math.inf

    def state(self, thing: int) -> dict:
        return self.query('ask.action, ask.thing = "state", %d' % thing)

    def shown(self, thing: int) -> dict:
        return payload(self.client(SHOWN % thing)) or {}

    def place(self, at: tuple, toward: tuple):
        self.client('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)))'
                    % (ME, *at, *toward))

    def run_at(self, aim: tuple, back: float, stick: float, boost: bool, seconds: float, way: tuple = (0, 0, -1)):
        """Starts `back` studs short of `aim`, on the line the camera looks along, and swims at it, heading `way`
        (north unless told)."""
        self.fire("Move", "Vector2.new(0, 0)")
        self.fire("Boost", "false")
        # Where the camera looks once the shark faces that way from there: the stick swims along that.
        first = tuple(aim[k] - way[k] * back for k in range(3))
        self.place(first, aim)
        time.sleep(0.7)
        look = self.read().get("CamLook") or way
        start = (aim[0] - look[0] * back, aim[1] - look[1] * back, aim[2] - look[2] * back)
        self.place(start, tuple(start[k] + way[k] for k in range(3)))
        time.sleep(0.7)
        self.fire("Move", "Vector2.new(0, %f)" % stick)
        if boost:
            self.fire("Boost", "true")
        time.sleep(seconds)
        self.fire("Boost", "false")
        self.fire("Move", "Vector2.new(0, 0)")


def look_at(d: Breaker, name: str, at: tuple, away: tuple = (16, 6, 22)):
    """A shot of a spot in the world from `away` of it, overriding the chase camera for a moment."""
    d.client("""game:GetService("RunService"):BindToRenderStep("BreakTestCam", Enum.RenderPriority.Last.Value + 1, function()
	local at = Vector3.new(%f, %f, %f)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(at + Vector3.new(%f, %f, %f), at)
end)""" % (*at, *away))
    time.sleep(0.15)
    d.shot(name)
    d.client('game:GetService("RunService"):UnbindFromRenderStep("BreakTestCam")')


def bits(mask: int) -> int:
    return bin(int(mask)).count("1")


def eat_all(d: Breaker, thing: int, length: float, tries: int = 60) -> int:
    """Puts the mouth on each loose piece of a thing in turn until none is left. Returns how many were left."""
    left = 0
    for _ in range(tries):
        state = d.state(thing)
        pieces = state.get("pieces") or []
        left = len(pieces)
        if not pieces:
            break
        p = pieces[0]
        # The mouth is 0.42 lengths ahead of the root: the root goes that far behind the piece, facing it.
        d.place((p["x"], p["y"], p["z"] + 0.42 * length + 0.3), (p["x"], p["y"], p["z"]))
        time.sleep(0.45)
    return left


def at_rest(d: Breaker):
    """Loose pieces that have come to rest cost nothing a frame (since 2026-11-21): the frame handler is for pieces on
    the move, and a timer waits for the next one at rest that's due a look."""
    r = wait_until(lambda: (lambda r: r if r.get("DebugDebrisMoving") == 0 else None)(d.read()), 12, 0.25) or d.read()
    check("with its pieces at rest nothing runs each frame for them: a timer waits for the next due a look",
          r.get("DebugDebris", 0) >= 1 and r.get("DebugDebrisMoving") == 0 and r.get("DebugBreakFrames") is False
          and r.get("DebugBreakTimers", 0) >= 1,
          "loose pieces shown %s, on the move %s, frame handler %s, timers %s"
          % (r.get("DebugDebris"), r.get("DebugDebrisMoving"), r.get("DebugBreakFrames"), r.get("DebugBreakTimers")))


def let_go(d: Breaker):
    """With everything whole again, what the client made to show it broken is unmade: no piece shown, no timer, no
    frame handler, nothing remembered by a thing's id, and (once nothing has asked about them for FishConfig.POOL_IDLE
    seconds) no thing's parts kept read."""
    r = wait_until(lambda: (lambda r: r if r.get("DebugBreakDetails") == 0 else None)(d.read()), 55, 1) or d.read()
    check("with everything whole and left alone, what the client made to show it broken is let go",
          r.get("DebugBreakDetails") == 0 and r.get("DebugDebris") == 0 and r.get("DebugBreakTimers") == 0
          and r.get("DebugBreakFrames") is False and r.get("DebugBreakStates") == 0,
          "things read %s, pieces shown %s, timers %s, frame handler %s, things remembered %s"
          % (r.get("DebugBreakDetails"), r.get("DebugDebris"), r.get("DebugBreakTimers"), r.get("DebugBreakFrames"),
             r.get("DebugBreakStates")))


def others_crash(d: Breaker, thing: dict):
    """Someone else's crash: the server breaks a whole thing as nobody here, and this client plays its dust and its
    sound (Breaking's hook on BreakLooks.onBroke, which went missing once with every check passing). Whole again
    after."""
    before = d.read().get("DebugOthersBroke") or 0
    knocked = d.query('ask.action, ask.thing = "knock", %d' % thing["thing"])
    time.sleep(0.6)
    after = d.read().get("DebugOthersBroke") or 0
    check("someone else's crash plays its dust and sound here", bool(knocked.get("off")) and after == before + 1,
          "knocked off %s, heard %s, then %s" % (knocked.get("off"), before, after))
    d.query('ask.action = "repair"')
    time.sleep(0.5)


def put_away(d: Breaker):
    """With everything whole again, what the client made to show it broken is put away at once: no piece shown, no
    timer, no frame handler, nothing remembered by a thing's id. (The things' parts it has read are let go only once
    nothing has asked about them for a while: let_go waits for that, on the map.)"""
    time.sleep(0.5)
    r = d.read()
    check("with everything whole again no piece is shown, no timer waits, and nothing is remembered of any thing",
          r.get("DebugDebris") == 0 and r.get("DebugBreakTimers") == 0 and r.get("DebugBreakFrames") is False
          and r.get("DebugBreakStates") == 0,
          "pieces shown %s, timers %s, frame handler %s, things remembered %s"
          % (r.get("DebugDebris"), r.get("DebugBreakTimers"), r.get("DebugBreakFrames"), r.get("DebugBreakStates")))


def fade_away(d: Breaker, target: dict):
    """Pieces nobody eats fade over their last second and a half and go when their time is up, on a timer, with
    nothing looking at them each frame meanwhile; the server lets them go at the same time."""
    aim = tuple(target["centre"])
    d.run_at(aim, 12, 1, True, 0.45)
    hit = time.time()
    # away at once, so none is eaten: back the way it came and up (still under the sea), out of the mouth's reach of
    # what flies on north and sinks
    up = min(aim[1] + 18, -8)
    d.place((aim[0], up, aim[2] + 30), (aim[0], up, aim[2] + 60))
    time.sleep(0.6)
    state = d.state(target["thing"])
    pieces = state.get("pieces") or []
    check("a %s broken and left alone: its pieces lie loose" % target["kind"].replace("_", " "),
          state.get("standing") == 0 and len(pieces) >= 1, "standing %s, loose %d" % (state.get("standing"), len(pieces)))
    if not pieces:
        return
    at_rest(d)
    # (BreakConfig: a piece under PIECE_SMALL 2.5 studs solid lasts PIECE_TIME_SMALL 20 s, a bigger one PIECE_TIME 45)
    life = max(20 if p["size"] < 2.5 else 45 for p in pieces)
    time.sleep(max(life - 2.0 - (time.time() - hit), 0))
    faded, shown = 0, {}
    for _ in range(60):
        shown = d.shown(target["thing"])
        faded = max(faded, shown.get("fading", 0))
        if shown.get("hidden") == shown.get("parts"):
            break
        time.sleep(0.1)
    # (the clock above starts about half a second after the hit, once the dash's calls have returned, so the floor
    # below allows for that: pieces gone more than their fade's own second and a half early are still caught)
    took = time.time() - hit
    state = wait_until(lambda: (lambda st: st if st.get("loose") == 0 else None)(d.state(target["thing"])), 3, 0.25) or {}
    r = d.read()
    check("left alone they fade, then go when their time is up, here and on the server",
          faded >= 1 and shown.get("hidden") == shown.get("parts") and shown.get("hiddenSolid") == 0
          and state.get("loose") == 0 and life - 1.5 <= took <= life + 2.5,
          "parts seen part-way faded %d, shown %s, gone %.1f s after the hit (their time is %d s), the server's loose %s"
          % (faded, json.dumps(shown), took, life, state.get("loose")))
    check("and nothing is left waiting for them", r.get("DebugDebris") == 0 and r.get("DebugBreakTimers") == 0
          and r.get("DebugBreakFrames") is False,
          "pieces shown %s, timers %s, frame handler %s" % (r.get("DebugDebris"), r.get("DebugBreakTimers"),
                                                            r.get("DebugBreakFrames")))
    d.query('ask.action = "repair"')
    time.sleep(0.5)


def dev_world(s: Studio, d: Breaker, length: float):
    before = d.read()

    # 1. A soft bump: too slow to break it, the hoop stands and stops the shark.
    hoop = d.nearest("hoop", (0, -40, -80))
    check("the dev world has hoops that break", bool(hoop), json.dumps(hoop)[:200])
    if not hoop:
        return
    check("nothing is read off a thing's parts before a shark is at it", before.get("DebugBreakDetails", 0) == 0,
          "things read %s" % before.get("DebugBreakDetails"))
    aim = tuple(hoop["aim"])
    d.run_at(aim, 14, 0.6, False, 2.0)
    r = d.read()
    # (offline it's that hoop alone; in Studio's physics the nose may have brushed a neighbour's box on the way)
    check("only what the nose has been at is read: the hoop it met", 1 <= (r.get("DebugBreakDetails") or 0) <= 3,
          "things read %s" % r.get("DebugBreakDetails"))
    state = d.state(hoop["thing"])
    check("a soft bump breaks nothing", state.get("standing") == (1 << hoop["count"]) - 1
          and r.get("DebugBumped", 0) > before.get("DebugBumped", 0) and r.get("DebugRammed", 0) == before.get("DebugRammed", 0),
          "standing %s, bumped %s, rammed %s" % (state.get("standing"), r.get("DebugBumped"), r.get("DebugRammed")))
    check("and the hoop stops the shark", r["DebugPosition"][2] > aim[2] - 1.5,
          "z %.1f, the hoop's at %.1f" % (r["DebugPosition"][2], aim[2]))

    # 2. At a full swim: the blocks in its way come off first, the rest of the ring stands, and the shark goes on
    # through the gap it made (since 2026-11-13: until then it was thrown back, the ring's other blocks being in the
    # same share as the ones in its way), eating what it knocked off as it passes.
    d.run_at(aim, 22, 1, False, 0.9)
    r = d.read()
    state = d.state(hoop["thing"])
    standing, loose = bits(state.get("standing", 0)), bits(state.get("loose", 0))
    check("a swim knocks pieces off and leaves the rest standing", 0 < standing < hoop["count"]
          and standing + loose <= hoop["count"] and r.get("DebugBroke", 0) >= 1,
          "standing %d, loose %d of %d, broke %s" % (standing, loose, hoop["count"], r.get("DebugBroke")))
    check("and the shark goes on through the gap it made", r.get("DebugThrough", 0) > before.get("DebugThrough", 0)
          and r.get("DebugBounced", 0) == before.get("DebugBounced", 0),
          "bounced %s, through %s" % (r.get("DebugBounced"), r.get("DebugThrough")))
    look_at(d, "break_01_dented", tuple(hoop["centre"]))
    shown = d.shown(hoop["thing"])
    # (going on through, the shark swallows pieces as it passes: those it has claimed are hidden here before the
    # server's count says so)
    check("the client shows it: only the standing pieces stop a shark", shown.get("found")
          and shown.get("solid") == standing and shown.get("hidden", -1) <= hoop["count"] - standing,
          "server standing %d, loose %d; client %s" % (standing, loose, json.dumps(shown)))

    # 3. A dash at a fresh hoop: right through it, and on.
    second = d.nearest("hoop")
    check("there's another whole hoop", bool(second))
    if not second:
        return
    aim2 = tuple(second["aim"])
    d.run_at(aim2, 26, 1, True, 0.55)
    look_at(d, "break_02_through", tuple(second["centre"]))
    time.sleep(0.45)
    r = d.read()
    state = d.state(second["thing"])
    check("a dash goes right through", state.get("standing") == 0 and r.get("DebugThrough", 0) >= 1
          and r["DebugPosition"][2] < aim2[2] - 4,
          "standing %s, through %s, z %.1f past %.1f" % (state.get("standing"), r.get("DebugThrough"),
                                                         r["DebugPosition"][2], aim2[2]))
    check("the server didn't refuse a crash", r.get("DebugBreakRejected", 0) == 0, "rejected %s" % r.get("DebugBreakRejected"))
    time.sleep(3)  # its pieces sink to rest
    look_at(d, "break_03_pieces", (second["centre"][0], second["floor"], second["centre"][2]), (10, 8, 16))
    at_rest(d)

    # 4. Its loose pieces lie where the server has them, and go down when the mouth reaches them.
    growth = r.get("Growth") or 0
    state = d.state(second["thing"])
    first = (state.get("pieces") or [{}])[0]
    check("its pieces lie loose, each small enough to eat", bits(state.get("loose", 0)) >= 1
          and first.get("size", 99) <= 0.6 * length, "loose %s, a piece's size %s" % (bits(state.get("loose", 0)), first.get("size")))
    left = eat_all(d, second["thing"], length)
    r = d.read()
    check("the shark eats every loose piece", left == 0 and r.get("DebugPiecesEaten", 0) >= second["count"],
          "left %d, eaten %s, refused %s" % (left, r.get("DebugPiecesEaten"), r.get("DebugPiecesRefused")))
    check("pieces feed it", (r.get("Growth") or 0) > growth, "growth %s -> %s" % (growth, r.get("Growth")))
    wholes = d.query('ask.action, ask.userId = "wholes", %d' % d.user_id).get("wholes") or {}
    check("every piece of it eaten is a whole hoop", r.get("DebugWholes", 0) == 1 and wholes.get("hoop") == 1,
          "wholes %s, the server's %s" % (r.get("DebugWholes"), json.dumps(wholes)))
    shown = d.shown(second["thing"])
    check("and nothing of it is left to see", shown.get("found") and shown.get("hidden") == shown.get("parts")
          and shown.get("solid") == 0, json.dumps(shown))

    # 5. A stack of crates, softer: a swim is enough to go through.
    crate = d.nearest("crate")
    check("the dev world has crates", bool(crate))
    if crate:
        aim3 = tuple(crate["centre"])
        d.run_at(aim3, 20, 1, False, 0.9)
        look_at(d, "break_04_crates", aim3, (12, 5, 16))
        time.sleep(0.7)
        state = d.state(crate["thing"])
        check("a swim goes through a stack of crates", state.get("standing") == 0, "standing %s" % state.get("standing"))

    # 6. Whole again.
    repaired = d.query('ask.action = "repair"').get("repaired")
    time.sleep(0.5)
    state = d.state(hoop["thing"])
    shown = d.shown(second["thing"])
    check("broken things are put back whole", (repaired or 0) >= 2 and state.get("standing") == (1 << hoop["count"]) - 1
          and state.get("loose") == 0 and shown.get("solid") == shown.get("parts") and shown.get("hidden") == 0,
          "repaired %s, standing %s, shown %s" % (repaired, state.get("standing"), json.dumps(shown)))
    others_crash(d, hoop)
    put_away(d)


def on_map(s: Studio, d: Breaker, length: float, line: str):
    # The map's props, gathered from loose parts into things.
    fields = dict(f.split("=") for f in line.split("|")[1:] if "=" in f)
    things, adopted, odd = int(fields.get("things", 0)), int(fields.get("adopted", 0)), int(fields.get("odd", -1))
    check("the map's props are gathered into things", things >= 50 and odd == 0,
          "things %d, gathered %d, with the wrong number of parts %d" % (things, adopted, odd))
    # (since 2026-11-21: read once as the server starts, the tag is taken off every part, so no client is sent it.
    # A map saved before 2026-11-12 has none to begin with: byOrder says how many props were told without it.)
    tagged = d.server("""local n = 0
for _, part in workspace.Map:GetDescendants() do
	if part:IsA("BasePart") and part:GetAttribute("Prop") ~= nil then n += 1 end
end
return "tagged=" .. n""").strip().split("tagged=")[-1]
    check("no prop part keeps its Prop tag once the props are gathered", tagged == "0",
          "%s parts still tagged (%s props told by the order of their parts)" % (tagged, fields.get("byOrder")))
    check("nothing is read off a thing's parts before a shark is at it", d.read().get("DebugBreakDetails", 0) == 0,
          "things read %s" % d.read().get("DebugBreakDetails"))

    # A dash through a coral fan (it stops nothing: sharks swim through it), then its pieces eaten.
    target = None
    for kind in ("coral_fan", "coral_branch", "sponge", "anemone", "seagrass"):
        target = d.nearest(kind, (0, -20, 0))
        if target:
            break
    check("the map has something soft to break", bool(target), json.dumps(target)[:200])
    if not target:
        return
    before = d.read()
    aim = tuple(target["centre"])
    d.run_at(aim, 12, 1, True, 0.45)
    look_at(d, "break_05_coral", aim, (7, 4, 9))
    time.sleep(0.35)
    r = d.read()
    state = d.state(target["thing"])
    check("a dash breaks a %s apart" % target["kind"].replace("_", " "), state.get("standing") == 0
          and r.get("DebugRammed", 0) > before.get("DebugRammed", 0),
          "standing %s, rammed %s, rejected %s" % (state.get("standing"), r.get("DebugRammed"), r.get("DebugBreakRejected")))
    time.sleep(3)
    left = eat_all(d, target["thing"], length)
    r = d.read()
    check("its pieces are eaten", left == 0 and r.get("DebugPiecesEaten", 0) >= 1,
          "left %d, eaten %s, refused %s" % (left, r.get("DebugPiecesEaten"), r.get("DebugPiecesRefused")))
    check("and it counts as a whole one", r.get("DebugWholes", 0) >= 1, "wholes %s" % r.get("DebugWholes"))
    eaten = d.shown(target["thing"])
    check("nothing eaten stops a shark", eaten.get("found") and eaten.get("hiddenSolid", -1) == 0, json.dumps(eaten))

    # Durability: a starter's dash doesn't mark a big rock, which stops it; grown three times as long, it breaks it.
    rock = d.nearest("rock_big", None, 64)
    check("the map has a big rock with open water south of it", bool(rock))
    if rock:
        full = (1 << rock["count"]) - 1
        centre = tuple(rock["centre"])
        before = d.read()
        d.run_at(centre, rock["half"][2] + 26, 1, True, 1.2)
        r = d.read()
        state = d.state(rock["thing"])
        check("a starter's dash doesn't mark a big rock", state.get("standing") == full
              and r.get("DebugBumped", 0) > before.get("DebugBumped", 0),
              "standing %s of %s, bumped %s" % (state.get("standing"), full, r.get("DebugBumped")))
        check("and the rock stops it", r["DebugPosition"][2] > centre[2] - rock["half"][2],
              "z %.1f, the rock's middle at %.1f" % (r["DebugPosition"][2], centre[2]))
        d.dev("growth", "1")
        grown = wait_until(lambda: (lambda m: m if (m.get("Length") or 0) > 2.5 * length else None)(d.mine()), 15, 0.5)
        d.run_at(centre, rock["half"][2] + 60, 1, True, 1.0)
        look_at(d, "break_06_rock", centre, (50, 22, 60))
        time.sleep(0.6)
        look_at(d, "break_07_rock_after", centre, (50, 22, 60))
        state = d.state(rock["thing"])
        check("grown three times as long, its dash breaks the rock", bool(grown) and state.get("standing", full) != full,
              "length %s, standing %s of %s" % ((grown or {}).get("Length"), state.get("standing"), full))
        # Since 2026-11-13 a big rock is cut into blocks as the server starts, so it breaks into pieces, not slabs; and
        # a big piece come to rest stops a shark again (REST_SOLID), once that shark is clear of it, but never one that
        # shark can eat: the grown shark eats these blocks, so only once it's a starter again do they stop it.
        check("a big rock comes apart in many pieces", rock["count"] >= 12, "%d pieces" % rock["count"])
        d.teleport_to(centre[0], centre[1], centre[2] + rock["half"][2] + 90)
        time.sleep(4)
        grown_shown = d.shown(rock["thing"])
        d.dev("growth", "0")
        wait_until(lambda: (lambda m: m if (m.get("Length") or 99) < 1.5 * length else None)(d.mine()), 15, 0.5)
        time.sleep(2)
        shown = d.shown(rock["thing"])
        state = d.state(rock["thing"])
        standing_parts = grown_shown.get("solid", 0)
        check("pieces at rest a shark can eat don't stop it", True if not grown_shown.get("found") else
              grown_shown.get("solid", 0) <= shown.get("solid", 0),
              "grown: client %s" % json.dumps(grown_shown))
        check("nothing of the rock that's hidden stops a shark", shown.get("hiddenSolid", -1) == 0, json.dumps(shown))
        check("its big pieces at rest stop a starter again", shown.get("solid", 0) > standing_parts
              and state.get("loose", 0) != 0,
              "standing %s, loose %s; grown %s, starter %s" % (bits(state.get("standing", 0)), bits(state.get("loose", 0)),
                                                             json.dumps(grown_shown), json.dumps(shown)))
        time.sleep(1)

    repaired = d.query('ask.action = "repair"').get("repaired")
    time.sleep(0.5)
    state = d.state(target["thing"])
    check("broken things are put back whole", (repaired or 0) >= 1 and state.get("standing") == (1 << target["count"]) - 1,
          "repaired %s, standing %s" % (repaired, state.get("standing")))
    others_crash(d, target)
    fade_away(d, target)
    let_go(d)


# What this client draws wrecks with: how many parts meshes of `kind` are out, and how many wrecks are blocks. And
# what stops its shark there (Workspace.VehicleBodies): how many vehicles in their schools have a body, how many
# wrecks drawn from a mesh have their chunks' boxes, and how many of those boxes are solid.
DRAWN = """local out = { rigs = 0, blocks = 0, bodies = 0, hulls = 0, solid = 0 }
local looks = workspace:FindFirstChild("FishLooks")
if looks then
	for _, m in looks:GetChildren() do
		if m:IsA("Model") and m.Name == "%s" and m:FindFirstChildWhichIsA("Bone", true) then out.rigs += 1 end
	end
end
local bodies = workspace:FindFirstChild("VehicleBodies")
if bodies then
	for _, m in bodies:GetChildren() do
		if m:IsA("BasePart") then
			out.bodies += 1
		elseif m:IsA("Model") then
			local seen = false
			for _, part in m:GetChildren() do
				if part:IsA("BasePart") then
					if part.Transparency < 1 then seen = true end
					if part.CanCollide then out.solid += 1 end
				end
			end
			if seen then out.blocks += 1 else out.hulls += 1 end
		end
	end
end
return game:GetService("HttpService"):JSONEncode(out)"""


# The body this client keeps where the nearest vehicle of species %s is (Workspace.VehicleBodies), and where the shark
# is against it: the body's middle, size, top and the way its side faces, and the shark's middle in the body's frame.
BODY = """local folder = workspace:FindFirstChild("VehicleBodies")
local shark
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == game.Players.LocalPlayer.UserId then shark = m.PrimaryPart end
end
local best, gap = nil, math.huge
for _, part in (folder and folder:GetChildren() or {}) do
	if part:IsA("BasePart") and part.Name == "%s" and shark then
		local g = (part.Position - shark.Position).Magnitude
		if g < gap then best, gap = part, g end
	end
end
if not best then return "{}" end
local size, cf = best.Size, best.CFrame
local top = cf.Position.Y + (math.abs(cf.RightVector.Y) * size.X + math.abs(cf.UpVector.Y) * size.Y + math.abs(cf.LookVector.Y) * size.Z) / 2
local own = cf:PointToObjectSpace(shark.Position)
-- what of it is under the shark's middle: its deck, a roof, a rail (its box's top is its masts')
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { best }
local under = workspace:Raycast(shark.Position, Vector3.new(0, -60, 0), params)
return game:GetService("HttpService"):JSONEncode({
	deck = under and under.Position.Y or nil, lowest = shark.Position.Y - (math.abs(shark.CFrame.RightVector.Y) * shark.Size.X
		+ math.abs(shark.CFrame.UpVector.Y) * shark.Size.Y + math.abs(shark.CFrame.LookVector.Y) * shark.Size.Z) / 2,
	at = { cf.Position.X, cf.Position.Y, cf.Position.Z }, size = { size.X, size.Y, size.Z }, top = top,
	side = { cf.RightVector.X, cf.RightVector.Y, cf.RightVector.Z },
	own = { own.X, own.Y, own.Z }, shark = { shark.Position.X, shark.Position.Y, shark.Position.Z },
	half = math.min(shark.Size.X, shark.Size.Y) / 2,
	seen = best.Transparency < 1, collides = best.CanCollide,
})"""

# What a starter swims into for the hull and the push: something its jaws leave alone. (A vehicle it can bite, it
# bites as it always did, mouth first, and a bitten thing is out of its school and has no body.)
HULL = "big-sub"


def solid(s: Studio, d: Breaker, spot: tuple, way: tuple, roomy: bool):
    """Vehicles are solid to a shark: a hull stops it, it pushes what it swims against, and it lands on a deck and is
    carried. Offline the engine's physics is the session's stand-in (a ball the world stops), so what's checked here is
    the game's side: the bodies, the claims and the carry. Studio shows the real thing."""
    d.dev("growth", "0")
    d.place(spot, tuple(spot[k] + way[k] * 60 for k in range(3)))
    time.sleep(1.0)
    if roomy:
        hull(d, spot, way)
    else:
        print("  (no room here for a vehicle a starter's jaws leave alone: the hull and the push are checked in the dev world)",
              flush=True)
    deck(d, spot, way)


def hull(d: Breaker, spot: tuple, way: tuple):
    known = (d.fish_near(HULL, spot) or {}).get("school")
    d.spawn(HULL + " 1")
    sub = wait_until(lambda: (lambda f: f if f and f["school"] != known else None)(d.fish_near(HULL, spot)), 12, 0.5)
    check("a big sub spawns near the shark", bool(sub), json.dumps(sub)[:160])
    if not sub:
        return
    before = d.read()

    def where(ahead: float = 0) -> dict:
        return d.fish_near(HULL, (sub["x"], sub["y"], sub["z"]), ahead) or sub

    # 1. Near it, it has a body there: unseen, and solid. (From 150 studs off its middle: it's 232 long.)
    f = where()
    d.place((f["x"] - way[0] * 150, f["y"], f["z"] - way[2] * 150), (f["x"], f["y"], f["z"]))
    time.sleep(0.5)
    body = payload(d.client(BODY % HULL)) or {}
    f = where()
    check("a vehicle near the shark has a body where it is, unseen and solid",
          bool(body) and not body.get("seen") and body.get("collides")
          and math.dist(body["at"], (f["x"], f["y"], f["z"])) < 10,
          "%s, the server has it at %s" % (json.dumps({k: body.get(k) for k in ("at", "size", "seen", "collides")}),
                                           [round(f[k], 1) for k in "xyz"]))
    if not body:
        return

    # 2. Swimming at its side: the hull stops the shark, with a thud, and nothing breaks. At where the server says
    # it will be when the shark gets there (run_at takes 1.4 s to line up, and the 22 studs take a starter under a
    # second), from 22 studs off its flank.
    side = (body["side"][0], 0.0, body["side"][2])
    norm = math.hypot(side[0], side[2]) or 1.0
    into = (-side[0] / norm, 0.0, -side[2] / norm)
    there = where(2.2)
    aim = (there["x"], there["y"], there["z"])
    d.run_at(aim, body["size"][0] / 2 + 22, 1, False, 0.2, into)
    d.fire("Move", "Vector2.new(0, 1)")
    outside, deepest = True, 1e9
    for _ in range(40):
        time.sleep(0.1)
        b = payload(d.client(BODY % HULL)) or {}
        if b:
            # how far the shark's middle is outside the body's box (below nothing: it's inside)
            gap = max(abs(b["own"][k]) - b["size"][k] / 2 for k in range(3))
            deepest = min(deepest, gap)
            if gap < -0.3:
                outside = False
    r = d.read()
    pushed = d.query('ask.action, ask.school, ask.index = "pushed", %d, %d' % (sub["school"], sub["index"]))
    check("its hull stops the shark: it never gets inside it", outside and deepest < 6,
          "the shark's middle got within %.1f studs of the hull" % deepest)
    check("with a thud, and nothing broken", r.get("DebugBumped", 0) > before.get("DebugBumped", 0)
          and r.get("DebugRammed", 0) == before.get("DebugRammed", 0),
          "bumped %s, rammed %s" % (r.get("DebugBumped"), r.get("DebugRammed")))
    check("swimming on against it, the shark pushes it", r.get("DebugPushed", 0) > before.get("DebugPushed", 0),
          "pushed %s" % r.get("DebugPushed"))
    check("and the server shoves it off its course, the way the shark is pushing",
          (pushed.get("far") or 0) > 0.5
          and sum((pushed.get("off") or [0, 0, 0])[k] * into[k] for k in range(3)) > 0.3, json.dumps(pushed)[:160])
    d.fire("Move", "Vector2.new(0, 0)")
    look_at(d, "break_10_pushing", tuple(r["DebugPosition"]), (14, 6, 18))
    # (everyone shows the shove: this client has its body where the server has it)
    time.sleep(0.5)
    b = payload(d.client(BODY % HULL)) or {}
    f = where()
    check("this client has it where the server does, shoved", bool(b) and math.dist(b["at"], (f["x"], f["y"], f["z"])) < 10,
          "%s against %s" % (b.get("at"), [round(f[k], 1) for k in "xyz"]))



def deck(d: Breaker, spot: tuple, way: tuple):
    # 3. A boat's deck: the shark comes down on it and stays on it as it sails.
    ahead = tuple(spot[k] + way[k] * 100 for k in range(3))
    known = (d.fish_near("fishing-boat", ahead) or {}).get("school")
    d.place(spot, tuple(spot[k] + way[k] * 60 for k in range(3)))
    time.sleep(0.5)
    d.spawn("fishing-boat 1")
    boat = wait_until(lambda: (lambda f: f if f and f["school"] != known else None)(d.fish_near("fishing-boat", ahead)), 12, 0.5)
    check("a fishing boat spawns on the surface", bool(boat) and abs(boat["y"]) < 30, json.dumps(boat)[:160])
    if not boat:
        return
    f = d.fish_near("fishing-boat", (boat["x"], boat["y"], boat["z"])) or boat
    d.place((f["x"], f["y"] + 40, f["z"]), (f["x"] + way[0], f["y"] + 40, f["z"] + way[2]))
    time.sleep(0.4)
    b = payload(d.client(BODY % "fishing-boat")) or {}
    check("the boat has a body too", bool(b), json.dumps(b)[:160])
    if not b:
        return
    # (over the boat as it is now: it has sailed on while the shark was put there)
    # Since 2026-11-13 the engine moves a shark on land: it comes down on the boat's real shape (its cabin's roof, its
    # deck), not on top of its masts, where the step had put the belly on whatever was under the middle, and it can
    # slide off a roof. Nothing else is out of the water here, so on land is on the boat.
    before = d.read()
    d.place((b["at"][0], b["top"] + 8, b["at"][2]), (b["at"][0] + way[0], b["top"] + 8, b["at"][2] + way[2]))
    def on_land() -> dict | None:
        if not d.read().get("DebugOnLand"):
            return None
        return payload(d.client(BODY % "fishing-boat")) or {"gone": True}

    landed = wait_until(on_land, 6, 0.1)
    b0 = landed if landed and "at" in landed else {}
    check("a shark dropped onto a boat comes down on it, not through it", bool(landed),
          "on land %s, the boat's body there %s" % (bool(landed), bool(b0)))
    look_at(d, "break_11_on_deck", tuple(d.read()["DebugPosition"]), (20, 10, 26))
    pushes = d.read().get("DebugPushed", 0)
    time.sleep(3)
    b1 = payload(d.client(BODY % "fishing-boat")) or {}
    r = d.read()
    # A vehicle isn't bitten (since 2026-11-13, the user: "if a shark was on a boat, they shouldnt bite it"): until
    # then a starter's jaws took hold of the boat from its deck.
    check("its jaws never take hold of the boat", r.get("DebugGrabbed", 0) == before.get("DebugGrabbed", 0)
          and bool(b1), "grabbed %s then %s, the boat's body %s" % (before.get("DebugGrabbed"), r.get("DebugGrabbed"), bool(b1)))
    far = d.query('ask.action, ask.school, ask.index = "pushed", %d, %d' % (boat["school"], boat["index"])).get("far") or 0
    check("standing on it doesn't push it", r.get("DebugPushed", 0) == pushes and far < 0.5,
          "pushed %s then %s, shoved %.2f" % (pushes, r.get("DebugPushed"), far))
    if b0 and b1:
        # A fishing boat's a cabin, rigging and rails: a starter's long box dropped on its middle comes down on the
        # cabin's roof and mostly slides off into the sea. What a deck carries is checked on the stand-in, below.
        sailed = math.dist(b0["at"], b1["at"])
        slid = math.dist([b0["shark"][k] - b0["at"][k] for k in (0, 2)], [b1["shark"][k] - b1["at"][k] for k in (0, 2)])
        print("  (the boat sailed %.1f studs and the shark moved %.1f against it, on it still: %s)"
              % (sailed, slid, r.get("DebugOnLand")), flush=True)
    stand_in_deck(d, spot, way)


# A deck that moves as a vehicle's body does (VehicleBodies: put where its vehicle is every step and given its
# velocity), in the bodies' folder so the shark stands on it, out of the water.
DECK = """local folder = workspace:FindFirstChild("VehicleBodies")
if not folder then return "no folder" end
local deck = Instance.new("Part")
deck.Name = "TestDeck"
deck.Anchored = true
deck.Size = Vector3.new(24, 2, 48)
deck.Transparency = 0.4
deck.CFrame = CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f))
deck.Parent = folder
local v = deck.CFrame.LookVector * %f
local start, y0 = os.clock(), deck.Position.Y
_G.TestDeck = deck
_G.TestDeckMove = game:GetService("RunService").PreSimulation:Connect(function(dt)
	-- along, and up and down 2 studs every 3 s as a boat on the swell; its velocity along the level only
	local bob = 2 * math.sin((os.clock() - start) * 2 * math.pi / 3)
	local at = deck.Position + v * dt
	deck.CFrame = deck.CFrame - deck.Position + Vector3.new(at.X, y0 + bob, at.Z)
	deck.AssemblyLinearVelocity = Vector3.new(v.X, 0, v.Z)
end)
return "ok" """
DECK_READ = """local deck, shark = _G.TestDeck, nil
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == game.Players.LocalPlayer.UserId then shark = m.PrimaryPart end
end
if not deck or not shark then return "{}" end
return game:GetService("HttpService"):JSONEncode({ deck = { deck.Position.X, deck.Position.Y, deck.Position.Z },
	shark = { shark.Position.X, shark.Position.Y, shark.Position.Z } })"""
DECK_GONE = """if _G.TestDeckMove then _G.TestDeckMove:Disconnect() _G.TestDeckMove = nil end
if _G.TestDeck then _G.TestDeck:Destroy() _G.TestDeck = nil end"""


def engine_check(name: str, ok: bool, detail: str = ""):
    """What needs the engine's physics on land (since 2026-11-13, a deck carries a shark by the engine's friction, as
    a conveyor does): the ree emulator has none, so offline it's noted, and Studio checks it."""
    if os.environ.get("SE_OFFLINE"):
        print("NOTE %s: the engine's friction, checked in Studio only (offline %s)" % (name, "would pass" if ok else detail))
    else:
        check(name, ok, detail)


def stand_in_deck(d: Breaker, spot: tuple, way: tuple):
    """A starter at rest on a deck that moves as a vehicle's body does is carried along by it."""
    speed = 8.0
    at = (spot[0], 18.0, spot[2])  # its top 19 studs up, over the swell's crests
    d.client(DECK % (*at, at[0] + way[0], at[1], at[2] + way[2], speed))
    d.place((at[0], at[1] + 4, at[2]), (at[0] + way[0], at[1] + 4, at[2] + way[2]))
    landed = wait_until(lambda: d.read().get("DebugOnLand") or None, 4, 0.1)
    time.sleep(0.5)
    s0 = payload(d.client(DECK_READ)) or {}
    time.sleep(3)
    s1 = payload(d.client(DECK_READ)) or {}
    r = d.read()
    d.client(DECK_GONE)
    if s0 and s1:
        moved = math.dist(s0["deck"], s1["deck"])
        slid = math.dist([s0["shark"][k] - s0["deck"][k] for k in (0, 2)], [s1["shark"][k] - s1["deck"][k] for k in (0, 2)])
        engine_check("a deck moving as a vehicle's body does, bobbing on a swell, carries a shark at rest on it",
                     bool(landed) and moved > 4 and slid < 0.35 * moved + 1.5 and bool(r.get("DebugOnLand")),
                     "on land %s, the deck moved %.1f studs, the shark slid %.1f on it" % (landed, moved, slid))
    else:
        check("a deck moving as a vehicle's body does, bobbing on a swell, carries a shark at rest on it", False,
              "no deck: %s" % s0)


def vehicles(s: Studio, d: Breaker):
    """A megalodon swims into an attack sub: it comes apart into its chunks, which are eaten for a whole sub."""
    # The sub first, spawned ahead of a starter, which is too small to swallow it: a megalodon standing where it
    # spawns would have it down before it could swim at it.
    has_map = d.server('return tostring(workspace:FindFirstChild("Map") ~= nil)').strip().endswith("true")
    # (on the test tank: the lane of flat seabed south of the lagoon, between the reef and the pit)
    spot, away, way = (20, -34, -70), (20, -34, -330), (0, 0, 1)
    if not has_map:
        # In the dev world, out past where its schools are laid, on the side furthest from any giant: a megalodon
        # lining up within reach of an aircraft carrier bites at that instead, and is dragged off its line.
        way = (0, 0, -1)
        lanes = [((x, -80, z), (x, -80, z + 460)) for x in (900, -900) for z in (60, -500)]
        gaps = [min(d.giant_gap((s[0], s[1], s[2] - 100)), d.giant_gap(a)) for s, a in lanes]
        spot, away = lanes[gaps.index(max(gaps))]
        print("  the lane at x %d, z %d: the nearest giant is %.0f studs off" % (spot[0], spot[2], max(gaps)), flush=True)
    # Vehicles are solid first, as a starter: it breaks none of them.
    solid(s, d, spot, tuple(-v for v in way), not has_map)
    d.spawn("clear")
    time.sleep(1.0)
    # (since 2026-11-21: with their schools cleared those vehicles' bodies wait out of the world, and go if nothing
    # takes them for FishConfig.POOL_IDLE seconds; checked at the end of this, well over that later)
    spares = d.read().get("DebugBodySpares", 0)
    d.dev("growth", "0")
    d.place(spot, (spot[0], spot[1], spot[2] - 60))
    time.sleep(1.5)
    ahead = (spot[0], spot[1], spot[2] - 100)
    known = (d.fish_near("attack-sub", ahead) or {}).get("school")
    d.spawn("attack-sub 1")
    sub = wait_until(lambda: (lambda f: f if f and f["school"] != known else None)(d.fish_near("attack-sub", ahead)), 12, 0.5)
    check("an attack sub spawns ahead of the shark", bool(sub), json.dumps(sub)[:160])
    if not sub:
        return
    d.place(away, (away[0], away[1], away[2] + way[2]))
    time.sleep(0.5)
    d.client('%s:SetAttribute("DevSharkCommand", "megalodon")' % ME)
    me = wait_until(lambda: (lambda m: m if (m.get("Length") or 0) > 60 else None)(d.mine()), 20, 0.5)
    check("the shark is a megalodon now", bool(me), json.dumps(me)[:160])
    if not me:
        return
    length = me["Length"]
    before = d.read()
    # The sub sails on while the shark lines up: aim where it will be.
    first = d.fish_near("attack-sub", (sub["x"], sub["y"], sub["z"])) or sub
    time.sleep(0.5)
    later = d.fish_near("attack-sub", (sub["x"], sub["y"], sub["z"])) or first
    lead = 3.4 / 0.55
    aim = tuple(later[k] + (later[k] - first[k]) * lead for k in ("x", "y", "z"))
    # From far enough off that its jaws don't reach the sub while it lines up (standing still, it would swallow it),
    # and away again the moment it has crashed, before it swallows the pieces it swims into.
    d.run_at(aim, 170, 1, False, 0.6, way)
    d.fire("Move", "Vector2.new(0, 1)")
    crashed = wait_until(lambda: d.read().get("DebugWrecked", 0) > before.get("DebugWrecked", 0) or None, 4, 0.05)
    stopped = [round(v) for v in d.read().get("DebugPosition") or ()]
    look_at(d, "break_08_sub_wrecked", aim, (60, 25, 80))
    d.fire("Move", "Vector2.new(0, 0)")
    d.place(away, (away[0], away[1], away[2] + way[2]))
    time.sleep(0.6)
    r = d.read()
    wrecks = d.query('ask.action = "wrecks"').get("wrecks") or []
    wreck = wrecks[0] if wrecks else {}
    check("a megalodon swimming into an attack sub wrecks it", bool(crashed) and len(wrecks) == 1
          and wreck.get("kind") == "attack-sub" and wreck.get("standing") == 0,
          "wrecks %s, wrecked %s, rejected %s, pushed %s, bumped %s, pieces eaten %s of %s claimed, shark at %s, "
          "aimed at %s, the sub's at %s"
          % (json.dumps(wrecks)[:200], r.get("DebugWrecked"), r.get("DebugBreakRejected"), r.get("DebugPushed"),
             r.get("DebugBumped"), r.get("DebugPiecesEaten"), r.get("DebugPieceClaims"), stopped,
             [round(v) for v in aim], json.dumps(d.fish_near("attack-sub", aim))[:120]))
    check("and goes through it", r.get("DebugThrough", 0) > before.get("DebugThrough", 0), "through %s" % r.get("DebugThrough"))
    nearest = d.fish_near("attack-sub", aim) or {}
    check("the sub has left its school", nearest.get("school") != sub["school"], json.dumps(nearest)[:120])
    drawn = payload(d.client(DRAWN % "attack-sub")) or {}
    check("the wreck is drawn, from the sub's parts mesh or as blocks", drawn.get("rigs", 0) + drawn.get("blocks", 0) >= 1,
          json.dumps(drawn))
    check("and its body went with it: nothing of it stops a shark now", drawn.get("bodies", 0) == 0 and drawn.get("solid", 0) == 0,
          json.dumps(drawn))
    if not wreck:
        return
    time.sleep(2)
    look_at(d, "break_09_sub_pieces", tuple(wreck["centre"]), (60, 25, 80))
    state = d.state(wreck["thing"])
    check("its chunks lie loose", bits(state.get("loose", 0)) >= 1, "loose %s of %s" % (bits(state.get("loose", 0)), state.get("count")))
    left = eat_all(d, wreck["thing"], length, 80)
    r = d.read()
    wholes = d.query('ask.action, ask.userId = "wholes", %d' % d.user_id).get("wholes") or {}
    check("every chunk eaten is a whole attack sub", left == 0 and wholes.get("attack-sub") == 1,
          "left %d, eaten %s, refused %s, wholes %s" % (left, r.get("DebugPiecesEaten"), r.get("DebugPiecesRefused"), json.dumps(wholes)))
    gone = wait_until(lambda: not (d.query('ask.action = "wrecks"').get("wrecks") or []) or None, 6, 0.5)
    drawn = payload(d.client(DRAWN % "attack-sub")) or {}
    check("with nothing left of it the wreck is gone", bool(gone) and drawn.get("rigs", 0) + drawn.get("blocks", 0) == 0,
          json.dumps(drawn))
    # (from well away: nothing comes back with a shark near)
    d.place(away, (away[0], away[1], away[2] + way[2]))
    back = wait_until(lambda: (lambda f: f if f and f["school"] == sub["school"] else None)(d.fish_near("attack-sub", aim)), 90, 2)
    check("and the sub comes back to its school later", bool(back))
    left = wait_until(lambda: (lambda r: r if r.get("DebugBodySpares") == 0 else None)(d.read()), 45, 1) or d.read()
    check("bodies no vehicle needs wait as spares, then are let go", spares >= 1 and left.get("DebugBodySpares") == 0,
          "%s spare when their schools were cleared, %s now" % (spares, left.get("DebugBodySpares")))


# Where each hunter is drawn on this client (HunterLooks): its kind and position.
HUNTERS_DRAWN = """local out = {}
local f = workspace:FindFirstChild("HunterLooks")
for _, p in (f and f:GetChildren() or {}) do
	if p:IsA("BasePart") then table.insert(out, { p.Name, p.Position.X, p.Position.Y, p.Position.Z }) end
end
return game:GetService("HttpService"):JSONEncode({ drawn = out })"""


# Steers your shark at the first hunter drawn: the camera, after the game's, looks from behind the shark at it.
HOMING = """game:GetService("RunService"):BindToRenderStep("BreakTestHoming", Enum.RenderPriority.Last.Value + 1, function()
	local f = workspace:FindFirstChild("HunterLooks")
	local target = f and f:FindFirstChildWhichIsA("BasePart")
	local root
	for _, m in workspace.Sharks:GetChildren() do
		if m:GetAttribute("OwnerUserId") == game.Players.LocalPlayer.UserId then root = m.PrimaryPart end
	end
	if target and root then
		local to = target.Position
		local way = to - root.Position
		if way.Magnitude > 1e-3 then
			workspace.CurrentCamera.CFrame = CFrame.lookAt(root.Position - way.Unit * 30, to)
		end
	end
end)"""


def hunting_sub(d: Breaker):
    """A hunting sub is never bitten, only rammed (the user, 2026-11-13: "Sharks wouldnt be biting vehicles, they'd
    need speed and heaviness to ram and destroy them"): a grown shark that dashes into a mini-sub hunting it breaks
    it, and its hunt is over."""
    d.spawn("clear")
    time.sleep(1.0)
    d.dev("growth", "1")
    time.sleep(1.5)
    before = d.read()
    d.spawn("hunter mini-sub 1")
    def drawn() -> list:
        return (payload(d.client(HUNTERS_DRAWN)) or {}).get("drawn") or []

    came = wait_until(lambda: drawn() or None, 12, 0.5)
    check("a hunting mini-sub comes", bool(came), str(came))
    if not came:
        return
    # Home in on it, boosting: every frame the camera looks from behind the shark at the sub, so the stick steers at
    # it; it charges the shark, so they meet head on.
    def hunters() -> int:  # (the server's count: Breaker.state is a thing's)
        return int(d.ask('ask.action, ask.userId = "state", %d' % d.user_id).get("hunters", -1))

    hunting = hunters()
    d.client(HOMING)
    d.fire("Move", "Vector2.new(0, 1)")
    d.fire("Boost", "true")
    rammed = wait_until(lambda: d.read().get("DebugHunterRammed", 0) > before.get("DebugHunterRammed", 0) or None, 8,
                        0.1)
    d.fire("Boost", "false")
    d.fire("Move", "Vector2.new(0, 0)")
    d.client('game:GetService("RunService"):UnbindFromRenderStep("BreakTestHoming")')
    r = d.read()
    check("a grown shark that dashes into a hunting mini-sub breaks it", bool(rammed),
          "rammed %s, bumped %s, rejected %s" % (r.get("DebugHunterRammed"), r.get("DebugBumped"),
                                                r.get("DebugBreakRejected")))
    # Its wreck, asked for at once: a shark this size can swallow so small a wreck's chunks within a second or two, and
    # asked after the wait below the wreck had sometimes gone already (Studio, 2026-11-21: one run in two under load).
    def its_wreck() -> list:
        return [w for w in (d.query('ask.action = "wrecks"').get("wrecks") or []) if w.get("kind") == "mini-sub"]

    wrecks = wait_until(lambda: its_wreck() or None, 1.5, 0.1) or []
    # (by the count: in the dev world a grown shark draws more hunters by itself)
    gone = wait_until(lambda: hunters() < hunting or None, 6, 0.5)
    check("and its hunt is over: the server has one hunter fewer", bool(gone),
          "hunters %s before, %s now" % (hunting, hunters()))
    check("it lies there as a wreck", bool(wrecks), json.dumps(wrecks)[:200])
    check("its jaws never took hold of it: a sub isn't bitten",
          r.get("DebugGrabbed", 0) == before.get("DebugGrabbed", 0) and r.get("DebugEaten", 0) == before.get("DebugEaten", 0),
          "grabbed %s then %s" % (before.get("DebugGrabbed"), r.get("DebugGrabbed")))
    d.spawn("clear")


def run(s: Studio, d: Breaker):
    me = wait_until(lambda: (lambda m: m if m.get("Length") else None)(d.mine()), 40, 1)
    check("the shark arrives", bool(me))
    if not me:
        return
    d.user_id = me["userId"]
    length = me["Length"]
    # so a dash is always there to use
    lines = [line for line in s.console().splitlines() if "BREAK|" in line]
    check("the server found things that break", bool(lines), lines[-1] if lines else "no BREAK line")
    if not lines:
        return
    line = lines[-1][lines[-1].index("BREAK|"):]
    has_map = d.server('return tostring(workspace:FindFirstChild("Map") ~= nil)').strip().endswith("true")
    if has_map:
        on_map(s, d, length, line)
    else:
        dev_world(s, d, length)
    vehicles(s, d)
    hunting_sub(d)
    errors = script_errors(s.console())
    check("no script errors", not errors, " | ".join(errors[:4]))


def main(argv: list[str]):
    name = argv[0] if argv else None
    with (Studio(name) if name else Studio()) as s:
        d = Breaker(s)
        print(s.play(True), flush=True)
        try:
            run(s, d)
        finally:
            print(s.play(False), flush=True)
    failed = [r for r in results if not r[1]]
    print("\n%d passed, %d failed" % (len(results) - len(failed), len(failed)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
