"""Hunted: being chased, caught and torn, and the bones that fall after a fight.

The report's rule for this family is that being caught sounds slower, lower and closer
than catching. So the biter's snap is 4 semitones under the player's own, its two
clicks further apart and its jaw thud heavier; its struggle pulses at the biter's
2.6 Hz, not the player's 4.2; and the tear that throws you off falls in pitch as it
goes. The flesh in the grip, the struggle and the tear is traced from the same sponge
and chicken-carcass recordings as the approved single bites (single_bites.py). Bones,
steel, propellers, sonar and water have no recording on disk, so they're physical
models: struck wooden and steel modes with inharmonic partials, Minnaert bubbles, and
noise shaped by measurement. Every loop is built to be bearable for minutes: nothing
held sits at 2-5 kHz and nothing whines or buzzes.

Run from the repository root:
  .cache/audio/venv/Scripts/python.exe -I -W ignore prototypes/sfx/fx_hunted.py

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bite_test as bt  # noqa: E402
import fxspec  # noqa: E402
import sfxkit as kit  # noqa: E402
import single_bites as sb  # noqa: E402
import trace  # noqa: E402
from sfxkit import Mode, attack_decay, butter, db, decay, noise, place, samples, semis, times  # noqa: E402

XFADE = 0.25  # every loop's crossfade, in seconds
F_SHARP_6 = 1479.98  # the sonar ping: off the music's G, A, B, D and E


@dataclass(frozen=True)
class Voice:
    """A pitch ratio and a pace for bite_test's layers, which read only these two."""

    ratio: float = 1.0
    stretch: float = 1.0


# Helpers ------------------------------------------------------------------------------


def at_level(x: np.ndarray, rel_db: float) -> np.ndarray:
    """x with its loudest 50 ms at `rel_db`, as single_bites sets its layers."""
    return x * db(rel_db - kit.burst_max(x))


def spread(take: int, takes: int, width: float) -> float:
    """An offset in [-width, width], evenly spaced over the takes but visited out of
    order, so two takes in a row are never neighbours."""
    if takes < 2:
        return 0.0
    step = 1 if takes == 2 else next(k for k in range(2, takes + 2) if np.gcd(k, takes) == 1)
    return float(np.linspace(-width, width, takes)[(take * step) % takes])


def glide(x: np.ndarray, r0: float, r1: float) -> np.ndarray:
    """Play x at a speed gliding from r0 to r1 times its own: with r1 < r0 its pitch
    falls as it goes and its end stretches out. Speeds stay at or under 1, so nothing
    aliases."""
    mean = (r0 - r1) / np.log(r0 / r1) if abs(r0 - r1) > 1e-6 else r0
    n = int(len(x) / mean)
    rate = r0 * (r1 / r0) ** np.linspace(0.0, 1.0, n)
    pos = np.concatenate([[0.0], np.cumsum(rate[:-1])])
    pos = pos[pos <= len(x) - 1]
    return np.interp(pos, np.arange(len(x)), x)


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x**2))) + 1e-12


def unit(x: np.ndarray) -> np.ndarray:
    """x at an RMS of 1."""
    return x / rms(x)


def smooth_random(n: int, rate: float, rng: np.random.Generator) -> np.ndarray:
    """A random wander changing about `rate` times a second, from -1 to 1."""
    y = butter(noise(n + samples(1.0), rng), "lowpass", rate, 2)[samples(1.0) :]
    return y / (np.max(np.abs(y)) + 1e-12)


def periodic_warp(t: np.ndarray, loop: float, depths: tuple[float, ...], phases: np.ndarray) -> np.ndarray:
    """Time bent by a slow wander that repeats every `loop` seconds. An oscillator with a
    whole number of cycles per loop, run on this time, drifts in pitch by up to the
    `depths` (fractions, one per harmonic of the loop's rate) and still joins up."""
    warp = t.copy()
    for j, (depth, phase) in enumerate(zip(depths, phases), start=1):
        f = j / loop
        warp += depth / (2 * np.pi * f) * np.sin(2 * np.pi * f * t + phase)
    return warp


def place_any(buffer: np.ndarray, sound: np.ndarray, at: float, gain: float = 1.0) -> None:
    """kit.place, but a sound starting before 0 loses its head instead of moving."""
    if at >= 0:
        place(buffer, sound, at, gain)
        return
    skip = samples(-at)
    if skip < len(sound):
        place(buffer, sound[skip:], 0.0, gain)


