# Splashes, breaches, dives and floating objects: game references and VFX techniques

Researched 2026-10-30. Each finding is tagged so the writer can tell evidence types apart:
**[Dev]** a developer describing their own shipped work (documented practice) · **[Doc]** engine or tool documentation · **[Analysis]** a third-party artist's reading of a shipped game (observed, partly guessed) · **[Guide]** previews, guides, player videos (observed behaviour, not technique) · **[Press]** secondary reporting · **[Opinion]** forum advice, tutorials, rules of thumb · **[Adjacent]** evidence from a neighbouring field.

## Which games have memorable breaches, dives and splashes?

### Takeaway
Breaches in big-game references are usually built as **gameplay events**: a telegraph, then a large, short splash, then a lingering marker. Examples are AC4's whale breach attacks, Sea of Thieves' Megalodon "Breach Points" beacons and Maneater's lunge-breach. I found **no developer breakdown of how any of these splashes were made**. They work as visual references (video URLs below), not as documented technique.

### Cited Findings
**Assassin's Creed IV: Black Flag (2013): harpooning whales and sharks**
- [Guide] In the harpooning side activity Edward can harpoon a hammerhead, a great white and a humpback whale. Visual reference: [Harpooning Sharks and Whales – AC4 gameplay (YouTube)](https://www.youtube.com/watch?v=QzHq5aWDNd4); humpback: [YouTube](https://www.youtube.com/watch?v=SA7TJ8Y9bDQ); rare White Whale: [YouTube](https://www.youtube.com/watch?v=IQBSb5oQJ5Y).
- [Press] In the 2013 reveal, a humpback whale breaching marked a harpooning spot, so the breach itself told players "an activity is here". — [GamingTrend preview, 2013](https://gamingtrend.com/2013/06/17/assassins-creed-iv-black-flag-gameplay-demonstration-puts-the-jolly-in-roger)
- [Guide] 2026 guides for a version titled *Black Flag Resynced* say the whale's frontal breach is one of its deadliest attacks, and a fully charged harpoon to the chest or jaw interrupts it. They also say that after the rope breaks the animal dives, then swims back up to attack. The breach and dive are telegraphed attack phases. — [Vulkk harpooning guide, 2026-07-25](https://vulkk.com/2026/07/25/harpooning-guide-for-assassins-creed-black-flag-resynced-mechanics-upgrades-locations/); [PixelNitro White Whale guide](https://pixelnitro.com/?p=10726). *Caveat: I did not verify that version's release details, and its mechanics may differ from the 2013 original.*

**Sea of Thieves: Megalodon, Kraken**
- [Guide] Megalodon hunt voyages use **"Breach Points"**: places where the Megalodon recently breached the surface, each marked by a giant pink beacon in the sky. A breach becomes a long-range world marker. — [RareThief Megalodon hunt guide](https://rarethief.com/sea-of-thieves-a-trackers-megalodon-hunt-voyage-guide)
- [Guide] The Megalodon arrived in The Hungering Deep update. Visual references: [Megalodon fight and Kraken kill – Hungering Deep (YouTube)](https://www.youtube.com/watch?v=VsroLWWxG3s); [Kraken and Megalodon at the same time (YouTube)](https://www.youtube.com/watch?v=TxggbHPfYiE); [Barnacled Dread Megalodon world event (YouTube)](https://www.youtube.com/watch?v=JsgCv9z_c-Y); [Kraken fight guide 2024 (YouTube)](https://www.youtube.com/watch?v=0ofaZXR6Jiw).
- The search for a Rare talk or interview on Sea of Thieves splash or breach VFX found nothing. It surfaced film VFX for *The Meg* instead (see below).

**Maneater (2020): a player shark breaching**
- [Press] Breaching lets the shark dodge obstacles or crash down onto enemies. — [Tom's Guide E3 2019 hands-on](https://www.tomsguide.com/us/maneater-game-hands-on-e3-2019,news-30343.html)
- [Guide] Players get more height by diving deeper and swimming up while holding dash, then pressing jump at the peak of the lunge. Breach height is earned through a run-up from depth. — [Twinfinite](https://twinfinite.net/guides/maneater-jump-higher/); in the tutorial, lunge and jump-mid-breach are separate buttons — [Ludo.guide](https://www.ludo.guide/guide/maneater/prologue-surf-and-turf-crawfish-bay-aka-tutorial)
- [Press] The launch trailer shows the shark leaping out of the water to grab people. — [Dread Central](https://www.dreadcentral.com/news/476504/maneater-launch-trailer-has-gruesome-shark-combat-and-probably-not-realistic-shark-powers-2/)

**Subnautica: Reaper Leviathan**
- [Guide] A clip shows a Reaper leaping out of the water, but it came from a stream of the *Death Run* mod, and the uploader says they had never seen a Reaper jump before. Breaching is not a base-game signature. The Reaper's memorable moments are sudden appearances under water ("jumpscare" clips). — [Reaper leap, YouTube Short](https://www.youtube.com/shorts/04zAoMs05_w); [Reaper jumpscare (YouTube)](https://www.youtube.com/watch?v=rhlWCILDS_4)

**Raft: shark plus floating debris**
- [Guide] The core loop is throwing a hook to pull in drifting debris (wood, plastic, leaves) while a shark attacks the raft. — [Steam page](https://store.steampowered.com/app/648800/Raft/); [Raft wiki](https://raft.fandom.com/)
- [Guide] One guide says the shark only ever attacks the edges of the raft. — [TechRaptor Raft guide hub](https://Techraptor.net/gaming/guides/raft-guides-guide-hub) *(single source)*

**Roblox references**
- [Doc] SharkBite 2's official listing describes boat survival in which one player is a shark that eats boats and the others fight it. I found no source describing its jump or splash effects. — [Roblox game page](https://www.roblox.com/games/8908228901/sharkbite-2)
- [Guide] Fisch: guides tell players to watch the bobber dip or the line tug as the bite cue. A "!" prompt and a sound then start the reeling minigame. — [Sportskeeda beginner's guide](https://www.sportskeeda.com/roblox-news/roblox-fisch-a-beginner-s-guide); [SuperCheats tips](https://www.supercheats.com/fisch-codes-tips) *(guide-level sources; the search tool did not show which page held which detail)*

**Fishing bobbers elsewhere**
- [Guide] Red Dead Redemption 2: the bobber floats on the surface, and a bite shows as the bobber being pulled under. — [GTABase fishing guide](https://gtabase.com/red-dead-redemption-2/guides/red-dead-redemption-2-fishing-guide-how-to-fish-bait-and-fishing-tips); [GameSpot fishing guide](https://www.gamespot.com/articles/red-dead-2-fishing-guide-how-to-fish-tips-for-catc/1100-6462779)

**Film reference (offline, not real-time)**
- [Dev] *The Meg* (2018): the megalodon makes large crashing impacts on the water surface that throw spray and wakes. Sony Pictures Imageworks used Houdini for the splash work. — [SideFX: The Meg, Sony Imageworks](https://www.sidefx.com/community/the-meg-sony-imageworks/)

### Inferences
- The strongest pattern in these references is that the **breach is a telegraphed event with a readable aftermath**. AC4 whales breach as an attack wind-up and as an activity marker. Sea of Thieves leaves a sky beacon at a breach site. Maneater rewards a deep run-up with height. For a shark game, a breach can carry gameplay information (where a big shark is, where an event is happening), not only spectacle.
- Mapped onto Roblox, the useful lesson is the **structure**: telegraph → big short splash → low-cost lingering marker (foam patch or ring). That fits a pooled-particle splash rig. It does not need the AAA mesh and refraction work those games presumably use.
- Fishing references (Fisch, RDR2) use **a small floating object plunging under** as their clearest cue. Even small objects on water read best through one sharp vertical event, not continuous detail.

### Gaps
- No developer breakdown or talk was found for the splash or breach VFX of AC4, Sea of Thieves, Subnautica, Maneater, SharkBite 2 or Fisch. Technique claims about these games would be guesses.
- Not researched in the time available: ABZÛ, Endless Ocean (Luminous), Monster Hunter water monsters, Zelda: Tears of the Kingdom, Stranded Deep, and Subnautica's Sea Emperor. No sourced claims can be made about them here.
- A source claimed the Raft shark attacks about every five minutes. It was single-source and unverified, so it is left out.
- Hungry Shark was deliberately not researched (originality rule D14). It is the closest mobile genre reference, so its splashes would be the most direct phone-readability comparison, but copying its look is off-limits.

## How do VFX artists author splashes?

### Takeaway
Stylized, documented practice has moved toward **mesh-first splashes**. A shaped mesh body is animated with scale and noise dissolve, then dressed with a few billboard particles: drops, spray, ripples and foam. Simulated flipbooks (Houdini FLIP, LiquiGen, Niagara or Blender bakes) are the realistic route. On Roblox the shader tricks (dissolve, refraction, normal maps, soft particles) do not carry over. The layer structure and timing do. Roblox flipbooks are capped at 8×8 frames on a 1024² texture (Custom layouts in beta) and **are switched off automatically on low-memory phones**.

### Cited Findings
**Mesh-first stylized splashes (documented practice)**
- [Dev] *Trifox* (Glowfish Interactive, Emiel De Paepe, 2020-03-06), a player-into-water splash in a flat-coloured, low-poly style. It was deliberately exaggerated, with large shapes and no fine spray, and built from five layers ([Trifox blog "Splash!"](https://www.trifox-game.com/splash/)):
  1. An upward water body: a shaped cone, plus a foam-patch mesh and foam rings extruded from the cone. Each mesh scales up and back down over its lifetime, with **low colour variation so the silhouette carries the effect**.
  2. A radial water body: an outward cone that grows over time, with panning wave textures whose bottom part is left empty so the water seems to grow and recede. Dissolve clips the edges, and a vertex-colour gradient makes the centre dissolve first. A Y-scaled duplicate grounds it on the surface.
  3. Foam spray: billboards with upward velocity and gravity that stretch and squash as they fall.
  4. Ripples: growing billboards with soft-edged masks, with the clip offset shifted over time so they appear to break up.
  5. Water drops: billboards stretched along their direction of motion, some rising and some following the cone.
  - Dissolve is world-space Perlin noise whose clip amount rises over time. The author chose geometry because particles and flipbooks "would look flat", and found that for a small studio mesh-plus-shader animation is faster than simulating and baking flipbooks. Combining effects into fewer meshes also cuts emitter count. **No lifetimes, particle counts or texture sizes are given.**
- [Analysis] *Star Wars Jedi: Fallen Order*, the jump-into-water splash, analysed by Simon Trümpler on 2023-05-22. By his estimate (eyeballed) about 95% of the splash is mesh. The main body is mesh particles with a refraction shader based on scene colour, and **meshes avoid wasted overdraw, at the cost of more vertices**. Classic particles appear only for small drops, using a sheet of bubble-like shapes. The body uses a refractive flipbook shared with the AT-AT impact. **Huge splashes (the AT-AT impact) use standard particles**, which Trümpler thinks is because detailed geometry at that scale would cost too much. The splash appears to have a re-trigger cooldown. — [simonschreibt.de, "Jedi: Fallen Order – Splishy Splashy"](https://simonschreibt.de/gat/jedi-fallen-order-splishy-splashy/)
- [Dev] *RiME* (Tequila Works). Simon Trümpler's Unreal Fest Europe 2018 talk covers stylized fire, smoke and water (cascades, ripples) and extends his 2017 talk with RiME's water materials. — [Unreal Engine event page](https://www.unrealengine.com/events/unreal-fest-europe-2018/stylized-vfx-in-rime); [talk video (YouTube)](https://youtu.be/4FIDBeF_4SI); [80.lv write-up](https://80.lv/articles/rime-breaking-down-the-stylized-water/)
- [Opinion] VFX educator VinceVFX (2025) posted a Unity water-splash lesson built "with the use of meshes and very few flipbook particles". — [X post](https://x.com/VinceWedde/status/1923789498145734770)
- [Dev] A stylized Godot water-shield effect uses just four meshes and no particle system. — [80.lv](https://80.lv/articles/cool-water-shield-vfx-made-with-godot-engine)

**Simulation → flipbook, VAT or mesh**
- [Opinion] Real Time VFX forum, July 2023: stylized splashes are often hand-drawn or faked with a masked-dissolve shader, and realistic ones use meshes with a water shader that also dissolve. Houdini is popular because, once set up, it can produce many textures by tweaking parameters, can be automated, and can make VATs. Blender and the UE5 Niagara Flipbook Baker also work, and hand-painting gives the most control over shape. Whether EmberGen (a smoke and fire tool) can make water splashes went unanswered. — [RTVFX "How to create a water splash flipbook?"](https://realtimevfx.com/t/how-to-create-a-water-splash-flipbook/23750)
- [Opinion/tutorial] Andreas Glad's "VAT Paintsplat" builds a FLIP splash, bakes it to a vertex animation texture, and adds a decal from a baked splat. It was built in Houdini 16.5, and commenters report breakage in newer versions. — [SideFX tutorial](https://www.sidefx.com/tutorials/vat-paintsplat-houdini-for-games/). SideFX also hosts "Splashmesh | Houdini for Games" for exporting FLIP geometry as a splash mesh. — [SideFX](https://www.sidefx.com/ja/tutorials/splashmesh-houdini-for-games/) *(details from the search summary only)*
- [Press] For scale: an offline-quality FLIP splash tutorial (Houdini 20.5 + Redshift) used "16 million points and 40 minutes of simulation time". That is the source simulation, not what ships. — [80.lv, 2025-03-31](https://80.lv/articles/tutorial-realistic-water-splash-effects-with-houdini-s-flip)
- [Press] **LiquiGen** (JangaFX's real-time liquid simulator, the liquid counterpart of EmberGen) reached 1.0 in mid-2025. It exports mesh flipbooks (FBX sequences), VAT, Alembic, image flipbooks and sequences, **normal maps and refraction maps**. Version 0.3 (public alpha, July 2024) moved to a PIC/FLIP solver and added surface tension "for more accurate liquid splashes". 1.0 added spray, foam and bubbles. It runs on Windows and Linux and has a 14-day trial. — [Digital Production, 2025-08-01](https://digitalproduction.com/2025/08/01/jangafx-unleashes-liquigen-1-0-liquids-meet-production-ready-polish/); [3DVF](https://3dvf.com/en/jangafx-launches-liquigen-real-time-liquid-simulation-at-your-fingertips/); [CG Channel, July 2024](https://www.cgchannel.com/?p=159768) *(secondary reporting; JangaFX's own release notes not checked)*

**Layer taxonomy**
- [Opinion] Foam, or "white water", is often a general name for three parts: splash, surface foam and bubbles. — [80.lv, Niagara Fluids](https://80.lv/articles/working-with-niagara-fluids-to-create-water-simulations)
- [Dev] One layered water effect adds foam layers where water mixes most with air and packs the separate layers into one RGBA map. — [80.lv, Avatar-inspired layered water](https://80.lv/articles/making-layered-water-vfx-inspired-by-avatar-the-last-airbender)
- [Doc] Commercial packs split splashes into separate "Water Ground Splashes" and "Water Main Splashes" categories, which is how they are layered in practice. — [Vefects Flipbook VFX (itch.io)](https://vefects.itch.io/flipbook-vfx-unity). Other sprite-sheet packs exist, with Roblox licensing unchecked: [Taproot Water & Splash Vol. 1](https://taproot-solutions-llc.itch.io/water-splash-vfx-vol1), [Seamproof Water and Splash pack](https://seamproof.itch.io/water-splash-vfx).

**Flipbook economics and timing**
- [Opinion] The cost of a sprite sheet comes down almost entirely to texture size. Fewer large frames and more small frames are a trade-off, and offsetting each particle's start frame and adding small variations help against repetition, "but rarely enough". — [RTVFX "Sprite sheet length vs cost?"](https://realtimevfx.com/t/sprite-sheet-length-vs-cost/1595)
- [Opinion/tutorial] Make the particle lifetime slightly longer than the animation so the last frame is not clipped (e.g. about 1.066 s for a 1 s sheet). — [Hology flipbook tutorial](https://docs.hology.app/visual-effects/flipbook-tutorial)
- [Opinion] Timing structure: every effect has anticipation, impact and dissipation. Value and saturation peak at the impact, early in the effect's life. Dissipation is dimmer, lower in contrast and opacity, and short. Timing is dynamic (non-linear), not linear. — [VFX Apprentice summary of the League of Legends VFX style guide](https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips); [gdad.wiki summary of the same guide](https://gdad.wiki/wiki/sources/source-lol-vfx-style-guide) *(second-hand summaries of an internal Riot document)*
- [Dev] Colour in *Trifox*: low variation in the core body, and several colours with different panning speeds and dissolve thresholds in the radial body to suggest wave direction. — [Trifox blog](https://www.trifox-game.com/splash/)

**Roblox engine constraints (what can transfer)**
- [Doc] `FlipbookLayout`: None, Grid2x2 (4 frames), Grid4x4 (16), Grid8x8 (64), Custom. Leave transparent spacing between frames because mip filtering bleeds neighbours. `FlipbookFramerate` has a maximum of 30 fps. — [Roblox particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)
- [Doc] **"clients automatically deactivate flipbooks when they are low on memory, which is likely for older mobile phones."** Flipbooks and other custom textures cost memory, and reusing textures costs less than unique ones. — [Roblox particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)
- [Doc] Other properties that matter for splashes: Rate is up to 400/s, or 100/s on mobile. More layers of transparent effects cost more GPU, and particle size drives fill-rate. LightEmission blends from 0 (normal) to 1 (additive). Squash stretches particles into streaks. Orientation can be VelocityParallel or VelocityPerpendicular (flat). ZOffset moves the render position without changing screen size. — [Roblox particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)
- [Doc] Flipbook modes, from the 2022 beta announcement: **OneShot plays the sheet once over the particle's lifetime**, ignoring FlipbookFramerate (a 4 s particle on 8×8 runs at 16 fps). PingPong plays forward then back. Random plays frames in random order with blending. Framerate 0 plus FlipbookStartRandom picks one static frame per particle. With an 8×8 grid on a 1024² sheet each frame is 128×128 px; 4×4 gives 256 px and 2×2 gives 512 px. Community members called animated emitters "memory hogs". — [DevForum beta post, 2022-03-18](https://devforum.roblox.com/t/animated-particles-with-the-particle-flipbooks-beta/1718023)
- [Doc] The 2022 release allowed any square power-of-two texture from 8×8 to 1024×1024 for "more control over the memory footprint". — [DevForum release post, 2022-10-21](https://devforum.roblox.com/t/particles%E2%80%99-flipbook-release/2029388)
- [Doc] **Custom flipbook layouts** (Client Beta, 2025-10-13): `FlipbookSizeX` and `FlipbookSizeY` (1–64 each) allow non-square grids and drop the old square-texture requirement. The example is a 4096×4096 sheet of 32×8 frames at 128×512 px, and Roblox says it is "moving towards supporting larger texture sizes". The stated goal is better texture-memory packing. — [DevForum announcement](https://devforum.roblox.com/t/client-beta-optimize-your-particle-animations-with-custom-flipbook-layouts/4005128). *Conflict: this post lists the old square sizes as 256/512/1024, while the 2022 release says 8×8–1024.*
- None of the four Roblox sources mentions normal maps, depth-fade (soft) particles or shader-driven dissolve for ParticleEmitters (absence in the pages read, not an explicit statement).

### Inferences
- **What transfers to Roblox (documented practice → engine):**
  - *Layer structure transfers fully.* Body, drops, spray and mist, flat ring and ripple, and lingering foam (Trifox, Niagara taxonomy) map onto pooled ParticleEmitters plus, for big breaches, an optional pooled MeshPart body. This matches the six-emitter rig already proposed in [wiki/systems/water.md](../../wiki/systems/water.md).
  - *Mesh-first bodies partly transfer.* Roblox can scale and fade a MeshPart, but it has no custom shader for noise dissolve, panning UVs or refraction. The Trifox and Jedi look must be approximated: scale up then down, Transparency fades, and possibly 2–4 pre-shaped mesh "stages" swapped in sequence. That is a hand-made version of the "mesh flipbook" LiquiGen exports, with each stage costing a mesh asset. Jedi's finding that meshes save overdraw still applies to Roblox's fill-rate warning.
  - *Simulated flipbooks transfer with limits.* At 1024² an 8×8 sheet gives 128 px frames. Because OneShot spreads frames over the lifetime, a sub-second splash with 64 frames plays faster than the eye needs on a phone. A 4×4 sheet (16 frames at 256 px) is probably the better fit for short splashes (my inference, not measured).
  - *Normal-mapped and soft-particle techniques do not transfer.* Lighting must be painted into the texture, and sprites should be kept from visibly slicing the water plane: flat VelocityPerpendicular foam, small vertical sprites, ZOffset.
  - *Shared textures.* Author splash textures in white or grayscale and tint them per layer with the emitter's Color sequence. One upload can then serve water, foam and mist, in line with the docs' "reuse textures" memory advice. This is inference: I did not verify how Color tints a texture.
- **Flipbook-off fallback is a design requirement.** Since low-memory clients drop flipbooks automatically, the splash's silhouette must come from layers that do not need them: mesh bodies, or single-image particles. Flipbooks should add detail only.
- **One-sheet variety:** framerate 0 with FlipbookStartRandom gives many droplet and foam shapes from one sheet. It is still a flipbook feature, so it disappears with flipbooks on low-memory phones.

### Gaps
- No source gave concrete **frame counts, sheet resolutions or lifetimes for shipped splash flipbooks** (AAA or mobile). The numbers above are Roblox engine limits and forum rules of thumb, not measured industry norms.
- **What a ParticleEmitter shows when flipbooks are deactivated** (the whole sheet, the first frame, or nothing) is undocumented in the three Roblox sources read. It needs a test on a 2–3 GB phone. If it shows the whole 8×8 sheet, every flipbook layer would look broken on exactly the target devices.
- Whether Custom flipbook layouts left beta after October 2025, and whether uploads above 1024² are now accepted, was not verified.
- Soft particles and normal-mapped splash sprites: no splash-specific source (only LiquiGen's normal and refraction map export, and Jedi's refraction shader).
- RiME's splash and ripple specifics are in the talk video, which I did not watch, so they are not summarized here.
- The licensing of commercial splash sprite packs for upload to Roblox was not checked.

## How do floating objects bob convincingly, and stay in step with the waves?

### Takeaway
Documented practice: **sample the water height at several points on the object**, push each point toward the surface with a depth-scaled force, and add heavy, mostly vertical, damping. The water height must come from **the exact same wave function the renderer uses**, matched to the render mesh's resolution. A coarse mesh evaluated against a fine CPU function makes objects hover or sink visibly. For decorative props (buoys, barrels), engines offer a cheaper "match the surface height and normal" mode.

### Cited Findings
- [Dev] Jacques Kerner (Avalanche Studios, *Just Cause 3*), 2015-02-27 ([Game Developer](https://www.gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games)):
  - He cuts the hull mesh at the waterline and integrates hydrostatic pressure over the submerged triangles.
  - For expensive water (FFT), he samples the surface once on an evenly spaced "water patch" around the body and stores the plane equation of each triangle, which makes point projection fast.
  - Force must be applied at each triangle's true centre of application. Otherwise "the boat may tip on one side at rest, even on perfectly flat water."
  - Without damping the boat bobs like a spring. He recommends heavy speed-based damping, especially vertical.
  - Continuity matters: small height changes must not cause jumps in submerged area, or "the body would suddenly jump or sink in noticeable ways, ruining the overall effect."
  - The budget is under 1 ms per boat. Output triangles are bounded by 2× hull triangles, so memory is preallocated.
  - Spheres approximate hulls poorly and leave uneven buoyancy.
- [Doc] Crest (Unity ocean). `SimpleFloatingObject` matches an object's position and rotation to the surface height and normal, which suits small craft that don't need perfect floating, "or floating objects such as buoys, barrels". `BoatProbes` computes buoyancy forces at several `ForcePoints`, which is more accurate but costs more height queries. Crest exposes an efficient height-sampling API (`SampleHeightHelper`). — [Crest docs, Other Features (4.9)](https://crest.readthedocs.io/en/4.9/user/other-features.html); [Crest FAQ (4.20)](https://crest.readthedocs.io/en/4.20/user/faq.html)
- [Doc] Unreal's Buoyancy Component uses spheres ("pontoons") as a simple volume approximation, and pontoon properties control how they interact with the surface. — [Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-buoyancy-component-in-unreal-engine). [Opinion] One tutorial recommends about four pontoons for a boat for stability. — [yelzkizi.org](https://yelzkizi.org/water-simulation-in-unreal-engine/)
- [Opinion/dev blog] Steven Sell, "Buoyancy for Dummies" ([Vertex Fragment](https://www.vertexfragment.com/ramblings/buoyancy-for-dummies/)):
  - Samples are voxels, each wholly above or below water, with force `F = ρVg` per submerged voxel.
  - `depthScale = Clamp01(waveHeight − sampleY)` "reduces the magnitude of the force as we get closer to the surface and helps to reduce jitter."
  - Point-velocity damping keeps objects from "launching out of the water like a rocket".
  - Forces run in the fixed physics step.
  - **"your CPU-side wave calculations are the exact same as those on the GPU-side"**. If the water mesh is much lower resolution than the CPU function, objects float in mid-air, so the CPU query should interpolate at the mesh's step size.
  - Density guide: below 100 rides high like a beach ball, about 500 sits half-submerged, near 1000 mostly sinks.
- [Opinion] GPU material and CPU physics are separate, so use known formulas like Gerstner that both sides can evaluate. Ripples cannot be sampled back from a material. — [Unreal forum "Custom Buoyancy"](https://forums.unrealengine.com/t/custom-buoyancy/273894). The same advice appears in [Godot forum](https://forum.godotengine.org/t/how-do-i-create-buoyancy-for-a-water-shader/8490): run the same wave function on the CPU and apply force at multiple points, scaled by depth.
- [Dev/student] One UE5 ocean project recreates the material's wave generator in Blueprint with the same parameters so buoyancy matches, but calls the result imperfect. — [The Rookies project](https://www.therookies.co/projects/93679). Another experiment bakes wave height into a coarse grid that the CPU samples cheaply. — [cremuss, ArtStation](https://cremuss.artstation.com/projects/d0xXrX)
- [Opinion] A Roblox developer reports jitter from a custom buoyancy system. — [DevForum thread](https://devforum.roblox.com/t/problem-with-custom-water-buoyancy/4652477)
- [Doc, this project] The planned swell is a pure function `swellOffset(x, z, t)` in `src/shared/`, driven by server time, so every client draws the same swell. Gameplay treats the surface as the flat plane `SEA_LEVEL_Y`, and the drawn surface is a bone grid. — [wiki/systems/water.md](../../wiki/systems/water.md)

### Inferences
- **Transfers directly:** the project already has the key ingredient, a deterministic, shared wave function that clients can evaluate on the CPU. Floating props (debris, bobbers, food, loot) should call `swellOffset` themselves instead of reading the rendered mesh. Following Vertex Fragment's warning, they should **reproduce the bone grid's interpolation** (sample at bone spacing and interpolate the way the skinned tile deforms). Otherwise props drift visibly above or below the drawn surface between bones.
- For props that are visuals only, the Crest `SimpleFloatingObject` model fits better than physics. Take 3–4 height samples (bow, stern and sides, as with Unreal pontoons and Crest ForcePoints) to get height, pitch and roll, then **low-pass or critically damp** toward that target, following Kerner's heavy vertical damping and Vertex Fragment's depth scaling. That suits anchored, pooled meshes moved by CFrame in batches. The Roblox batching API (e.g. `WorldRoot:BulkMoveTo`) was not checked in this session.
- **Phase offsets come for free** when each prop samples the wave field at its own position. Identical props in one place still move in lockstep, so a small per-object random phase and amplitude on a secondary bob breaks the sync. This is the same idea as offsetting flipbook start frames. It is my inference; no source documents it for floating props.
- A per-prop "draft" (how deep it sits) can borrow Vertex Fragment's density bands: ride high, half-submerged, or barely afloat. That gives barrels, planks and bobbers distinct characters without physics.
- Debris thrown by a breach can fly a simple ballistic arc and then hand off to the bob model through the same damping, so it settles instead of snapping onto the surface.

### Gaps
- No published source describes how Raft, Stranded Deep, Fisch or Sea of Thieves move their floating debris, barrels or bobbers.
- No source documents random phase offsets for floating props specifically.
- No measured CPU cost was found for evaluating a sum-of-sines swell for many props on a phone. It needs measuring on a real device, per the project's performance rules.

## What makes a splash read on a small phone screen?

### Takeaway
The advice agrees across sources but is mostly opinion. Readability comes from a **bold, simple silhouette and value contrast** (bright foam against darker water), **front-loaded timing** (a bright impact early, then a short, dim, low-contrast dissipation) and **little fine detail**. On phones, overdraw from big transparent layers is the main cost, and Roblox switches flipbooks off on low-memory devices, so the read has to survive without them.

### Cited Findings
- [Dev] Riot's VFX team ranks gameplay readability above thematic goals when updating effects, and tries to reduce visual "busy-ness" from fine textures. — [League of Legends dev blog, behind the scenes of VFX updates](https://www.leagueoflegends.com/en-us/news/dev/dev-behind-the-scenes-of-vfx-updates/)
- [Opinion] From the League VFX style guide, as summarized: value and saturation peak at the impact, early. Dissipation is low in contrast and opacity, and a lingering fade hides silhouettes and hurts frame rates on weaker hardware. Keep linger time short. — [VFX Apprentice](https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips); [gdad.wiki](https://gdad.wiki/wiki/sources/source-lol-vfx-style-guide). Low-contrast dissipation is also recommended in [80.lv "VFX Staples: Shape, Color, and Motion"](https://80.lv/articles/vfx-staples-shape-color-and-motion) (an older article).
- [Dev] One studio (Sparkball) found a blink-out read more clearly than a standard fade for a stun-trap effect. — [VFX Apprentice, style guides](https://www.vfxapprentice.com/blog/creating-vfx-style-guides-for-games)
- [Opinion] A forum critique of a mobile effect: distinct, well-defined shapes "go a long way to increase the readability". Popping in and out is noticeable, so scale particles in and out over their lifetime instead. — Real Time VFX mobile threads: [7438](https://realtimevfx.com/t/unity-and-after-effects-for-mobile-game/7438/2), [2567](https://realtimevfx.com/t/mobile-games-vfx/2567) *(the search summary did not map each quote to a thread)*
- [Adjacent] Mobile character art: silhouette matters more than small detail on phones. Check textures in grayscale, and tiny forms create clutter on a phone screen. — [Creative Bloq](https://www.creativebloq.com/3d/how-to-build-quality-3d-characters-within-the-constraints-of-mobile-game-fidelity)
- [Adjacent] Motion design: elements with a strong, easily identified silhouette take fewer cognitive resources to recognise in motion. Exaggerate simple motions. — [WireSpring](https://www.wirespring.com/30-legacy-blog-digital-signage-insider/661-making-great-digital-signage-content-motion-silhouettes-and-animation). Phones are often used in poor light, so foregrounds need strong contrast. — [W3C mobile best practice](https://www.w3.org/2005/MWI/BPWG/techs/MakingForegroundReadable.html)
- [Press] Wild Rift (League on mobile) makes minions glow when they can be last-hit, to compensate for the smaller screen: an extra glow cue instead of subtle detail. — [RiftFeed](https://riftfeed.gg/more/10-things-wild-rift-does-better-than-lol) or [Pocket Gamer review](https://ee.pocketgamer.com/articles/084128/league-of-legends-wild-rift-review-better-start-reading-those-skill-descriptions/) *(the search tool did not say which of the two)*
- [Guide] Sea of Thieves marks recent Megalodon breaches with a giant sky beacon, a deliberate long-range read of a breach. — [RareThief](https://rarethief.com/sea-of-thieves-a-trackers-megalodon-hunt-voyage-guide)
- [Doc] Cost side on Roblox: more layers of transparent effects cost more GPU, particle size drives fill-rate, Rate is capped at 100/s on mobile, low-memory clients deactivate flipbooks, and effects should be tested at the lowest and highest quality levels. — [Roblox particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)
- [Analysis] Mesh splash bodies avoid the wasted overdraw of many layered sprites. — [simonschreibt.de, Jedi: Fallen Order](https://simonschreibt.de/gat/jedi-fallen-order-splishy-splashy/). [Doc] Transparent pixels are a key contributor to overdraw on Android. — [Android developers, overdraw](https://developer.android.com/topic/performance/rendering/overdraw). [Opinion] Tighter-fitting sprite geometry and killing particles below an alpha threshold reduce overdraw. — [RTVFX VFX optimization](https://realtimevfx.com/t/vfx-optimization/21313); a way to visualise overdraw hot spots: [Snap Lens Studio VFX optimization](https://developers.snap.com/lens-studio/features/graphics/particles/vfx-editor/vfx-graph-optimization)

### Inferences
These are my synthesis for the project, not sourced numbers:
- **Silhouette first:** one big, simple shape per splash (a crown or column for a breach, a flat ring for small entries) in near-white foam against the darker water. Low colour variation in the body, as Trifox does, and no fine spray, which disappears at phone size and costs overdraw.
- **Front-loaded timing:** brightest and most opaque in the first few frames, the body gone well under a second later, and only low-contrast foam lingering, as the LoL guide prescribes. Scale in rather than pop in. A short lifetime also limits overdraw.
- **Scale by importance, not by realism:** big breaches by big sharks can add a tall column and a ring that stay readable from far away (the Sea of Thieves beacon idea, toned down). Small entries rely on the ring and a few drops.
- **Must read with flipbooks off:** on the 2–3 GB target phones the silhouette has to come from non-flipbook layers. Check readability at the lowest Roblox quality level and on a real phone, as both the Roblox docs and the project's rules require.
- **Grayscale check:** preview splash screenshots in grayscale against both bright-day and dark water. If the foam does not separate by value, it will not separate on a dim phone outdoors.

### Gaps
- No primary source on splash readability **on phones specifically** (for example a mobile studio's VFX talk) was found. The guidance above comes from desktop MOBA practice, forum critiques and adjacent fields.
- No measured thresholds were found (minimum on-screen size in pixels, minimum duration, contrast ratio) for an effect to register on a small screen.
- Audio and camera shake also sell splashes but were not researched.
