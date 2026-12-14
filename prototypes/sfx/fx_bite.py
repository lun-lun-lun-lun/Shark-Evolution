"""The bite family: the jaw snap, eating whole, the fight and every material's tear.

These follow the sound effects report's two bite tables ("The bite is the core loop"
and "Material decides what a tear sounds like"). The flesh tears are the single bites
the developer approved (single_bites.crunchy and .meaty), with new takes from new
seeds. The other creatures' tears are built the same way, from traces of the CC0 food
recordings (trace.py plays a recording's band levels back on new noise, so no sample
of it plays): the sponge's squish and the carcass's rip pitched down for whales, giants
and squid, and frozen celery for ribs, shells and splinters. Nothing on disk is metal,
wood or plastic, so those are physical models from the report's recipes: inharmonic
modes, each with its own decay, for steel, aluminium and wood, and bubble populations
for water. Nothing is muffled; the game's mix does that.

Everything with `sized=True` is at a mid-size shark (16.7 studs, 0 semitones); the game
pitches it by size.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import sys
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

# More traced segments: (Freesound id, start, length)
RIBS = (174943, 18.125, 0.2)  # ABouch's frozen celery: a bundle breaking, cracks building to one big one
SHELL = (757120, 2.364, 0.05)  # harrisonlace's frozen celery: one hard crack with a hollow body
WALNUT = (174943, 8.632, 0.065)  # two dry cracks 22 ms apart, then fragments
SPLINTER = (174943, 4.768, 0.06)  # a crack and the crackle of fibres giving after it

WHIP = 4.2  # the head's whips a second in a fight
WORLD = {"space": "world", "reach": 120.0}


# Helpers -------------------------------------------------------------------------------


def size_at(semitones: float) -> bt.Size:
    """A shark whose size rule moves its sounds by `semitones`; 0 is the mid size."""
    return bt.Size("take", 7.9 * 2.0 ** ((4.0 - semitones) / 3.7))


def spread(rng: np.random.Generator, take: int, takes: int, width: float = 1.5) -> float:
    """A take's pitch in semitones: the takes spread evenly over +-width, jittered, so
    no two are alike."""
    base = 0.0 if takes < 2 else -width + 2.0 * width * take / (takes - 1)
    return float(np.clip(base + rng.uniform(-0.2, 0.2) * width, -width, width))


def nudge(rng: np.random.Generator, width: float = 1.5) -> float:
    return db(float(rng.uniform(-width, width)))


def loudness(x: np.ndarray) -> float:
    """The loudest 50 ms, with a short sound padded so it isn't overrated."""
    return kit.burst_max(np.concatenate([x, np.zeros(samples(0.05))]))


class Mix:
    """A sound being layered: each layer set by its loudest 50 ms, in dB against the
    lead layer, with nothing shaving its peaks."""

    def __init__(self, seconds: float) -> None:
        self.out = np.zeros(samples(seconds))

    def add(self, x: np.ndarray, at: float = 0.0, level: float = 0.0) -> None:
        if np.max(np.abs(x)) > 0:
            place(self.out, x * db(level - loudness(x)), at)


def traced(segment: tuple[int, float, float], rng: np.random.Generator, ratio: float = 1.0, stretch: float = 1.0, tilt: float = 0.0, ticks: bool = True) -> np.ndarray:
    shape = sb.shape(segment)
    if not ticks:
        shape = trace.Shape(shape.env)
    return trace.render(shape, rng, ratio, stretch, tilt)


def struck(parts: list[Mode], length: float, rng: np.random.Generator, beat: float = 0.0, attack: float = 0.0003) -> np.ndarray:
    """Decaying modes struck at once. With `beat`, each mode is a pair a fraction of a
    percent apart, as a bar or shell's two near-equal modes are, so it shimmers instead
    of holding still."""
    n = samples(length)
    t = times(n)
    out = np.zeros(n)
    for m in parts:
        env = np.exp(-t / m.tau)
        if beat > 0:
            f2 = m.freq * (1.0 + beat * rng.uniform(0.3, 1.0))
            out += m.amp * env * (0.6 * np.sin(2 * np.pi * m.freq * t + rng.uniform(0, 6.3)) + 0.4 * np.sin(2 * np.pi * f2 * t + rng.uniform(0, 6.3)))
        else:
            out += m.amp * env * np.sin(2 * np.pi * m.freq * t + rng.uniform(0, 6.3))
    return kit.fade(out * attack_decay(n, attack, 1e9), 0.0, 0.004)


def tick(rng: np.random.Generator, hp: float = 1500.0, tau: float = 0.0003) -> np.ndarray:
    m = samples(0.0015)
    return butter(noise(m, rng) * decay(m, tau), "highpass", hp, 2)


def band(n: int, lo: float, hi: float, rng: np.random.Generator, order: int = 2) -> np.ndarray:
    return butter(noise(n, rng), "bandpass", (lo, min(hi, kit.SR * 0.45)), order)


def loop_events(length: float, rate: float, rng: np.random.Generator) -> np.ndarray:
    """Event times at about `rate` a second, irregular, over a loop's length."""
    count = rng.poisson(rate * length)
    return np.sort(rng.uniform(0.0, length, count))


# Eating whole ----------------------------------------------------------------------------


def snap(rng: np.random.Generator, take: int) -> np.ndarray:
    """bite_test's jaw snap: two woodblock clicks over a low knock."""
    return bt.jaw_snap(size_at(spread(rng, take, 4)), rng) * nudge(rng)


def slurp(rng: np.random.Generator, take: int) -> np.ndarray:
    """bite_test's slurp, a little longer so it ends as the fish reaches the mouth, and
    with a faint start so it begins on its frame."""
    size = size_at(spread(rng, take, 5))
    p, s = size.ratio, size.stretch
    length = rng.uniform(0.14, 0.16) * s
    n = samples(length)
    sweep = kit.sweep_freq(300.0 * p * rng.uniform(0.92, 1.08), 2000.0 * p * rng.uniform(0.9, 1.1), n)
    rise = kit.svf(noise(n, rng), sweep, 1.5) * (0.1 + (times(n) / length) ** 1.8)
    out = np.zeros(samples(length + 0.1))
    place(out, kit.fade(rise, 0.001, 0.008), 0.0)
    place(out, kit.bubble(rng.uniform(1300.0, 1800.0) * p, rng), length - 0.01, 0.5)
    return out * nudge(rng)


