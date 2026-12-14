"""Takes the map's screenshot tour in Studio's edit view (shots/tour_*.png).

    python tools/shots.py               every view
    python tools/shots.py town lagoon   only these

Underwater views apply their biome's look (src/shared/Map/MapLooks.luau, dimmed by depth) for the
shot, and the above-water look comes back afterwards. Edit mode has no water surface, sun rays or
particles' motion; play mode adds those.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from build import bundle  # noqa: E402
from studio import Studio  # noqa: E402

# name: (camera, look at, biome look or None for above water)
VIEWS = {
    "overview": ((900, 1300, 2600), (0, -40, 250), None),
    "lagoon_air": ((420, 140, 60), (-60, 0, 520), None),
    "town_seafront": ((-180, 30, 640), (-260, 22, 930), None),
    "town_street": ((-470, 16, 962), (-120, 12, 962), None),
    "plaza": ((-300, 40, 960), (-235, 10, 1060), None),
    "pier": ((40, 30, 560), (-140, 10, 620), None),
    "lighthouse": ((560, 50, -110), (700, 80, -265), None),
    "volcano": ((-1250, 120, 250), (-2330, 170, -470), None),
    "volcano_near": ((-1900, 260, 60), (-2330, 300, -470), None),
    "crater": ((-2200, 470, -330), (-2330, 330, -470), None),
    "rig": ((1150, 60, 1650), (1450, 30, 1880), None),
    "clock_tower": ((-1050, 30, 600), (-1200, 10, 760), None),
    "reef_under": ((-470, -16, 20), (-560, -34, -90), "reef"),
    "lagoon_under": ((60, -12, 470), (150, -20, 330), "lagoon"),
    "blue_hole": ((330, -12, 290), (330, -160, 160), "lagoon"),
    "kelp_under": ((-1000, -60, -750), (-1120, -80, -900), "kelp"),
    "wrecks_under": ((1380, -110, -720), (1500, -130, -820), "wrecks"),
    "drowned_under": ((-1380, -30, 670), (-1200, -30, 830), "sunken"),
    "flats_under": ((1200, -30, 560), (1350, -45, 650), "flats"),
    "volcano_under": ((-1700, -120, -300), (-1850, -150, -420), "volcano"),
    "abyss_whale": ((-500, -600, -1800), (-620, -700, -2000), "abyss"),
    "grotto": ((460, -470, 200), (190, -500, 230), "grotto"),
}


def look_code(biome: str | None, depth: float) -> str:
    if biome is None:
        return (
            'local L = game:GetService("Lighting")\n'
            'local MapLooks = need("MapLooks")\n'
            "MapLooks.applyStatic(L, MapLooks.ABOVE)\n"
            'return "above"'
        )
    return (
        'local L = game:GetService("Lighting")\n'
        'local MapLooks = need("MapLooks")\n'
        "local a, g = MapLooks.targets(L)\n"
        "MapLooks.apply(L, a, g, MapLooks.dim(MapLooks.BIOMES[%r], %f))\n"
        'return "%s"' % (biome, depth, biome)
    )


def main(names):
    prefix = bundle()
    views = {k: v for k, v in VIEWS.items() if not names or k in names}
    with Studio() as s:
        current = "unset"
        for name, (cam, look, biome) in views.items():
            depth = max(0.0, -cam[1])
            want = "%s@%d" % (biome, depth // 40)
            if want != current:
                s.run(prefix + look_code(biome, depth))
                current = want
            path = s.shot(os.path.join(ROOT, "shots", "tour_%s.png" % name), cam, look)
            print(path)
        s.run(prefix + look_code(None, 0))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
