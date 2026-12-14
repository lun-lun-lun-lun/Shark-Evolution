"""The Abyss: dread and awe, for the North Drop and the deep water past it.

C Phrygian (natural minor with a flat second, D flat) at 50 beats a minute in 4/4. Calm has
no beat at all: held low strings and pads, long bowed vibraphone notes above, and a line
that falls a step every region, as depth music falls (Ravel, Elgar). It has more bass than
the other songs, as Subnautica's deep water does. A hunter close adds a slow heartbeat, a
clarinet and flute a minor ninth apart, a low tremolo and sonar pings; a charge doubles the heartbeat
into a tom ostinato with timpani and swelling low brass. The menace stays out of the bass's
rhythm: no low alternating semitone, which would be Jaws. A step is a sixteenth, 0.3 s; a
bar is 4.8 s; 16 bars are 76.8 s.
"""

from __future__ import annotations

import numpy as np

import musiclib as lib
from musiclib import midi
from songkit import Chord, Die, Grid, Kit, Leave, Tier, above, blend, brass_voice, chord_at, human, mix_parts, ocean, pads, place, roomed, sub

ID = "the-abyss"
TITLE = "The Abyss"
PLACE = "The North Drop and the Abyss"
MOOD = "Dark, vast and slow. Something big is down here."
LEAD = "Bowed vibraphone and drones, then a heartbeat and sonar, then toms and low brass"
KEY = ("C", "phrygian")
TEMPO = "50 BPM"
SEED = 3409

GRID = Grid(step_s=0.3, steps_per_bar=16, beat_steps=4, bars=16, meter="4/4")
SLOT_S = 0.3
STING_GRID_S = 0.6

CHORDS = [
    Chord(1, 3, "Cm", ("C2", "G2", "D#3", "G3"), ("C", "D#", "G")),
    Chord(3, 5, "Db/C", ("C2", "G#2", "F3", "C#4"), ("C#", "F", "G#")),
    Chord(5, 7, "Cm7", ("C2", "G2", "D#3", "A#3"), ("C", "D#", "G")),
    Chord(7, 9, "Bbm", ("A#1", "F2", "C#3", "F3"), ("A#", "C#", "F")),
    Chord(9, 11, "Ab", ("G#1", "D#2", "C3", "D#3"), ("G#", "C", "D#")),
    Chord(11, 13, "Fm", ("F2", "C3", "G#3", "C4"), ("F", "G#", "C")),
    Chord(13, 15, "Db", ("C#2", "G#2", "F3", "G#3"), ("C#", "F", "G#")),
    Chord(15, 17, "Bbsus2", ("A#1", "F2", "C3", "F3"), ("A#", "C", "F")),
]
# Bass, then three chord tones.
TONES = {
    1: ("C", "C", "D#", "G"),
    3: ("C", "C#", "F", "G#"),
    5: ("C", "C", "D#", "G"),
    7: ("A#", "A#", "C#", "F"),
    9: ("G#", "G#", "C", "D#"),
    11: ("F", "F", "G#", "C"),
    13: ("C#", "C#", "F", "G#"),
    15: ("A#", "A#", "C", "F"),
}
# The falling line: one note a region, held, on bowed vibraphone.
FALL = ["G5", "F5", "D#5", "C#5", "C5", "G#4", "G#4", "A#4"]
# C Phrygian's two semitones, G-A flat and C-D flat, whichever sits on each region's chord,
# spread to a minor ninth: a low clarinet under a low flute. Held a semitone apart up high,
# the two beat 47-62 times a second, which grates (2026-11-07).
_LOW, _HIGH = (midi("G3"), midi("G#4")), (midi("C4"), midi("C#5"))
CLUSTER = {1: _LOW, 3: _HIGH, 5: _LOW, 7: _HIGH, 9: _LOW, 11: _LOW, 13: _HIGH, 15: _HIGH}
SCALE = {0, 1, 3, 5, 7, 8, 10}


def step_up(note: int) -> int:
    """The next note of C Phrygian above this one."""
    note += 1
    while note % 12 not in SCALE:
        note += 1
    return note

CALM_TARGET = {"drone": -27.0, "vibes": -28.0, "shine": -33.0, "piano": -31.0, "pad": -27.0, "sub": -33.0, "ocean": -38.0, "cymbal": -40.0}
TENSE_TARGET = {"heart": -26.0, "low": -27.0, "cluster": -33.0, "bass": -30.0, "ping": -31.0}
FULL_TARGET = {
    "toms": -24.0,
    "timpani": -24.0,
    "drum": -27.0,
    "brass": -21.0,
    "violin": -24.0,
    "cello": -24.0,
    "snare": -30.0,
    "cymbal": -32.0,
}

