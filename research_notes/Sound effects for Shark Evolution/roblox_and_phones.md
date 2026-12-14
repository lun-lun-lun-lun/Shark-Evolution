# Roblox sound effects in 2026 and making them read on cheap phone speakers (as of 2026-11-07)

Reading note. Labels: **[Official]** Roblox docs or announcements; **[Staff]** a Roblox engineer's forum reply; **[Anecdote]** a developer's report, unverified; **[Search excerpt]** seen only as a search summary, the page itself blocked or not opened. Pages came through a summarising fetch, so wording is mostly paraphrased except where quoted. This file builds on `research_notes/Game music and sound effect tools/roblox_audio_rules.md` and `sound_effects.md` (2026-11-06) and does not repeat them. Items that **correct** those notes are marked **Correction**. Nothing was uploaded, signed in to or downloaded.

## 1. Legacy Sound objects versus the Audio API: status, recommendation and features

### Takeaway
Roblox's docs now say Sound, SoundGroup and SoundEffect are "discouraged" in favour of the Audio API, yet none of them carries a deprecation flag, and no removal date exists. Since the 2026-11-06 notes were written, three things matter more than before: the Audio API has preset roll-off modes and 400-point custom curves, an AudioLimiter and sidechain ducking, and since 2026-09-22 a full-release Acoustic Simulation (occlusion, reflection, diffraction) that works only on the Audio API and can switch itself off to protect frame rate.

