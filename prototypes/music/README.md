# Music prototype

A test of whether an AI agent can write game music by script: notes in Python, rendered with no window, no plugin and no service. It holds:

- **A calm cue** for open water, in a sparse ambient style: soft upright piano over slow pads, with a little bowed glass and a muffled ocean wash.
- **Seven songs that react** to what the shark is doing, one for each part of the bay. Each is three looping layers (calm, tense, full) and three stings: a chime for growing a tier, a fall for dying, and a cadence for leaving the sea. [`reactive_demo.html`](reactive_demo.html) plays them on a phone. The design is on the wiki's [music](../../wiki/systems/music.md) page, and the research behind the songs is [Composing sea music for games](../../reports/Composing%20sea%20music%20for%20games.md).

Since 2026-11-08 the songs are in the game: `build_game.py` turns the renders into the game's 28 files (`out/game/`) and `src/shared/Music/MusicBank.luau`, and `src/client/Music` plays them ([music](../../wiki/systems/music.md#in-the-game-built)). All 28 files were uploaded to Roblox that day at the developer's yes, ten at a time (`tools/sfx_upload.py music`). A file whose render changes goes silent until it's uploaded again, and meanwhile plays in Studio from its content folder (`python tools/sfx_local.py on`). Uploads follow the rules in [AGENTS.md](../../AGENTS.md#uploading-to-roblox).

```bash
.cache/audio/venv/Scripts/python.exe -I prototypes/music/build_game.py
```

The research on tools is [Game music and sound effect tools](../../reports/Game%20music%20and%20sound%20effect%20tools.md).

## The songs

| Song | Where | Key and meter | Lead |
|---|---|---|---|
| Open Water | The Lagoon and the open shelf, by day | D major, 4/4 at 60 | Upright piano; the first tune, as approved |
| Rainbow Reef | The reef and its channels, by day | G Mixolydian, 4/4 at 100 | Marimba in threes against the beat, flute |
| Kelpwood | The kelp forest | A Dorian, 3/4 at 72 | Rocking harp, low clarinet |
| Moonlit Sea | Anywhere, at night | F Lydian, 4/4 at 54 | Vibraphone, a few piano notes |
| The Abyss | The North Drop and the deep | C Phrygian, 4/4 at 50, no beat when calm | Bowed vibraphone, glass, drones |
| Drowned District | The sunken town and the Galleon Graveyard | E minor, 6/8 | A warped music box |
| Brimstud | Mount Brimstud and the Rusty Rig | B major with borrowed chords, 7/8 | Marimba and kalimba engine |

## Running it

From the repository root:

```bash
python -m venv .cache/audio/venv
.cache/audio/venv/Scripts/python.exe -m pip install -r prototypes/music/requirements.txt
python prototypes/music/fetch_samples.py
.cache/audio/venv/Scripts/python.exe -I prototypes/music/calm_cue.py
.cache/audio/venv/Scripts/python.exe -I prototypes/music/check_audio.py prototypes/music/out/calm_cue.wav --key-major D
```

The songs:

```bash
.cache/audio/venv/Scripts/python.exe -I prototypes/music/render_songs.py --jobs 3
.cache/audio/venv/Scripts/python.exe -I prototypes/music/check_songs.py
.cache/audio/venv/Scripts/python.exe -I prototypes/music/check_held.py
```

`render_songs.py kelpwood` renders one song. Each takes about a minute, and the same score and seed give the same files. Output goes to `out/`, which git ignores: `out/songs/<song>/` holds the three layers, `stings.mp3`, `map.json` (the grid, chords and where each sting starts) and a mix of each state for checking, and `out/songs/songs.json` lists them. The `music-demo` server in `.claude/launch.json` serves the demo from `out/songs/` once it's rendered.

