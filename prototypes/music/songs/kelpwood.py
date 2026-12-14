"""Kelpwood: mysterious and swaying, for the kelp forest.

A Dorian (natural minor with a raised sixth, F#) in 3/4 at 72 beats a minute. Calm is a harp
figure rocking up and down each bar, the low undulation under held high notes that the
Hebrides overture uses for a swell, with bowed vibraphone above and a clarinet tune in its
dark low register. A hunter close adds a cello tremolo pedal, a soft held flute, plucked
offbeats and a frame drum; a charge adds held strings singing the tune, horns and timpani in three. A step is a
sixteenth, 0.208 s; a bar is 2.5 s; 24 bars are 60 s.
"""

from __future__ import annotations

import numpy as np

from musiclib import midi
from songkit import Chord, Die, Grid, Kit, Leave, Tier, above, blend, brass_voice, chord_at, human, line, mix_parts, ocean, pads, place, roomed, sub

ID = "kelpwood"
TITLE = "Kelpwood"
PLACE = "Kelpwood, the kelp forest"
MOOD = "Mysterious and swaying, tall shade and green light."
LEAD = "Harp and clarinet, then cello tremolo and plucks, then held strings and horns"
KEY = ("A", "dorian")
TEMPO = "72 BPM, in 3"
SEED = 3203

GRID = Grid(step_s=60.0 / 72.0 / 4.0, steps_per_bar=12, beat_steps=4, bars=24, meter="3/4")
SLOT_S = GRID.step_s

CHORDS = [
    Chord(1, 3, "Am", ("A2", "E3", "C4", "E4"), ("A", "C", "E")),
    Chord(3, 5, "D/A", ("A2", "D3", "F#3", "A3"), ("D", "F#", "A")),
    Chord(5, 7, "Am7", ("A2", "E3", "C4", "G4"), ("A", "C", "E")),
    Chord(7, 9, "G", ("G2", "D3", "B3", "D4"), ("G", "B", "D")),
    Chord(9, 11, "C", ("C3", "G3", "E4"), ("C", "E", "G")),
    Chord(11, 13, "D7", ("D3", "A3", "C4", "F#4"), ("D", "F#", "A")),
    Chord(13, 15, "Em7", ("E3", "B3", "D4", "G4"), ("E", "G", "B")),
    Chord(15, 17, "Am", ("A2", "E3", "C4", "E4"), ("A", "C", "E")),
    Chord(17, 19, "F#m7b5", ("F#2", "C3", "A3", "E4"), ("A", "C", "E")),
    Chord(19, 21, "G", ("G2", "D3", "B3", "D4"), ("G", "B", "D")),
    Chord(21, 23, "Bm7", ("B2", "F#3", "A3", "D4"), ("B", "D", "F#")),
    Chord(23, 25, "D", ("D3", "A3", "F#4"), ("D", "F#", "A")),
]
# Each region's bass, then three chord tones for the harp to climb.
TONES = {
    1: ("A", "A", "C", "E"),
    3: ("A", "D", "F#", "A"),
    5: ("A", "A", "C", "E"),
    7: ("G", "G", "B", "D"),
    9: ("C", "C", "E", "G"),
    11: ("D", "D", "F#", "C"),
    13: ("E", "E", "G", "B"),
    15: ("A", "A", "C", "E"),
    17: ("F#", "A", "C", "E"),
    19: ("G", "G", "B", "D"),
    21: ("B", "B", "D", "F#"),
    23: ("D", "D", "F#", "A"),
}

# (bar, step, note, length in sixteenths): a long, a short and a long, swaying in three.
TUNE = [
    (3, 0, "A4", 6), (3, 6, "B4", 2), (3, 8, "A4", 4), (4, 0, "F#4", 8), (4, 8, "D4", 4),
    (5, 0, "E4", 6), (5, 6, "F#4", 2), (5, 8, "G4", 4), (6, 0, "A4", 8), (6, 8, "C5", 4),
    (7, 0, "B4", 6), (7, 6, "A4", 2), (7, 8, "G4", 4), (8, 0, "D5", 12),
    (9, 0, "E5", 6), (9, 6, "D5", 2), (9, 8, "C5", 4), (10, 0, "G4", 8), (10, 8, "E4", 4),
    (11, 0, "F#4", 6), (11, 6, "G4", 2), (11, 8, "A4", 4), (12, 0, "D5", 8), (12, 8, "C5", 4),
    (13, 0, "B4", 6), (13, 6, "A4", 2), (13, 8, "G4", 4), (14, 0, "E4", 12),
    (15, 0, "C5", 6), (15, 6, "B4", 2), (15, 8, "A4", 4), (16, 0, "A4", 12),
    (17, 0, "C5", 6), (17, 6, "B4", 2), (17, 8, "A4", 4), (18, 0, "E5", 12),
    (19, 0, "D5", 6), (19, 6, "C5", 2), (19, 8, "B4", 4), (20, 0, "G4", 8), (20, 8, "A4", 4),
    (21, 0, "B4", 6), (21, 6, "A4", 2), (21, 8, "F#4", 4), (22, 0, "D4", 8), (22, 8, "F#4", 4),
    (23, 0, "A4", 6), (23, 6, "G4", 2), (23, 8, "F#4", 4), (24, 0, "E4", 12),
]