def teeth(ratio: float, stretch: float, gap: float, rng: np.random.Generator, knock_ratio: float | None = None) -> np.ndarray:
    """bite_test.jaw_snap with its click gap and its knock's pitch free: two hard tooth
    clicks like a woodblock over a low knock. A slower biter's clicks come further
    apart. The knock has a third harmonic, so a phone keeps it when it's pitched low."""
    out = np.zeros(samples(0.16 * stretch + gap))
    for k, (f, gain) in enumerate(((1300.0, 1.0), (1080.0, 0.7))):
        f *= ratio * rng.uniform(0.96, 1.04)
        click = kit.modes([Mode(f, 0.010 * stretch, 1.0), Mode(f * 1.58, 0.006, 0.45), Mode(f * 2.37, 0.004, 0.22)], 0.06 * stretch, rng)
        edge = butter(noise(samples(0.0006), rng), "bandpass", (800.0, 5000.0), 2) * 0.5
        place(out, edge, k * gap)
        place(out, click, k * gap, gain)
    kr = ratio if knock_ratio is None else knock_ratio
    n = samples(0.08 * stretch)
    phase = kit.sweep_phase(230.0 * kr, 160.0 * kr, n)
    knock = (np.sin(phase) + 0.45 * np.sin(2 * phase) + 0.3 * np.sin(3 * phase)) * attack_decay(n, 0.002, 0.022 * stretch)
    # faded out: jaw_snap's knock stops 32 dB down, which clicks once nothing covers it
    place(out, kit.fade(knock, 0.0002, 0.015 * stretch), 0.0, 0.7)
    return out


def thud(ratio: float, stretch: float) -> np.ndarray:
    """A heavy jaw closing on a body, felt as much as heard: a thump falling
    180 -> 120 Hz with four harmonics to carry it on a phone."""
    n = samples(0.15 * stretch)
    ph = kit.sweep_phase(180.0 * ratio, 120.0 * ratio, n)
    x = np.sin(ph) + np.sin(2 * ph) + 0.8 * np.sin(3 * ph) + 0.5 * np.sin(4 * ph) + 0.25 * np.sin(5 * ph)
    return kit.fade(x * attack_decay(n, 0.003, 0.03 * stretch), 0.0002, 0.02)


def ends(x: np.ndarray, tail: float = 0.25) -> np.ndarray:
    """A reused layer faded over the last `tail` of its length. Traced segments stop
    wherever their recording was cut, and bite_test's clamp and whoosh stop 24-35 dB
    down: under a bite that's covered, but alone it clicks."""
    return kit.fade(x, 0.0003, len(x) / kit.SR * tail)


def squish(rng: np.random.Generator, ratio: float, stretch: float, tilt: float = 0.0) -> np.ndarray:
    """The approved bites' squish: the sponge recording's shape on new noise."""
    return ends(trace.render(sb.shape(sb.SQUISH), rng, ratio, stretch, tilt))


def rip(rng: np.random.Generator, ratio: float, stretch: float, tilt: float = 0.0) -> np.ndarray:
    """The approved meaty bite's rip: the chicken carcass's shape on new noise."""
    return ends(trace.render(sb.shape(sb.TEAR), rng, ratio, stretch, tilt), 0.15)


def crack(rng: np.random.Generator, ratio: float, stretch: float = 1.0) -> np.ndarray:
    """The approved crunchy bite's crack: the celery's shape on new noise."""
    return ends(trace.render(sb.shape(sb.CRACK), rng, ratio, stretch))


# Bones --------------------------------------------------------------------------------


def knock(rng: np.random.Generator, f0: float, tau: float, dull: float) -> np.ndarray:
    """A small hollow wooden knock: a tube's modes struck by a soft contact. `dull`
    from 0 to 1 takes the upper modes and the contact's edge away."""
    parts = [
        Mode(f0, tau, 1.0),
        Mode(f0 * 1.71, tau * 0.55, 0.38 * (1 - 0.5 * dull)),
        Mode(f0 * 2.76, tau * 0.32, 0.15 * (1 - 0.7 * dull)),
        Mode(f0 * 4.07, tau * 0.18, 0.05 * (1 - 0.9 * dull)),
    ]
    body = kit.modes(parts, 6.0 * tau, rng)
    # the contact: a soft 1-2 ms push, so the knock has an edge but no click
    m = samples(rng.uniform(0.001, 0.002))
    contact = butter(noise(m, rng) * np.hanning(m), "lowpass", 3200.0 - 1400.0 * dull, 2)
    # the seabed giving under it: a short low thud
    k = samples(0.03)
    thud = np.sin(2 * np.pi * rng.uniform(260.0, 320.0) * times(k)) * attack_decay(k, 0.001, 0.006)
    out = body.copy()
    place(out, kit.normalise_peak(contact), 0.0, 0.35 * (1 - 0.4 * dull))
    place(out, thud, 0.0, 0.25)
    return out


def silt(rng: np.random.Generator, length: float, lo: float = 400.0, hi: float = 2600.0) -> np.ndarray:
    """A puff of silt: soft grainy hiss that swells for 20 ms and settles."""
    n = samples(length)
    grains = 0.35 + bt.flicker(n, 500.0, (0.001, 0.003), rng, sigma=0.6)
    hiss = butter(butter(noise(n, rng), "highpass", lo, 2), "lowpass", hi, 2) * grains
    return kit.fade(hiss * attack_decay(n, 0.02, length * 0.3), 0.0005, length * 0.4)


