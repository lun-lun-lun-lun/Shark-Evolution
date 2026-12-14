# Script the Sea, Layer the Bite

Claude Code can make almost every sound effect Shark Evolution needs with scripts it runs on this machine. The one family it can't synthesise convincingly, the organic crunch inside a bite, is also the most important sound in the game. NumPy and SciPy are already installed in `.cache/audio/venv` (Python 3.14). Three packages with Windows wheels finish the kit: **pedalboard** for effects, **PySDT** for physically modelled bubbles, impacts and motors, and **DawDreamer** for Faust's modal bells and bars. Real transients come from recordings that carry no licence conditions:

- VSCO 2 CE's 125 MB "Miscellania Raw" folder: bubbles, 13 metal hits, glass, chains;
- VCSL's anvil and brake drum;
- Kenney's 130 impact sounds and 100 interface sounds;
- NOAA's public-domain whale recordings.

Bite crunches can come from hand-picked Freesound CC0 food foley, or from a paid ElevenLabs layer or a local Stable Audio 3 Small SFX layer. Generic stock sounds can come from Roblox's 100,000-plus Pro Sound Effects with no upload at all.

The report lists 186 events in nine groups, each with what it should sound like:

- about 135 sounds to make now;
- 14 place ambiences;
- 13 sounds for mechanics still being planned;
- about 23 moments that should stay silent on purpose.

Most of them repeat a few dozen shared recipes. Research on satisfying effects agrees on a short set of rules:

- Build each hit from a fast transient, a body and a short tail, and exaggerate it.
- Carry weight in harmonics a phone can play (above about 230 Hz), not in sub-bass.
- Start the player's own bite on the client in the animation's frame. Players notice lag past about 100 ms, and the network adds 150–300 ms.
- Vary frequent sounds, keep signature sounds identical, and save the big treatment for rare moments.

Two of the developer's decisions shape the palette. Eating plays no pitched notes, and the music's design already gives tier-ups and deaths their own stings. So most effects should be unpitched, short and low-mid. Claude can't hear: it can screen candidates by measurement, but the developer judges every sound on a phone. Every upload goes up one at a time after their yes, and screams, shrieks, growls and loud engine loops stay out.

## Satisfying hits are layered, exaggerated and on the frame

