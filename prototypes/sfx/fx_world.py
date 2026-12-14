"""The world's sounds: creatures, vehicles and people as a few 3D sources, and the beds.

The bay holds about 2,500 creatures, so nothing here is a voice per fish: a school is
one loop that a few emitters near the camera play, and every other creature or vehicle
is one source within the game's existing caps. The rows are the sound effects report's
"Creatures, vehicles and people are a few 3D sources, not hundreds" and "Every place
gets its own bed".

What each is made from:
- Water is bubble populations (Minnaert bubbles) and noise, except the swimmers'
  splashes, which are traced (trace.py) from the wettest sloshes in the CC0 sponge
  recording, 575332, pitched down into 300 Hz-2 kHz.
- Wood and metal (the cage, the mine's chain, the far knocks and groans) are modal
  synthesis with inharmonic partials, excited by stick-slip impulse trains for creaks.
  No recording of either is on disk, so these are synthetic.
- Whale and giant calls are harmonic voices gliding slowly, moved up so their weight
  sits at 150-600 Hz where a phone can play it. They're moans and song: nothing rough,
  no growl, no breath.
- Engines are blade-rate tones and pulsing noise, quiet and low: no whine.

Loops are made two ways, both seamless. Noise layers render a little long and go through
`fxspec.loopify`. Layers of repeating events (rotor slaps, crackle) and steady tones are
built circularly instead, every tone a whole number of cycles in the loop and every
event's tail wrapped to the start, since an equal-power crossfade of a signal with
itself would swell 3 dB at the join.

The beds are short even loops; the game scatters the sprinkles (`world.bubble`,
`world.crackle`, `world.far`) over them at random, so nothing recurs at the loop length.

Run from the repository root:
  .cache/audio/venv/Scripts/python.exe -I -W ignore prototypes/sfx/fx_world.py

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bite_test as bt  # noqa: E402
import fxspec  # noqa: E402
import sfxkit as kit  # noqa: E402
import trace  # noqa: E402
from fxspec import Effect  # noqa: E402
from sfxkit import Mode, attack_decay, butter, db, decay, noise, place, samples, svf, times  # noqa: E402

CROSSFADE = 0.25  # loopify's default

# Helpers ------------------------------------------------------------------------------


def unit(x: np.ndarray) -> np.ndarray:
    return kit.normalise_peak(x)


def rms_unit(x: np.ndarray) -> np.ndarray:
    return x / (np.sqrt(np.mean(x**2)) + 1e-12)


def band(n: int, rng: np.random.Generator, lo: float, hi: float, order: int = 2) -> np.ndarray:
    return butter(noise(n, rng), "bandpass", (lo, hi), order)


def shaped(n: int, rng: np.random.Generator, gain) -> np.ndarray:
    """Noise whose spectrum follows gain(f, t) (Hz and seconds, as broadcast columns and
    rows), shaped frame by frame: a filter that can move in level and colour freely."""
    nper, hop = 1024, 256
    f, t, z = signal.stft(noise(n + nper, rng), kit.SR, nperseg=nper, noverlap=nper - hop)
    g = np.broadcast_to(gain(f[:, None], t[None, :]), z.shape)
    _, y = signal.istft(z * g, kit.SR, nperseg=nper, noverlap=nper - hop)
    return y[:n]


def wrap(buffer: np.ndarray, sound: np.ndarray, at: float, gain: float = 1.0) -> None:
    """Add a sound into a circular buffer: what runs off the end comes in at the start."""
    n = len(buffer)
    i = int(round(at * kit.SR)) % n
    k = 0
    while k < len(sound):
        j = min(n - i, len(sound) - k)
        buffer[i : i + j] += gain * sound[k : k + j]
        k += j
        i = 0


def loop_phase(n: int, f_mean: float, wobble: tuple[tuple[int, float, float], ...] = ()) -> tuple[np.ndarray, float]:
    """The phase of a tone that loops seamlessly over n samples: its frequency is a whole
    number of cycles per loop, and each (cycles per loop, depth, phase) wobble returns to
    where it started. Returns the phase and the frequency used."""
    length = n / kit.SR
    f0 = max(1, round(f_mean * length)) / length
    t = times(n)
    phase = 2 * np.pi * f0 * t
    for m, depth, ph in wobble:
        phase += f0 * depth * length / m * (np.cos(ph) - np.cos(2 * np.pi * m * t / length + ph))
    return phase, f0


def contour(points: list[tuple[float, float]], n: int) -> np.ndarray:
    """A smooth curve through (0-1, value) points, n samples long."""
    u = np.linspace(0.0, 1.0, n)
    return PchipInterpolator([p[0] for p in points], [p[1] for p in points])(u)


def octave_hump(f: np.ndarray, centre: float, width: float) -> np.ndarray:
    """A weight that peaks at `centre` and falls as a bell over `width` octaves."""
    return np.exp(-0.5 * (np.log2(np.maximum(f, 1.0) / centre) / width) ** 2)


def harmonics(f: np.ndarray, weight, count: int, rng: np.random.Generator) -> np.ndarray:
    """A voice gliding along f (per sample): its partials k*f, each weighted by
    weight(k, k*f), so the weight can follow frequency as the pitch moves."""
    phase = 2 * np.pi * np.cumsum(f) / kit.SR
    out = np.zeros(len(f))
    for k in range(1, count + 1):
        fk = k * f
        if fk.min() > kit.SR * 0.4:
            break
        out += weight(k, fk) * np.sin(k * phase + rng.uniform(0, 2 * np.pi))
    return out


def echo(x: np.ndarray, taps: tuple[tuple[float, float], ...], top: float, rng: np.random.Generator) -> np.ndarray:
    """Long sparse echoes: darker copies about `delay` seconds later at `gain` dB, each
    smeared into six reflections over 80 ms, so a knock's echo doesn't read as a second
    knock and a moan's as a second whale."""
    out = np.zeros(len(x) + samples(max(d for d, _ in taps) + 0.05))
    place(out, x, 0.0)
    dark = butter(x, "lowpass", top, 2)
    for d, g in taps:
        w = rng.uniform(0.5, 1.0, 6)
        w /= np.sqrt(np.sum(w**2))
        for j, at in enumerate(np.sort(d + rng.uniform(-0.04, 0.04, 6))):
            place(out, dark, float(at), db(g) * w[j])
    return out


def ring(x: np.ndarray, freqs, qs, gains) -> np.ndarray:
    """A bank of resonators: what wood or metal does to the impulses that strike it."""
    out = np.zeros(len(x))
    for f, q, g in zip(freqs, qs, gains):
        b, a = signal.iirpeak(min(f, kit.SR * 0.45), q, fs=kit.SR)
        out += g * signal.lfilter(b, a, x)
    return out


def stick_slip(rng: np.random.Generator, length: float, rates: list[tuple[float, float]], jitter: float,
               env: list[tuple[float, float]]) -> np.ndarray:
    """Friction: impulses at a rate (per second) that moves along `rates`, each gap
    jittered, at strengths that follow `env`. A creak is these through a resonator."""
    n = samples(length)
    out = np.zeros(n)
    rate = contour(rates, n)
    level = contour(env, n)
    at = 0.0
    while at < length:
        i = min(n - 1, samples(at) if at > 0 else 0)
        out[i] += level[i] * rng.lognormal(0.0, 0.35) * rng.choice((-1.0, 1.0))
        at += rng.uniform(1.0 - jitter, 1.0 + jitter) / rate[i]
    return out


def swish(rng: np.random.Generator, length: float, f0: float, f1: float, q: float = 1.4, attack: float = 0.008) -> np.ndarray:
    """A fin or tail cutting water: a noise band sweeping down."""
    n = samples(length)
    x = svf(noise(n, rng), kit.sweep_freq(f0, f1, n), q)
    return kit.fade(x * attack_decay(n, attack, length / 3.5), 0.0003, 0.01)