def throat(size: bt.Size, rng: np.random.Generator, wet: bool = True, harmonic: float = 0.0) -> np.ndarray:
    """bite_test's gulp (a throat click, a sine falling 400 -> 150 Hz, a 300 Hz bubble and
    a slosh), with a 2nd harmonic for phones when it's pitched low, and its wet layer
    optional."""
    p, s = size.ratio, size.stretch
    out = np.zeros(samples(0.35 * s))
    click = kit.modes([Mode(620.0 * p, 0.004, 1.0)], 0.02, rng)
    n = samples(0.12 * s)
    phase = kit.sweep_phase(400.0 * p, 150.0 * p, n)
    drop = (np.sin(phase) + harmonic * np.sin(2 * phase)) * attack_decay(n, 0.004, 0.035 * s)
    place(out, click, 0.0, 0.4)
    place(out, kit.fade(drop, 0.0005, 0.02), 0.008)
    if wet:
        m = samples(0.08)
        slosh = butter(noise(m, rng), "lowpass", 500.0 * p, 2) * attack_decay(m, 0.005, 0.02)
        place(out, kit.bubble(300.0 * p * rng.uniform(0.94, 1.06), rng, damping=2.5), 0.11 * s, 0.6)
        place(out, slosh, 0.01, 0.4)
    return out


def gulp(rng: np.random.Generator, take: int) -> np.ndarray:
    # bite_test's gulp with a faint 2nd harmonic: at mid size its fall ends under 300 Hz,
    # and the lowest take lost 2.5 LU on a phone without it
    return throat(size_at(spread(rng, take, 5)), rng, harmonic=0.4) * nudge(rng)


def inrush(size: bt.Size, rng: np.random.Generator) -> np.ndarray:
    """Water pouring into the mouth: turbulent noise at 150-800 Hz swelling and
    falling over a third of a second, full of small bubbles."""
    p, s = size.ratio, size.stretch
    length = rng.uniform(0.3, 0.36) * s
    n = samples(length)
    rush = band(n, 150.0 * p, 800.0 * p, rng)
    rush *= (0.45 + 0.55 * bt.flicker(n, 70.0, (0.004, 0.012), rng)) * (0.08 + attack_decay(n, 0.08 * s, 0.1 * s))

    def one(r: np.random.Generator, _: int) -> np.ndarray:
        return kit.bubble(float(np.exp(r.uniform(np.log(450), np.log(1500)))) * p, r, amp=float(r.lognormal(0, 0.4)), damping=1.5)

    fizz = kit.grains(length, 30, one, rng, spread=0.6)
    out = kit.normalise_peak(rush)
    place(out, kit.normalise_peak(fizz), 0.0, 0.35)
    return kit.fade(out, 0.0005, 0.03)


def bubble_burst(size: bt.Size, rng: np.random.Generator, count: int = 14) -> np.ndarray:
    """A pocket of air breaking up: bubbles of many sizes, most at once."""
    p, s = size.ratio, size.stretch

    def one(r: np.random.Generator, _: int) -> np.ndarray:
        return kit.bubble(float(np.exp(r.uniform(np.log(260), np.log(1200)))) * p, r, amp=float(r.lognormal(0, 0.45)), damping=1.8)

    return kit.grains(0.2 * s, count, one, rng, spread=0.35)


def gulp_big(rng: np.random.Generator, take: int) -> np.ndarray:
    size = size_at(spread(rng, take, 3, 1.0))
    s = size.stretch
    # water pours in with the prey, the throat gulps on it, and the air it brought
    # breaks out in bubbles
    mix = Mix(0.9 * s)
    mix.add(inrush(size, rng), 0.0, -3.0)
    mix.add(throat(size_at(size.semitones - 5.0), rng, harmonic=0.5), 0.1 * s, 0.0)  # the gulp of something big: 5 semitones down
    mix.add(bubble_burst(size, rng), 0.24 * s, -5.0)
    return mix.out


def gulp_dry(rng: np.random.Generator, take: int) -> np.ndarray:
    return throat(size_at(spread(rng, take, 2, 1.0)), rng, wet=False, harmonic=0.3) * nudge(rng, 1.0)


def bloop(f0: float, f1: float, length: float, rng: np.random.Generator) -> np.ndarray:
    """A wobbling sine gliding f0 -> f1 with fast vibrato that settles, and two
    harmonics so a phone hears it."""
    n = samples(length)
    t = times(n)
    wobble = 1.0 + 0.07 * np.exp(-t / 0.1) * np.sin(2 * np.pi * rng.uniform(17.0, 23.0) * t + rng.uniform(0, 6.3))
    phase = 2 * np.pi * np.cumsum(kit.sweep_freq(f0, f1, n) * wobble) / kit.SR
    x = np.sin(phase) + 0.45 * np.sin(2 * phase) + 0.18 * np.sin(3 * phase)
    return x * attack_decay(n, 0.012, length * 0.25)


def gel(rng: np.random.Generator, take: int) -> np.ndarray:
    k = semis(spread(rng, take, 3, 1.5))
    mix = Mix(0.4)
    mix.add(bloop(360.0 * k, 230.0 * k, 0.22, rng), 0.0, 0.0)
    mix.add(bloop(470.0 * k, 300.0 * k, 0.15, rng), rng.uniform(0.06, 0.09), -5.0)
    # the jelly itself: the sponge's squish, slower and lower, with its cracks' edges left out and a soft start
    goo = traced(sb.SQUISH, rng, 0.7 * k, 1.3, -3.0, ticks=False)
    mix.add(goo * attack_decay(len(goo), 0.015, 1e9), 0.0, -9.0)
    return mix.out


def woodblock(f: float, rng: np.random.Generator) -> np.ndarray:
    """A muted wooden knock, struck with something soft: a wooden bar's first modes
    (1, 2.76 and 5.4 times its fundamental), the upper ones quickly damped."""
    parts = [Mode(f, 0.016, 1.0), Mode(f * 1.7, 0.009, 0.5), Mode(f * 2.76, 0.006, 0.7), Mode(f * 5.4, 0.002, 0.1)]
    knock = struck(parts, 0.07, rng, attack=0.0012)
    m = samples(0.004)
    contact = butter(noise(m, rng) * decay(m, 0.0008), "lowpass", 1800.0, 2)
    place(knock, contact, 0.0, 0.25 * np.max(np.abs(knock)) / (np.max(np.abs(contact)) + 1e-9))
    return knock


