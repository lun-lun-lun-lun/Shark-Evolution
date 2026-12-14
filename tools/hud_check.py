"""Checks the HUD with no Studio, in rur, the offline UI renderer (wiki/systems/offline-tools.md): the checks
tools/hud_playtest.py makes in Studio's play mode, on the same screens, with the same pass marks. rur runs the game's own
src/client/Hud (tests/rur/Hud.luau starts it), lays it out and draws it; this reads every part's box back and judges it.

    python tools/hud_check.py                 everything: the keys and windows, every screen, chat on six of them
    python tools/hud_check.py devices         only the screens (and chat on them)
    python tools/hud_check.py mockup          only the mockup's two screens
    python tools/hud_check.py chat            only the HUD moving with chat
    python tools/hud_check.py behaviour       only what opens and closes what, with real taps, holds, drags and keys
                                              (tools/hud_behaviour.py)
    python tools/hud_check.py quiet           only the quiet HUD: what it writes at rest at each quality level, what
                                              it builds only when it's needed, and a press fitting no text
    python tools/hud_check.py fallback        only the mockup's two screens drawn without the bubble sheets (metal and
                                              glass) and without the glass's own sheet (the buttons' loops sliced)
    python tools/hud_check.py --sheets none   every check with no bubble sheet at all, as before they went up ("buttons":
                                              with the buttons' sheet but not the glass's own or the cooldown's); its
                                              pictures go to tools/shots/hud_offline_none/ (or _buttons/)
    python tools/hud_check.py --sheets small  every check with the HUD drawn from the small sheets (ui.md, Small
                                              sheets) from its start, as a place whose HudSmallSheets is true starts
                                              it: the same judge, and each screen set beside its twin drawn from the
                                              sharp sheets, every box and every image's rectangle, slice and scale.
                                              Its pictures go to tools/shots/hud_offline_small/, and the developer's
                                              phone sharp and small, side by side, to tools/shots/hud_small/
    python tools/hud_check.py sheets          only the small sheets' own checks: each is its sharp one halved, and what
                                              chooses the set as the HUD starts (the place's switch, the player's
                                              setting, the device, which sheets are there to draw)
    python tools/hud_check.py pair            only the developer's phone drawn sharp and small, side by side
                                              (tools/shots/hud_small/)
    python tools/hud_check.py --only ipad     only the screens whose name has "ipad"
    python tools/hud_check.py --scale 1       device pixels a point on every screen (default: 2 on touch screens, 1 on PCs)
    python tools/hud_check.py --jobs 3        how many runs at once (default 3)
    python tools/hud_check.py --src DIR       another copy of src/, for trying the check against changed code (its
                                              pictures go to tools/shots/hud_offline_src/)

A PASS/FAIL line per check, and a picture of every screen in tools/shots/hud_offline/ (hud_device_<name>.png, _bag and
_board, hud_chat_<name>.png, and the windows). Exits 1 if a check fails or a HUD script errors.

It needs `rur-native` (rokit install; SE_RUR names another) and Roblox Studio installed, whose built-in fonts rur
reads. The icon sheets and the bubble sheets are read from art/ui (hud_icons.png, hud_icons_outlined.png,
hud_bubbles.png, hud_bubble_panels.png, hud_bubble_fills.png, and the three small sheets, uploaded 2026-11-21), so
nothing is downloaded. What it can't do, which the Studio playtest and a phone still have to:
- Keys: rur doesn't run the Input Action System, so the fixture calls what each action's Pressed is connected to. That
  the actions exist with the right keys is checked; that a key press reaches them isn't. Taps are real: rur's pointer
  presses the rail's Backpack button and a hotbar slot.
- Nunito's Bold, Extra Bold and Black faces are cloud fonts. Until rur has them cached it measures and draws that text
  in Nunito Regular, which is narrower, and says so (a NOTE line): a quest line that wraps in Studio may not wrap here,
  which made the quest list up to a line shorter than Studio's on the PC layout (the phone layout's was the same).
  One run with RUR_ASSET_REPO set to the rur checkout beside this repository, after `npm install` there, fetches
  them from Roblox with no login and keeps them in rur's cache (%LOCALAPPDATA%/rur/assets); done on this PC on
  2026-11-10. With them cached, rur can't settle the quest list's height on one screen: see KNOWN below.
- Roblox's own top bar and chat: the stand-in screen (Workspace's HudDevice) draws their boxes, as in Studio. Without
  it rur's top bar is as wide as the screen, so Settings sits where Roblox's two buttons would be.
- Safe areas on a real device, players' faces, and how any of it feels under a thumb.

Each screen is drawn at its own size. Studio squeezes one that doesn't fit its viewport and measures the squeezed
text, so a text-fitted box can differ from Studio's by a pixel or two there. Run squeezed the same way, at Studio's own
viewport size and scale, rur's boxes were Studio's to the pixel on five screens, the backpack and the player board and
chat on two each, but for the quest list's height (that font) and the depth label, whose text differed (2026-11-10).
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

# The screens, the pass marks and the box arithmetic are the Studio playtest's own. Importing it starts nothing.
from hud_playtest import BUDGET, CHAT, DEVICES, FALLBACK_BUDGET, TOUCHING, inside, overlap  # noqa: E402
import hud_behaviour  # noqa: E402

RUR = os.environ.get("SE_RUR") or shutil.which("rur-native") or os.path.expanduser("~/.rokit/bin/rur-native.exe")
FIXTURE = os.path.join(ROOT, "tests", "rur", "Hud.luau")
ICONS = os.path.join(ROOT, "art", "ui", "hud_icons.png")
# The outlined icon sheet, which the game draws since it went up (2026-11-14): the file that was uploaded.
OUTLINED = os.path.join(ROOT, "art", "ui", "hud_icons_outlined.png")
# The bubble buttons' sheet (tools/hud_bubbles.py), which the game draws since it went up (2026-11-14): the file that
# was uploaded.
BUBBLES = os.path.join(ROOT, "art", "ui", "hud_bubbles.png")
# The glass's own warping sheet (tools/hud_bubble_panels.py: slots, the player board, the quest list, cards), which
# the game draws since it went up (2026-11-14): the file that was uploaded.
PANELS = os.path.join(ROOT, "art", "ui", "hud_bubble_panels.png")
# The slot bubble's silhouettes, a slot's cooldown shade (tools/hud_bubble_panels.py fills), which the game draws
# since they went up (2026-11-14): the file that was uploaded.
FILLS = os.path.join(ROOT, "art", "ui", "hud_bubble_fills.png")
# The small sheets (wiki/systems/ui.md, Small sheets): the buttons', the glass's and the outlined icons' sheets at
# half their size, made by the tools that make the big ones (`small`): the files that were uploaded (2026-11-21). Every
# run has all three there to draw, as the game has, but one whose `start` lists fewer (as before a sheet went up) and
# one drawn without its bubble sheets (Run.small_up).
SMALL = {
    "bubbles": os.path.join(ROOT, "art", "ui", "hud_bubbles_small.png"),
    "panels": os.path.join(ROOT, "art", "ui", "hud_bubble_panels_small.png"),
    "outlined": os.path.join(ROOT, "art", "ui", "hud_icons_outlined_small.png"),
}
# Each of the three by the name the fixture's reads give it, with its sharp sheet's file.
SHEETS = {"buttons": (BUBBLES, SMALL["bubbles"]), "panels": (PANELS, SMALL["panels"]),
          "icons": (OUTLINED, SMALL["outlined"])}
EVERY_SMALL = sorted(SMALL)
# --sheets small: every small sheet there to draw and the place's switch on for every device, as a place that starts
# every device on the small set has it.
SMALL_START = {"small": EVERY_SMALL, "place": True}
# --sheets none and buttons: the HUD drawn without some of its sheets.
FALLBACK_SHEETS = ("none", "buttons")
SHOTS = os.path.join(HERE, "shots", "hud_offline")
# The developer's phone drawn sharp and small, side by side (pair).
PAIR_SHOTS = os.path.join(HERE, "shots", "hud_small")
SRC = os.path.join(ROOT, "src")

# The keys Hud.luau's keys() binds (ui.md, HUD v2): the fixture reads them back from the HUD's InputContext.
KEYS = {
    "Backpack": "B", "Shop": "N", "Sell": "V", "Guide": "F", "Quests": "Q", "Players": "Tab",
    "Slot1": "One", "Slot2": "Two", "Slot3": "Three", "Slot4": "Four",
    "Slot5": "Five", "Slot6": "Six", "Slot7": "Seven", "Slot8": "Eight",
}

# An error rur raises that Studio doesn't, so it's noted, not failed. Quests.fitPanel sizes the quest list from sizes
# its own writes change. In Studio that settles in a pass or two. In rur, once Nunito's bold faces are cached and the
# hotbar caps the list (the small window with chat open), the list's height flips between two values a pixel apart on
# every pass until the engine's re-entrancy limit stops it: 1,320 size changes in 2 s, measured 2026-11-10, against
# none in Studio on the same screen that day (tools/hud_playtest.py chat, no HUD script errors). The boxes read
# afterwards are within that pixel. Anything else from fitPanel, or this from another function, still fails.
KNOWN = ("Maximum event re-entrancy depth exceeded for Object.AbsoluteSizeChanged when calling fitPanel",)


def known(error: str) -> bool:
    return any(k in error for k in KNOWN) and "Hud.Quests" in error


results: list[tuple[str, bool, str]] = []
notes: list[str] = []


def check(name: str, ok: bool, detail: str = ""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + ("  (" + detail + ")" if detail else ""))


def note(text: str):
    if text not in notes:
        notes.append(text)


class Run:
    """One run of the fixture: its steps, the moments to draw, and afterwards what it printed."""

    scale = ""  # --scale: device pixels a point on every screen; "" picks by the screen
    # --sheets: "" every bubble sheet, "buttons" only the buttons', "none" none (metal and glass), "small" every sheet
    # and its small one, with the place's switch on (SMALL_START)
    sheets = ""

    def __init__(self, name: str, viewport: tuple[int, int], steps: list[dict], frames: list[tuple[float, str]],
                 touch: bool = False, extra: list[str] | None = None, sheets: str | None = None,
                 start: dict | None = None, scale: str = "", shots: str = ""):
        self.name = name
        self.viewport = viewport
        self.steps = steps
        self.frames = frames  # (seconds, picture name), evenly spaced
        self.touch = touch
        self.extra = extra or []
        self.sheets = Run.sheets if sheets is None else sheets
        # How the small sheets stand as the HUD starts: "small" lists the ones there to draw ("bubbles", "panels",
        # "outlined": left out, every one is, as in the game), "place" is Workspace's HudSmallSheets, "player" the
        # player's HudSheets, and "phone" (true or false) says what the device is, where rur's own word for it won't
        # do (it calls every screen Small).
        self.start = (SMALL_START if self.sheets == "small" else {}) if start is None else start
        self.own_scale = scale  # device pixels a point for this run alone
        self.shots = shots  # where its pictures go, if not with the rest
        self.data: dict[str, object] = {}
        self.errors: list[str] = []
        self.problem = ""
        self.seconds = 0.0

    def small_up(self) -> list[str]:
        """The small sheets there to draw in this run: every one, as in the game since they went up (2026-11-21),
        unless its `start` lists them (`"small": []` is none uploaded); and none in a run drawn without its bubble
        sheets, which is the HUD as before any sheet went up."""
        if "small" in self.start:
            return list(self.start["small"])
        return [] if self.sheets in FALLBACK_SHEETS else list(EVERY_SMALL)

    def go(self, work: str):
        out = os.path.join(work, self.name)
        os.makedirs(out, exist_ok=True)
        controls = os.path.join(out, "controls.json")
        fallback = self.sheets in FALLBACK_SHEETS
        start = {key: value for key, value in self.start.items() if key != "small"}
        up = self.small_up()
        with open(controls, "w", encoding="utf-8") as f:
            # a sheet left out ("none") empties its ASSET in the fixture, so the HUD draws its fallback for it; a small
            # sheet left out empties its SMALL.ASSET, so it can't be chosen, as before it went up
            json.dump({"icons": pathlib.Path(ICONS).as_uri(), "outlined": pathlib.Path(OUTLINED).as_uri(),
                       "bubbles": "none" if self.sheets == "none" else pathlib.Path(BUBBLES).as_uri(),
                       "panels": "none" if fallback else pathlib.Path(PANELS).as_uri(),
                       "fills": "none" if fallback else pathlib.Path(FILLS).as_uri(),
                       "small": {key: pathlib.Path(SMALL[key]).as_uri() if key in up else "none" for key in SMALL},
                       **start, "steps": self.steps}, f)
        times = [t for t, _ in self.frames]
        gap = times[1] - times[0] if len(times) > 1 else 1.0
        # touch screens at two device pixels a point, as phones and tablets have at least; PCs at one. Text is sized in
        # device pixels, so a text-fitted box moves by a pixel or two with it.
        scale = self.own_scale or Run.scale or ("2" if self.touch else "1")
        command = [
            RUR, "sequence", "--dir", out, "--from", repr(times[0]), "--fps", repr(1 / gap), "--frames", str(len(times)),
            "--no-video", "--fixture", FIXTURE, "--roots", "", "--project", ROOT,
            "--mount", "ReplicatedStorage/Shared=" + os.path.join(SRC, "shared"),
            "--mount", "StarterPlayer/StarterPlayerScripts/Client=" + os.path.join(SRC, "client"),
            "--viewport", "%dx%d" % self.viewport, "--scale", scale, "--mode", "play", "--all-layers", "1",
            "--controls", controls, *self.extra,
        ]
        started = time.time()
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        self.seconds = time.time() - started
        try:
            report = json.loads(done.stdout[done.stdout.index("{"):])
        except ValueError:
            self.problem = "rur exited %d with no report: %s" % (done.returncode, done.stderr.strip()[-400:])
            return self
        if report.get("status") != "ok":
            self.problem = "rur's run ended %r: %s" % (report.get("status"), report.get("failure"))
        diagnostics = report.get("diagnostics") or {}
        for line in diagnostics.get("output") or []:
            message = line.get("message", "")
            if line.get("kind") == "error":
                self.errors.append(message)
            elif message.startswith("DATA|"):
                _, label, text = message.split("|", 2)
                try:
                    self.data[label] = json.loads(text)
                except ValueError:
                    self.data[label] = text
        for font in diagnostics.get("fonts") or []:
            note("fonts: " + font.get("message", ""))
        unemulated = diagnostics.get("unemulated") or []
        for member in unemulated if isinstance(unemulated, list) else []:
            note("rur doesn't emulate %s, which the HUD called" % member.get("member"))
        if "done" not in self.data and not self.problem:
            self.problem = "the fixture stopped before its last step"
        for i, (_, picture) in enumerate(self.frames):
            frame = os.path.join(out, "frames", "%05d.png" % i)
            if picture and os.path.isfile(frame):
                shutil.copyfile(frame, os.path.join(self.shots or SHOTS, picture + ".png"))
        return self

    def read(self, label: str):
        value = self.data.get(label)
        if isinstance(value, dict) and "failed" in value:
            return None
        return value


# How long the Studio playtest waits after each thing it does; the reads here come the same time after.
SETTLE = 1.0  # the HUD running before a screen is set, as it is in Studio
FRAME = 0.1  # a picture this long after its read, and the next press this long after the picture's moment
GAP = 2.55  # between a screen's three pictures


# The three moments a screen's run reads the HUD at: at rest, with the backpack open, with the player board open.
MOMENTS = [("rest", "at rest"), ("bag", "the backpack open"), ("board", "the player board open")]


def device_run(name: str, spec: str, sheets: str | None = None, tag: str = "device", start: dict | None = None,
               compare: bool = False, pictures: bool = True) -> Run:
    """A screen's run. `compare`: at each of its three moments it also reads which sheets the HUD's images name and
    where every GuiObject is, for a run drawn from the small sheets to be set beside its twin drawn from the sharp ones
    (judge_twin). `pictures` false keeps none of its frames."""
    w, h = (int(x) for x in spec.split()[0].split("x"))
    first = SETTLE + 1.2  # devices(): sleep(1.2) after the attribute
    f0 = first + FRAME
    steps = [
        {"t": SETTLE, "device": spec},
        {"t": first, "read": "boxes"},
        {"t": f0 + 0.05, "press": "Backpack"},
        {"t": f0 + 0.05 + 0.9, "read": "window"},  # sleep(0.9)
        # the bag stays open for its picture at f0 + GAP, then board(): close, ghosts, the board, 0.6 + 0.6 + 1.3 s
        {"t": f0 + GAP + 0.05, "press": "Backpack"},
        {"t": f0 + GAP + 0.05 + 0.6, "ghosts": 19},
        {"t": f0 + GAP + 0.05 + 1.2, "press": "Players"},
        {"t": f0 + GAP + 0.05 + 2.5, "read": "boxes", "as": "board"},
    ]
    if compare:
        for t, (moment, _) in zip((first, f0 + 0.05 + 0.9, f0 + GAP + 0.05 + 2.5), MOMENTS):
            steps += [{"t": t, "read": "images", "as": "images-" + moment},
                      {"t": t, "read": "geometry", "as": "geometry-" + moment}]
        # in time's order, each new read after the one already at its moment (the sort keeps equal times in order)
        steps.sort(key=lambda step: step["t"])
    assert f0 + GAP + 0.05 + 2.5 <= f0 + 2 * GAP + 1e-9
    frames = [(f0, "hud_%s_%s" % (tag, name)), (f0 + GAP, "hud_%s_%s_bag" % (tag, name)),
              (f0 + 2 * GAP, "hud_%s_%s_board" % (tag, name))]
    if not pictures:
        frames = [(t, "") for t, _ in frames]
    return Run("%s-%s" % (tag, name), (w, h), steps, frames, "touch" in spec, sheets=sheets, start=start)


def chat_run(name: str, spec: str) -> Run:
    w, h = (int(x) for x in spec.split()[0].split("x"))
    at = SETTLE + 1.6  # chat(): sleep(1.6)
    steps = [{"t": SETTLE, "device": spec}, {"t": at, "read": "boxes"}]
    return Run("chat-" + name, (w, h), steps, [(at + FRAME, "hud_chat_" + name)], "touch" in spec)


def play_run() -> Run:
    """The keys and windows, on a PC window with Roblox's top bar and no stand-in screen: the path a player's on."""
    steps: list[dict] = [{"t": 1.0, "bound": True}, {"t": 2.0, "read": "play"}]
    frames = [(2.0 + FRAME, "hud_play")]
    t = 2.0 + FRAME
    for action in ("Backpack", "Shop", "Sell", "Guide"):
        steps += [{"t": t + 0.05, "press": action}, {"t": t + 0.05 + 0.8, "read": "play", "as": "open-" + action}]
        t += 1.0
        frames.append((t, "hud_" + action.lower()))
    steps += [{"t": t + 0.05, "press": "Guide"}, {"t": t + 0.05 + 0.9, "read": "play", "as": "closed"}]
    t += 1.0
    frames.append((t, ""))
    steps += [{"t": t + 0.05, "press": "Slot3"}, {"t": t + 0.05 + 0.4, "read": "play", "as": "slot3"}]
    t += 1.0
    frames.append((t, "hud_slot3"))
    steps += [{"t": t + 0.05, "press": "Quests"}]
    t += 1.0
    frames.append((t, "hud_quests_folded"))
    # Not in the Studio playtest, whose commands can't call into the HUD: the windows with no key, settings and the
    # Aquarium.
    steps += [{"t": t + 0.05, "open": "settings"}, {"t": t + 0.05 + 0.8, "read": "play", "as": "open-settings"}]
    t += 1.0
    frames.append((t, "hud_settings"))
    steps += [{"t": t + 0.05, "open": "aquarium"}, {"t": t + 0.05 + 0.8, "read": "play", "as": "open-aquarium"}]
    t += 1.0
    frames.append((t, "hud_aquarium"))
    return Run("play", (1280, 720), steps, frames, False, ["--topbar-inset", "58"])


def taps_run() -> Run:
    """Not in the Studio playtest: a phone with no stand-in screen, where rur's pointer taps a hotbar slot and the
    rail's Backpack button, through the HUD's own press handling."""
    actions = [{"t": 2.2, "type": "click", "node": "Hotbar.Slot2"}, {"t": 2.92, "type": "click", "node": "ShiftLock"},
               {"t": 3.2, "type": "click", "node": "Backpack"}]
    steps = [{"t": 2.0, "read": "play"}, {"t": 2.9, "read": "play", "as": "slot2"},
             {"t": 3.15, "read": "play", "as": "shift"}, {"t": 4.0, "read": "play", "as": "bag"},
             {"t": 4.5, "open": "settings"}, {"t": 5.3, "read": "play", "as": "settings"}]
    frames = [(2.1, "hud_play_touch"), (4.1, "hud_tap_backpack"), (5.4, "hud_settings_phone")]
    return Run("taps", (844, 390), steps, frames, True,
               ["--topbar-inset", "58", "--device", "touch", "--actions", json.dumps(actions)])


# The HUD drawn without its bubble sheets, which it must still be able to be (Workspace's DevBubbleButtons,
# DevBubblePanels and DevBubbleFills in Studio, and a sheet's ASSET emptied): "none" is metal buttons, glass panels and
# slots and a dark box for a cooldown, as before any sheet went up; "buttons" has the buttons' sheet and makes the glass
# from its loops sliced. On the mockup's two screens, with the checks every screen gets.
FALLBACKS = [("none", "metal and glass"), ("buttons", "the buttons' loops sliced")]


def fallback_runs() -> list[tuple[str, Run]]:
    return [("%s, %s" % (name, words), device_run(name, spec, sheets, "fallback_" + sheets))
            for sheets, words in FALLBACKS for name, spec in DEVICES[:2]]


# The small sheets (wiki/systems/ui.md, Small sheets): what chooses the set as the HUD starts. Each is a short run on
# a phone's or a computer's screen with its own start (Run's `start`), read once the HUD has built: which sheets its
# images name ("small", "sharp", or "icons" where only the icons' small sheet is there to draw), and what Settings'
# HUD images row says (None: no row). The device is rur's own on the phone (a touch screen with no keyboard), and
# said outright on the computers, since rur calls every screen Small.
STARTS = [
    ("place", "the place's switch on, on a computer", {"small": EVERY_SMALL, "place": True, "phone": False},
     False, "small", "small"),
    ("touch-phone", "the place's switch at \"touch\", on a phone", {"small": EVERY_SMALL, "place": "touch"},
     True, "small", "small"),
    ("touch-computer", "the place's switch at \"touch\", on a computer",
     {"small": EVERY_SMALL, "place": "touch", "phone": False}, False, "sharp", "sharp"),
    ("player-sharp", "the player's own setting at sharp, over the place's switch",
     {"small": EVERY_SMALL, "place": True, "player": "sharp"}, True, "sharp", "sharp"),
    ("player-small", "the player's own setting at small, the place's switch off",
     {"small": EVERY_SMALL, "player": "small", "phone": False}, False, "small", "small"),
    ("none-up", "no small sheet uploaded, the place and the player both asking for them",
     {"small": [], "place": True, "player": "small"}, True, "sharp", None),
    ("icons-up", "only the icons' small sheet uploaded, the place's switch on",
     {"small": ["outlined"], "place": True}, True, "icons", "small"),
    # (rur is Studio to the game: the copies DevSmallSheets names aren't there to draw, but they are what's named)
    ("dev", "none uploaded but Workspace's DevSmallSheets set before play, as in Studio, the place's switch on",
     {"small": [], "place": True, "dev": True}, True, "small", "small"),
]


def start_runs() -> list[Run]:
    runs = []
    for name, _, start, touch, _, _ in STARTS:
        steps: list[dict] = [{"t": 2.0, "read": "images"}, {"t": 2.05, "open": "settings"},
                             {"t": 2.85, "read": "state"}]
        if name == "place":
            # this one also reads the sheets' places out of the game's modules (judge_sheets), and then has the
            # place's switch turned off under the running HUD, which builds it again from the sharp sheets
            steps = [{"t": 1.0, "read": "sheets"}] + steps
            steps += [{"t": 2.9, "placeSheets": False}, {"t": 3.6, "read": "images", "as": "off"}]
        extra = ["--topbar-inset", "58"] + (["--device", "touch"] if touch else [])
        runs.append(Run("start-" + name, (844, 390) if touch else (1280, 720), steps, [(3.7, "")], touch, extra,
                        sheets="", start=start))
    # and a phone whose set is swapped back and forth, the HUD built again each time: what it holds before and after
    # (every instance under its ScreenGui by class, its bubbles, its idle tweens) and what was made and destroyed between
    steps = [{"t": 2.0, "watch": True}, {"t": 2.1, "read": "count", "as": "before"},
             {"t": 2.1, "read": "changes", "as": "moving-before"}]
    for i in range(SWAPS):
        steps.append({"t": round(2.2 + 0.7 * i, 2), "hudSheets": "small" if i % 2 == 0 else "sharp"})
    end = round(2.2 + 0.7 * SWAPS + 1.0, 2)
    steps += [{"t": end, "read": "count", "as": "after"}, {"t": end, "read": "changes", "as": "moving-after"},
              {"t": end, "read": "images"}]
    runs.append(Run("start-swaps", (844, 390), steps, [(end + 0.1, "")], True,
                    ["--topbar-inset", "58", "--device", "touch"], sheets="", start={"small": EVERY_SMALL}))
    return runs


# How many times the swaps' run changes the set: an even number, so it ends on the sharp set it started on.
SWAPS = 6


def png_size(path: str) -> tuple[int, int]:
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def half_out(box: list) -> list:
    """A rectangle (left, top, right, bottom) at half size, rounded outward to whole pixels."""
    return [box[0] // 2, box[1] // 2, -(-box[2] // 2), -(-box[3] // 2)]


def half_icon(box: list) -> list:
    """An icon's rectangle (left, top, right, bottom) in the small sheet: half its size, an odd side rounded up, at
    half its corner rounded down (tools/hud_atlas.py's small_rect)."""
    x, y = box[0] // 2, box[1] // 2
    return [x, y, x + -(-(box[2] - box[0]) // 2), y + -(-(box[3] - box[1]) // 2)]


def apart(boxes: list[tuple[str, list]]) -> tuple[list[str], float]:
    """Which of some rectangles (name, (left, top, right, bottom)) overlap, and the least gap between any two."""
    clashes, least = [], float("inf")
    for i, (a, p) in enumerate(boxes):
        for b, q in boxes[i + 1:]:
            gap = max(q[0] - p[2], p[0] - q[2], q[1] - p[3], p[1] - q[3])
            least = min(least, gap)
            if gap < 0:
                clashes.append("%s/%s" % (a, b))
    return clashes, least


def judge_sheets(r: dict | None):
    """The small sheets against their sharp ones, by the places the game's own modules hold (the fixture's "sheets"
    read) and the files' sizes: every rectangle of a small sheet inside it and clear of the next, and half its sharp
    one's, exactly, or rounded to whole pixels where the sharp one's has an odd coordinate, which is said."""
    if not isinstance(r, dict):
        check("the small sheets: their places are read from the game's modules", False, str(r)[:200])
        return
    sizes = {name: (png_size(sharp), png_size(small)) for name, (sharp, small) in SHEETS.items()}
    check("the small sheets: each file is half its sharp one's size across and down",
          all(2 * s[0] == b[0] and 2 * s[1] == b[1] for b, s in sizes.values()),
          ", ".join("%s %d x %d for %d x %d" % (name, s[0], s[1], b[0], b[1]) for name, (b, s) in sizes.items()))
    for name, what in (("buttons", "the bubble buttons'"), ("panels", "the glass's")):
        sharp, small = r[name]["sharp"], r[name]["small"]
        wrong, rounded, frames, boxes = [], [], 0, []
        width, height = sizes[name][1]
        for key in sorted(set(sharp) | set(small)):
            a, b = sharp.get(key), small.get(key)
            if not a or not b:
                wrong.append("%s is in one set only" % key)
                continue
            if a["fps"] != b["fps"] or [2 * n for n in b["size"]] != a["size"] or len(a["frames"]) != len(b["frames"]):
                wrong.append("%s: size %s for %s, %s frames for %s, rate %s for %s" % (
                    key, b["size"], a["size"], len(b["frames"]), len(a["frames"]), b["fps"], a["fps"]))
            for i, (fa, fb) in enumerate(zip(a["frames"], b["frames"])):
                frames += 1
                if [2 * fb[0], 2 * fb[1]] != fa:
                    wrong.append("%s frame %d at %s for %s" % (key, i + 1, fb, fa))
                box = [fb[0], fb[1], fb[0] + b["size"][0], fb[1] + b["size"][1]]
                boxes.append(("%s %d" % (key, i + 1), box))
                if box[0] < 0 or box[1] < 0 or box[2] > width or box[3] > height:
                    wrong.append("%s frame %d reaches outside its sheet: %s" % (key, i + 1, box))
            sa, sb = a.get("slice"), b.get("slice")
            if (sa is None) != (sb is None) or (sa and sb != half_out(sa)):
                wrong.append("%s: slice %s for %s" % (key, sb, sa))
            elif sa and [2 * n for n in sb] != sa:
                rounded.append("%s's slice %s for %s" % (key, [int(n) for n in sb], [int(n) for n in sa]))
            for field in ("margin", "radius", "push"):
                va, vb = a.get(field), b.get(field)
                if (va is None) != (vb is None) or (va is not None and abs(2 * vb - va) > 1e-6):
                    wrong.append("%s: %s %s for %s" % (key, field, vb, va))
        clashes, least = apart(boxes)
        check("the small sheets: %s %d frames are inside their sheet, clear of each other, and exactly half the sharp "
              "ones' places and sizes%s" % (what, frames, "; a pill's slice, whose middle row would be half pixels, "
                                            "is rounded outward" if rounded else ""),
              frames > 0 and not wrong and not clashes,
              "; ".join(wrong[:4] + clashes[:4]) or "%d px clear between frames at the least%s" % (
                  least, "; " + "; ".join(rounded) if rounded else ""))
    sharp, small = r["icons"]["sharp"], r["icons"]["small"]
    width, height = sizes["icons"][1]
    wrong, odd, boxes = [], 0, []
    for key in sorted(set(sharp) | set(small)):
        a, b = sharp.get(key), small.get(key)
        if not a or not b:
            wrong.append("%s is in one set only" % key)
            continue
        if b != half_icon(a):
            wrong.append("%s at %s for %s" % (key, b, a))
        if b[0] < 0 or b[1] < 0 or b[2] > width or b[3] > height:
            wrong.append("%s reaches outside its sheet: %s" % (key, b))
        odd += 1 if any(n % 2 for n in a) else 0
        boxes.append((key, b))
    clashes, _ = apart(boxes)
    # (the glow and the chevrons fill their cells, side by side, in both sheets: the gap is between the rest)
    cell = width // 8
    _, least = apart([(key, b) for key, b in boxes if (b[2] - b[0], b[3] - b[1]) != (cell, cell)])
    check("the small sheets: the icons' %d rectangles are inside their sheet, clear of each other, and half the sharp "
          "ones' size at half their corner; %d of the sharp ones have an odd corner or side, so those are rounded to "
          "whole pixels (the corner down, the size up)" % (len(boxes), odd),
          len(boxes) > 0 and not wrong and not clashes,
          "; ".join(wrong[:4] + clashes[:4]) or "%d px clear between icons at the least" % least)


def set_of(r: dict) -> str:
    """Which set an "images" read shows the HUD drawn from: "small", "sharp", "icons" (the icons from their small
    sheet and the bubbles from their sharp ones), or what's mixed."""
    by = r.get("by") or {}
    kinds = sorted(key for key, n in by.items() if n)
    if kinds == ["buttons.small", "icons.small", "panels.small"]:
        return "small"
    if kinds == ["buttons.sharp", "icons.sharp", "panels.sharp"]:
        return "sharp"
    if kinds == ["buttons.sharp", "icons.small", "panels.sharp"]:
        return "icons"
    return "mixed: " + ", ".join(kinds)


def judge_starts(runs: dict[str, Run]):
    judge_sheets(runs["start-place"].read("sheets"))
    for name, words, _, _, want, row in STARTS:
        run = runs["start-" + name]
        images, state = run.read("images") or {}, run.read("state") or {}
        said = state.get("hudImages")
        check("the small sheets: %s, the HUD starts %s and Settings %s" % (
            words, {"small": "on the small set", "sharp": "on the sharp set",
                    "icons": "with its icons small and its bubbles sharp"}[want],
            "has no HUD images row" if row is None else "says %s" % row),
              set_of(images) == want and state.get("window") == "settings" and said == row,
              "drawn from: %s (%s sharp, %s small); the row says %r%s" % (
                  set_of(images), images.get("sharp"), images.get("small"), said,
                  "" if state.get("window") == "settings" else "; Settings isn't open: " + run.problem))
    off = runs["start-place"].read("off") or {}
    check("the small sheets: the place's switch turned off under the running HUD builds it again from the sharp sheets",
          set_of(off) == "sharp",
          "drawn from: %s (%s sharp, %s small)" % (set_of(off), off.get("sharp"), off.get("small")))
    # what's made is unmade: each swap builds the HUD again, and it ends holding what it held
    swaps = runs["start-swaps"]
    a, b = swaps.read("before") or {}, swaps.read("after") or {}
    ma, mb = swaps.read("moving-before") or {}, swaps.read("moving-after") or {}
    classes = [((r.get("guis") or {}).get("Hud") or {}).get("classes") for r in (a, b)]
    check("the small sheets: the set swapped %d times, the HUD built again each time, it holds what it held: the same "
          "instances by class, bubbles and idle tweens, and as many destroyed as made" % SWAPS,
          bool(classes[0]) and classes[0] == classes[1] and a.get("instances") == b.get("instances")
          and pair(ma, "bubbles") == pair(mb, "bubbles") and pair(ma, "idles") == pair(mb, "idles")
          and (mb.get("added") or 0) > 0 and mb.get("added") == mb.get("removed")
          and set_of(swaps.read("images") or {}) == "sharp",
          "%s instances before and %s after; bubbles %s and %s; idle tweens %s and %s; %s made and %s destroyed; drawn "
          "from %s at the end" % (a.get("instances"), b.get("instances"), pair(ma, "bubbles"), pair(mb, "bubbles"),
                                  pair(ma, "idles"), pair(mb, "idles"), mb.get("added"), mb.get("removed"),
                                  set_of(swaps.read("images") or {})))


def fitted(rect: list, box: list) -> float:
    """The scale ScaleType.Fit draws a rectangle (x, y, w, h) at in a box (.., .., w, h)."""
    return min(box[2] / rect[2], box[3] / rect[3]) if rect[2] > 0 and rect[3] > 0 else 0.0


def image_maps(x: list, y: list) -> tuple[str, float]:
    """Whether an image drawn from a small sheet (`y`, a row of the fixture's "geometry" read) is its twin drawn from
    the sharp one (`x`) for a sheet half the size: "" or what's wrong; and how many screen pixels smaller an icon
    fitted to its box comes out (0 for anything else)."""
    sx, sy = x[6], y[6]
    if not sx.endswith(".sharp"):
        # not from one of the three sheets: the same image, and (where there is one) the same rectangle
        same = sx == sy and (sx == "" or x[7:] == y[7:])
        return "" if same else "%s %s, not %s %s" % (sy, y[7], sx, x[7]), 0.0
    kind = sx.split(".")[0]
    if sy != kind + ".small":
        return "drawn from %r" % sy, 0.0
    ra, rb = x[7], y[7]
    if x[8] != y[8]:
        return "scale type %s, not %s" % (y[8], x[8]), 0.0
    less = 0.0
    if kind == "icons":
        corner = [ra[0] // 2, ra[1] // 2]
        if rb != corner + [-(-ra[2] // 2), -(-ra[3] // 2)]:
            return "rectangle %s for %s" % (rb, ra), 0.0
        if x[8] == "Fit":
            # the art in the small rectangle is the sharp rectangle's at exactly half size: how big each is drawn
            ka, kb = fitted(ra, x[2:6]), fitted(rb, y[2:6])
            less = max(abs(ra[2] * ka - ra[2] / 2 * kb), abs(ra[3] * ka - ra[3] / 2 * kb))
    elif [2 * n for n in rb] != ra:
        return "rectangle %s for %s" % (rb, ra), 0.0
    if x[8] == "Slice":
        if y[9] != half_out(x[9]):
            return "slice %s for %s" % (y[9], x[9]), 0.0
        if abs(y[10] - 2 * x[10]) > 1e-4 * max(1.0, abs(x[10])):
            return "slice scale %s for %s" % (y[10], x[10]), 0.0
    return "", less


def judge_twin(name: str, small: Run, sharp: Run):
    """A screen drawn from the small sheets set beside the same screen, at the same moments, drawn from the sharp
    ones: every GuiObject where and as big as its twin, every image's rectangle, slice and scale its twin's for a
    sheet half the size, and no image naming a big sheet."""
    moved, mapped, named = [], [], []
    boxes = images = 0
    less = 0.0
    for moment, words in MOMENTS:
        a = (sharp.read("geometry-" + moment) or {}).get("objects")
        b = (small.read("geometry-" + moment) or {}).get("objects")
        if not a or not b or len(a) != len(b):
            moved.append("%s: %s GuiObjects from the sharp sheets, %s from the small ones" % (
                words, len(a or []), len(b or [])))
            continue
        for x, y in zip(a, b):
            boxes += 1
            if x[:2] != y[:2] or max(abs(p - q) for p, q in zip(x[2:6], y[2:6])) > 0.01:
                moved.append("%s: %s %s at %s, its twin %s %s at %s" % (
                    words, y[1], y[0], [round(n, 2) for n in y[2:6]], x[1], x[0], [round(n, 2) for n in x[2:6]]))
            if len(x) > 6 and len(y) > 6:
                images += 1
                problem, smaller = image_maps(x, y)
                less = max(less, smaller)
                if problem:
                    mapped.append("%s: %s %s" % (words, y[0], problem))
        r = small.read("images-" + moment) or {}
        if not (r.get("small") or 0) > 0 or r.get("sharp") != 0:
            named.append("%s: %s images name a sharp sheet, %s a small one: %s" % (
                words, r.get("sharp"), r.get("small"), ", ".join(r.get("sharpWhich") or [])))
        for key, (_, file) in SHEETS.items():
            reach = (r.get("most") or {}).get(key + ".small")
            if reach and (reach[0] > png_size(file)[0] or reach[1] > png_size(file)[1]):
                named.append("%s: a rectangle reaches %s in the %s' small sheet" % (words, reach, key))
    check("%s: drawn from the small sheets, every GuiObject is where and as big as from the sharp ones" % name,
          boxes > 0 and not moved, "; ".join(moved[:3]) or "%d boxes over three moments, each within 0.01 px" % boxes)
    check("%s: and every image's rectangle, slice and slice scale is its twin's for a sheet half the size" % name,
          images > 0 and not mapped,
          "; ".join(mapped[:3]) or "%d images; an icon fitted to its box is drawn %.2f px smaller at the most"
          % (images, less))
    check("%s: and no image under the HUD names a big sheet, at rest or with the backpack or the board open" % name,
          not named, "; ".join(named[:3]))


# The developer's phone drawn from the sharp sheets and from the small ones, for them to look at side by side
# (tools/shots/hud_small/): its screen as in DEVICES, at its three device pixels a point, at rest and with the backpack
# open. The small sheets blur at a phone's size (ui.md, Small sheets): this is where to see by how much.
PAIR_DEVICE = "iphone-16-pro-max"


def pair_run(small: bool) -> Run:
    spec = dict(DEVICES)[PAIR_DEVICE]
    w, h = (int(x) for x in spec.split()[0].split("x"))
    tag = "small" if small else "sharp"
    at = SETTLE + 1.3
    steps = [{"t": SETTLE, "device": spec}, {"t": at - 0.05, "read": "boxes"}, {"t": at + 0.1, "press": "Backpack"},
             {"t": at + GAP - 0.05, "read": "window"}]
    return Run("pair-" + tag, (w, h), steps, [(at, "hud_pair_" + tag), (at + GAP, "hud_pair_bag_" + tag)], True,
               sheets="", start=dict(SMALL_START) if small else {}, scale="3", shots=PAIR_SHOTS)


def stitch_pair(sharp: Run, small: Run) -> list[str]:
    """Sets the pair's pictures side by side: `hud_pair.png`, the whole screen sharp over small as a phone with three
    device pixels a point draws it, and `hud_pair_close.png`, each part of the HUD cut out and drawn twice its size,
    sharp over small, with the open backpack's window under them. Needs Pillow; without it the four pictures stand
    alone."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        note("Pillow isn't installed: the pair's pictures aren't set side by side")
        return []
    names = [os.path.join(PAIR_SHOTS, "hud_pair%s_%s.png" % (bag, tag)) for bag in ("", "_bag")
             for tag in ("sharp", "small")]
    if not all(os.path.isfile(n) for n in names):
        return []
    rest_sharp, rest_small, bag_sharp, bag_small = (Image.open(n).convert("RGB") for n in names)
    try:
        font = ImageFont.load_default(size=30)
    except TypeError:
        font = ImageFont.load_default()
    ink, dark, band = (235, 235, 235), (24, 24, 28), 44

    def stack(pieces: list[tuple[str, "Image.Image"]]) -> "Image.Image":
        out = Image.new("RGB", (max(p.width for _, p in pieces), sum(p.height + band for _, p in pieces)), dark)
        y = 0
        for words, p in pieces:
            ImageDraw.Draw(out).text((12, y + 4), words, fill=ink, font=font)
            out.paste(p, (0, y + band))
            y += p.height + band
        return out

    made = []
    whole = os.path.join(PAIR_SHOTS, "hud_pair.png")
    stack([("sharp: the sheets as uploaded", rest_sharp),
           ("small: the same sheets at half their size", rest_small)]).save(whole)
    made.append(whole)
    # each part, by its box on the screen in points (the fixture's "boxes" read), three device pixels a point
    boxes = {k: v for k, v in ((sharp.read("boxes") or {}).get("boxes") or {}).items() if v}
    k = 3

    def cut(image: "Image.Image", box: list, pad: float = 6) -> "Image.Image":
        left, top = max(0, int((box[0] - pad) * k)), max(0, int((box[1] - pad) * k))
        right = min(image.width, int((box[0] + box[2] + pad) * k))
        bottom = min(image.height, int((box[1] + box[3] + pad) * k))
        return image.crop((left, top, right, bottom))

    def twice(image: "Image.Image") -> "Image.Image":
        return image.resize((image.width * 2, image.height * 2), Image.NEAREST)

    def around(keys: list[str]) -> list | None:
        found = [boxes[key] for key in keys if key in boxes]
        if not found:
            return None
        left, top = min(b[0] for b in found), min(b[1] for b in found)
        return [left, top, max(b[0] + b[2] for b in found) - left, max(b[1] + b[3] for b in found) - top]

    pieces = []
    for words, keys in (("Settings", ["Settings"]), ("Shop, Aquarium and Sell", ["Menu"]), ("cash", ["Cash"]),
                        ("the hotbar", ["Backpack", "Ring"] + ["Slot%d" % i for i in range(1, 9)]),
                        ("the quest list", ["Quests"])):
        box = around(keys)
        if box:
            pieces.append(("%s, sharp (each device pixel drawn four times)" % words, twice(cut(rest_sharp, box))))
            pieces.append(("%s, small" % words, twice(cut(rest_small, box))))
    window = sharp.read("window")
    if window and window[4]:
        pieces.append(("the open backpack, sharp (as the phone draws it)", cut(bag_sharp, window[:4])))
        pieces.append(("the open backpack, small", cut(bag_small, window[:4])))
    if pieces:
        close = os.path.join(PAIR_SHOTS, "hud_pair_close.png")
        stack(pieces).save(close)
        made.append(close)
    return made


# The quiet HUD (wiki/systems/ui.md, A quiet HUD): what the HUD writes while nothing happens, at each quality level and
# with reduce motion, read from the fixture's count of every property written under its ScreenGui ("changes"); what it
# builds only when it's needed; and a press fitting no text. A HUD that writes nothing between events is one Roblox
# needn't draw again.
def kinds(r: dict) -> dict:
    found = r.get("kinds")
    return found if isinstance(found, dict) else {}


def pair(r: dict, field: str) -> tuple[int, int]:
    found = r.get(field)
    return (found[0], found[1]) if isinstance(found, list) and len(found) == 2 else (-1, -1)


def wrote_nothing(r: dict) -> tuple[bool, str]:
    return (r.get("watching") is True and r.get("writes") == 0 and r.get("added") == 0 and r.get("removed") == 0,
            "%s writes, %s made, %s gone: %s" % (r.get("writes"), r.get("added"), r.get("removed"),
                                                 ", ".join(r.get("which") or [])))


def shades(r: dict) -> int:
    """How many bubbles rest: the cooldown shades that aren't showing."""
    return pair(r, "bubbles")[0] - pair(r, "bubbles")[1]


def quiet_phone() -> hud_behaviour.Script:
    s = hud_behaviour.Script("quiet-phone", (844, 390), touch=True)
    slots = 5  # a phone's hotbar: a cooldown shade each, resting

    def changes(description: str, judge) -> None:
        s.check(description, judge, "changes")

    def clear() -> None:
        s.step(read="changes", **{"as": "clear"}).wait(0.05)

    s.step(ghosts=2).wait(0.8).step(watch=True).wait(0.05)
    clear()
    s.wait(2.0)
    # 8 stripes down the depth bar, the picked slot's glow, a bob for each of the two other players
    changes("at the top quality level the HUD's idle motion plays: the stripes, the glow, the bobs, the ring's swell",
            lambda r: (pair(r, "idles") == (11, 11) and (r.get("writes") or 0) > 500 and shades(r) == slots,
                       "idle tweens %s of %s playing, %s writes in 2 s, %s bubbles resting"
                       % (pair(r, "idles")[1], pair(r, "idles")[0], r.get("writes"), shades(r))))
    s.step(quality=0).wait(0.3)
    changes("at the lowest level none of it plays",
            lambda r: (pair(r, "idles") == (11, 0), "idle tweens %s of %s playing" % pair(r, "idles")[::-1]))
    s.step(ghosts=0).wait(2.5)
    clear()
    s.wait(2.0)
    changes("at the lowest level a HUD at rest writes nothing in two seconds, and makes and destroys nothing",
            wrote_nothing)
    s.tap("Hotbar.SizeRing", settle=0.6)
    changes("a tap on the ring still sloshes its water",
            lambda r: (kinds(r).get("Position", 0) > 20, "%s places written" % kinds(r).get("Position", 0)))
    s.wait(4.8)
    clear()
    s.wait(2.0)
    changes("and the water comes to rest again: nothing written", wrote_nothing)
    s.step(cool="flare", s=1.2).wait(0.5)
    changes("a slot cooling shows its shade, which wakes to be stepped with its bubble",
            lambda r: ((r.get("cooling") or {}).get("Slot3", 0) > 0 and shades(r) == slots - 1,
                       "Slot3's shade reaches %s, %s bubbles resting" % ((r.get("cooling") or {}).get("Slot3"),
                                                                        shades(r))))
    s.wait(1.6)
    changes("with the cooldown over its shade is gone and rests again",
            lambda r: ((r.get("cooling") or {}).get("Slot3") == 0 and shades(r) == slots,
                       "Slot3's shade reaches %s, %s bubbles resting" % ((r.get("cooling") or {}).get("Slot3"),
                                                                        shades(r))))
    s.step(ghosts=1).wait(0.7)
    changes("no face on the depth meter has a name tag until one is asked for",
            lambda r: (not r.get("tags"), "tags %s" % r.get("tags")))
    s.tap("DepthMeter.Face-101", settle=0.5)
    changes("a tap on a face builds its tag and shows it",
            lambda r: (isinstance(r.get("tags"), dict)
                       and r["tags"].get("Face-101") == {"shown": True, "name": "reefrunner"},
                       "tags %s" % r.get("tags")))
    s.step(ghosts=0).wait(0.3).step(quality=1).wait(0.6)
    clear()
    s.wait(2.0)
    changes("one level up only the bubbles' loops play: at rest every write is a bubble's frame",
            lambda r: (set(kinds(r)) == {"ImageRectOffset"} and pair(r, "idles")[1] == 0,
                       "written: %s; idle tweens playing %s" % (kinds(r), pair(r, "idles")[1])))
    s.step(quality=2).wait(0.6)
    clear()
    s.wait(2.0)
    changes("and from the level above that the idle motion is back",
            lambda r: (pair(r, "idles") == (9, 9) and (r.get("writes") or 0) > 500,
                       "idle tweens %s of %s playing, %s writes in 2 s"
                       % (pair(r, "idles")[1], pair(r, "idles")[0], r.get("writes"))))
    # Memory's line holds down what holds memory, not what moves (2026-11-23: on the developer's phone it had stopped
    # the bubbles' loops and the idle motion for good): the pace at the top with the level held at the bottom.
    s.step(quality=3, memory=0).wait(0.6)
    clear()
    s.wait(2.0)
    changes("with memory holding the level at the bottom and the pace at the top, all of it still plays",
            lambda r: (pair(r, "idles") == (9, 9) and kinds(r).get("ImageRectOffset", 0) > 0
                       and (r.get("writes") or 0) > 500,
                       "idle tweens %s of %s playing, %s bubble frames, %s writes in 2 s"
                       % (pair(r, "idles")[1], pair(r, "idles")[0], kinds(r).get("ImageRectOffset", 0),
                          r.get("writes"))))
    return s


def quiet_pc() -> hud_behaviour.Script:
    s = hud_behaviour.Script("quiet-pc", (1280, 720))
    s.step(quality=0).wait(4.0).step(watch=True).wait(0.05)
    s.step(read="changes", **{"as": "clear"}).wait(2.0)
    s.check("the PC layout at the lowest level: a HUD at rest writes nothing in two seconds", wrote_nothing, "changes")
    # the player board, open and at rest: with only you on it nothing is written at all; with six others drifting up
    # and down only their rows' depths change, and each face keeps the row it was told
    s.press("Players", settle=2.5)
    s.step(read="changes", **{"as": "clear"}).wait(2.0)
    s.check("the open player board at rest writes nothing either", wrote_nothing, "changes")
    s.step(ghosts=6).wait(2.5)
    s.step(read="changes", **{"as": "clear"}).wait(2.0)
    s.check("with six others on it only their depths' words are written, and the layout is asked where a face's row "
            "is twice a second (every frame, for every face, until 2026-11-21)",
            lambda r: (set(kinds(r)) <= {"Text"} and 0 < (r.get("asks") or 0) <= 7 * 6,
                       "written: %s; asked %s times in 2 s for 7 faces" % (kinds(r), r.get("asks"))), "changes")
    return s


def quiet_reduce() -> hud_behaviour.Script:
    s = hud_behaviour.Script("quiet-reduce", (844, 390), touch=True)
    s.step(reduce=True).wait(4.0).step(watch=True).wait(0.05)
    s.step(read="changes", **{"as": "clear"}).wait(2.0)
    # At the top level reduce motion keeps the size ring's small running swell, as it always has (the stripes, the
    # glow, the bobs and the bubbles' loops were still with it before 2026-11-21 too): the ring is all that's written.
    s.check("with reduce motion on at the top quality level, a HUD at rest writes only the size ring's water",
            lambda r: (r.get("watching") is True and (r.get("writes") or 0) > 0 and r.get("added") == 0
                       and r.get("removed") == 0
                       and all(w.split(".")[0] in ("Water", "BackWave", "Bubble") for w in (r.get("which") or ["?"])),
                       "%s writes, %s made, %s gone: %s" % (r.get("writes"), r.get("added"), r.get("removed"),
                                                            ", ".join(r.get("which") or []))), "changes")
    s.step(quality=0).wait(4.0)
    s.step(read="changes", **{"as": "clear"}).wait(2.0)
    s.check("and at the lowest level, with reduce motion or without, it writes nothing", wrote_nothing, "changes")
    return s


def quiet_press() -> hud_behaviour.Script:
    s = hud_behaviour.Script("quiet-press", (844, 390), touch=True)
    s.wait(0.8).step(watch=True).wait(0.05)
    s.step(read="changes", **{"as": "clear"}).wait(0.05)
    # a tap a tenth of a second long, as a finger's is: rur's own lifts in the frame it lands
    s.tap("Rows.q2", hold=0.1, settle=0.9)
    s.check("the first tap on a quest row fits its text once, as its press scale is made",
            lambda r: (0 < (r.get("fits") or 0) <= 12, "%s fits" % r.get("fits")), "changes")
    s.tap("Rows.q2", hold=0.1, settle=0.9)
    s.check("a tap after that fits no text at all (every frame of a press fitted all of it until 2026-11-21)",
            lambda r: (r.get("fits") == 0, "%s fits" % r.get("fits")), "changes")
    s.step(cash=50000).wait(1.6)
    s.check("cash going up bumps its counter, its words growing with it: fitted twice, not every frame",
            lambda r: (0 < (r.get("fits") or 0) <= 12, "%s fits" % r.get("fits")), "changes")
    # (a hold left up after the bump would let Roblox's Text Size setting draw those words over their boxes)
    s.check("and once the bump and the taps have settled, every scale's text is held at the size it rests at",
            lambda r: (r.get("holds") == [], "holds off: %s" % r.get("holds")))
    # what's built only when it's needed
    every, same = hud_behaviour.every, hud_behaviour.same
    s.check("with no window open the HUD holds no window, and on a touch screen no tooltip",
            every(same("windowBuilt", False), same("tipBuilt", False)))
    s.press("Backpack", settle=0.9).check("a window is built as it opens",
                                          every(same("window", "bag"), same("windowBuilt", True)))
    s.press("Backpack", settle=1.2).check("and is gone once it has closed",
                                          every(same("window", None), same("windowBuilt", False)))
    return s


QUIET = [quiet_phone, quiet_pc, quiet_reduce, quiet_press]


def rounded(box) -> list[int] | None:
    return [round(x) for x in box] if box else None


def judge_play(run: Run):
    keys = run.read("bound") or {}
    wrong = sorted(k for k in set(KEYS) | set(keys) if KEYS.get(k) != keys.get(k))
    check("every key is bound to its action", bool(keys) and not wrong,
          ", ".join("%s: %s, not %s" % (k, keys.get(k), KEYS.get(k)) for k in wrong))
    r = run.read("play") or {}
    want = {"Menu", "Backpack", "Quests", "DepthMeter", "Compass", "Hotbar"}
    have = set(r.get("parts", []))
    check("the HUD builds", r.get("gui") and want <= have, "visible: %s" % sorted(have))
    check("with a mouse there's no shift lock button: Shift is", "ShiftLock" not in have, "visible: %s" % sorted(have))
    check("the HUD stays small",
          0 < r.get("guiObjects", 0) <= (FALLBACK_BUDGET if run.sheets in FALLBACK_SHEETS else BUDGET),
          "%s GuiObjects" % r.get("guiObjects"))
    check("the HUD scales to the screen", r.get("scale", 0) > 0.7, "UIScale %.2f" % r.get("scale", 0))
    check("no text Roblox's Text Size setting could resize", r.get("loose") == 0,
          "%s loose, first %s" % (r.get("loose"), r.get("looseWhich")))
    for action, title in (("Backpack", "Backpack"), ("Shop", "Shop"), ("Sell", "Sell"), ("Guide", "Backpack")):
        r = run.read("open-" + action) or {}
        check("%s opens its window" % action, r.get("window") and r.get("title") == title,
              "window %s, title %r" % (r.get("window"), r.get("title")))
        check("%s: none of its text could be resized either" % action, r.get("loose") == 0,
              "%s loose, first %s" % (r.get("loose"), r.get("looseWhich")))
    r = run.read("open-settings") or {}
    check("the settings window opens, and none of its text could be resized", r.get("window") and r.get("loose") == 0,
          "window %s, title %r, %s loose, first %s" % (r.get("window"), r.get("title"), r.get("loose"), r.get("looseWhich")))
    rows = r.get("settingsRows") or []
    check("settings has the sea's two sliders and the graphics row, and tells the water 20% and 0% to start",
          "sea transparency" in rows and "whitecap transparency" in rows and "graphics" in rows
          and abs((r.get("seaTransparency") or -1) - 0.2) < 1e-6 and r.get("whitecapTransparency") == 0,
          "rows %s, SeaTransparency %s, WhitecapTransparency %s"
          % (rows, r.get("seaTransparency"), r.get("whitecapTransparency")))
    # the HUD images row is there only where a small sheet can be drawn (ui.md, Small sheets): in the game since the
    # three went up (2026-11-21), right after the HUD's size, and not in a run drawn without its bubble sheets
    if run.small_up():
        check("settings has the HUD images row after the HUD size, where the small sheets are there to draw",
              "HUD images" in rows and rows.index("HUD images") == rows.index("HUD size") + 1, "rows %s" % rows)
    else:
        check("with no small sheet there to draw, settings has no HUD images row: nothing to choose",
              "HUD images" not in rows, "rows %s" % rows)
    r = run.read("open-aquarium") or {}
    check("the Aquarium's window opens", r.get("window") and r.get("title") == "Aquarium" and r.get("loose") == 0,
          "window %s, title %r, %s loose" % (r.get("window"), r.get("title"), r.get("loose")))
    r = run.read("closed") or {}
    check("the same key closes it", r.get("window") is False, "window %s" % r.get("window"))
    r = run.read("slot3") or {}
    check("a number key picks its slot", r.get("lifted") == ["Slot3"], "lifted %s" % r.get("lifted"))


def judge_taps(run: Run):
    r = run.read("play") or {}
    check("a touch screen gets the boost button", "Boost" in r.get("parts", []), "visible: %s" % sorted(r.get("parts", [])))
    check("and the shift lock button, off to start", "ShiftLock" in r.get("parts", []) and r.get("shiftLock") is False,
          "visible: %s, on %s" % (sorted(r.get("parts", [])), r.get("shiftLock")))
    r = run.read("slot2") or {}
    check("a tap picks a hotbar slot", r.get("lifted") == ["Slot2"], "lifted %s" % r.get("lifted"))
    r = run.read("shift") or {}
    check("a tap on the shift lock button turns shift lock on", r.get("shiftLock") is True, "on %s" % r.get("shiftLock"))
    r = run.read("bag") or {}
    check("a tap on the rail opens the backpack", r.get("window") and r.get("title") == "Backpack",
          "window %s, title %r" % (r.get("window"), r.get("title")))
    r = run.read("settings") or {}
    # nine rows, and the admin panel's switch for admins (anyone in Studio, as here: Admin) since 2026-11-14, and the
    # HUD images row where a small sheet can be drawn (in the game since the three went up, 2026-11-21)
    rows = r.get("settingsRows") or []
    check("on a phone the settings rows scroll, as they're taller than its window",
          r.get("title") == "Settings" and r.get("settingsScrolls") is True
          and len(rows) == 9 + (1 if "admin panel" in rows else 0) + (1 if run.small_up() else 0),
          "title %r, scrolls %s, %d rows" % (r.get("title"), r.get("settingsScrolls"), len(rows)))


def judge_device(name: str, run: Run):
    r = run.read("boxes")
    if not r:
        check("%s: the HUD draws" % name, False, str(run.data.get("boxes") or run.problem)[:300])
        return
    boxes = {k: v for k, v in r["boxes"].items() if v}
    safe = r["safe"]
    hud = [k for k in boxes if not k.startswith("Roblox")]
    touch = run.touch
    shift = boxes.get("ShiftLock")
    boost = boxes.get("Boost")
    # on the right since 2026-11-14 (the user: "Put the shift lock icon on the right"): up and to the left of the boost
    # button, in its lower right corner of the screen
    check("%s: %s" % (name, "the shift lock button up and left of the boost button, at the bottom right" if touch
                      else "no shift lock button"),
          (bool(shift) and bool(boost) and shift[0] + shift[2] / 2 > safe[0] + safe[2] * 0.6
           and shift[0] + shift[2] / 2 < boost[0] + boost[2] / 2 and shift[1] + shift[3] / 2 < boost[1] + boost[3] / 2
           and shift[1] + shift[3] > safe[1] + safe[3] * 0.5) if touch else not shift,
          "box %s, boost %s, safe %s" % (rounded(shift) if shift else None, rounded(boost) if boost else None,
                                         rounded(safe)))
    outside = [k for k in hud if not inside(boxes[k], safe)]
    check("%s: every part inside the safe area" % name, not outside,
          ", ".join("%s %s" % (k, rounded(boxes[k])) for k in outside) + " safe %s" % rounded(safe))
    clashes = []
    keys = sorted(boxes)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if frozenset((a, b)) in TOUCHING or (a.startswith("Roblox") and b.startswith("Roblox")):
                continue
            o = overlap(boxes[a], boxes[b])
            if o > 0.5:
                clashes.append("%s/%s %.0fpx" % (a, b, o))
    check("%s: no part overlaps another or Roblox's buttons" % name, not clashes, ", ".join(clashes))
    rb = boxes.get("Roblox2")
    if rb:
        o = (r.get("chipOutline") if r.get("chipOutline") is not None else 2) * r["layout"]
        row = {
            "Settings": [boxes["Settings"][1] - o, boxes["Settings"][1] + boxes["Settings"][3] + o],
            "Cash": [boxes["Cash"][1] - o, boxes["Cash"][1] + boxes["Cash"][3] + o],
        }
        off = [
            "%s %.1f..%.1f" % (k, v[0], v[1]) for k, v in row.items()
            if abs(v[0] - rb[1]) > 1 or abs(v[1] - (rb[1] + rb[3])) > 1
        ]
        gap = boxes["Settings"][0] - o - (rb[0] + rb[2])
        check("%s: top row on Roblox's buttons' line" % name, not off and abs(gap - 8) <= 1,
              "Roblox %.1f..%.1f, %s, gap %.1f" % (rb[1], rb[1] + rb[3], ", ".join(off), gap))
    check("%s: smallest text %.1f px" % (name, r["smallest"]), r["smallest"] >= 6.8,
          "scale %.2f, %s" % (r["layout"], r["which"]))
    check("%s: no text Roblox's Text Size setting could resize" % name, r.get("loose") == 0,
          "%s loose, first %s" % (r.get("loose"), r.get("looseWhich")))
    check("%s: %d GuiObjects" % (name, r["objects"]),
          r["objects"] <= (FALLBACK_BUDGET if run.sheets in FALLBACK_SHEETS else BUDGET))
    w = run.read("window")
    check("%s: the backpack fits the screen" % name, bool(w) and bool(w[4]) and inside(w[:4], safe),
          "window %s safe %s" % (rounded(w[:4]) if w else None, rounded(safe)))
    r = run.read("board") or {"boxes": {}}
    boxes = {k: v for k, v in r["boxes"].items() if v}
    b = boxes.get("Board")
    clashes = [] if not b else [
        "%s %.0fpx" % (k, overlap(b, v)) for k, v in boxes.items()
        if k not in ("Board", "Meter") and overlap(b, v) > 0.5
    ]
    check("%s: the player board fits, clear of the rest" % name, bool(b) and inside(b, safe) and not clashes,
          "board %s safe %s %s" % (rounded(b), rounded(safe), ", ".join(clashes)))


def judge_chat(name: str, want: str, run: Run):
    r = run.read("boxes") or {"boxes": {}, "safe": None}
    boxes = {k: v for k, v in r["boxes"].items() if v}
    safe, c = r["safe"], boxes.get("Chat")
    quests = boxes.get("Quests")
    if not (c and quests):
        check("%s: chat's stand-in and the quest list draw" % name, False, str(sorted(boxes)) + " " + run.problem)
        return
    clashes = ["%s %.0fpx" % (k, overlap(c, v)) for k, v in boxes.items()
               if k not in ("Chat", "Quests") and not k.startswith("Roblox") and overlap(c, v) > 0.5]
    check("%s: chat open, clear of the HUD's other parts" % name, not clashes, ", ".join(clashes))
    if want == "down":
        ok = quests[1] >= c[1] + c[3] and inside(quests, safe) and not clashes
        check("%s: chat open, the quest list moves under it" % name, ok,
              "chat bottom %.0f, quests %s, %s" % (c[1] + c[3], rounded(quests), ", ".join(clashes)))
    else:
        gone = quests[0] + quests[2] <= 0.5
        check("%s: chat open, the quest list slides away" % name, gone, "quests %s" % rounded(quests))


def main(argv: list[str]):
    global SRC, SHOTS
    args = argv[1:]
    if "--src" in args:
        SRC = os.path.abspath(args[args.index("--src") + 1])
        SHOTS += "_src"  # pictures of changed code stay apart from the game's
    jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else 3
    Run.scale = args[args.index("--scale") + 1] if "--scale" in args else ""
    only = args[args.index("--only") + 1] if "--only" in args else ""
    Run.sheets = args[args.index("--sheets") + 1] if "--sheets" in args else ""
    if Run.sheets not in ("", "none", "buttons", "small"):
        sys.exit("--sheets takes none, buttons or small, not %r" % Run.sheets)
    if Run.sheets:
        SHOTS += "_" + Run.sheets  # a fallback's pictures, and the small set's, stay apart from the game's
    small = Run.sheets == "small"
    modes = [a for a in args if a in ("devices", "mockup", "chat", "behaviour", "quiet", "fallback", "sheets", "pair")]
    if not os.path.isfile(RUR):
        sys.exit("rur-native isn't installed (rokit install), and SE_RUR doesn't name one: " + RUR)
    missing = [path for path in SMALL.values() if not os.path.isfile(path)]
    if missing:
        sys.exit("the small sheets aren't made (each tool's `small` makes its own): " + ", ".join(missing))

    devices = DEVICES[:2] if "mockup" in modes else DEVICES if ("devices" in modes or not modes) else []
    chats = CHAT if ("chat" in modes or "devices" in modes or not modes) else []
    behaviour = ("behaviour" in modes or not modes) and not only
    # (its counts are of the bubbles and their shades, so it's for a run that draws every sheet, sharp or small)
    quiet = ("quiet" in modes or not modes) and not only and Run.sheets not in FALLBACK_SHEETS
    # the fallbacks, in a run that draws every sheet (one drawn with --sheets is a fallback all through already)
    fallbacks = fallback_runs() if ("fallback" in modes or not modes) and not only and not Run.sheets else []
    # the small sheets' own checks, in the game's run: each sheet against its sharp one, and what chooses the set as
    # the HUD starts (a run drawn from them all through, --sheets small, has their twins instead)
    starts = start_runs() if ("sheets" in modes or not modes) and not only and not Run.sheets else []
    devices = [d for d in devices if only in d[0]]
    chats = [c for c in chats if only in c[0]]
    play = None if modes or only else play_run()
    taps = None if modes or only else taps_run()
    # drawn from the small sheets, each screen has a twin drawn from the sharp ones, to be set beside it
    twins = [device_run(n, s, sheets="", tag="twin", start={}, compare=True, pictures=False) for n, s in devices] \
        if small else []
    # the developer's phone, sharp and small, side by side
    pair = [pair_run(False), pair_run(True)] if "pair" in modes or (small and not modes and not only) else []

    os.makedirs(SHOTS, exist_ok=True)
    if pair:
        os.makedirs(PAIR_SHOTS, exist_ok=True)
    runs: list[Run] = [run for run in (play, taps) if run]
    runs += [device_run(n, s, compare=small) for n, s in devices] + [chat_run(n, s) for n, s, _ in chats]
    runs += [run for _, run in fallbacks] + starts + twins + pair
    started = time.time()
    scenarios: list = []
    with tempfile.TemporaryDirectory(prefix="hud_check_") as work:
        if behaviour:
            # what opens and closes what (tools/hud_behaviour.py): real taps, holds, drags and keys through rur
            scenarios = hud_behaviour.runs(Run, work)
        elif "sheets" in modes:
            # with the small sheets' own checks, the scenario that taps Settings' HUD images row
            script = hud_behaviour.sheets_phone()
            scenarios = [(hud_behaviour._run(Run, script), script)]
        if quiet:
            scenarios += [(hud_behaviour._run(Run, script), script) for script in (make() for make in QUIET)]
        runs += [run for run, _ in scenarios]
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            list(pool.map(lambda run: run.go(work), runs))
    took = time.time() - started

    by_name = {run.name: run for run in runs}
    if play:
        judge_play(play)
    if taps:
        judge_taps(taps)
    for name, _ in devices:
        judge_device(name, by_name["device-" + name])
    for name, _, want in chats:
        judge_chat(name, want, by_name["chat-" + name])
    for name, run in fallbacks:
        judge_device(name, run)
    for run in twins:
        name = run.name[len("twin-"):]
        judge_twin(name, by_name["device-" + name], run)
    if starts:
        judge_starts(by_name)
    made = stitch_pair(pair[0], pair[1]) if pair else []
    if pair:
        check("the developer's phone is drawn sharp and small, side by side, for them to look at",
              len(made) == 2, ", ".join(os.path.relpath(m, ROOT) for m in made) or "no pictures: " + pair[0].problem)
    for run, script in scenarios:
        hud_behaviour.judge(check, run, script)
    problems = ["%s: %s" % (run.name, run.problem) for run in runs if run.problem]
    check("every run finished", not problems, "; ".join(problems)[:600])
    errors = sorted({"%s: %s" % (run.name, e) for run in runs for e in run.errors if not known(e)})
    for run in runs:
        if any(known(e) for e in run.errors):
            note("%s: rur can't settle the quest list's height where the hotbar caps it (it flips a pixel each pass); "
                 "Studio settles it with no error (see KNOWN in this file)" % run.name)
    check("no HUD script errors", not errors, "; ".join(errors)[:600])

    for text in notes:
        print("NOTE " + text)
    if any(text.startswith("fonts:") for text in notes):
        print("NOTE that text is narrower than in Studio, so a line that wraps there may not here (see this file's top)")
    failed = [n for n, ok, _ in results if not ok]
    print("%d passed, %d failed; %d runs in %.1f s (%.1f s of rur, %d at once); pictures in %s" % (
        len(results) - len(failed), len(failed), len(runs), took, sum(run.seconds for run in runs), jobs,
        os.path.relpath(SHOTS, ROOT)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
