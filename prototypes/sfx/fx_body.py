"""The shark's own body: swimming, turning, boosting, breaking the surface and flopping
on land, after the sound effects report's "Swimming, boosting and breaking the surface".

Almost all liquid sound is bubbles, and a big body traps big air pockets, which ring
low, so every layer of a splash here is sized to one mid-size shark (16.7 studs): its
big bloop near 400 Hz, its bubble cloud at 0.5-2.8 kHz, its drips and droplets small.
The game pitches the sized ones by the shark's length. Water rushes stay dark and soft,
after Aquaman's "near-zero white noise", and loops are circular so nothing stands out
on repeat.

There's no splash or sand recording on disk, so splashes are bubble populations and
noise shaped after real splash spectra (an impact click, a crown or wash, the cavity's
bloop, a cloud of bubbles, drips falling back), and sand is a traced grain texture.
Where a layer is real wet material, it's traced (trace.py) from the wet sponge
(Freesound 575332): its slaps into the bowl for slaps on land, its long squeeze for the
wash of a belly flop. Sand's grit is traced from the frozen celery textures (757120).

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bite_test as bt  # noqa: E402
import fxspec  # noqa: E402
import sfxkit as kit  # noqa: E402
import trace  # noqa: E402
from sfxkit import SR, db, samples, times  # noqa: E402

MID = bt.Size("mid", 7.9 * 2.0 ** (4.0 / 3.7))  # where the size rule shifts nothing

# Where in each recording, in seconds: (Freesound id, start, length)
WET = (  # the sponge slapped into its bowl, each from 1 ms before its onset
    (575332, 10.527, 0.12),
    (575332, 12.674, 0.14),
    (575332, 16.787, 0.12),
    (575332, 23.991, 0.12),
    (575332, 22.773, 0.10),
)
SQUISH = (575332, 12.668, 0.14)  # the wettest squeeze (single_bites.SQUISH)
SQUEEZE = (575332, 1.40, 0.80)  # a long squeeze: water forced out, sloshing at first
GRIT = (757120, 0.90, 0.25)  # frozen celery: the most even crackle in it, no big cracks

CF = 0.25  # a loop's crossfade, seconds

# Frequent sounds' takes differ by these: semitones, dB and how long they take.
PITCH = (0.0, -1.1, 1.2, -0.4, 0.7, -1.4)
LEVEL = (0.0, -1.0, 0.6, -1.4, 1.2, -0.5)
TIME = (1.0, 1.08, 0.93, 1.13, 0.96, 1.04)


# Pieces ---------------------------------------------------------------------------------


@lru_cache(maxsize=None)
def shape(segment: tuple[int, float, float]) -> trace.Shape:
    return trace.analyse(*segment)


def gains(level_db: np.ndarray) -> np.ndarray:
    """dB to gain, for a level that moves."""
    return 10.0 ** (np.asarray(level_db) / 20.0)


def loud(x: np.ndarray) -> float:
    """The loudest 50 ms, with short sounds padded so they're judged over 50 ms too."""
    return kit.burst_max(np.concatenate([x, np.zeros(samples(0.06))]))


class Mix:
    """A sound being built from layers, each set to its own loudest 50 ms in dB."""

    def __init__(self, seconds: float) -> None:
        self.out = np.zeros(samples(seconds))

    def add(self, x: np.ndarray, at: float, level_db: float) -> None:
        # every layer tapers away over its last fifth, so one cut short never stops dead
        if np.max(np.abs(x)) > 0:
            k = max(2, len(x) // 5)
            y = x.copy()
            y[-k:] *= np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, k)) ** 2
            kit.place(self.out, y * db(level_db - loud(x)), at)


def shaped(n: int, rng: np.random.Generator, lo: float, hi: float, tilt: float = 0.0, ref: float = 500.0, slope: int = 2) -> np.ndarray:
    """Noise in a band from lo to hi with Butterworth-like slopes of `slope` orders,
    tipped by `tilt` dB an octave from `ref`. Shaped in one FFT, so it's fast at any
    length. RMS 1."""
    m = int(2 ** np.ceil(np.log2(n + 2048)))
    spectrum = np.fft.rfft(rng.standard_normal(m))
    f = np.maximum(np.fft.rfftfreq(m, 1.0 / SR), 1.0)
    gain = (1.0 + (lo / f) ** (2 * slope)) ** -0.5 * (1.0 + (f / hi) ** (2 * slope)) ** -0.5 * (f / ref) ** (tilt / 6.0206)
    y = np.fft.irfft(spectrum * gain, m)[1024 : 1024 + n]
    return y / (np.sqrt(np.mean(y**2)) + 1e-12)


def glide(n: int, *points: tuple[float, float]) -> np.ndarray:
    """A frequency path through (fraction of the way, Hz) points, moving in log steps."""
    u = np.linspace(0.0, 1.0, n)
    at, hz = zip(*points)
    return np.exp(np.interp(u, at, np.log(hz)))


def hump(n: int, peak: float, fall: float = 1.0, start: float = 0.0) -> np.ndarray:
    """A soft rise from `start` to 1 at `peak` (a fraction of the way) and a soft fall
    to nothing, both raised cosines; `fall` above 1 makes the tail lighter."""
    u = np.linspace(0.0, 1.0, n)
    up = start + (1.0 - start) * np.sin(0.5 * np.pi * np.clip(u / peak, 0.0, 1.0)) ** 2
    down = np.sin(0.5 * np.pi * np.clip((1.0 - u) / (1.0 - peak), 0.0, 1.0)) ** 2
    return np.where(u < peak, up, down**fall)


