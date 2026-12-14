"""Building blocks for sound effects made by script, and the measurements that stand in
for ears.

Everything is mono at 48 kHz, the rate Roblox's audio assets use. The pieces are the
ones the sound effects report's recipes are written in: noise through filters whose
centre can move every sample, decaying sine modes for knocks and clicks, Minnaert
bubbles, pitch sweeps, and grains scattered in time for crunches and rips.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pyloudnorm
from scipy import signal

SR = 48_000


def samples(seconds: float) -> int:
    return max(1, int(round(seconds * SR)))


def times(n: int) -> np.ndarray:
    return np.arange(n) / SR


def semis(semitones: float) -> float:
    """The frequency ratio of a shift in semitones."""
    return float(2.0 ** (semitones / 12.0))


def db(gain_db: float) -> float:
    return float(10.0 ** (gain_db / 20.0))


# Filters --------------------------------------------------------------------------


def butter(x: np.ndarray, kind: str, freq: float | tuple[float, float], order: int = 2) -> np.ndarray:
    sos = signal.butter(order, freq, btype=kind, fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def svf(x: np.ndarray, freq: np.ndarray | float, q: float, mode: str = "band") -> np.ndarray:
    """Zavalishin's state-variable filter, whose cutoff may change every sample.

    "band" is scaled to unity gain at its centre, so a sweep doesn't change level.
    """
    n = len(x)
    f = np.clip(np.broadcast_to(np.asarray(freq, dtype=float), (n,)), 10.0, SR * 0.45)
    g = np.tan(np.pi * f / SR)
    k = 1.0 / q
    a1 = 1.0 / (1.0 + g * (g + k))
    a2 = g * a1
    a3 = g * a2
    xs, a1s, a2s, a3s = x.tolist(), a1.tolist(), a2.tolist(), a3.tolist()
    out = [0.0] * n
    ic1 = ic2 = 0.0
    want = {"band": 0, "low": 1, "high": 2}[mode]
    for i in range(n):
        v3 = xs[i] - ic2
        v1 = a1s[i] * ic1 + a2s[i] * v3
        v2 = ic2 + a2s[i] * ic1 + a3s[i] * v3
        ic1 = 2.0 * v1 - ic1
        ic2 = 2.0 * v2 - ic2
        if want == 0:
            out[i] = k * v1
        elif want == 1:
            out[i] = v2
        else:
            out[i] = xs[i] - k * v1 - v2
    return np.asarray(out)


def resample(x: np.ndarray, ratio: float) -> np.ndarray:
    """Play x at `ratio` times its speed: pitch up by that ratio and shorter by it."""
    if abs(ratio - 1.0) < 1e-4:
        return x.copy()
    up = int(round(1000 / ratio))
    return signal.resample_poly(x, up, 1000)


# Envelopes and shapes ---------------------------------------------------------------


def decay(n: int, tau: float) -> np.ndarray:
    return np.exp(-times(n) / tau)


def attack_decay(n: int, attack: float, tau: float) -> np.ndarray:
    """A raised-cosine rise over `attack` seconds, then an exponential fall."""
    t = times(n)
    rise = np.clip(t / max(attack, 1e-4), 0.0, 1.0)
    rise = 0.5 - 0.5 * np.cos(np.pi * rise)
    return rise * np.exp(-np.maximum(t - attack, 0.0) / tau)


def fade(x: np.ndarray, fade_in: float = 0.0005, fade_out: float = 0.005) -> np.ndarray:
    y = x.copy()
    a, b = min(samples(fade_in), len(y)), min(samples(fade_out), len(y))
    y[:a] *= np.linspace(0.0, 1.0, a)
    y[len(y) - b :] *= np.linspace(1.0, 0.0, b)
    return y


def sweep_phase(f0: float, f1: float, n: int, curve: str = "exp") -> np.ndarray:
    """The phase of a sine gliding from f0 to f1 over n samples."""
    u = np.linspace(0.0, 1.0, n)
    f = f0 * (f1 / f0) ** u if curve == "exp" else f0 + (f1 - f0) * u
    return 2.0 * np.pi * np.cumsum(f) / SR


def sweep_freq(f0: float, f1: float, n: int) -> np.ndarray:
    return f0 * (f1 / f0) ** np.linspace(0.0, 1.0, n)


def saturate(x: np.ndarray, drive: float) -> np.ndarray:
    """Soft clipping, which adds the harmonics that let a low sound read on a phone."""
    return np.tanh(drive * x) / np.tanh(drive)


# Sources ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Mode:
    freq: float
    tau: float
    amp: float


def modes(parts: list[Mode], length: float, rng: np.random.Generator) -> np.ndarray:
    """Decaying sine modes struck at once: the body of a knock, click or ring."""
    n = samples(length)
    t = times(n)
    out = np.zeros(n)
    for m in parts:
        out += m.amp * np.sin(2.0 * np.pi * m.freq * t + rng.uniform(0, 2 * np.pi)) * np.exp(-t / m.tau)
    return fade(out, 0.0002, 0.003)


def bubble(
    f0: float, rng: np.random.Generator, rise: float = 0.1, amp: float = 1.0, damping: float = 1.0
) -> np.ndarray:
    """One bubble after van den Doel: a sine at its Minnaert frequency, damped, and
    rising as it nears the surface. A rise factor of 0.1 is the typical value in water.
    `damping` above 1 shortens it: a big bubble rings long enough to slide audibly."""
    d = (0.043 * f0 + 0.0014 * f0**1.5) * damping
    n = samples(min(6.0 / d, 0.6))
    t = times(n)
    f = f0 * (1.0 + rise * d * t)
    phase = 2.0 * np.pi * np.cumsum(f) / SR + rng.uniform(0, 0.4)
    return fade(amp * np.sin(phase) * np.exp(-d * t), 0.0003, 0.004)


def noise(n: int, rng: np.random.Generator) -> np.ndarray:
    return rng.standard_normal(n)


def place(buffer: np.ndarray, sound: np.ndarray, at: float, gain: float = 1.0) -> None:
    """Add a sound into a buffer at a time in seconds, cutting what runs off the end."""
    i = samples(at) if at > 0 else 0
    if i >= len(buffer):
        return
    j = min(len(buffer), i + len(sound))
    buffer[i:j] += gain * sound[: j - i]


def grains(
    length: float,
    count: int,
    make,
    rng: np.random.Generator,
    spread: float = 0.35,
) -> np.ndarray:
    """`count` grains made by make(rng, index), dense at the start and thinning out:
    each start is a gamma draw scaled so most land in the first `spread` of `length`."""
    out = np.zeros(samples(length))
    starts = np.sort(rng.gamma(1.3, spread * length / 1.3, count))
    for i, start in enumerate(starts):
        if start < length:
            place(out, make(rng, i), float(start))
    return out


def normalise_peak(x: np.ndarray, peak: float = 1.0) -> np.ndarray:
    top = float(np.max(np.abs(x)))
    return x * (peak / top) if top > 0 else x


# Measurements -----------------------------------------------------------------------


def true_peak_db(x: np.ndarray) -> float:
    over = signal.resample_poly(x, 4, 1)
    return 20.0 * np.log10(max(float(np.max(np.abs(over))), 1e-9))


def momentary_max(x: np.ndarray) -> float:
    """The loudest 400 ms in LUFS, stepped every 50 ms: what a short effect is judged by."""
    meter = pyloudnorm.Meter(SR, block_size=0.4)
    window, step = samples(0.4), samples(0.05)
    padded = np.concatenate([x, np.zeros(window)])
    best = -120.0
    for i in range(0, max(1, len(x)), step):
        block = padded[i : i + window]
        if np.max(np.abs(block)) < 1e-7:
            continue
        with np.errstate(divide="ignore"):
            best = max(best, float(meter.integrated_loudness(block)))
    return best


# BS.1770's K-weighting at 48 kHz: a +4 dB shelf above about 1.5 kHz, then a high-pass at 38 Hz
_K_SHELF = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
_K_HIGHPASS = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])


def burst_max(x: np.ndarray, window: float = 0.05) -> float:
    """The loudest 50 ms, K-weighted like LUFS, stepped every 5 ms.

    A crunch is a few cracks a millisecond or two long with quiet between, so its
    loudest 400 ms averages them away and reads 25-30 dB under its peaks. Set by that,
    a crunch gets pushed up until a limiter has to flatten its cracks. The ear judges a
    click's loudness over tens of milliseconds, so this window suits hits better."""
    y = signal.lfilter(*_K_HIGHPASS, signal.lfilter(*_K_SHELF, x))
    power = np.convolve(y**2, np.ones(samples(window)) / samples(window), mode="valid")
    top = float(np.max(power[:: samples(0.005)])) if len(power) else float(np.mean(y**2))
    return -0.691 + 10.0 * np.log10(max(top, 1e-12))


