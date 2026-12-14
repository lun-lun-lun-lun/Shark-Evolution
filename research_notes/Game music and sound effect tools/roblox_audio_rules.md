# Roblox audio: rules, limits, moderation and runtime behaviour (as of 2026-11-06)

Evidence labels: **[Official]** Roblox docs, policies or announcements. **[Staff]** a Roblox staff reply on the DevForum. **[Anecdote]** a developer report, unverified. **[Local]** seen on this machine on 2026-11-06, read-only.

How this was read: pages came through a summarising fetch, so nearly everything here is paraphrased. Check the live wording before quoting it. Long threads were read on their first page only. en.help.roblox.com returned HTTP 403, so Help Center articles were seen only as search excerpts. The Community Standards were read at about.roblox.com. Nothing was uploaded, signed in to or downloaded.

## Uploading: formats, limits, quotas, fees, tools

### Takeaway
The current audio docs allow MP3, OGG, WAV or FLAC, under 20 MB, under 7 minutes, at 48 kHz or lower, free, with 2,000 imports per 30 days if ID-verified and 100 if not. Roblox's Open Cloud guide still says 100 and 10, and I found no announcement dating the change, so treat the higher numbers as probably current but unconfirmed for Open Cloud.

### Cited Findings
**Limits**
- [Official] Formats are a single track or stream in .mp3, .ogg, .wav or .flac — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] File limits are under 20 MB, under 7 minutes and a sample rate of 48 kHz or lower — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] Channels are listed as mono, or stereo 2.0, 3.0 or 5.1 surround. The wording is odd, since 3.0 and 5.1 aren't stereo — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] No bitrate limit or recommendation is stated — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] Studio transcodes imported audio to standardise playback and catch corrupt files. Import errors usually mean rejection at this step, and older audio tools can write invalid headers or frames — [Audio assets (.md)](https://create.roblox.com/docs/audio/assets.md)

