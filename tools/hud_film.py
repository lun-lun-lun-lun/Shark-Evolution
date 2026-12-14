"""Films the HUD's motion offline in rur: each scene is played with real input (tools/hud_behaviour.py's Script) and drawn
frame after frame, and the frames are laid out in a row as a filmstrip, for judging how something moves (the window
growing out of its button, a card popping in, a refusal's shake, coins flying into the counter), which a still can't
show (AGENTS.md: what moves is judged from frames in a row).

    python tools/hud_film.py                every scene, into tools/shots/hud_film/<scene>.png
    python tools/hud_film.py shake coins    only those
    python tools/hud_film.py --list         the scenes

Each strip is the screen cropped to where the motion is, a frame every 1/fps s, the time over each. Nothing is
uploaded. It needs rur-native, as tools/hud_check.py does.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import hud_check  # noqa: E402
from hud_behaviour import PC_SEA, Script  # noqa: E402

OUT = os.path.join(HERE, "shots", "hud_film")


class Scene:
    def __init__(self, name: str, about: str, script: Script, start: float, frames: int, fps: float,
                 crop: tuple[int, int, int, int], scale: float = 1.0):
        self.name, self.about, self.script = name, about, script
        self.start, self.frames, self.fps, self.crop, self.scale = start, frames, fps, crop, scale


def pc(name: str) -> Script:
    return Script("film-" + name, (1280, 720))


def scenes() -> list[Scene]:
    out = []
    s = pc("open")
    s.wait(0.3)
    at = s.t
    s.tap("Root.Backpack", settle=0.9)
    out.append(Scene("open", "the backpack grows out of its button and settles; the screen behind dims", s, at - 0.03,
                     16, 30, (120, 40, 1160, 720), 0.5))

    s = pc("close")
    s.press("Shop", settle=0.9)
    at = s.t
    s.tap("Header.Close", settle=0.6)
    out.append(Scene("close", "the X: the shop shrinks back into its button, the dim fading", s, at - 0.03, 12, 30,
                     (120, 0, 1160, 720), 0.5))

    s = pc("swap")
    s.press("Backpack", settle=0.9)
    at = s.t
    s.press("Shop", settle=0.5)
    out.append(Scene("swap", "B then N: the shop's contents rise into the open window", s, at - 0.03, 10, 30,
                     (180, 50, 1100, 640), 0.5))

    s = pc("card")
    s.wait(0.2)
    at = s.t
    s.tap("Hotbar.Slot2.Box", hold=0.6, settle=0.5)
    s.tap(x=640, y=360, settle=0.4)
    out.append(Scene("card", "holding a slot: it dips, the card pops up out of its side; a tap away shrinks it", s,
                     at + 0.45, 24, 30, (150, 300, 830, 720), 0.6))

    s = pc("confirm")
    s.press("Shop", settle=0.9)
    at = s.t
    s.tap("Cards.chum.Price", settle=0.6)
    out.append(Scene("confirm", "a price: the screen behind dims again and the confirm pops in", s, at - 0.03, 12, 30,
                     (300, 150, 980, 600), 0.6))

    s = pc("shake")
    s.press("Shop", settle=0.9).step(cash=50).wait(0.3)
    at = s.t
    s.tap("Cards.lantern.Price", settle=0.6)
    out.append(Scene("shake", "too little cash: the price shakes and the alert line says why, over the window", s,
                     at - 0.02, 14, 30, (520, 0, 1100, 420), 0.7))

    s = pc("coins")
    s.press("Sell", settle=0.9)
    at = s.t
    s.tap("Footer.SellAll", hold=1.25, settle=1.8)
    out.append(Scene("coins", "holding sell all: coins fly to the counter, tinks climbing, and it rolls up", s,
                     at + 1.2, 20, 20, (640, 0, 1280, 720), 0.5))

    s = pc("buy")
    s.press("Shop", settle=0.9)
    s.tap("Cards.chum.Price", settle=0.5)
    at = s.t
    s.tap("Confirm.Content.Actions.Yes", settle=1.0)
    out.append(Scene("buy", "yes: the bucket flies from its card into the Backpack, which bumps", s, at - 0.02, 14, 20,
                     (150, 120, 700, 720), 0.6))

    s = pc("quest")
    s.wait(0.3)
    at = s.t
    s.step(progress="eat", n=3).wait(2.4)
    out.append(Scene("quest", "a quest done: the box ticks, a gold shine sweeps across, the reward flies to cash", s,
                     at, 20, 15, (0, 60, 1280, 420), 0.5))

    s = pc("select")
    s.wait(0.2)
    at = s.t
    s.tap("Hotbar.Slot3.Box", settle=0.7)
    out.append(Scene("select", "picking a slot: it rises with a little overshoot and its name fades in over the bar",
                     s, at - 0.02, 12, 30, (300, 520, 980, 720), 0.7))

    s = pc("switch")
    s.tap("Root.Settings", settle=0.9)
    at = s.t
    s.tap("Rows.Vibration", settle=0.5)
    out.append(Scene("switch", "a settings switch: its knob slides across and the track lights", s, at - 0.02, 10, 30,
                     (700, 100, 1100, 260), 1.0))

    s = pc("ocean")
    s.tap("Root.Backpack", settle=1.2)
    at = s.t
    s.wait(3.2)
    out.append(Scene("ocean", "a window as deep water: bubbles rise behind its contents, changing shape, the sun's shafts sway",
                     s, at, 12, 4, (120, 40, 1160, 600), 0.5))

    s = Script("film-boost", (844, 390), touch=True)
    s.step(boost=0.62, boosting=True).wait(0.8)
    at = s.t
    s.wait(1.2).step(boost=0.18, boosting=False).wait(1.2)
    out.append(Scene("boost", "the boost and shift lock buttons in Roblox's style: the boost's ring its meter, turned over "
                     "while boosting, then low and red", s, at, 16, 8, (640, 220, 844, 390), 2.0))

    s = pc("ring")
    s.step(growth=0.19).wait(2.5)
    at = s.t
    s.tap("Hotbar.SizeRing", settle=1.4)
    out.append(Scene("ring", "the size ring as a steel gauge half full: a tap sloshes the water behind its glass, bubbles rising",
                     s, at - 0.02, 16, 15, (565, 600, 715, 720), 2.0))

    # A quiet HUD (ui.md): at the lowest quality level the ring's own swell doesn't run, so its water moves only when
    # something moves it and then comes to rest where it is. Filmed to see that it settles and stops with no jump.
    s = pc("rest")
    s.step(growth=0.19).step(quality=0).wait(3.0)
    at = s.t
    s.tap("Hotbar.SizeRing", settle=6.2)
    out.append(Scene("rest", "the lowest quality level: a tap sloshes the ring's water, which settles and comes to "
                     "rest where it is, still from then on", s, at - 0.1, 16, 2.5, (565, 600, 715, 720), 2.0))

    s = Script("film-phone", (844, 390), touch=True)
    s.tap("Root.Backpack", settle=0.9)
    at = s.t
    s.tap("Grid.squid", hold=0.6, settle=0.6)
    out.append(Scene("phone-card", "a phone: holding an item in the backpack, its card pops up beside it", s, at + 0.45,
                     14, 30, (100, 0, 760, 390), 0.7))
    return out


def film(scene: Scene, work: str) -> str:
    from PIL import Image, ImageDraw  # noqa: PLC0415 (only for this tool)
    s = scene.script
    gap = 1 / scene.fps
    frames = [(scene.start + i * gap, "film_%s_%02d" % (scene.name, i)) for i in range(scene.frames)]
    # the film ends at its last frame: steps after it don't run
    steps = [st for st in s.steps if st["t"] <= frames[-1][0]]
    extra = ["--topbar-inset", "58", "--actions", json.dumps(s.actions)]
    if s.touch:
        extra += ["--device", "touch"]
    run = hud_check.Run(s.name, s.viewport, steps, frames, s.touch, extra)
    shots = hud_check.SHOTS
    hud_check.SHOTS = work  # the frames land in the work folder
    try:
        run.go(work)
    finally:
        hud_check.SHOTS = shots
    problem = "" if run.problem == "the fixture stopped before its last step" else run.problem
    if problem or run.errors:
        print("  %s: %s %s" % (scene.name, problem, run.errors[:2]))
    pictures = []
    for t, name in frames:
        path = os.path.join(work, name + ".png")
        if os.path.isfile(path):
            image = Image.open(path).convert("RGB")
            ratio = image.width / s.viewport[0]  # device pixels a point
            box = tuple(int(v * ratio) for v in scene.crop)
            image = image.crop(box)
            w = int(image.width * scene.scale / ratio)
            h = int(image.height * scene.scale / ratio)
            pictures.append((t, image.resize((w, h), Image.LANCZOS)))
    if not pictures:
        return ""
    cols = min(len(pictures), max(1, int(2400 // pictures[0][1].width)))
    rows = (len(pictures) + cols - 1) // cols
    w, h = pictures[0][1].size
    sheet = Image.new("RGB", (cols * (w + 6) + 6, rows * (h + 22) + 34), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 8), "%s: %s (a frame every %d ms)" % (scene.name, scene.about, round(1000 / scene.fps)),
              fill=(235, 240, 245))
    for i, (t, image) in enumerate(pictures):
        x = 6 + (i % cols) * (w + 6)
        y = 30 + (i // cols) * (h + 22)
        sheet.paste(image, (x, y + 16))
        draw.text((x + 2, y + 2), "+%d ms" % round((t - scene.start) * 1000), fill=(160, 200, 230))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, scene.name + ".png")
    sheet.save(path)
    return path


def main(argv: list[str]):
    all_scenes = scenes()
    if "--list" in argv:
        for scene in all_scenes:
            print("%-11s %s" % (scene.name, scene.about))
        return
    wanted = [a for a in argv[1:] if not a.startswith("--")]
    chosen = [sc for sc in all_scenes if not wanted or sc.name in wanted]
    with tempfile.TemporaryDirectory(prefix="hud_film_") as work:
        for scene in chosen:
            path = film(scene, work)
            print("%-11s %s" % (scene.name, os.path.relpath(path, os.path.dirname(HERE)) if path else "no frames"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