def phone_loss(x: np.ndarray) -> float:
    """How many LU a sound loses through a cheap phone speaker, modelled as a 4th-order
    high-pass at 300 Hz. Weight that lives only in the sub-bass shows as a big loss."""
    return momentary_max(x) - momentary_max(butter(x, "highpass", 300.0, 4))


def band_share(x: np.ndarray, lo: float, hi: float) -> float:
    f, p = signal.welch(x, SR, nperseg=4096)
    total = float(np.sum(p[f > 20]))
    return float(np.sum(p[(f >= lo) & (f < hi)])) / total if total > 0 else 0.0


def envelope(x: np.ndarray, smooth: float = 0.001) -> np.ndarray:
    env = np.abs(signal.hilbert(x))
    k = samples(smooth)
    return np.convolve(env, np.ones(k) / k, mode="same")


def attack_ms(x: np.ndarray) -> float:
    """Milliseconds from 10% to 90% of the first strong peak's envelope."""
    env = envelope(x)
    top = float(np.max(env))
    first90 = int(np.argmax(env >= 0.9 * top))
    before = env[: first90 + 1]
    below = np.nonzero(before < 0.1 * top)[0]
    start = int(below[-1]) if len(below) else 0
    return 1000.0 * (first90 - start) / SR


def centroid(x: np.ndarray) -> float:
    f, p = signal.welch(x, SR, nperseg=4096)
    return float(np.sum(f * p) / np.sum(p))
