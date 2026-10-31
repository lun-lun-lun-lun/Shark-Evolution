# Surfing games: rideable waves and the water around the rider

Research date: 2026-10-30. Labels: **[documented]** means a developer talk, paper, official doc or developer interview that says how something was built. **[dev claim]** is a developer or marketing statement with no technical detail. **[review]** is a critic's opinion. **[players]** is player or social-media sentiment. **[community]** is forum or hobbyist practice. **[snippet]** means the finding comes from a search-result summary because the page was blocked or not opened, so its wording is unverified. Roblox fit uses the sibling notes' scale (`research_notes/Game water visuals and techniques/`): **[Roblox: yes]**, **[Roblox: approximate]**, **[Roblox: no]**. Everything is paraphrased; no source text is quoted.

## 1. Which surfing games are praised for their waves and water feel?

### Takeaway
The best-loved surfing water is still from 2001–2002: Kelly Slater's Pro Surfer (KSPS) and TransWorld Surf. KSPS went viral again in July 2026 because of its water, and the praise is for hand-tuned colour and motion, not simulation. Newer games (Surf World Series, Barton Lynch Pro Surfing, True Surf) are praised for how the waves play. Barton Lynch is criticised for how its water looks. On Roblox, one team (Surf A Wave) has barreling waves built from EditableMeshes, still at an early stage.

### Cited Findings

