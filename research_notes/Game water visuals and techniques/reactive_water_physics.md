# Reactive water in games: splashes, ripples, wakes, buoyancy and fluid simulation

Researched 2026-10-30 for Shark Evolution (Roblox, low/mid-end phones). Techniques are catalogued from cheap to expensive, with the focus on large animals and boats crossing the surface. Each technique carries a Roblox flag:

- **[Roblox: yes]**: needs only ParticleEmitters, MeshParts, Trails, Beams, Textures or skinned-mesh bones.
- **[Roblox: approximate]**: the idea transfers, but only in a reduced form (for example bones instead of a vertex shader).
- **[Roblox: no]**: needs custom shaders, render-to-texture, GPU compute, depth-buffer access or a screen-distortion pass.

The project's current plan is in [wiki/systems/water.md](../../wiki/systems/water.md): pooled particle splashes, a Trail wake, and analytic ripples on a bone grid. Several findings below map directly onto it.

## 1. Splashes: particles, flipbooks, mesh splashes, spray, mist, screen droplets; scaling and layering

### Takeaway
Shipped games build splashes from several cheap layers rather than simulating them: a core (a flipbook sprite or a mesh "crown"), stretched droplets, soft spray or mist, a flat ring or foam patch on the surface, and bubbles below. Size and timing come from the measured entry speed at probe points on the body (Assassin's Creed ships), gated by a cooldown (Jedi: Fallen Order). Everything except refraction and screen-space droplet distortion can be built on Roblox from ParticleEmitters (which support flipbooks), pooled meshes and Trails.

### Cited Findings

#### How AAA games build and layer splashes
- **Jedi: Fallen Order, mesh splashes.** A capture analysis estimates that about 95% of the jump splash is mesh particles with a refraction shader and almost no textures. Small drops are ordinary sprite particles, which the author assumes pick random cells of a bubble sprite sheet. The big AT-AT impact splash is the opposite: standard particles with a flipbook texture and no meshes. The author guesses that big splashes use sprites because meshes that size would need too much geometry. Mesh particles carry more vertices than a 4-vertex sprite but waste no overdraw. This is a third-party analysis, not developer documentation. — [Simon Schreibt, Jedi: Fallen Order splashes](https://simonschreibt.de/gat/jedi-fallen-order-splishy-splashy/)
- **James Bond 007: Blood Stone (2010), spray and wash.** Spray is soft rotating sprites that scale up and fade out, using several emitters with different sizes and densities to give volume. Bow spray comes from a point emitter, and the depth buffer softens particle edges where they meet the hull. Stern wash is quads of varying size constrained to the Y axis, from a sphere emitter with no height, which spreads them wider. — [CGW, Blood Stone's water effects](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- **Mesh crown splashes.** One breakdown applies a splash texture to a partial cylinder that falls over and spreads out. Forum posts build crowns from a torus with faces deleted and a scrolled texture, or from a cylinder whose texture tiling is driven by a per-particle parameter. These come from search snippets of informal sources. — [Patreon "Water!" breakdown](https://www.patreon.com/posts/35634370); [Real Time VFX, Unity toxic blob with splash](https://realtimevfx.com/t/unity-toxic-blob-with-splash/12881); [Real Time VFX, UE5 splash texture tiling](https://realtimevfx.com/t/help-with-water-splash-vfx-shader-texture-tiling-in-unreal-engine-5-1/24031)
- **Typical layers in real-time packs.** A web-game water pack layers several emitters per effect, coloured white to pale blue. Droplets are thrown up, stretch along their flight, arc under gravity and die where they fall back through the surface. Rings spread flat across the surface, with mist and foam alongside (search snippet). — [Phaser VFX water pack](https://phaser.io/packs/vfx-water.md)
- A commercial sprite-sheet pack ships a "Ripple Ring" (expanding rings built from flying droplets and torn water) and a "Splash Burst" (a crown of water fingers with droplets and foam flecks). — [Fab splash pack listing](https://www.fab.com/listings/a3a05ed3-2654-4730-8d1a-a143332c278c)
- **Offline reference.** Houdini artists simulate splash, spray and foam as independent whitewater layers so each can be tuned on its own, and add upper and lower mist layers for depth. — [80.lv, realistic waterfall VFX in Houdini](https://80.lv/articles/how-to-create-realistic-waterfall-vfx-in-houdini)

#### Scaling splashes with impact speed and size
- **Assassin's Creed III/IV.** According to an anonymous developer quoted in a third-party analysis, the ships' "buoyancy spheres" are probes that measure how fast the hull enters the water at that spot. The probes tell the particle splashes when to spawn and how big to be. The same source says the water is pushed down by a small displacement mask projected onto it. Both claims are secondhand. — [Simon Schreibt, Black Flag water plane](https://simonschreibt.de/gat/black-flag-waterplane/)
- **Jedi: Fallen Order.** A small first jump made no splash and a second, higher jump did. The author attributes this to a cooldown timer. — [Simon Schreibt, Jedi](https://simonschreibt.de/gat/jedi-fallen-order-splishy-splashy/)
- **Crest (Unity ocean).** Its `SphereWaterInteraction` has a Weight, a separate "Weight Up Down Mul" that scales the effect of vertical motion, and a "Velocity Offset" that shifts the disturbance along the direction of motion to cut lag between the object and its waves. Several spheres approximate a non-spherical hull. — [Crest 4.16 docs, Ocean Simulation](https://crest.readthedocs.io/en/4.16/user/ocean-simulation.html)
- **Unreal Engine.** The Water plugin's Buoyancy component raises per-pontoon water entry and exit events (for example `OnPontoonExitedWater`), which are natural hooks for spawning splashes. — [UE 4.27 API, OnPontoonExitedWater](https://docs.unrealengine.com/4.27/en-US/API/Plugins/Water/UBuoyancyComponent/OnPontoonExitedWater/index.html)
- **Emitting by distance.** Blood Stone emitted its wake particles by distance travelled rather than by time. That made a much better-looking trail but needed many more particles for the same density. — [CGW, Blood Stone](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx). Roblox's own ParticleEmitter sample does the same thing: `Enabled = false`, then `Emit` from `RunService.Stepped` according to distance moved. — [Roblox ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter)

#### Screen-space droplets
- Blood Stone drew camera droplets as a full-screen effect: a small normal-map texture refracts the colour buffer, and the droplets move faster when the camera moves faster. — [CGW, Blood Stone](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- Gears of War 3's lens effects mixed post-processing with Cascade particles placed in front of the camera, according to an Unreal forum answer. — [Unreal forums, lens water droplets](https://forums.unrealengine.com/t/how-do-you-add-lens-effects-like-water-droplets/287506)
- Unity's "Lens Wetness" asset combines a particle effect, GrabPass refraction and a close-up defocus pass. — [Unity discussions, Lens Wetness](https://discussions.unity.com/t/image-effect-lens-wetness/562817)

#### Roblox building blocks for splashes
- ParticleEmitter supports flipbooks (`FlipbookLayout`, `FlipbookMode`, `FlipbookFramerate`, `FlipbookStartRandom`, `FlipbookSizeX/Y`) as well as `Squash`, `Orientation`, `Shape`/`ShapeStyle`/`ShapeInOut`/`ShapePartial`, `Acceleration`, `Drag`, `LightEmission`, `LightInfluence`, `Brightness`, `ZOffset`, `TimeScale`, `VelocityInheritance`, `LockedToPart`, and `Emit(count)` (default 16). A doc sample estimates particle count as Rate × Lifetime. — [Roblox ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter)
- `ParticleFlipbookLayout` values: None, Grid2x2 (4 frames), Grid4x4 (16 frames), Grid8x8 (64 frames), and Custom (a grid set by FlipbookSizeX × FlipbookSizeY). — [Roblox ParticleFlipbookLayout](https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookLayout)
- `ParticleOrientation.VelocityPerpendicular` lays a particle flat when it moves straight up, which is how the project wiki plans its splash ring. — [Roblox ParticleOrientation](https://create.roblox.com/docs/reference/engine/enums/ParticleOrientation), as used in [wiki/systems/water.md](../../wiki/systems/water.md)
- Roblox has no programmable shaders, so there is no refraction and no screen distortion. Custom shaders and better post-processing control are long-running DevForum feature requests, with no official response found. — [DevForum, "We. want. shaders"](https://devforum.roblox.com/t/we-want-shaders/3985196); [DevForum, Fur/Custom Shaders](https://devforum.roblox.com/t/furcustom-shaders/2784658); [DevForum, material-graph custom shaders](https://devforum.roblox.com/t/material-graph-based-custom-shaders/236718/5). Post-processing is limited to Roblox's built-in effects. — [Roblox post-processing effects](https://create.roblox.com/docs/environment/post-processing-effects), as summarised in [the project's rendering notes](../Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md)

### Inferences
- **A splash rig for Roblox, mapped from the layers above.** All of it is [Roblox: yes].
  1. **Core or crown:** a Grid4x4 flipbook particle lasting about 0.3–0.5 s, or a pooled crown MeshPart scaled up and faded with a tween. A mesh crown covers only the pixels of the water sheet, which is Jedi's overdraw argument, though without refraction.
  2. **Droplets:** `Orientation = VelocityParallel` with a `Squash` curve, so they stretch along their flight, plus `Acceleration` for gravity and some `Drag`.
  3. **Mist:** one to three large, soft, low-opacity sprites with a longer life.
  4. **Ring:** a flat `VelocityPerpendicular` particle, as already planned.
  5. **Foam patch:** flat particles that linger longer than the ring.
  6. **Bubbles:** below the surface, on downward crossings.

  The wiki's four-emitter rig covers the droplets, foam, bubbles and ring. Mist and a core are the layers it is missing.
- **Scale by more than vertical speed.** Use particle count and speed from vertical speed (the wiki's `s`), and particle size from body length. Following AC's probes, sample two or three points along the shark (snout, mid-body, tail) rather than only the root. A long shark re-entering then produces a sequence of splashes running along its body, and the extra cost is a few comparisons at 30 Hz.
- **Overdraw is the binding cost on phones.** Prefer a few large particles and short lifetimes. Use additive `LightEmission` for bright spray only, because it hides the lack of refraction but adds blending cost.
- **Screen droplets:** [Roblox: no] as a refraction effect. A fallback is a few ScreenGui ImageLabels with droplet sprites that fade out over a second or two after the camera surfaces. This is untested, and full-screen UI layers also cost fill rate on low-end phones.

### Gaps
- No source gives a numeric mapping from impact speed or mass to splash height, particle count or duration in a shipped game. AC's probe-to-splash rule is described only qualitatively, and secondhand.
- The layered-splash details come from third-party analyses (Schreibt), asset listings and search snippets, not developer talks.
- I found no Roblox documentation on per-device particle caps or the mobile cost of particles. This is already an open question in the wiki.

## 2. Ripples: GPU height fields, decals and rings, analytic sums; resolution and follow-the-camera tricks

### Takeaway
Ripples come in three families. The cheapest is a stateless analytic sum of directional and circular waves evaluated per vertex, and it maps to Roblox bones. Next are ring decals or flat particles, also cheap and available on Roblox. The expensive family is a stateful height-field wave equation in a render texture that follows the camera (iWave, Müller's height fields, Crest dynamic waves). Only that last family gives reflections, interference and true wakes, and it needs render-to-texture or GPU compute, so it is effectively unavailable on Roblox.

### Cited Findings
- **Analytic sums (GPU Gems ch. 1, Finch 2004).** The vertex shader sums only four geometric (sine or Gerstner) waves. A circular wave, meaning a ripple from a point, takes its direction per vertex as the normalised vector from its centre to the vertex. Directional waves cost slightly fewer instructions.
  - **Normal map:** about 15 more waves are rendered into a 256×256 normal-map render target in 2–4 passes, with wavelengths of 4–32 texels (they degrade into sawtooth near 4 texels). The fill-rate cost of generating the map is described as negligible.
  - **Resolution rule:** vertices must be at most half the shortest wavelength apart. Each wave is faded by edge length, from full strength at a wavelength of 4× the edge length to zero at 2×.
  - **Gerstner limit:** keep the summed steepness ≤ 1 to avoid loops at the crests.
  - [GPU Gems ch. 1, Effective Water Simulation from Physical Models](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- **iWave (Tessendorf, Interactive Water Surfaces).**
  - **Why:** FFT oceans can't respond to objects without a large loss of frame rate. iWave is a 2D convolution plus masking.
  - **Cost:** a software-only version ran a 128×128 height grid at over 30 fps on GHz-era CPUs, and cost scales directly with the number of grid points.
  - **Kernel:** (2P+1)×(2P+1). P = 6 (13×13) is the smallest that gives clearly water-like motion, and stopping short of 6 loses much of the oscillation.
  - **State:** three float grids (height, vertical derivative, previous height).
  - **Interaction:** an impulse added to the height grid makes a ripple. An obstruction mask (0 inside an object, 1 outside, soft at the edge) multiplied into the height makes waves reflect off any shape, and even diffract through slits.
  - **Damping:** an optional term makes waves die out when nothing drives them, which the paper suggests for games.
  - **Boundaries:** periodic or reflecting.
  - [Tessendorf, Interactive Water Surfaces (PDF)](https://jtessen.people.clemson.edu/reports/papers_files/Interactive_Water_Surfaces.pdf)
- A Unity iWave tutorial calls P = 8 a common choice and repeats P = 6 as the practical minimum (search snippet). — [Habrador, Water wakes in Unity](https://www.habrador.com/tutorials/water-wakes/2-water-wakes/)
- **Müller's height-field water (GDC 2008).** The talk "Fast Water Simulation for Games Using Height Fields" (AGEIA, then NVIDIA) was covered in Japanese press, but I couldn't retrieve the slides. An open-source implementation of it runs the 2D height field directly on the water mesh's vertices in a compute shader. — [4Gamer GDC 2008 report](https://www.4gamer.net/games/032/G003263/20080226049/); [hpatjens/RealtimeWater](https://github.com/hpatjens/RealtimeWater). Müller's 2007 game-fluids slides call the membrane (height-field) model an improvement that is often sufficient for games (search snippet). — [Müller, GameFluids2007 slides](https://www.cs.ubc.ca/~rbridson/fluidsimulation/GameFluids2007.pdf)
- **Crest dynamic waves (Unity).** A multi-resolution simulation added on top of the FFT waves.
  - **Rate:** Simulation Frequency defaults to 60 updates/s. Lower rates are cheaper but can limit wave speed or cause jitter.
  - **Stability:** Damping defaults to 0.05 (energy removed per frame, which limits how far ripples travel). The Courant number defaults to 0.7: raise it until flicker appears.
  - **Inputs:** objects disturb the water through `SphereWaterInteraction` or an "Add Bump" input.
  - **Range:** accuracy degrades beyond about 10 km from the origin.
  - **Cost:** the docs give no millisecond figures.
  - [Crest 4.16 docs](https://crest.readthedocs.io/en/4.16/user/ocean-simulation.html)
- **Following the camera.** Sea of Thieves computes object foam inside a camera-centred window. — [Ang, Catling, Ciardi, Kozin, "The Technical Art of Sea of Thieves", SIGGRAPH 2018 Talks (PDF)](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf). A common Unity method is an orthographic camera that renders only ripple particles into a render texture, with a mask so ripples don't bleed at the edge when the player moves far (search snippet). — [Minions Art, interactive water with RenderTexture](https://www.patreon.com/posts/24192529). A three.js version keeps ripples anchored in world space by rendering them into a separate normal scene that the water shader samples. — [three.js forum, screen-space ripples with world-space movement](https://discourse.threejs.org/t/screen-space-water-ripples-with-world-space-player-movement-in-three-js/87814)
- **From below.** Sea of Thieves applies a Snell's window effect, showing the scene above through the surface. — [Sea of Thieves SIGGRAPH 2018 talk](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)

#### Roblox constraints relevant to ripples
- **EditableImage** is the only runtime pixel-writing path.
  - **Limits:** at most 1024×1024. Strict client-side memory budgets, with no numbers given. Only one EditableImage is updated per frame on the display side.
  - **Where it can go:** it is applied through Content properties such as `MeshPart.TextureContent` or `ImageLabel.ImageContent` via `Content.fromObject`. The page does not mention SurfaceAppearance.
  - **Writing:** `WritePixelsBuffer` takes Size.X × Size.Y × 4 bytes of RGBA.
  - **Publishing:** it fails in published games unless the Mesh/Image API setting is enabled.
  - [Roblox EditableImage](https://create.roblox.com/docs/reference/engine/classes/EditableImage)
- A developer simulating "wetness" with EditableImages quickly ran out of the memory budget with one image per texture (anecdote). — [DevForum, simulating wetness using EditableImages](https://devforum.roblox.com/t/simulating-wetness-using-editableimages/4819957)
- SurfaceAppearance has no UV offset or scroll property. — [Roblox SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance), via [wiki/systems/water.md](../../wiki/systems/water.md). Beams can scroll their texture (`TextureSpeed`). — [Roblox Beam](https://create.roblox.com/docs/reference/engine/classes/Beam). Texture objects can be scrolled by animating `OffsetStudsU/V`. — [project rendering notes](../Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md)
- **Project measurements so far.** Forum tests put bone updates at about 0.4–1 ms per 200 bones per frame on PC. — [DevForum thread 1159345](https://devforum.roblox.com/t/1159345), cited in the wiki. In the project's PC Studio prototype, bones, ripples and splashes together cost under 0.1 ms p95. — [wiki/systems/water.md](../../wiki/systems/water.md)

### Inferences
- The wiki's ripple is GPU Gems' "circular wave", moved from a vertex shader to bones: an expanding ring with exponential decay and a finite front. **[Roblox: approximate]** Its invariant (every wavelength at least 4 × `BONE_SPACING`) is the same rule GPU Gems uses to fade waves out, which is good external support for the rule. With 16-stud bones the smallest drawable ripple is 64 studs, so flat ring particles have to carry all the small ripples.
- **A stateful wave equation is out of reach in Luau at a useful resolution.** At P = 6, iWave does 169 multiply-adds per cell per step, so a 128×128 grid is about 2.8 million per step: hopeless against the wiki's 0.5 ms water budget on interpreted iPhone Luau. A Müller-style 4-neighbour update costs about 5 operations per cell and would be cheap on the roughly 64–100 lattice points near the camera. But at 16-stud spacing it can only show long waves, so it adds little over the analytic sum. **[Roblox: no]** for any useful resolution.
- Crest's default Courant number of 0.7 sits just under 1/√2 ≈ 0.707, the stability limit for an explicit 2D wave equation. Any CPU height field must likewise keep wave speed × time step / cell size below about 0.7.
- **An EditableImage ripple map** (a small CPU height field written into a texture) is theoretically possible, but four things count against it. SurfaceAppearance support isn't confirmed, only one image updates per frame, the memory budget is unknown, and it needs the API setting. It isn't worth trying before the mesh bake-off settles the base water.
- Render-texture tricks such as texel snapping don't apply on Roblox. The wiki's sliding bone lattice is already the camera-following equivalent of Crest's camera-centred levels of detail.
- Snell's window: **[Roblox: no]** as refraction. A bright, softly textured disc drawn overhead when the camera is just below the surface might suggest it. This is untested, and relevant to the wiki's open question about the view from below.

### Gaps
- No Crest render-texture resolutions, level-of-detail counts or GPU milliseconds were found; its docs give tradeoffs, not figures.
- The original Müller GDC 2008 slides weren't retrieved, so their grid sizes and timings are unknown.
- I found no source on texel snapping for follow-camera ripple render textures; it is common practice, but unsourced here.
- No phone measurements of EditableImage update cost exist in the sources found.

## 3. Wakes: Kelvin patterns, trail/ribbon meshes, foam trails, dynamic displacement, bow waves

### Takeaway
Real Kelvin wakes come for free from height-field simulations (iWave, Crest) or from wave particles. Most shipped games instead fake wakes with layered meshes that scroll their texture and fade by vertex alpha (Blood Stone's hull meshes), particle ribbons emitted by distance, foam buffers that blur away over time (Sea of Thieves), and stamped bow-wave shapes (Unity HDRP, Assassin's Creed displacement masks). On Roblox, Trails, Beams with scrolling textures and pooled flat particles reproduce the faked versions. Simulated wakes aren't possible.

### Cited Findings
- **Kelvin geometry.** For slow enough motion, each arm of the wake lies about arcsin(1/3) = 19.47° from the path, independent of speed and gravity. The arms are made of feathery wavelets at roughly 53° to the path, and transverse curved waves fill the V. At high speeds, shorter waves dominate and form a second, narrower V inside. — [Wikipedia, Kelvin wake pattern](https://en.wikipedia.org/wiki/Kelvin_wake_pattern). Newer work (Rabaud and Moisy; Darmon, Benzaquen and Raphaël) finds that the outer edge stays at Kelvin's angle while the angle of peak amplitude narrows for fast ships (search snippet). — [Physics World, rethinking the Kelvin wake](https://physicsworld.com/a/physicists-rethink-celebrated-kelvin-wake-pattern-for-ships/)
- **Simulated wakes (iWave).** Setting the source to (1 − obstruction) and moving the obstruction through the grid produces a wake that includes the V-shaped Kelvin wake, a stern wave and waves along the sides. The details depend on the obstacle's shape and motion. — [Tessendorf, Interactive Water Surfaces](https://jtessen.people.clemson.edu/reports/papers_files/Interactive_Water_Surfaces.pdf)
- **Wave particles (Yuksel, House, Keyser, SIGGRAPH 2007).** Boats' surface waves are simulated as wave particles, which the GPU turns into a height field. Floating objects both feel wave forces and make waves. A real-time clip ran at 170 fps on a GeForce 7900 GTX. A 1,681-boat scene (295,856 faces) ran at 4.8 fps, limited by rigid-body simulation rather than the waves. — [Cem Yuksel, Wave Particles](https://cemyuksel.com/research/waveparticles/). Crest has a "Wave Particle" input that its docs recommend for boat wakes. — [Crest 4.16 docs](https://crest.readthedocs.io/en/4.16/user/ocean-simulation.html)
- **Uncharted 3** built a new ocean system specifically for the cruise-ship sequence. Naughty Dog's engine uses non-LOD meshes for rivers and puddles, and a hierarchical LOD mesh with displacement for open ocean. — [GDC Vault, Water Technology of Uncharted](https://gdcvault.com/play/1015309/Water-Technology-of); [SIGGRAPH archive, "From a calm puddle to a stormy ocean"](https://history.siggraph.org/?p=140173)
- **Dynamic displacement in Assassin's Creed.** The water is pushed down by a small displacement mask projected onto it (developer quote, secondhand). AC4 also seems to hide the water inside small boats with an invisible "lid" drawn only to the depth buffer, which is the analyst's theory. — [Simon Schreibt, Black Flag water plane](https://simonschreibt.de/gat/black-flag-waterplane/)
- **Bow waves in Unity HDRP.** The water system's Bow Wave deformer has an elevation in metres. It is meant to be a child of the boat, and it only works inside the surface's deformation area. In HDRP 17.2 (Unity 6) the `WaterDeformer` API is deprecated in favour of Water Decals, which by default contain a bow-wave deformer that is usually parented to the boat. — [Unity HDRP 15 manual, Water Deformer](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@15.0/manual/WaterSystem-waterdeformer.html); [HDRP 17.2 API, WaterDeformer](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition%4017.2/api/UnityEngine.Rendering.HighDefinition.WaterDeformer.html); [Unity forum, ripples as ships pass](https://discussions.unity.com/t/how-to-add-ripple-deform-effect-as-ship-or-objects-pass-through-water/1593249)
- **Sea of Thieves foam trails.** Foam is generated at wave peaks. It is also added around any object that intersects the water inside a camera-centred window, found by comparing depth-buffer values. That foam buffer is progressively blurred with feedback, which makes the foam disperse and softens it, and is then blended with artist-painted foam textures. Calm water shows foam only around intersecting objects; stormy water adds more. — [Sea of Thieves SIGGRAPH 2018 talk](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **Crest foam.** Foam comes from pinched crests and shallow water and is reduced at every update. A Foam Fade Rate is balanced against the strength settings, and the foam simulation defaults to 30 updates/s. — [Crest 4.16 docs](https://crest.readthedocs.io/en/4.16/user/ocean-simulation.html)
- **Blood Stone's cruise-ship wake: two hull meshes.**
  - **Mesh 1:** constant width, running the hull's length. A shader scrolls its UVs along U, vertex alpha fades out the rear, and the texture's alpha channel gives foamy edges.
  - **Mesh 2:** shorter, tapering outward towards the stern. It scrolls two UV sets at different speeds, so one texture shows waves of different sizes moving at different rates, and vertex alpha fades its rear and sides.
  - [CGW, Blood Stone](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- **Blood Stone's speedboat wake.** Y-oriented quads emitted by distance, faded over their life. The outer wake uses larger, longer-lived, more transparent particles, and the foam uses smaller, more opaque ones. — [CGW, Blood Stone](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- A Unity boat-VFX pack separates wake, side foam and spray, and notes that its flat 2D wake works best on fairly flat water, to avoid intersecting the waves (search snippet). — [Unity Asset Store, Boat VFX](https://assetstore.unity.com/packages/vfx/particles/boat-vfx-266943)
- A 2025 master's thesis renders physically based wakes in UE5 with Niagara: semi-analytical integrals for the far-field Kelvin pattern, empirical profiles near the hull, mapped onto texture layers. — [ULiège MatheO thesis](https://matheo.uliege.be/handle/2268.2/25042)

#### Roblox wake tools
- **Trail.** Records its two attachments' positions every frame and joins them to the previous frame's into a strip.
  - **Lifetime:** 0.01–20 s (default 2).
  - **Length:** `MinLength` stops new segments while the trail is barely moving. `MaxLength` caps the total length (0 means no cap).
  - **Taper:** `WidthScale` is a 0–1 multiplier over the segment's life.
  - **TextureMode:** Wrap, Stretch, or Static (Static rolls the texture out as the attachments move).
  - **Look:** Transparency and Color sequences. `LightEmission` runs from 0 (normal blending) to 1 (additive). `FaceCamera`.
  - **Gotcha:** changing which attachments a trail uses mid-draw deletes its segments.
  - [Roblox Trail](https://create.roblox.com/docs/reference/engine/classes/Trail)
- **Beam.** `TextureSpeed` scrolls the texture from Attachment0 to Attachment1 (default 1; negative reverses it). `Segments` defaults to 10. `CurveSize0/1` bend it into a Bézier curve. `Width0/Width1` set a linear taper, and `ZOffset` separates stacked beams. — [Roblox Beam](https://create.roblox.com/docs/reference/engine/classes/Beam)

### Inferences
- **A wake for sharks on Roblox, cheapest first.** All of it is [Roblox: yes] unless marked.
  1. **Foam ribbon:** a Trail on the dorsal fin, as planned.
  2. **Particles by distance:** foam and spray particles emitted per stud travelled at the fin and tail, not per second, so density stays constant at any speed (Blood Stone).
  3. **Two layers, Blood Stone style:** a wide, faint, longer-lived outer Trail and a narrow, brighter, shorter inner foam Trail. This answers the wiki's "solid white ribbon" problem, together with a texture whose alpha forms ragged foamy edges, a Transparency curve that fades out, and a `WidthScale` taper.
  4. **Water sheath:** when skimming, two Beams along the body with different `TextureSpeed` values imitate Blood Stone's two UV sets scrolling at different speeds.
- **A Kelvin V from Trails** (untested). Each arm diverges at tan(19.47°) ≈ 0.354, so the wake is about 0.71 × (distance behind) wide. A Trail's width can only shrink over a segment's life (`WidthScale` ≤ 1). So place the attachments at the maximum width, ramp `WidthScale` from near 0 up to 1, and move the attachments apart in proportion to speed if the angle should stay fixed. Moving attachments is safe; swapping them for others is not.
- **Bow wave:** a small skinned or mesh "bow wave" crest attached to the shark's head at the waterline is the Roblox stand-in for Unity's parented bow-wave deformer. **[Roblox: approximate]** Deforming the 16-stud water bone grid can't resolve shark-sized features. The same goes for AC's projected displacement mask.
- **Persistent foam patches:** Sea of Thieves' camera-window foam buffer with feedback blur is **[Roblox: no]**. The substitute is pooled flat `VelocityPerpendicular` particles with long lifetimes that grow slowly and fade, or longer Trail lifetimes (up to 20 s), within the particle budget.

### Gaps
- No source gives wake or foam persistence in seconds (Sea of Thieves, Blood Stone), and Crest's default Foam Fade Rate value wasn't on the docs page.
- AC Black Flag's actual ship-wake rendering wasn't documented in anything I found, only AC3/AC4 interaction details via a third-party analysis.
- I couldn't confirm whether Uncharted used wave particles.
- The Trail-based Kelvin V and the Beam sheath are untested ideas.

## 4. Buoyancy: sample points, Archimedes approximations, drag; making boats and creatures float believably

### Takeaway
Games approximate buoyancy either with a handful of sample spheres or probes (Unreal pontoons, Assassin's Creed probes) or with pressure summed over the submerged hull triangles (Just Cause 3, under 1 ms per boat). Believability comes mostly from separately tuned damping, drag and a water-entry ("slamming") force, and from drag that depends on the area presented to the motion (Zelda: Tears of the Kingdom). Exact Archimedes matters less. All of it is CPU physics, so it is **[Roblox: yes]**.

### Cited Findings
- **Unreal Engine Water plugin.** The Buoyancy component approximates an object's volume with spheres called pontoons, a deliberately simple, low-cost model. The sample Blueprint keeps a cube upright with 4 pontoons, and Epic suggests putting pontoons along the front and back. Options include centring the pontoons on the centre of mass, and a debug view draws each pontoon and the grid of water sample points. The mesh must be the root, with Mass enabled. — [Epic, Water Buoyancy Component](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-buoyancy-component-in-unreal-engine)
- **Kerner, part 1 (Avalanche Studios, 2015): hydrostatics.**
  - **Method:** sums pressure forces over the submerged hull triangles rather than finding a submerged volume, which handles multi-hull boats with no extra logic. Triangles are split at the waterline.
  - **Memory:** the submerged triangle count is at most twice the hull's, so buffers can be preallocated.
  - **Water samples:** a small height patch around the boat (examples are 4×4 and 5×5).
  - **Accuracy:** forces are applied at each triangle's true centre of pressure, to avoid false tipping torque.
  - **Budget:** under 1 ms per boat. Undamped, the model bobs like a spring.
  - [Kerner, Water interaction model for boats in video games](https://gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games)
- **Kerner, part 2: hydrodynamics (Just Cause 3, water from NVIDIA WaveWorks).**
  - **Damping:** scaled by the submerged fraction of the hull area.
  - **Viscous resistance:** the empirical ITTC 1957 line.
  - **Pressure drag:** normal to the hull. It gives planing lift, and too much makes the boat feel like it is in mud.
  - **Slamming (water-entry) force:** the force that would stop the vehicle's motion within one frame. It is applied fully on violent impacts, not at all on gentle ones, and blended in between with linear, power, sigmoid or step functions.
  - **Other:** Euler integration, with each force tunable on its own. Boats range from a 2 m jet ski to a 50 m corvette. Added mass was left out.
  - [Kerner, part 2](https://www.gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games-part-2)
- **Assassin's Creed III** approximated ship-water interaction with buoyancy spheres, which also act as probes for entry speed (secondhand). — [Simon Schreibt, Black Flag water plane](https://simonschreibt.de/gat/black-flag-waterplane/)
- **Zelda: Tears of the Kingdom.** Slowing objects equally in all directions when they hit water didn't feel convincing. Nintendo instead computed resistance from the object's projected area in the direction of its velocity, which produced a "bounce" that felt good and drove interactions in the water. Source: a GDC 2024 talk by Takuhiro Dohta, Takahiro Takayama and Junya Osada. — [Game Developer, TotK physics](https://www.gamedeveloper.com/programming/how-nintendo-did-the-impossible-with-tears-of-the-kingdom-s-physics-system)
- A Unity boat tutorial building on Kerner splits the hull at the waterline before applying buoyancy (search snippet). — [Habrador, realistic boat in Unity part 2](https://blog.habrador.com/2016/05/making-realistic-boat-in-unity-part-2.html)
- In wave-particle simulations, floating objects receive wave forces and also generate waves from their own motion. — [Cem Yuksel, Wave Particles](https://cemyuksel.com/research/waveparticles/)

### Inferences
- **For sharks,** the client owns its shark's physics (D4) and gameplay treats the surface as flat (`y = SEA_LEVEL_Y`). Pontoon-style sample points along the spine (snout, gills, mid-body, tail base, tail) are enough. Each point's submerged fraction gives an upward force and a share of the damping (Kerner's area-scaled damping). Fully underwater, the swim controller governs, so buoyancy only matters while the shark is partly out of the water and during breaches.
- **Re-entry feel:** a Kerner-style slamming term (a short velocity cut, blended by impact intensity), or Zelda-style projected-area drag. With projected-area drag, a belly-flop decelerates harder than a clean nose-first dive, and should also splash bigger, which ties buoyancy to splash strength. Each is a few lines of Luau per shark per frame. Remote sharks need none of this: they follow replication.
- Kerner's bounded, preallocated submerged-triangle buffers fit the project's no-allocation rule, if a hull-style model is ever used for larger creatures or boats.

### Gaps
- No source describes buoyancy or breach physics for creatures, as opposed to boats, in a shipped game.
- Crest's own floating-object components, Unity HDRP's buoyancy sampling, and Terrain water's built-in buoyancy on Roblox weren't researched here.

## 5. Fluid simulation in games: shallow water, SPH/FLIP/PBF, Zelda and Half-Life: Alyx; when is it worth the cost?

### Takeaway
Real fluid simulation appears in games where water itself is the gameplay (Hydrophobia's flooding, From Dust's terrain sculpting, Cities: Skylines' dams), or in small confined patches (Sea of Thieves' deck water). Showcase games largely fake it: Zelda's water is rigid-body buoyancy and drag, and Half-Life: Alyx's liquids are a shader. Particle fluids cost about 10 ms per frame for 128k particles on a 2012 desktop GPU, and every simulation here needs GPU compute or render textures. For an open-ocean shark game on phones, and on Roblox, simulation isn't worth it; layered VFX plus analytic surfaces is the right tier.

### Cited Findings
- **Position Based Fluids (Macklin and Müller, SIGGRAPH 2013).** A bunny dropped into a bath used 128k particles, 2 sub-steps and 3 density iterations per frame, at an average of 10 ms of simulation per frame (CUDA on a GTX 680). For predictable cost, iterations are fixed at 2–4. It stays stable with one 0.016 s step per frame, where PCISPH needed 10 sub-steps. Rendering uses ellipsoid splatting with screen-space filtering. — [Macklin and Müller, Position Based Fluids (preprint PDF)](https://mmacklin.com/pbf_sig_preprint.pdf). NVIDIA promoted it as a realistic real-time water effect. — [bit-tech](https://www.bit-tech.net/news/tech/software/nvidia-realistic-water-effect-position-base/1)
- **Hydrophobia (2010).** Its HydroEngine took three years to build. The water is a real physics simulation rather than scripted, so it never behaves exactly the same twice, and the engine can interface with rigid-body engines such as Havok. Reviews praised the water but found the game short and repetitive. — [Wikipedia, Hydrophobia](https://en.wikipedia.org/wiki/Hydrophobia_(video_game)); [MCV, Blade sharpens HydroEngine](https://www.mcvuk.com/development/blade-sharpens-hydroengine)
- **From Dust (Ubisoft Montpellier, 2011).** Ronan Bel's GDC Europe 2010 talk described two years of iteration that got rock, sand, vegetation, water and lava simulating at about 30 fps on Xbox 360, PS3 and PC. — [Engadget](https://www.engadget.com/2010-08-17-how-project-dusts-world-building-world-was-built.html); [GDC Vault, Creating a High-Performance Simulation](https://gdcvault.com/play/1013667/Creating-a-High-Performance-Simulation); [SIGGRAPH archive, Bel and Vimont 2011](https://history.siggraph.org/learning/developing-the-interactive-dynamic-natural-world-of-from-dust-by-bel-and-vimont/)
- **Cities: Skylines.** I found no official technical write-up. A developer blog says the author of the 2015 Tampere thesis "Large-Scale Water Simulation in Games" worked on the game's water system. — [Habrador blog](https://blog.habrador.com/2019/04/fluid-simulations-unity-sprinkle-game.html); [Kellomäki thesis](https://trepo.tuni.fi/handle/10024/115052). Kellomäki's 2013 WSCG paper extends the "virtual pipe" height-field method so water flows around moving objects, letting players build and remove dams in large worlds. — [WSCG paper record](https://dspace.zcu.cz/items/c7a1f93b-4705-4731-8b6e-1e13558a1804/full). Virtual pipes compute hydrostatic pressure in water columns and the flow between neighbouring columns (search snippet). — [JSAS paper](https://iwate-u.repo.nii.ac.jp/record/10220/files/jsas-v7n1p1-13.pdf)
- **Sea of Thieves.** The ocean is FFT-based (Tessendorf 2001). Shallow details, such as water sloshing on a ship's deck, use a GPU surface simulation based on Mei et al. 2007, a fast GPU hydraulic-erosion simulation. For waterfalls and streams, the camera's depth buffer is projected into the simulation's texture space, so a character blocks a falling stream and gets foam at their feet. — [Sea of Thieves SIGGRAPH 2018 talk](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **Zelda: Tears of the Kingdom.** The published physics details cover rigid bodies in water (buoyancy and projected-area resistance), not fluid simulation. — [Game Developer, TotK physics](https://www.gamedeveloper.com/programming/how-nintendo-did-the-impossible-with-tears-of-the-kingdom-s-physics-system)
- **Half-Life: Alyx.** The liquid-in-bottle shaders were added in a post-launch update (May 2020) by Valve VFX developer Matt Wilde. They are a visual surface effect, not a simulation. — [UploadVR, Alyx liquid shaders](https://uploadvr.com/alyx-liquid-shaders/). Community recreations use a spring network for the wobble, or a planar projection with a noise texture. — [80.lv, Alyx-inspired liquid in a bottle](https://80.lv/articles/stylized-half-life-alyx-inspired-liquid-in-a-bottle-effect/)
- **FFT oceans alone can't respond to objects.** That gap is why interactive height fields like iWave exist. — [Tessendorf, Interactive Water Surfaces](https://jtessen.people.clemson.edu/reports/papers_files/Interactive_Water_Surfaces.pdf)

### Inferences

#### The cost ladder, cheap to expensive
| # | Technique | Cost evidence | Best-known users | Roblox |
|---|---|---|---|---|
| 1 | Flat ring/decal sprite per splash | 1 particle | Sprite packs; the wiki's ring | yes (`VelocityPerpendicular` particle) |
| 2 | Layered particle splash (flipbook core, stretched droplets, mist, foam, bubbles) | Tens of particles; overdraw-bound | Blood Stone spray; Jedi big impacts | yes |
| 3 | Mesh crown / mesh-particle splash | More vertices, less overdraw ([Jedi](https://simonschreibt.de/gat/jedi-fallen-order-splishy-splashy/)) | Jedi: Fallen Order jumps | approximate (pooled MeshParts scaled and faded; no refraction or UV scroll) |
| 4 | Ribbon wakes and scrolling hull meshes | One strip per emitter | Blood Stone | yes (Trail; Beam `TextureSpeed`) |
| 5 | Analytic directional + circular wave sums | 4 geometric waves + ~15 normal-map waves ([GPU Gems](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)) | Most games with oceans | approximate (bones; under 0.1 ms on PC in the prototype) |
| 6 | Stamped displacement (projected mask, bow-wave deformer) | Small, local | AC3/AC4; Unity HDRP | approximate (attached bow-wave mesh) |
| 7 | Camera-window foam buffer with feedback blur | One render texture plus blur passes | Sea of Thieves; Crest foam at 30 Hz | no |
| 8 | Height-field wave equation (iWave, Müller, Crest dynamic waves) | 128² at >30 fps in software on GHz CPUs ([iWave](https://jtessen.people.clemson.edu/reports/papers_files/Interactive_Water_Surfaces.pdf)); Crest 60 Hz on GPU | Crest users | no (only at bone-lattice resolution) |
| 9 | Wave particles | 170 fps clip on a 7900 GTX ([Yuksel](https://cemyuksel.com/research/waveparticles/)) | Research; Crest input | no |
| 10 | Shallow-water / virtual-pipe flow with volume | Whole world at about 30 fps on PS3/360 ([From Dust](https://www.engadget.com/2010-08-17-how-project-dusts-world-building-world-was-built.html)) | From Dust; Cities: Skylines (per thesis); Sea of Thieves decks | no |
| 11 | 3D particle fluids (SPH/PBF/FLIP) | 128k particles in about 10 ms on a GTX 680 ([PBF](https://mmacklin.com/pbf_sig_preprint.pdf)) | Hydrophobia; NVIDIA's PBF demos | no |
| — | Buoyancy physics (pontoons, hull triangles) | Under 1 ms per boat in C++ ([Kerner](https://gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games)) | JC3; UE Water; AC | yes (Luau) |

#### When simulation is worth it
- Simulation pays off when the player shapes or redirects water and that matters to play (dams, flooding, terrain), or when the water is in a small, bounded region where a grid stays tiny (a deck, a puddle, a stream). Neither applies to Shark Evolution's open ocean.
- **On Roblox, rows 7–11 are unavailable**: there is no compute, no render textures and no custom shaders. A CPU Luau version would have to fit the wiki's 0.5 ms water budget on interpreted iPhone Luau, which rules out anything beyond a few hundred cells. Rows 1–6 plus Luau buoyancy are the whole practical toolbox.

### Gaps
- I found no grid sizes, cell sizes or millisecond timings for Cities: Skylines or From Dust water. The From Dust talk is behind GDC Vault, and the Kellomäki paper's host was unreachable.
- NVIDIA Flex specifics, Unreal 5's Niagara Fluids shallow-water simulation and Unity HDRP's water costs weren't researched.
- I found no technical description of how Zelda: Tears of the Kingdom renders water reacting to objects (ripples or splashes).

## 6. What makes water interaction feel good: timing, anticipation, sound sync, camera shake, foam persistence

### Takeaway
The few sourced lessons are about physics feel rather than visuals. Nintendo rejected uniform velocity decay as unconvincing and used projected-area drag, which gives a satisfying bounce. Kerner's boats needed heavy damping and a blended slamming force, and too much drag felt like mud. On the visual side, sources stress short, punchy impulse effects with a controlled fade, cooldowns that stop repeated small splashes, foam that disperses gradually rather than popping, and droplet motion tied to camera motion. I found no published numbers for splash durations, audio offsets or camera shake in water specifically.

### Cited Findings
- **Zelda: Tears of the Kingdom.** Slowing objects equally in every direction on hitting water didn't feel convincing. Resistance from projected area produced a bounce that felt good and drove dynamic interactions. — [Game Developer, TotK physics](https://www.gamedeveloper.com/programming/how-nintendo-did-the-impossible-with-tears-of-the-kingdom-s-physics-system). Nintendo also built a physics-driven sound layer, including sounds for things that rotate in the water (search snippet). — [Zelda Dungeon, TotK's physics engine for sound](https://www.zeldadungeon.net/tears-of-the-kingdom-had-a-physics-engine-for-sound-developers-share/)
- **Kerner.** Without damping, boats oscillate like springs. Too high a pressure-drag coefficient makes the boat feel like it is in mud. The slamming force exists to give sudden water entries their stiffness. — [Kerner part 1](https://gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games); [Kerner part 2](https://www.gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games-part-2)
- **VFX timing.** Courses divide effects into impulse effects (instant, crescendo) and rhythm effects (flowing), describe anticipation as smaller movements before the main action, and note that impulse effects arrive and leave as a burst (search snippets of course pages). — [VFX Apprentice, What is timing in VFX?](https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx); [VFX Apprentice, FX timing principles](https://www.vfxapprentice.com/courses/fx-timing-principles)
- A game-animation guide gives 2–5 frames as typical hit-stop on impacts, and treats screen shake and particle bursts as secondary action. It is a rule of thumb from a weak source. — [Playbooks, animation principles for game development](https://playbooks.com/skills/dylantarre/animation-principles/game-development)
- **Cooldowns.** In Jedi: Fallen Order, a splash cooldown stopped a small first jump from splashing (analyst's inference). — [Simon Schreibt, Jedi](https://simonschreibt.de/gat/jedi-fallen-order-splishy-splashy/)
- **Camera coupling.** Blood Stone's camera droplets move at a speed tied to camera speed, and a boat ahead of the player gradually fills the screen with spray. — [CGW, Blood Stone](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)
- **Foam persistence.** Sea of Thieves blurs its foam buffer progressively with feedback, so foam disperses and softens instead of vanishing. — [Sea of Thieves SIGGRAPH 2018 talk](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf). Crest's foam fade rate trades off against foam strength. — [Crest 4.16 docs](https://crest.readthedocs.io/en/4.16/user/ocean-simulation.html)
- **Lag.** Crest offsets interactions along the velocity to cut lag between an object and its waves. — [Crest 4.16 docs](https://crest.readthedocs.io/en/4.16/user/ocean-simulation.html)

### Inferences
- **Place splashes at the crossing point.** At 30 Hz detection, a shark boosting at 160 studs/s (the bake-off route's boost speed) moves about 5 studs between checks. Spawn the splash at the interpolated point where the path crossed the plane, not at the current root, which is Crest's lag lesson applied to detection.
- **Anticipation before a breach.** The client knows its own shark's depth and vertical speed, so it can predict the time to the surface. A small surface bulge or spray puff about 0.1–0.2 s before the shark breaks through would act as anticipation. Remote sharks have no such lead, because replication delay means you can only react. Untested.
- **Sound on the same frame** as the splash, with volume and pitch scaled by the strength `s`, and only for the nearest few sharks. Camera shake or an FOV punch only for the player's own breach re-entries, scaled by `s`, never for remote sharks. Both are unsourced design suggestions.
- **Durations to start tuning from** (no sourced numbers exist): core 0.3–0.6 s, spray about 1 s, ring 1.5 s (the wiki's value), foam patches 3–6 s, fading by growing and thinning rather than popping (Sea of Thieves' dispersal idea).
- **Keep the cooldown** (Jedi; the wiki's 0.3 s `SPLASH_COOLDOWN`) so small bobbing at the surface doesn't spam splashes.

### Gaps
- No source gives measured or recommended durations for splashes, foam or wakes, audio sync offsets, or water-specific camera shake.
- The hit-stop frame counts come from a low-quality source.

## 7. Shark and ocean-predator games: Maneater, Hungry Shark, Depth

### Takeaway
None of these games has published technical material on its breaches, splashes or wakes. What is documented is gameplay: Maneater makes breaching a core attack and dodge move. The best-documented analogues for a large body crossing the surface are Assassin's Creed's ships (probe-driven splash sizes, a projected displacement mask), Just Cause 3's boats (slamming force) and Jedi: Fallen Order's jump splashes (mesh crowns).

### Cited Findings
- **Maneater (2020; Tripwire Interactive and Blindside Interactive; Unreal Engine 4).** The shark's basic moves include launching out of the water and whipping enemies with its tail. — [Wikipedia, Maneater](https://en.wikipedia.org/wiki/Maneater_(video_game)). A preview describes breaching like a dolphin to dodge obstacles or crash down on enemies (search snippet). — [GamesRadar, Maneater preview](https://gamesradar.com/maneater-preview-e3-2019)
- **Maneater 2** was announced in 2026 on Unreal Engine 5, promising sharper water effects, and moves to a bioengineered theme park instead of an open ocean. One article names Demiurge Studios as co-developer, but it is the only source for that. — [TechTimes, Maneater 2 revealed](https://www.techtimes.com/articles/326624/20260904/maneater-2-revealed-shark-rpg-ditches-open-ocean-bioengineered-theme-park.htm); [Notebookcheck, Maneater 2 announced](https://www.notebookcheck.net/Maneater-2-announced-with-2027-release.1388341.0.html)
- **Hungry Shark Evolution** (Future Games of London, 2012, later published by Ubisoft) and **Hungry Shark World** use Unity. Wikipedia describes nothing about surface, breach or splash mechanics. — [Wikipedia, Hungry Shark](https://en.wikipedia.org/wiki/Hungry_Shark). A fan-style page claims the creative lead stressed weight and momentum so breaches felt impactful; it is unverified and likely unreliable. — [shapes.inc fan page](https://shapes.inc/fandom/hungry-shark/author)
- **Depth:** I found no sources on its water surface or splashes.
- **Analogues,** detailed in the sections above: AC probes and displacement mask ([Schreibt](https://simonschreibt.de/gat/black-flag-waterplane/)), JC3's slamming force ([Kerner part 2](https://www.gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games-part-2)), Jedi's mesh splashes and cooldown ([Schreibt](https://simonschreibt.de/gat/jedi-fallen-order-splishy-splashy/)), and Blood Stone's wake and spray layers ([CGW](https://www.cgw.com/Press-Center/Web-Exclusives/2010/Spy-Game-Blood-Stone-s-water-effects.aspx)).

### Inferences
- **A breach sequence assembled from the analogues.** All of it is [Roblox: yes] with pooled ParticleEmitters, Trails and a slamming term in Luau.
  1. **Anticipation** (own shark only): a surface puff shortly before breaking through.
  2. **Exit:** a spray column and stretched droplets, plus a ring and foam at the exit point.
  3. **Airborne:** water shed from the body. Use a short-lifetime droplet emitter on the tail, or a Trail with `LightEmission`, while the root is above the surface.
  4. **Re-entry:** splashes from two or three probes along the body, scaled by vertical speed and by how flat the shark lands (projected area). Add bubbles below, a lingering foam patch, a slamming-style deceleration, and for the player's own shark, sound and a small camera kick.
  5. **Camera crossing:** the existing bubble burst. Screen droplets are optional and only as an overlay.
- The total particle count per breach should stay within the wiki's budget (about 25 particles per splash). Probe splashes should therefore split one budget between them, not multiply it.

### Gaps
- No developer talks, postmortems or VFX breakdowns were found for Maneater, Hungry Shark Evolution/World or Depth. Frame captures or video analysis would be the only way to learn their techniques.
- Other ocean-creature games that might be good references (for example Abzu or Endless Ocean) weren't researched.
