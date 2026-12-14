"""Single bites, each made a different way, to find what reads as a bite.

The developer heard two rounds of fight bites built from first principles and said
neither sounded like a bite yet (2026-11-07). A fight also buries the bite under
thrashing, a throw and a gulp. So these are one bite each, about half a second long,
with nothing around them. They're at a mid-size shark's pitch (about 17 studs, where
the size rule shifts nothing), and the sea doesn't muffle them. The earlier rounds were
cut above 8 kHz, which takes the edge off a crunch.

  apple-rec     a real apple bite, the recording itself, as a reference point
  apple-trace   the same bite traced by trace.py, made by code: does tracing keep it?
  crunchy       a shark's bite built from traces: a celery crack as the teeth break in,
                the apple's crunch at 1.7 times its speed, a squish under it, a jaw thud,
                and a low thump on the apple's loudest crack
  meaty         a jaw thud and a squish as the teeth sink in, then the chicken carcass's
                flesh ripping, with a crack of bone inside it
  *-big         the same two from a great white: 4 semitones lower and 12% slower

Everything but apple-rec is made by code: trace.py plays each recording's shape on new
noise, and the jaw thud and thump are bite_test.py's.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bite_test as bt  # noqa: E402
import foley  # noqa: E402
import sfxkit as kit  # noqa: E402
import trace  # noqa: E402

# Every single bite is as loud as the next over its loudest 50 ms, so none wins by
# loudness. The fights are levelled by their loudest 400 ms, which reads a crunch's
# sparse cracks 20-30 dB under their peaks: levelled that way, the rebuilt crunch lost
# about 10 dB off its cracks to the limiters, and a celery crack would lose 16. Over
# 50 ms the gap is 10-21 dB, so at -20 here nothing loses more than a few dB.
TARGET = -20.0
CEILING_DB = -2.0

# Where in each recording, in seconds: (Freesound id, start, length)
APPLE = (275015, 0.12, 0.62)  # wadaltmon's apple bite: first crack, the teeth going in, the break, the last cracks
CRACK = (571927, 11.383, 0.09)  # feathericci's celery: one clean crack and its echo 40 ms later
SQUISH = (575332, 12.668, 0.14)  # breadparticles' sponge: the wettest squeeze
TEAR = (234236, 11.35, 0.26)  # ProductionNow's chicken carcass: an even stretch of ripping

MID = bt.Size("mid", 7.9 * 2.0 ** (4.0 / 3.7))  # where the size rule shifts nothing
SPEED = 0.6  # the apple's 0.62 s bite told in 0.37 s: a shark bites faster than a person
BREAK = 0.27  # the apple's loudest crack, seconds into its segment

# Each layer's loudest 50 ms, in dB against the bite's lead layer.
LEVELS = {
    "crunch": 0.0,
    "crack": -2.0,
    "squish": -10.0,
    "clamp": -10.0,
    "whoomph": -8.0,
    "tear": 0.0,
    "sink": -3.0,
    "bone": -8.0,
}


@lru_cache(maxsize=None)
def shape(segment: tuple[int, float, float]) -> trace.Shape:
    return trace.analyse(*segment)


def recording(segment: tuple[int, float, float]) -> np.ndarray:
    sound_id, start, length = segment
    x = foley.load(sound_id)
    return kit.fade(x[kit.samples(start) : kit.samples(start + length)].copy(), 0.001, 0.03)


class Layers:
    """A bite being built: each layer set to its level over 50 ms, with nothing
    shaving its peaks."""

    def __init__(self, seconds: float) -> None:
        self.out = np.zeros(kit.samples(seconds))

    def add(self, name: str, x: np.ndarray, at: float) -> None:
        kit.place(self.out, x * kit.db(LEVELS[name] - kit.burst_max(x)), at)


def crunchy(size: bt.Size, seed: int) -> np.ndarray:
    r, st = size.ratio, size.stretch
    mix = Layers(1.0 * st)
    mix.add("clamp", bt.clamp(size, bt.seeded(seed, "clamp")), 0.0)
    mix.add("crack", trace.render(shape(CRACK), bt.seeded(seed, "crack"), r, st), 0.0)
    mix.add("squish", trace.render(shape(SQUISH), bt.seeded(seed, "squish"), r, st), 0.004)
    mix.add("crunch", trace.render(shape(APPLE), bt.seeded(seed, "crunch"), r, SPEED * st), 0.03 * st)
    mix.add("whoomph", bt.whoomph(size, bt.seeded(seed, "whoomph")), (0.03 + BREAK * SPEED) * st)
    return mix.out


def meaty(size: bt.Size, seed: int) -> np.ndarray:
    r, st = size.ratio, size.stretch
    mix = Layers(1.0 * st)
    mix.add("clamp", bt.clamp(size, bt.seeded(seed, "clamp")), 0.0)
    mix.add("whoomph", bt.whoomph(size, bt.seeded(seed, "whoomph")), 0.0)
    mix.add("sink", trace.render(shape(SQUISH), bt.seeded(seed, "sink"), r, st), 0.003)
    mix.add("tear", trace.render(shape(TEAR), bt.seeded(seed, "tear"), r, 0.85 * st), 0.07 * st)
    mix.add("bone", trace.render(shape(CRACK), bt.seeded(seed, "bone"), r, st), 0.12 * st)
    return mix.out


def finish(x: np.ndarray) -> tuple[np.ndarray, float]:
    """Set the loudest 50 ms to TARGET and catch any peak over the ceiling. Returns the
    bite and the most the limiter took off, in dB."""
    gain = TARGET - kit.burst_max(x)
    for _ in range(6):
        scaled = x * kit.db(gain)
        limited = bt.limit(scaled, CEILING_DB, release=0.008)
        miss = TARGET - kit.burst_max(limited)
        if abs(miss) < 0.1:
            break
        gain += miss
    loud = np.abs(scaled) > 1e-4
    cut = float(np.max(20 * np.log10(np.abs(scaled[loud]) / np.maximum(np.abs(limited[loud]), 1e-12))))
    return limited, cut


def trim(x: np.ndarray, tail: float = 0.06) -> np.ndarray:
    """Cut the silence after the last sound, keeping a short tail."""
    loud = np.nonzero(np.abs(x) > kit.db(-60.0))[0]
    end = min(len(x), (int(loud[-1]) if len(loud) else 0) + kit.samples(tail))
    return kit.fade(x[:end], 0.0, min(0.04, tail))


SINGLES = (
    ("apple-rec", "Apple, recorded", "A real apple bite, for reference. The recording itself.", "recording"),
    ("apple-trace", "Apple, traced", "The same bite made by code from its shape. No recording plays.", "traced"),
    ("crunchy", "Crunchy", "Celery cracks as the teeth break in, the apple's crunch sped up, a squish, a jaw thud and a thump.", "traced"),
    ("meaty", "Meaty", "A jaw thud and a squish as the teeth sink in, then flesh ripping, with a crack of bone inside.", "traced"),
    ("crunchy-big", "Crunchy, great white", "Crunchy from a shark 4.5 times as long: lower and a little slower.", "traced"),
    ("meaty-big", "Meaty, great white", "Meaty from a shark 4.5 times as long.", "traced"),
)


def build(key: str, seed: int) -> np.ndarray:
    if key == "apple-rec":
        return recording(APPLE)
    if key == "apple-trace":
        return trace.render(shape(APPLE), bt.seeded(seed, "apple"))
    size = bt.BIG if key.endswith("-big") else MID
    return (crunchy if key.startswith("crunchy") else meaty)(size, seed)


def render(out: Path) -> list[dict[str, object]]:
    """Render every single bite into `out` and return the listening page's entries."""
    entries = []
    for key, label, note, kind in SINGLES:
        audio, cut = finish(build(key, 20261108))
        audio = trim(audio)
        name = f"single_{key}"
        sf.write(out / f"{name}.wav", audio.astype(np.float32), kit.SR, subtype="PCM_16")
        sf.write(out / f"{name}.mp3", audio.astype(np.float32), kit.SR, format="MP3", bitrate_mode="CONSTANT", compression_level=0.3)
        m = {**bt.measure(audio), "burst": round(kit.burst_max(audio), 1), "limiterDb": round(cut, 1)}
        print(f"single    {key:14} " + " ".join(f"{k} {v}" for k, v in m.items()))
        entries.append({"id": key, "label": label, "note": note, "kind": kind, "file": f"{name}.mp3", **m})
    return entries


if __name__ == "__main__":
    target = Path(__file__).resolve().parent / "out" / "single"
    target.mkdir(parents=True, exist_ok=True)
    render(target)
    print(f"mid-size shark: {MID.length:.1f} studs, {MID.semitones:+.2f} semitones; great white {bt.BIG.semitones:+.2f}, {bt.BIG.stretch:.2f}x as long")
