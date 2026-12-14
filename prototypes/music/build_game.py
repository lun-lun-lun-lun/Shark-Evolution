"""Turn the rendered songs into the game's music files, and tell the game what's in them.

Reads each song in out/songs/ (render_songs.py makes them): its three layers as WAVs, exactly one loop long with no
padding, its stings as a WAV, and its map.json (grid, chords, where each sting starts). Each file is stored at -6 dBTP,
the headroom AGENTS.md asks of uploads, with the Volume that plays it back at its rendered level. Ogg Vorbis keeps every
sample where it was put (an MP3's encoder delay would move the loop point and every sting), and a decoded file is the
same length as the loop, so a looped Sound loops on the beat.

Out come:
- `out/game/se_music_*.ogg`: 28 files, three layers and a sheet of stings for each of the seven songs. Each is uploaded
  on its own and only at the developer's yes to it (AGENTS.md "Uploading to Roblox").
- `out/game/music.json`: every file with its hash, for tools/sfx_upload.py and tools/sfx_local.py.
- `src/shared/Music/MusicBank.luau`: generated, never edited by hand. Each song's grid, chord ends, sting regions and
  files. An uploaded id in MusicIds.luau is used only while its hash matches.

Run from the repository root, after render_songs.py:
  .cache/audio/venv/Scripts/python.exe -I prototypes/music/build_game.py

Spec: wiki/systems/music.md
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import musiclib as lib  # noqa: E402

SONGS = HERE / "out" / "songs"
OUT = HERE / "out" / "game"
LUAU = ROOT / "src" / "shared" / "Music" / "MusicBank.luau"
LAYERS = ("calm", "tense", "full")
STORE_DBTP = -6.0
MAX_VOLUME = 10.0  # Roblox's ceiling for Sound.Volume
QUALITY = 0.5  # libsndfile's Vorbis quality, 0 to 1: about 160 kbit/s for these


def store(x: np.ndarray) -> tuple[np.ndarray, float]:
    """The audio at -6 dBTP, and the Volume that plays it back at its level as rendered."""
    peak = lib.true_peak_db(x)
    gain = 10 ** ((STORE_DBTP - peak) / 20)
    return x * gain, 1 / gain


def write(name: str, audio: np.ndarray, rate: int) -> dict:
    data = audio.astype(np.float32)
    sha = hashlib.sha1(np.round(data * 32767).astype(np.int16).tobytes()).hexdigest()[:10]
    file = f"se_music_{name}_{sha}.ogg"
    # in blocks: libsndfile's Vorbis encoder overflows its stack on Windows given seconds of audio at once
    with sf.SoundFile(
        OUT / file, "w", rate, data.shape[1], format="OGG", subtype="VORBIS", compression_level=1 - QUALITY
    ) as out:
        for i in range(0, len(data), 4096):
            out.write(data[i : i + 4096])
    return {"file": file, "sha1": sha, "seconds": round(len(audio) / rate, 4)}


def seam(path: Path, loop: bool) -> tuple[int, float, float]:
    """The decoded file's length in frames, its loudest step and, for a loop, the step across the join, both as a
    multiple of the file's 99.9th-percentile step: a click at the join would stand far above the rest."""
    y, _ = sf.read(path, always_2d=True)
    steps = np.abs(np.diff(y, axis=0)).max(axis=1)
    typical = float(np.percentile(steps, 99.9)) + 1e-9
    join = float(np.abs(y[0] - y[-1]).max()) / typical if loop else 0.0
    return len(y), float(steps.max()) / typical, join


def lua_value(v: object, indent: int) -> str:
    pad = "\t" * indent
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return repr(round(v, 4)).rstrip("0").rstrip(".")
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        return "{ " + ", ".join(lua_value(x, indent) for x in v) + " }"
    if isinstance(v, dict):
        lines = []
        for k, x in v.items():
            key = k if k.isidentifier() else f'["{k}"]'
            lines.append(f"{pad}\t{key} = {lua_value(x, indent + 1)},")
        return "{\n" + "\n".join(lines) + "\n" + pad + "}"
    raise TypeError(v)