def bubbles(rng: np.random.Generator, length: float, count: int, lo: float, hi: float, amp: float = 1.0,
            spread: tuple[float, float] = (1.2, 2.5)) -> np.ndarray:
    """A rush of bubbles over `length`, most near the start, at log-even pitches."""
    out = np.zeros(samples(length + 0.3))
    for at in length * rng.beta(*spread, count):
        f0 = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
        place(out, kit.bubble(f0, rng, amp=amp * float(rng.lognormal(0, 0.45))), float(at))
    return out


def lognormal_clip(rng: np.random.Generator, sigma: float, top: float) -> float:
    return float(min(rng.lognormal(0.0, sigma), top))


# Recordings: the swimmers' splashes ------------------------------------------------------

# The wettest sloshes in breadparticles' sponge squeezed in a bowl (575332): each a slap
# of water and its slosh, about 0.2 s, found by onset and band share (most energy at
# 300 Hz-2 kHz of any hit in its first 10 s).
SLOSHES = ((575332, 0.415, 0.22), (575332, 2.625, 0.22), (575332, 4.300, 0.22), (575332, 5.803, 0.22), (575332, 9.065, 0.22))


@lru_cache(maxsize=None)
def _shape(segment: tuple[int, float, float]) -> trace.Shape:
    return trace.analyse(*segment)


def slosh(rng: np.random.Generator, ratio: float, stretch: float, tilt: float = -3.0) -> np.ndarray:
    """One traced water slap, a new take each time."""
    seg = SLOSHES[int(rng.integers(len(SLOSHES)))]
    x = butter(trace.render(_shape(seg), rng, ratio, stretch, tilt), "highpass", 200.0, 2)
    # the recorded slosh runs on past its segment, so let it die away rather than stop
    t = times(len(x))
    hold = 0.03 * stretch
    return kit.fade(x * np.exp(-np.maximum(t - hold, 0.0) / (0.05 * stretch)), 0.0005, 0.01)


# Schools, prey and people ----------------------------------------------------------------


def school(rng: np.random.Generator, take: int) -> np.ndarray:
    """Seven fish's tail beats (3.5-7 a second each) as soft low noise swishes, drifting
    in strength, with small clusters of bubbles and a faint wash binding them."""
    length = 4.0
    n = samples(length + CROSSFADE)
    t = times(n)
    fins = np.zeros(n)
    for _ in range(7):
        rate = rng.uniform(3.5, 7.0)
        phase = rng.uniform(0, np.pi)
        beat = np.abs(np.sin(np.pi * rate * t + phase)) ** 4
        index = np.floor(rate * t + phase / np.pi).astype(int)
        each = 0.55 + 0.45 * rng.random(index.max() + 1)  # one strength per beat
        centre = rng.uniform(280.0, 650.0)
        fins += rng.uniform(0.5, 1.0) * band(n, rng, centre / 1.6, centre * 1.6) * beat * each[index]
    clusters = np.zeros(n)
    at = rng.exponential(0.4)
    while at < length + CROSSFADE:
        for _ in range(int(rng.integers(2, 5))):
            f0 = float(np.exp(rng.uniform(np.log(700.0), np.log(1900.0))))
            place(clusters, kit.bubble(f0, rng, amp=lognormal_clip(rng, 0.25, 1.6)), at + rng.uniform(0, 0.06))
        at += rng.uniform(0.35, 0.8)
    wash = band(n, rng, 200.0, 1100.0)
    out = rms_unit(fins) + 0.22 * rms_unit(clusters) + 0.25 * rms_unit(wash)
    return fxspec.loopify(out)


def scatter(rng: np.random.Generator, take: int) -> np.ndarray:
    """8-15 fin swishes over 300 ms, thickest at the start, a bubble rush, and the soft
    wash of the whole school turning."""
    out = np.zeros(samples(0.8))
    count = int(rng.integers(8, 16))
    starts = np.concatenate([[0.0], np.sort(0.3 * rng.beta(1.0, 1.8, count - 1))])
    fins = np.zeros(len(out))
    for k, at in enumerate(starts):
        f0 = rng.uniform(900.0, 1700.0)
        s = swish(rng, rng.uniform(0.05, 0.11), f0, f0 * rng.uniform(0.3, 0.5), rng.uniform(1.2, 2.0), rng.uniform(0.004, 0.01))
        place(fins, s, float(at), 1.0 if k == 0 else lognormal_clip(rng, 0.3, 1.3))
    rush = bubbles(rng, 0.45, int(rng.integers(25, 41)), 600.0, 2600.0)
    m = samples(0.3)
    turn = butter(noise(m, rng), "lowpass", 900.0, 2) * attack_decay(m, 0.01, 0.08)
    place(out, unit(fins), 0.0)
    place(out, unit(rush), 0.02, 0.5)
    place(out, unit(turn), 0.0, 0.35)
    return out


def people_scatter(rng: np.random.Generator, take: int) -> np.ndarray:
    """Two or three swimmers paddling hard away: traced water slaps every 0.18-0.28 s,
    fading as they go, with the bubbles each stroke drags down. No voice."""
    out = np.zeros(samples(2.2))
    for who in range(int(rng.integers(2, 4))):
        at = 0.0 if who == 0 else rng.uniform(0.04, 0.18)
        level = 1.0 if who == 0 else rng.uniform(0.55, 0.85)
        gap = rng.uniform(0.18, 0.28)
        for stroke in range(int(rng.integers(4, 7))):
            hit = slosh(rng, rng.uniform(0.62, 0.78), rng.uniform(0.55, 0.75))
            place(out, unit(hit), at, level * (0.86**stroke) * (1.0 if who == 0 and stroke == 0 else rng.uniform(0.75, 1.0)))
            for _ in range(int(rng.integers(2, 6))):
                f0 = float(np.exp(rng.uniform(np.log(500.0), np.log(1600.0))))
                place(out, kit.bubble(f0, rng, amp=0.18 * level * 0.86**stroke), at + rng.uniform(0.02, 0.09))
            at += gap * rng.uniform(0.85, 1.15)
    return out


def wing_flap(rng: np.random.Generator) -> np.ndarray:
    """One downstroke and its softer upstroke: a feathery noise burst over a push of air."""
    n = samples(0.12)
    feathers = band(n, rng, 450.0, 3800.0) * (0.35 + bt.flicker(n, 450.0, (0.0006, 0.0018), rng))
    air = band(n, rng, 150.0, 650.0)
    # short enough that each flap stands apart from the next at 8 a second
    shape = attack_decay(n, rng.uniform(0.007, 0.012), rng.uniform(0.014, 0.02))
    down = (0.8 * rms_unit(feathers) + 0.9 * rms_unit(air)) * shape
    up = np.zeros(n)
    m = samples(0.05)
    place(up, (0.7 * rms_unit(feathers[:m]) + 0.5 * rms_unit(air[:m])) * attack_decay(m, 0.008, 0.01), rng.uniform(0.045, 0.058))
    return kit.fade(down + 0.25 * up, 0.0003, 0.01)


def gulls_scatter(rng: np.random.Generator, take: int) -> np.ndarray:
    """Gulls taking off from the water: a patter of feet on it, then 4-6 wing flaps
    about 8 a second, each a little further away. No calls."""
    count = int(rng.integers(4, 7))
    out = np.zeros(samples(0.2 + count * 0.14))
    at = 0.0
    for k in range(count):
        place(out, unit(wing_flap(rng)), at, 0.9**k)
        at += rng.uniform(0.11, 0.14)
    for k in range(int(rng.integers(3, 5))):
        place(out, unit(slosh(rng, rng.uniform(0.9, 1.1), 0.35, tilt=-1.5)), 0.012 + k * rng.uniform(0.05, 0.08), 0.3 * 0.8**k)
    return out


