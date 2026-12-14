# Sound effects prototype

Sound effects made by script, starting with the game's core sound: a shark's bite, for the developer to judge on a phone.

## Every effect in the game

The developer approved the traced single bites: "Sounds good enough. All the new ones work. Make the rest of the sound effects and put them ingame." So the folder now makes all 128 of the game's effects:

1. Five family modules hold the recipes: `fx_bite`, `fx_hunted`, `fx_body`, `fx_world` and `fx_ui`. Each lists `fxspec.Effect`s, and `python fx_<family>.py` previews one family into `out/fx/<family>/` as WAVs and a `sheet.png`.
2. `build_banks.py` renders every take and checks it. It packs the one-shots into Ogg banks in `out/banks/`, a tenth of a second apart, the sounds ordinary play never stops playing in three small banks of their own and the rest by family (since 2026-11-21; `--families` packs the earlier layout beside it, into `out/banks-families/`), gives each loop its own file, and writes `src/shared/Sfx/SfxBank.luau` for the game, plus the listening page's files in `out/banks/page/`. A bank that's already built keeps its file, byte for byte.
3. The listening page is `effects.html`, with every effect at its level in the game. The `sfx-effects` server in `.claude/launch.json` serves it, and it's published as a private artifact.
4. The game's player is in `src/client/Sfx`. All 30 banks were uploaded at the developer's yes on 2026-11-08 (`tools/sfx_upload.py`), again at lower sample rates on 2026-11-14, and the eleven one-shot banks once more, repacked, on 2026-11-21; `out/banks-48k-uploaded-2026-11-08/` and `out/banks-families-uploaded-2026-11-14/` keep the earlier ones with the tables that play them. A bank whose render changes goes silent until it's uploaded again, and meanwhile plays in Studio from its content folder (`python tools/sfx_local.py on`).

```bash
.cache/audio/venv/Scripts/python.exe -I prototypes/sfx/build_banks.py
```

The wiki's [sound-effects](../../wiki/systems/sound-effects.md#in-the-game-built) page has what plays when, the levels and the checks.

## The bite

The first round built it two ways: scripted, and with foley (the crunch, chewing and tearing from CC0 recordings). The developer preferred scripted, but said its tear "doesnt sound much like a bite or a crunch or flesh really" (2026-11-07). So the fight bites now come three ways, all made by code:

- **Before:** the first scripted bite, unchanged.
- **Crunchy:** rebuilt crunch, squelch and tear, bone leading.
- **Meaty:** the same layers, with wet flesh leading.

The school of fish stays as it was, which the developer said works.

Those still "dont really sound like bites yet" (2026-11-07). So the page now leads with single bites, half a second each with nothing around them, made six ways (`single_bites.py`):
- **Apple, recorded:** a real apple bite, the one recording that plays, as a reference point.
- **Apple, traced:** the same bite made by code from its measured shape (`trace.py`), to show what tracing keeps.
- **Crunchy** and **Meaty:** a shark's bite built from traces of the celery, sponge and carcass recordings, with the jaw thud and thump from `bite_test.py`. Each comes at a mid-size shark's pitch and a great white's.

The design is on the wiki's [sound-effects](../../wiki/systems/sound-effects.md) page. The research and the list of every sound the game needs are in [Sound effects for Shark Evolution](../../reports/Sound%20effects%20for%20Shark%20Evolution.md). The bite prototype itself isn't in the game, and none of its files has been uploaded; the game's banks are covered above. Uploads follow the rules in [AGENTS.md](../../AGENTS.md#uploading-to-roblox).

## Running it

From the repository root, with the music prototype's audio venv (see [prototypes/music](../music/README.md)), and with the music rendered, since the page plays Open Water under the bites:

```bash
python prototypes/sfx/fetch_sources.py
.cache/audio/venv/Scripts/python.exe -I prototypes/sfx/bite_test.py
```

`fetch_sources.py` downloads the eight recordings (8.2 MB) into `.cache/audio/sfx/freesound/` and checks each against its SHA-256. A render takes about 22 s and gives the same files every time. Output goes to `out/bite/`, which git ignores: an MP3 and a WAV of each clip, two music excerpts, `bites.json` for the page and a local copy of the page. The `bite-test` server in `.claude/launch.json` serves it.

