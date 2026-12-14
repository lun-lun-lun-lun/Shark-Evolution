# A good-looking sea in Roblox on low and mid-end phones: colour across space, reflections, foam (state as of 2026-11-05)

Evidence tags used on every claim:
- **[doc]**: Roblox Creator Docs or API reference, opened for this note.
- **[staff]**: a post by Roblox staff or an official announcement.
- **[community]**: a DevForum or Unity forum post, opened. Anecdotal, usually PC.
- **[snippet]**: seen only in a search summary; the page was not opened or the text was not confirmed. Treat as unverified.
- **[project]**: this repo's own Studio result, as recorded on [wiki/systems/water.md](../../wiki/systems/water.md) or in code.
- **[earlier notes]**: verified in [roblox_and_mobile.md](../Game%20water%20visuals%20and%20techniques/roblox_and_mobile.md), restated only where the argument needs it.
- Everything under **Inferences** is untested unless it says otherwise. No public source gives a phone measurement for any technique here, and nothing here has run on a 2–3 GB phone.

## How can a sea change colour across space with no shaders and no depth buffer?

### Takeaway
The ripple material can't carry world-scale colour, because a MaterialVariant repeats every `StudsPerTile` and the patch moves with the camera. The cheapest route is to paint colour into what is seen through the 0.6 see-through surface: replace the flat `DEPTH_SHEET_COLOUR` sheets with one large low-resolution colour map, which adds no blended layer. Vertex colours and EditableMesh are the only ways to colour the surface itself, and both are unproven with a variant-switching skinned mesh.

