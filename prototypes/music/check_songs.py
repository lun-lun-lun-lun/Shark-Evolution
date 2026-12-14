"""Checks on the files the demo plays, for an author who can't listen to them.

Reads every song's MP3s back as a browser or a game would get them, and asks: do the layers
stay lined up, does each loop with no seam, does every tier chime fit the chord it plays over
and sit under the music, and does every sting end before the next one? Passing says nothing
about whether the music is any good.

  .cache/audio/venv/Scripts/python.exe -I prototypes/music/check_songs.py [song ids]
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import importlib
import json

import numpy as np
import soundfile as sf

import musiclib as lib
import songkit
import songs
from musiclib import SR

SEAM_CORRELATION = 0.98
LAG_LIMIT_MS = 2.0
# A tier chime should sit at least this far under the calm music it plays over, in LU.
TIER_UNDER_SWIM = 3.0
# How much of a chime's pitched energy must be its chord's notes.
CHIME_IN_CHORD = 0.8


def read(path: Path) -> np.ndarray:
    audio, rate = sf.read(path, dtype="float64", always_2d=True)
    if rate != SR:
        raise ValueError(f"{path.name} is {rate} Hz")
    return audio


def best_lag(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """How far b is shifted against a, in ms, and how alike they are at that shift."""
    size = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    cross = np.fft.irfft(np.fft.rfft(a, size) * np.conj(np.fft.rfft(b, size)), size)
    limit = int(0.1 * SR)
    window = np.concatenate([cross[-limit:], cross[: limit + 1]])
    lag = int(np.argmax(window)) - limit
    value = float(window[lag + limit] / max(np.sqrt(np.sum(a**2) * np.sum(b**2)), 1e-12))
    return -lag * 1000.0 / SR, value


def check_song(module) -> list[str]:
    folder = songkit.OUT / module.ID
    plan = json.loads((folder / "map.json").read_text(encoding="utf-8"))
    loop, pad = plan["loopSeconds"], plan["padSeconds"]
    problems: list[str] = []
    print(f"\n== {module.TITLE} ({module.KEY[0]} {module.KEY[1]}, {module.GRID.meter}, {loop:.1f} s)")

    shifts = []
    for name in ("calm", "tense", "full"):
        mp3 = read(folder / f"{name}.mp3").mean(axis=1)
        master = read(folder / f"{name}.wav").mean(axis=1)
        start = int(pad * SR)
        count = int(8.0 * SR)
        shift, alike = best_lag(master[:count], mp3[start : start + count])
        shifts.append(shift)
        early = mp3[int(0.1 * SR) : int(0.9 * SR)]
        later = mp3[int((0.1 + loop) * SR) : int((0.9 + loop) * SR)]
        seam_shift, seam = best_lag(early, later)
        print(f"  {name:6s} {len(mp3) / SR:6.2f} s, {shift:+5.1f} ms against its master ({alike:.3f} alike), seam {seam:.4f} alike at {seam_shift:+.2f} ms")
        if seam < SEAM_CORRELATION or abs(seam_shift) > LAG_LIMIT_MS:
            problems.append(f"{module.ID} {name}: the two sides of the loop point differ")
    if max(shifts) - min(shifts) > LAG_LIMIT_MS:
        problems.append(f"{module.ID}: the layers aren't lined up with each other")

    swim = read(folder / "state_swim.wav")
    swim_lufs = lib.lufs(swim)
    stings = read(folder / "stings.mp3")
    cell = plan["tier"]["cellSeconds"]
    key = songkit.scale(*module.KEY)
    worst_fit, loudest = 1.0, -99.0
    for index, (start, chord) in enumerate(zip(plan["tier"]["starts"], module.CHORDS)):
        region = stings[int(start * SR) : int((start + cell) * SR)]
        classes = {songkit.pitch_class(n) for n in chord.chime}
        voiced = {songkit.pitch_class(n) for n in chord.voicing} | key
        if not classes <= voiced:
            problems.append(f"{module.ID} chord {chord.name}: chime notes {sorted(classes)} aren't in the chord or the key")
        fit = songkit.in_key(region[: int(1.5 * SR)], classes)
        worst_fit = min(worst_fit, fit)
        level = lib.lufs(region)
        loudest = max(loudest, level)
        envelope = np.abs(region).max(axis=1)
        tail = 20.0 * np.log10(max(float(envelope[-512:].max()), 1e-9))
        if fit < CHIME_IN_CHORD:
            problems.append(f"{module.ID} chime over {chord.name}: only {100 * fit:.0f}% of it is the chord's notes")
        if tail > -40.0:
            problems.append(f"{module.ID} chime over {chord.name} doesn't end inside its cell")
    print(f"  tier chimes: loudest {loudest:.1f} LUFS against calm's {swim_lufs:.1f}; worst chord fit {100 * worst_fit:.0f}%")
    if loudest > swim_lufs - TIER_UNDER_SWIM:
        problems.append(f"{module.ID}: a tier chime is within {TIER_UNDER_SWIM} LU of the calm music")
    for name in ("die", "leave"):
        start, length = plan[name]
        region = stings[int(start * SR) : int((start + length) * SR)]
        print(f"  {name}: {lib.lufs(region):.1f} LUFS, true peak {lib.true_peak_db(region):.1f} dBTP")
    print(f"  stings true peak {lib.true_peak_db(stings):.1f} dBTP")
    return problems


def main() -> int:
    wanted = sys.argv[1:]
    problems: list[str] = []
    for name in songs.ORDER:
        module = importlib.import_module(f"songs.{name}")
        if wanted and module.ID not in wanted and name not in wanted:
            continue
        problems += check_song(module)
    print("\nPASS: no technical faults" if not problems else "\nFAIL: " + "; ".join(problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