def flee(rng: np.random.Generator, take: int) -> np.ndarray:
    """A wounded fish dashing off: one quick swish down, a second smaller flick of the
    tail and a few bubbles."""
    out = np.zeros(samples(0.45))
    f0 = rng.uniform(1300.0, 1800.0)
    place(out, unit(swish(rng, rng.uniform(0.15, 0.22), f0, f0 * rng.uniform(0.28, 0.38), 1.5, rng.uniform(0.012, 0.02))), 0.0)
    place(out, unit(swish(rng, 0.12, f0 * 0.8, f0 * 0.3, 1.5, 0.01)), rng.uniform(0.07, 0.1), rng.uniform(0.35, 0.5))
    for _ in range(int(rng.integers(3, 7))):
        f = float(np.exp(rng.uniform(np.log(800.0), np.log(2200.0))))
        place(out, kit.bubble(f, rng, amp=0.12 * lognormal_clip(rng, 0.4, 2.0)), rng.uniform(0.04, 0.22))
    return out


# Whales and giants ---------------------------------------------------------------------


ORCA = (
    # (base Hz, pitch contour in semitones) for each take
    (700.0, [(0.0, 0.0), (0.35, 5.0), (0.7, 9.0), (1.0, 7.0)]),
    (950.0, [(0.0, 0.0), (0.3, 4.0), (0.55, 6.0), (1.0, -3.0)]),
    (1250.0, [(0.0, 0.0), (0.4, -4.0), (0.7, -7.0), (1.0, -6.0)]),
)


def orca(rng: np.random.Generator, take: int) -> np.ndarray:
    """A few soft clicks and one whistle pitched down into 500 Hz-2 kHz, gliding, with a
    faint breathy edge, and two sparse echoes."""
    base, points = ORCA[take % len(ORCA)]
    base *= kit.semis(rng.uniform(-1.0, 1.0))
    length = rng.uniform(0.8, 1.2)
    n = samples(length)
    f = base * 2.0 ** (contour([(u, s + rng.uniform(-0.7, 0.7)) for u, s in points], n) / 12.0)
    f *= 2.0 ** (0.2 / 12.0 * np.sin(2 * np.pi * rng.uniform(1.0, 2.0) * times(n)))  # a slow drift, not a vibrato
    phase = 2 * np.pi * np.cumsum(f) / kit.SR
    tone = np.sin(phase) + 0.16 * np.sin(2 * phase) + 0.05 * np.sin(3 * phase)
    breath = rms_unit(butter(noise(n, rng), "lowpass", 60.0, 2)) * np.sin(phase + 1.0) * 0.1
    whistle = (tone + breath) * attack_decay(n, 0.025, length * 0.9)
    whistle = kit.fade(whistle, 0.0, 0.12)
    clicks = np.zeros(samples(0.5))
    at = 0.0
    for _ in range(int(rng.integers(3, 7))):
        m = samples(0.0006)
        c = butter(np.concatenate([noise(m, rng) * decay(m, 0.00015), np.zeros(samples(0.004))]), "bandpass", (800.0, 5000.0), 2)
        place(clicks, unit(c), at, rng.uniform(0.6, 1.0))
        at += rng.uniform(0.05, 0.11)
    out = np.zeros(samples(length + 0.6))
    if take == 1:  # the whistle first, clicks after it
        place(out, unit(whistle), 0.0)
        place(out, unit(clicks), length * rng.uniform(0.6, 0.8), 0.3)
    else:
        place(out, unit(clicks), 0.0, 0.3)
        place(out, unit(whistle), rng.uniform(0.12, 0.28))
    return echo(out, ((rng.uniform(0.2, 0.26), -11.0), (rng.uniform(0.45, 0.55), -17.0)), 2500.0, rng)


def sperm_click(rng: np.random.Generator) -> np.ndarray:
    """One sperm whale click: three pulses 3.5-5 ms apart as it rings through the head,
    each a broadband tick over a short hollow knock."""
    out = np.zeros(samples(0.05))
    ipi = rng.uniform(0.0035, 0.005)
    knock = [Mode(rng.uniform(380.0, 480.0), 0.008, 0.55), Mode(rng.uniform(850.0, 1000.0), 0.005, 0.4), Mode(rng.uniform(1500.0, 1800.0), 0.003, 0.25)]
    for k, g in enumerate((1.0, 0.45, 0.2)):
        m = samples(0.0008)
        pulse = kit.modes(knock, 0.04, rng)
        place(pulse, unit(noise(m, rng) * decay(m, 0.0002)), 0.0, 0.8)
        place(out, pulse, k * ipi, g)
    return butter(out, "lowpass", 2800.0, 2)


def cachalot(rng: np.random.Generator, take: int) -> np.ndarray:
    """A slow, regular train of sperm whale clicks, about 1.6 a second, each followed by
    a faint bounce off the surface, low-passed by distance."""
    out = np.zeros(samples(3.7))
    interval = rng.uniform(0.52, 0.66)
    at, level = 0.0, 1.0
    while at < 3.3:
        c = unit(sperm_click(rng))
        place(out, c, at, level)
        place(out, butter(c, "lowpass", 1500.0, 2), at + rng.uniform(0.03, 0.06), 0.25 * level)
        at += interval * rng.uniform(0.98, 1.02)
        level = float(np.clip(level * rng.lognormal(0.0, 0.1), 0.75, 1.0))
    return out


WHALE = (
    # (start Hz, contour in semitones, seconds): a rising arch, a long fall, a wide rise
    (150.0, [(0.0, 0.0), (0.45, 5.0), (0.8, 4.0), (1.0, 2.0)], 2.6),
    (260.0, [(0.0, 0.0), (0.2, 1.0), (1.0, -6.0)], 2.2),
    (165.0, [(0.0, 0.0), (0.6, 3.0), (0.85, 7.0), (1.0, 6.0)], 2.8),
)


def whale(rng: np.random.Generator, take: int) -> np.ndarray:
    """A humpback-like moan: a slow glide at 120-300 Hz sweeping 3-7 semitones, its
    partials weighted to sit at 150-600 Hz, the odd ones a little stronger so it reads
    hollow rather than sung, then long sparse echoes."""
    start, points, length = WHALE[take % len(WHALE)]
    start *= kit.semis(rng.uniform(-1.0, 1.0))
    n = samples(length)
    t = times(n)
    f = start * 2.0 ** (contour(points, n) / 12.0)
    f *= 2.0 ** (0.1 / 12.0 * np.sin(2 * np.pi * rng.uniform(0.6, 1.2) * t + rng.uniform(0, 6.3)))

    def weight(k: int, fk: np.ndarray) -> np.ndarray:
        # the fundamental held back: a phone can't play most of it
        return (0.7 if k == 1 else 1.25 if k % 2 else 1.0) * octave_hump(fk, 450.0, 0.85) / k**0.3

    voice = harmonics(f, weight, 14, rng)
    phase = 2 * np.pi * np.cumsum(f) / kit.SR
    voice += 0.05 * rms_unit(butter(noise(n, rng), "lowpass", 40.0, 2)) * np.sin(2 * phase)  # a little grain, not a pure tone
    env = (1.0 - np.exp(-t / 0.07)) * contour([(0.0, 0.7), (0.35, 1.0), (0.75, 0.8), (0.92, 0.35), (1.0, 0.0)], n)
    return echo(kit.fade(voice * env, 0.0, 0.05), ((rng.uniform(0.34, 0.42), -9.0), (rng.uniform(0.75, 0.9), -15.0)), 1200.0, rng)


