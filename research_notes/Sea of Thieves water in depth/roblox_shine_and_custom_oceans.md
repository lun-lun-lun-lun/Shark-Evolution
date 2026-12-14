# Roblox: making water shine, sparkle and look wet without custom shaders, and notable custom oceans (engine as of 2026-11-11)

How to read these notes:

- **[DOC]** = Roblox's official documentation on create.roblox.com/docs, fetched 2026-11-11 (the `.md` versions of the reference pages carry the descriptions; the HTML pages returned only names and types).
- **[STAFF]** = a post in the DevForum Announcements or bug categories by an account that writes for Roblox's engine team (Homeomorph, ConvexRumbler, vrtblox, ItsRainingPixels, m0bsterlobster, NeoBuilder101). The fetch tool couldn't see staff badges, so the label rests on the post being an official announcement or speaking for "the team".
- **[DEV]** = a developer's report on the DevForum or elsewhere. Not confirmed by Roblox.
- **[INF]** = my inference. Not stated by any source.
- Quoted text is verbatim but short: the fetch tool returns fragments, so longer passages are paraphrased and marked "(paraphrase)".
- Nothing here was tested in Studio. Every "should" needs a test on the reader's own sea.

## 1. Roblox PBR on MeshParts: how the maps feed lighting, roughness 0 versus 1, metalness, base Material, part Color and vertex colours

### Takeaway
Roblox documents a standard metalness workflow: the roughness map sets how sharp and concentrated reflections are, the metalness map sets whether a pixel reflects a lot of light tinted by its own colour (metal) or far less (non-metal), and metalness does nothing at all when `Lighting.EnvironmentSpecularScale` is 0. Roblox does not publish its lighting formula, the strength of a non-metal's sun highlight, or whether part Color and vertex colours tint specular, so those remain untested.

### Cited Findings
**SurfaceAppearance (class)**
- [DOC] SurfaceAppearance overrides a MeshPart's look with a set of PBR maps, and "Appearance of this object on a MeshPart depends on the user's device and graphics quality level." Most of its properties can't be changed by scripts at run time. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] Current property list (2026-11-11): `AlphaMode`, `Color`, `ColorMap`/`ColorMapContent`, `EmissiveMaskContent`, `EmissiveStrength`, `EmissiveTint`, `MetalnessMap`/`MetalnessMapContent`, `NormalMap`/`NormalMapContent`, `ResampleMode`, `RoughnessMap`/`RoughnessMapContent`, `TexturePackContent` (Roblox-only). — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)
- [STAFF] "SurfaceAppearance does not currently work on regular Parts." (Homeomorph, 2020-07-09; may be out of date). — [SurfaceAppearance Studio Beta](https://devforum.roblox.com/t/surfaceappearance-studio-beta-released/663449)

**ColorMap**
- [DOC] `ColorMap` "determines the color and opacity of the surface"; it is also called the albedo texture. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)

**NormalMap**
- [DOC] The normal map "modifies the surface's normal vector used for lighting calculations". Only tangent-space maps in the OpenGL format are supported; world-space and object-space maps are not. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] "Roblox also expects imported meshes to include tangents." If a normal map makes no visible difference, the page says to re-export the mesh with its tangent information. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)

