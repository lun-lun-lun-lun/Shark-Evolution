"""Make the HUD v2 mockup's icons from the icon models' renders.

Crops each art/models/icon-<name>/build/renders/hero.png to its visible pixels and saves
prototypes/hud-v2/thumbs/icon-<name>.webp. Build the models first:

    for d in art/models/icon-*; do blender -b --factory-startup --python .claude/skills/stud-model/scripts/build.py -- $d/recipe.py; done
    python prototypes/hud-v2/tools/icons.py
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "thumbs"
NAMES = ["backpack", "shop", "cash", "book", "gear", "scroll", "whistle", "bucket", "sonar", "flare", "tooth",
         "bubbles", "saddle", "lantern"]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name in NAMES:
        src = ROOT / "art" / "models" / f"icon-{name}" / "build" / "renders" / "hero.png"
        if not src.exists():
            print(f"missing {src}")
            continue
        im = Image.open(src).convert("RGBA")
        box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        im = im.crop(box) if box else im
        im.thumbnail((192, 192), Image.LANCZOS)
        im.save(OUT / f"icon-{name}.webp", "WEBP", quality=86, method=6)
    print(f"{len(NAMES)} icons in {OUT}")


if __name__ == "__main__":
    main()