GIANT = (
    # (mid layer's pitch contour in semitones, its seconds): a rise and settle, two notes, a long fall
    ([(0.0, 0.0), (0.4, 7.0), (0.75, 5.0), (1.0, 4.0)], 1.7),
    ([(0.0, 0.0), (0.25, 3.0), (0.45, 2.0), (0.7, 7.0), (1.0, 5.0)], 2.0),
    ([(0.0, 3.0), (0.3, 5.0), (1.0, -2.0)], 1.8),
)


def giant(rng: np.random.Generator, take: int) -> np.ndarray:
    """A giant's call in Jurassic Park's three layers, made gentle: a smooth low moan
    (75-95 Hz, heard through its harmonics), a gliding song two octaves up with a
    shimmer of a second voice a few cents away and one bell-like partial, and a short
    soft edge where the song starts. No roughness, so no growl."""
    points, song_len = GIANT[take % len(GIANT)]
    length = song_len + 0.6
    n = samples(length)
    t = times(n)
    low_f = rng.uniform(75.0, 95.0) * 2.0 ** (contour([(0.0, 0.0), (0.5, -1.0), (1.0, -2.5)], n) / 12.0)
    # few harmonics, falling fast: a dense stack on 80 Hz would read as a buzz
    low_amps = (0.45, 1.0, 0.85, 0.55, 0.3, 0.15, 0.07)
    low = harmonics(low_f, lambda k, fk: low_amps[k - 1], len(low_amps), rng)
    low *= (1.0 - np.exp(-t / 0.025)) * contour([(0.0, 0.8), (0.3, 1.0), (0.8, 0.7), (1.0, 0.0)], n)
    start = rng.uniform(0.12, 0.22)
    m = samples(song_len)
    song_f = low_f[0] * rng.choice((4.0, 6.0)) * 2.0 ** (contour(points, m) / 12.0)
    song_f *= 2.0 ** (0.15 / 12.0 * np.sin(2 * np.pi * rng.uniform(1.6, 2.4) * times(m)))
    amps = (1.0, 0.45, 0.2, 0.08)
    song = harmonics(song_f, lambda k, fk: amps[k - 1], 4, rng)
    song += 0.5 * harmonics(song_f * kit.semis(0.05), lambda k, fk: amps[k - 1], 4, rng)
    song += 0.06 * np.sin(2 * np.pi * np.cumsum(song_f * 2.76) / kit.SR)
    song *= attack_decay(m, 0.12, song_len * 0.7)
    song = kit.fade(song, 0.0, 0.2)
    e = samples(0.2)
    edge_f = kit.sweep_freq(song_f[0] * 3.0, song_f[0] * 4.0, e)
    edge = np.sin(2 * np.pi * np.cumsum(edge_f) / kit.SR) + 0.5 * rms_unit(band(e, rng, 1500.0, 3500.0)) * 0.3
    edge *= attack_decay(e, 0.012, 0.05)
    out = np.zeros(n)
    place(out, unit(low), 0.0, 0.75)
    place(out, unit(song), start)
    place(out, unit(edge), start, 0.16)
    return echo(out, ((rng.uniform(0.3, 0.36), -10.0), (rng.uniform(0.7, 0.8), -16.0)), 1400.0, rng)


def sleeper(rng: np.random.Generator, take: int) -> np.ndarray:
    """Cthulhu asleep: one slow swell every 6 s, rising for about 4 s and ebbing for 2,
    of a deep open hum in C and G (in key with the Abyss's C Phrygian song) over a low
    surge of water. Continuous, toneful and without hiss, so it never reads as breath."""
    length = 6.0
    n = samples(length)
    t = times(n)
    u = t / (n / kit.SR)
    warp = u - 0.1 * np.sin(2 * np.pi * u)  # a slower rise than fall, still periodic
    swell = 0.5 - 0.5 * np.cos(2 * np.pi * warp)
    hum = np.zeros(n)
    # C3, G3, C4, G4, C5, G5, with the upper ones brightening at the top of the swell
    for f, w, bright in ((130.8, 0.2, 0.0), (196.0, 0.3, 0.0), (261.6, 0.8, 0.15), (392.0, 0.85, 0.3), (523.3, 0.5, 0.45), (784.0, 0.14, 0.6)):
        phase, _ = loop_phase(n, f, ((1, 0.002, rng.uniform(0, 6.3)),))
        hum += w * (1.0 - bright + bright * swell) * np.sin(phase + rng.uniform(0, 6.3))
    hum *= 0.62 + 0.38 * swell**1.2  # about 5 dB of swell: felt, but never gone
    m = n + samples(CROSSFADE)
    tm = times(m) % (n / kit.SR)
    um = tm / (n / kit.SR)
    swell_m = 0.5 - 0.5 * np.cos(2 * np.pi * (um - 0.1 * np.sin(2 * np.pi * um)))
    surge = band(m, rng, 200.0, 600.0) * (0.55 + 0.45 * swell_m**1.3)
    return rms_unit(hum) + 0.45 * rms_unit(fxspec.loopify(surge))


# Crabs and divers ----------------------------------------------------------------------


def chitin_tick(rng: np.random.Generator, f: float, ring_s: float = 0.0008) -> np.ndarray:
    """One dry tick of a hard shell on rock: a sharp impulse through two small modes,
    gone within 4 ms."""
    body = kit.modes([Mode(f, rng.uniform(0.5, 1.0) * ring_s, 1.0), Mode(f * rng.uniform(1.5, 1.8), 0.4 * ring_s, 0.5)], 0.004, rng)
    m = samples(0.0004)
    # the impulse kept to about 1-6 kHz: broadband, it spread each tick from 60 Hz to 16 kHz
    edge = butter(np.concatenate([noise(m, rng) * decay(m, 0.00012), np.zeros(samples(0.002))]), "bandpass", (1000.0, 6000.0), 2)
    place(body, unit(edge), 0.0, 0.6)
    return kit.fade(body, 0.0001, 0.001)


def crab(rng: np.random.Generator, take: int) -> np.ndarray:
    """A crab walking: about half a second of fast dry ticks at 1.5-4 kHz, 8-20 a
    second, legs landing in ones and twos."""
    rate = rng.uniform(8.0, 20.0)
    out = np.zeros(samples(0.56))
    at, k = 0.0, 0
    while at < 0.5:
        place(out, chitin_tick(rng, rng.uniform(1500.0, 4000.0)), at, 1.0 if k == 0 else lognormal_clip(rng, 0.35, 1.3))
        if rng.random() < 0.3:  # a second leg just after
            place(out, chitin_tick(rng, rng.uniform(1500.0, 4000.0)), at + rng.uniform(0.008, 0.02), rng.uniform(0.4, 0.8))
        at += rng.uniform(0.5, 1.5) / rate
        k += 1
    return out


def crab_rasp(rng: np.random.Generator, take: int) -> np.ndarray:
    """A threatened crab rubbing its file: ticks at 50-100 a second for 200-400 ms,
    timing loose enough that it rasps rather than hums. The second take strokes twice."""
    strokes = (rng.uniform(0.22, 0.38),) if take == 0 else (rng.uniform(0.16, 0.2), rng.uniform(0.11, 0.15))
    f_file = rng.uniform(1500.0, 2500.0)  # the low end of the walk's ticks: it lasts long enough to grate if bright
    out = np.zeros(samples(0.5))
    at = 0.0
    for length in strokes:
        rates = [(0.0, rng.uniform(50.0, 65.0)), (0.5, rng.uniform(80.0, 100.0)), (1.0, rng.uniform(55.0, 75.0))]
        n = samples(length)
        rate = contour(rates, n)
        env = contour([(0.0, 0.6), (0.12, 1.0), (0.6, 0.9), (1.0, 0.25)], n)
        x = 0.0
        while x < length:
            i = min(n - 1, samples(x) if x > 0 else 0)
            place(out, chitin_tick(rng, f_file * rng.uniform(0.92, 1.08), 0.0012), at + x, env[i] * rng.uniform(0.7, 1.0))
            x += rng.uniform(0.85, 1.15) / rate[i]
        scrape = band(n, rng, 1200.0, 4000.0) * env * 0.02
        place(out, scrape, at)
        at += length + rng.uniform(0.03, 0.05)
    return out


