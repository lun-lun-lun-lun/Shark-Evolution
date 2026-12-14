"""A shark's bite, made by code, for the developer to judge on a phone.

The first round built it two ways: scripted, and with foley (the crunch, squish and
tear from CC0 recordings of celery, an apple, a sponge and a chicken carcass, in
`Foley`). The developer preferred scripted, but its tear didn't sound like a bite, a
crunch or flesh. So the fights now render three ways, all scripted:

  before   the first scripted bite, unchanged
  crunchy  rebuilt layers (crunch_bone, squelch, tear_flesh), bone leading
  meaty    the same layers, wet flesh leading

The rebuilt layers follow what the recordings measure like, and none of them plays a
recording. The school of fish is "before" only. The developer said those didn't sound
like bites yet either, so the page now leads with single bites made other ways
(single_bites.py), which this renders too.

Each version renders three clips, timed to the game's own bite (wiki/systems/
eating-and-bites.md and animation.md): a starter tearing a chunk from a bony fish
(snap, hold, 0.8 s thrash, tear on the camera kick, throw, gulp 0.5 s later); a big
shark doing the same; and a starter eating a school of five small fish. Every layer is
pitched by the shark's size with the sound effects report's rule, about 3.7 semitones
down per doubling of length.

Run from the repository root:
  .cache/audio/venv/Scripts/python.exe -I prototypes/sfx/bite_test.py
Output goes to prototypes/sfx/out/bite/: one MP3 and WAV per clip, music to play under
them, and bites.json, which the listening page reads.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import json
import math
import shutil
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import foley  # noqa: E402
import sfxkit as kit  # noqa: E402
from sfxkit import Mode, attack_decay, butter, db, decay, noise, place, samples, svf, times  # noqa: E402

OUT = HERE / "out" / "bite"
MUSIC = ROOT / "prototypes" / "music" / "out" / "songs" / "open-water"

# How loud each clip is, as its loudest 400 ms. The listening page plays the music
# MUSIC_GAIN_DB under its rendered level, so calm music (swim) comes out at about -27 LUFS
# and fight music (charge) at -19: a tear sits 1.5 LU over fight music, and eating a
# school, which happens all the time, 2 LU over calm music.
FIGHT_LUFS = -17.5
SCHOOL_LUFS = -25.0
MUSIC_GAIN_DB = -4.0
CEILING_DBTP = -1.0
MAX_CREST_DB = 14.0


@dataclass(frozen=True)
class Size:
    label: str
    length: float  # the shark's length in studs

    @property
    def semitones(self) -> float:
        # The report's rule: +4 for a starter lemon shark (7.9 studs), 3.7 down per doubling.
        return 4.0 - 3.7 * math.log2(self.length / 7.9)

    @property
    def ratio(self) -> float:
        return kit.semis(self.semitones)

    @property
    def stretch(self) -> float:
        """Bigger sharks' sounds last longer: the square root of the pitch drop."""
        return self.ratio**-0.5


STARTER = Size("starter", 7.9)
BIG = Size("big", 7.9 * 4.5)  # a great white, near 36 studs: about -4 semitones


# Scripted layers ----------------------------------------------------------------------


def jaw_snap(size: Size, rng: np.random.Generator) -> np.ndarray:
    """Two hard tooth clicks 22-34 ms apart, like a woodblock, over a low knock: the
    "it connected" cue."""
    p, s = size.ratio, size.stretch
    out = np.zeros(samples(0.14 * s))
    gap = rng.uniform(0.022, 0.034)
    for k, (f, gain) in enumerate(((1300.0, 1.0), (1080.0, 0.7))):
        f *= p * rng.uniform(0.96, 1.04)
        click = kit.modes([Mode(f, 0.010, 1.0), Mode(f * 1.58, 0.006, 0.45), Mode(f * 2.37, 0.004, 0.22)], 0.06, rng)
        edge = butter(noise(samples(0.0006), rng), "bandpass", (800.0, 5000.0), 2) * 0.5
        place(out, edge, k * gap)
        place(out, click, k * gap, gain)
    n = samples(0.08 * s)
    phase = kit.sweep_phase(230.0 * p, 160.0 * p, n)
    knock = (np.sin(phase) + 0.45 * np.sin(2 * phase)) * attack_decay(n, 0.002, 0.022 * s)
    place(out, knock, 0.0, 0.7)
    return out