TIER = Tier(voice="vibes", sparkle=None, lowest="G4", step_s=0.16, lufs=-28.0)
DIE = Die(root="C2", line=((1.0, "C4", 44), (2.0, "G3", 38), (3.1, "D#3", 34), (4.4, "C3", 30)), bed="cello_sus")
# Up out of the dark: A flat, B flat, then C major, the minor tune ending in light.
LEAVE = Leave(
    sweep=("C4", "D#4", "G4", "G#4", "C5", "D#5"),
    chords=(
        (0.5, 1.0, ("G#2", "D#3", "C4", "D#4", "G#4")),
        (1.5, 0.9, ("A#2", "F3", "D4", "F4", "A#4")),
        (2.4, 3.2, ("C3", "G3", "C4", "E4", "G4", "C5", "E5")),
    ),
    brass=((0.5, 0.9, ("G#2", "D#3")), (1.5, 0.8, ("A#2", "F3")), (2.4, 3.0, ("C3", "G3", "E4", "C5"))),
    top="C7",
    root="C3",
)


def tones(bar: int) -> tuple[str, str, str, str]:
    return TONES[chord_at(CHORDS, bar).first]


def swell(frames: int, rise: float = 0.5) -> np.ndarray:
    t = np.arange(frames) / max(frames - 1, 1)
    shape = np.where(t < rise, t / rise, 1.0 - (t - rise) / (1.0 - rise))
    return (0.25 + 0.75 * np.sin(0.5 * np.pi * np.clip(shape, 0.0, 1.0)))[:, None]


def render_calm(kit: Kit, rng: np.random.Generator, hall: np.ndarray) -> np.ndarray:
    drone, vibes, shine, piano = GRID.empty(), GRID.empty(), GRID.empty(), GRID.empty()
    region = 2 * GRID.bar_s
    for index, chord in enumerate(CHORDS):
        bass, a, b, c = TONES[chord.first]
        start = GRID.at(chord.first)
        # Low strings in the tenor range, where a phone can still play them, swelling slowly.
        for name, lowest in ((bass, "C3"), (c, "G3")):
            clip = kit.cello_sus.note(above(name, lowest), human(70, rng), region + 0.6, 2.0)
            place(drone, clip * swell(len(clip)), start - 0.6, rng, 0.02)
        clip = kit.vibes_bowed.note(midi(FALL[index]), human(72, rng), region - 1.0, 2.0)
        place(vibes, clip, start + GRID.bar_s * 0.5, rng, 0.02)
    # A deep bell: two low piano notes, twice a loop.
    for bar in (1, 9):
        bass = tones(bar)[0]
        for offset, lowest in ((0.0, "C2"), (0.05, "G2")):
            note = above(bass, lowest) if offset == 0.0 else above(tones(bar)[3], lowest)
            place(piano, kit.piano.note(note, human(40, rng), 4.0, 2.0, rng), GRID.at(bar) + offset, rng, 0.0)
    # Long bowed vibraphone notes above it all. A bowed glass here beat against itself, and
    # rebuilt still it was a bare sine (2026-11-07).
    for bar, name in ((4, "C5"), (10, "D#5"), (14, "G#4")):
        place(shine, kit.vibes_bowed.note(midi(name), human(60, rng), 8.0, 2.0), GRID.at(bar, 8), rng, 0.0)
    cymbal = GRID.empty()
    for bar in (5, 13):
        place(cymbal, kit.cymbal_bowed.hit(1.0), GRID.at(bar), rng, 0.0)

    parts = {
        "drone": roomed(drone, hall, 0.5, high_pass=60.0),
        "vibes": roomed(vibes, hall, 0.6, high_pass=200.0),
        "shine": roomed(shine, hall, 0.9, high_pass=300.0, low_pass=3000.0),
        "piano": roomed(piano, hall, 0.6, high_pass=40.0, low_pass=3000.0),
        "pad": roomed(pads(GRID, CHORDS, rng, cutoff=450.0, sweep=200.0), hall, 0.4, high_pass=50.0),
        "sub": sub(GRID, CHORDS),
        "ocean": ocean(GRID, 2.0),
        "cymbal": roomed(cymbal, hall, 0.6, high_pass=400.0),
    }
    return blend(parts, CALM_TARGET)