def diver(rng: np.random.Generator, take: int) -> np.ndarray:
    """A regulator's exhale: 20-40 bubbles at 300 Hz-2 kHz over 1-1.5 s, the bigger ones
    louder, thickest as the valve opens, over the soft burble of the stream. No breath."""
    length = rng.uniform(1.0, 1.5)
    count = int(rng.integers(20, 41))
    times_ = np.concatenate([[0.0], length * rng.beta(1.2, 1.8, count - 1)])
    out = np.zeros(samples(length + 0.4))
    for at in times_:
        f0 = float(np.clip(np.exp(rng.normal(np.log(650.0), 0.5)), 300.0, 2000.0))
        amp = (f0 / 650.0) ** -0.4 * lognormal_clip(rng, 0.3, 1.8) * (1.0 - 0.45 * at / length)
        place(out, kit.bubble(f0, rng, amp=amp * (1.3 if at == 0.0 else 1.0)), float(at))
    n = samples(length)
    burble = band(n, rng, 250.0, 900.0) * bt.flicker(n, 60.0, (0.004, 0.01), rng) * attack_decay(n, 0.02, length * 0.5)
    place(out, unit(burble) * np.max(np.abs(out)), 0.0, 0.12)
    return out


# Boats and aircraft --------------------------------------------------------------------


def outboard(rng: np.random.Generator, take: int) -> np.ndarray:
    """A small outboard heard underwater: its blade-rate tone (3,000 rpm x 3 blades =
    150 Hz) and four harmonics, wavering a little, a churn of low noise pulsing at the
    shaft's 50 Hz, and a faint cavitation fizz. Low and soft: no whine."""
    length = 3.0
    n = samples(length)
    phase, f0 = loop_phase(n, 150.0, ((1, 0.004, rng.uniform(0, 6.3)), (3, 0.002, rng.uniform(0, 6.3))))
    t = times(n)
    shaft = f0 / 3.0
    tone = np.zeros(n)
    for k, w in enumerate((0.4, 1.0, 0.6, 0.3, 0.15), start=1):
        m = int(rng.integers(1, 4))
        tone += w * (1.0 + 0.15 * np.sin(2 * np.pi * m * t / (n / kit.SR) + rng.uniform(0, 6.3))) * np.sin(k * phase + rng.uniform(0, 6.3))
    tone *= 1.0 + 0.1 * np.sin(2 * np.pi * shaft * t)
    mlen = n + samples(CROSSFADE)
    tm = times(mlen)
    pulse = np.abs(np.sin(np.pi * shaft * tm))
    churn = band(mlen, rng, 200.0, 1400.0) * (0.7 + 0.3 * pulse)
    fizz = band(mlen, rng, 1000.0, 3000.0) * (0.5 + 0.5 * pulse**2)
    noise_part = fxspec.loopify(0.45 * rms_unit(churn) + 0.12 * rms_unit(fizz))
    return rms_unit(tone) + noise_part


def bar_knock(rng: np.random.Generator, f: float, length: float = 0.5) -> np.ndarray:
    """Steel bars knocked: two bars' free-free modes (1, 2.76, 5.40, 8.93 times their
    lowest), struck dull, as through water."""
    parts = []
    for f1, g in ((f, 1.0), (f * rng.uniform(1.08, 1.2), 0.6)):
        for r, a, tau in ((1.0, 1.0, 0.18), (2.76, 0.6, 0.09), (5.40, 0.3, 0.045), (8.93, 0.12, 0.025)):
            parts.append(Mode(f1 * r * rng.uniform(0.99, 1.01), tau, g * a))
    out = kit.modes(parts, length, rng)
    m = samples(0.01)
    place(out, unit(butter(noise(m, rng), "lowpass", 1500.0, 2) * decay(m, 0.004)) * np.max(np.abs(out)), 0.0, 0.5)
    return butter(out, "lowpass", 5000.0, 2)


def cable_creak(rng: np.random.Generator, length: float) -> np.ndarray:
    """A cable creaking on its davit: stick-slip impulses through wooden resonances at
    300-1,500 Hz."""
    rates = [(0.0, rng.uniform(25.0, 40.0)), (rng.uniform(0.35, 0.6), rng.uniform(70.0, 110.0)), (1.0, rng.uniform(30.0, 50.0))]
    x = stick_slip(rng, length, rates, 0.25, [(0.0, 0.45), (0.3, 1.0), (0.75, 0.8), (1.0, 0.0)])
    f1 = rng.uniform(300.0, 420.0)
    y = ring(x, [f1, f1 * 2.13, f1 * 3.4, f1 * 4.7], [14.0, 18.0, 22.0, 25.0], [1.0, 0.7, 0.45, 0.25])
    return kit.fade(y, 0.0003, 0.05)


def cage_creak(rng: np.random.Generator, take: int) -> np.ndarray:
    """The cage boat riding the swell: its cable creaking, and the steel cage knocking
    and knocking again on the rebound. Synthetic: modal steel and wood, no recording."""
    out = np.zeros(samples(2.4))
    f = rng.uniform(280.0, 360.0)

    def knock(at: float, gain: float) -> None:
        place(out, unit(bar_knock(rng, f)), at, gain)
        place(out, unit(bar_knock(rng, f * rng.uniform(0.97, 1.03))), at + rng.uniform(0.09, 0.16), gain * rng.uniform(0.35, 0.5))

    if take == 0:
        knock(0.0, 1.0)
        place(out, unit(cable_creak(rng, rng.uniform(0.8, 1.0))), rng.uniform(0.25, 0.35), 0.7)
    elif take == 1:
        place(out, unit(cable_creak(rng, rng.uniform(1.0, 1.2))), 0.0, 0.7)
        knock(rng.uniform(0.6, 0.8), 1.0)
    else:
        place(out, unit(cable_creak(rng, 0.7)), 0.0, 0.7)
        place(out, unit(cable_creak(rng, 0.5)), rng.uniform(0.8, 0.9), 0.55)
        knock(rng.uniform(1.15, 1.3), 0.55)
    return out


def heli(rng: np.random.Generator, take: int) -> np.ndarray:
    """A helicopter overhead: two blades passing 11 times a second, each a low thump and
    a blade slap of noise at 350 Hz-2.2 kHz, the two blades a little unequal, over the
    rotor's wash. No turbine whine."""
    length = 3.0
    n = samples(length)
    rate = round(11.0 * length) / length
    passes = np.zeros(n)
    for k in range(int(round(rate * length))):
        m = samples(0.08)
        tt = times(m)
        fth = 95.0 * rng.uniform(0.98, 1.02)
        # the thump's weight is in its 2nd-4th harmonics, which a phone plays
        thump = sum(a * np.sin(2 * np.pi * k2 * fth * tt) for k2, a in ((1, 0.45), (2, 0.85), (3, 1.0), (4, 0.6), (5, 0.3)))
        thump *= attack_decay(m, 0.003, 0.02)
        slap = band(m, rng, 350.0, 2200.0) * attack_decay(m, 0.002, 0.012)
        event = 0.7 * unit(thump) + 0.75 * unit(slap)
        # half a pass in, so the loop's ends both fall between slaps
        wrap(passes, event, (k + 0.5) / rate + rng.normal(0.0, 0.0012), (1.0 if k % 2 == 0 else 0.82) * db(rng.normal(0.0, 0.5)))
    mlen = n + samples(CROSSFADE)
    tm = times(mlen)
    wash = band(mlen, rng, 120.0, 900.0) * (0.75 + 0.25 * np.cos(np.pi * rate * tm) ** 2)
    return unit(passes) + 0.3 * unit(fxspec.loopify(wash))


