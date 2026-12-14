"""Drowned District: melancholy and ghostly, for the sunken town and the Galleon Graveyard.

E minor in 6/8, at 52 dotted-quarter beats a minute, with the raised seventh (D sharp) only
in the B7 chords, as an old sailors' song would have it. Calm is a music box playing a tune
that sounds older than it is, through warped tape, over a rocking piano and the sea; a
hunter close adds a harp rolling in sixes, plucked basses and a ghostly held flute; a charge
turns it into a ghost shanty, strings rolling and brass on the beats. Its rhythm and tune are
its own: nothing from pirate films. A step is an eighth, 0.385 s; a bar is 2.31 s; 24 bars
are 55.4 s.
"""

from __future__ import annotations

import numpy as np

import musiclib as lib
from musiclib import midi
from songkit import Chord, Die, Grid, Kit, Leave, Tier, above, blend, brass_voice, chord_at, human, line, mix_parts, ocean, pads, place, roomed, sub

ID = "drowned-district"
TITLE = "Drowned District"
PLACE = "The Drowned District and the Galleon Graveyard"
MOOD = "Melancholy and ghostly: an old song from a town the sea took."
LEAD = "Music box and piano, then rolling harp and a ghostly flute, then a ghost shanty for strings and brass"
KEY = ("E", "aeolian")
TEMPO = "52 dotted-quarter BPM, in 6/8"
SEED = 3511

GRID = Grid(step_s=60.0 / 52.0 / 3.0, steps_per_bar=6, beat_steps=3, bars=24, meter="6/8")
SLOT_S = GRID.step_s / 2.0
STING_GRID_S = GRID.step_s

CHORDS = [
    Chord(1, 3, "Em", ("E2", "B2", "G3", "B3"), ("E", "G", "B")),
    Chord(3, 5, "C", ("C3", "G3", "E4"), ("C", "E", "G")),
    Chord(5, 7, "Am", ("A2", "E3", "C4"), ("A", "C", "E")),
    Chord(7, 9, "B7", ("B2", "F#3", "A3", "D#4"), ("B", "D#", "F#")),
    Chord(9, 11, "Em", ("E2", "B2", "G3", "B3"), ("E", "G", "B")),
    Chord(11, 13, "G", ("G2", "D3", "B3"), ("G", "B", "D")),
    Chord(13, 15, "D", ("D3", "A3", "F#4"), ("D", "F#", "A")),
    Chord(15, 17, "Em", ("E3", "B3", "G4"), ("E", "G", "B")),
    Chord(17, 19, "C", ("C3", "G3", "E4"), ("C", "E", "G")),
    Chord(19, 21, "Am", ("A2", "E3", "C4"), ("A", "C", "E")),
    Chord(21, 23, "D", ("D3", "A3", "F#4"), ("D", "F#", "A")),
    Chord(23, 25, "B7", ("B2", "F#3", "A3", "D#4"), ("B", "D#", "F#")),
]
TONES = {
    1: ("E", "G", "B"),
    3: ("C", "E", "G"),
    5: ("A", "C", "E"),
    7: ("B", "D#", "F#"),
    9: ("E", "G", "B"),
    11: ("G", "B", "D"),
    13: ("D", "F#", "A"),
    15: ("E", "G", "B"),
    17: ("C", "E", "G"),
    19: ("A", "C", "E"),
    21: ("D", "F#", "A"),
    23: ("B", "D#", "F#"),
}

# (bar, step, note, length in eighths): long-short, long-short, then a held note, in sixes.
TUNE = [
    (1, 0, "B4", 2), (1, 2, "E5", 1), (1, 3, "E5", 2), (1, 5, "F#5", 1), (2, 0, "G5", 3), (2, 3, "E5", 3),
    (3, 0, "G5", 2), (3, 2, "F#5", 1), (3, 3, "E5", 2), (3, 5, "D5", 1), (4, 0, "E5", 3), (4, 3, "C5", 3),
    (5, 0, "A4", 2), (5, 2, "C5", 1), (5, 3, "E5", 2), (5, 5, "D5", 1), (6, 0, "C5", 3), (6, 3, "A4", 3),
    (7, 0, "B4", 2), (7, 2, "D#5", 1), (7, 3, "F#5", 2), (7, 5, "A5", 1), (8, 0, "F#5", 3), (8, 3, "D#5", 3),
    (9, 0, "E5", 2), (9, 2, "G5", 1), (9, 3, "B5", 2), (9, 5, "A5", 1), (10, 0, "G5", 3), (10, 3, "E5", 3),
    (11, 0, "D5", 2), (11, 2, "G5", 1), (11, 3, "B5", 2), (11, 5, "A5", 1), (12, 0, "G5", 3), (12, 3, "D5", 3),
    (13, 0, "F#5", 2), (13, 2, "A5", 1), (13, 3, "D6", 2), (13, 5, "A5", 1), (14, 0, "F#5", 3), (14, 3, "D5", 3),
    (15, 0, "E5", 2), (15, 2, "F#5", 1), (15, 3, "G5", 2), (15, 5, "B4", 1), (16, 0, "E5", 6),
    (17, 0, "E5", 2), (17, 2, "G5", 1), (17, 3, "C6", 2), (17, 5, "B5", 1), (18, 0, "G5", 3), (18, 3, "E5", 3),
    (19, 0, "C5", 2), (19, 2, "E5", 1), (19, 3, "A5", 2), (19, 5, "G5", 1), (20, 0, "E5", 3), (20, 3, "C5", 3),
    (21, 0, "D5", 2), (21, 2, "F#5", 1), (21, 3, "A5", 2), (21, 5, "F#5", 1), (22, 0, "D5", 3), (22, 3, "A4", 3),
    (23, 0, "B4", 2), (23, 2, "D#5", 1), (23, 3, "F#5", 2), (23, 5, "A5", 1), (24, 0, "F#5", 3), (24, 3, "D#5", 3),
]

