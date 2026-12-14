# Open-sea water in big-budget games and engine ocean systems other than Sea of Thieves

Researched 2026-11-12. One section per game or system, in the assignment's priority order, then general references, then a cross-system section on what carries over to the reader's build.

How to read the tags on each finding:

- **[P]** primary source: a developer's talk, slides, paper, official documentation or a developer interview.
- **[T]** third-party analysis or a re-implementation that describes the source.
- **[snippet]** I saw this only in a search-result summary of the page, not in my own read of the page. Treat it as less certain.
- Portability to the reader's build (a baked FFT wave field on CPU-updated mesh tiles, per-vertex colours, one normal-map material with roughness and metalness, a foam texture, no custom shaders):
  - **(vertex)** needs only per-vertex positions, colours or data computed on the CPU: portable.
  - **(texture)** needs only a baked or tiling texture: portable.
  - **(shader)** needs a custom per-pixel shader.
  - **(depth)** needs the depth buffer or the scene colour behind the water.

Nearly everything below is paraphrased. Parameter names, slide labels and formulas are given as the sources give them.

Reading limits worth knowing before relying on these notes: several of the most relevant decks are PowerPoint files of 140 to 440 MB or PDFs over 10 MB, which my fetch tool could not open (Crest 2017 and 2019, Uncharted 4 rapids, the Atlas GDC 2019 deck, the Far Cry 5 Advances notes). For those I had the course abstracts, the official docs and third-party descriptions only. The Horizon Forbidden West deck, Tessendorf's notes, Toksvig's brief and NVIDIA's War Thunder deck I read in full as extracted text.

---

## 1. Assassin's Creed III, Black Flag and Skull and Bones (Ubisoft Singapore)

### Takeaway
AC3's ocean is the closest big-budget precedent for the reader's build: the FFT waves were not simulated at run time but precomputed as tiling, looping displacement textures, with the foam at wave crests baked per frame alongside them, and a 0 to 12 Beaufort dial that interpolates four numbers per sea state. I found no primary technical source for the original Black Flag (2013) or for Skull and Bones beyond interviews that say the tech descends from AC3.

### Cited Findings