**RoughnessMap: 0 versus 1**
- [DOC] Black pixels are "a maximally smooth surface" and white pixels "a maximally rough surface". "Reflections on smooth surfaces are sharp and concentrated, while reflections on rough surfaces are more blurry and dispersed." — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] At 0% roughness "the surface doesn't scatter light at all, resulting in a much sharper and brighter reflection"; at 100% the result is "a less reflective matte-like surface". — [PBR textures guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- [DOC] (paraphrase) Roughness also changes Fresnel reflectivity at different viewing angles; Studio aims for physical accuracy, but rough surfaces can show unexpected specular at some angles, and raising roughness by about 0.1 can keep lighting consistent. — [PBR textures guide](https://create.roblox.com/docs/art/modeling/surface-appearance.md)

**MetalnessMap**
- [DOC] "Metals only reflect light the same color as the metal, and they reflect much more light than non-metals." Black is non-metal, white is metal. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] "When Lighting.EnvironmentSpecularScale is 0, metalness has no effect." For the most realistic reflections the page recommends `EnvironmentSpecularScale` and `EnvironmentDiffuseScale` at 1 and `Ambient` and `OutdoorAmbient` at (0, 0, 0). — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] "Metalness determines the reflectivity of a surface." Most materials should be 0% or 100%; Studio uses only the metalness workflow. — [PBR textures guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- [STAFF] "In the PBR lighting model metallic objects **needs** reflections." (ConvexRumbler, 2021-03-17). — [Indoor Dynamic Environment Maps Beta](https://devforum.roblox.com/t/indoor-dynamic-environment-maps-beta/1115802)

**MaterialVariant**
- [DOC] "MaterialVariant objects only work as descendants of MaterialService." Its `ColorMap`, `NormalMap`, `RoughnessMap` and `MetalnessMap` are described as on SurfaceAppearance, with the same note that metalness has no effect at `EnvironmentSpecularScale` 0. `StudsPerTile` sets the texture scale and `MaterialPattern` "Determines texture tiling method." — [MaterialVariant reference](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant.md)
- [DOC] MaterialVariant's `ColorMap`: "The alpha channel is not used." — [MaterialVariant reference](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant.md)
- [DOC] MaterialVariant now also lists `EmissiveMaskContent`, `EmissiveStrength`, `EmissiveTint` and (as the fetch returned it) `AlphaMode`. The `AlphaMode` entry sits oddly beside "The alpha channel is not used", so check the page before relying on it. — [MaterialVariant reference](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant.md)
- [DOC] MaterialVariant "is for customizing the appearance of reusable tileable material"; SurfaceAppearance "is for customizing the visual appearance of a specific mesh with UV mapping." — [Materials guide](https://create.roblox.com/docs/parts/materials.md)

**What the base Material does when maps are present**
- [DOC] `BaseMaterial` is the "Category Material this variant belongs to." In the Material Manager you pick the base material "from which your custom material will inherit physical properties." — [MaterialVariant reference](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant.md); [Materials guide](https://create.roblox.com/docs/parts/materials.md)
- [DOC] "The base material shaders work differently than the shader which MaterialVariant instances use". — [Materials guide](https://create.roblox.com/docs/parts/materials.md)
- [DOC] "If you don't specify an asset for a texture map, that texture remains blank." The page doesn't say what value a blank roughness or metalness map takes. — [Materials guide](https://create.roblox.com/docs/parts/materials.md)

**Part Color and vertex colours**
- [DOC] (paraphrase) `BasePart.Color`: if the part has a material, the colour also affects the colour used for the material texture. — [BasePart reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml)
- [DOC] SurfaceAppearance `AlphaMode` Overlay (the default) "Overlays the ColorMap over the underlying mesh's MeshPart.Color." `SurfaceAppearance.Color` "Applies a tint to your existing colormap", and "Tinting only applies to the SurfaceAppearance.ColorMap and not the MeshPart.Color." — [PBR textures guide](https://create.roblox.com/docs/art/modeling/surface-appearance); [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] EditableMesh has per-corner colours (`AddColor`, `SetColor`, `SetColorAlpha`, `SetFaceColors`) and normals (`AddNormal`, `SetNormal`, `ResetNormal`). New attributes default to an "auto-computed normal, UV of `(0, 0)`, white color". The page says nothing about tangents, normal maps, or how vertex colours combine with `MeshPart.Color`, SurfaceAppearance or materials. — [EditableMesh reference](https://create.roblox.com/docs/reference/engine/classes/EditableMesh.md)

**Sun specular highlights**
- [STAFF] Future Is Bright Phase 2 (2019-05-11) said Phase 2.5 "will introduce more realistic physically based specular highlights from the materials and image-based lighting." — [Future Is Bright: Phase 2 Released](https://devforum.roblox.com/t/future-is-bright-phase-2-released/278531)
- [STAFF] Phase 3 (vrtblox, 2020-11-19): "Unlike other lighting modes, Future does proper specular highlights for local lights". The post doesn't mention the sun. — [Future is Bright Phase 3 Released](https://devforum.roblox.com/t/future-is-bright-phase-3-released/878634)
- [DEV] A 2021 bug report expected `Reflectance` to reduce "sun glare and specular brightness" on a MeshPart, which shows MeshParts do get a sun highlight in practice. — [Reflectance not working for MeshParts](https://devforum.roblox.com/t/reflectance-property-not-working-for-meshparts/1305907)

**What ocean builders report about these maps**
- [DEV] Tekleed (FFT ocean, 2026): a roughness map is what makes water highlights "super bright vs kind of grey and flat looking", and "Metalness you can leave untouched." — [Ocean Rendering](https://devforum.roblox.com/t/ocean-rendering/4385223)
- [DEV] althruist (2025) built an ocean mesh with roughness 0 and metalness 1, using "metallic to make the water shiny", and found it looked like a pool toy: the light didn't reflect the way water does. ZacAttackk's advice: roughness as "a solid colour (close to black) for water", with ripples in the normal map. — [Material looks like Plastic](https://devforum.roblox.com/t/material-looks-like-plastic/3914293)
- [DEV] leoburk's wet-surface tutorial (2023): "Generally, less roughness works best", a 1-pixel black image works as a fully smooth roughness map, and an overly detailed normal map looks less wet because it scatters the light. — [How to make surfaces appear wet](https://devforum.roblox.com/t/how-to-make-surfaces-appear-wet-material-pack-incl/2476461)

### Inferences
- [INF] At metalness 0 the sea is a dielectric. In the usual metalness workflow a dielectric mirrors only about 4% of what it faces when seen straight on and nearly everything at grazing angles. Roblox documents only that non-metals reflect far less than metals, so the figure is the industry convention, not Roblox's. If it holds, a camera looking down at the water sees almost no sky reflection, and the reflection appears only towards the horizon.
- [INF] At roughness 0.02 the sun's highlight is a very small, very bright spot. It is only on screen where the surface normal mirrors the sun into the camera, and it only becomes a glitter path if fine normal detail breaks it into many small facets across a long stretch of water. Smooth mesh normals plus a weak normal map would give one tiny dot or nothing.
- [INF] A MaterialVariant tiles by `StudsPerTile` and is described as a reusable tileable material, while SurfaceAppearance uses the mesh's UVs. That suggests the reader's MaterialVariant normal map can't be scrolled or animated, so any glints it makes stay fixed on the water. Developers who animate ripples all use SurfaceAppearance with scrolled UVs or an EditableImage (section 6).
- [INF] If vertex colours and part Color multiply the albedo (the documented behaviour for the material texture), then for a metal they would also tint and darken reflections, since metals reflect "the same color as the metal". For a non-metal the convention is an untinted highlight. Untested in Roblox.

### Gaps
- Roblox publishes no description of its shading model (which specular term, what base reflectivity for non-metals, how the sun's highlight is scaled). How strong a non-metal's sun highlight is can only be measured.
- Whether EditableMesh vertex colours or `MeshPart.Color` affect specular is undocumented. The EditableMesh page doesn't mention materials at all.
- Whether an EditableMesh built from scratch has the tangents a normal map needs is undocumented. Tekleed reports SurfaceAppearance normal maps working on an EditableMesh once UVs are set (section 6), which is a developer report about SurfaceAppearance, not MaterialVariant.
- Whether MaterialVariant maps on a MeshPart follow the mesh's UVs or a projected tiling isn't stated in the pages fetched.
- What a blank roughness or metalness slot defaults to is undocumented.

## 2. What controls how strongly a surface mirrors the sky and sun, and which settings make a sun glitter path visible

### Takeaway
The one documented switch for sky reflection is `Lighting.EnvironmentSpecularScale`, whose documented default is 0; outdoors the reflection source is the skybox. Everything else (Brightness, exposure, sun position, Atmosphere, Bloom) is documented only as a general lighting control, and no Roblox page says what makes a sun glitter path visible.

### Cited Findings
**Environment reflection**
- [DOC] `EnvironmentSpecularScale`: "Specular light derived from environment with a default of `0`." It makes smooth objects reflect the environment. — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md)
- [DOC] Near 1, "smooth objects better reflect the environment and metal appears more realistic." — [Lighting guide](https://create.roblox.com/docs/environment/lighting.md)
- [DOC] `EnvironmentDiffuseScale`: "Ambient light that is derived from the environment with a default of `0`." When it is raised, `Ambient` and `OutdoorAmbient` should come down (paraphrase). — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md)
- [STAFF] Outdoors, "we have been using the skybox for information on how reflections should look"; the two Lighting sliders "control the amount of indirect lighting". Indoors a single probe is placed at the assumed centre of the room. (ConvexRumbler, 2021-03-17). — [Indoor Dynamic Environment Maps Beta](https://devforum.roblox.com/t/indoor-dynamic-environment-maps-beta/1115802)
- [STAFF] The same post: the feature "is not a mirror"; rougher materials get blurrier reflections; ambient should be very low or zero; humanoids are deliberately left out of environment maps; "Envmap really does shine with the future lighting." — [Indoor Dynamic Environment Maps Beta](https://devforum.roblox.com/t/indoor-dynamic-environment-maps-beta/1115802)
- [DEV] Tekleed: the skybox matters a great deal "since the ocean is mostly reflective". — [Ocean Rendering](https://devforum.roblox.com/t/ocean-rendering/4385223)
- [DEV] GhostShinjiro (2021): outdoors, surfaces "only reflect the skybox". — [How do I achieve realistic reflection?](https://devforum.roblox.com/t/how-do-i-achieve-realistic-reflection/1502241)

**Lighting technology (now LightingStyle)**
- [DOC] `Lighting.Technology` is deprecated in favour of `LightingStyle` and `PrioritizeLightingQuality`. `LightingStyle` Realistic "provides the most advanced and realistic lighting and shadows Roblox can deliver"; Soft "produces a flat, retro‑Roblox look". — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md); [Lighting guide](https://create.roblox.com/docs/environment/lighting.md)
- [DOC] `PrioritizeLightingQuality`: whether "lighting/shading quality or view distance" scales down first. True keeps advanced shadows and high-quality shaders at closer distances; false keeps view distance. — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md)
- [STAFF] Unified Lighting entered Studio beta on 2025-01-21 and went live in all experiences on 2025-07-23. Mapping: Future = Realistic + PrioritizeLightingQuality on; ShadowMap = Soft + on; Voxel = Soft + off. Realistic with it off uses Future "but with a shorter shading distance". The post says nothing about specular or PBR. (ItsRainingPixels, m0bsterlobster). — [Unified Lighting is Fully Live](https://devforum.roblox.com/t/let-there-be-unified-light-unified-lighting-is-fully-live/3401512)
- [STAFF] In Future, the distance for per-pixel lighting "depends on the current quality level", and devices without per-pixel lighting fall back to ShadowMap, then Voxel. — [Future is Bright Phase 3 Released](https://devforum.roblox.com/t/future-is-bright-phase-3-released/878634)

**Sun strength, exposure and position**
- [DOC] `Brightness`: "Changing this value will influence the impact of the light source (sun or moon) on the place's lighting." — [Lighting reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml)
- [DOC] `ExposureCompensation` "applies a bias to the exposure level of the scene prior to the tonemap step", range -5 to 5, default 0. — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md)
- [DOC] `ClockTime` is the time of day in hours; `GeographicLatitude` "changes the position of the sun and moon". `ColorShift_Top` is "The hue represented in light reflected from surfaces facing the sun or moon." — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md); [Lighting guide](https://create.roblox.com/docs/environment/lighting.md)
- [DOC] `GlobalShadows` false: `Ambient` sets the hue everywhere and `OutdoorAmbient` has no effect (paraphrase). — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md)

**Sky**
- [DOC] `SunAngularSize`: "The perceived angular size of the sun while using this skybox, in degrees." Default 21, clamped to 0–60. `CelestialBodiesShown` false hides sun, moon and stars. — [Sky reference](https://create.roblox.com/docs/reference/engine/classes/Sky.md)
- [DOC] The Sky page doesn't say how the skybox feeds reflections in the 3D world, or whether the sun disc has any effect on lighting. Its only reflection text is about ViewportFrames, where only the six `Skybox…` faces are used. — [Sky reference](https://create.roblox.com/docs/reference/engine/classes/Sky.md)

**Atmosphere**
- [DOC] `Glare` "Specifies the glow/glare of the Atmosphere around the sun"; more glare increases "sunlight cast onto the sky and world"; it needs `Haze` above 0. — [Atmosphere reference](https://create.roblox.com/docs/reference/engine/classes/Atmosphere.md)
- [DOC] `Haze` is visible "both above the horizon and into the distance". `Density` is "the amount of particles in the air" and obscures objects and terrain. `Decay` needs both `Haze` and `Glare` above 0. — [Atmosphere reference](https://create.roblox.com/docs/reference/engine/classes/Atmosphere.md)

**Post-processing**
- [DOC] BloomEffect "simulates the camera viewing a very bright light." `Threshold` "determines how bright a color can be before it blooms"; `Intensity` sets how strongly blooming colours add to themselves; `Size` is the radius, and 0 disables the bleed. The fetched page gave no defaults or ranges, and says rendering depends on Studio's quality level. — [BloomEffect reference](https://create.roblox.com/docs/reference/engine/classes/BloomEffect.md)
- [DEV] Gucci_Dabs222 credits his FFT ocean's final look to long experiments with "perfect PBR values and lighting (mostly bloom)". — [Optimized EditableMesh Ocean Project, page 3](https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817?page=3)
- [DEV] For a shiny PBR mesh, one thread's advice is both environment scales at 1 and a higher Brightness. — [Why is my PBR mesh not looking good in roblox?](https://devforum.roblox.com/t/why-is-my-pbr-mesh-not-looking-good-in-roblox/1372390)

### Inferences
- [INF] Sky reflection on the sea needs `EnvironmentSpecularScale` above 0 and a skybox worth reflecting. A map whose Lighting leaves it at the documented default of 0 gets no sky reflection on any surface, whatever the material maps say.
- [INF] A glitter path is the sun's direct highlight, not the environment reflection, so it depends on the sun being low and ahead of the camera (`ClockTime`, `GeographicLatitude`), on `Brightness` and exposure being high enough for small highlights to survive tonemapping, and on Bloom's `Threshold` being low enough to catch them. A sun high overhead puts the highlight straight under the camera, where a non-metal reflects least.
- [INF] Heavy `Atmosphere.Density` or `Haze` fogs out the distant, grazing-angle water where both sky reflection and glitter are strongest.
- [INF] High `Ambient`/`OutdoorAmbient` add flat light that lowers the contrast between highlight and water, which is why the docs recommend (0, 0, 0) with the environment scales at 1.
- [INF] ColorCorrectionEffect and SunRaysEffect weren't researched in the docs; by their nature they change contrast and add rays round the sun disc, and neither creates specular on the water.

### Gaps
- No Roblox source says whether the sun gets a "proper" specular highlight under the Soft style (old ShadowMap/Voxel) or how it differs from Realistic. The Phase 3 post covers local lights only.
- Whether the environment map used for reflections includes the sun disc, dynamic Clouds, or the Atmosphere's haze is undocumented.
- `SunAngularSize` is documented as the sun's size in the skybox; whether it changes the size of the specular highlight is undocumented.
- ColorCorrectionEffect and SunRaysEffect pages were not fetched.

## 3. Do specular highlights and normal maps survive on phones and at low graphics quality levels?

### Takeaway
Roblox documents only that PBR appearance "depends on the user's device and graphics quality level" and gives no table of what is dropped where; I found no 2026 documentation or staff post that does. The only numbers are developers' reports: PBR visible from quality level 3 (2020), and textures left at low mips on phones since texture streaming reached mobile in December 2025.

### Cited Findings
- [DOC] "Appearance of this object on a MeshPart depends on the user's device and graphics quality level." The page advises previewing at different quality levels. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] The PBR textures guide, the Materials guide, the MaterialVariant page and the Lighting guide say nothing about which maps or reflections are dropped at which level. — [PBR textures guide](https://create.roblox.com/docs/art/modeling/surface-appearance.md); [Materials guide](https://create.roblox.com/docs/parts/materials.md); [Lighting guide](https://create.roblox.com/docs/environment/lighting.md)
- [DEV] In the 2020 SurfaceAppearance beta thread, one user said that on the lowest graphics level "it looks like nothing's changed", and another that the effect "starts to appear from Graphics Quality 3." Old and unverified. — [SurfaceAppearance Studio Beta](https://devforum.roblox.com/t/surfaceappearance-studio-beta-released/663449)
- [DEV] Producer_H (2026-03-22): "Texture streaming rolled out on mobile December 12th" (2025 by context); since then players report low-quality SurfaceAppearance textures on phones, and on an iPhone 16 Pro Max a whole game's textures stayed downscaled for a session. A reply speaking for "the team" (FGmm_r2, 2026-03-26) said they were looking into it; no fix is recorded. — [Surface Appearance loads inconsistently on mobile](https://devforum.roblox.com/t/surface-appearance-loads-inconsistently-on-mobile-and-often-displays-at-very-low-quality-even-if-the-phone-allows-it/4530853)
- [DEV] In the same thread a community member notes that Roblox "has not documented a fixed minimum mip or resolution per texture". — [Surface Appearance loads inconsistently on mobile](https://devforum.roblox.com/t/surface-appearance-loads-inconsistently-on-mobile-and-often-displays-at-very-low-quality-even-if-the-phone-allows-it/4530853)
- [DOC] "Refraction of light through the glass material is not supported on mobile devices due to computational limitations." — [Materials guide](https://create.roblox.com/docs/parts/materials.md)
- [STAFF] Glass: "On high graphics quality levels, glass bends light that passes through it". (Homeomorph, 2017-12-06). — [Introducing New Material: Glass](https://devforum.roblox.com/t/introducing-new-material-glass/64231)
- [STAFF] Future's per-pixel lighting distance "depends on the current quality level"; unsupported devices fall back to ShadowMap or Voxel. In 2020 Future on mobile was still planned. — [Future is Bright Phase 3 Released](https://devforum.roblox.com/t/future-is-bright-phase-3-released/878634)
- [DOC] `PrioritizeLightingQuality` decides whether lighting and shading quality or view distance is cut first as the quality level falls. — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md)
- [DOC] EditableMesh "has strict client-side memory budgets", and editable assets "are currently expensive for memory usage." — [EditableMesh reference](https://create.roblox.com/docs/reference/engine/classes/EditableMesh.md)
- [DEV] IcyMonstrosity reported EditableMesh and EditableImage instability on mobile when the in-experience APIs went live (November 2024). — [Realistic FFT Ocean](https://devforum.roblox.com/t/realistic-fft-ocean/2950964)

### Inferences
- [INF] A sea whose shine depends on a fine normal map is exposed to texture streaming on phones: a normal map held at a low mip is nearly flat, and the glitter goes with it. Geometry normals (per-vertex, set on the EditableMesh) don't depend on a texture and would survive.
- [INF] Since no threshold is documented, the only way to know what a phone at quality 1–3 keeps is to test it: Studio's quality level setting first, then a real phone.

### Gaps
- No official statement found of the quality level at which normal maps, roughness/metalness speculars or environment reflections are dropped, in 2026 docs or DevForum. The Roblox Fandom wiki's Lighting page, which reportedly collects staff posts on this, returned an error (HTTP 402) and wasn't read.
- A search summary attributed to a DevForum reply the claim that graphics settings below 8 remove water reflections; I couldn't find the post when fetching the threads, so treat it as unverified.
- Whether the Soft style or a low quality level removes the sun's specular highlight on PBR surfaces is undocumented.

## 4. Transparent parts, Glass, Reflectance, and known tricks for wet or mirror-like surfaces

### Takeaway
Legacy `Reflectance` is a dead end for MeshParts with PBR maps: it works only on Plastic and Glass and, per staff, hides the environment map. Glass has documented angle-dependent sky reflections even when see-through but hides every non-opaque thing behind it; whether an ordinary transparent MeshPart keeps its PBR highlights is not documented either way.

### Cited Findings
**Reflectance**
- [DOC] "The `Reflectance` property determines how much a part reflects the sky." (paraphrase:) transparency doesn't reduce it unless the part is fully transparent, and some materials ignore it. — [BasePart reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml)
- [STAFF] "The Reflectance property currently only works for Plastic and Glass materials"; SurfaceAppearance was "the only option for now" for MeshParts. (Homeomorph, 2021-06-28). — [Reflectance not working for MeshParts](https://devforum.roblox.com/t/reflectance-property-not-working-for-meshparts/1305907)
- [STAFF] "Reflectance is legacy and we are not planning on supporting it with env maps", and with it set you won't see the environment map. (ConvexRumbler, 2021-03-17). — [Indoor Dynamic Environment Maps Beta](https://devforum.roblox.com/t/indoor-dynamic-environment-maps-beta/1115802)

**Glass**
- [STAFF] "Glass reflections increase in strength when you view a surface at an angle." Glass is a colour filter using a multiply blend. "At Transparency 0, glass is completely opaque." On Glass, `Reflectance` balances skybox reflection against diffuse light from the part's colour, and the reflection is slightly tinted by that colour. — [Introducing New Material: Glass](https://devforum.roblox.com/t/introducing-new-material-glass/64231)
- [STAFF] "Non-opaque objects are currently not visible through glass": transparent parts, decals on them, particles and world-space GUIs. — [Introducing New Material: Glass](https://devforum.roblox.com/t/introducing-new-material-glass/64231)
- [DOC] "Semi‑transparent parts behind `Enum.Material|Glass` parts are not visible." (paraphrase:) Glass adds reflectiveness and distortion on moderate graphics settings. — [BasePart reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml)
- [DEV] Workarounds reported for things vanishing behind Glass: SmoothPlastic with transparency instead, a custom material overriding Glass in MaterialService, or giving the objects behind a tiny transparency (about 0.011). — [Make glass work with transparent objects](https://devforum.roblox.com/t/make-glass-work-with-transparent-parts/259336)
- [DEV] ZacAttackk builds water from the Glass material plus particle emitters with flipbook sprites lying flat on the surface. — [Material looks like Plastic](https://devforum.roblox.com/t/material-looks-like-plastic/3914293)

**Transparency with SurfaceAppearance**
- [DOC] With `AlphaMode` Transparency there are two outcomes by `MeshPart.Transparency`: at 0, opaque pixels render fully opaque, which "works better with depth-based effects and occlusion"; at 0.02 or more a different blend handles smooth gradients but "does not support all effects and occlusion may not be perfect." — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md); [PBR textures guide](https://create.roblox.com/docs/art/modeling/surface-appearance.md)
- [DOC] "When transparent parts overlap, render order may act unpredictably", and partly transparent parts cost more to render. — [BasePart reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml)
- [DEV] FlameEmber06: EditableMesh vertex transparency only works if the whole mesh is slightly transparent, an issue Roblox was said to be working on (March 2025). — [Simulated Ocean with EditableMesh](https://devforum.roblox.com/t/simulated-ocean-with-editablemesh/3562339)
- [DEV] Arcane Odyssey's forum: a player suggests the scrapped new ocean mesh's transparency was a problem. — [Where is that new ocean system?](https://forum.arcaneodyssey.dev/t/where-is-that-new-ocean-system/151598)

**Mirror and wet tricks**
- [DEV] A "sort of reflection": a SurfaceAppearance with metalness and smoothness at full, from a blank white image. — [How do I achieve realistic reflection?](https://devforum.roblox.com/t/how-do-i-achieve-realistic-reflection/1502241)
- [DEV] Wet look: a MaterialVariant with low roughness (down to a 1-pixel black map) and a normal map that isn't too busy; it works less well on metallic materials. — [How to make surfaces appear wet](https://devforum.roblox.com/t/how-to-make-surfaces-appear-wet-material-pack-incl/2476461)
- [DEV] The opposite fix, to stop parts looking glossy: a MaterialVariant with a white roughness map and a black metalness map. — [How to make parts not shiny](https://devforum.roblox.com/t/how-to-make-parts-not-shinyglossyvery-reflective-graphicslighting-problem/2801501)

### Inferences
- [INF] A see-through glossy layer over an opaque sea has two candidate materials. Glass gives documented Fresnel sky reflection, but anything non-opaque under or behind it (foam decals, particles, transparent fish parts, the reader's own transparent effects) disappears, and its refraction is off on mobile. A transparent PBR MeshPart avoids that but its highlight behaviour is undocumented and transparent overlap sorts unpredictably.
- [INF] Setting `Reflectance` on the sea's MeshParts is unlikely to help: the base material would have to be Plastic or Glass, and staff say it replaces the environment map.

### Gaps
- No documentation or staff statement found on whether a MeshPart with `Transparency` above 0 and a SurfaceAppearance or MaterialVariant keeps its specular highlight and environment reflection at full strength.
- ForceField material as a glint or rim effect on water: not found in any source read. The Materials guide lists ForceField and Neon only as special materials with bundled textures.
- The Glass announcement is from 2017; whether Glass's reflection model changed since wasn't confirmed against a current page.

## 5. Sparkle tricks without shaders: Neon, emissive masks, particles, beams, Highlight, bloom

### Takeaway
The documented tools are emissive masks on SurfaceAppearance and MaterialVariant, additive particles (`LightEmission` 1), and Bloom's threshold; emissive light is multiplied by the albedo, so it is dim on dark water. I found developers using flat flipbook particles on water, but no developer write-up of a sun-glint sparkle system specifically.

### Cited Findings
- [DOC] Emissive mask: black is no emission, white is full. "The emissive contribution gets added to total lighting contribution across the surface", and the sum is then multiplied by the albedo from `ColorMap`. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] `EmissiveStrength` multiplies the contribution; beyond the supported dynamic range it is clamped and can appear all white. `EmissiveTint` colours it. `EmissiveStrength` and `EmissiveTint` are not marked plugin-only in the property list, unlike the map properties. — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- [DOC] The emissive mask gives "more artistic control than the all‑or‑nothing Neon material". Marketplace items must keep `EmissiveStrength` between 0 and 40. — [PBR textures guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- [DOC] MaterialVariant has the same three emissive properties. — [MaterialVariant reference](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant.md)
- [DOC] ParticleEmitter `LightEmission`: "A value of 0 uses normal blending mode while a value of 1 uses additive blending." `LightInfluence` 0 means particles "retain full brightness". `Brightness` scales the emitted light. `ZOffset` moves particles towards or away from the camera without changing their size. — [ParticleEmitter reference](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter.md)
- [DOC] Bloom makes brighter colours glow, like applying Neon to everything; `Threshold` sets how bright a colour must be to bloom. — [BloomEffect reference](https://create.roblox.com/docs/reference/engine/classes/BloomEffect.md)
- [DEV] ZacAttackk lays flipbook sprites flat on water with a ParticleEmitter in `VelocityPerpendicular` orientation and a speed of 0.0001, so each sprite faces up. — [Material looks like Plastic](https://devforum.roblox.com/t/material-looks-like-plastic/3914293)
- [DEV] Foam suggestions over the years: a white copy of the water layered under it; particles; swapping or animating a Texture. In 2020 tyridge77 said foam had no support because SurfaceAppearance can't be edited at run time. — [tyridge77's ocean thread, page 2](https://devforum.roblox.com/t/seamless-endless-and-performant-custom-water-using-skinned-meshes-and-pbr/832505?page=2); [Foam whitecaps on mesh oceans](https://devforum.roblox.com/t/how-to-do-foam-whitecaps-on-mesh-deformed-oceans/2200708)
- [DEV] Since EditableImage, developers write foam and colour into a texture each frame (section 6), and TheHowLord suggests spray as a particle system fired where waves overlap. — [JONSWAP Ocean](https://devforum.roblox.com/t/jonswap-ocean-liquid/3661760)

### Inferences
- [INF] An emissive sparkle mask on the sea's own material would be dim, because emission is multiplied by a dark blue albedo; it would need a high `EmissiveStrength`, or its own bright, thin overlay mesh. A fixed mask also gives fixed sparkles unless the UVs or the mask image move.
- [INF] The cheapest shader-free glitter is probably additive particles or small Neon or emissive quads placed along the line from the camera towards the sun's reflection point, with Bloom catching them. That is my suggestion from the documented properties, not a technique I found written up.
- [INF] Since `EmissiveStrength` and `EmissiveTint` appear scriptable, a sparkle layer's brightness could follow the sun's height at run time.

### Gaps
- No source found for Beams, Highlight or Neon meshes being used for sun glints on Roblox water. Highlight outlines models and wasn't researched further.
- Whether emissive survives at low quality levels and on phones is undocumented.
- Bloom's default values and range weren't on the fetched page.

## 6. Notable custom Roblox oceans and how they were made

### Takeaway
Custom Roblox oceans moved from bone-driven skinned meshes with Gerstner waves (2020–2023) to EditableMesh tiles driven by Gerstner or FFT waves (2024–2026); the best-looking recent ones put an animated normal map and often an EditableImage colour or foam map on a SurfaceAppearance, and their authors credit roughness, the skybox and bloom for the shine. I found no developer write-ups for Fisch, Deepwoken, Tradelands, Dynamic Ship Simulator or Shipwrecked, and no public source for tyridge77's 2026 EditableMesh video.

### Cited Findings
**tyridge77 (skinned mesh, October 2020)**
- [DEV] Skinned meshes whose bones are moved on all axes by summed Gerstner waves; deterministic and synced to the server clock; only updated inside the camera's view and a set distance, which scales to hold the update near 1–2 ms a frame (he later said about 1.5 ms average). — [Seamless, endless, and performant custom water](https://devforum.roblox.com/t/seamless-endless-and-performant-custom-water-using-skinned-meshes-and-pbr/832505); [page 2](https://devforum.roblox.com/t/seamless-endless-and-performant-custom-water-using-skinned-meshes-and-pbr/832505?page=2)
- [DEV] The endless look comes from "fading seamlessly into larger, flat planes" with the same texturing; bones near the border ease flat. Server and clients can look up wave height at any point; painted zones change wave settings. — [Seamless, endless, and performant custom water](https://devforum.roblox.com/t/seamless-endless-and-performant-custom-water-using-skinned-meshes-and-pbr/832505)
- [DEV] The title says PBR, but the thread never gives his maps, material or Lighting settings; questions about them went unanswered. Foam was missing because SurfaceAppearance couldn't be edited at run time. — [Seamless, endless, and performant custom water](https://devforum.roblox.com/t/seamless-endless-and-performant-custom-water-using-skinned-meshes-and-pbr/832505)

**PysephDEV (December 2020) and the mesh-deformation tutorials (2021)**
- [DEV] A bone-driven mesh with summed Gerstner waves, about 2 ms for 4,000 bones, with found water textures; he believed SurfaceAppearance textures couldn't be moved and pointed at `Texture` offsets instead. — [Custom ocean with PBR textures](https://devforum.roblox.com/t/custom-ocean-with-pbr-textures-inspired-by-tyridge77s-ocean/943112)
- [DEV] iamtryingtofindname's tutorial module moves bones by the Gerstner formula on the client, synced by UTC time; it says nothing on surface look beyond fog hiding the distance. — [Realistic Oceans Using Mesh Deformation](https://devforum.roblox.com/t/realistic-oceans-using-mesh-deformation/1159345)

**IcyMonstrosity, "Realistic FFT Ocean" (2023–2024, open source)**
- [DEV] Phillips spectrum and FFT on an EditableMesh: "vertex's positions and even normals are changed each frame". For a stylised look he multiplied the normals by 10. Caustics are drawn into an EditableImage from the sun and the water normals; foam is height-based, chosen over the Jacobian method for cost. Code: github.com/Icy-Monster/Phillips-Ocean. — [Realistic FFT Ocean](https://devforum.roblox.com/t/realistic-fft-ocean/2950964)
- [DEV] The thread gives nothing on material, roughness, metalness or Lighting. — [Realistic FFT Ocean](https://devforum.roblox.com/t/realistic-fft-ocean/2950964)

**Gucci_Dabs222, "Optimized EditableMesh Ocean Project" (October 2024 – August 2026)**
- [DEV] Chose EditableMesh for "the per-vertex position, uv, normal, and color editing". Started with about six Gerstner waves, a seamless normal map for wave detail and an albedo map for foam, UV scrolling, optional depth-based vertex colours, and fog and depth of field to blend the horizon. Vertex colouring cost roughly 2–4 ms on a low-power laptop. — [Optimized EditableMesh Ocean Project](https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817)
- [DEV] By 2026: one FFT tile EditableMesh repeated with `ApplyMesh`; foam mask from the Jacobian; a camera-based approximation of subsurface scattering; an animated normal map of about 120 frames in an EditableImage on a SurfaceAppearance (textures from Pixel-Furnace); then a 64×64 EditableImage for water colour through `CreateSurfaceAppearanceAsync`, removing vertex colouring entirely. He hides tiling with colour and geometry noise, and credits the look to PBR values and lighting, "mostly bloom". — [Optimized EditableMesh Ocean Project, page 3](https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817?page=3)
- [DEV] In the same thread Aso says his foam mostly comes from the roughness map, and MoxnyMoon found EditableImage foam too heavy and used vertex colours. — [Optimized EditableMesh Ocean Project, page 3](https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817?page=3)

**Tekleed, "Ocean Rendering" (February–August 2026)**
- [DEV] An inverse FFT (Radix-4 Stockham) at 64×64, on one EditableMesh shared by every tile MeshPart; he says about 10k triangles a mesh rules out 128×128. He doesn't touch mesh normals: lighting detail comes "strictly by the 120 generated normal maps", 1024×1024 frames from Pixel Furnace's free Animated Water texture, held as buffers (about 480 MB by his estimate) and written each frame into one EditableImage on the SurfaceAppearance's NormalMap. — [Ocean Rendering](https://devforum.roblox.com/t/ocean-rendering/4385223)
- [DEV] His shine advice: a roughness map for bright highlights, metalness untouched, a good skybox because the ocean is mostly reflective, a far render distance with haze to hide the edge, and play with Lighting. A mesh made from scratch needs its UVs set. Converting the frames took a tester about 1.5 minutes at load. — [Ocean Rendering](https://devforum.roblox.com/t/ocean-rendering/4385223)

**Other open-source or shared oceans**
- [DEV] FlameEmber06, "Simulated Ocean with EditableMesh" (2025-03-22): a Gerstner EditableMesh plane that follows the camera, with zones, whirlpools, multithreading, frustum culling, slower updates for far vertices, vertex and depth colouring, texture scrolling and shoreline transparency. No material or Lighting details. — [Simulated Ocean with EditableMesh](https://devforum.roblox.com/t/simulated-ocean-with-editablemesh/3562339)
- [DEV] TheHowLord, "JONSWAP Ocean | Liquid" (2025-05-23, MIT, github.com/howhow2315/JONSWAP-Ocean): JONSWAP-spectrum waves on skinned meshes or EditableMeshes, a colour map by wave height, EditableImage caustics. He wishes foam and texturing could use PBR or shaders, which Studio "simply doesn't allow". — [JONSWAP Ocean](https://devforum.roblox.com/t/jonswap-ocean-liquid/3661760)
- [DEV] vnmeee, open-sourced FFT ocean (2026-08-05): an uncopylocked place and an .rbxl with FFT, LOD and buoyancy; the post has no rendering details. — [Open-Source: My FFT Ocean project](https://devforum.roblox.com/t/open-source-my-fft-ocean-project/4776893)
- [DEV] KashTheKing, "Infinite Ocean v1.4.0" (2026-10-01, module MIT, github.com/KashTheKing/library): "draws an endless, animated sea on a skinned `EditableMesh` that follows the camera", six Gerstner waves shared with the server, crest foam, a translucent surface film, an underwater tint, and presets that set Lighting and Atmosphere. No material details in the post. — [Infinite Ocean v1.4.0](https://devforum.roblox.com/t/infinite-ocean-v140-an-open-source-endless-scriptable-ocean-module-plus-a-studio-plugin-to-set-it-up/4906646)
- [DEV] rbxkid456, "Editable Mesh Ocean" (2025-08-15): 12 Gerstner waves and a water texture made from a shader "rendered in blender"; a reply notes real waves are darker on faces turned from the sun. — [Editable Mesh Ocean](https://devforum.roblox.com/t/editable-mesh-ocean/3881535)

**Arcane Odyssey**
- [DEV] Its developer vetex posted in early February 2022 (date read from the post's ID) that he was "Using custom materials for Arcane Odyssey's ocean", meaning the MaterialService custom materials then in beta. Seen only as a search-result title; the post itself wasn't fetched. — [vetex on X](https://x.com/_vetex/status/1490407887100911626)
- [DEV] On the game's forum (July 2025) a user who relays development news says the new ocean, shown built on FlameEmber06's EditableMesh ocean with the game's textures, "had to be scrapped due to roblox limitations on its render distance"; another says an earlier ocean mesh was disabled long ago as buggy. Roles aren't confirmed and vetex isn't quoted. — [Where is that new ocean system?](https://forum.arcaneodyssey.dev/t/where-is-that-new-ocean-system/151598)

### Inferences
- [INF] Every recent ocean whose author talks about shine uses SurfaceAppearance, not MaterialVariant, because SurfaceAppearance follows mesh UVs (so ripples can scroll) and accepts an EditableImage (so normals, colour and foam can change each frame). The reader's MaterialVariant can do neither.
- [INF] Two schools exist for the fine lighting detail: IcyMonstrosity writes per-vertex normals from the wave field; Tekleed and Gucci_Dabs222 leave mesh normals alone and animate a normal map. The second gives much finer glitter than vertex spacing allows, at a large memory cost that a 2–3 GB phone can't pay (480 MB of frames).
- [INF] Developers who dropped vertex colours for an EditableImage colour map did so for look and cost on PC; nobody reports phone numbers.

### Gaps
- tyridge77's 2026 EditableMesh/FFT ocean video: no DevForum post, video or social post found by search. The reader's own prototype notes are the only description available to this research.
- Fisch, Deepwoken, Tradelands, Dynamic Ship Simulator, Shipwrecked: no developer statements found on how their seas are built or shaded. Searches returned only general ocean threads.
- Arcane Odyssey's shipped sea: only second-hand descriptions (a blue mesh with wave particles; two moving textured parts). Nothing from vetex beyond the custom-materials post.
- None of the threads gives exact roughness or metalness values, Lighting settings or bloom numbers. The uncopylocked places and GitHub repositories would have them but weren't opened.
- A 2022 thread, "FFT Ocean | Tessendorf based FFT ocean implementation @ 4K bones", appeared in search but wasn't read: https://devforum.roblox.com/t/fft-ocean-tessendorf-based-fft-ocean-implementation-4k-bones/1741071

## 7. Roblox Terrain water's own shading, for comparison

### Takeaway
Terrain water is documented by five properties only; `WaterReflectance` sets how opaque its reflections are. How it is shaded, whether it glitters, and how it changes with quality level are not documented.

### Cited Findings
- [DOC] `WaterColor`: "The tint color applied to `Terrain` water", default a dark teal (0.05, 0.33, 0.36). — [Terrain reference](https://create.roblox.com/docs/reference/engine/classes/Terrain.md)
- [DOC] `WaterReflectance`: "Controls how opaque the reflections on `Terrain` water are", 0 for none to 1. — [Terrain reference](https://create.roblox.com/docs/reference/engine/classes/Terrain.md)
- [DOC] `WaterTransparency`: 0 fully opaque to 1 fully transparent. `WaterWaveSize`: "the maximum height of `Terrain` water waves in studs." `WaterWaveSpeed`: how many times the waves move up and down per minute. — [Terrain reference](https://create.roblox.com/docs/reference/engine/classes/Terrain.md)
- [STAFF] Meshes with partly transparent SurfaceAppearance textures "work better with various effects like DepthOfField and water reflections", which implies Terrain water reflects scene objects, not only the sky. (Homeomorph, 2020-07-09). — [SurfaceAppearance Studio Beta](https://devforum.roblox.com/t/surfaceappearance-studio-beta-released/663449)
- [DEV] Terrain water is among the things developers list as hidden behind transparent Glass parts (read from a search summary of the thread, not the thread itself). — [Make glass work with transparent objects](https://devforum.roblox.com/t/make-glass-work-with-transparent-parts/259336)
- [DEV] Arcane Odyssey players say vetex tried Roblox's default ocean and found it laggy. This is player talk, not his statement, and comes from a search summary of the game's forum; the thread itself wasn't fetched. — [Dynamic Ocean and Waves System](https://forum.arcaneodyssey.dev/t/dynamic-ocean-and-waves-system/57895)

### Inferences
- [INF] Terrain water has a reflection path that custom meshes can't use (it shows scene objects), which is one reason it looks wetter than a PBR mesh out of the box. A mesh sea only ever mirrors the skybox.

### Gaps
- No documentation of Terrain water's shader: its normal animation, specular, Fresnel, or behaviour by quality level. A wiki claim that Water is the only material with screen-space reflections, said to cite a staff post, couldn't be read (HTTP 402) or verified.

## 8. Checklist for the reader's sea (opaque EditableMesh tiles, vertex colours, MaterialVariant with normal + roughness 0.02 + metalness 0 + foam colour map): everything that could kill or restore sun glint and sky reflection

### Takeaway
The most likely documented causes of "doesn't shine" are `Lighting.EnvironmentSpecularScale` left at or near 0 in the map's Lighting, metalness 0 giving little reflection except at grazing angles, and a normal map that is static, flat at a low mip, or not applied. Each item below says what the sources support and what is only inference; none was tested.

### Cited Findings
**Lighting service (the map's own settings)**
- `EnvironmentSpecularScale`: documented default 0, and at 0 smooth objects don't reflect the environment and metalness has no effect. First thing to read off the map's Lighting. [DOC] — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md); [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- `EnvironmentDiffuseScale`, `Ambient`, `OutdoorAmbient`: docs recommend both scales at 1 and both ambients at (0, 0, 0) for the most realistic reflections. [DOC] — [MaterialVariant reference](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant.md)
- `Brightness`: scales the sun's or moon's impact on lighting. [DOC] — [Lighting reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml)
- `ExposureCompensation`: biases exposure before tonemapping, -5 to 5. [DOC] — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md)
- `ClockTime`, `GeographicLatitude`: place the sun. [DOC] — [Lighting guide](https://create.roblox.com/docs/environment/lighting.md)
- `LightingStyle` and `PrioritizeLightingQuality` (formerly `Technology`): Realistic is the old Future; with quality prioritised, high-quality shaders are kept at closer distances as the quality level falls. [DOC][STAFF] — [Lighting reference](https://create.roblox.com/docs/reference/engine/classes/Lighting.md); [Unified Lighting is Fully Live](https://devforum.roblox.com/t/let-there-be-unified-light-unified-lighting-is-fully-live/3401512)

**Sky, Atmosphere, post effects**
- Sky: outdoors the skybox is what reflections show. A dark or featureless skybox gives a dull sea. [STAFF][DEV] — [Indoor Dynamic Environment Maps Beta](https://devforum.roblox.com/t/indoor-dynamic-environment-maps-beta/1115802); [Ocean Rendering](https://devforum.roblox.com/t/ocean-rendering/4385223)
- Atmosphere `Density` and `Haze` obscure distant surfaces; `Glare` (needs `Haze` above 0) brightens the sky round the sun. [DOC] — [Atmosphere reference](https://create.roblox.com/docs/reference/engine/classes/Atmosphere.md)
- BloomEffect `Threshold`, `Intensity`, `Size`: only colours brighter than the threshold bloom. [DOC] — [BloomEffect reference](https://create.roblox.com/docs/reference/engine/classes/BloomEffect.md)

**The material**
- Roughness: black is smoothest, with sharp, concentrated reflections. 0.02 is already near the smooth limit. [DOC] — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- Metalness 0: non-metals reflect much less than metals. One developer's metalness 1 sea was shiny but looked like plastic. [DOC][DEV] — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md); [Material looks like Plastic](https://devforum.roblox.com/t/material-looks-like-plastic/3914293)
- Normal map: needs tangent-space OpenGL format and mesh tangents; if it makes no visible difference, tangents are the documented suspect. [DOC] — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- MaterialVariant must sit under MaterialService, and the part's `MaterialVariant` name must match it; a renamed variant silently stops applying. [DOC] — [Materials guide](https://create.roblox.com/docs/parts/materials.md)
- `Reflectance` on the part: legacy, Plastic and Glass only, and it hides the environment map. Leave at 0. [STAFF] — [Indoor Dynamic Environment Maps Beta](https://devforum.roblox.com/t/indoor-dynamic-environment-maps-beta/1115802); [Reflectance not working for MeshParts](https://devforum.roblox.com/t/reflectance-property-not-working-for-meshparts/1305907)
- Part Color tints the material's colour texture. [DOC, paraphrase] — [BasePart reference source](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml)

**The mesh**
- EditableMesh normals are auto-computed unless set, and can be set per vertex each frame; one developer exaggerated them tenfold for a stylised look. [DOC][DEV] — [EditableMesh reference](https://create.roblox.com/docs/reference/engine/classes/EditableMesh.md); [Realistic FFT Ocean](https://devforum.roblox.com/t/realistic-fft-ocean/2950964)
- A from-scratch EditableMesh has UVs of (0, 0) until set, and a SurfaceAppearance needs them. [DOC][DEV] — [EditableMesh reference](https://create.roblox.com/docs/reference/engine/classes/EditableMesh.md); [Ocean Rendering](https://devforum.roblox.com/t/ocean-rendering/4385223)

**Device**
- Appearance depends on device and quality level; developers report PBR absent at the lowest level and textures stuck at low mips on phones since December 2025. [DOC][DEV] — [SurfaceAppearance reference](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md); [Surface Appearance loads inconsistently on mobile](https://devforum.roblox.com/t/surface-appearance-loads-inconsistently-on-mobile-and-often-displays-at-very-low-quality-even-if-the-phone-allows-it/4530853)

### Inferences
Ordered by how likely each is to be the cause, in my judgement:

1. [INF] **`EnvironmentSpecularScale` is 0 or low in the map's Lighting.** No sky reflection at all. Fix: 1.
2. [INF] **Metalness 0 seen from above.** A dielectric mirrors a few percent of the sky straight on, so a chase camera above the shark sees the vertex colour, not the sky. This is physically right for water; real water looks shiny mainly towards the horizon and in the sun's path. Raising metalness makes it shinier everywhere but tints reflections by the albedo (dark blue vertex colours would darken them) and risks the plastic look a developer reported. A middle course to test: a small metalness (0.1–0.3), or a thin glossy layer.
3. [INF] **Vertex colours are dark and saturated.** If they multiply the albedo, the diffuse term dominates what the eye reads, and any weak reflection is lost against it. A test with white vertex colours and a neutral part Color separates this from the lighting causes.
4. [INF] **The normal map isn't contributing.** Possible reasons: EditableMesh tangents missing or wrong (undocumented), MaterialVariant tiling too large (`StudsPerTile`) so ripples are metres wide, the map too weak, or a phone holding it at a low mip. Without fine normals a roughness 0.02 surface shows the sun as a single tiny spot, usually off screen. Test: swap in a strong, obvious normal map and see whether lighting changes at all.
5. [INF] **Roughness too low for the mesh's detail.** With coarse normals, a slightly higher roughness (0.1–0.2) spreads the sun's highlight into a visible sheen; the docs themselves suggest adding about 0.1 for consistency. A lower roughness only helps once fine normals exist to scatter it into glitter.
6. [INF] **Sun too high or behind the camera.** No glitter path can appear. A lower `ClockTime` sun ahead of the camera is the case to test in.
7. [INF] **Exposure, Brightness and Bloom.** If highlights exist but read grey, raise `Brightness` or `ExposureCompensation` or lower Bloom's `Threshold` so they bloom.
8. [INF] **Ambient too high, sky too plain, Atmosphere too thick.** Each flattens or hides the reflection that is there.
9. [INF] **Soft lighting style, or a low quality level.** May reduce shading quality on the water; undocumented, so test at each quality level and with Realistic.
10. [INF] **The foam colour map.** If the MaterialVariant's ColorMap is mostly white foam texture multiplied by vertex colours, it is fine; if its roughness is uniform, foam is as glossy as water, where developers put foam into the roughness map as rough patches.
11. [INF] **Static glints.** Even when the highlight appears, a MaterialVariant's normal map can't move, so sparkles sit still on the water. Moving them needs a SurfaceAppearance (scrolled UVs or an EditableImage), per-vertex normals rewritten each frame from the wave field, or a separate sparkle layer (section 5).

### Gaps
- None of the above was run in Studio. The fastest check is a flat test MeshPart beside the sea with the same MaterialVariant, then one change at a time in the order above.
- Whether per-vertex EditableMesh normals alone, with no normal map, give enough facet detail for glitter at the reader's vertex spacing is untested.
- Costs on a 2–3 GB phone of any fix (SurfaceAppearance with EditableImage, a second transparent layer, particles) are unmeasured in every source read.
