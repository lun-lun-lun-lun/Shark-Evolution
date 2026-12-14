"""Trace a recording's shape and play it back from noise.

Two rounds of bites built from first principles didn't sound like bites to the
developer, though their spectrograms matched real ones in outline. This keeps the
detail instead. It splits a recording into third-octave bands from 90 Hz to 18 kHz and
follows each band's level every fraction of a millisecond (`analyse`). Then it plays
that shape back on fresh noise (`render`). What comes out is made by code: no sample of
the recording is in it, its background hiss is subtracted, and every render is a new
take, since the noise is new each time. It keeps where in time and frequency each crack,
squish and fibre snap of the recording falls, and how loud each is.

A traced sound can be moved like a scripted one: `ratio` shifts every band (the size
rule's pitch), `stretch` slows its shape, and `tilt` tips its brightness, in dB per
octave from 1 kHz.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy import signal

import foley
import sfxkit as kit

LOW, HIGH, PER_OCTAVE = 90.0, 18000.0, 3


def _bands() -> list[tuple[float, float]]:
    count = int(np.floor(np.log2(HIGH / LOW) * PER_OCTAVE))
    centres = LOW * 2.0 ** ((np.arange(count) + 0.5) / PER_OCTAVE)
    half = 2.0 ** (0.5 / PER_OCTAVE)
    return [(float(c / half), float(c * half)) for c in centres]


BANDS = _bands()


@lru_cache(maxsize=None)
def _sos(lo: float, hi: float) -> np.ndarray:
    return signal.butter(3, (lo, min(hi, kit.SR * 0.45)), btype="bandpass", fs=kit.SR, output="sos")


@lru_cache(maxsize=None)
def _delay(lo: float, hi: float) -> int:
    """How many samples a band's filter delays a click: where its response peaks."""
    impulse = np.zeros(kit.samples(0.2))
    impulse[0] = 1.0
    return int(np.argmax(np.abs(signal.hilbert(signal.sosfilt(_sos(lo, hi), impulse)))))


