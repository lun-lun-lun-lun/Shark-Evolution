# How the best-looking games render the sea: colour, depth, foam and the horizon

Tags on every technique: **[NS]** works with only flat colours, textures, particles and see-through parts. **[NS-adapt]** the idea survives, but the mechanism must change. **[S]** needs custom shaders, a depth buffer or render targets.

How the sources were read: the Sea of Thieves and Horizon Forbidden West PDFs were extracted to text and read directly. Other pages were read through a fetch tool that returns a summary. **[snippet]** means only a search-result excerpt was seen. Text is paraphrased throughout. This file goes beyond `reports/Game water visuals and techniques.md`, and repeats that report only where a new fact needs its context.

## Case studies: what each game draws, fakes and spends budget on

### Takeaway
Public detail is deep for Sea of Thieves, Assassin's Creed III, Uncharted, Horizon Forbidden West, World of Warships and Super Mario Sunshine, and close to nothing for Raft, Stranded Deep, Hungry Shark World, Genshin, Wuthering Waves and Subnautica's surface. The best-documented games share a pattern: a cheap or baked base, then separate art-controlled layers for colour and foam. The most copyable ones for this project are Sunshine (fixed-function hardware), Assassin's Creed III (bakes and ramps) and Amikin Village (a stylised phone game with baked mesh data).

### Cited Findings

**Sea of Thieves (Rare, 2018)**
- The base is Tessendorf FFT, and the stylising is layered on top. Colour blends a deep colour toward a subsurface colour using view angle, sun direction and a wave-peak mask taken from the FFT's choppiness offsets **[S]**. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- Foam is generated at peaks and around intersecting objects, using depth comparisons in a window centred on the camera. It is progressively blurred with feedback so it disperses and gets softer, to suit the art style, and that soft mask is then blended with artist-authored textures **[S]**. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- The sky is cheap and art-directed: opaque cloud meshes with per-vertex lighting that approximates subsurface scattering, no ray marching, spread over a square several miles across and wrapped around the player with a synced wind offset. Distant clouds get an alpha threshold that sharpens their edges into a more cartoon look **[NS-adapt]**. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)

