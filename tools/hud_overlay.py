"""Draws the game's HUD alone, on nothing, as one screen lays it out, to lay over a picture of the world.

    python tools/hud_overlay.py out.png                               an iPhone 14's HUD (844 by 390 points)
    python tools/hud_overlay.py out.png "1280x720 bar=56,102"         another screen (tools/hud_playtest.py DEVICES)
    python tools/hud_overlay.py out.png --over picture.png            that HUD laid over a picture, into out.png

An offline session can't draw its own HUD: ree lays nothing out, so the HUD there places itself for a screen that
isn't the picture's (wiki/systems/offline-tools.md). rur can. This runs the game's own src/client/Hud in rur, as
tools/hud_check.py does (tests/rur/Hud.luau), on the stand-in screen the HUD draws for Workspace's HudDevice, with
nothing behind it, and keeps the picture. So it's the real HUD's layout for that screen, its safe area and Roblox's
two buttons, with the fixture's stand-in numbers in it (cash, quests, depth), not the session's own.

tools/offline.py --shots lays it over a playtest's phone_shot() (the animation review's phone view). It needs
rur-native (rokit install) and Roblox Studio installed, for its fonts.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# The phone the animation review looks at: an iPhone 14 held sideways, its notch and home bar, Roblox's two buttons.
PHONE = "844x390 safe=47,0,47,21 bar=58,151 touch"
# Seconds: the HUD runs, the screen is set, and it's drawn once it has settled (tools/hud_check.py's own waits).
SET, DRAWN = 1.0, 2.3


def points(spec: str) -> tuple[int, int]:
    """A screen's size in points, from its spec."""
    w, h = spec.split()[0].split("x")
    return int(w), int(h)


def draw(out: str, spec: str = PHONE, scale: int = 0) -> tuple[int, int]:
    """Writes the HUD for `spec` to `out` (a PNG with nothing behind the HUD) and returns its size in pixels:
    `scale` device pixels a point, 2 on touch screens and 1 on others unless given."""
    import hud_check

    if not os.path.isfile(hud_check.RUR):
        sys.exit("rur-native isn't installed (rokit install), and SE_RUR doesn't name one: " + hud_check.RUR)
    w, h = points(spec)
    scale = scale or (2 if "touch" in spec else 1)
    with tempfile.TemporaryDirectory(prefix="hud_overlay_") as work:
        controls = os.path.join(work, "controls.json")
        with open(controls, "w", encoding="utf-8") as f:
            # the stand-in screen, then its dark backing off: the world shows where the HUD isn't
            steps = [{"t": SET, "device": spec}, {"t": SET + 0.5, "backdrop": False}]
            json.dump({"icons": pathlib.Path(hud_check.ICONS).as_uri(),
                       "outlined": pathlib.Path(hud_check.OUTLINED).as_uri(),
                       "bubbles": pathlib.Path(hud_check.BUBBLES).as_uri(),
                       "panels": pathlib.Path(hud_check.PANELS).as_uri(),
                       "fills": pathlib.Path(hud_check.FILLS).as_uri(),
                       "steps": steps}, f)
        command = [
            hud_check.RUR, "sequence", "--dir", work, "--from", repr(DRAWN), "--fps", "1", "--frames", "1",
            "--no-video", "--fixture", hud_check.FIXTURE, "--roots", "", "--project", hud_check.ROOT,
            "--mount", "ReplicatedStorage/Shared=" + os.path.join(hud_check.SRC, "shared"),
            "--mount", "StarterPlayer/StarterPlayerScripts/Client=" + os.path.join(hud_check.SRC, "client"),
            "--viewport", "%dx%d" % (w, h), "--scale", str(scale), "--mode", "play", "--all-layers", "1",
            "--controls", controls, "--background", "transparent",
        ]
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
        frame = os.path.join(work, "frames", "00000.png")
        if not os.path.isfile(frame):
            sys.exit("rur drew no HUD (exit %d): %s" % (done.returncode, done.stderr.strip()[-400:]))
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        shutil.copyfile(frame, out)
    return w * scale, h * scale


def over(picture: str, hud: str, out: str = "") -> str:
    """Lays the HUD picture over `picture` (stretched to it if their sizes differ) and writes `out`, or `picture`."""
    from PIL import Image

    base = Image.open(picture).convert("RGBA")
    top = Image.open(hud).convert("RGBA")
    if top.size != base.size:
        top = top.resize(base.size, Image.LANCZOS)
    Image.alpha_composite(base, top).convert("RGB").save(out or picture)
    return out or picture


def main(argv: list[str]):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    picture = argv[argv.index("--over") + 1] if "--over" in argv else ""
    args = [a for a in args if a != picture]
    out, spec = args[0], (args[1] if len(args) > 1 else PHONE)
    if picture:
        with tempfile.TemporaryDirectory(prefix="hud_overlay_") as work:
            hud = os.path.join(work, "hud.png")
            draw(hud, spec)
            over(picture, hud, out)
    else:
        print("%dx%d" % draw(out, spec))
    print(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