def clamp(size: Size, rng: np.random.Generator) -> np.ndarray:
    """The jaws closing on a body: a short dull thud and a puff of water."""
    p, s = size.ratio, size.stretch
    n = samples(0.08 * s)
    phase = kit.sweep_phase(160.0 * p, 110.0 * p, n)
    thud = (np.sin(phase) + 0.6 * np.sin(2 * phase) + 0.3 * np.sin(3 * phase)) * attack_decay(n, 0.003, 0.02 * s)
    puff = butter(noise(n, rng), "lowpass", 900.0 * p, 2) * attack_decay(n, 0.001, 0.015)
    return thud + 0.4 * puff


def micro_bubbles(size: Size, length: float, count: int, rng: np.random.Generator) -> np.ndarray:
    """Many tiny bubbles close together: what wetness is made of."""
    p = size.ratio

    def one(r: np.random.Generator, _: int) -> np.ndarray:
        return kit.bubble(float(np.exp(r.uniform(np.log(700), np.log(2600)))) * p, r, amp=float(r.lognormal(0, 0.5)))

    return kit.grains(length, count, one, rng, spread=0.5)


def wet(size: Size, length: float, rng: np.random.Generator) -> np.ndarray:
    """A squish: micro-bubbles over a slosh of low noise that flutters."""
    n = samples(length)
    slosh = butter(noise(n, rng), "lowpass", 1200.0 * size.ratio, 2)
    flutter = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * rng.uniform(18, 30) * times(n)))
    slosh *= flutter * attack_decay(n, 0.01, length * 0.35)
    return 0.6 * slosh + micro_bubbles(size, length, int(70 * length / 0.15), rng)


def crunch(size: Size, rng: np.random.Generator) -> np.ndarray:
    """A burst of fractures through fibrous resonances, dense at first and thinning,
    over a short hollow thock: celery made of numbers."""
    p, s = size.ratio, size.stretch
    pad = samples(0.006)

    def crack(r: np.random.Generator, _: int) -> np.ndarray:
        n = samples(r.uniform(0.0015, 0.006))
        x = np.concatenate([noise(n, r) * decay(n, r.uniform(0.0005, 0.0018)), np.zeros(pad)])
        fc = r.uniform(900.0, 3400.0) * p
        return svf(x, fc, r.uniform(1.5, 4.0)) * float(r.lognormal(0, 0.6))

    length = 0.15 * s
    body = kit.grains(length, 75, crack, rng, spread=0.3)
    thock = kit.modes([Mode(430.0 * p, 0.03 * s, 1.0), Mode(430.0 * p * 1.9, 0.015, 0.4)], 0.12 * s, rng)
    out = np.zeros(max(len(body), len(thock)))
    place(out, kit.normalise_peak(body), 0.0)
    place(out, thock, 0.0, 0.5)
    place(out, wet(size, 0.12 * s, rng), 0.01, 0.35)
    return out


def rip(size: Size, rng: np.random.Generator) -> np.ndarray:
    """Tearing: a stick-slip train of impulses speeding up, through a band rising
    300 -> 900 Hz."""
    p, s = size.ratio, size.stretch
    n = samples(0.22 * s)
    rate = np.linspace(70.0, 200.0, n) * p**0.5
    hits = (rng.random(n) < rate / kit.SR) * rng.lognormal(0, 0.5, n) * rng.choice([-1.0, 1.0], n)
    excite = hits + 0.12 * noise(n, rng)
    x = svf(excite, kit.sweep_freq(300.0 * p, 900.0 * p, n), 2.2)
    return x * attack_decay(n, 0.06 * s, 0.08 * s)


def pop(size: Size, rng: np.random.Generator) -> np.ndarray:
    """The chunk coming free: a sine falling 900 -> 300 Hz and a bubble."""
    p, s = size.ratio, size.stretch
    n = samples(0.09 * s)
    tone = np.sin(kit.sweep_phase(900.0 * p, 300.0 * p, n)) * attack_decay(n, 0.001, 0.025 * s)
    out = np.zeros(samples(0.2))
    place(out, tone, 0.0)
    place(out, kit.bubble(800.0 * p, rng), 0.01, 0.6)
    return out


def whoomph(size: Size, rng: np.random.Generator) -> np.ndarray:
    """Weight: a short low thump falling 95 -> 60 Hz, with its 2nd to 4th harmonics
    (about 190-380 Hz at mid size) so a phone, which can't play the fundamental, still
    hears it. Soft clipping was tried first and fanned it into a sweeping comb, which
    read as a zap."""
    p, s = size.ratio, size.stretch
    n = samples(0.22 * s)
    phase = kit.sweep_phase(95.0 * p, 60.0 * p, n)
    t = times(n)
    x = np.sin(phase)
    for k, (amp, tau) in enumerate(((0.7, 0.05), (0.5, 0.035), (0.3, 0.025)), start=2):
        x += amp * np.sin(k * phase) * np.exp(-t / (tau * s))
    return x * attack_decay(n, 0.004, 0.06 * s)


