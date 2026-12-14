"""Numeric checks on a rendered track, for an author who can't listen to it.

These catch technical faults. They say nothing about whether the music is good:
a person has to judge that. The thresholds are starting points, not standards.

  .cache/audio/venv/Scripts/python.exe -I prototypes/music/check_audio.py <file.wav>
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf
from scipy import signal

import musiclib as lib


def db(value: float) -> float:
    return float(20.0 * np.log10(max(value, 1e-12)))


def main() -> int:
    path = Path(sys.argv[1])
    audio, rate = sf.read(path, dtype="float64", always_2d=True)
    if rate != lib.SR:
        audio = signal.resample_poly(audio, lib.SR, rate, axis=0)
    frames = len(audio)
    print(f"{path.name}: {frames / lib.SR:.1f} s, {audio.shape[1]} channels, {rate} Hz")

    problems: list[str] = []

    peak = db(float(np.abs(audio).max()))
    true_peak = lib.true_peak_db(audio)
    loud = lib.lufs(audio)
    clipped = int(np.sum(np.abs(audio) >= 0.999))
    dc = db(float(np.abs(audio.mean(axis=0)).max()))
    print(f"peak {peak:.1f} dBFS, true peak {true_peak:.1f} dBTP, {clipped} clipped samples, DC {dc:.0f} dB")
    print(f"loudness {loud:.1f} LUFS")
    if true_peak > -1.0:
        problems.append("true peak above -1 dBTP")
    if clipped:
        problems.append("clipped samples")
    if dc > -50.0:
        problems.append("DC offset")

    # Short-term loudness: 3 s windows every 5 s, for the track's shape.
    window = 3 * lib.SR
    shape = []
    for start in range(0, frames - window, 5 * lib.SR):
        value = lib.lufs(audio[start : start + window])
        shape.append(value)
    print("short-term LUFS every 5 s:", " ".join(f"{v:.0f}" for v in shape))
    finite = np.array([v for v in shape if np.isfinite(v) and v > -60.0])
    print(f"range about {np.percentile(finite, 95) - np.percentile(finite, 10):.1f} LU")

    # Ends: a game needs to start and stop this with no click.
    magnitude = np.abs(audio).max(axis=1)
    quiet = 10 ** (-60 / 20)
    loud_at = np.flatnonzero(magnitude > quiet)
    print(f"above -60 dB from {loud_at[0] / lib.SR:.2f} s to {loud_at[-1] / lib.SR:.2f} s")
    first = db(float(magnitude[:64].max()))
    last = db(float(magnitude[-64:].max()))
    print(f"first samples {first:.0f} dB, last samples {last:.0f} dB")
    if "--loop" in sys.argv:
        # A loop should run off its end like any other moment, with no jump at the join.
        steps = np.abs(np.diff(audio, axis=0)).max(axis=1)
        typical = float(np.percentile(steps, 99.9))
        join = float(np.abs(audio[0] - audio[-1]).max())
        print(f"loop join: jump {join:.5f}, against a 99.9th percentile step of {typical:.5f}")
        if join > typical:
            problems.append("a click at the loop join")
    elif last > -60.0:
        problems.append("track doesn't end in silence")

    # Silence in the middle would mean a stem dropped out.
    block = int(0.5 * lib.SR)
    levels = np.array([db(float(np.sqrt(np.mean(audio[i : i + block] ** 2)))) for i in range(0, frames - block, block)])
    inner = levels[8:-16]
    print(f"quietest half second inside the track {inner.min():.0f} dB, loudest {inner.max():.0f} dB")
    if inner.min() < -55.0:
        problems.append("a dropout inside the track")

    # Mono: phones often play one speaker.
    left, right = audio[:, 0], audio[:, 1]
    correlation = float(np.corrcoef(left, right)[0, 1])
    mono = (left + right) / 2.0
    mono_loud = lib.lufs(np.stack([mono, mono], axis=1))
    print(f"L/R correlation {correlation:.2f}; mono is {mono_loud - loud:+.1f} LU against stereo")
    if mono_loud - loud < -4.0:
        problems.append("loses too much in mono")

    # Where the energy sits.
    spectrum = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(frames, 1.0 / lib.SR)
    total = spectrum.sum()
    edges = [0, 80, 300, 1000, 3000, 8000, 22050]
    shares = []
    for low, high in zip(edges, edges[1:]):
        share = spectrum[(freqs >= low) & (freqs < high)].sum() / total
        shares.append(f"{low}-{high} Hz {100 * share:.1f}%")
    print("energy:", ", ".join(shares))
    print(f"spectral centroid {float((freqs * spectrum).sum() / total):.0f} Hz")

    # Is the energy in key and in tune? Passing this only means nothing is badly off.
    if "--key-major" in sys.argv:
        names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
        tonic = names.index(sys.argv[sys.argv.index("--key-major") + 1])
        scale = [(tonic + step) % 12 for step in (0, 2, 4, 5, 7, 9, 11)]
        band = (freqs >= 150.0) & (freqs <= 3000.0)
        pitch = 69.0 + 12.0 * np.log2(freqs[band] / 440.0)
        nearest = np.round(pitch)
        in_key = np.isin(nearest % 12, scale) & (np.abs(pitch - nearest) * 100.0 <= 35.0)
        share = float(spectrum[band][in_key].sum() / spectrum[band].sum())
        print(f"energy within 35 cents of the scale, 150-3000 Hz: {100 * share:.1f}%")
        if share < 0.85:
            problems.append("too much energy out of key or out of tune")

    # A phone speaker gives little below about 300 Hz.
    phone = lib.sos_filter(lib.sos_filter(audio, "high", 300.0, 4), "low", 12000.0)
    print(f"phone-speaker simulation: {lib.lufs(phone) - loud:+.1f} LU against full range")

    # Pictures, for checking the track's structure by eye.
    out = path.with_suffix(".png")
    figure, axes = plt.subplots(2, 1, figsize=(13, 7), sharex=True)
    f, t, power = signal.spectrogram(mono, lib.SR, nperseg=4096, noverlap=3072)
    axes[0].pcolormesh(t, f, 10 * np.log10(power + 1e-14), vmin=-120, vmax=-50, shading="auto")
    axes[0].set_yscale("symlog", linthresh=200)
    axes[0].set_ylim(30, 12000)
    axes[0].set_ylabel("Hz")
    times = np.arange(len(levels)) * 0.5
    axes[1].plot(times, levels)
    axes[1].set_ylabel("RMS dB")
    axes[1].set_xlabel("seconds")
    axes[1].grid(alpha=0.3)
    figure.tight_layout()
    figure.savefig(out, dpi=90)
    print(f"plot: {out}")

    print("PASS: no technical faults" if not problems else "FAIL: " + "; ".join(problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