def needs(rng: np.random.Generator, take: int) -> np.ndarray:
    out = np.zeros(samples(0.16))
    lead = rng.uniform(0.98, 1.02)
    place(out, woodblock(300.0 * lead, rng), 0.0)
    place(out, woodblock(262.0 * lead, rng), rng.uniform(0.055, 0.062), 0.8)
    return out


# The fight ----------------------------------------------------------------------------------


def heavy_clamp(size: bt.Size, rng: np.random.Generator) -> np.ndarray:
    """The jaws closing hard on a body: a thud that holds for 30 ms and then drops, as a
    compressed hit does, with its 2nd to 4th harmonics for phones, and a puff of water."""
    p, s = size.ratio, size.stretch
    n = samples(0.1 * s)
    t = times(n)
    phase = kit.sweep_phase(140.0 * p, 95.0 * p, n)
    body = 0.6 * np.sin(phase) + 0.8 * np.sin(2 * phase) + 0.6 * np.sin(3 * phase) + 0.35 * np.sin(4 * phase)
    env = np.clip(t / 0.002, 0, 1) * np.exp(-np.maximum(t - 0.03 * s, 0.0) / (0.012 * s))
    puff = band(n, 200.0 * p, 1500.0 * p, rng) * attack_decay(n, 0.001, 0.012)
    return body * env + 0.3 * kit.normalise_peak(puff) * 2.0


def hold(rng: np.random.Generator, take: int) -> np.ndarray:
    size = size_at(spread(rng, take, 3, 1.0))
    mix = Mix(0.35 * size.stretch)
    mix.add(heavy_clamp(size, rng), 0.0, 0.0)
    mix.add(traced(sb.SQUISH, rng, 0.9 * size.ratio, size.stretch), 0.004, -3.0)
    return mix.out


def thrash(rng: np.random.Generator, take: int) -> np.ndarray:
    """One loop for the hold: churned water pulsing with the head's 4.2 whips a second,
    bubbles on each whip, wet chewing (the sponge traced) on every other one, and the
    prey's fins fluttering. Twelve whips long, so the pulse runs on across the join."""
    cycles = 12
    body = cycles / WHIP
    total = body + 0.25
    n = samples(total)
    t = times(n)
    whip = np.abs(np.sin(np.pi * WHIP * t)) ** 3
    churn = butter(band(n, 110.0, 1200.0, rng), "lowpass", 1200.0, 2) * (0.3 + whip)
    out = kit.normalise_peak(churn)
    bubbles = np.zeros(n)
    chews = np.zeros(n)
    for k in range(cycles + 1):
        at = (k + 0.5) / WHIP
        for _ in range(int(rng.integers(2, 5))):
            place(bubbles, kit.bubble(float(rng.uniform(400, 1500)), rng, amp=float(rng.uniform(0.6, 1.0))), at + rng.uniform(-0.03, 0.05))
        if k % 2 == 1:
            # without the cracks' restored edges, which spiked to 15 kHz on every chew of the loop
            chew = traced(sb.SQUISH, rng, rng.uniform(0.75, 0.95), rng.uniform(0.7, 0.95), -3.0, ticks=False)
            place(chews, chew * db(-loudness(chew)) * rng.uniform(0.85, 1.0), at + rng.uniform(-0.02, 0.02))
    fins = band(n, 500.0, 1400.0, rng) * (0.4 + 0.6 * np.abs(np.sin(np.pi * 26.0 * t)))
    place(out, kit.normalise_peak(bubbles), 0.0, 0.35)
    place(out, kit.normalise_peak(chews), 0.0, 0.7)
    place(out, kit.normalise_peak(fins), 0.0, 0.12)
    return fxspec.loopify(out)


def strain(n: int, centre: float, rng: np.random.Generator, period: float) -> np.ndarray:
    """A tight rubbery strain: a noise band about `centre` that wavers as the tension
    does, roughened by stick-slip grains at irregular times. No steady pitch."""
    t = times(n)
    wave = 1.0 + 0.06 * np.sin(2 * np.pi * t / period) + 0.02 * np.sin(2 * np.pi * 3 * t / period + 1.0)
    x = kit.svf(noise(n, rng), centre * wave, 4.0)
    grains = bt.flicker(n, 80.0, (0.003, 0.008), rng, sigma=0.5)
    up = kit.svf(noise(n, rng), 2.0 * centre * wave, 4.0)
    return kit.normalise_peak(x * (0.35 + 0.65 * grains)) + 0.25 * kit.normalise_peak(up * (0.3 + grains))


def tow(rng: np.random.Generator, take: int) -> np.ndarray:
    body = 3.0
    n = samples(body + 0.25)
    return fxspec.loopify(strain(n, 470.0, rng, 1.5))


def towed(rng: np.random.Generator, take: int) -> np.ndarray:
    """Being dragged: a heavy low churn surging four times a loop, each surge swelling
    slowly and cut off short as if pulled backwards, bubbles all through, and the
    strain three semitones lower."""
    body = 3.0
    n = samples(body + 0.25)
    t = times(n)
    u = (t * 4.0 / body) % 1.0
    surge = np.where(u < 0.85, (u / 0.85) ** 1.6, (1.0 - u) / 0.15)
    surge = np.convolve(surge, np.ones(samples(0.02)) / samples(0.02), mode="same")
    churn = band(n, 90.0, 700.0, rng) * (0.4 + 0.6 * surge)
    out = kit.normalise_peak(churn)
    bubbles = np.zeros(n)
    for at in loop_events(body + 0.25, 45.0, rng):
        place(bubbles, kit.bubble(float(np.exp(rng.uniform(np.log(220), np.log(800)))), rng, amp=float(rng.lognormal(0, 0.3)), damping=2.0), float(at))
    place(out, kit.normalise_peak(bubbles), 0.0, 0.3)
    place(out, strain(n, 470.0 * semis(-3.0), rng, 0.75), 0.0, 0.45)
    return fxspec.loopify(out)