CALM_TARGET = {"harp": -24.5, "vibes": -31.0, "clarinet": -26.0, "pad": -28.0, "sub": -39.0, "ocean": -40.0}
TENSE_TARGET = {"cello": -26.0, "pizz": -28.0, "bass": -31.0, "shimmer": -32.0, "drum": -30.0, "clarinet": -29.0}
FULL_TARGET = {
    "violin": -21.0,
    "cello": -23.0,
    "viola": -26.0,
    "bass": -27.0,
    "horn": -22.0,
    "timpani": -24.0,
    "toms": -27.0,
    "snare": -30.0,
    "cymbal": -33.0,
}

TIER = Tier(voice="harp", sparkle="glock", lowest="A4", step_s=0.14)
DIE = Die(root="A2", line=((1.0, "A4", 50), (2.0, "E4", 44), (3.1, "C4", 40), (4.4, "A3", 36)), voice="clarinet", bed="cello_sus")
# The Dorian's own bright fourth, D major, then A major at last: a minor tune ending in light.
LEAVE = Leave(
    sweep=("A4", "B4", "C#5", "E5", "F#5", "A5"),
    chords=((0.5, 1.6, ("D3", "A3", "D4", "F#4", "A4")), (2.1, 3.4, ("A2", "E3", "A3", "C#4", "E4", "A4", "C#5"))),
    brass=((0.5, 1.5, ("D3", "A3")), (2.1, 3.2, ("A2", "E3", "C#4", "A4"))),
    top="A6",
    root="A2",
)


def tones(bar: int) -> tuple[str, str, str, str]:
    return TONES[chord_at(CHORDS, bar).first]


def render_calm(kit: Kit, rng: np.random.Generator, hall: np.ndarray) -> np.ndarray:
    harp, vibes, clarinet = GRID.empty(), GRID.empty(), GRID.empty()
    for bar, step, t in GRID.steps():
        bass, a, b, c = tones(bar)
        # Up and back down each bar: the bass, then three chord tones, then two on the way down.
        if step % 2 == 0:
            index = step // 2
            name, lowest = ((bass, "E2"), (a, "A3"), (b, "C4"), (c, "E4"), (b, "C4"), (a, "A3"))[index]
            velocity = (66, 48, 52, 58, 48, 44)[index]
            place(harp, kit.harp.note(above(name, lowest), human(velocity, rng), 2.6, 0.8), t, rng, 0.008)
    # Bowed vibraphone holds a high chord tone over every other region.
    for index, chord in enumerate(CHORDS):
        if index % 2 == 1:
            _, _, b, c = TONES[chord.first]
            clip = kit.vibes_bowed.note(above(c, "D5"), human(70, rng), 2 * GRID.bar_s - 0.6, 1.4)
            place(vibes, clip, GRID.at(chord.first), rng, 0.02)
    line(clarinet, kit, "clarinet", GRID, [e for e in TUNE if 5 <= e[0] <= 12 or 17 <= e[0] <= 20], rng, velocity=60, legato=0.95, release_s=0.4)

    parts = {
        "harp": roomed(harp, hall, 0.4, high_pass=70.0),
        "vibes": roomed(vibes, hall, 0.5, high_pass=200.0),
        "clarinet": roomed(clarinet, hall, 0.4, high_pass=120.0),
        "pad": roomed(pads(GRID, CHORDS, rng, cutoff=600.0, sweep=250.0), hall, 0.3, high_pass=80.0),
        "sub": sub(GRID, CHORDS),
        "ocean": ocean(GRID, 6.0),
    }
    return blend(parts, CALM_TARGET)


