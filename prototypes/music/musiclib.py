"""Small offline tools for the music prototype: a sampler, a pad synth, a mixer.

Nothing here needs a window, a plugin or a running audio device. Every render is
seeded, so the same score always gives the same file.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import ndimage, signal

SR = 44100
SAMPLES = Path(__file__).resolve().parents[2] / ".cache" / "audio" / "samples" / "VCSL"
PIANO_DIR = SAMPLES / "Chordophones" / "Zithers" / "Upright Piano, Yamaha"
GLASS_DIR = SAMPLES / "Idiophones" / "Friction Idiophones" / "Wine Glasses"
OCEAN_DIR = SAMPLES / "Membranophones" / "Other Membranophones" / "Ocean Drum"

_PITCH = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
_METER = pyln.Meter(SR)

# VCSL's file names put middle C at C3, an octave below the C4 = 60 this code uses.
# Measured, not assumed: "Upright1_Sus_C4" sounds C5, and "glass4_D5" sounds D6.
VCSL_OCTAVE = 12
# A sample further than this from its note means a wrong name or a bad reading.
MAX_TUNING_CENTS = 35.0


def midi(name: str) -> int:
    """Note name to MIDI number, with C4 = 60."""
    match = re.fullmatch(r"([A-G]#?)(-?\d)", name)
    if match is None:
        raise ValueError(f"not a note: {name}")
    return _PITCH[match[1]] + (int(match[2]) + 1) * 12


def hz(note: float) -> float:
    return 440.0 * 2.0 ** ((note - 69.0) / 12.0)


def measure_cents(audio: np.ndarray, nominal: int, skip_s: float = 0.05, partial: int | None = None) -> float:
    """How far a sample's pitch sits from its nominal note, from an FFT peak."""
    mono = audio.mean(axis=1)
    start = int(skip_s * SR)
    count = min(len(mono) - start, int(1.5 * SR))
    segment = mono[start : start + count] * np.hanning(count)
    size = 1 << 19
    spectrum = np.abs(np.fft.rfft(segment, n=size))
    freqs = np.fft.rfftfreq(size, 1.0 / SR)
    # Low piano notes have weak fundamentals, so read their second partial.
    used = partial if partial is not None else (1 if nominal >= 48 else 2)
    target = hz(nominal) * used
    band = (freqs > target * 2 ** (-1 / 12)) & (freqs < target * 2 ** (1 / 12))
    peak = freqs[band][int(np.argmax(spectrum[band]))]
    return float(1200.0 * np.log2(peak / target))


def resample(audio: np.ndarray, ratio: float, frames: int) -> np.ndarray:
    positions = np.arange(frames) * ratio
    positions = positions[positions < len(audio) - 1]
    source = np.arange(len(audio))
    return np.stack([np.interp(positions, source, audio[:, ch]) for ch in range(audio.shape[1])], axis=1)


def add_at(buffer: np.ndarray, clip: np.ndarray, seconds: float) -> None:
    start = int(round(seconds * SR))
    if start >= len(buffer) or start < 0:
        return
    end = min(len(buffer), start + len(clip))
    buffer[start:end] += clip[: end - start]


def raised_cosine(frames: int) -> np.ndarray:
    return 0.5 - 0.5 * np.cos(np.pi * np.arange(frames) / max(frames, 1))


@dataclass
class Zone:
    note: int
    layer: int
    rr: int
    audio: np.ndarray
    cents: float
    level: float


