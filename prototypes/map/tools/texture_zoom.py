"""A 1:1 close-up sheet of the overlay textures over a few part colours (shots/textures_zoom.png)."""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["studs_16", "inlets_8", "bricks_16", "planks_16", "shingles_16", "stone_16", "rock_16", "sand_16",
         "coral_8", "asphalt_16", "metal_8", "glass"]
COLOURS = [(230, 200, 120), (200, 95, 75), (90, 145, 200), (240, 240, 235)]
T = 256

sheet = Image.new("RGB", (T * 4, T * 3), (30, 30, 30))
for i, name in enumerate(NAMES):
    img = Image.open(os.path.join(ROOT, "assets", "textures", name + ".png")).convert("RGBA").crop((0, 0, T, T))
    base = Image.new("RGBA", (T, T), COLOURS[i % 4] + (255,))
    base.alpha_composite(img)
    sheet.paste(base.convert("RGB"), ((i % 4) * T, (i // 4) * T))
sheet.save(os.path.join(ROOT, "shots", "textures_zoom.png"))
print("ok")