def thrash(size: Size, length: float, rng: np.random.Generator, chew: Callable[[float], np.ndarray]) -> np.ndarray:
    """One loop for the hold, not a sound per swing: churned water pulsing with the
    head's 4.2 whips a second, bubbles on each whip, and chewing. It eases in at 14/s
    and out at 7/s, like the animation."""
    p = size.ratio
    tail = 0.4
    n = samples(length + tail)
    t = times(n)
    whip = np.abs(np.sin(np.pi * 4.2 * t)) ** 3
    churn = butter(noise(n, rng), "lowpass", 1200.0 * p, 2) * (0.3 + whip)
    out = churn * 0.5
    for k in range(int(length * 4.2)):
        at = (k + 0.5) / 4.2
        for _ in range(rng.integers(2, 5)):
            place(out, kit.bubble(float(rng.uniform(400, 1500)) * p, rng, amp=0.4), at + rng.uniform(-0.03, 0.05))
        if k % 2 == 1:
            place(out, chew(rng.uniform(0.08, 0.14)), at + rng.uniform(-0.02, 0.02), 0.55)
    rise = 1.0 - np.exp(-t * 14.0)
    fall = np.where(t > length, np.exp(-(t - length) * 7.0), 1.0)
    return out * rise * fall


def whoosh(size: Size, rng: np.random.Generator) -> np.ndarray:
    """The throw and the yank as one: a noise band sweeping down."""
    p, s = size.ratio, size.stretch
    n = samples(0.4 * s)
    x = svf(noise(n, rng), kit.sweep_freq(1400.0 * p, 350.0 * p, n), 1.3)
    return x * attack_decay(n, 0.07 * s, 0.12 * s)


def gulp(size: Size, rng: np.random.Generator) -> np.ndarray:
    """A small throat click, a sine falling 400 -> 150 Hz, then one big bubble once the
    fall has faded. Overlapping, the two beat into a flutter."""
    p, s = size.ratio, size.stretch
    out = np.zeros(samples(0.35 * s))
    click = kit.modes([Mode(620.0 * p, 0.004, 1.0)], 0.02, rng)
    n = samples(0.12 * s)
    drop = np.sin(kit.sweep_phase(400.0 * p, 150.0 * p, n)) * attack_decay(n, 0.004, 0.035 * s)
    slosh = butter(noise(samples(0.08), rng), "lowpass", 500.0 * p, 2) * attack_decay(samples(0.08), 0.005, 0.02)
    place(out, click, 0.0, 0.4)
    place(out, kit.fade(drop, 0.0005, 0.02), 0.008)
    place(out, kit.bubble(300.0 * p * rng.uniform(0.94, 1.06), rng, damping=2.5), 0.11 * s, 0.6)
    place(out, slosh, 0.01, 0.4)
    return out


def slurp(size: Size, rng: np.random.Generator) -> np.ndarray:
    """Suction pulling a small fish in: a noise band rising 300 -> 2000 Hz into a bubble."""
    p, s = size.ratio, size.stretch
    length = 0.12 * s
    n = samples(length)
    x = svf(noise(n, rng), kit.sweep_freq(300.0 * p, 2000.0 * p, n), 1.5)
    x *= (times(n) / length) ** 1.5
    out = np.zeros(samples(length + 0.1))
    place(out, kit.fade(x, 0.001, 0.008), 0.0)
    place(out, kit.bubble(1500.0 * p, rng), length - 0.01, 0.5)
    return out


# Rebuilt flesh layers -------------------------------------------------------------------
#
# The developer found the first scripted tear didn't sound like a bite, a crunch or
# flesh (2026-11-07). Next to real recordings its layers were dense, dark and ringing:
# the crunch a steady crackle near 1 kHz, the squish clean bubble tones, the rip a low
# resonant rasp. The real ones are sparse, sharp and broadband: celery breaks in two or
# three separate cracks reaching past 10 kHz, each gone in about 15 ms with near-silence
# between; a squish is nearly flat from 100 Hz to 10 kHz and flickers every few
# milliseconds; a tear is a 1-8 kHz hiss full of separate fibre snaps. These follow that.


def tick(rng: np.random.Generator, length: float = 0.0006, tau: float = 0.00025) -> np.ndarray:
    """A broadband tick: noise a fraction of a millisecond long."""
    n = samples(length)
    return noise(n, rng) * decay(n, tau)


