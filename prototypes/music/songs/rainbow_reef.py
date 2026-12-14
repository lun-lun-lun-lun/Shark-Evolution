"""Rainbow Reef: bright and busy, for the reef and its channels by day.

G Mixolydian (the major scale with a flat seventh, F) at 100 beats a minute in 4/4. The calm
layer is mallets in groups of three against the beat, the cross-rhythm La Mer uses for
restless water and Reich uses for interlocking parts, with a flute tune now and then. A hunter
close adds a skipping bassoon, a ticking xylophone and plucks; a charge adds driving strings,
horns and toms on 3+3+2. A step is a sixteenth, 0.15 s; a bar is 2.4 s; 24 bars are 57.6 s.
"""

from __future__ import annotations

import numpy as np

from musiclib import midi
from songkit import Chord, Die, Grid, Kit, Leave, Tier, above, blend, brass_voice, chord_at, human, line, mix_parts, ocean, pads, place, roomed, sub

ID = "rainbow-reef"
TITLE = "Rainbow Reef"
PLACE = "Rainbow Reef and the reef channels, by day"
MOOD = "Bright and busy, like light moving on coral."
LEAD = "Marimba and flute, then bassoon and xylophone, then strings, horns and toms"
KEY = ("G", "mixolydian")
TEMPO = "100 BPM"
SEED = 3101

GRID = Grid(step_s=0.15, steps_per_bar=16, beat_steps=4, bars=24, meter="4/4")
SLOT_S = 0.15

CHORDS = [
    Chord(1, 3, "G", ("G2", "D3", "B3", "D4"), ("G", "B", "D")),
    Chord(3, 5, "F/G", ("G2", "F3", "A3", "C4"), ("F", "A", "C")),
    Chord(5, 7, "C", ("C3", "G3", "E4"), ("C", "E", "G")),
    Chord(7, 9, "G", ("G2", "D3", "B3", "D4"), ("G", "B", "D")),
    Chord(9, 11, "Em7", ("E3", "B3", "D4", "G4"), ("E", "G", "B")),
    Chord(11, 13, "Am7", ("A2", "E3", "G3", "C4"), ("A", "C", "E")),
    Chord(13, 15, "F", ("F2", "C3", "A3", "C4"), ("F", "A", "C")),
    Chord(15, 17, "C/G", ("G2", "C3", "E3", "G3"), ("C", "E", "G")),
    Chord(17, 19, "G", ("G2", "D3", "B3", "D4"), ("G", "B", "D")),
    Chord(19, 21, "F/G", ("G2", "F3", "A3", "C4"), ("F", "A", "C")),
    Chord(21, 23, "Dm7", ("D3", "A3", "C4", "F4"), ("D", "F", "A")),
    Chord(23, 25, "F/G", ("G2", "F3", "A3", "C4"), ("F", "A", "C")),
]
# Each region's bass root and chord tones, for the patterns: (root, third, fifth).
TONES = {
    1: ("G", "B", "D"),
    3: ("G", "A", "C"),  # over the G pedal, the F chord's top
    5: ("C", "E", "G"),
    7: ("G", "B", "D"),
    9: ("E", "G", "B"),
    11: ("A", "C", "E"),
    13: ("F", "A", "C"),
    15: ("G", "C", "E"),
    17: ("G", "B", "D"),
    19: ("G", "A", "C"),
    21: ("D", "F", "A"),
    23: ("G", "A", "C"),
}

# The tune: (bar, step, note, length in sixteenths). Two bouncing phrases, a lyrical middle
# over the minor chords, then the bounce again with a new ending.
BOUNCE = [
    (1, 0, "D5", 3), (1, 3, "G5", 3), (1, 6, "B5", 2), (1, 8, "A5", 2), (1, 10, "G5", 2), (1, 12, "D5", 4),
    (2, 0, "E5", 2), (2, 2, "G5", 2), (2, 4, "D5", 8), (2, 12, "B4", 4),
    (3, 0, "C5", 3), (3, 3, "F5", 3), (3, 6, "A5", 2), (3, 8, "G5", 2), (3, 10, "F5", 2), (3, 12, "C5", 4),
    (4, 0, "D5", 2), (4, 2, "F5", 2), (4, 4, "C5", 8),
]
TUNE = (
    BOUNCE
    + [
        (5, 0, "E5", 3), (5, 3, "G5", 3), (5, 6, "C6", 2), (5, 8, "B5", 2), (5, 10, "G5", 2), (5, 12, "E5", 4),
        (6, 0, "F5", 2), (6, 2, "E5", 2), (6, 4, "D5", 2), (6, 6, "C5", 6),
        (7, 0, "D5", 2), (7, 2, "G5", 2), (7, 4, "A5", 2), (7, 6, "B5", 4), (7, 10, "A5", 2), (7, 12, "G5", 4),
        (8, 0, "F5", 2), (8, 2, "E5", 2), (8, 4, "D5", 8),
        # The middle: longer notes, the tune leaning on each chord's top.
        (9, 0, "B4", 6), (9, 6, "D5", 2), (9, 8, "E5", 8),
        (10, 0, "G5", 6), (10, 6, "E5", 2), (10, 8, "D5", 8),
        (11, 0, "C5", 6), (11, 6, "E5", 2), (11, 8, "A5", 8),
        (12, 0, "G5", 6), (12, 6, "E5", 2), (12, 8, "C5", 8),
        (13, 0, "A4", 4), (13, 4, "C5", 4), (13, 8, "F5", 8),
        (14, 0, "E5", 4), (14, 4, "F5", 4), (14, 8, "A5", 8),
        (15, 0, "G5", 8), (15, 8, "E5", 4), (15, 12, "C5", 4),
        (16, 0, "D5", 12),
    ]
    + [(bar + 16, step, note, length) for bar, step, note, length in BOUNCE]
    + [
        (21, 0, "A5", 3), (21, 3, "F5", 3), (21, 6, "D5", 2), (21, 8, "C5", 2), (21, 10, "D5", 2), (21, 12, "F5", 4),
        (22, 0, "E5", 2), (22, 2, "D5", 2), (22, 4, "A4", 8),
        (23, 0, "C5", 3), (23, 3, "F5", 3), (23, 6, "G5", 10),
        (24, 8, "A4", 2), (24, 10, "C5", 2), (24, 12, "D5", 4),
    ]
)