CALM_TARGET = {"box": -26.0, "piano": -25.0, "clarinet": -30.0, "pad": -28.0, "sub": -40.0, "ocean": -37.0}
TENSE_TARGET = {"harp": -25.0, "pizz": -28.0, "ghost": -33.0, "drum": -30.0, "clarinet": -28.0}
FULL_TARGET = {
    "violin": -21.0,
    "cello": -23.0,
    "viola": -26.0,
    "bass": -27.0,
    "brass": -22.0,
    "stabs": -26.0,
    "timpani": -25.0,
    "drums": -25.0,
    "snare": -30.0,
    "cymbal": -33.0,
}

TIER = Tier(voice="harp", sparkle="glock", lowest="E5", step_s=0.12)
DIE = Die(root="E2", line=((1.0, "E4", 44), (2.0, "B3", 38), (3.1, "G3", 34), (4.4, "E3", 30)), bed="cello_sus")
# A sailor's homecoming: C and D, then E major, the minor song ending bright.
LEAVE = Leave(
    sweep=("E4", "G4", "A4", "B4", "D5", "E5"),
    chords=(
        (0.5, 1.0, ("C3", "G3", "C4", "E4", "G4")),
        (1.5, 0.9, ("D3", "A3", "D4", "F#4", "A4")),
        (2.4, 3.2, ("E2", "B2", "E3", "G#3", "B3", "E4", "G#4", "B4")),
    ),
    brass=((0.5, 0.9, ("C3", "G3")), (1.5, 0.8, ("D3", "A3")), (2.4, 3.0, ("E3", "B3", "G#4", "E5"))),
    top="E7",
    root="E3",
)


def tones(bar: int) -> tuple[str, str, str]:
    return TONES[chord_at(CHORDS, bar).first]


def render_calm(kit: Kit, rng: np.random.Generator, hall: np.ndarray) -> np.ndarray:
    box, piano, clarinet = GRID.empty(), GRID.empty(), GRID.empty()
    # The music box: the tune an octave up on soft glockenspiel, first and last thirds only.
    for bar, step, name, length in TUNE:
        if bar <= 8 or bar >= 17:
            clip = kit.glock.note(midi(name) + 12, human(46, rng, 3.0), max(length * GRID.step_s, 0.4), 0.8)
            place(box, clip, GRID.at(bar, step), rng, 0.006)
    # A rocking piano: the bass on one, the chord on four, softly.
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        if step == 0:
            place(piano, kit.piano.note(above(root, "E2"), human(40, rng), 1.0, 1.0, rng), t, rng, 0.012)
        if step == 3:
            for index, (name, lowest) in enumerate(((third, "G3"), (fifth, "B3"))):
                place(piano, kit.piano.note(above(name, lowest), human(30, rng), 1.0, 1.0, rng), t + index * 0.02, rng, 0.012)
    # A clarinet holds the chord's third every other region, far off.
    for index, chord in enumerate(CHORDS):
        if index % 2 == 0:
            _, third, _ = TONES[chord.first]
            clip = kit.clarinet.note(above(third, "G4"), human(46, rng), 2 * GRID.bar_s - 0.6, 1.0)
            place(clarinet, clip, GRID.at(chord.first), rng, 0.02)

    old_box = lib.wow_wrapped(roomed(box, hall, 0.5, high_pass=400.0, low_pass=6000.0), SEED, 4.5)
    parts = {
        "box": old_box,
        "piano": lib.wow_wrapped(roomed(piano, hall, 0.45, high_pass=60.0, low_pass=4500.0), SEED + 1, 2.4),
        "clarinet": roomed(clarinet, hall, 0.7, high_pass=150.0, low_pass=3500.0),
        "pad": roomed(pads(GRID, CHORDS, rng, cutoff=600.0, sweep=250.0), hall, 0.3, high_pass=80.0),
        "sub": sub(GRID, CHORDS),
        "ocean": ocean(GRID, 4.0),
    }
    return blend(parts, CALM_TARGET)