def flicker(n: int, rate: float, tau: tuple[float, float], rng: np.random.Generator, sigma: float = 0.7) -> np.ndarray:
    """A level that flickers: random events at `rate` a second, each dying over a few
    milliseconds, at random strengths. Peak 1."""
    events = (rng.random(n) < rate / kit.SR) * rng.lognormal(0.0, sigma, n)
    shape = decay(samples(0.03), float(rng.uniform(*tau)))
    out = signal.fftconvolve(events, shape)[:n]
    return out / (np.max(out) + 1e-12)


def fracture(size: Size, rng: np.random.Generator) -> np.ndarray:
    """One crack through something crisp: a sharp tick, a noisy body that dies in
    3-7 ms with a hollow ring at 1.1-1.6 kHz, a dull thock, and micro-cracks in its
    tail."""
    p = size.ratio
    n = samples(0.05)
    t = times(n)
    tau = rng.uniform(0.003, 0.007)
    body = butter(noise(n, rng) * np.exp(-t / tau), "highpass", 700.0 * p, 2)
    hollow = svf(noise(n, rng) * np.exp(-t / (tau * 1.4)), rng.uniform(1100.0, 1600.0) * p, 3.0)
    # the thock is a band of noise, not a sine: a sine at 400 Hz led the spectrum and rang like a woodblock
    thock = svf(noise(n, rng) * np.exp(-t / 0.006), rng.uniform(320.0, 480.0) * p, 1.2)
    out = 0.9 * body + 0.6 * hollow + 0.3 * kit.normalise_peak(thock) * np.max(np.abs(body))
    place(out, tick(rng), 0.0, 2.0)
    for _ in range(rng.integers(2, 7)):
        place(out, tick(rng, 0.0004, 0.00015), rng.uniform(0.002, 0.025), rng.uniform(0.15, 0.5))
    return out


def crunch_bone(size: Size, rng: np.random.Generator, strengths: tuple[float, ...] = (1.0, 0.65, 0.45, 0.3)) -> np.ndarray:
    """Teeth going through bone or cartilage: two to four separate cracks 18-55 ms
    apart, each weaker than the last."""
    s = size.stretch
    out = np.zeros(samples(0.3 * s))
    at = 0.0
    for k in range(int(rng.integers(2, len(strengths) + 1))):
        place(out, fracture(size, rng), at, strengths[k] * rng.uniform(0.85, 1.1))
        at += rng.uniform(0.018, 0.055) * s
    return butter(out, "lowpass", 8000.0 * size.ratio**0.5, 2)


def squelch(size: Size, rng: np.random.Generator, length: float = 0.14) -> np.ndarray:
    """Wet flesh squeezed: a smack, then noise nearly flat from 120 Hz to 7 kHz whose
    level flickers every few milliseconds as pockets of liquid give, over a low slosh,
    all dying away."""
    p, s = size.ratio, size.stretch
    length *= s
    n = samples(length)
    t = times(n)
    # separate pops of liquid about every 8 ms, with deep dips between, as in a real squish
    wide = butter(butter(noise(n, rng), "highpass", 150.0 * p, 1), "lowpass", 10000.0 * p**0.5, 2)
    wide *= (0.04 + flicker(n, 130.0 / s, (0.0015, 0.004), rng, sigma=0.9)) * np.exp(-t / (0.06 * s))
    slosh = butter(noise(n, rng), "lowpass", 300.0 * p, 2)
    slosh *= (0.4 + 0.6 * flicker(n, 40.0, (0.006, 0.012), rng)) * np.exp(-t / (0.045 * s))
    m = samples(0.004)
    smack = butter(noise(m, rng), "lowpass", 8000.0, 2) * decay(m, 0.0012)
    out = kit.normalise_peak(wide) + 0.3 * kit.normalise_peak(slosh)
    place(out, kit.normalise_peak(smack), 0.0, 1.3)
    return kit.fade(out, 0.0003, 0.01)