CALM_TARGET = {"marimba": -25.0, "kalimba": -30.0, "flute": -26.0, "pad": -30.0, "sub": -40.0, "ocean": -42.0}
TENSE_TARGET = {"bassoon": -26.0, "xylo": -30.0, "pizz": -29.0, "clarinet": -27.0, "drum": -31.0}
FULL_TARGET = {
    "bass": -27.0,
    "cello": -24.0,
    "viola": -27.0,
    "violin": -21.0,
    "xylo": -28.0,
    "horn": -22.0,
    "trombone": -25.0,
    "timpani": -26.0,
    "toms": -26.0,
    "snare": -27.0,
    "drum": -30.0,
    "cymbal": -33.0,
}

TIER = Tier(voice="marimba", sparkle="glock", lowest="B4", step_s=0.1)
DIE = Die(root="G2", line=((1.0, "G4", 46), (2.0, "D4", 40), (3.1, "A#3", 36), (4.4, "G3", 32)), voice="harp", bed="cello_sus")
# The flat seventh's own way home: F to G, with the brass open on the last chord.
LEAVE = Leave(
    sweep=("G4", "A4", "B4", "D5", "E5", "G5"),
    chords=((0.5, 1.6, ("F2", "C3", "A3", "C4", "F4", "A4")), (2.1, 3.4, ("G2", "D3", "B3", "D4", "G4", "B4", "D5"))),
    brass=((0.5, 1.5, ("F3", "A3")), (2.1, 3.2, ("G3", "B3", "D4", "G5"))),
    top="G6",
    root="G2",
)

ACCENTS = (0, 3, 6, 8, 11, 14)  # 3+3+2, twice a bar


def tones(bar: int) -> tuple[str, str, str]:
    return TONES[chord_at(CHORDS, bar).first]


def render_calm(kit: Kit, rng: np.random.Generator, hall: np.ndarray) -> np.ndarray:
    marimba, kalimba, flute = GRID.empty(), GRID.empty(), GRID.empty()
    threes = (0, 3, 6, 9, 12, 14)
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        # Mallets in threes against the four beats, climbing and falling through the chord.
        if step in threes:
            index = threes.index(step)
            name = (root, fifth, third, fifth, root, third)[index]
            lowest = ("D4", "G4", "A4", "D5", "G4", "B4")[index]
            velocity = 64 if step == 0 else 48
            place(marimba, kit.marimba.note(above(name, lowest), human(velocity, rng)), t, rng, 0.006)
        if step == 0 and bar % 2 == 1:
            place(marimba, kit.marimba.note(above(root, "G2"), human(58, rng)), t, rng)
        # The kalimba fills the gaps off the beat, every other bar.
        if bar % 2 == 0 and step in (2, 6, 10, 14):
            name = (third, fifth, root, fifth)[(2, 6, 10, 14).index(step)]
            place(kalimba, kit.kalimba.note(above(name, "C5"), human(52, rng)), t, rng, 0.008)
    line(flute, kit, "flute", GRID, [e for e in TUNE if e[0] <= 4 or 17 <= e[0] <= 20], rng, velocity=60, legato=0.9, release_s=0.3)

    parts = {
        "marimba": roomed(marimba, hall, 0.3, high_pass=90.0),
        "kalimba": roomed(kalimba, hall, 0.45, high_pass=150.0),
        "flute": roomed(flute, hall, 0.4, high_pass=200.0),
        "pad": roomed(pads(GRID, CHORDS, rng, cutoff=950.0, sweep=350.0), hall, 0.3, high_pass=90.0),
        "sub": sub(GRID, CHORDS),
        "ocean": ocean(GRID, 4.0),
    }
    return blend(parts, CALM_TARGET)


