# Sound effects: routes to game-ready SFX for a Roblox shark game, by script (as of 2026-11-06)

Reading note: several licence pages blocked direct fetching (Zapsplat, Roblox Terms of Use, OpenGameArt FAQ, BBC licensing, ElevenLabs help centre, Audiokinetic). Where that happened the finding says so and names the secondary source. Nothing here is legal advice. Nothing was downloaded, installed or signed up for.

## Synthesis by code: which tools run headlessly, what they are good for, and where they fall short

### Takeaway
Everything needed for UI, whooshes, bubbles, water beds and rumble can be made headlessly and at no cost, with no licence risk on the output (Python and NumPy/SciPy is the simplest route, and Csound, SuperCollider NRT and pyo also work). sfxr-family tools only make retro sounds, which suit UI and stingers at most in this game. No source I found shows synthesis producing a believable organic bite or crunch, so those should come from recordings or AI generation.

### Cited Findings

**sfxr family**
- rFXGen: open source under an unmodified zlib/libpng licence, with a real CLI. `rfxgen --generate <preset>` takes presets coin, laser, explosion, powerup, hit, jump and blip. `--format <sample_rate>,<sample_size>,<channels>` allows 22050/44100 Hz, 8/16/32 bit, mono/stereo. Exports .wav, .qoa, .raw, .h. Default is 44100, 16 bit, mono. Binaries are free only if you compile them yourself; the copyright line runs 2015-2026, so it is still active — [rFXGen GitHub](https://github.com/raysan5/rfxgen)
- jsfxr: Unlicense, an npm package `jsfxr`, "Maintained by Chris McCormick". `sfxr.toWave(sound)` returns a WAV data URI and `sfxr.toBuffer(sound)` returns raw samples, so Node can render without a browser, though headless mode is not documented as such. An undocumented `sfxr-to-wav` file sits in the repo. Presets: pickupCoin, laserShoot, explosion, powerUp, hitHurt, jump, blipSelect, synth, tone, click, random — [jsfxr GitHub](https://github.com/chr15m/jsfxr)
- ZzFX: MIT, "Less than 1 kilobyte when compressed", up to 20 numeric parameters per sound. WAV export is offered in the web sound designer. The micro library plays through a browser AudioContext, and the repo does not document headless rendering — [ZzFX GitHub](https://github.com/KilledByAPixel/ZzFX)

**Synthesis languages (headless)**
- Csound renders from the command line with no audio device: `csound -W -o output.wav yourfile.csd` — [Csound manual](https://csound.com/docs/manual/CommandFlags.html)
- SuperCollider's NRT mode: "it no longer connects to audio drivers. Like an ordinary command-line program, it simply produces an output audio file." The same wiki notes its NRT guide was incomplete at that revision — [SuperCollider wiki](https://github.com/supercollider/supercollider/wiki/Recording-in-SuperCollider/7dd782abe49cdbd71f0c9bcd50e66d07803df3ec)
- Supriya is a Python API for SuperCollider with a non-realtime workflow (create a session, schedule events, render to disk) — [Supriya on PyPI](https://pypi.org/project/supriya/22.8b0)
- A third-party MCP tool, `sc_render`, wraps this: it runs SuperCollider code offline, writes a WAV and reports peak and RMS so an agent can catch silence or clipping. It shows the pattern is already in use with agents; I did not assess its quality — [sc_render](https://glama.ai/mcp/servers/pimvanoerle/sclang-mcp/tools/sc_render)
- pyo: `Server(audio='offline')` will "save the audio output in a soundfile as fast as possible in blocking mode", with `recordOptions(dur, filename, ...)` setting the output. The docs page shows version 1.1.0 and does not state whether that is the latest — [pyo Server docs](https://belangeo.github.io/pyo/api/classes/server.html)

**Procedural recipes**
- Minnaert resonance: f = (1/(2πa))·√(3γp/ρ). For an air bubble in water at standard pressure, f·a ≈ 3.26 m/s, so a 1 mm radius gives about 3.26 kHz — [Wikipedia: Minnaert resonance](https://en.wikipedia.org/wiki/Minnaert_resonance)
- van den Doel (2005) treats bubbles as the primitive for liquid sound: a single-bubble model checked with a small user study, plus a stochastic real-time model for streams, pouring water and rain built from it — [history of the work, Kees van den Doel talk](https://www.cs.ubc.ca/~kevinlb/LCI/03/vandendoel-040312.html); [Sounding Liquids, Moss et al.](https://gamma.cs.unc.edu/SoundingLiquids/soundingliquids.pdf). (Seen as search summaries; the PDFs could not be read as text here.)
- Moss et al. (2010) report that van den Doel's study found a value of about 0.1 best for the realistic pitch rise, and that initial amplitude is the open question — [Sounding Liquids](https://gamma.cs.unc.edu/SoundingLiquids/soundingliquids.pdf) (search summary, so the parameter's definition is unconfirmed)
- Farnell's *Designing Sound* has parts Theory, Tools, Technique and Practicals — [library record](https://catalogue.kozlib.gr/vufind/Record/34233?lng=de). Practical 13 is Running Water, in Pure Data, noting that more concurrent bubble models give better water — [MIT companion code](https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/8375/designing_sound.zip/practical13.html). A review lists telephones, running water, jet engines, birds and explosions among the practicals — [Array journal review](https://journals.qucosa.de/array/article/download/2507/2343/4121)

### Inferences
- For this game a plain Python script is the lowest-friction synthesis route: no new toolchain, and the agent can analyse in the same process. Csound or SuperCollider earn their setup cost only if a sound needs many interacting voices.
- Good candidates by synthesis: underwater ambience bed (filtered noise plus sparse random bubbles), swim and boost whooshes (noise through a swept band-pass with an amplitude envelope), bubbles and bubble trails, low surface rumble, boat and aircraft drones (harmonic stack plus noise, then a low-pass), UI clicks, and level-up stingers.
- Poor candidates: bites, crunches, gulps and creature calls. These rely on complex broadband transients from real materials. I found no source showing convincing procedural versions, and the foley practice below suggests why.
- sfxr's retro voice clashes with an ocean, except possibly UI. The stud art style is toy-like, so a mild retro UI could suit it; that is a call for a human.
- Output licence risk is nil for scripted synthesis, since the agent writes the sound itself. It is the only route with no third party in the chain.

### Gaps
- I did not retrieve Pure Data's headless flags or its licence, or the licences of Csound, SuperCollider and pyo from primary pages. Using them as tools should not affect the output, but verify if they are shipped or modified.
- I could not read van den Doel's exact equations (the PDFs came back as compressed streams and no PDF library is installed). The commonly used form is an exponentially decaying sine with a slowly rising pitch, but that detail is from memory and needs checking against "Physically based models for liquid sounds", ACM TAP 2(4), 2005.
- I did not research ChipTone. I also found no published comparison of sfxr ports, or evidence on how well procedural whooshes hold up against recordings.
- I did not confirm a full list of Farnell's practicals (bubbles, rain, fire).

## AI sound effect generators: API, local use in 8 GB VRAM, licences, quality

### Takeaway
ElevenLabs Sound Effects is the most practical hosted route: a script-friendly API, commercial use on any paid plan, and about 750 seconds of output a month at the $6 tier. Among local models, MOSS-SoundEffect v2.0 (Apache-2.0) is the most promising for a commercial game but is new and its VRAM need and training data are undocumented; Stable Audio Open is usable under $1M annual revenue. AudioGen and TangoFlux can't be used in a commercial game. No independent test covers bites and crunches, so a human must judge them.

### Cited Findings

**Comparison**

| Model | Access | Licence for commercial game | Length / rate | Note |
|---|---|---|---|---|
| ElevenLabs SFX | Hosted API | Paid plan yes, free plan no | Up to 30 s | v2 removed 2027-03-01, use v3 |
| Stable Audio Open 1.0 | Local | Yes under $1M annual revenue | Up to 47 s, 44.1 kHz stereo | VRAM not stated on the card |
| Stable Audio Open Small | Local, CPU or GPU | Same licence family; see conflict below | Up to 11 s, 44.1 kHz stereo | Arm-optimised builds |
| MOSS-SoundEffect v2.0 | Local | Apache-2.0 | Up to 30 s, 48 kHz | 1.3B params by one table, VRAM not stated |
| Meta AudioGen | Local | **No: weights CC-BY-NC 4.0** | Not stated | Code alone is MIT |
| TangoFlux | Local | **No: research use** | Not checked | WavCaps data academic only |
| AudioLDM | Local | **Unclear, treat as no** | Not checked | No licence in README per aggregator |

**ElevenLabs**
- Endpoint `POST /v1/sound-generation` with `text`, `loop`, `duration_seconds` (0.5–30), `prompt_influence` (default 0.3) and `model_id`. Output format is a query parameter, defaulting to `mp3_44100_128`. PCM and WAV at 44.1 kHz require Pro or higher; MP3 192 kbps requires Creator or higher — [ElevenLabs API reference](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert)
- Cost: "40 credits per second when duration is specified". Duration range given as 0.1–30 s, which conflicts with the API page's 0.5. `eleven_text_to_sound_v2` is deprecated and will be removed on "March 1, 2027". v3 follows multi-part prompts more closely. This page is ambiguous on looping beyond 30 s — [ElevenLabs capabilities docs](https://elevenlabs.io/docs/capabilities/sound-effects)
- Prompt limit 450 characters — [ElevenLabs docs](https://elevenlabs.io/docs/nl/eleven-creative/playground/sound-effects)
- Conflicting cost figures: an older help article reportedly says 20 credits per second (the page blocked fetching) — [ElevenLabs help, via search](https://help.elevenlabs.io/hc/en-us/articles/25735337678481); third parties give 200 credits per auto-length generation — [Cinevva guide](https://app.cinevva.com/guides/ai-sound-effect-generators); and $0.12 per minute for the API — [ModelsLab comparison](https://modelslab.com/sound-effects-api-pricing.md). I treat the official docs' 40 credits per second as current.
- Plans: Free 10,000 credits a month with no commercial licence; Starter $6/mo; Creator $22/mo; Pro $99/mo — [Cinevva guide, Sept 2026](https://app.cinevva.com/guides/ai-sound-effect-generators). Starter includes 30,000 credits — [search summary of third-party pricing pages, e.g. Dupple](https://dupple.com/learn/is-elevenlabs-free). These are not from ElevenLabs' own page; check before budgeting.
- Rights: "As long as you have a paid account, you can use our sound effects royalty-free in commercial projects"; the free plan is "Personal use only" — ElevenLabs quoted by [8frame, 2026-09-29](https://www.8frame.co/blog/best-ai-sound-effects-generator-2026). Note that 8frame sells access to this model. I did not reach ElevenLabs' terms themselves, so game distribution and re-upload are unconfirmed.

**Stability**
- Stable Audio Open 1.0: "variable-length (up to 47s)" stereo at 44.1 kHz, trained on about 486,492 recordings (472,618 from Freesound, 13,874 from the Free Music Archive), all CC0, CC BY or CC Sampling+. "better at generating sound effects and field recordings than music" — [model card](https://huggingface.co/stabilityai/stable-audio-open-1.0)
- Community License covers those with "less than $1M in annual revenue" and allows commercial use; above that needs an Enterprise licence. Use in commercially aimed research requires registering with Stability — [Stability licence page](https://stability.ai/license)
- Stable Audio Open Small: up to 11 s, 44.1 kHz stereo, runs on CUDA or CPU with Arm optimisation. **Conflict:** this card was read as saying commercial use requires a separate licence, while the licence page allows it under the threshold — [model card](https://huggingface.co/stabilityai/stable-audio-open-small). Read the full agreement before shipping either.

**Newer open models**
- MOSS-SoundEffect v2.0: Apache-2.0, up to 30 s per call (default 10), 48 kHz, 1.3B parameters in one table and "1B params" in the metadata. No VRAM figure and no training-data description — [model card](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0). Reported to target sound effects and ambient audio, with commercial use allowed — [AIFilms blog](https://studio.aifilms.ai/blog/moss-soundeffect-v2-open-source-sound-design); [Communeify review](https://www.communeify.com/en/blog/openmoss-soundeffect-v2-0-review-ai-audio-generation-guide/). These are low-authority reviews.

**Models a commercial game can't use**
- AudioGen (AudioCraft): code MIT, weights "released under the CC-BY-NC 4.0 license" — [AudioCraft GitHub](https://github.com/facebookresearch/audiocraft). 8frame says that excludes ads, client work and monetised video — [8frame](https://www.8frame.co/blog/best-ai-sound-effects-generator-2026)
- TangoFlux: checkpoints for research use; commercial use needs Stability registration or a separate licence, and WavCaps-sourced data is limited to academic use — [TangoFlux LICENSE](https://huggingface.co/declare-lab/TangoFlux/blob/main/LICENSE.md)
- AudioLDM: README states no licence and the project cites the UK academic-research data exception, per an aggregator. It also gives 8 GB VRAM — [SourcePulse](https://www.sourcepulse.org/projects/1855459). Secondary source only.

**Other hosted services, per a vendor's comparison**
- Adobe Firefly from $9.99/mo with one SFX costing 10 credits, commercial per Adobe's own claim. Stable Audio hosted $12/mo Professional for commercial use under a revenue cap. Krotos Studio needs Pro or Max for games. Cinevva sells its own generator, so treat comparisons with care — [Cinevva guide](https://app.cinevva.com/guides/ai-sound-effect-generators)

**Quality reports**
- Cinevva's opinion, not a test: ElevenLabs gets close first try on single one-shots (impacts, footsteps, UI clicks); Stable Audio suits layered textures and ambient beds and is overkill for single hits; "The transient (the first ~20 ms) matters most", and generators that smear the attack sound late; tails often need trimming, and a high noise floor makes the trim audible. Its workflow: libraries for everyday sounds, generate what doesn't exist, prompt for dry audio, generate longer than needed for loops and crossfade 50–100 ms — [Cinevva guide](https://app.cinevva.com/guides/ai-sound-effect-generators)
- Sound designer Randy Thom on ElevenLabs' Sora demo: "mediocre at best in my opinion", though impressive that it could be done at all — [Sound Ideas blog](https://sound-ideas.com/blogs/sound-ideas/sound-design-and-ai). The demo is from an earlier model generation.
- ElevenLabs concedes AI sound can lack "the nuanced imperfections" of real audio and suggests mixing in natural sound — [ElevenLabs blog](https://elevenlabs.io/blog/how-to-create-ai-sound-effects-and-background-voices-with-ai-generated-technology)

### Inferences
- Budget (my arithmetic at 40 credits/s): Starter's 30,000 credits is 750 s. About 100 sounds at 1.5 s with 4 candidates each is 600 s, so one month of Starter would nearly cover a full first pass. 44.1 kHz WAV or PCM needs Pro at $99/mo. Lower tiers mean MP3, Opus or lower-rate formats (the page does not itemise which tier gets which), and a lossy source adds a second lossy generation once Roblox transcodes. Pro for one month is worth considering for final assets.
- 8 GB VRAM: 1.3B parameters at 16-bit is about 2.6 GB of weights for the MOSS model alone (my arithmetic), so it may fit, but this needs a test run. Nothing I read confirms it.
- MOSS's unstated training data is the main risk: an Apache licence covers the weights but tells you nothing about what they were trained on.
- Generate many candidates and filter with the numeric checks below, then have a human pick. The agent can spot a smeared attack from the rise time, though it can't hear whether the bite sounds like a bite.
- Generated mouth sounds carry a moderation risk that scripted bubbles don't. Wet chewing and gulping, or anything voice-like, could be heard in ways the prompt never meant. Given this project's account ban over a texture, a human should listen to those before upload.

### Gaps
- I found no independent, measured comparison of these models on bites, crunches or underwater sounds, and no sound-designer forum threads on ElevenLabs transients. This remains the largest quality unknown.
- VRAM needs: no official figure for Stable Audio Open, MOSS-SoundEffect or TangoFlux.
- One search result mentioned MiDashengLM-Gen (Xiaomi, reportedly Apache-2.0, August 2026). "Stable Audio 3.0" and "AudioCraft 2" appeared only in a low-authority guide. None verified; I did not research HunyuanVideo-Foley or other video-to-audio models.
- Whether uploading AI output to Roblox has any issue under ElevenLabs' terms was not confirmed from the primary text. Copyright status of purely AI-generated sound is also not settled in these sources.

## Free and paid libraries: commercial Roblox use, attribution, redistribution, and re-upload

### Takeaway
Safest by licence are Kenney and Freesound CC0, then Creator Store audio for use on Roblox only. Sonniss, Pixabay, Zapsplat and Soundsnap all permit sounds inside a game but forbid passing them on standalone, so a raw Roblox upload is a grey area under each and process-then-upload is the safer way. BBC Sound Effects is ruled out. Scripted use of the Freesound API may itself need a commercial agreement.

### Cited Findings

**Comparison**

| Source | Commercial Roblox game | Attribution | Standalone redistribution | Re-upload risk |
|---|---|---|---|---|
| Kenney | Yes (CC0) | Optional | Not restricted on the page read | Low |
| Freesound CC0 | Yes | None | No limit under CC0 | Low; check each file |
| Freesound CC BY | Yes with credit | Required | Allowed with credit | DRM clause, see below |
| Freesound CC BY-NC | **No** | n/a | n/a | n/a |
| Sonniss GDC | Yes | None | **Forbidden "as sound effects"** | Grey; never put on the Creator Store |
| Pixabay | Yes | None | **Forbidden standalone** | Grey if unchanged |
| Zapsplat | Yes | Free tier yes, Gold no | **Forbidden standalone** | Grey; official text not read directly |
| Soundsnap | Yes, plan by budget | Optional | **Forbidden "as they are"** | Highest of the paid; "digital platforms of any kind" |
| Epidemic Sound | Unclear for SFX | Unclear | Unclear | Subscription-tied; avoid |
| BBC Sound Effects | **No** | n/a | n/a | "no uploading to social media sites" |
| Roblox Creator Store | Yes, on Roblox | None stated | n/a | No upload needed |
| OpenGameArt | Per item | Per item | Per item | Skip GPL |

**Freesound**
- API search takes `filter=license:"Creative Commons 0"`; licence values are "Attribution", "Attribution NonCommercial" and "Creative Commons 0". Original-file download requires OAuth2, while the sound instance lists mp3 and ogg previews. Rate limits are per user with burst and 24-hour windows — [Freesound API docs](https://freesound.org/docs/api/resources_apiv2.html)
- **"You can use the Freesound API for free only for non-commercial purposes."** For commercial use, "contact us using the Freesound contact form" — [Freesound API terms summary](https://freesound.org/docs/api/terms_of_use.html). Full text at freesound.org/help/tos_api/, which I did not read.
- Older sounds may carry the legacy Sampling+ licence — [Swarmify, Oct 2026](https://swarmify.com/blog/free-sound-effects-websites/)
- CC BY 4.0 attribution may be satisfied "in any reasonable manner based on the medium, means, and context", including a hyperlink to a page with the details. It also says you may not "apply any Effective Technological Measures to, the Licensed Material if doing so restricts exercise of the Licensed Rights" — [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en)

**Sonniss GDC bundles**
- "Licensee may use the licensed sound effects on an unlimited number of projects", "for personal and commercial projects without attribution" — [Sonniss licence](https://sonniss.com/gdc-bundle-license)
- "Licensee may not distribute, publish, sub-license or otherwise supply the sound effects as sound effects", and finished projects "may be shared, published and sold in the normal way". Sublicensing needs written permission. AI training is "expressly prohibited". The version on your download date governs — [Sonniss licence](https://sonniss.com/gdc-bundle-license)
- GDC 2026 bundle exists — [Rekkerd](https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/)

**Kenney**
- "all game assets on the asset pages are public domain licensed (CC0)"; "You're free to use them, even in commercial projects". Credit optional; don't use the logo — [Kenney support](https://kenney.nl/support)
- All Kenney audio is CC0 — [Cinevva free guide, Sept 2026](https://app.cinevva.com/guides/free-sound-effects-music)

**OpenGameArt**
- Licences per item: CC0, CC-BY, OGA-BY or GPL. GPL audio is "legally awkward in a closed-source game" — [Cinevva free guide](https://app.cinevva.com/guides/free-sound-effects-music). The OpenGameArt FAQ blocked fetching.

**BBC Sound Effects**
- RemArc permits "specified personal, research and formal educational uses". The download notice excludes commercial use and points buyers to Pro Sound Effects; the licence says "no uploading to social media sites". Credit form: "bbc.co.uk – © copyright [year] BBC" — [Swarmify, Oct 2026](https://swarmify.com/blog/free-sound-effects-websites/). The BBC's own licensing page could not be fetched.

**Pixabay**
- "You cannot sell or distribute the Content (either in digital or physical form) on a Standalone basis", where Standalone means "no creative effort has been applied to the Content and it remains in substantially the same form". Scraping for machine learning is prohibited; the terms don't address games — [Pixabay terms](https://pixabay.com/service/terms/). Attribution is not required — [licence summary](https://pixabay.com/service/license-summary/)

**Zapsplat** (official pages returned 403; quotes come from search summaries of the official text)
- Sounds can be used in games and apps, but the client may not "extract, redistribute, resell, sublicense, share or otherwise exploit the Licensed Audio on a standalone basis outside of that end product" — [Zapsplat licence](https://www.zapsplat.com/license-agreement). Redistribution through apps, social networks or physical media is prohibited — [same](https://zapsplat.com/license-type/standard-license/)
- Basic users must credit Zapsplat "wherever reasonably possible" and get MP3 with limits — [Swarmify](https://swarmify.com/blog/free-sound-effects-websites/). Sounds downloaded during Gold keep attribution removal for life — [Zapsplat FAQ](https://www.zapsplat.com/faq-category/license-and-usage/)

**Soundsnap**
- Pro covers video games and apps up to a $500k budget, Pro+ above. Prohibits: "Resell, rent, sublicense, transmit, and/or distribute or re-distribute the Sounds 'as they are' in any context", and "putting our sounds and available content on any CD(s), websites, and/or digital platforms of any kind". Attribution optional. ML training prohibited without a special licence. Plan prices aren't on the page — [Soundsnap licence](https://www.soundsnap.com/licence)

**Epidemic Sound**
- Music via API is cleared for commercial game releases: "Yes, on a paid Scale or Enterprise plan". "The Free tier is for prototyping only, capped at 50 downloads with no commercial license." Roblox isn't mentioned and subscription SFX terms for games aren't spelled out — [Epidemic Sound game development](https://www.epidemicsound.com/game-development/). Publishing SFX requires an active subscription per its pages — [Epidemic Sound SFX](https://epidemicsound.com/sound-effects/)

**Roblox Creator Store and uploads**
- The Creator Store offers free-to-use audio made by Roblox and the community, "more than 100,000 professionally-produced sound effects and music tracks" from partners, used by asset ID. Imports require that "You have the legal rights to the audio". Limits: under 20 MB, 7 minutes, ≤48 kHz; 2,000 free imports per 30 days if ID-verified, 100 otherwise. Imported audio is private to you by default; you can grant access to specific people and experiences — [Roblox audio assets](https://create.roblox.com/docs/audio/assets)
- Public SFX need a one-time Audio Distributor application, under 10 s, and a classifier pass — [DevForum announcement](https://devforum.roblox.com/t/public-sound-effects-upload-are-now-available-for-creators/2980704)

### Inferences
- **The Freesound API limit is the surprise for an agent.** Scripted search for a commercial game could count as commercial API use. Options: email Freesound, or have the developer download chosen CC0 sounds by hand through the website. Ask first.
- **Re-upload reading.** A sound uploaded as its own Roblox asset is stored on Roblox's servers and reachable by ID. Keeping it private, used only by this experience and never distributed on the Creator Store, is closest to "inside the finished game". Sonniss's "as sound effects" wording, Pixabay's "Standalone", Zapsplat's "outside of that end product" and Soundsnap's "digital platforms of any kind" are all more comfortable with a processed or layered sound than a raw file. That is a reasonable reading and not a ruling. Soundsnap's language is the harshest, so ask them by email if it would be used.
- Never publish a Sonniss, Zapsplat, Pixabay or Soundsnap-derived sound to the Creator Store: this would plainly be distributing it as a sound effect.
- Sonniss, Pixabay and Soundsnap ban or limit ML training, so don't feed those files to any model. A generator's audio-to-audio mode counts as a risk.
- Prefer CC0 to CC BY: a credits screen is cheap, but the DRM clause is an unresolved question on a platform where files can't readily be pulled back out. If it comes to CC BY, keep a credits list from the start.
- Don't depend on a subscription for sounds in a live game (Epidemic). One-time-licensed or CC0 audio has no such tail.
- CC0 tags on Freesound are the uploader's claim. Keep each sound's URL, licence and date in a provenance file, as `art/PROVENANCE.md` already does for art.
- Creator Store sounds use up no import quota and carry no upload moderation risk to the account, but they are harder to process (no file to layer) and a third party could remove them. Good for placeholder or stock sounds.

### Gaps
- **Roblox Terms of Use text could not be fetched (403)**, so I couldn't quote the licence uploaders grant Roblox. This matters for sublicensing clauses (Sonniss, Soundsnap, Zapsplat). Another researcher may cover it; the report should not assert compatibility without it.
- Creator Store sounds: I found no statement on use outside Roblox or on who warrants rights in community uploads.
- Soundsnap plan prices and Zapsplat's Gold price not retrieved. Pixabay's and Kenney's SFX inventories not checked for shark-relevant sounds.
- I found no case of any library enforcing against a Roblox upload, either way.

## Processing by script: layering, underwater treatment, variation sets, and how designers make bites

### Takeaway
Bites and crunches are conventionally made by layering food foley (celery for bone, soft fruit for wetness, peppers for rip), pitched down and heavily edited, which a script can do given source recordings. Pedalboard covers almost all the chain in Python. I found no authoritative recipe for underwater treatment; the usual method of low-pass plus reverb is craft knowledge and needs human judgment.

### Cited Findings

**Foley for bites and crunches**
- Trevor Burke, sound designer at Deep Silver Volition: "ripping bell peppers for a punch, cracking celery for broken bones and squeezing grapefruit for the sound of blood" — [Daily Illini](https://dailyillini.com/?p=312982)
- "The bone-breaking sounds in *Arkham City* were made by snapping celery", and "Raw sounds alone aren't enough and are often edited for hours" — [GameLuster](https://gameluster.com/behind-the-sounds-pong-to-batman/)
- Student class exercise for a zombie bite: "chewing chocolate for the initial bite", "snapping celery" for bones, "peeling oranges to emulate the tearing of flesh", then "pitched down an octave or so and some equalisation was added" — [UAL student blog](https://23023824.myblog.arts.ac.uk/?p=161). Low authority, but it is a concrete recipe.
- Another student project combined pineapple for its liquid with celery for the snap — [UAL student blog](https://chrissie.myblog.arts.ac.uk/?p=175)
- Gary Hecker "first wraps his celery in a damp cloth" for breaking bones; Marko Costanzo's twisted celery made the spine crunch in *The Big Lebowski* — [Mental Floss](https://www.mentalfloss.com/article/91335/how-foley-artists-use-food-make-sound-effects)
- "soft fruits like peaches and oranges can be squished in a satisfyingly gory way" — [eonmusic](https://www.eonmusic.co.uk/features/all-you-need-to-know-about-video-game-sound-effects)

**Underwater**
- Subnautica's developers said they weren't aiming for realism, more sci-fi; GoPro audio was too poor for sound design but useful as a reference — [Unknown Worlds](https://unknownworlds.com/news/underwater-sound-recording-subnautica) (from a search summary of developer posts; the page itself was not opened, and the realism remark may come from a related forum post)
- subROV's designer: sound "travel[s] differently" in the ocean, chose to keep a distant whale audible even if not accurate, and warns that vessel and engine sounds need deliberate balancing to avoid annoyance — [80 Level](https://80.lv/articles/realism-sound-design-in-subrov-underwater-discoveries)
- Water sound quality improves with more concurrent bubble models — [Farnell Practical 13](https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/8375/designing_sound.zip/practical13.html)

**Tools**
- Pedalboard (Spotify): GPL-3.0, Windows wheels. Effects include Compressor, Convolution, Delay, Distortion, Gain, HighpassFilter, LadderFilter, Limiter, LowpassFilter, MP3Compressor, PitchShift, Resample, Reverb, Bitcrush; loads VST3 on Windows — [Pedalboard GitHub](https://github.com/spotify/pedalboard)
- pyloudnorm: MIT, ITU-R BS.1770-4 loudness, loudness range, normalisation. Default gating block is 400 ms, adjustable to 200 ms — [pyloudnorm GitHub](https://github.com/csteinmetz1/pyloudnorm)
- ffmpeg filters: `ebur128` for LUFS and peaks, `astats` for clipping and DC offset, `silencedetect` for silence — [FFmpeg cookbook](https://ffmpeg-cookbook.pages.dev/en/articles/astats/); [ebur128 docs](https://ayosec.github.io/ffmpeg-filters-docs/4.3/Filters/Multimedia/ebur128.html)
- Force-to-mono summing needs normalising and a check for phasing — [Hulme, Game Developer, 2019](https://www.gamedeveloper.com/audio/unity-audio-import-optimisation---getting-more-bam-for-your-ram)

### Inferences
- A workable scripted bite: a sharp attack layer (crisp snap), a body layer (crunch, pitched down about an octave for size), a wet tail (squish), a low thump for weight, then compression. These are source files plus a recipe, so a Python builder can generate variations by shifting pitch a few semitones per layer, adjusting offsets by a few ms, and swapping layers. Scale per shark tier by pitching lower and adding sub.
- Layered material from different sources helps the licence point: it is no longer "substantially the same form".
- Underwater treatment by script (craft practice, not sourced above): low-pass around 500–1500 Hz depending on depth, short dense reverb with no long tail, gentle pitch-down, bubbles added on top, and a noise bed that is modest in volume. Bite sounds should not be fully muffled since they are the core reward; keep the attack audible. Runtime filters in Roblox could do the surface-versus-underwater switch rather than baking two versions (another researcher covers those).
- Licence note: Pedalboard is GPL, but it runs as a build tool and doesn't ship with the game. I would not expect that to affect processed audio, though this is my reading and not a sourced statement.

### Gaps
- I found no authoritative written recipe (GDC talk, A Sound Effect article) for underwater filter settings, and no shark-game audio postmortem. The cutoffs above are unsourced starting points.
- I did not verify SoX's current maintenance status (my memory is that it has been little changed for years) or check librosa's docs directly. Treat ffmpeg and Pedalboard as the safer default.
- I found no source on layering ratios or levels for bites.
- The GameDev Stack Exchange answer on Overgrowth's pineapple blood squirts could not be re-read (mirror returned 410).

## Keeping it light for phones: length, rate, bitrate, variations, voices

### Takeaway
Published guidance points to mono for positional effects, one-shots under about 50 KB in compressed form, Vorbis around quality 35–50 on mobile (or 48–96 kbps), sample rates as low as 16–24 kHz where content allows, and a hard voice cap of about 20–30 with at most about 3 of any sound type. Almost all of it is engine-specific or blog-level. I found no evidence-based standard for how many variations a sound needs.

### Cited Findings
- Stereo clips use about twice the memory of mono, and fully 3D sources play mono anyway — [Game Dev Beginner](https://gamedevbeginner.com/unity-audio-optimisation-tips/); [DEV Community](https://dev.to/gameoptim/how-can-you-optimize-audio-resources-in-unity-without-hurting-performance-or-sound-quality-3bg)
- Illia Gogoliev (Plarium), Jan 2024: Google's advice is to leave content at 48,000 Hz; if compression is needed "start with 24,000 Hz or 16,000 Hz". Team risk zone "in the range of 20 to 30 simultaneous voices", against Audiokinetic's 50–100, which he calls "a very optimistic estimate". His example caps a sound type at three voices however many objects trigger it. Audio gets "at least 10%" of default build size. Mix targets: Sony −18 LUFS, Google −16 LUFS, with no store enforcement. Measure over 30–40 minutes of real play — [DOU](https://gamedev.dou.ua/blogs/mobile-audio-challenges-and-their-solutions/?hl=en)
- Zander Hulme, 2019, Unity 2018.3: mobile Vorbis quality 50 for one-shots and non-dialogue vocalisations, 35 for long environmental loops. Vorbis size vs PCM: q75 about 10%, q50 about 7%, q25 about 4%. Decompress on Load holds raw PCM in RAM; Compressed in Memory saves RAM but costs CPU on each play. CPU per voice: PCM ~0.05%, ADPCM ~0.2%, Vorbis ~0.5%. Streaming more than one stereo file at once "heavily taxes" low-end CPUs. "Optimise" lowers rate to twice the highest frequency — [Game Developer](https://www.gamedeveloper.com/audio/unity-audio-import-optimisation---getting-more-bam-for-your-ram)
- OGG or Opus at 48–96 kbps, one-shots under 50 KB — [Cinevva guide](https://app.cinevva.com/guides/ai-sound-effect-generators)
- Unity's default cap is 32 voices — [Game Dev Beginner](https://gamedevbeginner.com/unity-audio-optimisation-tips/). Mobile limits closer to 8 are anecdotal — [Unity forum](https://discussions.unity.com/t/what-is-the-limit-for-the-number-of-sounds-that-unity-can-play-at-one-time/535722). Android has no fundamental limit, the constraint being CPU and latency — [Unreal forum](https://forums.unrealengine.com/t/is-there-still-a-12-channel-limit-for-android-does-new-audio-engine-allow-for-increase/96393)
- Merge simultaneous identical sounds or limit retrigger rate, and let the least important drop at the cap — [Bugnet](https://bugnet.io/blog/how-to-fix-perf-audio-too-many-sources). Unreal's concurrency settings expose per-group maximums and retrigger time, scaled per platform — [Epic docs](https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Utilities/Struct/MakeSoundConcurrencySettings?lang=en-US)
- Measured targets: Auphonic −16 LUFS for mobile, and AES says not lower than −20 LUFS for stream audibility on mobile. True peak about −1 dBTP — [Auphonic](https://auphonic.com/blog/2013/01/07/loudness-targets-mobile-audio-podcasts-radio-tv/); [AES TD1004, via Scribd](https://www.scribd.com/document/440898812/AESTD1004-1-15-10-pdf). These are for streams and podcasts, not games. Rob Bridgett argued a single mobile standard "seems to make very little practical sense" — [Designing Sound, 2013](https://designingsound.org/2013/02/20/different-loudness-ranges-for-console-and-mobile-games)

### Inferences
- Starting spec for this game (my synthesis; Roblox transcodes uploads, so check against the Roblox researcher's notes):
  - Mono for everything positional; stereo only for UI stingers and the ambience bed, if at all.
  - Authored at 44.1 or 48 kHz, unless a sound has little high content. Phone speakers reproduce little low bass, so shark-weight thumps need upper harmonics or they vanish; low-end content should not be the only thing conveying size.
  - Lengths: UI 50–200 ms; bites 150–500 ms; gulps 200–400 ms; whooshes 300–800 ms; splash up to about 1.5 s; loops short enough to fit a modest memory budget.
  - Variations: bites 4–6 per size class since they are the core loop, fish gulps 3–4, whooshes 2–3, UI 1. Runtime pitch and volume randomisation (around ±5–10%) stretches each further. These numbers are craft convention, not measured.
  - Voices: 16–24 total on low-end phones, top priority to the local player's own sounds. No more than 2–3 of one type. Other players' and NPC sounds at distance can be dropped or merged. Hundreds of fish mean many eat events, so a retrigger limit on gulps is essential.
- Prefer one shared underwater bed plus a few one-shot layers to many long loops. Long stereo loops are the main memory and streaming risk.
- Judge any phone claim by measurement on a real device, per AGENTS.md.

### Gaps
- I found no published figures for 2–3 GB Android audio memory budgets, or on-device data for round-robin counts versus perceived repetition. Middleware docs (FMOD, Wwise) and postmortems were not found in these searches.
- Audiokinetic's claim that phone speakers clip above −8 dB RMS appeared in a search summary only; the page blocked fetching, so it is unconfirmed.

## Checking without ears: what an agent can measure and what a human must judge

### Takeaway
An agent can reliably catch technical defects (clipping, silence, wrong length, DC offset, loudness outliers, wrong rate or channels, seam clicks in loops) and can screen candidates. It can't decide whether a sound is believable, satisfying, or free of unfortunate associations; the developer must listen to anything that ships, on a phone speaker.

### Cited Findings
- `astats` peak count and flat factor flag clipping and it reports DC offset; low RMS is an imperfect silence proxy and `silencedetect` is better; use `ebur128` for LUFS — [FFmpeg cookbook](https://ffmpeg-cookbook.pages.dev/en/articles/astats/)
- `ebur128` reports integrated loudness, loudness range and peaks — [FFmpeg filter docs](https://ayosec.github.io/ffmpeg-filters-docs/4.3/Filters/Multimedia/ebur128.html). A 2022 bug report describes trouble with true-peak mode on one build, so check your version — [FFmpeg trac #9723](https://ffmpeg.org/pipermail/ffmpeg-trac/2022-April/061663.html)
- pyloudnorm measures BS.1770-4 integrated loudness with a default 400 ms gating block, adjustable, so very short clips need care — [pyloudnorm GitHub](https://github.com/csteinmetz1/pyloudnorm)
- `sc_render` reports peak and RMS to flag silent or clipped renders — [sc_render](https://glama.ai/mcp/servers/pimvanoerle/sclang-mcp/tools/sc_render)
- The first ~20 ms decides whether an AI SFX sounds late, and high noise floors make tail trims audible — [Cinevva guide](https://app.cinevva.com/guides/ai-sound-effect-generators) (opinion)

### Inferences
Suggested automated check, each with my starting thresholds, none of them sourced standards:

| Check | How | Starting threshold |
|---|---|---|
| Format | File header | Expected rate, mono for positional |
| Duration | Sample count | Per-category limit |
| Clipping | Run of full-scale samples, `astats` | Zero runs ≥3 samples |
| Peak | True peak or oversampled | ≤ −1 dBTP |
| Loudness | Momentary or short-term peak, since integrated gates badly on sub-400 ms sounds | Within ±2 LU of category target |
| Lead silence | First sample above −50 dBFS | Under 5 ms for one-shots |
| Tail | Fades to below −60 dBFS with no cut | Last 5–10 ms fade present |
| Attack | Time from 10% to 90% of envelope peak | Bites under about 10–20 ms |
| DC offset | Mean | Under about 0.001 |
| Noise floor | RMS of quietest section | Below −60 dBFS |
| Spectral centroid | librosa or NumPy FFT | Whoosh or bubble in expected band; underwater version clearly below dry |
| Low/high balance | Energy above and below a band | Energy above 200 Hz for phone speakers |
| Loop seam | Sample and slope difference, end to start | No jump; no energy dip in the crossfade |
| Variation distinctness | Spectral or envelope distance between variants | Not near-duplicates |
| Mono compatibility | Correlation of L and R before summing | Not negative |
| Speech screen | A speech recogniser or voice detector (not researched here) | No words in AI output |

- A text-audio embedding model such as CLAP could rank candidates against a prompt, but I did not research it and it would not prove quality.
- A human must judge:
  - Whether a bite is believable and satisfying, and whether it holds up on the 100th repetition.
  - Whether layers read as one event.
  - Whether a sound is too gross or could be misheard. Chewing, gulping and creature sounds are the risky ones, given Roblox's review and this project's history. AGENTS.md's upload rule is written for images and meshes, and the same principle (look first, ask, no batches) should extend to audio.
  - Mix balance in play, and fatigue over long sessions.
  - How it sounds on a real phone speaker, in a noisy room.
- Workflow implication: agent generates and screens, then hands a small labelled set plus metrics to the developer for listening (for example an HTML page with players, or the Studio test place), and uploads only those approved, one at a time.

### Gaps
- I found no published validated thresholds for numeric SFX acceptance. Everything in the table is a starting point to calibrate against sounds the developer approves.
- librosa features were not verified from its docs, and I did not research how well automatic classifiers or CLAP-type scores predict perceived SFX quality.
- I did not find a source on how Roblox moderates audio (covered by another researcher).
