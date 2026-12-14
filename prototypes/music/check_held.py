"""Check that the voices the songs hold notes on hold still, and aren't harsh.

The developer (2026-11-07): held high parts sounded like "theyre warbling ... like theyre
repeating over and over instead of being an actual constant sound". That was tremolo (one note
bowed 10-13 times a second), the section sustains' 5 Hz vibrato and the bowed glasses' beating.
Strings rebuilt without vibrato then sounded "like a microwave or electronic button, and it
hurts my ears a bit": a static tone with 28-38% of its energy at 2-6 kHz, where the ear is most
sensitive. So held notes now play on instruments that hold still as recorded (flute without
vibrato, clarinet, bowed vibraphone), lower down.

This plays each held voice at the notes and loudness the songs use and measures how much its
loudness and pitch move 3-14 times a second, where a wobble is heard as warbling rather than as
a slow swell, and its share of energy at 2-6 kHz. The voices with vibrato or tremolo are printed
for comparison and not judged.

    .cache/audio/venv/Scripts/python.exe -I prototypes/music/check_held.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

import musiclib as lib  # noqa: E402
import songkit as sk  # noqa: E402

SR = lib.SR
FAST_HZ = (3.0, 14.0)
# Peak to peak, in that band. The vibrato strings and tremolo swing 1.6-5.7 dB and 15-23 cents.
MOST_SWING_DB = 1.5
MOST_WOBBLE_CENTS = 8.0
# Of the held note's energy. The rebuilt violins that hurt were 28-38%.
MOST_BRIGHT = 0.20
BRIGHT_HZ = (2000.0, 6000.0)

# (voice, notes as the songs hold them, velocity, judged)
VOICES = [
    ("flute", ["C4", "E4", "F#4", "G4", "G#4", "A4", "B4", "C#5", "D5", "E5"], 36, True),
    ("clarinet", ["G3", "C4"], 40, True),
    ("vibes_bowed", ["G#4", "B4", "C5", "D5", "D#5", "G5", "A5", "C#6"], 66, True),
    ("violin_sus", ["E5", "A5", "D6"], 36, False),
    ("violin_trem", ["E5", "G5", "C6"], 36, False),
    ("cello_sus", ["C3", "A3"], 70, False),
]


def band_only(values: np.ndarray, step_s: float) -> np.ndarray:
    """The part of a slow signal that moves 3-14 times a second. Its slow curve comes off
    first, or the jump from its end back to its start would read as fast movement."""
    x = np.arange(len(values))
    spectrum = np.fft.rfft(values - np.polyval(np.polyfit(x, values, 2), x))
    freqs = np.fft.rfftfreq(len(values), step_s)
    spectrum[(freqs < FAST_HZ[0]) | (freqs > FAST_HZ[1])] = 0.0
    return np.fft.irfft(spectrum, n=len(values))


def swing_db(clip: np.ndarray, note: int) -> float:
    """Loudness from the fundamental up, in 10 ms frames, peak to peak (2.83 standard deviations)."""
    mono = lib.sos_filter(clip.mean(axis=1)[:, None], "high", lib.hz(note) * 0.7)[:, 0]
    hop = int(0.01 * SR)
    frames = len(mono) // hop
    level = 20 * np.log10(np.sqrt(np.mean(mono[: frames * hop].reshape(frames, hop) ** 2, axis=1)) + 1e-9)
    return float(np.std(band_only(level, 0.01)) * 2.83)


def wobble_cents(clip: np.ndarray, note: int) -> float:
    """The pitch of the first three harmonics, peak to peak, each weighted by its strength, as
    the ear weighs them. A low string's fundamental can sit 35 dB under its second harmonic, and
    read alone it reads the recording's hiss near it, not the tone."""
    mono = clip.mean(axis=1)
    spectrum = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1.0 / SR)
    total, weighted = 0.0, 0.0
    for k in (1, 2, 3):
        strength = float(spectrum[np.abs(freqs - lib.hz(note) * k) < lib.hz(note) * k * 0.03].sum())
        track = lib.pitch_track(clip, lib.hz(note) * k)
        cents = 1200.0 * np.log2(track[::441] / np.median(track))
        weighted += strength * float(np.std(band_only(cents, 0.01)) * 2.83)
        total += strength
    return weighted / total


def brightness(clip: np.ndarray) -> float:
    freqs, power = signal.welch(clip.mean(axis=1), SR, nperseg=8192)
    return float(power[(freqs >= BRIGHT_HZ[0]) & (freqs <= BRIGHT_HZ[1])].sum() / power.sum())


def main() -> int:
    kit = sk.Kit()
    rng = np.random.default_rng(7)
    failed = []
    print(f"{'voice':12s} {'note':4s} {'swing dB':>8s} {'wobble c':>8s} {'2-6 kHz':>8s}")
    for voice, names, velocity, judged in VOICES:
        for name in names:
            note = lib.midi(name)
            clip = kit.play(voice, note, velocity, rng, 8.0, 0.5)
            held = clip[int(0.8 * SR) : len(clip) - int(1.0 * SR)]
            swing, wobble, bright = swing_db(held, note), wobble_cents(held, note), brightness(held)
            bad = judged and (swing > MOST_SWING_DB or wobble > MOST_WOBBLE_CENTS or bright > MOST_BRIGHT)
            mark = "  FAIL" if bad else ("" if judged else "  (for comparison)")
            print(f"{voice:12s} {name:4s} {swing:8.2f} {wobble:8.1f} {bright * 100:7.1f}%{mark}")
            if bad:
                failed.append(f"{voice} {name}")
    limits = f"{MOST_SWING_DB} dB and {MOST_WOBBLE_CENTS} cents at 3-14 Hz, and {MOST_BRIGHT:.0%} of their energy at 2-6 kHz"
    if failed:
        print(f"\nheld notes over {limits}: {', '.join(failed)}")
        return 1
    print(f"\nevery held voice stays under {limits}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
