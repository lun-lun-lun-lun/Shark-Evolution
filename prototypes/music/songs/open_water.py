"""Open Water: the first tune, the one the developer approved, at three intensities.

The tune and chords are calm_cue.py's at a strict 60 beats a minute, so the layers can share
a grid. A beat is 1 s, a bar 4 s, and the tense layers feel like 120 beats a minute, one felt
bar being 2 s and 8 slots of 0.25 s, leaning on 3+3+2. Its layers are the same render as on
2026-11-06; only the stings are new.
"""

from __future__ import annotations

import numpy as np
import soundfile as sf

import musiclib as lib
from musiclib import SR, midi
from songkit import Chord, Die, Grid, Kit, Leave, Tier, above, human, mix_parts, place

ID = "open-water"
TITLE = "Open Water"
PLACE = "The Lagoon and the open shelf, by day"
MOOD = "Calm and open. The first tune, as approved."
LEAD = "Upright piano, then plucked and bowed strings, then brass"
KEY = ("D", "major")
TEMPO = "60 BPM"
SEED = 2026

GRID = Grid(step_s=0.25, steps_per_bar=16, beat_steps=4, bars=16, meter="4/4")
SLOT_S = 0.25
STING_GRID_S = 0.5
BEAT = 1.0
BAR = 4.0
BARS = 16
FRAMES = GRID.frames

CHORDS = [
    Chord(1, 3, "D", ("D3", "A3", "E4"), ("D", "F#", "A")),
    Chord(3, 5, "Dmaj9", ("D3", "A3", "C#4", "E4"), ("A", "C#", "E")),
    Chord(5, 7, "Bm7", ("B2", "F#3", "A3", "D4"), ("D", "F#", "A")),
    Chord(7, 9, "Gmaj9", ("G2", "D3", "A3", "C#4", "F#4"), ("B", "D", "F#", "A")),
    Chord(9, 11, "F#m7", ("F#2", "C#3", "A3", "E4"), ("A", "C#", "E")),
    Chord(11, 13, "Gmaj7", ("G2", "D3", "B3", "F#4"), ("B", "D", "F#")),
    Chord(13, 15, "D", ("D3", "A3", "E4", "F#4"), ("D", "F#", "A")),
    Chord(15, 17, "A", ("A2", "E3", "A3", "C#4"), ("A", "C#", "E")),
]

# The low strings' line, bar by bar: (root, fifth, third). The roots fall D C# B A G F#.
HARMONY = {
    1: ("D", "A", "F#"),
    2: ("D", "A", "F#"),
    3: ("D", "A", "F#"),
    4: ("C#", "A", "E"),
    5: ("B", "F#", "D"),
    6: ("A", "F#", "D"),
    7: ("G", "D", "B"),
    8: ("G", "D", "B"),
    9: ("F#", "C#", "A"),
    10: ("F#", "C#", "A"),
    11: ("G", "D", "B"),
    12: ("G", "D", "B"),
    13: ("D", "A", "F#"),
    14: ("D", "A", "F#"),
    15: ("A", "E", "C#"),
    16: ("A", "E", "C#"),
}

# The approved tune: (bar, beat, note).
TUNE = [
    (3, 2.0, "F#4"),
    (3, 3.5, "A4"),
    (4, 1.0, "E5"),
    (4, 2.5, "C#5"),
    (5, 3.0, "D4"),
    (5, 4.5, "F#4"),
    (6, 2.0, "C#5"),
    (6, 3.5, "A4"),
    (7, 3.5, "B4"),
    (8, 1.0, "F#5"),
    (8, 2.5, "E5"),
    (8, 4.0, "C#5"),
    (9, 3.0, "A3"),
    (10, 3.0, "E4"),
    (11, 3.0, "F#4"),
    (11, 4.5, "A4"),
    (12, 2.0, "E5"),
    (12, 3.5, "D5"),
    (13, 4.0, "F#4"),
    (14, 3.0, "A4"),
]

# Calm keeps only the odd note, plus the tune once in full.
CALM_PIANO = [
    (2, 3.0, "A3", 28),
    (3, 1.0, "D3", 32),
    (3, 2.0, "F#4", 34),
    (5, 3.0, "D4", 32),
    (7, 1.0, "G2", 32),
    (7, 1.1, "D3", 24),
    (7, 3.5, "B4", 34),
    (9, 3.0, "A3", 26),
    (11, 3.0, "F#4", 32),
    (11, 4.5, "A4", 36),
    (12, 2.0, "E5", 40),
    (12, 3.5, "D5", 32),
    (13, 1.0, "D3", 28),
    (13, 1.1, "A3", 22),
    (14, 3.0, "A4", 20),
    (15, 1.0, "A2", 26),
]
PEDAL_BARS = [3, 5, 7, 9, 11, 13, 15, 17]