### Cited Findings
**Status**
- [Official] "Sound, SoundGroup, and SoundEffect objects are now discouraged in favor of the more robust functionality of audio objects." The page gives no date and nothing on performance, mobile or voice limits — [Audio objects](https://create.roblox.com/docs/audio/objects)
- [Official] Every SoundService member has an empty deprecation message; several are documented as applying only to legacy `Sound` — [SoundService reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml)
- [Official] On AudioPlayer, only `AssetId` is deprecated ("use `Asset` instead"); no method or event is — [AudioPlayer reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)
- [Official] Clicking a Creator Store sound still inserts a `Sound`, "which lacks the dynamic functionality of AudioPlayer"; the docs say to copy the asset ID into an AudioPlayer instead — [Audio assets (.md)](https://create.roblox.com/docs/audio/assets.md)
- No 2026 announcement deprecating or removing `Sound` was found in a targeted search — [search: Deprecated APIs list](https://create.roblox.com/docs/reference/engine/deprecated.md) (search excerpt only)

**Core objects and wiring**
- [Official] AudioPlayer (loads and plays an asset), AudioEmitter (virtual speaker at its parent's position), AudioListener (virtual microphone), AudioDeviceOutput (the player's speakers or headphones), AudioDeviceInput (microphone), AudioTextToSpeech, AudioSpeechToText, and Wire (SourceInstance to TargetInstance). 2D audio needs one wire (player to output); 3D needs two (player to emitter, listener to output) — [Audio objects](https://create.roblox.com/docs/audio/objects)
- [Official] Listener placement comes from SoundService's listener location: Default (CurrentCamera in voice-chat experiences), None (make one by script), Character or Camera — [Audio objects](https://create.roblox.com/docs/audio/objects). `SoundService.DefaultListenerLocation` auto-creates an AudioListener wired to an AudioDeviceOutput with an empty interaction group — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml); announced 2024-12-02 — [New Audio API features post](https://devforum.roblox.com/t/new-audio-api-features-directional-audio-audiolimiter-and-more/3282100)
- [Official] AudioPlayer: `Volume` "Ranges from 0 to 10"; `PlaybackSpeed` 0 to 20 (changes pitch); `Looping`, `LoopRegion`, `PlaybackRegion`; `Play(atTime)`/`Stop(atTime)` against `SoundService:GetMixerTime()` returning an ID for `Cancel`; `GetWaveformAsync(timeRange, samples)` returns samples between −1 and 1 before playback — [AudioPlayer source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml). **Correction:** the 2026-11-06 notes carried an anecdote that AudioPlayer and AudioFader volume is "capped at 3"; the current reference says 0 to 10 for AudioPlayer. AudioFader's range was not re-checked.
- [Official] `GetMixerTime()` is "stable, sample-accurate, monotonically increasing", but its starting value is arbitrary, so it can't sync machines across the network — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml)

**3D positioning and roll-off (Audio API)**
- [Official] AudioEmitter `DistanceAttenuationMode` defaults to `Custom` (the custom curve). Preset modes use `DistanceAttenuationBounds`, default `[4, 10000]` studs: full volume inside the minimum, "fully attenuated at or beyond the maximum" — [AudioEmitter source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioEmitter.yaml)
- [Official] `SetDistanceAttenuation(curve)`: distance keys (≥0) to volumes (0–1), up to 400 pairs, linearly interpolated, holding end values beyond the ends. An empty table means inverse-square falloff. `SetAngleAttenuation` does the same for angles 0–180. Emitter and listener curves multiply together. `GetAudibilityFor(listener)` returns the combined 0–1 audibility — [AudioEmitter source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioEmitter.yaml)
- [Official] `AudioInteractionGroup`: a listener hears an emitter only if they share the group — [AudioEmitter source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioEmitter.yaml)
- [Official] Legacy-only SoundService settings: `RolloffScale`, `DistanceFactor` (default 3.33 studs per metre, Doppler only), `DopplerScale` (default 1), `VolumetricAudio`, `AmbientReverb` (FMOD reverb presets) and the ListenerType/CFrame/Object listener. Each says it doesn't affect AudioPlayer/AudioEmitter, pointing to `AudioReverb`, `SetDistanceAttenuation` and `AudioListener` instead — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml)

**Effects, ducking, groups**
- [Official, 2024-12-02] New `AudioLimiter` "responds *instantly*, ensuring an audio stream is always quieter than the set 'MaxLevel'"; `AngleAttenuation` (beta then); `AudioEcho.RampTime` for click-free delay changes and a Doppler effect — [New Audio API features post](https://devforum.roblox.com/t/new-audio-api-features-directional-audio-audiolimiter-and-more/3282100). **Correction:** the 2026-11-06 effects list omitted AudioLimiter.
- [Official] `AudioCompressor` has Threshold (−60 to 0 dB), Ratio (1–50), Attack (0.0001–0.5 s), Release (0.01–5 s), MakeupGain (−30 to 30 dB), Bypass, and a `Sidechain` input pin. With wires on Sidechain, the threshold analyses those streams, which "can be used to duck the volume of one stream in response to another" — [AudioCompressor source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioCompressor.yaml)
- [Staff, 2024-12] "SoundGroups are essentially just a chain of audio effects"; for a volume slider use an AudioFader's Volume wired into the chain (cognitivetest_306) — [New Audio API features post](https://devforum.roblox.com/t/new-audio-api-features-directional-audio-audiolimiter-and-more/3282100). This refines the 2026-11-06 note that SoundGroups are AudioFaders underneath.
- The AudioFilter types, AudioEqualizer's underwater example and Sep 2024 beta exit are already in the 2026-11-06 notes — [Audio effects](https://create.roblox.com/docs/audio/effects)

**Acoustic Simulation (new since the earlier notes)**
- [Official] Timeline: a "[Studio Beta] Acoustic Simulation" thread (date not read) — [thread](https://devforum.roblox.com/t/studio-beta-acoustic-simulation/3634265); the Client Beta post on 2026-01-28, usable in published experiences; "now officially out of beta" on 2026-09-22 — [Full release post](https://devforum.roblox.com/t/full-release-acoustic-simulation-emit-audio-with-presence/4307121). A search summary dated the Studio beta 2026-01-29, which conflicts with its lower thread number (see Inferences).
- [Official] It "occludes (muffles), reflects, and diffracts" 3D audio from the Advanced Audio API. Turn on `SoundService.AcousticSimulationEnabled` (off by default); per-emitter and per-listener switches are on by default, and both sides must be on. It "requires the Advanced Audio API", and support for `Sound` is planned but not confirmed — [Full release post](https://devforum.roblox.com/t/full-release-acoustic-simulation-emit-audio-with-presence/4307121); [AudioEmitter source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioEmitter.yaml)
- [Official] Parts block and reflect sound via `BasePart.AudioCanCollide`, on by default except for the default character. Denser or thicker parts muffle more (`PhysicalProperties.Density`); `AcousticAbsorption` reduces echoes. Terrain and terrain water aren't addressed — [Full release post](https://devforum.roblox.com/t/full-release-acoustic-simulation-emit-audio-with-presence/4307121)
- [Official] "reverb, occlusion, and diffraction may lower accuracy or turn themselves off if necessary to maintain frame rate", managed by the rendering quality system — [Full release post](https://devforum.roblox.com/t/full-release-acoustic-simulation-emit-audio-with-presence/4307121). [Search excerpt] The Studio beta warned it "may work differently (or be completely disabled, in some cases) on some lower-end devices" — [Studio beta thread](https://devforum.roblox.com/t/beta-acoustic-simulation/3634265)
- [Staff] "It does consume some resources" (background physics queries for filtering, arrival direction and reverb); no CPU figures or emitter limits given (ReallyLongArms) — [Full release post](https://devforum.roblox.com/t/full-release-acoustic-simulation-emit-audio-with-presence/4307121)
- [Official] `SoundService.CharacterSoundsUseNewApi` chooses whether the default character sounds use the Audio API or `Sound` (plugin-security write) — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml). This game's `src/stubs` empties PlayerModule, and sharks have no Humanoid, so default character sounds likely never run here (my reading of AGENTS.md, not checked in a place).

### Inferences
- Build on the Audio API: legacy `Sound` gets none of the new features (roll-off presets, limiter, acoustic simulation), and Roblox's guidance points away from it, though nothing forces a move today.
- Underwater muffling needs no acoustic simulation. One listener wired through an `AudioFilter` (Lowpass) plus an optional `AudioReverb` to the output, with the filter's `Bypass` flipped when the camera crosses the surface, filters every world sound with one effect chain. An alternative is two listeners in different interaction groups, crossfaded with faders.
- Music ducking under bites: wire the bite and eat bus into the music compressor's Sidechain pin. Put an AudioLimiter last before the output to catch stacked eats.
- **Keep Acoustic Simulation off.** It's off by default, it runs physics queries, and it may degrade on low-end devices. With `AudioCanCollide` on by default, pooled fish meshes and stand-in world parts would occlude and reflect sound unless each were switched off. Its occlusion also models walls, not water.
- The Studio beta thread's ID (3634265) sits just below the haptics thread dated 2025-05-22 (3660577), so the Studio beta was probably around spring 2025, not 2026-01-29. That's a guess from thread numbering.

### Gaps
- No official statement on whether `Sound` will ever be formally deprecated or reimplemented on the Audio API.
- AudioFader's current volume range and AudioFilter's CPU cost weren't re-read.
- No mobile CPU figures for acoustic simulation, or what "lower-end devices" means.

## 2. Phone performance: voice limits, CPU and memory, preloading, latency, rapid short sounds, client-only playback

### Takeaway
Roblox still publishes no voice cap, no per-object cost and no Play-to-sound latency for phones. The best official cost signal is a 2024 staff statement that one AudioPlayer plus one AudioEmitter plus one AudioListener "performs comparably to one Sound". Community reports put trouble at about 300 Audio API sources or about 400 to 500 Sounds, both on desktops. Android's own output path adds tens of milliseconds even when the asset is loaded. For many short sounds, keep kept-alive, preloaded players in a pool, play them only on the client that hears them, and cap voices in code.

### Cited Findings
**Cost and voice counts**
- [Staff, 2024-03-07] "in our testing, one `AudioPlayer`, one `AudioEmitter`, and one `AudioListener` performs comparably to one `Sound`" (ReallyLongArms, Roblox audio engineer; the staff tag wasn't visible in the fetch) — [Audio API beta thread, page 14](https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873?page=14)
- [Search excerpt] A forum statement says one AudioPlayer wired to *several* emitters saves cost against one Sound each. The post wasn't located — [Audio API beta thread](https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873?page=14)
- [Anecdote, 2024-12] "There is currently a limit when playing more than ~300 audio sources" (cellork1); no staff reply — [New Audio API features post](https://devforum.roblox.com/t/new-audio-api-features-directional-audio-audiolimiter-and-more/3282100)
- [Anecdote, 2025-06] On an i5-12500H desktop: normal up to 400 Sound instances, slight desync at 401–450, cuts after 5–7 s at 451–500, cuts after 2 s from about 2,001 up. Not stated that all played at once. A shooter developer replied that full servers commonly have hundreds of sounds, handled with distance culling and a "heat/queue" system — [Total sound instance limit](https://devforum.roblox.com/t/total-sound-instance-limit/3736250)
- [Anecdote, unverified guess] A reply claims Roblox's FMOD-based engine plays about 50, "or maybe 100", sounds at once and drops the rest by distance and volume — [search excerpt of DevForum threads](https://devforum.roblox.com/t/sounds-keep-cutting-inout-and-not-playing-at-all/1662173). The FMOD link is consistent with `AmbientReverb` using "FMOD presets" — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml)
- [Anecdote, Nov 2024 to May 2025] Players report audio cutting out after a while in big games (FRONTLINES, Tower Defense Simulator); no staff answer and no cause found — [Audio cuts out](https://devforum.roblox.com/t/audio-cuts-out-known-problem-some-games/3247234)

**Memory and loading (beyond the earlier notes)**
- [Official] AudioPlayer `AutoLoad` true loads on assignment, false on first Play; `IsReady` means "loaded, buffered, and ready"; assets "may be unloaded at runtime if there is extreme memory pressure", and IsReady then goes false — [AudioPlayer source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)
- [Anecdote] Creating an AudioPlayer, setting its asset and calling Play at once can give a short pop or click; reusing a pool fixed it except while the pool was still empty. Creating and destroying players in a loop raised server memory — [search excerpt of Audio API beta thread replies](https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873?page=21)
- [Anecdote] The first play of an unloaded sound lags because "the client otherwise has to download the sounds first when they are played for the first time"; preloading fixes it — [Sound Delay Latency (Local)](https://devforum.roblox.com/t/sound-delay-latency-local/2025161)
- The PreloadAsync failure with AudioPlayers (Aug 2026), the decoded-PCM memory estimate and the staff word on streaming versus in-memory are in the 2026-11-06 notes — [Preload thread](https://devforum.roblox.com/t/can%E2%80%99t-preload-audio-players-using-preloadasync/4819196)

**Output latency on phones (platform, not Roblox)**
- [Official, Google, 2021-03] Average round-trip audio latency of the 20 most popular Android phones fell from 109 ms (Jan 2017) to 39 ms (Jan 2021), range 28–56 ms, and the list included many devices "that were not high-end flagships". Some less popular devices still have high latency. Tap-to-tone ≈ round-trip + 15 ms (touch adds about 20 ms, minus about 5 ms input) — [Android Developers Blog](https://android-developers.googleblog.com/2021/03/an-update-on-androids-audio-latency.html?m=1)
- No Roblox measurement of Play-to-sound time on Android or iOS was found. Whether Roblox's engine uses Android's low-latency path (AAudio/Oboe) isn't documented.

**Rapid short sounds and replication**
- [Official] `AudioPlayer:Play()` and `Stop()` "Replicate from server to client"; `IsPlaying` replicates; `AutoPlay` applies only to locally created or deserialized players, not replicated ones — [AudioPlayer source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)
- [Official] `SoundService.RespectFilteringEnabled` (default true) controls whether client-side `Sound` playback replicates to the server and other clients; with it on, a client's sounds stay on that client. It's documented as legacy-only — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml)
- [Official] `PlayLocalSound(sound)` plays a client-only copy of a `Sound` with volume, position, speed, spatialisation and effects, but not `Looped` or `AmbientReverb` — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml). Staff called PlayOnRemove and PlayLocalSound "very buggy" (Nov 2025, already in the 2026-11-06 notes) — [Overlap thread](https://devforum.roblox.com/t/audioplayer-playing-should-overlap/4055469)
- [Anecdote] "Resonance" is a community wrapper module for the Audio API — [Resonance](https://devforum.roblox.com/t/resonance-acoustics-library/3924703) (not reviewed)

### Inferences
- Create every AudioPlayer, emitter and wire on the client, and play from client code driven by the server's eat and bite messages, which the game already sends. A server-side `Play` replicates to everyone, which is network traffic this game doesn't need.
- Pool shape: a fixed set of AudioPlayers per sound family (say 3 to 4 per bite variant), each wired to one of a small set of emitters that you move to the event's position before playing. Rewind (`TimePosition = 0`) and play the oldest idle player; if none is idle, steal the quietest or farthest. This matches the "allocate nothing per frame" rule and avoids the creation pop.
- Voice budget: set it by phone test. Start with about 16 to 24 world voices and at most 2 or 3 per sound type, well under the roughly 300 and 400 desktop failure points. Also rate-limit eats per type (for example one gulp per 60 to 100 ms), because the 2026-11-06 notes found that a busy AudioPlayer may drop rapid Plays.
- Latency budget: even with the asset loaded, expect roughly 30 to 70 ms from touch to sound on a typical Android phone. On top comes the 150 to 300 ms network round trip before the server confirms an eat. So play the local shark's bite *attempt* sound at once on the client, and the confirmed eat or crunch when the server says so.
- Check memory with the Developer Console's `Sounds` and `StreamingSounds` counters on a 2 to 3 GB phone after a long session (method in the 2026-11-06 notes).

### Gaps
- No official voice cap, culling rule or priority system for either API, and no phone measurements.
- No Roblox figure for Play-to-ear latency, and no published iOS figure here.
- Whether one AudioPlayer can feed several emitters for *different* events at once (it can't overlap itself) needs a test.

## 3. Audio assets: what the earlier notes missed or got wrong (permissions, groups, moderation rule text, review times)

### Takeaway
The earlier notes covered formats, quotas and appeals well. Two things change the picture. Since 2024-11-22 a user can share private audio with a group, so a later move to a group no longer forces re-uploads. And the "disruptive audio" rule behind the reported bans was written into the Community Guidelines of 2021–2022: "excessive loudness, screaming, or high-pitched noises". The current Community Standards page no longer contains those words, but enforcement still quotes them. No review time is published.

### Cited Findings
**Groups and sharing**
- [Official, 2024-11-22] Creators can share private audio and video with groups on the Asset Permissions page. "Sharing an asset with a group does not automatically insert the asset or grant access to their experiences": a group member must insert it into each experience, after which members "can use the assets you share in any of the group's experiences". Sharing needs group membership with the "Create and edit group experiences" role. Removing a group's access leaves experiences that already use the asset still working. Existing upload rules are unchanged — [Share Audio and Video With Groups](https://devforum.roblox.com/t/asset-privacy-and-permissions-share-audio-and-video-with-groups/3269446)
- [Official] Open Cloud can create audio as a group asset by giving a group ID — [Audio assets (.md)](https://create.roblox.com/docs/audio/assets.md)
- [Staff, search excerpt, undated] "permissions will automatically be granted if both audio and experience are owned by the same creator (user/group)", and audio inside a model or package is not auto-granted when pasted or inserted from the Toolbox — [group permission threads](https://devforum.roblox.com/t/audios-uploaded-by-my-group-cant-be-used-in-the-same-groups-experiences-because-of-permissions/2801619)

**The written disruptive-audio rule (Correction)**
- [Official, archived] Roblox Community Guidelines, item 17 under Civility and Respect: "We don't allow audio that disrupts other users' experience, including audio that contains: Background noise that makes the intended audio unintelligible; Excessive loudness, screaming, or high-pitched noises that disrupts others' experience". The archived versions are dated 2021-12-13 and 2022-03-15 — [Open Terms Archive diff](https://autoritedelaconcurrence.github.io/markdowndiff-demo/data/diffs/Roblox/Community%20Guidelines.html)
- [Official, read 2026-11-07] The current Community Standards mention audio only for profanity ("not ok to swear in any language, text, images, or uploaded audio") and for media of non-public people. "loud", "screaming", "high-pitched", "noise" and "sound" don't appear — [Community Standards](https://about.roblox.com/community-standards)
- The 2022–2025 ban reports in the 2026-11-06 notes quote this same wording as the reason — [Constant bans thread](https://devforum.roblox.com/t/constant-bans-for-uploading-distorted-audio/2088697). **Correction:** the earlier notes said no written loudness rule was found. One existed in the Guidelines and is still enforced, though it's no longer on the current Standards page.
- [Anecdote] A forum quote of an older Terms update also lists distorted audio "such as heavy speeding or slowing" — [search excerpt](https://devforum.roblox.com/t/roblox-community-rules-update/1013661)

**Review time**
- [Official] The docs give none. Uploads sit in a moderation queue visible only to the uploader under Creator Dashboard > Audio — [Audio assets (.md)](https://create.roblox.com/docs/audio/assets.md)
- [Anecdote] Reports of about 40 minutes still pending, and one decline after three days with no reason — [search excerpt of the privacy thread](https://devforum.roblox.com/t/update-changes-to-asset-privacy-for-audio/1715717?page=12). The 2026 "stuck" case was an over-10-second public effect (in the earlier notes)

**Generated text-to-speech as an asset**
- [Official] `AssetService:CreateAssetAsync()` can turn TTS into a reusable audio asset; TTS is limited to 300 characters per request with about 40 voices — [Audio objects](https://create.roblox.com/docs/audio/objects)

### Inferences
- **For this game's sound list the rule text is the risk map:** human screams (people as prey), high-pitched shrieks (birds, gulls), and any effect mastered hot or deliberately distorted or pitch-warped. Upload those quieter than full scale, with headroom (for example a true peak around −6 dBFS), and raise them in-game with AudioPlayer volume up to 10. That's a precaution, not a Roblox rule.
- If the game may move to a group, the 2024 sharing feature avoids re-uploads, so the earlier advice to decide ownership before uploading is now less urgent. Inserting the asset into each group experience is still a manual step.
- "No review time published" plus minutes-fast account actions means upload once and wait: check the Creator Dashboard status before the next upload, which also enforces the no-batches rule.

### Gaps
- Whether Roblox moved the disruptive-audio rule into another page (Help Center, Terms) after the Standards rewrite. en.help.roblox.com was blocked in the earlier session too.
- No official numbers for "excessive loudness".

## 4. Roblox's licensed sound effects in the Creator Store

### Takeaway
The partner sound effects come from **Pro Sound Effects**: in March 2022 Roblox began adding "over 100,000 professional SFX" for public use, named with a "(SFX)" suffix. The docs today say only "more than 100,000 professionally-produced sound effects and music tracks" with no partner named. Any experience can play them by asset ID with no upload, which carries no moderation risk to the developer's account. They can't be edited, though, and Roblox can remove them. They suit generic sounds (splashes, bubbles, engines, birds, UI), not the game's signature bites.

### Cited Findings
- [Official, 2022-03-16] Roblox is "fast-tracking the addition of over 100,000 professional SFX to the catalog in partnership with Pro Sound Effects", "available for public use in the marketplace", found by searching a name followed by "(SFX)". No other effects partner is named — [Audio privacy update](https://devforum.roblox.com/t/update-changes-to-asset-privacy-for-audio/1715717)
- [Trade press, 2022-03-17] Same partnership; the 100,000 effects were being uploaded gradually. Pro Sound Effects was founded in 2004 — [MoguraVR](https://www.moguravr.com/?p=163858)
- [Anecdote] Developers say Roblox's APM upload is mostly music and "lacking severely" in effects — [Audio privacy update replies](https://devforum.roblox.com/t/update-changes-to-asset-privacy-for-audio/1715717). [Anecdote, 2022] a cap of 250 APM audios per experience — [search excerpt](https://devforum.roblox.com/t/apm-library-boombox/1707463)
- [Official, 2024-05] "No change to permissions for existing audio from Roblox partners such as APM Music Library and Monstercat"; only community-distributed effects must be acquired to the inventory first — [Public SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)
- [Official] Current docs: "more than 100,000 professionally-produced sound effects and music tracks from top audio and music partners", free to use; copy the asset ID into an AudioPlayer. Toolbox > Creator Store > Audio, with keyword search and filters. No partner, licence or restriction text — [Audio assets (.md)](https://create.roblox.com/docs/audio/assets.md)
- [Official, 2024-05] Moderated or archived Creator Store effects disappear from experiences that use them (already in the earlier notes) — [Public SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)
- [Official] `AudioPlayer:GetWaveformAsync()` reads an asset's samples before playback — [AudioPlayer source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)

### Inferences
- **Could they cover most sounds?** Yes for placeholders, and probably for many shipped generic sounds: water splashes, bubbles, boat and aircraft engines, gulls, ambience and UI ticks. That removes the riskiest uploads from the account (engines and bird shrieks are on the risk list). They don't fit bites, crunches, gulps or the toy-like stud style, and they can't be layered or shortened, though `PlaybackRegion`, `PlaybackSpeed` and effects can trim, pitch and filter them at runtime.
- `GetWaveformAsync` lets a Studio script measure a Creator Store effect's peak and rough loudness without downloading it, so candidates can be screened by script before a human listens.
- Keep a list of the IDs used, and check on each build that every one still loads (`IsReady`), because a removal would silently mute that sound.

### Gaps
- No current official partner list for effects, and no licence text for Pro Sound Effects assets on Roblox (use outside Roblox, attribution). The Licensed Music terms quoted in the earlier notes concern music.
- How many of the 100,000 are effects and how many music, and whether they're mono or stereo or at what loudness, isn't stated.

## 5. Phone speakers: frequency response, mono or stereo, making heavy impacts read

### Takeaway
Budget phones put out very little below a few hundred hertz. Notebookcheck measures bass (100–315 Hz) about 30% below its median on a mono Redmi 14C and about 21% below even on the iPhone 16 and Galaxy S24. GSMArena calls several 2025 budget Androids "practically no bass" or "zero bass". An older Android build filtered the speaker at 450 Hz on purpose. Many budget phones (the Galaxy A16 5G, Redmi 14C) have one bottom-firing speaker, so stereo is lost and one hand can block it. Weight therefore has to come from harmonics and transients at about 200 Hz to 4 kHz, not sub-bass.

### Cited Findings
**Measured responses**
- Notebookcheck, Xiaomi Redmi 14C (budget, mono): maximum 86 dB; bass 100–315 Hz "about 30% lower" than median (negative); mids 400–2000 Hz about 7.1% above median; highs 2–16 kHz about 4.5% off; sound "generally thin". The per-frequency table was garbled in the fetch and isn't used — [Notebookcheck Redmi 14C review](https://www.notebookcheck.net/Xiaomi-Redmi-14C-smartphone-review-Budget-phone-with-a-faster-screen-than-the-iPhone.928052.0.html)
- Notebookcheck, iPhone 16 (stereo, hybrid: earpiece plus bottom speaker): 90.4 dB; "nearly no bass - on average 21.1% lower than median"; mids 4% and highs 3% from median; "somewhat tinny" at high volume. Galaxy S24: bass 22.1% below median, 91.4 dB — [Notebookcheck iPhone 16 review](https://www.notebookcheck.net/Apple-iPhone-16-smartphone-review-More-innovations-than-you-would-think.908118.0.html)
- Notebookcheck's speaker bands are bass 100–315 Hz, mids 400–2000 Hz and highs 2–16 kHz, measured with pink noise — same reviews as above
- GSMArena, Galaxy A16 5G: "a single, bottom-firing speaker… no stereo setup here, not even a hybrid one", "practically no bass" (the A16 4G variant was reported as having "hearable bass") — [GSMArena A16 5G](https://m.gsmarena.com/samsung_galaxy_a16_5g-review-2758p3.php); [A16 4G](https://m.gsmarena.com/samsung_galaxy_a16_4g-review-2770p3.php) (search excerpts)
- GSMArena, Redmi Note 14 5G: "the maximum of the high-frequency range, some mid-tones, and zero bass"; the Note 14 4G: stereo, "no bass" — [GSMArena Note 14 5G](https://m.gsmarena.com/xiaomi_redmi_note_14_5g-review-2797p3.php); [Note 14 4G](https://m.gsmarena.com/xiaomi_redmi_note_14_4g-review-2798p3.php) (search excerpts)
- [Search excerpt] Audiokinetic measured the most popular phones in China at maximum volume, about 2018. The iPhone 7 Plus "starts from 400Hz slowly" to roll off, loudness drops "quite obvious[ly] between 30 and 45cm", and content above −12 LKFS didn't sound louder. Another excerpt says the speakers roll off "from 1kHz"; the two can't be reconciled without the page (HTTP 403) — [Audiokinetic blog](https://www.audiokinetic.com/en/community/blog/loudness-and-frequency-response-on-popular-smart-phones/)
- [Primary, old device] Android source for Samsung "tuna" (Galaxy Nexus, 2011–12): commit "audio: enable 450Hz high-pass filter for speaker" — [AOSP commit](https://ara-mdk.googlesource.com/device/samsung/tuna/+/41f2d8f07b1f698ed5f5b49dd287b14394da3231%5E%21/audio/audio_hw.c). Phone makers filter the speaker's low end in software to protect it.
- [Engineering] Micro-speakers in sealed enclosures fall at 12 dB per octave below a design frequency — [US patent 9118992](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9118992)
- [Practitioner, unmeasured] "Most mobile hardware" rolls off below about 200 Hz, and a game sound designer previews mixes with master high-passes at 200, 400 and 800 Hz and checks in mono — [Oliver Smith blog](https://oliver-smith-zef4.squarespace.com/blog/how-to-make-your-mobile-game-sound-better) (search excerpt); one guide gives a practical limit of about 150–200 Hz — [cursa.app](https://cursa.app/en/page/sound-design-that-reads-on-small-speakers) (search excerpt)
- [Academic, 2022] Android phones measured flat up to near 20 kHz in one study, iPhones slightly worse at the very top — [ResearchGate](https://www.researchgate.net/publication/362094978_Frequency_Response_of_Smartphones_at_the_Upper_Limit_of_the_Audible_Range) (search excerpt)
- [Engineering] A mid-band SPL peak in side-firing phone speakers comes from the front chamber's Helmholtz resonance, with a higher peak from tube resonance — [MDPI Applied Sciences 2022](https://mdpi.com/2076-3417/13/2/1018) (search excerpt)

**Making impacts read: missing fundamental, harmonics, saturation**
- The ear infers a missing fundamental from its harmonic series, which "virtual bass" systems exploit for small loudspeakers, by non-linear processing in the time domain or a phase vocoder in the frequency domain. One hybrid system's listening test estimated 33% more perceived bass — [UPC thesis](https://upcommons.upc.edu/entities/publication/53beaf2b-6dbb-4628-b2f4-e8549f05184f) (search excerpt); [Aalto thesis](https://aaltodoc.aalto.fi/items/28f25581-3beb-49e4-8418-506dcb5b3446) (search excerpt). Commercial versions include SRS TruBass and MaxxBass-style processors — [Roon forum](https://community.roonlabs.com/t/bass-enhancement-for-small-speakers/166568) (anecdote)
- [Practitioner] For bass on phone speakers: duplicate the low part, high-pass the copy around 120–200 Hz, saturate it lightly to make harmonics, and focus on 250–700 Hz "where the growl and knock of a bass reside" — [LANDR](https://blog.landr.com/make-bass-audible-phone-speakers) (search excerpt)
- [Anecdote] DSP-added harmonics can overload small speakers, and the effect depends on the first overtone being present — [DIYAudio](https://www.diyaudio.com/community/goto/post?id=3684217) (search excerpt)

### Inferences
- Design target for every effect: its identity must survive a 300 to 400 Hz high-pass and mono summing. Check that mechanically by running each file through a 400 Hz high-pass, then comparing loudness and spectral centroid against the original.
- Bites and crunches for big sharks: make the size cue a pitched-down body layer whose harmonics sit around 150 to 800 Hz, plus a saturated copy of the thump (harmonics 2 to 5 of a 50 to 80 Hz fundamental land at 100 to 400 Hz), plus a sharp 2 to 5 kHz transient for the snap. Keep real sub-bass for headphones, but don't let it carry meaning. Sub-bass also wastes the speaker's limited travel and can make it distort before anything audible gets louder.
- Mono: one bottom speaker is common, so pan cues (a predator to your left) will be lost on many phones. Never make left versus right the only warning; use pitch, rhythm or a visual too.
- Avoid stacking content near 2 to 5 kHz at high level. The rising highs on these phones plus the "tinny" upper mids make harsh, high-pitched content both fatiguing and, per section 3, a moderation risk.

### Gaps
- No clean per-frequency curve of a budget phone could be read (Notebookcheck's tables came through garbled, GSMArena and Audiokinetic blocked fetching). No −3 dB or −10 dB points can be stated with confidence; the "200 Hz" and "400 Hz" figures are practitioner rules and one old device filter.
- No source on how many of this game's likely devices are mono. The two budget examples are mono, and the hybrid "stereo" phones use an earpiece as the second channel.

## 6. How players listen, and loudness targets for mobile sound

### Takeaway
How many mobile players have sound on is badly measured. A 2022 vendor survey says 91% play muted, while 2013 telemetry said 73% had volume at 10% or higher and 3% wore headphones. Design so the game plays fully without sound, and make sound a reward on top. For loudness, Sony's ASWG guidance for portable is −18 LUFS integrated (±2 LU), measured over at least 30 minutes of play, with −1 dBTP true peak and a smaller loudness range than consoles. Phones stop sounding louder above about −12 LKFS. No standard sets effects against music.

### Cited Findings
**Muted play and headphones**
- [Vendor survey, 2022-05-18] TapResearch, 2,400 "census balanced" mobile app gamers on its own panel: "only 8% of gamers we surveyed said they play with game sound on"; "over 91%" play with sound off. Simulation genres were more likely to have sound on and puzzle and casual less. More than 60% listen to music or TV while playing. Question wording isn't published — [TapResearch](https://blog.tapresearch.com/how-sound-preferences-impact-player-engagement)
- [Telemetry, 2013] Appington: 73% of players had volume at 10% or higher; about 3% used headphones — [TouchArcade](https://toucharcade.com/2013/11/05/73-of-mobile-gamers-play-with-the-sound-on/) (page 403, figures via search excerpts); [Destructoid](https://destructoid.com/73-of-mobile-gamers-play-with-the-volume-on)
- [Indie data, 2012] About 2% of one iOS game's players changed the audio settings at all — [Phil Hassey](https://www.philhassey.com/blog/?p=1202) (search excerpt)
- [Industry survey] Qualcomm: 31% of wireless headphone users use them while gaming (2019); 42% use true wireless earbuds for gaming across PC, console and mobile (2021) — [State of Play 2019](https://assets.qualcomm.com/the-state-of-play-2019.html); [State of Sound 2021](https://assets.qualcomm.com/the-state-of-sound-2021.html) (search excerpts)
- No Roblox-specific data on muted play was found.

**Loudness targets**
- [Sony, 2012] ASWG: average −23 LUFS for PS3 and −18 LUFS for PS Vita, "a tolerance of +/-2 LU", measured with a BS.1770 meter "for a minimum of 30 minutes, with no maximum" across "a representative cross-section" of gameplay. Taylor: "The loudness range is the parameter that should be adjusted to suit different types of speaker system" — [Designing Sound interview](https://designingsound.org/2012/07/30/video-games-and-loudness-standards-interview-with-sonys-garry-taylor/)
- [Search excerpt] ASWG-R001 uses ITU-R BS.1770-3, with −1 dBTP maximum true peak and 20 LU maximum loudness range — [Garry Taylor slides](https://www.sambuz.com/doc/loudness-and-how-to-measure-it-ppt-presentation-886969); [Audiokinetic: Mastering a game with Wwise](https://audiokinetic.com/ko/blog/mastering-a-game-with-wwise-part1) (both search excerpts; Audiokinetic returned 403)
- [Audiokinetic, 2013] Low loudness range is 5–10 LU, high is 15–20 LU, and "a loudness range over 20 LU is probably excessive". "In general, mobile games should be mixed with a lower loudness range", because commuting noise masks quiet passages and the internal speaker "has a weak frequency response and can distort easily". Advice: lower background music or ambience, raise "very important moments", and sidechain-duck ambience under key sounds — [Designing Sound, Rodrigue](https://designingsound.org/2013/02/20/different-loudness-ranges-for-console-and-mobile-games)
- [Search excerpt, about 2018] On popular phones, content above −12 LKFS did not sound louder — [Audiokinetic blog](https://www.audiokinetic.com/en/community/blog/loudness-and-frequency-response-on-popular-smart-phones/)
- Earlier notes already cite Plarium (Sony −18 LUFS, Google −16 LUFS, no store enforcement) and AES TD1004 (−16 to −20 LUFS for mobile streams) — [DOU](https://gamedev.dou.ua/blogs/mobile-audio-challenges-and-their-solutions/?hl=en)

### Inferences
- Treat sound as a bonus channel. Every eat, bite, danger and reward must read visually, and haptics (section 7) can stand in for some of it on muted phones.
- Mix target: about −18 to −16 LUFS integrated over 30 minutes of play, measured from a Studio capture of the device output, with peaks ≤ −1 dBTP after an AudioLimiter, and a loudness range of about 8 to 12 LU (low for mobile).
- Effects against music (craft convention, unsourced as a number): music and ambience beds sit well under gameplay effects, ducked a further 3 to 6 dB under the local player's bites by sidechain. Music is the first thing to drop if voices run short. Provide separate music and effects sliders (earlier notes) because many players also run their own music (TapResearch).
- Uploaded files are not the mix. Per section 3, upload effects with headroom and set loudness in-game, so one file never needs to be hot.

### Gaps
- No credible current figure for muted play or headphone use on phones, and none for Roblox.
- ASWG-R001's current revision and its portable figures couldn't be read from Sony; the figures come from 2012–2013 material.
- No published standard for per-effect loudness or effect-to-music balance in games.

## 7. Haptics on phones in Roblox (2026)

### Takeaway
`HapticEffect` has been fully released since 2025-09-16 and plays on Android and iOS phones that support haptics: preset types (UI click, hover and notification, gameplay collision and explosion) or custom waveforms keyed in milliseconds. Cheap Androids often have weak, buzzy actuators, and Google's own guidance is to choose no haptics over buzzy ones. So use short, sparse pulses for rare events (a big bite landing, a tier-up), never one per eat, and offer an off switch.

### Cited Findings
- [Official] HapticEffect gives "waveform-based feedback on supported controllers and mobile devices". Supported: "Android and iOS phones with haptic support, including most iPhone, Pixel, and Samsung Galaxy devices", plus PlayStation and Xbox gamepads and Quest Touch. Properties `Type`, `Looped`, `Position`, `Radius`; methods `Play`, `Stop`, `SetWaveformKeys`/`GetWaveformKeys`; event `Ended` (not for looped or early-stopped). Custom waveforms use `FloatCurveKey(time in ms, 0–1 intensity, interpolation)` with `Type = Custom` — [HapticEffect reference](https://create.roblox.com/docs/reference/engine/classes/HapticEffect.md)
- [Official] Timeline: client beta 2025-05-22; Android paused 2025-05-28, then fixed ("Haptics added in Studio will now function as expected when published"); full release 2025-09-16. Preset types listed by staff: Explosion, Collision, UIClick, UIHover, UINotification. No-code GUI haptics via `HoverHaptic` and `ClickHaptic` on ImageButton and TextButton. Intensity below 0.1 "may not trigger" on some clients, and not all devices vibrate. Known issue at the time: haptics "does not trigger consistently in voice-chat enabled Roblox places on iPhones" (fix in progress). Controllers attached to phones aren't supported — [Haptics full release post](https://devforum.roblox.com/t/full-release-you-can-now-publish-haptic-effects-in-your-experience/3660577)
- [Anecdote] On an iPhone 11 with iOS 16.5.1, a looped effect played only briefly and manual Play did nothing — [same thread](https://devforum.roblox.com/t/full-release-you-can-now-publish-haptic-effects-in-your-experience/3660577)
- Whether legacy `HapticService:SetMotor` works on phones wasn't stated in either source.
- [Official, Google] "Given the choice of buzzy haptics or no haptics for touch feedback, choose no haptics." Low-end phones "with low-performance haptic actuators or drivers tended to produce buzzy long vibrations". A good key click lasts 10–20 ms, but the actuator "may continue to ring for another 20 to 50 milliseconds". Very frequent events should be "very subtle" and important ones stronger. "We strongly recommend co-design of visual, audio, and haptic effects", because haptics out of sync with sound can make users think the actuator is broken. Too much vibration makes users "quickly turn off all haptics" — [Android haptics design principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)

### Inferences
- Map haptics to rare, meaningful events: a confirmed bite on a large creature (short Custom pulse of about 15–30 ms, intensity scaled by size, at least 0.1), a tier-up or reward (UINotification), and being bitten by a hunter (Collision). Fish eaten many times a second get no haptic, or one per second at most at low intensity.
- Fire the haptic in the same frame as the sound on the client, at the server-confirmed moment, so the two stay in sync.
- Add a haptics toggle that defaults on, plus a "strong or light" choice. Budget Androids will feel buzzy, and many players are muted, so for them haptics may be the only non-visual cue.
- Test on a cheap Android and an iPhone. Voice chat is off in this game, so the iPhone voice-chat issue may not apply.

### Gaps
- No data on battery cost, maximum key count or waveform length, or rate limits.
- No confirmation that the iPhone voice-chat issue was fixed.
- How many budget Androids report haptic support to Roblox isn't known.

## 8. Developer Forum guidance and common mistakes

### Takeaway
The recurring advice: preload and keep players alive instead of creating them on demand; pool; never play effects from the server; know which SoundService settings belong to which API (`AmbientReverb`, `RolloffScale` and `RespectFilteringEnabled` do nothing for AudioPlayers); wire music straight to the output in stereo; and cull or queue sounds yourself, because the engine's own limit is undocumented and fails by cutting audio.

### Cited Findings
- [Official] `AmbientReverb` applies only to Sounds, "Does not affect AudioPlayer or AudioEmitter; use AudioReverb"; the same split holds for `RolloffScale`, `DistanceFactor`, `DopplerScale`, `VolumetricAudio` and the legacy listener; `RespectFilteringEnabled` concerns client `Sound` replication — [SoundService source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml)
- [Staff, Nov 2024, in the earlier notes] Wire non-spatial music straight to AudioDeviceOutput; sending stereo through an emitter makes it effectively mono — [Quality thread](https://devforum.roblox.com/t/very-poor-audio-quality-with-the-new-audio-api/3264049)
- [Staff, Nov 2025, in the earlier notes] AudioPlayer doesn't overlap itself; copy, rewire, destroy on `Ended`, and pool if creation cost matters — [Overlap thread](https://devforum.roblox.com/t/audioplayer-playing-should-overlap/4055469)
- [Anecdote] Busy shooters cull by distance and run a "heat/queue" system — [Total sound instance limit](https://devforum.roblox.com/t/total-sound-instance-limit/3736250)
- [Anecdote] Creating and playing an AudioPlayer at once pops, which a pool avoids — [search excerpt, Audio API beta thread](https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873?page=21)
- [Anecdote] Users find the Audio API's wiring more complicated than Sound — [Acoustic simulation thread](https://devforum.roblox.com/t/beta-acoustic-simulation/3634265) (search excerpt)
- [Staff, 2024-03] Asked a user reporting lag for a MicroProfiler capture; no general cost guidance — [Audio API beta thread, page 14](https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873?page=14)
- [Official] Only performance tip in the beta-exit post: turn off `AudioAnalyzer.SpectrumEnabled` if you only need levels (in the earlier notes) — [Exits beta post](https://devforum.roblox.com/t/roblox-audio-api-exits-beta-enhanced-sound-controls-now-available/3153454)

### Inferences
Common mistakes this game should avoid:
- Calling `Play` on the server for per-fish eats, which replicates to all 10–20 clients.
- Creating an AudioPlayer per eat, which brings first-play lag, a pop and garbage.
- Setting `AmbientReverb` and expecting underwater reverb on AudioPlayers.
- Routing music through a 3D emitter, which loses stereo.
- Leaving acoustic simulation on with hundreds of anchored meshes that have `AudioCanCollide` on.
- Relying on `PreloadAsync` alone, which an Aug 2026 report says does nothing for AudioPlayers.
- Having no per-type rate limit while hundreds of fish are eaten.
- Uploading hot, clipped or shrieking files.

A MicroProfiler capture on a real low-end phone during a busy feeding frenzy is the only way to learn the audio cost. Record it in `wiki/systems/testing-and-performance.md` with the device and date, per AGENTS.md.

### Gaps
- No vetted community pooling module for the Audio API (Resonance was not reviewed).
- No staff guidance found on the best way to play many short one-shots with the Audio API beyond "copy and pool".
