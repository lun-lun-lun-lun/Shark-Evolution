"""Puts only the game's own scripts (../../src) into the open Studio place, as game.py does, without first
reinstalling the map's scripts and data (install.py). For a place whose map differs from the one the map tools hold
now, such as the Shark Playtest place (Brickwater Bay) while the tools hold the test tank.

    SE_STUDIO_NAME="Shark Playtest" python tools/game_scripts.py
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import game  # noqa: E402

if __name__ == "__main__":
    game.on(with_map=False)
