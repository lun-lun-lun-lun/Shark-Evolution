# Good-looking, reactive water in Roblox on low/mid-end phones, and what mobile games do (state as of Oct 30, 2026)

Tags used below:
- **[official]**: create.roblox.com docs, a Roblox staff post, or a Roblox announcement.
- **[community]**: a DevForum user post (anecdotal; usually PC).
- **[secondary]**: a third-party site, wiki, press article or blog.
- **[prototype]**: this project's own Studio test on a PC, 2026-10-30, recorded on [wiki/systems/water.md](../../wiki/systems/water.md).
- **[snippet]**: seen only in a search-result summary; the page itself was not opened or was blocked. Treat it as unverified.
- **[via earlier notes]**: a source already verified in [mobile_rendering_performance.md](../Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md).
- **[older: YYYY]**: from before 2025, so it may be out of date.

No public source gives phone measurements for any Roblox water technique. Every phone cost below is either a PC or Studio number or an inference, and the inferences are labelled.

## 1. Feasibility map: the best Roblox-native way to do each water technique, its phone cost, and how it degrades at low graphics quality

### Takeaway
Roblox can't scroll a SurfaceAppearance. Only four things animate on their own with no Luau cost:
- Beam `TextureSpeed`.
- ParticleEmitter motion and flipbooks.
- Trails.
- Terrain water's built-in waves.

Everything else (bones, CFrame moves, Texture offsets, EditableImage writes) costs script time every update.

At the lowest quality levels, the things that survive are colour maps, emissive, opaque geometry, fog and tint, and engine-animated beams and particles. Flipbooks can still be switched off on low-memory phones. What disappears:
- PBR normal maps and specular ([prototype]).
- Terrain water's transparency and reflections.
- Glass refraction on mobile.
- Shadows below level 4.
- Most post-processing effects.

So the low tier should be designed as an "unlit-style" look rather than a degraded high tier:
- An opaque surface.
- A ripple pattern and sparkle flecks baked into the colour and emissive maps.
- Fog and tint by depth.
- A few additive beams and particles.

