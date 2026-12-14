"""Render every sound effect, pack them into banks, and tell the game where each one is.

Each family module (fx_bite, fx_hunted, fx_body, fx_world, fx_ui) lists its effects
(`fxspec.Effect`). This renders every take, checks it (`fxspec.check`), and stores it at
-6 dBTP, the headroom AGENTS.md asks of uploads. Then it packs the one-shots into banks of
at most `BANK_SECONDS`, with `GAP` of silence between takes: first the ones ordinary play
never stops playing, in small banks of their own (`GROUPS`), so the rest can go idle and
leave memory, then what's left of each family. Each loop gets a file of its own, since
Roblox's LoopRegion has been unreliable and a looped file isn't.

Out come:
- `out/banks/*.ogg`: the files to upload, one at a time, each only at the developer's
  yes (AGENTS.md "Uploading to Roblox"). Ogg Vorbis keeps every sample where it was put,
  where MP3 would shift it by its encoder delay. A bank that's already built keeps the
  file it has (`built_already`), so a file that was looked at and uploaded stays that
  file, byte for byte, however often this runs.
- `src/shared/Sfx/SfxBank.luau`: generated, never edited by hand. For each effect, its
  bank, where each take starts, how long it is and the Volume that plays it at its level.
  For each bank, its file and a hash: an uploaded id in SfxIds.luau is used only while
  its hash matches, so a stale upload never plays the wrong stretch of a bank.
- `out/banks/page/`: an MP3 of every take and `effects.json`, for the listening page
  (`effects.html`).

It then reads the one-shot banks back from their files and fails if any take's sound
reaches the take beside it (`spill`).

Run from the repository root:
  .cache/audio/venv/Scripts/python.exe -I prototypes/sfx/build_banks.py [--page-only]

Another layout, to hold against the one the game plays (nothing of it goes into the game):
  .cache/audio/venv/Scripts/python.exe -I prototypes/sfx/build_banks.py --families
  .cache/audio/venv/Scripts/python.exe -I prototypes/sfx/build_banks.py --gap 0.05
`--families` is the layout the game played until 2026-11-21: every family's one-shots together,
`FAMILIES_GAP` of silence between takes, into `out/banks-families/` with its own `SfxBank.luau`
there. `--gap` alone is the game's layout with another gap, into `out/banks-gap/` (`--families
--gap` the earlier one with it). Either writes nothing in `out/banks/` or `src/`, checks that the
layout the game plays still packs to the files that are built, and prints what each layout holds
in memory. The earlier layout's files as they were uploaded (2026-11-14), with the SfxBank.luau
and SfxIds.luau that play them, are kept in `out/banks-families-uploaded-2026-11-14/`: putting
those two back in `src/shared/Sfx/` and its banks in `out/banks/` goes back to those uploads.

Spec: wiki/systems/sound-effects.md
"""

from __future__ import annotations

import hashlib
import importlib
import io
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import fxspec  # noqa: E402
import sfxkit as kit  # noqa: E402

FAMILIES = ("bite", "hunted", "body", "world", "ui")
OUT = HERE / "out" / "banks"
PAGE = OUT / "page"
LUAU = ROOT / "src" / "shared" / "Sfx" / "SfxBank.luau"
BANK_SECONDS = 30.0  # short enough that Roblox keeps a bank in memory rather than streaming it
# Silence before a bank's first take and after each of its takes, so a region that runs over plays nothing. It's
# decoded like any other second, so it's no longer than it has to be. The game ends a take by its PlaybackRegion;
# Sfx.play's own stop comes 0.05 s after the take should have ended, on the next frame, so by then a region that ran
# on has played (0.05 s + a frame) x its PlaybackSpeed of what follows it: 0.1 s holds that for a take pitched up to
# 1.5 times at 60 frames a second and 1.2 at 30 (a starter's bite is 1.3). And in the files themselves a take's tail
# and the little of the next take that Vorbis smears before its start must both end inside the gap, which every build
# reads back from what it wrote (`spill`). It was 0.3 s until 2026-11-21 (FAMILIES_GAP); `--gap` tries another.
GAP = 0.1
STORE_DBTP = -6.0
MAX_VOLUME = 10.0  # Roblox's ceiling for Sound.Volume
# A bank's sample rate. Roblox keeps a bank in memory as 16-bit samples at the file's own rate for as long as any
# Sound has it (measured in Studio, 2026-11-14: 92 KB a second at 48 kHz, 52 at 24), so a bank is written no finer
# than its sound needs: at 24 kHz where less than RATE_LOW_DB of its energy lies above 12 kHz, which that rate can't
# hold, at 48 kHz where more than RATE_FULL_DB of it lies above 16 kHz (a bank that bright keeps all of it), and at
# 32 kHz otherwise. Everything is rendered and checked at kit.SR first; only the file is written at the bank's rate.
RATE_LOW, RATE_MID = 24000, 32000
RATE_LOW_DB = -38.0
RATE_FULL_DB = -25.0
LOOP_WRAP = 3072  # samples of a loop's other end put round it while it's resampled, so its seam stays a seam

