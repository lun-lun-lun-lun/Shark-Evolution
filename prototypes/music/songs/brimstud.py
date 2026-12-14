"""Brimstud: hot, driving adventure, for Mount Brimstud's vents and the Rusty Rig.

B major in 7/8, an eighth every 0.2 s, grouped 2+2+3. It borrows chords a third away from
the key (G, D and the flat seventh's A), the chromatic mediants film music uses for big,
adventurous sights. Calm is an engine of low marimba and kalimba, the bright plucked metal
Subnautica leans on; a hunter close adds toms on the groups, a ticking xylophone and driving
cellos; a charge adds brass on every group, strings and timpani. A bar is 1.4 s; 40 bars are
56 s, in ten four-bar regions.
"""

from __future__ import annotations

import numpy as np

from musiclib import midi
from songkit import Chord, Die, Grid, Kit, Leave, Tier, above, blend, brass_voice, chord_at, human, line, mix_parts, ocean, pads, place, roomed, sub

ID = "brimstud"
TITLE = "Brimstud"
PLACE = "Mount Brimstud and the Rusty Rig"
MOOD = "Hot and driving: fire, iron and a long way to go."
LEAD = "Marimba and kalimba, then toms and a ticking xylophone, then brass on every group"
KEY = ("B", "major")
TEMPO = "300 eighths a minute, in 7/8"
SEED = 3613

GRID = Grid(step_s=0.2, steps_per_bar=7, beat_steps=7, bars=40, meter="7/8")
SLOT_S = 0.2
STING_GRID_S = 0.2
GROUPS = (0, 2, 4)  # 2+2+3

CHORDS = [
    Chord(1, 5, "B", ("B1", "F#2", "D#3", "F#3"), ("B", "D#", "F#")),
    Chord(5, 9, "G", ("G2", "D3", "B3"), ("G", "B", "D")),
    Chord(9, 13, "B", ("B1", "F#2", "D#3", "B3"), ("B", "D#", "F#")),
    Chord(13, 17, "D", ("D3", "A3", "F#4"), ("D", "F#", "A")),
    Chord(17, 21, "E", ("E2", "B2", "G#3"), ("E", "G#", "B")),
    Chord(21, 25, "C#m7", ("C#3", "G#3", "B3", "E4"), ("C#", "E", "G#")),
    Chord(25, 29, "G", ("G2", "D3", "B3"), ("G", "B", "D")),
    Chord(29, 33, "A", ("A2", "E3", "C#4"), ("A", "C#", "E")),
    Chord(33, 37, "B", ("B1", "F#2", "D#3", "F#3"), ("B", "D#", "F#")),
    Chord(37, 41, "F#", ("F#2", "C#3", "A#3"), ("F#", "A#", "C#")),
]
TONES = {c.first: tuple(c.chime) for c in CHORDS}

