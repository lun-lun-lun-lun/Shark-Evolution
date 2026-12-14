"""What every reacting song shares: its grid and chords, the instruments, the mix, the three
stings and the files the demo reads. A song module in songs/ holds only its notes and levels.

Spec: wiki/systems/music.md

Every song is three layers of one length on one grid (calm, tense, full) that a game fades
in and out together, and one sheet of stings: a short chime for each chord region (tier up),
a fall (death) and a cadence (leaving the sea). render_songs.py renders them.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from types import ModuleType

import numpy as np
import soundfile as sf

import musiclib as lib
from musiclib import SR, midi

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out" / "songs"
VSCO = lib.SAMPLES.parent / "VSCO-2-CE"
VCSL = lib.SAMPLES

# Audio wrapped past each end of an MP3, so a decoder's padding can't reach the loop points.
PAD_S = 1.0
# The layer levels a game uses in each state, unless a song sets its own.
STATES = {
    "swim": {"calm": 1.0, "tense": 0.0, "full": 0.0},
    "close": {"calm": 0.8, "tense": 1.0, "full": 0.0},
    "charge": {"calm": 0.55, "tense": 1.0, "full": 1.0},
}
LAYER_LUFS = {"calm": -21.0, "tense": -20.0, "full": -14.0}
CEILING_DB = -1.5
# The loudest a song's charge state plays. Open Water's peaks hold it at -15.2.
CHARGE_LUFS = -15.0
# The furthest a sample may be bent from the note it was recorded at, in semitones.
MAX_SHIFT = 5.0

SCALES = {
    "major": (0, 2, 4, 5, 7, 9, 11),
    "lydian": (0, 2, 4, 6, 7, 9, 11),
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "aeolian": (0, 2, 3, 5, 7, 8, 10),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
}
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def pitch_class(name: str) -> int:
    """A note name with or without its octave, as 0-11."""
    return midi(name if name[-1].isdigit() else f"{name}4") % 12


def key_name(tonic: str, mode: str) -> str:
    """How a key reads to a person: "G Mixolydian", "E minor", "D major"."""
    return f"{tonic} {'minor' if mode == 'aeolian' else mode if mode == 'major' else mode.capitalize()}"


def scale(tonic: str, mode: str) -> set[int]:
    return {(pitch_class(tonic) + step) % 12 for step in SCALES[mode]}


@dataclass(frozen=True)
class Grid:
    """A song's time. Notes sit on steps; a beat is `beat_steps` steps, a bar `steps_per_bar`."""

    step_s: float
    steps_per_bar: int
    beat_steps: int
    bars: int
    meter: str

    @property
    def bar_s(self) -> float:
        return self.step_s * self.steps_per_bar

    @property
    def beat_s(self) -> float:
        return self.step_s * self.beat_steps

    @property
    def loop_s(self) -> float:
        return self.bar_s * self.bars

    @property
    def frames(self) -> int:
        return int(round(self.loop_s * SR))

    def at(self, bar: float, step: float = 0.0) -> float:
        """Seconds from the loop's start to a bar (from 1) and a step in it (from 0)."""
        return (bar - 1) * self.bar_s + step * self.step_s

    def empty(self) -> np.ndarray:
        return np.zeros((self.frames, 2))

    def steps(self):
        """Every step of the loop: (bar, step, seconds)."""
        for bar in range(1, self.bars + 1):
            for step in range(self.steps_per_bar):
                yield bar, step, self.at(bar, step)


@dataclass(frozen=True)
class Chord:
    """A chord region, from bar `first` up to bar `after`. `voicing` is what the pads hold;
    `chime` is the pitch classes a tier chime may arpeggiate there, which every note under
    the region fits."""

    first: int
    after: int
    name: str
    voicing: tuple[str, ...]
    chime: tuple[str, ...]


def chord_at(chords: list[Chord], bar: int) -> Chord:
    for chord in chords:
        if chord.first <= bar < chord.after:
            return chord
    raise ValueError(f"no chord at bar {bar}")


def above(name: str, lowest: str) -> int:
    """A pitch name (no octave) placed at or just above a floor note."""
    note = midi(f"{name}0")
    floor = midi(lowest)
    while note < floor:
        note += 12
    return note