def soft_flicker(n: int, rate: float, tau: tuple[float, float], rng: np.random.Generator, rise: float = 0.002, sigma: float = 0.7) -> np.ndarray:
    """bite_test's flicker with each event swelling in over `rise` s instead of
    jumping, so water that laps and runs doesn't click. Peak 1."""
    x = bt.flicker(n, rate, tau, rng, sigma)
    k = samples(rise)
    w = np.sin(np.linspace(0.0, np.pi, k)) ** 2
    y = np.convolve(x, w / w.sum())[:n]
    return y / (np.max(y) + 1e-12)


def swish(rng: np.random.Generator, length: float, path: tuple[tuple[float, float], ...], q: float, peak: float, body: float = 0.35) -> np.ndarray:
    """Water pushed aside: noise through a band whose centre follows `path` as the
    level swells and fades, over a little low displacement under it. It starts at
    -22 dB, not silence, so it's heard on the animation's frame."""
    n = samples(length)
    x = kit.svf(kit.noise(n, rng), glide(n, *path), q)
    # a state-variable band's skirts are wide (6 dB an octave); keep it a band
    top = max(hz for _, hz in path)
    bottom = min(hz for _, hz in path)
    x = kit.butter(kit.butter(x, "lowpass", 2.2 * top, 2), "highpass", 0.6 * bottom, 2)
    x /= np.sqrt(np.mean(x**2)) + 1e-12
    low = path[0][1] * 0.65
    x += body * shaped(n, rng, low, low * 2.6)
    return kit.fade(x * hump(n, peak, 1.3, 0.08), 0.002, 0.005)


def bub(f: float, rng: np.random.Generator, rise: float = 0.1, amp: float = 1.0, damping: float = 1.0) -> np.ndarray:
    """sfxkit's bubble, swelling in over a millisecond so its start doesn't click."""
    x = kit.bubble(f, rng, rise=rise, amp=amp, damping=damping)
    k = min(len(x), samples(0.001))
    x[:k] *= np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, k)) ** 2
    return x


def bubbles(
    rng: np.random.Generator,
    length: float,
    count: int,
    lo: float,
    hi: float,
    start: float = 0.0,
    bias: float = 1.5,
    tilt: float = 0.35,
    decay: float | None = None,
    rise: float = 0.1,
    damping: float = 1.0,
) -> np.ndarray:
    """A cloud of `count` bubbles over `length` s from `start`, crowded at first
    (`bias` above 1). Their Minnaert pitches spread evenly in log from lo to hi, the
    big low ones louder by (lo/f)**tilt, and later ones fainter over `decay` s."""
    out = np.zeros(samples(start + length + 0.65))
    for _ in range(count):
        at = length * rng.random() ** bias
        f = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
        amp = (lo / f) ** tilt * float(rng.lognormal(0.0, 0.5))
        if decay:
            amp *= float(np.exp(-at / decay))
        kit.place(out, bub(f, rng, rise=rise, amp=amp, damping=damping), start + at)
    return out


def plink(rng: np.random.Generator, f: float, tau: float, chirp: float) -> np.ndarray:
    """A droplet into water: a tiny tick and a bubble chirping up as it rings 2-5 ms."""
    n = samples(min(7.0 * tau, 0.04))
    t = times(n)
    hz = f * (1.0 + chirp * (1.0 - np.exp(-t / (1.5 * tau))))
    x = np.sin(2.0 * np.pi * np.cumsum(hz) / SR) * np.exp(-t / tau)
    tick = kit.butter(kit.noise(samples(0.0005), rng) * kit.decay(samples(0.0005), 0.00012), "highpass", 1200.0, 2)
    kit.place(x, tick, 0.0, 0.25)
    return kit.fade(x, 0.0004, 0.001)


def drips(
    rng: np.random.Generator,
    length: float,
    count: int,
    lo: float,
    hi: float,
    start: float = 0.0,
    bias: float = 1.7,
    climb: float = 0.5,
) -> np.ndarray:
    """`count` drops falling back in over `length` s, sparser and smaller (higher)
    towards the end, the high ones softer so they never get shrill."""
    out = np.zeros(samples(start + length + 0.05))
    for _ in range(count):
        u = rng.random() ** bias
        f = float(np.exp(rng.uniform(np.log(lo), np.log(hi)))) * (1.0 + climb * u)
        tau = rng.uniform(0.002, 0.0045) * (3000.0 / f) ** 0.3
        amp = float(rng.lognormal(0.0, 0.45)) * (lo / f) ** 0.5 * (1.0 - 0.6 * u)
        kit.place(out, plink(rng, f, tau, rng.uniform(0.2, 0.5)) * amp, start + u * length)
    return out


def trickle(rng: np.random.Generator, length: float, lo: float = 600.0, hi: float = 3500.0, rate: float = 180.0) -> np.ndarray:
    """Water running off in streams and drops: a dark wash that flickers as each lands,
    fading over `length`."""
    n = samples(length)
    flick = 0.2 + soft_flicker(n, rate, (0.002, 0.006), rng, 0.0015)
    fall = np.exp(-times(n) / (length / 3.0)) * hump(n, 0.03)
    return shaped(n, rng, lo, hi, tilt=-4.0, ref=1000.0) * flick * fall


