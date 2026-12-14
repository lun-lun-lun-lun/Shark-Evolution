"""An original calm cue for open water: sparse upright piano over slow soft pads.

The score below is the whole piece. Edit a note, run this again, and the same
seed gives the same file. Writes out/calm_cue.wav, .mp3 and .mid.

Run with the prototype's environment (see README.md):
  .cache/audio/venv/Scripts/python.exe -I prototypes/music/calm_cue.py [--stems]
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import math

import mido
import numpy as np
import soundfile as sf

import musiclib as lib
from musiclib import SR, midi

OUT = Path(__file__).resolve().parent / "out"
SEED = 2026
BPM = 56.0
BEAT = 60.0 / BPM

# (first bar, bar after the last, notes). All of it stays inside D major.
CHORDS = [
    (1, 3, ["D3", "A3", "E4"]),  # open: no third yet
    (3, 5, ["D3", "A3", "C#4", "E4"]),  # Dmaj9
    (5, 7, ["B2", "F#3", "A3", "D4"]),  # Bm7
    (7, 9, ["G2", "D3", "A3", "C#4", "F#4"]),  # Gmaj9#11: the lift
    (9, 11, ["F#2", "C#3", "A3", "E4"]),  # F#m7: the breath
    (11, 13, ["G2", "D3", "B3", "F#4"]),  # Gmaj7
    (13, 15, ["D3", "A3", "E4", "F#4"]),  # D add9: home, still open
]

# (bar, beat, note, velocity). Few notes, real rests. The same rising shape comes
# back three times, and only the last time does it fall to the home note.
PIANO = [
    # one note, then the statement
    (2, 3.0, "A3", 28),
    (3, 1.0, "D3", 32),
    (3, 2.0, "F#4", 34),
    (3, 3.5, "A4", 38),
    (4, 1.0, "E5", 42),
    (4, 2.5, "C#5", 34),
    # answer, a beat late and over a lower chord
    (5, 3.0, "D4", 32),
    (5, 4.5, "F#4", 36),
    (6, 2.0, "C#5", 40),
    (6, 3.5, "A4", 32),
    # the lift, the highest note in the piece
    (7, 1.0, "G2", 32),
    (7, 1.1, "D3", 24),
    (7, 3.5, "B4", 34),
    (8, 1.0, "F#5", 42),
    (8, 2.5, "E5", 36),
    (8, 4.0, "C#5", 32),
    # the breath: nearly nothing
    (9, 3.0, "A3", 26),
    (10, 3.0, "E4", 26),
    # the statement returns and comes home
    (11, 3.0, "F#4", 32),
    (11, 4.5, "A4", 36),
    (12, 2.0, "E5", 40),
    (12, 3.5, "D5", 32),
    # close
    (13, 1.0, "D3", 28),
    (13, 1.1, "A3", 22),
    (13, 4.0, "F#4", 24),
    (14, 3.0, "A4", 20),
]

# Pedal lifts at each chord change.
PEDAL_BARS = [3, 5, 7, 9, 11, 13, 15]
LAST_BAR_END = 15

# Bowed glass, twice and barely there: (bar, beat, sounding note, file, target note, seconds).
# File names read an octave low, as with the piano, so glass4_D5 sounds D6.
GLASS = [
    (7, 3.0, "D6", "glass4_D5_Slow_2_Main.wav", "D6", 10.0),
    (13, 1.0, "F#5", "glass2_F#4_Slow_1_Main.wav", "F#5", 9.0),
]

# Each layer's level on its own. With no ears to mix by, these numbers are the mix.
TARGET = {"piano": -22.0, "pad": -28.0, "sub": -38.0, "glass": -41.0, "ocean": -42.0}
# How much stereo width each layer keeps. Low-end phones often have one speaker.
SIDE = {"piano": 0.5, "pad": 0.6, "ocean": 0.7}
MASTER_LUFS = -20.0
CEILING_DB = -3.5


def beats(bar: float, beat: float) -> float:
    return (bar - 1) * 4 + (beat - 1)


def seconds(bar: float, beat: float) -> float:
    """Score position to time: a gentle push and pull, and a slowing at the end."""
    b = beats(bar, beat)
    ritard = 0.012 * max(b - 48.0, 0.0) ** 2
    return b * BEAT + 0.35 * math.sin(2 * math.pi * b / 32.0) + ritard


TOTAL = seconds(LAST_BAR_END, 1.0) + 8.5


def render_piano(rng: np.random.Generator) -> np.ndarray:
    piano = lib.Piano()
    out = np.zeros((int(TOTAL * SR), 2))
    for bar, beat, name, velocity in PIANO:
        start = seconds(bar, beat) + float(rng.normal(0.0, 0.016))
        # Hold to the next pedal lift, unless the note starts right before it.
        lifts = [p for p in PEDAL_BARS if beats(p, 1.0) - beats(bar, beat) >= 1.5]
        lift = seconds(lifts[0], 1.0) if lifts else TOTAL
        hold = max(lift - start, 0.5)
        clip = piano.note(midi(name), velocity, hold, 1.4, rng)
        # With no ears on this, measure that the note really sounds what the score says.
        heard = lib.measure_cents(clip, midi(name))
        if abs(heard) > 20.0:
            raise ValueError(f"bar {bar} beat {beat}: {name} sounds {heard:+.0f} cents off")
        lib.add_at(out, clip, max(start, 0.0))
    used = [z for z in piano.cache.values()]
    offsets = [abs(z.cents) for z in used]
    print(f"piano: {len(PIANO)} notes from {len(used)} zones; pitch corrected by up to {max(offsets):.1f} cents (median {float(np.median(offsets)):.1f})")
    return out


def render_pad(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    length = int(TOTAL * SR)
    pad = np.zeros((length, 2))
    sub = np.zeros((length, 2))
    for first, after, names in CHORDS:
        begin = seconds(first, 1.0)
        end = seconds(after, 1.0)
        for name in names:
            note = midi(name)
            # Low voices move quicker, so neighbouring roots don't grind in the crossfade.
            low = note < 48
            attack = 2.2 if low else 3.6
            release = 2.0 if low else 4.6
            if first == CHORDS[-1][0]:
                release = 6.5
            lead = attack * 0.45 if first > 1 else 0.0
            start = max(begin - lead, 0.0)
            hold = max(end - start - attack, 0.0)
            frames = int((attack + hold + release + 0.1) * SR)
            # Low voices stay quieter: a phone can't play them, and they'd bury the rest.
            weight = 0.55 if low else 1.0
            lib.add_at(pad, lib.pad_voice(note, frames, attack, hold, release, rng, start) * weight, start)
        root = midi(names[0]) - 12
        lead = 1.0 if first > 1 else 0.0
        start = max(begin - lead, 0.0)
        hold = max(end - start - 2.5, 0.0)
        release = 6.0 if first == CHORDS[-1][0] else 2.0
        frames = int((2.5 + hold + release + 0.1) * SR)
        t = np.arange(frames) / SR
        wave = np.sin(2 * np.pi * lib.hz(root) * t) + 0.2 * np.sin(4 * np.pi * lib.hz(root) * t)
        env = np.ones(frames)
        rise = int(2.5 * SR)
        env[:rise] = lib.raised_cosine(rise)
        fall_at = int((2.5 + hold) * SR)
        fall = int(release * SR)
        env[fall_at : fall_at + fall] = 1.0 - lib.raised_cosine(fall)
        env[fall_at + fall :] = 0.0
        lib.add_at(sub, np.stack([wave * env, wave * env], axis=1), start)
    return pad, sub


def render_glass() -> np.ndarray:
    out = np.zeros((int(TOTAL * SR), 2))
    for bar, beat, recorded, filename, target, length_s in GLASS:
        audio, _ = sf.read(lib.GLASS_DIR / "Sustains" / "Slow" / filename, dtype="float64", always_2d=True)
        cents = lib.measure_cents(audio, midi(recorded), skip_s=1.0, partial=1)
        if abs(cents) > lib.MAX_TUNING_CENTS:
            raise ValueError(f"{filename} reads {cents:+.0f} cents from {recorded}")
        ratio = 2.0 ** ((midi(target) - midi(recorded) - cents / 100.0) / 12.0)
        print(f"glass {recorded}: measured {cents:+.1f} cents, corrected")
        clip = lib.resample(audio[int(0.5 * SR) :], ratio, int(length_s * SR))
        fade = len(clip) // 3
        env = np.ones(len(clip))
        env[:fade] = lib.raised_cosine(fade)
        env[-fade:] = 1.0 - lib.raised_cosine(fade)
        lib.add_at(out, clip * env[:, None], seconds(bar, beat))
    return out


def render_ocean() -> np.ndarray:
    length = int(TOTAL * SR)
    out = np.zeros((length, 2))
    # Three recordings of a bead-filled drum, overlapped into one slow wash.
    placements = [("OceanDrum_Sus_1_Mid.wav", 0.0), ("OceanDrum_Sus_2_Mid.wav", 33.0), ("OceanDrum_Sus_3_Mid.wav", 49.0)]
    for filename, at in placements:
        audio, _ = sf.read(lib.OCEAN_DIR / filename, dtype="float64", always_2d=True)
        fade = int(3.0 * SR)
        env = np.ones(len(audio))
        env[:fade] = lib.raised_cosine(fade)
        env[-fade:] = 1.0 - lib.raised_cosine(fade)
        lib.add_at(out, audio * env[:, None], at)
    t = np.arange(length) / SR
    swell = 0.55 + 0.45 * np.sin(np.pi * t / 11.0) ** 2
    return out * swell[:, None]


def write_midi(path: Path) -> None:
    score = mido.MidiFile(ticks_per_beat=480)
    tempo = mido.MidiTrack()
    tempo.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
    tempo.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    score.tracks.append(tempo)

    def track(name: str, events: list[tuple[float, float, int, int]]) -> None:
        part = mido.MidiTrack()
        part.append(mido.MetaMessage("track_name", name=name, time=0))
        stamped: list[tuple[int, int, str, int, int]] = []
        for on, off, note, velocity in events:
            stamped.append((round(on * 480), 1, "note_on", note, velocity))
            stamped.append((round(off * 480), 0, "note_off", note, 0))
        stamped.sort()
        now = 0
        for tick, _, kind, note, velocity in stamped:
            part.append(mido.Message(kind, note=note, velocity=velocity, time=tick - now))
            now = tick
        score.tracks.append(part)

    piano_events = []
    for bar, beat, name, velocity in PIANO:
        on = beats(bar, beat)
        lifts = [p for p in PEDAL_BARS if beats(p, 1.0) - on >= 1.5]
        off = beats(lifts[0], 1.0) if lifts else beats(LAST_BAR_END, 1.0) + 4.0
        piano_events.append((on, off, midi(name), velocity))
    track("Piano", piano_events)
    pad_events = [
        (beats(first, 1.0), beats(after, 1.0), midi(name), 40) for first, after, names in CHORDS for name in names
    ]
    track("Pad", pad_events)
    score.save(path)


def score_report() -> None:
    onsets = sorted(seconds(bar, beat) for bar, beat, _, _ in PIANO)
    gaps = np.diff(onsets)
    print(
        f"score: {len(PIANO)} piano notes in {onsets[-1] - onsets[0]:.0f} s, "
        f"{len(PIANO) / (onsets[-1] - onsets[0]):.2f} notes/s, longest gap {gaps.max():.1f} s, "
        f"first note at {onsets[0]:.1f} s"
    )
    scale = {2, 4, 6, 7, 9, 11, 1}
    outside = [name for _, _, name, _ in PIANO if midi(name) % 12 not in scale]
    outside += [name for _, _, names in CHORDS for name in names if midi(name) % 12 not in scale]
    print(f"notes outside D major: {len(outside)}")


def main() -> int:
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    score_report()

    piano = render_piano(rng)
    pad, sub = render_pad(rng)
    glass = render_glass()
    ocean = render_ocean()

    ir = lib.make_ir(SEED)

    print("mono loss of each layer before narrowing:", end=" ")
    print(", ".join(f"{n} {lib.mono_loss(a):+.1f}" for n, a in (("piano", piano), ("pad", pad), ("glass", glass), ("ocean", ocean))))

    piano = lib.sos_filter(lib.sos_filter(piano, "high", 65.0), "low", 4500.0)
    piano = lib.narrow(piano, SIDE["piano"])
    piano = piano + 0.42 * lib.narrow(lib.reverb(piano, ir), 0.6)
    piano = lib.tape_wow(piano, SEED)
    piano = lib.saturate(piano, 1.1)

    pad = lib.sos_filter(pad, "high", 90.0)
    pad = lib.narrow(pad, SIDE["pad"])
    pad = pad + 0.3 * lib.narrow(lib.reverb(pad, ir), 0.6)

    glass = lib.sos_filter(glass, "low", 3200.0)
    glass = 0.4 * glass + lib.narrow(lib.reverb(glass, ir), 0.6)

    # A steep cut: the second and third takes are brighter than the first, and with a
    # gentler filter their hiss arrives as a step in the quiet parts.
    ocean = lib.sos_filter(lib.sos_filter(ocean, "high", 120.0), "low", 900.0, 4)
    ocean = lib.narrow(ocean, SIDE["ocean"])

    stems = {"piano": piano, "pad": pad, "sub": sub, "glass": glass, "ocean": ocean}
    stems = {name: lib.set_lufs(audio, TARGET[name]) for name, audio in stems.items()}

    mix = sum(stems.values())
    mix = lib.sos_filter(mix, "high", 28.0)
    mix = lib.set_lufs(mix, MASTER_LUFS)
    limited = lib.limit(mix, CEILING_DB)
    reduction = float(20 * np.log10(np.abs(mix).max() / max(np.abs(limited).max(), 1e-9)))
    mix = limited

    # Silence at both ends, so a game can start and stop it with no click.
    frames = len(mix)
    head = int(0.05 * SR)
    tail = int(1.5 * SR)
    mix[:head] *= lib.raised_cosine(head)[:, None]
    mix[frames - tail :] *= (1.0 - lib.raised_cosine(tail))[:, None]

    print(f"mix: {lib.lufs(mix):.1f} LUFS, true peak {lib.true_peak_db(mix):.1f} dBTP, limiter took {reduction:.1f} dB off the top")

    stem_gain = 10.0 ** ((MASTER_LUFS - lib.lufs(sum(stems.values()))) / 20.0)
    for name, audio in stems.items():
        phone = lib.sos_filter(lib.sos_filter(audio, "high", 300.0, 4), "low", 12000.0)
        print(f"  {name:6s} {lib.lufs(audio * stem_gain):6.1f} LUFS, on a phone speaker {lib.lufs(phone * stem_gain):6.1f}")

    sf.write(OUT / "calm_cue.wav", mix, SR, subtype="PCM_24")
    sf.write(OUT / "calm_cue.mp3", mix.astype(np.float32), SR, format="MP3", bitrate_mode="CONSTANT", compression_level=0.25)
    write_midi(OUT / "calm_cue.mid")
    if "--stems" in sys.argv:
        (OUT / "stems").mkdir(exist_ok=True)
        for name, audio in stems.items():
            sf.write(OUT / "stems" / f"{name}.wav", audio * stem_gain, SR, subtype="PCM_16")
    print(f"wrote {OUT} ({frames / SR:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
