"""The interface's sounds: soft stud clacks and ticks, and short glass or kalimba notes.

The HUD is "stud glass", Roblox bricks under frosted glass, so its clicks are small
wooden or plastic knocks and its tones are glass or kalimba tines. Every pitched note
is from G major pentatonic (G, A, B, D, E), the notes five of the seven songs share,
and is soft, under 150 ms and nearly a sine, so no harmonics pile up at 2-5 kHz. There
is no buzz, square or sawtooth, nothing like a coin jingle, and spending gets one
neutral thump. The game pitches the whole family up a semitone in the Abyss and four
in Brimstud, so it stays in key there too.

No recordings of wood, plastic, paper or water are on disk, so every material here is
a physical model: a contact pulse striking decaying modes (a free bar's 1 : 2.756 :
5.404 for wood, small high resonances for ABS plastic, a free disc's 1 : 2.33 : 4.11
for a coin), Minnaert bubbles for water, and crinkles over moving air for paper. Each
model's lowest mode is the note, and its other modes die within a few milliseconds.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fxspec  # noqa: E402
import sfxkit as kit  # noqa: E402
from fxspec import Effect  # noqa: E402

# G major pentatonic, as semitones above C: the only pitch classes a UI note may use
PENTATONIC = {"G": 7, "A": 9, "B": 11, "D": 2, "E": 4}
BAR = (2.756, 5.404)  # a free wooden bar's bending modes over its first
DISC = (2.33, 4.11)  # a free disc's (3,0) and (4,0) modes over its (2,0): a coin


def hz(name: str) -> float:
    """A note's frequency, "D5" -> 587.33 Hz, refusing anything outside the set."""
    letter, octave = name[0], int(name[1:])
    if letter not in PENTATONIC:
        raise ValueError(f"{name} isn't in G major pentatonic")
    midi = 12 * (octave + 1) + PENTATONIC[letter]
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


# Pieces -----------------------------------------------------------------------------


def mix(*layers: tuple[np.ndarray, float, float]) -> np.ndarray:
    """Sounds placed at times in seconds with gains: (sound, at, gain)."""
    end = max((kit.samples(at) if at > 0 else 0) + len(x) for x, at, _ in layers)
    out = np.zeros(end)
    for x, at, gain in layers:
        kit.place(out, x, at, gain)
    return out


def ending(x: np.ndarray, share: float = 0.3) -> np.ndarray:
    """A raised-cosine fade over the last `share` of a sound, so it ends at exactly zero."""
    y = x.copy()
    m = max(2, int(len(y) * share))
    y[len(y) - m :] *= 0.5 + 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, m))
    return y


def swell(n: int, attack: float, tau: float, lead: float = 0.15) -> np.ndarray:
    """An envelope that opens at `lead` within a millisecond (so the sound starts on its
    frame), rises to 1 over `attack` and then falls with time constant `tau`."""
    t = kit.times(n)
    rise = 0.5 - 0.5 * np.cos(np.pi * np.clip(t / attack, 0.0, 1.0))
    env = (lead + (1.0 - lead) * rise) * np.exp(-np.maximum(t - attack, 0.0) / tau)
    k = min(n, kit.samples(0.001))
    env[:k] *= np.linspace(0.0, 1.0, k)
    return env


def tick(rng: np.random.Generator, band: tuple[float, float], length: float = 0.0012, tau: float = 0.0003) -> np.ndarray:
    """A contact click: a fraction of a millisecond of noise in a band, peak 1."""
    n = kit.samples(length)
    x = np.concatenate([kit.noise(n, rng) * kit.decay(n, tau), np.zeros(kit.samples(0.006))])
    return kit.normalise_peak(kit.butter(x, "bandpass", band, 2))


def struck(parts: list[tuple[float, float, float]], length: float, contact: float) -> np.ndarray:
    """Modes (freq, amp, tau) struck by a half-sine contact pulse `contact` seconds long.
    A longer contact is a softer striker: it can't excite modes much above 1/contact."""
    n = kit.samples(length)
    t = kit.times(n)
    ir = np.zeros(n)
    for f, a, tau in parts:
        if 20.0 < f < 0.45 * kit.SR:
            ir += a * np.sin(2.0 * np.pi * f * t) * np.exp(-t / tau)
    m = max(2, kit.samples(contact))
    pulse = np.sin(np.pi * (np.arange(m) + 0.5) / m)
    return signal.fftconvolve(ir, pulse / pulse.sum())[:n]


