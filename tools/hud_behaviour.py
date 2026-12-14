"""The HUD's behaviour, offline in rur: what opens and closes what, and what mustn't (wiki/systems/ui.md, What closes
what). tools/hud_check.py runs these with its other checks (`python tools/hud_check.py behaviour` runs only these).

Each scenario plays a fresh HUD in rur with real input from rur's own pointer and keyboard (taps, holds, right-clicks,
drags, the wheel, keys), timed against the fixture's steps (tests/rur/Hud.luau: its key actions through Hud.action,
the HUD's back, Roblox's menu opening, cash, alerts, scrolling), and reads back what's open, asked, shown and held
after each thing it does (the fixture's "state" read). Every check says what a player would expect.

What these can't see, which a Studio playtest or a phone still has to: Roblox's own Esc and menu (MenuOpened is
called straight), the Input Action System delivering a key (Hud.action is called as Pressed would), a phone's
vibration, real touch scrolling's feel, and how any of it feels under a thumb.
"""
from __future__ import annotations

import json
from typing import Any, Callable

Check = Callable[[dict], tuple[bool, str]]


class Script:
    """A scenario: rur actions and fixture steps on one clock, and the checks to make on its reads."""

    def __init__(self, name: str, viewport: tuple[int, int], touch: bool = False, start: dict | None = None):
        self.name = name
        self.viewport = viewport
        self.touch = touch
        # how the small sheets stand as the HUD starts (hud_check.Run's `start`); None: as the whole check has them
        self.start = start
        self.t = 1.2  # the HUD running first
        self.steps: list[dict] = []
        self.actions: list[dict] = []
        self.checks: list[tuple[str, str, Check]] = []

    def wait(self, dt: float) -> "Script":
        self.t += dt
        return self

    def step(self, **kw: Any) -> "Script":
        self.steps.append({"t": round(self.t, 3), **kw})
        return self

    def act(self, **kw: Any) -> "Script":
        self.actions.append({"t": round(self.t, 3), **kw})
        return self

    def tap(self, node: str | None = None, x: float | None = None, y: float | None = None, hold: float = 0,
            button: int = 1, anchor: tuple[float, float] | None = None, offset: tuple[float, float] | None = None,
            settle: float = 0.6) -> "Script":
        a: dict[str, Any] = {"type": "click"}
        if node:
            a["node"] = node
        else:
            a["x"], a["y"] = x, y
        if hold:
            a["hold"] = hold
        if button != 1:
            a["button"] = button
        if anchor:
            a["anchor"] = {"x": anchor[0], "y": anchor[1]}
        if offset:
            a["offset"] = {"x": offset[0], "y": offset[1]}
        self.act(**a)
        return self.wait(hold + settle)

    def drag(self, start: dict, end: dict, duration: float = 0.25, settle: float = 0.6) -> "Script":
        self.act(type="drag", **{"from": start, "to": end}, steps=12, duration=duration)
        return self.wait(duration + settle)

    def move(self, x: float, y: float, settle: float = 0.6) -> "Script":
        self.act(type="move", x=x, y=y)
        return self.wait(settle)

    def key(self, name: str, settle: float = 0.6) -> "Script":
        self.act(type="key", key=name, down=True)
        self.wait(0.05)
        self.act(type="key", key=name, down=False)
        return self.wait(settle)

    def press(self, action: str, settle: float = 0.7) -> "Script":
        self.step(press=action)
        return self.wait(settle)

    def check(self, description: str, judge: Check, read: str = "state") -> "Script":
        """Reads the HUD now (the fixture's "state" read, or another: "changes") and judges what it says."""
        label = "c%d" % len(self.checks)
        self.step(read=read, **{"as": label})
        self.checks.append((label, description, judge))
        return self.wait(0.05)


def same(field: str, want: Any) -> Check:
    return lambda s: (s.get(field) == want, "%s %r" % (field, s.get(field)))


def every(*judges: Check) -> Check:
    def judge(s: dict) -> tuple[bool, str]:
        results = [j(s) for j in judges]
        return all(ok for ok, _ in results), ", ".join(d for _, d in results)
    return judge


# Points clear of every part of the HUD, where a tap is a tap on the open water (outside any window): the PC layout
# at 1280 x 720, the phone's at 844 x 390.
PC_SEA = (60, 660)
PHONE_SEA = (40, 330)