#### Kelly Slater's Pro Surfer (Treyarch / Activision, 2002)
- Treyarch developed it and Activision published it under its O2 label. It came out in September 2002 on PS2, Xbox, GameCube and GBA (the GBA version by HotGen), and on PC and Mac in October 2003 (Beenox ports). Metacritic: PC 82, Xbox 80, GameCube 80, PS2 77, GBA 72. — [Wikipedia](https://en.wikipedia.org/wiki/Kelly_Slater%27s_Pro_Surfer)
- **[players]** On 8 July 2026 the Xbox Nostalgia account posted a clip of about a minute, and it went viral. Game developers and critics called the water among the best they had seen: GVG's Jon Cartwright, Nick Anderson (a tech artist who makes water shaders for a living) and Washington Post critic Gene Park. — [Time Extension, 10 July 2026](https://www.timeextension.com/news/2026/07/random-the-internet-is-going-crazy-for-this-early-2000s-activision-surfing-game); [the clip on X](https://x.com/Xbox_Nostalgia/status/2074736907918193105); [Multiplayer.it, 12 July 2026](https://multiplayer.it/notizie/a-24-anni-dal-lancio-kelly-slaters-pro-surfer-e-diventato-virale-online.html)
- **[players, developer's guess]** The Water Museum (developer of *About Fishing*) guessed that the artist simply shifted the wave colour towards teal as the wave rises. They said the effect isn't technically special, and that hand-crafting something beyond realism beats leaving it to modern shading and lighting. — [The Water Museum on X](https://x.com/WaterMuseum_/status/2075321689441783862), via [Time Extension](https://www.timeextension.com/news/2026/07/random-the-internet-is-going-crazy-for-this-early-2000s-activision-surfing-game)
- **[review]** Nintendo World Report's GameCube hands-on (Billy Berghammer, 4 Oct 2002):
  - Treyarch showed well how a wave acts, breaks and feels, and the wave works like a moving, changing quarter-pipe.
  - The waves can look chunky, and spray seen up close has blocky, pixelated textures.
  - Overall the water effects fell short of the reviewer's hopes. — [NWR](https://www.nintendoworldreport.com/hands-on-preview/2998)
- **[review, snippet]** GameSpot reportedly said the waves look and move naturally, but the textures on the water surface are too uniform. — [GameSpot review (blocked, 403)](https://gamespot.com/reviews/kelly-slaters-pro-surfer-review/1900-2880637/)
- **[review]** A Game Developer blog post on the GBA version (Daniel Thomas MacInnes, 29 July 2010):
  - It may be the best water he had seen in a game: polygon surfers over 2D-painted water.
  - The waves differ by beach (Trestles against Mundaka) in height, width, speed and direction.
  - He says modern console water looks like gelatin. — [Game Developer](https://www.gamedeveloper.com/design/videogame-classics-kelly-slater-s-pro-surfer-gba-)
- **[snippet]** The engine is unclear. A PSX Data Center listing says a new proprietary engine makes the waves, and credits a different developer name. Another search snippet (source not identified) says it ran on the Tony Hawk engine. Unresolved. — [PSX Data Center](https://psxdatacenter.com/psx2/games2/SLUS-20334.html)

#### TransWorld Surf (Angel Studios, later Rockstar San Diego; Infogrames/Atari; Xbox Nov 2001, PS2 2002, GameCube "Next Wave" 2003)
- **[review]** GameSpot nominated the Xbox version for Best In-Game Water of 2001, and Wave Race: Blue Storm won. NextGen (Jan 2002) liked the water effects but criticised the steep learning curve and repetition. — [Wikipedia](https://en.wikipedia.org/wiki/Transworld_Surf)
- **[review, snippet]** GameSpot's Xbox review reportedly called the water incredible and the game the most graphically impressive surfing game of its day. The PS2 port reportedly had significant frame-rate problems. — [GameSpot review](https://www.gamespot.com/reviews/transworld-surf-review/1900-2826733/)
- **[review]** GameSpy's preview (Peter Suciu, 13 Nov 2001) called the Xbox water effects inspiring. It lists ten real spots (Pipeline, Todos Santos, Hossegor, Witches Rock and others) and says you can ride in the tube and do floaters. — [GameSpy archive](https://gamespy-archives.quaddicted.com/sites/www.sportplanet.com/features/previews/transworldsurf/index.html)

#### Surf World Series (Climax Studios; PS4, Xbox One, PC; 2017)
- **[dev claim]** Producer Jamie Fisher: the wave system was custom-built to make the swell behave as naturally as possible. Players feel the current pushing against the board while they balance. — [GameSpew, 16 Dec 2016](https://www.gamespew.com/?p=27372)
- **[dev claim]** Fisher said:
  - Each destination has its own style of wave; Hawaii's are taller than the Brazilian beach's.
  - Pro surfer Tom Lowe talked the team through different kinds of wave.
  - There are no tracks, but waves vary within a beach and an event. — [GamingBolt interview, 28 Mar 2017](https://gamingbolt.com/surf-world-series-interview-hanging-ten)
- **[review]** COGconnected (Doug Mercer, 30 Aug 2017, PS4, 80/100): the game runs on Unreal Engine 4, the environments are stunning, and each beach's waves differ, so you must learn them. — [COGconnected](https://cogconnected.com/review/surf-world-series-review/)
- **[snippet]** A wave system built in UE4, with many variations from light to heavy. The page's 2022 date may not match the original 2016–17 coverage. — [Sports Gamers Online](https://www.sportsgamersonline.com/games/surf-world-series-gameplay-world-premiere/amp/)
- **[review, snippet]** Other reviews mention a steep learning curve and like the visuals, but are lukewarm overall. — [CGMagazine](https://www.cgmagonline.com/review/surf-world-series-playstation-4-review/); [WorthPlaying](https://www.worthplaying.com/article/2017/11/7/reviews/105982-ps4-review-surf-world-series/); [Way Too Many Games](https://waytoomany.games/2017/09/05/new-game-review-surf-world-series-xbox-one/)

#### Barton Lynch Pro Surfing (Bungarra Software, Australia; Early Access 7 Apr 2022, full release 16 Nov 2023; PC, PS5, Xbox Series)
- **[dev claim]** The team:
  - Eight people worked about 2.5 years on a modest budget, and CEO Andrew West says their very first demo was a simulation.
  - Marketing promises hardcore physics, and waves that barrel, peak, break left or right, or crumble into foam.
  - A weather tool changes swell, tide, sun and wind in real time.
  - The 12 spots are based on real breaks: Snapper, Mundaka, Pipeline, the Box, Hossegor, Jaws and others. — [Stab, 23 Mar 2022](https://stabmag.com/news/surfings-got-a-new-video-game-on-the-way); [Steam page](https://store.steampowered.com/app/1776170/Barton_Lynch_Pro_Surfing/)
- **[review]** Way Too Many Games (Leo Faria, 19 Nov 2023, PS5, 6.5/10): the water neither looks nor feels like water, more like blue goo (graphics 3.5). It holds a rock-solid 60 fps, and the controls are intuitive and responsive (7.5). — [WTMG](https://waytoomany.games/2023/11/19/review-barton-lynch-pro-surfing/)
- **[review, snippet]** The Xbox Hub (3.5/5): the small team clearly knows the sport, but visuals aren't the game's strength. — [The Xbox Hub](https://www.thexboxhub.com/barton-lynch-pro-surfing-review/)
- **[players]** On Steam, 82% of 52 user reviews are positive ("Very Positive"), as fetched 2026-10-30. Minimum GPU: GTX 1050 or GTX 660 2 GB. — [Steam](https://store.steampowered.com/app/1776170/Barton_Lynch_Pro_Surfing/)

#### True Surf (True Axis, Australia; iOS Oct 2018, then Android; Meta Quest 18 Dec 2025)
- **[dev claim]** It is the official World Surf League mobile game. Its conditions follow live Surfline forecasts: swell height and direction, wind, tide and water temperature. Missions reuse historical 2018 swell data. — [WSL primer, 2 Oct 2018](https://www.worldsurfleague.com/posts/350431/a-true-surf-primer); [Meta Quest blog, 18 Dec 2025](https://www.meta.com/blog/true-surf-launch/)
- How the wave is built is documented (see question 2). I found no critic quotes about how its waves look.

#### Surf's Up (Ubisoft, 2007; tie-in to the Sony Pictures Animation film)
- **[review, snippet]**
  - Reception was middling, with aggregates in the high 50s to low 60s.
  - GameSpot (PS2): the graphics aren't stellar, but the water moves nicely; the surfer travels the level on rails.
  - Xbox Addict: the waves that come over you aren't realistic, but their cartoon style suits the game. — [Wikipedia](https://en.wikipedia.org/wiki/Surf%27s_Up_(video_game)); [GameSpot PS2](https://www.gamespot.com/ps2/sports/surfsup/review.html); [Xbox Addict](https://xboxaddict.com/Staff-Review/Xbox-360/12827/Surf's-Up.html); [Giant Bomb](https://giantbomb.com/wiki/Games/Surfs_Up)
- The film's wave pipeline is documented and is a better technique reference than the game (see question 2).

#### Other recent surfing games (2025–2026), including VR
- **Virtual Surfing** (Waveor, Regensburg; CEO Vincent Galioit, a physicist and surfer). **[dev claim, snippet]**
  - Its "Quantum Engine" claims real-time breaking waves, real-time foam and splash effects.
  - It entered Steam early access around December 2018, and later added a career mode.
  - Its PlayStation listing mentions water rushing over the camera when you enter the barrel. — [Surfer Today](https://www.surfertoday.com/surfing/virtual-surfing-gets-major-game-improvements); [Surfer Today](https://www.surfertoday.com/surfing/14519-virtual-surfing-the-game-that-promises-realistic-waves); [PlayStation Store](https://store.playstation.com/concept/10002356)
- **SumbaSurf** (free, runs in the browser including phones; released 27 Sep 2026, updated 30 Oct 2026):
  - Spots: Pipeline, Teahupo'o, J-Bay and Waikiki, plus ten reef breaks. Pipe and Teahupo'o have heavy barrels, and there is a 30 m wave you tow into behind a jet ski.
  - Up to six players share the same waves.
  - On phones you hold the device sideways and steer with the right thumb.
  - It doesn't say what tech it uses. — [Wavedash page](https://wavedash.com/games/sumbasurf); [Surfer Today (snippet)](https://www.surfertoday.com/surfing/sumbasurf-first-person-surfing-game)
- **True Surf VR** is the Quest port (see question 4).
- **Sword of the Sea** (Giant Squid; PS5 and PC, 19 Aug 2025):
  - You surf a "Hoversword" over desert dunes that turn back into sea.
  - Water makes you much faster, which allows bigger jumps and tricks.
  - Creative director Matt Nava builds the game around the feel of surfing, and says the DualSense haptics and sound make each surface feel distinct.
  - The store page mentions catching big air off the crests of giant waves. — [PlayStation Blog hands-on, 5 Jun 2025](https://blog.playstation.com/2025/06/05/sword-of-the-sea-hands-on-report/); [Epic Store (snippet)](https://store.epicgames.com/p/sword-of-the-sea-385364)

#### Surfing sections and water-riding in other games
- **Mantine Surf**, Pokémon Ultra Sun and Ultra Moon (3DS, 2017): you ride a Mantine (a ray Pokémon) over waves between islands and score tricks. A fan guide calls it the best new feature; Wccftech and RPGFan call it a minor side addition. **[snippet]** — [Bulbapedia](https://bulbapedia.bulbagarden.net/wiki/Mantine_Surf); [Twinfinite](https://twinfinite.net/?p=315915); [Wccftech](https://wccftech.com/review/pokemon-ultra-sun-and-ultra-moon/amp/); [RPGFan](https://www.rpgfan.com/review/pokemon-ultra-sun-ultra-moon/)
- **Hydro Thunder Hurricane** (Vector Unit, Xbox Live Arcade 2010) and **Riptide GP** (Vector Unit, Android on Tegra 2, 2011) are water racers whose wave physics are central to their praise. **[review, snippet]** — [Gemubaka interview](https://gemubaka.com/2012/05/07/making-waves-vector-units-matt-small-on-hydro-thunder-hurricane/); [TouchArcade](https://toucharcade.com/2011/10/20/riptide-gp-is-coming-next-week/)
- **Horizon Forbidden West** (Guerrilla, 2022) isn't a surfing game, but its coasts have the best-documented real-time breaking waves (see question 2). — [Malan, SIGGRAPH 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

#### Surfing experiences on Roblox
- **Surf A Wave**, also called "The Surfing Experience" (Amythest Games, developer RetroAmythest):
  - The waves are EditableMeshes, and the 1 Mar 2026 showcase post has screenshots of barrels and an in-the-barrel shot.
  - The developer says it took about a year, and the game page credits animations to @Gogglesnak.
  - Replies called it one of the best Roblox wave systems they had seen, but said its colour and texture don't blend with the rest of the water. — [DevForum showcase](https://devforum.roblox.com/t/roblox-barreling-ocean-wave-feeback/4460622); [Roblox page](https://www.roblox.com/games/115935626754450/Surf-A-Wave)
- **Free Surf [Classic]** (Free Surf Entertainment): you paddle out, turn towards the beach and stand up automatically, then earn points for gear. The page says it is outdated and a new game is in progress, and a "Free Surf Remastered" community exists. — [Roblox page](https://www.roblox.com/games/73131242494513); [Roblox community (snippet)](https://www.roblox.com/communities/34349541/Free-Surf-Remastered)
- **BeachBlox, Work as a Lifeguard Roleplay**, offers wave surfing as a side activity. — [Roblox page](https://www.roblox.com/games/3438235544)
- **[community]** Builders keep asking how to make a surfable, barreling wave (2021, 2024, 2025). Answers say Roblox has no built-in surfing wave. One user said Terrain water waves top out at about 5 studs. — [DevForum 2021](https://devforum.roblox.com/t/how-would-i-make-a-surfable-wave-on-roblox/1374292); [DevForum 2024–25](https://devforum.roblox.com/t/how-to-make-a-surfable-wave/3133367)

#### Visual references (video titles come from search results; I didn't watch them)
| Game | What to look at | Link |
|---|---|---|
| Kelly Slater's Pro Surfer | The July 2026 viral clip: wave colour and motion | [X clip](https://x.com/Xbox_Nostalgia/status/2074736907918193105) |
| Kelly Slater's Pro Surfer | GBA, PS2, GameCube and Xbox compared; the GBA's 2D water | [YouTube](https://www.youtube.com/watch?v=NxVRinURZH4) |
| Kelly Slater's Pro Surfer | First person, no HUD (Xbox): the lip and tube from inside | [YouTube](https://www.youtube.com/watch?v=kKxa7pVXSbA) |
| Kelly Slater's Pro Surfer | PS2 at 4K/60 (emulated) | [YouTube](https://m.youtube.com/watch?v=MMIVEOtlFgI) |
| TransWorld Surf | Trailer; Teahupoo; Pipeline; HD on real hardware | [Trailer](https://www.youtube.com/watch?v=7H_ioxq6dcg), [Teahupoo](https://www.youtube.com/watch?v=ZROhWEjHhjE), [Pipeline](https://www.youtube.com/watch?v=9a2HRpo6OO8), [HD](https://www.youtube.com/watch?v=8yWo_5KROaM) |
| Surf World Series | 8 minutes of gameplay; gameplay trailer; tricks trailer | [8 min](https://www.youtube.com/watch?v=-2nZ0YxyWvw), [Trailer](https://www.youtube.com/watch?v=H3GMf2M63vk), [Tricks](https://www.youtube.com/watch?v=8Dzmo9ubzyc) |
| Barton Lynch Pro Surfing | PS5 gameplay (the water a reviewer criticised, for comparison); Steam screenshots | [YouTube](https://www.youtube.com/watch?v=ddD7sDDBV5U), [Steam](https://store.steampowered.com/app/1776170/Barton_Lynch_Pro_Surfing/) |
| True Surf (VR) | Quest 3 gameplay: VR whitewater and the barrel | [YouTube](https://www.youtube.com/watch?v=L_jgwe2DhUI), [channel](https://www.youtube.com/c/TrueSurfOfficial) |
| Mantine Surf | An animal rider jumping off waves on 3DS hardware | [Official promo](https://www.youtube.com/watch?v=47-xOiNGzgw), [all courses](https://www.youtube.com/watch?v=pccZW520JTc) |
| Sword of the Sea | Stylised wave-riding with flowing trails | [Announce trailer](https://www.youtube.com/watch?v=KXUmt8SPfJk), [launch date trailer](https://www.youtube.com/watch?v=G17bkyicUwI), [Steam](https://store.steampowered.com/app/2453160/Sword_of_the_Sea/) |
| Horizon Forbidden West | Breaking-wave stills and debug views in the talk slides | [Malan 2022 PDF](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf) |
| Roblox | The surfing-wave "dev log" a Roblox builder wanted to copy | [YouTube "Dev log #1 – The new waves"](https://www.youtube.com/watch?v=OUyt87MGwfY) |
| Roblox | Surf A Wave (EditableMesh barrels) | [Roblox](https://www.roblox.com/games/115935626754450/Surf-A-Wave), [DevForum screenshots](https://devforum.roblox.com/t/roblox-barreling-ocean-wave-feeback/4460622) |

### Inferences
- Both water favourites (KSPS, TransWorld Surf) used authored or procedural waves, not fluid simulation (see question 2). What people praise is art direction: colour that changes with wave height, and motion. That supports an authored, stylised approach for the shark game.
- Barton Lynch shows that physics depth and a steady 60 fps don't make water read as water. Without colour variation, foam and surface detail it reads as a gel, not water. The project's baked streaks and sparkles in the colour map (wiki water page) answer exactly this risk.
- Reviewers notice when each spot has its own wave personality (KSPS's GBA review, Surf World Series). For a shark game the same idea could show up as regional sea states (calm lagoon, choppy open sea), but that is a design idea, not a sourced finding.
- Cartoon waves can be praised when they suit the game (Surf's Up's Xbox review), so a stylised look isn't a downgrade in itself.

### Gaps
- I found no Treyarch interview or post-mortem on KSPS's water, so its technique is known only from the outside (and from a developer's guess). The engine claims conflict.
- I couldn't open the GameSpot reviews of KSPS or TransWorld Surf (403), so their wording is unverified snippets.
- I found no review aggregation for True Surf VR, and no critic comments on True Surf's waves.
- Roblox game pages showed no visit counts, so I couldn't judge how popular the surfing experiences are. Search results for "Roblox surf" are crowded with SEO spam pages and Counter-Strike-style "surf" ramp maps that have nothing to do with water.
- A YouTube listing says Sword of the Sea reached Switch 2 and Xbox Series on 29 October, but gives no year. Unverified.

## 2. How do they model the wave, the breaking lip, whitewater and foam, and the spray and trails behind the board? What do the developers say?

### Takeaway
No surfing game or film I found simulates the rideable wave at run time. They animate a designed wave. TransWorld Surf used procedural animation driven by designer parameters. Surf's Up's film waves were character-animated rigs that blend profile curves. Horizon Forbidden West and True Surf each reduce a breaking wave to one animated 2D cross-section (or a set of them) applied along a wavefront. Simulation is used offline, as reference or baked data. Whitewater, spray, drips and wakes are separate layers on top: particles, foam masks, and strips of geometry that widen and fade.

### Cited Findings

#### Procedural and parametric wave animation
- **TransWorld Surf** **[documented, secondary]**: Angel Studios' R&D director Steve Rotenberg told the Los Angeles Times (24 Jan 2002) that the team first experimented with fluid dynamics. That would have meant editing the virtual seabed whenever designers wanted to change a wave, so they built a procedural animation system instead. It generated wave shape and motion from designer-set parameters such as wave height. He said a large share of the processing power went to the ocean, which made sense for a surfing game. — [Surfer Today (blocked; snippet)](https://www.surfertoday.com/surfing/the-story-of-the-transworld-surf-video-game); [fan site summarising the interview (snippet)](https://mypaipoboards.org/vagabondsurf/GameReview.html)
- **Surf's Up, the film** (Sony Pictures Imageworks, 2007) **[documented, abstract]**: the SIGGRAPH 2007 talk "Making waves for Surf's Up" describes a procedural "hero" wave system driven by predefined data types. Its waves are treated like characters in a nonlinear ocean pipeline. It interpolates without time-stepping and produces wave types for surfboard wake trails, crashing and breaking energy, and ripple previews. — [SIGGRAPH History Archives](https://history.siggraph.org/learning/making-waves-for-surfs-up-by-miller-bredow-kramer-hausman-shinners-et-al)
- **Surf's Up, the film** **[documented, abstract]**: Deborah Carlson's talk says the surfing waves were character-animated, and the effects team blended the other water to them. Displacements fell into three groups: procedural ambient ocean, procedural displacement specific to the surfing wave, and interactive displacement driven by the characters. Spray, splashes, drips and whitewater were particle effects. — [SIGGRAPH History Archives](https://history.siggraph.org/?p=141620)
- **[snippet]** The SIGGRAPH 2007 course notes' contents list sections on the wave rig, rig builds and wave types, wave geometry spaces, and the wave shot pipeline. — [Scribd course notes](https://www.scribd.com/document/7699440/Siggraph2007SurfsUpCourseNotes)
- **[community]** A 2009 Houdini recreation by "eriktier" draws cross-section curves from flat, through breaking, back to flat, then blends between them over time and lofts the result into a wave that sits on a larger ocean. He says the film's waves used no fluid simulation, which he says people who worked on the film confirmed (second-hand). — [SideFX forum](https://www.sidefx.com/forum/topic/16664/?page=1)

#### One baked cross-section applied along a wavefront
- **Horizon Forbidden West** **[documented]** (Hugh Malan, SIGGRAPH 2022 Advances):
  - **The trick.** The curling part of a breaking wave looks like a constant shape moving along the wavefront. So every cross-section, at any time, comes from one animated cross-section.
  - **Making the cross-section.** They began with a Houdini sim of a breaking wave and took one cross-section per frame. Each section is stored as an XYZ offset from a flat surface (as RGB): one pixel row per frame, stacked into a single 2D texture. The sim needed so much cleanup that the team switched to a hand-animated curve, which also had to end flat so the deformation could be removed cleanly.
  - **The inner loop.** The tube's inner loop is kept, although it greatly lengthens the curve and enlarges the triangles, because players can look into the tube.
  - **At run time.** A compute shader builds the water vertex buffer from rows of quads laid along each wavefront. Back-to-front position in a quad gives the texture's U; an interpolated per-side "animation parameter" gives V. On their example wave, about 0.27 means the water is starting to rise, 0.4 steepening, and 0.5 curling over and turning into foam. As the parameter rises towards the shore, the break point travels along the wavefront.
  - **Shading data.** Extra baked maps carry position derivatives (for normal mapping) and a UV correction. Foam, relative height and deformation strength go through vertex colour.
  - **One wave for the whole game.** A single breaking-wave deformation served every breaking wave in the game.
  - **Artist tools.** Shape curves set the wavefront shapes over time, guide curves set the wavefront ends, and animation curves set where waves break. One artist laid out every wave animation in the game.
  - **Coons patch.** Positions come from a Coons patch between the curves, baked to a grid of time × distance along the wavefront and streamed with world tiles.
  - **Variation.** A variation texture scales deformation strength per wavefront, which makes gaps where the wave doesn't break.
  - **Limits.** Too few triangles: high splashes were toned down, and foam stored per vertex popped on the front of the breaking wave. Tessellation around waves was raised late in the project, and surface foam is listed as future work. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- **True Surf** **[documented, interview]** (Luke Ryan, True Axis founder):
  - **The goal.** One wave that can morph from a spilling wave with no tube into a plunging wave you can ride inside.
  - **The method.** Blend between 2D animations of vertical wave slices. A quick prototype with placeholder animations proved the idea.
  - **Tools.** For realistic slices they built a custom 2D water simulation to make reference material, plus a dedicated animation tool.
  - **Choosing the animation.** Separate physics models of the beach and weather decide which wave animation plays at each location.
  - **VR.** The VR port needed new whitewater rendering that looks right from any angle and stays fast while covering most of the screen. A cartoon style was considered as a fallback if realistic whitewater didn't work. — [Meta Quest blog, 18 Dec 2025](https://www.meta.com/blog/true-surf-launch/)

#### Simulation-led approaches
- **Hydro Thunder Hurricane, and the Vector Unit tech behind Riptide GP** **[documented, interview]**: creative director Matt Small describes a custom water system that computes lift and drag on hulls. It can emit wave types: wakes, whirlpools, deep-ocean waves and point waves. Rendering uses procedural normal maps, depth-based foam and adaptive LOD. He calls tuning the realistic simulation until it was fun the hardest part. — [Gemubaka, 7 May 2012](https://gemubaka.com/2012/05/07/making-waves-vector-units-matt-small-on-hydro-thunder-hurricane/)
- **Virtual Surfing** **[dev claim, snippet]**: Waveor's Quantum Engine claims real-time simulation and rendering of breaking waves, real-time foam and splash effects, and forces from the ocean on any 3D model. — [Surfer Today](https://www.surfertoday.com/surfing/virtual-surfing-gets-major-game-improvements)
- **Barton Lynch** **[dev claim]**: the first demo was a simulation, and the engine isn't named. — [Stab](https://stabmag.com/news/surfings-got-a-new-video-game-on-the-way)
- **Research** **[documented]**: Thürey, Müller-Fischer, Schirm and Gross's real-time breaking waves add overturning waves to a shallow-water heightfield simulation without a full 3D fluid model (also US patent 8,204,725). — [Google Patents](https://patents.google.com/patent/US8204725)
- **[community, snippet]** An ocean heightmap can only move each point up and down, so it can't draw a wave that falls over itself. — [Unity forum](https://discussions.unity.com/t/breaking-ocean-waves/759750)
- **[community]** In a 2023 Unity thread on making a surf game, replies point to Horizon's breaking-wave talk, Cem Yuksel's wave particles, sampling an ocean demo's height and velocity at a point to drive the board, and the Surf's Up making-of. — [Unity forum](https://discussions.unity.com/t/how-would-i-go-into-making-a-surf-game-with-wave-physics/904926)

#### The breaking lip and barrel
- **[documented]** Horizon: foam appears at the curl, at an animation parameter of about 0.5. The tube's inner surface is real geometry. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- **[community]** eriktier's lip spray is emitted where the water surface moves upwards fast, weighted by surface height. Whitewater where the lip lands also hides the seam between the wave mesh and the ocean. He called spray swirling inside the tube the hardest part. — [SideFX forum](https://www.sidefx.com/forum/topic/16664/?page=1)
- **[community, snippet]** The open-source three.js surf sim "surf-js" draws the tube as its own mesh with an interior surface, a mouth, light at the exit and a vignette. — [ecosyste.ms listing (blocked; snippet)](https://awesome.ecosyste.ms/projects/github.com%2Flalomorales22%2Fsurf-js)
- **[community]** A 2014 indie surf-sim log on Esenthel: a custom shader for the foam on the wave lip, real-time animation of the wave mesh, and an ocean mesh deformed by a sum of sines. — [Esenthel forum](https://esenthel.com/forum/showthread.php?pid=48490)
- **[community]** In Roblox, a reply on EditableMesh waves suggests adding extra vertices where the wave bends into a barrel, then merging them top to bottom as it falls. Another reply says the effect the asker wanted to copy is JONSWAP-based x, y and z displacement, not Gerstner waves. — [DevForum, June 2025](https://devforum.roblox.com/t/wondering-how-i-could-create-this-surfing-wave-system-using-editable-meshes/3681761)

#### Whitewater and foam
- **[documented]** Horizon passes foam through vertex colour, so foam detail can be no smaller than a triangle, and it popped on the wave front. The talk lists surface foam as future work. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- **[documented]** Hydro Thunder uses depth-based foam. — [Gemubaka](https://gemubaka.com/2012/05/07/making-waves-vector-units-matt-small-on-hydro-thunder-hurricane/)
- **[community]** Babylon.js forum, 2025–26:
  - **Bake it.** Use a baked looping vertex animation (exported from Blender) instead of simulating surf.
  - **Textures.** Drive the wave from textures: one for displacement, one for foam height, one for how far foam reaches on the leading edge. The wet sand should mirror the last wave.
  - **Not particles.** Foam patterns from particles emitted at the wave front are hard to control.
  - **A working demo.** A February 2026 prototype ships a looping wave animation with shore foam and wet sand. — [Babylon.js forum](https://forum.babylonjs.com/t/suggestions-for-creating-realistic-surf-and-waves-crashing-on-a-beach/58664)
- **[documented, official Roblox tutorial]** Roblox's waterfall VFX tutorial builds whitewater entirely from Beams and ParticleEmitters:
  - **Flowing sheets:** Beams with TextureMode Wrap and TextureSpeed 0.4–1.3, layered at different speeds for depth.
  - **Splashes:** lifetime 0.25–0.35 s, speed 20–35, acceleration (0, −40, 0).
  - **Whitewater:** lifetime 1.25–1.5 s, drag 0.25.
  - **Flat foam ripples:** Orientation VelocityPerpendicular, size growing from 5 to 20.
  - **Mist:** speed 35–50, SpreadAngle 25, drag 1.5, size 8–10.
  - **Caveats:** the tutorial has internal inconsistencies in its lifetimes and gives no mobile advice. — [Roblox, Create waterfalls with VFX](https://create.roblox.com/docs/tutorials/use-case-tutorials/vfx/create-waterfalls)

#### Spray, wakes and trails behind the rider
- **[documented, abstract]** In Surf's Up, the wave system itself produces surfboard wake trails, the surfers drive interactive displacements, and spray, drips and splashes are particles. — [SIGGRAPH](https://history.siggraph.org/learning/making-waves-for-surfs-up-by-miller-bredow-kramer-hausman-shinners-et-al); [SIGGRAPH](https://history.siggraph.org/?p=141620)
- **[documented]** MotoGP's wet-weather effects (Shawn Hargreaves' blog, 2009):
  - **Spray** used the game's existing efficient particle system.
  - **Wakes** were skid-mark-style geometry animated in the vertex shader to widen and fade. The CPU only recycled segments once they reached zero alpha, so CPU cost was very low.
  - **Spray near the camera** looked like a few point sprites, so when the camera neared another bike's spray they pulled the fog in and tinted it towards the spray colour.
  - **Lens drops:** raindrops splattered on the lens. — [Shawn Hargreaves](https://www.shawnhargreaves.com/blog/motogp-spray-and-wakes.html)
- **[documented, snippet]** In Blood Stone, boat spray and wake are emitted by distance travelled, not per second. The front-of-hull spray and the rear wash use simpler, separate particles. — [CGW](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- **[documented, interview]** In Hydro Thunder, boats leave physical wakes, and steering into the calm water inside a wake gives a drafting boost. — [Gemubaka](https://gemubaka.com/2012/05/07/making-waves-vector-units-matt-small-on-hydro-thunder-hurricane/)

#### Summary table
| Game or production | Rideable wave | Lip and barrel | Whitewater and foam | Spray and trails | How solid the source is |
|---|---|---|---|---|---|
| TransWorld Surf (2001) | Procedural animation from designer parameters, after fluid dynamics was rejected | Not documented | Not documented | Not documented | Secondary report of a 2002 interview |
| Surf's Up film (2007) | Character-animated "hero" wave rig blending profile curves | Part of the rig | Particle whitewater | Wake trails from the wave system; particle spray and drips | SIGGRAPH abstracts |
| Horizon Forbidden West (2022) | One baked, animated cross-section along artist-drawn wavefronts | Inner loop kept; break point travels along the wavefront | Foam flag in vertex colour; pops | Not covered | Full talk slides |
| True Surf (2018; VR 2025) | Blended 2D slice animations, spilling to plunging; offline 2D sim for reference | Rideable barrel | New VR whitewater renderer | Not covered | Developer interview |
| Hydro Thunder / Riptide GP | Real-time water sim with lift and drag, and emitted wave types | n/a | Depth-based foam | Physical wakes (drafting) | Developer interview |
| Surf World Series (2017) | Custom UE4 wave system | Tubes exist | Not documented | Not documented | PR claims and a review |
| Barton Lynch (2022–23) | Simulation-first, engine unknown | Barrels exist | Not documented | Not documented | Developer claims |

### Inferences
- The shipped pattern for rideable waves is **one authored 2D cross-section animation, swept along a wavefront path, with a per-segment time offset and strength**. Horizon and True Surf reached it independently, and the Surf's Up rig and eriktier's curve blending are close relatives. Simulation shows up only as offline reference.
- **Roblox version** **[Roblox: approximate]**, untested:
  - **Mesh.** Model one long wave segment as a skinned MeshPart whose bones form rows, one row per point along the cross-section.
  - **Animation.** Hand-animate the break (rise → steepen → curl → foam → flat), upload it as an Animation, and play it with an AnimationController and Animator. Roblox writes `Bone.Transform` itself while a skinned-mesh animation plays, so Lua makes no per-bone writes. — [Bone reference](https://create.roblox.com/docs/reference/engine/classes/Bone.md); [Use animations](https://create.roblox.com/docs/building-and-visuals/animation/using-animations)
  - **Peeling.** Several segments in a row with staggered `TimePosition` make the break peel along the wave, which is Horizon's moving break point. — [AnimationTrack reference](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack)
  - **Timing.** Set the track position from server time so every client agrees, as the wiki already does for the swell.
- **Lip effects can ride the bones.** Bone inherits from Attachment (the Bone reference lists Attachment as its parent class), so mist emitters and Beam endpoints can probably sit on the lip bones and follow the curl. Untested: whether emitters and Beams parented to bones follow the animated `Transform`. — [Bone reference](https://create.roblox.com/docs/reference/engine/classes/Bone.md)
- **KSPS-style crest colour.** On a dedicated wave mesh it can be baked. Each UV row on the segment is always the same point on the cross-section, so a teal-to-white gradient in UV space follows the lip. This doesn't work on the project's ocean tiles, where crests move across fixed UVs (the sibling note on surface rendering says so).
- **Cheaper still: swap in a tube mesh.** Use a pre-modelled tube with an inner surface (the surf-js approach) only near the camera. **[Roblox: yes]**
- **Avoid EditableMesh deformation for a phone-first game** **[Roblox: no]** (Surf A Wave's route):
  - **Memory.** The sibling notes record tight client budgets (one report hit the limit at about 8 EditableMeshes) and EditableMesh oceans that ran badly on mobile. — [EditableMesh restrictions](https://devforum.roblox.com/t/editablemesh-restrictions/4566101); [Simulated Ocean with EditableMesh](https://devforum.roblox.com/t/simulated-ocean-with-editablemesh/3562339?page=2)
  - **Network.** Surf A Wave replicates its waves with RemoteEvents, and the developer reports lag. — [DevForum](https://devforum.roblox.com/t/roblox-barreling-ocean-wave-feeback/4460622)
  - **Project rule.** AGENTS.md already bans EditableMesh for crowds.
- **Wakes.** The MotoGP and Hydro Thunder wake (a strip that widens and fades) maps directly onto a Roblox Trail with a WidthScale and Transparency ramp. The emission-by-distance rule (Blood Stone) maps onto `Emit(n)` called every N studs. **[Roblox: yes]** — [ParticleEmitter reference](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter.md); [Trails guide](https://create.roblox.com/docs/effects/trails)

### Gaps
- I found nothing public on how Surf World Series built its UE4 waves, lip or spray, and no GDC or Unreal talk from Climax on it.
- I couldn't confirm Barton Lynch's engine; the Steam requirements list only DirectX 11.
- True Surf's whitewater technique isn't described beyond its goals.
- I didn't read the full Surf's Up course notes (Scribd) or the talk papers, only abstracts and a contents snippet.
- No 80.lv, ArtStation or Real Time VFX breakdown of a surf barrel or of surf spray turned up in my searches.
- I found no game-side technical write-up of mist blowing off the lip (offshore spray). The only emission rule is eriktier's hobby recreation.
- I don't know whether particle emitters or Beams parented to an animated Bone follow its animated pose. It needs a Studio test.

## 3. Which visual details sell "riding on water": carve spray and rooster tails, wake lines on the wave face, foam patterns, mist off the lip, how the board sits in the surface?

### Takeaway
What sells it is mostly layering and art direction, not physics:
- colour that shifts with wave height;
- foam that appears just after the break, with gaps along the wave;
- spray built as separate layers that are emitted by distance and look soft up close;
- wakes that widen and fade;
- weight: the rider visibly sinks after a big drop;
- lens hits when the camera crosses the water.

Critics punish uniform textures, pixelated close-up spray and water without surface detail.

### Cited Findings
- **Colour with height.** KSPS's water is remembered for a teal shift on the rising wave (a developer's reading, not documented). — [Time Extension](https://www.timeextension.com/news/2026/07/random-the-internet-is-going-crazy-for-this-early-2000s-activision-surfing-game); [The Water Museum on X](https://x.com/WaterMuseum_/status/2075321689441783862)
- **Texture variety.** **[review]**
  - KSPS's waves moved naturally, but its surface textures were too uniform (GameSpot, snippet).
  - Barton Lynch's water read as blue goo despite 60 fps (WTMG). — [GameSpot](https://gamespot.com/reviews/kelly-slaters-pro-surfer-review/1900-2880637/); [WTMG](https://waytoomany.games/2023/11/19/review-barton-lynch-pro-surfing/)
- **Spray up close.** **[review]**
  - KSPS's spray showed blocky, pixelated textures up close on GameCube. — [NWR](https://www.nintendoworldreport.com/hands-on-preview/2998)
  - **[documented]** MotoGP's spray looked like a few point sprites when the camera was inside it, which they fixed with a fog pulse rather than more particles. — [Shawn Hargreaves](https://www.shawnhargreaves.com/blog/motogp-spray-and-wakes.html)
- **Foam timing and break variation.** **[documented]**
  - In Horizon, foam appears just after the wave passes the "start breaking" curve.
  - A variation texture leaves gaps along each wavefront where the wave doesn't break, which looks natural. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- **Spray as separate layers.** **[documented, snippets]**
  - Surf's Up treats spray, splashes, drips and whitewater as separate particle categories. — [SIGGRAPH](https://history.siggraph.org/?p=141620)
  - An effects reel builds spray from sprites and mist from points. — [Vimeo (snippet)](https://vimeo.com/105314025)
  - Cinema 4D's liquid docs say most spray starts as foam thrown into the air, and classify particles as spray, foam or bubbles by how many liquid neighbours they have (an offline-sim reference). — [Maxon docs (snippet)](https://help.maxon.net/c4d/en-us/Content/html/Spray_Foam_Bubbles_Introduction.html.md)
- **Mist off the lip.** **[community]** Emit where the surface rises fast and is high. — [SideFX forum](https://www.sidefx.com/forum/topic/16664/?page=1)
- **Wake lines.** **[documented]**
  - Surf's Up generates surfboard wake trails on the wave. — [SIGGRAPH](https://history.siggraph.org/learning/making-waves-for-surfs-up-by-miller-bredow-kramer-hausman-shinners-et-al)
  - MotoGP's wakes widen and fade. — [Hargreaves](https://www.shawnhargreaves.com/blog/motogp-spray-and-wakes.html)
  - Hydro Thunder turns wakes into gameplay: drafting in the calm water behind a boat. — [Gemubaka](https://gemubaka.com/2012/05/07/making-waves-vector-units-matt-small-on-hydro-thunder-hurricane/)
- **How the rider sits in the water.** **[documented, interview]** After PAX feedback, Vector Unit changed the physics because boats didn't sink into the water enough after big drops. Deeper landings made big drops more dramatic. — [Gemubaka](https://gemubaka.com/2012/05/07/making-waves-vector-units-matt-small-on-hydro-thunder-hurricane/)
- **Hiding intersections.** **[community]** The seam where the wave mesh meets the ocean is hidden under whitewater. — [SideFX forum](https://www.sidefx.com/forum/topic/16664/?page=1)
- **Camera and lens.** **[documented]**
  - Surf's Up's camera was set up as if inside an airtight housing, with the clipping plane pushed out in front of the lens to get the documentary look. — [Nick Porcino's SIGGRAPH notes](https://nickporcino.com/meshula-net-archive/posts/post79.html)
  - MotoGP splattered raindrops on the lens. — [Hargreaves](https://www.shawnhargreaves.com/blog/motogp-spray-and-wakes.html)
  - Virtual Surfing rushes water over the camera as you enter the barrel. **[snippet]** — [PlayStation Store](https://store.playstation.com/concept/10002356)
- **Speed and feel.** **[dev claim]**
  - In Sword of the Sea, water makes the rider much faster, and haptics and sound make each surface feel distinct.
  - Matt Nava describes riding a wave as sitting on the boundary between our world and the world under the waves, which fits a shark breaching. — [PlayStation Blog](https://blog.playstation.com/2025/06/05/sword-of-the-sea-hands-on-report/)
  - Surf World Series says players feel the current push against the board. — [GameSpew](https://www.gamespew.com/?p=27372)
- **Roblox building blocks** **[documented]** (from the ParticleEmitter reference unless noted):
  - `Squash` gives non-uniform particle scaling over a particle's life (stretched droplets).
  - `LockedToPart` makes particles stick to the emitter.
  - `VelocityInheritance` passes on part of the parent's velocity.
  - `Drag` halves speed per set time.
  - `Shape`/`ShapeStyle`/`ShapeInOut` choose box, sphere, cylinder or disc, and surface or volume emission.
  - `FlipbookLayout`/`FlipbookMode`/`FlipbookFramerate` set up flipbooks, and `Emit()` fires a burst. — [ParticleEmitter reference](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter.md)
  - Trail: TextureMode Wrap or Static with TextureLength repeats the texture along the trail. Width comes from the distance between the two attachments, and Transparency is a sequence over the trail's lifetime. — [Trails guide](https://create.roblox.com/docs/effects/trails)
  - Beam: a cubic Bézier set by CurveSize0 and CurveSize1, with Segments, Width0/Width1, TextureMode and TextureLength, and FaceCamera. — [Beams guide](https://create.roblox.com/docs/effects/beams)

### Inferences
These map the surf details onto the shark's skimming and breaching moments. All are untested starting points, and every number needs tuning on phones. They sit on top of the wiki's existing splash rigs and two-Trail wake.

- **Fin spray, the equivalent of carve spray** **[Roblox: yes]**:
  - **Emitter.** One ParticleEmitter with `Rate` 0 on an attachment at the dorsal fin's waterline, firing `Emit(1–2)` every few studs travelled (Blood Stone's emission by distance).
  - **Droplets.** `Orientation` VelocityParallel plus `Squash` makes stretched droplets. Gravity-like `Acceleration` and a 0.25–0.5 s lifetime come from the waterfall tutorial's splash numbers.
  - **Direction.** Throw the spray up and towards the outside of a turn, scaling the count with speed × turn rate, so hard turns throw sheets and straight runs barely hiss.
- **Rooster tail when boosting near the surface** **[Roblox: yes]**: a narrow upward cone from the tail fin with a few large, high-`Drag` mist particles (the tutorial's mist uses drag 1.5 and SpreadAngle 25). Show it only while skimming at boost speed, so it reads as a reward.
- **Wake lines on the swell** **[Roblox: yes]**:
  - **Texture.** Trails with TextureMode Static or Wrap keep the texture fixed along the trail's length, so it reads as a line drawn on the water rather than a ribbon sliding with the shark.
  - **Lifetime.** Keep lifetimes short (the wiki's 0.7–1.6 s) so the 1–3-stud swell doesn't visibly lift the water out from under the line.
  - **Widening.** Widen with the attachments-at-maximum-width trick from the sibling notes. Those notes say WidthScale can't go above 1; I didn't check that on the Trail page, which doesn't document the range. That limit also matters for the wiki's outer wake, which is specified as "widening to 1.8×".
- **Foam collar at the waterline** **[Roblox: yes]**: the opaque water surface cuts the shark's body sharply. Hide that cut the way eriktier hid the seam between wave and ocean: flat foam particles (VelocityPerpendicular), or a short looped Beam, where the body crosses the surface while it skims.
- **Breach exit, the equivalent of an aerial off the lip:**
  - **Mist and sheet.** Emit mist and a spray sheet in proportion to upward speed (eriktier's rule, and the same signal as the wiki's splash strength).
  - **Drips.** Give the body a short trail of drips: a non-locked emitter on the shark for about 0.5 s after it clears the water (Surf's Up's "drips" layer).
- **Breach re-entry** **[Roblox: approximate]**:
  - **Weight.** Following Vector Unit, let a big re-entry dip visibly deeper before buoyancy recovers, but as a client-only visual offset, so the server's position checks aren't affected.
  - **Effects.** Pair it with the wiki's ring and foam layers.
- **Lens hit** **[Roblox: yes]**: when the camera crosses the surface (the wiki already pulses a blur), add a short ScreenGui droplet overlay that fades in about 0.5 s (MotoGP's and Virtual Surfing's lens water).
- **Fog pulse instead of more particles** **[Roblox: approximate]**: when the camera passes through a big breach splash, briefly tighten the fog or tint towards the spray colour, as MotoGP did. It costs less overdraw than adding particles.
- **Colour.** The KSPS teal-on-the-rise look can live on small dedicated meshes: a bow-wave mesh at the shark's snout, or a set-piece wave. It can't live on the ocean tiles, whose UVs are fixed while crests move.
- **Avoid close-up pixelation.** Give spray soft-edged, adequately sized textures, and shrink or fade spray particles that come near the camera rather than letting a 64-px sprite fill the screen. This lesson comes from the KSPS GameCube complaint.

### Gaps
- No surfing game has published a breakdown of its carve spray or rooster tail. The emission rules above are borrowed from boat, motorbike and film effects.
- I found no data on wake or foam persistence times in surfing games.
- No source measures how much lens droplets or haptics add to perceived water feel. That evidence is designer opinion only.

## 4. What runs on phones, and how?

### Takeaway
Rideable waves have run on phones since 2011 (Riptide GP) and 2018 (True Surf), and on even weaker hardware (the GBA in 2002, the 3DS in 2017). It works by authoring rather than simulating: True Surf blends pre-made 2D slice animations and used a single telephoto camera on mobile. The GBA's KSPS painted its water in 2D. On Roblox, the one barreling-wave project uses EditableMeshes and replicates them over RemoteEvents, which fits phones and bad networks poorly. A bone-animated wave segment driven from server time, plus Beams and pooled particles, fits the project's constraints better.

### Cited Findings
- **True Surf on mobile** **[documented, interview]**:
  - **Camera.** The mobile version used only a telephoto-lens view.
  - **Engine.** Its custom mobile-focused engine gave the VR version a good performance starting point, where starting from PC would have been harder.
  - **What VR added.** Free viewing from any angle, a camera inside the barrel, duck dives, two eyes at high resolution and frame rate, and new whitewater rendering that stays fast while covering most of the screen.
  - **Wave model.** Blended 2D slice animations (question 2).
  - **Price.** $19.99 on the Meta Horizon Store. — [Meta Quest blog](https://www.meta.com/blog/true-surf-launch/)
- **Riptide GP** **[snippet]**: launched in 2011 for Android Tegra 2 devices. Vector Unit's engine and wave tech came from its Xbox Live Arcade game Hydro Thunder Hurricane. Vector Unit pitched the game as sophisticated physics with console-class visuals. One reviewer said the water effects only impressed on newer devices (source page not identified). — [TouchArcade (blocked)](https://toucharcade.com/2011/10/20/riptide-gp-is-coming-next-week/); [Vector Unit blog (snippet)](https://www.vectorunit.com/blog-posts/2011/2/15/vector-unit-unveils-riptide-gp-at-mobile-world-congress.html)
- **Hydro Thunder's water** **[documented, interview]**: procedural normal maps, depth-based foam and adaptive LOD. Its physics computes lift and drag only for interactive objects such as hulls. — [Gemubaka](https://gemubaka.com/2012/05/07/making-waves-vector-units-matt-small-on-hydro-thunder-hurricane/)
- **KSPS on the Game Boy Advance** **[review]**: 2D-painted water with polygon surfers, praised as possibly the best water the writer had seen. The waves still differed by beach. — [Game Developer](https://www.gamedeveloper.com/design/videogame-classics-kelly-slater-s-pro-surfer-gba-)
- **Mantine Surf on 3DS (2017)**: a full wave-riding trick mode on handheld hardware. I found no technical detail. — [Bulbapedia (snippet)](https://bulbapedia.bulbagarden.net/wiki/Mantine_Surf)
- **SumbaSurf (2026)**: runs in browsers on phones, with six-player shared waves and barrels. It is landscape-only on phones, steering with the right thumb and buttons on the left. The tech isn't stated. — [Wavedash](https://wavedash.com/games/sumbasurf)
- **Barton Lynch on PC/console** needs at least a GTX 1050-class GPU and 8 GB RAM, so it is no phone reference. — [Steam](https://store.steampowered.com/app/1776170/Barton_Lynch_Pro_Surfing/)
- **Roblox: Surf A Wave** **[community]**:
  - The waves are EditableMeshes, currently replicated to each client with RemoteEvents, and the developer says this causes lag.
  - Adding foam was hard because EditableMeshes are limited; the developer thinks UVs or SurfaceAppearance might help.
  - The wave's colour doesn't blend with Roblox water even with matched material settings.
  - No performance or mobile numbers are given. — [DevForum, Mar 2026](https://devforum.roblox.com/t/roblox-barreling-ocean-wave-feeback/4460622)
- **Roblox Terrain water.** A builder says Terrain water waves reach only about 5 studs, too small to surf (user claim). Another says Terrain water would be hard to work with and look poor for a surf wave. — [DevForum 2021](https://devforum.roblox.com/t/how-would-i-make-a-surfable-wave-on-roblox/1374292); [DevForum 2025](https://devforum.roblox.com/t/how-to-make-a-surfable-wave/3133367)
- **Roblox engine constraints** (recorded in the project wiki and sibling notes):
  - On mobile, one emitter emits at most 100 particles per second. — [Particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters), cited in [wiki/systems/water.md](../../wiki/systems/water.md)
  - EditableMesh has strict client memory budgets; one report hit the limit at about 8 meshes. — [EditableMesh restrictions](https://devforum.roblox.com/t/editablemesh-restrictions/4566101)
  - Skinned meshes appear not to instance: one test went from 300 to over 1,000 draw calls. — [wiki/decisions.md](../../wiki/decisions.md)
  - Writing bones from Lua costs about 0.4–1 ms per 200 bones per frame on PC (forum test). — [DevForum](https://devforum.roblox.com/t/1159345)
- **Roblox animation playback** **[documented]**: Roblox sets `Bone.Transform` while skinned-mesh animations play, and scripts can also set it by hand. A rig without a Humanoid plays animations through an AnimationController with an Animator inside it. — [Bone reference](https://create.roblox.com/docs/reference/engine/classes/Bone.md); [Use animations (snippet)](https://create.roblox.com/docs/building-and-visuals/animation/using-animations)

### Inferences
- **Authored beats simulated on phones.** Every phone and handheld example uses authored or pre-made motion: slice blending, a 2D painted sea, or an engine tuned for one camera. That fits the project's rule that water is client-side decoration driven by server time.
- **Overdraw is the phone risk.** True Surf needed new whitewater once the camera could see it filling the screen in VR. The shark game has a free 3D camera, so expect the same: whitewater and spray must look fine from any angle and stay cheap when they fill the screen. Favour a few large, short-lived particles plus flat foam particles and textured Beams over dense particle clouds. This matches the wiki's 25-particle splash budget.
- **Where the CPU time goes on Roblox.** A set-piece breaking wave played by an Animator moves the per-frame bone work into the engine, instead of the Lua bone writes the swell uses. Whether engine-side playback of a few hundred bones is cheaper than Lua writes on a 2–3 GB phone is unmeasured. It should be measured, and recorded in the testing-and-performance page as p95 on a real phone.
- **Network.** Don't replicate wave geometry, as Surf A Wave does. Compute the animation time from server time (`TimePosition` from the elapsed time since a seeded start) on each client, like the wiki's swell. It then costs nothing on 150–300 ms connections.
- **Tiering.** Spray density, rooster tails and lens droplets can join the wiki's water tiers:
  - Tier 0: fin spray only, at half count.
  - Tier 1: fin spray, wake and breach mist.
  - Tier 2: adds the rooster tail and the fog pulse.

  These are suggested levels, untested.
- **A fixed camera for set pieces.** True Surf's telephoto-only mobile camera suggests that if the game ever adds a set-piece surfable wave, a constrained side-on camera during it would let the wave be authored for one view and hide the backs of meshes. That's a design idea, not a finding.

### Gaps
- No phone frame-time numbers exist for any surfing game, True Surf included, or for Roblox's Surf A Wave.
- I couldn't open the Riptide GP pages (TouchArcade returned 403), so the claim that its water impressed only on newer devices has no identified source.
- SumbaSurf doesn't say what it runs on or how it builds waves.
- No source compares the cost of Animator-driven bones with Lua `Bone.Transform` writes on Roblox mobile. It needs measuring.
- I found nothing on Mantine Surf's wave technique on 3DS.