def wood(
    f: float,
    rng: np.random.Generator,
    length: float = 0.07,
    q: float = 20.0,
    contact: float = 0.0005,
    upper: tuple[float, float] = (0.45, 0.2),
    click: float = 0.12,
) -> np.ndarray:
    """A small wooden knock tuned to `f`: a bar's three bending modes, all with the same
    Q (wood loses about the same share each cycle), so the higher ones die first."""
    parts = [(f, 1.0, q / (np.pi * f))]
    for ratio, amp in zip(BAR, upper):
        g = f * ratio * rng.uniform(0.98, 1.02)
        parts.append((g, amp, q / (np.pi * g)))
    y = kit.normalise_peak(struck(parts, length, contact))
    if click:
        kit.place(y, tick(rng, (900.0, 6000.0)), 0.0, click)
    return ending(y, 0.3)


def snap(rng: np.random.Generator) -> np.ndarray:
    """A stud seating in its socket: a hard, very short contact ringing an ABS brick's
    small high resonances for two or three milliseconds."""
    base = ((2300.0, 1.0, 0.0024), (3350.0, 0.8, 0.0017), (4800.0, 0.55, 0.0012), (6600.0, 0.35, 0.0008))
    parts = [(f * rng.uniform(0.97, 1.03), a, tau) for f, a, tau in base]
    y = kit.normalise_peak(struck(parts, 0.02, 0.00008))
    kit.place(y, tick(rng, (1500.0, 9000.0), 0.0008, 0.0002), 0.0, 0.5)
    return ending(y, 0.4)


def clack(rng: np.random.Generator, body: float, firm: float = 1.0) -> np.ndarray:
    """A stud clack: the snap over the brick's body knocking at an in-key note."""
    knock = wood(body, rng, length=0.1, q=26.0, contact=0.00035, upper=(0.5, 0.3), click=0.0)
    return mix((snap(rng), 0.0, 1.0), (knock, 0.0004, 0.7 * firm))


def knock(f: float, rng: np.random.Generator, length: float = 0.13) -> np.ndarray:
    """A dull low knock on a hollow wooden box: a soft 1 ms contact on a heavily damped
    note with its 2nd and 3rd harmonics (the box), which carry it on a phone, and two
    weak panel modes. No roughness, so it reads as "no" without a buzz."""
    parts = [(f, 0.9, 0.016), (2 * f, 0.8, 0.011), (3 * f, 0.35, 0.007)]
    for ratio, amp in ((2.31, 0.22), (3.7, 0.1)):
        g = f * ratio * rng.uniform(0.98, 1.02)
        parts.append((g, amp, 0.006))
    y = kit.normalise_peak(struck(parts, length, 0.001))
    puff = kit.butter(kit.noise(kit.samples(0.03), rng), "lowpass", 1200.0, 2) * kit.attack_decay(kit.samples(0.03), 0.0005, 0.004)
    kit.place(y, kit.normalise_peak(puff), 0.0, 0.18)
    return ending(y, 0.3)


def tine(
    f: float,
    rng: np.random.Generator,
    length: float = 0.14,
    tau: float = 0.035,
    attack: float = 0.0012,
    pluck: float = 0.05,
    kalimba: bool = True,
    body: float = 0.0,
    scoop: float = 0.0,
) -> np.ndarray:
    """One soft note, ending at exactly `length` (under 150 ms): nearly a sine, with a
    weak octave and double octave that die faster (in key, being the same note). A
    kalimba adds its tine's quick inharmonic plink (6.27 times up, gone in 3 ms) and a
    pluck click; glass has neither. `body` adds the octave below for warmth; `scoop`
    starts that many semitones under the note and slides up onto it in about 30 ms."""
    n = kit.samples(length)
    t = kit.times(n)
    freq = f * kit.semis(-scoop) ** np.exp(-t / 0.01) if scoop else np.full(n, f)
    phase = 2.0 * np.pi * np.cumsum(freq) / kit.SR
    x = np.sin(phase) * kit.attack_decay(n, attack, tau)
    x += 0.10 * np.sin(2 * phase) * kit.attack_decay(n, attack, 0.45 * tau)
    if 4 * f < 9000.0:
        x += 0.03 * np.sin(4 * phase) * kit.attack_decay(n, attack, 0.2 * tau)
    if kalimba and 6.27 * f < 9000.0:
        x += 0.05 * np.sin(6.27 * phase) * kit.attack_decay(n, 0.0006, 0.003)
    if body:
        x += body * np.sin(0.5 * phase) * kit.attack_decay(n, 2 * attack, 1.3 * tau)
    if pluck:
        kit.place(x, tick(rng, (1200.0, 5000.0), 0.0015, 0.0004), 0.0, pluck)
    return ending(x, 0.35)