def bone_land(rng: np.random.Generator, take: int) -> np.ndarray:
    # the report's ±2 semitones (wider than the usual ±1.5: bones come several at once)
    p = semis(spread(take, 5, 1.7) + rng.uniform(-0.3, 0.3))
    out = np.zeros(samples(0.5))
    place(out, at_level(knock(rng, 1000.0 * p, rng.uniform(0.014, 0.019), 0.0), 0.0), 0.0)
    place(out, at_level(silt(rng, rng.uniform(0.22, 0.38)), -14.0), 0.004)
    return out * db(spread(take, 5, 1.5))


def bone_ring(rng: np.random.Generator, take: int) -> np.ndarray:
    p = semis(spread(take, 4, 1.5) + rng.uniform(-0.3, 0.3))
    out = np.zeros(samples(0.4))
    place(out, at_level(knock(rng, 760.0 * p, rng.uniform(0.012, 0.016), 0.7), 0.0), 0.0)
    place(out, at_level(silt(rng, rng.uniform(0.15, 0.25), 350.0, 2000.0), -16.0), 0.004)
    return out * db(spread(take, 4, 1.5))


def bone_engine(rng: np.random.Generator, take: int) -> np.ndarray:
    """An engine block on the seabed: cast iron's dull low modes, then a loose part of
    it clanks once, 70-110 ms later."""
    f = (150.0, 132.0)[take] * semis(rng.uniform(-0.3, 0.3))
    thud = kit.modes(
        [Mode(f, 0.07, 0.7), Mode(f * 2.23, 0.045, 0.9), Mode(f * 3.47, 0.03, 0.6), Mode(f * 5.06, 0.018, 0.35)], 0.4, rng
    )
    m = samples(0.02)
    impact = butter(noise(m, rng), "lowpass", 900.0, 2) * decay(m, 0.004)
    c = rng.uniform(720.0, 880.0)
    # cast iron is heavily damped: a clank, not a ring
    clank_parts = [Mode(c * r, tau, a) for r, tau, a in ((1.0, 0.11, 1.0), (1.52, 0.08, 0.6), (2.17, 0.06, 0.45), (2.79, 0.045, 0.3), (3.45, 0.03, 0.18)) if c * r < 3000.0]
    clank = kit.modes(clank_parts, 0.5, rng)
    k = samples(0.004)
    strike = butter(noise(k, rng) * decay(k, 0.001), "bandpass", (800.0, 4000.0), 2)
    place(clank, kit.normalise_peak(strike), 0.0, 0.45)
    out = np.zeros(samples(1.1))
    place(out, at_level(thud, 0.0), 0.0)
    place(out, at_level(impact, -6.0), 0.0)
    place(out, at_level(clank, -3.0), rng.uniform(0.07, 0.11))
    place(out, at_level(silt(rng, 0.45, 300.0, 2000.0), -15.0), 0.006)
    return out


# Being hunted -------------------------------------------------------------------------


def charge(rng: np.random.Generator, take: int) -> np.ndarray:
    """Water pushed ahead of something charging: noise at 150-1,500 Hz that swells as
    1/distance closing at a steady speed, brightening as it nears, its churn beating
    with the tail. No voice, after The Meg's displacement-only shark."""
    length = (0.6, 0.8, 1.0)[take] * rng.uniform(0.95, 1.05)
    tail = 0.14
    n = samples(length + tail)
    t = times(n)
    u = np.clip(t / length, 0.0, 1.0)
    near = 1.0 / (1.0 + 13.0 * (1.0 - u))  # 14 times as far at the start: 23 dB quieter
    near *= np.where(t > length, np.exp(-(t - length) / 0.035), 1.0)
    dark = unit(butter(noise(n, rng), "bandpass", (150.0, 600.0), 2))
    bright = unit(butter(noise(n, rng), "bandpass", (300.0, 1500.0), 2))
    w = u**1.5
    rush = (1.0 - w) * dark + w * bright
    churn = 1.0 + 0.3 * smooth_random(n, 14.0, rng)
    beat = 1.0 + 0.22 * np.sin(2 * np.pi * np.cumsum(3.0 + 2.5 * u) / kit.SR + rng.uniform(0, 2 * np.pi))
    return kit.fade(rush * near * churn * beat, 0.0005, 0.02)


