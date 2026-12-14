"""Moonlit Sea: still and dreamy, for anywhere at night.

F Lydian (the major scale with a raised fourth, B natural), which film music uses for wonder
that lifts rather than settles, at 54 beats a minute in 4/4. The I and II chords both major
(F and G over F) are what make it read as Lydian. Calm is as few notes as still move you,
after C418: rolled vibraphone chords, a piano now and then, a long bowed note. A hunter close adds a
harp pulse, a low clarinet, a soft held flute and a sonar ping, the hunters' machines; a charge adds strings
that swell and ebb every two bars, horns and timpani. A step is an eighth, 0.556 s; a bar is
4.44 s; 16 bars are 71.1 s.
"""

from __future__ import annotations

import numpy as np

import musiclib as lib
from musiclib import SR, midi
from songkit import Chord, Die, Grid, Kit, Leave, Tier, above, blend, brass_voice, chord_at, human, line, mix_parts, ocean, pads, place, roomed, sub

ID = "moonlit-sea"
TITLE = "Moonlit Sea"
PLACE = "Anywhere in the bay, at night"
MOOD = "Still and dreamy, a little lonely, full of wonder."
LEAD = "Vibraphone and piano, then harp pulse and sonar, then swelling strings and horns"
KEY = ("F", "lydian")
TEMPO = "54 BPM"
SEED = 3307

GRID = Grid(step_s=60.0 / 54.0 / 2.0, steps_per_bar=8, beat_steps=2, bars=16, meter="4/4")
SLOT_S = GRID.step_s / 2.0
STING_GRID_S = GRID.step_s

CHORDS = [
    Chord(1, 3, "Fmaj7", ("F2", "C3", "A3", "E4"), ("F", "A", "C")),
    Chord(3, 5, "G/F", ("F2", "D3", "G3", "B3"), ("G", "B", "D")),
    Chord(5, 7, "Fmaj9", ("F2", "C3", "G3", "A3", "E4"), ("A", "C", "E")),
    Chord(7, 9, "Em7", ("E2", "B2", "D3", "G3"), ("E", "G", "B")),
    Chord(9, 11, "Dm9", ("D3", "A3", "C4", "E4"), ("D", "F", "A")),
    Chord(11, 13, "G", ("G2", "D3", "B3", "D4"), ("G", "B", "D")),
    Chord(13, 15, "Am7", ("A2", "E3", "G3", "C4"), ("A", "C", "E")),
    Chord(15, 17, "G/F", ("F2", "D3", "G3", "B3"), ("G", "B", "D")),
]
TONES = {
    1: ("F", "A", "C", "E"),
    3: ("F", "G", "B", "D"),
    5: ("F", "A", "C", "G"),
    7: ("E", "G", "B", "D"),
    9: ("D", "F", "A", "C"),
    11: ("G", "G", "B", "D"),
    13: ("A", "C", "E", "G"),
    15: ("F", "G", "B", "D"),
}

# (bar, step, note, length in eighths). Short rising figures that end on a long high note.
TUNE = [
    (1, 2, "A4", 2), (1, 4, "C5", 2), (1, 6, "E5", 8),
    (3, 2, "B4", 2), (3, 4, "D5", 2), (3, 6, "G5", 8),
    (5, 2, "C5", 2), (5, 4, "E5", 2), (5, 6, "A5", 4), (6, 2, "G5", 2), (6, 4, "E5", 6),
    (7, 0, "B4", 8), (8, 2, "D5", 2), (8, 4, "E5", 4),
    (9, 2, "F5", 2), (9, 4, "E5", 2), (9, 6, "D5", 8),
    (11, 2, "B4", 2), (11, 4, "D5", 2), (11, 6, "G5", 8),
    (13, 2, "E5", 2), (13, 4, "C5", 2), (13, 6, "A4", 8),
    (15, 2, "B4", 2), (15, 4, "D5", 2), (15, 6, "G5", 4), (16, 2, "D5", 2), (16, 4, "B4", 4),
]

