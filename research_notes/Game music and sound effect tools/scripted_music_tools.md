# Scripted music tools for an agent composer (checked 2026-11-06)

Provenance: repository versions, last-push dates, star counts and licence fields come from GitHub's public API, queried on 2026-11-06. Most page contents were read through a fetch tool that summarises pages, so wording here is paraphrase. Check any licence wording against the page itself before relying on it.

## Note writing: which libraries and formats suit an agent, and which are maintained on Windows in 2026?

### Takeaway
Python that emits MIDI (pretty_midi or mido for events and CC curves, music21 for theory and MusicXML) fits best, because every note and controller value is explicit and checkable. ABC is the format LLM research favours, but it is a score format. Live-coding systems (Strudel, Sonic Pi, TidalCycles) are the weakest fit for offline orchestral rendering.

### Cited Findings

| Tool | Latest release, activity (2026-11-06) | Licence | Relevant facts |
|---|---|---|---|
| [music21](https://github.com/cuthbertLab/music21) | v10.5.2, 2026-10-28; active | BSD-3 | Theory toolkit. A community skill warns its instrument classes don't set MIDI program numbers, so it inserts them with mido ([listing](https://skillstore.io/skills/cam10001110101-code-to-music); not tested) |
| [pretty_midi](https://github.com/craffel/pretty-midi) | 0.2.11, 2025-10-08; pushed 2026-11-04 | MIT | Maintained |
| [mido](https://github.com/mido/mido) | 1.3.3, 2024-10-25; pushed 2026-10-31 | MIT | Old release, repo still active |
| [LilyPond](https://lilypond.org/) | Stable 2.26.0, 2026-04-21; dev 2.27.4, 2026-10-20 | Not checked | Active. Named as one route in a [2026 FOSS orchestra talk](https://fosdem.org/2026/events/attachments/RPQVKY-foss-orchestra/slides/267608/fosdem202_01wjonr.pdf) (seen through a search excerpt) |
| [MuseScore](https://github.com/musescore/MuseScore) | v4.7.6, 2026-10-26; active | Repo field unclear | See rendering section |
| [Strudel](https://github.com/tidalcycles/strudel) | GitHub repo archived; development moved to [Codeberg](https://codeberg.org/uzu/strudel) | AGPL-3.0 | Web-based live coding; the GitHub page mentions no CLI or file render |
| [TidalCycles](https://github.com/tidalcycles/Tidal) | GitHub repo archived; v1.10.0, 2025-06-08 | GPL-3.0 | New home not confirmed |
| [SuperCollider](https://github.com/supercollider/supercollider) | 3.14.1, 2025-11-24; pushed 2026-11-06 | GPL-3.0 | Has a true offline mode, see rendering section |
| [Csound](https://github.com/csound/csound) | 7.0.0, 2026-10-21; active | LGPL-2.1 | Major release last month |
| [Sonic Pi](https://github.com/sonic-pi-net/sonic-pi) | v5.0.0, 2026-08-07; active | Repo field unclear | No official headless mode found. A [GitHub discussion](https://www.github.com/sonic-pi-net/sonic-pi/discussions/2818) points to sonic-pi-tool, compatible only up to v3.2.2; it predates v5 |

- ABC notation: a 2025 paper reports that ABC suits LLMs better than MIDI, and that listeners preferred its own model's ABC output over GPT-4's in 79% of cases. That is the authors' study of their own system ([MuPT](https://irep.mbzuai.ac.ae/items/d1c3391c-a91f-4236-8395-2da8cd7635ce)).
- A 2024 study tested GPT-4, Gemma, Llama 2 and Qwen on ABC. Only GPT-4 rendered valid audio in more than half its responses. Common failures were copying the prompt's motifs, repetition and off-key notes. These models are old, so read this as a floor ([arXiv 2407.21531](https://arxiv.org/html/2407.21531v1)).
- In a Strudel experiment, frontier models invented functions and sample libraries and piled on complexity until the app sometimes crashed. Hard limits and re-prompting after failed transpiler validation were used to contain this ([LessWrong, 2026-03-01](https://www.lesswrong.com/posts/DWtMPR8797aEDYXei/the-goldborg-variations-algorave-attractor-states-of-llms)).
- One builder had Claude write songs as JSON (key, BPM, patterns), converted by a Python sequencer into SuperCollider messages. One-bar patterns sounded robotic and 32 to 64 steps sounded better. The sequencer also snapped stray notes to the scale ([write-up](https://hn.jakechampion.name/reader/https://beats.softwaresoftware.dev/)).

### Inferences
- Best fit: a small project-owned Python score format, validated before rendering, emitting Standard MIDI through pretty_midi or mido. That gives per-note velocity and timing plus CC1, CC11 and CC64 curves, which notation formats express poorly.
- ABC or LilyPond could be an intermediate sketch format, with expression added in the Python pass.
- SuperCollider or Csound suit the pad and synth side, which matters because the target style is largely electronic (see style section).
- pretty_midi, mido and music21 should run on Windows as Python packages, but I did not test them.

### Gaps
- I did not verify current Windows installers for SuperCollider, Csound or Sonic Pi, or abcMIDI's maintenance status, through sources today.
- I could not extract the FOSDEM slides directly; the PDF would not parse.

## Rendering headlessly: what works with no GUI, and what are the catches?

### Takeaway
FluidSynth, sfizz_render and SuperCollider NRT are the real no-GUI paths. Pedalboard and DawDreamer render VST3 from Python with no window at render time, but commercial plugins still need a human GUI install and sign-in first. MuseScore and REAPER both have command-line render flags, but each comes with a catch: MuseScore's Muse Sounds path has no first-hand confirmation here, and REAPER is a GUI application.

### Cited Findings

| Renderer | Status | No-GUI route | Catches |
|---|---|---|---|
| [FluidSynth](https://github.com/FluidSynth/fluidsynth) | v2.6.2, 2026-11-01; LGPL-2.1 | [Manual](https://www.fluidsynth.org/wiki/UserManual/): `-F` file render, `-T`/`-O` format, `-r` rate, `-g` gain (default 0.2), `-R`/`-C` reverb and chorus (default on), `-n -i` | SoundFonts only as far as this manual page shows. Reverb and chorus default on, so switch them off for a scripted mix. Latest release [fixes](https://github.com/FluidSynth/fluidsynth/releases/latest) loud distorted sound in some SF3 files, and a multi-threaded rendering race |
| [pyfluidsynth](https://github.com/amberwhitehead/pyfluidsynth) | v1.4.0, 2026-05-30 | Python binding | Repo moved owner |
| [sfizz_render](https://man.archlinux.org/man/sfizz_render.1.en) | Engine 1.2.3, 2024-01-14. [sfizz](https://github.com/sfztools/sfizz) archived 2026-06-21; [sfizz-ui](https://github.com/sfztools/sfizz-ui) also archived | `sfizz_render --sfz FILE --midi FILE --wav FILE`, plus `-q` quality, `-p` polyphony, `-s` rate, `--use-eot` | Frozen upstream, though Arch still [packaged it](https://archlinux.org/packages/extra/x86_64/sfizz-lib) in 2026. One SFZ per render, so one MIDI per instrument. No Windows sfizz_render binary confirmed |
| [sforzando](https://www.plogue.com/products/sforzando.html) | Current, free | No CLI or headless mode listed | Standalone, VST3, CLAP on Windows 10+; claims high SFZ 2.0 compliance. Only usable through a plugin host |
| [MuseScore CLI](https://handbook.musescore.org/appendix/command-line-usage) | v4.7.6 | `-o` converter mode avoids the GUI; `-j` batch job; wav, flac, ogg, mp3; `--sound-profile "Muse Sounds"` | Handbook page is copied from v3 and warns options may not work. It documents the flag with mp3 and `-j`. Muse Sounds install [through Muse Hub](https://bugs.mageia.org/show_bug.cgi?id=32650). Older reports: stuck notes at 48 kHz ([#17849](https://github.com/musescore/MuseScore/issues/17849)), crashes ([#15512](https://github.com/musescore/MuseScore/issues/15512)), empty files ([#17821](https://github.com/musescore/MuseScore/issues/17821)); added trailing silence ([forum](https://MuseScore.org/en/node/270923)) |
| [REAPER](https://github.com/ReaTeam/Doc/blob/master/REAPER-CLI.md) | Commercial; [$60 discounted, $225 commercial, 60-day full evaluation](https://www.reaper.fm/purchase.php) | `-renderproject file.rpp` renders and exits; `-peaktest` (7.62+) dry-run peak report; `-close:exit` (7.29+); `-nosplash`, `-noactivate`; `-batchconvert` | Not documented as headless. MCP bridges need REAPER running. Two MCP projects disagree on whether action 41824 opens a dialog ([one](https://glama.ai/mcp/servers/bonfire-systems/reaper-mcp/tools/render_project), [other](https://glama.ai/mcp/servers/@shiehn/total-reaper-mcp/blob/71b82bfc6e960d2433c536050de0291394415800/server/tools/rendering.py)) |
| [Pedalboard](https://github.com/spotify/pedalboard) | v0.9.26, 2026-10-07; GPL-3.0; Python 3.10 to 3.15 listed | VST3 on Windows; instruments rendered from MIDI messages plus `duration` and `sample_rate` | [Docs](https://spotify.github.io/pedalboard/reference/pedalboard.html): background-loading plugins may need a larger `initialization_timeout`; `show_editor()`, `raw_state`, `load_preset` (.vstpreset). [A plugin can crash Python uncatchably](https://spotify.github.io/pedalboard/compatibility.html) |
| [DawDreamer](https://github.com/DBraun/DawDreamer) | v0.9.0, 2026-08-12; GPL-3.0; Windows, Python 3.11 to 3.14 | VST instruments and effects, state load and save, MIDI playback, Faust | Community reports: first renders silent until the plugin finishes booting ([#195](https://www.github.com/DBraun/DawDreamer/discussions/195)); parameters not loading without a window ([#163](https://www.github.com/DBraun/DawDreamer/discussions/163)); [tracker](https://www.github.com/DBraun/DawDreamer/issues) has "Kontakt 7.6 not opening" (not opened; may be fixed) |
| [Carla](https://github.com/falkTX/Carla) | v2.5.10, 2025-07-31; pushed 2026-06-22; GPL-2+ | Hosts VST3, SF2/3, SFZ | README documents neither headless nor offline rendering |
| [SuperCollider NRT](https://docs.supercollider.online/Guides/Non-Realtime-Synthesis.html) | 3.14.1 | `scsynth -N` with a timed OSC score, or `Score.recordNRT`; renders as fast as the load allows | No feedback during a run; each run starts blank, so SynthDefs and buffers load at time 0 |

- Spitfire states that BBCSO Discover comes as AU, VST3 and AAX, with authorisation during download through its app ([FAQ](https://support.spitfireaudio.com/en/articles/11815834-bbc-symphony-orchestra-discover-faq)).

### Inferences
- Lowest-risk stack: Python to one MIDI per instrument, then sfizz_render per stem (VSCO 2 CE and similar), SuperCollider NRT or Csound for pads, then a scripted mix. Stems are the unit of work, which also suits adaptive layers.
- Check first: is a working `sfizz_render.exe` obtainable on Windows? If not, the fallbacks are hosting the sfizz or sforzando VST3 in Pedalboard, building from the archived source, or converting to SoundFont for FluidSynth.
- BBCSO Discover route: the developer installs it once by GUI and saves a `.vstpreset` per instrument; Pedalboard then loads presets with a long `initialization_timeout` and a pre-roll of silence. Plausible, unproven.
- The RTX 3070 gives no benefit, since none of these renderers is described as using a GPU.
- The GPL on Pedalboard and DawDreamer covers those tools, which never ship in the game. Rendered audio shouldn't inherit it, but this isn't legal advice.

### Gaps
- No first-hand report found of `--sound-profile "Muse Sounds"` working from the CLI on v4.7, or of what happens when Muse Hub is signed out. `-o file.wav` honouring the flag is undocumented.
- No report found of BBCSO Discover or LABS rendering offline in Pedalboard or DawDreamer. A search excerpt mentioned a review saying Discover needs real-time export, but I couldn't find it on the [Trustpilot page](https://uk.trustpilot.com/review/spitfireaudio.com/product/bbc-symphony-orchestra-discover-69e0e6c82a496938fca1ec8b)'s first page. Test this first.
- Whether the sfizz VST3 can load an SFZ through state or parameters alone is unverified. Plogue's page says nothing on it for sforzando either.
- I believe REAPER's RPP project files are plain text an agent could write, but didn't confirm that from a primary source.
- Csound's command-line rendering wasn't re-checked today.

## Free orchestral libraries and SoundFonts: size, quality, licence, GUI or sign-in

### Takeaway
VSCO 2 CE plus VCSL is the only CC0 orchestral base with no sign-in, and the safest choice legally. Virtual Playing Orchestra is the fullest free scriptable SFZ orchestra, with broad terms from its author but mixed upstream licences. BBCSO Discover probably sounds best per reviewers, but it needs a GUI install and has terms I couldn't fully read. None of the terms I could read mentions automated rendering.

### Cited Findings

| Library | Size and content | Quality as described | Licence and rendered audio in a commercial game | GUI or sign-in |
|---|---|---|---|---|
| [VSCO 2 CE](https://versilian-studios.com/vsco-community/) | About 3 GB, about 3,000 samples, 44.1 kHz WAV plus SFZ; [17 instruments vs 35 Standard, 92 Pro](https://kvraudio.com/product/chamber-orchestra-2-by-versilian-studios) | Vendor warns the SFZ may feel loose to people used to GM. KVR listing: essentials only, zero user reviews. One [Pianobook user](https://pianobook.co.uk/?p=18155) was pleasantly surprised. No proper independent review found | CC0, also the [repo licence](https://github.com/sgossner/VSCO-2-CE): allowed, no attribution | None. GitHub download with no email signup. Repo last pushed 2021; samples are static, so that matters little |
| [VCSL](https://github.com/sgossner/VCSL) | Broader CC0 expansion; size not checked | No review found | CC0-1.0: allowed | None |
| [Sonatina](https://github.com/peastman/sso) (Eastman's continuation, v4.0, 2024-12-24, pushed 2026-08-22) | [1.39 GB SFZ](https://sfzinstruments.github.io/orchestra/sso); 16-bit 44.1 kHz stereo, mostly sampled in minor thirds; tested on sforzando and sfizz | [Synthtopia](https://www.synthtopia.com/content/2011/01/31/free-creative-commons-orchestral-sample-library-sonatina-symphonic-orchestra/): less advanced than commercial libraries but has the building blocks. [BPB](https://bedroomproducersblog.com/2011/01/28/440mb-of-free-orchestral-samples-in-sonatina-symphonic-orchestra/): lightly sampled, some sounds rival commercial ones. Both from 2011 | [CC Sampling Plus 1.0](https://creativecommons.org/licenses/sampling+/1.0/legalcode), retired 2011: credit required, use must be partial and highly transformative, advertising excluded except promoting your own derivative | None |
| [Virtual Playing Orchestra](https://virtualplaying.com/virtual-playing-orchestra/) | 603 MB waves plus scripts (v3.3); Standard and Performance sets; keyswitches; sforzando, sfizz and MuseScore named as players | Author says added reverb is essential. Listed in the [FOSDEM 2026 talk's slides](https://fosdem.org/2026/events/attachments/RPQVKY-foss-orchestra/slides/267608/fosdem202_01wjonr.pdf) (seen through a search excerpt). No independent review found | Author: "I enforce no restrictions on using this library to make music, even for commercial purposes." No credit needed for music. Don't repackage for profit. Sources include Sampling Plus, CC BY-SA 3.0 and 4.0, CC0, Iowa | None |
| [Salamander Grand](https://sfzinstruments.github.io/pianos/salamander) | Yamaha C5, 16 velocity layers; 394+ MB, or 1.18 GB at 24-bit 48 kHz | Not assessed | CC-BY-3.0: allowed, credit Alexander Holm | None |
| [GeneralUser GS](https://github.com/mrbumpy409/GeneralUser-GS) | 30.7 MB RAM | Author claims it matches fonts 2 to 3 times its size; needs a standards-compliant synth | [Licence text](https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/documentation/LICENSE.txt): commercial music allowed, but the author can't be fully sure of every sample's origin. MuseScore's handbooks [conflict](https://musescore.org/pl/handbook/2/soundfonty-i-pliki-sfz) on its licence (GPL vs MIT); I treat the licence file in its own repo as the authority | None |
| [MuseScore General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) | 206 MB SF2, 38 MB SF3; files dated 2020 | No independent review found | [MIT](https://src.opensuse.org/rpm/musescore/src/branch/factory/MuseScore_General_License.md); samples from FluidR3 and FluidR3Mono | None |
| FluidR3 | Not checked | Not assessed | MIT per the [same file](https://src.opensuse.org/rpm/musescore/src/branch/factory/MuseScore_General_License.md) | None |
| [BBCSO Discover](https://www.spitfireaudio.com/pages/product-comparison) | About 200 MB; [33 instruments, 47 techniques](https://soundgirls.org/?p=40456) (another excerpt says 35). £49/$49/€49, or free after a questionnaire and 14-day wait; [8 GB RAM minimum, 16 recommended](https://support.spitfireaudio.com/en/articles/11815834-bbc-symphony-orchestra-discover-faq) | SoundGirls (about 2020): very positive on realism. A 2026 [Muse Hub roundup](https://www-cf.musehub.com/learn/best-orchestral-vst) (vendor; excerpt only) rates it top for beginners. A [Trustpilot user](https://uk.trustpilot.com/review/spitfireaudio.com/product/bbc-symphony-orchestra-discover-69e0e6c82a496938fca1ec8b) dislikes its velocity handling | [Royalty-free; game music named as an example; loops allowed if original; never to build a sample library](https://support.spitfireaudio.com/en/articles/11815239-are-spitfire-audio-sample-libraries-royalty-free-and-can-i-use-them-on-commercial-recordings). Single user, two computers | Plugin only, downloaded through the Spitfire app. The FAQ doesn't say outright whether an account is needed |
| [Spitfire LABS](https://support.spitfireaudio.com/en/articles/11816196-splice-x-spitfire-audio) | Per-instrument | Not assessed | Same support article covers LABS | Since Splice's purchase, LABS sits in Splice INSTRUMENT; old plugin keeps working for existing users, new content only in INSTRUMENT; logins separate (2026-07-16) |
| [Muse Sounds](https://musescore.org/en/node/344132) | Not checked | No real review found | Only second-hand forum quotes: licensed for musical performance; standalone use barred unless combined into compositions. Search summaries differ on the wording. Muse Hub docs call it [royalty free](https://developer.musehub.com/muse-partners-help/adding-products/product-types/elements) | Muse Hub app |

- University of Iowa samples: VPO's page says they're usable without restrictions; I didn't read Iowa's own page.
- Spitfire's support article suggests you are likely within the EULA if you compose music and don't present the sounds in a way others can play, record and export, and says to contact them when unsure ([article](https://support.spitfireaudio.com/en/articles/11815239-are-spitfire-audio-sample-libraries-royalty-free-and-can-i-use-them-on-commercial-recordings)).
- A Freesound thread quotes Spitfire's EULA as limiting sound files to your own new recordings or performances; it's second-hand and undated ([thread](https://freesound.org/forum/legal-help-and-attribution-questions/43195/97780)).

### Inferences
- Default: CC0 only (VSCO 2 CE, VCSL) plus Salamander with a credit line. Nothing to track but one attribution.
- VPO's author can't waive upstream terms. Rendered music is likely fine, but a credits line naming its sources costs nothing and reduces the question.
- Sonatina's advertising exclusion is a live question for a game trailer: the exception covers promoting your own derivative, and whether a trailer for the game counts isn't clear. Avoid it for anything that may appear in promotion, or ask a lawyer.
- Spitfire terms would be a problem if the game let players trigger isolated notes from a library, such as an in-game instrument. Composed stems look fine. Single-note drone stems sit closer to the line.

### Gaps
- **Spitfire EULA unread.** `spitfireaudio.com/eula` returned 404, and `/info/eula` and `/pages/eula` returned Splice's privacy policy. Whether it bars automated use or AI use is unknown. Read it, or ask Spitfire, before using LABS or Discover.
- **Muse Hub EULA unread** (403 to my tool). Whether the musehub.com terms treat game music differently is unknown.
- VI-Control's [free library guide](https://vi-control.net/community/threads/my-ultimate-guide-on-free-orchestral-sample-libraries.151936/) returned 403, so forum comparisons are thinner than requested. No side-by-side listening test of these libraries was found.
- Sizes for FluidR3, VCSL and Muse Sounds weren't confirmed. Dynamic-layer counts for VSCO 2 CE weren't found, and whether CE has legato patches is unconfirmed; the Standard edition [has no faux legato](https://versilian-studios.com/vsco2_std_manual).
- A roundup excerpt said BBCSO Discover runs on Orchestral Tools' SINE player. Spitfire's own pages describe its own plugin, so treat that as probably wrong.

## Quality gap: how far does good MIDI programming get, and what makes orchestras sound fake?

### Takeaway
The usual tell is a sustained line sitting at one static dynamic, so CC curves matter most, and those are exactly what a script writes well. What a script can't do is judge the result by ear. Sparse, slow, reverberant ambient writing also hides what free libraries lack, mainly legato and fast articulation detail.

### Cited Findings
- Lines left at one dynamic sound mechanical, and CC1 and CC11 automation is the basis of realism. Velocity alone misses timbre change across dynamics ([course notes](https://www.waerfa.com/orchestration-301-the-midi-orchestra-enhancing-realism), [Pro Tools Expert](https://www.pro-tools-expert.com/production-expert-1/how-to-improve-realism-in-orchestral-mock-ups)).
- CC1 usually crossfades dynamic layers and CC11 acts as a fader. Using CC11 alone can leave a soft timbre playing loud ([Pro Tools Expert](https://www.pro-tools-expert.com/production-expert-1/how-to-improve-realism-in-orchestral-mock-ups)). Practitioners split on the division of labour ([VI-Control](https://vi-control.net/community/threads/what-are-you-doing-with-your-cc11-modulation-lets-hear-your-different-approaches.138488/page-4)), and more layers means more crossfades over CC1's 128 steps ([VI-Control](https://vi-control.net/community/threads/continous-controller-and-velocity-how-to-use-most-effectively-whilst-increasing-dynamic-range.103627/)).
- VSL's recipes use timing humanisation and legato blur as named controls ([VSL](https://vsl.co.at/tutorials/guides/orchestration-recipes/recipe27)). A steep CC1 peak can fake a bow change on sustains ([VI-Control](https://vi-control.net/community/threads/how-do-you-make-vsts-more-expressive-and-realistic.113056/)).
- VPO shows the control differs per library: in Standard, velocity sets volume with keyswitched articulations; in Performance, the mod wheel sets volume and key velocity picks the articulation. Its author calls added reverb essential ([VPO](https://virtualplaying.com/virtual-playing-orchestra/)).
- A hobbyist composer told FOSDEM 2026 that free software can run a symphonic orchestra on a laptop, realistically enough for finished pieces ([talk](https://archive.fosdem.org/2026/schedule/event/RPQVKY-foss-orchestra/)). This is a claim from the abstract, with no measure attached.
- BBCSO Discover exposes only expression, dynamics and reverb sliders per instrument ([SoundGirls](https://soundgirls.org/?p=40456)).
- Long releases stacked into droning walls of sound in one Claude music project, fixed with shorter envelopes ([write-up](https://hn.jakechampion.name/reader/https://beats.softwaresoftware.dev/)). The same risk applies to long ambient tails.

These sources are forum threads, tutorials and course pages, so settings are starting points.

### Inferences
Script handles well (deterministic, testable):
- CC1 phrase arcs with slow random drift, per instrument and per voice, and CC11 tail fades.
- Timing offsets of a few to tens of milliseconds, with strings and pads placed earlier so attacks land on the beat. Values need tuning per library.
- Velocity patterns tied to metre and phrase, not uniform randomness.
- Writing inside each instrument's range, realistic section voicing, avoiding repeated-note machine-gunning, keyswitch placement.
- Shared reverb for depth, with room placement by distance: drier and brighter for near, wetter and duller for far.

Script handles poorly (needs a human ear):
- Choosing a phrase shape that feels musical, and judging whether a sample's attack sounds right at that tempo.
- Layer-crossfade artefacts specific to a library's samples.
- Exposed solo lines, the hardest case with light sampling. Favour sustained chords, doubled soft colours and short piano figures.

Realistic expectation: passable as background game score, not mistakable for a recorded orchestra. That's my judgement from the sources, not a measured result. A calm, slow score plays to these strengths; an action cue wouldn't.

### Gaps
- No controlled study found comparing human mock-ups on free versus paid libraries, or scripted versus hand-drawn expression.
- No published humanisation values validated for VSCO 2 CE or VPO.
- How VSCO 2 CE's SFZ files respond to CC1 and CC11 wasn't checked; read the files before writing curves.

## Mastering by script: ffmpeg, SoX, Pedalboard, convolution, loudness, seamless loops

### Takeaway
All of it scripts well. Render at or resample to 48 kHz, mix stems in Python, add convolution reverb in Pedalboard, master to a measured loudness target by two-pass linear gain, cut loops by script, and check the seam after Roblox's transcode.

### Cited Findings
- Pedalboard includes Convolution, Compressor, Limiter, Gain, Reverb, Delay and Chorus ([README](https://github.com/spotify/pedalboard)). Convolution takes an impulse response as a file or a 32-bit NumPy array ([docs](https://spotify.github.io/pedalboard/reference/pedalboard.html)).
- ffmpeg `loudnorm` two-pass: pass 1 prints measured values as JSON, and pass 2 feeds them back with `linear=true`. Skipping `linear=true` defeats the measuring ([guide](https://dev.to/masonwritescode/two-pass-loudness-normalization-with-ffmpeg-loudnorm-the-right-way-1nm3)). One author found it silently fell back to dynamic mode on all six speech takes, so check the output ([same search result set](https://dev.to/javidjamae/ffmpeg-loudnorm-filter-ebu-r128-loudness-normalization-guide-15d4); attribution among these guides uncertain). The `ffmpeg-normalize` wrapper automates the passes.
- SoX can trim added trailing silence, as suggested for MuseScore's exports ([forum](https://MuseScore.org/en/node/270923)).
- PyMusicLooper finds loop points and exports them in samples or as metadata tags, but its best pick may pop, and a brute-force mode is slower ([3.4.2](https://pypi.org/project/pymusiclooper/3.4.2), [2.5.3](https://pypi.org/project/pymusiclooper/2.5.3)). Its current release is 3.x at least; I didn't confirm its latest date.
- OpenAIR's licences vary per item, shown at the foot of each page, and some may reserve rights ([OpenAIR](https://www.openair.hosted.york.ac.uk/?page_id=2)). Its data has been used in Ableton Live, Reason and Studio One ([Internet Archaeology](https://intarch.ac.uk/journal/issue44/12/1-3.html)).
- Roblox limits: mp3, ogg, wav or flac; single track; under 20 MB; under 7 minutes; 48 kHz or lower; mono, stereo, 3.0 or 5.1. Studio transcodes on import. ID-verified accounts get 2,000 free imports per 30 days, others 100. Assets are moderated ([Roblox docs](https://create.roblox.com/docs/audio/assets)). The page gives no loudness or looping guidance.
- REAPER's `-peaktest` reports peak output without writing a render ([CLI notes](https://github.com/ReaTeam/Doc/blob/master/REAPER-CLI.md)).

### Inferences
- Pipeline: stems to WAV, resample VSCO's 44.1 kHz to 48 kHz, gain-stage in NumPy, convolve with one shared IR per depth bus, gentle limiter, two-pass `loudnorm` with `linear=true`, confirm with an independent meter, then export.
- A synthetic IR (exponentially decaying filtered noise) avoids licence questions entirely. It will sound less like a real hall, which may suit a watery, unreal space. Reverb could double as the underwater cue.
- Musical loops: render with the tail, then fold the tail past the loop point back onto the start, keeping sample-accurate length. Better than hunting for a crossfade point with PyMusicLooper, since the agent knows the bar grid. PyMusicLooper stays useful as a second check.
- Prefer OGG, FLAC or WAV over MP3 for loops. MP3 encoders are known to add padding, but I found no source today, and Roblox transcodes anyway, so test the seam on the imported asset.
- Long ambient tracks with the 7-minute cap and calm game use may fit better as several stems or sections, chosen and spaced by game code.
- This repo's upload rules in `AGENTS.md` are written for meshes and images, but they say everything uploaded goes under the developer's account. Treat music uploads the same way: ask first, no batches.

### Gaps
- No source found for a Roblox loudness target, or on whether Roblox's transcoded audio loops sample-accurately. Both need a test.
- Terms for EchoThief and Samplicity IR sets weren't read. No specific OpenAIR hall was checked.
- ffmpeg's `afir` filter and SoX commands weren't checked against primary docs today.
- The usual game loudness targets weren't sourced here, so pick one and measure it across all tracks.

## Checking without ears, and evidence of LLMs composing via MIDI, code and DAW MCPs

### Takeaway
Numeric checks catch technical faults reliably and can't say whether music is good. Published work shows valid structure and stylistic quality are separate things, and first-hand reports describe correct but uninspired results. No listening study of an agent composing orchestral game music through MIDI was found, so a human listening gate stays necessary.

### Cited Findings
Tools:
- [librosa](https://github.com/librosa/librosa) 1.0.0, 2026-08-11 (ISC). [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) v0.2.0, 2026-01-04 (MIT).
- [bonfire-systems/reaper-mcp](https://github.com/bonfire-systems/reaper-mcp) includes loudness, dynamics, spectrum, stereo, transient and clipping analysis.

Limits of metrics:
- A 2026 study of South Asian classical generation found Gemini 2.5 Pro at 95% genre accuracy but only 40% style accuracy. Of five automatic metrics only KL divergence correlated significantly with human style ratings (r = −0.73). Some models hit 99 to 100% scale adherence and 0% style. The authors treat structural validity and stylistic fidelity as different goals ([arXiv 2606.05522](https://arxiv.org/html/2606.05522v1)). Its top model scored about 91% on theory against GPT-4's 26 to 37% in the 2024 study, but the question sets differ, so this only suggests capability has moved.
- A June 2026 LilyPond benchmark reports systematic disagreement between descriptor and embedding metrics ([listing](https://sotaverified.org/papers/260608722); seen as a search excerpt, paper unopened).

First-hand experience (all single projects, no controlled listening):
- Claude 3.5 Sonnet composing in Ableton through a forked Ableton MCP, with Gemini analysing rendered stems as an outside ear. The author calls the result recognisably techno and theoretically correct, but missing rule-breaking and happy accidents ([Show HN](https://hn.jakechampion.name/item/46809491)). No commenters.
- Coralline connects Claude to SuperCollider over OSC. Its builder stresses that Claude can't hear and only receives analysis features ([Coralline](https://olivelogs.github.io/treehouse/coralline.html)).
- Blind tests: one author told Opus 4.5 from 4.6 in 13 of 14 trials, describing 4.5 as slow, ambient and gentle in counterpoint. Small samples, subjective, and Strudel's genre shapes the output ([LessWrong](https://www.lesswrong.com/posts/DWtMPR8797aEDYXei/the-goldborg-variations-algorave-attractor-states-of-llms)).
- One blog author reports musical coherence from Claude in Strudel, with no evaluation ([blog](https://blog-5e2.pages.dev/ll-ms-as-music-synthesizers-can-claude-compose)).
- ComposerX (2024) used AB listening tests on multi-agent GPT composition in ABC ([paper](https://arxiv.org/pdf/2404.18081)).

MCP and agent tools (2026-11-06):

| Tool | Stars, activity | Notes |
|---|---|---|
| [ahujasid/ableton-mcp](https://github.com/ahujasid/ableton-mcp) | 3,312; pushed 2026-09-22; MIT | MIDI remote script; needs Ableton Live running |
| [bonfire-systems/reaper-mcp](https://github.com/bonfire-systems/reaper-mcp) | 179; v0.4.0, 2026-10-25; MIT | 60-odd tools through python-reapy; REAPER 7+ must be running; no composition results shown |
| [dschuler36/reaper-mcp-server](https://github.com/dschuler36/reaper-mcp-server) | 135; pushed 2026-10-31; MIT | Not examined |
| [shiehn/total-reaper-mcp](https://github.com/shiehn/total-reaper-mcp) | 88; pushed 2026-08-03; MIT | Not examined beyond render code |
| [live-coding-music-mcp](https://github.com/williamzujkowski/live-coding-music-mcp) (Strudel) | 248; v4.1.1, 2026-11-03; AGPL-3.0 | Active |
| [midi-mcp-server](https://github.com/tubone24/midi-mcp-server) | 58; pushed 2026-04-12; MIT | Not examined |
| [SuperColliderMCP](https://github.com/Tok/SuperColliderMCP) | 26; pushed 2025-05-14; MIT | Looks stale |
| [FluidSynth MCP](https://glama.ai/mcp/servers/v5oyeu0xys), [synth-mcp](https://metorial.com/marketplace/s/kimjune01/synth-mcp) | Directory listings | Not examined |
| [PyTheory plugin](https://git.kennethreitz.org/kennethreitz/pytheory/src/tag/v0.52.0/plugin/README.md), [code-to-music skill](https://skillstore.io/skills/cam10001110101-code-to-music) | Listings | Claude Code tools for composing from a conversation |

### Inferences
Checks worth automating, on the MIDI before render:
- Range per instrument, key and scale fit, voice crossing and spacing, density over time, note repetition, register balance, CC curves present and non-flat, and every note inside the sample map.

Checks worth automating, on the audio after render:
- File length and sample rate. Silent stems: the known Pedalboard and DawDreamer failure, so compare RMS against what the MIDI predicts.
- Clipping count, true peak, integrated LUFS and loudness range. Stuck notes: energy after the last note-off.
- Spectrogram image inspected by the agent for holes or mud (an agent can read a PNG). Stereo correlation, DC offset.
- Loop seam: sample jump, RMS and spectral flux across the seam against neighbouring frames, and a spectrogram of the seam region.
- Regression: compare new renders to a developer-approved reference by LUFS, spectral centroid and density. This measures similarity to a track a person liked, which isn't quality, yet is the best proxy available.

What these can't tell you: whether a melody is memorable, whether tension resolves, whether samples sound convincing, whether the mood suits a shark game, or whether a track grows tiresome on repeat.

Workflow implication: treat the developer as the ears, with short renders, a small number of variants and specific questions. An LLM that accepts audio could be a screening step as in the Show HN project, but its reliability here is unmeasured.

MCP servers add little for this job. Ableton and REAPER MCPs need a running GUI and are built for interactive sessions, while direct Python and command-line rendering is simpler, cheaper and easy to re-run. REAPER becomes attractive only if the project needs plugin hosting that Pedalboard can't do.

### Gaps
- No Claude-specific paper with a listening study was found. No published account of an agent making orchestral game music through FluidSynth or SFZ. Listings for agent tools are how-tos, not results.
- No evaluation found of LLM audio-listening models as a judge of music quality.
- I did not check MusPy or similar symbolic-metric packages today.

## Style: what is Minecraft's music, and what would fit a calm ocean game?

### Takeaway
"Orchestral like Minecraft" isn't accurate. Minecraft's music is ambient and electronic, built on sparse processed piano and synths, by C418's own estimate about 80% electronic. Real strings and woodwinds appear only in places in later pieces. The right target for the developer to confirm is probably "soft, sparse ambient piano and synth with occasional small-ensemble colour", which is also much easier to render convincingly.

### Cited Findings
- Wikipedia's article lists the core sound as ambient and electronic and labels no release orchestral. C418 aimed for something organic and partly electronic, partly acoustic, influenced by Eno and Vangelis. Critics describe it as minimalist, slow and melancholy ([Wikipedia](https://en.wikipedia.org/wiki/Music_of_Minecraft)).
- C418 estimated about 80% electronic and 20% acoustic. He works in Ableton Live with third-party plugins (Native Instruments, FabFilter) and hardware synths (Moog Voyager, Prophet-8, Virus TI). His piano came from deliberately recording poorly with a bad microphone, after hearing that sound in another game, then mangling it ([Vice](https://www.vice.com/en/article/minecrafts-composer-explains-why-the-music-is-so-weird)).
- Track credits list piano, synths and glockenspiel, with a Minimoog Voyager on some and mbira on one ([credits](https://brainz.musichoarders.xyz/track/d0bcfedf-0ca3-4e33-bdd3-5d3775a832e9)). A sample vendor says its Array Mbira is prominent in his work ([Soniccouture](https://soniccouture.com/blog/?p=403)). A fan wiki notes layered synth chords, synth bass, celesta, piano and strings on some tracks ([Fandom](https://minecraft.fandom.com/wiki/Clark)); weak source.
- Volume Beta (2013): darker, and by his account far more percussive, melodic and progressive than Alpha ([Wikipedia](https://en.wikipedia.org/wiki/Music_of_Minecraft)).
- Later composers: Lena Raine (2020 onward), Kumi Tanioka, Samuel Åberg, Aaron Cherof, Amos Roddy (2025), fingerspit (2026). Raine said her 2022 work blended synths with live strings, piano and woodwinds in places ([Wikipedia](https://en.wikipedia.org/wiki/Music_of_Minecraft)). This is the nearest thing to the "orchestral" impression.
- Raine's Nether approach pushed the piano until it resembled other things, used one base sound with layered synths, and moved one piece from a cramped solo to a vast distant space ([Minecraft.net](https://www.minecraft.net/fr-ca/article/the-sound-scary)).
- Scheduling: gameplay music plays randomly 10 to 20 minutes after the previous track ends, a figure the wiki marks for verification. Three underwater tracks by C418 exist for ocean and river biomes ([Minecraft Wiki](https://minecraft.wiki/w/Music)). They have higher odds in those biomes ([Modrinth listing](https://modrinth.com/project/c52q56mV)), and some fans felt they differed in style from earlier music ([forum](https://forum.betterthanadventure.net/viewtopic.php?p=210)); both weak sources.
- Comparisons to Eno and Satie, modal harmony and respect for silence appear in blog commentary, not analysis ([craftdex](https://craftdex.net/articles/the-c418-and-minecraft-music), [guide](https://minecraft.how/blog/post/minecraft-soundtrack-music-guide)). Treat as impressions.

### Inferences
Techniques that define the sound, usable without copying any melody:
- Very slow or barely felt pulse, few notes, long rests, phrases that don't develop much and don't demand attention.
- Simple diatonic or modal harmony, often with suspended or open voicings, and slow chord change.
- Close-miked soft piano, then damaged on purpose: low-pass, light saturation, slight pitch wow, noise floor. All scriptable in NumPy or Pedalboard.
- Warm analogue-style pads under the piano, written in SuperCollider or Csound.
- Occasional sparkle (celesta, glockenspiel, mbira-like plucks) as sparse punctuation.
- Silence as part of the design: long gaps between tracks, handled by game code instead of in the audio, which also saves memory and upload size.

Instruments for a calm ocean game:
- Foundation: soft piano, low warm pads, slowly filtered swells.
- Colour: muted low strings, solo cello or viola held long, harp, alto flute or clarinet in a low register, distant horn, wordless choir pad.
- Underwater feel: low-pass filtering, long dark reverb, slow pitch drift, and mallet or glass tones with long decays.
- Depth could map to arrangement: brighter near the surface, darker with fewer high partials in deep water, using stems the game fades between.

Avoid fast string runs, exposed brass melody and big percussion, which show up free libraries most.

Why this helps: slow sustained material, heavy reverb and deliberately processed sound lower the demand for realism, so a scripted pipeline with CC0 samples and synthesis has a realistic path. A full symphonic style is the harder request, and it's not what Minecraft does. Ask the developer which they mean, with short examples of each.

### Gaps
- No musicological analysis of C418's or Raine's harmony or form was found, so the technique list is my synthesis from interviews, credits and commentary. It needs checking by a human ear.
- No written description of the three underwater tracks' sound was found.
- PC Gamer's [Raine interview](https://www.pcgamer.com/games/composer-and-designer-lena-raine-explains-how-pigstep-altered-minecrafts-approach-to-music-the-prompt-i-keep-hearing-is-oh-pigstep-was-such-a-banger-that-they-want-more-bangers/) came back truncated, and Minecraft.net's English page timed out, so I relied on a search excerpt of a localised URL.
- The developer's "orchestral" impression could come from the legacy console music by Gareth Coker, spin-offs or orchestral fan covers. That's speculation; I didn't look into those scores.
