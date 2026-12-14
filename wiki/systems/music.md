---
title: Music
status: built
code: [src/client/Music/Music.luau, src/client/Music/MusicConfig.luau, src/shared/Music/MusicBank.luau, src/shared/Music/MusicIds.luau, prototypes/music/build_game.py, prototypes/music/songkit.py, prototypes/music/render_songs.py, tools/music_playtest.py, tools/sfx_local.py, tools/sfx_upload.py]
decisions: [D14]
related: [hunters, eating-and-bites, growth, map, ui]
last_verified: n/a
---

# Music

## Summary

Seven songs, one for each part of the bay, follow what the player's shark is doing. Each song is three looping layers played together: near silence while the shark swims, more rhythm when a hunter comes close, the full orchestra when one charges. Three stings mark moments: a quiet chime for growing a tier, a fall for dying, and a cadence for leaving the sea. Eating plays no music. The client decides all of it from what it already knows, so music adds no network traffic. Since 2026-11-08 it's in the game ([In the game](#in-the-game-built)), at the developer's "Can you add the music too". Its 28 files went up the same day at their "Yes, upload all", and all were approved. The phone demo is in `prototypes/music/`.

## Spec

### The design [proposed]

The user (2026-11-06): "I want a system sorta like the goose game." In *Untitled Goose Game*, recordings of Debussy's piano preludes are cut into pieces as short as a beat, and the game switches between silence, a low-energy take and a high-energy take by what the goose is doing, so the music comments on the action. We take the idea and none of its music or recordings ([D14](../decisions.md#d14-name-and-originality)).

We use layers, not one-beat cuts. Every audio file on Roblox is an upload judged against the developer's account, and seeking inside a large file is slow (see [On Roblox](#on-roblox-proposed)), so thousands of small cuts won't work. A song is four uploads: three layers and one sheet of stings.

The songs follow the research in [Composing sea music for games](../../reports/Composing%20sea%20music%20for%20games.md) (2026-11-07): what Minecraft, *Jaws*, Subnautica and sea film and classical music each did, and what that means for layered loops on phone speakers.

### Songs [proposed]

The user (2026-11-07) asked for "6 other possible songs that each differ from each other in some way, either for different situations or just to have some variance, each with 3 intensity levels". Each song differs in mode, meter, tempo and lead instruments. The scores are `prototypes/music/songs/*.py`.

| Song | Where it plays | Mode and harmony | Meter and tempo | Loop | Calm | Hunter close adds | Hunter charging adds |
|---|---|---|---|---|---|---|---|
| Open Water | The Lagoon and the open shelf, by day | D major | 4/4 at 60; the hunter layers feel 3+3+2 at 120 | 64.0 s | Upright piano, pads, glass, ocean wash: the first tune, as approved 2026-11-06 | Plucked strings on 3+3+2, plucked violins with the tune, two soft low flutes held, soft timpani | Short strings on every slot, brass with the tune, timpani, snare, bass drum |
| Rainbow Reef | Rainbow Reef and the reef channels, by day | G Mixolydian (♭7, F) | 4/4 at 100 | 57.6 s | Marimba in groups of three against the beat, kalimba between, a flute tune | A skipping bassoon, a xylophone ticking eighths, plucked offbeats, a muted frame drum, the clarinet answering | Driving strings on 3+3+2, violins and xylophone on the tune, horns, trombones, toms, snare |
| Kelpwood | Kelpwood | A Dorian (♮6, F#) | 3/4 at 72 | 60.0 s | A harp rocking up and down each bar, bowed vibraphone held above, a low clarinet tune | A low cello tremolo, plucked waltz offbeats, a frame drum on one, a soft low flute held | Held violins on the tune an octave up, horns, short strings in three, timpani, toms |
| Moonlit Sea | Anywhere, at night | F Lydian (♯4, B) | 4/4 at 54 | 71.1 s | Rolled vibraphone chords, a few piano notes, two long bowed vibraphone notes | A harp pulse on every eighth, a low clarinet, a soft low flute held, a sonar ping every two bars | Strings that swell and ebb every two bars, violins on the tune, horns, viola sixteenths, timpani |
| The Abyss | The North Drop and the Abyss | C Phrygian (♭2, D♭) | 4/4 at 50; calm has no beat | 76.8 s | Low strings swelling in the tenor range, bowed vibraphone falling a step each region, long bowed notes above, a deep piano bell | A slow heartbeat, a low clarinet and a flute held a minor ninth apart, a low tremolo, sonar pings | Toms on 3+3+2 at double speed, timpani, high violins circling, swelling low brass |
| Drowned District | The Drowned District and the Galleon Graveyard | E minor, with D♯ only in B7 | 6/8 at 52 dotted quarters | 55.4 s | A warped music box on the tune, a rocking piano, a far clarinet | A harp rolling in sixes, plucked basses, a ghostly low flute held, the clarinet on the tune | Strings rolling in sixes, violins on the tune, brass on its long notes and the beats, drums |
| Brimstud | Mount Brimstud and the Rusty Rig | B major with chords borrowed a third away (G, D, A) | 7/8, an eighth every 0.2 s, grouped 2+2+3 | 56.0 s | Low marimba on 2+2+3, a kalimba tune | Toms on the groups, driving cellos, a xylophone tick, a clarinet | Brass on every group, strings, violins hammering the tune's note, horns, timpani, snare |

- **Which song where.** By the biome under the camera ([map](map.md#biomes-and-looks-proposed)). Moonlit Sea replaces Open Water, Rainbow Reef and Kelpwood at night; the others keep their own.
- **Changing song** only while `swim`: the old song fades out over `SONG_FADE` 3 s and the new one starts from its beginning. In `close` or `charge`, the song playing stays until the shark is back to `swim`, so a chase never changes key mid-fight.
- **Originality.** Every tune is our own. No low alternating semitone, since a shark game's players will hear any as *Jaws* ([report](../../reports/Composing%20sea%20music%20for%20games.md)); the Abyss keeps its semitones high in the violins. Drowned District's 6/8 avoids the rhythm and tune of pirate films.

### States [proposed]

All three layers play all the time, started on the same sample. A state only sets their levels. The values are `songkit.STATES` in `prototypes/music/songkit.py`, the same for every song.

| State | When | calm | tense | full |
|---|---|---|---|---|
| `swim` | Otherwise | 1.0 | 0 | 0 |
| `close` | A hunter within `CLOSE_RANGE` 120 studs | 0.8 | 1.0 | 0 |
| `charge` | A hunter within its [`CHARGE_RANGE`](hunters.md#behaviour-proposed), or the shark is in a fight | 0.55 | 1.0 | 1.0 |

- **Hunters stay secret.** Hunters spawn 170–230 studs away and never within `SPAWN_HIDE` 120 ([hunters](hunters.md#heat-and-spawning-proposed)), so a `CLOSE_RANGE` of 120 means the music can't give a spawn away.
- **Rising fades in** [decided]: it starts on the song's next slot (`SLOT_S`, 0.15–0.3 s) and moves with a 0.5 s time constant (`RISE_S` in the demo), so a layer is at 90% of its new level about 1.2 s later. **Falling** starts on the next beat with a 1.2 s time constant (`FALL_S`), 90% of the way down in about 2.8 s, so the music settles. The user (2026-11-07): "when you enter a higher intensity, i'd like it to fade in a bit. Faster than when you go down an intensity though." Each step is an exponential approach to the new level (Web Audio's `setTargetAtTime`), which a later change can take over from any point.
- **By distance only.** The hunter stream has no target or behaviour field ([hunters](hunters.md#network-proposed)), so a hunter after another shark can raise the music too. So the close layer says "a hunter is near", not "you're being hunted".

### Layers [proposed]

- **Each layer stands alone.** Calm carries the song's identity in long notes; close thickens the rhythm to eighths; charge to sixteenths or every slot. The three share one tempo, length and chord loop, since layers that loop together can't speed up, so the rhythm's density stands in for *Jaws*'s quickening ostinato.
- **Above the bass.** A phone speaker plays little below about 230 Hz, so melody, ostinatos and the danger sit from octave 3 up. Low notes are doubled an octave up or left to pads.
- **Held notes: still, soft and not too high** [decided]. The user (2026-11-07) said the high held parts sounded like "theyre warbling ... like theyre repeating over and over instead of being an actual constant sound". Three things did that, measured 2026-11-07:
  - The high violin tremolo: one note bowed 10–13 times a second.
  - The section sustains' 5 Hz vibrato: loudness swinging 4–5 dB and pitch 15–23 cents, peak to peak, at 3–14 Hz.
  - The bowed glasses, whose two modes beat almost to silence.

  Strings rebuilt without vibrato then sounded "like a microwave or electronic button, and it hurts my ears a bit", most of all in Kelpwood's `close`. Those were static tones with 28–38% of their energy at 2–6 kHz, where the ear is most sensitive. So:
  - **A held note above the bass plays on an instrument that holds still as recorded:** flute without vibrato (`flute`, VSCO's `susNV`), clarinet, or bowed vibraphone. Never a tremolo above the cellos' low one, which stays in Kelpwood and the Abyss. Never a rebuilt tone.
  - **Low and soft.** The hunter layers' held notes sit in the flute's low octave, E4–D♯5 (C4–E5 in Open Water), where it has almost nothing above 2 kHz. They sit 2–3 LU quieter than the violins they replaced: `shimmer`, `ghost` and `cluster` are -31 to -33 LUFS inside their layers.
  - **No close semitone.** The Abyss keeps its mode's semitone (G–A♭, C–D♭) as a minor ninth, a low clarinet under a low flute. Held a semitone apart up high, the two beat 47–62 times a second, which grates.
  - **The bowed glasses are gone** from Moonlit Sea and the Abyss. Long bowed vibraphone notes take their place, an octave lower (G♯4–D♯5). Open Water's glass, from the approved calm cue, stays.
  - **Strings with vibrato** stay where a moving line or a chord low down wants it: the tunes on `violin_sus`, the Abyss's low drone and Moonlit Sea's chord under its tune on `cello_sus` and `violin_sus` (A3 and up to B4), and the stings' short held strings.
  - **What didn't work** (2026-11-07): pinning a section sustain's pitch with a time warp, since in a section each harmonic's wobble comes from a different player, so the upper harmonics wobbled more (10 cents before, 14 after). Rebuilding each harmonic at its average strength (`musiclib.Frozen`) held still but sounded electronic, as above, and was removed.
- **Levels.** Inside each layer every part has a target loudness (each song's `CALM_TARGET`, `TENSE_TARGET`, `FULL_TARGET`). Then calm is set to -21 LUFS, tense to -20 and full to -14 (`songkit.LAYER_LUFS`), and one gain for all three brings `charge` to -15 LUFS (`CHARGE_LUFS`) with peaks under -1.5 dBTP (`CEILING_DB`). So every song plays each state at about the same loudness.
- **Files.** Each layer is an MP3 at about 192 kbps with 1 s of wrapped audio past each end (`PAD_S`), so a decoder's padding can't reach the loop points. Reverb, filters and notes all wrap round the loop.

Each state's mix, as rendered with the held notes on flute, clarinet and bowed vibraphone [measured 2026-11-07, render]. The phone figure is after a 300 Hz high-pass, a stand-in for a phone speaker. The key figure is the share of 150–3000 Hz energy within 35 cents of the key's notes or the chord playing. It runs lower in the hunter layers because their drums have no pitch (30–45% alone) and low bowed strings add bow noise; it can't tell a wrong note that's in the key.

| Song | `swim` LUFS (phone) | `close` | `charge` | Loudest true peak | In key: swim, close, charge | Four files |
|---|---|---|---|---|---|---|
| Open Water | -23.3 (-26.8) | -20.6 (-24.2) | -15.2 (-17.3) | -1.5 dBTP | 97%, 86%, 87% | 6.0 MB |
| Rainbow Reef | -23.2 (-24.3) | -20.4 (-21.2) | -15.0 (-16.3) | -3.4 dBTP | 97%, 82%, 84% | 5.9 MB |
| Kelpwood | -23.1 (-25.9) | -20.4 (-23.6) | -15.0 (-16.7) | -2.6 dBTP | 92%, 80%, 80% | 6.1 MB |
| Moonlit Sea | -23.2 (-25.7) | -20.4 (-22.9) | -15.0 (-15.9) | -4.3 dBTP | 99%, 91%, 84% | 6.5 MB |
| The Abyss | -23.1 (-26.3) | -20.6 (-23.6) | -15.0 (-17.0) | -3.1 dBTP | 95%, 81%, 84% | 6.9 MB |
| Drowned District | -23.2 (-25.3) | -20.5 (-23.2) | -15.0 (-16.8) | -3.0 dBTP | 94%, 88%, 85% | 5.7 MB |
| Brimstud | -23.2 (-25.7) | -20.4 (-24.2) | -15.0 (-17.1) | -1.5 dBTP | 96%, 83%, 85% | 5.6 MB |

### Silence [built]

After `PASSES` 3 times round one song's loop in `swim`, the calm layer fades out (`REST_FADE` 3.5 s as a time constant, near silence in about 8 s) and the music rests for `REST` 60–120 s. A rise or a new song ends the rest early. A rest is the sea's ambience, which the sound effects' beds now play. Minecraft rests 10–20 minutes between tracks; a game spent entirely at sea needs shorter rests ([report](../../reports/Composing%20sea%20music%20for%20games.md)). Built 2026-11-08 with the rest of the game's music, though no one has heard a rest yet. `PASSES` 0 turns rests off. Settings has a music volume slider.

### Eating [decided]

Eating plays no music. The user (2026-11-07): "eating a fish shouldnt play a thing because its gonna be discordant when youre eating so many fish already". Eating's sounds are sound effects, which aren't designed.

### Stings [proposed]

One file per song holds all three, played by region (`map.json` says where each starts). They play over the layers through the same output.

- **Tier up: a chime that fits.** Four notes of the chord playing at that moment rise quickly (0.1–0.16 s apart), the last held, with a glockenspiel or xylophone on the top note. Each song has its own voice: harp, marimba, vibraphone or kalimba. There is one chime per chord region (`Tier`, `render_tier` in `songkit.py`), so it always fits what's under it.
  - It starts on the song's sting grid (`STING_GRID_S`: the beat, or the eighth where the beat is long). If less than `fit_s` 1.5 s of the chord is left, it waits for the next chord and plays that chord's chime.
  - It sits at -27 LUFS (-28 in the Abyss), at least 3 LU under the calm music, in the song's own room. Nothing ducks.
  - Over louder music it gets a little help: ×1.0 in `swim`, ×1.3 in `close`, ×1.8 in `charge` (`TIER_GAIN` in the demo).
- **Death: the music cuts.** On the next slot every layer fades out at once (time constant 0.05 s), and a gong, a low held note and a falling line in the song's key, turned minor, play into the quiet (9 s, -19 LUFS). The layers come back as `swim` 7 s later.
- **Leaving the sea: wet to dry.** On the sting grid, the layers drain away (time constant 0.35 s) under a harp sweep into a cadence. Held strings and open brass play it, in a drier, smaller room with less bass than the layers, after Subnautica: Below Zero's surface music (8 s, -21 LUFS). Each song has its own way home:
  - Open Water: IV to I.
  - Rainbow Reef: ♭VII to I.
  - Kelpwood: Dorian's major IV to a major I.
  - Moonlit Sea: Lydian's II to I.
  - The Abyss and Drowned District: ♭VI, ♭VII, then a major I.
  - Brimstud: IV, V, I.

### On Roblox [proposed]

Nothing here has been run on Roblox.

- **Starting together** [engine]: `SoundService:GetMixerTime()` and `AudioPlayer:Play(atTime)` start sounds on the same mixer sample ([staff reply, 2026-07](https://devforum.roblox.com/t/some-looped-audios-make-a-repeating-popping-noise/4751982)). One developer's players reported offsets of about 40–100 ms afterwards, with no resolution in the [thread](https://devforum.roblox.com/t/allow-us-to-continuously-sync-timeposition-of-2-sound-objects/4518239).
- **Seeking** [engine]: setting `TimePosition` makes medium and large files re-buffer, while very short files are decompressed into RAM and seek almost at once (same thread). So layers are never seeked to keep them together, and the sting sheet needs a test of how fast its regions start.
- **The client decides.** It reads hunter positions from `HunterLooks`, fights from `Eating`, its tier from growth, and the biome from the map. It sends nothing, so a bad connection can't change how it reacts once the audio has loaded.
- **Loading.** A song's layers start together once all three are ready. Until then that song is silent. Only the song playing and the one about to play are loaded.
- **Uploads** follow [AGENTS.md](../../AGENTS.md#uploading-to-roblox): one at a time, each after the developer's yes. Seven songs are 28 uploads. Developers report bans over ordinary game sounds (`reports/Game music and sound effect tools.md`).

### In the game [built]

The developer (2026-11-08): "Can you add the music too".

**The files.** `prototypes/music/build_game.py` turns the rendered songs into the game's files:
- 28 Ogg Vorbis files in `prototypes/music/out/game/`, 27.6 MB in all: each song's three layers and its sheet of stings.
- The layers are exactly one loop long, from the WAVs `render_songs.py` writes, with no padding.
- The stings come from a new `stings.wav`: an MP3's decoder delay would have moved every sting's start.
- Each file is stored at -6 dBTP with the `Volume` that plays it at its rendered level (0.64–1.47).
- Each decodes to exactly its loop's length. Every loop's join steps 0.02–0.21 times the file's 99.9th-percentile step, so it can't click.
- `src/shared/Music/MusicBank.luau` (generated) has each song's grid, chord ends, sting regions and files.

The re-render that added `stings.wav` left every layer WAV and sting MP3 byte for byte as the developer approved them.

**The player** (`src/client/Music/Music.luau`, tunables in `MusicConfig`):
- **Starting together.** A song's three layers are looped Sounds, started in the same frame once all its files have loaded. They never seek; only their `Volume` moves. In Studio they stayed 0 ms apart, as the playtest measures every half second.
- **Volume.** A layer plays at its level × the file's `Volume` × `MASTER` 0.63, under a `SharkMusic` SoundGroup that the Settings slider sets. `MASTER` is 4 dB under the render, as the sound effects were judged with the music (`MUSIC_GAIN_DB` in `prototypes/sfx/bite_test.py`).
- **States.**
  - `charge`: a fight (`EatSounds.fighting`: something in your jaws or something has you), or a drawn hunter within `HunterConfig.CHARGE_RANGE` × your length + its own length, capped at `CLOSE_RANGE`.
  - `close`: a hunter within `CLOSE_RANGE` 120 studs.
  - `swim`: otherwise.
  - A raised state holds `STATE_HOLD` 1.5 s after its cause has gone. Levels move as in the demo: rises on the next slot with `RISE` 0.5, falls on the next beat with `FALL` 1.2. The grid is read from the calm layer's `TimePosition`. The state is looked at every `LOOK` 0.1 s (below).
- **Songs.** By the biome under the camera, from the map's `MapData` (`SONG_BY_BIOME`):
  - lagoon, shelf, edge, flats, land and south play Open Water;
  - reef plays Rainbow Reef, and kelp Kelpwood;
  - drop and abyss play the Abyss;
  - sunken and wrecks play Drowned District, and volcano Brimstud.

  Moonlit Sea replaces the first three at night, when `Lighting.ClockTime` is 18.5 or later, or before 5.5. With no map, Open Water. The next song loads as soon as the biome changes. It takes over only in `swim` and outside a death's quiet: the old song fades out in a straight line over `SONG_FADE` 3 s, and the new one comes in from its start (`SONG_IN` 1). Only the playing song and the one about to play are loaded.
- **Stings**, from two Sounds per song playing regions of the sheet:
  - **Tier chime.** It plays when the shark's `EatClass` goes up, on the sting grid. It uses the chord's chime, or the next chord's if the chord ends within `fit`, at `TIER_GAIN` 1, 1.3 or 1.8 by state.
  - **Death.** On `KILLED` in Eating the layers cut on the next slot (`DIE_CUT` 0.05) under the fall. They come back as `swim` after `DIE_HOLD` 7 s (`RETURN` 1.5).
  - **Leaving the sea.** `Music.left` is ready, but nothing calls it yet.
- **Files.** A file plays from its upload in `MusicIds.luau`, while its hash matches, or in Studio with Workspace's `SfxLocal` on, from the content folder, where `tools/sfx_local.py on` now copies the music too. A song with a file missing stays silent and warns once in Studio.
- **In Studio** the player keeps its state on `SoundService.SharkMusic`'s attributes (Song, State, Why, Calm, Tense, Full, Drift, Chimes, Deaths, Rests) for `tools/music_playtest.py`. The words of `Why` ("barracuda 84 studs") are made in Studio only: until 2026-11-21 every device made them, every frame, for each hunter near, and nothing on a device reads them.
- **A slow look, and fades only while something moves [built 2026-11-21].** What the music decides from is looked at every `MusicConfig.LOOK` 0.1 s, not every frame: the state (a fight, the hunters drawn and how near), the place under the camera, the shark's tier, the end of a quiet, and the song's own passes and rests. Every change those lead to waits for the song's grid anyway (a slot, a beat, the sting grid), so a tenth of a second there is short next to a beat. The fades themselves are as they were: while any layer is on its way somewhere (easing to a level, a change waiting for its grid point, an old song fading out) every layer's level is eased by the frame's own time and its volume written, every frame; once all are at their levels nothing is eased or written until a level is next asked for. So a song sitting in `swim` costs a frame a count and a test, where it cost a tier read, a walk over the hunters, three volume writes and a read of the song's position.
  - **Measured offline** (`ree`, the music playtest played through on the snapshot and on the same tree with only the new `Music` and `MusicConfig`, the three layers' volumes read every frame): every rise and fall crosses 20%, 50% and 80% of its way the same hundredths of a second apart in both (a song coming in 0.47 and 0.92 s, a hunter's rise 0.23 and 0.47 s, the cut at a death 0.03 and 0.03 s, the return 0.70 s). From the cause to the music's answer: a hunter coming inside 120 studs to the tense layer moving 0.30 s before and 0.38 after, a tier up to its chime 0.57 and 0.62 s, a death to its fall 0.27 s in both (`Music.died` is called as it happens, not looked for).

**Uploads** [built]. On 2026-11-08 the developer was told the files were music from sample instruments with no voices, and that the main risk was a tune resembling an existing song, which nobody had checked. They answered "Yes, upload all" and "upload 10 at a time".
- They approved `prototypes/music/out/game` in Test1's MCP Permissions. Studio had refused that folder and said not to move the files round it.
- `tools/sfx_upload.py music upload all --group 10` then sent all 28 in groups of ten, each group after the last cleared review (0–5 minutes). All 28 were approved, and their ids are in `MusicIds.luau`.
- With 30 effects, that's 58 of the account's audio uploads this month.

With no local copies, on Test1:
- `sfx_upload.py music check` loaded every id at its built length, with 28 loading at once in 7–10 s on their first fetch.
- `tools/music_playtest.py Test1` passed 14 of 14, its layers 0 ms apart.

- **One song loaded at a time, as far as can be [2026-11-14].** Another place's song isn't loaded until the camera has been over that place for `MusicConfig.SONG_SETTLE` 3 s, nor while it couldn't start anyway (a chase, the quiet after a death); the first song loads at once. Until then the next song loaded the moment the place under the camera changed, so swimming along the line between two places, or being chased across one, held two songs. Roblox streams these files rather than decoding them whole (measured in Studio, 2026-11-14: the Abyss's four files, 280 s of stereo, added under 1 MB to the `Sounds` tag, [measurements](testing-and-performance.md#measurements)), so a song costs little memory either way; the change saves the loading.

## Invariants

- A song's three layers are the same length on one grid, and only their levels change.
- Music reads only client state and sends nothing over the network.
- A tier chime is always notes of the chord playing under it, and at least 3 LU under the calm music.
- Eating plays no music.
- A hunter's spawn can't raise the music: `CLOSE_RANGE` is no more than `SPAWN_HIDE`.
- Every song's loudest state is at most -15 LUFS and under -1.5 dBTP.
- No low alternating semitone in any song.
- A held note neither pulses nor wobbles, nor is harsh: every held voice moves under 1.5 dB and 8 cents at 3–14 Hz and has under 20% of its energy at 2–6 kHz (`check_held.py`). No part above the bass is a tremolo or a rebuilt tone.
- A rise fades in faster than a fall fades out.

## Tests

- `prototypes/music/check_songs.py` (2026-11-07, passed): reads every song's MP3s back. Each song's layers line up to 0.0 ms, and each loop's two sides match at 0.9993 or better. Every tier chime is 91–100% its chord's notes and 3.6–5.0 LU under the calm music, and every sting ends inside its region.
- `prototypes/music/check_audio.py <state wav> --loop` on each song's `close` and `charge` mixes (2026-11-07, passed): no clipping, true peak -1.5 to -6.5 dBTP, no jump at the loop join, at most 0.8 LU lost in mono.
- The render stops if any sample is bent more than 5 semitones from where it was recorded. The furthest now is 4.0.
- `prototypes/music/check_held.py` (2026-11-07, passed): every voice the songs hold notes on, at the notes and velocities they use, moves under 1.5 dB in loudness and 8 cents in pitch at 3–14 Hz, peak to peak, and has under 20% of its energy at 2–6 kHz. Measured on flute, clarinet and bowed vibraphone: 0.3–0.9 dB, 0.5–6.6 cents, 0–14%. For comparison, the vibrato violins and tremolo move 4.3–5.7 dB and 15–20 cents with 25–61% at 2–6 kHz; the rebuilt violins that hurt had 28–38%.
- `tools/music_playtest.py Test1` (2026-11-08, from the content folder, 14 of 14). It checks:
  - a song starts with every file loaded, its layers 0 ms apart;
  - it's calm while swimming, and growing a tier chimes;
  - a hunter near raises the tense layer to about 0.7–0.8;
  - a charge or a bite brings in the full layer;
  - being eaten cuts every layer to 0, and they come back calm after the hold;
  - on the test tank's deep cells the song changes to the Abyss;
  - there are no script errors.
- `reactive_demo.html` pressed through in a desktop browser at 375 × 812 (2026-11-07, local copy, every song):
  - Each song loads in about 0.5–0.9 s and plays. Output is about -27 to -22 dB in `swim`, -21 in `close` and -18 to -16 in `charge`.
  - A tier chime leaves the layer levels alone and picks the chord at its start, or the next one when the chord is ending.
  - Death cuts the layers to 0 and comes back after 7 s; leaving the sea drains them under its cadence and comes back after 8 s.
  - Again after the fade-in (2026-11-07, Open Water, gains read every 0.1 s): `swim` to `charge` brings the hunter layers to 35% 0.4 s after the press and 90% at about 1.3 s, the wait for the slot included; `charge` to `swim` starts on the next beat and takes them 90% of the way down about 2.8 s later. All seven re-rendered songs load in under 1 s with no console errors.
  - The sample run follows its script, nothing scrolls sideways, and every file loads.
  - Not yet tried on a phone or in Roblox.
- None of these says it sounds good. The developer judges that.

## Open questions

- **How it sounds.** The author can't hear any of it. The user approved Open Water's calm cue and called the first demo "very good" (2026-11-07), apart from the tier flourish and the eating notes, both since changed. They said the seven songs "sound good" (2026-11-07), apart from the warbling held notes, and wanted rises to fade in. After both changed, the fade-in was right but the rebuilt held notes sounded electronic and hurt; flute, clarinet and bowed vibraphone replaced them, and the user said Kelpwood's `close` now "Sounds right" (2026-11-07). The other songs' revoiced held notes haven't had a separate verdict.
- **What leaving the sea is.** No mechanic for it exists yet ([growth](growth.md), [persistence](persistence.md)): a shark reaching the beach, ending a run safely and keeping its progress, or something else. The sting is ready for whichever.
- **Which song where.** The places in the songs table, and which songs Moonlit Sea replaces at night, are proposals.
- **The report's other ideas.** It suggests a full cadence for growing a tier, but the user wants that sting subtle. It also suggests one shared death file for all songs: smaller, but every song would die the same way.
- **Resemblance.** Whether any tune resembles an existing piece needs a person's ear, or a melody search once the tunes are final.
- **On a phone in Roblox.** The timing above, the memory and CPU of three streaming layers on a 2–3 GB phone (a browser holds about 85 MB to decode one song), and whether `LoopRegion` loops with no seam. Measure on a real phone ([testing-and-performance](testing-and-performance.md)).
- **Testing with no upload.** Answered: Studio plays the music from its content folder (`tools/sfx_local.py on`, 2026-11-08).
- **Loading on a phone.** A song is silent until its four files load. On a first fetch that took 7–10 s in Studio for all 28 at once; one song on a slow phone connection is unmeasured.
- **Re-uploads.** Changing a song's render silences its old ids, so its files need uploading again at the developer's yes.
- **Rests** and the song changes by biome haven't been heard in play.
- **Instruments that join with size,** piano when small and full brass at the top sizes. Proposed, not built.
- **Sound effects** aren't designed.

## History

- 2026-11-21 — The music looks at what it follows (the state, the place, the tier, its rests) every `LOOK` 0.1 s, not every frame, and eases its layers only while one is moving, every frame as before; the fades are as long as they were, and a decision comes at most a tenth of a second later, before its wait for the song's grid. The `Why` words for the playtests are made in Studio only — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-14 — The next song loads only once the camera has been over its place for 3 s (`SONG_SETTLE`) and it could start; measured in Studio, the music's files are streamed, under 1 MB for a song — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-08 — Status built: the music is in the game, at the developer's "Can you add the music too". The new pieces:
  - `build_game.py` makes 28 Ogg files and `MusicBank.luau`, from the same renders. `songkit.render` now also writes `stings.wav`.
  - `src/client/Music` plays them: layers by state, songs by biome and night, the tier chime on `EatClass` rising, the death fall on `KILLED`, and rests.
  - `EatSounds.fighting` feeds `charge`.
  - Settings has a music slider.
  - `tools/music_playtest.py` passed 14 of 14 on Test1, the main place since that day, with local files.

  Then, at the developer's "Yes, upload all" and "upload 10 at a time", the 28 files went up ten at a time, each group after the last cleared review, and all were approved. From the uploads the playtest passed 14 of 14 again.
- 2026-11-07 — Held notes revoiced on instruments that hold still as recorded: hunter layers' held notes on a soft low flute (2–3 LU quieter), the Abyss's semitone spread to a minor ninth on clarinet and flute, bowed vibraphone in place of the glasses, and the vibrato strings back on the Abyss's drone and Moonlit Sea's chord. `musiclib.Frozen` removed; `check_held.py` now also limits energy at 2–6 kHz. The user: the rebuilt tone sounded "like a microwave or electronic button, and it hurts my ears a bit", most of all in Kelpwood's hunter-close layer.
- 2026-11-07 — Held notes hold still: no high tremolo, held strings rebuilt with no vibrato (`musiclib.Frozen`, `violin_still`, `cello_still`), the glass rebuilt so it doesn't beat, and `check_held.py` to keep them so. Rising states fade in (time constant 0.06 s to 0.5 s), still faster than falls (1.2 s). The user: held high parts sounded "like theyre warbling", and "when you enter a higher intensity, i'd like it to fade in a bit. Faster than when you go down an intensity though."
- 2026-11-07 — Six new songs, so seven in all (one per part of the bay, each differing in mode, meter, tempo and instruments). Eating no longer plays notes. The tier flourish became a quiet chime from the chord playing, with no duck, and a new sting plays when the shark leaves the sea. Every song now plays at the same loudness. The user: the tier flourish was "too loud and should probably be a bit more subtle, and it doesnt really feel like its mixing right with the music", and "eating a fish shouldnt play a thing"; they asked for research into how Minecraft, Jaws, Subnautica and sea media made their music, and for six more songs with three intensity levels and a sting for "leaving the sea successfully".
- 2026-11-06 — Created with a phone demo of three layers, eating notes and flourishes in `prototypes/music/` — the user asked for more intense instruments and "a system sorta like the goose game".