def _envelope(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """A band's level, from the magnitude of its analytic signal, smoothed over about one
    cycle of its bandwidth (0.3 ms at the top, 25 ms at the bottom).

    Filtering forwards and back keeps a band in time but spreads a crack's low bands
    out before it, up to 12 ms, which softens the attack. Filtering forwards only
    starts on time but lags. So each band takes the lower of the two, with the forward
    one moved half its delay earlier: nothing comes before the crack, and the low end
    comes in a few milliseconds after it, as a body ringing after a hit does."""
    width = max(3, int(kit.SR / (hi - lo) * 0.5))
    box = np.ones(width) / width
    both = np.convolve(np.abs(signal.hilbert(signal.sosfiltfilt(_sos(lo, hi), x))), box, mode="same")
    ahead = np.abs(signal.hilbert(signal.sosfilt(_sos(lo, hi), x)))
    ahead = np.convolve(ahead, box)[: len(x)]  # trailing smoothing, so it can't lead
    shift = _delay(lo, hi) // 2
    ahead = np.concatenate([ahead[shift:], np.zeros(shift)])
    return np.minimum(both, ahead)


@dataclass(frozen=True)
class Shape:
    """Each band's level over time, its background removed, and the cracks in it."""

    env: np.ndarray  # (bands, samples)
    # Each sharp onset's time in seconds and how tall its first millisecond is above
    # 1.5 kHz. Band levels can't rise faster than their filters ring up (2-5 ms in the
    # 1-3 kHz bands that cracks live in), so `render` restores each crack's edge with a
    # tick of its own height.
    ticks: tuple[tuple[float, float], ...] = ()

    @property
    def seconds(self) -> float:
        return self.env.shape[1] / kit.SR


@lru_cache(maxsize=None)
def _floors(sound_id: int) -> np.ndarray:
    """Each band's background in a whole recording: the level it sits at a fifth of the
    time, which in a foley take is the room between hits. The first 30 s is enough."""
    x = foley.load(sound_id)[: kit.samples(30.0)]
    return np.array([np.percentile(_envelope(x, lo, hi), 20) for lo, hi in BANDS])


def analyse(sound_id: int, start: float, length: float, floor_over: float = 2.0) -> Shape:
    """The shape of `length` seconds of a recording from `start`. Each band's level
    loses `floor_over` times its background, so the room's hiss and hum stay behind."""
    x = foley.load(sound_id)
    pad = kit.samples(0.05)
    a, b = kit.samples(start), kit.samples(start + length)
    seg = x[max(0, a - pad) : min(len(x), b + pad)]
    cut = a - max(0, a - pad)
    floors = _floors(sound_id)
    env = np.empty((len(BANDS), b - a))
    for k, (lo, hi) in enumerate(BANDS):
        e = _envelope(seg, lo, hi)[cut : cut + (b - a)]
        env[k, : len(e)] = np.maximum(e - floor_over * floors[k], 0.0)
        env[k, len(e) :] = 0.0
    bright = kit.butter(x[a:b], "highpass", 1500.0, 2)
    ticks = []
    for t in foley.onsets(x[a:b], min_gap=0.012):
        i = kit.samples(t)
        head = np.abs(bright[max(0, i - kit.samples(0.001)) : i + kit.samples(0.0015)])
        if len(head):
            ticks.append((t, float(head.max())))
    return Shape(env, tuple(ticks))


def render(shape: Shape, rng: np.random.Generator, ratio: float = 1.0, stretch: float = 1.0, tilt: float = 0.0) -> np.ndarray:
    """Play a shape back on new noise, each band moved by `ratio` and slowed by
    `stretch`, brighter or darker by `tilt` dB an octave from 1 kHz."""
    n_in = shape.env.shape[1]
    n = max(1, int(round(n_in * stretch)))
    where = np.linspace(0, n_in - 1, n)
    out = np.zeros(n)
    for k, (lo, hi) in enumerate(BANDS):
        lo2, hi2 = lo * ratio, hi * ratio
        if hi2 >= kit.SR * 0.45 or lo2 < 20.0:
            continue
        level = np.interp(where, np.arange(n_in), shape.env[k])
        if not level.any():
            continue
        carrier = signal.sosfilt(_sos(lo2, hi2), kit.noise(n + 2048, rng))[2048:]
        carrier /= np.sqrt(np.mean(carrier**2)) + 1e-12
        gain = kit.db(tilt * np.log2(np.sqrt(lo2 * hi2) / 1000.0))
        # a band's analytic level is sqrt(2) times its RMS
        out += carrier * level * gain / np.sqrt(2.0)
    for t, height in shape.ticks:
        m = kit.samples(0.0008)
        edge = kit.butter(kit.noise(m, rng) * kit.decay(m, 0.0003), "highpass", 1500.0 * ratio, 2)
        kit.place(out, kit.normalise_peak(edge), max(0.0, t * stretch - 0.0003), height * 0.9)
    return out


def distance(a: np.ndarray, b: np.ndarray) -> float:
    """How far apart two sounds are, as the mean difference in dB between their
    third-octave levels over 5 ms frames, counting only what's within 50 dB of the
    loudest. A render against its own recording comes out near 2-3 dB; unrelated
    sounds 10 or more."""
    n = min(len(a), len(b))
    hop = kit.samples(0.005)

    def grid(x: np.ndarray) -> np.ndarray:
        x = kit.normalise_peak(x[:n])
        rows = []
        for lo, hi in BANDS:
            y = signal.sosfiltfilt(_sos(lo, hi), x) ** 2
            frames = y[: (n // hop) * hop].reshape(-1, hop).mean(axis=1)
            rows.append(10 * np.log10(frames + 1e-12))
        return np.array(rows)

    ga, gb = grid(a), grid(b)
    top = max(ga.max(), gb.max())
    mask = (ga > top - 50) | (gb > top - 50)
    return float(np.mean(np.abs(np.maximum(ga, top - 50) - np.maximum(gb, top - 50))[mask]))