def comb(x: np.ndarray, delay: np.ndarray, depth: float) -> np.ndarray:
    """The ground's reflection under a passing plane: a delayed copy whose delay moves,
    sweeping notches through the roar."""
    idx = np.arange(len(x)) - delay * kit.SR
    return x + depth * np.interp(idx, np.arange(len(x)), x, left=0.0)


def flyover(rng: np.random.Generator, length: float, peak_at: float, rise_db: float, fall_db: float, f_near: float,
            f_far: float, width: float, top: float, delays: tuple[float, float, float], depth: float) -> np.ndarray:
    """A plane passing: a broad roar swelling to `peak_at` and ebbing, its centre falling
    from `f_near` to `f_far` through the pass (Doppler), rolled off above `top` by the
    air, and the ground's reflection sweeping notches through it."""
    n = samples(length)
    tp = peak_at * length

    def gain(f: np.ndarray, t: np.ndarray) -> np.ndarray:
        before = rise_db * (1.0 - np.clip(t / tp, 0, 1) ** 1.6)
        after = fall_db * np.clip((t - tp) / (length - tp), 0, 1) ** 1.3
        level = 10.0 ** (-np.where(t < tp, before, after) / 20.0)
        centre = f_far + (f_near - f_far) * (1.0 - 1.0 / (1.0 + np.exp(-(t - tp) / 0.18)))
        return level * octave_hump(f, centre, width) / np.sqrt(1.0 + (f / top) ** 4)

    roar = shaped(n, rng, gain)
    d0, d1, d2 = delays
    delay = contour([(0.0, d0), (peak_at, d1), (1.0, d2)], n) / 1000.0
    return kit.fade(comb(roar, delay, depth), 0.002, 0.35)


def jet(rng: np.random.Generator, take: int) -> np.ndarray:
    """A fighter jet passing far off: a roar rising for about 2 s and falling for 1.5,
    dropping in pitch as it passes, with the ground's reflection sweeping through it."""
    return flyover(rng, rng.uniform(3.4, 3.8), rng.uniform(0.55, 0.62), 26.0, 30.0, 1100.0, 560.0, 1.3, 2500.0,
                   (rng.uniform(3.0, 4.0), 0.8, rng.uniform(2.5, 3.5)), 0.55)


def airliner(rng: np.random.Generator, take: int) -> np.ndarray:
    """An airliner very high up: a soft, smooth rumble over 4 s, barely shifting."""
    return flyover(rng, 3.9, 0.5, 22.0, 24.0, 620.0, 500.0, 1.1, 1500.0, (6.0, 2.0, 5.0), 0.35)


def ship(rng: np.random.Generator, take: int) -> np.ndarray:
    """A big ship far off, underwater: a machinery hum at 110 Hz with harmonics to
    550 Hz, a low rumble throbbing at its five-bladed propeller's 8 Hz, and a soft
    cavitation fizz on each blade. No 1-2 Hz shaft pulse, which would read as a
    heartbeat."""
    length = 4.0
    n = samples(length)
    t = times(n)
    phase, f0 = loop_phase(n, 110.0, ((1, 0.002, rng.uniform(0, 6.3)),))
    blade = 8.0
    tone = np.zeros(n)
    for k, w in enumerate((0.2, 0.6, 1.0, 0.75, 0.4), start=1):
        m = int(rng.integers(1, 3))
        tone += w * (1.0 + 0.12 * np.sin(2 * np.pi * m * t / (n / kit.SR) + rng.uniform(0, 6.3))) * np.sin(k * phase + rng.uniform(0, 6.3))
    tone *= 1.0 + 0.15 * np.sin(2 * np.pi * blade * t)
    mlen = n + samples(CROSSFADE)
    tm = times(mlen)
    rumble = band(mlen, rng, 130.0, 550.0) * (0.55 + 0.45 * np.abs(np.sin(np.pi * blade * tm)) ** 2)
    fizz = band(mlen, rng, 700.0, 2500.0) * (0.3 + 0.7 * np.abs(np.sin(np.pi * blade * tm + 0.3)) ** 3)
    return rms_unit(tone) + fxspec.loopify(0.7 * rms_unit(rumble) + 0.2 * rms_unit(fizz))


def electric(rng: np.random.Generator, take: int) -> np.ndarray:
    """An eel or volt jelly charged: a faint low crackle of discharges at 250 Hz-1.8 kHz,
    in little clusters and singles, over a softer fizz. Never a hum or a high buzz."""
    length = 3.0
    n = samples(length)
    crack = np.zeros(n)

    def spark(gain: float, at: float) -> None:
        m = samples(rng.uniform(0.0003, 0.0015))
        x = np.concatenate([noise(m, rng) * decay(m, rng.uniform(0.0003, 0.0008)), np.zeros(samples(0.015))])
        wrap(crack, unit(butter(butter(x, "bandpass", (220.0, 1400.0), 3), "lowpass", 2000.0, 2)), at, gain)

    # clusters about every 0.11 s on a jittered grid, not at random, so no 400 ms runs
    # louder or emptier than the next
    count = int(round(9 * length))
    for c in range(count):
        level = lognormal_clip(rng, 0.2, 1.3)
        x = (c + rng.uniform(0.1, 0.9)) * length / count
        for _ in range(int(rng.integers(2, 6))):
            spark(level * rng.uniform(0.4, 1.0), x)
            x += rng.uniform(0.003, 0.025)
    for at in rng.uniform(0.0, length, int(20 * length)):
        spark(rng.uniform(0.25, 0.5), float(at))
    mlen = n + samples(CROSSFADE)
    fizz = band(mlen, rng, 300.0, 1400.0) * (0.25 + bt.flicker(mlen, 80.0, (0.002, 0.006), rng))
    return unit(crack) + 0.25 * unit(fxspec.loopify(fizz))


def chain(rng: np.random.Generator, take: int) -> np.ndarray:
    """A sea mine's chain shifting in the current: links grinding in slow stick-slip
    through ringing steel modes, and a link or two clinking. Synthetic."""
    length = rng.uniform(0.6, 1.2)
    rates = [(0.0, rng.uniform(15.0, 22.0)), (rng.uniform(0.3, 0.6), rng.uniform(35.0, 50.0)), (1.0, rng.uniform(20.0, 30.0))]
    x = stick_slip(rng, length, rates, 0.35, [(0.0, 0.5), (0.35, 1.0), (0.8, 0.7), (1.0, 0.0)])
    f1 = rng.uniform(600.0, 900.0)
    # Q 30-40: enough ring to be steel, not so much that the links hold a chord
    grind = ring(x, [rng.uniform(300.0, 400.0), f1, f1 * 1.52, f1 * 2.31, f1 * 3.1], [10.0, 30.0, 35.0, 40.0, 40.0], [0.5, 1.0, 0.6, 0.4, 0.25])
    out = np.zeros(samples(length + 0.4))
    place(out, unit(grind), 0.0, 0.8)
    for _ in range(int(rng.integers(1, 3))):
        fc = rng.uniform(1100.0, 1600.0)
        clink = kit.modes([Mode(fc, 0.06, 1.0), Mode(fc * 2.6, 0.03, 0.5), Mode(fc * 4.4, 0.015, 0.25)], 0.3, rng)
        place(out, unit(clink), rng.uniform(0.1, length), rng.uniform(0.35, 0.55))
    return butter(out, "lowpass", 4500.0, 2)


# The sea itself ------------------------------------------------------------------------