def tear_flesh(size: Size, rng: np.random.Generator, length: float = 0.26, wet_db: float = -10.0) -> np.ndarray:
    """Flesh ripping: a 1-7 kHz hiss full of separate fibre snaps. The snaps come
    faster as the chunk gives (30 -> 120 a second), some in pairs or threes, a few much
    louder than the rest; the hiss swells, holds and drops as it comes free; and it's
    wet underneath."""
    p, s = size.ratio, size.stretch
    length *= s
    n = samples(length)
    t = times(n)
    u = t / length
    snaps = np.zeros(n + samples(0.02))
    rate = (30.0 + 90.0 * u**1.5) / s
    for i in np.nonzero(rng.random(n) < rate / kit.SR)[0]:
        at, amp = i / kit.SR, float(rng.lognormal(0.0, 0.8))
        for _ in range(1 + int(rng.random() < 0.4) + int(rng.random() < 0.15)):
            m = samples(rng.uniform(0.002, 0.006))
            snap = noise(m, rng) * decay(m, rng.uniform(0.0008, 0.0025))
            place(snaps, snap, at, amp)
            place(snaps, tick(rng), at, amp * 1.5)
            at += rng.uniform(0.002, 0.008)
            amp *= rng.uniform(0.3, 0.6)
    snaps = butter(snaps[:n], "highpass", 900.0 * p, 2)
    swell = np.clip(u / 0.4, 0, 1) * np.clip((1.0 - u) / 0.15, 0, 1)
    hiss = butter(noise(n, rng), "bandpass", (1000.0 * p, min(7000.0 * p**0.5, 20000.0)), 2)
    hiss *= swell * (0.3 + flicker(n, 150.0, (0.002, 0.004), rng))
    out = kit.normalise_peak(snaps) + 0.2 * kit.normalise_peak(hiss)
    # the wet layer is high-passed: a real tear has almost nothing under 1 kHz
    wet = butter(squelch(size, rng, length / s), "highpass", 700.0 * p, 2)
    place(out, kit.normalise_peak(wet), 0.0, db(wet_db))
    return butter(out, "lowpass", 8000.0 * p**0.5, 2)


def crunchy_bite(size: Size, rng: np.random.Generator) -> np.ndarray:
    """Bone leads: the cracks, with a squish under them."""
    out = np.zeros(samples(0.4 * size.stretch))
    place(out, kit.normalise_peak(crunch_bone(size, rng)), 0.0)
    place(out, kit.normalise_peak(squelch(size, rng)), 0.004, db(-8))
    return out


def meaty_bite(size: Size, rng: np.random.Generator) -> np.ndarray:
    """Flesh leads: a long wet squelch, with two softer cracks inside it."""
    out = np.zeros(samples(0.4 * size.stretch))
    place(out, kit.normalise_peak(squelch(size, rng, 0.2)), 0.0)
    place(out, kit.normalise_peak(crunch_bone(size, rng, (0.55, 0.35))), 0.012, db(-5))
    return out


# Foley layers -------------------------------------------------------------------------

CELERY = (571927, 435357, 124391)
APPLE = (275015,)
SPONGE = (575332,)
CARCASS = (234236,)


def _treat(x: np.ndarray, ratio: float, top: float = 5500.0) -> np.ndarray:
    """A recording made to fit underwater: pitched, its rumble and its fizz cut."""
    y = kit.resample(x, ratio)
    y = butter(butter(y, "highpass", 150.0, 2), "lowpass", top, 2)
    return kit.normalise_peak(kit.fade(y, 0.0005, min(0.04, len(y) / kit.SR * 0.3)))


class Foley:
    """Hits picked from the recordings by foley.py, handed out without repeats."""

    def __init__(self) -> None:
        self.crunches = foley.best(CELERY, 0.16, 10)
        self.apples = foley.best(APPLE, 0.16, 3, min_peak_db=-8.0)
        self.squishes = foley.best(SPONGE, 0.14, 8)
        self.rips = self._rips()
        self.used: dict[str, int] = {}

    @staticmethod
    def _rips() -> list[foley.Candidate]:
        """Tearing is a texture, not a hit: windows of 0.26 s that stay busy throughout,
        scored by how loud and how even they are, and by having no steady pitch."""
        x = foley.load(CARCASS[0])
        win, step = kit.samples(0.26), kit.samples(0.05)
        scored = []
        for a in range(0, len(x) - win, step):
            seg = x[a : a + win]
            parts = np.array_split(seg, 6)
            levels = np.array([np.sqrt(np.mean(q**2)) for q in parts]) + 1e-9
            loud = 20 * np.log10(np.sqrt(np.mean(seg**2)) + 1e-9)
            even = 20 * np.log10(levels.min() / levels.max())
            per = foley.periodicity(seg)
            scored.append((loud + 0.5 * even - 20 * max(per - 0.35, 0), a))
        scored.sort(reverse=True)
        picked: list[int] = []
        for _, a in scored:
            if all(abs(a - b) > win for b in picked):
                picked.append(a)
            if len(picked) == 6:
                break
        return [foley.Candidate(CARCASS[0], a / kit.SR, 0.26, 0, 0, 0, 0, 0, 0) for a in picked]

    def _next(self, kind: str, pool: list[foley.Candidate]) -> foley.Candidate:
        i = self.used.get(kind, 0)
        self.used[kind] = i + 1
        return pool[i % len(pool)]

    def crunch(self, size: Size, rng: np.random.Generator) -> np.ndarray:
        """Celery snapping, an apple bite under it and a short wet squish, pitched down
        a third and then by size."""
        base = 0.8 * size.ratio
        celery = _treat(self._next("crunch", self.crunches).audio(), base)
        apple = _treat(self._next("apple", self.apples).audio(), base * 0.9, 4500.0)
        squish = _treat(self._next("squish", self.squishes).audio(), base, 3500.0)
        out = np.zeros(max(len(celery), len(apple), len(squish)) + samples(0.02))
        place(out, celery, 0.0)
        place(out, apple, 0.004, 0.6)
        place(out, squish, 0.012, 0.4)
        return out

    def chew(self, size: Size, length: float) -> np.ndarray:
        x = _treat(self._next("chew", self.squishes).audio(), 0.85 * size.ratio, 3000.0)
        return kit.fade(x[: samples(length)], 0.0005, 0.02)

    def rip(self, size: Size, rng: np.random.Generator) -> np.ndarray:
        x = _treat(self._next("rip", self.rips).audio(pre=0.0), 0.85 * size.ratio, 4000.0)
        n = len(x)
        return x * attack_decay(n, 0.04, 0.1 * size.stretch)