# The one-shots that ordinary play never stops playing, in banks of their own, so the banks of everything else can go
# idle (a bank leaves memory once none of its sounds has played for SfxConfig.VOICE_IDLE; packed by family alone, the
# few busy sounds kept the biggest banks decoded for good). By where the game plays them: `hot`, swimming and eating
# (SharkSounds' tail beat, turns and boosts; EatSounds' snap, slurp, gulps and hold; WorldSounds' scatters); `bed`,
# the three sprinkles over the underwater bed, every few seconds whenever the camera is under water; `surface`, the
# camera crossing the surface and the shark coming back in. Each group is a bank (or more) at the rate its own sound
# needs, which is why the dull bed and the bright surface aren't in with the rest. The families keep what's left.
GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("hot", ("body.stride", "body.turn", "body.boost", "body.boost_out", "bite.snap", "bite.slurp", "bite.gulp",
             "bite.gulp_big", "bite.hold", "world.scatter", "world.flee")),
    ("bed", ("world.bubble", "world.crackle", "world.far")),
    ("surface", ("body.under", "body.surface", "body.splash")),
)
# What ordinary play keeps sounding, for the report: the first two groups above, and what the HUD plays as the shark
# eats and its buttons are pressed (Rail's coins, Quests' ticks, Alerts' pings, Press). And the loops that are always
# audible under water.
ORDINARY = tuple(key for _, keys in GROUPS[:2] for key in keys) + (
    "ui.tick", "ui.done", "ui.quest", "ui.coin", "ui.coins", "ui.info", "ui.press", "ui.tap", "ui.slot")
ORDINARY_SURFACE = GROUPS[2][1]
ORDINARY_LOOPS = ("world.bed_under", "body.rush_slow", "body.rush_fast", "world.school")

# The layout the game played until 2026-11-21 (--families): no groups, and this much silence between takes. Its
# files as they were uploaded on 2026-11-14 are kept in out/banks-families-uploaded-2026-11-14/, with the
# SfxBank.luau and SfxIds.luau that play them. Nothing in the game reads what --families or --gap write.
FAMILIES_GAP = 0.3
SIDE_FAMILIES = HERE / "out" / "banks-families"
SIDE_GAP = HERE / "out" / "banks-gap"


@dataclass
class Take:
    audio: np.ndarray
    volume: float
    report: fxspec.Report


@dataclass
class Rendered:
    family: str
    effect: fxspec.Effect
    takes: list[Take]


def store(x: np.ndarray) -> np.ndarray:
    """At -6 dBTP: true peak, since sharp cracks overshoot between samples."""
    y = kit.normalise_peak(x, kit.db(STORE_DBTP))
    over = kit.true_peak_db(y) - STORE_DBTP
    return y * kit.db(-max(over, 0.0))