def grip(rng: np.random.Generator, take: int) -> np.ndarray:
    """The biter's snap: its clicks 4 semitones under the player's own and 30% slower,
    36-50 ms apart (the player's are 22-34), its knock 2 under; a heavy jaw thud, the
    clamp, and the squish of its teeth sinking in. The knock only drops 2 and the
    thud's weight is in harmonics because at -4 a phone lost 3.8 LU of it."""
    shift = spread(take, 3, 0.6)
    v = Voice(semis(-4.0 + shift), 1.3)
    out = np.zeros(samples(0.6))
    place(out, at_level(teeth(v.ratio, v.stretch, rng.uniform(0.036, 0.05), rng, semis(-2.0 + shift)), 0.0), 0.0)
    place(out, at_level(ends(bt.clamp(v, rng)), -10.0), 0.004)
    place(out, at_level(thud(semis(shift), 1.2), -5.0), 0.0)
    # the squish 6 semitones down and darkened, or its fizz to 10 kHz pulls the whole
    # grip brighter than the player's own snap
    place(out, at_level(squish(rng, semis(-6.0 + shift), 1.3, -3.0), -7.0), 0.008)
    return out


def struggle(rng: np.random.Generator, take: int) -> np.ndarray:
    """Held: heavy churned water pulsing with the biter's head at 2.6 whips a second, a
    low heave and bubbles on each whip, and its teeth working on every other one.
    Twelve whips make the loop, so the pattern joins up."""
    hz = 2.6
    loop = 12 / hz  # 4.62 s
    pre = 0.6
    n = samples(pre + loop + XFADE)
    t = times(n) - pre
    first = 0.3  # the first whip's peak, clear of the crossfade
    whip = np.abs(np.sin(np.pi * hz * (t - first) + 0.5 * np.pi)) ** 2.5
    churn = unit(butter(butter(noise(n, rng), "highpass", 150.0, 2), "lowpass", 1000.0, 2)) * (0.3 + whip)
    churn *= 1.0 + 0.15 * smooth_random(n, 10.0, rng)
    heaves = np.zeros(n)
    bubbles = np.zeros(n)
    chews = np.zeros(n)
    k = -2
    while True:
        at = first + k / hz
        if at > loop + XFADE:
            break
        here = at + pre
        m = samples(0.2)
        ph = kit.sweep_phase(135.0, 85.0, m) + rng.uniform(0, 2 * np.pi)
        heave = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.15 * np.sin(4 * ph)) * attack_decay(m, 0.012, 0.045)
        place_any(heaves, kit.fade(heave, 0.0002, 0.03), here - 0.03, db(rng.uniform(-1.0, 1.0)))
        for _ in range(int(rng.integers(2, 5))):
            place_any(bubbles, kit.bubble(float(rng.uniform(280.0, 900.0)), rng, amp=float(rng.uniform(0.6, 1.0))), here + rng.uniform(-0.04, 0.06))
        if k % 2 == 1:
            chew = kit.normalise_peak(squish(rng, semis(-5.0), 1.4, -2.0))
            place_any(chews, chew, here + rng.uniform(-0.02, 0.02), db(rng.uniform(-1.0, 1.0)))
        k += 1
    x = 1.0 * churn / np.max(np.abs(churn)) + 0.55 * heaves / np.max(np.abs(heaves))
    x += 0.4 * bubbles / np.max(np.abs(bubbles)) + 0.3 * chews / np.max(np.abs(chews))
    return fxspec.loopify(x[samples(pre) :], XFADE)


def tore(rng: np.random.Generator, take: int) -> np.ndarray:
    """The grip tearing off you: the rip, 2 semitones under the approved bite's and
    falling 4 more as it goes; a dull body thump falling 280 -> 150 Hz in 80 ms as
    you come free; the flesh's squish; and the throw's whoosh, falling too."""
    shift = spread(take, 3, 0.6)
    torn = glide(rip(rng, semis(-2.0 + shift), 1.0, -2.0), 1.0, semis(-4.0))
    free = rng.uniform(0.16, 0.2)
    m = samples(0.12)
    ph = kit.sweep_phase(280.0 * semis(shift), 150.0 * semis(shift), m)
    thump = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * attack_decay(m, 0.002, 0.022)
    out = np.zeros(samples(1.0))
    place(out, at_level(torn, 0.0), 0.0)
    place(out, at_level(thump, -3.0), free)
    place(out, at_level(squish(rng, semis(-3.0 + shift), 1.1, -2.0), -10.0), free - 0.01)
    place(out, at_level(ends(bt.whoosh(Voice(semis(-3.0 + shift), 1.1), rng), 0.4), -7.0), free + 0.01)
    return out


def hurt(rng: np.random.Generator, take: int) -> np.ndarray:
    """A soft low tone falling half an octave, under the tear: three smooth harmonics,
    nothing rough."""
    f0 = 340.0 * semis(spread(take, 2, 1.0))
    n = samples(0.55)
    ph = kit.sweep_phase(f0, f0 * semis(-6.0), n) + rng.uniform(0, 2 * np.pi)
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return kit.fade(x * attack_decay(n, 0.012, 0.13), 0.0005, 0.1)