def human(velocity: float, rng: np.random.Generator, spread: float = 4.0) -> int:
    return int(np.clip(velocity + rng.normal(0.0, spread), 1, 127))


def place(buffer: np.ndarray, clip: np.ndarray, seconds: float, rng: np.random.Generator, spread: float = 0.005) -> None:
    lib.add_wrapped(buffer, clip, seconds + float(rng.normal(0.0, spread)))


def line(
    buffer: np.ndarray,
    kit: "Kit",
    voice: str,
    grid: Grid,
    events,
    rng: np.random.Generator,
    velocity: int = 80,
    shift: int = 0,
    release_s: float = 0.4,
    spread: float = 0.01,
    legato: float = 1.0,
) -> None:
    """Play a melody: events are (bar, step, note, length in steps[, velocity]). Each note
    holds for its length times `legato`."""
    for event in events:
        bar, step, name, length = event[:4]
        loud = event[4] if len(event) > 4 else velocity
        hold = max(length * grid.step_s * legato, 0.05)
        clip = kit.play(voice, midi(name) + shift, human(loud, rng), rng, hold, release_s)
        place(buffer, clip, grid.at(bar, step), rng, spread)


def blend(parts: dict[str, np.ndarray], targets: dict[str, float]) -> np.ndarray:
    """Each part to its target loudness, summed. Parts bring their own rooms."""
    return sum(lib.set_lufs(audio, targets[name]) for name, audio in parts.items())


def roomed(audio: np.ndarray, ir: np.ndarray, wet: float, width: float = 0.6, high_pass: float = 60.0, low_pass: float | None = None) -> np.ndarray:
    """Filter a part round the loop, then add its share of a room."""
    def shape(x: np.ndarray) -> np.ndarray:
        x = lib.sos_filter(x, "high", high_pass)
        return lib.sos_filter(x, "low", low_pass) if low_pass else x

    dry = lib.on_loop(shape, audio)
    return dry + wet * lib.narrow(lib.reverb_wrapped(dry, ir), width)


def fade_ends(clip: np.ndarray, fade_in_s: float, fade_out_s: float) -> np.ndarray:
    out = clip.copy()
    rise = min(int(fade_in_s * SR), len(out))
    fall = min(int(fade_out_s * SR), len(out))
    if rise:
        out[:rise] *= lib.raised_cosine(rise)[:, None]
    if fall:
        out[len(out) - fall :] *= (1.0 - lib.raised_cosine(fall))[:, None]
    return out


def _pattern(text: str) -> re.Pattern[str]:
    return re.compile(text, re.IGNORECASE)


