"""Make the mockup's thumbnails from the stud-model renders.

Crops each model's build/renders/hero.png to its visible pixels and saves a
small WebP in prototypes/hud-mockup/thumbs/. Each shark's follow.png (the view
from behind) becomes follow-<name>.webp, the shark in the gameplay view.

    python prototypes/hud-mockup/tools/thumbs.py
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / "art" / "models"
OUT = Path(__file__).resolve().parents[1] / "thumbs"

SHARKS = [
    "lemon-shark", "dwarf-lanternshark", "cookiecutter-shark", "bamboo-shark",
    "epaulette-shark", "horn-shark", "bonnethead", "swell-shark", "spiny-dogfish",
    "blacktip-reef-shark", "zebra-shark", "wobbegong", "leopard-shark", "angel-shark", "sawshark",
    "mako-shark", "bull-shark", "goblin-shark", "nurse-shark", "blue-shark", "frilled-shark",
    "great-white", "tiger-shark", "great-hammerhead", "thresher-shark", "sand-tiger",
    "whale-shark", "basking-shark", "greenland-shark", "sixgill-shark",
    "megalodon", "helicoprion", "cretoxyrhina", "ptychodus",
]
PREY = [
    "shrimp-swarm", "reef-fish", "hermit-crab", "sardine", "squid", "tuna", "pufferfish",
    "barracuda", "stingray", "sea-turtle", "electric-eel", "giant-crab", "jellyfish",
    "lionfish", "orca", "ocean-sunfish", "giant-squid", "leedsichthys", "seagull", "volt-jelly",
]
THUMB = (240, 150)


def crop(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    return im.crop(box) if box else im


def save(im: Image.Image, size: tuple[int, int], dest: Path) -> None:
    im.thumbnail(size, Image.LANCZOS)
    im.save(dest, "WEBP", quality=82, method=6)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name in SHARKS + PREY:
        src = MODELS / name / "build" / "renders" / "hero.png"
        if not src.exists():
            print(f"missing {src}")
            continue
        save(crop(src), THUMB, OUT / f"{name}.webp")
    for name in SHARKS:
        src = MODELS / name / "build" / "renders" / "follow.png"
        if src.exists():
            save(crop(src), (360, 280), OUT / f"follow-{name}.webp")
    total = sum(p.stat().st_size for p in OUT.glob("*.webp"))
    print(f"{len(list(OUT.glob('*.webp')))} thumbs, {total / 1024:.0f} KiB in {OUT}")


if __name__ == "__main__":
    main()