def swish(
    rng: np.random.Generator, f0: float, f1: float, length: float, q: float, attack: float, lead: float = 0.15
) -> np.ndarray:
    """Air: a noise band sliding from f0 to f1."""
    n = kit.samples(length)
    x = kit.svf(kit.noise(n, rng), kit.sweep_freq(f0, f1, n), q)
    return ending(x * swell(n, attack, 0.3 * length, lead), 0.3)


def tink(f: float, rng: np.random.Generator) -> np.ndarray:
    """A coin landing: a small disc's lowest mode on the note, its two inharmonic
    modes dying within 10 ms, and a soft contact. Sine-like, so nothing like a jingle."""
    parts = [(f, 1.0, 0.022)]
    for ratio, amp, tau in ((DISC[0], 0.22, 0.007), (DISC[1], 0.07, 0.0025)):
        parts.append((f * ratio * rng.uniform(0.985, 1.015), amp, tau))
    y = kit.normalise_peak(struck(parts, 0.11, 0.0002))
    kit.place(y, tick(rng, (2500.0, 8000.0), 0.0008, 0.0002), 0.0, 0.1)
    return ending(y, 0.35)


def bubbles(rng: np.random.Generator, count: int, lo: float, hi: float, start: float, spread: float, amp: float) -> np.ndarray:
    """A scatter of small bubbles from `start`, thinning out over about `spread` s."""
    out = np.zeros(kit.samples(start + 4 * spread + 0.2))
    for _ in range(count):
        at = start + float(rng.gamma(1.5, spread / 1.5))
        f = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
        kit.place(out, kit.bubble(f, rng, rise=0.15, amp=amp * float(rng.lognormal(0.0, 0.4))), at)
    return out


# The sounds ---------------------------------------------------------------------------


def hover(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("G6"), rng, length=0.02, q=12.0, contact=0.0003, upper=(0.25, 0.0), click=0.2)


def press(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("B4"), rng, length=0.07, q=20.0, contact=0.0006)


def tap(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("D5"), rng, length=0.07, q=20.0, contact=0.0006)


def hold(rng: np.random.Generator, take: int) -> np.ndarray:
    """A finger rubbing glass and climbing: two noise bands (the second an octave up)
    rising 650 -> 1600 Hz with a stick-slip flutter, swelling to its end at 0.4 s."""
    length, tail = 0.4, 0.04
    n = kit.samples(length + tail)
    t = kit.times(n)
    f = 650.0 * (1600.0 / 650.0) ** np.clip(t / length, 0.0, 1.0)
    flutter = kit.butter(kit.noise(n, rng), "lowpass", 40.0, 2)
    flutter = 0.72 + 0.28 * flutter / (np.max(np.abs(flutter)) + 1e-12)
    x = kit.svf(kit.noise(n, rng) * flutter, f, 7.0) + 0.28 * kit.svf(kit.noise(n, rng) * flutter, 2.0 * f, 9.0)
    rise = 0.18 + 0.82 * np.clip(t / length, 0.0, 1.0) ** 1.3
    fall = np.where(t > length, 0.5 + 0.5 * np.cos(np.pi * np.clip((t - length) / tail, 0.0, 1.0)), 1.0)
    k = kit.samples(0.002)
    rise[:k] *= np.linspace(0.0, 1.0, k)
    return x * rise * fall


def hold_done(rng: np.random.Generator, take: int) -> np.ndarray:
    return clack(rng, hz("G4"), firm=1.15)


def lift(rng: np.random.Generator, take: int) -> np.ndarray:
    return tine(hz("A5"), rng, length=0.13, tau=0.035, scoop=5.0, pluck=0.04)


def over(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("E6"), rng, length=0.025, q=12.0, contact=0.0003, upper=(0.3, 0.1), click=0.2)


