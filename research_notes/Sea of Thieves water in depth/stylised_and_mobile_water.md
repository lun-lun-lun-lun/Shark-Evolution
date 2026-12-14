# Stylised, indie, Nintendo and mobile water: how admired water is made cheaply

Researched 2026-11-12. Scope excludes Sea of Thieves, Assassin's Creed, Uncharted, Horizon, Crest, Unreal Water and Roblox (other researchers).

Source labels used on every finding:

- **[P]** primary: a developer of that game speaking (talk, interview, official post, devlog).
- **[A]** third-party analysis or reverse-engineering of the shipped game.
- **[R]** recreation or tutorial: someone else's shader that imitates the look, or a general recipe.
- **[S]** search snippet only: the page was blocked (403/404) or not opened, so the claim rests on a search-result summary. Treat as a lead, not a fact.

"Reader's ingredients" in the Inferences means: per-vertex colours on a moving mesh, one normal-map material with roughness and metalness maps, a foam texture, optional see-through overlay meshes, particles, and engine lighting/bloom settings. No custom pixel shader. Every "could be done with those ingredients" statement is my inference, not a sourced fact.

---

## The Legend of Zelda: The Wind Waker (GameCube, 2002)

### Takeaway
Wind Waker's sea is a flat-shaded blue plane with no reflections at all; its whole character is one white "lace" texture sampled twice with an offset, warped by slow sine wobble, giving light and dark bands on two close blues. Foam is drawn as authored white lines and layered wave meshes at shores, not computed. I found no Nintendo statement on it: everything here is third-party.