# Tears: flesh ---------------------------------------------------------------------------------


def tear_flesh(rng: np.random.Generator, take: int) -> np.ndarray:
    return sb.crunchy(size_at(spread(rng, take, 4, 0.8)), int(rng.integers(1, 2**31)))


def tear_meat(rng: np.random.Generator, take: int) -> np.ndarray:
    return sb.meaty(size_at(spread(rng, take, 4, 0.8)), int(rng.integers(1, 2**31)))


def tear_whale(rng: np.random.Generator, take: int) -> np.ndarray:
    """Blubber: the sponge's squish and the carcass's rip 10 semitones down and darker,
    the ribs a bundle of frozen celery breaking, a heavy thud and a low whoomph, all
    inside 400 ms."""
    size = size_at(spread(rng, take, 3, 0.8))
    r, st = size.ratio, size.stretch
    down = semis(-10.0)
    mix = Mix(0.5 * st)
    mix.add(heavy_clamp(size_at(size.semitones - 3.0), rng), 0.0, -7.0)
    mix.add(traced(sb.SQUISH, rng, r * down, 1.15 * st, -2.5), 0.002, -3.0)
    mix.add(traced(sb.TEAR, rng, r * down, 0.8 * st, -2.5), 0.04 * st, 0.0)
    mix.add(traced(RIBS, rng, r * semis(-5.0), 0.8 * st, -1.5), 0.09 * st, -1.0)
    mix.add(bt.whoomph(size_at(size.semitones - 3.0), rng), 0.12 * st, -7.0)
    return kit.fade(mix.out[: samples(0.42 * st)], 0.0, 0.04)


def tear_giant(rng: np.random.Generator, take: int) -> np.ndarray:
    """A monster's hide: the carcass's rip an octave down, the squish 9 down, a rubbery
    stretch rising under it, a heavy thud and a whoomph, every layer short."""
    size = size_at(spread(rng, take, 3, 0.8))
    r, st = size.ratio, size.stretch
    mix = Mix(0.45 * st)
    mix.add(heavy_clamp(size_at(size.semitones - 3.0), rng), 0.0, -6.0)
    mix.add(traced(sb.SQUISH, rng, r * semis(-9.0), 1.0 * st, -2.0), 0.004, -3.0)
    mix.add(traced(sb.TEAR, rng, r * semis(-12.0), 0.75 * st, -2.0), 0.02 * st, 0.0)
    mix.add(bt.rip(size_at(size.semitones - 5.0), rng), 0.03 * st, -8.0)
    mix.add(bt.whoomph(size_at(size.semitones - 4.0), rng), 0.02 * st, -7.0)
    return kit.fade(mix.out[: samples(0.4 * st)], 0.0, 0.04)


def hollow_knock(f: float, rng: np.random.Generator) -> np.ndarray:
    """A knock on something hollow and hard, like a gourd or a shell: a strong mode at
    800 Hz-1.5 kHz, one a fifth up and a cavity mode under it."""
    parts = [Mode(f, 0.022, 1.0), Mode(f * 1.5, 0.012, 0.5), Mode(f * 0.62, 0.016, 0.4), Mode(f * 2.3, 0.005, 0.2)]
    knock = struck(parts, 0.09, rng, attack=0.0004)
    place(knock, tick(rng, 1000.0), 0.0, 1.2 * np.max(np.abs(knock)))
    return knock


def tear_shell(rng: np.random.Generator, take: int) -> np.ndarray:
    """A shell cracking: frozen celery's hardest crack and a walnut-like double crack,
    a hollow knock, and the belly bars clacking like wood."""
    size = size_at(spread(rng, take, 3, 0.8))
    r, st = size.ratio, size.stretch
    mix = Mix(0.35 * st)
    mix.add(bt.clamp(size, rng), 0.0, -10.0)
    mix.add(traced(SHELL, rng, 0.85 * r, st), 0.0, 0.0)
    mix.add(traced(WALNUT, rng, 0.8 * r, st), 0.018 * st, -3.0)
    mix.add(hollow_knock(rng.uniform(900.0, 1150.0) * r, rng), 0.001, -4.0)
    clack = np.zeros(samples(0.08))
    f = rng.uniform(620.0, 780.0) * r
    place(clack, woodblock(f, rng), 0.0)
    place(clack, woodblock(f * rng.uniform(1.08, 1.18), rng), rng.uniform(0.015, 0.025), 0.6)
    mix.add(clack, 0.05 * st, -8.0)
    return mix.out


def sucker(size: bt.Size, rng: np.random.Generator) -> np.ndarray:
    """A suction cup letting go, as plungers on glass: a wet smack, a burst of the
    cup's cavity ringing and a short tone dropping as it opens."""
    p = size.ratio
    n = samples(0.025)
    f0 = rng.uniform(900.0, 1400.0) * p
    out = np.sin(kit.sweep_phase(f0, f0 * 0.55, n)) * attack_decay(n, 0.0006, 0.0045)
    place(out, kit.normalise_peak(band(n, 500.0 * p, 2500.0 * p, rng) * decay(n, 0.003)), 0.0, 0.7)
    m = samples(0.003)
    place(out, butter(noise(m, rng) * decay(m, 0.0008), "highpass", 800.0, 2), 0.0, 0.6)
    place(out, kit.bubble(rng.uniform(1000.0, 1500.0) * p, rng, damping=2.0), 0.004, 0.25)
    return out


def tear_squid(rng: np.random.Generator, take: int) -> np.ndarray:
    """No bones: the sponge's squish slowed and lowered into a rubbery squelch, the
    rip far down as the flesh stretches, and suckers popping off."""
    size = size_at(spread(rng, take, 3, 0.8))
    r, st = size.ratio, size.stretch
    mix = Mix(0.5 * st)
    mix.add(bt.clamp(size, rng), 0.0, -10.0)
    mix.add(traced(sb.SQUISH, rng, 0.75 * r, 1.5 * st), 0.003, 0.0)
    mix.add(traced(sb.TEAR, rng, 0.45 * r, 0.9 * st), 0.04 * st, -5.0)
    for k, at in enumerate(np.sort(rng.uniform(0.06, 0.3, int(rng.integers(3, 6))))):
        mix.add(sucker(size, rng), float(at) * st, -3.0 - 1.5 * k + rng.uniform(-1, 1))
    return mix.out