GLASS = [
    (7, 3.0, "D6", "glass4_D5_Slow_2_Main.wav", 10.0),
    (13, 1.0, "F#5", "glass2_F#4_Slow_1_Main.wav", 9.0),
]

# Each part's level inside its layer. These numbers are the mix.
CALM_TARGET = {"piano": -24.0, "pad": -27.5, "sub": -38.0, "glass": -41.0, "ocean": -41.0}
TENSE_TARGET = {
    "bass": -31.0,
    "cello": -29.0,
    "viola": -29.0,
    "violin": -22.0,
    "shimmer": -31.0,
    "timpani": -31.0,
}
FULL_TARGET = {
    "bass": -25.0,
    "cello": -23.0,
    "viola": -25.0,
    "violin": -21.0,
    "horn": -20.0,
    "trombone": -24.0,
    "tuba": -29.0,
    "timpani": -24.0,
    "snare": -27.0,
    "drum": -29.0,
    "cymbal": -33.0,
}

TIER = Tier(voice="harp", sparkle="glock", lowest="A4")
DIE = Die(root="D3", line=((1.0, "D4", 44), (2.0, "A3", 38), (3.1, "F3", 34), (4.4, "D3", 30)))
# Home: IV to I, with the brass open on the last chord.
LEAVE = Leave(
    sweep=("D4", "F#4", "A4", "D5", "F#5", "A5"),
    chords=((0.5, 1.6, ("G2", "D3", "B3", "D4", "G4", "B4")), (2.1, 3.4, ("D2", "A2", "F#3", "A3", "D4", "F#4", "A4", "D5"))),
    brass=((0.5, 1.5, ("G3", "B3")), (2.1, 3.2, ("D3", "A3", "F#4", "D5"))),
    top="D6",
    root="D3",
)


def at(bar: float, beat: float = 1.0) -> float:
    return (bar - 1) * BAR + (beat - 1) * BEAT


def empty() -> np.ndarray:
    return np.zeros((FRAMES, 2))


def felt_slots():
    """Every 0.25 s slot of the loop: (bar, its time, the slot's place in a felt bar)."""
    for bar in range(1, BARS + 1):
        for felt in range(2):
            for slot in range(8):
                yield bar, at(bar) + felt * 2.0 + slot * SLOT_S, slot, felt


def tune_at(seconds: float) -> str | None:
    """The tune note sounding at a moment, or None before it starts."""
    current = None
    for bar, beat, name in TUNE:
        if at(bar, beat) <= seconds:
            current = name
    return current