The strongest study of what makes game audio satisfying is Hicks, Rogers, Gerling and Nacke's 2024 CHI PLAY paper. It interviewed **12 professional game audio designers** with credits on Star Citizen, Rainbow Six Siege and Elite Dangerous. Every one tied "juicy" sound to at least two of three qualities: emphasis, coherence with the game's theme and mechanics, and synesthesia, meaning tactile words such as "thick", "wet" and "gritty" ([Hicks et al. 2024](https://eprints.staffs.ac.uk/8527)). Their technical recipe was consistent: a full spectrum built by layering, **bass, which 7 of the 12 brought up**, and a short tail of distinctive texture after the hit. They described juicy sound as less realistic and more cartoon-like, confirming what the eye sees rather than reproducing it. They also warned against overdoing it: "You can over juice", and a sound "loses its juiciness if it's repeated too often". The experiments they summarise agree. Kao found that both no juice and too much juice cut play time and performance. A between-participants study of 61 players found that juicier versions of eight sound effects raised immersion, with a medium effect ([Hicks et al. 2024](https://eprints.staffs.ac.uk/8527)). For this game that means exaggerated, cartoon-leaning impacts with real weight. They play at full strength on the tear, which comes about every two seconds in a fight, and much drier on the swallow, which can come several times a second.

Practitioners split an impact into a fast transient, a body that carries most of the level, a low boom and a tail ([IRPR](https://sounddesign.irpr.agency/glossary/layering/); [Morphic](https://morphic.com/resources/how-to/how-to-layer-sound-effects)). The ear judges a transient by its speed, so it can sit lower in level and still read as sharp, and a few milliseconds of offset between transient and body change how big the hit feels. Frequent sounds need shorter bodies and tails, because long tails tire the ear ([Violet Recording](https://violetrecording.com/how-to-make-impact-sounds/)). Pitch carries strength: George Prosser's rule is that a harder impact plays higher, so a bigger, slower body plays lower ([Game Developer](https://www.gamedeveloper.com/audio/the-power-of-pitch-shifting)). Film teams sell size through the surroundings. The Meg's team turned down a roar, built the shark's voice from water forced through its mouth and gills, and gave the bite its weight with a subwoofer "whoomph" ([postPerspective](https://postperspective.com/meg-giant-shark-sound-like/)). Maneater is the warning. Its chomp mixes in lion and big-cat growls because "a real shark biting... doesn't make a lot of sound" ([GoNintendo](https://gonintendo.com/stories/361779-maneater-devs-say-they-used-lion-noises-to-create-sound-of-a-shar)). Yet one reviewer "couldn't tell if my shark was actually eating someone, even though I was hearing a crunching sound effect" ([Way Too Many Games](https://waytoomany.games/2021/05/25/review-maneater-switch/)). **A crunch alone is texture. The player also needs a hard, short jaw snap that says the bite connected.**

Timing matters as much as timbre. In the ITU's broadcast tests, viewers detected audio **about 45 ms early or 125 ms late** ([Wikipedia: audio-to-video sync](https://en.wikipedia.org/wiki/Audio-to-video_synchronization)). Kaaresoja's touchscreen studies found perceived quality dropping at 70–100 ms of touch-to-sound delay, and recommend 20–70 ms ([Kaaresoja thesis](https://theses.gla.ac.uk/7075)). Android uses part of that budget by itself: in 2021 the 20 most popular phones averaged **39 ms of round-trip audio latency**, from 28 to 56 ms ([Android Developers Blog](https://android-developers.googleblog.com/2021/03/an-update-on-androids-audio-latency.html?m=1)). So a sound that waits for the server over a 150–300 ms connection is always late.

The spec already tells the client to "Play the chomp and hide the target straight away" ([eating-and-bites](../wiki/systems/eating-and-bites.md#flow-decided)). Every sound tied to the player's own action should start on the client in the frame the animation shows it, and not earlier. Sounds that report a server decision with no exact visual frame, such as growth added or cash rolling, can arrive late without anyone noticing. The tear is the awkward case. It happens on the server's clock, so its sound fires when `TORE` arrives, together with the camera kick it belongs to.

Repetition is the main threat in a game where a grown shark eats about **7 small prey a second to hold its size** ([growth](../wiki/systems/growth.md#mass-and-the-growth-fraction-proposed)). AAA designer Bjørn Jacobsen's team logged a "nuisance score" in playtests and found that the most-played sounds mattered more than the showpieces. Splitting a door into 4 layers with 5 variations each gave 125 combinations. He also argues that signature sounds such as Mario's coin should never be randomised, for "the safety of recognition" ([A Sound Effect](https://www.asoundeffect.com/game-audio-immersion/)). Common practice adds:

- per-play randomisation of about ±2 semitones and ±1.5 dB ([IRPR](https://sounddesign.irpr.agency/guides/why-is-my-game-audio-repetitive/));
- a rule against playing the same variation twice in a row;
- culling of sounds that would start almost together, which without a limit "stack into a screech" ([teh-lemon](https://teh-lemon.github.io/articles/2010/cpg-drops)).

ABZÛ voiced up to 100 fish schools with **only 4 sound effects driven by a couple of parameters** ([Audiokinetic](https://audiokinetic.com/en/blog/abzu_game_audio)), which is the model for hundreds of fish here.

Reward sounds have the clearest numbers. The Super Mario Bros. coin is two notes a perfect fourth apart, B5 then E6 ([Wokwi](https://wokwi.com/projects/453849283066409985)). PopCap's Peggle Blast climbs one scale step per peg hit, locked to the music's current key, from only nine samples pitched up to three semitones ([Audio Gang](https://www.audiogang.org/?p=3095)). Minecraft plays its most frequent reward, the experience orb, quietly at volume 0.1 with varied pitch. It plays the level-up only every fifth level and never twice within 5 seconds ([Minecraft Wiki](https://minecraft.wiki/w/Experience)). Material Design likewise keeps "hero sounds" rare and consistent ([Material](https://m2.material.io/design/sound/applying-sound-to-ui.html)).

One rule from this research doesn't carry over. The developer has decided that "eating a fish shouldnt play a thing because its gonna be discordant when youre eating so many fish already" ([music](../wiki/systems/music.md#eating-decided)). That rules out a Peggle-style tuned note per eat, so eating's reward has to come from unpitched crunch, slosh and bubble. The music's design also already claims the two biggest moments: a tier-up chime at −27 LUFS that fits the chord playing, and a death sting of gong, low note and falling line ([music](../wiki/systems/music.md#stings-proposed)). Sound effects should leave those to it and not stack a second fanfare on top, which is the kind of "too loud" flourish the developer has already turned down once.

Direction carries meaning. In an earcon study, dissonant and low-pitched alerts were heard as signalling more hazard ([NAU](https://experts.nau.edu/en/publications/the-perceived-hazard-of-earcons-in-information-technology-excepti/)). Rising pitch contours read as positive in speech research, though no study tests this directly for game sounds. So a gain should rise and a loss, a refusal or being bitten should fall.

Reward sound also has an ethical edge. In a study of 96 gamblers, players with win sounds rated sessions as more arousing. They overestimated their wins by **24% with sound against 15% without**, and the authors suggest sound helps disguise losses as wins ([University of Waterloo](https://uwaterloo.ca/news/news/music-gamblers-ears)). The Norwegian Consumer Council's "Insert Coin" report, backed by 20 consumer groups, names compelling audiovisual design among the deceptive features of loot boxes in children's games ([Forbrukerrådet](https://www.forbrukerradet.no/siste-nytt/loot-boxes-how-the-gaming-industry-manipulates-and-exploits-consumers/)). For a teen audience the line is simple: celebrate what the player did (ate, grew, survived, finished a quest), never what they bought.

Shipped games rank sounds by how much the player needs them:

- **Overwatch** gives each enemy an importance value from its threat (who is aiming at you, who is shooting, how far away), makes enemy footsteps louder than allies', and calls loudest-sound-wins mixing "the most important feature we added" ([PC Gamer](https://pcgamer.com/how-overwatch-uses-sound-to-pinpoint-threats-you-cant-see); [PCGamesN](https://pcgamesn.com/overwatch/overwatch-devs-on-creating-a-game-you-can-play-by-sound-and-announcing-dolby-atmos-support)).
- **DICE's Frostbite** treats loudness as a stand-in for importance and culls what falls below the window ([EA](https://www.ea.com/frostbite/news/how-hdr-audio-makes-battlefield-bad-company-go-boom)).
- **Wwise's** most-used distance curve loses 6 dB per doubling of distance ([Game Developer](https://www.gamedeveloper.com/audio/hdr-audio-in-wwise-best-practices-so-far-)).
- **Material** ranks routine interface sounds fourth of five and says frequent actions may deserve no sound at all ([Material](https://m2.material.io/design/sound/sound-choreography.html)).

Here the order, highest first, should be:

1. You are being gripped, or a fighter or hunter is charging you.
2. Your own bites, tears and swallows.
3. Other sharks' bites on prey near you.
4. Others' eats, schools and ambience.
5. The HUD.

Danger is never culled. Other players' routine eats are the first to go.

The ear is most sensitive between **2 and 5 kHz**, the ear canal's resonance ([Wikipedia: equal-loudness contour](https://en.wikipedia.org/wiki/Equal-loudness_contour)). In psychoacoustic annoyance models, sharpness (high-frequency weight) and roughness (fast fluctuation heard as buzz) join loudness as the main terms ([arXiv](https://arxiv.org/html/2509.16901v1)). That matches this project's own evidence. The rebuilt string tones the developer said "hurt my ears" held **28–38% of their energy at 2–6 kHz** ([music](../wiki/systems/music.md#layers-proposed)). Brightness should come from short transients, not sustained tones. Short sounds also sound quieter than their peak suggests: a 5 ms tone needs about 17 dB more level than a 200 ms tone to sound as loud at low levels ([ASA abstract](https://auditory.org/asamtgs/asa93ott/4aPP/4aPP8.html)). So UI ticks can stay soft simply by staying short.

| Rule | Starting number | Evidence |
|---|---|---|
| The player's own action sounds start on the client in the animation frame | Under about 70 ms from touch; never more than 45 ms early | [ITU via Wikipedia](https://en.wikipedia.org/wiki/Audio-to-video_synchronization); [Kaaresoja](https://theses.gla.ac.uk/7075) |
| Hits are transient + body + low weight + short tail | Transient 5–15 ms; tails short on anything frequent | [Hicks et al.](https://eprints.staffs.ac.uk/8527); [Violet Recording](https://violetrecording.com/how-to-make-impact-sounds/) |
| Bigger means lower, longer and heavier in the low mids | About 3.7 semitones down per doubling of length (my derivation, below) | [Prosser](https://www.gamedeveloper.com/audio/the-power-of-pitch-shifting); [The Meg](https://postperspective.com/meg-giant-shark-sound-like/) |
| Vary what repeats | 4–6 variations per layer, ±1–2 semitones, ±1.5 dB, no repeat | [Jacobsen](https://www.asoundeffect.com/game-audio-immersion/); [IRPR](https://sounddesign.irpr.agency/guides/why-is-my-game-audio-repetitive/) |
| Keep signature sounds identical | One version | [Jacobsen](https://www.asoundeffect.com/game-audio-immersion/) |
| Frequent rewards stay quiet; rare ones are rate-limited | About 0.1 of a hero sound's level; never twice in 5 s | [Minecraft Wiki](https://minecraft.wiki/w/Experience) |
| Cap bursts | 2–3 voices per sound type; 20–30 voices is a phone's risk zone | [Plarium via DOU](https://gamedev.dou.ua/blogs/mobile-audio-challenges-and-their-solutions/?hl=en) |
| Rank by threat | Danger bypasses voice limits | [Overwatch](https://pcgamer.com/how-overwatch-uses-sound-to-pinpoint-threats-you-cant-see) |
| Gains rise; losses, refusals and harm fall | Low and dissonant reads as hazard | [NAU](https://experts.nau.edu/en/publications/the-perceived-hazard-of-earcons-in-information-technology-excepti/) |
| Celebrate deeds, not spending | No jingles on purchases | [Dixon et al.](https://uwaterloo.ca/news/news/music-gamblers-ears) |
| Keep sustained 2–5 kHz energy low | Well under the 28–38% the developer found painful | [Equal-loudness](https://en.wikipedia.org/wiki/Equal-loudness_contour); [music](../wiki/systems/music.md#layers-proposed) |

## Phone speakers, muted players and Roblox's moderators narrow the target

Cheap phones play almost nothing low. Notebookcheck measured bass (100–315 Hz) about **30% below its median on the mono Redmi 14C**, and about 21% below even on the iPhone 16 ([Notebookcheck Redmi 14C](https://www.notebookcheck.net/Xiaomi-Redmi-14C-smartphone-review-Budget-phone-with-a-faster-screen-than-the-iPhone.928052.0.html); [iPhone 16](https://www.notebookcheck.net/Apple-iPhone-16-smartphone-review-More-innovations-than-you-would-think.908118.0.html)). GSMArena describes the Galaxy A16 5G's "single, bottom-firing speaker" as having "practically no bass" ([GSMArena](https://m.gsmarena.com/samsung_galaxy_a16_5g-review-2758p3.php)). One Android build even switched on a 450 Hz high-pass on the speaker on purpose ([AOSP commit](https://ara-mdk.googlesource.com/device/samsung/tuna/+/41f2d8f07b1f698ed5f5b49dd287b14394da3231%5E%21/audio/audio_hw.c)). The music page already works to "A phone speaker plays little below about 230 Hz" ([music](../wiki/systems/music.md#layers-proposed)).

So every effect's identity must survive a 300–400 Hz high-pass and mono summing. The weight of a big shark has to sit in harmonics. The usual trick is to copy the low layer, high-pass the copy around 120–200 Hz and saturate it lightly, so its overtones land at 250–700 Hz where phones still play ([LANDR](https://blog.landr.com/make-bass-audible-phone-speakers)). Many budget phones have one speaker, so left versus right can never be the only clue to where a threat is.

Many players will hear nothing at all. A 2022 vendor survey of 2,400 mobile gamers found that **only 8% play with game sound on** ([TapResearch](https://blog.tapresearch.com/how-sound-preferences-impact-player-engagement)). 2013 telemetry said 73% had the volume at 10% or higher ([Destructoid](https://destructoid.com/73-of-mobile-gamers-play-with-the-volume-on)). Neither figure is solid. Both say a sound must only ever back up something visible, which the HUD's rule that "no state is shown by colour alone" already assumes ([ui](../wiki/systems/ui.md)).

Haptics can stand in for some of it. `HapticEffect` has been fully released since 2025-09-16 for most iPhone, Pixel and Galaxy phones, with presets and custom millisecond waveforms ([HapticEffect](https://create.roblox.com/docs/reference/engine/classes/HapticEffect.md); [DevForum](https://devforum.roblox.com/t/full-release-you-can-now-publish-haptic-effects-in-your-experience/3660577)). Google's own guidance is blunt: "Given the choice of buzzy haptics or no haptics for touch feedback, choose no haptics". Low-end actuators "tended to produce buzzy long vibrations", and too much vibration makes users turn haptics off ([Android](https://developer.android.com/develop/ui/views/haptics/haptics-principles)).

**That conflicts with the decided rule that "every successful eat plays a `HapticEffect` pulse"** ([input-and-controls](../wiki/systems/input-and-controls.md#actions-decided)). At seven eats a second that would be continuous buzzing on a cheap phone. The decision entry should be revisited before it is built: pulses on tears, grips and tier-ups, and at most about one a second for eats.

Loudness targets for handheld games come from Sony's audio working group: **−18 LUFS integrated, ±2 LU, measured over at least 30 minutes of play** ([Designing Sound](https://designingsound.org/2012/07/30/video-games-and-loudness-standards-interview-with-sonys-garry-taylor/)), with peaks at or below −1 dBTP. Mobile mixes also need a smaller loudness range than console mixes, because noise around the player masks quiet passages ([Designing Sound](https://designingsound.org/2013/02/20/different-loudness-ranges-for-console-and-mobile-games)).

The game's music already sets the frame. `swim` measures about −23 LUFS, `charge` −15, and the tier chime −27 ([music](../wiki/systems/music.md#layers-proposed)). A tear has to cut through `charge`, since fights put the music in its loudest state. An eat plays over the quietest. The safest way to manage that is to upload every file with headroom, about −6 dBFS true peak, and set its level in-game, since an `AudioPlayer`'s volume runs from 0 to 10 ([AudioPlayer reference](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)). That also keeps hot files out of moderation's way.

The engine side is settled enough to plan. Roblox now says `Sound`, `SoundGroup` and `SoundEffect` are "discouraged in favor of" the Audio API ([Roblox](https://create.roblox.com/docs/audio/objects)). A Roblox audio engineer said one AudioPlayer with an emitter and a listener "performs comparably to one `Sound`" ([DevForum](https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873?page=14)). The Audio API gives the game what it needs:

- an `AudioCompressor` with a `Sidechain` pin that ducks one stream under another ([AudioCompressor](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioCompressor.yaml));
- an `AudioLimiter` that "responds instantly" to stacked sounds ([DevForum](https://devforum.roblox.com/t/new-audio-api-features-directional-audio-audiolimiter-and-more/3282100));
- custom distance curves of up to 400 points ([AudioEmitter](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioEmitter.yaml)).

Four engine facts decide how to wire it:

- **An AudioPlayer doesn't overlap itself.** Staff recommend copying and pooling players ([DevForum](https://devforum.roblox.com/t/audioplayer-playing-should-overlap/4055469)).
- **`PreloadAsync` reportedly does nothing for AudioPlayers** ([DevForum](https://devforum.roblox.com/t/can%E2%80%99t-preload-audio-players-using-preloadasync/4819196)), so players have to be created early and kept alive.
- **A server-side `Play` replicates to every client** ([AudioPlayer](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)).
- **Acoustic simulation can switch itself off to save frame rate.** It reached full release on 2026-09-22 with that caveat, and it treats every part as a wall by default ([DevForum](https://devforum.roblox.com/t/full-release-acoustic-simulation-emit-audio-with-presence/4307121)).

So every effect plays on the client, from the events the game already sends: `FishAlive`, `Wounded`, `EnemyGrip`, `FishScatter`, and splashes worked out locally ([networking](../wiki/systems/networking.md#channel-1-blink-events-reliable)). Effects play through a fixed pool of kept-alive players and a small set of movable emitters. Acoustic simulation stays off. One listener runs through a low-pass `AudioFilter` that flips when the camera crosses the surface. Music stays wired straight to the output so it keeps its stereo. A starting voice budget of 16–24 world voices, with 2–3 per sound type, sits far below the roughly 300 sources where desktop developers report trouble ([DevForum](https://devforum.roblox.com/t/new-audio-api-features-directional-audio-audiolimiter-and-more/3282100)). Like everything about phone cost, it needs a MicroProfiler capture on a real low-end phone.

Moderation is the hard edge. Roblox's archived Community Guidelines of 2021–2022 banned audio with "Excessive loudness, screaming, or high-pitched noises". The current Community Standards no longer contain those words, but enforcement still quotes them ([Open Terms Archive](https://autoritedelaconcurrence.github.io/markdowndiff-demo/data/diffs/Roblox/Community%20Guidelines.html); [DevForum](https://devforum.roblox.com/t/constant-bans-for-uploading-distorted-audio/2088697)). Developers report two cases:

- a bulk upload of zombie groans drew a permanent ban, lifted about two days later ([DevForum](https://devforum.roblox.com/t/permanently-banned-for-disruptive-audio/3533489));
- four full-volume engine loops drew an instant termination, reduced to a warning after 25 days ([DevForum](https://devforum.roblox.com/t/falsely-and-instantly-terminated-for-disruptive-audio-on-upload-of-car-sounds/3569157)).

Roblox's maturity rules also count sound:

- "shrieking or screaming" and "loud or heavy breathing, a pounding heart" are fear content at Mild;
- unrealistic violence stays Mild;
- "dismemberment, mutilation, severed/severing body parts" are Restricted, for verified adults ([Roblox content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)).

The game removes limbs from avatars, so its sounds must stay as toy-like as its visuals. People never scream, cry or crack. Giants moan rather than snarl. Engines and gulls go up quiet, or come from the Creator Store with no upload. The project's upload rules (look first, show the developer, wait for a yes to that upload, no batches) are written for art. The music page already applies them to audio ([music](../wiki/systems/music.md#on-roblox-proposed)), and they should be extended to effects explicitly in `AGENTS.md`.

Testing without uploading is still unproven. Copying a file into Studio's `content/sounds` is the audio counterpart of `tools/fish_local.py`, but reports since 2023 say new files fail to load there ([DevForum](https://devforum.roblox.com/t/how-would-i-import-an-audio-file-without-uploading-it-to-roblox/3000792)). A two-minute test with one throwaway file settles it. If it fails, the whole sound system can still be built on Studio's built-in sounds and Creator Store placeholders.

## Code, CC0 recordings and Roblox's catalogue cover all but the crunch

This machine has an **NVIDIA RTX 3070 with 8 GB** and about 16 GB of RAM. The audio venv runs Python 3.14.4 and holds numpy 2.5.4, scipy 1.18.1, soundfile 0.14.0, pyloudnorm 0.2.0 and mido 1.3.3. ffmpeg, SoX, Csound, SuperCollider, Faust and FluidSynth aren't on the PATH (checked 2026-11-07). That's already enough for whooshes, bubbles, beds and UI tones, and for every technical check, without installing anything.

Three installs widen it, each a download the developer should approve:

- **pedalboard** 0.9.26 (GPLv3): Windows wheels for Python 3.10–3.15; reverb, convolution, filters, compression, limiting, pitch shift and VST3 hosting ([PyPI](https://pypi.org/project/pedalboard/)).
- **PySDT** 0.1.2 (GPLv3): wraps the Sound Design Toolkit's physically informed `Bubble`, `Impact`, `Resonator`, `DCMotor`, `Explosion` and `Scraping` models ([PyPI](https://pypi.org/project/pysdt/)). Its cp312-abi3 wheel should load on Python 3.14 through the stable ABI. That's my reading, not yet tried.
- **DawDreamer**: renders Faust instruments offline on Windows ([GitHub](https://github.com/DBraun/DawDreamer)). Faust's library has modal bells, marimba bars and single-mode filters for building metal ([Faust physmodels](https://faustlibraries.grame.fr/libs/physmodels/)).

The recipes are documented. The SDT bubble is an exponentially decaying sine set by radius and depth, with a rise factor of **0.1 as the typical value for bubbles in water** ([SDT docs](https://sdt.lim.di.unimi.it/docs/API/v2.2-078/group__bubbles.html)). Each bubble rings at about 6.52 kHz divided by its diameter in millimetres ([Langlois, Zheng and James](https://history.siggraph.org/learning/toward-animating-water-with-complex-acoustic-bubbles/)). Andy Farnell's *Designing Sound* has 35 worked practicals, from bubbles, running water and switches to motors, jet engines, helicopters, explosions and menu sounds ([MIT Press](https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/8375/designing_sound.zip/index.html)).

The best evidence that synthesis can pass for recording comes from Moffat and Reiss (2018). Across eight sound classes and 66 samples, **additive synthesis was the only method not significantly different from the recorded reference in every class** ([Crossref](https://api.crossref.org/works/10.1145/3165287)). The classes aren't known here, so this says nothing about bites. The GPL licences bind the tools, not the WAV files they render. That's my reading, not a sourced statement.

The project's own CC0 orchestral libraries hold more effects than the music needed. VSCO 2 CE's `Miscellania Raw` folder is about 125 MB in 159 files. Fetched through `prototypes/music/fetch_samples.py`'s hash-checked route, it is the cheapest first download. It contains:

- 3 bubble recordings;
- 13 metal hits;
- 8 glass breaks;
- chain grinds and loops;
- brick scrapes;
- 20 glockenspiel glissandi.

Elsewhere in VSCO 2 CE there are 22 trombone falls and 25 buzzes, and a varied metal percussion set: brake drum, cowbell, flexatone, bell-tree scrapes ([VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)). VCSL adds 9 anvil hits, 17 brake-drum hits, ratchets, slapsticks, vibraslaps, an ocean drum, woodblocks, claves and hand bells ([VCSL](https://github.com/sgossner/VCSL)). VSCO's `alien` set and 14 unlabelled `za*` files need the developer's ear before any use.

Kenney's audio packs are CC0, including Impact Sounds (130 files), Interface Sounds (100), UI Audio, Casino Audio and RPG Audio ([Kenney](https://kenney.nl/assets/category:Audio)). NOAA and the US Navy's SanctSound humpback and fin whale recordings are listed as CC0 on data.gov ([data.gov](https://catalog.data.gov/dataset/humpback-whale-sound-production-recorded-at-sanctsound-site-hi01_01)), real raw material for whales and giants once pitched into a phone's range. Freesound holds more than 700,000 sounds ([Wikipedia](https://en.wikipedia.org/wiki/Freesound)). Commercial use of its API is "negotiated on a case by case basis" with Universitat Pompeu Fabra ([Freesound](https://freesound.org/help/tos_api/)), so CC0 food foley for bites should be picked by hand on the website and logged with its URL and hash.

Other libraries come with conditions. **Sonniss rewrote its GDC bundle licence on 2026-08-27.** It now says sounds "unmodified, modified or re-designed" remain licensed material that may not be supplied "as sound effects", and it bans AI training ([Sonniss](https://sonniss.com/gdc-bundle-license)). So the earlier advice that layering moves a Sonniss sound outside the restriction no longer holds. A private Roblox asset used only by this game reads as part of the finished game. A Creator Store release plainly doesn't. Other sources:

- **Pixabay** forbids standalone redistribution, and its API has no audio endpoint ([Pixabay](https://pixabay.com/api/docs/)).
- **BBC Sound Effects** needs a paid licence for commercial use ([Freesound forum](https://freesound.org/forum/legal-help-and-attribution-questions/45079)).
- **Soundly** clears its free library for games but is a desktop app with no scripting route ([Soundly](https://getsoundly.com/faq/can-i-use-the-sounds-in-a-video-game/)).

**Roblox's own catalogue removes uploads entirely for the sounds it covers.** In March 2022 Roblox began adding "over 100,000 professional SFX to the catalog in partnership with Pro Sound Effects", for public use, named with an "(SFX)" suffix ([DevForum](https://devforum.roblox.com/t/update-changes-to-asset-privacy-for-audio/1715717)). Any experience plays them by asset ID with no import and no moderation exposure for the account. That matters more than usual given the ban this year. An agent can search them by code with `AssetService:SearchAudioAsync` and its keyword, duration and tag filters ([AssetService](https://create.roblox.com/docs/reference/engine/classes/AssetService); [AudioSearchParams](https://create.roblox.com/docs/reference/engine/classes/AudioSearchParams)). It can measure a candidate's samples with `AudioPlayer:GetWaveformAsync` before anyone listens.

There are catches. There's no file to edit, so layering happens at runtime with two players and effects. A sound moderated later vanishes from the game. Whether `SearchAudioAsync` runs through Studio's MCP since the 2026-11-04 restrictions is untested. One 2023 measurement found a Roblox-uploaded clip using about 0.1 MB of client memory against 7.5 MB for a user upload ([DevForum](https://devforum.roblox.com/t/user-uploaded-audios-use-much-more-client-memory-than-roblox-uploaded-audios/2196654)). If that holds on phones, catalogue sounds are also cheaper. Stock sounds fit the catalogue well: splashes, surf, gulls, engines, aircraft. The signature bite doesn't.

For the organic layers, only a few generators can ship in a commercial game:

| Generator | Runs | Can ship? | What matters |
|---|---|---|---|
| ElevenLabs SFX v2 | Hosted API | Paid plans yes; free plan no ([ElevenLabs](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform/llms.txt)) | Deprecated, removed 2027-03-01; up to 30 s; `wav_48000` output; Starter $6 ([docs](https://elevenlabs.io/docs/capabilities/sound-effects)). Cost per call conflicts (40 credits/s against "per generation"); measure one call |
| ElevenLabs SFX v3 | Hosted API | Not yet: "limited access" since 2026-10-29, and beta output has no commercial licence | Claims fewer artefacts on gongs and chimes, with no published benchmark ([DataStudios](https://www.datastudios.org/post/elevenlabs-sfx-v3-sound-effects-model-elevencreative-elevenapi)) |
| Stable Audio 3 Small SFX | Local, 2.27 GB weights plus encoder; a CPU port exists | Yes under $1M revenue (Community License, plus Gemma terms) | Trained on 806,284 licensed AudioSparx clips plus filtered CC Freesound audio ([card](https://huggingface.co/stabilityai/stable-audio-3-small-sfx)); best-documented data |
| Stable Audio Open 1.0 / Small | Local | Same licence ([Stability](https://stability.ai/license)) | 47 s and 11 s; "better at generating sound effects and field recordings than music" ([card](https://huggingface.co/stabilityai/stable-audio-open-1.0)) |
| MOSS-SoundEffect v2.0 | Local, 11.2 GB | Apache-2.0 | No training data disclosed; CUDA 12.8 and `torch.compile`; no Windows instructions ([card](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0)) |
| MMAudio, AudioX, Woosh, AudioGen, AudioLDM 2, Tango 2 | Local | No: non-commercial weights ([MMAudio](https://github.com/hkchengrex/MMAudio); [Woosh](https://github.com/SonyResearch/Woosh)) | Ruled out |

No independent test compares any of these on bites, crunches or underwater sounds. One guide notes that "the transient (the first ~20 ms) matters most" and that generators smear it ([Cinevva](https://app.cinevva.com/guides/ai-sound-effect-generators)). So a generated crunch should be used as a body layer under a scripted or recorded snap, never shipped raw. Diffusion models trained on small sets can also replicate their training audio ([MERL, ICASSP 2024](https://arxiv.org/abs/2310.10604v1)). Library sounds should never be fed into one, since Sonniss and Pixabay ban machine-learning use.

| Sound family | First choice | Fallback | Expected quality (my judgement) |
|---|---|---|---|
| Bites and crunches | Scripted snap + CC0 food-foley crunch (celery, apple, walnut) + wet tail + size thump | ElevenLabs v2 or Stable Audio 3 body layer under the scripted snap | Fair to good; the hardest item |
| Bubbles, gulps' tails | PySDT or NumPy Minnaert model | VSCO bubbles | Very good |
| Metal hits (cage, subs, ships) | VSCO metal hits, VCSL anvil and brake drum | PySDT impact into a modal resonator; Faust bells | Very good |
| Splashes | Creator Store or CC0 splash + synthesised bubble tail | Generator body | Good |
| Engines and props | Creator Store engines (no upload) | PySDT motor or Farnell recipes, uploaded quiet | Good at a distance |
| Whales, giants | NOAA CC0 whale calls pitched and filtered | Trombone buzzes for comedy | Unknown; the developer's ear decides |
| Ambience beds | Synthesised beds + sparse bubbles + a SanctSound layer | Stable Audio loops | Good |
| UI, coins, quest chimes | Synthesis or Kenney Interface; VSCO glockenspiel and VCSL hand bells, tuned | rFXGen presets | Very good |

**Judging without ears needs three layers of screening, then the developer's ear.** The first layer is technical: format, length, clipping, true peak, leading silence, tail fade, DC offset, noise floor and loop seams. numpy and pyloudnorm do all of that today. The second is psychoacoustic. MoSQITo (Apache-2.0) implements ISO 532-1 time-varying loudness, DIN 45692 sharpness and Daniel and Weber roughness ([MoSQITo](https://mosqito.readthedocs.io/en/latest/source/user_guide/scope.html)). Sharpness is the best guard against both the developer's sensitivity and the "high-pitched" moderation text, and roughness flags buzz. The third is learned scores: AudioCommons' timbral models (hardness, depth, brightness; no longer maintained) and Meta's audiobox-aesthetics production-quality score. Both need PyTorch or librosa ([timbral_models](https://github.com/AudioCommons/timbral_models); [audiobox-aesthetics](https://github.com/facebookresearch/audiobox-aesthetics)).

None of these is validated on game effects. Moffat and Reiss found only one objective measure that tracked listeners well ([DAFx](https://dafx.de/paper-archive/details/7RJC1dIa-fP4C36RwNRxGw)). So use them only to compare a candidate with a sound the developer has already approved, never to approve one. Simple measures the agent can compute in NumPy do most of the work:

- attack time from 10% to 90% of the envelope;
- spectral centroid and how it falls over the sound;
- the share of energy above 300 Hz after a phone high-pass;
- the share at 2–5 kHz;
- how far apart the variations are from each other.

Then the agent builds a small labelled HTML listening page, as the music prototype did. The developer hears it on a phone and keeps Jacobsen's nuisance log in playtests.

## The game needs about 150 sounds, from a jaw snap to a coin landing

The game has no sound effects yet. A search of `src/` finds no audio, the wiki lists them as not designed, and Settings has "no Sounds row" ([ui](../wiki/systems/ui.md#hud-v2-in-the-game-built)). The tables below list every event that should make a sound or should deliberately stay silent: 186 rows, of which about 23 are deliberate silences, 14 are place beds and 13 are planned mechanics. Each row gives its trigger and status from the specs and code, what it should sound like, and where to get it. The recipes are starting points for an agent that can't hear, drawn from the practice cited above. Not one has been checked by ear, and the developer hasn't judged any of them.

Six conventions apply throughout:

- **Pitch by size.** Shift each layer by about **+4 − 3.7 × log₂(Length ÷ 7.9) semitones**. A starter lemon shark plays at +4, a lemon grown 3× at about −2 and an XXL at about −8. This is my compression of the notes' per-tier suggestion, since a true 1/length rule would drop 39 semitones.
- **Prey sounds key off real length**, not the drawn length, which runs up to 2.4× for small fish ([fish-simulation](../wiki/systems/fish-simulation.md#tier-a-calm-schools)).
- **Underwater path.** Every world sound passes the listener's filter. Sounds from above the water lose 15–20 dB and drop to a 500–800 Hz low-pass while the camera is under.
- **Rate limits.** The code's own constants double as sound limits: `BITE_MOVE_COOLDOWN` 0.3 s, `SPLASH_COOLDOWN` 0.3 s, `NEEDS_COOLDOWN` 1.5 s, `BOOST_ROLL_COOLDOWN` 3 s, `SCATTER_COOLDOWN` 6 s and the alert line's 2.9 s.
- **Variation.** Anything that fires more than once a second gets 4–6 variations per layer and no immediate repeat.
- **Silence is a choice.** Rows that say "silent" mean it.

### The bite is the core loop, so it gets the most care

Eating whole and fighting are where players spend their time. The specs give exact sync points ([eating-and-bites](../wiki/systems/eating-and-bites.md#fights-proposed); [animation](../wiki/systems/animation.md)):

- the bite move, with peak gape at 0.13 s;
- a thrash of 0.8–1.25 s;
- `TORE`, when the chunk reaches the jaws in 0.16 s and is swallowed 0.34 s later;
- a 0.4 s throw and a 0.45 s yank;
- a 0.8 s lockout before the next bite.

The design follows ABZÛ, whose grouper eating a yellowtail was "an apple chomp" plus the designer gulping water ([Giant Squid](https://giantsquidstudios.com/Audio-Narratives)). It also follows the Foley tradition for flesh and bone ([Gizmodo](https://gizmodo.com/the-surprising-objects-used-to-make-gruesome-sounds-on-1695253108)):

- celery for bone breaks;
- walnuts for crushing;
- soaked chamois for wet squish.

| Sound | Fires on (status) | Should sound like | Make it from |
|---|---|---|---|
| Jaw snap | Every bite move, at most every 0.3 s; predicted on the client (built) | Two hard clicks 20–40 ms apart, each 5–15 ms, centred 1–3 kHz like a woodblock or castanet, over a 150–300 Hz knock pitched by size. The "it connected" cue Maneater lacked | VCSL woodblock or claves, Kenney Impact, synthesised knock |
| Suction slurp | Snap prey (length ratio under 0.35) enters the 40° suction cone and flies into the mouth over `SUCK_TIME` 0.18 s; bursts of up to 5 from a school (built) | A short wet "thwup": noise band-passed 300 Hz–2 kHz rising over 80–120 ms into one small bubble (1–3 kHz), ending as the copy reaches the mouth. No pitched note. About 20 dB under a tear | NumPy noise + PySDT bubble; cull a second slurp within 60–100 ms; 2 voices |
| Swallow gulp | Prey swallowed whole: within `BITE_REACH` 0.6 lengths, copy into the mouth over 0.36 s, 6 blood cubes; at most 2.5 a second (built) | The snap, then a gulp: a sine falling about 400 → 150 Hz over 120 ms with a 300 Hz bubble. Bigger prey add a short crunch (apple or celery, 80–150 ms) | Freesound CC0 apple and celery foley + synthesis; 5 variations |
| Big swallow | Prey near the top of the shark's size step: a sunfish for a starter, a person from M, the cage tour boat for a great white (built) | The gulp pitched down by prey mass, a water inrush (noise 150–800 Hz over 250–400 ms) and a bubble burst. Vehicles add their material's crumple (next table) | Layered |
| Growth confirmed | `EATEN`: "+3.0%" rises over 0.9 s and the size ring sloshes, 150–300 ms after the bite on a bad network (built) | Nothing, or a slosh no louder than a hover tick matching `slosh(3)`. Never a note | NumPy |
| Needs M | Prey 7 or more steps up, or a hazard or hunter above the shark, touches the mouth; dim popup, at most every 1.5 s (built) | A soft muted "thunk": two low wooden knocks falling a step (about 300 then 250 Hz), 120 ms in all, no teeth. Distinct from a nick, so players learn the size gates by ear | VCSL woodblock pitched down |
| Hold starts | `GRABBED` or `LATCHED`: bitten by its real body, jaw clamps to 14°, thrash eases in at 14/s (built) | The snap plus a heavier clamp: a 40–60 ms compressed thud and a short squish (chamois press, under 150 ms) or the material's first impact | Layered |
| Thrash loop | 0.8 s at size gap 0 up to 1.25 s at gap 3; head whips ±36° at 4.2 Hz; prey curls at 3.2 Hz; two blood cubes every 0.12 s (built) | One loop, not a sound per swing: churned water (noise low-passed at 1.2 kHz) pulsing at the head's 4.2 Hz, wet chewing and the prey's fin flutter. Level and brightness follow bite weight (0.3–1); fades in at 14/s and out at 7/s like the animation | NumPy + CC0 foley; one voice |
| Towing | Tug share under `TOW_AT` 0.55: the prey hangs from your jaws (barracuda 0.24) (built) | Your water rush plus a tight rubbery strain (noise band 300–600 Hz rising with share). It should sound like you're winning | Synthesis |
| Being towed | Share 0.55 or more: mini-sub 0.62, cachalot 0.99 (built) | Heavier, lower churn, your rush pulled backwards (3 semitones down), and the prey's own sound close, such as a sub's propeller revving. It should sound like you're losing | Synthesis |
| Tear | `TORE` on the server's clock: chunk to the jaws in 0.16 s, held 0.34 s, swallowed; camera kick 0.75 × weight; about every 2 s (built) | The biggest sound in the game, on the camera kick: a rip (noise band rising 300 → 900 Hz over 150–250 ms, like a slow chamois pull), the material's crunch, a chunk-off pop (sine falling 900 → 300 Hz over 60–90 ms plus a 600–1,200 Hz bubble) and a low whoomph (sine 120 → 50 Hz with its 2nd and 3rd harmonics) that lengthens with size. The gulp follows 0.34 s later | Layered; 4–6 variations per material |
| Throw and yank | Prey flung at 3 lengths/s (18–80 studs/s) for 0.4 s; the shark shoved at 1.6× swim speed for 0.45 s (built) | One water whoosh, a noise band sweeping down over 300–400 ms, lower and longer for bigger prey. It covers the yank too, so two whooshes don't blur | Synthesis |
| Nick | Gap 4–6: a sliver, and the shark bounces off (`NICK_RECOIL` 0.6, kick 0.45 × weight); always on a fighter jet (built) | Glancing: teeth skidding (noise high-passed at 2 kHz, 40–80 ms) and a soft rubbery bonk (sine 200 → 120 Hz, 60 ms). No crunch, about half the tear's loudness. On ships and subs a dull hull "dong" replaces the bonk | Synthesis + metal recipe |
| Let go | `RELEASED`: something hit you, the server moved you, or another shark ate the prey (built) | Silent, or a soft slip (a 60 ms noise sweep) | Synthesis |
| Carcass bite | `TEAR_DEAD` 0.35 s hold, thrown half as far (built) | The tear without struggle or thrash loop: snap, short rip, soft crunch | Reuse |
| Scavenge | A second shark takes 0.5 of a held prey's portion at once (built) | A quick snap and a short rip, no hold | Reuse |
| Prey dies | Down to 0.35 of its body or the head gone; falls apart and sinks, rolling over 2.2 s (built) | One last, deeper crunch, then the bone cascade (below) | Reuse |
| Finished | `FINISHED`: the last chunk eaten; bones fade over the last 1 s of 5.5 s (built) | A final gulp. A person "goes in a burst": a short cartoon pop burst | Reuse |
| Hunter swallowed | `HUNTER_KILLED` (built) | The big swallow with the hunter's material. The music's `close` layer dropping is the relief, so no fanfare | Reuse |
| Golden prey | Spec, not built: a rare golden version of any prey; alert within 120 studs | Near it, a faint shimmer of sparse soft bell tings (1–3 kHz, long decay). Eaten, the normal eat plus one soft glockenspiel tine | VSCO glockenspiel, tuned (see the HUD section) |

### Material decides what a tear sounds like, and the cage is steel

What spills from a bite already says what a creature is made of:

- grey from the subs, the shark cage and the big ships;
- brown from the fishing boat;
- orange sparks from aircraft;
- blue from crabs and squid;
- red from everything else ([EatConfig](../src/shared/Eating/EatConfig.luau); [sections-and-skeletons](../wiki/systems/sections-and-skeletons.md#whats-inside-proposed)).

The tear's crunch layer should follow the same split. For metal, modal synthesis sums decaying inharmonic partials, with each mode's own decay; it shipped in *Crackdown 2* ([Microsoft Research](https://www.microsoft.com/en-us/research/?p=186041)). Aquaman's metal hits were sword hits pitched down, steel girder impacts and explosions layered together. The team found that "overly rounded sounds vanished under music", while sounds too percussive stopped reading as underwater ([A Sound Effect](https://asoundeffect.com/aquaman-sound/)). Several kinds never come apart, so they only need the whole-eat sounds: reef fish, sardines, tuna, squid, hermit crabs, gulls, jellyfish, pufferfish, eels and volt jellies ([sections-and-skeletons](../wiki/systems/sections-and-skeletons.md#which-models-proposed)).

| Prey (spill) | Tear and crunch should sound like | Make it from |
|---|---|---|
| Bony fish: barracuda, sunfish, stingray, leedsichthys (red) | Crisp and springy: a celery snap layered with an apple bite and a short wet squish under 150 ms, pitched down for big fish | Freesound CC0 food foley; celery after [Barbanell](https://gizmodo.com/the-surprising-objects-used-to-make-gruesome-sounds-on-1695253108) |
| Sharks, all 34 NPC species (red, cartilage) | Rubberier than bone: a lettuce or cabbage crunch, more squish, less snap | Lettuce after [Costanzo](https://www.mentalfloss.com/article/91335/how-foley-artists-use-food-make-sound-effects) |
| Whales: orca, cachalot, Moby (red) | A huge low tear: blubber squelch pitched 7–12 semitones down but kept under 400 ms so it stays cartoon. Big ribs crack like a bundle of celery | Pitched foley + whoomph |
| Turtles: sea turtle, ancient turtle (red) | A shell crack: a walnut crush plus a hollow knock at 800 Hz–1.5 kHz; the belly bars clack like wood | Walnut foley + resonant knock |
| Giant crab (blue) | Bright, dry and short: a walnut crunch and a small hollow knock; limbs snap off like twigs; its 12 loose bones clatter | Foley + knocks |
| Giant squid, kraken (blue) | No bones: a rubbery squelch and suction-cup pops, as The Meg made squid suckers with plungers on a windshield ([postPerspective](https://postperspective.com/meg-giant-shark-sound-like/)); a beak click at the head | Foley + synthesis |
| Whole-only soft prey: jellyfish, volt jelly, small squid (pale, cyan, blue) | A gelatinous bloop for the gulp: a wobbling 200–400 Hz sine with fast vibrato, nothing hard | Synthesis |
| Seagulls (whole only) | A feathery flutter and a light crunch at the surface, above-water mix | Synthesis + foley |
| People, R6 and R15 (red burst, no spurts) | A toy: a plastic click-pop per limb (a hard 2–4 kHz click under 10 ms plus the chunk-off pop), no squish, no crack, no voice. Swallowed whole from M: the gulp without its wet layer. A brick-snap feel suits the stud art | Synthesis; keep it as cartoonish as the visuals |
| Fishing boat (brown) | Wood: a dry splinter crack (a 2–5 kHz burst under 30 ms with 3–4 resonant ticks) and a hollow hull thud at 100–250 Hz, with no ring, since small boats shouldn't ring | VCSL slapstick and woodblock + synthesis |
| Shark cage tour boat (grey) | **The crash of metal.** Teeth strike the bars: 2–3 scrapes of noise high-passed at 2–6 kHz, 20–60 ms each, after The Meg's handsaws and rake on a water-filled container. Then the bars ring: 6–10 inharmonic partials on a 300–600 Hz fundamental, ringing 0.6–1.2 s, the higher partials dying faster. They rattle: the hit retriggered 2–4 times 30–60 ms apart. The cables add a chain clank and the catamaran a hull thud. An L shark crushing it adds a bending-steel groan (a resonant sweep 300 Hz–1.2 kHz with stick-slip jitter); a great white swallowing it whole gets a crumple and the big gulp | VSCO metal hits and chain grind, VCSL brake drum, PySDT impact into a resonator |
| Mini-sub, attack sub, big sub (grey) | Thick steel that booms rather than shrieks: a fundamental at 80–200 Hz ringing 1.5–3 s, partials above 3 kHz cut. Bulkheads crack as dull clanks and the propeller sputters as it dies | VCSL anvil, gongs; Faust modal model |
| Cruise ship, aircraft carrier (grey) | Almost always nicks: teeth skating on the hull and a vast low "dong", the thick-steel recipe an octave down with harmonics added for phones | Same |
| Helicopter, fighter jet, airliner (orange sparks) | Thin aluminium: partials at 400–900 Hz dying in 0.2–0.4 s, a crumple of fast random clicks (about 40 in 150 ms at 1–4 kHz) and a short electrical crackle. The jet is a skid and a ring | Synthesis + VSCO metal |
| Giants and monsters: brute, Lyngbakr, leviathan, Jörmungandr, the SCPs (red); Cthulhu (green); umibōzu (ink) | Mostly nicks: a deep rubbery tear pitched far down; Cthulhu slimier, the umibōzu murky. Every layer short | Pitched foley |

### Bones and chunks fall quietly

Bones that lose the flesh holding them fall at 0.9 of the creature's length a second (6 to 30 studs/s), tumble, "lie still" on the seabed and are gone after 5 s, up to 12 per model ([sections-and-skeletons](../wiki/systems/sections-and-skeletons.md#bone-with-nothing-holding-it-proposed)). They come several to a fight, so they must stay small, wooden and toy-like: chunks "pop off like bricks" and bones "clack like wood". Cap them at 2 voices and keep them about 25 dB under a tear.

| Sound | Fires on (status) | Should sound like | Make it from |
|---|---|---|---|
| Chunk off | Every tear (built) | The chunk-off pop above | Synthesis |
| Loose bone lands | A fin's rays, a limb's rod, a squid's pen, a turtle's belly bars and the like reach the seabed (built) | Falling makes no sound. Landing is a soft hollow knock (a resonant band at 600 Hz–1.5 kHz decaying in 40–80 ms, ±2 semitones), low-passed to 1.5 kHz underwater, plus a 200–400 ms puff of silt hiss | VCSL woodblock, claves + noise |
| Ring bones cascade | At death and at the finish each bare ring falls on its own (built) | 3–9 knocks at irregular 80–250 ms gaps, each softer and duller than the last | Same |
| Engine block falls | A vehicle's loose bone (built) | A low metal thud at 100–200 Hz and one clank | VSCO metal hit |
| Skull revealed | A head chunk goes (built) | Silent | — |

### Being hunted and bitten back must sound different from biting

Since 2026-11-07, fighters turn on the shark. They swim off for 1.2 s, then charge at up to 1.1× a shark their length, and their grip whips at **2.6 Hz against the player's own 4.2 Hz** ([eating-and-bites](../wiki/systems/eating-and-bites.md#bitten-back-proposed)). That gap is the hook. Being caught should sound slower, lower and closer than catching.

Hunters follow a rule that matters more than any timbre: "Nothing tells the player a hunter has come", and the music's `close` layer only rises within 120 studs so it "can't give a spawn away" ([hunters](../wiki/systems/hunters.md#heat-and-spawning-proposed); [music](../wiki/systems/music.md#states-proposed)). Effects obey the same 120-stud line. The Meg's team thinned the soundscape before each attack so it hit harder ([postPerspective](https://postperspective.com/meg-giant-shark-sound-like/)). A 3–6 dB duck of music and ambience under a grip (attack about 10 ms, release 300–500 ms) does that here.

| Sound | Fires on (status) | Should sound like | Make it from |
|---|---|---|---|
| A fighter charges | Any NPC shark, orca, barracuda, giant squid, giant crab, electric eel, brute or attack sub, angry for 15 s; charges up to 2.5 s (built) | A fair 3D warning: a water rush swelling toward you (noise 200–1,500 Hz over 0.5–1 s) with the creature's own colour. An NPC shark is displacement only, after The Meg; an orca gives a short pitched-down whistle; a giant crab a clatter | Synthesis |
| You're gripped | `EnemyGrip` to everyone: held for the tear time (about 0.8 s at a starter's size), view shaking (built) | The biter's snap, lower and closer than your own, then a struggle loop pulsing at its 2.6 Hz. Music and ambience duck 3–6 dB | Reuse with different parameters |
| Grip tore | `GRIP_TORE`: thrown off at 1.4× swim speed for 0.45 s, view kicked, a burst of blood (built) | A rip and a dull body thump (150–300 Hz, 80 ms), then a throw whoosh, all falling in pitch | Reuse |
| Hurt | `HURT`: a red edge flash for 0.45 s and "hit by a X"; the ring flashes coral and sloshes (built) | No separate sound, since the grip tore already sounds. At most a soft low falling tone under it. Never the mockup's sawtooth buzz, whose roughness grates | Synthesis |
| One hit from death | At g 0 any hit kills; "Health low. Eat to heal." is spec only | One soft low two-note fall when g reaches 0. No heartbeat loop, which Roblox lists as fear content | Synthesis |
| Hunger begins | The `Hungry` attribute, 3 s after the last eat; length steps down about every 4.3 s (built) | One faint cue as it starts (a slow, low bubble or a soft downward slosh), nothing per step | Synthesis |
| Shrinking a class | Built, but no hook | The class-up swell reversed and slowed, the way Celeste made its respawn from the death sound reversed and sped up ([ZHdK](https://wiki.zhdk.ch/gamesoundopedia/doku.php?id=celeste)) | Reuse |
| Killed | `KILLED`: toast for 3 s, teleport to the lagoon; the music's death sting plays for 9 s (built) | The final grip tore, then silence. An effects sting would fight the music's | — |
| Respawn and reset | The lagoon spawn, safe for 3 s; reset at most every 3 s (built) | A soft arrival: a gentle bubble swirl and the lagoon's bright bed fading in over 1 s | Synthesis |
| Server pull-back | A movement violation teleports you (built) | Silent, so it isn't advertised | — |
| Hunter spawns | From g 0.2, 170–230 studs away, one every 9–28 s (built) | **Silent by design** | — |
| Barracuda stalks | At 0.8× your speed, heard only within 120 studs (built) | Quiet fin flicks: short swishes 2–4 a second, ±2 semitones, no voice | Synthesis |
| Barracuda charges and bites | At 1.3× your speed for up to 1.4 s, then grips (built) | A darting whoosh rising, then a high, fast, bony snap | Reuse |
| Mini-sub runs | Every mini-sub near you (built) | A small propeller: a blade-rate tone around 150 Hz (3,000 RPM × 3 blades ÷ 60) with harmonics, cavitation fizz (noise at 1–6 kHz pulsing at shaft rate) and Doppler on passes. Mixed quiet. Real propellers make blade-rate tones over broadband cavitation ([IMO](https://www.cbd.int/doc/meetings/mar/mcbem-2014-01/other/mcbem-2014-01-submission-imo-04-en.pdf)) | Creator Store engine, or PySDT `DCMotor` uploaded quiet |
| Attack sub runs | Within 120 studs (built) | A deep hum (harmonics at 100–400 Hz standing in for a slow big propeller), hull creaks and a sonar ping (a 1.5–3.5 kHz sine with echoes 300–600 ms apart). The ping must sit apart from the music's own pings in Moonlit Sea and the Abyss: a different pitch, and positional | Synthesis |
| Sub charges | Surge at 1.2–1.15× your speed (built) | The propeller tone rising 3–5 semitones over 0.5 s, the fizz rising with it | Synthesis |
| Sub rams and holds | The sub's grip: "Subs ram for now" (built) | A thick-steel boom and a scrape as the hull holds you, clearly unlike teeth | Metal recipe |
| Hunter retreats | Backs off for 1.6 s (built) | The engine falling away with Doppler down | Reuse |
| Hunter gives up | At g 0, past 450 studs or after 150 s (built) | Silent | — |

### Swimming, boosting and breaking the surface

The shark's own movement is continuous, so it wants loops controlled by speed, not trains of one-shots. The specs give the parameters ([shark-movement](../wiki/systems/shark-movement.md#boost-decided); [water](../wiki/systems/water.md#splashes-and-wakes-proposed)):

- speed, from 30 studs/s swimming to 78 dashing for a lemon shark, and up to 241 for an XXL;
- splash strength, weight and how flat the entry was;
- the wake's two speed thresholds;
- the surface crossing.

Splashes follow physics that synthesis handles well. Almost all liquid sound is bubbles, and a big body traps big air pockets, which ring low. Every layer of a splash must agree on size ([Add-app guide](https://add-app.pages.dev/sound-effects/water-sound-effects/)). Aquaman's team made every crossing of the surface "as sharply delineated and as powerful as possible". They also kept "near-zero white noise" so water wouldn't muddy the score ([A Sound Effect](https://asoundeffect.com/aquaman-sound/)).

| Sound | Fires on (status) | Should sound like | Make it from |
|---|---|---|---|
| Swim rush | Always; tail beats once per stride, so big sharks beat slowly (built) | A water-rush loop whose low-pass rises from about 400 Hz at a glide to 2.5 kHz at a dash, with a soft tail swish on each stride (noise 200–900 Hz, 80–150 ms). Slow swishes are what make a big shark sound big | Synthesis |
| Glide to a stop | Stick let go: 40% of speed left after 0.5 s, stopped within 3 s (built) | The rush fading with the speed | Same loop |
| Other sharks swimming | Read from each shark's replicated speed (built) | Displacement only: the rush quiet and filtered, nearby only, the first culled | Same loop |
| Hard turn, braking fins | Turning near the limit; pectorals flare at 1.5 lengths/s² of slowing (built) | A soft swish | Synthesis |
| Turning round | The stick wants more than 150° away: a half loop or a split-S (built) | A bigger, longer whoosh with a bubble trail, once per turn | Synthesis |
| Boost dash | A press with the meter at 0.1 or more; the camera's field of view widens (built) | A displacement whoosh (noise 150–800 Hz rising over 120–250 ms), a bubble trail and a soft low thump, all scaled by size | Synthesis + PySDT bubbles |
| Boost held | Drains at 0.22/s, up to about 4.1 s; jaw opens 10° (built) | The rush loop raised and brightened, stopping on release | Same loop |
| Boost runs out | Meter at 0: boosting stops until Boost is pressed again; no HUD event yet (built) | A soft fizzle: the rush dropping an octave over 200 ms, so a held button that stops working isn't silent | Synthesis |
| Boost refilled | Refills at 0.2/s from 1.2 s after boosting (built) | Silent, or one tiny bubble pop | — |
| Boost roll | A 0.7 s barrel roll, at most every 3 s (built) | A corkscrew: 2–3 swishes 0.2 s apart and a spiralling bubble trail | Synthesis |
| Others' boosts | When their eased boost passes 0.5 (built) | The dash, quieter and positional | Reuse |
| Leap out | Rising through the swell at 8 studs/s or more; a mound rises in the water (built; the splash is a prototype) | 100–200 ms of rising water rush, the surface tearing (a short broadband burst), the air mix opening and drips running off the body for 0.5–1.5 s, all scaled by the body's `Volume` | Synthesis + CC0 or Creator Store splash |
| Air spins | Flips up to 6.5 rad/s and rolls to 7.5, winding to 4× from 2 s (built) | Wind whoosh rising with spin rate, in the open-air mix: the underwater bed out, surf and gulls in | Synthesis |
| Clean dive | Entry angle under 1/3: one crown, 1.6× bubbles, a jet 0.3 s × √k after the tail goes in (prototype) | A small impact, one big "bloop" at the size's bubble pitch (300–600 Hz for a starter, 60–120 Hz plus harmonics for an XXL), a bubble cloud, then a hollow "thwoop" with the jet | Synthesis |
| Belly flop | Entry angle from 2/3: a splash at every probe, a wide low wall, 1.8× mist (prototype) | A flat, loud slap at each probe (noise burst under 20 ms, 500 Hz–3 kHz, 6 dB over a dive), a wide wash of water (noise 300 Hz–2 kHz, 400–800 ms) and fewer bubbles. The developer asked for splashes "equivalent to the size/weight of the shark" | Synthesis + splash |
| Heave whump | A strong entry dents the water: 1.1 studs for a flopping lemon shark, 5.4 for a great white, 13 for a megalodon (prototype) | A deep whump (a sine 120 → 50 Hz with its 2nd and 3rd harmonics). For an XXL, 100–300 ms of thinned sound first, after Aquaman's "something very quiet preceding it" | Synthesis |
| Droplets back in | Each thrown droplet falls through the surface (prototype) | 10–80 tiny plinks (2–12 kHz bubbles, 2–5 ms) spread over 0.3–1.5 s, sparser and higher at the end, very quiet | PySDT bubbles |
| Wake | Near the surface: ridges from 6 studs/s × pace, white water from 40 (prototype) | A surface-wash loop: soft lapping, then a hiss layer above the second threshold | Synthesis |
| Bubble trail | More than 5 bodies deep and faster than 25 studs/s × pace (prototype) | A light fizz layer | PySDT bubbles |
| Going under | The camera passes 0.5 studs below the surface; a 0.3 s blur and 30 bubbles in view (prototype) | About 250 ms: a splash-in burst, 10–20 bubbles (300 Hz–3 kHz) over 300 ms in time with the drawn ones, the air mix's low-pass sweeping from 18 kHz to 500–800 Hz in 150–250 ms and 15–20 dB down, then the underwater bed in over 400 ms | Runtime filter + synthesis |
| Surfacing | The camera rises through (prototype) | About 120 ms: the filter opening in 80–150 ms, a sheet of water tearing, drips for 0.5–1.5 s, the bed out over 300 ms | Same |
| Onto land | A leap lands the shark on the ground (built) | A thud on sand (80–200 Hz) and grit, dry and close, with no bubbles | Synthesis + foley |
| Land hop | Every 0.5 s × √k (1.6 s at XXL); boost doubles a hop (built) | A wet sand slap (noise low-passed at 1.5 kHz, 40–80 ms) and a gritty scrape (2–5 kHz, 100–300 ms); a boosted hop heavier | Synthesis |
| Flopping on land | The tail thrashes on its belly, harder while hopping (built) | Wet slaps at uneven 150–400 ms gaps, and a soft low gill thump about 4 a second for distress, never a voice | Synthesis |
| Back into the water | 0.15 lengths under the swell (built) | A small splash from the probes | Reuse |
| Seabed or wall slide | Built physics, no event | A soft sandy scrape, if a hook is added | Synthesis |
| Sharks passing through each other | Collisions off (built) | Silent | — |
| Camera zoom, shift lock | (built) | Silent | — |
| Signature moves | Animations only, on Studio keys (built, no gameplay) | When they become gameplay, a tail slap at the surface should be the loudest slap in the game, as humpback fluke slaps are among the loudest whale sounds ([DOSITS](https://dosits.org/science/sounds-in-the-sea/what-are-common-underwater-sounds/)) | Synthesis |

### Creatures, vehicles and people are a few 3D sources, not hundreds

The bay holds about 2,500 creatures in about 790 schools ([fish-simulation](../wiki/systems/fish-simulation.md#laying-out-schools-proposed)). Giving each fish a voice would break any phone. ABZÛ's answer was a handful of emitters fed density and speed. The game already limits its sources: at most 6 big creatures swim on their bones near the camera, at most 8 carcasses are drawn, and at most 16 people within 220 studs. Those caps are natural sound slots. Film practice says to build creature voices from real animals, layered and transposed. Jurassic Park's T. rex was a baby elephant's scream over an alligator's low end ([NPR](https://www.npr.org/2013/04/13/177153801/jurassic-bark-how-sound-design-changed-our-imaginations)). ABZÛ's gentle sea creatures came from loons, donkeys and cranes, pitch-shifted and vocoded ([Giant Squid](https://giantsquidstudios.com/Audio-Narratives)). Real whale moans at 10–25 Hz ([DOSITS](https://dosits.org/science/sounds-in-the-sea/what-are-common-underwater-sounds/)) have to be moved up into a phone's range.

| Sound | Fires on (status) | Should sound like | Make it from |
|---|---|---|---|
| Schools nearby | Calm schools within earshot (built) | 2–4 emitters near the camera playing soft fin flutters and bubble clusters, density-driven, with no per-fish voice | Synthesis |
| School scatters | `FishScatter` to everyone, 0.25 s later; fish dart 10–40 studs in 0.35 s; once per school per 6 s (built) | A burst of 8–15 small fin swishes over 300 ms and a bubble rush, sized by species | Synthesis |
| People scatter | Swimmers, divers, mermaids and sirens flee (built) | Splashy paddling (wet slaps at 300 Hz–2 kHz) and bubbles. No voice: screams are a fear descriptor and a ban-report category | Synthesis |
| Resting gulls scatter | Gulls on the water flee (built) | 4–6 wing flaps (feathery noise bursts at about 8 Hz), above-water mix | Synthesis |
| Wounded prey flees | Dashes at 2.2× its cruise, slowing over 2.5 s (built) | A quick swish away | Reuse |
| NPC sharks | Two of each roster shark, homed by tier (built) | Silent except displacement, snaps and bites, after The Meg | Reuse |
| Orca | Open shelf (built) | Sparse whistles pitched down into 500 Hz–2 kHz, and clicks, kept soft | Synthesis |
| Cachalot | Open water and deep (built) | Slow broadband click trains, low-passed, carrying far | Synthesis |
| Moby and big whales | The deep (built) | Humpback-like moans: slow glides at 120–300 Hz over 2–6 s, sweeping 3–7 semitones, with soft harmonics and long sparse echoes | NOAA SanctSound CC0, pitched and filtered |
| Giants and monsters | Brute, Cthulhu asleep on the Abyss floor, umibōzu, kraken, Lyngbakr, leviathan, Jörmungandr, the SCPs (built) | Moans and song, not snarls (growls are a ban-report category). Use Jurassic Park's three layers (a low animal, a mid character layer, a short high edge), favouring ABZÛ's alien-but-friendly. Cthulhu asleep: a slow, deep swell that isn't breath | Pitched NOAA whales, VSCO trombone buzzes, foley |
| Crabs | Hermit and giant crabs on the seabed (built) | Walking: fast dry ticks (1.5–4 kHz, under 5 ms, 8–20 a second). When threatened: a stridulating rasp of ticks at 50–100 a second for 200–400 ms, after real crabs ([eScholarship](https://escholarship.org/content/qt6tp9m0jd/qt6tp9m0jd.pdf?t=pyovwx)) | Synthesis |
| Divers | 6–90 studs down (built) | Regulator bubbles: an exhale burst of 20–40 bubbles (300 Hz–2 kHz) over 1–1.5 s every 4–6 s. The inhale hiss very soft or left out, since heavy breathing counts as fear content | PySDT bubbles |
| Beach people | Walking and idling on Studport's beaches (built) | Silent apart from splashes | — |
| Seagulls flying | Drawn to 500 studs (built) | Above water only: short calls (pitch falling then rising at 1–3 kHz, 0.3–0.6 s) that are sparse and soft. A high-pitched risk, so better as Creator Store gulls | Creator Store |
| Fishing boat, cage tour boat | Ride the swell (built) | An outboard propeller (the blade-rate recipe), Doppler on passes. The cage boat adds cable creaks and the cage knocking as it rides the swell | Creator Store engine; VSCO chain |
| Helicopter | 50–120 studs up (built) | Rotor thump with blade slap, above water only, nearly gone underwater | Creator Store, or Farnell's helicopter recipe |
| Fighter jet, airliner | 150–300 and 400–700 studs up (built) | A distant passing roar with Doppler; the airliner a far, rare rumble | Creator Store |
| Cruise ship, aircraft carrier | Far out, rare (built) | Underwater, a very low propeller drone (harmonics at 100–400 Hz) carrying far, with cavitation fizz, since shipping dominates 20–500 Hz | Synthesis |
| Electric eel, volt jelly | Can't be bitten below M and L; they don't sting yet (built) | A faint low electric crackle within 30 studs, a hazard tell kept low and soft, never a high buzz | Synthesis |
| Sea mine | On its chain on the seabed; can never be bitten (built) | A sparse chain creak in the current | VSCO chain |

### Every place gets its own bed

The real ocean is noisy. Snapping shrimp crackle at **2–5 kHz** and dominate shallow bays, and a healthy reef sounds like "sizzling bacon" over fish grunts and purrs ([DOSITS](https://dosits.org/science/sounds-in-the-sea/how-does-marine-life-affect-ocean-sound-levels/); [NHPR](https://www.nhpr.org/2024-03-18/theres-a-difference-between-the-sound-of-a-healthy-coral-reef-and-a-degraded-reef)). Shipping fills 20–500 Hz, and breaking waves fill 500 Hz and up. High frequencies barely fade over game distances, about 1 dB per km at 10 kHz ([Thorp table](https://agentcalc-cloudflare-public.pages.dev/underwater-acoustic-transmission-loss-calculator)), so the muffled sound people remember comes largely from how human ears work underwater, mostly by bone conduction ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4684850/)).

Film ignores most of this. The Meg kept deep water to "a deep, quiet, conch-like rumble" ([postPerspective](https://postperspective.com/meg-giant-shark-sound-like/)). ABZÛ dropped a realistic helmet sound because "ABZÛ is not a scuba simulator" ([Giant Squid](https://giantsquidstudios.com/Audio-Narratives)). The beds below take the real textures, exaggerate them, keep the crackle impulsive and quiet rather than a steady 2–5 kHz wash, and thin toward the deep.

The music will rest 60–120 s after three loops, and "A rest is the sea's ambience" ([music](../wiki/systems/music.md#silence-proposed)). So the beds must survive minutes of exposure. Jacobsen's answer is to split long loops into random pieces so nothing recurs at the loop length. Beds crossfade by biome like the songs, over about 3 s.

| Place | Bed should sound like |
|---|---|
| The Lagoon and open shelf, by day (spawn) | The brightest and airiest: soft surface fizz from above (noise high-passed at 2 kHz, about −20 dB, swelling every 4–8 s), light shrimp crackle at a third of the reef's density, a bubble every 1–3 s, a faint low bed |
| Rainbow Reef | Dense crackle built from random clicks (200–800 a second, each 0.2–1 ms of noise band-passed at 2–5 kHz, over a 20 dB level range), fish grunts (2–6 low pulses at 80–300 Hz, 20–40 ms apart, every 3–10 s) and occasional purrs (100–200 Hz pulsing at 20–40 Hz). Surf breaking on the crest above |
| Reef channels and passes | The reef bed plus a slow current surge (noise low-passed at 300 Hz, swelling every 6–12 s) |
| Turtle Flats | Calm: sparse crackle, a soft seagrass hush, slow swells |
| Kelpwood | Softer and sparser than the reef, slow rubbery kelp creaks (noise at 200–600 Hz bending over 0.5–1.5 s), swell surges. No real recording of kelp forests was found, so this is invention |
| The Blue Hole and Sunless Grotto | A hollow, echoing bed (short dense echoes), drips, and soft bell tings from the glowing crystals (sines at 1–3 kHz, long decay, sparse) |
| The Drowned District and Galleon Graveyard | Wood and metal creaks (a resonant sweep over 300 Hz–1.2 kHz in 0.5–2 s with stick-slip jitter), deep hull groans (60–150 Hz, 1–3 s), loose metal ticks, current whistling through openings (a narrow noise band at 300–800 Hz), spaced 4–15 s apart so it stays eerie, not busy. Submarine films' hull creaks are the convention ([filmsound.org](https://filmsound.org/articles/redoctober.htm)) |
| The North Drop and the Abyss | Crackle and surface sounds fade out with depth; a low pressure tone (80–160 Hz, with harmonics up to about 500 Hz for phones) with a slow swell, rare distant whale glides, large slow bubbles, far-off settling knocks; the whole bed topped at 1.5–2 kHz and pitched 3–7 semitones down. The quietest place, after film practice |
| The Edge | Near-silence and the low tone alone, thinning toward nothing, so the "Turn back" warning lands on quiet |
| Mount Brimstud | A constant low rumble (noise low-passed at 150 Hz with its 2nd harmonic boosted), vent bloops (clusters of 3–8 large bubbles at 80–250 Hz), hissing vents and rare long eruptions with a tonal ring and rattling stones afterwards, after the real West Mata volcano ([NOAA PMEL](https://www.pmel.noaa.gov/node/422)) |
| The Rusty Rig | A machine hum (a 50–60 Hz fundamental played as harmonics at 100–400 Hz), a pump thump at 1–2 Hz, rust creaks and loose chain clanks, louder near the legs underwater; the flare roaring above |
| Studport, beaches and the surface above water | Swell (noise low-passed at 1.5 kHz, 3–8 s a wave) with a breaking fizz at crests, shore swash along the coast lines, whitecap fizz at breaking anchors in groups about once a minute, sparse gulls, wind |
| Rogue waves | A rising surge of water 2–3 s before one arrives, using `Rogue.nextNear`, which exists "for anything that warns players" ([water](../wiki/systems/water.md#rogue-waves-prototype)) |
| Night, anywhere | A darker bed (top cut 1–2 kHz lower), fewer bubbles, reef crackle 30–50% denser, as moonlit reefs get louder ([Eos](https://eos.org/articles/moonlit-nights-change-a-coral-reefs-tune)) |

### The HUD answers softly, in key, and never celebrates spending

The HUD v2 spec already has every input answer: hover "ticks quietly", a press plays "a low click", a tap "a higher click", and a refusal shakes with "a low buzz" ([ui](../wiki/systems/ui.md#every-input-answers-proposed)). The mockup synthesises 18 named sounds. Its `eat` (three rising sine sweeps) and `tier` (five triangle notes) are exactly the pitched notes the developer rejected for eating, so they should go. The refusal's buzz should become a dull knock, since roughness grates and Google warns against buzz ([Android](https://developer.android.com/develop/ui/views/haptics/haptics-principles)).

Two implementation details matter. `Press.flash` means four different things (a key press, a cooldown done, a refusal and a cash change), so sounds belong in the callers, not in `flash`. Rebuilds, which reopen windows with `instant` and fire when Reduce motion toggles, must stay silent ([Windows.luau](../src/client/Hud/Windows.luau)).

UI notes that clash with the music stand out. In Jacobsen's informal test of 19 players, the group with out-of-key interface sounds quit about 1–2 minutes earlier, which he calls weak evidence ([A Sound Effect](https://www.asoundeffect.com/game-audio-immersion/)). The seven songs are in seven keys ([music](../wiki/systems/music.md#songs-proposed)). By my arithmetic, **the G major pentatonic notes G, A, B, D and E belong to five of them**: D major, G Mixolydian, A Dorian, F Lydian and E minor. Two songs need a shift:

- the Abyss (C Phrygian): +1 semitone, `PlaybackSpeed` ×1.0595;
- Brimstud (B major): +4 semitones, ×1.26. Its borrowed chords can still clash, so keep its UI notes short.

This works the same way Peggle Blast covered its notes with nine pitched samples. Every pitched UI sound should be soft, short (under 150 ms) and sine- or kalimba-like, with fast decay, so its harmonics don't pile up at 2–5 kHz.

| Sound | Fires on (status) | Should sound like |
|---|---|---|
| Hover tick | Mouse hover grows a control to 1.06 (built, PC only) | The quietest tick in the game, at least 60 ms apart, as in the mockup |
| Press | Shrinks to 0.9 in 0.08 s (built) | A soft low wooden click |
| Tap | Springs back over 0.28 s (built) | The same click a step higher |
| Slide off | Past 28 px lets go (built) | Silent |
| Hold | 12 gold studs light from 0.12 to 0.52 s (built) | A soft rising fill (a glassy rub climbing over 0.4 s), not 12 ticks at 30 a second, and a firm stud "clack" on completion |
| Hold to confirm | 1 s to drop a quest, 1.2 s to sell everything, 0.9 s to buy (built, stand-in) | The fill stretched to the hold, ending in the action's own sound |
| Drag lift | The ghost pops 0.6 → 1.08 over 0.22 s (built) | A soft rising pluck |
| Drag over a slot | A hotbar slot under it turns gold (built) | A faint tick |
| Drop accepted | (built) | A brick-snap clack, the stud snapping into place |
| Drop refused | The ghost springs home over 0.38 s (built) | A soft falling swish |
| Window opens | Backpack B, Shop N, Sell V, Field Guide F, Settings: a spring peaking at about 0.30 s (built) | A short rising two-note pair (glass or wood, pentatonic), its second note landing with the spring's peak |
| Window closes | X, a scrim tap or the key: 0.23 s, no overshoot (built) | The same pair falling, softer, about 120 ms |
| Window swaps | Instant (built) | Silent, or the quietest tick |
| Pulled down | Flung away by its header (built) | A downward swish, then the close |
| Tabs, rebuilds | Backpack tabs; HUD rebuilds (built) | Silent |
| Card opens | A details card grows in 0.26 s; closes instantly (built) | A small tick to open, silent to close |
| Confirm "Yes" | Gold or green Yes on "buy this?" or "sell this?" (built) | A rising fourth, D then G (both in the shared set). Not B5 to E6 in a square wave, which would echo Mario's coin |
| Cancel | (built) | One lower note |
| Refused | The deny shake (0.38 s, mockup) and a warn alert (stand-in) | Two dull low knocks a minor third apart, falling in time with the shake. No buzz |
| Hotbar slot selected | The slot lifts 6 px; its name shows for 1.4 s (built) | A soft tick; optionally a different pentatonic note per slot |
| Mouse wheel over the hotbar | Changes slot, not throttled in the game (built) | The tick, throttled to 70 ms as the mockup does |
| Sonar item | Counts real schools within 220 studs; 8 s cooldown (stand-in) | An outgoing ping and one faint return per school found, up to 5, delayed by distance, so the sound itself carries the count |
| Chum | 6 s cooldown (stand-in) | A soft glug and a scatter of small plops |
| Flare | 4 s cooldown (stand-in) | An ignition hiss and a crackle, a fizz underwater |
| Cooldown done | A flash (stand-in) | A faint "ready" tick |
| Hold up a catch | A card scales in over 0.35 s (stand-in) | A soft rising pair |
| Alert: info (aqua) | "sonar found N schools", "tracking X" (built and stand-in) | One soft glass ping, fired when the alert shows, not when it's queued |
| Alert: good (kelp green) | "bought X" (stand-in) | Silent, since it's spending; or the neutral confirm only |
| Alert: warn (orange) | "out of Xs", "you need $N more" (stand-in) | Two low wooden knocks, level |
| Alert: danger (red) | "eaten by a X" (built) | Silent: the music's death sting owns it |
| Alert: gold, growth | "you grew to M" (built) | Silent: the music's tier chime owns it. At most a soft unpitched water swell under the chime |
| Alert: gold, Field Guide | "new in your Field Guide" (stand-in guide) | A soft page flip and one tuned tine |
| Quest objective +1 | The box fills over 0.45 s, up to 2.5 a second (built) | Silent, or the quietest tick |
| Quest objective done | A check mark (built) | A soft tick |
| Quest complete | The row turns gold for 2.6 s; cash added the same frame (stand-in reward) | A short rising three-note pentatonic arpeggio on kalimba or harp, quieter than the music's −27 LUFS tier chime, then the coins |
| Quest dropped | A 1 s hold (built) | A soft falling swish |
| Quest list fold | Header tap or Q (built) | Silent |
| Cash in (earned) | A sale or a quest reward; the counter rolls over 0.65 s with a Cubic Out easing (stand-in) | Coins fly in, and each lands with a soft "tink", capped at 6–8 and slowing with the counter's easing, then a soft rising pair. An earned reward, so it can be warm |
| Cash out (spent) | A purchase; the counter rolls down in coral (stand-in) | One neutral soft "thup", never a jingle |
| Bought | The good alert (stand-in) | The neutral confirm clack only: celebrate deeds, not purchases |
| Can't afford | A flash and "you need $N more" (stand-in) | The refusal knocks |
| Sell zero | "sold 0 catches for $0" in gold when nothing is picked (stand-in) | The refusal, not the coins. The sound should follow the outcome, and the alert itself is a bug worth fixing |
| Sell row toggle | (stand-in) | A higher tick on, a lower tick off |
| Backpack cell picked, put on the hotbar | (stand-in) | A tick; a clack on equip |
| Search typing | Filters on every keystroke (stand-in) | Silent |
| Settings switches | Reduce motion and future switches (built) | A higher tick on, a lower tick off; silent on the rebuild it causes |
| HUD size slider | Seven 5% notches, changing only when the value does (built) | One tick per notch, at least 40 ms apart |
| Sound settings | Missing: no Sounds row yet | Add separate effects, interface and music sliders through `AudioFader`s, persisted per player. Apple's guidance is that people expect their volume settings to apply to all sound ([Apple HIG](https://developer.apple.com/design/human-interface-guidelines/playing-audio)) |
| Players join or leave | A face added to or removed from the depth meter (built) | Silent |
| Compass marks, depth-pill names | Shown within 12° with no hysteresis; names change at 7, 23, 45 and 200 m (built) | Silent: a sound would chatter |
| Biome name alert | Spec: 2.5 s, once per visit | The info ping at most, or let the new bed do it |

### Planned mechanics need sounds designed when they land

Several moments the developer named have no mechanic yet ([hunters](../wiki/systems/hunters.md#open-questions); [food-chain](../wiki/systems/food-chain.md#prey-values-proposed); [README](../wiki/README.md)). The cage exists only as part of the tour boat. Nets, harpoons and torpedoes don't exist. Hazards "don't sting". There's no combo, frenzy or evolution system, and no sound should imply one. Their sounds can be sketched now but shouldn't be made until their wiki pages exist.

| Planned moment | Should sound like |
|---|---|
| A cage as its own object | Its swing on the cables (a chain creak), the door rattling, bars bending under a bite: the cage recipe above, extended |
| Nets | A rope creak and a slow swish (a noise band at 400 Hz–2 kHz), soft knots knocking, the shark's struggle muffled |
| Harpoons and spear divers | A pneumatic "thup" (a noise burst under 30 ms low-passed at 2 kHz, over a 180 Hz sine dropping in 40 ms), a fast bubble trail and the line's whizz (noise at 3–6 kHz with Doppler); a dull thud on a hit to flesh, a bright tick on metal |
| Torpedoes | A launch thump, a propeller whine rising and a bubble trail. Its explosion underwater only: a deep bloop and a pressure boom with no above-air burst, as Aquaman built theirs from pressurised water pitched down |
| Sea mines exploding | The same underwater boom, bigger, with rattling debris; shaped noise with clear low and mid peaks rather than a wall of white noise |
| Jellyfish stings, eel shocks | A short, low electric snap with a downward zap, never a high buzz |
| Pufferfish puffing | A rubbery low stretch and a soft pop, not a squeak |
| Squid ink | A soft murky "bloomf": noise low-passed at 600 Hz, with bubbles |
| Leaving the sea | The music's cadence owns it; effects add only wet-to-dry drips and wind |
| Evolution and new species | If designed, the game's one rising hero sound: consistent, never randomised, never twice in 5 s, and at peace with the tier chime |
| PvP bites | The same bite set; the victim hears the grip set |
| Riding and the whistle (mockup) | A soft, low two-tone whistle, not a shrill one |
| Robux purchases | A neutral confirmation, with nothing celebratory |

## Conclusion

The hard part of Shark Evolution's sound is restraint, not synthesis. The developer's own decisions take tuned notes off eating and leave tier-ups and deaths to the music. Phone speakers drop everything under a few hundred hertz. The developer's ears and Roblox's moderators both punish sustained brightness. What remains is the kind of material scripts and CC0 percussion render well: unpitched transients, bubbles, low-mid bodies and short tails. The exception is the bite's crunch, which is also the sound players will hear more than any other. That makes it the one place worth real foley or a generated layer, and the most deserving of the developer's listening time.

The second lesson is that timing and rate shape the feel more than sources do. A snap that starts on the animation frame, a tear that lands on the camera kick, a slurp culled inside 100 ms and a coin that never jingles on a purchase will carry more of the experience than any choice of library.

Moderation risk is concentrated in a few families: engines, gulls, people and giants' voices. Those are exactly the sounds Roblox's own catalogue can supply with no upload, which gives the account a clean way out. Three cheap tests decide the rest before any money or upload is spent:

- whether Studio will play a local audio file;
- whether PySDT and pedalboard install into the Python 3.14 venv and render a bubble and a cage hit;
- one bite built three ways (scripted only, with CC0 foley, and with a generated body) for the developer to compare on a phone.

Two wiki decisions need revisiting before code: the per-eat haptic pulse, and the HUD mockup's pitched `eat` and `tier` sounds.
