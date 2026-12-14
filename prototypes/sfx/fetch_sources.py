"""Download the CC0 recordings the sound effect prototype uses.

Every file is a Freesound sound under Creative Commons 0 (checked on its page on
2026-11-07), fetched as Freesound's high-quality preview MP3 from cdn.freesound.org,
which needs no account. Files land in .cache/audio/sfx/freesound/<id>.mp3, which git
ignores, and each is checked against the SHA-256 recorded below; a file that already
matches isn't fetched again. The developer approved these eight downloads (2026-11-07).

Run from anywhere:  python fetch_sources.py
"""

from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".cache" / "audio" / "sfx" / "freesound"

# id, page, preview path, what it is, SHA-256 of the preview
SOURCES = (
    (124391, "alienistcog/sounds/124391", "124/124391_296888", "celery biting, chewing and swallowing",
     "6afd1bfc8cc4ee8b1ec0c7acea4bbaa543aa26256c9c3e6eadcccfc261f8387f"),
    (174943, "ABouch/sounds/174943", "174/174943_2655326", "breaking frozen celery",
     "e39f2973c906e4518575096ceec63fcc78a4e78240e728c1921eb24de1ae3838"),
    (571927, "feathericci/sounds/571927", "571/571927_6002949", "celery chomp",
     "ba761fd970571d92f446f08b8647c8bd2ad210db9f6100d2f25acddaabb02760"),
    (275015, "wadaltmon/sounds/275015", "275/275015_4675419", "an apple bite",
     "8f44daa3caa69d4672271db2f3ae414a003a3e957047c7506ea244b0d88e6e8a"),
    (435357, "Yin_Yang_Jake007/sounds/435357", "435/435357_7919598", "crunching celery",
     "33685f88372d8cd00a4fea668ee620224262762ee206de32c931c31ba506877d"),
    (757120, "harrisonlace/sounds/757120", "757/757120_9839964", "frozen celery textures",
     "11054fa29e77bfc3221df1bcb459838c99c0346f7dc61f443da1666e3967670f"),
    (575332, "breadparticles/sounds/575332", "575/575332_9246516", "squishing a wet sponge in a bowl",
     "463ba3a182605ee39bab83af62e625bd0ed88f153d8c74878f5743c6fc416757"),
    (234236, "ProductionNow/sounds/234236", "234/234236_3646900", "tearing apart a chicken carcass",
     "42800a21a160b66be0f829d73918532df6d34a572d3766b36c162b93297c106e"),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def path_of(sound_id: int) -> Path:
    return OUT / f"{sound_id}.mp3"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    pin = "--print-hashes" in sys.argv
    bad = 0
    for sound_id, page, preview, what, digest in SOURCES:
        target = path_of(sound_id)
        if target.exists() and sha256(target) == digest:
            print(f"ok      {sound_id} {what}")
            continue
        request = urllib.request.Request(
            f"https://cdn.freesound.org/previews/{preview}-hq.mp3",
            headers={"User-Agent": "SharkEvolution-sfx-prototype"},
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read()
        target.write_bytes(data)
        got = sha256(target)
        if pin:
            print(f"{sound_id} {got}")
        elif got != digest:
            print(f"BAD     {sound_id} {what}: hash {got} (https://freesound.org/people/{page}/)")
            bad += 1
        else:
            print(f"fetched {sound_id} {what} ({len(data) / 1e6:.2f} MB)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