class Piano:
    """Plays the VCSL upright. Each note picks the nearest recorded zone."""

    _NAME = re.compile(r"Upright1_Sus_([A-G]#?\d)_vl(\d)_rr(\d)\.wav")

    def __init__(self, root: Path = PIANO_DIR) -> None:
        self.root = root
        self.index: dict[tuple[int, int, int], Path] = {}
        for path in sorted((root / "Sustains").glob("*.wav")):
            found = self._NAME.fullmatch(path.name)
            if found:
                self.index[(midi(found[1]) + VCSL_OCTAVE, int(found[2]), int(found[3]))] = path
        self.cache: dict[tuple[int, int, int], Zone] = {}

    def zone(self, key: tuple[int, int, int]) -> Zone:
        if key not in self.cache:
            audio, _ = sf.read(self.index[key], dtype="float64", always_2d=True)
            envelope = np.abs(audio).max(axis=1)
            onset = int(np.argmax(envelope > envelope.max() * 0.05))
            audio = audio[max(0, onset - 130) :]
            head = int(0.2 * SR)
            level = float(np.sqrt(np.mean(audio[:head] ** 2)))
            cents = measure_cents(audio, key[0])
            if abs(cents) > MAX_TUNING_CENTS:
                raise ValueError(f"{self.index[key].name} reads {cents:+.0f} cents from MIDI {key[0]}")
            self.cache[key] = Zone(key[0], key[1], key[2], audio, cents, level)
        return self.cache[key]

    def pick(self, note: int, layer: int, rng: np.random.Generator) -> Zone:
        keys = [k for k in self.index if k[1] == layer]
        nearest = min(abs(k[0] - note) for k in keys)
        options = sorted(k for k in keys if abs(k[0] - note) == nearest)
        return self.zone(options[int(rng.integers(len(options)))])

    def note(self, note: int, velocity: int, hold_s: float, release_s: float, rng: np.random.Generator) -> np.ndarray:
        layer = 1 if velocity < 52 else 2 if velocity < 88 else 3
        zone = self.pick(note, layer, rng)
        ratio = 2.0 ** ((note - zone.note - zone.cents / 100.0) / 12.0)
        frames = int((hold_s + release_s) * SR)
        clip = resample(zone.audio, ratio, frames)
        # Even out the zones by the level of their first 200 ms, then shape by velocity.
        clip *= (velocity / 64.0) ** 1.6 * 0.1 / max(zone.level, 1e-6)

        attack = min(int(0.004 * SR), len(clip))
        clip[:attack] *= raised_cosine(attack)[:, None]
        hold = int(hold_s * SR)
        if hold < len(clip):
            tail = len(clip) - hold
            clip[hold:] *= (1.0 - raised_cosine(tail))[:, None]
        pan = np.clip((note - 60) / 40.0, -0.4, 0.4)
        clip[:, 0] *= np.cos((pan + 1.0) * np.pi / 4.0) * np.sqrt(2.0)
        clip[:, 1] *= np.sin((pan + 1.0) * np.pi / 4.0) * np.sqrt(2.0)
        return clip