def windows_pc() -> Script:
    """Opening, switching and closing windows with a mouse and keys, and the taps that mustn't close one."""
    s = Script("behaviour-windows", (1280, 720))
    s.tap("Root.Backpack").check("a tap on the Backpack opens it", same("window", "bag"))
    s.tap("Grid.chum").check("a tap on an item inside the open backpack picks it and leaves the window open",
                             every(same("window", "bag"), same("picked", "Chum Bucket")))
    s.tap("Hotbar.Slot7.Box").check("a tap on an empty hotbar slot while the backpack is open leaves it open",
                                    same("window", "bag"))
    s.tap("Hotbar.Slot2.Box").check("a tap on a hotbar slot over an open window uses it and leaves the window open",
                                    every(same("window", "bag"), same("selected", 2)))
    s.tap("Root.Cash").check("cash's + over an open backpack shows the shop", same("window", "shop"))
    s.tap("Root.Cash").check("cash's + again leaves the shop open (it shows the shop, it doesn't toggle it)",
                             same("window", "shop"))
    s.press("Backpack").check("B over the shop swaps to the backpack", same("window", "bag"))
    s.press("Backpack").check("B again closes the backpack", same("window", None))
    s.press("Sell").check("V opens sell", same("window", "sell"))
    s.tap(x=PC_SEA[0], y=PC_SEA[1]).check("a tap on the dimmed screen outside the window closes it",
                                          every(same("window", None), same("scrim", False)))
    # the Field Guide is the backpack's last tab since 2026-11-14 ("Move the guide into the backpack")
    s.press("Guide").check("F opens the backpack on its last tab, the Field Guide",
                           every(same("window", "bag"), same("tab", "guide")))
    s.step(back=True).wait(0.6).check("back (Esc, a gamepad's B) closes the open window", same("window", None))
    s.press("Shop").step(menu=True).wait(0.6).check("Roblox's menu opening closes the open window",
                                                     same("window", None))
    s.step(press="Backpack").wait(0.05).step(press="Backpack").wait(0.05).step(press="Backpack").wait(0.8)
    s.check("B three times fast ends with the backpack open", every(same("window", "bag"), same("windowShown", True)))
    s.tap("Header.Close", offset=(0, 20)).check(
        "a tap a few pixels below the X, inside its thumb-sized reach, closes the window", same("window", None))
    s.press("Shop").tap("Header.Grab", settle=0.4).check("a tap on the window's header leaves it open",
                                                          same("window", "shop"))
    s.drag({"node": "Header.Grab"}, {"node": "Header.Grab", "offset": {"x": 0, "y": 24}}, duration=0.5)
    s.check("a short slow pull on the header springs back, the window open", same("window", "shop"))
    s.drag({"node": "Header.Grab"}, {"node": "Header.Grab", "offset": {"x": 0, "y": 320}}, duration=0.12)
    s.check("a long fast pull down throws the window away", same("window", None))
    return s


def confirm_pc() -> Script:
    """The confirm before a purchase: modal, one level a tap, and nothing bought but by its own button."""
    s = Script("behaviour-confirm", (1280, 720))
    s.press("Shop")
    s.tap("Cards.chum.Price").check("a tap on a price asks first, its yes naming the price",
                                    every(same("confirm", True), same("yes", "buy $120")))
    s.tap("Cards.flare.Price").check(
        "with the confirm up, a tap on another price behind it only cancels the confirm",
        every(same("confirm", False), same("window", "shop"), same("cash", 46602)))
    s.tap("Cards.chum.Price").step(back=True).wait(0.5).check(
        "back closes the confirm and not the window under it", every(same("confirm", False), same("window", "shop")))
    s.tap("Cards.chum.Price").press("Backpack", settle=0.5).press("Slot3", settle=0.5).check(
        "keys wait while a confirm asks: no window swap, no item used",
        every(same("confirm", True), same("window", "shop"), same("selected", 1)))
    s.tap("Confirm.Content.Actions.Cancel").check("cancel closes the confirm and buys nothing",
                                                  every(same("confirm", False), same("cash", 46602)))
    s.tap("Cards.chum.Price", settle=0.05).tap("Confirm.Content.Actions.Yes", settle=0.5).check(
        "a tap on yes in the confirm's first moments (the end of the tap that opened it) does nothing",
        every(same("confirm", True), same("cash", 46602)))
    s.tap("Confirm.Content.Actions.Yes", settle=0.15).check(
        "the bought item flies into the Backpack", lambda st: (st.get("flyers") == 1, "%s flying" % st.get("flyers")))
    s.wait(0.65).check(
        "yes buys it: the confirm closes, the window stays, and the alert line says so over the window",
        every(same("confirm", False), same("window", "shop"), same("cash", 46482),
              lambda st: (st.get("alert") == "bought Chum Bucket" and (st.get("alertZ") or 0) > 60,
                          "alert %r at ZIndex %s" % (st.get("alert"), st.get("alertZ")))))
    s.step(cash=50).wait(0.3)
    s.tap("Cards.chum.Price").check(
        "too little cash: no confirm, and the alert line says how much more, over the window",
        every(same("confirm", False), lambda st: ("you need $70 more" == st.get("alert"), "alert %r" % st.get("alert"))))
    s.step(cash=1000).wait(0.3)
    s.tap("Cards.chum.Price", hold=1.1).check("holding a price buys it at once, with no confirm",
                                              every(same("confirm", False), same("cash", 880)))
    s.tap("Cards.flare", anchor=(0.5, 0.25)).check("a tap anywhere on a shop card asks to buy it too",
                                                   every(same("confirm", True), same("yes", "buy $300")))
    s.tap(x=320, y=200).check("a tap outside the confirm, on the window behind it, only cancels it",
                              every(same("confirm", False), same("window", "shop"), same("cash", 880)))
    return s