def rogue(rng: np.random.Generator, take: int) -> np.ndarray:
    """A rogue wave coming: 2.4 s of water rising, the roar swelling 24 dB and opening
    from 350 Hz to 2.5 kHz, churning and bubbling more and more, then drawing off in
    0.4 s just before it lands."""
    length, rise = 2.8, 2.4
    n = samples(length)
    t = times(n)

    def level_db(tt: np.ndarray) -> np.ndarray:
        up = -24.0 + 24.0 * np.clip(tt / rise, 0, 1) ** 1.8
        return np.where(tt < rise, up, -40.0 * np.clip((tt - rise) / (length - rise), 0, 1))

    def gain(f: np.ndarray, tt: np.ndarray) -> np.ndarray:
        fc = 350.0 * (2500.0 / 350.0) ** (np.clip(tt / rise, 0, 1) ** 1.2)
        return 10.0 ** (level_db(tt) / 20.0) / np.sqrt(1.0 + (f / fc) ** 4) / np.sqrt(1.0 + (60.0 / np.maximum(f, 1.0)) ** 4)

    rush = shaped(n, rng, gain)
    lev = 10.0 ** (level_db(t) / 20.0)
    churn = band(n, rng, 150.0, 700.0) * (0.3 + bt.flicker(n, 30.0, (0.01, 0.03), rng)) * lev
    fizz = np.zeros(n + samples(0.3))
    at = 0.0
    while at < length - 0.1:
        k = min(n - 1, samples(at))
        f0 = float(np.exp(rng.uniform(np.log(500.0), np.log(2500.0))))
        place(fizz, kit.bubble(f0, rng, amp=lev[k] * float(rng.lognormal(0, 0.4))), at)
        at += rng.exponential(1.0 / (20.0 + 230.0 * min(at / rise, 1.0)))
    out = rms_unit(rush) + 0.5 * rms_unit(churn) + 0.35 * rms_unit(fizz[:n])
    return kit.fade(out, 0.002, 0.1)


def bed_under(rng: np.random.Generator, take: int) -> np.ndarray:
    """The lagoon from under water: a faint low bed at 160-650 Hz, soft surface fizz
    from above (high-passed at 2 kHz, 20 dB down, flickering, swelling once a loop) and
    light, sparse shrimp crackle at 2-5 kHz, kept quiet and impulsive."""
    length = 7.0
    n = samples(length + CROSSFADE)
    t = times(n)
    low = band(n, rng, 160.0, 650.0) * (1.0 + 0.12 * np.sin(2 * np.pi * t / 3.5 + rng.uniform(0, 6.3)))
    fizz = butter(butter(noise(n, rng), "highpass", 2000.0, 2), "lowpass", 6000.0, 1)
    fizz *= (0.3 + bt.flicker(n, 300.0, (0.0008, 0.002), rng)) * 10.0 ** ((-6.0 + 6.0 * (0.5 - 0.5 * np.cos(2 * np.pi * t / length))) / 20.0)
    crackle = np.zeros(n)
    for at in rng.uniform(0.0, length + CROSSFADE, int(70 * (length + CROSSFADE))):
        m = samples(rng.uniform(0.0002, 0.001))
        place(crackle, noise(m, rng) * decay(m, 0.0003), float(at), db(rng.uniform(-20.0, 0.0)))
    crackle = butter(crackle, "bandpass", (2000.0, 5000.0), 2)
    return fxspec.loopify(rms_unit(low) + db(-20.0) * rms_unit(fizz) + db(-16.0) * rms_unit(crackle))


def bed_air(rng: np.random.Generator, take: int) -> np.ndarray:
    """The surface from above: two waves a loop (about 3.4 and 3.6 s), each a swell of
    noise low-passed near 1.5 kHz that builds slowly and falls away, never to silence,
    with a soft fizz where it breaks."""
    length = 7.0
    n = samples(length + CROSSFADE)
    split = rng.uniform(3.2, 3.6)

    peak_u = 0.5 ** (1 / 1.4)  # where sin(pi u^1.4)^2 tops out: late, so a wave builds slowly
    crests = (split * peak_u, split + (length - split) * peak_u)

    def height(tt: np.ndarray) -> np.ndarray:
        tm = tt % length
        a = np.where(tm < split, 0.0, split)
        b = np.where(tm < split, split, length)
        return np.sin(np.pi * ((tm - a) / (b - a)) ** 1.4) ** 2

    def gain(f: np.ndarray, tt: np.ndarray) -> np.ndarray:
        s = height(tt)
        fc = 1000.0 + 500.0 * s
        # a few dB between trough and crest: the waves are heard, but it stays a bed
        return (0.6 + 0.4 * s) / np.sqrt(1.0 + (f / fc) ** 4) / np.sqrt(1.0 + (60.0 / np.maximum(f, 1.0)) ** 4)

    swell = shaped(n, rng, gain)
    t = times(n)
    breaking = np.zeros(n)
    for c in crests:
        for shift in (-length, 0.0, length):  # each crest's fizz, wrapped so the loop has no step
            since = t - (c + shift)
            breaking += np.where(since < 0, np.exp(-((since / 0.15) ** 2)), np.exp(-np.maximum(since, 0) / 0.6))
    fizz = band(n, rng, 1200.0, 4500.0) * (0.3 + bt.flicker(n, 350.0, (0.001, 0.003), rng)) * breaking
    return fxspec.loopify(rms_unit(swell) + db(-15.0) * rms_unit(fizz))


def bubble(rng: np.random.Generator, take: int) -> np.ndarray:
    """A sprinkle under water: one soft bubble, or two (odd takes), at 450 Hz-1.3 kHz."""
    out = np.zeros(samples(0.45))
    f0 = float(np.exp(rng.uniform(np.log(450.0), np.log(1300.0))))
    place(out, kit.bubble(f0, rng), 0.0)
    if take % 2 == 1:
        place(out, kit.bubble(f0 * rng.uniform(0.75, 1.35), rng), rng.uniform(0.05, 0.16), rng.uniform(0.45, 0.8))
    return out


def crackle(rng: np.random.Generator, take: int) -> np.ndarray:
    """A sprinkle: half a second or so of snapping shrimp, sparse clicks band-passed at
    2-5 kHz over a 20 dB range, swelling and thinning out."""
    length = rng.uniform(0.4, 0.8)
    rate = rng.uniform(80.0, 140.0)
    out = np.zeros(samples(length + 0.02))
    m = samples(0.0006)
    place(out, noise(m, rng) * decay(m, 0.0003), 0.0, 0.4)
    for at in np.sort(rng.uniform(0.0, length, int(rate * length))):
        k = samples(rng.uniform(0.0002, 0.001))
        shape = np.sin(np.pi * at / length) ** 0.7
        place(out, noise(k, rng) * decay(k, 0.0003), float(at), shape * db(rng.uniform(-20.0, 0.0)))
    return butter(out, "bandpass", (2000.0, 5000.0), 2)