### Cited Findings
- [A] Wind Waker "completely foregoes reflection calculations and renders a flat-shaded water surface"; its foam lines are "white graphical lines surrounding shorelines and obstacles like rocks" — [80.lv, Nimue stylised water article (Bopp, Geideck, zu Münster, HAW Hamburg GamesLab)](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [A] "The water in the game is basically one huge non-tessellated plane", so it can't make real waves. Outside safe waters a second, tessellated plane fades in with a water texture; its centre stays under the boat and moves with it; the wave texture scrolls across it by the player's direction and speed to give the illusion of travel — [Simon Trümpler, "Zelda Wind Waker: Hyrule Travel Guide" (extends Warby's Polycount analysis), 2014](https://simonschreibt.de/gat/zelda-wind-waker-hyrule-travel-guide/)
- [A] The beach wave effect "seems to be created from at least seven separate layers" (Warby's Polycount analysis, as reported) — [GIGAZINE report on Warby's analysis, 2014](https://gigazine.net/gsc_news/en/20140617-legend-of-zelda-analysis-texture); original thread (returned 403 to me): [Polycount, "Zelda: Wind Waker Tech and Texture Analysis"](https://polycount.com/discussion/104415/zelda-wind-waker-tech-and-texture-analysis-picture-heavy)
- [R, port of an analysis] A LÖVE port of the fragment shader from Nathan Gordon's "Wind Waker Graphics Analysis" (water section) draws a blue rectangle and uses one water-surface texture to "draw offset light and dark bands of color", then warps the lookup with a "compound sine curve" — [elliottt/love-water README](https://github.com/elliottt/love-water)
- [R] Constants in that port: 2 texture lookups in total, one at `wc` (light band) and one at `wc + 0.3` (dark band, offset diagonally); texture tiled 3× across the screen; light band = base colour × 2.2, dark band = base colour × 0.9, each mixed in by the texel value; the UV wobble is the average of two sines per axis (`sin(time + 25u + 30v)` with `sin(-time + 20u + 35v + 1)`, and with `sin(-time + 16u + 3v + 1.5)`) scaled by 0.08; no thresholds or step functions — [love-water shader.glsl](https://raw.githubusercontent.com/elliottt/love-water/master/shader.glsl)
- [R] A texture-free recreation (Godot, adapted from Shadertoy 3tKBDz) gives colours its author says were sampled from the 2002 GameCube release: water (0.04, 0.38, 0.88), second darker water (0.04, 0.35, 0.78), foam (0.8125, 0.9609, 0.9648) in 0–1 RGB (roughly 10,97,224 / 10,89,199 / 207,245,246 in 8-bit, my conversion). The lace is two mirrored layers of soft-edged circles subtracted from a tile, warped by 6-octave value-noise fBm (scale 0.2) plus small sine offsets; first layer mixes the two blues, the second lays foam colour on top — [NekotoArts, "Wind Waker Water – NO Textures needed!"](https://godotshaders.com/shader/wind-waker-water-no-textures-needed/)
- [A] Nathan Gordon's analysis series covers the ocean first and has working recreations of each effect — [Medium, "Wind Waker Graphics Analysis" (403 to me; described via search and the port above)](https://medium.com/@gordonnl/wind-waker-graphics-analysis-a0b575a31127)

### Inferences
- Fewest ingredients: one tiling lace texture + two blues that differ by only about 10% in brightness + slow distortion. There is no specular, no reflection, no normal map. The "shine" is purely the white lace reading as glints on a saturated blue.
- Why it stays lively: the same texture sampled at two offsets never lines up, and the sine warp makes cells stretch and squash; the pattern never visibly scrolls in one direction.
- Reader's ingredients: the two-blue base is a vertex colour or texture colour; the lace is a foam texture on the surface or on a see-through overlay mesh. The second "dark band" sample can be baked into the same texture (a darker lace offset by 0.3 UV). The sine warp of UVs is a pixel-shader step; the nearest substitute is moving the mesh's UVs/vertices slightly or sliding two overlay meshes against each other. Shore foam lines and the 7-layer beach waves are authored meshes with scrolling textures, which need no shader.
- The boat-centred tessellated patch that fades in over a flat far plane is the same structure as a near "swell patch" over a far plane.

### Gaps
- I could not open Gordon's Medium article or Warby's Polycount thread (403), nor windwaker.graphics (DNS failure), so texture sizes, GameCube TEV stage details and the exact shore-ring construction are unconfirmed.
- No Nintendo developer statement on Wind Waker's water was found. No source found on specular or sparkle beyond "there is none".
- A Polycount comment [S] describes a water pattern as "two copies of an alpha mask, scrolling in opposite directions"; I could not confirm which game it refers to — [Polycount comment](https://polycount.com/discussion/comment/2239163).

---

## Breath of the Wild / Tears of the Kingdom (Wii U / Switch)

### Takeaway
No official Nintendo material on BotW/TotK water turned up; the CEDEC 2017 talks I could check don't cover it. Fan analysis says the water reflects a low-rate scene capture plus the simulated sky, shows the sun as a specular highlight, and adds a foam layer where the surface is close to the ground. The well-known Unity recreation adds sun-projected caustics, depth-scaled refraction and a noise texture for foam.

### Cited Findings
- [A, partly speculative] BotW water reflects scene-captured "local reflections" (shrine, hills, flag) plus sky and sun; the capture is "updated at a much lower fps (~4-5fps)" while the displayed reflection follows the camera at 30 fps; the sun appears as a specular highlight; the reflected sky colour changes with clouds in real time — [ResetEra, "Zelda: Breath of the Wild: The Technical Analysis" (anonymous poster via Redneckerz, Nov 2017)](https://www.resetera.com/threads/zelda-breath-of-the-wild-the-technical-analysis.8197)
- [A, author says uncertain] "There is a foam material layer that is used depending on the water surface's relative distance from the ground"; asked how, the author said "It's impossible for me to know this for sure" and guessed a z-buffer comparison — [same ResetEra thread](https://www.resetera.com/threads/zelda-breath-of-the-wild-the-technical-analysis.8197)
- [A] Rain puddles are "a plane of water materials that will raise and lower to fill water basins" under the terrain, rising in rain and falling when the sun returns — [same ResetEra thread](https://www.resetera.com/threads/zelda-breath-of-the-wild-the-technical-analysis.8197)
- [R] Florian Gelzenleuchter's BotW-style water (Unity, "The Bells' Arietta") notes the player camera never goes under the surface, so only the from-above look matters. His caustics: a base noise texture with a small per-channel offset (fake chromatic refraction), duplicated, scaled up slightly and blended "darken"; the two layers scroll independently; projected along the sun direction onto everything below the surface, masked by N·L and the shadow map, using the depth buffer to rebuild positions. Refraction is scaled by depth ("less distortion in shallow water"). A second noise texture adds "additional detail like foam". He says caustics were not in the real game — [80.lv, "Caustic Surface Production Guide", 2019](https://80.lv/articles/caustic-surface-production-guide)
- [P, negative result] A community translation of Nintendo's CEDEC 2017 BotW talks (field design, UI, sound, project management) contains nothing on water rendering; water appears only as an ambient sound category and a QA check that weapons float — [idbrii gist of Matt Walker's translation](https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399)

### Inferences
- BotW's water character seems to come from reflection + sun highlight + a thin foam edge, on fairly calm surfaces, rather than from wave geometry. That is the opposite recipe from Wind Waker (no reflection, all pattern).
- Reader's ingredients: reflection of sky and a sun highlight come free from a low-roughness, normal-mapped material under engine lighting. "Foam where the surface is near the ground" needs a depth comparison in a pixel shader; the substitute is to precompute water depth per vertex from the map and paint foam into vertex colour/alpha or onto an overlay mesh near shores. Sun-projected caustics on the seabed need a shader or a projected texture/light; a scrolling caustic texture on see-through meshes just above the seabed is the no-shader stand-in.

### Gaps
- No CEDEC or other Nintendo talk covering BotW/TotK water was found (searched English and Japanese terms). There were reportedly eight BotW sessions at CEDEC 2017 [S]; I could only check four via the translation.
- Nothing found on Tears of the Kingdom water specifically.
- No numbers for normal-map layers, scroll speeds or colours in the real game.

---

## Super Mario Sunshine (GameCube, 2002), the Galaxy-era reuse, and Super Mario Odyssey

### Takeaway
Sunshine's water has no lighting model: it is one small wave texture scrolled as two layers, with different pictures stored in each mip level so that distance from the camera picks clear water, medium ripples or a bright glare band, and an alpha test that keeps only the dimmest and brightest pixels. That one trick gives transparency near the player, a shimmering sun band at mid distance and sparkle, for the cost of two texture reads. I found nothing reliable on Odyssey.

### Cited Findings
- [A] The water plane uses two layers of the same scrolling wave texture: the first scrolls in two dimensions, the second in one only; their interference (a moiré) is what makes the water seem to bubble and shift. No scroll speeds are given — [Jasper St. Pierre, "Deconstructing the water effect in Super Mario Sunshine", 2018](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- [A] The mip trick: the largest mip level (nearest the camera) contains no pixels, so water is clear around the player; the second level is the medium-strength wave picture; the third is the brightest, producing a band of shine at a set distance, which the author believes stands in for the sky's reflection at grazing angles. The GPU blends between neighbouring mip levels, so the bands cross-fade — [same article](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- [A] An alpha test discards pixels whose value falls between 0.13 and 0.92, leaving only the faint outer film (the "saran wrap" look) and the very brightest pixels as highlights — [same article](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- [A] The second layer is combined at twice the strength of the first, so the result over-brightens ("blooming"); the result is blended with the scene behind rather than drawn opaque; Sirena Beach uses a yellow tint. (The summary I got describes the combine as additive; the article gives no exact formula) — [same article](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- [A] Mip selection depends on the console's native render resolution, so an emulator or remake at a higher resolution must bias it or the bands move — [same article](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- [A] In a comment reply the author says the close-range waves around Mario are a separate procedurally generated mesh with a rougher texture (wave.bti), with the scrolling-texture effect still underneath — [same article, comments](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- [A] "These same tricks can be found in the Mario Galaxy games, Super Smash Bros. Brawl, and even The Legend of Zelda: Skyward Sword", since the Wii was essentially the same hardware — [same article](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/); press summary: [PC Perspective, "The Graphics Technology of Super Mario Sunshine"](https://pcper.com/2018/03/the-graphics-technology-of-super-mario-sunshine/)

### Inferences
- Fewest ingredients: one greyscale wave texture, two scroll directions, and "what you see depends on how far away it is". Distance does the job of a Fresnel term and a sun-glitter model.
- The shine is lively because the two layers drift through each other and the alpha test turns the smooth sum into hard-edged flecks that pop on and off. Over-bright values (the ×2 layer) are what make it read as glare.
- Reader's ingredients: custom mip contents and an alpha-test band are pixel-pipeline features, not available without a shader. The idea transfers, though: make the surface's look a function of distance from the camera. A near ring that is clear (high transparency, little foam), a mid ring carrying a bright sparkle texture on an additive see-through overlay mesh, and a far ring that is plain. Rings can be vertex alpha on a camera-following overlay mesh. The "keep only the brightest pixels" step can be baked into the sparkle texture (pre-thresholded white flecks on transparent) instead of done per pixel; two such overlays sliding in different directions restore the twinkle, and engine bloom supplies the glare.
- The separate rougher mesh near Mario matches a near "swell patch" on top of a far cheap surface.

### Gaps
- Super Mario Odyssey: no developer talk or credible technical breakdown of its water found. One fan tech thread exists but sits behind a login ([slaent mirror](https://slaent.com/thread/1283214)); nothing usable. "Anything newer" than the mip trick from Nintendo is therefore unsourced.
- Super Mario Galaxy: a forum post [S] credits a detailed breakdown video by "Jasper" on Galaxy's water, and a Beyond3D thread [S] attributes a Galaxy effect to the GameCube/Wii's bump-environment-mapping hardware ([Beyond3D thread](https://forum.beyond3d.com/threads/what-is-super-mario-galaxy-using-to-create-this-effect.43820)); I could not open the video write-up (Boing Boing page 403).
- [S] A Dolphin bug report says F-Zero GX's water stages use a similar different-picture-per-mip effect ([Dolphin issue tracker, issue number not verified](https://bugs.dolphin-emu.org/issues/12942)).
- The article gives no texture size, scroll speeds or colours in numbers.

---

## Subnautica (Unknown Worlds, Unity, PC/console)

### Takeaway
Subnautica's look is mostly an underwater lighting model, not a surface: sunlight is attenuated with depth separately from how light is attenuated on its way to the eye, the settings vary by place, and caustics and light shafts are driven by the actual surface waves (Tessendorf model). The developers say reflections are "a large portion of the way water looks" at the surface.

### Cited Findings
- [P] The H2.O update "completely overhauls the graphics", adding "new surface water, longer draw distances, richer colors, pitch black night-time"; Max McGuire "has rebuilt whole chunks of Subnautica's graphics rendering system" — [Unknown Worlds, "H2.O Update Released"](https://unknownworlds.com/subnautica/h2-o-update-released/)
- [P] "We also gave the waves an overhaul using Jerry Tessendorf's model for ocean" — Max McGuire, technical director — [Game Developer, "How Subnautica plunges deeper into rendering realistic water", 16 Feb 2016](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)
- [P] "A large portion of the way water looks is the reflections, so we had to do a lot of tuning there" — [same article](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)
- [P] Caustics are based on the actual water surface conditions and light shafts follow the same model — [same article](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)
- [P] The earlier look had "a strong blue cast, and the sunlight doesn't penetrate very deep". The fix was to decouple the rate at which sunlight is attenuated by depth from the rate at which light reflected off objects is attenuated on the way to the eye, which removes the blue cast near the player — [same article](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)
- [P] Water and lighting parameters became volumetric data that varies across the world and the screen (before, they were constant across the screen and faded on a timer between areas); outside ambient light was removed in deep cave recesses; level designers control most parameters ("giving control to the level designers over as much as we could was really helpful") — [same article](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)
- [P] Dropped for cost: simulating underwater photography techniques (red filters, strobes), which "ended up being a lot of work both in development and runtime" — [same article](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)

### Inferences
- Fewest ingredients underwater: two separate falloffs (how much sun reaches a depth; how fast things fade to water colour with distance) plus per-biome colour. Keeping near objects un-tinted while the distance goes to colour is what makes it read as clear water rather than blue fog.
- Reader's ingredients: both falloffs are engine lighting/fog/atmosphere settings driven by camera depth and biome, with no shader: brightness and ambient by depth, fog colour and distance by biome. Caustics tied to real waves need a shader; a scrolling caustic texture or light pattern is the stand-in.

### Gaps
- No numbers (fog densities, colours, wave counts) and nothing on foam or surface specular in the sources found. No dedicated Unknown Worlds water talk or shader write-up surfaced; community posts guessing at its surface shader are speculation.
- Target hardware and what was cut for consoles are not stated.

---

## Raft (Redbeet Interactive, Unity)

### Takeaway
I found no reliable source on how Raft's ocean is made.

### Cited Findings
- [P, non-technical] Raft is developed by Redbeet Interactive in Unity; a 2019 developer Q&A covers the move to a wider ocean with islands and underwater exploration, not water technology (per search summary of the article) — [Game Developer Q&A on Raft](https://gamedeveloper.com/design/q-a-how-steam-hit-i-raft-i-stands-out-in-the-crowded-survival-genre)

### Inferences
- None that the sources support.

### Gaps
- No devlog, talk, interview or credible teardown of Raft's waves, foam, colour or shine was found in two searches. Whether it uses a bought ocean package is unverified. The report writer should treat Raft as unsourced.

---

## ABZÛ, Sea of Stars and other painterly or indie water with developer breakdowns (DREDGE, Croakwood/Parkitect, RiME, Nimue)

### Takeaway
The painterly games get their water from a few art-directed controls rather than simulation: ABZÛ from fog distance, colour and light rays; DREDGE from plain sine waves, one big mask texture and its own fog; Croakwood from a top-down shoreline distance field instead of depth-buffer foam. Sea of Stars has no published water breakdown.

### Cited Findings
**ABZÛ (Giant Squid, Unreal Engine 4)**
- [P] The team "relied heavily on lighting, atmospheric density, and color to convey the mood and emotion"; "adjusting the distance you can see into the murk can have a huge effect on the player's emotional state"; the aim was an idealised ocean "dream", not a dive simulator — Matt Nava — [80.lv interview with ABZÛ's creative director](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [P] UE4 was extended with bespoke features for large groups of fish, volumetric murk, light rays and procedural kelp; schools reach "tens of thousands of fish dynamically"; "Most fish in the game were animated using mathematical motion in their materials alongside morph target posing" (no skeletal rigs); kelp moves procedurally from rope simulation and tidal forces — [same interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [P] Stylising creatures around their most iconic features "was both aesthetic and also very functional in keeping the image parsable" — [same interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [P] The GDC 2017 talk "Creating the Art of ABZÛ" covers these processes (talk not transcribed in any page I could open) — [GDC Vault listing](https://gdcvault.com/play/1024409/Creating-the-Art-of-ABZ)

**DREDGE (Black Salt Games, Unity; PC, console, mobile)**
- [P] The team began with Gerstner waves and switched to sine waves: Gerstner "had the unfortunate side effect of turning most of our waves into ramps, which launched the boat into the sky"; "Going with the sine wave led to a better gameplay experience overall" — 3D artist Michael Bastiaens — [Unity, "Crafting DREDGE's cozy atmospheric horror", 2025](https://unity.com/resources/crafting-dredge-cozy-atmospheric-horror)
- [P] A wave-mask texture is "the single largest texture in the game"; its red, green and blue channels drive shader calculations and gameplay data, controlling where ripples appear and where fog reaches; "We've got something in the shader that blurs and fades out detail below a certain depth"; the team wrote its own fog so players "can't really see too much further from your actual boat" — [same article](https://unity.com/resources/crafting-dredge-cozy-atmospheric-horror)

**Croakwood and Parkitect (Texel Raptor)**
- [P] Parkitect's shoreline effect checks "if the distance from the water surface to the depth in the depth buffer is below a certain threshold", which is "very easy to do and quite cheap performance-wise" — [Croakwood Devlog #5 – Water](https://www.texelraptor.com/blog/croakwood-devlog-5)
- [P] Croakwood instead uses an "orthographic camera that's looking straight down just above the water surface" to render an outline of whatever intersects the water (terrain in green, other objects in red), then computes a per-pixel distance to the nearest shoreline on the GPU. That distance field places the shoreline effect and lets the shore waves travel toward the shore, which the depth-threshold method could not do. Ripples from swimming animals are "a couple dozen lines of code in a compute shader" — [same devlog](https://www.texelraptor.com/blog/croakwood-devlog-5)

**RiME (Tequila Works, UE4)**
- [A] RiME imitates the Fresnel effect using "a simple, otherwise invisible cube map" rather than reflecting the environment — [80.lv, Nimue article](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [P, not transcribed] Simon Trümpler's Unreal Fest Europe 2018 talk "Stylized VFX in RiME" focuses mainly on the water and ships the material (`OceanMaster_M`, instance `Settings_SeaStage1`) for download — [80.lv, "RiME: Breaking Down the Stylized Water"](https://80.lv/articles/rime-breaking-down-the-stylized-water/)

**Nimue (student project, HAW Hamburg GamesLab, UE5) — a full written recipe**
- [P for its own shader] Waves: two samples of one wave normal map panned in opposing directions at different speeds, one faster and stronger to suggest wind; vertex displacement is just two sine operations; the wave normals are reused for a fake subsurface-scattering term — [80.lv, Nimue article](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [P] Colour: a near scattering colour (blue) and a far one (orange) interpolated by camera distance, to separate water colour from sky colour; tone kept at a medium value because very light or dark water pulled focus — [same](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [P] Shine: specular kept very low; reflection brightness reduced near the camera by blending a near roughness and a far roughness by camera distance; "sparkling foam" reuses the same noise samplers and is described as very cheap — [same](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [P] Foam lines: generated from scene depth minus pixel depth combined with the distance to the nearest surface (global distance field); two layers, "edge foam" that stays at the intersection and "edge waves" that move outward, both shaped by noise; custom foam meshes were rejected as too inflexible — [same](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [P] Caustics: a Voronoi pattern, duplicated twice, rotated, coloured and blended into one texture, projected behind the water and distorted by panning noise. The authors admit they are "physically implausible" under their lighting but kept them for looks — [same](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [P] Hiding repetition: wave UVs are offset by a large panning noise; a second sample of that noise modulates normal strength; distant waves are masked out by depth; one noise texture is sampled four times and reused across features. Geometry is a grid of high-resolution planes near the centre and low-resolution planes further out, with a simpler material far away — [same](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)

**Sea of Stars (Sabotage Studio)**
- [P, S] Sabotage built a custom render pipeline around dynamic lighting for pixel art, worked on by Jeakim Hamel from 2018; the interview does not describe the water — [MobileSyrup interview with Thierry Boulanger, 2023](https://mobilesyrup.com/2023/09/11/sea-of-stars-level-design-sabotage-studio-thierry-boulanger-interview/)

### Inferences
- Fewest ingredients, ABZÛ: fog distance and colour per area, plus light rays. It supports the Subnautica finding: underwater, the "water" is the fog.
- DREDGE's sine-over-Gerstner choice is a gameplay finding: sharper crests look better but throw boats (or sharks at the surface) about. A single big map-wide mask texture that says "ripples here, fog here, shallow here" is a cheap way to art-direct a sea.
- Reader's ingredients: sine or Gerstner vertex motion on the CPU is fine. Near/far colour by camera distance (Nimue) and near/far roughness can be approximated per vertex colour on a camera-following mesh, but roughness itself comes from a texture, so "rougher near, glossier far" would need two meshes/materials (near patch and far plane). Croakwood's shoreline distance field is the no-depth-buffer answer to shore foam: for a static map it can be computed once offline (distance to shore per vertex or in a texture) and used to place foam rings that move toward shore by sliding a foam texture along that distance. Depth-threshold foam (Parkitect, Nimue) needs a pixel shader.
- Nimue's "foam that stays" plus "edge waves that move outward" is a useful two-layer split for an overlay mesh at shores.

### Gaps
- ABZÛ's talk contents (surface, caustics, exact fog maths) are not in any text I could open; only the interview-level description is sourced. No target-hardware cuts stated.
- Sea of Stars: no water breakdown found at all.
- RiME's water material details (sparkle, foam) are in a video and a downloadable material I could not read; only the cube-map Fresnel claim is in text.
- DREDGE: nothing on foam, colour values or reflections; Switch-specific cuts not stated.

---

## Mobile games: Genshin Impact, Sky, Honkai: Star Rail, Wuthering Waves, Call of Duty: Mobile, and a documented mid-range baseline

### Takeaway
I found no official talk that details the water of Genshin, Honkai: Star Rail, Sky, Wuthering Waves or Call of Duty: Mobile. The one concrete, developer-written account of mobile water (Azur Games) describes a baseline of a few waves on 30–40 triangles, 3–4 textures, a cube map for fake reflections and painted masks instead of depth, with caustics, tessellation and depth-based shore foam treated as PC/console luxuries.

### Cited Findings
**A documented mid-range mobile recipe (Railroad Empire, Azur Games)**
- [P] Typical mobile water: "a few Gerstner cycles", about 30–40 triangles per water chunk, about 3–4 textures, a cube map for fake reflections, two mixed normal maps (some developers drop them to save 4–6 FPS), flow maps usually avoided because extra textures make the shader heavier — Nikita Zuev — [Azur Games, "Realistic water in midcore games: Balancing FPS and visual appeal"](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)
- [P] Glare trick: some developers pack noise into a texture's RGBA channels, lerp between them and push the result to over-exposure for a glare effect — [same](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)
- [P] Their own shader: one normal texture pushed to give "soft, random highlights"; a cube map for reflections; foam in lagoons made by masking; no depth calculation, with a transparency mask in one texture's alpha channel instead; shoreline transitions painted by hand into another texture channel; a flow map for rivers, painted with a custom in-editor tool — [same](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)
- [P] Dropped or avoided on mobile: tessellation and caustics ("a luxury for mobile games"), heavy depth calculations, and distance-based shore foam; mid-range devices risk "errors and crashes" with heavier setups — [same](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)

**Genshin Impact (miHoYo)**
- [P] The engine has two customised pipelines, a "console rendering pipeline" (PC/console) and a "mobile rendering pipeline" (Android/iOS), both "PBR based stylized rendering"; mobile is the primary development platform — Zhenzhong Yi, Unite Seoul 2020 — [Unity Japan slides, "Genshin Impact console platform development"](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- [P] The only water statement in that deck: the console screen-space reflection is a "Different technique than that used for water surface reflections" (the water technique is not described). Without SSR, reflection probes supply reflections, updated at runtime one probe at a time across frames (relight, convolve, compress) — [same slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- [S, secondary] A blog summary says a small sky-capture texture is used for water reflections and fog; I could not confirm it against the slides — [parsers.vc summary](https://parsers.vc/news/250124-the-art-of-game-rendering--a-deep-dive-into)

**Sky: Children of the Light (thatgamecompany)**
- [P, S] A GDC 2026 talk, "Dynamic Environment Lighting in Sky", describes a dynamic cube map centred on the player, ray-traced on the CPU, used for reflections and global illumination and able to follow changes in sun and sky colour (from talk recaps; the page I tried returned 403) — [GameDev.net news item](https://gamedev.net/news/994-dynamic-environment-lighting-in-sky-children-of-the-light-gdcrewind-gdc2026/)
- [P] "Art of Sky" (GDC) covers art direction, not water rendering — [GDC Vault](https://gdcvault.com/play/1026903/Art-of-Sky-Children-of)

**Wuthering Waves (Kuro Games, UE4)**
- [P, S] Kuro's developers say they use deferred rendering with screen-space reflections and ground-truth ambient occlusion on mobile (from the search summary; the interview page returned 403) — [Unreal Engine developer interview](https://www.unrealengine.com/developer-interviews/exploring-the-post-apocalyptic-charm-of-asg-open-worlds-in-wuthering-waves)

**Chinese-language mobile water talk (lead)**
- [S] A Unity Open Day (Hangzhou) talk, "a high-flexibility, low-art-cost water rendering system" by Wang Xiaojian, treats water as refraction, absorption/scattering, caustics and specular reflection with SSR and reflection probes, plus foam and two families of dynamics (PDE-based and spectrum-based); not opened — [Unity Open Day PDF (search result)](https://plastichub.unity.cn/unity-tech-cn/Unity-Openday/raw/commit/c1cfacd7-d5ca-4428-bbe0-b0a0158b38d5...Hangzhou/Unity%e6%8a%80%e6%9c%af%e5%bc%80%e6%94%be%e6%97%a5%e6%9d%ad%e5%b7%9e%e7%ab%99-%e9%ab%98%e7%81%b5%e6%b4%bb%e5%ba%a6%e3%80%81%e4%bd%8e%e7%be%8e%e6%9c%af%e6%88%90%e6%9c%ac%e7%9a%84%e6%b0%b4%e4%bd%93%e6%b8%b2%e6%9f%93%e7%b3%bb%e7%bb%9f-%e7%8e%8b%e9%aa%81%e5%bb%ba.pdf)

**Unity's Boat Attack (official mobile-focused demo, not a shipped game)**
- [P] Lists "a Gerstner based water system", planar reflections through render-pipeline callbacks, and custom passes for water effects and caustics — [Unity-Technologies/BoatAttack repository](https://github.com/unity-technologies/boatattack)

### Inferences
- The documented mobile floor is very close to the reader's ingredient list: few waves on coarse geometry, one or two normal maps, a pre-made reflection (cube map or engine sky), hand-painted masks for shore and depth, and no per-pixel depth. Azur's team shipped attractive water with exactly "one normal map pushed hard for highlights + painted masks".
- The mobile answer to depth-based effects is consistently "paint or bake it": alpha-channel transparency mask, shoreline painted into a channel. On a moving mesh that is vertex colour/alpha.
- Sky's player-centred cube map and Genshin's rolling reflection-probe updates both say the same thing: on phones, reflections are a cheap, slowly updated picture of the sky and surroundings, not screen-space tracing. Engine environment reflections on a glossy material fill that role with no shader.

### Gaps
- No official source describes the water in Genshin Impact, Honkai: Star Rail, Sky, Wuthering Waves or Call of Duty: Mobile in any detail (foam, sparkle, wave count, what low-end devices drop). Searches in English and Chinese returned settings guides and character-shader analyses instead.
- The Genshin Unite deck is about console; mobile-specific water cuts are not stated anywhere I found.

---

## Stylised water shader recipes that developers cite (Ameye, Roystan, Alisavakis, Catlike Coding, Minions Art, Unity)

### Takeaway
The cited tutorials share one recipe: water depth drives a shallow-to-deep colour blend and a shore foam mask; a scrolling noise texture cut by a threshold makes toon foam; two scrolling samples of one normal map give ripples; three or four Gerstner waves move the mesh. Nearly all of it leans on the camera depth texture and a pixel shader, so for the reader the depth has to be known another way.

### Cited Findings
**Roystan, "Toon Water" (Unity) [R]**
- Depth gradient colours: shallow RGBA (0.325, 0.807, 0.971, 0.725), deep RGBA (0.086, 0.407, 1, 0.749), maximum depth distance 1 (colour stops changing beyond it) — [Roystan, Toon Water Shader](https://roystan.net/articles/toon-water/)
- Surface foam: a Perlin noise texture with a hard cutoff of 0.777 gives binary "waves"; UVs scroll at (0.03, 0.03) per second and are offset by a two-channel distortion texture at strength 0.27 — [same](https://roystan.net/articles/toon-water/)
- Shore foam: the noise cutoff is scaled by depth ÷ foam distance, so shallow water passes more noise and turns white; foam distance runs from 0.04 to 0.4 depending on how steep the surface underneath is (from a normals buffer), which keeps foam width even around objects; the edge is anti-aliased with a smoothstep 0.01 wide; foam colour is white, alpha-blended — [same](https://roystan.net/articles/toon-water/)
- Needs: camera depth texture (colour, shore foam), a normals buffer (even foam width), and a custom fragment shader for all of it — [same](https://roystan.net/articles/toon-water/)

**Alexander Ameye, "Stylized Water Shader" (Unity URP Shader Graph) [R]**
- Depth fade (scene depth minus surface depth, divided by a range, saturated) "drives" colour, opacity, refraction and foam; a world-space version keeps the depth constant as the camera moves, which the author prefers — [Ameye, Stylized Water Shader](http://ameye.dev/notes/stylized-water-shader)
- Colour: lerp shallow to deep colour by depth (optionally in HSV for more vivid mid-tones, optionally posterised, or sampled from a baked gradient texture), then a horizon colour blended in by a Fresnel term — [same](http://ameye.dev/notes/stylized-water-shader)
- Surface foam: a foam texture with panning UVs, distorted by a sum of three sines per axis, cut with a step and overlaid; shore ("intersection") foam: a second panning foam texture whose step cutoff is multiplied by the depth fade, so it is solid at the edge and breaks up further out. An advanced variant renders a top-down distance-field texture so no underwater geometry is needed — [same](http://ameye.dev/notes/stylized-water-shader)
- Normals: two samples of the same normal texture with slightly different scale and speed, blended; no numeric values given — [same](http://ameye.dev/notes/stylized-water-shader)
- Waves: four Gerstner waves with shared steepness, wavelength and speed and per-wave direction; "wave height can tint wave crests" as a bonus; the same four waves are re-implemented on the CPU for buoyancy — [same](http://ameye.dev/notes/stylized-water-shader)

**Harry Alisavakis, "My take on shaders: Stylized water shader" (Unity) [R]**
- Three colours by depth: an intersection (shore) colour, a mid colour and a deep "fog" colour, blended with two depth thresholds — [Alisavakis](https://halisavakis.com/my-take-on-shaders-stylized-water-shader/)
- Foam: panned noise texture stepped against a sine of depth (hard-coded 8π, giving four lines that travel inward), limited to the shore band; a foam intensity multiplier above 1 is "meant for bloom" — [same](https://halisavakis.com/my-take-on-shaders-stylized-water-shader/)
- Two normal maps, world-space mapped, each with its own tiling and pan speed, summed; standard lighting with a smoothness value; a Fresnel term makes the water more transparent seen from above; premultiplied alpha keeps specular reflections visible even where the water's own colour is clear; no vertex waves — [same](https://halisavakis.com/my-take-on-shaders-stylized-water-shader/)

**Catlike Coding, Flow series (Unity) [R]**
- "Looking Through Water": underwater fog factor = exp2(−density × depth difference), blended toward the water colour; example colour hex 4E83A9, density 0.15; fake refraction offsets the background lookup by the surface normal's XY × 0.25, scaled by depth so it fades near the surface; requires the depth texture and a grabbed copy of the screen — [Catlike Coding, Looking Through Water](https://catlikecoding.com/unity/tutorials/flow/looking-through-water/)
- "Waves": three Gerstner waves, A direction (1,0) steepness 0.5 wavelength 10; B (0,1) 0.25, 20; C (1,1) 0.15, 10; amplitude = steepness ÷ wavenumber; phase speed c = sqrt(g/k); "the sum of the steepness properties of all waves does not exceed 1" to stop crests looping (the example sums to 0.9) — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- "Texture Distortion": a flow map (flow vector in R and G, noise in A to offset time) distorts a texture; because distortion must reset, two phases half a period apart are blended with a triangle weight so the reset never shows; water example uses tiling 3, speed 0.5, flow strength 0.1; derivative maps (slope stored instead of normals) can simply be added and scaled, unlike normal maps — [Catlike Coding, Texture Distortion](https://catlikecoding.com/unity/tutorials/flow/texture-distortion/)

**Minions Art and Unity's own tutorials [R]**
- Minions Art's interactive water (Shader Graph) uses two textures (distortion and noise), scroll speed, distortion strength and scale, refraction from a screen grab, and depth-based intersection foam with added noise; it needs the depth texture turned on — [Minions Art, Patreon post (per search summary)](https://www.patreon.com/posts/shader-graph-30490169)
- Unity's Ghibli-style water (official blog) builds foam and water trails from two tiled, offset Voronoi patterns masked by painted vertex colours (red channel blends vertical to horizontal flow, blue marks where foam and splashes appear), with two noise layers (larger and slower, smaller and faster); edge foam from scene-depth difference; reflections from a box-projected reflection probe as the cheap option, planar reflection as the costly one — [Unity blog, "How to make nature shaders with Shader Graph in 2022 LTS"](https://unity.com/blog/engine-platform/nature-shaders-with-shader-graph-in-2022-lts)

### Inferences
Which parts need a custom pixel shader, and what the reader could do instead (all my inference):

| Recipe element | Needs pixel shader? | With the reader's ingredients |
|---|---|---|
| Shallow-to-deep colour by depth | Yes as written (depth texture) | Depth is known from the map: write the lerp into per-vertex colour. Roystan's two colours and Alisavakis's three-colour split are usable as vertex colour targets. |
| Colour by wave height (crest tint, fake subsurface) | No | Vertex colour from each vertex's height on the CPU, where the waves are already computed. |
| Horizon colour by Fresnel | Yes | Partly free from a glossy material's own reflection at grazing angles; otherwise tint far vertices by distance from the camera. |
| Gerstner or sine waves | No | Vertex positions on the CPU; keep summed steepness at or below 1 (Catlike); consider sine if things ride the surface (DREDGE). |
| Two scrolling normal maps | Yes (two samples, scrolling UVs) | One normal-map material allows one sample. Options: bake two crossed ripple scales into one normal map and move the UVs; or put the second layer on a see-through overlay mesh moving the other way. |
| Thresholded noise foam (toon lace) | Yes (step per pixel) | Bake the threshold into the foam texture (pre-cut lace with alpha). Animation then comes from sliding and cross-fading two copies, not from a changing cutoff. |
| Shore foam by depth difference | Yes | Bake shore distance per vertex or per map texel; place foam overlay rings there; slide a striped foam texture along the distance to get lines moving inshore (Alisavakis's four lines; Nimue's "edge waves"). |
| Flow-map distortion with two-phase blend | Yes | The two-phase idea still applies to overlays: two copies of a foam layer half a cycle apart, cross-faded by transparency, hide any reset. |
| Refraction, underwater fog through the surface | Yes (screen grab + depth) | Surface transparency by vertex alpha (clearer where shallow), engine fog/atmosphere for the underwater view. |
| Caustics | Yes (projection) | Scrolling caustic texture on see-through meshes near the seabed, or none (BotW shipped without). |

- The Voronoi cell pattern is the standard source for both foam lace and caustics (Unity blog, Nimue); two copies at different scale/rotation blended "darken" or multiplied make the caustic net (Gelzenleuchter, Nimue).

### Gaps
- Minions Art's full recipe sits behind Patreon; only the summary is sourced. Cyanilux's and Daniel Ilett's breakdowns were not opened.
- None of the tutorials states scroll speeds for normal maps in numbers (Ameye and Alisavakis leave them as tunables); Roystan's (0.03, 0.03) UV per second for foam noise and Catlike's values are the only stated figures.
- None of these tutorials includes a dedicated sparkle or fake-subsurface term beyond "tint crests by wave height".

---

## How glitter and sparkle are produced in stylised water, and what makes it read as wet and shiny

### Takeaway
Stylised sparkle is almost never a real reflection. It is a bright pattern cut down to its brightest specks: a thresholded specular term, a thresholded noise or wave texture, or a distance band of pre-brightened texture, then pushed over white so bloom catches it. It stays lively because two layers move against each other, so specks wink on and off. Water reads as wet when the highlights are small, hard-edged and brighter than anything else in the frame, and matt when they are broad and grey.

### Cited Findings
- [A] Sunshine: sparkle = a brighter wave picture stored in the mid-distance mip level + an alpha test that discards everything between 0.13 and 0.92 + two layers scrolling across each other, with the second at double strength so the sum over-brightens — [Jasper St. Pierre](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- [P] Mobile practice: noise packed into RGBA channels, lerped and pushed to over-exposure for a glare effect; or a single normal texture pushed hard to give "soft, random highlights" — [Azur Games](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)
- [R] Toon specular: a Blinn-Phong highlight (half vector · normal, raised to a power, with smoothness mapped as exp2(10·s + 1)) passed through a step for a hard-edged sun highlight; for extra lights, blended toward a smoothstep(0.005, 0.01) hard version — [Ameye](http://ameye.dev/notes/stylized-water-shader)
- [R] Foam and highlights are deliberately output above 1 so bloom picks them up (foam intensity "meant for bloom"); premultiplied alpha keeps specular visible on otherwise clear water — [Alisavakis](https://halisavakis.com/my-take-on-shaders-stylized-water-shader/)
- [R] Glitter in the Journey sand recreation: sample a random-direction texture as a per-texel micro-normal, reflect the light about it, keep only texels whose reflection lines up with the view past a threshold, output a value that can exceed 1 so bloom spreads it; using `reflect` rather than fresh random directions keeps sparkles stable as the light moves; sparkle size is tied to the texture's scale and mip level — [Alan Zucconi, "A Journey Into Journey's Sand Shader" (glitter part)](https://www.alanzucconi.com/?p=10059)
- [R, S] Zucconi's series splits Journey's shine into three specular layers (rim light, "ocean specular" that gives dunes a water-like shimmer, and glitter), says glitter should be "rare, and very bright", and warns that three highlights need balancing so the surface isn't too sparkly; it draws on John Edwards' GDC 2013 talk "Sand Rendering in Journey" — [Zucconi series index (search summary)](https://www.alanzucconi.com/?p=10050); talk: [GDC Vault, Sand Rendering in Journey](https://gdcvault.com/play/1017742/Sand-Rendering-in)
- [R] Unity's sand glint: start from the reflection vector but use normal · view direction rather than normal · half-vector so glints change as the camera moves; one noise map supplies sparkles and a second noise map, looked up with UVs distorted by the reflection vector, masks them — [Unity blog](https://unity.com/blog/engine-platform/nature-shaders-with-shader-graph-in-2022-lts)
- [P] Nimue: specular kept very low overall, with reflections dimmer near the camera and stronger far away (near/far roughness by camera distance); "sparkling foam" from the same noise samplers — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- [A] Wind Waker has no specular or reflection at all; its "glints" are the white lace texture on flat blue — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue); [love-water port](https://github.com/elliottt/love-water)
- [A] BotW shows the sun on water as a specular highlight plus reflected sky colour that changes with weather — [ResetEra analysis](https://www.resetera.com/threads/zelda-breath-of-the-wild-the-technical-analysis.8197)
- [P] Subnautica's developers: "A large portion of the way water looks is the reflections" — [Game Developer](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)
- [A] RiME fakes Fresnel reflection from a simple, otherwise invisible cube map instead of the real scene — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)

### Inferences
- Four families of sparkle, cheapest first: (1) painted glints, a white lace or fleck texture on flat colour (Wind Waker); (2) distance-band glare, a brighter pattern shown only at a set range from the camera (Sunshine); (3) thresholded specular from a normal map and the sun (Ameye, Azur, BotW); (4) glitter from random micro-normals (Journey, Unity).
- What keeps it lively in every case is interference: two patterns moving at different speeds or directions, with a hard cut applied after they are combined, so specks appear and vanish rather than slide.
- Wet versus matt, from the sources: highlights must be over-bright (above 1, into bloom), sparse ("rare, and very bright") and hard-edged (step/alpha test), and the base colour between them must stay dark and saturated enough for contrast (Nimue found very light water distracting; Wind Waker's two blues differ only slightly while foam is near white).
- Reader's ingredients (inference): family (3) is what a normal-mapped material with low roughness gives under engine sun; a busier, higher-contrast normal map breaks the sun's reflection into more, smaller glints, and a bloom threshold set just under the glint brightness does the "threshold" step in post rather than in a shader. Roughness map variation (patches of slightly rougher water) makes glints come and go as waves pass. Metalness raises reflection strength but tints by base colour, so it trades sky-reflection strength against colour. Families (1) and (2) need no lighting: a pre-thresholded sparkle texture on an additive or bright see-through overlay, shown in a ring at mid distance or along the sun's direction from the camera (vertex alpha on a camera-following overlay), with two copies sliding against each other. Family (4) cannot be done without a shader; particles that flash briefly on wave crests facing the sun are the nearest stand-in.
- The Sunshine lesson for a near-surface camera: clear water close up, sparkle band further out. Sparkle everywhere reads as noise; a band reads as the sun's path.

### Gaps
- No source gives measured bloom settings (threshold, intensity) for water; "above 1 so bloom catches it" is as specific as they get.
- I found no source that writes down a sun-glitter recipe for stylised water using a sparkle noise texture specifically (as opposed to sand); the water-specific evidence is Sunshine's mip band, Azur's over-exposed noise and thresholded specular in tutorials.
- John Edwards' talk itself was not opened; the glitter description is Zucconi's reconstruction, and the page I read gives no threshold or colour values.

---

## Across all games: the four key questions

### Takeaway
The admired cheap waters pick one idea and commit: a moving pattern on flat colour (Wind Waker), a distance-keyed glare band (Sunshine), reflection plus a foam edge (BotW), or fog and light (Subnautica, ABZÛ). Shine comes from sparse over-bright specks kept moving by two layers in interference; foam is mostly authored or masked rather than simulated, and the low-end answer to anything depth-based is to paint or bake it.

### Cited Findings
**1. Character with the fewest ingredients**
- Wind Waker: flat-shaded, no reflections, one lace texture sampled twice (light ×2.2 and dark ×0.9 bands), sine-warped [A/R] — [80.lv Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue); [love-water shader](https://raw.githubusercontent.com/elliottt/love-water/master/shader.glsl)
- Sunshine: one wave texture, two scroll layers, per-mip pictures, alpha test [A] — [Jasper St. Pierre](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- Subnautica and ABZÛ: depth-dependent light and fog distance/colour tuned per area [P] — [Game Developer](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water); [80.lv ABZÛ interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- DREDGE: sine waves, one large RGB mask texture, own fog [P] — [Unity](https://unity.com/resources/crafting-dredge-cozy-atmospheric-horror)
- Mobile baseline: a few waves, 30–40 triangles per chunk, 3–4 textures, cube-map reflections [P] — [Azur Games](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)

**2. What makes it shine and stay lively**
- Distance-selected bright texture + alpha test + two-layer moiré (Sunshine) [A] — [Jasper St. Pierre](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/)
- One normal map pushed for random highlights, or noise pushed to over-exposure (mobile) [P] — [Azur Games](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)
- Slow-updating captured reflections plus a sun highlight (BotW, about 4–5 fps capture) [A] — [ResetEra](https://www.resetera.com/threads/zelda-breath-of-the-wild-the-technical-analysis.8197); cube map or probes on mobile and in RiME [P/A] — [Genshin slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi); [80.lv Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- Stepped specular and over-1 values into bloom (tutorials) [R] — [Ameye](http://ameye.dev/notes/stylized-water-shader); [Alisavakis](https://halisavakis.com/my-take-on-shaders-stylized-water-shader/)

**3. How foam is drawn and animated, and whether it rides the waves**
- Authored: white lines and at least seven layered wave meshes at beaches (Wind Waker) [A] — [GIGAZINE on Warby](https://gigazine.net/gsc_news/en/20140617-legend-of-zelda-analysis-texture)
- Masked or painted: lagoon foam by mask, shorelines painted into a texture channel (mobile) [P] — [Azur Games](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)
- Depth threshold: foam where the surface is near the ground (BotW per fan analysis; Parkitect; all tutorials) [A/P/R] — [ResetEra](https://www.resetera.com/threads/zelda-breath-of-the-wild-the-technical-analysis.8197); [Croakwood devlog](https://www.texelraptor.com/blog/croakwood-devlog-5); [Roystan](https://roystan.net/articles/toon-water/)
- Shoreline distance field from a top-down render, letting foam waves travel toward shore (Croakwood; Ameye's advanced variant) [P/R] — [Croakwood devlog](https://www.texelraptor.com/blog/croakwood-devlog-5); [Ameye](http://ameye.dev/notes/stylized-water-shader)
- Open-water foam: thresholded scrolling noise distorted by a second texture (Roystan cutoff 0.777, scroll 0.03 UV/s, distortion 0.27); it is a texture on the surface, so it moves with the mesh but is not generated by the waves [R] — [Roystan](https://roystan.net/articles/toon-water/)
- Crest tint by wave height is the only "rides the waves" term in the tutorials [R] — [Ameye](http://ameye.dev/notes/stylized-water-shader)

**4. Hardware targeted and what was dropped at the low end**
- GameCube/Wii: no lighting or reflection on water at all; scrolling textures, mip contents and alpha test only [A] — [Jasper St. Pierre](https://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine/); [80.lv Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- Mid-range phones: tessellation, caustics, depth calculations and distance-based shore foam dropped; normal maps sometimes dropped for 4–6 FPS; flow maps usually avoided [P] — [Azur Games](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal)
- Genshin: separate mobile and console pipelines; SSR is a console feature (about 1.5 ms on PS4 Pro) with probes as the fallback [P] — [Genshin slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Subnautica (PC): dropped simulated photography filters and strobes for development and runtime cost [P] — [Game Developer](https://gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water)
- BotW (Wii U/Switch): no caustics, per the recreation's author [R] — [80.lv Gelzenleuchter](https://80.lv/articles/caustic-surface-production-guide)

### Inferences
- A no-shader ocean built from the reader's ingredients sits between Wind Waker/Sunshine (pattern and distance tricks, which translate to overlays and vertex alpha) and BotW/mobile (engine reflection on a glossy normal-mapped surface plus painted foam masks). The sources suggest combining them: engine sun highlight and sky reflection for the base shine, a pre-thresholded lace/sparkle overlay for character, foam placed by baked shore distance and by wave height in vertex colours.
- Everything that uses the depth buffer in the tutorials (shallow colour, shore foam, soft edges) has a baked-data equivalent when the seabed is static and known, which is what the mobile developers do.
- Foam that truly rides waves (generated at crests, advected, decaying) is absent from every cheap example here; they tint crests by height or scroll a texture. Crest foam by vertex colour from wave height or steepness is the cheap equivalent.
- The repeated structural pattern is "detailed patch near the player over a simple far surface" (Wind Waker's tessellated plane under the boat, Sunshine's near mesh, Nimue's dense centre grid).

### Gaps
- Unsourced after searching: Raft, Super Mario Odyssey, Tears of the Kingdom, Sea of Stars' water, Honkai: Star Rail, Call of Duty: Mobile, and the water specifics of Genshin, Sky and Wuthering Waves.
- Blocked primary/analysis pages worth a manual read: Nathan Gordon's Wind Waker analysis (Medium), Warby's Polycount thread, Matt Nava's GDC 2017 talk video, Simon Trümpler's RiME water talk and downloadable material, John Edwards' Journey sand talk, the Unity Open Day mobile water PDF.
- Few sources state scroll speeds, texture sizes or colours numerically; the ones that do are listed above (Roystan, Catlike Coding, the Wind Waker recreations, Sunshine's alpha-test band).