def cards_pc() -> Script:
    """Details cards with a mouse: what opens them and what closes them, one thing a tap."""
    s = Script("behaviour-cards", (1280, 720))
    s.tap("Hotbar.Slot2.Box", hold=0.7).check("holding a slot opens its card", same("card", True))
    s.tap(x=640, y=360).check("a tap on the open water closes the card", same("card", False))
    s.tap("Hotbar.Slot5.Box", button=2).check("a right-click on a slot opens its card", same("card", True))
    s.step(back=True).wait(0.4).check("back closes the card", same("card", False))
    s.press("Backpack")
    s.tap("Grid.tooth", hold=0.7).check("holding an item in the backpack opens its card", same("card", True))
    s.tap("Window.Body.Picked", anchor=(0.5, 0.95)).check(
        "a tap inside the window but outside the card closes only the card",
        every(same("card", False), same("window", "bag")))
    s.tap("Grid.tooth", hold=0.7)
    s.tap(x=PC_SEA[0], y=PC_SEA[1]).check("a tap outside the window with a card open closes only the card",
                                          every(same("card", False), same("window", "bag")))
    s.tap(x=PC_SEA[0], y=PC_SEA[1]).check("the next tap outside closes the window", same("window", None))
    return s


def tips_pc(where: dict) -> Script:
    """Tooltips under a mouse: they name what the mouse rests on and go when it, or what it names, goes. `where` is
    each part's middle on the screen, measured by a first run (locate)."""
    s = Script("behaviour-tips", (1280, 720))
    slot = where.get("Hotbar.Slot3.Box") or [0, 0]
    s.move(640, 300, settle=0.2).move(slot[0], slot[1], settle=0.8)
    s.check("resting the mouse on a slot names it in a tooltip", same("tip", "Glow Flare"))
    # (a hover lifts the slot a little: its words are held at the lifted size while the mouse rests there, and put
    # back once it has gone, or Roblox's Text Size setting would cap them at the wrong size)
    s.check("and the lifted slot's words are held at its lifted size",
            lambda r: (r.get("holds") == [], "holds off: %s" % r.get("holds")))
    s.move(640, 300, settle=0.3).check("moving off it takes the tooltip away", same("tip", None))
    s.wait(0.6).check("and its words are held at rest again",
                      lambda r: (r.get("holds") == [], "holds off: %s" % r.get("holds")))
    s.press("Backpack", settle=0.9)
    cell = where.get("Window.Body.Items.Grid.squid") or [0, 0]
    s.move(cell[0], cell[1], settle=0.9)
    s.check("resting the mouse on an item in the backpack names it", same("tip", "Glowing Squid"))
    s.press("Backpack", settle=0.8).check("closing the window under the mouse takes its item's tooltip with it",
                                          every(same("window", None), same("tip", None)))
    return s


# What tips_pc moves the mouse to, and what has to be open for it to be there.
TIPS_LOCATE = [
    {"t": 1.2, "where": ["Hotbar.Slot3.Box"], "as": "w1"},
    {"t": 1.3, "press": "Backpack"},
    {"t": 2.3, "where": ["Window.Body.Items.Grid.squid"], "as": "w2"},
]