# Clips --------------------------------------------------------------------------------


@dataclass
class Version:
    key: str
    crunch: Callable[[Size, np.random.Generator], np.ndarray]
    rip: Callable[[Size, np.random.Generator], np.ndarray]
    chew: Callable[[Size, float, np.random.Generator], np.ndarray]
    levels: dict[str, float] | None = None  # changes to FIGHT_LEVELS
    # When the rip, the crunch and the chunk's pop start, from the tear. The first bite
    # put the rip, crunch and pop on the tear and after it. The rebuilt ones tell it in
    # the order it happens: the flesh rips over the 0.2 s before the tear, the last of it
    # gives with a crack on the tear, and the chunk pops free.
    rip_at: float = -0.03
    crunch_at: float = 0.0
    pop_at: float = 0.16
    sink: bool = False  # a squelch as the teeth first go in


def seeded(seed: int, name: str) -> np.random.Generator:
    """Each layer draws from its own generator, so the layers both versions share come
    out the same in each and only the recorded ones differ."""
    return np.random.default_rng([seed, zlib.crc32(name.encode())])


# Each layer's own loudest 400 ms, in LUFS, before the clip as a whole is set to its
# target. The crunch leads the tear; the thrash is a bed under the hold.
FIGHT_LEVELS = {
    "snap": -18.0,
    "clamp": -26.0,
    "thrash": -25.0,
    "rip": -22.0,
    "crunch": -16.0,
    "whoomph": -21.0,
    "pop": -27.0,
    "whoosh": -27.0,
    "gulp": -21.0,
    "sink": -24.0,
}
SCHOOL_LEVELS = {"slurp": -31.0, "snap": -21.0, "crunch": -29.0, "gulp": -23.0}


class Mix:
    """A clip being built, which remembers each layer's level for the report."""

    def __init__(self, seconds: float, levels: dict[str, float]) -> None:
        self.out = np.zeros(samples(seconds))
        self.levels = levels
        self.layers: dict[str, list[float]] = {}
        self.crests: dict[str, list[float]] = {}
        self.events: list[tuple[str, float, float]] = []

    def add(self, name: str, x: np.ndarray, at: float, nudge_db: float = 0.0) -> None:
        level = self.levels[name] + nudge_db
        y = x * db(level - kit.momentary_max(x))
        crest = 20 * np.log10(np.max(np.abs(y))) - level
        # Shave only the tallest spikes (a real crunch's peaks sit up to 26 dB over its
        # loudness), so the clip's own limiter barely works and the attack stays sharp.
        y = limit(y, level + MAX_CREST_DB, release=0.008)
        self.layers.setdefault(name, []).append(kit.phone_loss(y))
        self.crests.setdefault(name, []).append(float(crest))
        self.events.append((name, at, len(y) / kit.SR))
        place(self.out, y, at)

    def timeline(self) -> list[dict[str, object]]:
        """When the moments a player sees happen, for the listening page's strip."""
        shown = {"snap": "snap", "thrash": "hold", "gulp": "gulp"}
        out = [{"name": shown[n], "at": round(at, 3), **({"end": round(at + length - 0.4, 3)} if n == "thrash" else {})}
               for n, at, length in self.events if n in shown]
        out += [{"name": "tear", "at": round(at, 3)} for n, at, _ in self.events if n == "crunch" and "thrash" in self.levels]
        return sorted(out, key=lambda e: float(e["at"]))  # type: ignore[arg-type]


