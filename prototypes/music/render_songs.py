"""Render the reacting songs into out/songs/, with the index and the demo page beside them.

  .cache/audio/venv/Scripts/python.exe -I prototypes/music/render_songs.py            every song
  .cache/audio/venv/Scripts/python.exe -I prototypes/music/render_songs.py kelpwood   just one
  .cache/audio/venv/Scripts/python.exe -I prototypes/music/render_songs.py --jobs 3   three at once

Each song takes about a minute and its own seed, so the same score gives the same files.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import concurrent.futures as futures
import importlib
import json

import songkit
import songs


def render_one(name: str) -> dict:
    sys.path.insert(0, str(HERE))
    module = importlib.import_module(f"songs.{name}")
    return songkit.render(module)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 1
    if "--jobs" in sys.argv:
        args = [a for a in args if a != str(jobs)]
    names = args or songs.ORDER
    unknown = [n for n in names if n not in songs.ORDER]
    if unknown:
        raise SystemExit(f"unknown songs: {unknown}; known: {songs.ORDER}")

    songkit.OUT.mkdir(parents=True, exist_ok=True)
    index_path = songkit.OUT / "songs.json"
    entries = {e["id"]: e for e in json.loads(index_path.read_text(encoding="utf-8"))} if index_path.exists() else {}
    if jobs > 1:
        with futures.ProcessPoolExecutor(max_workers=jobs) as pool:
            for entry in pool.map(render_one, names):
                entries[entry["id"]] = entry
    else:
        for name in names:
            entry = render_one(name)
            entries[entry["id"]] = entry

    ids = [importlib.import_module(f"songs.{n}").ID for n in songs.ORDER if (HERE / "songs" / f"{n}.py").exists()]
    ordered = [entries[i] for i in ids if i in entries]
    index_path.write_text(json.dumps(ordered, indent=1), encoding="utf-8")

    # A copy of the demo beside its audio, for the music-demo server in .claude/launch.json.
    page = (HERE / "reactive_demo.html").read_text(encoding="utf-8")
    head = '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>*,*::before,*::after{box-sizing:border-box}body{margin:0}[hidden]{display:none!important}</style></head><body>'
    (songkit.OUT / "index.html").write_text(head + page + "</body></html>", encoding="utf-8")
    for entry in ordered:
        print(f"{entry['id']:18s} {entry['loopSeconds']:6.1f} s  {entry['megabytes']:4.1f} MB  " + "  ".join(f"{s} {v['lufs']:.1f}" for s, v in entry["measured"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