def lists_phone() -> Script:
    """A phone: scrolling lists, tabs, the X's reach, holds that have a way that doesn't hold."""
    s = Script("behaviour-phone", (844, 390), touch=True)
    s.tap("Root.Backpack").check("a tap on the Backpack opens it", same("window", "bag"))
    s.drag({"node": "Grid.sardine"}, {"node": "Grid.sardine", "offset": {"x": 0, "y": -70}}, duration=0.3)
    s.check("a finger sliding up the item grid scrolls it and picks nothing",
            every(same("window", "bag"), same("picked", "Megalodon Tooth")))
    s.step(scroll="Grid", y=30).wait(0.2)
    s.tap("Grid.stingray").check(
        "picking an item keeps the grid where it was scrolled",
        every(same("picked", "Stingray"), lambda st: (abs((st.get("scroll") or {}).get("Grid", -1) - 30) < 1,
                                                      "Grid at %s" % (st.get("scroll") or {}).get("Grid"))))
    s.tap("Header.Tabs.catches", offset=(0, -14)).check(
        "a tap just above a tab, inside its thumb-sized reach, switches to it, and the list starts at the top",
        every(same("tab", "catches"), lambda st: ((st.get("scroll") or {}).get("Grid") == 0,
                                                  "Grid at %s" % (st.get("scroll") or {}).get("Grid"))))
    s.tap("Header.Close").tap("Root.Backpack").check("the backpack opens again on the tab it was left on",
                                                     same("tab", "catches"))
    s.tap("Header.Close")
    s.tap("Root.Menu.Sell").check("a tap on Sell opens it", same("window", "sell"))
    s.tap("Catches.goldfish").check("a tap on a catch picks it and leaves the window open",
                                     every(same("window", "sell"), same("sellPicked", "picked 3 for")))
    s.tap("Footer.SellAll").check("a tap on hold to sell all asks first, so selling all never needs a hold",
                                  same("confirm", True))
    s.tap("Confirm.Content.Actions.Cancel").check("cancel sells nothing",
                                                  every(same("confirm", False), same("cash", 46602)))
    s.tap("Footer.SellAll", hold=1.25, settle=0.12).check(
        "holding it sells everything at once, the coins flying from it to the counter before it rolls",
        every(same("confirm", False), lambda st: ((st.get("cash") or 0) > 46602 and (st.get("flyers") or 0) >= 3
                                                  and st.get("cashShown") == 46602,
                                                  "cash %s, %s coins flying, counter at %s"
                                                  % (st.get("cash"), st.get("flyers"), st.get("cashShown")))))
    s.wait(1.6).check("then the counter rolls up to the new sum and the coins are gone",
                      lambda st: (st.get("cashShown") == st.get("cash") and st.get("flyers") == 0,
                                  "counter %s of %s, %s flying" % (st.get("cashShown"), st.get("cash"),
                                                                   st.get("flyers"))))
    s.tap("Header.Close")
    s.tap("Rows.q1", hold=0.7).check("holding a quest opens its card", same("card", True))
    s.tap("Card.Content.Actions.Drop").check("a tap on hold to drop asks first",
                                                      every(same("card", False), same("confirm", True)))
    s.tap("Confirm.Content.Actions.Yes", settle=0.9).check("yes drops the quest", same("quests", 2))
    s.tap("Quests.Content.Header").check("a tap on the quest list's header folds it", same("questsFolded", True))
    s.press("Quests").check("Q unfolds it", same("questsFolded", False))
    return s


def alerts_pc() -> Script:
    """The alert line: one at a time, the most urgent first, a repeat refreshed rather than queued."""
    s = Script("behaviour-alerts", (1280, 720))
    s.step(watchAlerts=True).wait(0.1)
    s.step(say="first, an info", kind="info").wait(0.05)
    s.step(say="second, an info", kind="info").wait(0.05)
    s.step(say="third, a danger", kind="danger").wait(0.05)
    s.wait(6.5).check("a danger alert cuts in ahead of the info waiting before it",
                      lambda st: (st.get("alertsSeen", [])[:3] == ["first, an info", "third, a danger",
                                                                   "second, an info"],
                                  "seen %s" % st.get("alertsSeen")))
    s.step(say="same words", kind="warn").wait(0.3).step(say="same words", kind="warn").wait(0.3)
    s.step(say="same words", kind="warn").wait(3.5)
    s.check("the same alert three times shows once, kept up, not three times in a row",
            lambda st: ((st.get("alertsSeen") or []).count("same words") == 1, "seen %s" % st.get("alertsSeen")))
    return s