def render_tense(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in TENSE_TARGET}
    for chord in CHORDS:
        bass, a, b, c = TONES[chord.first]
        # A low tremolo on each region's bass, the unease under everything.
        clip = kit.cello_trem.note(above(bass, "E2"), human(62, rng), 2 * GRID.bar_s - 0.3, 0.6)
        place(parts["cello"], clip, GRID.at(chord.first), rng, 0.01)
        # A soft low flute held over the region, with no vibrato. A tremolo here sounded like one note
        # repeating, and violins rebuilt without vibrato like an electronic beep (the developer,
        # 2026-11-07).
        clip = kit.flute.note(above(c, "E4"), human(36, rng), 2 * GRID.bar_s - 0.3, 0.8)
        place(parts["shimmer"], clip, GRID.at(chord.first), rng, 0.02)
    for bar, step, t in GRID.steps():
        bass, a, b, c = tones(bar)
        # The waltz's two light beats, plucked, and the bass on one.
        if step in (4, 8):
            for name, lowest in ((a, "A3"), (b, "C4")):
                place(parts["pizz"], kit.viola_pizz.note(above(name, lowest), human(56 if step == 4 else 50, rng)), t, rng)
        if step == 0:
            place(parts["bass"], kit.bass_pizz.note(above(bass, "F#1"), human(76, rng)), t, rng)
            place(parts["drum"], kit.frame_drum.hit(0.8), t, rng, 0.003)
        if step == 10:
            place(parts["drum"], kit.frame_drum_muted.hit(0.4), t, rng, 0.003)
    # The clarinet echoes the tune's first notes of each phrase, short.
    for bar, step, name, length in TUNE:
        if step == 0 and bar % 2 == 1:
            place(parts["clarinet"], kit.clarinet_stac.note(midi(name), human(70, rng)), GRID.at(bar, step), rng)
    return parts


def render_full(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in FULL_TARGET}
    for bar, step, t in GRID.steps():
        bass, a, b, c = tones(bar)
        if step % 2 == 0:
            strong = step in (0, 4, 8)
            place(parts["cello"], kit.cello_spic.note(above(bass, "F#2"), human(100 if step == 0 else 74 if strong else 60, rng)), t, rng, 0.004)
            name = (a, b, c, b, a, b)[step // 2]
            place(parts["viola"], kit.viola_spic.note(above(name, "D4"), human(84 if strong else 58, rng)), t, rng, 0.004)
        if step == 0:
            place(parts["bass"], kit.bass_spic.note(above(bass, "F#1"), human(104, rng)), t, rng)
            place(parts["timpani"], kit.timpani.note(above(bass, "F#2"), human(104, rng)), t, rng)
        if step == 8 and bar % 2 == 0:
            place(parts["timpani"], kit.timpani.note(above(bass, "F#2"), human(84, rng)), t, rng)
        if step in (4, 8):
            place(parts["snare"], kit.snare_soft.hit(0.6), t, rng, 0.003)
        if step in (0, 6):
            place(parts["toms"], kit.tom.hit(0.85 if step == 0 else 0.55), t, rng, 0.003)
        if bar in (8, 16, 24) and step >= 4 and step % 2 == 0:
            place(parts["toms"], kit.tom.hit(0.5 + step * 0.04), t, rng, 0.003)
    for bar in (1, 9, 17):
        place(parts["cymbal"], kit.cymbal.hit(1.0), GRID.at(bar), rng, 0.0)
    # The violins sing the clarinet's tune an octave up, held.
    line(parts["violin"], kit, "violin_sus", GRID, TUNE, rng, velocity=100, shift=12, legato=1.0, release_s=0.3)
    # Horns hold each region's chord in the middle, warm under the violins.
    for chord in CHORDS:
        bass, a, b, c = TONES[chord.first]
        for name, lowest in ((a, "G2"), (b, "B2")):
            note = above(name, lowest)
            clip = kit.play(brass_voice(note), note, human(96, rng), rng, 2 * GRID.bar_s - 0.2, 0.4)
            place(parts["horn"], clip, GRID.at(chord.first), rng, 0.01)
    return parts


def layers(kit: Kit, rng: np.random.Generator, hall: np.ndarray, room: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "calm": render_calm(kit, rng, hall),
        "tense": mix_parts(render_tense(kit, rng), TENSE_TARGET, room, 0.3),
        "full": mix_parts(render_full(kit, rng), FULL_TARGET, room, 0.22),
    }