def render_calm(rng: np.random.Generator, ir: np.ndarray) -> np.ndarray:
    piano = lib.Piano()
    piano_part = empty()
    for bar, beat, name, velocity in CALM_PIANO:
        start = at(bar, beat) + float(rng.normal(0.0, 0.016))
        lifts = [p for p in PEDAL_BARS if at(p) - at(bar, beat) >= 1.5 * BEAT]
        hold = max(at(lifts[0]) - start, 0.5)
        clip = piano.note(midi(name), velocity, hold, 1.4, rng)
        heard = lib.measure_cents(clip, midi(name))
        if abs(heard) > 20.0:
            raise ValueError(f"bar {bar} beat {beat}: {name} sounds {heard:+.0f} cents off")
        lib.add_wrapped(piano_part, clip, start)

    pad = empty()
    sub = empty()
    for chord in CHORDS:
        begin, end = at(chord.first), at(chord.after)
        for name in chord.voicing:
            note = midi(name)
            low = note < 48
            attack = 2.2 if low else 3.6
            release = 2.0 if low else 4.6
            start = begin - attack * 0.45
            hold = max(end - start - attack, 0.0)
            frames = int((attack + hold + release + 0.1) * SR)
            weight = 0.55 if low else 1.0
            lib.add_wrapped(pad, lib.pad_voice(note, frames, attack, hold, release, rng, start) * weight, start)
        root = midi(chord.voicing[0]) - 12
        start = begin - 1.0
        hold = max(end - start - 2.5, 0.0)
        frames = int((2.5 + hold + 2.0 + 0.1) * SR)
        t = np.arange(frames) / SR
        wave = np.sin(2 * np.pi * lib.hz(root) * t) + 0.2 * np.sin(4 * np.pi * lib.hz(root) * t)
        env = np.ones(frames)
        rise = int(2.5 * SR)
        env[:rise] = lib.raised_cosine(rise)
        fall_at = int((2.5 + hold) * SR)
        fall = int(2.0 * SR)
        env[fall_at : fall_at + fall] = 1.0 - lib.raised_cosine(fall)
        env[fall_at + fall :] = 0.0
        lib.add_wrapped(sub, np.stack([wave * env, wave * env], axis=1), start)

    glass = empty()
    for bar, beat, recorded, filename, length_s in GLASS:
        audio, _ = sf.read(lib.GLASS_DIR / "Sustains" / "Slow" / filename, dtype="float64", always_2d=True)
        cents = lib.measure_cents(audio, midi(recorded), skip_s=1.0, partial=1)
        if abs(cents) > lib.MAX_TUNING_CENTS:
            raise ValueError(f"{filename} reads {cents:+.0f} cents from {recorded}")
        ratio = 2.0 ** (-cents / 1200.0)
        clip = lib.resample(audio[int(0.5 * SR) :], ratio, int(length_s * SR))
        fade = len(clip) // 3
        env = np.ones(len(clip))
        env[:fade] = lib.raised_cosine(fade)
        env[-fade:] = 1.0 - lib.raised_cosine(fade)
        lib.add_wrapped(glass, clip * env[:, None], at(bar, beat))

    ocean = empty()
    for filename, start in (("OceanDrum_Sus_1_Mid.wav", 0.0), ("OceanDrum_Sus_2_Mid.wav", 33.0), ("OceanDrum_Sus_3_Mid.wav", 49.0)):
        audio, _ = sf.read(lib.OCEAN_DIR / filename, dtype="float64", always_2d=True)
        fade = int(3.0 * SR)
        env = np.ones(len(audio))
        env[:fade] = lib.raised_cosine(fade)
        env[-fade:] = 1.0 - lib.raised_cosine(fade)
        lib.add_wrapped(ocean, audio * env[:, None], start)
    swell = 0.55 + 0.45 * np.sin(np.pi * 6.0 * np.arange(FRAMES) / FRAMES) ** 2
    ocean *= swell[:, None]

    piano_part = lib.on_loop(lambda x: lib.sos_filter(lib.sos_filter(x, "high", 65.0), "low", 4500.0), piano_part)
    piano_part = lib.narrow(piano_part, 0.5)
    piano_part = piano_part + 0.42 * lib.narrow(lib.reverb_wrapped(piano_part, ir), 0.6)
    piano_part = lib.wow_wrapped(piano_part, SEED)
    piano_part = lib.saturate(piano_part, 1.1)

    pad = lib.narrow(lib.on_loop(lambda x: lib.sos_filter(x, "high", 90.0), pad), 0.6)
    pad = pad + 0.3 * lib.narrow(lib.reverb_wrapped(pad, ir), 0.6)
    glass = lib.on_loop(lambda x: lib.sos_filter(x, "low", 3200.0), glass)
    glass = 0.4 * glass + lib.narrow(lib.reverb_wrapped(glass, ir), 0.6)
    ocean = lib.on_loop(lambda x: lib.sos_filter(lib.sos_filter(x, "high", 120.0), "low", 900.0, 4), ocean)
    ocean = lib.narrow(ocean, 0.7)

    parts = {"piano": piano_part, "pad": pad, "sub": sub, "glass": glass, "ocean": ocean}
    return sum(lib.set_lufs(audio, CALM_TARGET[name]) for name, audio in parts.items())