### Cited Findings
**MaterialVariant and per-part Color**
- A MaterialVariant's ColorMap sets albedo and "The alpha channel is not used". **[doc]** — [MaterialVariant](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant)
- A variant maps onto a part, plain or skinned, from the part's corner rather than in world space. **[project]** — [water.md, Surface](../../wiki/systems/water.md)
- Colour variation through `SurfaceAppearance.Color` is the recommended approach: "upload a single texture and use the Class.SurfaceAppearance.Color property to apply various tints". **[doc]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Tinting is a multiplier on the ColorMap, "does not affect performance", and saves memory by reusing a map. **[doc]** — [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- The game already tints the frames by part colour (`TOP_COLOUR`), and part colours can change per biome without new textures. **[project]** — [water.md, Look](../../wiki/systems/water.md)

**Vertex colours on imported meshes**
- Vertex paint on an FBX imported as a MeshPart displays correctly; the same mesh in a SpecialMesh loses it. **[community, Oct 2020]** — [Vertex painting is broken for SpecialMeshes](https://devforum.roblox.com/t/vertex-painting-is-broken-for-specialmeshes/810715)
- Black faces on an import were attributed to painted vertices multiplying the texture by black, which implies a multiply with the mesh texture. **[snippet]** — [FBX mesh part has black faces](https://devforum.roblox.com/t/fbx-mesh-part-has-black-faces-on-import/682347)
- SurfaceAppearance in Overlay mode doesn't respect vertex colours. Staff said this "isn't currently on the roadmap", because tinting the underlying colour by vertex colour is cheap while tinting the texture before overlaying is more expensive. **[staff, Feb 2021]** — [SurfaceAppearance ColorMap does not respect baked vertex colors](https://devforum.roblox.com/t/surfaceappearence-colormap-does-not-respect-baked-vertex-colors/985602)
- Imported vertex colours are not documented as settable. No property exposes them on a MeshPart in the pages read. `SpecialMesh.VertexColor` is a separate solid tint per a forum reply. **[snippet]** — same search as the threads above.

**EditableMesh and EditableImage**
- EditableMesh colours are runtime-settable: `AddColor` "Adds a new vertex color attribute to the mesh and returns a color ID", with alpha 0 fully transparent and 1 opaque. `SetColor` "changes the vertex color for every face corner that references this color ID", `SetColorAlpha` does the same for alpha, and `SetFaceColors` assigns IDs to a face's corners. New attributes default to white. **[doc]** — [EditableMesh](https://create.roblox.com/docs/reference/engine/classes/EditableMesh)
- `SetVertexColor` and `SetVertexColorAlpha` were deprecated in build 640 and removed in 648, per the API changelog. **[snippet]** — [Updated API thread](https://devforum.roblox.com/t/how-to-color-specific-editablemesh-vertices-using-the-updated-api/3187530)
- Limits: 60,000 vertices and 20,000 triangles, up to 4 bones per vertex, "strict client-side memory budgets", "currently expensive for memory usage", and it "fails by default in published games" unless **Enable Mesh / Image APIs** is on. Fixed-size meshes "are more efficient in terms of memory". The page doesn't say whether loading an asset keeps its colours. **[doc]** — [EditableMesh](https://create.roblox.com/docs/reference/engine/classes/EditableMesh)
- EditableImage: max 1024×1024, "Only a single EditableImage can be updated per frame on the display side", multi-referencing saves memory, and it works in any image Content property such as `MeshPart.TextureContent`. **[doc]** — [EditableImage](https://create.roblox.com/docs/reference/engine/classes/EditableImage). It is excluded from texture streaming with no plans to add it. **[staff]** — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
- **ID check, status conflicting:** the docs don't mention ID or age. A user said on Jan 31, 2026 they needed 13+ verification for EditableMesh ([FFT Ocean, p.2](https://devforum.roblox.com/t/realistic-fft-ocean/2950964?page=2)). A release 741 line quoted on Sep 30, 2026 removes the requirement, and a user said on Oct 6 they were still asked. **[community; earlier notes]** — [Release Notes for 741](https://devforum.roblox.com/t/release-notes-for-741/4906281)
- Shoreline colour on an EditableMesh ocean: vertices "slightly transparent and colored differently near shallow water", but "for vertex transparency to work, the entire ocean plane needs to be slightly transparent". The author called this an unintended Roblox issue. **[community, Mar 2025]** — [Simulated Ocean with EditableMesh](https://devforum.roblox.com/t/simulated-ocean-with-editablemesh/3562339). The same page links a thread titled "Low FPS due to EditableMesh 'transcodeVerticesAndCalculateBounds' (40–70ms frame time)"; only the title was seen.
- The Realistic FFT Ocean colours by vertex and uses no UVs. **[community, Dec 2024]** — [FFT Ocean, p.2](https://devforum.roblox.com/t/realistic-fft-ocean/2950964?page=2)
- Depth colouring on an EditableMesh ocean cost about 1–2 ms. **[community, 2024; earlier notes]** — [Optimized EditableMesh Ocean](https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817)
- EditableMesh rebuild cost measured about 0.65 µs a vertex on this PC (`BatchSetValues`), with 1 draw call. **[project]** — [water.md, drawing race](../../wiki/systems/water.md)

**Decals and Textures**
- A Decal's `ColorMapContent` sets "the color and opacity of the surface". Adding a normal, roughness, metalness or emissive map makes it a PBR surface. `UVOffset` and `UVScale` are added to and multiplied into every UV. `ZIndex`: "Lower values are rendered first". **[doc]** — [Decal](https://create.roblox.com/docs/reference/engine/classes/Decal). No announcement or date for PBR Decals was found.
- Decals and Textures don't map by mesh UVs; they are "projected onto one of the face normals". **[community, Sep 2022, no staff reply]** — [Allow Decals/Textures to read MeshPart UV maps](https://devforum.roblox.com/t/allow-decalstextures-to-read-meshpart-uv-maps/1978587)
- Changing a decal on a skinned mesh sends bones back to their initial pose, causing a flicker. **[snippet; two posts in the summary, not confirmed when opened]** — [Skinned MeshParts are live](https://devforum.roblox.com/t/skinned-meshparts-are-live/831011?page=35)
- About 40 UVOffset decals on one part dropped a GTX 1050 Ti to 20 fps, because each shades the whole face. **[community, 2026; earlier notes]** — [Decal UVOffset thread](https://devforum.roblox.com/t/decal-uvoffset-uvscale-causes-significant-performance-impact/4802916)
- "Objects like decals, textures, and particles don't batch well and introduce additional draw calls". **[doc]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- A thread title reports that Textures against transparency cause overlapping problems. **[snippet]** — [Textures against Transparency](https://devforum.roblox.com/t/textures-against-transparency-causes-overlapping-issues/2319701)

**SurfaceAppearance alpha on a sheet**
- AlphaMode Transparency "Removes the visible mesh based on transparency in the ColorMap". At `MeshPart.Transparency` 0 "the Roblox engine can render them with proper depth-based occlusion"; at 0.02 or higher it blends better for soft edges. **[doc]** — [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance)

**Flat Beams**
- A beam is two triangles per segment with Color and Transparency sequences, and `LightEmission` 0 is normal blending while 1 is additive. **[doc; earlier notes]** — [Beam](https://create.roblox.com/docs/reference/engine/classes/Beam)
- No maximum `Width` is documented; values below 0 reset to 0. **[doc]** — [Beams guide](https://create.roblox.com/docs/effects/beams)

### Inferences
**Arithmetic for the current stack (0.6 surface, 0.5 sheet at 52, opaque sheet at 168, normal blending, lighting ignored).** On screen from above:
- Surface colour: 40%.
- 52-stud sheet: 30%.
- 168-stud sheet: 30%.

Painting only one sheet moves the result by at most 30% of the painted difference, so a 100-level change in the map reads as 30 levels. Painting both gives 60%. Seabed shallower than 52 studs shows at 60%, so it already dominates shallows.

**Memory ceiling.** Roblox gives no bytes-per-pixel figure, only that 1024² costs four times 512² **[doc]**. Taking uncompressed RGBA8 plus mips as an upper bound:
- 256² ≈ 0.35 MB.
- 512² ≈ 1.4 MB.
- 1024² ≈ 5.6 MB.
- The flipbook, at about 96 maps of 256² (32 × colour, top normal, under normal), is at most about 34 MB before compression and streaming.

So one 512² painted map is about 4% of what the sea's ripples may already use. At 512² over 2048 studs a pixel is 4 studs, which is plenty for bay-scale hue with bilinear filtering.

| Option | Colour varies by | Fits the skinned patch with 16 Hz variant switches? | Extra blended layers | Script cost | QL1 survival | Verdict |
|---|---|---|---|---|---|---|
| **Painted map on the existing under-surface sheets** | World | Yes. Nothing touches the patch | 0 (replaces the flat sheet) | One offset write per sheet per patch step, or none if world-fixed and opaque | Colour maps survive **[project]** | **Best first test** |
| **Per-part Color on patch and four frame parts** | 5 coarse cells that follow the camera | Yes. One write each, at a slow rate | 0 | Very low | Yes | Good for slow change by zone; seams show if adjacent colours differ much |
| **Paint the seabed itself** (next section) | World | Yes | 0 | None | Yes | Best for shallows |
| **Imported vertex colours on the patch** | Patch space only, so it moves with the camera | Unknown whether variants multiply them; needs one test | 0 | None | Unknown | Only for view-relative tricks such as a lighter edge where patch meets frame |
| **EditableMesh colours on the patch** | World, rewritten at each patch step | Unknown; it replaces the imported mesh | 0 | About 2,400 vertices × 0.65 µs ≈ 1.6 ms per step on PC if a colour edit forces the same rebuild | Unknown | Tier 2 at most, after a phone test. Needs the dashboard toggle |
| **Texture or Decal on the patch** | World with an offset write per step | Risky: projection isn't by UV, bone behaviour unknown, snippet of pose resets | 1 over the whole patch | Low | Colour should survive | Avoid on the skinned patch |
| **Texture or Decal on far frame parts only** | World | Yes, plain flat parts | 1 over the far sea | One write per part per step | Colour should survive | Fine if the frame goes opaque (see phone limits section) |
| **EditableImage as a world map** | World and changeable | Same as a sheet | 0 if on a sheet | Budget and memory | Yes | Only for changing colour (blood, storms). Unstreamed, budgeted, needs the toggle |
| **Big flat Beams with ColorSequence gradients** | Along one axis, drifting if textured | Yes | 1 per beam, sorted by centre | None with `TextureSpeed` | Beam look may change **[doc]** | For wind patches, not base colour |
| **SurfaceAppearance on the sheet** | World if the sheet is a mesh | Yes | 0 at Transparency 0 | None | Colour survives | Needs a new mesh through the importer; a plain part with a Texture avoids that |

**Why a Texture on a following sheet, not a world-fixed see-through sheet:** a sheet whose centre falls behind the camera draws over the surface **[project]**. A see-through painted sheet therefore has to keep following the water's centre, and it stays world-locked by writing `OffsetStudsU/V` (minus the part corner's position) on each patch step. An **opaque** painted sheet has no sort problem and can stay fixed in the world, so the 168-stud level is the easy half.

**Decal or Texture layering:** two Textures on one part should draw in `ZIndex` order **[doc]**, so their order shouldn't flip the way separate parts do. That would make a second drifting layer on the same part safer from sort bugs, at the cost of another full-face blend. A bug report title says stacked decals can flicker between top and lower decal with viewing angle or distance, so check it first. **[snippet]** — [Decals on parts flicker](https://devforum.roblox.com/t/decals-on-parts-flicker-between-the-top-decal-and-decals-underneath-when-viewing-angle-or-distance-changes/2463254)

**The patch's own colour is still one colour.** Hue seen in the near field comes from below, so sun glitter and streaks stay `TOP_COLOUR`. That should read as water over a coloured depth, which is what real water does.

### Gaps
- Whether a MaterialVariant on a MeshPart multiplies imported vertex colours. No source, and this is the deciding test for vertex colour. Whether they survive on a skinned MeshPart is also undocumented.
- Whether `CreateEditableMeshAsync` keeps an asset's vertex colours, and whether switching `MaterialVariant` on an EditableMesh-backed part behaves like an imported one.
- How a Texture sorts when its parent part has `Transparency` 1 against see-through parts. The 2026 thread "Decal UVOffset - UVScale distance issue" was not opened.
- Maximum `StudsPerTile` on a MaterialVariant, and maximum Beam `Width`.

## How can colour be shown by depth over a seabed when the world is known in advance?

### Takeaway
This is a solved problem on old phones: bake or compute depth into the opaque objects so deeper things are already water-coloured, and no depth read is needed. In Roblox this means painting the seabed by depth at build time, plus a baked depth map on the sheet just under the surface. A see-through layer lying on the seabed adds overdraw for no gain.

### Cited Findings
- **Fade the object, not the water.** Compute blend on the seabed and other objects from their world height, blending toward a deep-water colour, so the water shader only handles specular. Limitation: it assumes a flat water height. **[community, Aug 2017]** — [Mobile water with depth alpha](https://discussions.unity.com/t/mobile-water-with-depth-alpha-or-depth-opacity-or-darker-stuff-deeper/672814)
- On a Galaxy Note II (GLES 2.0) the depth-buffer version looked wrong; the vertex-height version looked "almost exactly like the depth buffer version" and ran well. **[community, Feb 2018]** — [same thread](https://discussions.unity.com/t/mobile-water-with-depth-alpha-or-depth-opacity-or-darker-stuff-deeper/672814)
- A forum summary of the idea: fading to a deep colour means "because everything in 'deep water' is the same color, nobody knows". **[snippet]** — same thread.
- **Amikin Village** (a mobile game, write-up Mar 2026) bakes in Houdini onto the water mesh: path distance to the nearest wave start (UV1.x), a wave mask (vertex colour y), and vertical distance to the bottom by raycasting down to terrain (UV1.y), treated as water depth. No runtime simulation. The baked masks are static and tied to the map. No frame times given. **[secondary, technical blog]** — [Ocean waves shader](https://bitreal.github.io/Technical-Art-Blog/2026/03/04/ocean_waves_shader.html)
- Mobile midcore water commonly uses an alpha-channel transparency mask instead of depth calculations. **[secondary; earlier notes]** — [Azur Games](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal/)
- A premade shallow map breaks down when the water surface moves relative to the terrain. **[snippet]** — [Water shoreline effects](https://discussions.unity.com/t/water-shoreline-effects/523636)
- The depth sheets exist because fog thickens with distance, not depth, and they sit halfway between terraces to avoid z-fighting. The cut-off is hard, and things a few studs down stay visible at low angles. **[project]** — [water.md, Look and Open questions](../../wiki/systems/water.md)
- The map is generated and built by the project's own Python tools (`mapgen.py`, `testmap.py`, `build.py`), so its heights are available offline. **[project]** — `AGENTS.md`

### Inferences
Ranked for a bay known in advance:
1. **Paint the seabed by depth at build time.** Terraces get per-part `Color` or a map look blended toward the local water colour by their depth: sand near the waterline, teal below it, navy by the deepest terrace. Zero runtime cost and zero layers. Fish and sharks aren't tinted, which is what the sheet is still for. This is the Unity method done offline.
2. **Bake colour and alpha from depth onto one sheet just under the surface.** Run the height field through a ramp into a 256–512² PNG: alpha near 0 and pale turquoise over shallows, higher alpha and navy over deep water. Since a MaterialVariant ignores alpha **[doc]**, this has to be a Texture on a plain part or a SurfaceAppearance sheet. It behaves like absorption fixed by location, so it also softens the wiki's hard vanish at 52 and 168: a shark over a deep trench dims, while one over a reef doesn't.
3. **Add noise and wind streaks to the same bake.** That buys the anti-repetition work (see below) at no extra cost.
4. **Combine with the wiki's untested bowl idea** only if low-angle see-through remains a problem. The baked sheet handles location, while the bowl handles view path length.

Rejected:
- A see-through layer lying on the seabed: one more blended layer per screen area, and it can't do anything paint can't.
- Decals per reef: they batch badly **[doc]**.

**Swell against a fixed bake:** bones draw waves of 128 studs and up, so the sheet doesn't move with them. Near a beach the bright shallow band will not line up exactly with the moving waterline, so leave the band's outer edge soft and let the swash foam hide it.

**The two maps need separate bakes,** since the test tank and Brickwater Bay differ, and `testmap.py` and `mapgen.py` swap them.

### Gaps
- No public Roblox example of a baked bay depth map on a sheet under a mesh surface was found.
- Whether the Texture route keeps a soft alpha gradient at low mip levels on phones with dropped mips. It should, since the content is low frequency, but it's unmeasured.

## How can reflections and sky colour be improved, and what do they cost?

### Takeaway
The cheapest possible win is already sitting in a config: the map's look sets `EnvironmentSpecularScale` 0.25 while the bake-off that matched Terrain water used 1. Reflections disappear at QL1 anyway, so sky-coloured water at low levels has to be painted into colour, not reflected. Roblox publishes no cost for any of these settings.

### Cited Findings
**Environment reflections**
- `EnvironmentSpecularScale`: "Specular light derived from environment with a default of 0", especially important for metal. `EnvironmentDiffuseScale`: "Ambient light that is derived from the environment with a default of 0"; it changes with sky and time of day, and Ambient and OutdoorAmbient should be decreased as it increases. No device or quality dependence is stated. **[doc]** — [Lighting](https://create.roblox.com/docs/reference/engine/classes/Lighting)
- "When Lighting.EnvironmentSpecularScale is 0, metalness has no effect." Metal reflects coloured light and "much more light than non-metals", and smooth surfaces give sharp reflections. **[doc]** — [MaterialVariant](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant)
- Project values: `prototypes/water-bakeoff/src/server/World.luau` sets both scales to 1. `prototypes/map/src/shared/Map/MapLooks.luau` sets Diffuse 0.55 and Specular 0.25. The game's `src/` sets neither. **[project, read from code 2026-11-05]**
- The far water measured darker and more saturated than Terrain water in the bake-off, since Terrain water reflects more sky at low angles. **[project]** — [water.md, Open questions](../../wiki/systems/water.md)
- Outdoor objects reflect the skybox. Environment reflections work on "all graphics APIs except GLES2.0", and objects in the probe map are "rendered with low quality" for performance. SSR "can only run smoothly on high end devices", which is why Roblox skipped it. At the time this applied to Future lighting. **[staff, Jul 2021]** — [Better Indoor Reflections](https://devforum.roblox.com/t/better-indoor-reflections-live-for-future-lighting/1365721)
- Setting the scale to 0 was reported to disable PBR specular, not only reflections. **[community, Jul 2021]** — same thread.
- At QL1 the surface loses normal map and specular; colour and emissive remain. **[project]** — [water.md](../../wiki/systems/water.md)
- `PrioritizeLightingQuality`: when quality drops, true favours advanced shadows and high-quality shaders at closer distance, false favours view distance. **[doc]** — [Lighting](https://create.roblox.com/docs/reference/engine/classes/Lighting)
- `Reflectance` on MeshParts appears to do nothing; plain parts do show it. **[project]** Users call it legacy alongside environment reflections. **[snippet]** — [Better Indoor Reflections](https://devforum.roblox.com/t/better-indoor-reflections-live-for-future-lighting/1365721/45)

**Sky**
- Six skybox faces plus `SkyboxOrientation` (degrees, Y first), `CelestialBodiesShown`, `SunAngularSize` (default 21, 0–60), `MoonAngularSize` and `StarCount`. Default faces are named `sky512_*`. No resolution guidance. **[doc]** — [Sky](https://create.roblox.com/docs/reference/engine/classes/Sky)
- Sky streaming was "work in progress" at the Mar 23, 2026 status. **[staff]** — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)

**Light and colour settings**
- `ColorShift_Top`: "The hue represented in light reflected from surfaces facing the sun or moon". `ExposureCompensation` biases exposure before the tonemap, −5 to 5. **[doc]** — [Lighting](https://create.roblox.com/docs/reference/engine/classes/Lighting)
- Atmosphere: Haze has "a visible effect both above the horizon and into the distance". Glare needs Haze above 0. Decay is the hue "away from the sun". Offset "controls how light transmits between the camera and the sky background": lower blends far objects into the sky, and "A low offset may cause 'ghosting'" of skybox through objects. **[doc]** — [Atmosphere](https://create.roblox.com/docs/reference/engine/classes/Atmosphere)

**Post effects**
- BloomEffect, BlurEffect, ColorCorrectionEffect (`Brightness`, `Contrast`, `Saturation`, `TintColor`), ColorGradingEffect (`TonemapperPreset`: `Default` is "vivid colors and high contrast", `Retro` has less saturation and contrast), DepthOfFieldEffect and SunRaysEffect. The article gives no device support or cost, and notes some effects may not show in Studio unless Editor Quality Level is raised. **[doc]** — [Post-processing effects](https://create.roblox.com/docs/environment/post-processing-effects)
- Some post effects may be fully disabled at low levels; the enum doesn't list which. A fan wiki says level 1 turns off sun rays, depth of field and neon/bloom. **[doc; secondary; earlier notes]** — [QualityLevel](https://create.roblox.com/docs/reference/engine/enums/QualityLevel); [Graphics settings](https://roblox.fandom.com/wiki/Graphics_settings)
- A claim that SunRays and high-intensity Bloom cost most, and that colour correction tuned at level 10 turns muddy at level 1, comes only from SEO pages. **[snippet, low quality]** — [Post processing effects list](https://roblox-post-processing-effects-list.pages.dev)

### Inferences
- **First test: raise `EnvironmentSpecularScale` on the map's look toward 1** and re-compare far water with the bake-off stills. It is one number. It affects everything shiny in the scene, so check sharks and props. If the far water's brightening comes from this, part of the "darker far water" gap may be a config mismatch rather than a limit.
- **A little metalness on the top frames** (a constant map value) should strengthen sky reflection, since metal reflects "much more light". Whether it keeps any falloff with viewing angle is undocumented, and metal reflects coloured light, so it may look chrome. Worth one test at 0.1–0.3.
- **The sky is the reflection source, so paint its lower half for the sea.** A brighter band near the horizon raises low-angle far-water brightness, which is where Terrain water wins. Keep faces at 512²: 6 × 1024² is about 34 MB at the uncompressed ceiling, 6 × 512² about 8 MB, and Sky wasn't streamed as of March.
- **At QL1 nothing reflects, so baked sky hue must live in colour.** Part `Color` by zone and time of day, plus the painted sheets. Frames can shift colour on a slow timer.
- **`ColorShift_Top` is a cheap sunset:** the sea's top faces the sky, so one Lighting write warms the whole surface. It's untested on variants and at QL1.
- **Bloom is a mid/high luxury:** the sun's glitter gains a lot from it, but expect it gone at QL1 and don't tune crests or foam brightness to depend on it. The wiki already saw rays turn white at QL1.
- **ColorCorrection `Saturation`** is the direct lever on the measured over-saturated far water, but it's global. Fix colours first.
- **Don't change `SkyboxOrientation` every frame** without measuring: whether it refreshes the environment map isn't documented.

### Gaps
- No official statement on which quality level removes environment specular, or whether MaterialVariants reflect the sky on phones. The project's QL1 result is from a PC's Studio at that setting, not a phone.
- No cost figures from Roblox for any post effect, Atmosphere or environment lighting.
- Whether ColorCorrection and Atmosphere render fully at level 1 on phones. The search returned only SEO pages.

## How can a big sea look less repetitive when ripple frames repeat every 32 studs?

### Takeaway
The biggest lever is low-frequency colour showing from below, which the painted sheet already provides. After that, try `MaterialPattern.Organic` on the frames, then a larger `StudsPerTile` on the far frame parts, and only then moving overlays. Moving overlays are a tier-2 luxury, since each is a blended layer.

### Cited Findings
- `MaterialPattern`: Regular is an "ordered pattern, usually man-made"; Organic is "Material pattern has less repetition, like stone or dirt". **[doc]** — [MaterialPattern](https://create.roblox.com/docs/reference/engine/enums/MaterialPattern)
- Organic "randomly rotates and positions tiles to seem random", per a tutorial, and "This is what removes the tiling effect present on normal textures". The post doesn't mention MeshParts. **[community, Jul 2024]** — [Remove obvious tiling](https://devforum.roblox.com/t/how-to-make-detailed-textures-and-remove-obvious-tiling-effect-no-code-required/3047355)
- Another user says Organic doesn't appear to involve rotation and creates striped patterns. **[snippet; conflicts with the above]** — [Organic tiling mode with rotation](https://devforum.roblox.com/t/organic-tiling-mode-with-rotation-for-custom-materials/1995128)
- Organic breaks tiling within a part, not between duplicated parts. **[snippet]** — [Per-part Random Offset request](https://devforum.roblox.com/t/add-per-part-random-offset-property-to-materials-to-break-up-repetition-on-duplicated-part-sets/3301429)
- A forum post asked for Organic to work on regular parts, not only terrain. **[snippet, older]** — [Material Service beta, p.7](https://devforum.roblox.com/t/material-service-beta-updated-with-per-part-custom-materials-more/1754999?page=7)
- A LocalScript may set a variant's `StudsPerTile` at run time. **[project]** — [water.md](../../wiki/systems/water.md)
- Whether the 32-stud repeat shows at distance on phones loading lower-resolution textures is an open question. **[project]** — [water.md, Open questions](../../wiki/systems/water.md)
- `Workspace.GlobalWind` drives Cloud drift and optional particle drag. Beam `TextureSpeed` costs no Luau. **[doc; earlier notes]** — [Clouds](https://create.roblox.com/docs/environment/clouds); [Beam](https://create.roblox.com/docs/reference/engine/classes/Beam)
- Texture bombing is named as the standard fix for ocean repetition, without a worked answer. **[snippet]** — [Unreal forum](https://forums.unrealengine.com/t/weird-wave-reppetition-and-lack-o-details/2414302/2)
- No Roblox-specific report on wind patches or cloud shadows on a mesh sea was found.

### Inferences
Options, cheapest first:
1. **Large-scale colour noise in the painted sheet.** Patches of slightly different blue at 100–400 studs, plus long faint streaks along the prevailing wind. These can't be seen to repeat because the map covers the whole bay once. No extra layer.
2. **`Pattern = Organic` on the frames.** A one-property test on the existing variants. Three things to check:
   - Does it apply on a MeshPart and a plain part at all?
   - Does it stay seamless across patch and frame parts, given they're aligned by corners? A random per-part tile layout could break the seam the corner alignment gives.
   - Do normals stay correct if tiles rotate, and does it add texture samples? Stochastic tiling usually costs extra samples. A failure here costs one Studio session.
3. **Double the scale far away.** Give the frame parts a second set of variants with the same maps at `StudsPerTile` 64 (or 128). Those are separate instances but use the same assets, so they should add little memory. They'd have to stay on the grid. There's a visible scale change at the patch edge, softened by distance. At grazing angles mips already blur the frames, so the edge may not read.
4. **Rotate frame parts** so the pinwheel's four parts tile in different directions. It costs nothing but needs a seam check. Only useful if a directional grid is what's visible.
5. **Wind patches (tier 2).** 2–4 flat Beams, `Segments` low, textured with soft noise, `TextureSpeed` very low, low opacity, `LightEmission` 0, `LightInfluence` 0. Dark for cat's-paws, light for calm slicks. There is no multiply blend, so dark means normal alpha of a dark colour. Sort: they draw over the patch only out to roughly the 110–145 studs that foam gets **[project]**, and further off under it. At low contrast that flip should be subtle.
6. **Cloud shadows (tier 2).** Same recipe, bigger and slower, or a second low-rate offset on a sheet Texture at about 1 Hz. On a sheet, `ZIndex` makes order safe. Shadows painted below the surface can't darken the surface's own 40%, so they read softer than real ones. That may be fine.
7. **ForceField twinkle (experiment only).** See the foam section. It could add a moving sparkle over the far frame at no Luau cost, but it's unproven on phones.

### Gaps
- No documented algorithm or sample count for `Organic`, and no statement on whether it runs on meshes, or what happens to it at low quality. The tutorial and the feature request disagree on rotation.
- How much the repeat actually shows on a 2 GB phone with dropped mips. It may be masked by the blur, or the blur could make the grid more uniform. Needs a look on a real phone.

## How do Roblox's Clouds object and the horizon behave, on phones and against water?

### Takeaway
Clouds are cheap to try but can't be relied on at low levels: their look flattens with the quality slider, and only Terrain water is stated to reflect them. Make the horizon read through a painted skybox and Atmosphere, and treat Clouds as a mid/high extra.

### Cited Findings
- "clouds only render if you parent the object under the Class.Terrain class". Cover sets span, Density sets intensity (low translucent, high heavy and dark). Colour is also affected by Lighting and Atmosphere. They drift with global wind. No height, device or quality notes. **[doc]** — [Clouds guide](https://create.roblox.com/docs/environment/clouds); [Clouds reference](https://create.roblox.com/docs/reference/engine/classes/Clouds)
- Mobile rollout: PC and Mac first (Jul 2021), and "all of desktop and mobile devices will be enabled with good performance scaling" (Sep 30, 2021). Devices lacking 3D texture support: "clouds may not appear on higher quality levels until we enable fallbacks". **[staff]** — [Dynamic Skies Are Getting Cloudy](https://devforum.roblox.com/t/dynamic-skies-are-getting-cloudy/869476)
- "water will reflect dynamic clouds on all platforms in mid to high graphics quality mode (at or above 8 FRM)". That is about Terrain water. Nothing says mesh water does. **[staff, Oct 28, 2022]** — [same thread](https://devforum.roblox.com/t/dynamic-skies-are-getting-cloudy/869476)
- Users report the quality slider changes clouds, turning them "paper flat on lower settings", and clouds thinning out rather than fading. **[snippet]** — [Dynamic Skies, p.44](https://devforum.roblox.com/t/dynamic-skies-are-getting-cloudy/869476?page=44)
- No cost figures from staff in the excerpt read; developers asked and got none. **[staff thread]** — same.
- Atmosphere doesn't fog the skybox. **[doc; earlier notes]** — [Atmosphere](https://create.roblox.com/docs/reference/engine/classes/Atmosphere)
- At level 1 a thin pale strip shows at the horizon where water ends 1344 studs out and sky shows through. A larger `WATER_EXTENT` up to 2048 might push it out. **[project]** — [water.md](../../wiki/systems/water.md)
- Low-end draw distance minimum rises from 200 to 500 studs in late 2026. **[staff]** — [Fall 2026 roadmap](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

### Inferences
- **Paint the bottom of the skybox as sea.** Side faces below the horizon and `SkyboxDn` in far-water colour make the end of the frame disappear at any quality level. It works for free, and the sky already renders. This should remove the pale strip with no change to `WATER_EXTENT`. Colours must follow time of day, and a single sky means one colour per biome and time, so choose a muted mid value and let haze cover the rest.
- **Haze should match the sky at the horizon.** Set Atmosphere `Color`, `Decay` and `Haze` so the far frame fades into the sky's horizon colour, and lower `Offset` until the edge blends. Watch for the documented ghosting through far islands.
- **Paint clouds into the sky faces** for the low tier. Skyboxes draw for every player at every level, and reflections take from them too where reflections exist.
- **Add Clouds at mid/high** only if a phone test shows no cost. Clouds only need the Terrain object to parent to, not voxels. Whether an empty `workspace.Terrain` keeps Terrain's memory near zero is likely but unchecked.
- **Horizon composition:** a low sun off-axis, a bright band at the horizon, and darker water near the camera. That gradient is what lets a flat sea read as big. It should come from sky, far-frame colour and haze, none of which cost pixels beyond what's already drawn.

### Gaps
- No measured cost for Clouds on any phone, and no staff description of the low-quality look.
- Whether mesh or MaterialVariant reflections include Clouds at any level.
- Whether large frame parts are affected by the low-end draw distance (their bounds start near the camera, but it's undocumented).

## What do notably good-water Roblox games and DevForum resources actually do?

### Takeaway
None of the named games has published its method, so anything said about them is guesswork. The public record is open-source ocean modules and flipbook threads, and it agrees on three things: few bones near the camera, normal-map flipbooks by swapping variants, and foam being the first thing dropped when performance is tight.

### Cited Findings
**The named games**
- Fisch: searches found no developer write-up. **[search, 2026-11-05]** — also empty in [earlier notes](../Game%20water%20visuals%20and%20techniques/roblox_and_mobile.md).
- Blox Fruits: only gameplay guides and SEO pages. **[search]** — [Blox Fruits timeline](https://rowatcher.com/news/the-blox-fruits-timeline-from-2019-launch-to-60-billion-visits-in-2026)
- SharkBite 2: nothing technical in the earlier or current searches. Abyss: nothing in the earlier notes, not searched again. **[earlier notes; search]**

**Flipbook water reports**
- "Animated Water Variant" (Jul 2022): 25 normal-map variants from Roblox's platform content, reuploaded, used as a MaterialVariant flipbook. Can't replace Terrain water's material. **[community]** — [Animated Water Variant](https://devforum.roblox.com/t/animated-water-variant/1890196)
- SurfaceAppearance flipbook on a Gerstner mesh: one video's creator used "some 64 images". Testing a similar place on a phone showed "a lot of glitching". **[community, Aug 2024]** — [How did he achieve this](https://devforum.roblox.com/t/how-did-he-achieve-this/3115828)
- Swapping 120 SurfaceAppearances is suggested, with a warning that they "will always have that flicker from PBR recalculation", and "SurfaceAppearance: too big. MaterialService: too small" for custom water. **[snippet]** — [Moving texture thread](https://devforum.roblox.com/t/trying-to-make-surface-appearence-like-a-moving-texture/2665011); [Water normals](https://devforum.roblox.com/t/help-with-roblox-water-normals/1538596)
- Swapping a very large mesh's texture every 0.02 s gave mobile players lag spikes, and "when they looked away from the water, there was no lag". Replies called it "extremely expensive" and suggested 0.04–0.2 s. **[community, Nov 2020]** — [Ocean animation script](https://devforum.roblox.com/t/how-do-i-make-this-ocean-animation-script-optimized/883039)
- A flipbook-based FFT ocean exists (Dec 2024), no numbers. **[community]** — [FFT Ocean, p.2](https://devforum.roblox.com/t/realistic-fft-ocean/2950964?page=2)

**Measured ocean modules**
- **Cool sea mesh** (May 2024): Gerstner waves in local scripts, one bone per vertex, 289 bones a plane, planes beyond 300 studs or out of view skipped. About 27 ms a frame on an i5-650 at max graphics against 15–17 ms for an empty baseplate, and about 1.3 GB memory. Author designed for mobile but tested only on PC. Advice given: `EnableFluidForces` off, Box collision, `RenderFidelity` Performance, `CastShadow` off. **[community]** — [Cool sea mesh](https://devforum.roblox.com/t/cool-sea-mesh-optimized-and-everything/2954380)
- **Realistic FFT Ocean:** "laggy" (Nov 2024), "still very slow on lower resolutions" (Apr 2025), one contributor reporting 25 → 85–110 fps after optimising (Jul 2025), and one user removing foam to keep it smooth (Jan 2026). A major EditableMesh/Image API update broke it in Nov 2024. **[community]** — [FFT Ocean, p.2](https://devforum.roblox.com/t/realistic-fft-ocean/2950964?page=2); [post 12](https://devforum.roblox.com/t/realistic-fft-ocean/2950964/12)
- **Skinned mesh ocean timing:** 3 wave components called "the golden number", and bone reads plus transforms about 1 ms in one setup. **[community, Dec 2020]** — [Seamless custom water, p.3](https://devforum.roblox.com/t/seamless-endless-and-performant-custom-water-using-skinned-meshes-and-pbr/832505?page=3)
- **Custom material water lacks SSR,** which users say only built-in water gets, and one called it "plastic". **[community, Jan–Feb 2021]** — same page.
- **Infinite Ocean v1.4.0, JONSWAP Ocean:** see [earlier notes](../Game%20water%20visuals%20and%20techniques/roblox_and_mobile.md).

**Terrain water on phones**
- "really opaque with some reflectance" on iPad Pro 1st gen, iPhone 7 and iPad mini 4, not fixed by Level 21 (Dec 2020). Later users report it fine on phones at Level 21 and on a low-end phone (2022, 2025). No staff reply. **[community]** — [Realistic water terrain on Mobile](https://devforum.roblox.com/t/realistic-water-terrain-on-mobile/934614)

### Inferences
- The project's approach (32 MaterialVariant frames on one patch at 16 Hz) is in line with what the community does, and more careful than most, since one skinned mesh carries the switch.
- **The 2020 report matters even with its age and its different method.** Lag that vanishes when looking away from the water points to a cost that depends on the water being on screen, which fits texture binding or fill rate rather than script. The wiki's "free on PC" result doesn't rule this out on phones.
- **Glitching from flipbooks on phones has a plausible cause:** with texture streaming, each frame is used for 1/16 s out of 2 s, and frames may be resident at different mips. Nothing documents this. If it happens, the sea would pulse in sharpness at 16 Hz on a low-memory phone. Test this first on a 2–3 GB phone, watching the surface close up. A fallback is fewer frames at low tier (16 frames at 8 Hz halves map memory) or a static frame.
- The "see-through like Fisch" description in the wiki is a visual comparison, not a known method.

### Gaps
- No technical source for Fisch, SharkBite 2, Blox Fruits or Abyss. Other developers' games can't be opened in Studio, so a visual comparison on a phone is the practical route.
- Dead Rails was not searched separately. My understanding, unsourced, is that it's a train game rather than a sea game, so it may not be a useful reference.
- No DevForum post gives phone frame time or memory for a flipbook.

## What do mobile games with good seas do on low-end phones, and what transfers?

### Takeaway
Studios rarely publish water details: nothing was found for Genshin mobile's water, Sky's ocean, Hungry Shark World or Sea of Conquest. What is public says the same thing as the Roblox evidence: bake what the map tells you, keep tiers separate, and give every feature an off switch.

### Cited Findings
- **Genshin Impact:** no water breakdown found in English or Chinese searches. Slides confirm two customised pipelines, one for PC/console and one for Android/iOS. **[search; official slides via earlier notes]** — [Unity Dojo slides](https://www2.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)
- **Sky: Children of the Light:** no ocean source. GDC 2026 covers dynamic environment lighting: a cube map centred on the player, ray-traced on the CPU to keep GPU load down. **[secondary recap, not the talk]** — [Recapio digest](https://recapio.com/digest/dynamic-environment-lighting-in-sky-children-of-the-light-gdcrewind-gdc2026-gaming-by-gdc-festival-o); [GameDev.net](https://gamedev.net/news/994-dynamic-environment-lighting-in-sky-children-of-the-light-gdcrewind-gdc2026/)
- **Sea of Conquest:** nothing specific. **[search]** **Hungry Shark World:** nothing technical. **[earlier notes]**
- **World of Tanks Blitz** (Wargaming, Jun 2020): "you must give the player a switch for almost every graphics feature", avoiding "estranging low-end device users". Budget GPUs comparable to an iPad 3 set minimum specs, and shadow maps run at 60 FPS only on high-end devices. It doesn't discuss water. **[secondary interview]** — [80.lv](https://80.lv/articles/world-of-tanks-blitz-mobile-game-development-at-wargaming)
- **World of Warships** (PC) has a SIGGRAPH 2016 talk on sea surface with near, middle and far handled by one algorithm, with a component usable on low-end GPUs. **[snippet, abstract only]** — [SIGGRAPH history](https://history.siggraph.org/?p=87572)
- **Amikin Village:** baked water data (previous section). Foam in three calculated layers: wave front, wave tail, wave rollback, from baked data and a ramp around wave phase. Extras added "depending on performance budget". **[secondary]** — [Ocean waves shader](https://bitreal.github.io/Technical-Art-Blog/2026/03/04/ocean_waves_shader.html)
- **Stylized Water 2** (a widely used Unity asset): Unlit, Simple and Advanced shading modes; vertex colours can drive foam, underwater fog and wave height; the depth texture is usually required. **[snippet, a Gumroad listing whose seller may not be the author]** — [Listing](https://saliya1.gumroad.com/l/StylizedWater2). The official docs say "All the demo content is authored for desktop/console level graphics". **[vendor]** — [Docs](https://staggart.xyz/unity/stylized-water-2/sws-2-docs/)
- A mobile water skill guide budgets about 1 ms for the depth and opaque texture copy, and recommends vertex-colour depth if that costs too much. **[snippet, unverified community guide]** — [Water fluid shaders](https://www.skills.sh/adevra/unity-shader-agent-skills/water-fluid-shaders)
- Azur Games, two blended normals, cubemap reflections and alpha masks. **[earlier notes]**

### Inferences
| Mobile trick | Roblox version | Status |
|---|---|---|
| Baked depth or shore data on the water mesh (Amikin) | Baked colour-and-alpha map on a sheet; waterline polylines stored with the map | Untested; offline tools exist |
| Fade objects toward the deep colour by height (Unity, 2017–18) | Paint seabed terraces by depth at build time | Untested; zero runtime |
| Separate low-end pipeline (Genshin) | Treat QL1 as its own art target, which the wiki already does | In progress |
| Switch for each feature (Blitz) | Tier flags per layer: sheets, frame transparency, rays, foam, overlays | Partly in `Water tiers` |
| Foam front, tail and rollback (Amikin) | Three Beam strips at different offsets from a stored waterline, with different `TextureSpeed` and fade | Untested |
| Cubemap reflection | Environment specular from the sky, lost at QL1 | Available |

Nothing here supports copying a look from Hungry Shark; the project's originality rule applies regardless.

### Gaps
- No primary source for any big mobile sea's actual technique. A RenderDoc capture on an emulator is the route people use for Genshin ([Habr](https://habr.com/en/articles/874866), search summary only), and it is outside this research's scope.
- No fishing or boat game on phones with a public technical breakdown was found.

## How can foam be made better within these limits?

### Takeaway
Most of the visible foam bug is sorting against a large see-through surface, and it goes away if the surface is opaque where foam sits far away, or if foam is drawn as alpha-cut geometry. Beyond that, the extra foam worth having is cheap: baked crest streaks, and shore bands placed from a stored waterline.

### Cited Findings
- Transparent objects are sorted per part; "the depth sorting required to correctly render transparent objects is only performed on parts". Pixel-correct order-independent transparency is described as costly and needing DX10+ hardware. **[community, poster's staff status not shown, Feb 2016]** — [Transparent mesh z-index](https://devforum.roblox.com/t/transparent-mesh-messing-up-part-z-index/22607)
- A large transparent baseplate is "pretty much the worst thing you can do for layering transparent objects", since it's almost always on screen and its centre is far from its edges. TigerRabbit2, who answers as staff in other threads, said the report went to "our product people" and that an ordering approach had been prototyped before. No fix was announced. **[community; apparent staff reply, Nov 2023]** — [Trails over semi-transparent parts](https://devforum.roblox.com/t/trails-and-parts-over-semi-transparent-parts-becomes-invisibletransparent-based-on-camera-angle/2693031)
- Foam under the see-through top turns milky, jumps in brightness when a patch step passes, and out past about 110–145 studs along the view stays under it. `ZOffset` doesn't fix order on a Beam. **[project]** — [water.md, Look](../../wiki/systems/water.md)
- Fully opaque cut-out pixels at `Transparency` 0 get "proper depth-based occlusion". **[doc]** — [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- **ForceField material:** pixels with a red value close to a moving internal value become opaque, about 10% visible at a time; speed "cannot be controlled"; the behaviour seems to bounce; it needs `MeshPart.TextureID`, since Texture objects don't work; a white texture breaks it. **[community, Jun 2024]** — [How ForceField texture animation works](https://devforum.roblox.com/t/how-forcefield-texture-animation-works/3041374). Warnings about mobile cost come only from low-quality blogs. **[snippet]** — [techjunkie](https://www.techjunkie.com/roblox-use-forcefield-material/). The Materials page says only that its textures are bundled. **[doc]** — [Materials](https://create.roblox.com/docs/parts/materials)
- Flipbooks are switched off on low-memory clients; undocumented what shows then. **[doc; earlier notes]** — [Particle emitters](https://create.roblox.com/docs/effects/particle-emitters). Particles and Beams are in texture streaming as of Mar 2026. **[staff]** — [Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855). Atlases stream as a whole at one mip. **[staff]** — same.
- Mobile cap of 100 particles a second per emitter. **[doc; earlier notes]** — [Particle emitters](https://create.roblox.com/docs/effects/particle-emitters)
- Additive layers were reported as far costlier than ordinary alpha at the same size and count. **[snippet]** — [Real Time VFX](https://realtimevfx.com/t/why-are-additive-shaders-so-heavy-for-phones/23998)
- An EditableMesh ocean used an albedo map for surface foam. **[snippet]** — [Optimized EditableMesh Ocean](https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817)
- "Real coastlines need their waterline stored with the map." **[project]** — [water.md, Foam](../../wiki/systems/water.md)

### Inferences
1. **Solve the far milky foam by opaque far water.** If the frame parts are opaque from above (see phone limits), foam over them draws crisply with no order problem, since opaque draws first. Only the patch stays see-through, where the lead already handles near foam. The wiki's own note says only a surface that isn't see-through there would change the far foam behaviour.
2. **Cut-out foam meshes for long crest streaks.** A thin strip mesh with SurfaceAppearance AlphaMode Transparency at `Transparency` 0 would depth-test with the surface instead of sorting against it. Edges are hard, which may suit the stud art style; a stud-pattern foam edge could look deliberate. It's alpha-tested, so it's costlier per pixel than opaque on tile-based GPUs **[earlier notes]**, but area is small. No flipbook, so age by scaling down or fading on a schedule. It needs one new mesh through the importer.
3. **Baked crest streaks are already the cheapest foam.** The frames' colour maps carry streaks that move with the frames and survive QL1 **[project]**. Stronger streaks need the glow-mask route the wiki notes.
4. **Add long-wavelength foam in the painted sheet** only as faint streak bands (windrows), since a 4-stud pixel can't draw lace. It's seen through the surface at 30%, so it reads as old, deep foam. That also breaks repetition.
5. **Shore foam by stored waterline.** Export polylines from the map's height field at sea level, plus offsets of a few studs out. Lay Beam strips along each: swash at the line (exists), and 1–2 outer bands with different `TextureSpeed`, for Amikin's front and tail. No Luau beyond what the swash already does.
6. **Tint foam by water beneath.** Foam over shallows is whiter and warmer; over deep water, bluer. Beam and particle `Color` set on spawn from the same bake (a low-res lookup table in Luau) costs one lookup per foam event.
7. **Foam at low memory:** the 4×4 sheet is a 1024² atlas that streams as one unit, and it's the first thing to lose sharpness. Check what shows when flipbooks turn off. If the whole sheet shows as 16 tiles, tier 0 needs a plain single-frame texture.
8. **ForceField twinkle.** A plain mesh sheet with red-channel noise over a far frame could give sparkle or shimmer at no Luau cost. Speed can't be set, it probably isn't additive-free, and it's another full layer. It's a curiosity worth 20 minutes on a phone, not a plan.

### Gaps
- Whether alpha-cut SurfaceAppearance foam looks acceptable on the swell and how it handles `LockedToPart`-style riding (it would be moved parts, as anchors are now).
- No measured phone cost for any foam method. The wiki's PC figures are about 0.1 ms script and up to 108 draw calls.

## What are the phone limits, and have 2025–2026 updates changed them?

### Takeaway
Texture streaming (announced Dec 2025, on clients from about Mar 2026) changed memory the most: phones under 3.5 GB now get whatever mips fit, so low-frequency colour holds up and fine ripples don't. No update found changes transparency or adds shaders, and the roadmap through mid-2027 lists neither. No authoritative overdraw budget was found, so count layers and measure.

### Cited Findings
**Texture memory and streaming**
- "Graphics memory consumption for a texture is unrelated to the size of the texture on the disk". 1024² is four times 512². Images "usually need at most 512x512", and minor ones under 256². **[doc]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Rollout date, sources differ:** the post is dated Dec 12, 2025, while its text under a "3/23/26 Update" heading says it "is rolling out to clients across platforms starting today". So client rollout most likely began Mar 23, 2026. It needs no creator changes. Supported: MeshPart, SurfaceAppearance, Texture, Decal, MaterialVariant, base materials; by the Mar 23, 2026 update also ParticleEmitter and Beam; Sky and Terrain work in progress; EditableImage never. **[staff]** — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
- Status by device, Mar 23, 2026: high-end Android and iOS (over 3.5 GB) supported with 4K; low-end Android (under 3.5 GB) supported, 4K disabled; low-end iOS (under 3.5 GB) supported. Harmony "can dynamically set the total texture budget". No MB budgets per device are published. **[staff]** — same.
- Behaviour: baseline mips first, then raised by importance (distance, screen size). Under pressure it trims above-ideal on less important objects, then below ideal. Modern City Template: texture memory 280 → 155 MB, download 236 → 110 MB. Nothing is said about rapid material swaps. **[staff]** — same.
- A summary cites 11% fewer memory crashes and 1.9% more playtime. **[snippet, secondary]** — [BloxBot guide](https://www.bloxbot.ai/guide/roblox-spring-2026-creator-roadmap)
- Before streaming: low-memory devices "drop some mip levels" to avoid out-of-memory crashes, including 4 GB devices, and it's "not a bug". Materials such as grass and cobblestone looked very blurry on 2 GB iPads and iPhones even at 60 FPS in a baseplate. **[staff, Jul 2025; community, Jan 2025]** — [Very blurry on 2 GB devices](https://devforum.roblox.com/t/all-materials-and-many-textures-and-decals-very-blurry-on-2-gb-ram-mobile-devices-even-in-a-baseplate-game/3414955)
- 4K: lower-end devices get a lower-resolution version that fits. **[staff]** — [4K Texture Rendering](https://devforum.roblox.com/t/4k-texture-rendering/4316229)

**Transparency and overdraw**
- Near-overlapping partial transparency "forces the engine to render the overlapping pixels multiple times", with no threshold. **[doc]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Transparency always costs more than opaque, and more so on mobile; avoid multiple layers. **[Google; earlier notes]** — [Android materials](https://developer.android.com/games/optimize/materials)
- Arm's method: overdraw equals total fragments divided by screen pixels, from Streamline or Mali Graphics Debugger counters. **[vendor]** — [Mali case study](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/mali-gpu-tools-a-case-study-part-2-frame-analysis-with-mali-graphics-debugger)
- The "about 3× per pixel at 60 FPS" figure is secondhand and unsourced. **[snippet, weak]** — [Construct forum](https://www.construct.net/en/forum/construct-2/how-do-i-18/tile-variant-62526). No authoritative vendor budget was found.
- See-through parts added 1–5 ms over opaque in the project's drawing race, on a PC; the engine's draw-call stat doesn't show the difference. **[project]** — [water.md, drawing race](../../wiki/systems/water.md)
- Riptide GP's 2011 phone port was fill-rate bound from a translucent water mesh covering nearly half the screen. **[project report]** — [water.md, Open questions](../../wiki/systems/water.md)

**Quality levels and updates**
- Shadows are off below level 4 and degrade with quality. **[doc]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Glass refraction isn't supported on mobile. **[doc]** — [Materials](https://create.roblox.com/docs/parts/materials)
- Per-level table: see [earlier notes](../Game%20water%20visuals%20and%20techniques/roblox_and_mobile.md), section 3. No new official list was found.
- Shipped by Spring 2026: Texture Streaming, 4K, emissive masks, mesh streaming with better LODs, SLIM v1. Android native code generation was re-timed to mid 2026. **[staff]** — [Spring 2026 roadmap](https://devforum.roblox.com/t/creator-roadmap-2026-spring-update/4625473)
- Fall 2026: minimum draw distance 200 → 500 studs (late 2026), adaptive streaming radius by device memory and CPU (late 2026), **material layering** "Layer PBR textures with custom masks" (mid 2027), **material response improvements** (mid 2027), terrain projected decals (mid 2027), "Improvements to fluid dynamics" delayed to early 2027 with water not specified. No items on shaders or quality-level settings. **[staff]** — [Fall 2026 roadmap](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- A roughly 30% bone optimisation was praised in the release 741 thread; the note itself wasn't read. **[community; earlier notes]** — [Release Notes for 741](https://devforum.roblox.com/t/release-notes-for-741/4906281)
- The phone row read for this note (Entity Bench, 2026-11-03) is a current flagship, an iPhone 17 Pro Max, which held 60 fps with bone writes at 70 ns and part moves at about 200 ns. It isn't a water test and says nothing about 2–3 GB phones. **[project]** — [testing-and-performance](../../wiki/systems/testing-and-performance.md)

### Inferences
**Layer count now, looking across the sea from above** (each is a blended layer over much of the screen):
- Patch or frame surface: 1.
- 52-stud sheet: 1.
- Foam, rays, particles: partial.
- Opaque beneath: seabed, 168 sheet (no blend).

So the sea is about 2 full-screen blended layers plus effects. The frame is the same surface layer in the far half, so it doesn't add a third. Under water by day the frame is already opaque.

**Cuts, largest first:**
1. **Make the frame opaque from above** on low and mid tiers. It's the far half of the screen at low angles, and little of importance is visible through water at 192+ studs at grazing angles, as real water mirrors there. It should remove a large share of the surface's blended pixels (not measured), and with them sorting problems and milky far foam. Needs a colour match, as `FRAME_UNDER_COLOUR` did. Far hue then comes from per-part Color or an overlay. Looking steeply down from high up, the frame's lack of depth shows, so test at the highest camera.
2. **Drop the 52-stud sheet on tier 0.** Paint the seabed by depth and use only the opaque 168 sheet. This leaves one full-screen blend, and sharks don't dim by sheet any more.
3. **Keep the surface see-through only on tier 1+.** On tier 0 consider opaque patch with baked colour, at the cost of the look the user asked for ("Sea not seethru..."). Their decision, informed by a measurement.

**Budget suggestion:** at most 1 full-screen blend on tier 0, and 2 on higher tiers, with effects on top. That number is a judgement from the "avoid multiple layers" guidance, not a vendor rule. Measure on a low-end Mali and Adreno with the frame time on a real phone.

**Texture budget:** the painted map should be 256–512². Its content is low frequency, so dropped mips cost little. The ripple frames will lose detail first, and on 2 GB phones expect normals to be soft at best. This argues for colour-driven beauty.

**Wait-and-see:** material layering (mid 2027) may eventually allow masked world-scale colour on a surface directly. It's far off, undefined, and shouldn't shape today's choice.

### Gaps
- No published MB budget for texture memory per device tier, or a mapping from `QualityLevel` to mip behaviour.
- No release note on transparency, sorting or mobile blend cost was found. The search returned only streaming and 4K items.
- Which level Automatic selects on a 2–3 GB phone, still undocumented.
- How streaming treats 32 MaterialVariants cycled at 16 Hz. This is the most important untested risk in the current water.
</content>
</invoke>