**Quotas, with a contradiction**
- [Official] 2,000 free imports per 30 days if ID-verified, 100 if not. Any daily limit is replaced by this monthly one — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] The Open Cloud guide says 100 uploads a month if ID-verified and 10 if not — [Open Cloud assets guide](https://create.roblox.com/docs/cloud/guides/usage-assets). This conflicts with the Audio assets page above.
- [Official] History: 10 a month, or 100 with ID verification, in March 2022 — [Audio privacy update](https://devforum.roblox.com/t/update-changes-to-asset-privacy-for-audio/1715717). Still 10 and 100 in May 2024, when Roblox said it was working on higher limits for short audio — [Public SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)
- [Anecdote] A 2023 post said some developers had a 2,000 limit, with no explanation (search excerpt, post not opened) — [Upload limit thread](https://devforum.roblox.com/t/issue-with-audio-upload-limit-requesting-higher-limit-for-development-team/2419363)
- [Anecdote] Moderated uploads count against the limit (search excerpt, exact post not opened) — [Audio moderation threads](https://devforum.roblox.com/t/audio-moderation/1362710)
- Dating caveat: the .md version of the audio page is stamped 2026-11-06 19:09:35 UTC — [Audio assets (.md)](https://create.roblox.com/docs/audio/assets.md). The generative AI page is stamped seven seconds later — [Generative AI (.md)](https://create.roblox.com/docs/generative-AI.md). That looks like a site build stamp, not an edit date.

**Fee**
- [Official] The docs call these imports free and mention no fee — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Anecdote] In May 2020 developers described paying Robux per audio upload, which is no longer the documented model — [Content folder thread](https://devforum.roblox.com/t/unable-to-access-content-folder-in-the-roblox-player/603082)

**Tools**
- [Official] Asset Manager: click Import, pick files and confirm, and a green checkmark shows success. Creator Dashboard and Open Cloud are named as options with no steps given — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] Uploads are classified as sound effects or songs. Eligible songs appear on the game's details page by default, and this is toggled on the asset's Configure page in Creator Hub. A blank Song Artist field lists you as the artist — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] Song eligibility needs passing moderation and copyright checks, minimum duration, play count and platform age, a meaningful title, an ID-verified uploader and acknowledgment of the Audio Terms of Use. The minimum numbers aren't given — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] Public sound effect distribution needs an uploader aged 13+, ID-verified and in good standing. The sound must be under 10 seconds with no music or speech, and pass copyright detection, a sound effect classifier and moderation. It runs only in Creator Hub, not Studio — [Public SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)
- [Official] Open Cloud: same 20 MB and 7 minute limits, content types audio/mpeg, audio/ogg, audio/wav and audio/flac, one asset per call. Audio can't be changed through Update Asset. It uses an API key, or OAuth with asset:read and asset:write. The only moderation example is a decal's `moderationResult` — [Open Cloud assets guide](https://create.roblox.com/docs/cloud/guides/usage-assets)

### Inferences
- Quota doesn't constrain this project. One-at-a-time, approved uploads won't approach even 100 per 30 days.
- A track classified as a song could show on the game's details page by default, so check that setting after any music upload.
- Fixing a sound means a new asset ID and new grants, at least through Open Cloud, since audio can't be updated in place. Each replacement is also a fresh moderation event.

### Gaps
- I found no announcement or date for the move to 2,000 and 100, and no statement on whether Open Cloud shares that limit.
- Whether quota counts separately per user and per group wasn't stated in the pages read.
- Whether anything other than full ID verification raises the limit is unconfirmed. A search summary mentioned phone verification and DevEx, with no official support.

## Moderation: how audio is reviewed, what gets flagged, consequences, appeals

### Takeaway
Review is automated first, can act within minutes of upload, and can reach the account as well as the asset. The written Community Standards barely mention audio, yet real enforcement uses a disruptive audio reason covering loud, harsh or screaming sounds, and developers report bans, including terminations, for ordinary game effects uploaded in bulk. Several were reversed, but only after days or weeks, and no official way exists to check audio before uploading it.

### Cited Findings
**How it's reviewed**
- [Official, search excerpt only] Roblox's moderation policy describes automated multi-step review before content appears, human review for flagged content, and requests for a second look, with EU users having up to 6 months — [Policies & Procedures](https://en.help.roblox.com/hc/articles/21416271342868) (direct fetch returned 403)
- [Official] All audio is screened through Audible Magic for copyright, matches are blocked automatically, and a DMCA team handles takedown requests — [New music post](https://devforum.roblox.com/t/amplify-your-experiences-with-new-music/3164792)
- [Staff, Oct 2023] A manual check was run on an appealed silent-audio ban and upheld the automated decision, so people do review some appeals — [Audio falsely moderated](https://devforum.roblox.com/t/audio-falsely-moderated/2644117)
- No source shows speech transcription of uploaded audio. The only transcription pipeline found is for voice chat, from a secondary source — [Search lead: PYMNTS](https://www.pymnts.com/?p=3341119)
- [Anecdote, Mar 2024] Modulated monster voice lines were repeatedly moderated with no ban reported, and another user's appeal failed. The content wasn't stated, so this doesn't prove speech detection — [Voice lines thread](https://devforum.roblox.com/t/voicelines-keep-getting-moderated-by-roblox-when-uploaded-to-the-platform/2887784)

**What the Community Standards say**
- [Official] Swearing is banned in any language including uploaded audio, and profane lyrics are covered explicitly — [Community Standards](https://about.roblox.com/community-standards)
- [Official] The sexual content rule covers explicit content and anything made for sexual arousal, with no mention of moans or sexual sounds — [Community Standards](https://about.roblox.com/community-standards)
- [Official] Extreme violence and realistic extreme gore are banned. Games may contain weapons and violence, and realistic modern firearms are banned outside in-game items — [Community Standards](https://about.roblox.com/community-standards)
- [Official] The words sound and noise don't appear, so no written loudness rule was found on this page — [Community Standards](https://about.roblox.com/community-standards)
- [Official] Using an account to avoid enforcement on another account, and using VPNs to mask location for unauthorised access, are both banned — [Community Standards](https://about.roblox.com/community-standards)

**Reported cases (all anecdotes)**

| Date | Audio | Action | Outcome | Source |
|---|---|---|---|---|
| Dec 2022 | Instrumental track | 1-day ban. Reason named unintelligible, very loud, screaming or high-pitched noise | Lifted next day, audio restored | [Thread](https://devforum.roblox.com/t/constant-bans-for-uploading-distorted-audio/2088697) |
| Oct 2023 | Silent file | 1-day ban | Upheld after manual check | [Thread](https://devforum.roblox.com/t/audio-falsely-moderated/2644117) |
| May 2024 | Gunshots, screech | Flagged as too loud, past bans couldn't be appealed | Not stated | [Reply in SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704) |
| Jan-Apr 2025 | Car audio | Removed as disruptive in Jan. Warned again for the same asset in Mar, then 1-day ban, 7-day ban, termination | Termination overturned, flagging unresolved | [Thread](https://devforum.roblox.com/t/auto-moderation-keeps-flagging-the-same-asset-even-after-it-got-removed/3565165) |
| Mar 2025 | Zombie groans and growls from a paid library, bulk upload in Studio | Kicked from Studio, permanent ban, no prior history | Lifted about 2 days later, audio reinstated | [Thread](https://devforum.roblox.com/t/permanently-banned-for-disruptive-audio/3533489) |
| Mar 2025 | Four 5-second engine loops at full volume, bulk upload in Studio. Idle and high accepted, limiter and very high denied | Instant termination, clean 10+ year account | 25 days later, reduced to a warning | [Thread](https://devforum.roblox.com/t/falsely-and-instantly-terminated-for-disruptive-audio-on-upload-of-car-sounds/3569157) |
| Mar 2025 | Self-recorded voice lines, several at once | Termination reported | Unknown | [Reply in same thread](https://devforum.roblox.com/t/falsely-and-instantly-terminated-for-disruptive-audio-on-upload-of-car-sounds/3569157) |

- [Anecdote] The zombie poster's own theory was that the bulk upload fired over 5 warnings in under 3 minutes and escalated. No staff confirmed this — [Thread](https://devforum.roblox.com/t/permanently-banned-for-disruptive-audio/3533489)
- [Anecdote] Both disruptive threads came from community replies only, with no Roblox staff answer. A community reply said disruptive audio normally draws only a warning — [Thread](https://devforum.roblox.com/t/permanently-banned-for-disruptive-audio/3533489)
- [Anecdote] In the engine case a reply suggested the files' loudness was the likely cause. The poster said guidelines only forbid audio being too loud or high-pitched, with no numbers — [Thread](https://devforum.roblox.com/t/falsely-and-instantly-terminated-for-disruptive-audio-on-upload-of-car-sounds/3569157)
- [Anecdote, Sep 2021 to Nov 2024] A thread on realistic gun noises holds only opinion, no case and no staff reply — [Thread](https://devforum.roblox.com/t/will-i-get-banned-if-i-put-ultra-realistic-gun-noises-from-an-actual-gun/1471763)
- [Anecdote, Jul 2026] Audio stuck for months in a review-looking state turned out to be sound effects over the 10-second distribution limit, not slow review — [Thread](https://devforum.roblox.com/t/longest-ive-waited-for-my-audios-to-be-reviewed-and-they-genuinely-might-be-stuck-in-time-or-stuck-in-moderation-purgatory/4734119)

**Flagged later**
- [Official] Moderated or archived sound effects are removed from the Creator Store and from experiences using them. Effects the creator removed stay in existing experiences — [Public SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)
- [Official] Roblox removes content on valid takedown requests and may proactively delete or archive assets it suspects infringe — [Community Standards](https://about.roblox.com/community-standards)
- [Anecdote] The Jan-Apr 2025 case above shows an account action months after the first removal — [Thread](https://devforum.roblox.com/t/auto-moderation-keeps-flagging-the-same-asset-even-after-it-got-removed/3565165)

**Appeals, with a contradiction**
- [Official, Nov 2023] Assets can be appealed in one click through Reporting & Appeals, linked from violation emails, covering images, audio, meshes, models and accessories. No time frame is given, nor whether people or machines decide — [Appeals post](https://devforum.roblox.com/t/introducing-an-improved-appeals-process/2690139)
- [Official, May 2024] "Any moderation actions on sound effects are not appealable." — [Public SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)
- [Staff, Oct 2023] Non-copyright actions can be appealed — [Audio falsely moderated](https://devforum.roblox.com/t/audio-falsely-moderated/2644117). [Staff, May 2025] Copyright matches can't be — [Drum track thread](https://devforum.roblox.com/t/drum-track-audio-falsely-moderated/3650140)
- [Anecdote, 2025] Sound effect bans were in practice reversed, contradicting the May 2024 wording. The appeal form denied them instantly, and a Support ticket got a human reply in about 2 to 25 days — [Zombie](https://devforum.roblox.com/t/permanently-banned-for-disruptive-audio/3533489); [Engine](https://devforum.roblox.com/t/falsely-and-instantly-terminated-for-disruptive-audio-on-upload-of-car-sounds/3569157)
- [Anecdote, Jun 2025] No official pre-upload check exists. The only option raised was an alt account, which a reply correctly identified as misuse — [Pre-check thread](https://devforum.roblox.com/t/is-it-possible-to-check-if-audio-will-get-me-banned-before-uploading-it/3708522)

### Inferences
- The March 2025 terminations both followed bulk Studio uploads, which supports the project's no-batches rule, though two anecdotes prove nothing about cause.
- Risk for this game's sounds, from the evidence above. **Highest:** human screams and shrieks (the reported reason text names screaming and high-pitched noise), monster growls and roars, full-volume engines, boats and aircraft, gunshots. **Unknown:** moans, breathing, wet bites and sirens, where I found no case either way. Wet or breathy sounds deserve the same out-of-context listen as the flat textures, since the 2026-11-06 image ban shows that reviewers don't see context.
- Probable mitigations, none confirmed by Roblox: upload quieter than full scale and raise volume in-game, avoid clipped or limited peaks, and don't upload silent files. Avoid brand names in titles, which one reply also warned about.
- An account with a past strike may have less margin. That is reasoning from the escalation pattern above, not a documented rule.

### Gaps
- I found no numeric loudness threshold, no published list of disruptive audio criteria and no official escalation ladder for audio strikes.
- I found no official statement on whether uploaded speech is transcribed.
- I found no reports specifically about moans, breathing, biting or sirens. Absence of reports isn't evidence of safety.
- The Help Center's policy text couldn't be read directly.
- A third-party claim that vague asset names raise false positives couldn't be verified ([rowatcher](https://rowatcher.com/news/roblox-content-moderation-a-developer-s-survival-guide)).

## Copyright handling

### Takeaway
Uploaders must hold the legal rights, and Roblox fingerprints every upload with Audible Magic. A match blocks the audio automatically, with no appeal and no way to show a licence, even when the uploader has written permission or recorded the music themselves.

### Cited Findings
- [Official] To import you must have the legal rights to the audio and follow the Community Rules and Terms of Use — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official] All audio goes through Audible Magic, with automatic blocks on matches — [New music post](https://devforum.roblox.com/t/amplify-your-experiences-with-new-music/3164792)
- [Staff, Oct 2023] Roblox can't tell which recording is the original, so it blocks any match. Support can't reverse these because it has no way to validate audio licences — [Audio falsely moderated](https://devforum.roblox.com/t/audio-falsely-moderated/2644117)
- [Staff, Oct 2023] A copyright takedown changes the asset's description to a removed-for-Terms-of-Use notice — [Audio falsely moderated](https://devforum.roblox.com/t/audio-falsely-moderated/2644117)
- [Staff, May 2025] Live-recorded drum tracks were blocked because part matched a drum sample. Staff wouldn't name the sample, said copyright matches can't be appealed, and suggested uploading a different sample. They also acknowledged that some users weren't getting takedown notices — [Drum track thread](https://devforum.roblox.com/t/drum-track-audio-falsely-moderated/3650140)
- [Anecdote, Apr 2025] An audio with the artist's written permission was removed, the appeal with evidence failed, and the artist's own re-upload was also taken down — [Rampage thread](https://devforum.roblox.com/t/licensed-audio-removed-despite-proof-and-permission-%E2%80%93-no-way-to-restore/3631363)
- [Anecdote, Dec 2024] A sound was taken down for IP on every re-upload, even after re-exporting (search excerpt, not opened) — [Thread](https://devforum.roblox.com/t/sound-repeatedly-taken-down-for-false-ip-violations/3309862)

### Inferences
- Any composer's or AI generator's track could match if it contains or resembles fingerprinted material, because the system doesn't weigh who made it or who licensed it. No source tests AI music directly.
- Keep music stems and sound sources documented anyway, though the evidence says this won't help with an automated match. It may matter only for a DMCA dispute.

### Gaps
- I found no reliable report that a copyright match alone caused an account ban. Sources claiming so were low quality, so the account consequence of a match stays unknown.
- I didn't find what exact attestation Studio's import shows. The Audio Terms of Use text wasn't located.

## Testing without uploading

### Takeaway
No route is officially documented. The `rbxasset://sounds/` route used for textures exists for `Sound` in Studio, but reports since 2023 say new files fail, so it needs one quick test here. A temporary-ID route previews in edit mode but reportedly fails in Play mode, and phones can't use any local route.

### Cited Findings
- [Local] Studio's install has `content/sounds/` with 11 built-in files, including `action_swim.mp3` and `impact_water.mp3`, in each of 5 version folders (folder listing of `C:\Users\surge\AppData\Local\Roblox\Versions`)
- [Local] `tools/fish_local.py` already copies textures into Studio's content folder for the moment, loads them as `rbxasset://textures/...` and removes them afterwards (`tools/fish_local.py`)
- [Anecdote, Aug 2020] Tutorial: copy .mp3 or .ogg into `content/sounds`, subfolders allowed, then set `SoundId` to `rbxasset://sounds/name.mp3`. Studio only, Studio updates can break it, Team Create teammates need the same files, and it's unsupported — [Local sounds tutorial](https://devforum.roblox.com/t/how-to-test-unfinished-custom-sounds-in-studio-from-local-files/738185)
- [Anecdote] Failure reports: Nov 2023, a file failed with an unable-to-download-sound-data error and IsLoaded unchecked — [Tutorial replies](https://devforum.roblox.com/t/how-to-test-unfinished-custom-sounds-in-studio-from-local-files/738185). June 2024, a custom `test.mp3` failed while built-in sounds loaded — [Import thread](https://devforum.roblox.com/t/how-would-i-import-an-audio-file-without-uploading-it-to-roblox/3000792). March 2026, a reply said this no longer works, with no detail — [Content folder thread](https://devforum.roblox.com/t/unable-to-access-content-folder-in-the-roblox-player/603082)
- [Anecdote, Feb 2025] One reply claimed that it plays in live servers if every player has the files. It's unverified and conflicts with everything else here — [Tutorial replies](https://devforum.roblox.com/t/how-to-test-unfinished-custom-sounds-in-studio-from-local-files/738185)
- [Anecdote, Sep 2024] Editing `LocalAssetsFolder` in `GlobalSettings_13.xml` to point at a folder of assets reportedly works, with Play mode not confirmed — [Import thread](https://devforum.roblox.com/t/how-would-i-import-an-audio-file-without-uploading-it-to-roblox/3000792)
- [Local] This machine's `GlobalSettings_13.xml` sets `LocalAssetsFolder` to `C:/Users/surge/AppData/Local/Roblox/LocalAssets`, and that folder doesn't exist
- [Anecdote, Jun 2024] A Sound Importer plugin previews audio by setting `SoundId` to `rbxtemp://[number]`. It works in edit mode and fails in Play mode with error code 31 — [Import thread](https://devforum.roblox.com/t/how-would-i-import-an-audio-file-without-uploading-it-to-roblox/3000792)
- [Official] `File:GetTemporaryId()` returns a ContentId under Plugin Security, with no word on Play mode — [File class](https://create.roblox.com/docs/reference/engine/classes/File)
- [Official] `AudioPlayer` docs only show `rbxassetid://` and don't say whether local paths are accepted — [AudioPlayer](https://create.roblox.com/docs/reference/engine/classes/AudioPlayer)
- [Official] The `Sound.IsLoaded` text speaks of loading from Roblox servers, with no mention of rbxasset or local files — [Sound source docs](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml)
- [Anecdote, May 2020] Replies say the Player doesn't load local content, since Studio alone is treated as a test environment — [Content folder thread](https://devforum.roblox.com/t/unable-to-access-content-folder-in-the-roblox-player/603082)

### Inferences
- A two-minute test settles most of this: one throwaway local file in `content/sounds`, tried on both `Sound.SoundId` and `AudioPlayer.Asset`, in edit mode and in Play, in the current Studio. Include a built-in file such as `rbxasset://sounds/impact_water.mp3` as a control.
- All of the audio system (pooling, faders, the underwater filter, crossfades) can probably be built and tested with built-in sounds if custom files fail, with zero uploads.
- Phone and network testing without uploading anything new could use free Creator Store tracks of similar length and format, in a published test place. These measure first-play delay and memory without any new upload, though what they measure won't match your own files exactly.
- Local files can't show network delay, so the Network Simulator says nothing about first-play time on this route.

### Gaps
- Whether `rbxasset://` loads a new file in the current Studio is unconfirmed, as is whether `AudioPlayer.Asset` accepts it at all. I didn't test this, since this was research only.
- How `LocalAssetsFolder` maps to content paths isn't documented anywhere I found.
- I found no documented local preview in Asset Manager. The docs' import steps describe none.

## Privacy, permissions and licensed music

### Takeaway
Uploaded audio is private to its owner, and each experience needs a grant, usually made automatically when the owner adds it in Studio. Moving to a group or a new universe likely needs new grants or re-uploads, though this isn't documented. Creator Store music is free to use on Roblox but comes with licence limits, and groups can't acquire it.

### Cited Findings
**Permissions**
- [Official] Imported audio is private by default, only you can view and use it, and you can grant use to specific friends and experiences — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official, Mar 16, 2022] The privacy change had a March 22 deadline and targeted music, with many effects also going private. Sound effects could stay public even past 6 seconds. Anyone with edit access to an experience can grant it their own audio from the Configure Item page — [Audio privacy update](https://devforum.roblox.com/t/update-changes-to-asset-privacy-for-audio/1715717)
- [Staff, Mar 2024] Audio uploaded before March 2022 and under 6 seconds needs no permissions — [Group permission thread](https://devforum.roblox.com/t/unable-to-give-an-experience-permissions-to-use-an-audio-that-are-both-owned-by-the-same-group/2849723)
- [Official] Audio has its own creation defaults, and the Asset Privacy setting doesn't change it — [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy)
- [Official] That page's general rules: a game needs an explicit grant to play a restricted asset, game grants can't be revoked, and anyone with Edit access can reuse the asset across the game's places. The page says Asset Privacy doesn't cover audio yet lists audio among asset types, so how far these rules apply to audio is unclear — [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy)
- [Staff, Dec 2023] The usual grant comes from the creator dragging the audio into the experience in Studio. Otherwise it needs an explicit allow. Staff also acknowledged limits for group-owned assets, with an improvement hoped for in Q1 2024 — [Permissions thread](https://devforum.roblox.com/t/audio-not-loading-due-to-incorrect-permissions-error/2226411)
- [Search excerpt, exact posts not opened] A staff reply said grants are automatic when audio and experience share an owner, other developers disputed it, and the Creator Hub Permissions page can bulk grant — [Group threads](https://devforum.roblox.com/t/audios-uploaded-by-my-group-cant-be-used-in-the-same-groups-experiences-because-of-permissions/2801619). Copied private audio may need re-inserting or a new grant — [Grant thread](https://devforum.roblox.com/t/granting-audio-access-to-game-doesnt-work/1728279)
- [Anecdote, Feb 2024] A group couldn't grant its own experience its own audio. It stopped happening about six months later with no confirmed fix — [Group permission thread](https://devforum.roblox.com/t/unable-to-give-an-experience-permissions-to-use-an-audio-that-are-both-owned-by-the-same-group/2849723)
- [Staff, Feb 2025] A bug let unplayable audio look loaded on the server, with TimePosition moving and the error only on the client. A fix was said to be ready, with deployment unconfirmed — [Silent audio thread](https://devforum.roblox.com/t/audios-without-permissions-have-loaded-on-true-also-they-appear-with-the-timeposition-and-timelength-when-they-cant-be-played/3464632)

**Licensed music**
- [Official] The Creator Store holds over 100,000 free-to-use effects and tracks, with partners unnamed on this page — [Audio assets](https://create.roblox.com/docs/audio/assets)
- [Official, Sep 2024, updated Feb 2025] Distributors include DistroKid, Monstercat, APM, Clippsly and BSlick. Public tracks must be acquired to your inventory. That grant covers only the person inserting, not Team Create members or later reopenings of the file, and groups can't acquire them — [New music post](https://devforum.roblox.com/t/amplify-your-experiences-with-new-music/3164792)
- [Official] Creator Store music is for use on Roblox. Uploading or streaming it elsewhere falls under those platforms' copyright policies. Songs with explicit language were removed — [New music post](https://devforum.roblox.com/t/amplify-your-experiences-with-new-music/3164792)
- [Anecdote, Dec 2024] Licensed Music terms as quoted by developers forbid a streaming service or music library inside an experience, and allow up to 250 distinct tracks at once. Whether the cap covers only APM is disputed — [Terms thread](https://devforum.roblox.com/t/music-on-roblox-tos-rule/3305661)
- [Official, May 2024] A moderated or archived Creator Store sound effect also disappears from experiences that use it — [Public SFX post](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)

### Inferences
- Grants look keyed to the experience, so Place1, Shark Playtest and the final game may each need one if they are separate universes. Test this on the first approved upload.
- If the game may later move to a group, decide that before uploading much. Re-uploading to a group means another moderation pass per file, and group-owned permissions have a poor record.
- Failure can look like silence, so a scripted check on each client (`IsReady` plus client error output) is safer than trusting the server view.

### Gaps
- I found no official documentation on what happens to audio grants when an experience transfers owner, or on auto-grants within a group today.
- The Licensed Music terms text itself wasn't located, only developers' quotes of it.

## Runtime API

### Takeaway
Roblox's docs now discourage `Sound`, `SoundGroup` and `SoundEffect` in favour of the Audio API (out of beta since September 10, 2024). It has wired routing, an AudioFilter and sample-accurate scheduling, which suit the underwater effect and crossfades. Nothing official covers its mobile cost, so it needs phone measurements.

### Cited Findings
**Status**
- [Official] `Sound`, `SoundGroup` and `SoundEffect` are discouraged in favour of audio objects — [Audio objects](https://create.roblox.com/docs/audio/objects)
- [Official] The API exited Studio Beta on Sep 10, 2024. The post made no statement on deprecating Sound or on mobile — [Exits beta post](https://devforum.roblox.com/t/roblox-audio-api-exits-beta-enhanced-sound-controls-now-available/3153454)
- [Official] Contradiction in emphasis: the `Sound` class reference carries no deprecation message — [Sound source docs](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml). Clicking a Creator Store asset still inserts a `Sound`, while the docs say to copy its ID into an `AudioPlayer` — [Audio assets (.md)](https://create.roblox.com/docs/audio/assets.md)

**Objects and effects**
- [Official] Core objects are AudioPlayer, AudioEmitter, AudioListener, AudioDeviceOutput, AudioDeviceInput and Wire — [Audio objects](https://create.roblox.com/docs/audio/objects)
- [Official] Effects are AudioEqualizer, AudioCompressor (with ducking), AudioReverb, AudioChorus, AudioDistortion, AudioEcho, AudioFlanger, AudioPitchShifter, AudioTremolo, AudioFader and AudioAnalyzer — [Audio effects](https://create.roblox.com/docs/audio/effects)
- [Official] `AudioFilter` has FilterType, Frequency, Gain, Q and Bypass — [AudioFilter](https://create.roblox.com/docs/reference/engine/classes/AudioFilter). The types are Peak, LowShelf, HighShelf, Lowpass 6/12/24/48 dB, Highpass 12/24/48 dB, Bandpass and Notch — [AudioFilterType](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AudioFilterType.yaml)
- [Official] AudioFilter gives one customisable band and AudioEqualizer three bands of a preset shape — [Exits beta post](https://devforum.roblox.com/t/roblox-audio-api-exits-beta-enhanced-sound-controls-now-available/3153454)
- [Anecdote] AudioPlayer and AudioFader Volume is reported capped at 3. A staff reply said SoundGroups are AudioFaders underneath (search excerpts, posts not opened) — [Deep dive and beta threads](https://devforum.roblox.com/t/robloxs-new-audio-api-a-somewhat-deep-dive/3156011)

**Underwater**
- [Official] The docs' own example for AudioEqualizer is muffling all game audio when a player goes underwater — [Audio effects](https://create.roblox.com/docs/audio/effects)
- [Staff, Sep 2024] Occlusion and diffraction weren't automatic then, with AudioFilter or AudioEqualizer suggested to approximate muffling — [Exits beta post](https://devforum.roblox.com/t/roblox-audio-api-exits-beta-enhanced-sound-controls-now-available/3153454)

**Looping, timing and crossfades**
- [Official] AudioPlayer has `Looping`, `LoopRegion` and `PlaybackRegion`, plus `Ended` and `Looped` events — [AudioPlayer](https://create.roblox.com/docs/reference/engine/classes/AudioPlayer)
- [Official] `Play(atTime)` and `Stop(atTime)` schedule against `SoundService:GetMixerTime()`, and Play is described as sample-accurate and framerate-independent. Calls return an ID usable with `Cancel()` — [AudioPlayer source docs](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)
- [Staff, Nov 2025] `Sound:Play()` rewinds while `AudioPlayer:Play()` resumes, and is a no-op if already playing. Neither overlaps natively. PlayOnRemove and PlayLocalSound are described as very buggy. The recommendation is a helper that copies an AudioPlayer, rewires it, destroys it on `Ended`, and pools copies if creation cost matters — [Overlap thread](https://devforum.roblox.com/t/audioplayer-playing-should-overlap/4055469)
- [Anecdote] Rapid `:Play()` on an AudioPlayer can drop sounds where the legacy Sound played each time. The workaround was caching and cloning — [Debounce thread](https://devforum.roblox.com/t/audioplayer-is-debounced-when-calling-play/3817937)
- [Staff, Nov 2024] For non-spatial music, wire AudioPlayer directly to AudioDeviceOutput. Sending stereo through an emitter at the listener sounds effectively mono and loses quality — [Quality thread](https://devforum.roblox.com/t/very-poor-audio-quality-with-the-new-audio-api/3264049)
- [Official] The only performance note in the beta exit post: turn off `AudioAnalyzer.SpectrumEnabled` if you only need volume metering — [Exits beta post](https://devforum.roblox.com/t/roblox-audio-api-exits-beta-enhanced-sound-controls-now-available/3153454)

### Inferences
- A likely layout: all world effects through one fader bus, then one AudioFilter lowpass plus optional AudioReverb, then to the device output, with music wired separately and direct. One shared filter should cost less than one per sound, but this is unmeasured.
- Crossfade: schedule the next track with `Play(atTime)`, then fade two AudioFaders. Roblox documents the parts, not the crossfade itself.
- Bites and eats retrigger fast, so they need a preallocated pool, which also matches the project's no-allocation hot-path rule.
- Client-side use fits this game: server-driven replicated audio would add network load for no gain.

### Gaps
- I found no official or measured mobile CPU cost for wires, filters or reverb, and no direct AudioPlayer versus Sound comparison.
- I found no statement that looping is gapless. MP3 encoders are generally known to pad start and end, which I didn't source for Roblox, so test loops before choosing a format.
- Whether Roblox's transcoding changes sample rate or channels isn't stated.

## Phone performance: loading, memory, limits

### Takeaway
Roblox fetches audio on demand, decompressing small files into memory and streaming long ones, with no published thresholds or voice limits. One developer measurement suggests in-memory audio costs its decoded size whatever the bitrate, so keep effects short and mono. Pre-load by keeping players alive and checking readiness, and measure on real phones, as no one has published first-play times.

### Cited Findings
**Memory**
- [Official] Developer Console: Memory, then Client, then PlaceMemory shows `Sounds` (in-memory) and `StreamingSounds` (streaming), in MB. It opens with F9, /console, or the in-game menu's settings — [Memory usage](https://create.roblox.com/docs/studio/optimization/memory-usage)
- [Anecdote, Feb 2023] A user-uploaded 42 s clip at 38 kbps took about 7.5 MB, while a Roblox-uploaded 91 s clip took about 0.1 MB. Measurement method is unclear — [Memory thread](https://devforum.roblox.com/t/user-uploaded-audios-use-much-more-client-memory-than-roblox-uploaded-audios/2196654)
- [Staff account, reply unlabelled there, Feb 2023] The engine decides automatically: large long files stream, small ones may decompress into memory. In-memory is best for CPU. Streaming uses less memory but more CPU, and depends on disk speed. Duplicates at different positions can use more memory when streaming. No thresholds given — [Memory thread](https://devforum.roblox.com/t/user-uploaded-audios-use-much-more-client-memory-than-roblox-uploaded-audios/2196654)
- [Official] Although uncommon, AudioPlayer assets can be unloaded under extreme memory pressure, and `IsReady` then goes false — [AudioPlayer source docs](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)
- [Anecdote, Dec 2024] Sound instances cost almost nothing until played, the server doesn't load audio, effects are usually under 100 KB and music several MB as files, and the cheapest phones have about 1-2 GB — [Runtime sounds thread](https://devforum.roblox.com/t/efficient-ways-to-handle-sounds-at-runtime/3307856)

**Loading and first-play delay**
- [Official] Sounds stream in as required, and only essential assets should be preloaded. PreloadAsync yields until the instances' assets load and doesn't error on failures — [ContentProvider source docs](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ContentProvider.yaml)
- [Official] With `AutoLoad` true the asset loads when assigned, and if false on the first attempt to play. `IsReady` shows it is loaded and buffered — [AudioPlayer source docs](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml)
- [Anecdote, Aug 2026] `PreloadAsync` silently did nothing with AudioPlayers and also failed to preload Sounds in that test. First play had no delay only while the audio stayed parented, and destroying it brought the delay back. No staff reply — [Preload thread](https://devforum.roblox.com/t/can%E2%80%99t-preload-audio-players-using-preloadasync/4819196)
- [Anecdote, May 2026] A create-play-destroy module had a first-play delay, fixed by reusing preloaded Sounds — [Delay thread](https://devforum.roblox.com/t/sound-playing-delay/4623477)
- [Anecdote, undated in my notes] Creating and configuring Sounds at runtime caused frame spikes in an old thread. Reuse was the workaround — [Lag spike thread](https://devforum.roblox.com/t/sounds-causing-lag-spikes/40472)

**How many at once**
- No official cap was found in any page read.
- [Anecdote, Jun 2025] On an i5-12500H desktop with 16 GB, a hobby test ran normally up to 400 Sound instances, had slight desync at 401-450, and audio cut out from about 500 upward. Not a phone figure — [Benchmark thread](https://devforum.roblox.com/t/total-sound-instance-limit/3736250)
- [Anecdote, Jun 2025] A busy-game reply mentioned distance culling and a heat and queue system — [Benchmark thread](https://devforum.roblox.com/t/total-sound-instance-limit/3736250)

### Inferences
- The 7.5 MB figure matches decoded 16-bit 44.1 kHz stereo: 176.4 KB/s × 42 s ≈ 7.4 MB. If that holds, bitrate doesn't reduce the memory of in-memory sounds, while length and channels do. One second costs about 88 KB in mono or 176 KB in stereo, so 20 mono effects averaging 1.5 s would be about 2.6 MB. This rests on one 2023 measurement, so it needs a phone check.
- Short effects: mono, trimmed, preloaded by a pool of kept-alive AudioPlayers with AutoLoad on, waiting on `IsReady`, rather than relying on PreloadAsync.
- Music: load one track at a time, expect it to stream, and fade in once ready so a slow first load is just a late start. Avoid two players of the same long track at different positions.
- Cap voices in the client's own code, with distance culling, and pick the number from phone tests. The desktop 400 figure says nothing for a 2-3 GB phone.
- Effects should never wait on the network at the moment of a bite. Preload during spawn, and treat a sound that isn't ready as skipped, not delayed.

### Gaps
- I found no measurement of first-play delay on a slow or mobile network, and none of Audio API memory per object or phone voice limits.
- The in-memory versus streaming threshold is unpublished.
- Whether the mobile Developer Console shows these categories was not confirmed beyond the docs' menu route. An older forum post said the tab was desktop-only, likely stale ([Thread](https://devforum.roblox.com/t/roblox-developer-console-not-showing-all-values/965315), search excerpt).

## Other platform limits: maturity, volume, AI audio

### Takeaway
Audio has no maturity category of its own, but screams and heard violence count toward labels, and uploaded assets can be moderated regardless of label. I found no separate music slider in Roblox's own settings, so the game should supply one. Roblox's rules say nothing specific about AI-generated audio beyond creators being responsible for what they ship, and it offers text-to-speech but no shipping music or effect generator I could confirm.

### Cited Findings
**Maturity**
- [Official] Mild fear content includes loud or heavy breathing, a pounding heart, shrieking or screaming, jump scares and ominous music. Violence heard but not seen meets Mild — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- [Official] Unrealistic blood fits Minimal or Mild, light realistic blood Moderate, heavy realistic blood Restricted, which limits the game to age-verified players 18 and over. Bites aren't mentioned — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- [Official] Additional rules apply to uploaded assets including audio. Realistic or excessive violence, blood and crude humour may be moderated regardless of label — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- [Official] Strong language means the game is for age-verified 18+ players — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity). The Community Standards separately ban swearing in uploaded audio — [Community Standards](https://about.roblox.com/community-standards). These don't obviously agree, so keep uploaded audio free of swearing regardless.
- [Official] The questionnaire asks about shared media including audio, and about audio or video that plays automatically — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)

**Volume**
- No official source was found. A low-grade guide describes one master slider in Roblox's settings — [Sound issues guide](https://macmyths.com/7-ways-to-fix-sound-issues-on-roblox). Per-game music and effect sliders are game-made, as with Adopt Me's own — [Adopt Me support](https://support.playadopt.me/support/solutions/articles/153000194556-how-can-i-turn-my-volume-off-)
- [Official] AudioFader can control the volume of several streams at once — [Audio effects](https://create.roblox.com/docs/audio/effects)

**AI audio**
- [Official] Creators are responsible for delivered content even if AI-generated, and third-party tool output must meet the Standards and the game's maturity rating. The disclosure rule concerns AI conversations with players, and the page doesn't address audio or music — [Generative AI (.md)](https://create.roblox.com/docs/generative-AI.md)
- [Official] `AudioTextToSpeech` exists among audio objects — [Audio overview](https://create.roblox.com/docs/audio). A beta Text-to-Speech API was seen only on a mirror of the DevForum post — [Mirror](https://scriptagc.wasmer.app/https_devforum_roblox_com/t/beta-text-to-speech-api-from-text-to-voice-content-instantly/3792085)
- [Official, search excerpt] Studio's Assistant is described as writing code and generating materials, meshes and models, with no music or effects named — [AI on Roblox](https://create.roblox.com/docs/en-us/ai/accelerated-workflows)
- [Trade press, Oct 12, 2026] Roblox brought the Audioscape team in-house. The article describes an AI Audio Agent and AI audio search, says the technology will become native to the platform, and gives no release date or Roblox statement — [PocketGamer.biz](https://www.pocketgamer.biz/roblox-brings-audioscape-team-in-house-to-develop-ai-audio-tools/)

### Inferences
- If the game has people screaming, declare it in the fear section, and expect at least Mild from audio alone. Blood realism will probably decide the final label, not sound.
- Provide music and effect sliders through two AudioFaders, and persist them per player.
- Treat generated audio exactly like any other upload for moderation and fingerprinting, since no separate rule was found.

### Gaps
- I found no official list of Roblox's own player sound settings.
- I found no Roblox rule specifically on AI-generated audio or any disclosure requirement for it. The Terms of Use weren't read in full.
- Whether any Audioscape feature has shipped to creators as of today is unconfirmed.