CALM_TARGET = {"vibes": -25.0, "piano": -26.5, "shine": -36.0, "pad": -27.0, "sub": -38.0, "ocean": -43.0}
TENSE_TARGET = {"harp": -25.0, "clarinet": -28.0, "pizz": -30.0, "ping": -31.0, "shimmer": -33.0}
FULL_TARGET = {
    "violin": -21.0,
    "strings": -23.0,
    "viola": -27.0,
    "horn": -22.0,
    "timpani": -25.0,
    "toms": -29.0,
    "cymbal": -31.0,
}

TIER = Tier(voice="vibes", sparkle="glock", lowest="C5", step_s=0.14)
DIE = Die(root="F2", line=((1.0, "F4", 44), (2.0, "C4", 38), (3.1, "G#3", 34), (4.4, "F3", 30)), bed="cello_sus")
# The Lydian lift: II to I, G major settling on F with its ninth.
LEAVE = Leave(
    sweep=("F4", "G4", "A4", "B4", "C5", "E5"),
    chords=((0.5, 1.6, ("G2", "D3", "B3", "D4", "G4", "B4")), (2.1, 3.4, ("F2", "C3", "A3", "C4", "G4", "A4", "C5"))),
    brass=((0.5, 1.5, ("G3", "B3")), (2.1, 3.2, ("F3", "C4", "A4", "F5"))),
    top="C7",
    root="F2",
)


def tones(bar: int) -> tuple[str, str, str, str]:
    return TONES[chord_at(CHORDS, bar).first]


def swell(frames: int, rise: float = 0.45) -> np.ndarray:
    """A crescendo then a fade over a held note: the tide coming in and going out."""
    t = np.arange(frames) / max(frames - 1, 1)
    shape = np.where(t < rise, t / rise, 1.0 - (t - rise) / (1.0 - rise))
    return (0.35 + 0.65 * np.sin(0.5 * np.pi * np.clip(shape, 0.0, 1.0)))[:, None]


def render_calm(kit: Kit, rng: np.random.Generator, hall: np.ndarray) -> np.ndarray:
    vibes, piano, shine = GRID.empty(), GRID.empty(), GRID.empty()
    for chord in CHORDS:
        bass, a, b, c = TONES[chord.first]
        start = GRID.at(chord.first)
        # A slow rolled chord at the start of each region, then one note halfway.
        for index, (name, lowest) in enumerate(((a, "A3"), (b, "C4"), (c, "E4"))):
            place(vibes, kit.vibes.note(above(name, lowest), human(54 - index * 4, rng), 3.5, 1.5), start + index * 0.09, rng, 0.01)
        place(vibes, kit.vibes.note(above(c, "G4"), human(44, rng), 3.0, 1.5), GRID.at(chord.first + 1, 4), rng, 0.01)
    # The piano plays the tune in the first half, then only the opening of two phrases.
    keep = [e for e in TUNE if e[0] <= 8 or e[:2] in ((9, 2), (9, 4), (13, 2), (13, 4))]
    line(piano, kit, "piano", GRID, keep, rng, velocity=36, legato=1.0, release_s=1.2)
    # Two long bowed vibraphone notes. A bowed glass here beat against itself, and rebuilt
    # still it was a bare sine (2026-11-07).
    for bar, name in ((3, "D5"), (11, "B4")):
        place(shine, kit.vibes_bowed.note(midi(name), human(60, rng), 7.5, 1.5), GRID.at(bar, 4), rng, 0.0)

    parts = {
        "vibes": roomed(vibes, hall, 0.45, high_pass=110.0),
        "piano": lib.wow_wrapped(roomed(piano, hall, 0.45, high_pass=70.0, low_pass=5000.0), SEED, 2.0),
        "shine": roomed(shine, hall, 0.8, high_pass=300.0, low_pass=3200.0),
        "pad": roomed(pads(GRID, CHORDS, rng, cutoff=650.0, sweep=250.0), hall, 0.3, high_pass=80.0),
        "sub": sub(GRID, CHORDS),
        "ocean": ocean(GRID, 2.0),
    }
    return blend(parts, CALM_TARGET)