def main() -> int:
    index = json.loads((SONGS / "songs.json").read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    songs: dict[str, dict] = {}
    files: dict[str, dict] = {}
    states = None
    bad = 0
    for entry in index:
        sid = entry["id"]
        folder = SONGS / sid
        plan = json.loads((folder / "map.json").read_text(encoding="utf-8"))
        states = states or plan["states"]
        if not (folder / "stings.wav").exists():
            raise SystemExit(f"{sid}: no stings.wav; render the songs again (render_songs.py)")
        song = {
            "title": plan["title"],
            "loop": plan["loopSeconds"],
            "beat": plan["beatSeconds"],
            "slot": plan["slotSeconds"],
            "grid": plan["stingGridSeconds"],
            # chord regions run end to end from 0, so each one's end is enough
            "chords": [c["end"] for c in plan["chords"]],
            "tier": plan["tier"]["starts"],
            "cell": plan["tier"]["cellSeconds"],
            "fit": plan["tier"]["fitSeconds"],
            "die": plan["die"],
            "leave": plan["leave"],
        }
        for name in (*LAYERS, "stings"):
            audio, rate = sf.read(folder / f"{name}.wav", always_2d=True)
            if name != "stings" and abs(len(audio) / rate - plan["loopSeconds"]) > 1 / rate:
                raise SystemExit(f"{sid} {name}: {len(audio) / rate:.4f} s, not one loop of {plan['loopSeconds']} s")
            stored, volume = store(audio)
            if volume > MAX_VOLUME:
                raise SystemExit(f"{sid} {name}: needs Volume {volume:.1f}")
            meta = write(f"{sid.replace('-', '_')}_{name}", stored, rate)
            meta["volume"] = round(volume, 4)
            frames, loudest, join = seam(OUT / meta["file"], name != "stings")
            problems = []
            if frames != len(audio):
                problems.append(f"decodes to {frames} frames, not {len(audio)}")
            if join > 2.0:
                problems.append(f"the loop's join steps {join:.1f}x the file's 99.9th-percentile step")
            if problems:
                bad += 1
                print(f"!! {sid} {name}: " + "; ".join(problems))
            song[name] = meta
            files[f"{sid}/{name}"] = meta
            size = (OUT / meta["file"]).stat().st_size / 1e6
            print(f"  {sid:17} {name:6} {meta['seconds']:6.2f} s  {size:4.2f} MB  Volume {volume:5.3f}  join {join:4.2f}  {meta['file']}")
        songs[sid] = song

    (OUT / "music.json").write_text(json.dumps({"files": files, "songs": songs, "states": states}, indent=1), encoding="utf-8")
    LUAU.parent.mkdir(parents=True, exist_ok=True)
    body = (
        "--!strict\n"
        "-- Generated by prototypes/music/build_game.py from the songs render_songs.py makes. Don't edit it: change a song\n"
        "-- and run both again.\n"
        "-- Spec: wiki/systems/music.md\n"
        "--\n"
        "-- Each song is three layers that loop together (calm, tense, full) and a sheet of stings played by region. Times are\n"
        "-- seconds from the loop's start. `chords` is where each chord region ends; `tier` is where each region's chime\n"
        "-- starts in the stings, `cell` long; `die` and `leave` are { start, length }. A file's `volume` plays it back at its\n"
        "-- rendered level.\n\n"
        "export type File = { file: string, sha1: string, seconds: number, volume: number }\n"
        "export type Song = {\n"
        "\ttitle: string,\n\tloop: number,\n\tbeat: number,\n\tslot: number,\n\tgrid: number,\n\tchords: { number },\n"
        "\ttier: { number },\n\tcell: number,\n\tfit: number,\n\tdie: { number },\n\tleave: { number },\n"
        "\tcalm: File,\n\ttense: File,\n\tfull: File,\n\tstings: File,\n}\n"
        "export type Levels = { calm: number, tense: number, full: number }\n\n"
        "local songs: { [string]: Song } = " + lua_value(songs, 0) + "\n\n"
        "local states: { [string]: Levels } = " + lua_value(states, 0) + "\n\n"
        "return {\n\tsongs = songs,\n\tstates = states,\n}\n"
    )
    LUAU.write_text(body, encoding="utf-8", newline="\n")
    stylua = Path.home() / ".rokit" / "bin" / "stylua.exe"
    if stylua.exists():
        subprocess.run([str(stylua), str(LUAU)], cwd=ROOT, check=False)
    total = sum((OUT / f["file"]).stat().st_size for f in files.values()) / 1e6
    print(f"{len(songs)} songs, {len(files)} files, {total:.1f} MB")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
