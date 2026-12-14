"""What one sound effect is, for the game's sound banks, and the checks every one passes.

Each family module (fx_bite.py, fx_body.py, fx_world.py, fx_ui.py) lists `EFFECTS`, a
list of `Effect`. `build_banks.py` renders every take of every effect, checks it,
normalises it, packs each family into one audio file (a bank) with silence between
sounds, and writes `src/shared/Sfx/SfxBank.luau`, which tells the game where each take
starts, how long it is and how loud to play it. The game plays a take as a region of
its bank (`Sound.PlaybackRegion`), so a whole family is one upload.

Levels are the loudest 50 ms, K-weighted like LUFS (`sfxkit.burst_max`), as the game
should play it at full volume. A file in a bank is always stored at -6 dBTP; the game
gets the rest of the way with `Sound.Volume`. Reference points (the developer approved
the single bites at -20, 2026-11-07):

    -20  the tear / a single bite: the loudest sound in the game
    -22  a belly flop, the cage's metal crash
    -24  the jaw snap, a clean dive, being gripped
    -26  the gulp, the boost dash, a nick
    -30  a creature or vehicle 10 studs away, window open/close, confirm
    -34  UI press and tap, the swim rush loop at a dash
    -38  the slurp (about 20 dB under a tear when the school's 2.5 a second are summed), beds
    -44  bones landing, the hover tick (the quietest sound in the game)

Sizes: an effect with `sized=True` is rendered at a mid-size shark (16.7 studs, where
the size rule shifts nothing) and the game plays it `4 - 3.7 * log2(length / 7.9)`
semitones away by PlaybackSpeed, so a starter hears it 4 semitones higher and shorter.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

import sfxkit as kit

SPACES = ("own", "world", "ui")


@dataclass(frozen=True)
class Effect:
    key: str  # the game's name, "family.name": bite.snap, body.boost, world.orca, ui.press
    make: Callable[[np.random.Generator, int], np.ndarray]  # (rng, take) -> mono at 48 kHz
    note: str  # one line for the listening page: what it is and when it plays
    takes: int = 1  # variations; the game never plays the same one twice running
    level: float = -30.0  # its loudest 50 ms in the game's mix
    loop: bool = False  # its end runs straight into its start (use `loopify`)
    sized: bool = False  # pitched by the shark's size at runtime
    voices: int = 2  # how many may sound at once; the oldest is cut
    gap: float = 0.0  # the least time between two starts, in seconds
    space: str = "own"  # "own": 2D, the player's own; "world": 3D at a position; "ui": the interface
    reach: float = 120.0  # world sounds: silent past this many studs
    tags: tuple[str, ...] = field(default_factory=tuple)  # free-form, e.g. ("above",) for above-water only


def loopify(x: np.ndarray, crossfade: float = 0.25) -> np.ndarray:
    """Make a seamless loop from a render a little longer than wanted: its last
    `crossfade` seconds fade into its first, with equal power, and are cut off."""
    n = kit.samples(crossfade)
    if len(x) < 3 * n:
        raise ValueError("render at least three crossfades long")
    body = x[: len(x) - n].copy()
    tail = x[len(x) - n :]
    u = np.linspace(0.0, 1.0, n)
    body[:n] = body[:n] * np.sin(0.5 * np.pi * u) + tail * np.cos(0.5 * np.pi * u)
    return body


@dataclass
class Report:
    key: str
    take: int
    seconds: float
    burst: float
    true_peak: float
    phone_loss: float
    bright: float  # share of energy at 2-5 kHz
    lead_ms: float  # silence before it starts
    problems: list[str]


def check(effect: Effect, x: np.ndarray, take: int) -> Report:
    """Measure one take and list what's wrong with it. A one-shot must start within
    5 ms (the game plays it on the animation's frame), end in silence, last at most
    4 s, and lose at most 3 LU on a phone. A loop must run 1-8 s and join up."""
    problems = []
    if not np.all(np.isfinite(x)):
        return Report(effect.key, take, len(x) / kit.SR, -120, 0, 0, 0, 0, ["not finite"])
    if np.max(np.abs(x)) < 1e-6:
        return Report(effect.key, take, len(x) / kit.SR, -120, -120, 0, 0, 0, ["silent"])
    y = kit.normalise_peak(x)
    seconds = len(y) / kit.SR
    loud = np.nonzero(np.abs(y) > kit.db(-40.0))[0]
    lead = 1000.0 * loud[0] / kit.SR
    loss = kit.phone_loss(y) if seconds >= 0.05 else 0.0
    if effect.space not in SPACES:
        problems.append(f"space {effect.space!r}")
    if effect.loop:
        if not 1.0 <= seconds <= 8.0:
            problems.append(f"loop {seconds:.2f} s (1-8)")
        # the join: the last and first 5 ms should be about as loud and not step
        k = kit.samples(0.005)
        a, b = np.sqrt(np.mean(y[-k:] ** 2)), np.sqrt(np.mean(y[:k] ** 2))
        if max(a, b) > 1e-4 and abs(20 * np.log10((a + 1e-9) / (b + 1e-9))) > 6:
            problems.append(f"loop join steps {20 * np.log10((a + 1e-9) / (b + 1e-9)):+.1f} dB")
        if abs(y[-1] - y[0]) > 0.2:
            problems.append("loop join jumps")
    else:
        if lead > 5.0:
            problems.append(f"starts {lead:.1f} ms late")
        if seconds > 4.0:
            problems.append(f"{seconds:.2f} s long (max 4)")
        if np.max(np.abs(y[-kit.samples(0.002) :])) > kit.db(-30.0):
            problems.append("doesn't end in silence")
    if loss > 3.0:
        problems.append(f"phone loss {loss:.1f} LU (max 3)")
    if abs(float(np.mean(y))) > 0.02:
        problems.append("DC offset")
    return Report(
        effect.key, take, seconds, kit.burst_max(y), kit.true_peak_db(y), loss, kit.band_share(y, 2000.0, 5000.0), lead, problems
    )


def trim(x: np.ndarray, floor_db: float = -60.0, tail: float = 0.02) -> np.ndarray:
    """Cut the silence after a one-shot's last sound, keeping a short faded tail."""
    top = float(np.max(np.abs(x))) if len(x) else 0.0
    if top == 0.0:
        return x
    loud = np.nonzero(np.abs(x) > top * kit.db(floor_db))[0]
    end = min(len(x), int(loud[-1]) + kit.samples(tail))
    return kit.fade(x[:end], 0.0, min(tail, end / kit.SR / 4))


def render(effect: Effect, seed: int = 20261108) -> list[np.ndarray]:
    """Every take of an effect, each from its own seeded generator, so a render is
    the same every time. One-shots lose their trailing silence."""
    import zlib

    out = []
    for take in range(effect.takes):
        rng = np.random.default_rng([seed, zlib.crc32(effect.key.encode()), take])
        x = np.asarray(effect.make(rng, take), dtype=float)
        out.append(x if effect.loop else trim(x))
    return out


def preview(effects: list[Effect], folder: Path) -> list[Report]:
    """Render a family's effects into `folder` as WAVs, one per take, with a sheet of
    spectrograms, and print each take's measurements and problems. For checking a
    family while it's being made."""
    import soundfile as sf

    folder.mkdir(parents=True, exist_ok=True)
    reports = []
    shown = []
    for effect in effects:
        for take, x in enumerate(render(effect)):
            r = check(effect, x, take)
            reports.append(r)
            y = kit.normalise_peak(x, kit.db(-6.0)) if np.max(np.abs(x)) > 0 else x
            sf.write(folder / f"{effect.key}.{take}.wav", y.astype(np.float32), kit.SR, subtype="PCM_16")
            if take == 0:
                shown.append((effect.key, y))
            flag = "  !! " + "; ".join(r.problems) if r.problems else ""
            print(
                f"{effect.key:28} take {take}  {r.seconds:5.2f} s  peak-burst {r.true_peak - r.burst:5.1f}  "
                f"phone {r.phone_loss:4.1f}  2-5k {100 * r.bright:3.0f}%  lead {r.lead_ms:4.1f} ms{flag}"
            )
    _sheet(shown, folder / "sheet.png")
    return reports


def _sheet(items: list[tuple[str, np.ndarray]], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy import signal

    if not items:
        return
    rows = len(items)
    fig, axes = plt.subplots(rows, 1, figsize=(10, 1.25 * rows), squeeze=False)
    for (name, x), ax in zip(items, axes[:, 0]):
        nper = 512 if len(x) > 512 else max(64, len(x) // 2)
        f, t, z = signal.stft(x, kit.SR, nperseg=nper, noverlap=nper - nper // 8)
        mag = 20 * np.log10(np.abs(z) + 1e-7)
        mag -= mag.max()
        ax.pcolormesh(t * 1000, f, mag, vmin=-60, vmax=0, cmap="magma", shading="auto")
        ax.set_yscale("symlog", linthresh=500)
        ax.set_ylim(60, 20000)
        ax.set_ylabel(name, fontsize=7, rotation=0, ha="right")
        ax.tick_params(labelsize=6)
    fig.tight_layout()
    fig.savefig(path, dpi=55)
    plt.close(fig)
