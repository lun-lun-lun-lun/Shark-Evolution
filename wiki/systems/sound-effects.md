---
title: Sound effects
status: built
code: [src/client/Sfx/Sfx.luau, src/client/Sfx/SfxConfig.luau, src/client/Sfx/EatSounds.luau, src/client/Sfx/SharkSounds.luau, src/client/Sfx/WorldSounds.luau, src/shared/Sfx/SfxBank.luau, src/shared/Sfx/SfxIds.luau, prototypes/sfx/build_banks.py, prototypes/sfx/fxspec.py, prototypes/sfx/fx_bite.py, prototypes/sfx/fx_hunted.py, prototypes/sfx/fx_body.py, prototypes/sfx/fx_world.py, prototypes/sfx/fx_ui.py, prototypes/sfx/sfxkit.py, prototypes/sfx/trace.py, prototypes/sfx/bite_test.py, prototypes/sfx/single_bites.py, prototypes/sfx/foley.py, prototypes/sfx/fetch_sources.py, tools/sfx_local.py, tools/sfx_playtest.py, tools/sfx_upload.py]
decisions: [D14]
related: [eating-and-bites, music, ui, water, hunters, people]
last_verified: 2026-11-21 (the one-shots' layout of that day: tools/sfx_playtest.py 11 of 11 in Test1, in Studio, from local copies and then from the uploads, all 30 banks loading by id at their built lengths; not listened to, and not on a phone)
---

# Sound effects

## Summary

Every sound that isn't music: bites, eating, swimming, the surface, creatures, places and the HUD. Since 2026-11-07 the game has 128 effects, all made by code, packed into 30 audio files (banks), and a sound player that plays each on its event ([In the game](#in-the-game-built)). All 30 went up to Roblox on 2026-11-08, at the developer's "Yes, upload all", and every one passed Roblox's review, so the effects play wherever the game's scripts are current ([Uploads](#uploads-built)). They went up again at lower sample rates on 2026-11-14, and on 2026-11-21 the one-shots were packed another way, a tenth of a second apart with the sounds that never stop playing in three small banks of their own, so that ordinary play keeps about 6 MB less audio decoded by the builder's arithmetic; their eleven banks went up once more, at the developer's "upload all, install, publish", and Roblox approved each. The research and the full list of sounds, with a trigger and a recipe for each, are in [Sound effects for Shark Evolution](../../reports/Sound%20effects%20for%20Shark%20Evolution.md) (2026-11-07). The first prototype, `prototypes/sfx/`, builds the bite for the developer to judge on a phone. They preferred it scripted to foley, but said its tear didn't sound like a bite, a crunch or flesh, so the tear was rebuilt two ways, crunchy and meaty. Those didn't sound like bites yet either. The page now leads with single bites made other ways: two real recordings as reference points, and bites traced from recordings by code. The developer: "Sounds good enough. All the new ones work. Make the rest of the sound effects and put them ingame."

## Spec

### Rules for every effect [proposed]

- **The player's own actions sound on their own client, on the animation's frame.** Players notice sound about 45 ms early or 125 ms late, and the network adds 150-300 ms, so a sound that waits for the server is always late. Sounds that report a server decision with no frame of their own (growth added, cash) may wait for it.
- **A hit is layers:** a fast transient, a body, low weight and a short tail. Weight sits in harmonics a phone can play (above about 300 Hz), not in sub-bass.
- **Pitch by size.** Each layer shifts `4 - 3.7 * log2(length / 7.9)` semitones, where length is the shark's in studs: +4 for a starter lemon shark, about -4 for a great white, about -8 at XXL (`bite_test.Size.semitones`). Bigger sounds also last longer, by the square root of the pitch drop (`Size.stretch`).
- **Frequent sounds vary; signature sounds don't.** Anything that plays more than once a second varies by up to ±1.5 semitones and ±1.5 dB (`school` in `bite_test.py`), and needs several takes of each layer.
- **Eating plays no pitched notes** [decided] (the user, 2026-11-07, on [music](music.md#eating-decided)). Tier-ups and death belong to the music's stings, so effects add no second fanfare.
- **Celebrate deeds, not spending.** No jingle on a purchase.
- **People are never given voices** (no screams), and nothing about a bite on an avatar is realistic: Roblox's maturity rules count screams as fear content and graphic dismemberment as Restricted.
- **Uploads follow [AGENTS.md](../../AGENTS.md#uploading-to-roblox):** one file at a time, after the developer has heard it and said yes to that upload, with headroom, and Roblox's own catalogue sounds wherever they fit.

### Where sounds come from [proposed]

- **Code:** `sfxkit.py` has filters whose centre moves every sample, decaying sine modes, bubbles after van den Doel (Minnaert frequency, rise factor 0.1), pitch sweeps and grains scattered in time.
- **Traced from recordings:** `trace.py` measures a recording's shape and plays it back from noise, so the sound is made by code but keeps the recording's detail. See [Single bites and tracing](#single-bites-and-tracing-prototype).
- **CC0 recordings:** Freesound sounds under Creative Commons 0, fetched by `fetch_sources.py` into `.cache/audio/sfx/freesound/`. Each file is checked by its SHA-256 and listed with its page. The developer approves each download.
- **Roblox's catalogue:** over 100,000 Pro Sound Effects sounds that play by ID with no upload, for engines, gulls and splashes.
- **Generators:** skipped for now. The developer chose to compare the scripted and foley bites first (2026-11-07).

### The bite prototype [prototype]

`bite_test.py` renders three clips, each fight in every version, timed to [eating-and-bites](eating-and-bites.md) and [animation](animation.md):

- **A fight bite:** snap at 0.08 s, hold and thrash from 0.12 to 0.95 s, the tear at 0.95 s, the throw 0.02 s after it, and the gulp at 1.45 s. A starter bites a barracuda, and a great white (7.9 × 4.5 studs) bites a sunfish.
- **A school of five:** each fish is a slurp, then a snap 0.11 s later, a small crunch and a gulp at 0.3 s. Fish are 0.38-0.45 s apart.

The layers:

| Layer | Made of | Level (`FIGHT_LEVELS`, LUFS) |
|---|---|---|
| Jaw snap | Two tooth clicks 22-34 ms apart (modes at 1,300 and 1,080 Hz × size, 4-10 ms), over a knock falling 230 → 160 Hz | -18 |
| Clamp | A thud falling 160 → 110 Hz with its 2nd and 3rd harmonics, and a puff of noise | -26 |
| Thrash | Noise low-passed at 1.2 kHz, pulsing with the head's 4.2 whips a second, bubbles on each whip, and a chew on every second whip. It eases in at 14/s and out at 7/s | -25 |
| Rip | A stick-slip train of 70 → 200 impulses a second through a band rising 300 → 900 Hz, over 0.22 s | -22 |
| Crunch | A: 75 tiny cracks (1.5-6 ms) through resonances at 0.9-3.4 kHz over 0.15 s, a 430 Hz thock and a squish. B: celery, an apple bite and a wet sponge from the recordings | -16 |
| Whoomph | A thump falling 95 → 60 Hz with its 2nd to 4th harmonics. Soft clipping was tried and read as a zap | -21 |
| Pop | A sine falling 900 → 300 Hz and an 800 Hz bubble, 0.16 s after the tear | -27 |
| Throw | A noise band sweeping 1.4 kHz → 350 Hz over 0.4 s | -27 |
| Gulp | A throat click, a sine falling 400 → 150 Hz, then a 300 Hz bubble damped 2.5× once the fall has faded (overlapping, they beat) | -21 |

The school's levels (`SCHOOL_LEVELS`) are slurp -31, snap -21, crunch -29 and gulp -23.

Each layer is set to its level, then its spikes are shaved to 14 dB over it (`MAX_CREST_DB`). The clip is then set to its target, its loudest 400 ms: `FIGHT_LUFS` -17.5, the great white 1 LU louder, and `SCHOOL_LUFS` -25. A limiter holds peaks at -1.5 dB, and the level is set again until it lands within 0.15 LU, so the two versions are equally loud. Recordings are pitched to 0.8 × size, high-passed at 150 Hz and low-passed at 3-5.5 kHz to sit underwater. `foley.py` picks them by measurement: an onset well above the noise before it, a fast attack, no steady pitch.

### The rebuilt tear [prototype]

The developer, 2026-11-07: "i prefer scripted. But it also doesnt sound much like a bite or a crunch or flesh really. Thats okay for the school but not the tearing." Plotted next to the CC0 recordings, the first layers were dense, dark and ringing:
- **Crunch:** a steady crackle near 1 kHz.
- **Squish:** clean bubble tones.
- **Rip:** a low resonant rasp at 200–1,000 Hz.

The real ones are sparse, sharp and broadband. The rebuilt layers (`bite_test.py`) follow them:

| Layer | Real recording | Rebuilt as |
|---|---|---|
| `crunch_bone` | Celery breaks in 2–3 separate cracks reaching past 10 kHz, each gone in about 15 ms, with near-silence between | 2–4 fractures 18–55 ms apart, each weaker than the last. A fracture is a tick under 1 ms, a noisy body dying in 3–7 ms (high-passed at 700 Hz), a hollow ring at 1.1–1.6 kHz, a noise thock at 320–480 Hz and 2–6 micro-cracks in its tail, all low-passed at 8 kHz. A 400 Hz sine thock was tried and rang like a woodblock |
| `squelch` | A sponge squish is nearly flat from 100 Hz to 10 kHz and flickers every few milliseconds as it decays | A smack, then noise from 150 Hz to 10 kHz that flickers about 130 times a second (each pop 1.5–4 ms, with deep dips between) and dies over 60 ms, over a low slosh under 300 Hz at 0.3 of its level |
| `tear_flesh` | A carcass tear is a 1–8 kHz hiss full of separate fibre snaps every 10–30 ms, with almost nothing under 1 kHz | Fibre snaps coming faster as the chunk gives (30 → 120 a second), 40% in pairs and 15% in threes, some much louder (lognormal, σ 0.8), high-passed at 900 Hz. A hiss at 1–7 kHz swells, holds and drops. A squelch under it is high-passed at 700 Hz |

Both new versions also tell the bite in the order it happens (`Version.rip_at`, `crunch_at`, `pop_at`, `sink`):
- a squelch as the teeth sink in, at 0.095 s;
- a short squelch for each chew in the thrash;
- the rip starting 0.2 s before the tear;
- the crack 0.01 s before it, and the chunk's pop 0.03 s after.

The first bite put the rip, crunch and pop on the tear and after it. In the game the client knows how long the thrash lasts from the size gap, so it can start the rip on its own clock and keep it going until `TORE` arrives.

The two balances:
- **Crunchy** (`crunchy_bite`): bone leads. The cracks, with a squelch 8 dB under them. The rip is at -20 LUFS.
- **Meaty** (`meaty_bite`): flesh leads. A 0.2 s squelch, with two cracks 5 dB under it. The crunch is at -15.5, the rip at -19 with its wet layer 6 dB down (not 10), and the sink at -22.

The school and "before", the first scripted bite, are unchanged. The foley version is no longer rendered. Its code (`Foley`) stays, for comparing layers with the recordings.

### Single bites and tracing [prototype]

The developer, 2026-11-07, after hearing crunchy and meaty: "They dont really sound like bites yet". A fight also buries the bite under thrashing, a throw and a gulp. So `single_bites.py` makes one bite at a time, about half a second each, six different ways. All are at a mid-size shark's pitch (`MID`, about 16.7 studs, where the size rule shifts nothing), and none has the sea's muffling.

**Tracing** (`trace.py`) is new:
1. `analyse` splits a recording into 22 third-octave bands from 90 Hz to 18 kHz. It follows each band's level, smoothed over about one cycle of the band's width: 0.3 ms at the top, 25 ms at the bottom.
2. It subtracts twice each band's background (the level the band sits at a fifth of the time, over the recording's first 30 s).
3. It notes each sharp onset and how tall its first millisecond is above 1.5 kHz.
4. `render` plays the levels back on fresh band-passed noise. It can move every band by `ratio`, slow the levels by `stretch` and tilt the brightness by `tilt`.
5. A tick restores each crack's edge, since a band's level can't rise faster than its filter rings up.

No sample of the recording is in the result, the room hiss stays behind, and each render is a new take. Filtering forwards and back put up to 12 ms of a crack's low end before it, so each band takes the lower of that and a forward-only level moved half its filter's delay earlier.

Against its own recording, a render comes out 2.7–4.6 dB apart in `trace.distance`: each band's level over 5 ms frames, within 50 dB of the loudest. Two renders of one trace come out 3.3–4.2 dB apart, and noise 18–32. The apple's attack rises in 1.4 ms traced against 0.2 ms recorded; the celery's, sponge's and carcass's match within 0.6 ms.

| Single bite | What it is |
|---|---|
| Apple, recorded | wadaltmon's apple bite (275015, 0.12–0.74 s), the recording itself, as a reference |
| Apple, traced | the same bite traced, to show what tracing keeps |
| Crunchy | `clamp`; a traced celery crack (571927 at 11.383 s) as the teeth break in; a traced sponge squish 4 ms later; the apple traced at 1/0.6 of its speed from 0.03 s (`SPEED`); `whoomph` on the apple's loudest crack |
| Meaty | `clamp` and `whoomph`; a traced squish at 0.003 s as the teeth sink in; the chicken carcass's ripping (234236 at 11.35 s) traced at 0.85 of its length from 0.07 s; a traced celery crack inside it at 0.12 s for bone |
| Crunchy, great white / Meaty, great white | the same from a great white: 4 semitones lower, 12% slower |

Each layer is set by its loudest 50 ms against the lead layer (`LEVELS`):
- **Crunchy:** crunch 0, crack -2, squish -10, clamp -10, whoomph -8.
- **Meaty:** tear 0, sink -3, bone -8, clamp -10, whoomph -8.

Nothing shaves the peaks. Each bite is set to -20 at its loudest 50 ms (`TARGET`, K-weighted like LUFS, `sfxkit.burst_max`), under a limiter at -2 dB (`CEILING_DB`).

The fights are levelled by their loudest 400 ms, which reads a crunch's sparse cracks 20–30 dB under their peaks. Each fight layer's spikes are then shaved to 14 dB over that level (`MAX_CREST_DB`):
- The rebuilt `crunch_bone` sits 23.6 dB over, so it lost about 10 dB off its cracks.
- A celery crack sits 30 dB over and would lose 16.
- Over 50 ms the gap is 10–21 dB.

Those cuts may be part of why the rebuilt crunches didn't sound like crunches. So were the 8 kHz low-pass and the starter's +4 semitones, both of which take the edge off. The single bites have none of the three.

The listening page (`bite_test.html`, published as a private artifact) plays the single bites first, each on its own or all in a row. Under them are the fights, each version on its own or all in a row, over Open Water's swim or charge mix played 4 dB under its rendered level (`MUSIC_GAIN_DB`). That puts calm music at about -27 LUFS and fight music at about -19.

### In the game [built]

On the developer's "Make the rest of the sound effects and put them ingame" (2026-11-07), every built event in the report's tables got its effect: 128 in all. The report's silent rows stay silent. Planned mechanics, and the beds for each place, wait until their pages and the bay's map are in the game.

**The effects** are recipes in five family modules. Each lists `fxspec.Effect`s: a key, a `make(rng, take)`, takes, a level, and voices, gap, space, reach, loop and sized flags.

| Module | Keys | What |
|---|---|---|
| `fx_bite.py` | 27 | `bite.*`: snap, slurp, gulps (whole, big, dry for people, gel for jellies), needs, hold, thrash/tow/towed loops, a tear per material (`bite.tear.flesh` and `.meat` are the approved single bites, plus whale, shell, squid, person, wood, cage, hull, alu, giant), pop, whoosh, nicks, a person's burst |
| `fx_hunted.py` | 17 | `bone.*` (land, ring, engine) and `hunted.*`: charge, grip, struggle loop, tore, hurt, low health, hungry, respawn, the barracuda's flick and dart, both subs' propeller loops, the attack sub's ping (F#, apart from the music's notes), a sub's ram |
| `fx_body.py` | 22 | `body.*`: rush loops (slow, fast), stride, turn, U-turn, boost, boost out, roll, leap, air loop, dive, belly flop, whump, droplets, wake and fizz loops, going under, surfacing, landing, hop, slap, splash |
| `fx_world.py` | 27 | `world.*`: school loop, scatters (fish, people, gulls), flee, orca, cachalot, whale, giant, Cthulhu asleep, crabs, diver, outboard, cage creak, helicopter, jet, airliner, ship, electric, mine chain, rogue wave, two beds (under and above the water) and three sprinkles over the underwater bed |
| `fx_ui.py` | 35 | `ui.*`: hover, press, tap, hold and its clack, drag lift/over/drop/swish, window open/close/pull, card, yes, cancel, refuse, slot, sonar and echo, chum, flare, ready, catch, alerts, quest ticks and completion, coins, spend, switches, notch. Every pitched note is from G major pentatonic (G, A, B, D, E) |

Levels are each effect's loudest 50 ms as the game plays it at full volume. The tear and single bites sit at -20, the loudest in the game, and the hover tick and bones at -44 to -46 (the reference table is in `fxspec.py`). An effect's takes keep their own differences (a recipe's ±1.5 dB) around its level. Effects marked `sized` are rendered at a mid-size shark (16.7 studs) and pitched at runtime. Five agents built the families from the report's recipes, each checked by `fxspec.check`:
- a one-shot starts within 5 ms and ends in silence;
- a one-shot is at most 4 s long;
- a loop runs 1–8 s and joins without a step;
- phone loss is at most 3 LU.

None was heard before going in.

**The banks.** `build_banks.py` renders every take and stores it at -6 dBTP, AGENTS.md's headroom for uploads. It packs the one-shots into banks of at most `BANK_SECONDS` 30 s, with `GAP` 0.1 s of silence before a bank's first take and after each of its takes: first the ones ordinary play never stops playing, in small banks of their own (`GROUPS`), then what's left of each family (The one-shots' layout, below; until 2026-11-21 it was each family's one-shots together, 0.3 s apart). Each loop gets a file of its own, because Roblox's `LoopRegion` has been reported to misbehave and a looped file doesn't. The files are Ogg Vorbis, which keeps every sample where it was put (an MP3's encoder delay would shift the takes), and are written in 4,096-sample blocks, since libsndfile's Vorbis encoder overflows its stack on Windows given seconds at once. A bank that's already built keeps the file it has (below). Out come:
- 30 files, 264.6 s in all, 1.5 MB, in `prototypes/sfx/out/banks/` (317 s and about 2 MB until 2026-11-21);
- `src/shared/Sfx/SfxBank.luau` (generated: never edit it), with each effect's bank, each take's start, length and the `Volume` that lands it at its level, and each bank's file and hash;
- the listening page's files (`effects.html`, published as a private artifact, each effect at its level in the game).

**Ids.** `src/shared/Sfx/SfxIds.luau` holds each bank's uploaded id with the hash it was uploaded from; `tools/sfx_upload.py` writes it. The game plays an id only while its hash matches SfxBank's, so a stale upload never plays the wrong stretch of a newer bank. A bank whose render changes is silent until it's uploaded again, except in Studio with Workspace's `SfxLocal` on, which plays every bank from `rbxasset://sounds/<file>`, where `tools/sfx_local.py on` copies them. A silent bank warns once in Studio.

**The player** (`src/client/Sfx/Sfx.luau`, tunables in `SfxConfig`):
- `Sfx.play(key, at?, size?, gain?, semitones?)` plays a take as a `PlaybackRegion` of its bank. It never picks the same take twice running. An effect with 4 or more takes is also nudged up to `JITTER_SEMITONES` 0.5 either way.
- It skips a start within the effect's `gap` of the last, and past its `reach` from the camera when given a place.
- It holds an effect to its `voices`, cutting its oldest. Pools hold `VOICES_2D` 8 and `VOICES_3D` 10 voices per bank.
- With `at`, anything but the interface plays in the world: on an Attachment under Terrain, `InverseTapered` from `ROLLOFF_MIN` 8 studs to the effect's reach. That's how another shark's snap or tear is the same effect as yours.
- `sized` effects play at `SIZE_SEMITONES - SIZE_PER_DOUBLING * log2(length / SIZE_LENGTH)` semitones by `PlaybackSpeed` (4, 3.7 and 7.9).
- Loops (`Sfx.loop`, `Sfx.setLoop`) are asked for a level every frame. They ease there at `LOOP_EASE` 8 a second and stop playing when silent. A level within `LOOP_SETTLED` 0.001 of what's asked is given it, so a loop holding steady stops changing, and its Sound's `Volume` and `PlaybackSpeed` and its Attachment's place are written only when they change (since 2026-11-21; each was written every frame). The camera is asked where it is once a frame, and only if a loop in the world has a place.
- Sound groups: `Effects` and `Interface`, set from Settings, and `Above` inside Effects. `Above` (gulls, helicopter, jets, wind, the air bed) drops to `ABOVE_UNDER_GAIN` 0.2 with its equaliser's mid at -12 dB and high at -30 dB while the camera is under water.
- In Studio it counts each effect it plays as an attribute on `SoundService.SharkSfxVoices`, for `tools/sfx_playtest.py`.

**What plays when:**
- **Eating, biting, being bitten** (`EatSounds`, called from `Eating` and `CarcassLooks`):
  - The snap lands half way through the bite move (0.21 s × its `moveScale`), when the teeth meet. It plays for other sharks' bites too, where they are.
  - A slurp plays per sucked fish. A gulp plays as each copy reaches the mouth, softer for a sucked one; the big swallow is for prey at least 0.45 of the shark's length.
  - The hold plays as the jaws close for a fight, and the thrash and tow loops run from the fight's own numbers. With the jaws free they're told to ease out once, not every frame (since 2026-11-21).
  - On `TORE` come the material's tear, the pop and the whoosh. Another shark's tear plays at the wound, from the chunk coming off.
  - Also: nicks (hull materials ring), needs, finished (a person bursts), and `HUNTER_KILLED`.
  - Being gripped plays the grip (or the ram, by a sub) and the struggle loop; `GRIP_TORE` plays the tore and the hurt.
  - A loose bone landing plays its knock (a vehicle's engine clanks), and each bare ring knocks as the cascade comes apart, softer each time.
  - A fighter charging plays its rush.
  - The material comes from the species: `EatSounds.material`.
- **The shark** (`SharkSounds`, read off `SharkController.state` each frame):
  - the rush loops by speed, the wake near the surface and the fizz deep and fast;
  - a stride swish on each tail beat, turns, U-turns, the boost and its running out (the roll from `SharkLooks`, for any shark);
  - leaving the water, and coming back in as a dive (steep), a belly flop (flat) or a splash, with a whump when fast and droplets after;
  - the beach: landing, hops and slaps, and back into the water;
  - hunger beginning, growth reaching 0 from above it, and arriving after a teleport over 100 studs. The shark's `Hungry` and `Growth` attributes are read when the server changes one and when the shark is first seen (since 2026-11-21; they were read every frame), and its model is asked of the engine when its root changes.
- **The camera** (`SharkSounds`) crossing the surface, with 0.5 studs of give either way, plays going under or surfacing. It switches the beds and the `Above` group, and scatters the bed's sprinkles: a bubble every 1.5–4 s, crackle every 4–9 s, a far knock every 10–25 s.
- **The sea's height is worked out only where a sound could turn on it [built 2026-11-21].** A frame used to work out every wave over the camera, for the crossing, and again over the shark, for the wake and the bubble trail. `SwimStep.surfaceFloor` is the lowest the surface can be anywhere, whatever the waves are doing (the movement uses it the same way): a camera deeper than that by the crossing's give is under the water for certain, and a shark deeper than the wake's reach (0.6 of its length) and the bubble trail's (5 of its body's height) is too deep for one and deep enough for the other. So down in the sea, which is most of a session, a frame works out no waves; near the top each is worked out where it is, as before, since the two are in different places and one reading for both would move the crossing's sound.
- **The world** (`WorldSounds`), from `SchoolView.near()` every `SCAN` 0.25 s:
  - the nearest of each kind gets its loop: small-fish schools, boats, the helicopter, ships, eels and volt jellies, Cthulhu;
  - or its calls now and then: orca, cachalot, Moby, giants, crabs (and their rasp within 15 studs), divers, the cage boat, mines, jets, airliners.
  - Hunters: the nearest mini-sub's propeller (4 semitones up while it charges) and attack sub's hum and ping every 5–8 s, and a stalking barracuda's flicks and its dart. A charge is told from the hunter's speed against yours, since the server keeps hunters' states. They're heard only within 120 studs, so nothing announces a spawn.
  - Schools scattering (`FishLooks.onScatter`) and a rogue wave peaking within 60 studs in 2–3 s (`Rogue.nextNear`).
  - **A scan never works out where a school's fish are [built 2026-11-21].** A school that's being drawn has that already (`SchoolView.fresh`: positions worked out within the last few frames), and the nearest living one is found from it. One that isn't drawn (behind the camera, or past the fish budget) is taken to be where the nearest of its first `UNDRAWN_LOOKS` 5 living fish is, each worked out alone at every scan (`CalmSchool.fish`): for a boat, an eel or a chain of mines that is the creature itself, and a pair of whales 200 studs apart is heard from the nearer. That goes for a school that was drawn and has left the view as well: its kept positions are where its fish were, and a loop left on them was heard from a place the thing had gone from (so it was before the pass too: a helicopter looked at once was still heard 40 s later from where it had been). (As first built it was the school's path point, `CalmSchool.anchor`; a lone creature keeps a place up to 1.3 times its spread and some of its wander from that, so a boat's loop sat 12 studs from the boat on average and an eel's crackle 8 from the eel, enough to sound or silence one at the edge of its reach: found by review the same day.) Until then a scan worked out every such school's fish the first time it met it, which was the spike in this system's frame (a p95 of 0.05 to 0.14 ms against a mean of 0.01 to 0.04, PC, interpreted), and then went on using where they were that once for as long as the school stayed undrawn; now an undrawn school's sound follows it. A school with none of its fish alive has no sound.
  - **Most frames ask the engine nothing** (since 2026-11-21): where the camera and the shark are is read at each scan, which is also when the loops are told where to be (they were told every frame, the same thing each time between scans); hunters are followed every frame only while one is drawn; a rogue wave is asked after twice a second.
- **The HUD:**
  - `Press` (hover, press and tap unless the handler is `quiet`, hold fill and clack, drag, drop).
  - `Windows` (open, close, pull). The rebuild's close and instant reopening are silent.
  - `Popups` (card, yes, cancel) and `Hotbar` (slot, refuse, sonar with one echo per school found up to five, chum, flare, catch, ready).
  - `Alerts` play when shown: info pings, warn knocks unless a refusal just sounded, the Field Guide's tine. Good, gold, danger and growth alerts are silent.
  - `Quests` (tick, done, complete, dropped) and `Rail`: earned cash lands 2–6 coins along the counter's Cubic Out roll, then a warm pair; spent cash makes one thup.
  - `Panes`: refusals, the bought clack, sell rows' and switches' ticks, slider notches, and two new sliders in Settings, sound effects and interface sounds, 0–100% in tenths, kept only while playing like the rest of Settings.

Place1 gets the scripts through `game.py`, which now mounts `Shared.Sfx`; new scripts still come in through a small Rojo project ([map](map.md#the-game-on-the-map-decided-for-the-prototype)). A place plays the uploads once its copy of `SfxIds` is current. Place1 got them through `game.py` and was saved with them (2026-11-08), and `tools/sfx_playtest.py` passed 11 of 11 there, from 18 uploaded files. The Shark Playtest place got the game's current scripts through `game_scripts.py` (Studio lets the tools add new scripts again) and was published as version 8 (2026-11-08). The sound playtest passed 11 of 11 there first, from 17 uploaded files. That place has no `PartMeshes` or `HunterMeshes`, so its bitten creatures stay whole rather than tearing to the bone.

- **A bank that's silent leaves memory [2026-11-14].** Roblox decodes a bank whole while any Sound has its id, about 63 KB a second of audio, and lets it go when the last such Sound is destroyed (measured in Studio: four banks, 70 s, were 4.4 MB loaded, and 3.3 MB came back within 6 s; all 30 are 20 to 27 MB, [measurements](testing-and-performance.md#measurements)). So a bank's voices are destroyed once none has played for `SfxConfig.VOICE_IDLE` 60 s, and a loop's Sound once it has been silent for `LOOP_IDLE` 45 s (`VOICE_IDLE_TIGHT` 15 and `LOOP_IDLE_TIGHT` 10 while memory is tight, `Quality.tight`), looked at every `IDLE_CHECK` 5 s. The next effect from that bank makes a voice again; its file is still in the client's disk cache from the preload at the start, which loads nothing into memory by itself. Until then every bank a session had ever played stayed decoded. Not heard on a phone: whether the first effect after a bank comes back is late.

- **Each bank at the sample rate its sound needs [built 2026-11-14].** Roblox holds a bank in memory as 16-bit samples at the file's own rate and channels for as long as any Sound has it (measured in Studio: 92 KB a second at 48 kHz mono, 52 at 24, 191 in stereo, [measurements](testing-and-performance.md#measurements)), so the builder writes each bank no finer than its sound needs (`build_banks.py`): at `RATE_LOW` 24 kHz where less than `RATE_LOW_DB` −38 dB of its energy lies above 12 kHz, which that rate can't hold; at 48 kHz where more than `RATE_FULL_DB` −25 dB of it lies above 16 kHz (only `body2`, the brightest); and at `RATE_MID` 32 kHz otherwise. Everything is rendered, checked and levelled at 48 kHz as before, and only the file is written at the bank's rate, so every take is where it was (`SfxBank.luau` changed only in its files' names, hashes and the new `rate`). A loop is resampled with its own other end wrapped round it and then cut back (`LOOP_WRAP`), so its seam stays a seam: each loop's step across its loop point is under its own 99.9th-percentile step, as before. 17 banks are at 24 kHz, 12 at 32 and 1 at 48: 19.1 MB with every bank loaded, where 48 kHz was 30.5, and Studio read +19.4 MB for all 30. (As the one-shots are packed since 2026-11-21, below: 16 at 24 kHz, 13 at 32 and 1 at 48, `surface1`; 15.6 MB by the same arithmetic, not read in Studio.) True peaks are −6.07 to −5.42 dBTP (resampling moves a peak a little).

- **What the preload at the start holds [found 2026-11-21, from the code and the readings above; nothing new measured].** `Sfx.start` asks `ContentProvider:PreloadAsync` for all 30 banks' ids, on its own thread. That fetches the files (1.6 MB of Ogg as built) and holds no decoded audio. The readings of 2026-11-14 say so: they were taken in Test1 with the game running, so after this preload, and making a Sound for each of four banks still added 4.4 MB to the `Sounds` tag, and one for each of the 30 added 19.4 MB, the whole of their decoded size (the builder's sum is 19.1); had the preload left the banks decoded, the Sounds would have added nothing. And 18.1 MB came back within 6 s of those Sounds being destroyed, with the preload long over. So a bank's audio is decoded while a Sound with its id exists, which is what the idle trim above goes by, and the preload is left as it is: it keeps a bank's first sound from waiting on the network. Not known: whether a phone keeps the fetched files in memory or on disk (1.6 MB at the most), and both readings were Studio's on a PC.

- **The one-shots' layout [built and uploaded 2026-11-21].** Packed by family alone, 0.3 s apart, as they were until then, two things kept memory that nothing was playing:
  - **The silence.** 0.3 s before a bank's first take and after each of its takes (253 takes in 11 banks) was 79 s of the one-shot banks' 239 s, and it's decoded like any other second.
  - **Where the busy sounds were.** A bank leaves memory when none of its sounds has played for a minute (`VOICE_IDLE`), but the few effects that never stop playing were spread over the biggest banks, so those never went idle: the tail beat, turns and boosts were in `body1` with the leaps and dives; the bubble sprinkle was in `world3` with the jet, the airliner and the mine's chain; the snap, slurp and gulps were in `bite1` with seven of the tears; the scatters were in `world1` with the orca's and the cachalot's calls.

  So the builder packs the same takes another way (proposed that day as `build_banks.py --hot`; the developer, asked which uploads to make: "upload all, install, publish"):
  - `GAP` 0.1 s of silence before a bank's first take and after each of its takes;
  - three small banks of the sounds ordinary play never stops playing (`GROUPS`), each at the rate its own sound needs: `hot1` (the tail beat, turn, boost and boost running out; the snap, slurp, two gulps and the hold; the two scatters), `bed1` (the three sprinkles over the underwater bed) and `surface1` (going under, surfacing and the splash back in);
  - the families keep the rest: `bite1` (the dry and the jelly gulp, needs, every tear, the pop, the whoosh and the nick), `bite2` (a hull's nick and a person's burst), `hunted1` (all of its family, the sub's ram with it), `body1` (the U-turn, roll, leap, dive, belly flop, whump and droplets, and the beach's landing, hop and slap), `world1` (the people's and the gulls' scatters, the orca, the cachalot and the whale), `world2` (the giant, the crabs, the diver, the cage's creak and the jet), `world3` (the airliner, the mine's chain and the rogue wave) and `ui1`.

  The 19 loops are the files that were already up, byte for byte, with the ids they had.

  | | Until 2026-11-21 (`--families`) | Since (`GAP` 0.1 s, `GROUPS`) | The same at 0.05 s (`--gap 0.05`, not the game's) |
  |---|---|---|---|
  | One-shot banks | 11 files, 238.9 s, 14.93 MB | 11 files, 186.1 s, 11.44 MB | 11 files, 172.9 s, 10.63 MB |
  | Every bank loaded, the 19 loops' 4.17 MB with them | 19.09 MB | 15.61 MB | 14.80 MB |
  | Ordinary play holds (swimming and eating under water, the HUD answering) | `bite1`, `body1`, `world1`, `world3`, `world4`, `ui1`: 8.58 MB | `hot1`, `bed1`, `ui1`: 2.16 MB | 1.87 MB |
  | Near the surface, also | `body2`: 1.11 MB | `surface1`: 0.45 MB | 0.41 MB |
  | And the four loops always heard under water | 1.09 MB | 1.09 MB | 1.09 MB |

  MB here are the builder's arithmetic: 16-bit samples at each file's own rate, in millions of bytes, which Studio's reading of 2026-11-14 matched for the earlier layout (19.4 against 19.1). "Ordinary play" is worked out from the game's own callers (`ORDINARY` in the builder). Neither is read from a device: what this layout holds in memory has not been measured, in Studio or on a phone.
  - **Why 0.1 s and not less.** The game ends a take by its `PlaybackRegion`; `Sfx.play`'s own stop comes 0.05 s after the take should have ended, and on the next frame after that, so it isn't a guard by itself for a short gap: by then a region that ran on has played (0.05 s and a frame) × its `PlaybackSpeed` of what follows it, 0.11 s for a starter's bite (pitched 1.3 times) at 30 frames a second. At 0.1 s that stays in the silence for a take pitched up to 1.5 times at 60 frames a second and 1.2 at 30; past that, and at 0.05 s for nearly everything, it rests on the engine ending a region where it's told, which `tools/sfx_local.py check` found it does in Studio (2026-11-07, 2026-11-14 and, on these files, 2026-11-21). And the files themselves: read back, a take's sound stays above −60 dB for at most 18 ms after its end (the barracuda's flick) and Vorbis smears one up to 36 ms before its start (the sonar's echo), which 0.1 s holds apart and 0.05 s doesn't.
  - **Every build reads it back.** After writing, the builder reads the one-shot banks back from their files as the game would decode them and fails if a take's sound could reach the take beside it (`spill`, `read_back`): the longest tail after any take and the longest smear before any take must together be shorter than the gap, and neither may fill the half of the gap it was looked for in. As built: 18.2 ms and 36.2 ms, so at least 45.7 ms of every 100 ms gap is silent.
  - **A bank that's already built keeps its file.** libsndfile gives every encode a stream serial number of its own, so encoding the same samples again writes other bytes: the same sound to the sample (only each Ogg page's serial number and checksum differ: found 2026-11-21, when the loops built for the proposal turned out not to be the uploaded files' bytes), but no longer the file that was looked at, tried in Studio and uploaded. A bank's name carries the hash of its samples at its file's rate, so the builder writes a file it finds already built under that name as it is (`built_already`: in `out/banks/`, then in the folders kept from earlier uploads, then in any other `out/banks*`) and encodes only what's new. It prints which it did, bank by bank.
  - **The same takes.** Nothing is rendered differently. Every take is as long and plays at the same `Volume` as before, and packed the earlier way the same render gives all 30 uploaded banks their own names, which are the hashes of their samples. Read back from the files, each of the 253 one-shot takes lines up with itself in the uploaded bank it came from: below 10 kHz, a correlation of 0.93 to 1.00 at the best shift, which is at most 4 samples of 48 kHz (a table gives a take's start to 0.1 ms), and a level within 0.5 dB. What does change with the bank a take is in is the sample rate it's written at, for eight effects. Two are written finer than before (the sub's ram and the whale, 24 to 32 kHz). Two are written coarser with nothing there to lose (the bubble sprinkle and the jet, 32 to 24 kHz: −59 dB of their energy or less lay above 12 kHz). The cage's creak, 32 to 24 kHz, loses the −32 to −38 dB of its energy that lay above 12 kHz. And the beach's landing, hop and slap are in `body1` at 32 kHz, where `body2` was the one bank at 48: they lose what they had above 16 kHz, −22 to −28 dB of a landing's or a hop's energy and −31 to −38 dB of a slap's. That's the builder's rule doing what it says, a bank written no finer than the whole of it needs; nobody has listened for it.
  - **Going back.** The earlier layout's banks as they were on disk while they were the game's, with the `SfxBank.luau` and `SfxIds.luau` that play their uploads, are kept in `prototypes/sfx/out/banks-families-uploaded-2026-11-14/` (beside `banks-48k-uploaded-2026-11-08/`, the first uploads). Those two files back in `src/shared/Sfx/` and its banks back in `out/banks/` play the uploads of 2026-11-14 again; Roblox still has them. `build_banks.py --families` packs that layout from the recipes into `out/banks-families/`, with its own `SfxBank.luau` there, beside the game's: it writes nothing the game or the uploads read, says whether the game's layout still packs to what's built, and prints the table above. It came out as the kept folder's files, byte for byte but for `body2`, which it took from the 2026-11-08 folder, and with the kept table. `--gap 0.05` does the same for the game's layout with another gap, into `out/banks-gap/`. `tools/sfx_upload.py` leaves the ids of banks the layout no longer has (`body2`, `hunted2`, `world4`) out of `SfxIds.luau` from the first id it writes.

### Uploads [built]

The developer was shown the listening page and told what might be flagged (the flesh tears, the whale and giant moans that might hum like a voice, the orca's held whistle, the bright droplets). They answered "Yes, upload all" (2026-11-08). Right before, every bank was measured again:
- each decodes at its built length;
- true peaks after Vorbis are -5.0 to -6.6 dBTP;
- at most 4% of any bank's energy is above 8 kHz.

The longest steady tones are the sonar ping (2.1 s at about 1.5 kHz), the orca (1.7 s at 1.1 kHz), the whale (1.3 s at 290 Hz), the hull nick's ring (1.2 s above 2 kHz) and the low-health cue (0.9 s at 220 Hz).

`tools/sfx_upload.py` uploads through Studio's MCP server, `open_cloud_invoke`, to the Assets API (`POST /assets/v1/assets`, `assetType` Audio), under the account signed in to Studio. That needs:
- the Open Cloud scopes `asset:read` and `asset:write`, granted in Assistant Settings, MCP Permissions ("Publish & manage assets");
- `prototypes/sfx/out/banks` added to that page's upload directories.

Studio keeps those settings per window: one granted in one window does nothing in another.

The tool's rules:
- Its order runs from the least likely to be judged disruptive to the most: interface, swimming loops, beds, world, hunted, bites.
- It waits for Roblox's review of each upload, or of each group with `--group N`, before the next.
- It checks every earlier upload again before each, and stops at the first rejection.
- It writes `SfxIds.luau` after every upload, so a stop keeps what went up.
- It never resends an upload. A timed-out check is asked again.
- It leaves the ids of banks the layout no longer has out of `SfxIds.luau` (since 2026-11-21).

On 2026-11-08 it went like this:
- The first eight went up one at a time. Each was in review for about 2¼ minutes before "Approved".
- At the developer's "can you do 10 at a time", the other 22 went up ten back to back, then the next ten once those were approved, then the last two (the bite banks).
- All 30 were approved, the later ones within 0–2 minutes.
- One check timed out in Studio (`HttpError: Timedout`), and Studio closed once mid-run. Neither lost an upload.

On 2026-11-21 the eleven one-shot banks of the new layout went up, at the developer's "upload all, install, publish" (asked which uploads to make, the eleven sound bank files among them, after being told they're judged against their account). They are the same takes as the uploads of 2026-11-08 and 2026-11-14, packed into other files. The run that sent them measured them right before and didn't listen to them (Tests, below), and each file sent was byte for byte the one tried in Studio that day. Through Test1's window, one at a time, each after Roblox had approved the last (the tool's own order, the least likely to be judged disruptive first):

| Bank | Id | In review |
|---|---|---|
| `ui1` | `rbxassetid://91194474211381` | 136 s |
| `bed1` | `rbxassetid://131184381486332` | 363 s |
| `surface1` | `rbxassetid://85738689204750` | 121 s |
| `body1` | `rbxassetid://120045248991224` | 121 s |
| `world3` | `rbxassetid://126122270341177` | 136 s |
| `world2` | `rbxassetid://74177091531582` | 151 s |
| `world1` | `rbxassetid://135473829265820` | 151 s |
| `hot1` | `rbxassetid://114249669247976` | 151 s |
| `hunted1` | `rbxassetid://103647675017279` | 136 s |
| `bite2` | `rbxassetid://112923888665834` | 136 s |
| `bite1` | `rbxassetid://135985594594384` | 136 s |

All eleven were approved; none was rejected or sent twice. Afterwards `tools/sfx_upload.py status` read all 30 banks as current and approved (the 19 loops under the ids they had), and `check` loaded all 30 by id in Studio within 1.2 s, each at its built length. The ids of `body2`, `hunted2` and `world4`, which the layout no longer has, left `SfxIds.luau`; they are in the kept folder's copy. The ten after `ui1` could have gone up as one group, as on 2026-11-08 and 2026-11-14; they went singly because nothing the developer said that day asked for a group, and AGENTS.md's rule is one file at a time.

## Measurements

From `bite_test.py`'s printout, after the tear was rebuilt (2026-11-07). "Phone loss" is how much quieter the loudest 400 ms gets through a 4th-order 300 Hz high-pass. "2-5 kHz" is the share of energy there. The limiter now holds sample peaks at -2 dB, since sharp cracks overshoot between samples.

| Clip | Version | Loudest 400 ms | Phone loss | 2-5 kHz | True peak | Limiter took |
|---|---|---|---|---|---|---|
| Starter fight | Before | -17.5 LUFS | 0.7 LU | 12% | -2.0 dBTP | 0.1 dB |
| Starter fight | Crunchy | -17.6 | 1.2 | 10% | -1.8 | 1.5 |
| Starter fight | Meaty | -17.6 | 0.9 | 11% | -1.8 | 1.7 |
| Great white fight | Before | -16.6 | 0.9 | 3% | -2.0 | 1.5 |
| Great white fight | Crunchy | -16.6 | 1.2 | 8% | -1.3 | 4.2 |
| Great white fight | Meaty | -16.6 | 1.0 | 10% | -1.7 | 2.5 |
| School of five | Before | -25.0 | 0.4 | 6% | -9.3 | 0 |

The single bites, from the same printout (2026-11-07). "Loudest 50 ms" is K-weighted like LUFS; the loudest 400 ms is given too, for comparison with the fights:

| Single bite | Loudest 50 ms | Loudest 400 ms | Phone loss | 2-5 kHz | True peak | Limiter took |
|---|---|---|---|---|---|---|
| Apple, recorded | -20.0 | -26.6 LUFS | 0.0 LU | 55% | -6.3 dBTP | 0 dB |
| Apple, traced | -20.0 | -25.5 | 0.0 | 40% | -3.1 | 0 |
| Crunchy | -20.2 | -24.9 | 0.6 | 38% | -2.0 | 2.6 |
| Meaty | -20.0 | -23.3 | 0.3 | 34% | -3.0 | 0 |
| Crunchy, great white | -20.1 | -25.2 | 0.5 | 45% | -2.0 | 0.8 |
| Meaty, great white | -20.0 | -23.0 | 0.3 | 44% | -3.4 | 0 |

All six are well over the 20% at 2-5 kHz that the invariants allow. So is the real apple bite itself: a crunch's energy lives there. That limit came from the held notes in the music, where it guards against a sustained, piercing tone, and it may not suit a crack that lasts milliseconds. The developer's ears decide.

The first round's foley version (B) measured -17.6 / 1.1 LU / 12% (starter), -16.6 / 1.0 / 9% (great white) and -25.0 / 0.5 / 5% (school).

The game's effects (`build_banks.py`, 2026-11-07):
- **Size:** 128 effects in 272 takes, in 11 one-shot banks (5.6–29.8 s) and 19 loops (2.9–7 s). That's 317 s and about 2 MB of Ogg in all.
- **Checks:** every take passes `fxspec.check`. The worst phone loss is 2.7 LU (`bite.needs`, `bite.hold`, `bite.gulp_big`, `bite.tear.hull`).
- **Bright ones:** the droplets have 77–83% of their energy at 2–5 kHz, and the flare and window pull 27–30%; the agents flagged those as the ones to hear first.

In Studio, from the content folder (`tools/sfx_local.py check`, on the game's own place, 2026-11-07):
- Every bank loaded in 0–25 ms.
- Each take played as a region starts at its `at` and stops at its end.
- No script errors.

`tools/sfx_playtest.py` passed 10 of 10: the rush and bed loops; a reef fish's snap and gulp; a lemon shark fight's hold, meaty tear, pop, whoosh and thrash loop; a boost; and the backpack's open and close.

From the uploads, with no local copies (a fresh build of the game's place, 2026-11-08):
- `tools/sfx_upload.py check`: all 30 ids loaded together in Studio within 0.8 s, each at its built length to 0.01 s.
- `tools/sfx_playtest.py` passed 11 of 11. 26 effects played, and the 20 files they used all loaded from their ids.

The one-shots' layout of 2026-11-21 (`build_banks.py`, that day): 128 effects in 272 takes, in 11 one-shot banks (4.0 to 29.1 s) and the same 19 loops; 264.6 s and 1.5 MB of Ogg in all; 15.6 MB with every bank loaded by the builder's arithmetic, 16 banks at 24 kHz, 13 at 32 and 1 at 48. From its uploads, in Test1 with `SfxLocal` off and the place's scripts the files' (163 of 163), that night:
- `tools/sfx_upload.py check`: all 30 ids loaded in Studio within 1.2 s, each at its built length.
- `tools/sfx_playtest.py` passed 11 of 11: 25 effects played, and the 19 files they used all loaded from their ids, no script errors.
- With them, in Test1: `tools/music_playtest.py` 14 of 14 on its second run (the first failed "and come back calm": a hunter was charging the shark again as the music came back), `tools/eat_playtest.py` 18 of 18, `tools/bite_playtest.py` 36 of 36, `tools/playtest.py` 20 of 20.
- What Studio's `Sounds` tag reads with this layout wasn't taken.

Memory and CPU on a phone are not measured. 317 s of audio may take some 30 MB if Roblox decodes it whole, which needs a real-phone check (testing-and-performance).

The sounds' frame handlers before and after the bookkeeping changes of 2026-11-21: `ree`'s perf scenes on the saved test tank at level 0 and 30 frames a second, the frame probe's rows in its modelled milliseconds a frame, mean (median), on one tree with the `Sfx` and `Music` modules as they were before the pass and then as they are. They compare the two builds; they aren't Studio's milliseconds or a phone's. Level 3 read the same to a ten-thousandth.

| System | Standing still | A full server's sharks, 73 schools | Hunted by four |
|---|---|---|---|
| `Music` | 0.0069 (0.0068) to 0.0034 (0.0005) | 0.0069 (0.0068) to 0.0034 (0.0005) | 0.0089 (0.0094) to 0.0043 (0.0005) |
| `SharkSounds` | 0.0055 (0.0049) to 0.0049 (0.0043) | 0.0057 (0.0051) to 0.0042 (0.0037) | 0.0056 (0.0050) to 0.0040 (0.0034) |
| `WorldSounds` | 0.0043 (0.0036) to 0.0015 (0.0006) | 0.0063 (0.0034) to 0.0037 (0.0006) | 0.0086 (0.0049) to 0.0071 (0.0032) |
| `Sfx` | 0.0050 (0.0050) to 0.0045 (0.0047) | 0.0079 (0.0073) to 0.0075 (0.0076) | 0.0110 (0.0104) to 0.0119 (0.0116) |
| The four | 0.0217 to 0.0143 | 0.0268 to 0.0188 | 0.0341 to 0.0273 |

- The music's median is a frame with no look in it; its mean carries the looks, which in Studio (and `ree`) also write the playtests' attributes.
- `WorldSounds`' p95 is unchanged (0.03): it's the scan's frame, which is often the first to ask for the frame's schools and so pays for gathering them.
- `Sfx`'s own change, by itself (the same tree with only `Sfx.luau` put back): 0.0078 to 0.0045 standing still, 0.0117 to 0.0075 with a full server, 0.0122 to 0.0095 swimming and 0.0144 to 0.0119 hunted. In the table its row moves less, or up, because `WorldSounds` no longer touches its loops' records every frame, and `ree`'s clock then counts their first touch in a frame against `Sfx` (about 0.0013 in every scene, standing still too, where there's nothing to place): the two rows together fall in every scene.

## Invariants

- Versions being compared are matched in loudness to within 0.2 LU.
- A clip loses at most 2 LU through the phone high-pass.
- At most 20% of an effect's energy sits at 2-5 kHz, the limit `check_held.py` sets for held notes. The single bites break it (34–55%), as does a real apple bite. Under review: see [Measurements](#measurements).
- The limiter takes at most about 4 dB, and only off single spikes.
- Single hits are levelled by their loudest 50 ms, not 400 ms, so their cracks aren't flattened.
- Eating plays no pitched notes.
- Every interface note is in G major pentatonic.
- Every file in a bank is at -6 dBTP; the game's `Volume` does the rest.
- In a one-shot bank's file, some of the gap between any two takes is silent (under −60 dB): no take's tail meets the next take's smear. The build fails otherwise.
- A bank that's already built is never encoded again: the file on disk for an uploaded bank is the file that went up.
- An uploaded id plays only while its hash matches its bank's.
- A hunter is never heard past 120 studs.
- Hot paths make nothing per frame: loops are set, not made, and voices are pooled.
- SfxBank.luau is generated; never edit it.

## Tests

`build_banks.py` renders and checks every take, printing each that fails. Each family module previews itself (`python fx_bite.py` and so on) as WAVs and a sheet of spectrograms. In Studio:
- `tools/sfx_local.py check` probes every bank in the content folder.
- `tools/sfx_upload.py check` loads every upload by id and checks its length, and `status` reads each one's moderation.
- `tools/sfx_playtest.py` drives the game and checks each effect fires on its event and that every file it played loaded, from the uploads or the local copies.

`build_banks.py` also reads the one-shot banks back from the files it wrote and fails if a take's sound could reach the take beside it (since 2026-11-21: The one-shots' layout, above), and says which banks it kept as they were built and which it encoded. `build_banks.py --families` (about 1½ minutes) builds the earlier layout into `out/banks-families/` and `--gap 0.05` the game's with another gap into `out/banks-gap/`; each says whether the layout the game plays still packs to what's built, and writes nothing in `out/banks/` or `src/`. (Until that day the other layout was the proposal, `--hot`, built into `out/banks-hot/`; the option now says it's the game's and stops.)

The switch of layout, 2026-11-21, before anything went up:
- The build: 128 effects, 272 takes, 30 files, 264.6 s; no take failed a check; all 30 files kept as already built, the 19 loops byte for byte the uploaded files and the 11 one-shot banks byte for byte the ones built for the proposal that afternoon; `SfxBank.luau` byte for byte the proposal's table; the read-back as above (45.7 ms of every gap silent).
- `--families` from the same render: the game's layout "packs to the same samples, takes and files as are built", and the earlier layout comes out under the uploaded banks' own names, all 30 kept, with the kept `SfxBank.luau` byte for byte.
- Every one-shot take read back from its new bank and from the uploaded bank it was in (The same takes, above).
- Right before they went up, the eleven: each decodes at its built length, true peaks after Vorbis −5.2 to −6.2 dBTP, at most 3.9% of any bank's energy above 8 kHz (`surface1`).
- In Test1, with the new `SfxBank.luau` installed and nothing uploaded yet (`tools/sfx_local.py on`): `sfx_local.py check`, all 30 banks load from Studio's content folder at their built lengths, a take played as a region starts at its place and stops at its end, no script errors; `tools/sfx_playtest.py`, 11 of 11, 25 effects played from 20 local files, every one loaded. Then `sfx_local.py off`.
- Offline (ree) in that state the one-shots are silent, as they are for a player until a changed bank is uploaded: `tools/sfx_playtest.py` failed 5 of 11 there, as it should, where it had stopped on an empty table (it reads one as nothing counted now).

Offline, with the bookkeeping changes of 2026-11-21 (`RUR_EPOCH=1794510000 python tools/offline.py <playtest>`): `sfx_playtest.py` 11 of 11, `music_playtest.py` 13 of 13, `eat_playtest.py` 18 of 18, `bite_playtest.py` 35 of 35, `playtest.py` 20 of 20. And the same sounds: on the tree from before the pass and on it with only the new `Sfx`, `Music` and `Eating` modules, the eat playtest played the same 65 one-shots of 24 kinds and the bite playtest the same 156 of 32, each effect as many times in both, and every loop was heard for the same number of frames but three of the world's (the helicopter 549 frames and 555 of about 2,470, a school's flutter 165 and 152, a ship 189 and 181 of about 3,060), which is the scan placing an undrawn school at its path point, as it did when these were counted (it takes the nearest of its living fish since, the same day, and they weren't counted again) and not where its fish were when it was first met. Not heard in Studio or on a phone.

```bash
.cache/audio/venv/Scripts/python.exe -I prototypes/sfx/build_banks.py
```

```bash
python tools/sfx_local.py on
```

```bash
python tools/sfx_playtest.py
```

`bite_test.py` still renders the bite prototype. The developer judges by ear, on a phone.

## Open questions

- How the 128 effects sound in play: the developer said yes to the uploads after the listening page, but nobody has judged them in the game, on a phone.
- What reads as a voice: the whale and giant moans may hum, and the orca's whistle is a near-pure 1 kHz tone for about 1 s. All passed Roblox's review (2026-11-08), which can still change its mind later.
- Re-uploads: any change to a bank's render means a new upload of that file, at the developer's yes, since the old id stops playing.
- Memory and seek time on a 2–3 GB phone with 317 s of banks; whether to drop the beds' and rushes' sample rate.
- What the one-shots' layout of 2026-11-21 saves on a device ([In the game](#in-the-game-built)): its 6 MB less in ordinary play is the builder's arithmetic and the game's own callers, not a reading. And what an uploaded bank really takes in memory: the readings behind "its uncompressed size at its file's own rate" were of local files in Studio, and the one that looks to have been of uploads, with every bank then at 48 kHz, read 63 KB a second, which is what 32 kHz would take. One reading of the `Sounds` tag in Studio with `SfxLocal` off would settle it; seconds of audio are what's paid for either way.
- Whether the beach's landing, hop and slap should keep what they had above 16 kHz (they're in a 32 kHz bank since 2026-11-21, where they were in the one 48 kHz bank): moving them into the `surface` group would, for one more upload of `surface1` and `body1`. Nobody has listened for the difference.
- Whether a take's first sound after its bank comes back from idle is late on a phone: with the busy sounds in banks of their own the family banks go idle far more often, so their sounds (a tear, a leap, a whale) more often start a bank again.
- The per-place beds and the music, which come in with the bay's map.
- Settings' volumes aren't kept between sessions (nothing in Settings is yet).
- Whether Studio plays a local audio file without uploading: yes, from `rbxasset://sounds/` (2026-11-07).
- The decided haptic pulse on every eat ([input-and-controls](input-and-controls.md#actions-decided)) would buzz about 7 times a second on cheap phones. The report suggests pulses on tears, grips and tier-ups instead.
- Everything else on the report's list.

## History

- 2026-11-21 — The other layout of the one-shot banks is the game's: 0.1 s between takes (`GAP`) and the sounds ordinary play never stops playing in three small banks of their own (`GROUPS`: `hot1`, `bed1`, `surface1`), so by the builder's arithmetic ordinary play holds 2.2 MB of one-shots where it held 8.6, and every bank loaded is 15.6 MB where it was 19.1; not measured on a device. `build_banks.py`'s ordinary run builds it (`HOT_GAP` and `HOT_GROUPS` became `GAP` and `GROUPS`, and the old 0.3 s is `FAMILIES_GAP`), reads its files back and fails if a take could reach the next, and keeps a bank that's already built as the file it is, since an encode of the same samples writes other bytes (found that day: the proposal's loops weren't the uploaded files' bytes, only their sound); `--families` packs the earlier layout beside it, and the earlier banks, `SfxBank.luau` and `SfxIds.luau` are kept in `out/banks-families-uploaded-2026-11-14/`. The 19 loops are the uploaded files, byte for byte, under the ids they had. The eleven one-shot banks were tried in Test1 from local copies first (`sfx_local.py check` and `sfx_playtest.py`, 11 of 11) and then uploaded through Test1's window one at a time, each after the last was approved (two to six minutes each in review); all eleven approved, all 30 load, and Test1 plays them (`sfx_playtest.py` 11 of 11 from the uploads). Eight effects sit in a bank of another sample rate than before; the beach's landing, hop and slap lose what they had above 16 kHz — the user, asked which uploads to make: "upload all, install, publish".
- 2026-11-21 — The sounds' bookkeeping does less in a frame where nothing changes, with the same sounds: a loop holding steady writes nothing to its Sound (`LOOP_SETTLED`); `SharkSounds` works out the sea's height only when the camera or the shark is near enough the surface for it to matter, and reads the shark's `Hungry` and `Growth` when they change; `WorldSounds` never works out an undrawn school's fish (it takes its first living one, worked out alone), tells its loops where to be at each scan, and follows hunters only while one is drawn — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-21 — Found, from the code and the readings of 2026-11-14: the preload of all 30 banks at the start fetches their files and holds no decoded audio (a bank is decoded while a Sound has it), so it stays — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-21 — Proposed, with nothing uploaded and the game untouched: another layout of the one-shot banks (`build_banks.py --hot`, into `out/banks-hot/`), a gap of 0.1 s between takes and the sounds that never stop playing in three small banks of their own, so ordinary play would hold 2.2 MB of one-shots where it holds 8.6, and every bank loaded 15.6 MB where it's 19.1. It needs 11 uploads, each at the developer's yes — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-14 — Each bank is written at the sample rate its sound needs (24, 32 or 48 kHz by how much of it lies above 12 and 16 kHz), since Roblox holds a bank in memory at its file's own rate: 19.1 MB with every bank loaded, from 30.5. The 29 changed banks went up through Test1's window ten at a time, each ten after the last had cleared Roblox's review, and all were approved (the thrash loop after more than ten minutes in review); every one loads, and Test1 plays them. — the user: "you can rebuild the sound banks and upload".
- 2026-11-14 — Measured: a bank's memory is its uncompressed size at its own sample rate and channels, so banks written at 24 and 32 kHz would take 12 MB less in all; proposed, with listening copies, and waiting on the developer's ears and a yes to 30 uploads — the user, of what the memory pass left open: "Do whats still open".
- 2026-11-14 — A bank's voices are destroyed after a minute of silence and a loop's Sound after 45 s, sooner while memory is tight, since a bank is decoded whole while any Sound has it (measured) — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-08 — All 30 banks uploaded to Roblox as audio at the developer's "Yes, upload all", through Studio's MCP server once they granted it the asset scopes and the banks folder (in the window they used; Studio keeps these per window). The first eight went up one at a time, each after the last cleared review. At the developer's "can you do 10 at a time", the other 22 went up ten at a time, each group after the last cleared review. All 30 approved; ids in `SfxIds.luau` (new `tools/sfx_upload.py`). With no local copies, all 30 load by id at their built length and `tools/sfx_playtest.py` (now also checking every played file loads) passed 11 of 11, on the game's own place and on Place1, which was then saved with the ids. At the developer's "Yes, do it", the Shark Playtest place got the current game and was published as version 8, its sound playtest 11 of 11.
- 2026-11-07 — Status built. The developer, on the single bites: "Sounds good enough. All the new ones work. Make the rest of the sound effects and put them ingame." Five families of effects were made by code (128 effects, 272 takes, tracing where a recording fits), packed into 30 Ogg banks by `build_banks.py`, and played by a new sound player (`src/client/Sfx`) hooked to every built event, with volume sliders in Settings. Nothing is uploaded; in Studio the banks play from its content folder (`tools/sfx_local.py`), and `tools/sfx_playtest.py` passed 10 of 10. A "health low" cue at spawn was fixed before it shipped.
- 2026-11-07 — The developer said the crunchy and meaty tears "dont really sound like bites yet". Added single bites (`single_bites.py`), six ways, ahead of the fights on the listening page, and tracing (`trace.py`), which makes a sound by code from a recording's measured shape. Found that levelling by the loudest 400 ms had been shaving about 10 dB off the rebuilt crunch's cracks. The single bites are levelled by their loudest 50 ms (`sfxkit.burst_max`) instead, at mid-size pitch with no muffling. The fights are unchanged.
- 2026-11-07 — The developer preferred the scripted bite to foley, but said the tear didn't sound like a bite, a crunch or flesh. Its crunch, squish and rip were rebuilt after measuring the recordings: sparse broadband cracks, a flickering flat squelch and a tear of fibre snaps. Both new versions tell the bite in order: sink, chew, rip, crack, pop. They're offered two ways, crunchy and meaty, beside the first version. The foley version is no longer rendered, and the limiter's margin went from 0.5 to 1 dB.
- 2026-11-07 — Page created, with the bite prototype (`prototypes/sfx/`), at the developer's "Yes, try a bite". The developer approved downloading eight CC0 Freesound recordings (8.2 MB) and chose to skip a generated version for now. First renders read as a sweeping zap (soft clipping on the thump), with too much weight under 300 Hz and a gulp that fluttered; all three were fixed by measurement before publishing.