def render_tense(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in TENSE_TARGET}
    for bar, step, t in GRID.steps():
        bass, a, b, c = tones(bar)
        # A steady harp pulse on every eighth, low then high: something is coming.
        name, lowest = ((bass, "F2"), (c, "C4"), (a, "A3"), (c, "C4"))[step % 4]
        place(parts["harp"], kit.harp.note(above(name, lowest), human(62 if step % 4 == 0 else 48, rng), 1.0, 0.5), t, rng, 0.006)
        if step in (0, 4):
            place(parts["pizz"], kit.cello_pizz.note(above(bass, "F2"), human(70, rng)), t, rng)
    for chord in CHORDS:
        bass, a, b, c = TONES[chord.first]
        clip = kit.clarinet.note(above(bass, "F3"), human(54, rng), 2 * GRID.bar_s - 0.4, 0.8)
        place(parts["clarinet"], clip, GRID.at(chord.first), rng, 0.02)
        # A soft low flute held over the region, with no vibrato. A tremolo here sounded like one note
        # repeating, and violins rebuilt without vibrato like an electronic beep (the developer,
        # 2026-11-07).
        clip = kit.flute.note(above(c, "E4"), human(34, rng), 2 * GRID.bar_s - 0.4, 0.8)
        place(parts["shimmer"], clip, GRID.at(chord.first), rng, 0.02)
    # A sonar ping every two bars, with its echoes: the hunters' machines listening.
    for bar in range(1, GRID.bars + 1, 2):
        for echo, gain in enumerate((1.0, 0.45, 0.2)):
            clip = kit.vibes.note(midi("B5"), human(70, rng, 2.0), 1.2, 1.0) * gain
            place(parts["ping"], clip, GRID.at(bar, 7) + echo * 0.62, rng, 0.0)
    return parts


def render_full(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in FULL_TARGET}
    region = 2 * GRID.bar_s
    for chord in CHORDS:
        bass, a, b, c = TONES[chord.first]
        start = GRID.at(chord.first)
        # Strings swell in and ebb out over each region, the tide under the tune.
        for name, lowest, voice in ((bass, "F2", "cello_sus"), (a, "A3", "violin_sus"), (c, "C4", "violin_sus")):
            clip = kit.play(voice, above(name, lowest), human(96, rng), rng, region - 0.2, 0.6)
            place(parts["strings"], clip * swell(len(clip)), start, rng, 0.01)
        for name, lowest in ((bass, "F2"), (b, "B2")):
            note = above(name, lowest)
            clip = kit.play(brass_voice(note), note, human(98, rng), rng, region - 0.3, 0.5)
            place(parts["horn"], clip * swell(len(clip), 0.55), start, rng, 0.01)
        place(parts["cymbal"], kit.cymbal_swell.hit(0.8), start - 2.0, rng, 0.0)
    for bar, step, t in GRID.steps():
        bass, a, b, c = tones(bar)
        # Sixteenths in the violas: half the tempo's beat, twice the motion.
        for half in (0.0, 0.5):
            name = (a, c)[int(half * 2)]
            loud = 70 if step % 2 == 0 and half == 0.0 else 50
            place(parts["viola"], kit.viola_spic.note(above(name, "D4"), human(loud, rng)), t + half * GRID.step_s, rng, 0.004)
        if step in (0, 4):
            place(parts["timpani"], kit.timpani.note(above(bass, "F#2"), human(98 if step == 0 else 80, rng)), t, rng)
        if step == 7:
            place(parts["toms"], kit.tom.hit(0.5), t, rng, 0.003)
            place(parts["toms"], kit.tom.hit(0.65), t + GRID.step_s / 2, rng, 0.003)
    line(parts["violin"], kit, "violin_sus", GRID, TUNE, rng, velocity=104, legato=1.0, release_s=0.5)
    return parts


def layers(kit: Kit, rng: np.random.Generator, hall: np.ndarray, room: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "calm": render_calm(kit, rng, hall),
        "tense": mix_parts(render_tense(kit, rng), TENSE_TARGET, hall, 0.35),
        "full": mix_parts(render_full(kit, rng), FULL_TARGET, hall, 0.25),
    }