# Tears: people, wood, metal ---------------------------------------------------------------------


def plastic_click(f: float, rng: np.random.Generator) -> np.ndarray:
    """A hard plastic click under 10 ms: stiff, quickly damped modes at 2-4 kHz."""
    parts = [Mode(f, 0.0014, 1.0), Mode(f * 1.37, 0.001, 0.6), Mode(f * 1.93, 0.0006, 0.3)]
    click = struck(parts, 0.009, rng, attack=0.0001)
    place(click, tick(rng, 1500.0, 0.0002), 0.0, 0.8 * np.max(np.abs(click)))
    return click


def tear_person(rng: np.random.Generator, take: int) -> np.ndarray:
    """A toy brick coming off: a click, the seat letting go a moment later, the brick's
    hollow body and a dry plock. No squish, no crack, no voice."""
    k = semis(spread(rng, take, 4, 1.5))
    out = np.zeros(samples(0.08))
    place(out, plastic_click(2900.0 * k * rng.uniform(0.95, 1.05), rng), 0.0)
    place(out, plastic_click(2300.0 * k * rng.uniform(0.95, 1.05), rng), rng.uniform(0.009, 0.014), 0.55)
    place(out, struck([Mode(1150.0 * k, 0.005, 1.0), Mode(1680.0 * k, 0.0035, 0.6)], 0.03, rng), 0.0005, 0.35)
    n = samples(0.025)
    plock = np.sin(kit.sweep_phase(1500.0 * k, 800.0 * k, n)) * attack_decay(n, 0.0005, 0.005)
    place(out, plock, rng.uniform(0.011, 0.015), 0.5)
    return out * nudge(rng)


def tear_wood(rng: np.random.Generator, take: int) -> np.ndarray:
    """Planking giving way: frozen celery's crack squeezed and lowered into a dry
    splinter at 2-5 kHz, three or four resonant fibre ticks, and a hollow hull thud
    at 100-250 Hz that doesn't ring."""
    k = semis(spread(rng, take, 3, 1.0))
    mix = Mix(0.3)
    splinter = butter(traced(SPLINTER, rng, 0.62 * k, 0.5), "bandpass", (1500.0, 7000.0), 2)
    mix.add(splinter, 0.002, 0.0)
    ticks = np.zeros(samples(0.05))
    for at in np.sort(rng.uniform(0.004, 0.028, int(rng.integers(3, 5)))):
        f = rng.uniform(2000.0, 4500.0) * k
        place(ticks, struck([Mode(f, rng.uniform(0.0015, 0.003), 1.0), Mode(f * 1.6, 0.001, 0.4)], 0.012, rng), float(at), rng.uniform(0.4, 1.0))
    mix.add(ticks, 0.002, -5.0)
    hull = [Mode(130.0 * k, 0.03, 1.0), Mode(215.0 * k, 0.025, 0.8), Mode(345.0 * k, 0.018, 0.75), Mode(520.0 * k, 0.012, 0.5), Mode(760.0 * k, 0.007, 0.3)]
    thud = struck(hull, 0.15, rng, attack=0.001)
    m = samples(0.012)
    place(thud, butter(noise(m, rng) * decay(m, 0.003), "lowpass", 1200.0, 2), 0.0, 0.5 * np.max(np.abs(thud)))
    mix.add(thud, 0.0, -2.0)
    return mix.out


def bar_modes(base: float, rng: np.random.Generator) -> list[Mode]:
    """Three steel bars of a cage, each ringing at a beam's modes (1, 2.756 and 5.404
    times its fundamental), the higher partials dying faster: nine partials between
    300 Hz and 3 kHz. The bars are nearly the same length, so their fundamentals sit
    within a semitone and beat against each other; spread wider, three of them made a
    chord."""
    parts = []
    for bar, ratio in enumerate((1.0, rng.uniform(1.035, 1.06), rng.uniform(0.94, 0.965))):
        f0 = base * ratio
        for mult, amp in ((1.0, 1.0), (2.756, 0.75), (5.404, 0.45)):
            f = f0 * mult
            tau = 0.26 * (f / 350.0) ** -0.6
            parts.append(Mode(f, tau, amp * rng.uniform(0.7, 1.0) * (1.0 if bar == 0 else 0.8)))
    return parts


def clang(rng: np.random.Generator, lo: float = 1200.0, hi: float = 3200.0, count: int = 7) -> np.ndarray:
    """A metal strike's first moments: a burst of dense, short-lived modes."""
    parts = [Mode(rng.uniform(lo, hi), rng.uniform(0.004, 0.012), rng.uniform(0.3, 0.6)) for _ in range(count)]
    out = struck(parts, 0.06, rng, attack=0.0002)
    m = samples(0.004)
    place(out, butter(noise(m, rng) * decay(m, 0.0012), "bandpass", (800.0, 4000.0), 2), 0.0, 0.8 * np.max(np.abs(out)))
    return out


def scrape(rng: np.random.Generator, length: float) -> np.ndarray:
    """Teeth dragging across a bar: noise at 2-6 kHz, rough with stick-slip."""
    n = samples(length)
    x = band(n, 2000.0, 6000.0, rng) * (0.25 + bt.flicker(n, 900.0, (0.0005, 0.0015), rng))
    return x * attack_decay(n, 0.003, length * 0.4)


def chain(rng: np.random.Generator) -> np.ndarray:
    """A cable's chain clanking: five to eight small links knocking, each a few
    quickly dying modes, the first pulling taut with a lower clunk."""
    out = np.zeros(samples(0.35))
    at = 0.0
    for k in range(int(rng.integers(5, 9))):
        f = rng.uniform(1300.0, 2800.0)
        parts = [Mode(f, 0.012, 1.0), Mode(f * 1.53, 0.007, 0.5), Mode(f * 2.21, 0.004, 0.25)]
        if k == 0:
            parts += [Mode(rng.uniform(600.0, 850.0), 0.016, 0.9)]
        link = struck(parts, 0.05, rng, attack=0.0002)
        place(link, tick(rng), 0.0, 0.6 * np.max(np.abs(link)))
        place(out, link, at, float(rng.lognormal(0, 0.3)) * (1.0 - 0.07 * k))
        at += float(rng.gamma(2.0, 0.014))
    return out


