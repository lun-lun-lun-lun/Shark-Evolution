# Sea of Thieves: wave simulation, water mesh and sharing waves with gameplay

Researched 2026-11-11. Labels on each finding:

- **[Primary]**: Rare staff in a paper, talk or official video that I read or whose captions I read.
- **[Primary, second-hand]**: Rare staff quoted by the press or a forum repost; the original wasn't found or wasn't opened.
- **[Third-party]**: press description, fan wiki or outside analysis.
- **[Player]**: a forum post by a player with no stated inside knowledge. Treat as observation or guesswork.
- **[Background]**: Tessendorf's course notes, used only to explain terms.
- **(summary only)**: taken from a search-result summary; the page itself wasn't opened or wouldn't load.

Talk timings come from YouTube's auto-generated captions of an unofficial re-upload of the SIGGRAPH 2018 talk (41:10 long). The captions don't name speakers and garble some words, so wording is approximate. Rare has published far less about the ocean's geometry than about its shading: the talk and paper give no FFT resolution, tile size, cascade count, mesh type or CPU readback method. Those gaps are stated under each question.

## 1. The FFT ocean: spectrum, resolution, cascades, GPU or CPU, choppiness, tiling

### Takeaway
Rare states only that the ocean is a fairly direct implementation of Tessendorf's 2001 FFT method with choppy (horizontal) displacement, built by the rendering engineers under Mark Lucas; a second-hand Lucas quote names the Phillips spectrum. No Rare source gives the grid resolution, patch size in metres, number of cascades, or how the repeat is hidden.