# The tune, two bars to a phrase, a long note ending each group of three: (bar, step, note, eighths).
TUNE = [
    (3, 0, "F#4", 2), (3, 2, "G#4", 2), (3, 4, "B4", 3), (4, 0, "C#5", 2), (4, 2, "B4", 2), (4, 4, "F#4", 3),
    (5, 0, "G4", 2), (5, 2, "B4", 2), (5, 4, "D5", 3), (6, 0, "B4", 4), (6, 4, "G4", 3),
    (7, 0, "B4", 2), (7, 2, "D5", 2), (7, 4, "G5", 3), (8, 0, "F#5", 4), (8, 4, "D5", 3),
    (9, 0, "D#5", 2), (9, 2, "C#5", 2), (9, 4, "B4", 3), (10, 0, "F#4", 4), (10, 4, "B4", 3),
    (11, 0, "D#5", 2), (11, 2, "F#5", 2), (11, 4, "G#5", 3), (12, 0, "F#5", 7),
    (13, 0, "F#5", 2), (13, 2, "E5", 2), (13, 4, "D5", 3), (14, 0, "A4", 4), (14, 4, "D5", 3),
    (15, 0, "F#5", 2), (15, 2, "A5", 2), (15, 4, "F#5", 3), (16, 0, "E5", 4), (16, 4, "D5", 3),
    (17, 0, "E5", 2), (17, 2, "G#5", 2), (17, 4, "B5", 3), (18, 0, "G#5", 4), (18, 4, "E5", 3),
    (19, 0, "F#5", 2), (19, 2, "G#5", 2), (19, 4, "E5", 3), (20, 0, "B4", 7),
    (21, 0, "C#5", 2), (21, 2, "E5", 2), (21, 4, "G#5", 3), (22, 0, "F#5", 4), (22, 4, "E5", 3),
    (23, 0, "C#5", 2), (23, 2, "B4", 2), (23, 4, "G#4", 3), (24, 0, "B4", 7),
    (25, 0, "D5", 2), (25, 2, "B4", 2), (25, 4, "G4", 3), (26, 0, "B4", 4), (26, 4, "D5", 3),
    (27, 0, "G5", 2), (27, 2, "F#5", 2), (27, 4, "D5", 3), (28, 0, "B4", 7),
    (29, 0, "C#5", 2), (29, 2, "E5", 2), (29, 4, "A5", 3), (30, 0, "E5", 4), (30, 4, "C#5", 3),
    (31, 0, "A4", 2), (31, 2, "C#5", 2), (31, 4, "E5", 3), (32, 0, "E5", 7),
    (33, 0, "D#5", 2), (33, 2, "F#5", 2), (33, 4, "B5", 3), (34, 0, "F#5", 4), (34, 4, "D#5", 3),
    (35, 0, "C#5", 2), (35, 2, "D#5", 2), (35, 4, "B4", 3), (36, 0, "F#4", 7),
    (37, 0, "F#4", 2), (37, 2, "A#4", 2), (37, 4, "C#5", 3), (38, 0, "E5", 4), (38, 4, "C#5", 3),
    (39, 0, "A#4", 2), (39, 2, "C#5", 2), (39, 4, "F#5", 3),
]

CALM_TARGET = {"marimba": -24.5, "kalimba": -28.0, "pad": -29.0, "sub": -39.0, "ocean": -43.0}
TENSE_TARGET = {"toms": -26.0, "cello": -27.0, "xylo": -31.0, "bass": -30.0, "clarinet": -27.0}
FULL_TARGET = {
    "stabs": -23.0,
    "cello": -24.0,
    "viola": -27.0,
    "bass": -27.0,
    "violin": -22.0,
    "horn": -22.0,
    "timpani": -25.0,
    "drum": -28.0,
    "snare": -28.0,
    "toms": -27.0,
    "cymbal": -33.0,
}

# The marimba, not the kalimba: its tines ring each other, which reads as wrong notes alone.
TIER = Tier(voice="marimba", sparkle="xylo", lowest="B4", step_s=0.1)
DIE = Die(root="B2", line=((1.0, "B4", 48), (2.0, "F#4", 42), (3.1, "D4", 38), (4.4, "B3", 34)), voice="marimba", bed="cello_sus")
# A full stop at the end of the road: IV, V, I, with the brass open.
LEAVE = Leave(
    sweep=("B4", "C#5", "D#5", "F#5", "G#5", "B5"),
    chords=(
        (0.5, 1.0, ("E3", "B3", "E4", "G#4", "B4")),
        (1.5, 0.9, ("F#2", "C#3", "F#3", "A#3", "C#4", "F#4")),
        (2.4, 3.2, ("B2", "F#3", "B3", "D#4", "F#4", "B4", "D#5")),
    ),
    brass=((0.5, 0.9, ("E3", "B3")), (1.5, 0.8, ("F#2", "C#3")), (2.4, 3.0, ("B2", "F#3", "D#4", "B4"))),
    top="B6",
    root="B2",
)


def tones(bar: int) -> tuple[str, str, str]:
    return TONES[chord_at(CHORDS, bar).first]


def tune_at(seconds: float) -> int | None:
    current = None
    for bar, step, name, _ in TUNE:
        if GRID.at(bar, step) <= seconds:
            current = midi(name)
    return current