def tear_cage(rng: np.random.Generator, take: int) -> np.ndarray:
    """The crash of metal: teeth scrape the bars, the bars ring with inharmonic
    partials and rattle in their fittings, the cable's chain clanks and the catamaran's
    hull thuds."""
    length = 1.5
    mix = Mix(length)
    base = rng.uniform(340.0, 420.0)
    parts = bar_modes(base, rng)
    bars = np.zeros(samples(length))
    at, strength = 0.0, 1.0
    for k in range(int(rng.integers(3, 6))):  # the first strike and 2-4 rattles
        hit = struck(parts, length, rng, beat=0.003, attack=0.0003)
        place(hit, clang(rng), 0.0, 0.8 * np.max(np.abs(hit)))
        place(bars, hit, at, strength)
        at += rng.uniform(0.03, 0.06)
        strength *= rng.uniform(0.45, 0.6)
    mix.add(bars, 0.0, 0.0)
    for k, at in enumerate((0.0, rng.uniform(0.04, 0.07), rng.uniform(0.09, 0.13))[: int(rng.integers(2, 4))]):
        mix.add(scrape(rng, rng.uniform(0.02, 0.06)), float(at), -9.0 - 2.0 * k)
    mix.add(chain(rng), rng.uniform(0.05, 0.09), -9.0)
    hull = [Mode(95.0, 0.05, 1.0), Mode(160.0, 0.04, 0.8), Mode(270.0, 0.03, 0.7), Mode(410.0, 0.022, 0.5)]
    thud = struck(hull, 0.25, rng, attack=0.0015)
    m = samples(0.02)
    place(thud, butter(noise(m, rng) * decay(m, 0.006), "lowpass", 600.0, 2), 0.0, 0.4 * np.max(np.abs(thud)))
    mix.add(thud, rng.uniform(0.01, 0.02), -6.0)
    return mix.out


def steel_shell(f0: float, rng: np.random.Generator, length: float, tau0: float, ratios: tuple[float, ...], amps: tuple[float, ...]) -> np.ndarray:
    """A big steel shell ringing: a dense set of inharmonic modes on a low fundamental,
    each a slowly beating pair (under 2 Hz, so a long ring doesn't warble), the higher
    ones dying sooner."""
    parts = []
    for ratio, amp in zip(ratios, amps):
        f = f0 * ratio * rng.uniform(0.98, 1.02)
        parts.append(Mode(f, tau0 * ratio**-0.55, amp * rng.uniform(0.8, 1.0)))
    return struck(parts, length, rng, beat=0.002, attack=0.002)


# A thick shell's modes are dense and irregular; these keep clear of 1.5, 2, 3 and 4,
# which made the first set ring like a chord
HULL_RATIOS = (1.0, 1.39, 1.87, 2.29, 2.71, 3.18, 3.62, 4.31, 5.23, 6.17)
HULL_AMPS = (0.5, 0.45, 0.6, 0.7, 0.8, 0.75, 0.65, 0.5, 0.4, 0.3)


def dull_clank(f: float, rng: np.random.Generator) -> np.ndarray:
    """A dull clank on thick steel: a dark noise thump and three short mid modes."""
    out = struck([Mode(f, 0.025, 1.0), Mode(f * 1.41, 0.018, 0.6), Mode(f * 2.13, 0.01, 0.35)], 0.12, rng, attack=0.0004)
    m = samples(0.02)
    place(out, butter(noise(m, rng) * decay(m, 0.005), "lowpass", 2500.0, 2), 0.0, 0.9 * np.max(np.abs(out)))
    return out


def tear_hull(rng: np.random.Generator, take: int) -> np.ndarray:
    """Thick steel: a dull clank as the teeth hit, the hull booming on a fundamental
    near 130 Hz for two or three seconds with nothing above 3 kHz, and a bulkhead
    cracking as a second, duller clank."""
    length = 3.1
    mix = Mix(length)
    boom = steel_shell(rng.uniform(120.0, 145.0), rng, length, 0.62, HULL_RATIOS, HULL_AMPS)
    boom *= np.clip((length - 0.1 - times(len(boom))) / 0.9, 0.0, 1.0)  # fade the last of the ring by 3 s
    mix.add(boom, 0.0, 0.0)
    mix.add(dull_clank(rng.uniform(520.0, 680.0), rng), 0.0, 1.0)
    mix.add(dull_clank(rng.uniform(380.0, 500.0), rng), rng.uniform(0.18, 0.3), -5.0)
    mix.add(bt.whoomph(size_at(-4.0), rng), 0.0, -10.0)
    return mix.out


def tear_alu(rng: np.random.Generator, take: int) -> np.ndarray:
    """Thin aluminium: sheet modes at 400-900 Hz dying in a third of a second, a
    crumple of about 40 fast clicks at 1-4 kHz, and a short crackle of sparks."""
    length = 0.5
    mix = Mix(length)
    parts = [Mode(rng.uniform(400.0, 900.0), rng.uniform(0.05, 0.09), float(rng.lognormal(0, 0.3))) for _ in range(10)]
    parts += [Mode(rng.uniform(900.0, 1800.0), rng.uniform(0.02, 0.04), 0.5 * float(rng.lognormal(0, 0.3))) for _ in range(4)]
    sheet = struck(parts, length, rng, attack=0.0003)
    m = samples(0.004)
    place(sheet, butter(noise(m, rng) * decay(m, 0.001), "bandpass", (800.0, 5000.0), 2), 0.0, 0.7 * np.max(np.abs(sheet)))
    mix.add(sheet, 0.0, 0.0)
    crumple = np.zeros(samples(0.2))
    for at in np.sort(rng.gamma(1.6, 0.15 / 3.2, int(rng.integers(36, 45)))):
        if at < 0.18:
            f = float(np.exp(rng.uniform(np.log(1000.0), np.log(4000.0))))
            click = struck([Mode(f, rng.uniform(0.0004, 0.0012), 1.0)], 0.005, rng, attack=0.0001)
            place(crumple, click, float(at), float(rng.lognormal(0, 0.6)) * (1.0 - at / 0.25))
    mix.add(crumple, 0.003, -3.0)
    n = samples(rng.uniform(0.12, 0.17))
    sparks = np.zeros(n)
    for at in loop_events(n / kit.SR, 350.0, rng):
        place(sparks, tick(rng, 2000.0, 0.00015), float(at), float(rng.lognormal(0, 0.9)))
    sizzle = band(n, 3000.0, 7000.0, rng) * bt.flicker(n, 200.0, (0.001, 0.003), rng)
    sparks = (sparks + 0.05 * sizzle) * attack_decay(n, 0.004, n / kit.SR * 0.4)
    mix.add(sparks, rng.uniform(0.03, 0.06), -12.0)
    return mix.out