def board_pc() -> Script:
    """The player board with Tab, its cards, and back."""
    s = Script("behaviour-board", (1280, 720))
    s.step(ghosts=6).wait(0.5)
    s.press("Players", settle=1.0).check("Tab opens the player board", same("board", True))
    s.tap("List.Row-101", settle=0.6).check("a tap on a player's row opens their card",
                                                  every(same("card", True), same("board", True)))
    s.step(back=True).wait(0.4).check("back closes the card first, the board staying",
                                      every(same("card", False), same("board", True)))
    s.step(back=True).wait(0.8).check("back again closes the board", same("board", False))
    return s


def rebuild_pc() -> Script:
    """Settings that change the HUD under an open window."""
    s = Script("behaviour-settings", (1280, 720))
    s.tap("Root.Settings").check("a tap on Settings opens it", same("window", "settings"))
    s.step(hudSize=1.15).wait(0.6).check(
        "a bigger HUD size leaves settings open and in the middle",
        every(same("window", "settings"), lambda st: (st.get("offCentre") is not None and abs(st["offCentre"]) < 2,
                                                      "%s px off centre" % st.get("offCentre"))))
    s.step(hudSize=0.9).wait(0.5)  # back to the size it starts at (HudConfig.HUD_SIZE)
    s.tap("Rows.ReduceMotion", settle=0.9).check(
        "the reduce motion switch: the HUD builds again with settings still open, the switch on",
        every(same("window", "settings"), same("reduce", True), same("switchOn", True)))
    s.tap("Rows.ReduceMotion", settle=0.9).check("and off again", every(same("window", "settings"),
                                                                         same("reduce", False)))
    # The graphics setting: auto to start, saying what it picks; the arrows step through the levels held and back. It's
    # the last row, under the window's fold at this size: scrolled to first.
    s.step(scroll="Rows", y=400).wait(0.3)
    s.check("graphics starts on auto, saying what it picks",
            every(same("graphics", "auto"), same("qualityLevel", None),
                  lambda st: (str(st.get("graphicsSays") or "").startswith("picking "), st.get("graphicsSays"))))
    s.tap("Rows.Graphics.Stepper.More", settle=0.4).check(
        "its right arrow holds the lowest level, and the window stays open",
        every(same("window", "settings"), same("graphics", "low"), same("qualityLevel", 0)))
    s.tap("Rows.Graphics.Stepper.More", settle=0.4).tap("Rows.Graphics.Stepper.More", settle=0.4).tap(
        "Rows.Graphics.Stepper.More", settle=0.4).check("on to max", every(same("graphics", "max"), same("qualityLevel", 3)))
    s.tap("Rows.Graphics.Stepper.More", settle=0.6).check(
        "past max it stays at max (and shakes)", every(same("graphics", "max"), same("qualityLevel", 3)))
    s.tap("Rows.Graphics.Stepper.Less", settle=0.4).tap("Rows.Graphics.Stepper.Less", settle=0.4).tap(
        "Rows.Graphics.Stepper.Less", settle=0.4).tap("Rows.Graphics.Stepper.Less", settle=0.4).check(
        "its left arrow steps back to auto", every(same("window", "settings"), same("graphics", "auto"),
                                                   same("qualityLevel", None)))
    # Memory holding the level under the pace (2026-11-23): the line names the pace, the level everything moves at, and
    # says memory is being saved; its longest words stay clear of the stepper.
    s.step(quality=1, memory=0).wait(0.3).check(
        "with memory holding the level under the pace, the line names the pace and says memory is being saved",
        every(same("graphicsSays", "picking medium, saving memory"),
              lambda st: ((st.get("graphicsRoom") or -1) >= 2, "%s px short of the stepper" % st.get("graphicsRoom"))))
    s.tap("Rows.Graphics.Stepper.More", settle=0.4).check(
        "and a level held by hand says so too", every(same("graphics", "low"), same("graphicsSays",
                                                                                   "held, saving memory")))
    s.step(quality=1).wait(0.3).check("with memory's hold gone the held level just says held",
                                     same("graphicsSays", "held"))
    s.tap("Rows.Graphics.Stepper.Less", settle=0.4).step(quality=3).wait(0.3).check(
        "and auto says what it picks again", every(same("graphics", "auto"), same("graphicsSays", "picking max")))
    return s