**Assassin's Creed III, IV and Black Flag Resynced (Ubisoft)**
- AC3 draws its look from a stack of diffuse, specular, normal map, reflection, depth and tint, refraction and SSS, and foam layers. Water comes in two shaders per patch: transparent with refraction in shallows, and opaque in deep water, where its naval battles were most limited on performance. They blend by opacity ramp at about 400 m, which avoids popping. — [fxguide](https://www.fxguide.com/?p=38193)
- AC4 added a long-range loading grid for ocean distances, support for all Beaufort levels instead of only those missions needed, per-mission control for designers, a third layer of small waves, better foam shading, and a new lagoon technique for continuity between depths, whose method is not described. — [fxguide](https://www.fxguide.com/?p=47179)
- The third wave frequency came from adaptive tessellation on next-gen consoles. The foam simulation has controls for how foam looks washing onto sand and collecting around rocks. — [Destructoid](https://www.destructoid.com/?p=130795)
- A GamingBolt headline called Black Flag's ocean fully physics simulated, which conflicts with the technical descriptions of precomputed FFT waves in AC3; treat it as marketing. — [GamingBolt](https://gamingbolt.com/?p=174808); [fxguide](https://www.fxguide.com/?p=38193)
- For the 2026 remake, Ubisoft's team said they "pushed the turquoise color tone of the water beyond reality" to match how players remembered it. They also list clearer transparency, better caustics, more realistic foam and bigger waves, and ray tracing adds small shimmers on the waves. — [80.lv](https://80.lv/articles/interview-the-tech-behind-assassin-s-creed-black-flag-resynced-s-seamless-open-world)

**Uncharted 3 and 4 (Naughty Dog)**
- Uncharted's water uses a bump map to jitter the normal, then a Fresnel term with artist-set start and end values to blend reflection and refraction. Depth colouring can be linear or exponential. One channel of the foam texture blends depth colouring with churn colouring, and the foam texture also modulates water depth for a pseudo-volumetric look **[S]**. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- Foam comes from a threshold on a gradient field and scrolls with the flow. Wave height modulates it, written as vertex colour when the final mesh is built. Foam can also be mixed into refraction to make muck. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- The mesh is geometry clipmaps with 16 patches per ring and vertex blending between levels. Wave grids fade out by distance. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- Uncharted 4's rapids talk (SIGGRAPH 2016) was only seen secondhand: a separate water engine, inexpensive effects [snippet], and wave particles adapted from Uncharted 3's ocean to rivers (hobby project's account). — [GamingBolt](https://gamingbolt.com/?p=273975); [Wave Particles project](https://github.com/acskyline/wave-particles-with-interactive-vortices)

**Horizon Forbidden West (Guerrilla, 2022)**
- Guerrilla cites precedents for baked seas: Killzone 3's streamed mesh ocean and the looping Houdini sea in Call of Duty: WWII. Its own sim is baked and bent to fit a long coastline. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- Foam timing is tied to wave age. In the deformation texture the water starts rising at V 0.27, steepens at 0.4, and curls over and turns to foam at 0.5, so the break point travels along the wavefront as the animation parameter rises **[NS-adapt]**. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

**World of Warships (Wargaming/Lesta)**
- One algorithm covers near, middle and far. Particles carrying height and foam deform the surface. Reflection coordinates come from projecting the reflection vector onto the far clip plane, which costs much less than screen-space reflections **[S]**. — [Wargaming](https://wargaming.com/en/news/siggraph-2016/); [80.lv](https://80.lv/articles/the-tech-behind-world-of-warships)
- Author credits conflict: Wargaming credits Yury Kryachko, while a SIGGRAPH archive listing shows other names [snippet]. — [SIGGRAPH archive](https://history.siggraph.org/?p=87572)

**Wind Waker and Super Mario Sunshine (Nintendo, 2002)**
- Sunshine draws one 64×64 texture twice, with the second copy scrolling in only one dimension and added at twice the strength. The two layers make a moiré pattern that bubbles and shifts **[NS-adapt]**. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine)
- Its mip chain is hand-authored: level 0 is empty, so water stays clear around the camera and doesn't look repetitive; level 1 is medium strength; level 2 is the brightest and forms a shiny far band, which the author believes fakes sky reflection at about 20 degrees. An alpha test discards brightness between 0.13 and 0.92, leaving only bright highlights **[NS-adapt]**. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine)
- The trick depends on render resolution: at higher resolutions in the Dolphin emulator it can break without a mip bias, and its sparkles vanish if the emulator regenerates mips. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine); [Dolphin forum](https://forums.dolphin-emu.org/Thread-super-mario-sunshine-water-sparkles-effect) [snippet]
- A port of a Wind Waker analysis uses a solid cornflower-blue base with offset light and dark bands from one texture, through a compound-sine warp. — [love-water](https://github.com/elliottt/love-water)
- A Polycount observer says Wind Waker's foam never changes shape and only deforms within a limit, and guesses it is a static texture with noise-warped UVs [snippet; a guess]. — [Polycount](https://polycount.com/discussion/comment/2502375)
- A modern recreation (not Nintendo's code): flat plane, world-fixed UVs, a foam texture painted with a soft airbrush under a contrast adjustment, sampled a second time at a (0.5, 0.5) offset as a darker layer, warped by a 128-pixel noise map, and faded out with distance. Two averaged sine waves supply the height. The author calls the foam texture the core of the effect. — [Zi thread](https://threadreaderapp.com/thread/1747121056555446353)

**Phone and Unity references**
- Amikin Village (stylised phone game): one shader, no runtime simulation. Houdini bakes three values into the water mesh: wave path distance (phase), a wave mask (damps waves behind obstacles) and vertical distance to the bottom, found by raycast. A 1D ramp shapes wave height. Foam uses a second ramp around the phase, in three layers: wave front, tail and rollback **[S, but the bake is NS-adapt]**. — [BitReal blog, 2026](https://bitreal.github.io/Technical-Art-Blog/2026/03/04/ocean_waves_shader.html)
- Unity's Boat Attack, described as mobile optimised with no compute, reads absorption and scattering from one ramp texture, using depth as the horizontal coordinate. The repo includes a baked `WaterDepth.png`, though how it feeds the shader was not confirmed [snippet]. — [Boat Attack mirror](https://plastichub.unity.cn/unity-tech-cn/BoatAttack/src/commit/6b4d25b2-dd3f-4577-9e07-a5ce986b4b34...Packages/com.verasl.water-system/Shaders/WaterCommon.hlsl); [GitHub](https://github.com/unity-technologies/boatattack)
- A Roblox DevForum water (2023) used mesh deformation, a one-time downward raycast from the bones to raise shore contrast, Substance normal and roughness maps, a splatter texture painted with a brush whose offsets follow the waves, and particles. Replies praised it as nearly a custom shader, and also said it was too opaque and that its rising particles looked like boiling **[NS]**. — [DevForum](https://devforum.roblox.com/t/feedback-stylized-animated-water/2580001)

**Thin public material**
- Ghost of Tsushima: Sony's blog mentions only particle links, such as leaves and blood drifting with the current and lanterns bobbing. A forum analysis claims overlapping sines plus Fresnel, which is unverified. — [PlayStation Blog](https://blog.playstation.com/?p=345372); [NeoGAF](https://m.neogaf.com/threads/graphics-analysis-ghost-of-tsushima.1597526) [snippet]
- Breath of the Wild: a fan recreation notes the camera stays above the surface because Link can't dive, and that the game has no caustics. — [80.lv](https://80.lv/articles/caustic-surface-production-guide)
- Wuthering Waves: forum replies guess a plane with a custom shader, with render targets for interaction, and suggest keeping water under 20% of the frame. This is unverified personal opinion. — [Unreal forum](https://forums.unrealengine.com/t/trying-to-understand-and-recreate-the-water-system-shader-techniques-used-in-wuthering-waves-within-unreal-engine-5/2722750)
- Abzu: the talk exists but its slides were not readable. — [GDC Vault](https://www.gdcvault.com/play/1024409/Creating-the-Art-of-ABZ)
- Skull and Bones: the GDC talk's listing is gated. — [GDC Vault](https://gdcvault.com/play/1029230/Making-Waves-for-Skull-and)

### Inferences
- The games split into two families. Realistic seas derive masks from a simulation and then art-direct them. Sunshine and Wind Waker author the result directly in textures. Only the second family maps onto Roblox, and it is the family with the most stylised acclaim per unit of hardware.
- Summary of what survives:

| Technique | Source game | Tag | No-shader version |
|---|---|---|---|
| Colour varies with distance | Sunshine | NS-adapt | Rings of parts or textures with different colours, since mips can't be authored |
| Tint and opacity ramps by shore distance | AC3 | NS-adapt | Baked into vertex colour or a colour map |
| Opaque water far out, transparent near | AC3 | NS | Part transparency by ring |
| Soft mask times painted texture | Sea of Thieves | NS-adapt | Flipbook frames with both baked in |
| Layered moiré texture | Sunshine, Wind Waker | NS-adapt | Two scrolling see-through layers; check the overdraw cost |
| Height and foam particles | World of Warships | NS | Pooled particles, foam only |
| Baked distance to the bottom | Amikin Village | NS-adapt | Vertex colour on a static mesh |
| Depth-buffer contact foam | Sea of Thieves | S | Spawn at known objects from game data |
| Jacobian and blur-feedback foam | Sea of Thieves, Crest | S | CPU test on swell, then a flipbook |
| Refraction, screen-space reflection, LEAN | Various | S | None |

### Gaps
- No technical source found for Raft, Stranded Deep, Hungry Shark World, Subnautica's surface, Genshin Impact's sea, or Wuthering Waves' sea. A third-party Genshin breakdown says only that screen-space reflections are used mainly on water, and its reliability is unknown ([Parsers.vc](https://parsers.vc/news/250124-the-art-of-game-rendering--a-deep-dive-into)).
- Nathan Gordon's original Wind Waker article returned HTTP 403 on two URLs, and archive access was blocked, so Wind Waker's actual vertex and texture details remain second-hand.
- Atlas's GDC 2019 PDF exceeded the fetch limit. Skull and Bones and Abzu talks are gated. Uncharted 4's slides were not read.

## Depth and shallows colour: turquoise to deep blue

### Takeaway
Only a few documented methods need no depth buffer, and all of them bake or paint: tint ramps driven by a baked shore-distance map (AC3), depth raycast into mesh data (Amikin Village), biome tints (Minecraft), and real see-through layers over a coloured seabed. Nothing stops the same bakes being done offline for Roblox, because the seabed is known ahead of time. Community reports say vertex colours work on imported MeshParts, which closes a gap left by the earlier report.

### Cited Findings
- **Depth-buffer method [S]:** Uncharted colours refraction by the distance between surface and background, linearly or exponentially. Boat Attack looks up a ramp by camera-depth distance. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478); [Boat Attack mirror](https://plastichub.unity.cn/unity-tech-cn/BoatAttack/src/commit/6b4d25b2-dd3f-4577-9e07-a5ce986b4b34...Packages/com.verasl.water-system/Shaders/WaterCommon.hlsl) [snippet]
- **Baked ramps [NS-adapt]:** AC3's shallow water is partly transparent and lighter. A textured RGB ramp sets tint and a second ramp sets opacity, both driven mainly by distance to shore, until the seabed shows. — [fxguide](https://www.fxguide.com/?p=38193)
- **Baked mesh data [NS-adapt]:** Amikin Village raycasts down to the terrain at bake time and stores the result in the water mesh. — [BitReal blog](https://bitreal.github.io/Technical-Art-Blog/2026/03/04/ocean_waves_shader.html)
- **Options in one asset:** a commercial Unity stylised water shader lets the user drive depth from scene depth, a baked texture or vertex colours, which shows these are treated as interchangeable. — [Unity forum](https://discussions.unity.com/t/stylized-water-shader-desktop-mobile-vr-built-in-rp/639248?page=25) [snippet]
- **Height map blending:** Triton's author describes a height map or depth data driving alpha as a function of water depth, and also damping waves in bays and amplifying them near shore. — [Kane 2014](https://www.gamedeveloper.com/programming/3d-water-effects-here-s-what-s-involved-)
- **Biome tint [NS]:** Minecraft sets water colour per biome: warm ocean #43D5EE, lukewarm #45ADF2, default ocean #3F76E4, cold #3D57D6, frozen #3938C9, swamp #617B64. Underwater fog has its own colour per biome: #041F33 warm, #041633 lukewarm, #050533 default, cold and frozen, #232317 swamp. — [Minecraft Wiki](https://minecraft.wiki/w/Water)
- **Roblox vertex colours [NS]:** a 2024 DevForum tutorial says vertex paint exported as FBX carries into Studio on a MeshPart and multiplies with the part's `Color`, and that new meshes default to a grey tint that should be set to white. Colour exists only at vertices, so detail follows mesh density. — [DevForum](https://devforum.roblox.com/t/3050119)
- Older reports say vertex paint fails on SpecialMesh but works on MeshPart, that OBJ drops vertex colours, and that an FBX can come in with black faces until its vertex colour palette is removed. — [DevForum](https://devforum.roblox.com/t/vertex-painting-is-broken-for-specialmeshes/810715); [DevForum](https://devforum.roblox.com/t/fbx-mesh-part-has-black-faces-on-import/682347) [snippet]
- **Shore width varies with slope:** Crest's shoreline foam uses a depth threshold, not distance to shore, so its band is wider on gentle slopes. — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/water-appearance.html)
- **Tuned fog over shallow scattering:** Crest deprecates its shallow scatter colour in favour of tuned depth fog, with separate colours for looking straight down and at grazing angles. — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/water-appearance.html)
- **Colour beyond reality:** Black Flag Resynced deliberately over-saturated its turquoise for the remembered look. — [80.lv](https://80.lv/articles/interview-the-tech-behind-assassin-s-creed-black-flag-resynced-s-seamless-open-world)

### Inferences
Ranked for Shark Evolution, cheapest first. All are NS. None has been measured on a phone.
1. **Tint the seabed itself.** The map has terraces and the surface is see-through, so colouring terraces by depth (pale sand, turquoise, azure, navy) gives shallows colour with no data on the water. Terraces read as contour bands, which suits bricks.
2. **Keep the existing depth sheets** for the fade with depth, as they already do AC3's opacity job.
3. **A static shallows mesh with baked vertex colours** over the near-shore area, raycast from the map data at build time, as Amikin Village does. It adds one see-through layer near shore, and it needs a Studio test for three unknowns: whether vertex alpha works, whether vertex colours survive on see-through parts, and how they look at the lowest graphics level.
4. **A painted colour map** on the same mesh if vertex density is too coarse. AC3's coastal foam was happy at about 8 m per texel, so a low-resolution bay map is likely enough.
5. **Zone tint on the camera:** change the surface `Color` and fog as the camera crosses named zones, as Minecraft's per-biome values do. It costs one property change per zone step.

Push the shallows hue past what looks natural, as Ubisoft did.

### Gaps
- Whether vertex colours survive on skinned MeshParts, which is what the swell patch is, wasn't found. The tutorial doesn't cover it.
- AC4's lagoon technique is named but not described anywhere found.
- How Minecraft blends colours across biome edges isn't in the page read.
- How Sea of Thieves draws its turquoise around islands wasn't found. The SIGGRAPH paper describes only deep and subsurface colours.
- A search summary described stylised water blending two colours by depth, reading flat and cartoon when the colours sit close together and more tropical when they are further apart. Its source page wasn't identified, so it isn't cited as a finding.

## Foam: placement, drivers, textures, ageing and hiding the stamp

### Takeaway
Every strong foam system separates a soft, low-detail mask (where and how much) from a painted, detailed texture (what it looks like). AC3 stores coarse, sparse and medium foam in three channels and lets one ramp pick the mix, which is the single best idea to copy. Foam should be sparse in calm water, should vary with sea state, and needs either a world-space anchor or a second noise scale to avoid looking stamped.

### Cited Findings

**What drives it**
- **Wave peaks and folding [S]:** Sea of Thieves uses Tessendorf's method. Crest detects pinched crests and deposits foam there. Earlier project notes judged a CPU analytic version unlikely to fire on a gentle swell. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf); [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/water-appearance.html); [project notes](../Game%20water%20visuals%20and%20techniques/surface_rendering_techniques.md)
- **Wave height:** Uncharted scales foam by wave height, written to vertex colour. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- **Wave age [NS-adapt]:** Horizon turns the wave to foam at a fixed point in its animation. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- **Contact:** Sea of Thieves foams intersecting objects **[S]**; World of Warships has particles carry both height and foam **[NS-adapt, foam part]**. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf); [Wargaming](https://wargaming.com/en/news/siggraph-2016/)
- **Baked shore [NS-adapt]:** AC3 samples terrain height at 512×512 over a 4 km square, about 8 m precision. Two height maps (above and below water) get Gaussian blurs and Perlin noise to spread foam and fade it along the coast. — [fxguide](https://www.fxguide.com/?p=38193)
- **Near-shore gain:** foam grows as waves approach the coast, and generated foam sits behind the peaks of rough waves and fades quickly. — [Kane 2014](https://www.gamedeveloper.com/programming/3d-water-effects-here-s-what-s-involved-)
- **Mesh strip with one coordinate [NS-adapt]:** A Thief's Melody puts a foam mesh round each island with V = 0 on the sea edge, 1 at the shoreline and 2 inside the island. A new island copies and edits the mesh, so no island needs its own UV work. — [Game Developer](https://www.gamedeveloper.com/programming/how-to-create-a-semi-procedural-cartoon-foam-shader)
- **Top-down outline capture [S]:** Croakwood renders what intersects the water from above, terrain in green and objects in red so each gets its own look, then derives a distance field. Parkitect's simpler depth compare can't move waves toward the shore and looks painted on objects. — [Croakwood devlog](https://www.texelraptor.com/blog/croakwood-devlog-5)
- **Painted intent:** Flotsam tried shader foam (visible only from the camera side, wrong for top-down), then mesh foam, then metaballs, then animated textures that move with the water. — [80.lv](https://80.lv/articles/defining-the-look-of-the-water-in-unity)

**What the textures look like**
- AC3 keeps three greyscale maps, coarse, sparse and medium, in R, G and B. A colour ramp picks the mix: a ramp value of 0.1 is mostly coarse, while 0.8 is all coarse and sparse with about half the medium. Artists adjust only the ramp. — [fxguide](https://www.fxguide.com/?p=38193)
- A Thief's Melody paints a distance-transform texture in Krita with Build-up mode, Greater blend, a soft brush with linear falloff and Wrap Around, so strokes merge into connected lines that threshold cleanly. — [Game Developer](https://www.gamedeveloper.com/programming/how-to-create-a-semi-procedural-cartoon-foam-shader)
- Nimue tested foam-line designs as overpaints on a screenshot and chose the one with the widest range of movement in its pattern, built to resemble a hand-drawn line. — [80.lv](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- Crest offers Foam Scale, Feather (how gradually foam fades at its edges), Tint and optional normals made from foam values, plus a separate underwater bubble layer with parallax and its own colour. — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/water-appearance.html)

**How it ages**
- Sea of Thieves blurs each frame **[S]**. AC3 runs dispersal in real time with a per-Beaufort foam decay. Crest balances strength against fade rate, with lower rates keeping foam around longer, and simulates at 30 Hz by default. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf); [fxguide](https://www.fxguide.com/?p=38193); [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/water-appearance.html)
- A Thief's Melody thins foam by adding V to the threshold: wide at the shore, thinner toward the sea, then clipped away. — [Game Developer](https://www.gamedeveloper.com/programming/how-to-create-a-semi-procedural-cartoon-foam-shader)
- Amikin Village splits shore foam into wave front, tail and rollback layers. — [BitReal blog](https://bitreal.github.io/Technical-Art-Blog/2026/03/04/ocean_waves_shader.html)

**How it avoids looking stamped**
- **World anchoring:** the Wind Waker recreation fixes foam UVs to world position so the mesh can follow the camera without moving the pattern. — [Zi thread](https://threadreaderapp.com/thread/1747121056555446353)
- **Second-scale noise:** Nimue offsets wave UVs with a large panning noise and uses a second sample at different tiling, speed and direction to vary normal strength across the sea. A Thief's Melody perturbs frequency and coordinates with world-space noise. — [80.lv](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue); [Game Developer](https://www.gamedeveloper.com/programming/how-to-create-a-semi-procedural-cartoon-foam-shader)
- **Two scales:** Crest samples foam at two LOD-tied scales and blends them. — [Crest system notes](https://crest.readthedocs.io/en/4.23.0/user/system-notes.html)
- **Fade with distance:** foam looks busy and repetitive far away, so the recreation fades it. — [Zi thread](https://threadreaderapp.com/thread/1747121056555446353)
- **Merging:** Flotsam's metaballs and Croakwood's distance field let nearby foam join, so shapes aren't identical. — [80.lv](https://80.lv/articles/defining-the-look-of-the-water-in-unity); [Croakwood devlog](https://www.texelraptor.com/blog/croakwood-devlog-5)
- **Don't store fine detail per vertex:** Horizon's vertex-colour foam couldn't be smaller than a triangle, which caused foam popping on the front of breaking waves. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

### Inferences
- **AC3's channels without a shader:** the ramp can't run live, but the idea can be baked. Author coarse, sparse and medium foam, then pre-render a few mixes into the flipbook frames, keyed to sea state, and choose by starting frame. The project's `FxFoamAge` ageing flipbook is already close to this ramp in time.
- **Shore foam without a shader:** build the foam strip mesh once with the V rule from A Thief's Melody. Play a baked loop of lines moving shoreward on it through material-variant frames, the way the ripple frames work. A single loop repeated along a long beach will show, so bake a few loops, offset V per segment, and let segments differ in width.
- **Anti-stamp for particles (untested):** several texture variants, random rotation and stretch along the wind, overlap so outlines merge, and alpha that opens holes as it ages. World-anchored patterns are unavailable to particles, so variety has to do that job.
- **Calm sea discipline:** Sea of Thieves shows foam only at contacts in calm water, and the project's motion brief puts real whitecaps at a few percent of the sea at most ([water.md](../../wiki/systems/water.md)). Default to very little foam, and spend it where a shark, boat or shore explains it.
- **Avoid a boiling read:** the DevForum feedback shows rising particles over water read as boiling. Foam particles should lie flat.

### Gaps
- No measured foam coverage, opacity or lifetime numbers were found for any shipped game, apart from AC3's keyframe levels.
- Sea of Thieves' actual foam textures are not published. The paper says only that artists authored them.
- Wind Waker's foam method remains a community guess.

## The horizon and far sea: tiling, fog, LOD and the seam

### Takeaway
The common recipe is cheaper far geometry, a colour match with the near surface, detail fading well before the switch, and fog or haze that swallows the edge. The strongest published warning comes from Wargaming: a plainly simplified far sea hurts the sense of scale, so the far tier must still hint at wave structure. Sunshine's bright far band shows that distance can stand in for view angle, an idea fixed-function hardware managed and Roblox can copy with rings of parts.

### Cited Findings

**Far geometry and the seam**
- Unreal fills from the last tile to the horizon with a low-vertex far mesh placed just below the ocean's base height, which limits clipping and hides seams. Its far material can be simple as long as it matches the tiled water's colour. Extent in Tiles defaults to 64 and Tile Size to 2400 units. — [Unreal docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-meshing-system-and-surface-rendering-in-unreal-engine)
- Unreal's LOD rings halve vertices per level and morph tiles rather than popping. — [Unreal docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-meshing-system-and-surface-rendering-in-unreal-engine)
- Crest uses concentric rings at power-of-two scales, interpolating LOD data with a blend factor, and its author describes an extra strip of triangles at the boundary to extend to the horizon. — [Crest system notes](https://crest.readthedocs.io/en/4.23.0/user/system-notes.html); [Crest mirror](https://gh.r-mj.com/Nashnir/crest-oceanrender) [snippet]
- AC3 blends transparent near water to opaque far water with an opacity ramp at about 400 m. — [fxguide](https://www.fxguide.com/?p=38193)
- Nimue masks waves out by distance, spawns high-res planes near the centre and low-res ones beyond, and gives distant planes a simpler material with no displacement. — [80.lv](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- Unity's terrain guidance on the same seam: fade foreground detail so that fade start plus fade length equals the switch distance, so the transition coincides with the change. — [Unity Shader Graph docs](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.3/manual/Shader-Graph-Sample-Terrain-Solutions.html) [snippet]
- Earlier notes cover War Thunder's flat far quad, with only its largest cascade, no refraction and blurred reflections. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)

**Hiding repetition**
- Wargaming rejected a simplified far sea because it worsens the sense of scale, and avoided hardware mipmapping in wave synthesis to reduce visible repeats, using its anti-aliasing to suppress the added noise **[S]**. — [Wargaming](https://wargaming.com/en/news/siggraph-2016/)
- Ubisoft's La Forge reports that Perlin-noise blending leaves periodicity visible when weak and distorts the ocean when strong, and that several sub-spectra still repeat in low-frequency waves. Its fix blends three randomly chosen hexagons per texel **[S]**. — [La Forge 2024](https://www.ubisoft.com/en-us/studio/laforge/news/5WHMK3tLGMGsqhxmWls1Jw/making-waves-in-ocean-surface-rendering-using-tiling-and-blending)
- A three.js ocean developer reports that fog, textured colour variation, muted colours and partial reflectivity together hid tiling, and suggests that an ocean-level camera may need only a couple of grid sizes and one texture size **[NS]**. — [three.js forum](https://discourse.threejs.org/t/large-ocean-plane-optimizations-and-stylizations/68987)
- Sunshine empties its nearest mip so that the near field, where repetition shows most, has no pattern at all **[NS-adapt]**. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine)
- Unity's docs rank tile-breakup methods: rotation, procedural and hex-grid, with hex-grid the most effective and most expensive in texture samples. — [Unity Shader Graph docs](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.3/manual/Shader-Graph-Sample-Terrain-Solutions.html) [snippet]

**Sky and fog**
- Fog is the standard way to remove the sharp break between sea and sky, a practice as old as hiding far geometry in early games. — [Ember proposal](https://blueprints.launchpad.net/ember/+spec/ember-infinite-horizon); [Cesium](https://cesium.com/blog/2015/11/12/fog/)
- Nimue blends two scattering colours by camera distance, blue near and orange far, and masks reflections by distance with two roughness values. — [80.lv](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- Sirena Beach in Sunshine tints its far band yellow, so a level's sky colour reaches the sea through one texture. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine)

### Inferences
- **Distance stands in for angle.** For a camera near sea level, the distance to a point on the sea maps closely to view angle. So a colour change on an outer ring imitates Fresnel. This is what Sunshine's mip chain does and what ring parts can do on Roblox without a shader.
- **A suggested far-sea recipe (NS, untested):**
  1. **Near patch:** the ripple flipbook, as now.
  2. **Frame:** muted, lower-contrast static map at a larger scale, not flipping, with colour shifted slightly toward the sky. Larger `StudsPerTile` at a non-integer ratio to the near tile would stop the two grids lining up.
  3. **Bright ring:** a sky-tinted lighter band at a chosen distance, recoloured with time of day, like Sunshine's band.
  4. **Haze:** fog colour equal to the horizon sky, so the frame's edge dissolves.
- **Keep some wave structure out far,** as Wargaming argues. A large soft variation (cloud shadow or wind patches), baked at very low frequency, gives scale and breaks repetition. It must not be flat, or big sharks will look like they sit on a model.
- **Seam method:** match colours in a table per time of day (the wiki already records steps of 7–31 levels from a colour mismatch), place the far parts just below the near surface as Unreal does, and fade ripple contrast before the seam, using Unity's rule that fade start plus length equals the switch distance. The fade itself can't be per pixel, so bake it into the near patch's map edge, or step it in rings.
- **Opaque far water from above:** AC3 shows this is acceptable far out, and it would cut transparent overdraw. It relies on the colour match working at all times of day.

### Gaps
- No published horizon method was found for Sea of Thieves, Black Flag, Horizon or Ghost of Tsushima. fxguide and Malan don't discuss it.
- Nobody publishes a measured distance at which tiling becomes visible.
- Whether Roblox's `Atmosphere` haze blends the far frame well enough on a low-end phone needs testing. The sources here are not Roblox-specific.

## Sparkle, sky reflection, Fresnel and fake crest light

### Takeaway
Glints get their impact from contrast and rarity: keep only the top brightness values, and keep the water behind them dark. Fake crest glow comes from cheap tests using sun direction and wave shape, and nearly all of it can be baked into the frames. Grazing brightness can be authored into textures by distance, as Sunshine did on hardware that lacked per-pixel shaders.

### Cited Findings
- **Big sun path [S]:** Sea of Thieves uses an area specular, the closest point on a sphere, to produce a large reflection of a low sun. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **Thresholded glints:** a game developers' forum describes comparing an animated normal map against a cutoff, adding a sun dot product for a hotspot, and making the floor very dark for contrast. — [GameDev.net](https://gamedev.net/forums/topic/614608-specular-highlights-on-water) [snippet]
- **Alpha-test highlights [NS-adapt]:** Sunshine discards middle brightness and adds its second layer at double strength, which gives near-blooming highlights. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine)
- **Journey's vocabulary:** the sand shader splits a broad highlight (John Edwards' term is ocean specular, built with Blinn-Phong in a reimplementation) from sparse random glitter, which also shows in shade. Edwards reports plain specular glitter was too spread out and overwhelming, and the talk's outline lists sharpened mipmaps and anisotropic masking. — [Zucconi](https://www.alanzucconi.com/2019/10/08/journey-sand-shader-1/); [World Weaver](https://worldweavertagdb.blogspot.com/2013/11/seas-of-sand.html) [snippet]; [Polycount](https://polycount.com/discussion/125544/the-technical-art-behind-journey) [snippet]
- **Cheap sparkle on foam:** Nimue's whitecap sparkle reuses its noise samplers, so it adds little cost. — [80.lv](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- **Crest glow [S]:**
  - AC3 judged full SSS too expensive, and uses view, sun and slope to shift local shallowness (tint and opacity) instead. — [fxguide](https://www.fxguide.com/?p=38193)
  - Sea of Thieves masks by peak. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
  - Nimue reuses wave normals as a fake. — [80.lv](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- **Fresnel as two colours:** Crest has one scatter colour looking straight down and one at grazing angles. Uncharted exposes Fresnel start and end to artists. — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/water-appearance.html); [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- **Reflection without rendering a reflection:** Sunshine stores sky glare in textures. World of Warships projects onto the far plane **[S]**. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine); [Wargaming](https://wargaming.com/en/news/siggraph-2016/)
- **Toy-brick glint:** LEGO Builder's Journey's animated water tiles reportedly catch overhead lights through ray tracing on PC only, and the game also runs with this off. — [Press report, outlet not confirmed, likely PC Invasion](https://www.pcinvasion.com/?p=274135) [snippet]

### Inferences
- **Crest glow is already partly baked:** the project's colour map carries light crest streaks. Pushing them slightly toward a cyan or green tint, not white, would read as light passing through a crest rather than foam.
- **Glints for the lowest graphics level (NS-adapt, untested):** the wiki records that low quality reduces specular to white smears. Replace it with a small pool of bright, short-lived particle sparks spawned only along the sun's reflection line, and only on sun-up, with rarity and a darker sea doing the work. Pair with a flipbook map that holds a few bright pixels per frame, to mimic Sunshine's highlights.
- **Glitter should be separate from the broad path,** as Journey splits them, so one can be cut on weak phones without losing the other.

### Gaps
- No direct source was found on how any stylised mobile game draws sparkles without shaders.
- Sea of Thieves' sky reflection method isn't in the paper.
- Whether Roblox reduces particle `LightEmission` on low quality wasn't researched here.

## Stylised water and what suits a toy-brick world

### Takeaway
Stylised seas look good for a few repeatable reasons: a small set of flat, confident colours pushed beyond reality, foam treated as the main graphic element, believable underlying motion, and one small noise texture reused everywhere. For bricks, the closest evidence is thin but points the same way: a plain colour language (Minecraft) and stepped animation (LEGO Builder's Journey).

### Cited Findings
- **Stylise on a correct base:** Rare's Mark Lucas says that starting from a photoreal base lets artists stylise anywhere while the water still behaves like water. — [MCV](https://www.mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/)
- **Soft foam by choice:** Rare's blur serves softness as much as dispersion, because that suits its style. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **Sea of Thieves' general rules (secondhand from the GDC talk):** simplify everything, build complexity by combining simple objects, simplify photo reference by hand, and treat changes of light as an often overlooked way to change mood. — [Habrador](https://blog.habrador.com/2018/08/stylized-graphics-fortnite-sea-of-thieves.html)
- **Few layers, flat base:** the Wind Waker port uses a flat base plus light and dark bands. — [love-water](https://github.com/elliottt/love-water)
- **One noise, reused:** Nimue samples one noise texture four times for most visual features and advises building many features from one small noise. — [80.lv](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue)
- **Blocky colour language:** Minecraft's table above shows how few values are needed for distinct waters. It keeps a dark fog colour alongside each surface colour. — [Minecraft Wiki](https://minecraft.wiki/w/Water)
- **Bricks:** a player review says LEGO Builder's Journey animates water and swamp bubbles at 8 fps to mimic stop motion, and press says the water is animated tiles and the bricks carry wear like dust, scratches and fingerprints. — [TrueAchievements reviews](https://i2.trueachievements.com/game/LEGO-Builders-Journey/reviews) [snippet]; [Press report](https://www.pcinvasion.com/?p=274135) [snippet]; [Brick Fanatics](https://www.brickfanatics.com/builders-journey-features-the-most-accurately-rendered-lego-yet) [snippet]
- **Cheap tools can read as premium:** a Roblox creator's texture-and-particle water was mistaken for a custom shader. — [DevForum](https://devforum.roblox.com/t/feedback-stylized-animated-water/2580001)

### Inferences
- **For a toy world, make the water a designed object, not a simulation.** That argues for:
  - flat bands of saturated colour, hard-edged, stepped by terrace depth;
  - glossy plastic highlights rather than fine ripples;
  - foam as bold, hard-edged shapes, with Wind Waker's light and dark pair;
  - moderate use of stepped animation. Stepping the ripple frames lower (for example, near 8–12 Hz) would read as stop-motion and also cut material swaps, which the wiki notes are not free on skinned meshes.
- **The trade-off to resolve with the user:** soft Sea of Thieves foam and hard-edged Wind Waker foam are both proven. The project's current particle foam is realistic in its reference (churn to lace), which may clash with a stud world on close view. A side-by-side test would settle it.
- **Avoid the look of a tiled floor:** bricks invite a grid, but a visibly grid-aligned sea exposes tiling. Keep the grid in the seabed and rocks, and keep the waves curved.

### Gaps
- No developer source on LEGO Builder's Journey's water was readable: its coverage returned 403 or only snippets.
- No brick-styled or Roblox game with a developer write-up on sea colour turned up.
- Bad North and Townscaper water searches found nothing.
- A search summary attributes to Matt Nava a 2016 remark that an early Abzu demo's surface was opaque, and that the release added reflection, distortion, transparency and height fields. The likely source pages (GamesBeat, DualShockers) couldn't be read, so it isn't cited as a finding.

## What varies across the world, time and weather

### Takeaway
Variation is mostly a small set of controlling numbers driven by state: sea state, cloud cover, biome colour and time of day. AC3's Beaufort table is the clearest model to copy, and it needs no shader as a concept because it only interpolates values.

### Cited Findings
- **Sea state table:** in AC3, levels 0–12 each set surface scale, height scale, choppiness and foam decay, with values interpolated between levels. Foam keyframes sit at 0, 3, 7 and 12. — [fxguide](https://www.fxguide.com/?p=38193)
- **Three moods:** Sea of Thieves changes foam generation, dispersal and texture blend for calm, normal and stormy water. Calm water foams only around objects. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **Cloud cover by zone:** Rare's level artists place radial high- and low-pressure areas that push clouds away or gather them, and cloud offsets are synced so all players see the same sky. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **Time of day legible on water:** Rare says you can nearly read the time of day from the sea. — [MCV](https://www.mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/)
- **Regions by art alone:** Shacknews describes Sea of Thieves' four regions as each having its own personality through visuals, but gives no water tints. — [Shacknews](https://shacknews.com/article/109011/shacknews-best-art-style-of-2018-sea-of-thieves)
- **Per-mission art direction:** AC4 designers can set the ocean's look per mission. — [fxguide](https://www.fxguide.com/?p=47179)
- **Biome tint and fog:** Minecraft pairs surface and fog colours per biome. Its fog distance also depends on biome. — [Minecraft Wiki](https://minecraft.wiki/w/Water)
- **Depth-shaped waves:** Triton's author lists damping waves in marinas and amplifying them at shore. Amikin Village does both from baked data. The DevForum water raycasts once for shore contrast. — [Kane 2014](https://www.gamedeveloper.com/programming/3d-water-effects-here-s-what-s-involved-); [BitReal blog](https://bitreal.github.io/Technical-Art-Blog/2026/03/04/ocean_waves_shader.html); [DevForum](https://devforum.roblox.com/t/feedback-stylized-animated-water/2580001)
- **Rain ripples:** AC4 lit raindrops create dynamic ripples, carried underwater too. — [fxguide](https://www.fxguide.com/?p=47179)

### Inferences
- A Roblox `SeaState` table could use AC3's shape with keyframes at about four levels: top colour, far colour, foam rate, foam start frame, foam lifetime, ripple frame set and swell scale. All are plain properties **[NS]**, and could be interpolated at low rate.
- Pair each time of day with a far-sea colour and fog colour; the seam-matching work has to be per preset anyway.
- Zones could use the Minecraft pair: one surface colour and one fog colour. Tie that to a landmark, as Sea of Thieves' regions do.
- Cloud shadows drifting over the sea are a cheap way to break up a flat texture, and they tie the surface to the weather, though no source tests this on phones.

### Gaps
- No source gives actual day and night water palettes for any game.
- Storm state values beyond AC3's keyframe levels weren't found.

## What teams said mattered, and what was wasted

### Takeaway
Where teams state priorities at all, foam and art-directed colour come up most, and full simulation, full subsurface scattering and over-simplified distance are what they call mistakes or avoid. The recurring waste is simulating what could be baked, or adding fine detail the triangle budget can't carry.

### Cited Findings

**Said to matter**
- Guerrilla calls surface foam really important for beach and entity interaction, and lists it as an improvement target. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- Flotsam's developer judged foam the most important visual element from its concept art, and chose to first get something working slowly rather than settle for something fast but generic. — [80.lv](https://80.lv/articles/defining-the-look-of-the-water-in-unity)
- Kane says foam's texture and animation both matter. — [Kane 2014](https://www.gamedeveloper.com/programming/3d-water-effects-here-s-what-s-involved-)
- Ubisoft Singapore prioritised the remembered turquoise over accuracy. — [80.lv](https://80.lv/articles/interview-the-tech-behind-assassin-s-creed-black-flag-resynced-s-seamless-open-world)
- Wargaming kept far-sea structure for scale, and unified content lowered its creation cost across presets. — [Wargaming](https://wargaming.com/en/news/siggraph-2016/)
- Croakwood credits many small iterative tweaks, shore data that can animate, and ripples from swimming creatures. — [Croakwood devlog](https://www.texelraptor.com/blog/croakwood-devlog-5)
- The Sunshine write-up credits art direction and detailed knowledge of the hardware. — [mecheye deconstruction](https://hn.jakechampion.name/reader/http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine)
- Naughty Dog valued wave particles for being intuitive to artists, free of tiling, and deterministic. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)

**Said to be poor value or not needed**
- Guerrilla: real-time sim of its target waves wasn't plausible and wasn't needed. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- Guerrilla: triangle density limited it all project long, so big splashes were toned down to hide polygon edges, and rivers stayed flat. Raising tessellation only around waves, late on, helped a lot. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- Ubisoft: full SSS was too expensive, and the cheap slope test was enough. — [fxguide](https://www.fxguide.com/?p=38193)
- Crest: shallow scattering is being removed because tuned depth fog looks better for less. — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/water-appearance.html)
- Naughty Dog: Gerstner waves get expensive at 20 or more, and lack high frequencies. FFT is hard for artists to control and tiles visibly on small grids. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- Kane: curling breaking waves are very hard and generally aren't implemented, as of 2014 and before Horizon. — [Kane 2014](https://www.gamedeveloper.com/programming/3d-water-effects-here-s-what-s-involved-)
- Parkitect's cheap depth compare stopped being enough for Croakwood, which shows foam quality was worth paying for there. — [Croakwood devlog](https://www.texelraptor.com/blog/croakwood-devlog-5)
- La Forge: spending on more FFT sub-spectra doesn't fully remove low-frequency repetition. — [La Forge 2024](https://www.ubisoft.com/en-us/studio/laforge/news/5WHMK3tLGMGsqhxmWls1Jw/making-waves-in-ocean-surface-rendering-using-tiling-and-blending)

### Inferences
- Order of spend for this project, based on what teams said: colour first, because it is nearly free on Roblox and is the largest visible gain; then foam at contacts and shores; then the horizon seam and far-sea scale; then glints; and last any wave-motion refinement. This is a judgment from the sources, not something any team stated in this form.
- The wiki notes that the view from above is pale and still untuned ([water.md](../../wiki/systems/water.md)), which suggests colour is the highest-value next step.
- The Horizon lesson on triangles matches the wiki's 32-stud bone spacing limit: don't store foam or crests in sparse mesh data, and leave that to textures and particles.

### Gaps
- No team published a budget split, in milliseconds or percent, across colour, foam and reflections.
- No source compares player perception of colour, foam and waves directly.
- No phone measurements exist for any of the Roblox methods proposed above. The project's bake-off must supply them, with p95 frame times.