def render_tense(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in TENSE_TARGET}
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        # A harp rolling in sixes: the bass, the fifth, the octave, the third, the fifth, the octave.
        name, lowest = ((root, "E2"), (fifth, "B2"), (root, "E3"), (third, "G3"), (fifth, "B3"), (root, "E4"))[step]
        place(parts["harp"], kit.harp.note(above(name, lowest), human(64 if step in (0, 3) else 48, rng), 1.0, 0.5), t, rng, 0.006)
        if step in (0, 3):
            place(parts["pizz"], kit.cello_pizz.note(above(root, "F#2"), human(74 if step == 0 else 60, rng)), t, rng)
            place(parts["drum"], kit.frame_drum_muted.hit(0.9 if step == 0 else 0.55), t, rng, 0.003)
    for chord in CHORDS:
        _, third, fifth = TONES[chord.first]
        # A soft low flute held over the region, with no vibrato. A tremolo here sounded like one note
        # repeating, and violins rebuilt without vibrato like an electronic beep (the developer,
        # 2026-11-07).
        clip = kit.flute.note(above(fifth, "E4"), human(34, rng), 2 * GRID.bar_s - 0.3, 0.8)
        place(parts["ghost"], clip, GRID.at(chord.first), rng, 0.02)
    # The clarinet sings the middle of the tune, low and soft.
    line(parts["clarinet"], kit, "clarinet", GRID, [e for e in TUNE if 9 <= e[0] <= 16], rng, velocity=64, shift=-12, legato=0.95, release_s=0.3)
    return parts


def render_full(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in FULL_TARGET}
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        strong = step in (0, 3)
        # The roll: low strings on every eighth, leaning on the two big beats.
        place(parts["cello"], kit.cello_spic.note(above(root, "F#2"), human(104 if strong else 66, rng)), t, rng, 0.004)
        name = (fifth, third, fifth, fifth, third, root)[step]
        place(parts["viola"], kit.viola_spic.note(above(name, "D4"), human(88 if strong else 58, rng)), t, rng, 0.004)
        if strong:
            place(parts["bass"], kit.bass_spic.note(above(root, "F#1"), human(100, rng)), t, rng)
            place(parts["timpani"], kit.timpani.note(above(root, "F#2"), human(106 if step == 0 else 88, rng)), t, rng)
            for tone, lowest in ((root, "F#2"), (fifth, "C#3")):
                place(parts["stabs"], kit.trombone_stac.note(above(tone, lowest), human(96, rng)), t, rng)
            place(parts["stabs"], kit.horn_stac.note(above(third, "D3"), human(92, rng)), t, rng)
        # Drums in sixes: a big drum on one, a tom answering on two and five.
        if step == 0:
            place(parts["drums"], kit.frame_drum.hit(1.0), t, rng, 0.003)
        if step in (2, 5):
            place(parts["drums"], kit.tom.hit(0.75 if step == 2 else 0.6), t, rng, 0.003)
        if step == 3:
            place(parts["snare"], kit.snare.hit(0.8), t, rng, 0.003)
        if bar in (8, 16, 24) and step >= 3:
            place(parts["drums"], kit.tom.hit(0.55 + step * 0.06), t, rng, 0.003)
    for bar in (1, 9, 17):
        place(parts["cymbal"], kit.cymbal.hit(1.0), GRID.at(bar), rng, 0.0)
    line(parts["violin"], kit, "violin_sus", GRID, TUNE, rng, velocity=102, legato=0.95, release_s=0.25)
    # Brass on the tune's long notes, an octave down: the crew joining in.
    for bar, step, name, length in TUNE:
        if length >= 3:
            note = midi(name) - 12
            clip = kit.play(brass_voice(note), note, human(102, rng), rng, length * GRID.step_s, 0.3)
            place(parts["brass"], clip, GRID.at(bar, step), rng, 0.01)
    return parts


def layers(kit: Kit, rng: np.random.Generator, hall: np.ndarray, room: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "calm": render_calm(kit, rng, hall),
        "tense": mix_parts(render_tense(kit, rng), TENSE_TARGET, hall, 0.35),
        "full": mix_parts(render_full(kit, rng), FULL_TARGET, room, 0.22),
    }