| File | What it does |
|---|---|
| `sfxkit.py` | The building blocks (moving filters, sine modes, bubbles, sweeps, grains) and the measurements that stand in for ears: loudness of the loudest 400 ms, loss through a phone speaker, energy at 2-5 kHz, true peak, attack |
| `bite_test.py` | The bite's layers (the first ones and the rebuilt `crunch_bone`, `squelch` and `tear_flesh`), the versions, the three clips, the mix and the page's data. It renders the single bites too |
| `single_bites.py` | The six single bites, levelled by their loudest 50 ms. `python single_bites.py` renders only these, into `out/single/` |
| `fxspec.py` | What an effect is (`Effect`), the reference levels, `loopify`, and the checks every take passes |
| `fx_bite.py`, `fx_hunted.py`, `fx_body.py`, `fx_world.py`, `fx_ui.py` | The game's 128 effects, by family |
| `build_banks.py` | Renders, checks and packs every effect into banks, and writes the game's `SfxBank.luau` and the listening page's files |
| `effects.html` | The listening page for every effect |
| `trace.py` | Tracing: a recording measured in 22 bands every fraction of a millisecond, its background removed, played back on new noise, movable in pitch, speed and brightness. `distance` says how close two sounds are |
| `foley.py` | Finds usable hits in long recordings by measurement. `python foley.py <id>` prints and plots one. The rebuilt layers were shaped by comparing against what it picks |
| `fetch_sources.py` | The recordings, their pages and hashes |
| `bite_test.html` | The listening page: each version, or all in a row, with or without the music under them |

## Recordings

All from [Freesound](https://freesound.org), under Creative Commons 0 (checked on each page 2026-11-07), fetched as Freesound's preview MP3s. No credit is required; it's given here as a courtesy.

| Freesound id | Recordist | What it is | Used for |
|---|---|---|---|
| 571927 | feathericci | Celery chomp | The first foley crunch; traced for the single bites' crack |
| 275015 | wadaltmon | An apple bite | Under the first foley crunch; the single bites' reference, and traced for their crunch |
| 575332 | breadparticles | Squishing a wet sponge in a bowl | Squish and chewing; traced for the single bites' squish |
| 234236 | ProductionNow | Tearing apart a chicken carcass | The first foley tear; traced for the meaty single bite |
| 124391, 435357, 174943, 757120 | alienistcog, Yin_Yang_Jake007, ABouch, harrisonlace | More celery: biting, crunching, frozen | Downloaded. The picker preferred 571927, so the bites don't use these yet |

## Mixing with no ears

As with the music, numbers stand in for listening, and passing them only shows there's no technical fault. Three faults in the first render were caught this way:
- The low thump, soft-clipped, fanned into a sweeping comb of harmonics that would read as a zap.
- Most of the weight sat under 300 Hz, so a phone would have lost 3.6-6.8 LU of it.
- The gulp's falling tone and its bubble beat into a flutter.

The developer judges the rest on a phone.

When the developer said the scripted tear didn't sound like flesh, plotting its layers beside the recordings showed why:

| Layer | The real recording | The first scripted version |
|---|---|---|
| Crunch | Sparse separate cracks | A steady crackle |
| Squish | Broadband flicker | Bubble tones |
| Tear | Fibre snaps at 1-8 kHz | A low rasp |

So comparing a sound's spectrogram, spectrum and envelope with a real recording of the thing is the best stand-in for ears found so far.

Matching a recording's outline still wasn't enough for a bite, so `trace.py` keeps its detail instead. Measuring peaks also showed that levelling the fights by their loudest 400 ms had been costing the crunch its edge. A crunch's cracks sit 20–30 dB over that, and each layer's spikes were shaved to 14 dB over it, so the rebuilt crunch lost about 10 dB off its cracks. The single bites are levelled by their loudest 50 ms (`sfxkit.burst_max`), where the gap is 10–21 dB, and nothing shaves them.