# Around every bite ----------------------------------------------------------------------------


def pop(rng: np.random.Generator, take: int) -> np.ndarray:
    return bt.pop(size_at(spread(rng, take, 4)), rng) * nudge(rng)


def whoosh(rng: np.random.Generator, take: int) -> np.ndarray:
    """bite_test's whoosh, with an attack that begins on the frame."""
    size = size_at(spread(rng, take, 3, 1.0))
    p, s = size.ratio, size.stretch
    length = rng.uniform(0.36, 0.42) * s
    n = samples(length)
    t = times(n)
    x = kit.svf(noise(n, rng), kit.sweep_freq(1400.0 * p * rng.uniform(0.9, 1.1), 350.0 * p * rng.uniform(0.9, 1.1), n), 1.3)
    a = 0.07 * s
    env = np.clip(t / a, 0.0, 1.0) ** 0.7 * np.exp(-np.maximum(t - a, 0.0) / (0.12 * s))
    return kit.fade(x * env, 0.0, 0.02)


def bonk(size: bt.Size, rng: np.random.Generator) -> np.ndarray:
    """A soft rubbery bonk: a sine falling 200 -> 120 Hz over 60 ms, with harmonics for
    phones and a dull thup on its start."""
    p, s = size.ratio, size.stretch
    n = samples(0.07 * s)
    phase = kit.sweep_phase(200.0 * p, 120.0 * p, n)
    x = (np.sin(phase) + 0.7 * np.sin(2 * phase) + 0.4 * np.sin(3 * phase)) * attack_decay(n, 0.003, 0.018 * s)
    m = samples(0.008)
    place(x, butter(noise(m, rng) * decay(m, 0.002), "lowpass", 1200.0, 2), 0.0, 0.5)
    return kit.fade(x, 0.0, 0.01)


def nick(rng: np.random.Generator, take: int) -> np.ndarray:
    """Teeth skidding off skin: the carcass's rip squeezed into 65 ms and kept above
    2 kHz, and a rubbery bonk."""
    size = size_at(spread(rng, take, 3, 1.0))
    p, s = size.ratio, size.stretch
    mix = Mix(0.2 * s)
    skid = butter(traced(sb.TEAR, rng, p, 0.25 * s), "highpass", 2000.0, 2)
    mix.add(skid * attack_decay(len(skid), 0.003, 0.025 * s), 0.0, 0.0)
    mix.add(bonk(size, rng), 0.012 * s, -2.0)
    return mix.out


def skate(rng: np.random.Generator) -> np.ndarray:
    """Teeth skating on steel: a rough scrape at 2-6 kHz with a few short metallic
    ticks in it."""
    length = rng.uniform(0.09, 0.13)
    out = scrape(rng, length)
    out = kit.normalise_peak(out)
    for at in np.sort(rng.uniform(0.0, length * 0.8, int(rng.integers(3, 6)))):
        f = rng.uniform(2200.0, 3600.0)
        place(out, struck([Mode(f, rng.uniform(0.003, 0.006), 1.0), Mode(f * 1.47, 0.002, 0.4)], 0.02, rng), float(at), rng.uniform(0.3, 0.6))
    return out


def nick_hull(rng: np.random.Generator, take: int) -> np.ndarray:
    """Teeth skating off a ship or sub, and a dull low dong: the thick steel an octave
    down, with harmonics of its fundamental so a phone hears it."""
    length = 1.6
    mix = Mix(length)
    mix.add(skate(rng), 0.0, 0.0)
    f0 = rng.uniform(62.0, 74.0)
    dong = steel_shell(f0, rng, length, 0.45, HULL_RATIOS[:6], (0.8, 0.5, 0.6, 0.4, 0.4, 0.3))
    harm = struck([Mode(f0 * h, 0.3 / h**0.5, a) for h, a in ((3, 0.4), (4, 0.6), (5, 0.8), (6, 0.8), (7, 0.6), (8, 0.45), (10, 0.25))], length, rng, beat=0.002, attack=0.002)
    dong = 0.6 * kit.normalise_peak(dong) + kit.normalise_peak(harm)
    dong *= np.clip((length - 0.05 - times(len(dong))) / 0.6, 0.0, 1.0)
    mix.add(dong, 0.006, -1.0)
    mix.add(dull_clank(rng.uniform(450.0, 600.0), rng), 0.006, -6.0)
    return mix.out


def burst(rng: np.random.Generator, take: int) -> np.ndarray:
    """A person going in a burst, like a toy: a cartoon pop and a puff, two smaller pops
    and a scatter of brick clicks."""
    out = np.zeros(samples(0.4))
    for k, (at, f, gain) in enumerate(((0.0, 1300.0, 1.0), (rng.uniform(0.025, 0.035), 1650.0, 0.5), (rng.uniform(0.05, 0.07), 1500.0, 0.35))):
        f *= rng.uniform(0.94, 1.06)
        n = samples(0.035)
        phase = kit.sweep_phase(f, f * 0.5, n)
        tone = (np.sin(phase) + 0.3 * np.sin(2 * phase)) * attack_decay(n, 0.0005, 0.008)
        puff = band(n, 500.0, 3000.0, rng) * attack_decay(n, 0.0005, 0.01)
        place(out, kit.normalise_peak(tone) + 0.55 * kit.normalise_peak(puff), at, gain)
    for k, at in enumerate(np.sort(rng.uniform(0.04, 0.3, int(rng.integers(7, 11))))):
        place(out, plastic_click(rng.uniform(2200.0, 3400.0), rng), float(at), 0.3 * (1.0 - 0.07 * k) * rng.uniform(0.6, 1.0))
    return out


