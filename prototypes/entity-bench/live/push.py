"""Copies the live bench's scripts into its place open in Studio, by the paths in Rojo's sourcemap, so the place
can be published again with File > Publish (see ../README.md). Edit mode only.

    python push.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import studio as S  # noqa: E402
import sync  # noqa: E402


def main() -> None:
    rojo = os.path.expanduser("~/.rokit/bin/rojo")
    out = os.path.join(HERE, "sourcemap.json")
    subprocess.run([rojo, "sourcemap", "default.project.json", "-o", out], cwd=HERE, check=True)
    with open(out, encoding="utf-8") as f:
        tree = json.load(f)
    os.remove(out)
    items: list[str] = []
    # Paths in this sourcemap are relative to this folder.
    sync.ROOT = HERE
    sync.walk(tree, [], [], items)
    with S.Studio("Entity Bench") as s:
        print(s.run(sync.SYNC % ("{\n" + ",\n".join(items) + "\n}"), "Edit"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
