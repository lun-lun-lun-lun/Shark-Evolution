"""Sets two captures of the same moments side by side: Studio's over the offline one, say, angle by angle.

    python compare.py studio-compare offline-compare                    every moment both have
    python compare.py studio-compare offline-compare --angles left,close,chase_phone
    python compare.py before after --name what-changed

Each run is a folder in tools/shots/review/ (capture.py --name). One sheet per moment, the first run's shots on the
top row and the second's under them, goes to tools/shots/review/<first>-vs-<second>/ (or --name), with an index.md.
It also prints, per shot, how far the two pictures' average colours are apart (0 to 255 a channel): a rough number
for "is this the same light and water", not a judgement of the pose. Needs Pillow.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))

import sheet  # noqa: E402

ANGLES = ["left", "right", "front", "back", "top", "close", "chase_phone"]


def moments(folder: Path, angles: list[str]) -> dict[str, dict[str, Path]]:
    """Each moment's shots in a run: {"lemon-shark_r6_idle": {"left": path, ...}}."""
    found: dict[str, dict[str, Path]] = {}
    pattern = re.compile(r"^(.*)_(%s)\.png$" % "|".join(re.escape(a) for a in sorted(angles, key=len, reverse=True)))
    for file in sorted(folder.glob("*.png")):
        match = pattern.match(file.name)
        if match and "_strip_" not in file.name:
            found.setdefault(match.group(1), {})[match.group(2)] = file
    return found


def mean_colour(path: Path) -> tuple[float, float, float]:
    from PIL import Image, ImageStat

    return tuple(ImageStat.Stat(Image.open(path).convert("RGB").resize((64, 36))).mean)  # type: ignore[return-value]


def main(argv: list[str]):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("first")
    ap.add_argument("second")
    ap.add_argument("--angles", default=",".join(ANGLES))
    ap.add_argument("--name", default="")
    args = ap.parse_args(argv)
    review = ROOT / "tools" / "shots" / "review"
    angles = [a for a in args.angles.split(",") if a]
    a, b = moments(review / args.first, angles), moments(review / args.second, angles)
    out = review / (args.name or "%s-vs-%s" % (args.first, args.second))
    out.mkdir(parents=True, exist_ok=True)
    lines = ["# %s (top) against %s (bottom)" % (args.first, args.second), ""]
    for moment in sorted(set(a) & set(b)):
        shared = [angle for angle in angles if angle in a[moment] and angle in b[moment]]
        if not shared:
            continue
        items = [(str(a[moment][angle]), "%s: %s" % (args.first, angle)) for angle in shared]
        items += [(str(b[moment][angle]), "%s: %s" % (args.second, angle)) for angle in shared]
        target = out / (moment + "_compare.png")
        sheet.grid(str(target), moment, items, columns=len(shared), width=420,
                   note="top row %s, bottom row %s" % (args.first, args.second))
        gaps = []
        for angle in shared:
            one, two = mean_colour(a[moment][angle]), mean_colour(b[moment][angle])
            gaps.append("%s %.0f" % (angle, max(abs(x - y) for x, y in zip(one, two))))
        print("%-28s colour apart: %s" % (moment, ", ".join(gaps)))
        lines.append("- %s: `%s` (average colour apart: %s)" % (moment, target.name, ", ".join(gaps)))
    (out / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
