"""Download the CC0 instruments the music prototype uses.

Everything comes from Versilian's VCSL and VSCO 2 Community Edition (both CC0-1.0,
https://github.com/sgossner/VCSL and https://github.com/sgossner/VSCO-2-CE). Only the
playing styles the scores use are fetched, about 1.3 GB of the libraries' 9 GB.
Files land in .cache/audio/samples/<library>, which git ignores. Each file is checked
against the git blob hash GitHub reports for it, and a file that already matches
isn't fetched again.

Run from anywhere:  python fetch_samples.py
"""

from __future__ import annotations

import concurrent.futures as futures
import hashlib
import http.client
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BRANCH = "master"
LIBRARIES = {
    "sgossner/VCSL": (
        "LICENSE",
        "Chordophones/Zithers/Upright Piano, Yamaha/",
        "Idiophones/Friction Idiophones/Wine Glasses/",
        "Membranophones/Other Membranophones/Ocean Drum/",
        "Membranophones/Struck Membranophones/Bass Drum 2/",
        "Membranophones/Struck Membranophones/Snare Drum, Modern 1/",
        "Idiophones/Struck Idiophones/Suspended Cymbal 1/",
        "Idiophones/Struck Idiophones/Gong 1/",
        # For the six songs after the first.
        "Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/",
        "Idiophones/Struck Idiophones/Vibraphone/Bowed/",
        "Idiophones/Struck Idiophones/Mark Trees/",
        "Idiophones/Plucked Idiophones/Kalimba, Kenya/",
        "Membranophones/Struck Membranophones/Frame Drum/",
        "Membranophones/Struck Membranophones/Tom 1/Mallet/",
    ),
    "sgossner/VSCO-2-CE": (
        "LICENSE",
        "Readme.txt",
        "Strings/Cello Section/pizzT/",
        "Strings/Cello Section/spic/",
        "Strings/Cello Section/trem/",
        "Strings/Solo Contrabass/Pizz/",
        "Strings/Solo Contrabass/Spic/",
        "Strings/Viola Section/pizz/",
        "Strings/Viola Section/spic/",
        "Strings/Violin Section/Pizz/",
        "Strings/Violin Section/Spic/",
        "Strings/Violin Section/Trem/",
        "Brass/F Horn/stac/",
        "Brass/F Horn/sus/",
        "Brass/Tenor Trombone/stac/",
        "Brass/Tenor Trombone/sus/",
        "Brass/Tuba/stac/",
        "Percussion/Timpani/",
        # For the six songs after the first.
        "Strings/Harp/",
        "Strings/Violin Section/susVib/",
        "Strings/Cello Section/susvib/",
        "Woodwinds/Flute/susNV/",
        "Woodwinds/Flute/stac/",
        "Woodwinds/Clarinet/susLong/",
        "Woodwinds/Clarinet/stac/",
        "Woodwinds/Bassoon/stac/",
        "Percussion/Glock/",
        "Percussion/Marimba/",
        "Percussion/Xylo/",
    ),
}
USER_AGENT = "shark-evolution-audio-setup"
SAMPLES = Path(__file__).resolve().parents[2] / ".cache" / "audio" / "samples"


def get(url: str, tries: int = 5) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except (OSError, http.client.HTTPException):
            if attempt == tries:
                raise
            time.sleep(attempt * 2)
    raise AssertionError("unreachable")


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def fetch(repo: str, entry: dict) -> tuple[str, int, bool]:
    path = entry["path"]
    target = SAMPLES / repo.split("/")[1] / path
    if target.exists() and blob_sha(target.read_bytes()) == entry["sha"]:
        return path, entry["size"], False
    url = f"https://raw.githubusercontent.com/{repo}/{BRANCH}/" + urllib.parse.quote(path)
    data = get(url)
    if blob_sha(data) != entry["sha"]:
        raise RuntimeError(f"hash mismatch: {path}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return path, entry["size"], True


def main() -> int:
    for repo, wanted in LIBRARIES.items():
        tree_url = f"https://api.github.com/repos/{repo}/git/trees/{BRANCH}?recursive=1"
        tree = json.loads(get(tree_url))
        entries = [
            e
            for e in tree["tree"]
            if e["type"] == "blob" and any(e["path"] == w or e["path"].startswith(w) for w in wanted)
        ]
        total = sum(e["size"] for e in entries)
        print(f"{len(entries)} files, {total / 1e6:.0f} MB from {repo}", flush=True)

        fetched = 0
        with futures.ThreadPoolExecutor(max_workers=6) as pool:
            for path, size, was_fetched in pool.map(lambda e: fetch(repo, e), entries):
                fetched += size if was_fetched else 0
        print(f"  {fetched / 1e6:.0f} MB downloaded, every file matches its hash", flush=True)
    print(f"in {SAMPLES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