def note(f: float, length: float, attack: float, tau: float, rng: np.random.Generator) -> np.ndarray:
    """A soft held note, like the music's low flute: a sine and two quiet harmonics."""
    n = samples(length)
    t = times(n)
    x = np.sin(2 * np.pi * f * t) + 0.55 * np.sin(4 * np.pi * f * t + rng.uniform(0, 6.3)) + 0.2 * np.sin(6 * np.pi * f * t + rng.uniform(0, 6.3))
    return kit.fade(x * attack_decay(n, attack, tau), 0.0005, length * 0.45)


def lowhp(rng: np.random.Generator, take: int) -> np.ndarray:
    """D4 falling to A3: two soft held notes 0.45 s apart, pitched and sustained so they
    can't read as a heartbeat's two thumps."""
    out = np.zeros(samples(1.5))
    place(out, note(293.66, 0.55, 0.025, 0.5, rng), 0.0)
    place(out, note(220.0, 0.95, 0.03, 0.45, rng), 0.45, 0.9)
    return out


def hungry(rng: np.random.Generator, take: int) -> np.ndarray:
    """A soft downward slosh with one or two slow low bubbles in it."""
    n = samples(0.6)
    t = times(n)
    lo = unit(butter(noise(n, rng), "bandpass", (200.0, 700.0), 2))
    hi = unit(butter(noise(n, rng), "bandpass", (400.0, 1200.0), 2))
    w = np.clip(1.0 - t / 0.45, 0.0, 1.0)  # the slosh slides from the higher band to the lower
    slosh = (w * hi + (1.0 - w) * lo) * attack_decay(n, 0.02, 0.16)
    out = np.zeros(samples(0.9))
    place(out, kit.fade(slosh, 0.0005, 0.15), 0.0)
    f = 360.0 * semis(spread(take, 2, 1.0))
    # the bubbles swell in over 4 ms, so they bloop without the plink of a small one
    place(out, kit.fade(kit.bubble(f, rng, rise=0.05, damping=0.4), 0.004, 0.05), 0.1, 2.5)
    if take == 1:
        place(out, kit.fade(kit.bubble(f * semis(-2.0), rng, rise=0.05, damping=0.45), 0.004, 0.05), 0.34, 1.6)
    return out


def respawn(rng: np.random.Generator, take: int) -> np.ndarray:
    """Arriving in the lagoon: about 70 bubbles over a second, thickest in the middle,
    their pitch swirling up and round twice, over a soft wash."""
    length = 1.0
    out = np.zeros(samples(length + 0.35))
    count = 70
    starts = np.sort(rng.beta(1.8, 2.2, count) * length)
    starts[0] = 0.0
    for at in starts:
        u = at / length
        centre = 520.0 * 2.0 ** (1.1 * u) * (1.0 + 0.2 * np.sin(2 * np.pi * 2.0 * u))
        f = float(np.clip(centre * np.exp(rng.normal(0.0, 0.22)), 300.0, 2100.0))
        # a 1.5 ms swell takes each bubble's click off, so the swirl stays gentle
        b = kit.fade(kit.bubble(f, rng, amp=float(rng.lognormal(0.0, 0.3))), 0.0015, 0.004)
        place(out, b, float(at))
    n = samples(length + 0.2)
    u = np.clip(times(n) / length, 0.0, 1.0)
    wash = unit(butter(noise(n, rng), "bandpass", (180.0, 800.0), 2)) * (0.15 * (1.0 - u) + np.sin(np.pi * u) ** 1.5)
    place(out, 0.12 * wash * np.max(np.abs(out)) / 2.0, 0.0)
    return kit.fade(out, 0.0005, 0.2)


def flick(rng: np.random.Generator, take: int) -> np.ndarray:
    """A barracuda's fin flick: a short swish of water rising through 450-1,300 Hz,
    with a soft push under it."""
    p = semis(spread(take, 4, 1.5) + rng.uniform(-0.2, 0.2))
    length = rng.uniform(0.07, 0.11)
    n = samples(length)
    swish = kit.svf(noise(n, rng), kit.sweep_freq(450.0 * p, 1300.0 * p, n), 1.4) * attack_decay(n, 0.014, length * 0.3)
    push = butter(noise(n, rng), "bandpass", (180.0 * p, 500.0 * p), 2) * attack_decay(n, 0.006, 0.02)
    out = kit.normalise_peak(swish) + 0.35 * kit.normalise_peak(push)
    return kit.fade(out, 0.0005, length * 0.3) * db(spread((take + 1) % 4, 4, 1.5))