### Cited Findings
**Effects that animate without script cost**
- Beam `TextureSpeed` sets how many texture cycles play per second; a negative value reverses the direction and 0 stops it. `TextureMode` Wrap/Static repeat the texture every `TextureLength` studs, and Stretch repeats it `TextureLength` times over the beam. `SetTextureOffset` sets the animation phase from a script. **[official]** — [Beam reference](https://create.roblox.com/docs/reference/engine/classes/Beam)
- ParticleEmitter flipbooks **[official]** — [ParticleEmitter reference](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter):
  - Layouts: Grid2x2, Grid4x4, Grid8x8 (64 frames) and Custom (`FlipbookSizeX/Y`).
  - Modes: Loop, OneShot (timed to the particle's lifetime), PingPong, and Random (crossfades between frames).
  - `FlipbookFramerate` maxes out at 30 fps. `FlipbookStartRandom` and `FlipbookBlendFrames` (crossfade or instant swap) also exist.
  - The texture size must be an exact multiple of the layout.
- Clients switch flipbooks off automatically when memory is low, and Roblox says this is likely on older phones. **[official]** — [Particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)
- Trails have `Lifetime`, `MinLength`, `MaxLength`, `WidthScale` (a NumberSequence over the lifetime), `TextureMode`, `TextureLength`, `FaceCamera`, `LightEmission`, `LightInfluence` and `Brightness`. A trail with an invalid or unloaded texture draws as a solid plane. **[official]** — [Trail reference](https://create.roblox.com/docs/reference/engine/classes/Trail)
- Terrain water waves are engine-side. `WaterWaveSize` is clamped to 0–1 studs and `WaterWaveSpeed` to 0–100 (wave cycles per minute). **[official]** — [Terrain reference](https://create.roblox.com/docs/reference/engine/classes/Terrain)

**Effects that cost script time per update**
- SurfaceAppearance has no UV offset or scroll property. Scripts generally can't change most of its properties, because the engine has to preprocess them. **[official]** — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance); [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- Texture `OffsetStudsU/V` shifts the tiled image in studs, relative to the part's axes. Decal has `UVOffset`, `UVScale` and `Rotation`, and Texture inherits them. **[official]** — [Texture reference](https://create.roblox.com/docs/reference/engine/classes/Texture); [Decal reference](https://create.roblox.com/docs/reference/engine/classes/Decal)
- **Bone writes:**
  - About 0.002 ms per `Bone.Transform` write in a single-object test. **[community, older: 2023, via earlier notes]** — [Entity system thread #25](https://devforum.roblox.com/t/how-would-i-optimize-my-entity-system-in-cpu/2620118/25)
  - About 0.4–1 ms per 200 bones per frame on PC. **[community, older: 2021]** — [thread 1159345](https://devforum.roblox.com/t/1159345), as summarised on [water.md](../../wiki/systems/water.md)
- **The ripple drift** (sliding 50 skinned tiles every frame) had a water-code p95 of about 0.52 ms. Without it, the p95 was about 0.08 ms; bones, ripples and splashes together cost under 0.1 ms. **[prototype, PC]** — [water.md](../../wiki/systems/water.md)
- **EditableImage:** only one EditableImage can be updated per frame on the display side, and the maximum size is 1024×1024. **[official]** — [EditableImage reference](https://create.roblox.com/docs/reference/engine/classes/EditableImage)

**What happens at low quality levels** (section 3 has the full table)
- **[prototype]** — [water.md](../../wiki/systems/water.md):
  - At in-game quality 1, the mesh surface loses its SurfaceAppearance normal map and specular. From above it turns flat navy, and the sun's reflection becomes blocky white smears.
  - The light web on the underside survives, because it is in the colour map and emissive mask.
  - Terrain water keeps its rippled, sparkling look at quality 1.
- Terrain water ignores the place's transparency setting below quality level 8 and turns opaque. **[community, older: 2022]** — [Terrain Water Transparency](https://devforum.roblox.com/t/terrain-water-transparency/1688952)
- Glass refraction isn't supported on mobile, which Roblox attributes to computational limits. **[official]** — [Materials](https://create.roblox.com/docs/parts/materials)
- The visual quality of both particles and beams can change with the player's graphics settings. Roblox doesn't say how. **[official]** — [Particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters); [Beams guide](https://create.roblox.com/docs/effects/beams)
- Shadows are disabled below quality level 4. **[official, via earlier notes]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Minimum draw distance:** low-end devices can currently drop it to 200 studs. Roblox plans to raise the minimum to 500 studs in late 2026, even on a low-end Android device at quality level 1. **[official]** — [RDC26: What We Announced](https://devforum.roblox.com/t/rdc26-what-we-announced/4865880); [Creator Roadmap 2026: Fall Update](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

### Inferences
**Feasibility map.** "Luau" is client script time per frame, "GPU" is mainly fill rate and overdraw, and "QL" is the in-game graphics quality level. The phone costs are judgments built from the PC and official evidence in sections 2–6; none has been measured on a phone.

| Technique | Best Roblox-native way | Phone cost | At low QL | Low-tier fallback |
|---|---|---|---|---|
| **Surface from above** | Opaque skinned MeshPart tiles (`Transparency = 0`, see below). SurfaceAppearance with a deep-blue ColorMap that already contains a faint ripple pattern and sparkle flecks; a ripple NormalMap; low roughness for sky and sun glint at mid and high QL. | GPU low (one opaque layer). About 2 draw calls per tile, roughly 50 in total, because skinned meshes seem not to instance. Textures 256–512². | Normal map and specular gone at QL1 [prototype]; the baked colour and emissive flecks remain. | The baked colour plus an engine-animated "glitter path" sprite (see below). |
| **Sun glitter path** | Mid/high QL: the specular highlight on the normal-mapped surface. Low QL: one ParticleEmitter of small additive, camera-facing sparkles placed at the sun's mirror point on the sea plane, moved once per frame. | Luau ≈ one CFrame write per frame. GPU is small if particles are few and tiny. | Particle look may change (unspecified). | Off. |
| **Surface from below** | A separate down-facing mesh: pale colour, with the light web in both the colour map and the emissive mask (the current design). | Same as from above. | Survives QL1 [prototype]. | Same mesh. |
| **Swell** | Bones in the skinned tiles, written round-robin, only near the camera (current design). For shading to follow the swell, rotate the bones to the local slope as well as translating them (untested). | Luau scales with bone writes: about 0.002 ms per write (PC, 2023) and about 0.4–1 ms per 200 bones (PC, 2021). iPhones interpret client Luau (see earlier notes). | Not affected by QL, since it is script-driven. The swell's shading cue is lost anyway once the normal map drops. | Tier 0: flat bones. |
| **Ripple drift** | 1) Drift at a low rate or only at tier 2. 2) Weld all tiles to one anchored root and move only the root (one property write; untested). 3) A few flat Beams near the camera carrying a scrolling glint texture (zero Luau, more overdraw). 4) An EditableImage normal map shared by every tile, updated once per frame (see section 2 caveats). | Prototype (PC): water-code p95 about 0.52 ms with the drift and 0.08 ms without, so the drift is most of it. | The drift is invisible once the normal map drops at QL1. | Off. |
| **Foam lines** (shore, wake, crests) | Beams in Wrap mode with `TextureSpeed`: the official waterfall tutorial uses this for flowing water. Foam patches: flat particles (`Orientation = VelocityPerpendicular`, near-zero speed, `LightEmission` about 0.25, `LightInfluence = 0`), also from the official tutorial. Crest foam: bake it into the colour map, or use rare particle bursts on crests. | Zero Luau for beams. GPU overdraw is proportional to screen area, so keep strips thin and few. | Beam and particle look may change (unspecified). | Fewer strips; baked foam only. |
| **Caustics** (shallow seabed, near the camera only) | Two flat Beams lying on the seabed with a tileable caustic texture, crossing at different `TextureSpeed`s, additive (`LightEmission = 1`, `LightInfluence = 0`). Alternatives: Texture objects with `OffsetStudsU/V` written at 10–15 Hz or tweened; an 8×8 particle flipbook; an EditableImage. | Beams: zero Luau, plus one extra blended layer over the seabed area. Textures: one property write per Texture per update, and they batch poorly. | Flipbooks may be switched off on low-memory phones [official]. | Off, or a static caustic pattern in the seabed colour map. |
| **Splashes** | Pooled ParticleEmitters fired with `Emit()`: few, large, short-lived particles. Ring: `VelocityPerpendicular` (current design). | Fill rate and overdraw [official]. The per-emitter emission cap on mobile is 100 particles/s (section 2); whether it applies to `Emit()` bursts is unknown. | Look may change; flipbooks may be off. | Halve the particle counts. |
| **Wakes** | A Trail on the fin with a real texture (a missing texture draws a solid plane), a `WidthScale` taper, a transparency fade and a `MaxLength` cap. Or two Beams forming a V behind the shark with a scrolling foam texture. | Small: a few segments and a thin strip. | Unknown. | A shorter `Lifetime`. |
| **Interactive ripples** | Bones for big splashes near the camera (tier 2, current design); flat ring particles for every splash. A community variant sinks the bones nearest the impact. | Luau for the bones; particles are cheap. | The rings survive (modulo particle quality). | Rings only. |
| **Underwater fog and tint** | Atmosphere plus a ColorCorrection preset per depth zone, changed only on a zone change, with a small dark skybox (see earlier notes). Skip Blur and DepthOfField. | No official cost numbers (earlier notes). | Fog presumably always renders (unverified). DoF, SunRays and Bloom are off at the lowest level (see section 3). | Same. |
| **Light shafts** | 3–6 `FaceCamera` Beams near the camera: additive, a vertical transparency gradient, slow noise scroll, fading with depth. SunRays is screen-space, needs a visible sun and is off at the lowest QL, so it is unsuitable under an opaque surface. | Each shaft covers a large screen area: keep them thin and few, and fade them out near the camera. | Beam look may change. | 0–2 shafts. |
| **Crossing the surface** | Compare the camera's height with the drawn surface, using hysteresis (current design). Swap the fog and tint presets instantly and play a bubble burst. Optionally flash a brief full-screen gradient (UI) to hide the frame where the near plane cuts the surface. | Negligible. | Not affected. | Same. |
| **Far water and horizon** | Flat-colour parts at sea level plus Atmosphere haze (current design). | Negligible. | Not affected. | Same. |

**Design implications for the [water](../../wiki/systems/water.md) page**
- **Make the surface opaque** (`Transparency = 0`) at least on the low tiers, rather than "0.2 or less". The evidence:
  - Transparency is always more expensive than opaque on mobile.
  - Overlapping partial transparency causes overdraw.
  - Roblox's PBR guide says opaque surfaces work better with depth-based effects.
  - A camera-filling, semi-transparent sea surface is one extra blended layer over most of the screen whenever the camera faces it.
  - Sources: sections 2 and 6.
- **Treat QL1 as its own art target.** The prototype shows the look that survives there: colour plus emissive. Mobile games do exactly this when they skip normal maps on weak devices (section 5).
- **Prefer engine-animated motion.** Beam `TextureSpeed`, particle motion and flipbooks cost no Luau, which matters most on iPhones, where client Luau is interpreted. Their GPU cost is overdraw, so they suit thin, small or few elements.
- **Pull the drift's script cost out first.** Options, cheapest first:
  - Drop it below the QL where normal maps disappear (it is invisible there).
  - Move one welded root instead of 50 parts. This is untested. The closest evidence is the 1,000-assembly test in the earlier notes: driving joints (`Motor6D.Transform`) instead of setting each part's CFrame cut movement script time from about 6 ms to about 1 ms.
  - Replace it with an engine-animated overlay.
- **Bones that only translate probably don't change the lighting.** Standard linear-blend skinning tilts normals only through bone rotation. With `Bone.Transform = CFrame.new(0, h, 0)`, the swell moves vertices but the surface shades as if it were flat. This is an inference from how skinning normally works; Roblox doesn't document it. The 2021 "Ocean wave lighting" thread (section 4) shows developers struggling to light Gerstner bone waves. Test whether rotating bones to the slope makes the swell read better from above.

**Cross-check of this project's prototype findings**
1. **The SurfaceAppearance normal map and specular drop out at QL1.**
   - Consistent with: Roblox only saying that a SurfaceAppearance's look depends on device and quality level, a 2020 user report of SurfaceAppearances not loading in the mid-ground or foreground depending on graphics settings, and a 2026 bug report of SurfaceAppearances loading inconsistently on mobile.
   - No official threshold exists.
   - A search snippet claims the effect shows only from quality 3 upward; this is unverified.
2. **Terrain water keeps its rippled, sparkling look at low quality but adds tens of MB.**
   - Consistent with: a community report that terrain water's GPU cost is low and memory is the main issue, and an official note that the bundled Water material and Terrain are not texture-streamed.
   - Watch for:
     - A 2022 report that terrain water turns opaque below QL8 (an opaque look can still be rippled).
     - A [snippet] that reflections vanish below 8.
     - A [snippet] from the Roblox fan wiki that geometric waves vanish at QL2 and below.
   - So "keeps its look" probably means its normal-mapped ripples and sparkle, not its transparency, reflections or waves. Check this in the bake-off.
3. **Sliding 50 skinned tiles dominated script cost.**
   - Consistent with: community reports that bulk bone and part moves are the main cost of mesh oceans (section 4), and the 1,000-assembly measurements in the earlier notes.
4. **The emissive light web on the underside survives low quality.**
   - No official statement about emissive at low QL was found, but it matches the general pattern that colour and emissive survive while PBR lighting terms don't.

### Gaps
- No phone measurement of any Roblox water technique was found: bones, Beams, Textures, particles or Terrain water, frame time or memory.
- No official list of what each quality level disables for SurfaceAppearance, Beams, particles or Terrain water.
- Whether the mobile particle cap (100/s per emitter) limits `Emit()` bursts is undocumented.
- **When flipbooks are switched off for low memory, the docs don't say what is drawn.** If the whole sheet appears as one image, an 8×8 flipbook would look broken. Test this before relying on flipbooks for splashes or caustics.
- Whether Beams have a maximum `Width` (needed for large flat caustic or glint beams) wasn't found.
- Whether a LocalScript can read the effective quality level when the player uses Automatic is unclear. A [snippet] from a DevForum feature request (probably [More Advanced Graphics options](https://devforum.roblox.com/t/more-advanced-graphics-options/4670101), not confirmed) says Automatic low-quality mode can't be detected and is the default for millions of players. The prototype only confirmed that `UserGameSettings.SavedQualityLevel` is readable in Studio.

## 2. Roblox engine features for water: Terrain water, SurfaceAppearance, Texture/Decal, Beam, ParticleEmitter, Trail, bones, EditableImage/EditableMesh, MaterialVariant

### Takeaway
- **Terrain water** is the only built-in water with ripples, reflections and refraction, but it has serious drawbacks:
  - Its look collapses at lower quality levels.
  - Its textures aren't streamed.
  - It hides Beams, BillboardGuis and SurfaceGuis behind it.
  - It has open streaming bugs.
  - It is read-only (no custom water material).
- **SurfaceAppearance** can't scroll and loses its normal map and specular at QL1 ([prototype]).
- **Beams and particles** are the engine's only "free" animated textures.
- **EditableImage and EditableMesh** are usable in published games via a Creator Dashboard toggle. Removing the ID-verification requirement was announced in late Sept 2026 but wasn't confirmed live. Both carry strict client memory budgets.

### Cited Findings
**Terrain water**
- Properties **[official]** — [Terrain reference](https://create.roblox.com/docs/reference/engine/classes/Terrain):
  - `WaterColor`: default (0.05, 0.33, 0.36), a dark teal that tints the water's base look.
  - `WaterReflectance`: 0–1, default 1.
  - `WaterTransparency`: 0–1, default 0.3.
  - `WaterWaveSize`: 0–1 studs.
  - `WaterWaveSpeed`: 0–100.
  - Voxel reads report water as `LiquidOccupancy`.
- Water fog **[community, Aug 2025]** — [Voxel water transparency issue](https://devforum.roblox.com/t/voxel-water-transparency-issue/3892611):
  - Above and below the water use separate fog settings, and the drawn water surface works as the mask for where underwater fog applies.
  - When the surface cuts the camera's near clipping plane, the wrong fog shows above the intersection line.
- Beams, BillboardGuis and SurfaceGuis don't render behind Glass or Water materials, and slightly transparent parts also fail to render behind water. The suggested caustics workaround was a Texture whose `OffsetStudsU/V` is tweened. **[community, Jun 2024]** — [Beams invisible under water](https://devforum.roblox.com/t/beams-invisible-under-water/3028094)
- Water transparency below quality 8 **[community, older: Mar 2022]** — [Terrain Water Transparency](https://devforum.roblox.com/t/terrain-water-transparency/1688952):
  - The global water transparency is not respected below quality 8, which switches all water to an opaque look.
  - A second user agreed this is likely why the surface goes opaque at lower levels.
  - No staff reply.
- A search summary quoted a user saying water reflections disappear below quality 8. **[snippet]** The thread wasn't confirmed; it was possibly [How to get a reflective surface (p.2)](https://devforum.roblox.com/t/how-to-get-a-reflective-surface/491868?page=2), one of the results.
- The Roblox fan wiki says that at graphics level 2 or lower the waves disappear, whatever the game's settings. **[snippet; the page returned HTTP 402 to the fetch]** — [Roblox Wiki: Water](https://roblox.fandom.com/wiki/Water)
- Other limits **[via earlier notes]**:
  - Water and Air are read-only in Expanded Terrain, so custom water materials aren't possible. **[official]** — [Expanded Terrain full launch](https://devforum.roblox.com/t/full-launch-publish-games-with-custom-terrain-materials-and-performance-improvements/4950620)
  - Terrain, Sky and the bundled Water material aren't texture-streamed. **[official]** — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
  - "Improvements to fluid dynamics" was delayed to early 2027. **[official]** — [Fall 2026 roadmap](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
  - Open bugs: wrong rendering with streaming (reported 2024, still open in early 2026), and holes and missing triangles (May 2026). **[community]** — [Streaming bug](https://devforum.roblox.com/t/terrain-water-renders-wrong-with-streamingenabled/3068489); [Holes bug](https://devforum.roblox.com/t/terrain-water-rendering-bug-with-holes-and-missing-triangles/4654068)
  - An Aug 2026 request says the water system is unchanged in more than five years and asks for caustics and underwater effects. **[community]** — [More features to the terrain water system](https://devforum.roblox.com/t/more-features-to-the-terrain-water-system/4822004)

**SurfaceAppearance (PBR)**
- Maps and properties **[official]** — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance); [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance):
  - ColorMap (albedo), NormalMap (OpenGL tangent-space only), RoughnessMap (black is smooth) and MetalnessMap.
  - `EmissiveMaskContent` (greyscale; white is full emission), `EmissiveStrength` (too high clamps to white) and `EmissiveTint`.
  - `Color` tint (no performance cost) and `ResampleMode` (bilinear or pixelated).
- AlphaMode **[official]** — [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance):
  - **Opaque:** ignores alpha. Beta, enabled under File > Beta Features.
  - **Overlay** (default): shows the part's Color where the map is transparent.
  - **Transparency:** cuts holes. At `MeshPart.Transparency` 0, opaque pixels keep proper depth occlusion. At 0.02 or more it blends, which suits soft gradients but doesn't support all effects.
  - **TintMask:** alpha controls how strongly Color tints the map.
- Opaque surfaces generally work better with depth-based effects: DepthOfField, glass and water refraction, and water reflection. **[official]** — [PBR guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- The look depends on the user's device and graphics quality level, and Roblox advises previewing at several levels. It gives no thresholds. **[official]** — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)
- **Runtime scripting:**
  - The reference says scripts generally can't change most properties, except that `ColorMapContent` can take an EditableImage for runtime-generated textures.
  - The normal, roughness and metalness Content properties are also described as holding either an asset URI or an EditableImage.
  - The API index tags these map Content properties as Plugin Security.
  - So whether a LocalScript can assign an EditableImage normal map at runtime is unclear.
  - **[official; partly conflicting]** — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)
- Quality-level reports:
  - A 2020 user saw waves look like smooth plastic because SurfaceAppearances weren't loaded at mid or foreground distance, depending on graphics settings. **[community, older: 2020]** — [SurfaceAppearance beta thread, p.18](https://devforum.roblox.com/t/surfaceappearance-studio-beta/663449?page=18)
  - A 2026 bug report says SurfaceAppearance often shows at very low quality on mobile. **[community, via earlier notes]** — [SurfaceAppearance loads inconsistently on mobile](https://devforum.roblox.com/t/surface-appearance-loads-inconsistently-on-mobile-and-often-displays-at-very-low-quality-even-if-the-phone-allows-it/4530853)

**Texture and Decal**
- Texture tiles the image every `StudsPerTileU/V` studs (it can't be zero). `OffsetStudsU/V` shifts it in studs. Resizing the part adds repeats rather than stretching. U and V follow the part's axes. **[official]** — [Texture reference](https://create.roblox.com/docs/reference/engine/classes/Texture)
- Decal (and Texture by inheritance) has:
  - `UVOffset` (added to every UV) and `UVScale` (multiplies every UV).
  - `Rotation`, applied clockwise to the UVs.
  - `Color3`, which is only a tint.
  - `Transparency`, multiplied by `LocalTransparencyModifier`.
  - `ZIndex`, for draw order.
  **[official]** — [Decal reference](https://create.roblox.com/docs/reference/engine/classes/Decal)
- **UVOffset/UVScale overdraw report** **[community, Aug–Sep 2026]** — [Decal UVOffset/UVScale performance impact](https://devforum.roblox.com/t/decal-uvoffset-uvscale-causes-significant-performance-impact/4802916):
  - Setup: a GTX 1050 Ti PC, in the Roblox Player.
  - About 40 UVOffset/UVScale decals on one visible part dropped the frame rate to 20 fps. The old approach (1,000 decals on 1,000 invisible parts) held 60 fps.
  - A reply said this was expected, and blamed overdraw: each decal still shades its whole face, transparent texels included. It recommended the old method. A search summary called the reply staff, but the fetched page doesn't label it.
- Decals, Textures and particles batch badly. **[official, via earlier notes]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Neither the Texture nor the Decal reference describes how they project onto MeshParts; both point to `MeshPart.TextureContent` for mesh textures. **[official]** — [Texture reference](https://create.roblox.com/docs/reference/engine/classes/Texture)

**Beam**
- Shape and blending **[official]** — [Beam reference](https://create.roblox.com/docs/reference/engine/classes/Beam):
  - A Bézier between two Attachments, set by `CurveSize0/1` and `Segments` (default 10).
  - `Width0/1` in studs, `FaceCamera`, and `ZOffset` against Z-fighting.
  - `LightEmission` 0 is normal blending and 1 is additive; it doesn't light the environment.
  - `LightInfluence` 0–1. `Brightness` 0–10000 applies when `LightInfluence` is below 1.
  - `Transparency` and `Color` sequences, with one transition per segment.
  - A beam only displays if it and both attachments are in Workspace.
- A beam draws its texture as two triangles per segment, and its visual quality can change with graphics settings. Roblox suggests beams for waterfalls. **[official]** — [Beams guide](https://create.roblox.com/docs/effects/beams)
- The official waterfall tutorial builds flowing water from Beams **[official]** — [Create waterfalls](https://create.roblox.com/docs/tutorials/use-case-tutorials/vfx/create-waterfalls):
  - `TextureMode` Wrap, with `TextureSpeed` 0.4 for the outflow, 1.3 for the fast drop and 1 for the slow drop.
  - `FaceCamera` and `ZOffset` on the fast drop.
  - The base has particle splashes, white water, foam (`VelocityPerpendicular`, `LightEmission` 0.25, `LightInfluence` 0, size growing from 5 to 20 studs), mist and a rainbow.
  - The tutorial gives no performance or mobile advice.

**ParticleEmitter**
- Flipbook layouts and modes and the 30 fps cap are listed in section 1.
- Orientation **[official]** — [ParticleEmitter reference](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter):
  - FacingCamera (default).
  - FacingCameraWorldUp.
  - VelocityParallel.
  - VelocityPerpendicular (flat to the direction of motion: water rings and foam).
- Other properties **[official]** — [ParticleEmitter reference](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter):
  - `Squash` curve; `LightEmission` (additive at 1); `ZOffset`; `TimeScale`.
  - `Drag` (half-life in seconds); `WindAffectsDrag` (uses `Workspace.GlobalWind` when Drag > 0); `LockedToPart`.
  - `Shape`: box, sphere, cylinder or disc, plus `ShapeStyle`, `ShapeInOut` and `ShapePartial` (annulus or cone).
  - `Emit(n)` emits instantly (default 16) and `Clear()` removes live particles.
- **Limits and costs** **[official]** — [Particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters):
  - One emitter can emit up to 400 particles per second, or 100 per second on mobile.
  - Particle size affects performance through fill rate, and particle count through overdraw, especially when particles overlap.
  - Keep the rate as low as possible, and reuse textures.
  - Flipbook frames need spacing for mip filtering.
  - Splash particles usually need a custom texture and careful placement.
- Changing ParticleEmitter properties at runtime can hurt performance dramatically. **[official, via earlier notes]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)

**Skinned meshes and bones (waves)**
- No official bone-count cap or per-bone cost is documented. The prototype's importer accepted 82 joints per tile. **[prototype]** — [water.md](../../wiki/systems/water.md)
- Skinned meshes appear not to instance: in one test, draw calls rose from about 300 to over 1,000 after rigs were converted to skinned meshes. **[community, Dec 2025, via earlier notes]** — [Struggling to move 1000 assemblies](https://devforum.roblox.com/t/struggling-to-efficiently-move-1000-assemblies/4203225)
- A user in the release 741 thread (Oct 1, 2026) praised a roughly 30% bone optimisation. The release-note line itself couldn't be read, because the docs page fetched empty. **[community; unverified]** — [Release Notes for 741](https://devforum.roblox.com/t/release-notes-for-741/4906281)

**EditableImage and EditableMesh**
- Both fail by default in published games until **Enable Mesh / Image APIs** is turned on in the Creator Dashboard, or **Allow Mesh / Image APIs** in Studio. The current reference pages don't mention ID verification or age. Both are expensive in memory and have strict client budgets; the server, Studio and plugins are unlimited. **[official]** — [EditableImage](https://create.roblox.com/docs/reference/engine/classes/EditableImage); [EditableMesh](https://create.roblox.com/docs/reference/engine/classes/EditableMesh)
- EditableImage specifics **[official]** — [EditableImage](https://create.roblox.com/docs/reference/engine/classes/EditableImage):
  - Maximum 1024×1024.
  - Only one displayed EditableImage can be updated per frame.
  - Usable in any image Content property, such as `MeshPart.TextureContent`.
  - Multi-referencing one image saves memory.
- EditableMesh specifics **[official]** — [EditableMesh](https://create.roblox.com/docs/reference/engine/classes/EditableMesh):
  - Limits: 60,000 vertices and 20,000 triangles.
  - Skinning is supported, with up to 4 bones per vertex.
  - Visual edits show immediately.
  - Batching operations is faster, and fixed-size meshes use less memory.
- **ID-verification removal, announced but not confirmed live:**
  - The release 741 thread (Sept 30, 2026) quotes a release-note line that removes the ID-verification and age 13+ requirements for the Mesh and Texture APIs.
  - On Oct 6 a user said these were still pending notes and they were still asked for ID.
  - No staff confirmation.
  - **[community quoting release notes]** — [Release Notes for 741](https://devforum.roblox.com/t/release-notes-for-741/4906281)
- EditableImage is excluded from texture streaming, with no plans to add it. **[official, via earlier notes]** — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
- A LocalScript hit the client budget at about 8 EditableMeshes. **[community, 2026, via earlier notes]** — [EditableMesh restrictions](https://devforum.roblox.com/t/editablemesh-restrictions/4566101)

**MaterialVariant and Glass**
- MaterialVariant is a reusable, tileable material with Color, Normal, Roughness and Metalness maps, `StudsPerTile` and `Pattern`. By default it tiles across each face, unlike SurfaceAppearance's UV mapping. **[official]** — [Materials](https://create.roblox.com/docs/parts/materials)
- Glass refraction isn't supported on mobile. **[official]** — [Materials](https://create.roblox.com/docs/parts/materials)
- Built-in materials use far less memory than custom textures. **[official, via earlier notes]** — [Design for performance](https://create.roblox.com/docs/performance-optimization/design)

### Inferences
- **Terrain water's real cost on low-end phones is mostly memory and correctness, not GPU.** On those phones it is opaque, without reflections, and possibly without waves. It also blocks Beams and particles behind it, which would kill beam caustics and light shafts seen through it. Together with D8's reasons, this supports keeping the mesh surface.
- **SurfaceAppearance can't be the motion carrier.** Use it for the static look (colour, emissive, normal), and move the pattern by other means (see section 1).
- **Texture objects are acceptable for small scrolled overlays**, such as a few caustic patches on nearby seabed tiles. Each covers its whole face (overdraw) and needs script writes, so Beams are usually the better carrier for scrolling detail.
- **Particle flipbooks are attractive but fragile on exactly the phones that matter** (low memory). Design every flipbook sheet so that losing the animation still looks acceptable, or use plain textured particles there.
- **EditableImage as an animated water normal map is technically plausible but unproven:**
  - One update per frame suits a single shared 256² image, and multi-referencing saves memory.
  - It is gated by the API toggle and the budgets, and isn't streamed.
  - It's unclear whether a LocalScript can assign it to `NormalMapContent`.
  - QL1 drops normal maps anyway.
  - Only consider it for the mid and high tiers, after a test.
- **MaterialVariant isn't a good water carrier:** it can't scroll, and it is applied per part.

### Gaps
- Whether a MaterialVariant's tiling is in world space or part space (it decides whether moving a part also moves its texture) wasn't documented in the fetched pages.
- How Texture and Decal project onto MeshParts isn't documented in the fetched pages.
- Whether mesh vertex colours are available on Roblox MeshParts (useful for baked crest foam or depth tint) wasn't researched; the 2025 JONSWAP thread left the question unanswered (section 4).
- The release-note text for the "30% bones" optimisation and the ID-verification removal couldn't be read directly, and the live status is unconfirmed.
- No official limit on bones per skinned mesh.

## 3. Lighting, post-processing, and what each graphics quality level turns off

### Takeaway
Roblox publishes almost nothing about which features each quality level disables. The only hard official facts:
- Shadows are off below level 4.
- Low levels may disable some post effects entirely.
- Particles, beams and SurfaceAppearance may look different, but Roblox doesn't say how.
- Glass refraction is off on mobile.
- The low-end draw distance minimum rises from 200 to 500 studs in late 2026.

Community reports add:
- Terrain water goes opaque and loses reflections below level 8.
- Ambient occlusion appears only at level 10.
- Neon looks wrong around level 5.
- DepthOfField, SunRays and Bloom are off at level 1.

Phones on Automatic often sit at low levels, so water must look right at level 1.

### Cited Findings
**Official**
- Shadows are disabled entirely below quality level 4. **[official, via earlier notes]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- The QualityLevel enum runs from Level01 to Level21 plus Automatic, and some post effects may be completely disabled at low levels. The enum doesn't list which. **[official, via earlier notes]** — [QualityLevel enum](https://create.roblox.com/docs/reference/engine/enums/QualityLevel)
- The visual quality of particles and beams changes with graphics settings. **[official]** — [Particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters); [Beams guide](https://create.roblox.com/docs/effects/beams)
- SurfaceAppearance's look depends on device and quality level. **[official]** — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)
- Glass refraction isn't supported on mobile. **[official]** — [Materials](https://create.roblox.com/docs/parts/materials)
- Low-end draw distance minimum goes from 200 to 500 studs in late 2026, even at quality level 1. **[official]** — [RDC26: What We Announced](https://devforum.roblox.com/t/rdc26-what-we-announced/4865880)
- Unified Lighting **[official, via earlier notes]** — [Unified Lighting announcement](https://devforum.roblox.com/t/let-there-be-unified-light-unified-lighting-is-fully-live/3401512):
  - `LightingStyle` (Realistic or Soft) plus `PrioritizeLightingQuality` replaced `Technology`.
  - Old mappings: Future = Realistic + on; ShadowMap = Soft + on; Voxel = Soft + off.
  - With PrioritizeLightingQuality on, lighting quality is protected at the expense of draw distance on weak devices.
  - No mobile cost numbers are published.
- Atmosphere doesn't fog the skybox, and when an Atmosphere exists the Lighting fog properties are hidden. **[official, via earlier notes]** — [Atmosphere reference](https://create.roblox.com/docs/reference/engine/classes/Atmosphere)
- Atmosphere's Color and Decay only show when Haze and Glare are above 0. **[snippet]** — [robloxapi Atmosphere reference](https://robloxapi.github.io/ref-temp/class/Atmosphere.html)
- The post-processing docs give no performance cost for any effect. **[official, via earlier notes]** — [Post-processing effects](https://create.roblox.com/docs/environment/post-processing-effects)
- Roblox's 2026 rendering roadmap items are not water-related:
  - Material layering of PBR textures with custom masks, and finer specular control (mid 2027).
  - Terrain scattering, splines and projected decals (mid 2027).
  - UGC emissives (late 2026).
  - None mention shaders or water.
  - **[official]** — [RDC26: What We Announced](https://devforum.roblox.com/t/rdc26-what-we-announced/4865880)

**Community and secondary (per-level behaviour)**
- A June 23, 2026 post summarising a 2023 thread **[community]** — [More Advanced Graphics options](https://devforum.roblox.com/t/more-advanced-graphics-options/4670101):
  - Real-time shadow render distance shrinks below level 9.
  - Ambient occlusion only appears at level 10.
  - The whole world is drawn only at level 10.
  - Neon becomes glitchy at level 5.
  - Draw distance is cut very aggressively on low settings.
  - Proposals in the same thread (a water quality option, particle caps, bloom quality) describe what players want, not current behaviour.
- Terrain water is opaque below level 8. **[community, older: 2022]** — [Terrain Water Transparency](https://devforum.roblox.com/t/terrain-water-transparency/1688952)
- Water reflections vanish below level 8. **[snippet; source thread not confirmed]** — possibly [How to get a reflective surface (p.2)](https://devforum.roblox.com/t/how-to-get-a-reflective-surface/491868?page=2)
- Terrain water waves vanish at level 2 and below. **[snippet]** — [Roblox Wiki: Water](https://roblox.fandom.com/wiki/Water)
- A community wiki says the player slider has levels 1–10, and that level 1 turns off sun rays, depth of field and neon/bloom. **[secondary, via earlier notes]** — [Roblox Wiki: Graphics settings](https://roblox.fandom.com/wiki/Graphics_settings)
- DepthOfField needs a higher graphics level to show. **[community, older]** — [Why isn't DepthOfField working](https://devforum.roblox.com/t/why-isnt-depthoffield-working/981862)
- Roblox has no built-in crepuscular (light-shaft) rays other than SunRays. **[community, older: 2020]** — [Creating volumetric lighting](https://devforum.roblox.com/t/creating-volumetric-lighting/871150)
- **[prototype]** — [water.md](../../wiki/systems/water.md):
  - At in-game quality 1: SurfaceAppearance loses its normal map and specular; colour and emissive survive; Terrain water keeps its rippled sparkle.
  - In Studio, playtests render at the in-game Graphics Quality setting, and scripts can't change it.

**Summary table**

| Feature | What is known | Level | Evidence |
|---|---|---|---|
| Shadows | Off | Below 4 | [official] |
| Shadow distance | Reduced | Below 9 | [community] |
| Ambient occlusion | Only at 10 | 10 | [community] |
| Post effects | Some may be fully disabled | Low levels (unspecified) | [official] |
| DoF, SunRays, Bloom | Off | 1 | [secondary] |
| Neon | Looks glitchy | Around 5 | [community] |
| Terrain water transparency | Ignored (opaque) | Below 8 | [community, 2022] |
| Terrain water reflections | Gone | Below 8 | [snippet] |
| Terrain water waves | Gone | 2 and below | [snippet] |
| Terrain water ripples and sparkle | Kept | 1 | [prototype] |
| SurfaceAppearance normal map and specular | Gone | 1 | [prototype] |
| SurfaceAppearance colour and emissive mask | Kept | 1 | [prototype] |
| Particles and Beams | Visual quality may change | Unspecified | [official] |
| Particle flipbooks | Switched off when the client is low on memory | Memory-driven, not level-driven | [official] |
| Glass refraction | Off on mobile | Any | [official] |
| Draw distance | Can drop to 200 studs (500 from late 2026) | Low-end devices | [official] |

### Inferences
- **Build and judge the water at three in-game levels:** 1, about 5, and 10. Level 1 is the real low-end target. Level 8 is the threshold where Terrain water's look changes, which matters for the bake-off comparison.
- **Don't rely on post effects for the underwater mood.** Atmosphere and ColorCorrection are the only tools not reported as disabled at level 1. That is unverified for ColorCorrection, so check it in the bake-off.
- **Light shafts must come from geometry (Beams or cards), not SunRays.** SunRays is off at level 1 and needs a visible sun, which an opaque surface hides.

### Gaps
- No official per-level list exists. Whether Atmosphere, ColorCorrection and the emissive mask are fully kept at level 1 on a phone (not a PC) is unverified.
- Which level Automatic picks on 2–3 GB Android phones and older iPhones is undocumented.
- Whether level-1 phones also drop Beam texture filtering or particle counts is undocumented.

## 4. Roblox showcases, DevForum resources, and what developers report about phone performance

### Takeaway
None of the big ocean games (Fisch, SharkBite 2, Abyss, Pressure) has published how it makes its water; I found no technical write-ups. The public state of the art is a set of open-source DevForum ocean modules:
- **Infinite Ocean v1.4.0** (Oct 2026): skinned EditableMesh, bones, six Gerstner waves, crest foam, underwater tint, Actors.
- **JONSWAP Ocean | Liquid** (2025): skinned meshes, EditableMesh and EditableImage, with caustics.
- **Realistic FFT Ocean**: EditableImage caustics.
- **Performant skinned mesh ocean** (2022): about 0.05 ms for nine planes.

Phone reports are anecdotal and negative at high bone counts, and for EditableMesh oceans. Developers consistently cut bones, cull, update in chunks, and update only near the player.

### Cited Findings
**Games**
- **Fisch, SharkBite 2, Abyss:** searches found no developer write-up of their water. Results were game listings, fan wikis and SEO pages. Abyss (an open-world underwater diving and fishing game) has only marketing descriptions. **[searches, Oct 30 2026]** — [SharkBite 2 listing](https://www.roblox.com/games/8908228901/sharkbite-2); [Fisch wiki](https://roblox.fandom.com/wiki/Fisching/Fisch); [Abyss on RoTrends](https://www.rotrends.com/game/8144728961/Abyss)
- **Pressure:** not found in the searches run (see Gaps).

**Ocean modules and their techniques**
- **Infinite Ocean v1.4.0** (Oct 1, 2026) **[community]** — [Infinite Ocean v1.4.0](https://devforum.roblox.com/t/infinite-ocean-v140-an-open-source-endless-scriptable-ocean-module-plus-a-studio-plugin-to-set-it-up/4906646):
  - Open source and MIT-licensed.
  - Draws an endless sea on a skinned EditableMesh that follows the camera, moving bones instead of rewriting the mesh.
  - Six Gerstner waves, crest foam, a translucent surface film and an underwater tint.
  - The server samples the same deterministic wave function, so floating objects agree with what players see.
  - v1.4.0 draws the waves in parallel on Actors.
  - The only performance claim is that streaming a new area costs tens of milliseconds. Replies report no performance numbers.
- **JONSWAP Ocean | Liquid** (May 23, 2025, MIT) **[community]** — [JONSWAP Ocean | Liquid](https://devforum.roblox.com/t/jonswap-ocean-liquid/3661760):
  - Uses a JONSWAP wave spectrum, with modes built on SkinnedMeshParts, EditableMesh and EditableImage. Each Actor runs off RenderStepped.
  - Seams can tear when tiles update independently.
  - Caustics come from a transparency-based texture.
  - The author suggests foam would need EditableImages, and spray a particle system that fires where waves overlap.
  - A user reported bad client lag with StreamingEnabled and many water planes. The fix was putting each skinned MeshPart in its own Model.
  - No performance numbers.
- **Realistic FFT Ocean** **[community]** — [Realistic FFT Ocean (#23)](https://devforum.roblox.com/t/realistic-fft-ocean/2950964/23):
  - Caustics are blended into the seabed texture by writing an EditableImage from a cached buffer, using the dot product of the surface normal and the sun direction.
  - The image was limited to 96×96 because EditableImage had no resize function at the time.
- **Performant skinned mesh ocean:** about 0.05 ms per frame with nine planes. **[community, older: 2022, via earlier notes]** — [Performant skinned mesh ocean](https://devforum.roblox.com/t/performant-skinned-mesh-ocean-with-built-in-support-for-floatable-objects-boats-ships-and-more/1820025)
- **EditableMesh oceans:**
  - An EditableMesh Gerstner ocean had significant performance problems on mobile. **[community, 2025, via earlier notes]** — [Simulated Ocean with EditableMesh](https://devforum.roblox.com/t/simulated-ocean-with-editablemesh/3562339?page=2)
  - Depth colouring added about 1–2 ms to an EditableMesh ocean. **[community, 2024, via earlier notes]** — [Optimized EditableMesh Ocean](https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817)
- **Skinned-mesh ocean polish thread** (Nov 2025 – Mar 2026) **[community]** — [How can I improve and polish my skinned mesh ocean](https://devforum.roblox.com/t/how-can-i-improve-and-polish-my-skinned-mesh-ocean/4100179):
  - Depth colouring on a skinned-mesh ocean is called very tricky.
  - Another developer's showcase ocean appears to have animated normal maps. Users guessed at EditableImage, but the method is unknown.
  - Buoyancy, chunk LOD and foam questions went unanswered.
- **Lighting a Gerstner bone ocean** (2021) **[community, older: 2021]** — [Ocean wave lighting](https://devforum.roblox.com/t/ocean-wave-lighting/1338759):
  - The developer, moving bones with a Gerstner formula, struggled to get the lighting right.
  - Suggestions: flat shading in Blender, Glass material for extra shine, and lights placed inside the mesh.
- **Ripples:** use more bones for better-looking waves at a performance cost, and make ripples by sinking the bones nearest the impact. **[community]** — [Dynamic Wave Simulation](https://devforum.roblox.com/t/dynamic-wave-simulation/2690582)
- **Infinite skinned ocean:** move the skinned mesh with the camera and recompute bone heights each frame. **[community, older: 2021]** — [Infinite ocean help](https://devforum.roblox.com/t/infinite-ocean-help/1197863)
- **Phone and performance anecdotes** **[snippet]**. The search summary didn't tie each claim to one thread, so treat these as unverified:
  - About 4,000 bones in a sea plane caused a big lag spike.
  - Bulk-setting bone positions is expensive, so one developer added frustum culling.
  - One developer said about 8k triangles was at the edge of what performs well.
  - Cutting bones gives ugly low-resolution waves.
  - A showcase game warns it may lag low-end devices.
  - Fixes developers report: spreading updates over frames, updating chunks near the player only, and fewer bones in distant chunks.
  - Threads named in the summary: [Infinite ocean help](https://devforum.roblox.com/t/infinite-ocean-help/1197863), [Skinned MeshParts are live (p.30)](https://devforum.roblox.com/t/skinned-meshparts-are-live/831011?page=30), [Making a skinned mesh ocean](https://devforum.roblox.com/t/making-a-skinned-mesh-ocean/1122587), [Realistic Water help](https://devforum.roblox.com/t/realistic-water-help/3924248).

**Caustics, underwater and VFX resources**
- Caustics with a tweened `Texture.OffsetStudsU/V` (2024 thread; no staff reply). **[community]** — [Beams invisible under water](https://devforum.roblox.com/t/beams-invisible-under-water/3028094)
- Underwater camera effect: a common pattern binds to the render step and toggles a ColorCorrectionEffect plus BlurEffect, with an ambience sound, when the camera is in water. **[community, older]** — [Help on a water blur script](https://devforum.roblox.com/t/help-on-a-water-blur-script/888120)
- Making mesh water visible from below with a double-sided plane mesh. **[community, late 2025]** — [How do I make good water tiles?](https://devforum.roblox.com/t/how-do-i-make-good-water-tiles/4103409)
- **Splash and foam VFX:**
  - Roblox's official waterfall tutorial (see section 2) is the best first-party reference for water VFX with Beams and particles. **[official]** — [Create waterfalls](https://create.roblox.com/docs/tutorials/use-case-tutorials/vfx/create-waterfalls)
  - A paid Roblox "Stylized Water VFX Pack" exists on Gumroad (about $20). It was not inspected. **[secondary]** — [Stylized Water VFX Pack](https://sevarcas.gumroad.com/l/qwano)
  - An older thread predates flipbooks. It noted Roblox then lacked sprite sheets for particles, and suggested the new upward-facing particle orientation for cartoon foam. **[community, older]** — [Water foam question](https://devforum.roblox.com/t/water-foam-question/1138309)

### Inferences
- **Infinite Ocean is the closest public analogue to this project's design:** a camera-following skinned surface, a deterministic wave function shared with the server, and Actors for the bone maths. Read its source before building the tile manager. It isn't phone-proven, and it uses EditableMesh, which brings the API toggle and memory budgets that a plain skinned asset avoids.
- **The repeated DevForum fixes match the wiki's design:**
  - Few bones, updated only near the camera, spread over frames.
  - A client-only, deterministic wave function.
  - Each skinned part in its own Model (worth copying, given the StreamingEnabled lag report).
- **Avoid EditableMesh vertex rewrites and EditableImage foam on phones** unless a phone test proves them.

### Gaps
- No technical source for how Fisch, SharkBite 2, Pressure or Abyss build their water or underwater look, and no Roblox staff showcase of mobile water. Pressure was not specifically searched.
- No DevForum post gives phone frame times or memory for any ocean module.
- No free, inspected Roblox-specific splash or foam flipbook pack was found.

## 5. How successful mobile games do water cheaply

### Takeaway
The big studios (Ubisoft for Hungry Shark, thatgamecompany for Sky, miHoYo for Genshin, Supercell, Niantic, ustwo, Snowman) haven't published how they draw water. Public sources only confirm the general mobile toolkit:
- A few cheap waves.
- Two blended or scrolled normal maps, or none on weak devices.
- Cubemap "fake" reflections instead of real ones.
- Flowmaps and alpha masks instead of depth reads.
- Foam via masks.
- Vertex-painted colour.
- Unlit or simple lighting.
- Separate pipelines or quality tiers for high-end devices.

Roblox can do the colour, emissive, mask and geometry parts of this, but not shader-based blending.

### Cited Findings
- **Azur Games, a mobile midcore publisher** (Jul 12, 2024) **[secondary]** — [Realistic water in midcore games](https://azurgames.com/blog/realistic-water-in-midcore-games-balancing-fps-and-visual-appeal/):
  - Mobile water is usually limited to a few Gerstner cycles, 30–40 triangles per water chunk, and 3–4 textures.
  - Some developers skip normal maps altogether, saving another 4–6 FPS.
  - Typical tricks: mixing two normal maps, a cubemap for fake reflections, a flowmap for direction, an alpha-channel transparency mask instead of depth calculations, and lagoon foam through masking.
  - Overly complex water can overload CPU and GPU and crash most devices.
- **Genshin Impact** (Unite Seoul 2020, technical director Zhenzhong Yi) **[official studio talk]** — [Unite slides (Docswell)](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi):
  - Mobile is the primary development platform, with console development close behind.
  - The game runs two customised pipelines (mobile, and console/PC) on a deeply customised Unity.
  - Its screen-space reflection uses a different technique from its water-surface reflections.
  - The fetched slides have no water slides.
- **Alba: A Wildlife Adventure (ustwo games, 2020)** used a simple Unity ocean shader with lapping waves, shared later as a short breakdown by Max van der Merwe. The details were in embedded tweets that didn't load. **[secondary, 2022]** — [80.lv: A low-cost solution for stylized oceans](https://80.lv/articles/a-low-cost-solution-for-stylized-oceans-in-games/)
- **Cheap UE4 water** (an artist's blog) **[snippet, older: 2016]** — [Water for games: cheap, simple, effective](https://michaelfahelartprocessblog.blogspot.com/2016/08/water-for-games-ue4-approach-cheap.html):
  - Objects under the water are vertex-painted blue for colour.
  - The translucent, depth-faded water material costs about 46 pixel-shader instructions.
- **Unity's Boat Attack** (a URP demo described as mobile-optimised) **[secondary, older: ~2019–2020]** — [Boat Attack repo](https://github.com/unity-technologies/boatattack):
  - A Gerstner-based water package.
  - Planar reflections through custom render-pipeline code.
  - Caustics moved to a separate full-screen render pass.
- **Supercell Helsinki** (Clash games) describes a balance in which the shader makes some things more realistic while colours and roughness stay stylized. Nothing about water. **[snippet]** — [Adobe Substance magazine: Supercell Helsinki](https://www.adobe.com/products/substance3d/magazine/supercell-helsinki-creating-stylized-content-for-clash-of-clans-and-clash-royale.html)
- **Sky: Children of the Light** runs on thatgamecompany's proprietary engine. GDC talks exist on its art (2020) and on dynamic environment lighting (GDC 2026); the fetched pages say nothing about water. **[official studio talks; abstracts only]** — [GDC Vault: Art of Sky](https://gdcvault.com/play/1026903/Art-of-Sky-Children-of); [GDC Rewind 2026: Dynamic Environment Lighting in Sky](https://gamedev.net/news/994-dynamic-environment-lighting-in-sky-children-of-the-light-gdcrewind-gdc2026/)
- **Hungry Shark World** **[secondary]** — [Wikipedia: Hungry Shark](https://en.wikipedia.org/wiki/Hungry_Shark); [Gamereactor review](https://ipv6.gamereactor.eu/hungry-shark-world-review/):
  - Built in Unity by Ubisoft London (formerly Future Games of London).
  - The console version is almost an exact port of the mobile one.
  - No technical source on its water was found. Per the brief, describe only and don't copy.
- **Monument Valley:** only third-party recreations were found. They imitate the look with unlit shaders that colour faces by normal or by height gradient, sometimes with vertex colours. No primary ustwo source. **[secondary, unverified]** — [Monument Valley shader for Unity (ArtStation blog)](https://visionvortex.artstation.com/blog/zDar/monument-valley-shader-for-unity-3d)

### Inferences
**Mapping the mobile toolkit to Roblox:**

| Mobile technique | Roblox equivalent |
|---|---|
| Two scrolled normal maps | Not possible. Use one normal map plus a drifted mesh, or an engine-animated Beam overlay. |
| Skip normal maps on weak devices | Happens automatically at QL1 ([prototype]); design the colour map to stand alone. |
| Cubemap fake reflections | Roblox's environment specular on a low-roughness SurfaceAppearance (lost at QL1), or glint baked into colour and emissive. |
| Flowmaps, depth fade | Not possible. Use baked colour gradients on the meshes and fog. |
| Foam by masks | A foam pattern in the colour map, foam Beams, and flat particles. |
| Vertex-painted colour and baked lighting | Bake into ColorMap and emissive. Mesh vertex colour support is unverified. |
| Unlit stylisation | `LightInfluence = 0` on Beams, particles and Trails; emissive on SurfaceAppearance; Neon sparingly (it looks glitchy around QL5 per [community]). |
| Quality tiers and a separate high-end pipeline | The wiki's water tiers, keyed to frame-time p95 and, where readable, to the quality level. |

**Fit with the genre:** an arcade shark game played mostly underwater can lean on stylisation (strong colour by depth, glowing light webs, a few bold shafts) rather than realism, which is what survives QL1. This is a judgement, consistent with the Azur Games advice to drop detail on mid-range devices.

### Gaps
- No primary technical source was found for water in Hungry Shark Evolution/World, Sky, Alto's Odyssey, Monument Valley, Supercell titles, Pokémon GO or any major fishing game (Fishing Clash and similar). Statements about their methods would be speculation, so none are made here.
- The Genshin Unite talk's water content (if any) wasn't in the fetched slide text. The original Unite Seoul video was not reviewed.

## 6. Mobile GPU constraints: overdraw, fill rate, bandwidth, texture memory, thermal throttling

### Takeaway
On phones, the cost of water is mostly in pixels, not triangles:
- Every transparent layer that covers the screen is shaded again (overdraw).
- Tile-based GPUs lose their hidden-surface-removal benefit on blended, alpha-tested or discarding pixels.
- Every texture sample costs bandwidth and power.

Phones also slow down as they heat. Google's case study shows a Pixel 6 falling from 60 to 32 FPS within minutes. So:
- Keep the sea surface opaque.
- Keep particles, beams and shafts few and small on screen.
- Use few, small textures.
- Test for at least 10–15 minutes.

### Cited Findings
- Android's games guidance **[official, Google]** — [Android: Materials and shaders](https://developer.android.com/games/optimize/materials):
  - Use opaque materials wherever possible. Transparency always costs more than opaque, and mobile hardware makes it comparatively more expensive than on PC or console.
  - Avoid multiple layers of transparency overdraw, and use overdraw visualisers.
  - Benchmark alpha blending against alpha testing, because their costs differ by mesh.
  - Use as few textures as possible, because each sample costs bandwidth and power. UE4's guideline is at most five, and even five may be too many.
  - Pack single-channel maps, replace roughness and metallic maps with constants, and prefer unlit or simple lighting.
- Apple GPUs **[snippet]** — [WWDC 2020 session 10602](https://developer.apple.com/videos/play/wwdc2020/10602/); [Retired OpenGL ES hardware guide](https://developer.apple.com/library/archive/documentation/OpenGLES/Conceptual/OpenGLESHardwarePlatformGuide_iOS/OpenGLESPlatforms/OpenGLESPlatforms.html):
  - They tile, then resolve visibility per tile before shading (hidden surface removal).
  - Apple recommends drawing opaque first, then alpha-tested or discarding geometry, then translucent.
  - Overdraw with translucent geometry depends on how well hidden surface removal still works.
  - The older guide advises drawing as much opaque content as possible and minimising blending, alpha testing and discard.
- Arm (Unite Seoul 2020) **[snippet]** — [Arm mobile graphics best practices for artists](https://www.slideshare.net/slideshow/unite-seoul-2020-mobile-graphics-best-parctices-for-artists/248482893):
  - Alpha-blending overdraw is costly.
  - Separate transparent meshes from opaque ones.
  - Discard or alpha-to-coverage forces a late depth test.
  - Arm's full guide is the [Arm GPU Best Practices Developer Guide](https://developer.arm.com/documentation/101897), which was not opened.
- Roblox's own particle guidance says particle size costs fill rate, and particle count costs overdraw when particles overlap. **[official]** — [Particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)
- Overlapping partially transparent objects force multiple shading passes, so avoid transparency values other than 0 and 1. **[official, via earlier notes]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Texture memory scales with pixel count: 1024² costs four times as much as 512². **[official, via earlier notes]** — [Memory docs](https://create.roblox.com/docs/projects/performance-optimization/memory)
- Low-end Android has 4K textures disabled under texture streaming. **[official, via earlier notes]** — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
- **Thermal throttling, Lineage W on a Pixel 6 (Android 13)** **[official, Google case study]** — [Lineage W and ADPF](https://developer.android.com/stories/games/lineagew-adpf):
  - In a 30-minute test, FPS fell from 60 to 32, and thermal headroom reached 1.0 (severe throttling) at about 4 minutes.
  - With Unreal's default scalability, the ADPF plugin held 60 FPS for 15 minutes, averaging 57.5 over 30, but the device still heated similarly.
  - Driving the game's own quality settings from ADPF held a stable 60 FPS with headroom below 1.0.
- Google advises testing for 15 minutes or more to see sustained, thermally stabilised performance. **[snippet]** — [ADPF best practices](https://developer.android.com/games/optimize/adpf/best-practices-adpf)
- In Netmarble's case study, resolution scaling had the largest effect on GPU load and heat. **[snippet]** — [Netmarble and ADPF](https://developer.android.com/stories/games/netmarble-got-adpf)

### Inferences
- **The sea surface is the biggest fill-rate item in this game.** Looking up from below or across from above, it can cover half the screen. Opaque costs one shaded layer, while `Transparency` 0.2 adds a blended layer on top of everything behind it. Splashes, foam, caustic beams and shafts should each cover a small share of the screen.
- **Thermals:**
  - Roblox exposes no ADPF thermal API (none was found).
  - The wiki's frame-time-driven tier controller (two bad windows drop a tier; it never rises after two drops) is the right shape for thermal decline.
  - Its 300-frame windows (about 5–10 s) react on the scale Google's case study shows (throttling within about 4 minutes).
  - The bake-off's 10-minute runs are close to Google's 15-minute advice. Consider 15.
- **Textures:** budget 256² for foam, caustic, splash and shaft textures and at most 512² for the surface maps. Roblox doesn't stream EditableImage, Sky, or the Terrain Water material.

### Gaps
- No vendor numbers on the relative cost of a full-screen blended layer on the baseline phones (the Mali and Adreno 2–3 GB class, or older iPhones). This needs measuring in the bake-off, for example the M1 surface at `Transparency` 0 against 0.2.
- Whether Roblox's mobile renderer applies its own resolution scaling under thermal load wasn't found.
