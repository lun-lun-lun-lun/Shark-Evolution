# Water-racing, jet-ski and boat games: how craft ride on, bounce off and cut through water

Researched 2026-10-30 for the Shark Evolution water design. The scope is games where a vehicle skims, planes, jumps and lands on water, and how the water answers: bow spray, rooster tails, wakes, hull slap, bounce, buoyancy feel, foam trails and landing splashes. The sibling set `research_notes/Game water visuals and techniques/` already covers ocean rendering, Sea of Thieves, the Assassin's Creed III/Black Flag oceans, Uncharted, Kelvin-wake geometry and Roblox wake tools. This file cross-references those notes instead of repeating them.

Labels on each finding:
- **[Doc]**: the developer's own account of what they built (postmortem, interview, talk, shipped data file).
- **[Doc-2H]**: documented practice reported second-hand, by a journalist or analyst describing the developer's method.
- **[Opinion]**: a judgement by a critic, player or developer (praise, criticism, preference).
- **[Marketing]**: publisher or store copy.
- **(snippet)**: seen only in a search-result summary. The page itself was not opened or refused access, so treat it as lower confidence.
- **[Roblox: yes / partial / no]** (Inferences only): whether the technique can be built from Roblox particles (including flipbooks), Trails, Beams, pooled meshes and skinned-mesh bones, with no custom shaders and no render-to-texture.

Quotations are kept to one. Everything else is paraphrased from the cited page.

## 1. Which games are praised for water feel, and for what?

### Takeaway
Wave Race 64 (1996) and Wave Race: Blue Storm (2001) are still the reference that critics, Digital Foundry and other developers point to. Their water shoves the craft around and changes how you race. Vector Unit's Hydro Thunder Hurricane (2010) and the Riptide GP series (2011–2016, with a 10th-anniversary retrospective in July 2026) are the best-documented praised examples, and the only well-documented ones that run on phones. Splashdown (2001) is remembered for how the craft meets the water more than for its waves. Aqua Moto Racing Utopia is the cautionary case: critics called its water physics chaotic.

### Cited Findings