def harmonic_thump(n: int, path: np.ndarray, amps: tuple[float, ...], tau: float, attack: float, rng: np.random.Generator) -> np.ndarray:
    """A low thump: a falling sine with harmonics, each decaying a little faster than
    the one below, so a phone, which can't play the fundamental, still hears it."""
    phase = 2.0 * np.pi * np.cumsum(path) / SR + rng.uniform(0, 2 * np.pi)
    t = times(n)
    x = np.zeros(n)
    for k, a in enumerate(amps, start=1):
        x += a * np.sin(k * phase) * np.exp(-t / (tau / k**0.25))
    rise = 0.5 - 0.5 * np.cos(np.pi * np.clip(t / attack, 0.0, 1.0))
    return kit.fade(x * rise, 0.0, 0.01)


def smack(rng: np.random.Generator, lo: float = 500.0, hi: float = 3000.0, tau: float = 0.003, length: float = 0.012) -> np.ndarray:
    """A short noise burst: water or a wet body struck flat."""
    n = samples(length)
    return kit.butter(kit.noise(n, rng), "bandpass", (lo, hi), 2) * kit.attack_decay(n, 0.0003, tau)


# Loops ------------------------------------------------------------------------------------


def wobble(t: np.ndarray, period: float, rate: float, rng: np.random.Generator) -> np.ndarray:
    """Smooth random motion, standard deviation 1, no faster than `rate` Hz, that
    repeats every `period` seconds, so a loop's crossfade joins it to itself."""
    k = np.arange(1, max(1, int(rate * period)) + 1)
    amp = rng.standard_normal(len(k)) / np.sqrt(k.astype(float)) ** 0.5
    phase = rng.uniform(0, 2 * np.pi, len(k))
    y = np.zeros(len(t))
    for a, kk, p in zip(amp, k, phase):
        y += a * np.cos(2 * np.pi * kk * t / period + p)
    one = t < period
    return (y - y[one].mean()) / (y[one].std() + 1e-12)


def place_round(buffer: np.ndarray, sound: np.ndarray, at: float, period: float, gain: float = 1.0) -> None:
    """Place a sound at `at` and one period either side, so events repeat with the loop."""
    for shift in (-period, 0.0, period):
        i = int(round((at + shift) * SR))
        a, b = max(0, i), min(len(buffer), i + len(sound))
        if a < b:
            buffer[a:b] += gain * sound[a - i : b - i]