class Kit:
    """Every instrument the songs use, each loaded the first time a song plays it.

    Ranges below are as heard (C4 = 60), after each library's octave naming. Horn samples stop
    at C4 and start again at D5. The harp names its notes right; the rest name them an octave
    low (lib.VCSL_OCTAVE). Struck and plucked instruments are tuned from a reading of each
    sample (Multisample `tune`)."""

    # Strings
    @cached_property
    def bass_pizz(self) -> lib.Multisample:  # F#1 and up
        return lib.Multisample(VSCO / "Strings" / "Solo Contrabass" / "Pizz", width=0.2)

    @cached_property
    def bass_spic(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Solo Contrabass" / "Spic", width=0.2)

    @cached_property
    def cello_pizz(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Cello Section" / "pizzT", width=0.4)

    @cached_property
    def cello_spic(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Cello Section" / "spic", width=0.4)

    @cached_property
    def cello_trem(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Cello Section" / "trem", width=0.4)

    @cached_property
    def cello_sus(self) -> lib.Multisample:  # C2-F5
        return lib.Multisample(VSCO / "Strings" / "Cello Section" / "susvib", width=0.4)

    @cached_property
    def viola_pizz(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Viola Section" / "pizz", width=0.5)

    @cached_property
    def viola_spic(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Viola Section" / "spic", width=0.5)

    @cached_property
    def violin_pizz(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Violin Section" / "Pizz", width=0.6)

    @cached_property
    def violin_spic(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Violin Section" / "Spic", width=0.6)

    @cached_property
    def violin_trem(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Strings" / "Violin Section" / "Trem", width=0.6)

    @cached_property
    def violin_sus(self) -> lib.Multisample:  # G3-D6, with vibrato: for tunes
        return lib.Multisample(VSCO / "Strings" / "Violin Section" / "susVib", width=0.6)

    @cached_property
    def harp(self) -> lib.Multisample:  # G1-F7
        return lib.Multisample(VSCO / "Strings" / "Harp", octave=0, width=0.6, tune=True, pattern=_pattern(r"KSHarp_(?P<note>[A-G]#?\d)_(?:mp|mf|f)\.wav"))

    # Brass
    @cached_property
    def horn_stac(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Brass" / "F Horn" / "stac", width=0.5)

    @cached_property
    def horn_sus(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Brass" / "F Horn" / "sus", width=0.5)

    @cached_property
    def trombone_stac(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Brass" / "Tenor Trombone" / "stac", width=0.5)

    @cached_property
    def trombone_sus(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Brass" / "Tenor Trombone" / "sus", width=0.5)

    @cached_property
    def tuba_stac(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Brass" / "Tuba" / "stac", width=0.2)

    # Woodwinds
    @cached_property
    def flute(self) -> lib.Multisample:  # C4-C7, recorded without vibrato: for held notes
        return lib.Multisample(VSCO / "Woodwinds" / "Flute" / "susNV", width=0.4)

    @cached_property
    def flute_stac(self) -> lib.Multisample:  # A4 and up
        return lib.Multisample(VSCO / "Woodwinds" / "Flute" / "stac", width=0.4, tune=True)  # takes sit -26 to +13 cents

    @cached_property
    def clarinet(self) -> lib.Multisample:  # D3-F#6
        return lib.Multisample(VSCO / "Woodwinds" / "Clarinet" / "susLong", width=0.4)

    @cached_property
    def clarinet_stac(self) -> lib.Multisample:
        return lib.Multisample(VSCO / "Woodwinds" / "Clarinet" / "stac", width=0.4, tune=True)  # takes sit -24 to +29 cents

    @cached_property
    def bassoon_stac(self) -> lib.Multisample:  # A#1-C5
        return lib.Multisample(VSCO / "Woodwinds" / "Bassoon" / "stac", width=0.3)

    # Mallets and plucked metal
    @cached_property
    def glock(self) -> lib.Multisample:  # G5-C8
        return lib.Multisample(VSCO / "Percussion" / "Glock", width=0.5, tune=True, pattern=_pattern(r"glock_medium_(?P<note>[A-G]#?\d)\.wav"))

    @cached_property
    def marimba(self) -> lib.Multisample:  # F2-C7
        return lib.Multisample(VSCO / "Percussion" / "Marimba", width=0.5, tune=True, pattern=_pattern(r"Marimba_hit_Outrigger_(?P<note>[A-G]#?\d)_loud_01\.wav"))

    @cached_property
    def xylo(self) -> lib.Multisample:  # G4-C8
        return lib.Multisample(VSCO / "Percussion" / "Xylo", width=0.5, tune=True, pattern=_pattern(r"Xylo_Medium_(?P<note>[A-G]#?\d)_ff_01_far\.wav"))

    @cached_property
    def vibes(self) -> lib.Multisample:  # F3-E6
        return lib.Multisample(VCSL / "Idiophones" / "Struck Idiophones" / "Vibraphone" / "Soft Mallets", width=0.6, tune=True)

    @cached_property
    def vibes_bowed(self) -> lib.Multisample:  # A3-E6
        return lib.Multisample(
            VCSL / "Idiophones" / "Struck Idiophones" / "Vibraphone" / "Bowed",
            width=0.6,
            tune=True,
            pattern=_pattern(r"Vibes_bowed_(?P<note>[A-G]#?\d)_rr(?P<rr>\d)_Main\.wav"),
        )

    @cached_property
    def kalimba(self) -> lib.Multisample:  # B3-A5
        # Tine 15 is named B4 like the others' octave, but sounds B4 where they'd sound B5, so
        # its tuning read an overtone and it played wrong notes (measured 2026-11-07). Left out.
        return lib.Multisample(
            VCSL / "Idiophones" / "Plucked Idiophones" / "Kalimba, Kenya",
            width=0.5,
            tune=True,
            pattern=_pattern(r"Mbira6_Normal_MainSpirit_(?P<note>[A-G]#?\d)_k(?P<rr>\d+(?<!15))_vl(?P<layer>\d)_rr\d\.wav"),
        )

    # Drums and metal
    @cached_property
    def timpani(self) -> lib.Timpani:
        return lib.Timpani(VSCO / "Percussion" / "Timpani")

    def _struck(self, folder: Path, glob: str, width: float) -> lib.Struck:
        return lib.Struck(sorted(folder.glob(glob)), width=width)

    @cached_property
    def snare(self) -> lib.Struck:
        return self._struck(VCSL / "Membranophones" / "Struck Membranophones" / "Snare Drum, Modern 1", "Snare2_HitSN_v[679]_*.wav", 0.3)

    @cached_property
    def snare_soft(self) -> lib.Struck:
        return self._struck(VCSL / "Membranophones" / "Struck Membranophones" / "Snare Drum, Modern 1", "Snare2_taps_*.wav", 0.3)

    @cached_property
    def drum(self) -> lib.Struck:
        return self._struck(VCSL / "Membranophones" / "Struck Membranophones" / "Bass Drum 2", "bassdrum_hit_mf*.wav", 0.2)

    @cached_property
    def drum_big(self) -> lib.Struck:
        return self._struck(VCSL / "Membranophones" / "Struck Membranophones" / "Bass Drum 2", "bassdrum_hit_ff.wav", 0.2)

    @cached_property
    def frame_drum(self) -> lib.Struck:
        return self._struck(VCSL / "Membranophones" / "Struck Membranophones" / "Frame Drum", "HDrumL_Hit_v*_Sum.wav", 0.3)

    @cached_property
    def frame_drum_muted(self) -> lib.Struck:
        return self._struck(VCSL / "Membranophones" / "Struck Membranophones" / "Frame Drum", "HDrumS_HitMuted_v*_Sum.wav", 0.3)

    @cached_property
    def tom(self) -> lib.Struck:
        return self._struck(VCSL / "Membranophones" / "Struck Membranophones" / "Tom 1" / "Mallet", "TomH_HitM_v*_Mid.wav", 0.3)

    @cached_property
    def cymbal(self) -> lib.Struck:
        return self._struck(VCSL / "Idiophones" / "Struck Idiophones" / "Suspended Cymbal 1", "susCymb1_hit_mp1.wav", 0.7)

    @cached_property
    def cymbal_big(self) -> lib.Struck:
        return self._struck(VCSL / "Idiophones" / "Struck Idiophones" / "Suspended Cymbal 1", "susCymb1_hit_f1.wav", 0.7)

    @cached_property
    def cymbal_swell(self) -> lib.Struck:  # a 2 s crescendo, for a pickup into a downbeat
        return self._struck(VCSL / "Idiophones" / "Struck Idiophones" / "Suspended Cymbal 1", "susCymb1_cresc_2s.wav", 0.7)

    @cached_property
    def cymbal_bowed(self) -> lib.Struck:
        return self._struck(VCSL / "Idiophones" / "Struck Idiophones" / "Suspended Cymbal 1", "susCymb1_bow_*.wav", 0.7)

    @cached_property
    def gong(self) -> lib.Struck:
        return self._struck(VCSL / "Idiophones" / "Struck Idiophones" / "Gong 1", "gong_f.wav", 0.6)

    @cached_property
    def chimes(self) -> lib.Struck:  # wind chimes brushed upwards
        return self._struck(VCSL / "Idiophones" / "Struck Idiophones" / "Mark Trees" / "Legacy", "windchimes_slowAsc1.wav", 0.8)

    @cached_property
    def piano(self) -> lib.Piano:
        return lib.Piano()

    def play(self, voice: str, note: int, velocity: int, rng: np.random.Generator, hold_s: float | None = None, release_s: float = 0.25) -> np.ndarray:
        """One note on any pitched instrument, by name."""
        instrument = getattr(self, voice)
        if isinstance(instrument, lib.Piano):
            return instrument.note(note, velocity, hold_s if hold_s is not None else 1.5, max(release_s, 0.6), rng)
        return instrument.note(note, velocity, hold_s, release_s)

    def check(self) -> None:
        """Stop if any sample was bent further than MAX_SHIFT from the note it was recorded at."""
        print("how far each instrument's samples are bent from the notes they were recorded at:")
        bent = []
        for name, value in vars(self).items():
            if isinstance(value, (lib.Multisample, lib.Timpani)):
                print(f"  {name:14s} up to {value.max_shift:4.1f} semitones")
                if value.max_shift > MAX_SHIFT:
                    zones = sorted({key[0] for key in getattr(value, "index", {})})
                    bent.append(f"{name} bent {value.max_shift:.1f} semitones (recorded MIDI notes {zones})")
        if bent:
            raise ValueError("move these parts into range: " + "; ".join(bent))


def brass_voice(note: int) -> str:
    """Held brass for a note, bent no more than 4 semitones: the horns' samples skip from C4 to
    D5 and the trombones' stop at F4, so trombones take E4 to A4 and horns the rest."""
    return "trombone_sus" if midi("E4") <= note <= midi("A4") else "horn_sus"


# Shared textures


def pads(grid: Grid, chords: list[Chord], rng: np.random.Generator, cutoff: float = 700.0, sweep: float = 300.0) -> np.ndarray:
    """Soft synthesized chords held across each region, crossfading into the next."""
    pad = grid.empty()
    for chord in chords:
        begin, end = grid.at(chord.first), grid.at(chord.after)
        for name in chord.voicing:
            note = midi(name)
            low = note < 48
            attack = 2.2 if low else 3.6
            release = 2.0 if low else 4.6
            start = begin - attack * 0.45
            hold = max(end - start - attack, 0.0)
            frames = int((attack + hold + release + 0.1) * SR)
            weight = 0.55 if low else 1.0
            lib.add_wrapped(pad, lib.pad_voice(note, frames, attack, hold, release, rng, start, cutoff, sweep) * weight, start)
    return pad


def sub(grid: Grid, chords: list[Chord]) -> np.ndarray:
    """A sine an octave under each region's lowest note, for headphones and big speakers."""
    out = grid.empty()
    for chord in chords:
        begin, end = grid.at(chord.first), grid.at(chord.after)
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
        lib.add_wrapped(out, np.stack([wave * env, wave * env], axis=1), start)
    return out


def ocean(grid: Grid, swells: float = 6.0) -> np.ndarray:
    """The ocean drum's wash, rising and falling a whole number of times a loop."""
    out = grid.empty()
    spacing = grid.loop_s / 3.0
    for index, filename in enumerate(("OceanDrum_Sus_1_Mid.wav", "OceanDrum_Sus_2_Mid.wav", "OceanDrum_Sus_3_Mid.wav")):
        audio = lib.read_sample(lib.OCEAN_DIR / filename)
        lib.add_wrapped(out, fade_ends(audio, 3.0, 3.0), index * spacing)
    swell = 0.55 + 0.45 * np.sin(np.pi * swells * np.arange(grid.frames) / grid.frames) ** 2
    out *= swell[:, None]
    out = lib.on_loop(lambda x: lib.sos_filter(lib.sos_filter(x, "high", 120.0), "low", 900.0, 4), out)
    return lib.narrow(out, 0.7)


def mix_parts(parts: dict[str, np.ndarray], targets: dict[str, float], ir: np.ndarray, wet: float, high_pass: float = 55.0) -> np.ndarray:
    """Each part to its target loudness, then one shared room. Below `high_pass` a phone plays
    nothing, and in headphones it only eats the headroom."""
    mix = None
    for name, audio in parts.items():
        audio = lib.on_loop(lambda x: lib.sos_filter(x, "high", high_pass), audio)
        part = lib.set_lufs(audio, targets[name])
        mix = part if mix is None else mix + part
    assert mix is not None
    return mix + wet * lib.narrow(lib.reverb_wrapped(mix, ir), 0.7)


# The stings


@dataclass(frozen=True)
class Tier:
    """Growing a tier: a few chord tones rising quickly, quieter than the music, in its room.
    One cell per chord region, so the chime always fits what's playing under it."""

    voice: str = "harp"
    sparkle: str | None = "glock"
    lowest: str = "A4"
    count: int = 4
    step_s: float = 0.125
    velocity: int = 72
    lufs: float = -27.0
    cell_s: float = 4.0
    # The demo waits for the next chord if fewer than this many seconds are left in this one.
    fit_s: float = 1.5


@dataclass(frozen=True)
class Die:
    """Dying: a gong and a low held note, then a falling line. The layers are cut by then."""

    root: str
    line: tuple[tuple[float, str, int], ...]
    voice: str = "piano"
    bed: str = "trombone_sus"
    lufs: float = -19.0
    length_s: float = 9.0


@dataclass(frozen=True)
class Leave:
    """Leaving the sea: a harp sweep into a cadence, drier and brighter than the music, with
    open brass. Each chord is (start s, hold s, notes); strings take them, brass the `brass` notes."""

    sweep: tuple[str, ...]
    chords: tuple[tuple[float, float, tuple[str, ...]], ...]
    brass: tuple[tuple[float, float, tuple[str, ...]], ...]
    top: str
    root: str
    lufs: float = -21.0
    length_s: float = 8.0


def chime_notes(chord: Chord, tier: Tier) -> list[int]:
    classes = {pitch_class(name) for name in chord.chime}
    notes = []
    note = midi(tier.lowest)
    while len(notes) < tier.count:
        if note % 12 in classes:
            notes.append(note)
        note += 1
    return notes


def render_tier(song: ModuleType, kit: Kit, rng: np.random.Generator, room: np.ndarray) -> tuple[np.ndarray, list[float], list[list[int]]]:
    tier: Tier = song.TIER
    cell = int(tier.cell_s * SR)
    cells, starts, played = [], [], []
    lead = 0.03
    for index, chord in enumerate(song.CHORDS):
        one = np.zeros((cell, 2))
        notes = chime_notes(chord, tier)
        for step, note in enumerate(notes):
            velocity = human(tier.velocity + step * 4, rng, 3.0)
            last = step == len(notes) - 1
            clip = kit.play(tier.voice, note, velocity, rng, 2.4 if last else 1.2, 1.0)
            lib.add_at(one, clip, lead + step * tier.step_s)
        if tier.sparkle:
            top = notes[-1]
            while top < midi("G5"):
                top += 12
            lib.add_at(one, kit.play(tier.sparkle, top, human(60, rng, 3.0), rng, 2.0, 1.0) * 0.6, lead + (len(notes) - 1) * tier.step_s)
        one = lib.sos_filter(one, "high", 150.0)
        one = one + 0.35 * lib.narrow(lib.reverb(one, room), 0.6)
        one = fade_ends(one, 0.0, 1.4)
        cells.append(lib.set_lufs(one, tier.lufs))
        starts.append(index * tier.cell_s)
        played.append(notes)
    return np.concatenate(cells, axis=0), starts, played


def render_die(song: ModuleType, kit: Kit, rng: np.random.Generator, hall: np.ndarray) -> np.ndarray:
    die: Die = song.DIE
    out = np.zeros((int(die.length_s * SR), 2))
    lib.add_at(out, kit.gong.hit(0.9), 0.05)
    lib.add_at(out, kit.drum_big.hit(0.8), 0.05)
    lib.add_at(out, kit.play(die.bed, midi(die.root), 60, rng, 2.6, 1.6), 0.05)
    for when, name, velocity in die.line:
        lib.add_at(out, kit.play(die.voice, midi(name), velocity, rng, 3.0, 1.2), when)
    out = lib.sos_filter(out, "high", 40.0)
    out = out + 0.4 * lib.narrow(lib.reverb(out, hall), 0.6)
    out = fade_ends(out, 0.0, 1.5)
    return lib.set_lufs(out, die.lufs)


def render_leave(song: ModuleType, kit: Kit, rng: np.random.Generator, room: np.ndarray) -> np.ndarray:
    leave: Leave = song.LEAVE
    out = np.zeros((int(leave.length_s * SR), 2))
    lib.add_at(out, kit.chimes.hit(0.35), 0.0)
    for index, name in enumerate(leave.sweep):
        lib.add_at(out, kit.harp.note(midi(name), human(54 + index * 4, rng, 2.0), 1.6, 0.8), 0.05 + index * 0.06)
    for start, hold, notes in leave.chords:
        for name in notes:
            note = midi(name)
            voice = "cello_sus" if note < midi("G3") else "violin_sus"
            lib.add_at(out, kit.play(voice, note, human(84, rng, 3.0), rng, hold, 1.4), start + float(rng.normal(0.0, 0.01)))
        # The harp rolls each chord too, so the strings' slow attacks have an edge.
        for index, name in enumerate(sorted(notes, key=midi)):
            lib.add_at(out, kit.harp.note(midi(name), human(70, rng, 3.0), 1.6, 0.8), start - 0.02 + index * 0.025)
    for start, hold, notes in leave.brass:
        for name in notes:
            note = midi(name)
            lib.add_at(out, kit.play(brass_voice(note), note, human(92, rng, 3.0), rng, hold, 1.2), start + float(rng.normal(0.0, 0.01)))
    final = leave.chords[-1][0]
    lib.add_at(out, kit.play("glock", midi(leave.top), 70, rng, 2.0, 1.0) * 0.7, final)
    lib.add_at(out, kit.timpani.note(midi(leave.root), 70), final)
    lib.add_at(out, kit.cymbal.hit(0.6), final)
    # The surface is drier and higher than the sea: less room and less bass than the layers.
    out = lib.sos_filter(out, "high", 110.0)
    out = out + 0.22 * lib.narrow(lib.reverb(out, room), 0.6)
    out = fade_ends(out, 0.0, 1.8)
    return lib.set_lufs(out, leave.lufs)


# Putting a song together


def finish(layers: dict[str, np.ndarray], states: dict[str, dict[str, float]], layer_lufs: dict[str, float]) -> tuple[dict[str, np.ndarray], float]:
    """Pull in the loudest layer's peaks, set each layer's level, then one gain for all three
    so the loudest state can't clip and their balance holds."""
    layers = dict(layers)
    layers["full"] = lib.on_loop(lambda x: lib.limit(lib.saturate(x, 1.3), -6.0), lib.set_lufs(layers["full"], layer_lufs["full"]))
    layers = {name: lib.set_lufs(audio, layer_lufs[name]) for name, audio in layers.items()}
    loudest = sum(states["charge"][name] * audio for name, audio in layers.items())
    ceiling = 10.0 ** ((CEILING_DB - lib.true_peak_db(loudest)) / 20.0)
    # Every song charges at about the same loudness, so moving between places doesn't jump.
    level = 10.0 ** ((CHARGE_LUFS - lib.lufs(loudest)) / 20.0)
    gain = min(1.0, ceiling, level)
    return {name: audio * gain for name, audio in layers.items()}, gain


def phone(audio: np.ndarray) -> np.ndarray:
    return lib.sos_filter(lib.sos_filter(audio, "high", 300.0, 4), "low", 12000.0)


def _in_key_energy(audio: np.ndarray, classes: set[int]) -> tuple[float, float]:
    # A Hann window, so a short stretch's edges don't smear energy into the next semitone.
    mono = audio.mean(axis=1) * np.hanning(len(audio))
    spectrum = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1.0 / SR)
    band = (freqs >= 150.0) & (freqs <= 3000.0)
    pitch = 69.0 + 12.0 * np.log2(freqs[band] / 440.0)
    nearest = np.round(pitch)
    good = np.isin(nearest % 12, sorted(classes)) & (np.abs(pitch - nearest) * 100.0 <= 35.0)
    return float(spectrum[band][good].sum()), float(spectrum[band].sum())


def in_key(audio: np.ndarray, classes: set[int]) -> float:
    """The share of 150-3000 Hz energy within 35 cents of a note in `classes`."""
    good, total = _in_key_energy(audio, classes)
    return good / max(total, 1e-12)


def in_key_by_region(audio: np.ndarray, song: ModuleType) -> float:
    """in_key, judging each chord region against the key plus that region's own chord, so a
    borrowed chord's notes count as right where the chord is playing."""
    grid: Grid = song.GRID
    key = scale(*song.KEY)
    good = total = 0.0
    for chord in song.CHORDS:
        start, end = int(grid.at(chord.first) * SR), int(grid.at(chord.after) * SR)
        classes = key | {pitch_class(n) for n in chord.voicing} | {pitch_class(n) for n in chord.chime}
        g, t = _in_key_energy(audio[start:end], classes)
        good += g
        total += t
    return good / max(total, 1e-12)


def write_mp3(path: Path, audio: np.ndarray) -> None:
    sf.write(path, audio.astype(np.float32), SR, format="MP3", bitrate_mode="CONSTANT", compression_level=0.4)


def render(song: ModuleType) -> dict:
    """Render one song module into out/songs/<ID>/ and return its entry for songs.json."""
    out = OUT / song.ID
    out.mkdir(parents=True, exist_ok=True)
    grid: Grid = song.GRID
    states = getattr(song, "STATES", STATES)
    layer_lufs = getattr(song, "LAYER_LUFS", LAYER_LUFS)
    rng = np.random.default_rng(song.SEED)
    kit = Kit()
    hall = lib.make_ir(song.SEED)
    room = lib.make_ir(song.SEED + 1, low_t60=2.2, mid_t60=1.7, high_t60=0.7, seconds=3.0)

    layers = song.layers(kit, rng, hall, room)
    for name, audio in layers.items():
        if len(audio) != grid.frames:
            raise ValueError(f"{song.ID} {name} is {len(audio)} frames, not {grid.frames}")
    layers, gain = finish(layers, states, layer_lufs)
    print(f"[{song.ID}] all layers scaled by {20 * np.log10(gain):+.1f} dB to keep the loudest state under {CEILING_DB} dBTP")

    tier, tier_starts, chimes = render_tier(song, kit, rng, room)
    die = render_die(song, kit, rng, hall)
    leave = render_leave(song, kit, rng, room)
    kit.check()

    gap = np.zeros((int(0.5 * SR), 2))
    stings = np.concatenate([tier, gap, die, gap, leave], axis=0)
    die_at = len(tier) / SR + 0.5
    leave_at = die_at + len(die) / SR + 0.5

    report = {}
    print(f"[{song.ID}] state     LUFS   phone   true peak   in key")
    for state, levels in states.items():
        mix = sum(levels[name] * audio for name, audio in layers.items())
        row = {
            "lufs": round(lib.lufs(mix), 1),
            "phone": round(lib.lufs(phone(mix)), 1),
            "peak": round(lib.true_peak_db(mix), 1),
            "inKey": round(in_key_by_region(mix, song), 3),
        }
        report[state] = row
        print(f"[{song.ID}] {state:8s} {row['lufs']:6.1f} {row['phone']:7.1f} {row['peak']:9.1f} {100 * row['inKey']:7.1f}%")
        sf.write(out / f"state_{state}.wav", mix, SR, subtype="PCM_16")
    print(f"[{song.ID}] stings: tier {lib.lufs(tier):.1f} LUFS, die {lib.lufs(die):.1f}, leave {lib.lufs(leave):.1f}; peak {lib.true_peak_db(stings):.1f} dBTP")

    pad = int(PAD_S * SR)
    for name, audio in layers.items():
        sf.write(out / f"{name}.wav", audio, SR, subtype="PCM_24")
        write_mp3(out / f"{name}.mp3", np.concatenate([audio[-pad:], audio, audio[:pad]], axis=0))
    write_mp3(out / "stings.mp3", stings)
    # for the game's files (build_game.py): an MP3's decoder delay would move every sting's start
    sf.write(out / "stings.wav", stings, SR, subtype="PCM_24")

    plan = {
        "id": song.ID,
        "title": song.TITLE,
        "loopSeconds": grid.loop_s,
        "padSeconds": PAD_S,
        "beatSeconds": grid.beat_s,
        "barSeconds": grid.bar_s,
        "slotSeconds": song.SLOT_S,
        # Where tier and leave stings may start: the beat, or a finer grid where the beat is long.
        "stingGridSeconds": getattr(song, "STING_GRID_S", grid.beat_s),
        "bars": grid.bars,
        "chords": [{"name": c.name, "start": grid.at(c.first), "end": grid.at(c.after)} for c in song.CHORDS],
        "chimes": [[NAMES[n % 12] + str(n // 12 - 1) for n in notes] for notes in chimes],
        "tier": {"starts": tier_starts, "cellSeconds": song.TIER.cell_s, "fitSeconds": song.TIER.fit_s},
        "die": [die_at, len(die) / SR],
        "leave": [leave_at, len(leave) / SR],
        "states": states,
    }
    (out / "map.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    sizes = sum(p.stat().st_size for p in out.glob("*.mp3"))
    return {
        "id": song.ID,
        "title": song.TITLE,
        "place": song.PLACE,
        "mood": song.MOOD,
        "key": key_name(*song.KEY),
        "tempo": song.TEMPO,
        "meter": grid.meter,
        "lead": song.LEAD,
        "loopSeconds": round(grid.loop_s, 2),
        "megabytes": round(sizes / 1e6, 1),
        "measured": report,
    }