def far(rng: np.random.Generator, take: int) -> np.ndarray:
    """A sprinkle from far off: something settling with a low knock (takes 0 and 2,
    the last knocking twice) or a hull groaning (take 1), each with long sparse echoes.
    Synthetic: modal wood and metal."""
    if take == 1:
        length = rng.uniform(1.6, 2.2)
        n = samples(length)
        t = times(n)
        f = rng.uniform(95.0, 120.0) * 2.0 ** (contour([(0.0, 0.0), (0.4, -0.8), (1.0, -2.5)], n) / 12.0)
        phase = 2 * np.pi * np.cumsum(f) / kit.SR
        groan = np.zeros(n)
        # slightly inharmonic, as a plate's partials are; the weight is at 300-600 Hz for phones
        for r, a in ((1.0, 0.2), (2.02, 0.5), (2.95, 0.9), (4.1, 1.0), (5.2, 0.6), (6.3, 0.3)):
            groan += a * np.sin(r * phase + rng.uniform(0, 6.3))
        grain = 1.0 + 0.06 * rms_unit(butter(noise(n, rng), "lowpass", 25.0, 2))
        groan *= grain * (1.0 - np.exp(-t / 0.1)) * contour([(0.0, 0.6), (0.4, 1.0), (0.85, 0.6), (1.0, 0.0)], n)
        groan = butter(groan, "lowpass", 900.0, 2)
        return echo(groan, ((rng.uniform(0.32, 0.38), -9.0), (rng.uniform(0.75, 0.85), -15.0)), 700.0, rng)
    out = np.zeros(samples(0.6))
    hits = ((0.0, 1.0),) if take == 0 else ((0.0, 1.0), (rng.uniform(0.18, 0.3), 0.5))
    for at, g in hits:
        f1 = rng.uniform(170.0, 230.0)
        # short, inharmonic modes and a noisy thud, so it's a dull knock, not a note
        knock = kit.modes([Mode(f1, 0.06, 0.4), Mode(f1 * 2.17, 0.045, 1.0), Mode(f1 * 3.46, 0.03, 0.8), Mode(f1 * 5.1, 0.02, 0.45)], 0.3, rng)
        m = samples(0.03)
        thud = svf(noise(m, rng) * decay(m, 0.008), rng.uniform(300.0, 450.0), 1.5)
        place(knock, unit(thud) * np.max(np.abs(knock)), 0.0, 0.8)
        place(out, unit(knock), at, g)
    out = butter(out, "lowpass", 1500.0, 2)
    return echo(out, ((rng.uniform(0.26, 0.3), -12.0), (rng.uniform(0.58, 0.66), -17.0), (rng.uniform(0.95, 1.05), -23.0)), 1000.0, rng)


# The effects ---------------------------------------------------------------------------

ABOVE = ("above",)

EFFECTS: list[Effect] = [
    Effect("world.school", school, "Fish schools nearby: soft fin flutters and little bubble clusters, no voice per fish; two to four emitters near the camera loop it, louder where schools are dense.",
           loop=True, level=-40.0, voices=3, space="world", reach=60.0),
    Effect("world.scatter", scatter, "A school scattering from a shark: a burst of small fin swishes over 300 ms and a rush of bubbles.",
           takes=3, level=-32.0, voices=3, gap=0.2, space="world", reach=100.0),
    Effect("world.people_scatter", people_scatter, "Swimmers fleeing: splashy paddling and bubbles, no voice; the splashes are traced from a CC0 sponge-in-water recording.",
           takes=3, level=-34.0, voices=2, space="world", reach=100.0),
    Effect("world.gulls_scatter", gulls_scatter, "Resting gulls taking off from the water: their feet pattering, then four to six feathery wing flaps, with no calls; above water only.",
           takes=2, level=-34.0, voices=2, space="world", reach=100.0, tags=ABOVE),
    Effect("world.flee", flee, "A wounded fish dashing away: a quick swish and a few bubbles.",
           takes=3, level=-36.0, voices=2, space="world", reach=80.0),
    Effect("world.orca", orca, "An orca nearby on the open shelf: a few soft clicks and one gliding whistle pitched down into 500 Hz-2 kHz, with faint echoes.",
           takes=3, level=-34.0, voices=1, space="world", reach=200.0),
    Effect("world.cachalot", cachalot, "A cachalot in open water: a slow, regular train of low-passed clicks, like knocks carrying from far away.",
           takes=2, level=-36.0, voices=1, space="world", reach=250.0),
    Effect("world.whale", whale, "Moby or a big whale in the deep: a slow humpback-like moan, gliding a few semitones, moved up so a phone plays it, with long sparse echoes.",
           takes=3, level=-36.0, voices=2, space="world", reach=300.0),
    Effect("world.giant", giant, "A giant or monster calling: a low moan, a gliding song over it and a short soft edge, alien but friendly, never a growl.",
           takes=3, level=-34.0, voices=2, space="world", reach=250.0),
    Effect("world.sleeper", sleeper, "Cthulhu asleep on the Abyss floor: one slow, deep swell every 6 s of a hum in C and G over a low surge, never breath.",
           loop=True, level=-38.0, voices=1, space="world", reach=150.0),
    Effect("world.crab", crab, "A crab walking on the seabed: half a second of fast, dry ticks.",
           takes=3, level=-42.0, voices=3, space="world", reach=50.0),
    Effect("world.crab_rasp", crab_rasp, "A threatened crab's rasp: a quick run of ticks as it rubs its shell, once or twice.",
           takes=2, level=-36.0, voices=2, space="world", reach=60.0),
    Effect("world.diver", diver, "A diver breathing out every 4-6 s: a burst of regulator bubbles, with no breathing.",
           takes=3, level=-38.0, voices=2, space="world", reach=80.0),
    Effect("world.outboard", outboard, "A small boat's outboard heard under water, quiet: a low blade-rate thrum with a soft churn, no whine; the game adds Doppler.",
           loop=True, level=-32.0, voices=2, space="world", reach=150.0),
    Effect("world.cage_creak", cage_creak, "The cage tour boat riding the swell: its cable creaking and the steel cage knocking; synthetic, with no recording.",
           takes=3, level=-38.0, voices=1, space="world", reach=100.0),
    Effect("world.heli", heli, "A helicopter overhead: rotor thump with blade slap, no turbine whine; above water only.",
           loop=True, level=-30.0, voices=1, space="world", reach=300.0, tags=ABOVE),
    Effect("world.jet", jet, "A fighter jet passing far off: a roar rising and falling over 3-4 s and dropping in pitch as it goes by; above water only.",
           takes=2, level=-30.0, voices=1, space="world", reach=600.0, tags=ABOVE),
    Effect("world.airliner", airliner, "An airliner very high up, now and then: a far, soft rumble passing over 4 s; above water only.",
           level=-36.0, voices=1, space="world", reach=900.0, tags=ABOVE),
    Effect("world.ship", ship, "A cruise ship or carrier far out, heard under water: a very low propeller drone throbbing with a soft cavitation fizz.",
           loop=True, level=-36.0, voices=1, space="world", reach=500.0),
    Effect("world.electric", electric, "An electric eel or volt jelly within 30 studs: a faint low crackle that warns of it, never a buzz.",
           loop=True, level=-40.0, voices=2, space="world", reach=30.0),
    Effect("world.chain", chain, "A sea mine's chain creaking and clinking in the current; synthetic steel.",
           takes=3, level=-42.0, voices=2, space="world", reach=60.0),
    Effect("world.rogue", rogue, "A rogue wave coming: water surging and rising for 2-3 s before it arrives.",
           level=-30.0, voices=1, space="own"),
    Effect("world.bed_under", bed_under, "The sea under water, for now everywhere (the lagoon's bed): a faint low bed, soft fizz from the surface swelling, and light shrimp crackle.",
           loop=True, level=-40.0, voices=1, space="own"),
    Effect("world.bed_air", bed_air, "The sea from above the water: slow waves of swell with a soft fizz where they break.",
           loop=True, level=-38.0, voices=1, space="own", tags=ABOVE),
    Effect("world.bubble", bubble, "Scattered over the underwater bed every 1-3 s: one or two soft bubbles.",
           takes=5, level=-44.0, voices=2, gap=0.4, space="own"),
    Effect("world.crackle", crackle, "Scattered over the underwater bed: a short patch of snapping-shrimp crackle, kept quiet.",
           takes=4, level=-46.0, voices=2, gap=0.5, space="own"),
    Effect("world.far", far, "Scattered over the underwater bed, rarely: a distant settling knock or a far hull groan, low and soft; synthetic.",
           takes=3, level=-44.0, voices=1, gap=4.0, space="own"),
]


if __name__ == "__main__":
    fxspec.preview(EFFECTS, HERE / "out" / "fx" / "world")
