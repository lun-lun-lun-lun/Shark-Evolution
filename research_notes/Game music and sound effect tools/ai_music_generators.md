# AI music generators for a commercial Roblox game: hosted, local, covers, terms

Checked on 2026-11-06. Terms are paraphrased with clause numbers so a reader can check them, and I read them through a fetch tool that returned extracts, so re-read the live text before paying. None of this is legal advice.

## Hosted services: API, price, length, instrumental and loop support

### Takeaway
Only three services could be confirmed as offering a self-serve official API an agent can call while also letting the file leave the service: ElevenLabs Music, Stable Audio 3.0 and Google Lyria. Suno has no public API, Udio has no downloads at all, and MiniMax closed its paid music API to new users on 2026-08-20.

### Cited Findings

| Service | Official API an agent can call | Price (as found, 2026) | Length | Instrumental and loops |
|---|---|---|---|---|
| **Suno** (v6 family since 2026-09-09, older models retired that day: [Wikipedia](https://en.wikipedia.org/wiki/Suno_(platform))) | No self-serve API. The CPO said on 2026-07-01 that Suno is exploring one with a curated partner group; no docs, price or date ([MBW](https://musicbusinessworldwide.com/suno-explores-developer-api-seeking-apps-that-unlock-experiences-generative-music-makes-possible-for-the-first-time), [DMN](https://www.digitalmusicnews.com/2026/07/03/suno-is-opening-an-api-partner-program/)). Third-party wrappers are unofficial ([GPTProto](https://gptproto.com/blog/suno-api)) | Free: 50 credits a day, 7 lifetime downloads. Pro $8-10/mo: 2,500 credits, 20 downloads/mo. Premier $24-30/mo: 10,000 credits, 60 downloads/mo plus unlimited Suno Studio exports. Extra downloads can be bought ([MBW](https://www.musicbusinessworldwide.com/suno-limits-subscribers-downloads-per-month/)) | Not verified for v6 | Song-shaped output, no native loops ([Hook Genius](https://hookgenius.app/learn/suno-for-game-developers/)) |
| **Udio** | None found, and downloads of audio, video and stems are disabled on every plan ([Udio help](https://help.udio.com/en/articles/12683565-changes-associated-with-the-universal-music-group-umg-partnership), [Undetectr, 2026-09-25](https://undetectr.com/blog/udio-review-2026)) | Free 10 credits/day; Standard $10/mo; Pro $30/mo ([Undetectr](https://undetectr.com/blog/udio-review-2026)) | 32 s or 130 s per generation (same source) | Moot: nothing can be exported |
| **ElevenLabs Music** (`music_v2_5`; v1 removed 2027-01-31: [docs](https://elevenlabs.io/docs/overview/capabilities/music)) | Yes, POST `/v1/music`, for paid plans. `force_instrumental`, `music_length_ms`, `composition_plan` (chunks of 3-120 s), PCM, MP3 or Opus output ([API reference](https://elevenlabs.io/docs/api-reference/music/compose)) | $6, $22, $99, $299, $990/mo; shared credits, listed at 900 credits a minute ([pricing](https://elevenlabs.io/pricing)). Exhibit A lists far fewer generation minutes: Starter 17, Creator 62, Pro 304 ([Music Terms](https://elevenlabs.io/music-terms)) | API: 3 s to 10 min ([API reference](https://elevenlabs.io/docs/api-reference/music/compose)). Conflict: docs page says 3 s to 5 min ([docs](https://elevenlabs.io/docs/overview/capabilities/music)) | Instrumental guaranteed by flag. No loop feature documented. Inpainting exists (`source_from`, `store_for_inpainting`) |
| **Stable Audio 3.0** | Yes, Stability API, text or audio samples as input ([pricing](https://docs.stability.ai/pricing)) | Conflict: 8 credits, so $0.08 a generation ([Stability pricing page](https://docs.stability.ai/pricing)); 26 credits, so $0.26, for Large ([The Rundown, 2026-08-31](https://www.therundown.ai/tools/stable-audio-3-0)) | Up to 6 min ([pricing](https://docs.stability.ai/pricing)) | Inpainting and continuation ([model card](https://huggingface.co/stabilityai/stable-audio-3-medium)). Small-Music is pitched at short pieces and loops ([ComfyUI docs](https://docs.comfy.org/tutorials/audio/stable-audio/stable-audio-3.md)). No seamless-loop option found |
| **Google Lyria** | Yes, Gemini API: `lyria-3-clip-preview`, `lyria-3.5` ([docs](https://aistudio.google.com/docs/music-generation)). Vertex has `lyria-002`, 30 s, instrumental-focused, price unverified ([InVideo, 2026-08](https://invideo.io/blog/lyria-ai-music-generator/)) | Clip $0.04, Lyria 3.5 $0.08 per song, no API free tier for 3.5 ([Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)) | Clip 30 s. 3.5 about a couple of minutes ([docs](https://aistudio.google.com/docs/music-generation)), up to 3 min ([InVideo](https://invideo.io/blog/lyria-ai-music-generator/)) | Instrumental by prompt. Loops named as a Clip use, with no seamless option. MP3 by default, WAV on 3.5. Single-turn, no iterative edits ([docs](https://aistudio.google.com/docs/music-generation)) |
| **AIVA** | None shown on its [pricing page](https://www.aiva.ai/pricing) or [EULA](https://www.aiva.ai/legal/1) | Free; Standard EUR 11/mo; Pro EUR 33/mo, billed annually ([pricing](https://www.aiva.ai/pricing)) | 3 min, 5 min, 5:30 | MP3 and MIDI on all plans, WAV on Pro. No loop feature listed |
| **Soundraw** | Enterprise only, contact sales ([pricing](https://soundraw.io/pricing)). An aggregator lists an API plan at $500/mo ([Costbench](https://costbench.com/software/ai-music-generators/soundraw/), unconfirmed) | CA$8.33 to 24.92/mo ([pricing](https://soundraw.io/pricing)) | Not checked | Instrumental background music. Stems from Artist Pro up |
| **Mubert** | An API exists. Prices conflict: $11.69-149.29/mo ([Costbench](https://costbench.com/software/ai-music-generators/mubert/)) against custom quotes (other aggregators); no official terms found | Same | Not checked | Not checked |
| **Beatoven** | Conflict: no public API, verified 2026-03 ([Costbench](https://costbench.com/software/ai-music-apis/beatoven-ai/)); a REST API listed at public-api.beatoven.ai ([APIs.io](https://apis.io/providers/beatoven/)) | Conflicting, about $8-20/mo (same aggregators) | Not checked | Background music focus. No stems reported ([We Rave You](https://weraveyou.com/2026/05/ai-music-generators-2026-what-they-can-cannot-do/)) |
| **MiniMax** | Paid music APIs closed to new users from 2026-08-20; existing payers continue; it points people to the open weights ([MiniMax pricing](https://platform.minimax.io/docs/pricing/overview)) | Music-2.6 listed as discontinued at $0.15 per track of up to 5 min (same) | Up to 5 min | See local section |
| **Mureka** (newcomer) | Available through resellers, $0.045 per v8 song ([WaveSpeed](https://tropical.wavespeed.ai/models/mureka-ai/mureka-v8/generate-song)). Official API docs not read | $8 and $24/mo on annual billing, per one comparison page ([PriceMyAI](https://pricemyai.pages.dev/compare/mubert-vs-mureka/)) | Not checked | A BGM endpoint is listed by the reseller |

- Roblox's side of the pipeline: mp3, ogg, wav or flac; 20 MB and 7 minutes at most; 48 kHz or lower; 2,000 free imports per 30 days for ID-verified accounts, 100 otherwise ([Roblox docs](https://create.roblox.com/docs/audio/assets)).

### Inferences
- For an agent, ElevenLabs is the best fit: self-serve, a real instrumental flag, a length parameter, and an explicit games clause (next section). Set `model_id` explicitly, because the API still defaults to v1.
- ElevenLabs cost per minute is unclear. Credits at 900 a minute give about $0.15-0.18 a minute; Exhibit A's minutes give about $0.27-0.35. Exhibit A is contractual, so budget from the higher figure until tested.
- Suno's terms ban getting Output except through its own download channels ([Terms](https://suno.com/terms-of-service)), so an unofficial API wrapper likely breaches them and may not earn the commercial right, which depends on a permitted download. An agent should not drive Suno that way or by scripting its web UI.
- A human would have to do Suno by hand. 20 downloads a month is enough for a game soundtrack but leaves little for comparing takes as files, since only downloaded songs may be used commercially.

### Gaps
- Suno's v6 length limits and instrumental controls: no primary source read.
- Klay, Soundverse, Tunee, Producer.ai and other newcomers were not assessed.
- Mubert, Beatoven and Mureka API terms: only aggregators or marketing found, and they disagree. Get them from the vendor before relying on them.
- Whether Lyria falls under Google Cloud's generative-AI indemnity could not be verified ([InVideo](https://invideo.io/blog/lyria-ai-music-generator/)).

## Terms: commercial use in a game, ownership, lapses, and Roblox

### Takeaway
ElevenLabs has the clearest games clause, with revenue thresholds a small Roblox game fits. Beatoven also names games but keeps the copyright. Suno allows commercial use only through counted downloads and doesn't mention games. Free tiers don't work for a commercial game, Mubert's subscription licence bars software, and AIVA's Standard plan doesn't reach a game.

### Cited Findings

**Suno** (revised 2026-08-10, effective 2026-09-03: [Terms](https://suno.com/terms-of-service))
- Paid tiers: Suno assigns whatever it owns in Output, with no warranty that copyright exists ([Terms](https://suno.com/terms-of-service)). Free plan: Suno owns the songs, non-commercial use only ([Help](https://help.suno.com/en/articles/2746945)).
- Commercial use requires a permitted Download through an approved channel, counted against the tier's allotment. Stream ripping and recording are banned ([Terms](https://suno.com/terms-of-service)).
- Rights attached to a Download are stated to be perpetual and to survive using up the allotment, and expiry, cancellation, downgrade or suspension of the subscription ([Terms](https://suno.com/terms-of-service)).
- A song in a subscriber's library can't be released, sold or licensed until a download is spent on it. Free-tier downloads stay personal ([MBW](https://www.musicbusinessworldwide.com/suno-limits-subscribers-downloads-per-month/)). A shipped game pack had to regenerate its free-tier tracks after subscribing ([AI From Japan, 2026-07-29](https://aifromjapan.com/suno-ai-game-music-pack-how-i-made-it/)).
- Output may not be unique across users, and output made for others isn't yours. You may not remove or get round fingerprints, watermarks or metadata, or use Output to train other AI ([Terms](https://suno.com/terms-of-service)).
- The terms don't mention games or sync. They say a third-party platform's refusal of a use doesn't reduce what Suno granted ([Terms](https://suno.com/terms-of-service)).

**ElevenLabs** (updated 2026-10-09: [Music Terms](https://elevenlabs.io/music-terms))
- Indie Game (s. 4.8(c)): under $500,000 lifetime revenue for the game, from a developer under $1,000,000 in games revenue last financial year, net of platform fees, across all monetization.
- Studio Game (s. 4.8(j)) expressly includes monetized playable experiences inside a third-party platform. Exhibit A excludes Studio Games from Media Rights on every plan except Enterprise Music, which has custom pricing. Games that outgrow Indie status get 60 days to get a permitting plan or stop using the music; copies already distributed may stay (s. 4.7). Two of my three reads of this table agreed on that, while the other showed Business as unrestricted, so check the live Exhibit A before relying on it.
- Free: no downloads, no API, attribution required. Starter: API and 30 download minutes, but Music Streaming Distribution prohibited. Creator and up: streaming permitted. High-quality WAV from Pro. Free to Pro are for individual use only; Scale is for under 10 employees, Business under 50 (Exhibit A).
- You keep your rights in Input and Output as between you and ElevenLabs (s. 2.2). Prompts may not name real artists, songwriters, publishers, labels or identify particular songs (s. 2.1). Building a music library needs written permission (s. 4.2). Platform AI-disclosure rules are your job (s. 4.4).
- After a downgrade or termination, Output stays under the plan in effect when it was made (s. 1.5). The terms don't otherwise state that rights survive cancelling.

**Google Lyria** (terms effective 2026-03-23: [Gemini API terms](https://aistudio.google.com/docs/terms))
- Google won't claim ownership of generated content, may produce the same or similar for others, and makes you responsible for its use. Nothing is specific to music.
- You must be 18 or older, and may not offer an API client aimed at, or likely used by, under-18s. Free quota may be used to improve products; paid use isn't. EEA, Swiss and UK availability is paid only.
- Every output carries a SynthID watermark ([docs](https://aistudio.google.com/docs/music-generation)). Google doesn't market Lyria as trained on licensed catalogues ([InVideo](https://invideo.io/blog/lyria-ai-music-generator/)).

**Stable Audio**
- You own outputs as between you and Stability, subject to law and its Acceptable Use Policy. The Community tier is for under $1M annual revenue from any source; above that, Enterprise is needed ([Stability licence](https://stability.ai/license)). Registration and attribution apply, and the licence is revocable, per a review ([The Rundown](https://www.therundown.ai/tools/stable-audio-3-0)).
- Stability says the models are trained on licensed data (see local section).

**AIVA** ([pricing](https://www.aiva.ai/pricing), [EULA](https://www.aiva.ai/legal/1); undated)
- Free and Standard: AIVA keeps copyright. Standard may monetize only on YouTube, Twitch, TikTok and Instagram. Pro: copyright is assigned to you, full monetization, 300 downloads a month.
- Licences run worldwide in perpetuity. They end on breach, and then you must delete your copies. The EULA doesn't say what cancelling a subscription does.

**Soundraw** ([Terms, updated 2025-06-12](https://soundraw.io/terms))
- A plan-based licence, with Soundraw keeping IP and neighbouring rights in sound sources (Art. 9). Registering tracks in Content ID is banned (Art. 10.1). Selling, giving away or sublicensing needs consent, with a carve-out for videos and other deliverables made with the music (Art. 10.13).
- Games aren't mentioned in the terms or on the [pricing page](https://soundraw.io/pricing); the plan Schedule wasn't in the text I read. Aggregators say games are covered, unconfirmed.

**Mubert** ([subscription licence](https://mubert.com/render/docs/subscription-agreement); undated)
- Time-limited, non-exclusive licence. Remixes may not be used in apps or computer software (s. 1.2.9). No new derivatives after the term ends (s. 1.2.3). No registering or claiming ownership (s. 1.2.12).
- Conflict: an aggregator says the $199 Business plan covers in-game use ([Costbench](https://costbench.com/software/ai-music-generators/mubert/)). A separate [single-track licence](https://mubert.com/render/docs/single-track-agreement) is described as perpetual; I did not read whether it allows games.

**Beatoven** ([ToS, updated 2024-06-05](https://www.beatoven.ai/tos))
- A non-exclusive, perpetual, worldwide right to sync with your game (s. 6.1), but tied to the term of the agreement, and Beatoven owns the copyright. No distribution through streaming services (s. 6.3(c)). Its [game page](https://www.beatoven.ai/usecase/game-dev) says the licence is perpetual and covers monetizing a game. These two pull against each other after cancellation.

**Udio**
- The terms page returned no readable text. Its Warner post mentions a transition ToS from 12 November ([Udio](https://www.udio.com/blog/udio-warner)). As of mid-2026 a secondary source says outputs can't be exported, moved to a DAW or used in sync outside the platform ([Chartlex](https://www.chartlex.com/blog/business/udio-umg-walled-garden-explained-2026)).

**Roblox**
- You must hold the legal rights to uploaded audio, and songs must pass moderation and copyright checks to appear on game pages. Eligible songs appear on game pages by default, and this can be switched off. The docs say nothing about AI audio ([Roblox docs](https://create.roblox.com/docs/audio/assets)).
- Creators grant Roblox a worldwide, perpetual, irrevocable, sublicensable licence ([Terms of Use](https://en.help.roblox.com/hc/en-us/articles/115004647846-Roblox-Terms-of-Use)). The audio agreement has creators warrant they hold all needed licences, including public performance, and indemnify Roblox, per a search extract; the page itself returned 403 ([Audio Upload License](https://en.help.roblox.com/hc/en-us/articles/23359485439124-Audio-Upload-License-Agreement)).
- Roblox has a licensed music catalogue as an alternative, up to 250 tracks per game, revocable at any time, per a search extract ([Using Licensed Music](https://en.help.roblox.com/hc/en-us/articles/360000927163-Using-Licensed-Music-on-Roblox)).
- Forum replies on AI music are opinion only ([DevForum](https://devforum.roblox.com/t/ai-generated-music-safe-to-use/3140052)). A developer reports automated moderation pulling a soundtrack ([DevForum](https://devforum.roblox.com/t/roblox-moderation-ai-taking-down-one-of-my-soundtracks/3874378)); one report, not a rate.

### Inferences
- A Roblox game is plainly a game under ElevenLabs' definitions. If it stays under the thresholds, plans from Starter up allow it for a solo developer. Past $500,000 net lifetime, it would need Enterprise Music at a negotiated price, or the music has to come out for anything not already distributed within 60 days. A successful game should plan for that.
- Roblox's required licence is broad. Services that give you a limited, non-sublicensable right (AIVA Standard, Beatoven, Soundraw, Mubert) sit awkwardly with it. Those that assign or leave rights with you (Suno paid, AIVA Pro, ElevenLabs, Google, Stability) fit better. This is my reading and the question hasn't been tested.
- Turn off the game-page song listing for AI tracks. On ElevenLabs Starter it might count as streaming distribution, and it also exposes tracks to extra copyright checks. Neither is settled.
- Lyria's under-18 clause doesn't appear to catch pre-rendered files in a game, but it rules out calling the API live from a game played by children, and it requires the developer account holder to be an adult.
- Suno's watermark clause may raise a question when Roblox transcodes a file. Ordinary format conversion by a platform doesn't look like deliberate removal, but no source addresses it.

### Gaps
- No service's terms mention Roblox by name. No official Roblox policy on AI music was found.
- Suno's indemnity and liability clauses weren't reviewed in detail.
- Soundraw's Schedule, Mubert's single-track and Business licences, and Stable Audio's API terms weren't read in full.

## Legal and market state: label lawsuits and settlements

### Takeaway
Warner has settled with both Suno and Udio, and UMG with Udio. UMG and Sony still sue Suno, and Sony still sues Udio. No US court has ruled on fair use for music training. The settlements directly caused Udio's export ban and Suno's download caps, and a German court ruled against Suno in July 2026, subject to appeal.

### Cited Findings
- Status per [AI Lawsuit Tracker, checked 2026-11-04](https://ailawsuittracker.com/cases/umg-v-suno/):

| Label | v. Suno (D. Mass.) | v. Udio (S.D.N.Y.) |
|---|---|---|
| UMG | Continuing | Settled 2025-10-29 |
| Sony | Continuing | Continuing |
| Warner | Settled 2025-11-25 | Settled 2025-11-19 |

- Suno case: on 2026-08-18 the court allowed a DMCA s. 1201(a) claim and refused to add 61,026 recordings. On 2026-09-18 UMG filed a second suit over about 60,202 recordings ([Tracker](https://ailawsuittracker.com/cases/umg-v-suno/)), which extends the claims to v6; Suno calls them flawed on the facts and the law ([Wikipedia](https://en.wikipedia.org/wiki/Suno_(platform))).
- Suno wants a timely fair-use ruling and cites Bartz v. Anthropic and Kadrey v. Meta. Its answer admitted training on tens of millions of recordings ([MBW, 2026-06-08](https://www.musicbusinessworldwide.com/suno-asks-court-to-block-umg-and-sony-from-expanding-copyright-lawsuit-to-over-61000-recordings/)). No trial date found.
- Udio case: on 2026-06-29 the judge refused to let Sony add about 30,000 recordings. Sony filed a separate suit on 2026-07-20, and Udio answered on 2026-08-27 ([Tracker](https://ailawsuittracker.com/cases/umg-v-suno/); [MBW](https://www.musicbusinessworldwide.com/sony-music-denied-bid-to-add-30k-recordings-to-its-udio-lawsuit/)).
- GEMA v. Suno: on 2026-07-31 the Munich Regional Court largely upheld claims for an injunction, information and damages, reportedly finding stream ripping from YouTube. It can be appealed ([GEMA](https://www.gema.de/en/w/suno-entscheidung-2026), [JUVE Patent](https://juve-patent.com/cases/munich-regional-court-stops-suno-using-gema-protected-music)).
- SOCAN v. Suno: filed in the Federal Court of Canada on 2026-09-02, citing 150 Suno tracks drawn from 137 songs. It targets outputs and their streaming in Canada rather than training. Unproven; Suno stays available in Canada ([MBW](https://www.musicbusinessworldwide.com/now-canada-socan-sues-suno-claiming-it-illegally-copied-hits-like-both-sides-now-and-sk8er-boi/), [CTV](https://www.ctvnews.ca/entertainment/article/socan-sues-suno-alleges-ai-company-copies-canadian-music-without-paying-creators/)).
- Other 2026 events, single source: July hack said to show scraping; Round Hill suit (Aug 17); Isbell class action (Sept 1); BMG deal and settlement (Aug); Believe partnership (Sept 8); v6 developed with Warner, BMG and Believe; Suno confirmed on Sept 22 that v6 trained on user creations ([Wikipedia](https://en.wikipedia.org/wiki/Suno_(platform))).
- The US musicians' union sued UMG and Warner over licensing member recordings to Suno and Udio ([MBW](https://www.musicbusinessworldwide.com/musicians-union-sues-umg-and-warner-music-alleging-member-recordings-were-licensed-to-suno-and-udio-without-compensation-or-credit/)).

**How this changed products**
- Udio: downloads were suspended right after the settlement, with a 48-hour window on 2025-11-03 to 05 for existing users ([Dynamoi](https://dynamoi.com/learn/ai-music-distribution/is-udio-music-still-downloadable), [Udio post](https://www.udio.com/blog/a-new-era)). Still disabled on 2026-09-25 ([Undetectr](https://undetectr.com/blog/udio-review-2026)).
- Udio's licensed platform: conflict, even within one site. Staged rollout in May 2026 ([Chartlex guide](https://www.chartlex.com/blog/business/udio-umg-walled-garden-explained-2026)); neither company had confirmed a public launch as of 2026-08-20 ([Chartlex tracker](https://www.chartlex.com/blog/business/music-industry-ai-lawsuits-tracker-2026)). I found no primary launch announcement up to today.
- Suno: caps took effect 2026-09-03 and flow from the Warner deal, which originally proposed no free downloads at all. Suno said all prior models would be retired on the new models' launch ([MBW](https://www.musicbusinessworldwide.com/suno-limits-subscribers-downloads-per-month/)), and that happened on 2026-09-09 ([Wikipedia](https://en.wikipedia.org/wiki/Suno_(platform))).
- ElevenLabs launched in August 2025 with Merlin and Kobalt deals under which represented artists opt in; major-label deals were only a hope at that point ([Music Tech](https://music.ai/news/music-tech/elevenlabs-launches-text-to-music-generator-with-licensing-deals/)). It also had a SourceAudio pact for pre-cleared songs ([MBW](https://musicbusinessworldwide.com/eleven-music-new-ai-rival-to-suno-launches-with-merlin-kobalt-licensing-deals-in-the-bag)).
- The EU AI Act marking duty applies from 2026-12-02 to services already on the market ([MBW](https://www.musicbusinessworldwide.com/suno-limits-subscribers-downloads-per-month/)).

**Settled versus open, late 2026**
- Settled: the Warner deals and UMG-Udio; Thaler (section on copyright). Download caps and the Udio garden are in force.
- Open: fair use in the US; Suno's appeal options in Germany; the SOCAN claim; two second-wave label suits; what licensed-era products will finally allow.

### Inferences
- Service terms can change quickly and for reasons outside a developer's control. Treat downloaded files plus a saved copy of the terms and invoice as the record. Suno's perpetual-download clause helps here, but it is a promise from a defendant still in litigation.
- Nothing found holds an end user liable for ordinary use of Suno output. Still, SOCAN and GEMA both point to outputs resembling real songs, so a track that sounds like a specific song is the realistic risk, not the fact of using Suno.
- ElevenLabs and Stable Audio carry less training-data risk than Suno, on their own stated facts, though those claims can't be checked from outside.

### Gaps
- No trial dates found. No reporting newer than about Nov 4 on any case.
- One source dates the UMG-Udio settlement to 2026 ([Emergent](https://emergent.sh/news/umg-settles-udio-lawsuit-launches-licensed-ai)); that looks like an error against every other source.
- The Wikipedia-only items above should be confirmed before they are repeated as fact.

## Cover and audio-input features

### Takeaway
Hosted services screen uploads and make you warrant you hold the rights, and Suno's Remix FAQ says remixes of others' songs aren't commercial. No tool clears a song. A cover of someone else's composition in a game needs a licence from the rights holder whatever made the audio. Covering your own themes, or public-domain compositions you source cleanly, is the workable route.

### Cited Findings

**Suno**
- The Help Center groups four workflows under Remix: Cover, Extend, Reuse and Speed. A remix of someone else's song isn't eligible for commercial use. A remix of your own song is eligible only if both were made while subscribed ([Remix FAQ, undated](https://help.suno.com/en/articles/5663873)).
- The Terms say: "Nothing in this paragraph permits commercial use of any Remix." ([Suno Terms](https://suno.com/terms-of-service)). The Terms define Remix as remixing other users' Outputs and don't mention Cover, so they read narrower than the FAQ. A third-party guide reports an October 6 Help change on free-plan originals; unconfirmed ([Jack Righteous](https://jackrighteous.com/es-us/blogs/guides-using-suno-ai-music-creation/can-you-monetize-suno-remix-cover-extend-rights)).
- A guide reports the Help Center limits Cover to songs you created; I did not see the primary page ([Jack Righteous, reviewed 2026-08](https://jackrighteous.com/en-us/blogs/guides-using-suno-ai-music-creation/create-distribute-cover-songs-with-suno-ai-distrokid)).
- Uploaders warrant they hold all rights ([Terms](https://suno.com/terms-of-service)). Uploads pass a third-party check before processing: acoustic fingerprinting by Audible Magic and, since August 2026, lyric matching by Musixmatch Sentinel. There is no published appeal route or quality threshold. Three October reports describe blocks on material claimed as original or public domain ([article on upload blocks, 2026-10-08](https://sunowatermark.com/blog/suno-cover-upload-blocked/); this site sells watermark tools, so I used it only for its citations of Suno's statements; [Audible Magic](https://audiblemagic.com/?p=7285)).
- Press has reported that these checks can be fooled ([MusicTech](https://musictech.com/news/music/journalist-proves-how-easy-it-is-to-trick-suno-studios-copyright-filter-to-make-rip-offs-of-beyonce-black-sabbath-and-more)). I left out any methods. It changes neither the terms nor the law.
- Upload length reported at 60 s on Basic and 8 min on paid, third-party source ([Jack Righteous](https://jackrighteous.com/es-gb/blogs/guides-using-suno-ai-music-creation/suno-v5-review-training-guide)).

**Udio**
- Remix Mode restyles an existing track while keeping its melody ([Undetectr](https://undetectr.com/blog/udio-review-2026)). Audio upload is for paid subscribers. You confirm you own the rights; commercial music and copyrighted tracks are not allowed ([Udio help](https://help.udio.com/en/articles/10754328-create-music-with-your-own-audio)). Songs made from uploads can't be published on Udio ([Styles help](https://help.udio.com/en/articles/11003046-styles)). With no export, the feature can't serve a game.

**ElevenLabs**
- Audio Reference and Finetune uploads are screened for copyright compliance; Enterprise customers can finetune on IP they fully own without that screening ([docs](https://elevenlabs.io/docs/overview/capabilities/music)). You warrant your rights in Input (s. 2.2, [Music Terms](https://elevenlabs.io/music-terms)). The compose endpoint's `conditioning_ref` and `source_from` point to a `song_id`, not a raw file ([API reference](https://elevenlabs.io/docs/api-reference/music/compose)). Launch coverage describes limits on prompts and on knowingly infringing output, not a general ban on soundalikes ([MBW, 2025-08-05](https://musicbusinessworldwide.com/eleven-music-new-ai-rival-to-suno-launches-with-merlin-kobalt-licensing-deals-in-the-bag)).

**Others**
- Google Lyria: text and images only, no audio input. Prompts for named artists' voices or copyrighted lyrics are blocked ([docs](https://aistudio.google.com/docs/music-generation)).
- Stable Audio 3.0: takes audio samples ([pricing](https://docs.stability.ai/pricing)) and supports inpainting and continuation ([model card](https://huggingface.co/stabilityai/stable-audio-3-medium)). I found no statement of an upload filter.
- Mureka: reference audio on Pro, per one comparison page ([PriceMyAI](https://pricemyai.pages.dev/compare/mubert-vs-mureka/)).
- Local models have no upload filter: ACE-Step 1.5 has cover, repaint and reference modes ([GitHub](https://github.com/ace-step/ACE-Step-1.5)); YuE2 makes covers by transcribing a recording into a melody score ([GitHub](https://github.com/multimodal-art-projection/YuE)).

**The law on covers**
- The US compulsory mechanical licence lets someone record and distribute an audio cover by paying the statutory rate ([The MLC](https://help.themlc.com/en/support/what-is-a-compulsory-license)). It doesn't include video rights. A licensing guide puts games with films and ads under sync licensing, which isn't compulsory and is negotiated case by case ([StemSplit guide, updated 2026-01-07](https://stemsplit.io/blog/cover-song-licensing-guide.md)). That is a secondary source and its game point is an inference from its sync section; I found no primary statement specific to games.
- DistroKid's cover route applies only to recordings you make and distribute through it ([Jack Righteous](https://jackrighteous.com/en-us/blogs/guides-using-suno-ai-music-creation/create-distribute-cover-songs-with-suno-ai-distrokid)), so it doesn't help a game.

### Inferences
- There are two different requests here. A cover of a named copyrighted song needs a negotiated licence from its publisher, and that is unaffected by the tool, the filter or a local model's MIT licence. An original piece in a general style (orchestral, calm, sparse piano) needs no such licence, because style in general isn't what's licensed.
- Music written to closely imitate a specific game's score sits between those two. Describe the sound in general terms and don't name the game, its composers or its tracks, which ElevenLabs and Google bar anyway. Then check by ear that no melody tracks the source, since SOCAN's suit is about resembling outputs.
- A local cover mode removes the filter but not the liability. Uploading a copyrighted recording of someone else's music as input to any model, then shipping the result, leaves the developer exposed on Roblox's warranty and indemnity. It also risks the developer's account, which has already had one ban this year per this project's notes.
- The clean uses of cover and style transfer are: (1) restyling the game's own original themes (Suno, if both were made while subscribed; ACE-Step locally), which also gives consistent variations for different zones; (2) public-domain compositions, using a score or a MIDI you made yourself rather than someone's recording, since a recording has its own rights. Hosted filters may still misfire on public-domain material.

### Gaps
- I could not read Suno's Covers help article directly.
- No official Canadian equivalent for game cover licensing was researched. Canada doesn't necessarily follow the US compulsory scheme.

## Local models that fit 8 GB VRAM on Windows

### Takeaway
ACE-Step 1.5 is the best fit: MIT licence, a documented 6-8 GB tier, Windows package, local REST API and a cover mode, but users criticise its orchestral quality and report a metallic shimmer. DiffRhythm is the permissive alternative and Stable Audio 3 Small or Medium the cleanest on training data, with VRAM to be measured. Most of the better-sounding models are either too large for 8 GB or non-commercial.

### Cited Findings

| Model | Fit on 8 GB | Speed | Quality reports | Licence | Audio or melody input | Training data |
|---|---|---|---|---|---|---|
| **ACE-Step 1.5** (2B turbo) | Documented: 6-8 GB uses 2B turbo with 0.6B LM on `pt` backend; offload automatic under 20 GB; about 10 GB disk ([Install](https://ace-step.github.io/ACE-Step-1.5/en/INSTALL)). An RTX 3070 user needed to lower display resolution to free VRAM ([KVR](https://www.kvraudio.com/forum/viewtopic.php?p=9221089)) | Vendor: under 10 s a song on RTX 3090 ([GitHub](https://github.com/ace-step/ACE-Step-1.5)). No 3070 timing found | Metallic shimmer in instrumentals too ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)); one user calls orchestral output unusable ([Reddit snapshot, 2026-04](https://reddit.sentinel-team.org/posts/1s6igvf/snapshots/2026-04-03T21%3A20%3A24.375333Z)); its paper places it between Suno v4.5 and v5 ([OkMiku](https://okmiku.com/blog/ace-step-v1-5-review)) | MIT; card allows commercial use of output ([HF](https://huggingface.co/ACE-Step/Ace-Step1.5)) | Cover, repaint, reference audio ([GitHub](https://github.com/ace-step/ACE-Step-1.5)) | Self-described as licensed, royalty-free and MIDI-synthesised; no list ([HF](https://huggingface.co/ACE-Step/Ace-Step1.5)) |
| **ACE-Step 1.5 XL** | No: 12 GB at least with offload and quantization ([GitHub](https://github.com/ace-step/ACE-Step-1.5)) | - | - | MIT | As above | As above |
| **DiffRhythm** v1.2 | Yes, at the floor: 8 GB with `--chunked` ([GitHub](https://github.com/ASLP-lab/DiffRhythm)) | v1: 28x realtime ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | Version 2: artificial audio, unstable rhythm ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | Apache 2.0 for code and DiT weights ([GitHub](https://github.com/ASLP-lab/DiffRhythm)); v2 Apache 2.0 ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | WAV style reference; Instrumental Mode; about 1:35 or 4:45 ([GitHub](https://github.com/ASLP-lab/DiffRhythm)) | Not described; repo warns of accidental style similarity ([GitHub](https://github.com/ASLP-lab/DiffRhythm)) |
| **Stable Audio 3** Small, Medium | Unmeasured. Small targets on-device use; Medium needs a GPU ([ComfyUI docs](https://docs.comfy.org/tutorials/audio/stable-audio/stable-audio-3.md)). One site lists the workflow as low VRAM, 8 GB or less ([ComfyUI.org](https://comfyui.org/en/vram/low)) | Vendor: under 2 s on H200, seconds on an M4 MacBook Pro ([HF](https://huggingface.co/stabilityai/stable-audio-3-medium)) | No independent reports found | Community licence: commercial use under $1M revenue, gated download ([Stability](https://stability.ai/license)). T5Gemma encoder falls under Gemma terms ([HF](https://huggingface.co/stabilityai/stable-audio-3-medium)) | Inpainting and continuation ([HF](https://huggingface.co/stabilityai/stable-audio-3-medium)) | About 806k AudioSparx licensed plus 473k Freesound CC recordings, filtered ([HF](https://huggingface.co/stabilityai/stable-audio-3-medium)). Cleanest stated provenance here |
| **MiniMax Music 3** | Barely: full precision under 24 GB, about 22 GB with offload; layer streaming fits 8 GB, slower; CUDA only ([HF](https://huggingface.co/MiniMaxAI/MiniMax-Music3)). Repo about 57 GB ([secondary](https://www.mindstudio.ai/blog/minimax-music-3-open-weight)) | No figure found | No independent reports read | Community licence: commercial use allowed; show the model name in the product UI; authorization above $20M a year ([LICENSE](https://huggingface.co/MiniMaxAI/MiniMax-Music3/blob/main/LICENSE)). A blog says CC BY-NC ([Mervin Praison](https://mer.vin/news/minimax-music-3-is-open-weight-but-not-open-for-business/)); the licence file overrides that | Lyrics and text only; `[Instrumental]` section tag ([HF](https://huggingface.co/MiniMaxAI/MiniMax-Music3)) | Not stated |
| **HeartMuLa** | Only heavily reduced: a community node has an 8-10 GB ultra mode, about 6 GB with 4-bit ([FL node](https://github.com/filliptm/ComfyUI_FL-HeartMuLa)); elsewhere 12-16 GB ([FreeAPIHub](https://freeapihub.com/ai-models/heartmula)) | Not found | Same smoothed pop sound across styles ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | Apache 2.0 for repo and weights since 2026-01-20 ([HeartLib](https://github.com/HeartMuLa/heartlib)); a user queried a bundled non-commercial part, unanswered ([Reddit snapshot](https://reddit.sentinel-team.org/posts/1qhrbp6/snapshots/2026-01-20T18%3A41%3A55.128031Z)) | Not confirmed | Not found |
| **YuE2** (2026-09) | No: 24 GB on Linux officially, Windows experimental ([GitHub](https://github.com/multimodal-art-projection/YuE)); peaks near 11 GB in one benchmark ([Promptus](https://www.promptus.ai/blog/yue2-vs-suno-v6-benchmark)) | v1: about 12x slower than realtime on RTX 4090 ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | Tops the WildSongBench table, publisher-side ([Promptus](https://www.promptus.ai/blog/yue2-vs-suno-v6-benchmark)); YuE v1 didn't stand out ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | CC BY-NC 4.0 with extra permission: individual creators may monetize outputs; companies should ask ([GitHub](https://github.com/multimodal-art-projection/YuE)) | Covers from a melody score; audio transcribed by SheetSage2; instrumental covers ([GitHub](https://github.com/multimodal-art-projection/YuE)) | Little stated |
| **SongBloom** | Very unlikely: the card calls an RTX 4090 low VRAM ([HF search extract](https://huggingface.co/CypressYang/SongBloom)) | Not found | Below YuE2 and others on WildSongBench ([Promptus](https://www.promptus.ai/blog/yue2-vs-suno-v6-benchmark)) | Custom licence, unread ([Ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Ftencent-ailab%2FSongBloom)) | Not confirmed from a readable page | Not found |
| **LeVo 2** (Tencent SongGeneration) | No: 10, 22 or 28 GB tiers ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)); a `--low_mem` flag exists ([HF](https://huggingface.co/tencent/SongGeneration)) | Not found | Most natural-sounding in that test ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | Custom, reported non-commercial ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)); unassessed ([vLLM issue](https://goodfirstissue.org/vllm-project/vllm-omni/issues/3390)) | Not stated | Not found |
| **MusicGen** Melody | VRAM not sourced | Not sourced | Endings can collapse into silence; varies by style ([HF](https://huggingface.co/facebook/musicgen-melody)) | Weights CC-BY-NC 4.0: not usable commercially ([HF](https://huggingface.co/facebook/musicgen-melody)) | Melody-guided via chroma ([HF](https://huggingface.co/facebook/musicgen-melody)) | Licensed: Meta, Shutterstock, Pond5 ([HF](https://huggingface.co/facebook/musicgen-melody)) |
| **Muse** | VRAM not found | Not found | Better than ACE-Step 1.5 in tested cells; rock, jazz and pop only ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | MIT code, Apache 2.0 weights ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)) | Not found | 116k licensed synthetic songs ([arXiv](https://arxiv.org/pdf/2601.03973v2)) |

- ACE-Step practicals: 10 s to 10 min duration; on Windows a portable package with CUDA 12.8 and `start_api_server.bat` serving at `localhost:8001` ([Install](https://ace-step.github.io/ACE-Step-1.5/en/INSTALL), [GitHub](https://github.com/ace-step/ACE-Step-1.5)).
- It-Jim's test (2026-05-21) was the authors' own listening at one seed across three style-and-lyric prompts, with specs taken from papers and READMEs, and not orchestral or ambient ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)).
- Older context on the same card: the first ACE-Step took about 30 minutes a song on a 3070, suspected to be CPU offload; not comparable to 1.5 ([Reddit archive](https://redlib.ssps.io/r/LocalLLaMA/comments/1kg9jkq/new_sota_music_generation_model/mqxneki/?context=3)).

### Inferences
- Likely working set for this PC: ACE-Step 1.5 turbo first, because an agent can drive its REST API and it has cover mode for the game's own themes. Stable Audio 3 Small or Medium second, for licensed provenance and possibly better instrumental beds, after measuring VRAM. DiffRhythm third.
- A 3070 has no headroom once the desktop takes VRAM, and memory spillover can turn into very slow runs rather than a clean error. Time a real 2-minute track before planning a batch.
- For a solo developer, YuE2's creator permission may allow monetizing. It's the most capable cover tool found but won't fit this GPU, so using it would need rented hardware, which I didn't research.
- Self-reported training data (ACE-Step, Muse, MiniMax, DiffRhythm) can't be verified from outside. MIT or Apache covers the code and weights, not what's in the training set or whatever you feed in as input.

### Gaps
- No measured Stable Audio 3 VRAM, or 1.5-era 3070 timing, or reports on 16 GB system RAM limits. A local test is the only way to get them.
- Could not read the LICENSE files for SongBloom or LeVo 2 (404 and 401 responses). Confirm them before any use.
- Stable Audio Open 1.0, older DiffRhythm variants, Khala and Magenta RealTime were not assessed in depth; It-Jim lists Khala as CC BY-NC 4.0.
- No primary evidence on the training data of HeartMuLa, YuE2, SongBloom or LeVo 2.

## Quality for instrumental, orchestral and ambient music

### Takeaway
I found no rigorous independent test of orchestral or ambient output, or of loops, so nothing here should be taken as settled. Reviews put Suno slightly ahead of ElevenLabs and Lyria generally. No service gives seamless loops: every practical report edits them by hand. Expect a listening test and trimming to be part of the pipeline.

### Cited Findings
- General ranking, same pop-country prompt, no orchestral test: Suno 5.5 first; Eleven Music 2 very close second, with metallic-sounding vocals; Lyria 3.5 third and somewhat generic ([Curious Refuge, 2026-08](https://curiousrefuge.com/blog/the-ultimate-guide-to-ai-music-in-2026)).
- By genre: orchestral goes to Suno V5 and ambient to Lyria 3, but the article gives no test method ([TLDL, updated 2026-07-13](https://www.tldl.io/blog/ai-music-generation-suno-udio-lyria)).
- AIVA is credited with orchestral and cinematic composition, with weak modern production styles. Across platforms, control over arrangement, instrumentation and harmony remains limited, and none produces reliably clean stems. Editorial, no tests ([We Rave You, 2026-05-01](https://weraveyou.com/2026/05/ai-music-generators-2026-what-they-can-cannot-do/)).
- ElevenLabs' own blind test of v2.5 against v2 is vendor data with methods unpublished, and no public benchmark compares v2.5 with Suno V6 (search extract: [Kie.ai](https://kie.ai/blog/elevenlabs-music-v2-5-vs-suno-v6)).

**Looping**
- A developer who shipped a paid Suno pack calls the song shape of intro, build and ending wrong for a loop. Silence at head and tail hiccuped at the loop point. The fix was trimming dead air and crossfading the last 5-8 seconds, and shipping separate Full and Loop versions. About half of generations were rejected; thin or hollow sound was a rejection criterion; two days' work for 12 tracks ([AI From Japan, 2026-07-29](https://aifromjapan.com/suno-ai-game-music-pack-how-i-made-it/)).
- Suno doesn't create perfect loops natively; crossfading gets close ([Hook Genius](https://hookgenius.app/learn/suno-for-game-developers/)).
- Generated tracks usually have an intro and outro, so you trim to a beat-aligned loop point or generate a middle section meant to repeat; doing it by ear is fiddly per-track work. MP3 padding can break gapless loops, so WAV or OGG is preferred ([Summer Engine, 2026-06-06](https://www.summerengine.com/blog/ai-game-music-generator)).
- One technical page says no open-weight model guarantees seamless loops without beat-aligned training, and estimates 30-60% of raw generations need correction at the loop point. That figure is unverified ([The Neural Base](https://theneuralbase.com/ai-for-gaming/learn/intermediate/music-generation/)).

**Common artefacts**
- Metallic shimmer or timbre: ACE-Step 1.5, including instrumental passages ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)); Eleven Music vocals ([Curious Refuge](https://curiousrefuge.com/blog/the-ultimate-guide-to-ai-music-in-2026)).
- Unstable rhythm: DiffRhythm 2 ([It-Jim](https://www.it-jim.com/blog/best-open-source-ai-music-generator/)).
- Fake endings and silence: MusicGen's card admits collapses to silence ([HF](https://huggingface.co/facebook/musicgen-melody)); Suno's natural endings and dead air ([AI From Japan](https://aifromjapan.com/suno-ai-game-music-pack-how-i-made-it/)).
- Delivery format: Lyria Clip is MP3, and Lyria 3.5 is MP3 by default with WAV optional ([docs](https://aistudio.google.com/docs/music-generation)). ElevenLabs offers PCM over the API ([API reference](https://elevenlabs.io/docs/api-reference/music/compose)).

**Compared with a composer**
- GameSoundCon surveys: the most common rates were $100 and $1,000 per minute in 2017 ([2017](https://www.gamesoundcon.com/post/2017/10/02/gamesoundcon-game-audio-industry-survey-2017)), and about $300 and $1,000 in 2021 ([2021](https://www.gamesoundcon.com/game-audio-survey-2021)). A composer on VI-Control describes indie rates running from nothing to $1,000 a minute ([VI-Control](https://vi-control.net/community/threads/what-options-do-i-have-when-scoring-an-indie-game.169777/)).
- Per-track AI costs are cents to low dollars (first section).

### Inferences
- Plan on generating several candidates per slot and keeping about half, then an editing pass per track. An agent can do the mechanical part (trim silence, find a phrase-aligned loop point, crossfade, normalise) with Python tools and flag results for a person to listen to. Whether a loop works is for a human ear.
- Generate or keep lossless where possible and upload WAV or OGG rather than MP3 for loops. Roblox transcodes imports ([Roblox docs](https://create.roblox.com/docs/audio/assets)), so check the loop again in the game after upload.
- Prompting for no intro or ending and a stated BPM should help, but that's my expectation rather than something shown by a source. Slow, beatless ambient beds will loop more easily than rhythmic orchestral pieces with long reverb tails, because a crossfade hides less in the latter. I found no test of this.
- For a phone game, the mix matters more than fine detail: low-end phone speakers and heavy compression will hide some shimmer and exaggerate thin high frequencies. Test on a phone, in keeping with this project's priorities.
- What a composer or sample-library score gives that AI doesn't: exact loop points, layered stems for adaptive music, themes that recur on purpose and exclusive ownership. AI gives low cost and fast iteration. The scripted-MIDI researchers should cover sample libraries.

### Gaps
- No orchestral or ambient blind test with stated method. No forum thread from composers comparing AI strings with sample libraries could be read.
- No measured loop success rates for any service. A claim that prompts without a BPM drift until the loop lands mid-bar surfaced in search, but I couldn't trace it to a readable page, so it's unconfirmed.
- No GameSoundCon 2025 rates were found.

## Copyright in the output, Canada and Content ID

### Takeaway
In the US, music generated from prompts alone is very likely not protected, so a developer can't stop others reusing it even where the service assigns its rights. Human selection, arrangement and editing can be protected, though only those parts. Canada has no clear rule. Content ID rarely claims AI music, but look-alike claims happen, and AI tracks generally aren't eligible for registration.

### Cited Findings

**United States**
- The Copyright Office's Part 2 report (2025-01-29) concludes that prompts alone don't make a user the author under current technology, even when detailed or iterated. Human selection, coordination and arrangement, creative modification, and perceptible human expressive input can be protected, but not the AI elements themselves. It recommended no new law or sui generis right ([report](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf), [Skadden](https://www.skadden.com/insights/publications/2025/02/copyright-office-publishes-report), [Wiley](https://www.wiley.law/alert-Generative-AI-in-Focus-Copyright-Offices-Latest-Report)). It left room for prompts to qualify if they come to control expressive elements. Courts aren't bound by the Office's view ([CRS](https://www.congress.gov/crs-product/LSB10922)).
- Thaler v. Perlmutter: the D.C. Circuit requires human authorship ([Justia](https://law.justia.com/cases/federal/appellate-courts/cadc/23-5233/23-5233-2025-03-18.html)), and the Supreme Court denied review on 2026-03-02 ([Baker Donelson](https://www.bakerdonelson.com/supreme-court-denies-certiorari-in-thaler-v-perlmutter-ai-cannot-be-an-author-under-the-copyright-act)).
- Allen v. Perlmutter was pending on 2026-09-14. That source found no US court decision on AI-generated music as a category, and no named music registration or refusal. Registration rules require disclosing more than de minimis AI content and excluding it from the claim ([Once, updated 2026-10-31](https://once.app/blog/ai-music-copyright-what-you-can-release)).
- The Office's AI page lists nothing newer than the Part 3 pre-publication of 2025-05-09 ([copyright.gov](https://www.copyright.gov/ai/)).
- Services say the same in their own words. Suno gives no warranty of copyright ([Terms](https://suno.com/terms-of-service)), and its Help says fully AI-made music likely wouldn't qualify and that a prompt doesn't count as creating the song ([Help](https://help.suno.com/en/articles/2746945)). Beatoven disclaims it too ([ToS](https://www.beatoven.ai/tos)).

**Canada**
- CIPO registered the work Suryast in December 2021, listing a human and an AI app as co-authors. Registration doesn't establish originality or ownership ([MLT Aikins](https://www.mltaikins.com/insights/can-a-robots-artwork-be-copyrighted/)), and involves no examination ([Excess Copyright, 2026-02](https://excesscopyright.blogspot.com/2026/02)).
- CIPPIC has asked the Federal Court to rectify or expunge that registration ([CIPPIC](https://www.cippic.ca/news/cippic-v-sahni:-ai%27s-role-in-copyright-law), [Norton Rose Fulbright](https://www.nortonrosefulbright.com/en-in/knowledge/publications/ad12aba2/can-ai-be-an-author-federal-court-asked-to-decide-in-new-copyright-case)). No result found.
- Government consultation floated three options: authorship for whoever arranged the work, human-only authorship, or a new right ([IPOsgoode](https://yorku.ca/osgoode/iposgoode/?p=39323)). No 2025 or 2026 outcome found.
- SOCAN's suit against Suno is the live Canadian music case, and it concerns infringement rather than ownership ([MBW](https://www.musicbusinessworldwide.com/now-canada-socan-sues-suno-claiming-it-illegally-copied-hits-like-both-sides-now-and-sk8er-boi/)).

**Content ID**
- YouTube requires exclusive rights to reference material. Non-exclusively licensed material, public domain, soundalikes, sound effects, production loops and similar are ineligible. The page doesn't mention AI ([YouTube](https://support.google.com/youtube/answer/2605065)).
- Most AI tracks draw no claim because they aren't registered. Claims come when someone else registered a similar track first, a tool or library registered its output, a prompt named a real artist, or your own registration misfires. Six distributors reportedly accepted AI music as of March 2026, and Amuse stopped registering AI tracks in 2026 ([Replayed Studio, 2026-09-13](https://replayedstudio.com/blog/ai-music-content-id/)). This is a single blog relying on secondary reports.
- Soundraw bans Content ID registration outright (Art. 10.1, [Terms](https://soundraw.io/terms)). Suno warns the same or similar output may reach other users ([Terms](https://suno.com/terms-of-service)).

### Inferences
- Any assignment of ownership (AIVA Pro, Suno paid) passes only whatever rights exist, which may be close to none for raw output. A rival could lift a track from the game, and enforcement would be weak. Plan on music being non-exclusive, and don't build the game's identity on owning a raw AI track.
- To strengthen a claim: arrange, re-orchestrate or edit by hand, combine tracks with original human parts, and keep project files. Only those human parts would be protected. AIVA's MIDI export and local tools make this easier than Suno's mixed audio.
- Don't register game music in Content ID. It's ineligible where exclusive rights are missing, and banned by Soundraw. The more realistic harm is a stranger registering a look-alike track and flagging players' gameplay videos, and a developer has limited means to prevent that. Keep generation records to support disputes.
- Keep for each shipped track: service, plan, date, prompt, invoice, a copy of the terms, and the file hash. That also helps with Roblox's warranty and any future dispute.

### Gaps
- No official YouTube or Copyright Office statement specific to AI music and Content ID, and no documented case of a game soundtrack hit by a false claim.
- No Canadian court ruling on AI authorship was found, and I couldn't confirm the CIPPIC filing from a court record.
- Several circulating claims about a May 2026 YouTube disclosure policy appear only on low-quality sites and were left out.