def dart(rng: np.random.Generator, take: int) -> np.ndarray:
    """A barracuda's charge told short: a whoosh rising 380 -> 1,900 Hz over 0.3 s,
    then its snap: 7 semitones over the player's own and twice as quick, with a
    celery crack's bony edge. The snap lands 0.3 s in."""
    w = (0.3, 0.27)[take] * rng.uniform(0.95, 1.05)
    n = samples(w + 0.03)
    t = times(n)
    rise = (0.2 + 0.8 * np.clip(t / w, 0.0, 1.0) ** 1.6) * np.where(t > w, np.exp(-(t - w) / 0.008), 1.0)
    whoosh = kit.svf(noise(n, rng), kit.sweep_freq(380.0, 1900.0, n), 1.6) * rise
    push = butter(noise(n, rng), "bandpass", (150.0, 600.0), 2) * rise
    rush = kit.normalise_peak(whoosh) + 0.4 * kit.normalise_peak(push)
    p = semis(7.0 + spread(take, 2, 0.5))
    out = np.zeros(samples(w + 0.35))
    place(out, at_level(kit.fade(rush, 0.0005, 0.005), -5.0), 0.0)
    place(out, at_level(teeth(p, 0.6, rng.uniform(0.010, 0.015), rng), 0.0), w)
    place(out, at_level(crack(rng, semis(3.0)), -3.0), w + 0.001)
    return out


