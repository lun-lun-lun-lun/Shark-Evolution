"""Put a model beside the lemon shark at the same scale, to judge its size.

    python .claude/skills/stud-model/scripts/scale_sheet.py art/models/<name>/recipe.py

Plain Python with Pillow, after a build with renders. The recipe needs a DETAILS
entry labelled "AT SHARK SCALE", posed side-on (Root (0, 0, -90)) with a camera
`distance` of its own: 13.5 matches the lemon shark's side view exactly, and a
bigger distance fits a bigger model, with the shark shrunk to match. Writes
build/scale.png and prints its path.
"""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)

LABEL = "AT SHARK SCALE"
SHARK_RENDER = os.path.join(ROOT, "art", "models", "lemon-shark", "build", "renders", "view-01.png")
SHARK_DISTANCE = 13.5  # the lemon shark's VIEWS[0] camera distance
SHARK_LENGTH = 7.9     # studs
TOP, BOTTOM = (0.30, 0.64, 0.80), (0.05, 0.32, 0.58)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    path = os.path.abspath(sys.argv[1])
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("recipe", path)
    recipe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recipe)
    details = getattr(recipe, "DETAILS", [])
    index = next((i for i, d in enumerate(details, start=1) if d["label"] == LABEL), None)
    if index is None:
        raise SystemExit('no DETAILS entry labelled "%s" in %s' % (LABEL, path))
    distance = details[index - 1].get("camera", {}).get("distance", 6.0)
    build = os.path.join(os.path.dirname(path), "build")
    model = Image.open(os.path.join(build, "renders", "detail-%02d.png" % index)).convert("RGBA")
    shark = Image.open(SHARK_RENDER).convert("RGBA")

    model = model.crop(model.getbbox())
    shark = shark.crop(shark.getbbox())
    k = SHARK_DISTANCE / distance  # perspective: apparent size goes as 1 / distance
    shark = shark.resize((max(1, round(shark.width * k)), max(1, round(shark.height * k))), Image.LANCZOS)

    gap, margin, header = 60, 40, 40
    w = margin * 2 + model.width + gap + shark.width
    h = header + margin * 2 + max(model.height, shark.height)
    sheet = Image.new("RGBA", (w, h))
    px = sheet.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(255 * (a + (b - a) * t)) for a, b in zip(TOP, BOTTOM)) + (255,)
        for x in range(w):
            px[x, y] = c
    mid = header + margin + max(model.height, shark.height) // 2
    sheet.alpha_composite(model, (margin, mid - model.height // 2))
    sheet.alpha_composite(shark, (margin + model.width + gap, mid - shark.height // 2))
    size = getattr(recipe, "NAME", "model")
    ImageDraw.Draw(sheet).text((margin, 14), "SAME SCALE: %s (left) and the %.1f-stud lemon shark (right)"
                               % (size, SHARK_LENGTH), fill=(255, 255, 255, 255))
    if sheet.width > 1600:
        sheet = sheet.resize((1600, round(sheet.height * 1600 / sheet.width)), Image.LANCZOS)
    out = os.path.join(build, "scale.png")
    sheet.convert("RGB").save(out)
    print(out)


main()