#### Wave Race 64 and Wave Race: Blue Storm (Nintendo EAD; Nintendo Software Technology)
- [Opinion] Digital Foundry's DF Retro "H2O" episode on the history of water rendering features Wave Race 64. Known from the video title only; I did not watch it. — [YouTube, DF Retro H2O](https://www.youtube.com/watch?v=V4MMlKhJfGI)
- [Opinion] A write-up of the DF series says presenter John Linneman called Wave Race 64 one of the first games to build a full 3D water simulation with hardware acceleration (snippet). The snippet's "GPU" wording is loose, since the N64's RCP was not a GPU in the modern sense. — [Nintendo Reporters](https://www.nintendoreporters.com/en/news/general/digital-foundry-retro-water-rendering-games/)
- [Opinion] A 2024 DF retro, summarised by GoNintendo, says developers still study the water in Wave Race 64 and Super Mario Sunshine. This comes from the sibling notes (`game_case_studies.md`) and I did not re-open it. — [GoNintendo, 2024-04-21](https://www.gonintendo.com/contents/34606-digital-foundry-looks-back-at-water-rendering-tech-in-classic-games)
- [Opinion, developer] The studio behind Wave Break posted on X in 2020 that it had researched Wave Race 64 heavily as its water-physics reference. It still rated Wave Race among the best-feeling water physics ever and called it cleverly made (paraphrase; snippet). Wave Break is Funktronic Labs' boat-skating game with simulated water, where jumping off waves and diving is how you move. — [X, @wavebreakgame](https://x.com/wavebreakgame/status/1256989689975697410?lang=en); context: [GeekTyrant interview](https://geektyrant.com/news/interview-with-kalin-about-new-skateboating-game-wave-break)
- [Opinion] Reviews treat the waves as gameplay rather than decoration. A badly met swell knocks the jet ski off line, while a well-timed one launches it over a rival. Shifting the rider's weight helps on hard landings, and harder difficulties change the sea state each race (snippet). — [New Player Ready review](https://newplayerready.co.uk/wave-race-64-review-the-racing-game-that-made-water-physics-matter/); [Nintendo Life review](https://www.nintendolife.com/reviews/n64/wave-race-64)
- [Doc-2H] Origins, from Wikipedia citing Retro Gamer (snippet). The wave programming grew out of a programmer's tech demo on the N64's Silicon Graphics-derived hardware. Jet skis replaced the planned boats because Miyamoto wanted the game to stand apart from rivals, and Rare's Tim Stamper suggested them. — [Wikipedia, Wave Race 64](https://en.wikipedia.org/wiki/Wave_Race_64)
- [Opinion] Blue Storm won GameSpot's Best In-Game Water award in its Best and Worst of 2001 and was praised for its water, weather and physics (snippet). — [Wikipedia, Wave Race: Blue Storm](https://en.wikipedia.org/wiki/Wave_Race:_Blue_Storm)
- [Opinion] GameSpot's preview said Blue Storm improved its weather and wave effects far more than its models. It added that the more realistic wave behaviour makes the controls harder to learn (snippet). — [GameSpot preview](https://www.gamespot.com/articles/wave-race-blue-storm-preview/1100-2814395/)

#### Hydro Thunder Hurricane and Riptide GP (Vector Unit)
- [Doc] Matt Small's July 2026 retrospective calls dynamic water racing the heart of the Riptide series and says Renegade's water was the studio's best so far. In it, a race can turn on reading a wave or the wake of the rider ahead, and the team put substantial work into splash and foam effects. — [Vector Unit, "A Decade of Renegade", 2026-07-23](https://www.vectorunit.com/blog-posts/2026/7/rgpr)
- [Doc] For Hydro Thunder Hurricane, Small says the team set out to push dynamic interaction with the water and built gameplay around it. He says the studio loves water's unpredictability, and that with the controls tuned right, jumping and slicing through waves simply feels good. — [J2Games reprint of a 2012 interview with Matt Small](https://j2games.com/blogs/news/making-waves-vector-unit-s-matt-small-on-hydro-thunder-hurricane)
- [Opinion] TouchArcade's review of the first Riptide GP rated its water physics among the best on the platform, with the caveat that they needed then-new hardware (snippet). — [TouchArcade, 2011-10-31](https://toucharcade.com/2011/10/31/riptide-gp-review-wipeout-on-water/)
- [Marketing] Renegade's announcement and store pages headline dynamic water physics and big spray effects (snippet). — [Steam](https://store.steampowered.com/app/443860/Riptide_GP_Renegade/); [Vector Unit announcement, 2015](https://www.vectorunit.com/blog-posts/2015/8/13/announcing-riptide-gp-renegade)

#### Splashdown (Rainbow Studios, 2001) and the Dreamcast jet-ski racers
- [Opinion] GameSpot's Xbox review said the wave runner's interaction with the water was well done but faulted the lack of real wave dynamics. The PS2 version scored 84 on Metacritic (both snippets). — [GameSpot review](https://www.gamespot.com/xbox/driving/splashdown/review.html); [Wikipedia, Splashdown](https://en.wikipedia.org/wiki/Splashdown_(video_game))
- [Marketing] Infogrames' 2001 press release claimed hydrodynamic water with dynamic wakes, rolling waves and turbulence, and cited an E3 award for most technologically impressive game (snippet). — [press release archive](https://morguefile.wiki/wiki/Press_Release:_Splashdown:_Most_Technologically_Impressive_Game_of_Last_E3_and_Runner-Up)
- [Opinion, players] Commenters on a Surf Rocket Racers retrospective (January 2021) compared it with the Japanese original, Power Jet Racing 2001. They said the original felt wetter because its jet-ski splash was bigger and it showed real bow spray coming off the hull, while the Western release toned the spray down. One also said the Japanese version ran faster. The article itself praises water that reacts unpredictably and changes from venue to venue. — [Dreamcast Junkyard, James Harvey](https://www.thedreamcastjunkyard.co.uk/2021/01/retrospective-surf-rocket-racers.html)

#### Ships (cross-reference)
- Sea of Thieves and Assassin's Creed IV: Black Flag are the critics' benchmarks for sailing water. The praise is collected in the sibling `game_case_studies.md`, section 1. Even so, players on the Sea of Thieves forum asked for more physical foam and wake response from ships (player request; snippet). — [Sea of Thieves forum](https://www.seaofthieves.com/community/forums/topic/61516/physical-reaction-of-the-sea-like-foam-and-waves)

#### Counterexample: Aqua Moto Racing Utopia (Zordix; the series began on iOS and 3DS)
- [Opinion] Critics split on it (all snippets):
  - Nintendo Life compared riding it to a bucking bronco.
  - Cubed3's preview said the physics sometimes threw riders off at odd angles.
  - Super Phillip Central liked the wave physics.
  - The OpenCritic average is 55.
  — [Nintendo Life](https://www.nintendolife.com/reviews/nintendo-switch/aqua_moto_racing_utopia); [Cubed3 preview](https://cubed3.com/preview/599/1/aqua-moto-racing-utopia-pc.html); [Super Phillip Central](https://superphillipcentral.com/2016/12/aqua-moto-racing-utopia-ps4-pc-review.html); [OpenCritic](https://opencritic.com/game/3652/aqua-moto-racing-utopia)

#### Video references (titles from search results; I have not watched them)
- Wave Race 64: [longplay](https://www.youtube.com/watch?v=mtIlLh4Lq6k), [1080p 60 fps longplay](https://www.youtube.com/watch?v=lj6SQa2fDSE)
- Wave Race: Blue Storm: [4K 60 fps](https://www.youtube.com/watch?v=hy_vwPlPeQc), [GameCube HD](https://www.youtube.com/watch?v=gpsoiXGsMYI)
- Hydro Thunder Hurricane: [Xbox 360](https://www.youtube.com/watch?v=hTNOCErRXWI), [four-player split screen](https://www.youtube.com/watch?v=OVCs2MRJNG0)
- Riptide GP: Renegade: [PC 60 fps](https://www.youtube.com/watch?v=6A5TEwOYeqc), [Android phone, Sky Mines track](https://www.youtube.com/watch?v=anbsA9p_u60), [iOS/Android](https://www.youtube.com/watch?v=ZUWTcESgb4Y)
- Splashdown: [PS2](https://www.youtube.com/watch?v=kBmOXRUbxQI). Splashdown: Rides Gone Wild: [PS2](https://www.youtube.com/watch?v=pBfFTPw7N6s)
- GTA V Seashark jet ski: [gameplay](https://www.youtube.com/watch?v=hi2K7192SiY)
- History of water rendering: [DF Retro H2O](https://www.youtube.com/watch?v=V4MMlKhJfGI)

### Inferences
- The praise in this genre clusters on one quality: the water pushes back. Wave Race, Hydro Thunder Hurricane and Riptide are praised because waves and other riders' wakes change the craft's path. Splashdown was praised for craft-water contact but criticised for static waves. Visual beauty comes second, and the exceptions (Sea of Thieves, Black Flag) are ship games.
- Spray size is a cheap lever with a large effect. Players noticed when the Western release of the Dreamcast game shrank its spray, and called it less wet.
- Unpredictability has to be tuned, not maximised. Vector Unit calls tuning the realistic sim into something fun and believable its secret ingredient and the hardest part (Q3). Aqua Moto shows what happens when chaotic physics reach players untuned.
- For sharks, the quality to carry over is responsive contact. When a shark crosses the surface, the spray and bounce should be readable and repeatable rather than realistic.

### Gaps
- I found no first-hand Nintendo account of how Wave Race 64's or Blue Storm's water was built. No Iwata Asks on it turned up, and the Retro Gamer making-of that Wikipedia cites was not available. The DF Retro video is the best secondary technical source, and I did not watch it.
- I found no praise sources or developer material within budget for Jet Moto, Just Cause 3/4 boats (their physics is covered in Q2), Far Cry boats, Forza Horizon water crossings or Raft.
- For GTA V boats and jet skis I found only gameplay video and data-file field names (Q2), with no Rockstar statement.
- I did not gather review scores for Hydro Thunder Hurricane.

## 2. How are the effects built (particle layers, trail meshes, decals, displacement, wave particles, wake textures)?

### Takeaway
Every documented game splits the job in two:
- **Physics.** The craft samples a cheap water surface at a few points: a low-poly hull's triangles, buoyancy spheres or depth probes. The surface itself is authored by hand, analytic, or a small simulation.
- **Visuals.** Nearly everything the player reads as interaction (wake, foam, bow spray, rooster tail, landing splash) is layered particles and textured strips or hull-hugging meshes, emitted per distance travelled, scaled by speed and thinned by an effects LOD.

Only the bigger console and PC games also displace the surface itself: Hydro Thunder Hurricane's emitted wake waves, Assassin's Creed's projected displacement mask and Sea of Thieves' deck-water simulation.

### Cited Findings

#### Hydro Thunder Hurricane and Riptide GP (Vector Unit; Xbox 360 2010, Android from 2011)
- [Doc] The fluid simulation was the first engine system to come online. It runs buoyancy and flow calculations on a low-poly "fluids hull" for each boat and fairly accurately models real boats:
  - V-shaped hulls rise out of the water under acceleration.
  - Catamaran pontoons stay laterally stable in turns.
  - Flat-bottomed hulls skim at speed.

  Bullet handled collisions and rigid bodies. — [Game Developer postmortem, Matt Small, 2010-10-27](https://www.gamedeveloper.com/design/postmortem-vector-unit-s-i-hydro-thunder-hurricane-i-)
- [Doc] The custom water system computes lift and drag for interactive objects such as hulls, and lets the game emit several kinds of wave into the water: wakes, whirlpools, deep-ocean waves and point waves. Every boat leaves a physical wake that boats behind it bounce over. Rendering used Fresnel reflections, ray-traced depth fog, procedural normal maps, depth-based foam and an adaptive LOD. — [J2Games reprint, Matt Small](https://j2games.com/blogs/news/making-waves-vector-unit-s-matt-small-on-hydro-thunder-hurricane)
- [Doc-2H] Avalanches and explosions on the tracks throw out large waves that toss the boats around (snippet). — [Wikipedia, Hydro Thunder Hurricane](https://en.wikipedia.org/wiki/Hydro_Thunder_Hurricane)
- [Doc] Riptide GP reused Hurricane's water, wave and Bullet physics code, which Ralf Knoesel ported to Android with little change. He then reworked the buoyancy and resistance calculations so the water felt softer while still handling realistically. — [Game Developer postmortem, Matt Small, 2011-09-08](https://www.gamedeveloper.com/design/postmortem-vector-unit-s-i-riptide-gp-i-)

#### Splashdown (Rainbow Studios)
- [Doc] Rainbow described the split in a GameSpot Q&A for the sequel. The water itself has essentially no physics: level builders and designers author the surface, the incoming waves and the downhill flow. What players feel comes from the watercraft, whose physics engine was based on the real dynamics of a Sea-Doo. This is from the search-result summary only, because the page returned HTTP 403. Rainbow also worked with Bombardier on tuned Sea-Doo physics, per a 2001 press release (snippet). — [GameSpot Q&A](https://www.gamespot.com/ps2/driving/splashdown2/preview_6029718.html)

#### Wave Race 64
- [Doc-2H, low confidence] A review says the waves come from equations that undulate the triangle mesh, which gives every wave a dynamic feel (snippet; not a developer source). — [New Player Ready](https://newplayerready.co.uk/wave-race-64-review-the-racing-game-that-made-water-physics-matter/)

#### Just Cause 3 boats (Avalanche Studios)
- [Doc] Buoyancy: a fast approximate test finds which of the hull mesh's triangles are under a height-field approximation of the water. Pressure is treated as constant over each submerged triangle, and the method stays stable even on fairly low-poly hulls (Part 1, summarised in Part 2). — [Game Developer, Jacques Kerner, "Water interaction model for boats in video games: Part 2", 2016-01-08](https://www.gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games-part-2)
- [Doc] Resistance forces, from the same article:
  - **Viscous drag**, from the ITTC 1957 correlation line. It acts mainly on triangles tangential to the motion and is far too weak to damp the boat by itself.
  - **Pressure drag**, normal to the hull. It is a deliberately simplified stand-in for wave and spray resistance and doubles as the planing force at speed.
  - **Slamming force**, a separate force for sudden water entry (Q3).
  - **Fake damping**, strong linear and angular damping scaled by the submerged fraction.

  Added mass was tried and dropped. Integration is forward Euler, and each force stays separate so it can be tuned on its own. — same source

#### Assassin's Creed III (Ubisoft; the basis for Black Flag's ships)
- [Doc-2H] Flotation comes from a few giant buoyancy spheres per side of the hull (four per side in one battle), which also give roll and rocking. Depth rods along the gunwale sense how high waves climb the hull and trigger bow waves and spray. Hull chunks blown off by cannon use a row of probes. Small debris (wood, sails, crew) uses a single probe that fires a splash when it hits the water. Drag comes from sample points along the hull. — [fxguide, Mike Seymour, 2012-12-11](https://www.fxguide.com/?p=38193)
- [Doc-2H] The stern wake had to be cheap, so it is a particle effect controlled by sustain, decay and density. The article's description of it is vague. — same source
- The sibling `reactive_water_physics.md` adds two second-hand claims: Assassin's Creed's probes measure entry speed to size the splashes, and a small projected displacement mask pushes the water down around hulls. — [Simon Schreibt, Black Flag water plane](https://simonschreibt.de/gat/black-flag-waterplane/)

#### Blood Stone (Bizarre Creations, 2010): speedboat chase and cruise ship
All four findings below come from one article, [CGW, Martin McEachern, 2010-11-19](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx), in which technical effects artist Nigel Middleman describes the work.
- [Doc-2H] **Speedboat wake.** The wake is quad particles oriented to the vertical axis, so they lie flat, scaled uniformly, with alpha fading over each particle's life. Several emitters vary the intensity:
  - The outer wake uses larger, longer-lived, more transparent particles.
  - The foam uses smaller, more intense particles.

  Particles are emitted per distance travelled rather than per unit of time. That made a much better-looking trail but needed many more particles. The team used several emitters to avoid too many large particles.
- [Doc-2H] **Spray.** Rotating soft sprites scale up and fade out, with several emitters adding volume.
- [Doc-2H] **Camera spray.** A full-screen droplet effect uses a small normal-map texture plus the colour buffer for refraction. Droplet speed follows camera speed, and a sphere around the speedboat controls how much spray fills the screen as the player closes in.
- [Doc-2H] **Cruise-ship wake: two meshes that hug the hull.**
  - The first is constant-width with a foam texture scrolling along U. Vertex alpha fades its rear, and the texture's alpha gives foamy edges.
  - The second is shorter and flares outward toward the stern to fake small waves. It scrolls two UV sets at different speeds, with vertex alpha fading the rear and sides.

  Bow spray is a point emitter of soft rotating particles, with depth fading where they pass through the hull. The rear wash is flat quads of mixed sizes from a wide, zero-height sphere emitter.

#### World of Warships (Wargaming)
- [Doc] Kirill Peskov, Wargaming's head of technology, describes the water and effects:
  - **Surface.** The old BigWorld water was replaced with a projected grid and new shaders.
  - **Particle layers.** Wakes and explosions on the water combine several particle types. Special deformation particles produce foam and the subsurface-scattering tint, and ordinary particles do the splashes.
  - **Textures and lighting.** Effects use animated texture atlases (flipbooks) and texture blends, and particles are lit to match the scene.
  - **Effects LOD.** With distance, it lowers particle counts, drops some of the effect's sub-systems and simplifies particle lighting.

  — [80.lv interview, 2017-06-13](https://80.lv/articles/the-tech-behind-world-of-warships)
- [Doc-2H, preliminary] A 2021 supertest dev blog said ship-wake generation was changed to make ships' interaction with the water more realistic (snippet). — [The Armored Patrol, 2021-06-26](https://thearmoredpatrol.com/2021/06/26/wows-st-visual-changes/)
- [Opinion, unofficial] A player cites a developer statement that ships bob visually but the bobbing does not move citadels or affect aiming (snippet). — [Steam discussion](https://steamcommunity.com/app/552990/discussions/0/3201496371575427444/)

#### GTA V boats and jet skis (Rockstar, RAGE): shipped data, not a talk
- [Doc, data] Each boat's `CBoatHandlingData` block in `handling.meta` holds about 30 tunables. The groups below are inferred from the field names:
  - **Buoyancy sample heights:** `fSampleTop`, `fSampleBottom`, `fSampleBottomTestCorrection`, `fDeepWaterSampleBuoyancyMult`.
  - **Sphere buoyancy:** `fKeelSphereSize`, `fDinghySphereBuoyConst`.
  - **Planing ("aquaplane"):** `fAquaplaneForce`, `fAquaplanePushWaterMult`, `fAquaplanePushWaterCap`, `fAquaplanePushWaterApply`.
  - **Bow lift:** `fProwRaiseMult`.
  - **Wave-hit audio:** `fWaveAudioMult`.
  - **Propulsion:** `fImpellerOffset`, `fImpellerForceMult`, `fRudderForce`.
  - **Resistance:** `fDragCoefficient`, `vecMoveResistance`, `vecTurnResistance`.
  - **Low-LOD buoyancy mode:** `fLowLodAngOffset`, `fLowLodDraughtOffset`.

  The wiki describes only four fields:
  - Two rudder offsets set where the propeller counts as submerged and where its force is applied.
  - `fLowLodAngOffset` is the angle a boat rests at on calm water, used to smooth switching into and out of the low-LOD buoyancy mode.

  — [GTAMods wiki, Handling.meta](https://gtamods.com/wiki/Handling.meta)
- A modded boat pack sets `fAquaplaneForce` to 3.6 (snippet). — [GTA5-Mods, Aquatic Vehicle Pack](https://www.gta5-mods.com/sv/vehicles/aquatic-vehicle)

#### Practitioner techniques (VFX community, stores, Roblox)
- [Doc, forum practice] In a July 2021 Real Time VFX forum thread about a boat-wake reference, replies gave several methods:
  - One artist explained the reference as a cone-like cylinder mesh with a panning texture.
  - Another suggested cone-shaped mesh particles spawned on both sides of the boat, with a vertex offset for a wavy edge and optional erosion.
  - The same artist suggested scaling the particles by the boat's speed and rotation, and adding UV distortion from a panning noise texture.

  — [Real Time VFX forum](https://realtimevfx.com/t/question-do-anyone-know-how-to-make-this-water-wake-effect/17491)
- [Doc, product] A commercial Unity boat-VFX pack splits the effect into rear, left and right wakes, side, front and rear foam, two front sprays and a rear spray, each sized per vessel. It warns that its flat 2D wakes only work on fairly flat water, because they intersect waves. — [RealtimeVFXStore, Boat VFX](https://realtimevfxstore.com/products/boat-vfx)
- [Doc, Roblox community] Two DevForum threads (both snippets):
  - A Roblox boat-chassis kit exposes the wake's Lifetime and its particle Size at full throttle, and notes that throttle is not directly proportional to boat speed.
  - Another thread, about a wake built from parts, reports overlapping parts and the system intermittently stopping.

  — [DevForum, Boat Chassis setup](https://devforum.roblox.com/t/boat-chassis-how-to-set-it-up/1393347); [DevForum, Help improving boat wake system](https://devforum.roblox.com/t/help-improving-boat-wake-system/573637)

#### Physical reference for spray
- A rooster tail is the fountain of water thrown up behind a fast boat, and a bigger tail means higher speed. — [Wikipedia, Rooster tail](https://en.wikipedia.org/wiki/Rooster_tail)
- On a personal watercraft, the rooster tail is a visibility spout fed by the jet pump, so its height follows the throttle (snippet). — [JetDrift](https://www.jetdrift.com/why-do-jet-skis-shoot-water-up/)

### Inferences

#### Transfer to sharks on Roblox

| Effect | Best documented precedent | Roblox build (untested unless noted) | Shark moment | Roblox fit |
|---|---|---|---|---|
| Foam wake (flat trail) | Blood Stone's flat quads emitted per distance, in an outer and an inner layer; AC3's cheap particle wake | A Trail between two fin attachments. Trails lay segments as the attachments move, so they are already distance-based. Shape it with `WidthScale` and `Transparency`. Alternatively, a ParticleEmitter with `Rate = 0` and `Orientation = VelocityPerpendicular` (lies flat when the velocity points up), calling `Emit(n)` with `n` from the distance moved this frame. Use two emitters: wide, faint and long-lived outer; narrow, brighter and short foam. | Skimming; dorsal fin cutting the surface | yes |
| Bow wave sheath (water climbing the snout or fin) | Blood Stone's hull meshes with scrolling UVs; RTVFX cone mesh with a panning texture | Two Beams from snout to flank with `TextureSpeed` scrolling a foam texture and `CurveSize` flaring them. Or a pooled cone MeshPart carrying a `Texture` whose `OffsetStudsV` a script scrolls, scaled with speed. | Boosting at the surface; fin slicing | yes |
| Bow spray | Blood Stone's point emitter of soft rotating sprites; AC3's gunwale probes; Unity front sprays | A ParticleEmitter at the snout or fin waterline. Rate and Speed are mapped from swim speed, RotSpeed is randomised, Size grows and Transparency fades. Use a 4×4 flipbook spray texture. | Boosting; hard turns | yes |
| Rooster tail | Real jet-ski physics (height follows throttle); Unity rear spray | A narrow cone pointing up and back from the tail. Speed and Rate scale with boost, `Acceleration` adds gravity, `Drag` slows it, and `Squash` stretches droplets. | Tail-beat boost while skimming | yes |
| Leap and re-entry splash | AC3's single-probe debris splash; Vector Unit's big-drop impacts | Pooled burst emitters fired with `Emit()`: a crown (`FacingCameraWorldUp` flipbook), droplets (fast, with gravity), a flat ring (`VelocityPerpendicular`, growing) and mist. Optionally add a pooled mesh crown. Size everything by entry speed. | Breach exit; leap re-entry | yes |
| Wake waves that move the water | Hydro Thunder's emitted wake and point waves; AC3's displacement mask; Sea of Thieves' deck simulation | Only through the planned bone-grid water: add a few analytic ripple sources per nearby shark to the ripple sum. No simulation and no render target. | Big sharks at the surface | partial |
| Camera spray | Blood Stone's full-screen droplets, driven by speed and proximity | Small droplet images in a ScreenGui, or an emitter just in front of the camera. Use it only for very close splashes and keep it brief. | Own breach close to the camera | partial (overdraw risk) |
| Effects LOD | World of Warships (fewer particles, fewer sub-systems, simpler lighting); GTA V's low-LOD buoyancy | Distance tiers per shark: near gets every layer, mid gets the Trail only, far gets nothing and runs no probes. | Remote sharks | yes |

- **Probes instead of hulls.** AC3's gunwale rods and debris probes map onto two to four points on the shark (snout, dorsal tip, tail). Each frame, test those points against the flat gameplay plane `y = SEA_LEVEL_Y`. A crossing, together with its vertical speed, sets the splash size, and the dorsal tip's depth below the plane sets the fin spray. This needs no mesh queries and keeps to the water page's rule that gameplay treats the surface as a plane.
- **Authored water, simulated craft.** Splashdown's split (designers author the water, the craft carries the physics) is the split the project already plans: a deterministic swell from server time drawn on each client, with each shark's own physics on top.
- **Particles on Roblox.** Distance-based emission ports directly: add the distance moved each frame to an accumulator and emit `floor(acc / spacing)` particles. World of Warships' flipbooks also port directly, because Roblox ParticleEmitters support flipbook layouts.
- **The Kelvin V.** The wake's V-shaped arms open at about 19.5° to the craft's path. A Trail-based way to build it is already worked out in the sibling `reactive_water_physics.md`, section 3.

### Gaps
- I found no public documentation of Rockstar's particle effects for boats (bow, wash, propeller, wake), only the handling field names.
- I found no source on how Wave Race 64 or Blue Storm built their spray and wakes.
- Vector Unit names splash, spray and foam as features but never says how they are built in Hydro Thunder Hurricane or Riptide.
- Sea of Thieves' SIGGRAPH 2018 talk covers foam around objects and deck water, but not a dedicated ship wake (see the sibling notes).
- Kerner's articles cover Just Cause 3's physics only, not its visual spray or wake.
- No source gives particle counts, lifetimes or sizes for any shipped boat effect.
- I found nothing on how Far Cry, Forza Horizon, Raft or Jet Moto build their water interaction.

## 3. Which details sell weight and speed: spray scaling, bounce timing, camera shake, sound?

### Takeaway
The levers developers actually document:
- **Deeper landings.** Landings should sink deeper than raw physics gives. Vector Unit fixed this in two games.
- **A separate impact force.** A tunable impact force makes hard hits stop the craft while soft ones glide (Avalanche).
- **Submersion-scaled damping.** Damping that depends on how submerged the craft is stops runaway bouncing without the muddy feel of extra drag.
- **Speed-scaled spray.** Spray and wake scale with speed and distance travelled (Blood Stone, community practice, real rooster-tail physics).
- **Camera spray.** Spray reaches the camera when you are close and fast (Blood Stone).
- **Rider animation.** The rider's body reacts to every bounce (Riptide).
- **Controller feedback.** Feedback tightens while carving (Hydro Thunder Hurricane).

Nobody documents camera-shake amounts or hull-slap sound design.

### Cited Findings

#### Bounce, sink and landing
- [Doc] The realistic Hydro Thunder Hurricane simulation could not deliver game speeds. Real offshore powerboats top out around 100 mph in calm water, but the game needed over 200 mph in high waves. Vector Unit added artificial downforce, lowered buoyancy at high speed and changed many other values. Wave heights were tuned in playtests alongside corner widths. — [HTH postmortem](https://www.gamedeveloper.com/design/postmortem-vector-unit-s-i-hydro-thunder-hurricane-i-)
- [Doc] After PAX playtests, players felt the boats did not sink far enough into the water after big drops, so the team changed the physics to make big-drop impacts more dramatic. — [J2Games reprint](https://j2games.com/blogs/news/making-waves-vector-unit-s-matt-small-on-hydro-thunder-hurricane)
- [Doc] For Riptide GP, Matt Small wrote that Hurricane's water had been too realistic, because at racing speeds "the water might as well be asphalt". Games need softness, so the team had worked backwards to make boats sink further in. Riptide's buoyancy and resistance were then softened again. — [Riptide GP postmortem](https://www.gamedeveloper.com/design/postmortem-vector-unit-s-i-riptide-gp-i-)
- [Doc] Avalanche's slamming force works as follows:
  - A stiff spring on penetration depth was hard to integrate stably at a fixed time step.
  - Instead they compute the force that would stop the boat's motion in one frame and blend it in by impact intensity, through a choice of transition curves (linear, power, sigmoid or step) that sets how abrupt the response feels.
  - A violent impact gets the full force and the boat stops as if it hit the ground. A gentle one gets none.
  - It was added because, without it, the boat sank too far into the water and the response lacked stiffness.

  — [Kerner, Part 2](https://www.gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games-part-2)
- [Doc] Avalanche also found:
  - Damping proportional to the submerged fraction stops uncontrolled bouncing, while raising plain drag instead makes the boat feel as if it is moving through mud.
  - Hull shape (deadrise angle, stern) changed stability completely, and real instabilities (porpoising, corkscrewing, chine walking) appeared on their own.
  - Data from real planing boats showed that constants set too low needed raising: trim near 4°, slip near 20° in hard turns, and roll of 25° or more.

  — same source
- [Doc-2H] AC3 triggers bow waves and spray from how high the waves climb the hull at each gunwale probe. — [fxguide](https://www.fxguide.com/?p=38193)
- [Opinion] Wave Race 64 reviewers single out wave timing and landings as skill (snippet; see Q1). — [New Player Ready](https://newplayerready.co.uk/wave-race-64-review-the-racing-game-that-made-water-physics-matter/)

#### Spray, wake and speed
- [Reference] A rooster tail grows with speed, and on a jet ski its height follows the throttle. — [Wikipedia](https://en.wikipedia.org/wiki/Rooster_tail); [JetDrift (snippet)](https://www.jetdrift.com/why-do-jet-skis-shoot-water-up/)
- [Doc-2H] Blood Stone emitted wake particles per distance, so the trail stays continuous at any speed. Its camera spray tracks camera speed and covers more of the screen as the player nears the boat. — [CGW](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- [Practice] VFX artists suggest scaling wake particles by the boat's speed and turn rate (RTVFX forum). A Roblox boat kit sizes its wake particles for full throttle (DevForum, snippet). — [RTVFX](https://realtimevfx.com/t/question-do-anyone-know-how-to-make-this-water-wake-effect/17491); [DevForum](https://devforum.roblox.com/t/boat-chassis-how-to-set-it-up/1393347)
- [Opinion, players] A bigger jet-ski splash and real bow spray made Power Jet Racing 2001 feel wetter than its toned-down Western version (see Q1). — [Dreamcast Junkyard comments](https://www.thedreamcastjunkyard.co.uk/2021/01/retrospective-surf-rocket-racers.html)
- [Doc] In Hydro Thunder Hurricane, other boats' wakes are terrain: you bounce over them, and steering into the calm water in the middle of a wake gives a drafting speed boost. Wakes and drafting were tuned mostly in local split-screen play. — [J2Games reprint](https://j2games.com/blogs/news/making-waves-vector-unit-s-matt-small-on-hydro-thunder-hurricane); [HTH postmortem](https://www.gamedeveloper.com/design/postmortem-vector-unit-s-i-hydro-thunder-hurricane-i-)
- [Doc] In Riptide GP: Renegade, the wake of the rider ahead matters to how you race. — [Vector Unit 2026](https://www.vectorunit.com/blog-posts/2026/7/rgpr)

#### Body, controller, camera and sound
- [Doc] Riptide GP: Renegade's rider animations respond to every bounce and swell. — [Vector Unit 2026](https://www.vectorunit.com/blog-posts/2026/7/rgpr)
- [Doc] Hydro Thunder Hurricane's steering force feedback tightens while you carve through waves. — [J2Games reprint](https://j2games.com/blogs/news/making-waves-vector-unit-s-matt-small-on-hydro-thunder-hurricane)
- [Doc, data] GTA V has a per-boat wave-audio multiplier and prow-raise multiplier, so wave-hit sound and bow lift are tuned per hull. The behaviour is undocumented beyond the field names. — [GTAMods wiki](https://gtamods.com/wiki/Handling.meta)
- [Opinion, low quality] A generic design brief for a jet-ski game suggests:
  - camera shake on wave hits and landings;
  - engine pitch that rises with speed;
  - distinct splash sounds for turns and jumps.

  It does not come from a shipped game. It is the only source on camera shake I found. — [Seeles game brief](https://www.seeles.ai/games/racing/jetski-boat-racing-boat-games)

#### A network side effect
- [Doc] Boats naturally bounce and slip sideways on moving water. That gave Vector Unit room in online play, because the water's motion hides interpolation artifacts that car racing would show. They kept tuning the client-side interpolation throughout development. — [HTH postmortem](https://www.gamedeveloper.com/design/postmortem-vector-unit-s-i-hydro-thunder-hurricane-i-)

### Inferences

#### Transfer to sharks skimming, boosting and leaping
- **Skimming and boosting.** Copy Hydro Thunder Hurricane's two cheats, extra downforce and reduced buoyancy at speed:
  - A boosting shark stays pinned near the surface band and skims instead of porpoising, and the pin releases when the player leaps.
  - Bow spray, the fin sheath and the rooster tail scale continuously with speed, and the rooster tail also with boost input, the way it follows throttle on a real jet ski.
  - Emission is driven by distance, so the wake never breaks into dots at high speed or piles up at low speed.
- **Leaping and landing.** Every source that discusses landings wants more sink and a harder stop on big drops:
  - A shark's re-entry should plunge visibly below the surface in proportion to entry speed.
  - A Kerner-style velocity cut, blended by impact intensity, makes small hops glide in and big leaps thump.
  - The crown, droplets and ring are sized by the same intensity.
  - Splashes fire from each probe crossing (snout, dorsal tip, tail), so a long body enters as a quick sequence of splashes rather than one puff.
- **Body.** Riptide's riders react to every bump. On Roblox that is a few skinned-mesh bones (head, mid-body, tail) given a short pitch and roll kick at each surface crossing, plus a bank into turns. Real planing boats roll 25° or more in hard turns, a plausible upper bound before a skimming shark's bank reads as wrong. That bound is my inference, not a source.
- **Camera and sound.** No source covers these, so the following are things to try, not documented practice:
  - A short widening of the field of view on boost.
  - A small camera dip timed with a big landing.
  - Droplets on screen only for the player's own close splashes.
  - Sound in layers: a continuous spray hiss whose volume follows speed while a probe is at the surface, an impact slap sized by entry speed, then a delayed patter of falling droplets.
- **Bad networks.** Hydro Thunder Hurricane's observation suggests that a little procedural bob and sideways slip on remote sharks near the surface could hide interpolation corrections. That matters at the project's 150–300 ms target.
- **Design tension.** The praised games make waves and wakes into gameplay (Wave Race's launches, Hydro Thunder's wake drafting). The project's water page treats the surface as a flat plane for gameplay and keeps water state client-side, where the server never reads it. Wave-launch or wake-draft mechanics would need that decision to change. The feel can be had without them, by keeping the effects visual, readable and consistent.

### Gaps
- No developer source gives numbers for bounce timing, sink depth, damping, camera-shake amplitude or duration, or how spray scales with speed.
- I found no source on hull-slap or water-impact sound design for any of these games. Hydro Thunder Hurricane's audio is mentioned only as 5.1 surround.
- Wave Race 64's handling model is undocumented beyond reviews.
- How GTA V uses `fProwRaiseMult` and `fWaveAudioMult` is undocumented.

## 4. How do mobile games (Riptide GP and others) do this cheaply?

### Takeaway
The only detailed phone case is Riptide GP on Tegra 2 (2011). The CPU ran the full Hydro Thunder Hurricane water, wave and Bullet simulation without trouble, but the GPU was fill-rate bound because a large translucent water mesh covered about half the screen. Vector Unit's fixes:
- moved work from pixels to vertices;
- used low-precision maths;
- dropped normal-mapped ripples for a denser mesh;
- baked and painted the lighting;
- limited texture and mesh variety.

The rest of the cheap toolkit comes from console games with tight budgets:
- particle wakes instead of simulated ones;
- effects LOD by distance;
- a low-LOD buoyancy mode for distant boats;
- more small emitters instead of a few big particles.

### Cited Findings
- [Doc] Riptide GP's CPU side: the Tegra 2 handled the water simulation, fluid calculations, Bullet physics and high-poly models well. — [Riptide GP postmortem](https://www.gamedeveloper.com/design/postmortem-vector-unit-s-i-riptide-gp-i-)
- [Doc] Riptide GP's GPU side was extremely fill-rate bound, with nearly half the screen covered by a large translucent water mesh. The fixes:
  - per-pixel work moved to per-vertex;
  - low-precision maths wherever possible;
  - normal-mapped ripples removed from the water and the mesh made denser to break up the reflections;
  - lighting baked into vertex colours and lighting detail painted into diffuse textures;
  - texture and mesh variation limited to keep the GPU pipeline clear.

  Visuals were previsualised on Xbox 360 first. Normal maps and fog were lost in the port. — same source
- [Doc] Vector Unit unveiled Riptide GP at Mobile World Congress in February 2011, and a blog post dated April 2011 announced it would be featured at Google I/O 2011 (blog post titles; snippet). The postmortem above confirms the target was Tegra 2. — [Vector Unit, MWC](https://www.vectorunit.com/blog-posts/2011/2/15/vector-unit-unveils-riptide-gp-at-mobile-world-congress.html); [Vector Unit, Google I/O](https://www.vectorunit.com/blog-posts/2011/4/26/riptide-gp-featured-at-google-io.html)
- [Opinion] TouchArcade praised the water physics but noted that they came at the cost of needing newer hardware (snippet). — [TouchArcade](https://toucharcade.com/2011/10/31/riptide-gp-review-wipeout-on-water/)
- [Doc] Riptide GP: Renegade shipped on PC and consoles first, then Switch, then mobile. — [Vector Unit 2026](https://www.vectorunit.com/blog-posts/2026/7/rgpr); phone footage: [Android](https://www.youtube.com/watch?v=anbsA9p_u60), [iOS/Android](https://www.youtube.com/watch?v=ZUWTcESgb4Y)
- [Doc] Zordix described Aqua Moto Racing Utopia's water as GPU-based physics combined with shader programming, for both water effects and interactive simulation. The series began on iOS and 3DS. This is a snippet that the search summary attributes to Nintendo World Report. — [Nintendo World Report interview with Matti Larsson](https://nintendoworldreport.com/interview/45119/interview-with-matti-larsson-of-zordix-on-extreme-sports-games-for-switch); [Nintendo World Report preview](https://www.nintendoworldreport.com/preview/45516/aqua-moto-racing-utopia)
- [Doc-2H] AC3's budget tricks: the stern wake is a cheap particle effect, and deep water, where naval battles happen, uses an opaque shader with no refraction. — [fxguide](https://www.fxguide.com/?p=38193)
- [Doc] World of Warships' effects LOD lowers particle counts, drops some sub-systems and simplifies particle lighting with distance. — [80.lv](https://80.lv/articles/the-tech-behind-world-of-warships)
- [Doc, data] GTA V boats have a low-LOD buoyancy mode, with a calm-water resting angle used to smooth the switch. — [GTAMods wiki](https://gtamods.com/wiki/Handling.meta)
- [Doc-2H] Blood Stone avoided too many large particles by using more emitters. Its distance-based emission cost more particles than time-based emission would have. — [CGW](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- [Opinion, low authority] A retrospective says Splashdown's water calculations often slowed split-screen play (snippet). — [chromagi](https://chromagi.com/?p=58997)
- [Doc, product] Flat 2D wake sprites only work on fairly flat water. — [RealtimeVFXStore](https://realtimevfxstore.com/products/boat-vfx)

### Inferences

#### Transfer to Roblox on 2–3 GB phones
- **Fill rate, not physics, is the phone budget.** Riptide's lesson maps directly. On Roblox, the equivalent of its half-screen translucent water is large, overlapping, translucent spray and splash sprites near the camera. So:
  - keep near-camera splash layers few and short-lived;
  - prefer several small particles over a few huge ones, as Blood Stone did;
  - offer full-screen camera spray on high tiers only.
- **CPU work per shark is small.** It is two to four probe tests against a plane per frame for nearby sharks, plus a handful of emitter property writes. Riptide ran a full hull simulation for every boat on a 2011 Tegra 2.
- **Bake the look into textures.** Riptide painted lighting into diffuse textures because per-pixel lighting was unaffordable. On Roblox, flipbook spray and foam textures with the shading baked in (and low `LightInfluence`) look the same at every graphics level. That matters because, per the water page, the low levels drop normal maps.
- **LOD per shark.** World of Warships and GTA V both cut effects and physics for distant craft. Suggested tiers:
  - own and near sharks get every layer;
  - mid-distance sharks get the Trail wake and landing splashes only;
  - far sharks get nothing and run no probes.
- **Pool everything.** Fire bursts with `Emit()` on emitters created in advance, matching the project rule that hot paths allocate nothing. Wakes built from parts are a known source of overlap bugs on Roblox (DevForum).
- **Make wakes tolerate the swell.** The drawn surface stays within `SURFACE_MAX_OFFSET` of the gameplay plane. Placing wake strips at the drawn height, or slightly above with soft edges, should avoid the intersection problem that flat wakes have on wavy water.

### Gaps
- I found no public technical account of how Riptide GP2 or Renegade build their mobile water and spray. Vector Unit's 2026 post does not say how they were built.
- No source gives measured costs (milliseconds, particle counts) for any mobile water-racing effect.
- Apart from Riptide and Aqua Moto, I found no mobile jet-ski or boat game that documents its water effects. Fortnite's mobile boats were not researched.
- I did not check whether Roblox scales particle emission by graphics quality level; see the sibling `roblox_and_mobile.md`.