def render_calm(kit: Kit, rng: np.random.Generator, hall: np.ndarray) -> np.ndarray:
    marimba, kalimba = GRID.empty(), GRID.empty()
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        # The engine, in 2+2+3: root, fifth, the octave, the third, the fifth.
        pattern = {0: (root, "E3", 62), 2: (fifth, "B3", 48), 4: (root, "E4", 54), 5: (third, "G#4", 40), 6: (fifth, "B3", 44)}
        if step in pattern:
            name, lowest, velocity = pattern[step]
            place(marimba, kit.marimba.note(above(name, lowest), human(velocity, rng)), t, rng, 0.005)
    line(kalimba, kit, "kalimba", GRID, [e for e in TUNE if e[0] <= 12 or 33 <= e[0] <= 36], rng, velocity=58, legato=1.0, release_s=0.4, spread=0.006)

    parts = {
        "marimba": roomed(marimba, hall, 0.3, high_pass=90.0),
        "kalimba": roomed(kalimba, hall, 0.4, high_pass=150.0),
        "pad": roomed(pads(GRID, CHORDS, rng, cutoff=800.0, sweep=400.0), hall, 0.3, high_pass=80.0),
        "sub": sub(GRID, CHORDS),
        "ocean": ocean(GRID, 4.0),
    }
    return blend(parts, CALM_TARGET)


def render_tense(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in TENSE_TARGET}
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        if step in GROUPS:
            place(parts["toms"], kit.tom.hit(0.9 if step == 0 else 0.6), t, rng, 0.003)
        place(parts["cello"], kit.cello_spic.note(above(root, "F#2"), human(84 if step in GROUPS else 56, rng)), t, rng, 0.004)
        # A high metal tick on the last eighth of every bar.
        if step == 6:
            place(parts["xylo"], kit.xylo.note(above(root, "B5"), human(62, rng)), t, rng, 0.003)
        if step in (0, 4):
            place(parts["bass"], kit.bass_pizz.note(above(root, "F#1"), human(78, rng)), t, rng)
    for bar, step, name, _ in TUNE:
        if 13 <= bar <= 24:
            place(parts["clarinet"], kit.clarinet_stac.note(midi(name), human(72, rng)), GRID.at(bar, step), rng)
    return parts


def render_full(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in FULL_TARGET}
    for bar, step, t in GRID.steps():
        root, third, fifth = tones(bar)
        group = step in GROUPS
        place(parts["cello"], kit.cello_spic.note(above(root, "F#2"), human(104 if group else 70, rng)), t, rng, 0.004)
        name = (fifth, third, fifth, third, fifth, third, fifth)[step]
        place(parts["viola"], kit.viola_spic.note(above(name, "D4"), human(86 if group else 60, rng)), t, rng, 0.004)
        if group:
            place(parts["bass"], kit.bass_spic.note(above(root, "F#1"), human(100, rng)), t, rng)
            for tone, lowest in ((root, "F#2"), (fifth, "C#3")):
                place(parts["stabs"], kit.trombone_stac.note(above(tone, lowest), human(100 if step == 0 else 88, rng)), t, rng)
            place(parts["stabs"], kit.horn_stac.note(above(third, "D3"), human(94, rng)), t, rng)
        # Violins hammer the tune's current note on every eighth, which a phone can play.
        note = tune_at(t) or above(fifth, "F#4")
        while note < midi("F#4"):
            note += 12
        place(parts["violin"], kit.violin_spic.note(note, human(98 if group else 64, rng)), t, rng, 0.004)
        if step in (0, 4):
            place(parts["timpani"], kit.timpani.note(above(root, "F#2"), human(108 if step == 0 else 90, rng)), t, rng)
        if step == 0:
            place(parts["drum"], kit.drum.hit(1.0), t, rng)
        if step == 4:
            place(parts["snare"], kit.snare.hit(1.0), t, rng, 0.003)
        elif step == 6:
            place(parts["snare"], kit.snare_soft.hit(0.5), t, rng, 0.003)
        if bar in (20, 40) and step >= 2:
            place(parts["toms"], kit.tom.hit(0.5 + step * 0.07), t, rng, 0.003)
    for bar in (1, 9, 17, 25, 33):
        place(parts["cymbal"], kit.cymbal.hit(1.0), GRID.at(bar), rng, 0.0)
    # Horns carry the tune's long notes an octave down.
    for bar, step, name, length in TUNE:
        if length >= 3:
            note = midi(name) - 12
            clip = kit.play(brass_voice(note), note, human(106, rng), rng, length * GRID.step_s, 0.25)
            place(parts["horn"], clip, GRID.at(bar, step), rng, 0.01)
    return parts


def layers(kit: Kit, rng: np.random.Generator, hall: np.ndarray, room: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "calm": render_calm(kit, rng, hall),
        "tense": mix_parts(render_tense(kit, rng), TENSE_TARGET, room, 0.3),
        "full": mix_parts(render_full(kit, rng), FULL_TARGET, room, 0.2),
    }