def drop(rng: np.random.Generator, take: int) -> np.ndarray:
    """Click-clack: the stud touching its socket, then 9 ms later snapping home."""
    return mix((snap(rng), 0.0, 0.4), (clack(rng, hz("D5")), 0.009, 1.0))


def refused_swish(rng: np.random.Generator, take: int) -> np.ndarray:
    return swish(rng, 1300.0, 380.0, 0.26, 1.6, 0.05)


def window_open(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix(
        (tine(hz("G4"), rng, length=0.14, tau=0.04, pluck=0.04), 0.0, 1.0),
        (tine(hz("D5"), rng, length=0.14, tau=0.045, pluck=0.04), 0.2, 0.95),
    )


def window_close(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix(
        (tine(hz("D5"), rng, length=0.07, tau=0.018, pluck=0.03), 0.0, 1.0),
        (tine(hz("G4"), rng, length=0.07, tau=0.02, pluck=0.03), 0.05, 0.85),
    )


def pull(rng: np.random.Generator, take: int) -> np.ndarray:
    """A bigger, faster whoosh than the swish: a band falling 1800 -> 280 Hz with a lower
    one under it, as a window flung down pushes air."""
    a = swish(rng, 1800.0, 280.0, 0.34, 1.1, 0.03)
    b = swish(rng, 1100.0, 200.0, 0.34, 1.0, 0.045)
    return a + 0.5 * b


def card(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("E5"), rng, length=0.05, q=16.0, contact=0.0005, upper=(0.35, 0.15), click=0.2)


def yes(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix((tine(hz("D5"), rng), 0.0, 0.9), (tine(hz("G5"), rng), 0.075, 1.0))


def cancel(rng: np.random.Generator, take: int) -> np.ndarray:
    return tine(hz("G4"), rng, length=0.12, tau=0.03, pluck=0.04)


def refuse(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix((knock(hz("G4"), rng), 0.0, 1.0), (knock(hz("E4"), rng), 0.15, 0.9))


def slot(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("G5"), rng, length=0.045, q=16.0, contact=0.0004, upper=(0.4, 0.2), click=0.15)


def sonar(rng: np.random.Generator, take: int) -> np.ndarray:
    """A glass ping on B5 over B4, opening in 4 ms. Its note is down 30 dB by 150 ms;
    a faint tail rings on to 0.26 s, as a ping needs."""
    f = hz("B5")
    n = kit.samples(0.26)
    t = kit.times(n)
    open_ = 0.5 - 0.5 * np.cos(np.pi * np.clip(t / 0.004, 0.0, 1.0))
    env = open_ * (0.8 * np.exp(-t / 0.03) + 0.2 * np.exp(-t / 0.07))
    x = np.sin(2 * np.pi * f * t) * env
    x += 0.4 * np.sin(np.pi * f * t) * open_ * np.exp(-t / 0.045)
    x += 0.05 * np.sin(4 * np.pi * f * t) * open_ * np.exp(-t / 0.015)
    kit.place(x, tick(rng, (2000.0, 7000.0)), 0.0, 0.05)
    return ending(x, 0.3)


def echo(rng: np.random.Generator, take: int) -> np.ndarray:
    """A return: the ping's note with a slower 10 ms opening, smeared over three arrivals
    by the water's paths, and no strike."""
    f = hz("B5")
    n = kit.samples(0.17)
    t = kit.times(n)
    one = np.sin(2 * np.pi * f * t) * kit.attack_decay(n, 0.010, 0.03)
    one += 0.3 * np.sin(np.pi * f * t) * kit.attack_decay(n, 0.012, 0.035)
    one = ending(one, 0.35)
    return mix(
        (one, 0.0, 1.0),
        (one, float(rng.uniform(0.009, 0.014)), float(rng.uniform(0.4, 0.6))),
        (one, float(rng.uniform(0.022, 0.032)), float(rng.uniform(0.2, 0.35))),
    )


def chum(rng: np.random.Generator, take: int) -> np.ndarray:
    """A glug of two or three big bubbles (340-520 Hz, kept above a phone's cutoff) over a
    low slosh, then a scatter of small plops thinning out over half a second."""
    out = np.zeros(kit.samples(0.9))
    at = 0.0
    for k in range(int(rng.integers(2, 4))):
        f = float(rng.uniform(340.0, 520.0))
        kit.place(out, kit.bubble(f, rng, rise=0.25, damping=1.6), at, 1.0 - 0.2 * k)
        at += float(rng.uniform(0.045, 0.07))
    m = kit.samples(0.12)
    slosh = kit.butter(kit.noise(m, rng), "bandpass", (300.0, 900.0), 2) * kit.attack_decay(m, 0.004, 0.03)
    kit.place(out, kit.normalise_peak(slosh), 0.0, 0.35)
    kit.place(out, bubbles(rng, int(rng.integers(7, 11)), 700.0, 1900.0, 0.12, 0.12, 0.3), 0.0)
    return out


def flare(rng: np.random.Generator, take: int) -> np.ndarray:
    """A strike (30 ms of scratch), the flame catching (a soft whump at 250-900 Hz), a hiss
    tilted dark so it stays soft, a thinning crackle and a fizz of small bubbles."""
    length = 0.75
    n = kit.samples(length)
    t = kit.times(n)
    k = kit.samples(0.03)
    grit = (rng.random(k) < 700.0 / kit.SR) * rng.lognormal(0.0, 0.6, k)
    grit = signal.fftconvolve(grit, kit.decay(kit.samples(0.004), 0.0005))[:k]
    scratch = kit.butter(kit.noise(k, rng) * (0.25 + grit), "bandpass", (900.0, 5000.0), 2) * kit.attack_decay(k, 0.002, 0.012)
    m = kit.samples(0.14)
    whump = kit.butter(kit.noise(m, rng), "bandpass", (250.0, 900.0), 2) * kit.attack_decay(m, 0.012, 0.035)
    hiss = kit.butter(kit.butter(kit.noise(n, rng), "highpass", 600.0, 2), "lowpass", 1700.0, 1)
    hiss = ending(hiss * swell(n, 0.06, 0.2, lead=0.0), 0.3)

    def crack(r: np.random.Generator, _: int) -> np.ndarray:
        x = np.concatenate([kit.noise(kit.samples(0.001), r), np.zeros(kit.samples(0.008))])
        fc = float(r.uniform(1000.0, 3200.0))
        y = kit.butter(x, "bandpass", (fc / 1.3, fc * 1.3), 2)
        return kit.normalise_peak(y) * float(r.lognormal(0.0, 0.5))

    crackle = kit.grains(length - 0.08, 26, crack, rng, spread=0.3)
    fizz = bubbles(rng, 18, 1400.0, 3200.0, 0.05, 0.15, 0.2)
    out = mix(
        (kit.normalise_peak(scratch), 0.0, 0.8),
        (kit.normalise_peak(whump), 0.01, 0.55),
        (kit.normalise_peak(hiss), 0.015, 0.4),
        (crackle, 0.05, 0.22),
        (fizz, 0.0, 0.5),
    )
    return ending(out[: kit.samples(length)], 0.25)


def ready(rng: np.random.Generator, take: int) -> np.ndarray:
    return tine(hz("G6"), rng, length=0.09, tau=0.016, attack=0.0006, pluck=0.15, kalimba=False)


def catch(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix(
        (tine(hz("A4"), rng, tau=0.04, attack=0.002, kalimba=False, pluck=0.03), 0.0, 0.9),
        (tine(hz("E5"), rng, tau=0.042, attack=0.002, kalimba=False, pluck=0.03), 0.11, 1.0),
    )


def info(rng: np.random.Generator, take: int) -> np.ndarray:
    return tine(hz("A5"), rng, length=0.145, tau=0.045, attack=0.002, pluck=0.06, kalimba=False, body=0.3)


def warn(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix((knock(hz("E4"), rng), 0.0, 1.0), (knock(hz("E4"), rng), 0.13, 1.0))


def page(rng: np.random.Generator) -> np.ndarray:
    """A page turning: air moving under the sheet (a noise band rising 700 -> 2200 Hz),
    the sheet's fine crinkles over it, and the soft flap as it lands at 0.11 s."""
    length = 0.17
    n = kit.samples(length)
    t = kit.times(n)
    air = kit.svf(kit.noise(n, rng), kit.sweep_freq(700.0, 2200.0, n), 0.8)
    events = (rng.random(n) < 900.0 / kit.SR) * rng.lognormal(0.0, 0.6, n)
    grain = signal.fftconvolve(events, kit.decay(kit.samples(0.005), 0.0006))[:n]
    crinkle = kit.butter(kit.noise(n, rng) * grain, "bandpass", (1200.0, 7000.0), 2)
    bend = 0.15 + 0.85 * np.clip(t / 0.11, 0.0, 1.0) ** 1.5
    bend *= np.where(t > 0.11, np.exp(-(t - 0.11) / 0.02), 1.0)
    k = kit.samples(0.001)
    bend[:k] *= np.linspace(0.0, 1.0, k)
    m = kit.samples(0.04)
    flap = kit.butter(kit.noise(m, rng), "bandpass", (300.0, 1800.0), 2) * kit.attack_decay(m, 0.002, 0.01)
    sheet = kit.normalise_peak(air) * 0.7 + kit.normalise_peak(crinkle) * 0.3
    return ending(mix((sheet * bend, 0.0, 1.0), (kit.normalise_peak(flap), 0.105, 0.6)), 0.2)


def guide(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix((page(rng), 0.0, 0.55), (tine(hz("G5"), rng, tau=0.045), 0.12, 1.0))


def objective_tick(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("D6"), rng, length=0.025, q=10.0, contact=0.0004, upper=(0.3, 0.1), click=0.15)


def objective_done(rng: np.random.Generator, take: int) -> np.ndarray:
    return tine(hz("B5"), rng, length=0.08, tau=0.014, attack=0.0006, pluck=0.2, kalimba=False)


def quest(rng: np.random.Generator, take: int) -> np.ndarray:
    notes = ("B4", "D5", "G5")
    return mix(*((tine(hz(name), rng, tau=0.042, attack=0.002, pluck=0.03), 0.085 * i, 0.9 + 0.05 * i) for i, name in enumerate(notes)))


COIN_NOTES = ("G5", "A5", "D6", "E6")  # no B5, so no take pair can make B5 -> E6


def coin(rng: np.random.Generator, take: int) -> np.ndarray:
    return tink(hz(COIN_NOTES[take % len(COIN_NOTES)]), rng)


def coins(rng: np.random.Generator, take: int) -> np.ndarray:
    return mix(
        (tine(hz("G4"), rng, tau=0.045, attack=0.0025, pluck=0.02, kalimba=False), 0.0, 0.9),
        (tine(hz("B4"), rng, tau=0.048, attack=0.0025, pluck=0.02, kalimba=False), 0.1, 1.0),
    )


def spend(rng: np.random.Generator, take: int) -> np.ndarray:
    """A soft thump with no rise or fall: a weak G3 under its stronger 2nd and 3rd
    harmonics (so a phone hears it as G at 392-588 Hz), struck by a 1.2 ms contact, and
    a puff of air."""
    f = hz("G3")
    y = kit.normalise_peak(struck([(f, 0.3, 0.012), (2 * f, 1.0, 0.01), (3 * f, 0.6, 0.007)], 0.09, 0.0012))
    m = kit.samples(0.04)
    puff = kit.butter(kit.noise(m, rng), "bandpass", (300.0, 1000.0), 2) * kit.attack_decay(m, 0.002, 0.012)
    kit.place(y, kit.normalise_peak(puff), 0.0, 0.3)
    return ending(y, 0.3)


def switch_on(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("D6"), rng, length=0.04, q=16.0, contact=0.0003, upper=(0.35, 0.15), click=0.2)


def switch_off(rng: np.random.Generator, take: int) -> np.ndarray:
    return wood(hz("A5"), rng, length=0.045, q=16.0, contact=0.0004, upper=(0.35, 0.15), click=0.15)


def notch(rng: np.random.Generator, take: int) -> np.ndarray:
    """A detent: two micro-clicks 1.4 ms apart on A6, the ball dropping into its notch."""
    one = wood(hz("A6"), rng, length=0.015, q=8.0, contact=0.00015, upper=(0.3, 0.0), click=0.3)
    return mix((one, 0.0, 0.6), (one, 0.0014, 1.0))


def ui(key: str, make, note: str, level: float, **kw) -> Effect:
    return Effect(key=key, make=make, note=note, level=level, space="ui", **kw)


EFFECTS: list[Effect] = [
    ui("ui.hover", hover, "The quietest tick in the game, a tiny synthetic wooden tick on G6, when the mouse grows a control (PC only).", -46.0, gap=0.06),
    ui("ui.press", press, "A soft low wooden click tuned to B4, synthetic, when a control is pressed down.", -34.0),
    ui("ui.tap", tap, "The press's click a scale step higher (D5), when a press is let go and counts as a tap.", -34.0),
    ui("ui.hold", hold, "A glassy rub climbing 650-1600 Hz over 0.4 s as a hold fills, stretched by PlaybackSpeed for longer holds.", -38.0),
    ui("ui.hold_done", hold_done, "A firm stud clack over a G4 knock, synthetic plastic and wood, when a hold completes.", -32.0),
    ui("ui.lift", lift, "A soft pluck sliding up onto A5 when a dragged item lifts.", -36.0),
    ui("ui.over", over, "A faint tick on E6 when a dragged item passes over a hotbar slot.", -44.0, gap=0.05),
    ui("ui.drop", drop, "A synthetic brick snap, click then clack over a D5 knock, when a drop is accepted.", -32.0),
    ui("ui.swish", refused_swish, "A soft falling swish of air when a drop is refused or a quest is dropped.", -36.0),
    ui("ui.open", window_open, "A rising kalimba pair, G4 then D5 0.2 s later with the spring's peak, when a window opens.", -32.0),
    ui("ui.close", window_close, "The open pair falling, D5 to G4, softer and in 120 ms, when a window closes.", -36.0),
    ui("ui.pull", pull, "A downward whoosh when a window is flung down by its header; the close plays after it.", -36.0),
    ui("ui.card", card, "A small wooden tick on E5, synthetic, when a details card opens.", -40.0),
    ui("ui.yes", yes, "A rising fourth on kalimba, D5 then G5, on a confirm.", -30.0),
    ui("ui.cancel", cancel, "One lower kalimba note, G4, on a cancel.", -34.0),
    ui("ui.refuse", refuse, "Two dull synthetic wooden knocks falling a minor third, G4 to E4, with the deny shake and on can't-afford.", -32.0, gap=0.3),
    ui("ui.slot", slot, "A soft wooden tick on G5, synthetic, when a hotbar slot is selected.", -40.0, gap=0.07),
    ui("ui.sonar", sonar, "The sonar item's outgoing ping, a soft glass B5 over B4 with a short tail.", -32.0),
    ui("ui.echo", echo, "One faint, smeared return of the sonar's B5, played once per school found, delayed by distance.", -40.0, takes=3),
    ui("ui.chum", chum, "A soft glug of big bubbles and a scatter of small plops, synthetic water, when chum is used.", -34.0),
    ui("ui.flare", flare, "A soft strike, the flame catching with a dark hiss, a crackle and a fizz, synthetic, when a flare is used.", -32.0),
    ui("ui.ready", ready, "A faint glass tink on G6 when an item's cooldown ends.", -42.0),
    ui("ui.catch", catch, "A soft rising glass pair, A4 then E5, when a catch is held up.", -34.0),
    ui("ui.info", info, "One soft glass ping on A5 when an info alert shows, not when it's queued.", -36.0, gap=0.5),
    ui("ui.warn", warn, "Two level synthetic wooden knocks on E4 when a warning alert shows.", -34.0, gap=0.5),
    ui("ui.guide", guide, "A soft synthetic page flip and one kalimba tine on G5 for something new in the Field Guide.", -34.0),
    ui("ui.tick", objective_tick, "The quietest tick, a tiny wooden D6, when a quest objective counts up.", -46.0, gap=0.1),
    ui("ui.done", objective_done, "A soft glass tick on B5, a little brighter, when a quest objective is done.", -38.0),
    ui("ui.quest", quest, "A short warm kalimba arpeggio, B4 D5 G5, when a quest completes, before its coins.", -32.0),
    ui("ui.coin", coin, "A soft synthetic coin tink, a different pentatonic note per take, as each earned coin lands.", -38.0, takes=4, voices=3, gap=0.05),
    ui("ui.coins", coins, "A warm rising glass pair, G4 then B4, after the earned coins have landed.", -34.0),
    ui("ui.spend", spend, "One neutral soft thump when cash is spent, never a jingle.", -36.0),
    ui("ui.on", switch_on, "A higher wooden tick, D6, when a switch or sell row turns on.", -40.0),
    ui("ui.off", switch_off, "A lower wooden tick, A5, when a switch or sell row turns off.", -40.0),
    ui("ui.notch", notch, "A tiny detent tick on A6 for each notch of the HUD size slider.", -42.0, gap=0.04),
]


if __name__ == "__main__":
    fxspec.preview(EFFECTS, HERE / "out" / "fx" / "ui")