def share_above(x: np.ndarray, hz: float) -> float:
    """How much of a sound's energy lies above `hz`, in dB against all of it."""
    n = 1 << 14
    if len(x) < n:
        x = np.concatenate([x, np.zeros(n - len(x))])
    window = np.hanning(n)
    power = np.zeros(n // 2 + 1)
    for i in range(0, len(x) - n + 1, n // 2):
        power += np.abs(np.fft.rfft(x[i : i + n] * window)) ** 2
    freqs = np.fft.rfftfreq(n, 1 / kit.SR)
    return 10.0 * np.log10(power[freqs >= hz].sum() / (power.sum() + 1e-30) + 1e-30)


def bank_rate(audio: np.ndarray) -> int:
    if share_above(audio, 16000) > RATE_FULL_DB:
        return kit.SR
    if share_above(audio, 12000) > RATE_LOW_DB:
        return RATE_MID
    return RATE_LOW


def at_rate(audio: np.ndarray, rate: int, loop: bool) -> np.ndarray:
    """The bank's audio at its file's rate. A loop is resampled with its own other end round it, then cut back to
    itself, so the filter sees the sound that will follow and lead it and the loop's seam stays clean."""
    if rate == kit.SR:
        return audio
    from math import gcd

    from scipy.signal import resample_poly

    step = gcd(rate, kit.SR)
    up, down = rate // step, kit.SR // step
    if not loop:
        return resample_poly(audio, up, down)
    wrap = min(LOOP_WRAP, len(audio) // down * down)
    padded = np.concatenate([audio[-wrap:], audio, audio[:wrap]])
    out = resample_poly(padded, up, down)
    edge = wrap * up // down
    return out[edge : edge + int(round(len(audio) * up / down))]


def render_all() -> list[Rendered]:
    out = []
    seen: dict[str, str] = {}
    for family in FAMILIES:
        try:
            module = importlib.import_module(f"fx_{family}")
        except ModuleNotFoundError:
            print(f"-- fx_{family}.py not there yet, skipped")
            continue
        for effect in module.EFFECTS:
            if effect.key in seen:
                raise SystemExit(f"{effect.key} is in both fx_{seen[effect.key]} and fx_{family}")
            seen[effect.key] = family
            takes = []
            raw = fxspec.render(effect)
            # the effect as a whole lands at its level; each take keeps its own difference from the others (a recipe's
            # deliberate +-1.5 dB), though each is stored at full resolution
            bursts = [kit.burst_max(x) for x in raw]
            mean = float(np.mean(bursts))
            for i, x in enumerate(raw):
                report = fxspec.check(effect, x, i)
                y = store(x)
                volume = kit.db(effect.level + (bursts[i] - mean) - kit.burst_max(y))
                if volume > MAX_VOLUME:
                    report.problems.append(f"needs Volume {volume:.1f} (max {MAX_VOLUME:g})")
                takes.append(Take(y, min(volume, MAX_VOLUME), report))
            out.append(Rendered(family, effect, takes))
    return out


def resample_poly_4(x: np.ndarray) -> np.ndarray:
    """Four times as fine, for a true peak at whatever rate the samples are."""
    from scipy.signal import resample_poly

    return resample_poly(x, 4, 1)


def built_already(first: Path) -> dict[str, bytes]:
    """Every bank file that's already built, by name: those in `first`, then those kept from earlier uploads
    (out/banks-*uploaded-*), then any other out/banks* folder's. A bank's name carries the hash of its samples at its
    file's rate, so a file of that name holds that sound. And libsndfile gives every encode a stream serial number of
    its own, so encoding the same samples again writes other bytes (the same sound, to the sample: only each Ogg
    page's serial number and checksum differ). So a bank that's already built keeps the file it has, and what's on
    disk stays byte for byte what was looked at, tried in Studio and uploaded."""
    others = [p for p in (HERE / "out").glob("banks*") if p.is_dir() and p != first]
    found: dict[str, bytes] = {}
    for folder in [first] + sorted(others, key=lambda p: ("uploaded" not in p.name, p.name)):
        for path in sorted(folder.glob("se_sfx_*.ogg")):
            found.setdefault(path.name, path.read_bytes())
    return found


def holds(file: bytes, frames: int, rate: int) -> bool:
    """Whether an Ogg file's bytes decode to one channel of `frames` samples at `rate`."""
    try:
        info = sf.info(io.BytesIO(file))
    except Exception:
        return False
    return info.frames == frames and info.samplerate == rate and info.channels == 1


def pack(
    rendered: list[Rendered],
    out: Path | None,
    gap: float,
    groups: tuple[tuple[str, tuple[str, ...]], ...],
    kept: dict[str, bytes] | None = None,
    wrote: dict[str, str] | None = None,
) -> tuple[dict[str, dict], dict[str, dict]]:
    """Banks and effects as the game reads them, writing each bank's file into `out` (with None nothing is written:
    only what the files would be). `groups` are named sets of one-shots packed first, into banks of their own; then
    what's left of every family's one-shots, in the order of its recipes; `gap` of silence between takes. A file in
    `kept` (`built_already`) under the name a bank would get is written as it is and not encoded again; `wrote` is
    given, for each bank, "kept" or "encoded"."""
    banks: dict[str, dict] = {}
    effects: dict[str, dict] = {}
    by_family: dict[str, list[Rendered]] = {}
    for r in rendered:
        by_family.setdefault(r.family, []).append(r)

    def write(name: str, audio: np.ndarray, loop: bool = False) -> dict:
        rate = bank_rate(audio)
        data = at_rate(audio, rate, loop).astype(np.float32)
        sha = hashlib.sha1(np.round(data * 32767).astype(np.int16).tobytes()).hexdigest()[:10]
        file = f"se_sfx_{name}_{sha}.ogg"
        if out is not None:
            had = kept.get(file) if kept else None
            if had is not None and holds(had, len(data), rate):
                (out / file).write_bytes(had)
            else:
                had = None
                # in blocks: libsndfile's Vorbis encoder overflows its stack on Windows given seconds of audio at once
                with sf.SoundFile(out / file, "w", rate, 1, format="OGG", subtype="VORBIS") as ogg:
                    for i in range(0, len(data), 4096):
                        ogg.write(data[i : i + 4096])
            if wrote is not None:
                wrote[name] = "encoded" if had is None else "kept"
        peak = 20.0 * np.log10(max(float(np.max(np.abs(resample_poly_4(data)))), 1e-9))
        return {"file": file, "seconds": round(len(audio) / kit.SR, 3), "sha1": sha, "rate": rate, "peak": round(peak, 2)}

    def fill(stem: str, items: list[Rendered]) -> None:
        """One family's (or one group's) effects, into banks named `stem` and a number."""
        count, cursor, chunks = 1, 0.0, []

        def flush() -> None:
            nonlocal count, cursor, chunks
            if chunks:
                banks[f"{stem}{count}"] = write(f"{stem}{count}", np.concatenate(chunks))
                count += 1
                cursor, chunks = 0.0, []

        for r in items:
            e = r.effect
            meta = {
                "loop": e.loop,
                "sized": e.sized,
                "voices": e.voices,
                "gap": e.gap,
                "space": e.space,
                "reach": e.reach,
                "above": "above" in e.tags,
                "level": e.level,
            }
            if e.loop:
                name = "loop_" + e.key.replace(".", "_")
                take = r.takes[0]
                banks[name] = write(name, take.audio, True)
                effects[e.key] = {**meta, "bank": name, "takes": [{"at": 0.0, "length": round(len(take.audio) / kit.SR, 4), "volume": round(take.volume, 4)}]}
                continue
            length = sum(len(t.audio) / kit.SR + gap for t in r.takes)
            if cursor + length > BANK_SECONDS:
                flush()
            bank = f"{stem}{count}"
            takes = []
            for t in r.takes:
                if not chunks:
                    # a bank starts with silence too, so the first region has a margin before it
                    chunks.append(np.zeros(kit.samples(gap)))
                    cursor = gap
                takes.append({"at": round(cursor, 4), "length": round(len(t.audio) / kit.SR, 4), "volume": round(t.volume, 4)})
                chunks += [t.audio, np.zeros(kit.samples(gap))]
                cursor += len(t.audio) / kit.SR + gap
            effects[e.key] = {**meta, "bank": bank, "takes": takes}
        flush()

    grouped: set[str] = set()
    by_key = {r.effect.key: r for r in rendered}
    for stem, keys in groups:
        for key in keys:
            if key not in by_key or by_key[key].effect.loop or key in grouped:
                raise SystemExit(f"group {stem}: {key} isn't a one-shot the recipes have, or is in two groups")
        if stem in by_family:
            raise SystemExit(f"group {stem} has a family's name")
        fill(stem, [by_key[key] for key in keys])
        grouped.update(keys)
    for family, items in by_family.items():
        fill(family, [r for r in items if r.effect.key not in grouped])
    return banks, effects


def lua_value(v: object, indent: int) -> str:
    pad = "\t" * indent
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(round(float(v), 4)).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        if all(isinstance(x, dict) and len(x) <= 4 for x in v):
            inner = ", ".join("{ " + ", ".join(f"{k} = {lua_value(x[k], 0)}" for k in x) + " }" for x in v)
            return "{ " + inner + " }" if len(inner) < 90 else "{\n" + ",\n".join(
                pad + "\t{ " + ", ".join(f"{k} = {lua_value(x[k], 0)}" for k in x) + " }" for x in v) + ",\n" + pad + "}"
        return "{ " + ", ".join(lua_value(x, indent) for x in v) + " }"
    if isinstance(v, dict):
        lines = []
        for k, x in v.items():
            key = k if k.isidentifier() else f'["{k}"]'
            lines.append(f"{pad}\t{key} = {lua_value(x, indent + 1)},")
        return "{\n" + "\n".join(lines) + "\n" + pad + "}"
    raise TypeError(v)


def write_luau(banks: dict[str, dict], effects: dict[str, dict], path: Path = LUAU) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = (
        "--!strict\n"
        "-- Generated by prototypes/sfx/build_banks.py from the recipes in prototypes/sfx/fx_*.py. Don't edit it: change a\n"
        "-- recipe and run the builder again.\n"
        "-- Spec: wiki/systems/sound-effects.md\n"
        "--\n"
        "-- Each bank is one audio file. A one-shot's take is the stretch of its bank from `at` for `length` seconds, played at\n"
        "-- `volume` to land at its level (its loudest 50 ms, in LUFS terms). Loops are banks of their own. A bank's `rate`\n"
        "-- is its file's sample rate: Roblox holds a bank in memory at that rate, so each is written no finer than its\n"
        "-- sound needs.\n\n"
        "export type Take = { at: number, length: number, volume: number }\n"
        "export type Effect = {\n"
        "\tbank: string,\n\ttakes: { Take },\n\tloop: boolean,\n\tsized: boolean,\n\tvoices: number,\n\tgap: number,\n"
        "\tspace: string,\n\treach: number,\n\tabove: boolean,\n\tlevel: number,\n}\n"
        "export type Bank = { file: string, seconds: number, sha1: string, rate: number }\n\n"
        "local banks: { [string]: Bank } = "
        + lua_value({name: {k: v for k, v in b.items() if k != "peak"} for name, b in banks.items()}, 0)
        + "\n\n"
        "local effects: { [string]: Effect } = " + lua_value(effects, 0) + "\n\n"
        "return {\n\tbanks = banks,\n\teffects = effects,\n}\n"
    )
    path.write_text(body, encoding="utf-8", newline="\n")
    stylua = Path.home() / ".rokit" / "bin" / "stylua.exe"
    if stylua.exists():
        subprocess.run([str(stylua), str(path)], cwd=ROOT, check=False)


def write_page(rendered: list[Rendered]) -> None:
    PAGE.mkdir(parents=True, exist_ok=True)
    entries = []
    lead = 0.25  # silence before each take in the page's file, so an MP3's encoder delay can't clip a start
    for r in rendered:
        e = r.effect
        # one file per effect, its takes in a row, each played at its level in the game so effects compare as they will there
        chunks, takes, cursor = [], [], 0.0
        for t in r.takes:
            audio = t.audio * t.volume
            if e.loop:
                audio = np.tile(audio, max(1, int(np.ceil(6.0 / (len(audio) / kit.SR)))))
                audio = kit.fade(audio, 0.05, 0.4)
            chunks += [np.zeros(kit.samples(lead)), audio]
            takes.append([round(cursor + lead, 4), round(len(audio) / kit.SR, 4)])
            cursor += lead + len(audio) / kit.SR
        chunks.append(np.zeros(kit.samples(lead)))
        audio = np.concatenate(chunks)
        peak = float(np.max(np.abs(audio)))
        if peak > 0.98:
            audio = audio * (0.98 / peak)
        name = f"{e.key}.mp3"
        sf.write(PAGE / name, audio.astype(np.float32), kit.SR, format="MP3", bitrate_mode="CONSTANT", compression_level=0.3)
        rep = r.takes[0].report
        entries.append({
            "key": e.key,
            "family": r.family,
            "note": e.note,
            "file": name,
            "takes": takes,
            "loop": e.loop,
            "level": e.level,
            "sized": e.sized,
            "space": e.space,
            "seconds": round(max(t.report.seconds for t in r.takes), 2),
            "phoneLoss": round(max(t.report.phone_loss for t in r.takes), 1),
            "bright": round(max(t.report.bright for t in r.takes), 3),
            "above": "above" in e.tags,
            "problems": sorted({p for t in r.takes for p in t.report.problems}),
            "crest": round(rep.true_peak - rep.burst, 1),
        })
    (PAGE / "effects.json").write_text(json.dumps({"families": list(FAMILIES), "effects": entries}, indent=1), encoding="utf-8")
    # a copy of the listening page beside its audio, for the sfx-effects server in .claude/launch.json
    page = (HERE / "effects.html").read_text(encoding="utf-8")
    head = (
        '<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"></head><body>'
    )
    (PAGE / "index.html").write_text(head + page + "</body></html>", encoding="utf-8")


def held_mb(banks: dict[str, dict], names: list[str]) -> float:
    """What those banks take in memory while loaded: 16-bit samples at each file's own rate."""
    return sum(banks[n]["seconds"] * banks[n]["rate"] * 2 / 1e6 for n in names)


def banks_of(banks: dict[str, dict], effects: dict[str, dict], keys: tuple[str, ...]) -> list[str]:
    """The banks those effects are in, in the banks' own order."""
    wanted = {effects[k]["bank"] for k in keys}
    return [n for n in banks if n in wanted]


SPILL_DB = -60.0  # quieter than this against full scale, a file's silence counts as silent


def spill(folder: Path, banks: dict[str, dict], effects: dict[str, dict]) -> tuple[float, str, float, str, float]:
    """Reads every one-shot bank back as the game would decode it and measures what its takes spill into the silence
    between them (a take's own tail, and the little of a sound Vorbis smears before and after it): how long after a
    take's end the file stays louder than SPILL_DB (ms, and after which take), how long before a take's start it
    already is (ms, and before which), each looked for in its own half of the gap, and the loudest sample in the
    middle third of any gap (dB against full scale). A gap longer than the first two keeps every take's spill out of
    the region of the take beside it."""
    after, after_where, before, before_where, middle = 0.0, "", 0.0, "", -200.0
    loud = 10.0 ** (SPILL_DB / 20.0)
    by_bank: dict[str, list[tuple[float, float, str]]] = {}
    for key, e in effects.items():
        if not e["loop"]:
            for t in e["takes"]:
                by_bank.setdefault(e["bank"], []).append((t["at"], t["at"] + t["length"], key))
    for name, regions in by_bank.items():
        audio, rate = sf.read(folder / banks[name]["file"], dtype="float64")
        regions.sort()
        for i in range(len(regions) - 1):
            a, b = int(round(regions[i][1] * rate)) + 1, int(round(regions[i + 1][0] * rate)) - 1
            if b - a < 6:
                continue
            gap = np.abs(audio[a:b])
            half = (b - a) // 2
            over = np.nonzero(gap[:half] > loud)[0]
            if len(over) and (over[-1] + 1) / rate * 1000.0 > after:
                after, after_where = (over[-1] + 1) / rate * 1000.0, f"{regions[i][2]} in {name}"
            over = np.nonzero(gap[half:] > loud)[0]
            if len(over) and (b - a - half - over[0]) / rate * 1000.0 > before:
                before, before_where = (b - a - half - over[0]) / rate * 1000.0, f"{regions[i + 1][2]} in {name}"
            third = (b - a) // 3
            middle = max(middle, 20.0 * np.log10(max(float(gap[third : (b - a) - third].max()), 1e-10)))
    return after, after_where, before, before_where, middle


def one_shots(banks: dict[str, dict]) -> list[str]:
    return [n for n in banks if not n.startswith("loop_")]


def print_table(title: str, b: dict[str, dict], e: dict[str, dict]) -> None:
    """Each one-shot bank's length, takes, rate and what it takes in memory while loaded, and the sums."""
    shots = one_shots(b)
    takes = {n: 0 for n in shots}
    sound = {n: 0.0 for n in shots}
    for effect in e.values():
        if effect["bank"] in takes:
            takes[effect["bank"]] += len(effect["takes"])
            sound[effect["bank"]] += sum(t["length"] for t in effect["takes"])
    print(f"\n{title}")
    for n in shots:
        print(
            f"  {n:10} {b[n]['seconds']:6.2f} s ({sound[n]:5.2f} s of takes, {takes[n]:3d} takes)  "
            f"{b[n]['rate'] // 1000:2d} kHz  {held_mb(b, [n]):5.2f} MB"
        )
    loops = [n for n in b if n.startswith("loop_")]
    print(
        f"  one-shots: {len(shots)} files, {sum(b[n]['seconds'] for n in shots):.1f} s, {held_mb(b, shots):.2f} MB;"
        f" with the {len(loops)} loops ({held_mb(b, loops):.2f} MB): {held_mb(b, list(b)):.2f} MB with every bank loaded"
    )


def print_ordinary(title: str, b: dict[str, dict], e: dict[str, dict]) -> None:
    """What ordinary play keeps loaded, by the game's own callers (ORDINARY)."""
    deep = banks_of(b, e, ORDINARY)
    near = [n for n in banks_of(b, e, ORDINARY + ORDINARY_SURFACE) if n not in deep]
    loops = banks_of(b, e, ORDINARY_LOOPS)
    print(
        f"  {title}: {', '.join(deep)} = {held_mb(b, deep):.2f} MB"
        + (f"; near the surface {', '.join(near)} too, {held_mb(b, near):.2f} MB more" if near else "")
        + f"; and {len(loops)} loops, {held_mb(b, loops):.2f} MB"
    )


def read_back(title: str, folder: Path, b: dict[str, dict], e: dict[str, dict], gap: float) -> bool:
    """Prints what `spill` reads back from a layout's files and says whether every gap keeps some silence: the longest
    tail after a take and the longest smear before one are together shorter than the gap, and neither fills the half
    of the gap it was looked for in (past which it would run on unseen)."""
    after, after_where, before, before_where, middle = spill(folder, b, e)
    left = gap * 1000.0 - after - before
    ok = left > 0.0 and max(after, before) < gap * 500.0 - 1.0
    print(
        f"  {title}: for {after:.1f} ms after a take at the most ({after_where}), from {before:.1f} ms before one"
        f" ({before_where}); the loudest in the middle third of any gap {middle:.1f} dB; "
        + (
            f"at least {left:.1f} ms of every {gap * 1000.0:g} ms gap is silent"
            if ok
            else f"NO SILENCE LEFT in a {gap * 1000.0:g} ms gap: a take's sound reaches the take beside it"
        )
    )
    return ok


def print_wrote(folder: Path, wrote: dict[str, str]) -> None:
    kept = [n for n, how in wrote.items() if how == "kept"]
    encoded = [n for n in wrote if n not in kept]
    print(
        f"{len(wrote)} files in out/{folder.name}: {len(kept)} already built and kept as they were, byte for byte"
        + (f"; {len(encoded)} encoded ({', '.join(encoded)})" if encoded else "; none encoded")
    )


def main_side(argv: list[str]) -> int:
    """Another layout, beside what the layout the game plays holds: the earlier one (--families) into
    out/banks-families/, or the game's own with another --gap into out/banks-gap/. Writes nothing the game or the
    uploads read."""
    families = "--families" in argv
    gap = float(argv[argv.index("--gap") + 1]) if "--gap" in argv else (FAMILIES_GAP if families else GAP)
    groups = () if families else GROUPS
    side = SIDE_FAMILIES if families else SIDE_GAP
    what = "the earlier layout" if families else "the game's layout with another gap"
    rendered = render_all()
    kept = built_already(side)
    if side.exists():
        shutil.rmtree(side)
    side.mkdir(parents=True)

    # The layout the game plays, packed with nothing written, against what's built and what the game reads: this
    # option, and the code it shares with the build, must leave both as they are.
    built, built_effects = pack(rendered, None, GAP, GROUPS)
    record = OUT / "banks.json"
    had = json.loads(record.read_text(encoding="utf-8")) if record.exists() else None
    probe = side / "as-built.luau"
    write_luau(built, built_effects, probe)
    same_table = LUAU.exists() and probe.read_bytes() == LUAU.read_bytes()
    probe.unlink()
    if had is None:
        print(f"-- {record} isn't there: nothing to hold the built layout against")
    else:
        same = had["banks"] == json.loads(json.dumps(built)) and had["effects"] == json.loads(json.dumps(built_effects))
        files = all((OUT / b["file"]).exists() for b in built.values())
        print(
            "the layout the game plays packs "
            + ("to the same samples, takes and files as are built" if same and files else "DIFFERENTLY from what's built")
            + (", and its table is src/shared/Sfx/SfxBank.luau byte for byte" if same_table else ", but its table ISN'T SfxBank.luau")
        )

    wrote: dict[str, str] = {}
    banks, effects = pack(rendered, side, gap, groups, kept, wrote)
    (side / "banks.json").write_text(json.dumps({"gap": gap, "banks": banks, "effects": effects}, indent=1), encoding="utf-8")
    write_luau(banks, effects, side / "SfxBank.luau")
    print_wrote(side, wrote)

    print_table(f"as the game plays it (out/banks, a gap of {GAP:g} s)", built, built_effects)
    print_table(f"{what} (out/{side.name}, a gap of {gap:g} s)", banks, effects)
    print("\nwhat ordinary play holds (swimming and eating under water, the HUD answering), by the game's own callers:")
    print_ordinary("as the game plays it", built, built_effects)
    print_ordinary(what, banks, effects)
    mine = {b["file"] for b in built.values()}
    new = [n for n in banks if banks[n]["file"] not in mine]
    print(f"\nfiles only {what} has: {len(new)} ({', '.join(new)}); the rest are the game's own")
    print(f"\nthe silence between takes, read back from the files (louder than {SPILL_DB:g} dB against full scale):")
    for title, folder, b, e, g in (("as the game plays it", OUT, built, built_effects, GAP), (what, side, banks, effects, gap)):
        if all((folder / b[n]["file"]).exists() for n in one_shots(b)):
            read_back(title, folder, b, e, g)
    return 0


def main(argv: list[str]) -> int:
    if "--hot" in argv:
        raise SystemExit(
            "--hot is the layout the game plays since 2026-11-21: run with no option to build it (into out/banks and"
            " SfxBank.luau), or with --families for the earlier layout beside it"
        )
    if "--families" in argv or "--gap" in argv:
        return main_side(argv)
    rendered = render_all()
    kept = built_already(OUT)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    write_page(rendered)
    wrote: dict[str, str] = {}
    banks, effects = pack(rendered, OUT, GAP, GROUPS, kept, wrote)
    (OUT / "banks.json").write_text(json.dumps({"gap": GAP, "banks": banks, "effects": effects}, indent=1), encoding="utf-8")
    if "--page-only" not in argv:
        write_luau(banks, effects)
    bad = 0
    for r in rendered:
        problems = sorted({p for t in r.takes for p in t.report.problems})
        if problems:
            bad += 1
            print(f"!! {r.effect.key}: " + "; ".join(problems))
    total = sum(b["seconds"] for b in banks.values())
    print(f"{len(effects)} effects, {sum(len(r.takes) for r in rendered)} takes, {len(banks)} files, {total:.1f} s in all")
    held = 0.0
    for name, b in banks.items():
        held += b["seconds"] * b["rate"] * 2 / 1e6
        print(
            f"  {name:28} {b['seconds']:6.2f} s  {b['rate'] // 1000:2d} kHz  {b['peak']:6.2f} dBTP  "
            f"{(OUT / b['file']).stat().st_size / 1024:6.0f} KB  {b['file']}  {wrote[name]}"
        )
    print(f"in memory, every bank loaded: {held:.1f} MB (at {kit.SR // 1000} kHz it was {total * kit.SR * 2 / 1e6:.1f})")
    print_wrote(OUT, wrote)
    print_table(f"the one-shot banks (a gap of {GAP:g} s)", banks, effects)
    print("\nwhat ordinary play holds (swimming and eating under water, the HUD answering), by the game's own callers:")
    print_ordinary("as built", banks, effects)
    print(f"\nthe silence between takes, read back from the files (louder than {SPILL_DB:g} dB against full scale):")
    if not read_back("as built", OUT, banks, effects, GAP):
        bad += 1
        print("!! the gap between takes doesn't hold them apart")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