def prop_small(rng: np.random.Generator, take: int) -> np.ndarray:
    """A mini-sub's propeller: 3 blades at 3,000 RPM, so a 150 Hz blade tone and its
    harmonics, with the shaft's own 50 Hz faint between them; a cavitation fizz pulsing
    with each turn of the shaft; and water rushing past. All of it under 1 kHz but
    the fizz, which is kept faint."""
    loop = 3.0
    n = samples(loop)
    total = n + samples(XFADE)
    t = times(total)
    phases = rng.uniform(0, 2 * np.pi, 3)
    warp = periodic_warp(t, loop, (0.004, 0.0025, 0.0015), phases)
    shaft = 2 * np.pi * 50.0 * warp
    blade = (0.55, 0.9, 0.8, 0.5, 0.25, 0.1)  # 150-900 Hz, the weight at 300-600 for phones
    tone = np.zeros(total)
    for h in range(1, 19):
        amp = blade[h // 3 - 1] if h % 3 == 0 else 0.07 * np.exp(-h / 8.0)
        tone += amp * np.sin(h * shaft + rng.uniform(0, 2 * np.pi))
    tone = tone[:n]  # whole cycles per loop: joins by itself
    pulse = (0.5 + 0.5 * np.cos(shaft + rng.uniform(0, 2 * np.pi))) ** 2
    fizz = unit(butter(butter(noise(total, rng), "highpass", 900.0, 2), "lowpass", 3200.0, 2)) * (0.3 + 0.7 * pulse)
    flow = unit(butter(noise(total, rng), "bandpass", (200.0, 700.0), 2)) * (1.0 + 0.2 * smooth_random(total, 3.0, rng))
    bed = fxspec.loopify(0.1 * fizz + 0.22 * flow, XFADE)
    return unit(tone) + bed


def creak(rng: np.random.Generator, length: float, f: float) -> np.ndarray:
    """Steel under strain: stick-slip, a train of tiny slips 35-55 a second, each
    period jittered by 15% so it rasps instead of humming, ringing a plate's
    inharmonic modes. Its rate sits far under a voice's pitch, so it can't groan."""
    n = samples(length)
    slips = np.zeros(n)
    at = 0.0
    rate = rng.uniform(35.0, 45.0)
    while at < length:
        i = samples(at) if at > 0 else 0
        if i < n:
            slips[i] = rng.lognormal(0.0, 0.3)
        at += (1.0 / rate) * (1.0 + 0.15 * rng.standard_normal())
        rate = min(55.0, rate * 1.01)
    x = np.zeros(n)
    for r, g in ((1.0, 1.0), (1.58, 0.7), (2.47, 0.45), (3.6, 0.25)):
        x += g * butter(slips, "bandpass", (f * r * 0.97, f * r * 1.03), 2)
    return kit.fade(x * attack_decay(n, 0.08, length * 0.4), 0.002, length * 0.3)


def prop_big(rng: np.random.Generator, take: int) -> np.ndarray:
    """An attack sub: a deep hum on 55 Hz whose harmonics carry it from 110 to 660 Hz
    (a phone hears the missing fundamental), throbbing gently with its slow propeller's
    blades, over water flow, with two hull creaks."""
    loop = 6.0
    pre = 0.8
    n = samples(loop)
    total = samples(pre) + n + samples(XFADE)
    t = times(total) - pre
    phases = rng.uniform(0, 2 * np.pi, 3)
    warp = periodic_warp(t, loop, (0.003, 0.002, 0.001), phases)
    base = 2 * np.pi * 55.0 * warp  # 330 cycles a loop
    throb = 2 * np.pi * 2.5 * warp  # 15 a loop
    amps = (0.15, 0.3, 0.5, 0.7, 0.9, 1.0, 1.0, 0.85, 0.65, 0.45, 0.3, 0.18)
    hum = np.zeros(total)
    for h, a in enumerate(amps, start=1):
        depth = 0.08 + 0.02 * h  # the higher harmonics throb more, as blades passing do
        hum += a * np.sin(h * base + rng.uniform(0, 2 * np.pi)) * (1.0 + depth * np.cos(throb + 0.3 * h))
    s = samples(pre)
    hum = hum[s : s + n]
    flow = unit(butter(noise(total, rng), "bandpass", (120.0, 600.0), 2)) * (1.0 + 0.2 * smooth_random(total, 2.0, rng))
    creaks = np.zeros(total)
    for at, gain in ((rng.uniform(1.0, 2.2), -10.0), (rng.uniform(3.8, 5.0), -13.0)):
        # each creak about 10-13 dB under the hum while it sounds: heard, never a jolt
        c = creak(rng, rng.uniform(0.35, 0.55), rng.uniform(260.0, 340.0))
        place(creaks, unit(c) * db(gain), at + pre)
    bed = fxspec.loopify((0.25 * flow + creaks)[s:], XFADE)
    return unit(hum) + bed


def ping(rng: np.random.Generator, take: int) -> np.ndarray:
    """The attack sub's sonar: a soft F#6 sine (1,480 Hz) and three echoes 0.43-0.48 s
    apart, each softer, slower to swell and a touch smeared."""
    length = 2.2
    n = samples(length)
    t = times(n)
    out = np.sin(2 * np.pi * F_SHARP_6 * t) * attack_decay(n, 0.003, 0.15)
    at = 0.0
    for k, gain in enumerate((-8.0, -14.0, -20.0)):
        at += rng.uniform(0.43, 0.48)
        m = n - samples(at)
        tt = times(m)
        echo = np.sin(2 * np.pi * F_SHARP_6 * 1.0007 * tt + rng.uniform(0, 6.3))
        echo += 0.5 * np.sin(2 * np.pi * F_SHARP_6 * 0.9991 * tt + rng.uniform(0, 6.3))
        place(out, echo * attack_decay(m, 0.012 + 0.006 * k, 0.17 + 0.03 * k) / 1.5, at, db(gain))
    return kit.fade(out, 0.0005, 0.4)


def ram(rng: np.random.Generator, take: int) -> np.ndarray:
    """A sub's hull ramming and holding you: thick steel's boom (a 104-118 Hz
    fundamental and inharmonic partials to 1.2 kHz, each split in two so it beats
    slowly, the low ones ringing 2 s), a heavy thud, and steel scraping along you. No
    clicks, nothing like teeth."""
    f1 = (118.0, 104.0)[take] * semis(rng.uniform(-0.2, 0.2))
    length = 2.6
    n = samples(length)
    t = times(n)
    # Partials spread wider apart as they rise, so no two neighbours fall within a
    # critical band of each other and beat at 60-80 Hz into a rasp: a first try spaced
    # them about 65 Hz apart under 500 Hz.
    ratios = (1.0, 1.59, 2.37, 3.21, 4.18, 5.31, 6.62, 8.1, 9.8)
    amps = (0.5, 0.6, 0.85, 1.0, 0.9, 0.7, 0.5, 0.32, 0.18)
    boom = np.zeros(n)
    for r, a in zip(ratios, amps):
        f = f1 * r
        tau = 0.7 * (f1 / f) ** 0.6
        for split in (1.0, 1.0 + rng.uniform(0.001, 0.003)):  # each mode split in two, beating slowly
            boom += a * np.sin(2 * np.pi * f * split * t + rng.uniform(0, 6.3)) * np.exp(-t / tau)
    boom *= 1.0 - np.exp(-t / 0.0015)
    release = np.clip((length - t) / 0.7, 0.0, 1.0)
    boom *= 0.5 - 0.5 * np.cos(np.pi * release)
    m = samples(0.03)
    impact = butter(noise(m, rng), "lowpass", 1400.0, 2) * decay(m, 0.006)
    out = np.zeros(n)
    place(out, at_level(boom, 0.0), 0.0)
    place(out, at_level(impact, -2.0), 0.0)
    place(out, at_level(thud(semis(-3.0), 1.4), -6.0), 0.0)
    place(out, at_level(scrape(rng, rng.uniform(0.55, 0.7)), -7.0), rng.uniform(0.05, 0.08))
    return out


def scrape(rng: np.random.Generator, length: float) -> np.ndarray:
    """Steel dragging along a body: stick-slip grains at a jittering 70-160 a second
    through the hull plate's modes at 0.6-2.4 kHz, with friction hiss."""
    n = samples(length)
    rate = 110.0 * (1.0 + 0.45 * smooth_random(n, 9.0, rng))
    slips = (rng.random(n) < rate / kit.SR) * rng.lognormal(0.0, 0.5, n)
    excite = slips + 0.04 * noise(n, rng)
    x = np.zeros(n)
    for f, g in ((620.0, 1.0), (980.0, 0.8), (1390.0, 0.55), (1870.0, 0.35), (2400.0, 0.2)):
        f *= rng.uniform(0.97, 1.03)
        x += g * butter(excite, "bandpass", (f * 0.95, f * 1.05), 2)
    hiss = butter(butter(noise(n, rng), "highpass", 500.0, 2), "lowpass", 2500.0, 2)
    hiss *= 0.3 + bt.flicker(n, 120.0, (0.002, 0.006), rng)
    out = kit.normalise_peak(x) + 0.25 * kit.normalise_peak(hiss)
    return kit.fade(out * attack_decay(n, 0.05, length * 0.45), 0.002, length * 0.35)


# The family -----------------------------------------------------------------------------

EFFECTS: list[fxspec.Effect] = [
    fxspec.Effect(
        "bone.land",
        bone_land,
        "A loose bone reaching the seabed after a fight: a soft hollow wooden knock and a puff of silt (synthetic).",
        takes=5,
        level=-44.0,
        space="world",
        reach=80.0,
        voices=2,
    ),
    fxspec.Effect(
        "bone.ring",
        bone_ring,
        "One bare ring bone landing in the death cascade, which the game plays several of, each softer: a duller knock (synthetic).",
        takes=4,
        level=-46.0,
        space="world",
        reach=80.0,
        voices=2,
    ),
    fxspec.Effect(
        "bone.engine",
        bone_engine,
        "A vehicle's loose engine block landing: a dull cast-iron thud and one clank (synthetic metal).",
        takes=2,
        level=-38.0,
        space="world",
        reach=100.0,
    ),
    fxspec.Effect(
        "hunted.charge",
        charge,
        "A fighter charging at you: a rush of pushed water swelling toward you over 0.6-1 s, with no voice.",
        takes=3,
        level=-30.0,
        space="world",
        reach=120.0,
    ),
    fxspec.Effect(
        "hunted.grip",
        grip,
        "You're gripped: the biter's snap, lower and slower than your own, a heavy clamp and its teeth sinking in (traced squish).",
        takes=3,
        level=-24.0,
        sized=True,
    ),
    fxspec.Effect(
        "hunted.struggle",
        struggle,
        "Loop while something holds you: heavy churning water pulsing at the biter's 2.6 whips a second, with bubbles and chewing.",
        level=-30.0,
        loop=True,
        voices=1,  # one grip at a time, so a second copy would only double it
    ),
    fxspec.Effect(
        "hunted.tore",
        tore,
        "The grip tears off you: a rip falling in pitch, a dull body thump, and the whoosh of being thrown (traced rip).",
        takes=3,
        level=-22.0,
        sized=True,
    ),
    fxspec.Effect(
        "hunted.hurt",
        hurt,
        "Under the tear when you're hurt: a soft low tone falling half an octave.",
        takes=2,
        level=-34.0,
    ),
    fxspec.Effect(
        "hunted.lowhp",
        lowhp,
        "Health reaches zero and the next hit kills: two soft low notes falling, D to A.",
        level=-32.0,
        gap=3.0,
    ),
    fxspec.Effect(
        "hunted.hungry",
        hungry,
        "Hunger begins: one faint downward slosh with a slow low bubble.",
        takes=2,
        level=-38.0,
        gap=5.0,
    ),
    fxspec.Effect(
        "hunted.respawn",
        respawn,
        "Arriving in the lagoon after dying: a gentle swirl of bubbles for about a second.",
        level=-32.0,
    ),
    fxspec.Effect(
        "hunted.flick",
        flick,
        "A stalking barracuda's quiet fin flick, played 2-4 times a second within 120 studs.",
        takes=4,
        level=-40.0,
        space="world",
        reach=120.0,
    ),
    fxspec.Effect(
        "hunted.dart",
        dart,
        "A barracuda's charge: a darting whoosh rising, then its high, quick, bony snap 0.3 s in.",
        takes=2,
        level=-28.0,
        space="world",
        reach=120.0,
    ),
    fxspec.Effect(
        "hunted.prop_small",
        prop_small,
        "Loop on every mini-sub: a small propeller's 150 Hz blade hum with a faint fizz, kept low; the game raises it 3-5 semitones when it charges.",
        level=-32.0,
        loop=True,
        space="world",
        reach=120.0,
    ),
    fxspec.Effect(
        "hunted.prop_big",
        prop_big,
        "Loop on an attack sub within 120 studs: a deep throbbing hum and the odd creak of its hull.",
        level=-32.0,
        loop=True,
        space="world",
        reach=120.0,
    ),
    fxspec.Effect(
        "hunted.ping",
        ping,
        "The attack sub's sonar: a soft F# ping with three echoes, pitched apart from the music's pings.",
        level=-34.0,
        space="world",
        reach=120.0,
        gap=4.0,
    ),
    fxspec.Effect(
        "hunted.ram",
        ram,
        "A sub rams and holds you: a thick steel boom and a grinding scrape, unlike any teeth (synthetic metal).",
        takes=2,
        level=-24.0,
    ),
]


if __name__ == "__main__":
    fxspec.preview(EFFECTS, HERE / "out" / "fx" / "hunted")