### Cited Findings
- [Primary] The paper's whole description of the simulation is one sentence: it implements the FFT technique of Tessendorf 2001. — [SIGGRAPH 2018 talk paper, section 1.1](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf) ([DOI](https://doi.org/10.1145/3214745.3214820))
- [Primary] In the talk, the presenter credits Mark Lucas (lead rendering engineer) and the rendering team with the FFT simulation and calls it a fairly straightforward implementation; the tech artists worked on the surface shader using the simulation's data. — [talk recording, 4:55](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=295s)
- [Primary] Choppiness is done as vertex offsets: the paper refers to the FFT's choppiness vertex offsets, and uses their size as a wave-peak mask. So the surface is a displaced mesh with horizontal as well as vertical displacement. — [talk paper, section 1.1](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf); [talk, 6:29](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=389s)
- [Primary] Foam comes from the Jacobian determinant of the choppy displacement, as in Tessendorf, biased so more of the surface counts as folded. The foam pixels go into a render target that tiles across the water surface. — [talk, 6:55](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=415s)
- [Primary] The team tried simplifying the wave shape and removing high-frequency detail to suit the art style, found the water looked worse, and kept the detailed shape. — [talk, 6:08](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=368s)
- [Primary] The per-frame cost list in the talk has items for updating the FFTs (plural), resolves and calculating normals, described as fairly constant, then the surface draw. — [talk, 8:32](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=512s)
- [Primary, second-hand] An unidentified article, reposted on VGChartz and shared by Rare's Joe Neate on 29 March 2023, quotes Lucas: the work started from Tessendorf's paper; large, high-amplitude, low-frequency waves make the deep-ocean swell and the inverse makes ripples; a Fourier transform turns the wave maths into the surface shape; the Phillips spectrum is the key ingredient; the calculations are almost at the quality level used for *Titanic* but in real time, a single step below it; modern GPUs and heavy code optimisation made that possible. I couldn't find the original article. — [VGChartz repost](https://gamrconnect.vgchartz.com/post.php?id=9436570)
- [Primary] In 2016 Lucas said the team studied other games and film water before settling on a method that gave dynamic control, and that it starts from a photorealistic base that artists stylise. — [Inn-side Story #3, 6 Sept 2016](https://www.youtube.com/watch?v=9nxlmCq4220); [MCV, 7 Sept 2016](https://www.mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/)
- [Background] Tessendorf's Phillips spectrum is P(k) = A·exp(−1/(kL)²)/k⁴·|k̂·ŵ|², with L = V²/g for wind speed V; the cosine factor removes waves travelling across the wind. — [Tessendorf, section 4.3](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [Background] Tessendorf: grids run from 16 to 2048 in powers of two, 128 to 512 is enough for many uses, and *Waterworld* and *Titanic* used 2048 × 2048 with about 3 cm spacing. Patches run from 10 m to 2 km and tile seamlessly, at the price of visible periodicity unless the patch is large compared with the field of view. — [Tessendorf, sections 4.3–4.4](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [Background] Tessendorf: to loop after time T, replace each wave's frequency with the nearest lower multiple of ω₀ = 2π/T; his figure compares 20 s and 100 s repeats, the longer being closer to true dispersion. The field at any time can be computed without computing any other time. — [Tessendorf, sections 4.2 and 4.4](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [Third-party] Community write-ups repeat "FFT, Tessendorf, Phillips" without adding numbers; one fan explainer names Phillips (summary only). Popular replicas differ from the real thing: one well-known Unreal replica uses 128 Gerstner waves, not an FFT. — [konstantinkz blog](https://konstantinkz.github.io/blog/water); [Cinders & Embers](https://cinder-ember.tumblr.com/post/731521855639437312/can-you-do-one-about-the-sea-of-thieves-water); [80.lv on Girardot's replica](https://80.lv/articles/sea-of-thieves-like-water-made-in-ubreal-engine)

### Inferences
- The rendering FFT very probably runs on the GPU: its update sits in a GPU frame capture beside "resolves", Lucas credits GPUs, and the talk says the team moved work off the CPU because CPU and memory were the bottlenecks. No source says so outright.
- "FFTs" in the plural means several transforms a frame. Height plus two horizontal displacement axes already needs three, so the plural doesn't prove multiple cascades.
- Lucas's remark that the game sits one step below *Titanic* could mean a smaller grid than the film's 2048², but he doesn't say what the step is. Don't report a resolution from it.
- The foam target tiling across the surface implies the FFT patch itself is tiled over the sea, as Tessendorf describes. Nothing says how the repeat is hidden.
- For a baked Roblox field: Tessendorf's frequency quantisation is the exact recipe for a seamless time loop, and his "any time without any other time" property is why offline baking works. Rare makes the same trade elsewhere in this talk (Kraken tentacle simulations baked to textures, CPU cost swapped for memory).

### Gaps
- FFT resolution, patch size in metres, number of cascades, wind speed and other spectrum parameters, choppiness scale: no Rare source found. The talk's slides, promised on Rare's site, don't appear to have been published (a commenter on the recording couldn't find them).
- Whether directional spreading, swell or any non-Phillips term was added: not stated.
- How tiling repetition is hidden: not stated.
- The original of the 2023 Lucas article: not located.

## 2. How sea state is driven: calm, storm, wind, the Devil's Shroud, regions, blending

### Takeaway
Rare describes three sea states (calm, normal, stormy) that vary by place: near-flat water at shores, open-sea swell several metres high, and bigger waves under the roaming storm. The only stated mechanism is that stormy water is the same simulation with the wave amplitude raised (and foam bias increased). Nothing describes blending, wind coupling or the Devil's Shroud's waves.

### Cited Findings
- [Primary] For stormy water the team increases the amplitude of the waves and biases the Jacobian further for more foam. — [talk, 8:16](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=496s)
- [Primary] Foam generation, dispersion and texture blending change with whether the water is calm, normal or stormy; calm water shows foam only around intersecting objects. — [talk paper, section 1.1](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [Primary] Lucas (2016): the water behaves differently across the world; shorelines are much more like a pond, and deep ocean has waves several metres high. He calls these different simulations to consider. — [Inn-side Story #3, 1:39](https://www.youtube.com/watch?v=9nxlmCq4220&t=99s)
- [Primary] Art director Ryan Stevenson (GDC 2018): the sea's appearance varies by where it is in the world, from calm lagoons to big storms to open sea, and it was meant to push the player around. — [GDC talk, 20:37](https://www.youtube.com/watch?v=BzppoQTG3m0&t=1237s)
- [Primary, second-hand] In the Storms developer video (Valentine Kozin, principal technical artist; Shelley Preston, senior designer; 3:31 long), Kozin says a storm is more than darkness and big waves, wind steers the rain, and Preston explains that tall waves are there to make sailing harder. I couldn't load the video's captions. — [PC Gamer, 7 July 2017](https://www.pcgamer.com/sea-of-thieves-teases-its-terrifying-and-mesmerizing-storm-system/); [official page, 19 July 2017](https://www.seaofthieves.com/news/inn-side-story16)
- [Third-party] Fan wiki: the storm is one cloud on a fixed looping path taking about 250 in-game days (4 days 4 hours of real time), in the same place on every server, independent of wind direction, and never in The Devil's Roar. Its edge is a light storm and its centre a heavy one; heavy-storm waves hole the hull. Water near island shorelines, shipwrecks and seaposts stays calm even inside a storm. — [Sea of Thieves Wiki: Storms](https://seaofthieves.wiki.gg/wiki/Storms)
- [Third-party] The Devil's Shroud (the map's edge) tints the scene red and damages the hull until the ship sinks; the wiki says nothing about its waves (summary only). — [Sea of Thieves Wiki: Devil's Shroud](https://seaofthieves.wiki.gg/wiki/Devil%27s_Shroud)
- [Player] 2018 forum posts: waves are huge in storms (taller than a sloop), absent at shores, and otherwise one set size; another player complains that waves don't follow the wind. — [forum: Different Wave Intensity](https://www.seaofthieves.com/community/forums/topic/91222/different-wave-intensity-while-sailing); [forum: Graphical Wave Changes](https://www.seaofthieves.com/community/forums/topic/79621/graphical-wave-changes)
- [Primary, title only] A Rare support article, now removed (404 on 2026-11-11), was titled as a resolved issue where waves rose above regular levels after ships surfaced in Hourglass battles, disrupting combat and loot pickup. — [support article URL](https://support.seaofthieves.com/articles/20456064624146--RESOLVED-Hourglass-Waves-appear-to-rise-above-regular-levels-after-surfacing-causing-problems-in-ship-combat-mermaid-interaction-and-grabbing-loot)

### Inferences
- Sea state looks like a location-driven amplitude (and foam) setting on one wave field, not separate spectra: Rare says storms "just" scale amplitude, calm zones follow authored places (islands, wrecks, outposts), and the Hourglass bug shows the level can be changed around a ship at run time.
- If only amplitude changes, a transition can be a smooth spatial blend of one scalar with the wave pattern's phases unchanged, so waves never pop. This is a design that fits the evidence, not something Rare has described.
- Wave direction appears not to be tied to the gameplay wind (player report; storm path independent of wind).
- Transfers directly to a baked field: bake once at unit amplitude and multiply height (and chop) by a per-place factor. Scaling chop with height keeps crests from folding differently in each state.

### Gaps
- Amplitude values per state, blend distances and times, and whether choppiness or wavelength mix also change: not stated.
- Whether Lucas's "different simulations" at shorelines means a different spectrum, a damped copy or just the calm setting: not stated.
- Waves in the Devil's Shroud: no source.
- The Storms video's own words: captions wouldn't load; only press coverage read.

## 3. Synchronising waves across players and server, and reading heights on the CPU

### Takeaway
Rare's one clear statement is that the water is deterministic: it can be rebuilt from a starting value and a time, so only those are synchronised and every player reproduces the same sea. How the server and gameplay code (buoyancy, swimming, cannonballs, AI) read heights on the CPU isn't documented anywhere I could find.

### Cited Findings
- [Primary] Lucas (by context; captions don't label speakers), on keeping every ship bobbing identically in a naval battle, says it is surprisingly easy because generation is deterministic: "we can recreate it from a starting value and a time", so that is synchronised between players. — [Inn-side Story #3, 1:09](https://www.youtube.com/watch?v=9nxlmCq4220&t=69s)
- [Third-party] MCV's report of the same video: water behaviour is synchronised so everyone sees the same waves, especially in naval battles. — [MCV, 7 Sept 2016](https://www.mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/)
- [Third-party] Press description of why it matters: a wave lifting the ship as it fires changes where a cannonball lands, and a swell between ships can block the shot. — [Fandom, 1 March 2018](https://www.fandom.com/articles/sea-of-thieves-water)
- [Primary] The ship has sensors on its bow that trigger bow-wave splashes when it crashes into an ocean wave, which then feed the deck-water simulation. — [talk, 11:15](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=675s)
- [Primary, second-hand] Rare programmers (2017 Insider AMA): updating physics objects is among the most expensive things the game does, and a ship is one large physics object holding many small ones. — [Wccftech, 20 July 2017](https://wccftech.com/rare-big-ambitions-ai-sea-of-thieves/)
- [Primary] CPU and memory, not GPU, were the production bottlenecks, and work was moved from CPU to GPU where possible. — [talk, 4:13](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=253s)
- [Third-party] Fan wiki: holes in the upper hull let water in only when the water level is high enough or the ship hits a high wave (summary only). — [Sea of Thieves Wiki: Hull](https://seaofthieves.fandom.com/wiki/Hull)
- [Player] A forum regular (not staff) guesses that the server holds the wave parameters (storm area, direction, probably server time) and clients render from shared seeds, with small ripples possibly differing per client without affecting boats. In a later thread the same player attributes waves that visibly speed up on one PC to the client catching up with the server's wave timing. — [forum: Graphical Wave Changes](https://www.seaofthieves.com/community/forums/topic/79621/graphical-wave-changes); [forum: Waves are "laggy"](https://www.seaofthieves.com/community/forums/topic/130216/waves-are-laggy)
- [Background] The Tessendorf field at time t is a closed form of the initial amplitudes and t, with no step-by-step state. — [Tessendorf, section 4.4](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [Third-party] General practice, not Rare-specific: a Hacker News commenter notes buoyancy can be had by sampling the water function at a few hull points and applying forces there. — [Hacker News thread](https://news.ycombinator.com/item?id=41678412)

### Inferences
- Because the field is a pure function of seed and time (plus the place's sea state), server and clients can each evaluate it and agree with no per-frame wave data sent. That matches Lucas's wording and is the same contract as a baked looping field indexed by synchronised server time.
- Gameplay must read heights on the CPU somewhere (the server has no GPU frame to read back, and hull holes, cannonballs and bow sensors all test against the surface). Whether that is a second, coarser CPU FFT, a sum of the dominant waves at sample points, or something else is unknown. Given the stated CPU pressure, a reduced-detail CPU version is plausible but unconfirmed.
- With choppy displacement the surface isn't a simple height-at-(x, z) function, so an exact CPU query needs a small search for the undisplaced point; many games ignore chop for physics. What Rare does is unknown.
- The "laggy waves" report suggests clients keep correcting a local wave clock toward the server's. Player observation only.

### Gaps
- No Rare talk, post or interview found on ship buoyancy, the number or layout of hull sample points, swimming, cannonball-versus-wave tests or AI use of wave height.
- Whether fine ripples are excluded from the gameplay surface: only a player's guess.
- How the wave clock is synchronised and corrected (rate, snapping, drift): not documented.

## 4. The water mesh: grid type, tessellation, level of detail, draw distance, horizon

### Takeaway
I found no primary or credible third-party description of the ocean mesh: nothing on projected grids, clipmap rings, tessellation, seams or the horizon. What is known is indirect: the surface is vertex-displaced, drawing it is limited by pixel shading rather than geometry, and its foam masks live in camera-centred windows.

### Cited Findings
- [Primary] The FFT's choppiness output is applied as vertex offsets, so waves are real geometry. — [talk paper, section 1.1](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [Primary] Drawing the water surface is the most expensive step and is mostly pixel-shader bound, scaling with how much water is on screen. — [talk, 8:44](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=524s)
- [Primary] The ocean uses planar reflections, not screen-space reflections. — [talk, 3:54](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=234s)
- [Primary] Intersection foam for the ocean is kept in a render target that travels with the player as a window, progressively blurred each frame. — [talk, 14:10](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=850s); [talk paper, section 1.1](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [Third-party] Searches for frame captures, wireframe studies or shader breakdowns of the shipped game returned none; community "Sea of Thieves water" material is replicas in other engines. — [80.lv replica article](https://80.lv/articles/sea-of-thieves-like-water-made-in-ubreal-engine); [konstantinkz blog](https://konstantinkz.github.io/blog/water)
- [Background] Tessendorf on hiding the repeat: periodicity is unnoticed when the patch is large against the field of view, or when the effective horizon is only one or two patch lengths away, though repeats can still show across the view. — [Tessendorf, section 4.3](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [Third-party] For comparison, a 2026 Roblox FFT ocean drives every tile from one shared EditableMesh of 64 × 64 cells (capped by Roblox's triangle limit) and hides the far edge with distance and haze; its author says the method follows Sea of Thieves and Black Flag but cites no detail. — [Roblox DevForum: Ocean Rendering](https://devforum.roblox.com/t/ocean-rendering/4385223)

### Inferences
- Since cost follows pixels, not vertices, vertex density wasn't Rare's limit on Xbox One; on Roblox, where the CPU moves vertices, the balance is the opposite, so Rare's mesh choices would transfer poorly even if known.
- A flat planar reflection suggests the reflection is taken about the mean sea level and distorted by normals, which is consistent with a horizon drawn as flat distant water. This is a guess.

### Gaps
- Grid type (projected, radial, clipmap or tiles), vertex counts, tessellation, LOD transitions and seam handling, draw distance, horizon treatment: no source of any kind found.

## 5. Dry volumes (ship interiors) and shallow water near islands

### Takeaway
Rare hasn't described how the ocean is kept out of ship interiors, and I found no outside analysis of it. Documented instead are separate small GPU simulations for water on the deck and for streams, and that water near shores is the "calm" state; nothing says wave height is damped by depth.

### Cited Findings
- [Primary] Deck water is its own GPU shallow-water simulation on a height field of the deck, after Mei et al. 2007, in a small render target (512 wide; the captions garble the other dimension, most plausibly 1024). It assumes a leaky deck so volume needn't be conserved, tilts flow by the deck's normal as the ship rocks, and costs about 0.2 ms per ship, run for one ship at a time. — [talk, 9:11–11:40](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=551s); [talk paper, section 1.2](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [Primary] Waterfalls and streams get occlusion and intersection foam by comparing the water mesh's depth with the scene depth buffer in the mesh's texture space; a waterfall example costs under 0.1 ms. The same idea makes foam around islands and moving objects on the ocean. — [talk, 11:40–14:42](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=700s)
- [Primary] Shorelines behave much more like a pond than the open sea (Lucas), and calm water makes foam only around intersecting objects (paper). — [Inn-side Story #3, 1:47](https://www.youtube.com/watch?v=9nxlmCq4220&t=107s); [talk paper, section 1.1](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [Third-party] Fan wiki: water by island shorelines, shipwrecks and seaposts is calm even in a storm. — [Sea of Thieves Wiki: Storms](https://seaofthieves.wiki.gg/wiki/Storms)
- [Primary] Searches of Rare's release notes and forums for ocean water showing inside hulls, masks or stencils found nothing describing the technique; the hull fixes that turned up are about players clipping through hulls (summary only). — [release notes 2.4.1](https://www.seaofthieves.com/release-notes/2.4.1)

### Inferences
- Calm water tied to named places (islands, wrecks, outposts) points to authored calm zones, not a depth-based damping of each wave. Unconfirmed.
- Flood water in the hold is gameplay state shown inside the ship, separate from the ocean surface; the ocean must be hidden inside the hull by some mask or depth trick, but which one is unknown.

### Gaps
- Hull and interior water masking: no source.
- Depth-dependent wave damping, shoreline wave shape, breaking waves: no source.

## 6. Performance budgets and scaling

### Takeaway
On the reference platform (Xbox One, 900p, 30 fps) the ocean is the costliest thing drawn: close to 8 ms of a roughly 20 ms frame when water fills the screen, mostly pixel shading, with the FFT updates a fairly constant smaller part. The game scales from 540p on integrated graphics to native 4K, and production was limited by CPU and memory.

### Cited Findings
- [Primary] Unreal Engine 4, started on 4.6 and apparently frozen at 4.10 (the captions garble the verb), deferred renderer; reference platform Xbox One at 900p and 30 fps, where all the talk's timings were captured; scaled to native 4K on Xbox One X. — [talk, 3:28](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=208s)
- [Primary] The ocean is by far the most expensive rendering in the game. With only water on screen the surface draw costs almost 8 ms and the whole frame about 20 ms; FFT updates, resolves and normals are fairly constant. — [talk, 8:23–9:06](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=503s)
- [Primary] Deck water about 0.2 ms per ship; waterfall intersection effect under 0.1 ms. — [talk, 11:28](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=688s); [talk, 14:35](https://www.youtube.com/watch?v=y9BOz2dFZzs&t=875s)
- [Primary] The game is designed to run from laptop integrated GPUs to the fastest gaming PCs. — [talk paper, abstract](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [Third-party] Rare's published PC tiers start at 540p and 30 fps on Intel Iris Pro 6200 or Iris 540 with the lowest preset ("Cursed") and go up to 4K at 60 fps (summary only). — [TechSpot](https://www.techspot.com/news/73256-sea-thieves-pc-specs-shows-requirements-540p-30.html); [Windows Central](https://www.windowscentral.com/sea-thieves-pc-specifications)
- [Third-party] The PC "Water Detail" setting is described by the fan wiki as changing the quality of waves, ripples and reflections and costing both CPU and GPU; GamersNexus advised keeping it at maximum because water is where reductions show (both summary only). — [Sea of Thieves Wiki: Settings](https://seaofthieves.fandom.com/wiki/Settings); [GamersNexus](https://devtest.gamersnexus.net/game-bench/3267-sea-thieves-xbox-vs-pc-comparison-graphics-performance)

### Inferences
- If Water Detail really costs CPU as well as GPU, some wave work runs on the CPU and scales with the setting, which would fit a CPU copy for gameplay or CPU-side mesh work. The wiki's claim is unverified.
- Rare's budget is shader-heavy; a Roblox ocean with no custom shaders spends its budget on CPU vertex updates instead, so the comparable lesson is the split, not the milliseconds: keep the per-frame wave update small and constant, and let the visible-area cost scale.

### Gaps
- Milliseconds for the FFT update alone, and any numbers for low-end PC or for the server: not stated.
- What each Water Detail level changes (FFT size, mesh density, reflection quality): no reliable source.

## 7. What changed since 2018

### Takeaway
I found no documented change to the wave simulation or water mesh after launch, including for the 2024 PlayStation 5 release. Documented changes touch storms and wave-related bugs only.

### Cited Findings
- [Third-party] Storm history on the fan wiki: lightning strikes added in 1.3.2 (31 October 2018); from 2.4.2 (10 February 2022) the ship's wheel no longer spins erratically in a storm near an island or shipwreck. — [Sea of Thieves Wiki: Storms](https://seaofthieves.wiki.gg/wiki/Storms)
- [Primary, title only] The removed support article above shows a later bug in which waves rose above normal after ships surfaced in Hourglass battles, since resolved. — [support article URL](https://support.seaofthieves.com/articles/20456064624146--RESOLVED-Hourglass-Waves-appear-to-rise-above-regular-levels-after-surfacing-causing-problems-in-ship-combat-mermaid-interaction-and-grabbing-loot)
- [Third-party] Coverage of Digital Foundry's April 2024 look at the PS5 beta reports differences from Xbox Series X in shadows and foliage, and nothing about the water (summary only). — [Pure Xbox](https://purexbox.com/news/2024/04/sea-of-thieves-on-ps5-has-slight-edge-over-xbox-series-x-notes-digital-foundry)
- [Primary] Later Rare talks I could identify don't cover the ocean: Kozin's GDC 2019 Houdini session is about lightning, tentacles and clouds (summary only). — [Vimeo listing](https://vimeo.com/326413164)
- [Primary, second-hand] As of March 2023 Lucas, now titled lead rendering engineer, still described the water as Tessendorf FFT with a Phillips spectrum. — [VGChartz repost](https://gamrconnect.vgchartz.com/post.php?id=9436570)

### Inferences
- The 2023 description matching the 2016–2018 ones suggests the core wave method hasn't changed.

### Gaps
- Any change to FFT settings, mesh or sea states across seasons or platforms: nothing documented that I could find.
- The Digital Foundry article and video themselves weren't opened.