def render_tense(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in TENSE_TARGET}
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        # A skipping bassoon: the root on 1 and 3, a leap up just before 2 and 4.
        if step in (0, 8):
            place(parts["bassoon"], kit.bassoon_stac.note(above(root, "B1"), human(86 if step == 0 else 76, rng)), t, rng)
        if step in (6, 14):
            note = above(fifth, "B1") if step == 6 else above(root, "B1") + 12
            place(parts["bassoon"], kit.bassoon_stac.note(note, human(68, rng)), t, rng)
        # The xylophone ticks on every eighth, fifth and root: something's counting.
        if step % 2 == 0:
            name = fifth if (step // 2) % 2 == 0 else root
            place(parts["xylo"], kit.xylo.note(above(name, "G5"), human(54 if step % 4 == 0 else 42, rng)), t, rng, 0.003)
        if step in (2, 6, 10, 14):
            for name, lowest in ((third, "B3"), (fifth, "D4")):
                place(parts["pizz"], kit.violin_pizz.note(above(name, lowest), human(58, rng)), t, rng)
        if step % 2 == 0:
            gain = 0.9 if step in (4, 12) else 0.35
            place(parts["drum"], kit.frame_drum_muted.hit(gain), t, rng, 0.003)
    # The clarinet answers the middle of the tune in short notes, an octave down.
    for bar, step, name, _ in TUNE:
        if 9 <= bar <= 16:
            place(parts["clarinet"], kit.clarinet_stac.note(midi(name) - 12, human(72, rng)), GRID.at(bar, step), rng)
    return parts


def render_full(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in FULL_TARGET}
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        accent = step in ACCENTS
        if step % 2 == 0 or accent:
            velocity = 104 if accent else 68
            place(parts["cello"], kit.cello_spic.note(above(root, "F#2"), human(velocity, rng)), t, rng, 0.004)
        if accent:
            place(parts["bass"], kit.bass_spic.note(above(root, "F#1"), human(100, rng)), t, rng, 0.004)
            for tone, lowest in ((root, "F#2"), (fifth, "C#3")):
                if step in (0, 6, 8):
                    place(parts["trombone"], kit.trombone_stac.note(above(tone, lowest), human(98, rng)), t, rng)
        name = (fifth, third)[step % 2]
        place(parts["viola"], kit.viola_spic.note(above(name, "D4"), human(88 if accent else 56, rng)), t, rng, 0.004)
        if step in (0, 8):
            place(parts["timpani"], kit.timpani.note(above(root, "F#2"), human(100 if step == 0 else 84, rng)), t, rng)
        if step in (0, 10):
            place(parts["drum"], kit.drum.hit(1.0 if step == 0 else 0.7), t, rng)
        if step in (4, 12):
            place(parts["snare"], kit.snare.hit(1.0), t, rng, 0.003)
        elif step == 15:
            place(parts["snare"], kit.snare_soft.hit(0.5), t, rng, 0.003)
        if step in (0, 3, 6) and bar % 2 == 0:
            place(parts["toms"], kit.tom.hit(0.9 if step == 0 else 0.6), t, rng, 0.003)
        # A tom run into each eight-bar phrase.
        if bar in (8, 16, 24) and step >= 8:
            place(parts["toms"], kit.tom.hit(0.45 + (step - 8) * 0.06), t, rng, 0.003)
    for bar in (1, 9, 17):
        place(parts["cymbal"], kit.cymbal.hit(1.0), GRID.at(bar), rng, 0.0)

    # Violins sing the whole tune, the xylophone doubles its bright phrases.
    line(parts["violin"], kit, "violin_sus", GRID, TUNE, rng, velocity=100, legato=0.95, release_s=0.2)
    for bar, step, name, _ in TUNE:
        if bar <= 8 or bar >= 17:
            place(parts["xylo"], kit.xylo.note(midi(name) + 12, human(70, rng)), GRID.at(bar, step), rng, 0.004)
    # Horns hold the middle's long notes an octave down, and the chord's root and fifth elsewhere.
    for bar, step, name, length in TUNE:
        if 9 <= bar <= 16 and length >= 6:
            note = midi(name) - 12
            clip = kit.play(brass_voice(note), note, human(104, rng), rng, length * GRID.step_s, 0.3)
            place(parts["horn"], clip, GRID.at(bar, step), rng, 0.01)
    for chord in CHORDS:
        if 9 <= chord.first <= 16:
            continue
        root, _, fifth = TONES[chord.first]
        for name, lowest in ((root, "G2"), (fifth, "C3")):
            note = above(name, lowest)
            clip = kit.play("horn_sus", note, human(92, rng), rng, 2 * GRID.bar_s - 0.3, 0.4)
            place(parts["horn"], clip, GRID.at(chord.first), rng, 0.01)
    return parts


def layers(kit: Kit, rng: np.random.Generator, hall: np.ndarray, room: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "calm": render_calm(kit, rng, hall),
        "tense": mix_parts(render_tense(kit, rng), TENSE_TARGET, room, 0.3),
        "full": mix_parts(render_full(kit, rng), FULL_TARGET, room, 0.2),
    }