Wave source
- [P, developer interview] AC3's waves come from a statistical Fourier-transform model after Tessendorf's "Simulating Ocean Water". The team precomputed two sets of tiling, cycling wave displacements and stored them as RGB textures (X, Y, Z offset per texel). (texture) — [fxguide, "Assassin's Creed III: The tech behind (or beneath) the action", quoting Georges Torres, Senior Technical Director, Ubisoft Singapore](https://www.fxguide.com/?p=38193)
- [P] Sea states follow the Beaufort scale, 0 (calm) to 12 (hurricane, waves of 16 m and more). Each level is four numbers: surface scale, height scale, choppiness and foam decay. Foam has keyed values at levels 0, 3, 7 and 12 and the engine interpolates between them. (vertex: these are scalars applied to the baked field) — [fxguide](https://www.fxguide.com/?p=38193)
- [P] Wind direction is decoupled from wave direction, because game design needed to control the wind on its own. — [fxguide](https://www.fxguide.com/?p=38193)

Mesh
- [P] The surface is a screen-space grid projected onto a flat plane (a projected grid); each vertex is displaced by the precomputed textures, and the result goes into vertex buffers. The displacement textures are projected from the camera, so far waves are sampled coarser than near ones. Torres says aliasing is controlled by decoupling the grid's projector from the camera. (vertex, but the reader uses world-space tiles rather than a projected grid) — [fxguide](https://www.fxguide.com/?p=38193)
- [P] Water is built in patches, each using one of two shaders. "LOD 0" is transparent with refraction and was costly, so it was used only in shallow water; "LOD 1" is opaque with no refraction, for deep water. An opacity ramp blends them, with the change at roughly 400 m. — [fxguide](https://www.fxguide.com/?p=38193)

Shading and shine
- [P] The final water is layered from diffuse, specular, a normal map, reflection (including sky), depth and tint, refraction and subsurface scattering, and foam. (shader for the per-pixel combination) — [fxguide](https://www.fxguide.com/?p=38193)
- [P] Opacity and tint come from ramps; opacity is driven mainly by distance to shore, so shallow water turns lighter, then partly transparent, then shows the seabed. (texture/vertex: a ramp indexed by a baked distance-to-shore value needs no depth buffer) — [fxguide](https://www.fxguide.com/?p=38193)
- [P] Subsurface scattering is faked with a simple test of view position, sun position and surface slope, which varies the local "shallowness" and tint so backlit wave faces glow. (vertex: all three inputs exist per vertex on the CPU) — [fxguide](https://www.fxguide.com/?p=38193)

Foam
- [P] Foam levels at wave edges are precomputed for each frame of the looping waves; only the temporal behaviour (how fast foam disperses, the "foam decay" setting) runs in real time. (texture/vertex: bake a foam value with the wave field) — [fxguide](https://www.fxguide.com/?p=38193)
- [P] Coastal foam is made offline: the terrain is sampled on a 512 x 512 grid per 4 km x 4 km map (about 8 m per sample), then Gaussian blurs and Perlin noise spread and fade the foam along the coast. (texture) — [fxguide](https://www.fxguide.com/?p=38193)
- [P] The foam texture holds three greyscale foam patterns (coarse, sparse, medium) in its R, G and B channels, and a colour ramp indexed by foam amount sets the mix: at 0.1 mostly a little sparse foam; at 0.8 all of the coarse and sparse and about half of the medium. (shader for the per-pixel ramp; a single foam texture with vertex-driven strength is the portable cut-down) — [fxguide](https://www.fxguide.com/?p=38193)

Physics and performance
- [P] Ship buoyancy uses "buoyancy spheres" (one battle used four large spheres per side); depth probes along the gunwale trigger bow waves and spray; stern wakes are particles. — [fxguide](https://www.fxguide.com/?p=38193)
- [P] Torres says the ocean alone could render at about 200 frames a second, leaving the budget for ships and crowds. No per-platform milliseconds are given. — [fxguide](https://www.fxguide.com/?p=38193)
- [P] AC3's producer Hugues Ricour says the work was mostly wave physics on the boat, visuals and weather transitions, and that wave slope affects projectile range. No rendering detail. — [Game Developer, "Q&A: Making waves in Assassin's Creed III"](https://www.gamedeveloper.com/design/q-a-making-waves-in-i-assassin-s-creed-iii-i-)
- [P, not read] The GDC 2013 session "Rendering Assassin's Creed III" (Jean-Francois St-Amour, Ubisoft Montreal) covers ocean rendering among other topics. — [GDC Vault listing](https://gdcvault.com/play/1017710/contactUs)

Skull and Bones and the Black Flag remake
- [P, developer interview] Skull and Bones' senior art director Marlo Flor says its water tech started with AC3, is shared and improved across Ubisoft teams, and also appears in AC Origins; that colour and transparency have presets (muddy or clear) and shift with depth; and that a dedicated server was chosen partly so the ocean is the same for every player. — [Game Developer, "Water, water everywhere: a Q&A with Ubisoft's Skull and Bones team"](https://gamedeveloper.com/design/water-water-everywhere-a-q-a-with-ubisoft-s-i-skull-and-bones-i-team)
- [P, snippet] The same article is reported to quote lead technical director Kris Kirkpatrick saying the water is a deforming mesh that also informs the physics. I did not see this line in my own read of the page. — [Game Developer](https://gamedeveloper.com/design/water-water-everywhere-a-q-a-with-ubisoft-s-i-skull-and-bones-i-team)
- [P, developer interview] For Black Flag Resynced, lead producer Justin Ng says the team reworked the water visuals and the ocean simulation, improved transparency, caustics and foam, made the waves bigger, deliberately pushed the turquoise past realism to match players' memory of the original, and gets small shimmers on the waves from Anvil's ray-traced lighting. No wave model, mesh or numbers. — [80.lv interview](https://80.lv/articles/interview-the-tech-behind-assassin-s-creed-black-flag-resynced-s-seamless-open-world)

### Inferences
- AC3 shows a shipped AAA ocean with no run-time FFT at all: a baked, looping, tiling displacement field plus per-level scalars. That is the reader's architecture, so the Beaufort dial (scale the baked field's height, horizontal scale and choppiness, and interpolate foam decay) and "bake the crest foam with the waves" transfer directly.
- "Two sets" of displacement textures most likely means two tile sizes or two bands layered to hide repetition, as later cascade systems do, but the article does not say so.
- The SSS fake (view, sun, slope) and the opacity-by-distance-to-shore ramp are both computable per vertex, so both can go into vertex colours without a shader.

### Gaps
- Texture resolution, frame count, loop length and tile size of AC3's baked waves: not stated in the fxguide article, and I could not open the GDC 2013 slides (GDC Vault).
- Original Black Flag (2013): I found no primary technical source on its ocean; press coverage only says Ubisoft Singapore built it. Bart Wronski's GDC 2014 Black Flag talk is on lighting and fog, not the ocean (from memory; not checked).
- Skull and Bones: no talk or paper on its wave model, mesh or shading found; its GDC 2023 sessions are on ship art. Whether it still uses baked FFT is unknown.
- The specular model and how normals are layered or filtered with distance in any of these games: not stated.

---

## 2. Uncharted 3 and 4 (Naughty Dog)

### Takeaway
Uncharted 3's ocean deliberately avoided FFT: it sums four Gerstner waves, four tiling wave-particle grids and one artist-shaped "big wave", all stateless functions of time evaluated on the CPU (PS3 SPUs) into a clipmap-style ring mesh, with foam and wave-amplitude masks carried in vertex colour. That makes it the other strong precedent for a CPU-built mesh with per-vertex data.

### Cited Findings

Wave source
- [P, GDC 2012 slides] The open ocean needed big waves of 100 m and more. The slides weigh three options: Gerstner waves (simple, but lacking high-frequency detail; a good result alone takes 20 or more), FFT waves after Tessendorf (realistic and detailed, but hard to art-direct and with tiling artefacts on low-resolution grids), and wave particles after Yuksel et al. 2007. — ["Water Technology of Uncharted", Carlos Gonzalez-Ochoa and Doug Holder, GDC 2012 (SlideShare copy)](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] The shipped displacement is Gerstner waves (x4) + wave-particle grids (x4) + one custom big wave. The wave particles live in a toroidal (wrapping) domain rather than coming from point sources, and the slides call the result deterministic in time, completely stateless, free of tiling artefacts, and vectorised for the SPUs. (vertex) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] Several displacement grids are combined at different scales, like octaves, translated over time and faded by distance. (vertex) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] The artist's big wave is a uniform non-rational B-spline profile extruded along one axis and tapered across it: `y = 1/2 (cos(2*pi*v - pi) + 1) * bspline(u)`, with an animated variant `y = cos(pi(2v - 1/2)) * bspline(u, t)`. (vertex) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] For rivers and pools, a flow shader advects UVs along a vector field: two texture fetches half a cycle out of phase are cross-faded so the distortion resets invisibly (after Max and Becker 1996 and Neyret 2003). Per-vertex displacement adds circular motion with a per-vertex phase: `x' = x + cos(a*t + phi)`, `y' = y + sin(a*t + phi)`. Uncharted 1 stored flow in the vertices and displaced on the SPUs. (the UV cross-fade is shader; the vertex circles are vertex) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P, SIGGRAPH 2012 talk abstract] The engine has three water render paths, all procedural, none a real-time physics simulation: plain meshes for calm water, a hierarchical LOD mesh with displacement for open water, and a skinned path with particles for floods. It runs at 30 fps on PS3 alongside the game, and in Uncharted 3 the water's motion drove a whole cruise-ship level. — ["From a calm puddle to a stormy ocean: rendering water in Uncharted", Gonzalez-Ochoa, Holder and Cook, SIGGRAPH 2012 Talks](https://history.siggraph.org/?p=140173)

Mesh
- [P] The ocean mesh is "irregular geometry clipmaps", adapted from Losasso and Hoppe 2004: concentric rings around the camera, 16 patches per ring plus a centre patch in the innermost, with fixer patches and border triangulation so rings meet without T-junctions, and vertex blending between levels. (vertex) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] Each ring samples the waves at fixed world positions, so nothing swims or aliases as the camera moves. Culling is two passes: a bounding-box frustum test before displacement and again after. A grid resolution of 64 a side is mentioned as where tiling artefacts showed. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] The session description says the talk uses the cruise-ship ocean to explain the mesh LOD system and wave generation. — [GDC Vault, "Water Technology of Uncharted"](https://gdcvault.com/play/1015517/Water-Technology-of)

Shading and shine
- [P] A bump-mapped normal jitters the lookups for reflection and refraction, and a Fresnel term blends the two. Refraction jitter and colour depend on water depth; depth colour is linear or exponential. All Fresnel coefficients and blend parameters are artist-set rather than physical. Specular lighting and soft shadows appear as slide titles with no formulas in the text. (shader; refraction and depth colour need depth) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] The abstract says the art style is realistic but not photorealistic, so the shader mixes general optical principles with artistic controls. — [SIGGRAPH 2012 abstract](https://history.siggraph.org/?p=140173)

Foam and crest colour
- [P] A "flow grid" over the water encodes flow vectors, foam and wave-amplitude multipliers; wave amplitude modulates foam, and the result is output as vertex colour. (vertex) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- [P] In the pixel shader, foam is thresholded from a gradient field, modulated by wave height, and lit on top of the reflection and refraction. "Churn" (aerated water under foam) is a pseudo-volumetric effect that uses one channel of the foam texture and changes the depth colour. (shader for the threshold and the churn; the mask itself is vertex) — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)

Uncharted 4
- [P, course abstract] "Rendering Rapids in Uncharted 4" (Carlos Gonzalez-Ochoa, SIGGRAPH 2016 Advances course) says the series has a dedicated water engine from ponds to rough oceans; Uncharted 4 extended the ocean methods and added a river system informed by offline fluid simulations that supply surface and flow data; the motion is split into a geometric part and a visual part, and the geometry is built from separate procedural components that are cheap to compute and easy for technical artists to control. Slides are a 143 MB PowerPoint. — [Advances in Real-Time Rendering 2016](https://www.advances.realtimerendering.com/s2016/)

### Inferences
- Naughty Dog rejected FFT for two reasons that do not bite the reader: art direction (the reader wants a natural sea, not a scripted wave) and tiling at low grid resolution (the reader can layer tile sizes). Their third reason, cost on a CPU, is why the reader bakes.
- The pattern "CPU evaluates stateless wave functions per vertex of a ring mesh, writes foam and amplitude into vertex colour, shader does the rest" is the reader's pipeline minus the shader. What Uncharted did per vertex is everything the reader can also do.
- Fixed world-space sample positions per ring (snapping) is the cheap cure for swimming vertices; it is also what Crest does.

### Gaps
- No SPU or GPU millisecond timings and no vertex counts are in the slide text I could read.
- The specular model, the normal-map layers and any distance filtering of sparkle are not described in the text.
- Uncharted 4's actual techniques: only the abstract was readable; the slides were too large to open.

---

## 3. Horizon Forbidden West (Guerrilla)

### Takeaway
Hugh Malan's SIGGRAPH 2022 talk is almost entirely about breaking waves, built by baking one animated wave cross-section into a small texture and bending the water mesh with it along artist-drawn wavefronts; foam and deformation strength travel in vertex colour. It says nothing on the open-sea wave model, the shading, or frame cost, and its own "future work" names too few triangles and vertex-colour foam popping as the main weaknesses.

### Cited Findings

Approach
- [P, slides with speaker notes] The art target was judged implausible to simulate in real time, so waves are driven by baked offline simulation. Malan notes precedents: Killzone 3's ocean used streamed mesh data and Call of Duty: WWII's sea was a looping Houdini simulation. Guerrilla needed something more flexible to fit a long coastline, so it bakes a Houdini simulation of a small area and at run time instances, plays back and blends that data; the wave-particles paper (Yuksel) was the inspiration. — ["Rendering Water in Horizon Forbidden West", Hugh Malan, SIGGRAPH 2022 Advances in Real-Time Rendering (PDF with notes)](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] The talk is listed in Part III of the 2022 course, speaker Hugh Malan, Senior Principal Programmer at Guerrilla, who led water for the game; slides are a 442 MB PowerPoint and a 4 MB PDF. — [Advances in Real-Time Rendering 2022 course page](https://advances.realtimerendering.com/s2022/index.html)

Breaking waves: the baked data
- [P] The key approximation: the curling part of a breaking wave looks like one shape sliding along the wavefront, so any cross-section at any time can come from a single animated cross-section. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] Each frame's cross-section is stored as a displacement from a flat surface, XYZ packed into RGB, giving one row of pixels per frame; the rows stack into a single 2D texture for the whole animation (U = back to front across the wave, V = animation time). The team started from a Houdini wave-tank simulation but it needed so much clean-up that they used a hand-animated curve instead. The animation has to end on a flat surface so the deformation can be removed without a pop. (texture) — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] Two more baked textures go with it: the partial derivatives of the position offset (to build tangent and binormal for normal mapping) and a UV offset (because the deformation squashes vertices together at sharp edges and UVs must compensate). (texture) — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] One breaking-wave deformation was enough: the same textures drive every breaking wave in the game. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

Breaking waves: the run-time mesh
- [P] The water surface's vertex buffer is generated by a compute shader. Its inputs are rows of quads along each wavefront, each with four corners and an animation parameter on its left and right sides. For each vertex the shader finds the quads containing it, takes the back-to-front position as U and the interpolated animation parameter as V, samples the deformation texture, rotates the displacement to the quad, blends, and writes the vertex. (vertex: the same lookup could run on a CPU) — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] The deformation can stretch the flat surface by a factor of 2 to 3 or more, so it needs very fine tessellation around wavefronts; the inner loop of the curl has to be kept because the camera can look into the tube. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] Where to generate foam, the relative height and the deformation strength are passed to the water shader in vertex colour. (vertex) — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

Wavefront shape and timing
- [P] Artists, not a simulation, define the wavefronts, for art direction and so design could ask for changes to height, intensity or direction. Three curve types: shape curves (the wavefront's shape at one moment), guide curves (the ends of the wavefront and how shape curves connect), and animation curves (the value of the animation parameter at a place, so artists choose where a wave breaks). One artist laid out every wave animation in the game. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] The curves define a function from (time, distance along the wavefront) to world position, interpolated between two shape curves and two guide curves with a Coons patch (Coons 1967). That is too slow at run time, so position and animation parameter are baked on a grid of time and transverse distance, stored with the world tile data and streamed. (texture/table) — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P] A stream of waves is several active wavefronts sampling the same animation data at different times. To stop them being identical, a variation texture (one horizontal line per wavefront) scales deformation strength along the front; black makes gaps where the wave does not break. A separate strength is needed because fading the animation parameter instead would show every intermediate shape. (texture) — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

Rivers and local effects
- [P] Standing waves, eddies and waterfall impacts use the same idea with an animated 2D region: a Houdini surface baked as a deformation volume (the example had 128 layers, one per frame), instanced through the world by Houdini and adjusted by environment artists. Arbitrary simulated meshes are turned into a single displaced sheet with a "shrinkwrap" (van Overveld and Wyvill 2004) that moves vertices along field lines computed with Coulomb's law. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

Stated weaknesses
- [P] Triangle density was never high enough: high splashes had to be toned down to hide polygon edges, and river deformations were kept flat. Because foam is in vertex colour it cannot make features smaller than a triangle, which causes foam popping on the front of breaking waves. Late in the project tessellation was raised around waves and lowered slightly elsewhere. The stated ideal is one vertex per pixel. Surface foam (beach wash, flow round rocks) is the other area marked for improvement. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- [P, snippet] Game director Mathijs de Jonge told press the engineers spent years on the water rendering and wave technique. — [GamesRadar](https://www.gamesradar.com/horizon-forbidden-west-water-tech-took-years-to-develop)

### Inferences
- The method is "small baked table, sampled per vertex, strength and foam in vertex colour". Nothing in it needs a per-pixel shader, so a breaking wave near a beach is portable in principle to a CPU-updated mesh; the real cost is the vertex density the curl needs, which Guerrilla found hard even on PS5.
- The lesson on vertex-colour foam applies directly to the reader: foam carried per vertex pops when a foam feature is smaller than a triangle, so foam detail must come from the foam texture and vertex data should only carry a slowly varying amount.
- Making the deformation end flat, and fading by a separate strength rather than by time, are general rules for blending any baked deformation in and out.

### Gaps
- The talk does not describe the open-water wave model (FFT, Gerstner or other), the base mesh's LOD scheme, the water's colour, reflection, specular, crest scattering or foam shading, or any timings. Malan says other features could not be covered.
- I found no other primary Guerrilla source on those parts.

---

## 4. Crest Ocean System for Unity (Wave Harmonic; Huw Bowles)

### Takeaway
Crest is built round one idea: every kind of ocean data (displacement, foam, depth, flow, shadow) lives in a stack of same-resolution textures centred on the viewer, each covering twice the area of the last, and the mesh is rings of tiles whose vertex density matches those texels one to one. Each wave is put only in the levels that can resolve it, and vertices and normal-map scales are cross-faded between levels with one blend factor, so nothing pops and distant water is automatically band-limited.

### Cited Findings

Wave source
- [P, official technical notes] Early Crest (2017 to about 2019) sums Gerstner waves: each wave component is rendered on the GPU into the shape level whose texel size suits its wavelength, so no wave is over- or under-sampled, and a combine pass then adds the levels from largest to most detailed. The notes contrast this with earlier approaches that used a costly run-time FFT or baked textures. An equaliser-style editor sets the spectrum, with Phillips and JONSWAP presets. — [Crest TECHNOLOGY.md (fork of the original repository)](https://github.com/domme/crest-oceanrender/blob/master/TECHNOLOGY.md)
- [P, docs] Later Crest (4.x) generates the shape with an FFT and copies it into the same per-level "animated waves" textures, again with each component going to the level appropriate for its wavelength. — [Crest 4.20 docs, System Notes](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html)
- [P, course abstract] The 2017 talk's abstract lists: shape rendered on the GPU into displacement textures, a treatment of Gerstner wave trains at short wavelengths, and a wave-equation simulation for dynamic waves. — ["Crest: Novel Ocean Rendering Techniques in an Open Source Framework", Huw Bowles, SIGGRAPH 2017 Advances course](https://advances.realtimerendering.com/s2017/index.html)
- [P, course abstract] The 2019 talk covers sampling and subdividing Gerstner waves across the levels, dispersive dynamic waves, a light-scattering heuristic across a range of wavelengths, and flow at several feature scales. — ["Multi-resolution Ocean Rendering in Crest Ocean System", Huw Bowles (with Tom Read-Cutting), SIGGRAPH 2019 Advances course](https://advances.realtimerendering.com/s2019/index.htm)
- [P] The final shape is read back to the CPU asynchronously for gameplay and physics. — [Crest TECHNOLOGY.md](https://github.com/domme/crest-oceanrender/blob/master/TECHNOLOGY.md)

Mesh and LOD
- [P] The surface is concentric rings of geometry tiles, each ring at a different power-of-two scale, generated once at start-up. Tile layout and resolution match the shape textures 1:1, and tiles are separate so they can be frustum-culled. — [Crest README (fork)](https://github.com/ivdstudios/crest-oceanrender); [Crest 4.9 docs, Technical Documentation](https://crest.readthedocs.io/en/4.9/user/technical-information.html)
- [P] Every level's texture has the same resolution (256 x 256 in the docs' example, with the largest level covering about 4 km squared in that example). — [Crest 4.20 docs](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html)
- [P] The vertex shader snaps vertices to grid positions so they do not swim, then computes `lodAlpha`, which is 0 across the inside of a level and rises to 1 at its outer edge, measured by taxicab distance from the viewer. `lodAlpha` morphs the vertex layout into the next level's coarser layout and also blends the displacement sampled from the current and next levels, so rings meet with no seam and no pop. (normally a vertex shader, but it is per-vertex arithmetic, so (vertex) on a CPU-updated mesh) — [Crest 4.20 docs](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html)
- [P] The whole structure scales horizontally with the viewer's height above the sea (clamped by a minimum and maximum scale); a second blend factor tracks how far the camera is between one scale and the next (x2), so density on screen stays stable as the camera climbs. — [Crest 4.20 docs](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html)
- [P] A strip of triangles at the outer boundary extends the surface to the horizon (the 2017 abstract calls it skirting geometry). The mesh needs only a simple vertex shader: no tessellation, compute shaders or advanced shader features. — [Crest TECHNOLOGY.md](https://github.com/domme/crest-oceanrender/blob/master/TECHNOLOGY.md); [SIGGRAPH 2017 abstract](https://advances.realtimerendering.com/s2017/index.html)

Shine: normals and specular with distance
- [P] Normals come from two sources combined in the pixel shader: normals computed from the displacement textures, and a tiling normal map for detail too fine for geometry. The normal map is sampled at two scales, proportional to the current and the next level's scale, and the two are blended with `lodAlpha`, so the detail texture grows with distance in step with the geometry. The notes say this is what stops distant water looking flat and glassy and near water lacking detail. (shader for the two-scale blend) — [Crest 4.9 docs](https://crest.readthedocs.io/en/4.9/user/technical-information.html); [Crest TECHNOLOGY.md](https://github.com/domme/crest-oceanrender/blob/master/TECHNOLOGY.md)
- [P] The material has `Smoothness` plus an option to vary smoothness with distance (`Smoothness Far`, `Smoothness Far Distance`, `Smoothness Falloff`), described as spreading out the specular highlight in the middle distance and background. No default values are given on the page. (a per-tile roughness is the portable version) — [Crest docs, Water Appearance](https://crest.readthedocs.io/en/stable/user/water-appearance.html)
- [P] Reflection and refraction are chosen with Schlick's Fresnel approximation (`Fresnel Power`; water's refractive index left at 1.333); a material option boosts specular by adding direct light; planar reflections are optional. (shader) — [Crest TECHNOLOGY.md](https://github.com/domme/crest-oceanrender/blob/master/TECHNOLOGY.md); [Crest docs, Water Appearance](https://crest.readthedocs.io/en/stable/user/water-appearance.html)

Crest colour and foam
- [P] Water colour is a subsurface-scattering approximation from the view vector, the normal and the main light's direction. The material exposes a base scatter colour (looking straight down), a grazing-angle scatter colour, and SSS terms: `SSS Tint`, `SSS Intensity Base` (always present), `SSS Intensity Sun` (extra light toward the sun's direction, to imitate light passing through waves) and `SSS Sun Falloff` (how tightly that is aimed). (the inputs are per-vertex quantities, so a vertex-colour version is possible; per-pixel in Crest) — [Crest TECHNOLOGY.md](https://github.com/domme/crest-oceanrender/blob/master/TECHNOLOGY.md); [Crest docs, Water Appearance](https://crest.readthedocs.io/en/stable/user/water-appearance.html)
- [P] Early Crest computes foam on the fly from the determinant of the Jacobian of the displacement texture, in the vertex shader; the pixel shader then draws two foam layers at different thresholds of that value, blended by fading the texture's black point. White foam gets simple lighting from procedurally generated normals, and underwater bubbles use parallax and refraction offsets. (the Jacobian value is vertex; the thresholded layers are shader) — [Crest README (fork)](https://github.com/ivdstudios/crest-oceanrender); [Crest TECHNOLOGY.md](https://github.com/domme/crest-oceanrender/blob/master/TECHNOLOGY.md)
- [P] Later Crest simulates foam in its own texture stack with feedback passes so foam lingers and dissipates: settings include `Foam Fade Rate`, `Wave Foam Strength`, `Wave Foam Coverage` (how much of the waves makes foam), shoreline foam by a water-depth threshold, and a simulation rate of 30 updates a second by default. The material adds a foam texture and scale, `Foam Feather` (how gradual the edge is), a tint and bubble foam. — [Crest docs, Water Appearance](https://crest.readthedocs.io/en/stable/user/water-appearance.html); [SIGGRAPH 2017 abstract](https://advances.realtimerendering.com/s2017/index.html)
- [P] Foam texture, like the normal map, is sampled at two scales tied to the current and next level and blended with `lodAlpha`. (shader) — [Crest 4.20 docs](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html)

Per-pixel and depth-buffer parts
- [P] The ocean draws early in the transparent queue, samples the camera's colour and depth for refraction and depth fog (`Depth Fog Density` is a per-channel scattering coefficient), and writes depth; caustics and the underwater curtain are further passes. (depth) — [Crest 4.9 docs, render order](https://crest.readthedocs.io/en/4.9/user/technical-information.html); [Crest docs, Water Appearance](https://crest.readthedocs.io/en/stable/user/water-appearance.html)

### Inferences
- The rule "a wave goes only into levels that can resolve it" is the piece most worth copying: for a CPU mesh it means far tiles sum only the long-wavelength bands of the baked field. That saves CPU and also removes shimmer, because the geometry no longer carries waves smaller than its triangles.
- `lodAlpha` geomorphing is per-vertex arithmetic; with CPU-updated tiles it can be done exactly as Crest does (snap to the level's grid, blend toward the parent grid's position near the outer edge).
- Crest's cure for flat-looking distance is two-part: geometry normals carry the resolvable waves, and the detail normal map is rescaled per level. Without a shader the reader can rescale the normal texture per tile level but cannot cross-fade two scales per pixel, so some visible step between rings is the price unless the ring boundary is hidden by distance fog or roughness.
- Raising roughness with distance (Crest's far smoothness) is the cheap stand-in for proper specular anti-aliasing and can be set per tile.

### Gaps
- The 2017 and 2019 slide decks (PowerPoint, 280 MB for 2019) could not be opened, so I do not have: the minimum texels per wavelength used to assign waves to levels, ring and vertex counts, the exact SSS formula, the 2019 light-scattering heuristic, or any timings. The docs give no performance numbers or parameter defaults.
- How Crest filters the displacement-derived normal or its variance at distance beyond the level structure itself: not stated in what I read.

---

## 5. Unreal Engine Water plugin and Single Layer Water (Epic; used for Fortnite)

### Takeaway
Unreal's shipped water is a plain sum of Gerstner waves (16 by default, generated from a seed) on a quadtree of tiles that morph between detail levels, shaded by a dedicated "Single Layer Water" model that treats the water as a scattering and absorbing volume read against the scene's depth and colour. The waves and mesh are portable ideas; the shading model is entirely a depth-buffer technique.

### Cited Findings

Wave source
- [P, official docs] The Water Waves asset supplies one model by default, Gerstner waves, and Epic's docs say the engine provides only that model. [snippet for the second clause] — [Epic, "Simulating Waves Using the Water Waves Asset"](https://dev.epicgames.com/documentation/en-us/unreal-engine/simulating-waves-using-the-water-waves-asset-in-unreal-engine)
- [P] The generator sums `Num Waves` waves, 16 by default; fewer is cheaper with less variety. Waves are generated from a `Seed` and a `Randomness`, between `Min/Max Wavelength` and `Min/Max Amplitude` with falloff curves, round a `Dominant Wind Angle` with an `Angular Spread`, and with `Small/Large Wave Steepness` controlling how pointed crests are. No numeric defaults other than 16 are on the page. (vertex) — [Epic, Water Waves asset](https://dev.epicgames.com/documentation/en-us/unreal-engine/simulating-waves-using-the-water-waves-asset-in-unreal-engine)
- [P, snippet] The API docs describe Gerstner waves as cheap to evaluate and dependent only on time, which suits networked games. — [Epic API, UGerstnerWaterWaves](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/Water/UGerstnerWaterWaves?lang=en-US)

Mesh and LOD
- [P] The water mesh is a grid of tiles. Each frame a quadtree is traversed to produce the set of tiles visible on screen. Detail levels form concentric rings round the camera, each further level with half the vertices of the one before. — [Epic, "Water Meshing System and Surface Rendering"](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-meshing-system-and-surface-rendering-in-unreal-engine)
- [P] Tiles morph between levels rather than switching: four quads merge smoothly into one going down a level (or one into its finer children going up). `LODScale` sets the distance at which morphing starts; `Tessellation Factor` raises vertices per tile. (vertex) — [Epic, Water Meshing](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-meshing-system-and-surface-rendering-in-unreal-engine)
- [P] Defaults given: `Tile Size` 2400 world units; `Extent in Tiles` 64 from the mesh centre to its edge. Beyond that, a "Far Distance" mesh with few vertices, placed just below the ocean's base height and using its own simpler material, fills out to the horizon. (vertex/texture) — [Epic, Water Meshing](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-meshing-system-and-surface-rendering-in-unreal-engine)

Shading
- [P] Single Layer Water is a shading model that renders water in its own pass, after the base pass and deferred lighting and before ordinary translucency. It treats water as a uniform participating medium. Material inputs: `Scattering Coefficients`, `Absorption Coefficients` (per colour channel, in reciprocal metres), `PhaseG` (positive scatters forward toward the sun, negative backward, 0 evenly) and `Color Scale Behind Water`. (shader + depth) — [Epic, "Single Layer Water Shading Model"](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)
- [P] The fully lit scene colour and depth are inputs to the pass: refraction and the colour of what lies under the water come from reading and distorting those buffers (optionally downsampled for speed). Reflections come from a separate screen-space reflection pass, composited with reflection captures and the sky. (depth) — [Epic, Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)
- [P] Mobile and low-end desktop use a cut-down path; the simplest falls back to a plain translucent material with no volume integration and no screen-space reflections. — [Epic, Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)
- [P] Each water body also has an underwater post-process material, and the plugin ships with examples of caustics, fluid simulation (ripples, wakes) and buoyancy. — [Epic, "Water System"](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-system-in-unreal-engine)

### Inferences
- Epic chose Gerstner over FFT for a networked game because a seeded list of waves is a few dozen numbers and a pure function of time, so server and clients agree for free. The reader's baked FFT field has the same property (seed plus time) at higher visual quality, so nothing is lost by not following Unreal here.
- The mesh recipe (quadtree tiles, half-density rings, four-quads-into-one morph, a cheap far mesh to the horizon) is a second independent confirmation of the Crest and War Thunder recipe.
- Single Layer Water's look (colour by depth, soft shore edge, refraction) depends on reading scene depth, so it cannot be reproduced without shaders; the nearest portable substitute is AC3's baked distance-to-shore ramp.

### Gaps
- I found no primary Epic talk or post on Fortnite's water specifically; the docs do not mention Fortnite.
- The docs I read give no foam method, no specular or normal-map filtering details, no LOD count and no timings.
- How buoyancy queries the waves on the CPU is on a page I did not read.

---

## 6. NVIDIA WaveWorks, War Thunder (Gaijin) and Atlas (Grapeshot)

### Takeaway
WaveWorks is the most fully documented run-time FFT pipeline: the spectrum is split into four cascades of different patch sizes, foam comes from the Jacobian with a threshold above zero plus a simulated "turbulent energy" that fades and blurs, the mesh is a view-frustum quadtree with geomorphing, and the gameplay copy of the sea is a separate 128 x 128 CPU simulation. Atlas uses WaveWorks 2.0; its GDC 2019 deck exists but I could read it only through third parties.

### Cited Findings

Wave source (War Thunder, WaveWorks)
- [P, NVIDIA slides] Classic Tessendorf: Phillips spectrum, simulation in the frequency domain, inverse FFT to a texture whose R, G, B are the X, Y, Z displacement. One FFT looks natural close up but repeats visibly at distance, and bigger FFTs are expensive. — ["Ocean simulation and rendering in War Thunder", Tim Tcheblokov (NVIDIA), CGDC 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] The fix is cascades: split the spectrum into 4 cascades, run 4 simulations and inverse FFTs, and combine the resulting textures. The slide's figure labels patch sizes from 5 m to 1 km. Benefits listed: a wide range of wavelengths, more detail up close, fewer repeats far away. (texture/vertex: a baked field can be split the same way) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] Cascades are faded out and dropped with distance (all four close up, then fewer, then only the largest), which reduces noise and GPU work. (vertex) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P, product page] WaveWorks runs in the frequency domain with a spectral wind-wave model based on dual JONSWAP spectra, plus interactive waves with a dispersion relation, then inverse FFTs; it is parameterised by real-world inputs such as wind speed and direction, tuned from ripples to storm on the Beaufort scale; features listed include a quad-tree tile-based geometry generator, several simulation detail levels, foam simulation, an anisotropic physically based BRDF, readbacks for game physics and a no-graphics path for servers. — [NVIDIA WaveWorks](https://developer.nvidia.com/waveworks)

Mesh (War Thunder)
- [P] The surface is a quadtree defined by the view frustum, quick to build each frame. Each node is a regular vertex grid plus edge strips, drawn from precomputed vertex and index buffers. It gives dense triangles near and coarse far, but pops when levels change. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] Geomorphing in the vertex shader removes the popping with smooth transitions between levels, works with or without hardware tessellation, and lets mesh density be set per client. (vertex) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)

Foam (War Thunder)
- [P] Basic foam follows Tessendorf's suggestion, the Jacobian J of the flat-to-displaced mapping: J > 1 stretched, J < 1 squeezed, J < 0 overlapping (the wave breaks). War Thunder triggers foam at J < M with M about 0.3 to 0.5 rather than at zero, and modulates the foam textures by `saturate(k * (M - J))`. The slide's verdict: breaking areas look better, but the foam vanishes the moment the crest passes. (the J value is vertex or baked texture; the texture modulation is shader) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] Advanced foam: breaking waves inject "turbulent energy" into each cascade; the energy dissipates over time (an exponential fade) and in space (a blur), simulated per cascade in a pixel shader and combined. Turbulent energy is the foam intensity. Surface stretching also matters: stretched water has a thinner foam layer, squeezed water a thicker one. Foam textures are modulated by energy and stretching, with dense foam added on the breaking areas. (a per-frame simulation; bakeable into a looping field) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] The same energy also stands for bubbles mixed into the water: a "milkiness" scaled by energy is added to the refraction colour. (as a tint, vertex) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)

Shore waves (War Thunder)
- [P] Shore waves are Gerstner waves whose phase is the distance to shore, read from a distance field made on the GPU when a map loads: 4k x 4k texels for a 65 km x 65 km world, RGBA8 with depth, distance to shore and the field's gradient. Amplitude is the significant wave height; normals are analytic; a sawtooth of the phase gives the foam. Waves are scaled by depth, their tops pushed forward, and ocean and shore displacement and normals are blended. Regularity is broken with noise and by applying group speed (half the phase speed). A "downwind" texture measuring how open the water is to the wind shrinks waves behind islands and removes them in rivers and lakes. (texture + vertex) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)

Detail by distance and cost (War Thunder)
- [P] A slide tabulates quality by range. My reconstruction from the extracted text (the table's layout was lost): close up uses all cascades for displacement and normals, a dense grid, distorted refraction and reflection, full shore interaction, full wakes and light scattering; mid range uses some cascades, a coarse grid, simple refraction, blurred reflection, wakes as normals only, scattering still on; at distance only the largest cascade, a flat quad, no refraction, blurred reflection, shore as normals and foam only, no scattering. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] Timings: simulation about 0.5 ms on a GTX 770 and about 5 ms on a GK108 (a low-end mobile GPU); rendering about 0.5 ms and about 2 ms on the same. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)

The sea for game physics (War Thunder)
- [P] Physics uses its own CPU simulation, identical on the server and every client, at a fixed 48 ticks a second; graphics uses a separate simulation (GPU where possible, per frame). The physics spectrum is downsampled to 128 x 128 while graphics runs 128 x 128 to 512 x 512; the two agree to within 5 cm at 3 m amplitude. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] Because lag can force the server to re-run up to 24 ticks (500 ms) and a client up to 72 (1.5 s), re-simulating the sea is too costly, so results are cached: slices of 4 cascades x 128 x 128 x 3 values, about 800 kB each, 72 slices being about 57 MB; small-wave cascades can be left out and physics can run at half rate. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- [P] Reading the height at a point: because displacement is horizontal as well as vertical, start with the query point as the guess, read the displacement there, move the guess back by the horizontal part, and repeat; 4 steps is enough. Projectiles need a ray march through the water with the same lookup at each step, stopping when the refinement is under a threshold (5 cm in the sample). (CPU) — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)

Atlas
- [P, developer interview] Atlas's oceans use WaveWorks 2.0. Grapeshot co-founder Jesse Rapczak says the server runs the simulation at a resolution and CPU cost suited to physics and syncs it, while clients raise the visual quality of the same simulation; buoyancy was written by the team; GPU foam simulation and spray come off the surface round ships, with foam emitted at shorelines; integration took a day or two against weeks for Ark's earlier custom water. — [NVIDIA Developer blog, "NVIDIA WaveWorks 2.0 debuts in Grapeshot Games' ATLAS"](https://developer.nvidia.com/blog/nvidia-waveworks-2-0-debuts-in-grapeshot-games-atlas/)
- [P, not read] The GDC 2019 talk is "Wakes, Explosions and Lighting: Interactive Water Simulation in Atlas" by Mark Mihelich (Grapeshot) and Tim Tcheblokov (NVIDIA); its agenda is sea-state simulation, buoyancy physics, rendering, and interactive wakes and explosions. The PDF is over 10 MB and my tool could not open it. — [GPUOpen-hosted slides](https://gpuopen.com/gdc-presentations/2019/gdc-2019-agtd6-interactive-water-simulation-in-atlas.pdf)
- [T] A blog that walks through the talk describes its lighting equation as like a standard physically based one plus environment reflection and a scattering term. The scattering term has four parts: k1, scaled by wave height (more scatter in tall waves); k2, the strength of light reflected toward the eye; k3, a Lambert cosine term; and k4, an ambient amount. Each is multiplied by an artist-chosen scatter colour and the sun's colour, with an ambient or bubble colour for the last. The formula itself appears there only as an image. (all four inputs are per-vertex quantities) — [Konstantin's blog, "Ocean Simulation and Rendering"](https://konstantinkz.github.io/blog/water)
- [T] A Godot re-implementation says its lighting largely follows the BSDF in the Atlas talk, changing only the microfacet distribution to GGX from the talk's Beckmann; its foam follows Tessendorf (Jacobian below zero where crests fold), accumulated in a texture with grow and decay rates; it layers several cascades, each with its own tile size, to hide tiling. — [2Retr0/GodotOceanWaves README](https://github.com/2Retr0/GodotOceanWaves)
- [T] Another write-up says Atlas computes the Jacobian to find folding waves, then blurs and fades the foam, and that it approximates scattering through waves because computing it exactly is too costly. — [j111m, "Water in modern games"](https://j111m.github.io/posts/Ocean)

### Inferences
- War Thunder's deck answers the reader's determinism question for a baked field: keep a low-resolution copy (128 x 128 per cascade) for anything that decides the game, and let the drawn sea be finer. The quoted error (under 5 cm at 3 m amplitude) says the coarse copy is close enough for buoyancy.
- The 4-step fixed-point lookup is what a server or client needs to get a true height at an (x, z) from a field with horizontal (choppy) displacement.
- Foam that persists needs history (energy that fades and blurs). Since the reader's field is baked and loops, that history can be baked too: run the injection, fade and blur offline over the loop (wrapping in time) and store the result as an extra channel, which is exactly what AC3 did.
- The foam threshold above zero (J < 0.3 to 0.5) is a practical number to start from: waiting for J < 0 gives too little foam.
- The Atlas scattering term's k1 (wave height times a view-toward-sun factor) is the same idea as AC3's and Crest's fakes; three independent systems putting crest glow on "height, sun behind the wave, viewer facing the sun" is good evidence that this cheap heuristic is what sells the effect.

### Gaps
- The Atlas deck's actual formulas (the scattering term, the specular BRDF, cascade count and sizes, foam constants, timings) are unverified by me; only third-party descriptions were readable.
- WaveWorks' own programming guide (cascade sizes, tessellation metrics) was not found.
- War Thunder's shading formulas (Fresnel, specular, the scattering term) are in images, not in the deck's extractable text.

---

## 7. Far Cry 5, Red Dead Redemption 2, Ghost of Tsushima

### Takeaway
A primary talk exists for Far Cry 5's water, but it is about rivers and lakes and I could not read its content; I found no primary water talk for Red Dead Redemption 2 or Ghost of Tsushima. None of this section should be relied on for technique.

### Cited Findings
- [P, listing only] "Advanced Graphics Techniques Tutorial: Water Rendering in Far Cry 5" (GDC 2018, Branislav Grujic of Ubisoft Toronto and Cristian Cutocheras of AMD) covers a new water system with materials for lakes and waterfalls; its agenda includes the engine and rendering goals, how a single frame is rendered, and optimising with half-precision maths. — [80.lv summary of the session](https://80.lv/articles/the-gdc-talk-water-rendering-in-far-cry-5); [GDC Vault listing](https://gdcvault.com/play/1025033/contactUs)
- [P, snippet] The SIGGRAPH 2018 Advances talk on Far Cry 5 notes the team wanted sloped water for river rapids, which ruled out planar reflections. — ["The Challenges of Rendering an Open World in Far Cry 5", Advances 2018](https://www.advances.realtimerendering.com/s2018/The%20Challenges%20of%20Rendering%20an%20Open%20World%20in%20Far%20Cry%205%20(With%20Notes).pdf)
- [P] The Red Dead Redemption 2 talk in the 2019 Advances course is on sky, clouds and fog, not water. — [Advances in Real-Time Rendering 2019](https://advances.realtimerendering.com/s2019/index.htm)

### Inferences
- Far Cry 5 has no open sea, so even with the slides it would inform rivers and lakes rather than this ocean.

### Gaps
- Far Cry 5's slides were not readable (GDC Vault; the Advances PDF is over 10 MB). No mesh, shading, foam or timing details obtained.
- Red Dead Redemption 2 and Ghost of Tsushima water: no primary talk found (Ghost of Tsushima was not searched in depth). Far Cry 6 and New Dawn: not searched.

---

## 8. General references: what makes rendered water look right

### Takeaway
Tessendorf's notes give the two rules that explain most of the look: what the eye reads as "water" is the pattern of surface slope, not height, because reflectivity swings from about 2% face-on to 100% at grazing angles; and far from the camera the waves too small to resolve must turn into a wider, softer highlight rather than be dropped or left to sparkle. Toksvig and LEAN/LEADR are the standard ways to do the second in real time.

### Cited Findings

Slope, Fresnel and the glitter path (Tessendorf)
- [P, course notes] The notes show a height map and a slope map of the same FFT sea and observe the slope map is the one that looks like water. The stated reason: reflectivity is a strong function of the angle between the view and the wave's normal, which is set by slope, so the slope pattern supplies the texture of the surface while height mainly decides which waves hide others. — [Tessendorf, "Simulating Ocean Water", SIGGRAPH course notes 2004, sections 4.5 and 6.2](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] Fresnel reflectivity for unpolarised light, with incidence angle θi and transmitted angle θt, and R + T = 1: `R = 1/2 [ sin²(θt - θi)/sin²(θt + θi) + tan²(θt - θi)/tan²(θt + θi) ]` (eq. 62). A water shader built on this alone lights the tops of waves, where the view is near grazing and reflectivity is high, and leaves the faces turned toward the viewer dark. — [Tessendorf 2004, section 6.2 and 6.3](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] His minimal shader mixes reflected sky by reflectivity with an "upwelling" water colour by (1 - reflectivity); the example upwelling colour is RGB (0, 0.2, 0.3). The sea's blue is attributed to reflected skylight plus light scattered back out of the volume. — [Tessendorf 2004, sections 1 and 6.3](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] The sea surface is close to a perfect mirror locally, but direct sunlight reflected from distant water looks spread out and diffuse, because many waves smaller than the camera can resolve each reflect the sun; the mechanism is like the microfacets behind the Torrance-Sparrow model, and the study of this glitter goes back to Cox and Munk. — [Tessendorf 2004, section 6](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] From under water, reflectivity reaches 1 beyond the critical angle (sin θ = 0.75, 48.6 degrees from the normal): total internal reflection. — [Tessendorf 2004, section 6.2](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)

Making FFT waves cheap, tileable and looping (Tessendorf)
- [P] An FFT patch is exactly periodic, so it tiles seamlessly. Practical patches run from 10 m to 2 km a side with grids up to 2048 x 2048. Repetition is unnoticeable while the patch is large compared with the field of view, and shows as repeated structure across the view when the horizon is only a patch or two away. — [Tessendorf 2004, section 4.3](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] Grid sizes of 128 to 512 are enough for many uses; Waterworld and Titanic used 2048 x 2048 with about 3 cm between points. His worked example is 512 x 512 over 1000 m with a 31 m/s wind and waves under 1 m suppressed. — [Tessendorf 2004, section 4.4 and 4.5](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] Phillips spectrum: `P(k) = A · exp(-1/(kL)²) / k⁴ · |k̂·ŵ|²` with `L = V²/g` for wind speed V; small waves are suppressed by multiplying by `exp(-k² l²)` for a small length l. — [Tessendorf 2004, section 4.3, eqs. 40 and 41](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] To make the animation loop exactly after T seconds, replace each wave's frequency with the nearest lower multiple of the base frequency: `ω0 = 2π/T`, `ω'(k) = floor(ω(k)/ω0) · ω0`. A longer T keeps the quantised frequencies closer to the true dispersion curve (the notes compare 20 s and 100 s). (texture: this is how a baked field loops without a seam) — [Tessendorf 2004, section 4.2, eqs. 34 and 35](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] Slopes should be computed with their own FFTs rather than by finite differences between grid points, which approximate short waves' slopes badly. — [Tessendorf 2004, section 4.3](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- [P] Choppy waves: displace grid points horizontally by `λ·D(x, t)`, where D comes from a second FFT, to sharpen crests and flatten troughs. Too large a λ makes crests pass through themselves. The Jacobian of the map x → x + λD detects this: J = 1 with no displacement, J < 0 where the surface overlaps. The smaller eigenvalue of the 2 x 2 matrix goes negative at the onset of folding, and its eigenvector points along the fold direction, so both where and which way a wave breaks are known. Real waves break when their slope exceeds about 1/6. (bakeable per texel) — [Tessendorf 2004, section 4.6](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)

Specular anti-aliasing: keeping sparkle from turning to noise
- [P, technical brief] Toksvig: averaging unit normals (as mipmapping does) gives a shorter vector, and the shortening measures how much the normals under the pixel vary. With `Na` the averaged normal, the variance estimate is `σ² = (1 - |Na|)/|Na|`, and a Blinn-Phong exponent s is replaced by a lower one with `1/s' = σ² + 1/s` (equivalently `s' = s·ft`, `ft = |Na| / (|Na| + s(1 - |Na|))`), which widens and dims the highlight instead of letting it strobe. The brief also notes the result can be baked as a gloss map. (shader as written; the baked-gloss variant is texture) — [Toksvig, "Mipmapping Normal Maps", NVIDIA technical brief, 2004](https://developer.download.nvidia.com/whitepapers/2006/Mipmapping_Normal_Maps.pdf). Note: the typeset equations were garbled in text extraction; I rebuilt them from the brief's eq. 1 and its statement of the convolved exponent.
- [P, paper page, snippet] LEAN mapping (Olano and Baker, I3D 2010) stores the first and second moments of the bump normals' distribution in a form that ordinary mip and anisotropic filtering can average correctly, so highlights from sub-pixel bumps are filtered rather than aliased, and layers of bumps can be combined. Its showcase is an ocean: two LEAN-mapped layers with the sun just off screen, at a shininess equal to a Blinn-Phong exponent of 13,777, without aliasing. It can be generated on the GPU each frame for moving normal maps. (shader) — [LEAN Mapping project page](https://userpages.cs.umbc.edu/olano/papers/lean/)
- [P, paper, snippet] LEADR mapping (Dupuy et al., SIGGRAPH Asia 2013) extends this to displaced surfaces: two mip-mapped textures hold the first two moments of the displacement's gradients and feed a microfacet BRDF. (shader) — [LEADR Mapping paper](https://perso.liris.cnrs.fr/victor.ostromoukhov/publications/pdf/SAsia2013-LEADR.pdf)

### Inferences
- "Slope, not height" means the reader's biggest lever on realism with no shader is the quality of the normals: per-vertex normals taken analytically from the baked slope field (not finite differences across triangles), plus a normal map for what the mesh cannot carry.
- "Small waves become roughness with distance" is the single rule behind Toksvig, LEAN, Crest's far smoothness and War Thunder's "normals only, then largest cascade only". Without shaders it reduces to: per ring of tiles, drop the fine cascades from the geometry and raise the material's roughness by an amount matching the slope variance of the waves that were dropped. The slope variance of each cascade of a baked field is a constant that can be computed offline.
- The sun's glint path is where this matters most: it is the one place the highlight is bright enough for aliasing to read as strobing, and its width on screen is set by roughness. A path that is a wide soft streak far away and breaks into separate glints near the camera is what correct filtering produces.
- With Fresnel near 2% face-on, the colour of water looking down is almost all "upwelling" colour (the reader's vertex colour), and near the horizon almost all reflection (the engine's environment reflection). The vertex colour therefore matters most on the near water and the wave faces tilted toward the camera.

### Gaps
- Bruneton, Neyret and Holzschuch's "Real-time Realistic Ocean Lighting using Seamless Transitions from Geometry to BRDF" (Eurographics 2010), the standard reference for moving waves from geometry to normals to roughness by distance, could not be opened (the host blocked automated access): [HAL record](https://inria.hal.science/inria-00443630). Its content here is unverified.
- Cox and Munk's slope statistics (how slope variance grows with wind speed) were not sourced directly.
- Numeric Fresnel values at specific angles are plotted in Tessendorf's figure 24 but not tabulated in the text I extracted; the "about 2% at normal incidence" figure is standard for water (index 1.33) but is not quoted from a source here.

---

## 9. Across the systems: which parts are per-vertex and which need shaders or depth

### Takeaway
Everything that shapes the sea (baked or stateless waves, cascades by distance, ring or quadtree tiles with geomorphing, a far skirt) and every mask (foam amount, crest glow, wave height, shore distance) was per-vertex or a baked texture in at least one shipped game. What needed shaders in every system was the per-pixel finish: cross-fading texture scales, thresholding foam against a pattern, Fresnel-mixed reflection and refraction, depth-based colour, and specular filtering.

### Cited Findings

Portable as per-vertex data or baked textures
- Baked, tiling, looping FFT displacement with foam baked per frame, scaled by a 0 to 12 sea-state dial of four numbers (AC3). — [fxguide](https://www.fxguide.com/?p=38193)
- Exact time loop by quantising wave frequencies to multiples of 2π/T; seamless tiling because the FFT patch is periodic. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Several patch sizes layered (4 cascades, 5 m to 1 km), with small ones dropped by distance. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- Each wave band only where the mesh can resolve it. — [Crest docs](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html)
- Stateless CPU waves summed per vertex on a ring mesh, with fixed sample positions per ring (Uncharted 3). — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- Ring or quadtree tiles with vertices snapped to a grid and morphed toward the coarser level near each ring's edge; a low-detail mesh or strip out to the horizon. — [Crest docs](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html); [Epic, Water Meshing](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-meshing-system-and-surface-rendering-in-unreal-engine); [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- Foam amount, wave height and deformation strength in vertex colour (Uncharted 3, Horizon Forbidden West), with Horizon's warning that vertex foam pops when features are smaller than triangles. — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478); [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- Foam trigger from the Jacobian with a threshold of about 0.3 to 0.5, and lingering foam as an energy that fades exponentially and blurs. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- Crest glow from view direction, sun direction and slope or height (AC3, Crest, Atlas as described by third parties). — [fxguide](https://www.fxguide.com/?p=38193); [Crest docs, Water Appearance](https://crest.readthedocs.io/en/stable/user/water-appearance.html); [Konstantin's blog](https://konstantinkz.github.io/blog/water)
- Shore colour and opacity from a baked distance-to-shore ramp; coastal foam from an offline blurred shoreline map (AC3); shore waves phased by a baked distance field (War Thunder). — [fxguide](https://www.fxguide.com/?p=38193); [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- A coarse CPU copy of the sea (128 x 128 per cascade) for gameplay, with a 4-step lookup for height at a point. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- Breaking waves from one baked cross-section texture applied along artist wavefronts (Horizon), at the cost of very dense triangles. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

Needs a custom shader
- Cross-fading normal and foam textures between two scales per pixel (Crest); UV flow with two phase-shifted samples (Uncharted). — [Crest docs](https://crest.readthedocs.io/en/4.20.1/user/system-notes.html); [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478)
- Thresholding a foam pattern by a foam value per pixel: AC3's three-channel foam ramp, Crest's two thresholds with black-point fade, War Thunder's `saturate(k(M - J))` on foam textures. — [fxguide](https://www.fxguide.com/?p=38193); [Crest README](https://github.com/ivdstudios/crest-oceanrender); [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- Specular filtering by normal variance (Toksvig, LEAN, LEADR). — [Toksvig 2004](https://developer.download.nvidia.com/whitepapers/2006/Mipmapping_Normal_Maps.pdf); [LEAN Mapping](https://userpages.cs.umbc.edu/olano/papers/lean/)
- Artist-tuned Fresnel blends of reflection and refraction (Uncharted, Crest). — [GDC 2012 slides](https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478); [Crest docs, Water Appearance](https://crest.readthedocs.io/en/stable/user/water-appearance.html)

Needs the depth buffer or scene colour
- Refraction, depth fog and colour by water depth, soft edges at the shore, caustics on the seabed (Unreal Single Layer Water, Crest, Uncharted, AC3's shallow-water shader). — [Epic, Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine); [Crest 4.9 docs](https://crest.readthedocs.io/en/4.9/user/technical-information.html); [fxguide](https://www.fxguide.com/?p=38193)
- Screen-space reflections (Unreal). — [Epic, Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)

### Inferences
- Shader-free stand-ins for the per-pixel finish, in order of likely value: (1) per-ring roughness that rises with distance, matched to the slope variance of the wave bands dropped from that ring's geometry; (2) per-ring normal-map tiling scale (Crest's idea without the cross-fade), with the ring boundary placed where roughness or haze hides the step; (3) crest glow and foam whitening written into vertex colour from baked height, Jacobian and a view-and-sun term, with the foam texture's own pattern doing the fine detail; (4) AC3's opaque deep-water path as the default, since AC3 itself used the transparent, depth-reading shader only in shallows within about 400 m.
- AC3 confirms an opaque deep sea with no refraction is acceptable in a AAA ocean; the transparent path was a shallow-water extra.
- If only one thing is baked beyond displacement, the sources point to a foam or energy channel (AC3, War Thunder) and exact slopes (Tessendorf) as the two with the most visible payoff.

### Gaps
- None of the sources state how much of the final look each per-pixel feature is worth, so the ordering above is my judgement, not a cited ranking.
- No source here measures a CPU-updated ocean mesh on phone-class hardware; Uncharted 3's SPU figures and War Thunder's CPU timings were not in the readable text.
- Whether Roblox's built-in material applies Fresnel to reflections, how it mips normal maps, and whether roughness can vary per tile cheaply are engine questions outside this research.