def read_sample(path: Path) -> np.ndarray:
    """A sample as stereo at SR, whatever rate and channel count it was recorded at."""
    audio, rate = sf.read(path, dtype="float64", always_2d=True)
    if rate != SR:
        audio = signal.resample_poly(audio, SR // np.gcd(SR, rate), rate // np.gcd(SR, rate), axis=0)
    if audio.shape[1] == 1:
        audio = np.repeat(audio, 2, axis=1)
    return audio


def peak_cents(audio: np.ndarray, nominal: float, reach: float = 2.5) -> float:
    """How far a struck or plucked note sits from its nominal pitch: the strongest spectral
    peak within `reach` semitones, in the first 0.6 s. Low notes read their second partial."""
    mono = audio.mean(axis=1)
    envelope = np.abs(mono)
    onset = int(np.argmax(envelope > envelope.max() * 0.2))
    segment = mono[onset + int(0.02 * SR) : onset + int(0.6 * SR)]
    size = 1 << 19
    spectrum = np.abs(np.fft.rfft(segment * np.hanning(len(segment)), n=size))
    freqs = np.fft.rfftfreq(size, 1.0 / SR)
    used = 1 if nominal >= 48 else 2
    target = hz(nominal) * used
    band = (freqs > target * 2 ** (-reach / 12)) & (freqs < target * 2 ** (reach / 12))
    peak = freqs[band][int(np.argmax(spectrum[band]))]
    return float(1200.0 * np.log2(peak / target))


def _smooth(values: np.ndarray, seconds: float) -> np.ndarray:
    kernel = np.hanning(max(int(seconds * SR), 3))
    return signal.fftconvolve(values, kernel / kernel.sum(), mode="same")


def pitch_track(audio: np.ndarray, near_hz: float, smooth_s: float = 0.03) -> np.ndarray:
    """A held note's fundamental in Hz at every frame, from the phase of its analytic signal,
    weighted by its strength so quiet edges don't throw it."""
    mono = audio.mean(axis=1)
    sos = signal.butter(4, [near_hz * 0.9, near_hz * 1.1], btype="band", fs=SR, output="sos")
    analytic = signal.hilbert(signal.sosfiltfilt(sos, mono))
    inst = np.gradient(np.unwrap(np.angle(analytic))) * SR / (2.0 * np.pi)
    weight = np.abs(analytic) ** 2
    inst = _smooth(inst * weight, smooth_s) / np.maximum(_smooth(weight, smooth_s), 1e-20)
    return np.clip(inst, near_hz * 0.95, near_hz * 1.05)


class Multisample:
    """Plays one VSCO or VCSL playing style: the nearest recorded note and loudness layer.

    Most of both libraries name notes an octave low (VCSL_OCTAVE); VSCO's harp doesn't, so
    each instrument says its own offset. With no `tune`, samples play as recorded: read by
    period, sustained and bowed ones sit 3-11 cents from their notes, and the FFT reading
    that suits the piano made short bass notes worse, at 20 cents (measured 2026-11-06).
    Struck and plucked ones (harp, mallets, kalimba) read cleanly by their spectral peak and
    sit up to 42 cents off, so `tune` corrects each from that reading (measured 2026-11-07).
    """

    _NAME = re.compile(r".*?_(?P<note>[A-G]#?-?\d)_v(?P<layer>\d)(?:_(?:rr)?(?P<rr>\d))?(?:_[A-Za-z]+)?\.wav", re.IGNORECASE)
    MAX_REACH = 3
    # A tuned sample further than this from its name is a wrong reading or a wrong name.
    MAX_TUNE_CENTS = 150.0

    def __init__(
        self,
        folder: Path,
        octave: int = VCSL_OCTAVE,
        width: float = 0.5,
        pattern: re.Pattern[str] | None = None,
        tune: bool = False,
    ) -> None:
        """`pattern` names the groups `note` and, if the files have them, `layer` and `rr`."""
        self.folder = folder
        self.width = width
        self.tune = tune
        self.max_shift = 0.0
        self.index: dict[tuple[int, int, int], Path] = {}
        for path in sorted(folder.glob("*.wav")):
            found = (pattern or self._NAME).fullmatch(path.name)
            if found:
                groups = found.groupdict()
                key = (midi(groups["note"]) + octave, int(groups.get("layer") or 1), int(groups.get("rr") or 1))
                self.index[key] = path
        if not self.index:
            raise FileNotFoundError(f"no samples in {folder}")
        self.layers = sorted({k[1] for k in self.index})
        self.cache: dict[tuple[int, int, int], Zone] = {}
        self.turn = 0

    def zone(self, key: tuple[int, int, int]) -> Zone:
        if key not in self.cache:
            audio = read_sample(self.index[key])
            envelope = np.abs(audio).max(axis=1)
            onset = int(np.argmax(envelope > envelope.max() * 0.05))
            audio = audio[max(0, onset - 64) :]
            level = float(np.sqrt(np.mean(audio[: int(0.2 * SR)] ** 2)))
            cents = peak_cents(audio, key[0]) if self.tune else 0.0
            if abs(cents) > self.MAX_TUNE_CENTS:
                raise ValueError(f"{self.index[key].name} reads {cents:+.0f} cents from MIDI {key[0]}")
            self.cache[key] = Zone(key[0], key[1], key[2], audio, cents, level)
        return self.cache[key]

    def pick(self, note: int, velocity: int) -> Zone:
        """The recorded take a note plays from: the nearest note in the loudness layer nearest
        the velocity, taking turns between takes."""
        wanted = min(int(velocity / 128.0 * len(self.layers)), len(self.layers) - 1)
        # Not every loudness layer has every note, so a far-off note takes the closest layer that has one.
        for layer in sorted(self.layers, key=lambda value: abs(self.layers.index(value) - wanted)):
            keys = [k for k in self.index if k[1] == layer]
            nearest = min(abs(k[0] - note) for k in keys)
            if nearest <= self.MAX_REACH:
                break
        else:
            layer = min(self.layers, key=lambda value: min(abs(k[0] - note) for k in self.index if k[1] == value))
            keys = [k for k in self.index if k[1] == layer]
            nearest = min(abs(k[0] - note) for k in keys)
        options = sorted(k for k in keys if abs(k[0] - note) == nearest)
        # Take turns between the takes of a note, so repeated notes don't sound machine-made.
        self.turn += 1
        return self.zone(options[self.turn % len(options)])

    def note(self, note: int, velocity: int, hold_s: float | None = None, release_s: float = 0.25) -> np.ndarray:
        """One note. With no hold it plays out as recorded, for plucks and short bows."""
        zone = self.pick(note, velocity)
        bend = note - zone.note - zone.cents / 100.0
        self.max_shift = max(self.max_shift, abs(bend))
        ratio = 2.0 ** (bend / 12.0)
        available = int((len(zone.audio) - 2) / ratio)
        frames = available if hold_s is None else min(int((hold_s + release_s) * SR), available)
        clip = resample(zone.audio, ratio, frames)
        clip *= (velocity / 96.0) ** 1.4 * 0.1 / max(zone.level, 1e-6)
        fade = min(int(release_s * SR), len(clip))
        clip[len(clip) - fade :] *= (1.0 - raised_cosine(fade))[:, None]
        return narrow(clip, self.width)


class Struck:
    """Unpitched or single-pitch percussion: named takes, each measured for level."""

    def __init__(self, paths: list[Path], width: float = 0.5) -> None:
        if not paths:
            raise FileNotFoundError("no percussion samples")
        self.takes = []
        for path in paths:
            audio = read_sample(path)
            envelope = np.abs(audio).max(axis=1)
            onset = int(np.argmax(envelope > envelope.max() * 0.05))
            audio = audio[max(0, onset - 32) :]
            level = float(np.sqrt(np.mean(audio[: int(0.15 * SR)] ** 2)))
            self.takes.append((audio, level))
        self.width = width
        self.turn = 0

    def hit(self, gain: float = 1.0, ratio: float = 1.0) -> np.ndarray:
        self.turn += 1
        audio, level = self.takes[self.turn % len(self.takes)]
        clip = audio if ratio == 1.0 else resample(audio, ratio, int((len(audio) - 2) / ratio))
        return narrow(clip * gain * 0.1 / max(level, 1e-6), self.width)


class Timpani:
    """Five kettle drums. Their file names give no pitch, so PITCH_HZ holds what was measured.

    A drum's heard pitch is its lowest strong mode, with others about 1.5 and 2 times it. The
    strongest mode is often the 1.5 one, so reading the loudest peak puts a drum a fifth out:
    drum 2 rings 121, 181 and 243 Hz, and its pitch is 121. Measured 2026-11-06 from each
    drum's hits, soft and loud.
    """

    _NAME = re.compile(r"Timpani(\d)_Hit_v(\d)_rr(\d)_Sum\.wav")
    PITCH_HZ = {1: 90.0, 2: 121.5, 3: 142.0, 4: 169.0, 5: 190.5}
    # Only some drums have the loudest hits, so a note this far away takes a softer layer.
    MAX_REACH = 3.5

    def __init__(self, folder: Path) -> None:
        self.takes: dict[int, list[tuple[int, float, np.ndarray, float]]] = {}
        for path in sorted(folder.glob("Timpani*_Hit_*.wav")):
            found = self._NAME.fullmatch(path.name)
            if not found:
                continue
            audio, rate = sf.read(path, dtype="float64", always_2d=True)
            if rate != SR:
                raise ValueError(f"{path.name} is {rate} Hz")
            if audio.shape[1] == 1:
                audio = np.repeat(audio, 2, axis=1)
            envelope = np.abs(audio).max(axis=1)
            audio = audio[max(0, int(np.argmax(envelope > envelope.max() * 0.05)) - 32) :]
            level = float(np.sqrt(np.mean(audio[: int(0.15 * SR)] ** 2)))
            drum, layer = int(found[1]), int(found[2])
            self.takes.setdefault(layer, []).append((drum, 0.0, audio, level))
        if not self.takes:
            raise FileNotFoundError(f"no timpani in {folder}")
        self.pitches = {drum: 69.0 + 12.0 * float(np.log2(value / 440.0)) for drum, value in self.PITCH_HZ.items()}
        self.layers = sorted(self.takes)
        self.turn = 0
        self.max_shift = 0.0

    def note(self, note: int, velocity: int) -> np.ndarray:
        choice = min(int(velocity / 128.0 * len(self.layers)), len(self.layers) - 1)
        for layer in reversed(self.layers[: choice + 1]):
            takes = self.takes[layer]
            nearest = min(abs(self.pitches[take[0]] - note) for take in takes)
            if nearest <= self.MAX_REACH:
                break
        options = [take for take in takes if abs(self.pitches[take[0]] - note) == nearest]
        self.turn += 1
        drum, _, audio, level = options[self.turn % len(options)]
        self.max_shift = max(self.max_shift, nearest)
        ratio = 2.0 ** ((note - self.pitches[drum]) / 12.0)
        clip = resample(audio, ratio, int((len(audio) - 2) / ratio))
        return narrow(clip * (velocity / 96.0) ** 1.4 * 0.1 / max(level, 1e-6), 0.4)


def add_wrapped(buffer: np.ndarray, clip: np.ndarray, seconds: float) -> None:
    """Add a clip to a looping buffer: whatever runs past the end carries on at the start."""
    length = len(buffer)
    start = int(round(seconds * SR)) % length
    first = min(length - start, len(clip))
    buffer[start : start + first] += clip[:first]
    rest = clip[first:]
    while len(rest):
        count = min(length, len(rest))
        buffer[:count] += rest[:count]
        rest = rest[count:]


def reverb_wrapped(audio: np.ndarray, ir: np.ndarray) -> np.ndarray:
    """Reverb that rings over the loop point, so the tail of the end lands on the start."""
    length = len(audio)
    spectrum = np.fft.rfft(audio, axis=0) * np.fft.rfft(ir, n=length, axis=0)
    return np.fft.irfft(spectrum, n=length, axis=0)


def on_loop(process, audio: np.ndarray, margin_s: float = 3.0) -> np.ndarray:
    """Run a filter or limiter as if the loop had been playing, so it leaves no seam."""
    margin = int(margin_s * SR)
    extended = np.concatenate([audio[-margin:], audio, audio[:margin]], axis=0)
    return process(extended)[margin : margin + len(audio)]


def wow_wrapped(audio: np.ndarray, seed: int, depth_ms: float = 2.4) -> np.ndarray:
    """tape_wow for a loop: whole cycles per loop, and reads wrap round the end."""
    rng = np.random.default_rng(seed)
    length = len(audio)
    t = np.arange(length) / length
    seconds = length / SR
    a, b = rng.uniform(0, 6.28, 2)
    slow = 2 * np.pi * max(round(0.31 * seconds), 1) * t + a
    slower = 2 * np.pi * max(round(0.115 * seconds), 1) * t + b
    delay = (depth_ms / 1000.0) * (0.7 * np.sin(slow) + 0.5 * np.sin(slower)) * SR
    positions = (np.arange(length) - delay) % length
    low = positions.astype(int)
    high = (low + 1) % length
    part = (positions - low)[:, None]
    return audio[low] * (1.0 - part) + audio[high] * part


def pad_voice(
    note: int,
    frames: int,
    attack: float,
    hold: float,
    release: float,
    rng: np.random.Generator,
    start_seconds: float,
    cutoff: float = 700.0,
    sweep: float = 300.0,
) -> np.ndarray:
    """One soft held note: detuned partial pairs, darkened by a slow moving cutoff."""
    t = np.arange(frames) / SR
    root = hz(note)
    out = np.zeros((frames, 2))
    # A shared slow cutoff keeps a chord's voices opening and closing together.
    absolute = t + start_seconds
    moving = cutoff + sweep * np.sin(2 * np.pi * absolute / 23.0)
    for partial in range(1, 15):
        freq = root * partial
        if freq > 2600.0:
            break
        base = 1.0 / partial**1.5
        gain = base / np.sqrt(1.0 + (freq / moving) ** 4)
        drift = 1.0 + 0.16 * np.sin(2 * np.pi * rng.uniform(0.05, 0.22) * t + rng.uniform(0, 6.28))
        # Keep the low partials central, so the bass survives a phone's mono speaker.
        spread = 0.0 if freq < 220.0 else 0.5
        # Detune in Hz, not cents, so every partial beats slowly (a 2-15 s breath, not a
        # 1 Hz wobble), and unequal levels, so the pair never cancels to nothing.
        for sign, weight in ((-1.0, 1.0), (1.0, 0.72)):
            f = freq + sign * rng.uniform(0.03, 0.09) * (1.0 + 0.15 * partial)
            wave = np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * gain * drift * weight
            pan = sign * spread
            out[:, 0] += wave * np.cos((pan + 1.0) * np.pi / 4.0)
            out[:, 1] += wave * np.sin((pan + 1.0) * np.pi / 4.0)

    envelope = np.ones(frames)
    rise = min(int(attack * SR), frames)
    envelope[:rise] = raised_cosine(rise)
    fall_start = int((attack + hold) * SR)
    fall = min(int(release * SR), max(frames - fall_start, 0))
    envelope[fall_start : fall_start + fall] = 1.0 - raised_cosine(fall)
    envelope[fall_start + fall :] = 0.0
    return out * envelope[:, None]


def sos_filter(audio: np.ndarray, kind: str, cutoff: float, order: int = 2) -> np.ndarray:
    sos = signal.butter(order, cutoff, btype=kind, fs=SR, output="sos")
    return signal.sosfilt(sos, audio, axis=0)


def make_ir(seed: int, low_t60: float = 5.0, mid_t60: float = 3.2, high_t60: float = 1.1, seconds: float = 6.0) -> np.ndarray:
    """A dark synthetic room: stereo noise that loses its highs faster than its lows."""
    rng = np.random.default_rng(seed)
    frames = int(seconds * SR)
    t = np.arange(frames) / SR
    noise = rng.standard_normal((frames, 2))
    low = sos_filter(noise, "low", 350.0)
    mid = sos_filter(sos_filter(noise, "high", 350.0), "low", 2200.0)
    high = sos_filter(noise, "high", 2200.0)
    decays = (low_t60, mid_t60, high_t60)
    ir = sum(band * np.exp(-6.91 * t / t60)[:, None] for band, t60 in zip((low, mid, high), decays))
    ir[: int(0.006 * SR)] *= raised_cosine(int(0.006 * SR))[:, None]
    ir = np.vstack([np.zeros((int(0.024 * SR), 2)), ir])
    return ir / np.sqrt(np.sum(ir**2, axis=0, keepdims=True))


def reverb(audio: np.ndarray, ir: np.ndarray) -> np.ndarray:
    wet = np.stack([signal.fftconvolve(audio[:, ch], ir[:, ch])[: len(audio)] for ch in range(2)], axis=1)
    return wet


def tape_wow(audio: np.ndarray, seed: int, depth_ms: float = 2.4, flutter_ms: float = 0.03) -> np.ndarray:
    """A slow, uneven pitch drift, about +/-7 cents, like a worn tape machine."""
    rng = np.random.default_rng(seed)
    t = np.arange(len(audio)) / SR
    a, b, c = rng.uniform(0, 6.28, 3)
    delay = (depth_ms / 1000.0) * (0.7 * np.sin(2 * np.pi * 0.31 * t + a) + 0.5 * np.sin(2 * np.pi * 0.115 * t + b))
    delay += (flutter_ms / 1000.0) * np.sin(2 * np.pi * 4.7 * t + c)
    positions = np.clip(np.arange(len(audio)) - (delay + depth_ms * 1.3 / 1000.0) * SR, 0, len(audio) - 1)
    source = np.arange(len(audio))
    return np.stack([np.interp(positions, source, audio[:, ch]) for ch in range(2)], axis=1)


def narrow(audio: np.ndarray, side: float) -> np.ndarray:
    """Pull the stereo image in, so less cancels when a phone sums to one speaker."""
    middle = (audio[:, 0] + audio[:, 1]) / 2.0
    sides = (audio[:, 0] - audio[:, 1]) / 2.0 * side
    return np.stack([middle + sides, middle - sides], axis=1)


def mono_loss(audio: np.ndarray) -> float:
    """How many LU a track loses when summed to one speaker."""
    middle = audio.mean(axis=1)
    return lufs(np.stack([middle, middle], axis=1)) - lufs(audio)


def saturate(audio: np.ndarray, drive: float) -> np.ndarray:
    peak = max(float(np.abs(audio).max()), 1e-9)
    return np.tanh(audio / peak * drive) / np.tanh(drive) * peak


def lufs(audio: np.ndarray) -> float:
    return float(_METER.integrated_loudness(audio))


def set_lufs(audio: np.ndarray, target: float) -> np.ndarray:
    return audio * 10.0 ** ((target - lufs(audio)) / 20.0)


def true_peak_db(audio: np.ndarray) -> float:
    over = signal.resample_poly(audio, 4, 1, axis=0)
    return float(20.0 * np.log10(max(np.abs(over).max(), 1e-12)))


def limit(audio: np.ndarray, ceiling_db: float, window_s: float = 0.03) -> np.ndarray:
    """Look-ahead peak limiter: a min filter then a matching smoother, so no peak gets through."""
    ceiling = 10.0 ** (ceiling_db / 20.0)
    level = np.maximum(np.abs(audio).max(axis=1), 1e-9)
    wanted = np.minimum(1.0, ceiling / level)
    width = int(window_s * SR) | 1
    held = ndimage.minimum_filter1d(wanted, size=width * 2 + 1, mode="nearest")
    smooth = ndimage.uniform_filter1d(held, size=width, mode="nearest")
    return audio * np.minimum(smooth, wanted)[:, None]