# The family --------------------------------------------------------------------------------------

EFFECTS: list[fxspec.Effect] = [
    fxspec.Effect("bite.snap", snap, "The jaw snap on every bite move, on the animation's frame: two woodblock clicks over a low knock (synthetic, as heard in the school test).", takes=4, level=-24.0, sized=True, gap=0.3),
    fxspec.Effect("bite.slurp", slurp, "A small fish sucked into the mouth over 0.18 s: a wet rising whoosh into one small bubble (synthetic).", takes=5, level=-38.0, sized=True, gap=0.08, voices=2),
    fxspec.Effect("bite.gulp", gulp, "A small fish swallowed whole after the snap: a throat click, a falling gulp and a bubble (synthetic, as heard in the school test).", takes=5, level=-26.0, sized=True),
    fxspec.Effect("bite.gulp_big", gulp_big, "Something big swallowed whole: the gulp five semitones lower, water pouring in and a burst of bubbles (synthetic).", takes=3, level=-24.0, sized=True),
    fxspec.Effect("bite.gulp_dry", gulp_dry, "A person swallowed whole: the gulp with no water or bubble in it (synthetic).", takes=2, level=-28.0, sized=True),
    fxspec.Effect("bite.gel", gel, "A jellyfish or small squid swallowed: a soft wobbling bloop over a squish traced from a wet sponge.", takes=3, level=-30.0),
    fxspec.Effect("bite.needs", needs, "The prey is too big for you: two soft wooden knocks falling a step, with no teeth (synthetic).", takes=2, level=-32.0, gap=1.5),
    fxspec.Effect("bite.hold", hold, "The jaws locking onto a body for a fight: a heavy thud and a short squish traced from a wet sponge.", takes=3, level=-24.0, sized=True),
    fxspec.Effect("bite.thrash", thrash, "Loop under a fight's thrashing: churned water pulsing with the head's whips, bubbles and wet chewing traced from a sponge.", level=-30.0, sized=True, loop=True, voices=1),
    fxspec.Effect("bite.tow", tow, "Loop while you're towing your prey and winning: a tight rubbery strain (synthetic).", level=-36.0, loop=True, voices=1),
    fxspec.Effect("bite.towed", towed, "Loop while your prey is towing you and you're losing: heavy low churn surging backwards, bubbles and a lower strain (synthetic).", level=-34.0, loop=True, voices=1),
    fxspec.Effect("bite.tear.flesh", tear_flesh, "A chunk torn from a bony fish: the approved crunchy single bite, traced from celery, an apple and a sponge.", takes=4, level=-20.0, sized=True, **WORLD),
    fxspec.Effect("bite.tear.meat", tear_meat, "A chunk torn from a shark or other flesh: the approved meaty single bite, traced from a chicken carcass and a sponge.", takes=4, level=-20.0, sized=True, **WORLD),
    fxspec.Effect("bite.tear.whale", tear_whale, "A chunk torn from a whale: a huge low blubber rip with ribs cracking, under 400 ms, traced from the carcass, sponge and frozen celery.", takes=3, level=-20.0, sized=True, **WORLD),
    fxspec.Effect("bite.tear.shell", tear_shell, "A bite through a turtle's or giant crab's shell: a walnut-like crunch traced from frozen celery, with a hollow knock and wooden clacks (synthetic).", takes=3, level=-21.0, sized=True, **WORLD),
    fxspec.Effect("bite.tear.squid", tear_squid, "A chunk torn from a giant squid or kraken: a rubbery squelch traced from a sponge and the carcass, with suckers popping off (synthetic).", takes=3, level=-21.0, sized=True, **WORLD),
    fxspec.Effect("bite.tear.person", tear_person, "A limb off a person: a toy plastic click-pop like a brick coming off, with no squish, crack or voice (synthetic).", takes=4, level=-24.0, **WORLD),
    fxspec.Effect("bite.tear.wood", tear_wood, "A bite out of the fishing boat: a dry splinter traced from frozen celery and a hollow hull thud that doesn't ring (synthetic thud).", takes=3, level=-21.0, **WORLD),
    fxspec.Effect("bite.tear.cage", tear_cage, "A bite out of the cage tour boat: teeth scrape the bars, the bars ring and rattle, a chain clanks and the hull thuds (synthetic steel).", takes=3, level=-22.0, **WORLD),
    fxspec.Effect("bite.tear.hull", tear_hull, "A bite out of a sub: a dull clank and a deep steel boom ringing for two or three seconds, with a bulkhead clanking (synthetic steel).", takes=3, level=-22.0, **WORLD),
    fxspec.Effect("bite.tear.alu", tear_alu, "A bite out of an aircraft: thin aluminium ringing short, crumpling clicks and a crackle of sparks (synthetic).", takes=3, level=-22.0, **WORLD),
    fxspec.Effect("bite.tear.giant", tear_giant, "A chunk torn from a giant or monster: a deep, short rubbery tear traced from the carcass and a sponge, far down.", takes=3, level=-21.0, sized=True, **WORLD),
    fxspec.Effect("bite.pop", pop, "The chunk coming free on every tear: a quiet falling pop and a bubble (synthetic).", takes=4, level=-34.0, **WORLD),
    fxspec.Effect("bite.whoosh", whoosh, "The prey thrown and the shark yanked, as one water whoosh sweeping down (synthetic).", takes=3, level=-30.0, sized=True, **WORLD),
    fxspec.Effect("bite.nick", nick, "A glancing bite that bounces off: teeth skidding, traced from the carcass's rip, and a soft rubbery bonk.", takes=3, level=-26.0, sized=True),
    fxspec.Effect("bite.nick_hull", nick_hull, "A glancing bite off a ship or sub: teeth skating on steel and a dull low dong (synthetic steel).", takes=2, level=-26.0),
    fxspec.Effect("bite.burst", burst, "A finished person going in a burst: a short cartoon pop and a scatter of toy brick clicks (synthetic).", takes=2, level=-28.0),
]


if __name__ == "__main__":
    fxspec.preview(EFFECTS, HERE / "out" / "fx" / "bite")