def render_tense(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: empty() for name in TENSE_TARGET}
    for bar, t, slot, felt in felt_slots():
        root, fifth, third = HARMONY[bar]
        if slot in (0, 3, 6):
            velocity = 74 if slot == 0 else 58
            place(parts["bass"], kit.bass_pizz.note(above(root, "F#1"), human(velocity, rng)), t, rng)
            place(parts["cello"], kit.cello_pizz.note(above(root, "F#2"), human(velocity - 6, rng)), t, rng)
        if slot in (2, 5):
            name = third if slot == 2 else fifth
            place(parts["viola"], kit.viola_pizz.note(above(name, "D4"), human(50, rng)), t, rng)
        if slot == 0 or (slot == 6 and felt == 1):
            place(parts["timpani"], kit.timpani.note(above(root, "F#2"), human(46, rng)), t, rng)
    for bar, beat, name in TUNE:
        place(parts["violin"], kit.violin_pizz.note(midi(name), human(92, rng)), at(bar, beat), rng)
    # Two soft low flutes, held with no vibrato: the tension you feel more than hear. A tremolo
    # here sounded like one note repeating, and violins rebuilt without vibrato like an
    # electronic beep (the developer, 2026-11-07).
    for chord in CHORDS:
        _, fifth, third = HARMONY[chord.first]
        for name, lowest in ((fifth, "C4"), (third, "F4")):
            clip = kit.flute.note(above(name, lowest), human(38, rng), 7.6, 1.2)
            place(parts["shimmer"], clip, at(chord.first), rng, 0.02)
    return parts


def render_full(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: empty() for name in FULL_TARGET}
    for bar, t, slot, felt in felt_slots():
        root, fifth, third = HARMONY[bar]
        strong = slot in (0, 3, 6)
        # The engine: low strings on every slot, leaning on a 3+3+2 pattern.
        velocity = 108 if strong else 66
        place(parts["bass"], kit.bass_spic.note(above(root, "F#1"), human(velocity, rng)), t, rng, 0.004)
        place(parts["cello"], kit.cello_spic.note(above(root, "F#2"), human(velocity, rng)), t, rng, 0.004)
        pattern = (fifth, root, fifth, fifth, root, fifth, third, fifth)
        place(parts["viola"], kit.viola_spic.note(above(pattern[slot], "D4"), human(velocity - 8, rng)), t, rng, 0.004)
        # Violins repeat the tune's current note, which is what cuts through on a phone.
        name = tune_at(t)
        note = midi(name) if name else above(third, "F#4")
        if note < midi("F#4"):
            note += 12
        place(parts["violin"], kit.violin_spic.note(note, human(velocity, rng)), t, rng, 0.004)
        if strong:
            for tone, lowest in ((root, "F#2"), (fifth, "C#3")):
                place(parts["trombone"], kit.trombone_stac.note(above(tone, lowest), human(100, rng)), t, rng)
            place(parts["timpani"], kit.timpani.note(above(root, "F#2"), human(112 if slot == 0 else 92, rng)), t, rng)
        if slot in (0, 3):
            place(parts["tuba"], kit.tuba_stac.note(above(root, "F#1"), human(96, rng)), t, rng)
            place(parts["drum"], kit.drum.hit(1.0 if slot == 0 else 0.7), t, rng)
        if slot in (2, 6):
            place(parts["snare"], kit.snare.hit(1.0), t, rng, 0.003)
        elif slot == 7:
            place(parts["snare"], kit.snare_soft.hit(0.5), t, rng, 0.003)
        # A fill into the next phrase at the end of every eighth bar.
        if bar in (8, 16) and felt == 1 and slot >= 4:
            place(parts["timpani"], kit.timpani.note(above(root, "F#2"), human(78 + slot * 6, rng)), t, rng)
            place(parts["snare"], kit.snare.hit(0.5 + slot * 0.07), t, rng, 0.003)
    for bar in (1, 5, 9, 13):
        place(parts["cymbal"], kit.cymbal.hit(1.0), at(bar), rng, 0.0)

    # Brass carries the tune an octave down, and long notes hold until the next one. The horn
    # samples stop at C4 and start again at D5, so the trombones take the notes in between.
    events = [(at(bar, beat), midi(name) - 12) for bar, beat, name in TUNE]
    # The tune hasn't started in bars 1-2, so horns hold an open fifth there.
    for name in ("D3", "A3"):
        place(parts["horn"], kit.horn_sus.note(midi(name), human(96, rng), 7.4, 0.8), at(1), rng, 0.01)
    for index, (start, note) in enumerate(events):
        following = events[index + 1][0] if index + 1 < len(events) else at(17)
        hold = min(following - start, 4.0)
        brass = kit.horn_sus if note <= midi("C4") else kit.trombone_sus
        place(parts["horn"], brass.note(note, human(112, rng), hold, 0.25), start, rng, 0.01)
    return parts


def layers(kit: Kit, rng: np.random.Generator, hall: np.ndarray, room: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "calm": render_calm(rng, hall),
        "tense": mix_parts(render_tense(kit, rng), TENSE_TARGET, room, 0.3),
        "full": mix_parts(render_full(kit, rng), FULL_TARGET, room, 0.2),
    }