def seam(y: np.ndarray) -> np.ndarray:
    """A loop turned to start where the level around its start is steady and typical.
    It's circular, so any start joins as well as any other."""
    k = samples(0.005)
    power = np.convolve(y**2, np.ones(k) / k, mode="same")
    typical = np.median(power)
    best, best_score = 0, np.inf
    for i in range(2 * k, len(y) - 2 * k, k // 2):
        a = np.mean(y[i - k : i] ** 2)
        b = np.mean(y[i : i + k] ** 2)
        score = abs(10 * np.log10((a + 1e-12) / (b + 1e-12))) + 0.5 * abs(10 * np.log10((a + b) / 2 / typical + 1e-12)) + 20 * abs(y[i])
        if score < best_score:
            best, best_score = i, score
    return np.roll(y, -best)


def bands_bed(n: int, period: float, bands: tuple[tuple[float, float, float], ...], rate: float, depth: float, rng: np.random.Generator, tilt: float = 0.0) -> np.ndarray:
    """A steady bed of overlapping noise bands (lo, hi, dB), each drifting by its own
    smooth `depth` dB at up to `rate` Hz: turbulence."""
    t = times(n)
    out = np.zeros(n)
    for lo, hi, gain in bands:
        out += db(gain) * shaped(n, rng, lo, hi, tilt=tilt) * gains(depth * wobble(t, period, rate, rng))
    return out


def looped(period: float, build) -> np.ndarray:
    """Render `period` plus a crossfade, join it into a loop and turn it to a steady start."""
    n = samples(period + CF)
    return seam(fxspec.loopify(build(n, period), CF))


def rush_slow(rng: np.random.Generator, take: int) -> np.ndarray:
    # Low-passed near 400 Hz. Its bottom stops at about 200 Hz, since a phone loses
    # what's under 300 and the rush would vanish on one.
    bands = ((200.0, 290.0, -2.0), (270.0, 390.0, 0.0), (360.0, 500.0, -1.0), (470.0, 700.0, -7.0), (680.0, 1000.0, -15.0))
    return looped(4.0, lambda n, p: bands_bed(n, p, bands, 2.0, 2.0, rng))


def rush_fast(rng: np.random.Generator, take: int) -> np.ndarray:
    # The slow rush's bands and more above it, up to about 2.5 kHz, falling away so it
    # never hisses; it churns faster, with a few low gurgles in it.
    bands = (
        (200.0, 290.0, -4.0),
        (270.0, 420.0, -1.0),
        (400.0, 650.0, 0.0),
        (620.0, 1000.0, -2.0),
        (950.0, 1600.0, -5.0),
        (1500.0, 2500.0, -9.0),
    )

    def build(n: int, period: float) -> np.ndarray:
        bed = bands_bed(n, period, bands, 4.0, 2.5, rng)
        gurgle = np.zeros(n)
        for _ in range(int(14 * period)):
            f = float(np.exp(rng.uniform(np.log(320.0), np.log(900.0))))
            place_round(gurgle, bub(f, rng, amp=float(rng.lognormal(0, 0.4))), rng.uniform(0, period), period)
        return bed / np.sqrt(np.mean(bed**2)) + 0.5 * gurgle / (np.sqrt(np.mean(gurgle**2)) + 1e-12) * db(-12)

    return looped(4.0, build)


def air(rng: np.random.Generator, take: int) -> np.ndarray:
    # Wind past the body: broad overlapping bands, so nothing rings into a whistle,
    # gusting slowly, and swelling softly twice a second as the body spins through it.
    bands = ((180.0, 320.0, -5.0), (300.0, 550.0, -1.0), (500.0, 900.0, 0.0), (850.0, 1500.0, -3.0), (1400.0, 2600.0, -10.0))

    def build(n: int, period: float) -> np.ndarray:
        t = times(n)
        out = np.zeros(n)
        for k, (lo, hi, gain) in enumerate(bands):
            spin = 2.5 * np.sin(2 * np.pi * 2.0 * t - 0.5 * k)  # higher bands peak a little later
            gust = 3.0 * wobble(t, period, 0.8, rng)
            out += db(gain) * shaped(n, rng, lo, hi) * gains(spin + gust)
        return out

    return looped(4.0, build)


def wake(rng: np.random.Generator, take: int) -> np.ndarray:
    # Eight soft laps in four seconds, each a sloshing swell with a gurgle at its top,
    # over a low wash. They repeat with the loop, so none stands out.
    def build(n: int, period: float) -> np.ndarray:
        t = times(n)
        bed = shaped(n, rng, 300.0, 1800.0, tilt=-3.0) * (0.55 + 0.45 * soft_flicker(n, 45.0, (0.006, 0.014), rng, 0.004))
        bed *= gains(1.5 * wobble(t, period, 1.2, rng))
        laps = np.zeros(n)
        count = 8
        for k in range(count):
            at = (k + rng.uniform(-0.08, 0.08)) * period / count
            m = samples(rng.uniform(0.5, 0.6))
            lap = shaped(m, rng, 250.0, 1500.0, tilt=-3.0) * (0.35 + soft_flicker(m, 70.0, (0.004, 0.012), rng, 0.004))
            lap *= hump(m, rng.uniform(0.2, 0.28), 1.3) * db(rng.uniform(-1.5, 1.5))
            for _ in range(int(rng.integers(1, 3))):
                g = bub(float(rng.uniform(350.0, 900.0)), rng, amp=0.5)
                kit.place(lap, g, rng.uniform(0.06, 0.16))
            place_round(laps, lap, at, period)
        return laps / np.sqrt(np.mean(laps**2)) + db(-3.5) * bed

    return looped(4.0, build)


def fizz(rng: np.random.Generator, take: int) -> np.ndarray:
    # A trail of small bubbles at 140 a second, mostly 0.65-2.4 kHz, over a faint fizz.
    def build(n: int, period: float) -> np.ndarray:
        out = np.zeros(n)
        for _ in range(int(140 * period)):
            f = float(np.exp(rng.uniform(np.log(650.0), np.log(2400.0))))
            amp = (650.0 / f) ** 0.3 * float(rng.lognormal(0.0, 0.5))
            place_round(out, bub(f, rng, amp=amp), rng.uniform(0, period), period)
        bed = shaped(n, rng, 800.0, 2400.0, tilt=-2.0) * (0.3 + soft_flicker(n, 300.0, (0.001, 0.003), rng, 0.0008))
        return out / np.sqrt(np.mean(out**2)) + db(-14) * bed

    return looped(3.0, build)


# Swimming and turning ---------------------------------------------------------------------


def stride(rng: np.random.Generator, take: int) -> np.ndarray:
    r = kit.semis(PITCH[take] + rng.uniform(-0.2, 0.2))
    length = 0.12 * TIME[take]
    x = swish(rng, length, ((0.0, 250.0 * r), (0.45, 640.0 * r), (1.0, 330.0 * r)), 1.1, rng.uniform(0.38, 0.48))
    return x * db(LEVEL[take])


def turn(rng: np.random.Generator, take: int) -> np.ndarray:
    # The pectorals flaring: two swishes, one just after the other, falling as they slow.
    r = kit.semis((0.0, -0.8, 0.9)[take])
    st = (1.0, 1.1, 0.92)[take]
    mix = Mix(0.32 * st)
    mix.add(swish(rng, 0.2 * st, ((0.0, 340.0 * r), (0.38, 820.0 * r), (1.0, 380.0 * r)), 1.0, 0.38), 0.0, 0.0)
    mix.add(swish(rng, 0.17 * st, ((0.0, 380.0 * r), (0.4, 900.0 * r), (1.0, 420.0 * r)), 1.2, 0.4), 0.05 * st, -4.0)
    return mix.out


def uturn(rng: np.random.Generator, take: int) -> np.ndarray:
    st = (1.0, 1.12)[take]
    mix = Mix(1.3)
    whoosh = swish(rng, 0.62 * st, ((0.0, 220.0), (0.5, 850.0), (1.0, 280.0)), 0.8, 0.5, body=0.5)
    mix.add(whoosh, 0.0, 0.0)
    mix.add(bubbles(rng, 0.6, 24, 450.0, 1600.0, bias=1.3, decay=0.35), 0.25 * st, -9.0)
    return mix.out


# Boosting ---------------------------------------------------------------------------------


def boost(rng: np.random.Generator, take: int) -> np.ndarray:
    # The tail's kick (a soft low thump), then water pushed aside faster and faster
    # (150 -> 800 Hz over the rise), then a trail of bubbles shed behind.
    rise = (0.13, 0.19, 0.24)[take]
    length = rise + 0.5
    n = samples(length)
    t = times(n)
    centre = glide(n, (0.0, 150.0), (rise / length, 800.0), (1.0, 400.0))
    env = np.where(t < rise, 0.1 + 0.9 * (t / rise) ** 1.4, np.exp(-(t - rise) / 0.1))
    whoosh = kit.svf(kit.noise(n, rng), centre, 0.9)
    whoosh = whoosh / np.sqrt(np.mean(whoosh**2)) + 0.4 * shaped(n, rng, 150.0, 500.0)
    whoosh = kit.fade(whoosh * env, 0.002, 0.03)
    mix = Mix(length + 0.9)
    mix.add(whoosh, 0.0, 0.0)
    mix.add(bt.whoomph(MID, rng), 0.0, -7.0)
    mix.add(bubbles(rng, 0.6, 34, 500.0, 2200.0, bias=1.4, decay=0.3), rise * 0.8, -10.0)
    return mix.out


def boost_out(rng: np.random.Generator, take: int) -> np.ndarray:
    # The rush dropping more than an octave in 200 ms as it fades, and a few small
    # bubbles fizzing out.
    length = (0.36, 0.4)[take]
    n = samples(length)
    t = times(n)
    src = shaped(n, rng, 180.0, 4000.0, tilt=-3.0, ref=600.0)
    x = kit.svf(src, glide(n, (0.0, 1500.0), (0.2 / length, 600.0), (1.0, 420.0)), 0.8, "low")
    env = np.where(t < 0.015, 1.0, np.cos(0.5 * np.pi * np.clip((t - 0.015) / (length - 0.015), 0, 1)) ** 1.5)
    mix = Mix(length + 0.2)
    mix.add(kit.fade(x * env, 0.002, 0.01), 0.0, 0.0)
    mix.add(bubbles(rng, 0.22, 10, 1200.0, 2800.0, bias=1.6, decay=0.1), 0.01, -14.0)
    return mix.out


def roll(rng: np.random.Generator, take: int) -> np.ndarray:
    # A corkscrew: swishes 0.2 s apart, and bubbles shed in a spiral, their pitch and
    # level swinging round as the trail turns.
    count = (3, 2)[take]
    paths = (
        ((0.0, 260.0), (0.4, 700.0), (1.0, 340.0)),
        ((0.0, 300.0), (0.45, 820.0), (1.0, 380.0)),
        ((0.0, 240.0), (0.4, 640.0), (1.0, 300.0)),
    )
    mix = Mix(1.4)
    at = 0.0
    for k in range(count):
        length = rng.uniform(0.17, 0.2) * (1.0 if count == 3 else 1.25)
        mix.add(swish(rng, length, paths[k], 1.0, 0.42), at, -1.5 * k)
        at += rng.uniform(0.19, 0.21) * (1.0 if count == 3 else 1.15)
    trail = np.zeros(samples(1.7))
    turn_period = 0.4
    spin = rng.uniform(0, 2 * np.pi)
    for _ in range(48):
        u = rng.random() ** 1.2
        when = 0.05 + 0.95 * u
        angle = 2 * np.pi * when / turn_period + spin
        f = 950.0 * 2.0 ** (0.6 * np.sin(angle)) * float(rng.lognormal(0.0, 0.2))
        amp = (0.55 + 0.45 * np.cos(angle)) * np.exp(-when / 0.5) * float(rng.lognormal(0.0, 0.4))
        kit.place(trail, bub(f, rng, amp=amp), when)
    mix.add(trail, 0.0, -9.0)
    return mix.out


# Breaking the surface -----------------------------------------------------------------------


def leap(rng: np.random.Generator, take: int) -> np.ndarray:
    # Rising water rush, the surface tearing as the body breaks through, and water
    # running off it back into the sea.
    rise = (0.12, 0.16, 0.19)[take]
    drip_len = (0.7, 1.05, 1.4)[take]
    n = samples(rise + 0.03)
    t = times(n)
    src = shaped(n, rng, 180.0, 6000.0, tilt=-2.0, ref=800.0)
    rush = kit.svf(src, glide(n, (0.0, 500.0), (rise / (rise + 0.03), 3000.0), (1.0, 3000.0)), 0.7, "low")
    rush *= np.where(t < rise, 0.3 + 0.7 * (t / rise) ** 1.3, np.cos(0.5 * np.pi * np.clip((t - rise) / 0.03, 0, 1)))
    m = samples(0.06)
    burst = shaped(m, rng, 300.0, 9000.0, tilt=-1.5, ref=1000.0) * (0.3 + bt.flicker(m, 250.0, (0.0008, 0.002), rng))
    burst *= kit.attack_decay(m, 0.002, 0.015)
    mix = Mix(rise + drip_len + 0.3)
    mix.add(kit.fade(rush, 0.0005, 0.002), 0.0, -5.0)
    mix.add(trace.render(shape(SQUISH), rng, 0.85, 0.6, -3.0), rise, 0.0)
    mix.add(burst, rise, -2.0)
    mix.add(trickle(rng, drip_len, 500.0, 3000.0), rise + 0.03, -12.0)
    mix.add(drips(rng, drip_len, (30, 45, 65)[take], 1300.0, 4200.0), rise + 0.03, -12.0)
    return mix.out


def dive(rng: np.random.Generator, take: int) -> np.ndarray:
    # A clean entry: a small slap, a little crown of water, the one big bloop of the air
    # it carries down, the cloud of smaller bubbles, then the cavity closing behind the
    # tail with a hollow "thwoop".
    f0 = (400.0, 440.0, 370.0)[take] * rng.uniform(0.97, 1.03)
    jet = (0.3, 0.33, 0.28)[take]
    mix = Mix(1.2)
    mix.add(smack(rng, 400.0, 4000.0, 0.0025, 0.01), 0.0, -4.0)
    n = samples(0.2)
    crown = shaped(n, rng, 400.0, 3000.0, tilt=-2.0) * (0.3 + bt.flicker(n, 120.0, (0.002, 0.006), rng)) * kit.attack_decay(n, 0.003, 0.05)
    mix.add(crown, 0.002, -9.0)
    mix.add(bub(f0, rng, rise=0.2, damping=0.9), 0.025, 0.0)
    mix.add(bubbles(rng, 0.5, 42, 550.0, 2800.0, bias=1.6, decay=0.25), 0.04, -7.0)
    m = samples(0.19)
    hollow = glide(m, (0.0, 0.53 * f0), (0.55, 0.78 * f0), (1.0, 0.72 * f0))
    tone = harmonic_thump(m, hollow, (1.0, 0.35), 0.06, 0.02, rng)
    breath = kit.svf(kit.noise(m, rng), 2.0 * hollow, 5.0) * kit.attack_decay(m, 0.015, 0.05)
    mix.add(tone + 0.5 * breath / (np.max(np.abs(breath)) + 1e-12) * np.max(np.abs(tone)), jet, -3.0)
    return mix.out


def flop(rng: np.random.Generator, take: int) -> np.ndarray:
    # A flat entry: the belly slaps down at several points within 12 ms, then a wide
    # wash of water spreads and falls back, with fewer bubbles than a dive.
    wash = (0.45, 0.6, 0.75)[take]
    slap = np.zeros(samples(0.02))
    for k in range(int(rng.integers(3, 5))):
        kit.place(slap, smack(rng, 500.0, 3000.0, rng.uniform(0.002, 0.0035), 0.012), 0.0 if k == 0 else rng.uniform(0.001, 0.008), rng.uniform(0.5, 1.0) if k else 1.0)
    n = samples(0.06)
    weight = shaped(n, rng, 200.0, 600.0) * kit.attack_decay(n, 0.002, 0.018)
    m = samples(wash)
    water = shaped(m, rng, 300.0, 2000.0, tilt=-2.0) * (0.3 + soft_flicker(m, 50.0, (0.008, 0.02), rng, 0.001))
    water *= hump(m, 0.08, 1.4)
    squeeze = kit.butter(trace.render(shape(SQUEEZE), rng, 0.45, wash / 0.8, -1.5), "highpass", 250.0, 2)
    squeeze *= hump(len(squeeze), 0.08, 1.4)
    mix = Mix(wash + 0.7)
    mix.add(slap, 0.0, 0.0)
    mix.add(trace.render(shape(WET[(1, 0, 3)[take]]), rng, 0.7, 1.0, -1.0), 0.0, -3.0)
    mix.add(weight, 0.0, -6.0)
    mix.add(water, 0.008, -9.0)
    mix.add(squeeze, 0.01, -10.0)
    mix.add(bubbles(rng, 0.45, 12, 400.0, 1400.0, bias=1.3, decay=0.3, damping=1.6), 0.05, -14.0)
    return mix.out


def whump(rng: np.random.Generator, take: int) -> np.ndarray:
    # The water's surface heaving: a sine falling 120 -> 50 Hz with its harmonics, the
    # upper ones carrying it on a phone, and the mass of water moving.
    f0 = (120.0, 112.0)[take]
    n = samples(0.5)
    path = glide(n, (0.0, f0), (0.6, 55.0), (1.0, 50.0))
    tone = harmonic_thump(n, path, (0.85, 0.9, 0.95, 0.9, 0.8, 0.6), 0.11, 0.006, rng)
    m = samples(0.15)
    mass = shaped(m, rng, 200.0, 700.0) * kit.attack_decay(m, 0.003, 0.045)
    k = samples(0.4)
    slosh = shaped(k, rng, 250.0, 1200.0, tilt=-3.0) * (0.3 + soft_flicker(k, 40.0, (0.008, 0.02), rng)) * kit.attack_decay(k, 0.02, 0.12)
    mix = Mix(0.6)
    mix.add(tone, 0.0, 0.0)
    mix.add(mass, 0.0, -3.0)
    mix.add(slosh, 0.01, -13.0)
    return mix.out


def droplets(rng: np.random.Generator, take: int) -> np.ndarray:
    count, length = ((16, 0.45), (38, 0.95), (72, 1.45))[take]
    out = drips(rng, length, count, 2000.0, 6000.0, bias=1.7, climb=0.6)
    # the first lands at once, as the game plays it when the drops reach the water
    kit.place(out, plink(rng, 2600.0, 0.0035, 0.3), 0.0, 1.2)
    return out


def under(rng: np.random.Generator, take: int) -> np.ndarray:
    # The camera plunging in: a splash closing over it, darkening as it goes, and a
    # handful of bubbles rising past.
    n = samples(0.25)
    src = shaped(n, rng, 250.0, 7000.0, tilt=-2.0, ref=1000.0) * (0.4 + bt.flicker(n, 160.0, (0.002, 0.005), rng))
    burst = kit.svf(src, glide(n, (0.0, 7000.0), (0.7, 700.0), (1.0, 600.0)), 0.7, "low") * kit.attack_decay(n, 0.002, 0.05)
    mix = Mix(0.95)
    mix.add(smack(rng, 500.0, 4000.0, 0.002, 0.008), 0.0, -3.0)
    mix.add(kit.fade(burst, 0.001, 0.02), 0.0, 0.0)
    mix.add(bubbles(rng, 0.3, (14, 18)[take], 300.0, 3000.0, bias=1.3, tilt=0.3, decay=0.25, damping=1.4), 0.015, -6.0)
    return mix.out


def surface(rng: np.random.Generator, take: int) -> np.ndarray:
    # The camera breaking through: a sheet of water tearing open, brightening as it
    # goes, then drips falling back.
    drip_len = (0.6, 0.95)[take]
    n = samples(0.13)
    t = times(n)
    src = shaped(n, rng, 400.0, 9000.0, tilt=-2.0, ref=1000.0) * (0.3 + bt.flicker(n, 220.0, (0.0008, 0.0025), rng))
    sheet = kit.svf(src, glide(n, (0.0, 900.0), (0.75, 8000.0), (1.0, 8000.0)), 0.7, "low")
    sheet *= hump(n, 0.55, 1.0, 0.1) ** 0.5
    mix = Mix(0.13 + drip_len + 0.2)
    mix.add(kit.fade(sheet, 0.0005, 0.01), 0.0, 0.0)
    mix.add(trace.render(shape(SQUISH), rng, 1.1, 0.8, -3.0), 0.02, -4.0)
    mix.add(trickle(rng, drip_len, 600.0, 3500.0, 140.0), 0.1, -13.0)
    mix.add(drips(rng, drip_len, (18, 28)[take], 1300.0, 4200.0), 0.1, -11.0)
    return mix.out


# On land ------------------------------------------------------------------------------------


def land(rng: np.random.Generator, take: int) -> np.ndarray:
    # A heavy body onto sand: a dull thud with its weight in harmonics, and grit
    # scattering, dry and close.
    st = (1.0, 1.1)[take]
    n = samples(0.25 * st)
    tone = harmonic_thump(n, glide(n, (0.0, 150.0), (0.5, 95.0), (1.0, 85.0)), (0.9, 0.9, 0.85, 0.75, 0.6, 0.4), 0.04 * st, 0.003, rng)
    m = samples(0.1)
    body = shaped(m, rng, 200.0, 800.0, tilt=-2.0) * kit.attack_decay(m, 0.0015, 0.025 * st)
    g = trace.render(shape(GRIT), rng, 0.6, 0.85 * st, -2.0)
    g *= kit.attack_decay(len(g), 0.004, 0.07 * st)
    mix = Mix(0.4 * st)
    mix.add(tone, 0.0, 0.0)
    mix.add(body, 0.0, -2.0)
    mix.add(smack(rng, 300.0, 2500.0, 0.002, 0.008), 0.0, -8.0)
    mix.add(g, 0.004, -10.0)
    return mix.out


def hop(rng: np.random.Generator, take: int) -> np.ndarray:
    # A hop along wet sand: a dull wet slap and a short gritty scrape as it skids.
    r = kit.semis(PITCH[take])
    st = TIME[take]
    n = samples(0.07 * st)
    slap = kit.butter(kit.butter(kit.noise(n, rng), "lowpass", 1500.0 * r, 2), "highpass", 150.0 * r, 2)
    slap *= kit.attack_decay(n, 0.0008, 0.016 * st)
    wet = trace.render(shape(WET[take % len(WET)]), rng, 0.8 * r, st, -4.0)
    m = samples(rng.uniform(0.14, 0.24) * st)
    scrape = shaped(m, rng, 2000.0 * r, 5000.0 * r) * (0.25 + bt.flicker(m, 400.0, (0.0005, 0.0015), rng))
    scrape *= hump(m, 0.12, 1.5)
    k = samples(0.12 * st)
    thud = harmonic_thump(k, glide(k, (0.0, 140.0 * r), (1.0, 100.0 * r)), (1.0, 0.8, 0.6, 0.45), 0.03 * st, 0.002, rng)
    mix = Mix(0.4 * st)
    mix.add(slap, 0.0, 0.0)
    mix.add(wet, 0.0, -6.0)
    mix.add(thud, 0.0, -5.0)
    mix.add(scrape, 0.02 * st, -9.0)
    return mix.out * db(LEVEL[take])


def slap(rng: np.random.Generator, take: int) -> np.ndarray:
    # One slap of a wet body on the ground: a slap of the wet sponge, traced, a little
    # lower, with a short low thud for weight.
    r = kit.semis(PITCH[take]) * 0.9
    st = TIME[take]
    wet = trace.render(shape(WET[take % len(WET)]), rng, r, st)
    k = samples(0.08 * st)
    thud = harmonic_thump(k, glide(k, (0.0, 190.0 * r), (1.0, 140.0 * r)), (1.0, 0.7, 0.5), 0.018 * st, 0.0015, rng)
    mix = Mix(0.3 * st)
    mix.add(wet, 0.0, 0.0)
    mix.add(thud, 0.0, -7.0)
    return mix.out * db(LEVEL[take])


def splash(rng: np.random.Generator, take: int) -> np.ndarray:
    # A small splash: a wet slap into the water, a short wash, a few bubbles and drops.
    mix = Mix(1.0)
    mix.add(trace.render(shape(WET[(0, 3, 2)[take]]), rng, 0.75, 1.0), 0.0, 0.0)
    mix.add(smack(rng, 500.0, 3000.0, 0.003, 0.01), 0.0, -3.0)
    n = samples(0.35)
    water = shaped(n, rng, 300.0, 2500.0, tilt=-2.0) * (0.3 + soft_flicker(n, 60.0, (0.006, 0.015), rng, 0.001))
    water *= kit.attack_decay(n, 0.012, 0.09)
    mix.add(kit.fade(water, 0.001, 0.03), 0.005, -6.0)
    mix.add(bubbles(rng, 0.35, int(rng.integers(10, 16)), 500.0, 2000.0, bias=1.3, decay=0.25, damping=1.6), 0.04, -10.0)
    mix.add(drips(rng, 0.4, 8, 2000.0, 5000.0), 0.15, -14.0)
    return mix.out


EFFECTS: list[fxspec.Effect] = [
    fxspec.Effect(
        "body.rush_slow",
        rush_slow,
        "The water rushing past at a glide, dark and soft; the game crossfades it with the dash rush by speed.",
        level=-40.0,
        loop=True,
    ),
    fxspec.Effect(
        "body.rush_fast",
        rush_fast,
        "The water rushing past at a dash, open to about 2.5 kHz but never hissing; it takes over from the glide rush as the shark speeds up.",
        level=-34.0,
        loop=True,
    ),
    fxspec.Effect(
        "body.stride",
        stride,
        "A soft swish of the tail on each stride, so a big shark's slow strides sound big.",
        takes=5,
        level=-38.0,
        sized=True,
        gap=0.15,
    ),
    fxspec.Effect("body.turn", turn, "A soft double swish of the fins on a hard turn or a brake.", takes=3, level=-38.0, gap=0.5),
    fxspec.Effect(
        "body.uturn",
        uturn,
        "A long whoosh with a trail of bubbles when the shark turns right round.",
        takes=2,
        level=-32.0,
        sized=True,
        gap=1.0,
    ),
    fxspec.Effect(
        "body.boost",
        boost,
        "The boost dash: a soft kick, a whoosh of water rising as it pushes off, and a trail of bubbles; other sharks' boosts reuse it.",
        takes=3,
        level=-26.0,
        sized=True,
        gap=0.3,
    ),
    fxspec.Effect(
        "body.boost_out",
        boost_out,
        "A soft fizzle as the boost meter runs out and the rush drops away.",
        takes=2,
        level=-32.0,
        gap=1.0,
    ),
    fxspec.Effect(
        "body.roll",
        roll,
        "The boost roll: a corkscrew of swishes and a spiralling trail of bubbles.",
        takes=2,
        level=-28.0,
        sized=True,
        gap=3.0,
    ),
    fxspec.Effect(
        "body.leap",
        leap,
        "Leaping out of the sea: a rising rush, the surface tearing open and water running off the body (synthetic, with a traced squeeze of a wet sponge in the tear).",
        takes=3,
        level=-24.0,
        sized=True,
    ),
    fxspec.Effect(
        "body.air",
        air,
        "Soft wind round the body while it spins in the air, louder the faster it spins.",
        level=-36.0,
        loop=True,
        tags=("above",),
    ),
    fxspec.Effect(
        "body.dive",
        dive,
        "A clean dive back in: a small slap, one big bloop, a cloud of bubbles and a hollow thwoop as the water closes (synthetic bubbles).",
        takes=3,
        level=-24.0,
        sized=True,
    ),
    fxspec.Effect(
        "body.flop",
        flop,
        "A belly flop: a flat, loud slap and a wide wash of water falling back (synthetic, with a traced wet sponge in the wash).",
        takes=3,
        level=-22.0,
        sized=True,
    ),
    fxspec.Effect(
        "body.whump",
        whump,
        "The deep whump of the sea heaving under a strong entry, played with the splash.",
        takes=2,
        level=-26.0,
        sized=True,
    ),
    fxspec.Effect(
        "body.droplets",
        droplets,
        "Tiny plinks of thrown droplets falling back into the sea after a splash (synthetic drops).",
        takes=3,
        level=-42.0,
    ),
    fxspec.Effect(
        "body.wake",
        wake,
        "Soft lapping and a wash of water while the shark swims at the surface (synthetic).",
        level=-38.0,
        loop=True,
    ),
    fxspec.Effect(
        "body.fizz",
        fizz,
        "A light fizz of the bubble trail while the shark swims fast and deep (synthetic bubbles).",
        level=-42.0,
        loop=True,
    ),
    fxspec.Effect(
        "body.under",
        under,
        "The camera going under: a splash closing over it and bubbles rising past (synthetic).",
        takes=2,
        level=-30.0,
    ),
    fxspec.Effect(
        "body.surface",
        surface,
        "The camera surfacing: a sheet of water tearing open, then drips (synthetic, with a traced wet sponge in the tear).",
        takes=2,
        level=-30.0,
    ),
    fxspec.Effect(
        "body.land",
        land,
        "Landing on the beach: a dull thud on sand and a scatter of grit, dry (the grit traced from a crackling recording).",
        takes=2,
        level=-26.0,
        sized=True,
    ),
    fxspec.Effect(
        "body.hop",
        hop,
        "A hop on land: a wet slap on sand and a short gritty scrape.",
        takes=4,
        level=-30.0,
        sized=True,
        gap=0.3,
    ),
    fxspec.Effect(
        "body.slap",
        slap,
        "One wet slap of the body flopping on land, traced from a wet sponge; the game plays them at uneven gaps.",
        takes=5,
        level=-34.0,
        sized=True,
        gap=0.12,
    ),
    fxspec.Effect(
        "body.splash",
        splash,
        "A small splash back into the water from land, or another shark's splash (synthetic, with a traced wet sponge slap).",
        takes=3,
        level=-28.0,
        sized=True,
    ),
]


if __name__ == "__main__":
    fxspec.preview(EFFECTS, HERE / "out" / "fx" / "body")
