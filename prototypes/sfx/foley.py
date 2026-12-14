"""Find usable hits inside long foley recordings without listening to them.

A recording of someone biting celery holds dozens of crunches with breathing, handling
and room noise between them. This finds each sharp onset, cuts a short segment from it,
and scores the segment by measurement: how far it stands above the noise just before
it, how fast it attacks, how much of it is periodic (voices and hums are; crunches,
rips and squishes aren't), and how it decays. `python foley.py <id>` prints the table
and draws the recording with its candidates marked.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_sources  # noqa: E402
import sfxkit as kit  # noqa: E402


@lru_cache(maxsize=None)
def load(sound_id: int) -> np.ndarray:
    """A recording as mono at 48 kHz, its rumble below 100 Hz removed, peak at 1."""
    audio, rate = sf.read(fetch_sources.path_of(sound_id), always_2d=True)
    mono = audio.mean(axis=1)
    if rate != kit.SR:
        mono = signal.resample_poly(mono, kit.SR, rate)
    mono = kit.butter(mono, "highpass", 100.0, 2)
    return kit.normalise_peak(mono)


@dataclass(frozen=True)
class Candidate:
    sound_id: int
    start: float  # seconds into the recording
    length: float
    peak_db: float  # against the recording's own peak
    snr_db: float  # segment peak against the 30 ms before it
    attack_ms: float
    periodic: float  # 0 = noise-like, 1 = a steady pitch
    centroid: float
    tail_db: float  # the last 20% against the first 20%

    @property
    def score(self) -> float:
        return (
            self.snr_db
            + 0.5 * self.peak_db
            - 25.0 * max(self.periodic - 0.35, 0.0)
            - 0.4 * max(self.attack_ms - 4.0, 0.0)
            - 0.3 * max(self.tail_db + 6.0, 0.0)
        )

    def audio(self, pre: float = 0.004) -> np.ndarray:
        x = load(self.sound_id)
        a = max(0, kit.samples(self.start - pre))
        b = min(len(x), kit.samples(self.start + self.length))
        return kit.fade(x[a:b].copy(), 0.001, min(0.03, self.length * 0.3))


def onsets(x: np.ndarray, min_gap: float = 0.06) -> list[float]:
    """Onset times by spectral flux on 2.5 ms hops, picked above a running threshold."""
    hop, win = kit.samples(0.0025), kit.samples(0.01)
    _, _, z = signal.stft(x, kit.SR, nperseg=win, noverlap=win - hop, boundary=None)
    mag = np.log1p(40.0 * np.abs(z))
    flux = np.maximum(np.diff(mag, axis=1), 0.0).sum(axis=0)
    flux = np.convolve(flux, np.ones(3) / 3, mode="same")
    local = signal.medfilt(flux, 81)
    mad = np.median(np.abs(flux - np.median(flux)))
    peaks, _ = signal.find_peaks(flux, height=local + 4.0 * mad, distance=max(1, int(min_gap / 0.0025)))
    return [float((p + 1) * hop / kit.SR) for p in peaks]


def periodicity(x: np.ndarray) -> float:
    """The strongest normalised autocorrelation at lags of 80-400 Hz."""
    y = x - x.mean()
    if np.max(np.abs(y)) < 1e-6:
        return 0.0
    ac = signal.correlate(y, y, mode="full", method="fft")[len(y) - 1 :]
    ac /= ac[0]
    lo, hi = int(kit.SR / 400), int(kit.SR / 80)
    return float(np.max(ac[lo:hi]))


def candidates(sound_id: int, length: float) -> list[Candidate]:
    x = load(sound_id)
    out = []
    for t in onsets(x):
        a, b = kit.samples(t), kit.samples(t + length)
        pre = x[max(0, a - kit.samples(0.03)) : a]
        seg = x[a:b]
        if len(seg) < kit.samples(length) * 0.9 or len(pre) < 10:
            continue
        top = float(np.max(np.abs(seg)))
        floor = float(np.sqrt(np.mean(pre**2))) + 1e-6
        fifth = max(1, len(seg) // 5)
        head = float(np.sqrt(np.mean(seg[:fifth] ** 2))) + 1e-9
        tail = float(np.sqrt(np.mean(seg[-fifth:] ** 2))) + 1e-9
        out.append(
            Candidate(
                sound_id=sound_id,
                start=t,
                length=length,
                peak_db=20 * np.log10(top),
                snr_db=20 * np.log10(top / floor),
                attack_ms=kit.attack_ms(seg),
                periodic=periodicity(seg),
                centroid=kit.centroid(seg),
                tail_db=20 * np.log10(tail / head),
            )
        )
    return out


def best(sound_ids: tuple[int, ...], length: float, count: int, min_peak_db: float = -14.0) -> list[Candidate]:
    pool = [c for s in sound_ids for c in candidates(s, length) if c.peak_db >= min_peak_db]
    pool.sort(key=lambda c: c.score, reverse=True)
    picked: list[Candidate] = []
    for c in pool:
        # skip segments that overlap one already picked
        if any(p.sound_id == c.sound_id and abs(p.start - c.start) < max(p.length, c.length) for p in picked):
            continue
        picked.append(c)
        if len(picked) == count:
            break
    return picked


def plot(sound_id: int, length: float, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x = load(sound_id)
    cands = candidates(sound_id, length)
    top = sorted(cands, key=lambda c: c.score, reverse=True)[:12]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 7), sharex=True)
    t = kit.times(len(x))
    ax1.plot(t, x, lw=0.3)
    for c in cands:
        ax1.axvline(c.start, color="0.8", lw=0.5)
    for rank, c in enumerate(top):
        ax1.axvspan(c.start, c.start + c.length, color="orange", alpha=0.3)
        ax1.text(c.start, 0.95, str(rank + 1), fontsize=8)
    ax2.specgram(x, Fs=kit.SR, NFFT=1024, noverlap=768, cmap="magma")
    ax2.set_ylim(0, 12000)
    fig.suptitle(f"{sound_id}: {len(cands)} onsets, top {len(top)} by score")
    fig.tight_layout()
    fig.savefig(path, dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:] if a.isdigit()] or [s[0] for s in fetch_sources.SOURCES]
    out = Path(__file__).resolve().parent / "out" / "foley"
    out.mkdir(parents=True, exist_ok=True)
    for sid in ids:
        cands = sorted(candidates(sid, 0.18), key=lambda c: c.score, reverse=True)
        print(f"== {sid}: {len(load(sid)) / kit.SR:.1f} s, {len(cands)} onsets")
        for c in cands[:8]:
            print(
                f"  {c.start:7.3f}s peak {c.peak_db:5.1f} snr {c.snr_db:5.1f} attack {c.attack_ms:5.1f}ms "
                f"periodic {c.periodic:4.2f} centroid {c.centroid:5.0f} tail {c.tail_db:5.1f} score {c.score:5.1f}"
            )
        plot(sid, 0.18, out / f"{sid}.png")