def render_tense(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in TENSE_TARGET}
    region = 2 * GRID.bar_s
    for bar, step, t in GRID.steps():
        bass = tones(bar)[0]
        # A slow heartbeat, two beats to a bar.
        if step in (0, 8):
            place(parts["heart"], kit.frame_drum.hit(0.9), t, rng, 0.003)
            place(parts["heart"], kit.frame_drum_muted.hit(0.55), t + 0.24, rng, 0.003)
        # A plucked low note that comes when you don't expect it.
        if (bar % 2, step) in ((1, 0), (1, 10), (0, 6)):
            place(parts["bass"], kit.bass_pizz.note(above(bass, "F#1"), human(72, rng)), t, rng)
    for chord in CHORDS:
        bass, a, b, c = TONES[chord.first]
        start = GRID.at(chord.first)
        clip = kit.cello_trem.note(above(bass, "C3"), human(58, rng), region - 0.3, 0.8)
        place(parts["low"], clip, start, rng, 0.01)
        # The mode's own semitone, a ninth apart: clarinet below, flute above, no vibrato.
        low, high = CLUSTER[chord.first]
        place(parts["cluster"], kit.clarinet.note(low, human(40, rng), region - 0.3, 1.0), start, rng, 0.02)
        place(parts["cluster"], kit.flute.note(high, human(34, rng), region - 0.3, 1.0), start, rng, 0.02)
    # Sonar pings from above, each with its echoes, once every bar and a half.
    for index in range(int(GRID.loop_s // 7.2)):
        when = 2.4 + index * 7.2
        for echo, gain in enumerate((1.0, 0.5, 0.25, 0.12)):
            clip = kit.vibes.note(midi("C6"), human(72, rng, 2.0), 1.2, 1.0) * gain
            place(parts["ping"], clip, when + echo * 0.75, rng, 0.0)
    return parts


def render_full(kit: Kit, rng: np.random.Generator) -> dict[str, np.ndarray]:
    parts = {name: GRID.empty() for name in FULL_TARGET}
    region = 2 * GRID.bar_s
    accents = (0, 3, 6, 8, 11, 14)
    for bar, step, t in GRID.steps():
        bass, a, b, c = tones(bar)
        # The heartbeat doubled into toms on 3+3+2, twice a bar.
        if step in accents:
            place(parts["toms"], kit.tom.hit(1.0 if step in (0, 8) else 0.7), t, rng, 0.003)
        if step in (0, 8):
            place(parts["timpani"], kit.timpani.note(above(bass, "F#2"), human(108 if step == 0 else 92, rng)), t, rng)
            place(parts["drum"], kit.drum.hit(1.0 if step == 0 else 0.75), t, rng)
        if step in (4, 12):
            place(parts["snare"], kit.snare.hit(0.7), t, rng, 0.003)
        # High violins circling a step, quick and quiet: the menace is up here, not low.
        name = (c, c, a, c)[step % 4]
        note = above(name, "C5")
        if step % 4 == 1:
            note = step_up(note)
        place(parts["violin"], kit.violin_spic.note(note, human(80 if step % 4 == 0 else 58, rng)), t, rng, 0.004)
        if step % 2 == 0:
            place(parts["cello"], kit.cello_spic.note(above(bass, "C3"), human(96 if step in accents else 66, rng)), t, rng, 0.004)
    for chord in CHORDS:
        bass, a, b, c = TONES[chord.first]
        start = GRID.at(chord.first)
        for name, lowest in ((bass, "C3"), (c, "G3"), (b, "C4")):
            note = above(name, lowest)
            clip = kit.play(brass_voice(note), note, human(104, rng), rng, region - 0.2, 0.5)
            place(parts["brass"], clip * swell(len(clip), 0.7), start, rng, 0.01)
        place(parts["cymbal"], kit.cymbal_swell.hit(0.9), start - 2.0, rng, 0.0)
    return parts


def layers(kit: Kit, rng: np.random.Generator, hall: np.ndarray, room: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "calm": render_calm(kit, rng, hall),
        "tense": mix_parts(render_tense(kit, rng), TENSE_TARGET, hall, 0.35, high_pass=45.0),
        "full": mix_parts(render_full(kit, rng), FULL_TARGET, room, 0.25, high_pass=45.0),
    }