def fight(size: Size, version: Version, seed: int) -> Mix:
    """Snap at 0.08 s, hold, 0.8 s of thrash, the tear at 0.95 s, the throw, and the
    gulp when the chunk is swallowed 0.5 s later."""
    s = size.stretch
    mix = Mix(1.8 + 0.4 * s, {**FIGHT_LEVELS, **(version.levels or {})})
    t0 = 0.95
    chew_rng = seeded(seed, "chew")
    mix.add("snap", jaw_snap(size, seeded(seed, "snap")), 0.08)
    mix.add("clamp", clamp(size, seeded(seed, "clamp")), 0.09)
    if version.sink:
        mix.add("sink", squelch(size, seeded(seed, "sink"), 0.12), 0.095)
    loop = thrash(size, t0 - 0.12, seeded(seed, "thrash"), lambda length: version.chew(size, length, chew_rng))
    mix.add("thrash", loop, 0.12)
    mix.add("rip", version.rip(size, seeded(seed, "rip")), t0 + version.rip_at)
    mix.add("crunch", version.crunch(size, seeded(seed, "crunch")), t0 + version.crunch_at)
    mix.add("whoomph", whoomph(size, seeded(seed, "whoomph")), t0)
    mix.add("pop", pop(size, seeded(seed, "pop")), t0 + version.pop_at)
    mix.add("whoosh", whoosh(size, seeded(seed, "whoosh")), t0 + 0.02)
    mix.add("gulp", gulp(size, seeded(seed, "gulp")), t0 + 0.5)
    return mix


def school(size: Size, version: Version, seed: int) -> Mix:
    """Five small fish eaten 0.38-0.45 s apart: each a slurp, a snap as it reaches the
    mouth, a tiny crunch of its bones and a gulp. Each fish is up to 1.5 semitones
    higher or lower and up to 1.5 dB louder or softer, so no two match."""
    mix = Mix(2.6, SCHOOL_LEVELS)
    timing = seeded(seed, "timing")
    at = 0.05
    for i in range(5):
        r = seeded(seed, f"fish{i}")
        shift = Size(size.label, size.length * 2.0 ** (r.uniform(-1.5, 1.5) / 3.7))
        nudge = r.uniform(-1.5, 1.5)
        mix.add("slurp", slurp(shift, r), at, nudge)
        mix.add("snap", jaw_snap(shift, r), at + 0.11, nudge)
        mix.add("crunch", version.crunch(shift, seeded(seed, f"crunch{i}")), at + 0.115, nudge)
        mix.add("gulp", gulp(shift, r), at + 0.3, nudge)
        at += timing.uniform(0.38, 0.45)
    return mix


def finish(x: np.ndarray, target: float) -> tuple[np.ndarray, float]:
    """Set the clip's loudest 400 ms to its target, then keep its peaks under the
    ceiling with a fast limiter. Returns the clip and the most the limiter took off, in
    dB: more than about 3 dB flattens the snap's attack."""
    # Limiting lowers the loudness a little, so set the level again and re-limit until
    # it lands: both versions must come out equally loud to be compared fairly.
    gain = target - kit.momentary_max(x)
    for _ in range(6):
        scaled = x * db(gain)
        limited = limit(scaled, CEILING_DBTP - 1.0)  # sharp cracks overshoot between samples
        miss = target - kit.momentary_max(limited)
        if abs(miss) < 0.15:
            break
        gain += miss
    loud = np.abs(scaled) > 1e-4
    cut = float(np.max(20 * np.log10(np.abs(scaled[loud]) / np.maximum(np.abs(limited[loud]), 1e-12))))
    return kit.fade(limited, 0.0, 0.05), cut


def limit(x: np.ndarray, ceiling_db: float, release: float = 0.02) -> np.ndarray:
    from scipy.ndimage import maximum_filter1d

    ceiling = db(ceiling_db)
    ahead = samples(0.0015)
    peak = maximum_filter1d(np.abs(x), size=2 * ahead + 1)
    want = np.minimum(1.0, ceiling / (peak + 1e-12)).tolist()
    coef = math.exp(-1.0 / (release * kit.SR))
    gains = [0.0] * len(want)
    g = 1.0
    for i, w in enumerate(want):
        g = min(w, coef * g + (1.0 - coef) * w)
        gains[i] = g
    return x * np.asarray(gains)


def measure(x: np.ndarray) -> dict[str, float]:
    return {
        "lufs": round(kit.momentary_max(x), 1),
        "truePeak": round(kit.true_peak_db(x), 1),
        "phoneLoss": round(kit.phone_loss(x), 1),
        "bright": round(kit.band_share(x, 2000.0, 5000.0), 3),
        "attackMs": round(kit.attack_ms(x), 1),
        "centroid": round(kit.centroid(x)),
        "seconds": round(len(x) / kit.SR, 2),
    }