def drawn_from(want: str) -> Check:
    """Judges the fixture's "images" read: every image under the HUD that names one of the three sheets with a small
    one names the `want` set's ("sharp" or "small"), and some do."""
    other = "small" if want == "sharp" else "sharp"

    def judge(r: dict) -> tuple[bool, str]:
        detail = "%s images from sharp sheets, %s from small ones" % (r.get("sharp"), r.get("small"))
        if want == "small" and r.get("sharpWhich"):
            detail += ": " + ", ".join(r["sharpWhich"])
        return (r.get(want) or 0) > 0 and r.get(other) == 0, detail
    return judge


# Every sheet that has a small one (hud_check.SMALL's keys).
EVERY_SMALL = ["bubbles", "outlined", "panels"]


def sheets_phone() -> Script:
    """The HUD images setting on a phone (ui.md, Small sheets), with every small sheet there to draw and nothing asking
    for them: the HUD starts sharp, and the row in Settings swaps the set and back, the HUD built again each time."""
    s = Script("behaviour-sheets", (844, 390), touch=True, start={"small": EVERY_SMALL})
    s.check("with the small sheets there to draw and nothing asking for them, the HUD starts on the sharp ones",
            drawn_from("sharp"), "images")
    s.tap("Root.Settings").check(
        "Settings has a HUD images row, on sharp",
        every(same("window", "settings"), same("hudImages", "sharp"), same("hudImagesSays", "full detail"),
              same("hudSheets", None)))
    s.tap("Rows.HudImages.Stepper.More", settle=0.9).check(
        "its right arrow chooses small: the player's HudSheets says so, and the HUD is built again with Settings open",
        every(same("window", "settings"), same("windowShown", True), same("hudImages", "small"),
              same("hudImagesSays", "less detail, for memory"), same("hudSheets", "small")))
    s.check("built again, no image under the HUD names a big sheet: every bubble and icon is from a small one",
            drawn_from("small"), "images")
    s.tap("Rows.HudImages.Stepper.More", settle=0.6).check(
        "past small it stays small (and shakes)", every(same("window", "settings"), same("hudImages", "small"),
                                                        same("hudSheets", "small")))
    s.tap("Header.Close").tap("Root.Backpack", settle=0.9).check(
        "the backpack, opened after the swap, draws its cells and icons from the small sheets too",
        drawn_from("small"), "images")
    s.tap("Header.Close").tap("Root.Settings")
    s.tap("Rows.HudImages.Stepper.Less", settle=0.9).check(
        "its left arrow goes back to sharp, the HUD built again",
        every(same("window", "settings"), same("hudImages", "sharp"), same("hudImagesSays", "full detail"),
              same("hudSheets", "sharp")))
    s.check("and then no image names a small sheet", drawn_from("sharp"), "images")
    return s


SCENARIOS = [windows_pc, confirm_pc, cards_pc, lists_phone, alerts_pc, board_pc, rebuild_pc, sheets_phone]


def _run(Run, s: Script):
    end = s.t + 0.2
    extra = ["--topbar-inset", "58", "--actions", json.dumps(s.actions)]
    if s.touch:
        extra += ["--device", "touch"]
    return Run(s.name, s.viewport, s.steps, [(end, "hud_" + s.name.replace("-", "_"))], s.touch, extra, start=s.start)


def locate(Run, work: str) -> dict:
    """Where tips_pc's parts are on the screen: one short run that opens what it opens and measures them."""
    run = Run("behaviour-locate", (1280, 720), TIPS_LOCATE, [(2.5, "")], False, ["--topbar-inset", "58"])
    run.go(work)
    out: dict = {}
    for label in ("w1", "w2"):
        found = run.read(label)
        if isinstance(found, dict):
            out.update(found)
    return out


def runs(Run, work: str) -> list[tuple[Any, Script]]:
    """The scenarios as hud_check's runs: (run, script). The tooltip scenario needs a locate run first."""
    out = [(_run(Run, s), s) for s in (make() for make in SCENARIOS)]
    tips = tips_pc(locate(Run, work))
    out.append((_run(Run, tips), tips))
    return out


def judge(check, run, script: Script):
    for label, description, j in script.checks:
        state = run.read(label)
        if not isinstance(state, dict):
            check("%s: %s" % (script.name, description), False, "no read: %s" % (run.data.get(label) or run.problem))
            continue
        ok, detail = j(state)
        check("%s: %s" % (script.name, description), ok, detail)