| File | What it does |
|---|---|
| `calm_cue.py` | The first calm piece: the score, the mix levels and the render |
| `songs/*.py` | One song each: its grid, chords, tune, the three layers' parts and levels, and its stings |
| `songkit.py` | What the songs share: the instruments, pads, the mix, the stings, loudness and the files the demo reads |
| `render_songs.py` | Renders the songs and writes the index and a local copy of the demo |
| `build_game.py` | Turns the rendered songs into the game's Ogg files (each layer exactly one loop, stored at -6 dBTP) and writes `MusicBank.luau` |
| `reactive_demo.html` | The phone demo. Plays one song's layers together and fades them by what's happening |
| `musiclib.py` | The samplers, pad synth, reverb, tape wobble, loudness, limiter and the tools for seamless loops |
| `check_audio.py` | Numeric checks and a spectrogram for one file (`--loop` for a track that loops) |
| `check_songs.py` | Reads every song's MP3s back: layers lined up, loop seams, tier chimes fitting their chords and sitting under the music |
| `check_held.py` | Plays every voice the songs hold notes on and checks none pulses or wobbles 3-14 times a second, which is heard as warbling, or is harsh at 2-6 kHz |
| `fetch_samples.py` | Downloads the samples to `.cache/audio/samples` and checks each file's hash |

## Samples and licence

All samples are under CC0, so no credit or royalties are required and commercial use is allowed: [VCSL](https://github.com/sgossner/VCSL) and [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), about 1.3 GB in all. Only the playing styles the scores use are fetched. VSCO's readme asks people not to sell the samples directly, and to credit Versilian Studios and Sam Gossner or Ivy Audio and Simon Dalzell where it applies, which is a courtesy worth keeping.

- **Keys and mallets:** the Yamaha upright piano, wine glasses, vibraphone (soft mallets and bowed), glockenspiel, marimba, xylophone, a Kenyan kalimba and wind chimes.
- **Strings:** VSCO's sections, plucked, short, tremolo and held, a solo double bass, and a harp. Their vibrato suits tunes and low chords, not held high notes (below).
- **Winds and brass:** flute, clarinet, bassoon, horn, trombone and tuba.
- **Drums:** timpani, frame drum, tom, snare, bass drum, a suspended cymbal (hit, swelled and bowed), a gong and an ocean drum. The pads are synthesized.

**Most file names read one octave low.** Both libraries mostly put middle C at C3, so `Upright1_Sus_C4` sounds C5 and `glass4_D5` sounds D6. VSCO's harp is the exception and names its notes right. Each instrument in `songkit.Kit` says which, measured from the samples (2026-11-06 and 2026-11-07).

**The timpani's file names give no pitch.** A drum's heard pitch is its lowest strong mode, and its loudest is often the one a fifth above, so `Timpani.PITCH_HZ` holds what was measured by looking at the modes of each drum.

**Struck and plucked samples are tuned; bowed and blown ones aren't.** The piano, harp, mallets and kalimba read cleanly by their spectral peak and sat up to 42 cents off (the kalimba is tuned to its own scale), so each is corrected from that reading (`Multisample(tune=True)`). VSCO's strings, winds and brass sit 3-11 cents from their notes as recorded, and correcting them by an FFT reading made short bass notes worse, at 20 cents.

**Held high notes play on instruments that hold still as recorded.** VSCO's section sustains carry a 5 Hz vibrato, and its tremolo is one note bowed 10-13 times a second; held high, both sounded like warbling to the developer (2026-11-07). The bowed glasses pulse too, as their two modes beat. So held notes above the bass use the flute without vibrato (`susNV`), the clarinet or the bowed vibraphone, kept low. Two fixes that didn't work, both 2026-11-07: pinning a string section's pitch with a time warp (each harmonic's wobble comes from a different player, so the rest wobbled more), and rebuilding each harmonic at its average strength, which held still but sounded "like a microwave or electronic button" and hurt, being static with 28-38% of its energy at 2-6 kHz.

## Mixing with no ears

The agent can't hear, so numbers stand in for a mix:

- Each part is set to a target loudness inside its layer, each layer to a target level, and every song's loudest state to -15 LUFS with peaks under -1.5 dBTP, so moving between places doesn't jump in volume.
- Each sample's bend from the note it was recorded at is reported, and a render stops at more than 5 semitones.
- Layer widths are narrowed because low-end phones often have one speaker.
- The key check judges each chord region against the key plus that region's chord, so a borrowed chord's notes count as right where it plays.

The thresholds are starting points chosen for these songs, not published standards. **Passing them proves no technical fault, not that the music is any good.** A person has to judge that, on a phone speaker. Whether a melody resembles an existing piece also needs a person's ear.

A first render passed every check while it played an octave high with notes up to a semitone out of tune. The checks that now catch this came from looking into odd numbers in that run, so read the printout and don't stop at PASS.