def music_excerpt(state: str, seconds: float = 32.0) -> Path:
    """A slice of Open Water's mix in one state, to play under the bites."""
    audio, rate = sf.read(MUSIC / f"state_{state}.wav", always_2d=True)
    part = audio[: int(seconds * rate)]
    n = int(0.5 * rate)
    part[-n:] *= np.linspace(1.0, 0.0, n)[:, None]
    path = OUT / f"music_{state}.mp3"
    sf.write(path, part.astype(np.float32), rate, format="MP3", bitrate_mode="CONSTANT", compression_level=0.5)
    return path


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    # The developer preferred the scripted bite to the foley one (B, `Foley` above), but
    # found its tear didn't sound like a bite, a crunch or flesh; its school was fine.
    # So the school stays as it was, and the fights try the rebuilt layers two ways.
    before = Version("before", crunch, rip, lambda size, length, rng: wet(size, length, rng))
    flesh_chew = lambda size, length, rng: squelch(size, rng, length)  # noqa: E731
    order = {"rip_at": -0.2, "crunch_at": -0.01, "pop_at": 0.03, "sink": True}
    crunchy = Version("crunchy", crunchy_bite, tear_flesh, flesh_chew, {"rip": -20.0}, **order)
    meaty = Version(
        "meaty",
        meaty_bite,
        lambda size, rng: tear_flesh(size, rng, wet_db=-6.0),
        flesh_chew,
        {"rip": -19.0, "crunch": -15.5, "sink": -22.0},
        **order,
    )
    clips = (
        ("fight-starter", "A starter tears a chunk from a barracuda", lambda v, r: fight(STARTER, v, r), FIGHT_LUFS, ("before", "crunchy", "meaty")),
        ("fight-big", "A great white tears a chunk from a sunfish", lambda v, r: fight(BIG, v, r), FIGHT_LUFS + 1.0, ("before", "crunchy", "meaty")),
        ("school", "A starter eats a school of five", lambda v, r: school(STARTER, v, r), SCHOOL_LUFS, ("before",)),
    )
    index: dict[str, object] = {"versions": [], "clips": [], "music": {}, "musicGainDb": MUSIC_GAIN_DB}
    for key, title, _, target, which in clips:
        index["clips"].append({"id": key, "title": title, "targetLufs": target, "versions": list(which)})
    for version, label in ((before, "Before"), (crunchy, "Crunchy"), (meaty, "Meaty")):
        entry: dict[str, object] = {"id": version.key, "label": label, "clips": {}}
        for key, title, build, target, which in clips:
            if version.key not in which:
                continue
            mix = build(version, 20261107 + zlib.crc32(key.encode()) % 1000)
            audio, cut = finish(mix.out, target)
            sf.write(OUT / f"{version.key}_{key}.wav", audio.astype(np.float32), kit.SR, subtype="PCM_16")
            sf.write(OUT / f"{version.key}_{key}.mp3", audio.astype(np.float32), kit.SR, format="MP3", bitrate_mode="CONSTANT", compression_level=0.3)
            m = {**measure(audio), "limiterDb": round(cut, 1)}
            entry["clips"][key] = {"file": f"{version.key}_{key}.mp3", **m}
            clip = next(c for c in index["clips"] if c["id"] == key)  # type: ignore[union-attr]
            clip.setdefault("events", mix.timeline())
            clip.setdefault("seconds", m["seconds"])
            print(f"{version.key:9} {key:14} " + " ".join(f"{k} {v}" for k, v in m.items()))
            print("          phone loss by layer: " + ", ".join(f"{k} {max(v):.1f}" for k, v in mix.layers.items()))
            print("          peak over loudness:  " + ", ".join(f"{k} {max(v):.1f}" for k, v in mix.crests.items()))
        index["versions"].append(entry)
    # Single bites, each made a different way (single_bites.py), which the page plays first
    import single_bites

    index["singles"] = single_bites.render(OUT)
    for state in ("swim", "charge"):
        index["music"][state] = music_excerpt(state).name
    (OUT / "bites.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    # A copy of the listening page beside its audio, for the bite-test server in .claude/launch.json.
    page = (HERE / "bite_test.html").read_text(encoding="utf-8")
    head = (
        '<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
        "<style>body{margin:0}[hidden]{display:none!important}</style></head><body>"
    )
    (OUT / "index.html").write_text(head + page + "</body></html>", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
