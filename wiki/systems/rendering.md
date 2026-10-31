---
title: Rendering
status: planned
code: []
decisions: [D8, D9]
related: [fish-simulation, animation, ui, testing-and-performance, water]
last_verified: n/a (no code yet)
---

# Rendering

## Summary

Low-end phones fail on memory first and frame time second, so the world is built inside a fog bubble of about 200 studs. That one choice shrinks every other budget: streaming radius, fish render radius, network interest radius and texture memory. Fish are instanced, anchored, pooled meshes moved in one batch per frame; the water is faked; lighting takes the cheap path.

## Spec

### Visibility [decided]

- Fog caps underwater visibility at about 120–200 studs; the exact distance is chosen on a real phone. Low-end devices can already cut draw distance to 200 studs, and Roblox plans a 500-stud minimum for late 2026 [engine].
- The ocean feels big through colour shifts by depth zone, "marine snow" particles near the camera, and rare huge low-poly silhouettes looming through the murk, not through draw distance.

### Streaming [decided]

| Setting | Value | Engine default |
|---|---|---|
| `StreamingEnabled` | true | — |
| Stream-out behaviour | Opportunistic | — |
| `ModelStreamingBehavior` | Improved | — |
| `StreamingTargetRadius` | 256–512 studs [target] | 1,024 [engine] |
| `StreamingMinRadius` | 64–128 studs [target] | 64 [engine] |
| `StreamingIntegrityMode` | PauseOutsideLoadedArea, if it holds up with boosting sharks under the 3G network preset [proposed] | — |

- Instances created by client scripts never stream out [engine], so the fish pool culls itself by distance and camera view.
- SLIM can merge dense reef and wreck clusters into fewer draw calls and falls back harmlessly where it isn't supported. It needs streaming and excludes animated and runtime-modified models, so it won't help with fish or sharks. No official post confirms it has left Client Beta on phones; NPC support is planned for early 2027 [engine].

### Lighting [decided]

- Compare `LightingStyle = Soft` against Realistic with `PrioritizeLightingQuality` off on the baseline phone, and pick one.
- Not Future lighting. Future is Realistic with PrioritizeLightingQuality on, which lowers draw distance on weak devices to protect lighting quality [engine].
- Bloom subtle or off. No DepthOfField or SunRays.
- Shadows disappear below graphics quality level 4 anyway [engine].
- Bioluminescence uses Neon materials, not lots of PointLights.

### Water [decided]

No Terrain water volume: it's read-only and has an open rendering bug with streaming. Fake the ocean with:

1. Atmosphere and fog driven by the camera's depth zone.
2. A ColorCorrection tint.
3. A small underwater skybox with a vertical gradient, light cyan above to deep blue below. Atmosphere's Density "does not directly affect the skybox" [engine] ([Atmosphere](https://create.roblox.com/docs/reference/engine/classes/Atmosphere)); whether Haze and Offset change it is untested.
4. A surface mesh that follows the camera, seen from below and from above. Its look, swell and splashes are on the [water](water.md) page.

The seabed is meshes. Expanded Terrain (full launch 2026-10-22) is usable only for a thick seabed: its client performance gains were switched off on 2026-10-27 pending a crash fix, and terrain thinner than 16 voxels can vanish under small streaming radii [engine].

### Depth zones [proposed]

Underwater colour is three layers: Atmosphere for the distance the light travels, a ColorCorrection grade, and the Lighting ambient. All change only when the camera changes zone, tweened over 1 s. Up close, sharks, fish and the seabed keep their own colours, as in stylised ocean games such as Hungry Shark World, while the distance fades to turquoise: the grade stays close to neutral and adds saturation, and the ambient is only lightly blue. The first values, from the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md), cut red with a blue `TintColor` and lit everything with a strongly blue ambient, which dyed the whole view blue (developer feedback, 2026-10-30). The values below were tuned on PC stills, not yet on a phone.

| Zone | Depth below sea level | Atmosphere Color / Decay | Density, Haze, Offset | `TintColor` (R, G, B) | Grade | Ambient / OutdoorAmbient | What it shows |
|---|---|---|---|---|---|---|---|
| Sunlit | 0–40 studs | (59, 184, 216) / (30, 125, 184) | 0.36, 1.6, 0.2 | 0.97, 1.0, 1.0 | Saturation +0.18, Contrast +0.08, Brightness +0.03 | (95, 120, 130) / (150, 175, 185) | Sun rays, bubbles, the bright window overhead |
| Middle | 40–100 studs | (42, 155, 203) / (24, 106, 166) | 0.40, 1.8, 0.25 | 0.93, 0.98, 1.0 | Saturation +0.12, Contrast +0.08 | (70, 95, 115) / (115, 145, 165) | Fainter rays, schools, reef edges |
| Deep | Below 100 studs | (28, 111, 168) / (15, 68, 121) | 0.45, 2, 0.3 | 0.85, 0.93, 1.0 | Saturation +0.05, Contrast +0.06, Brightness −0.02 | (45, 65, 90) / (75, 100, 130) | Drop-offs, giant silhouettes, bioluminescence |

- A boundary moves 3 studs away from the side the camera is on, so zones don't flicker at the edges.
- Roblox renders one Atmosphere, and the place template already has one, so the look adjusts that one. A second Atmosphere created by script was ignored, so up to 2026-10-30 the zones' fog never applied and the template's grey haze stayed.
- The fog takes the Atmosphere's Color and Decay only with Haze and Offset above 0. At 0, the distance stayed the sky's pale grey whatever the Color, and a red Color showed nothing; at Haze 3 and Offset 1 the whole view turned red (Studio, 2026-10-30).
- `TintColor` scales every pixel, the player's shark and blood included, so it stays near white; depth reads from the fog and the dimmer ambient instead. Judge the final on-screen colour on a phone screenshot, not the numbers.
- Fog lightness steps down by zone but never reaches black, so silhouettes still read. Fog must reach full density inside the streaming and fish render radii, or pop-in breaks the illusion.
- Marine snow: one ParticleEmitter in a 60 × 40 × 60 stud box that follows the camera, about 30 particles a second, 4–8 s life, 0.2-stud flakes in world space, so the shark's speed reads as parallax.
- Drifting bubbles: one ParticleEmitter in a 70 × 24 × 70 stud box around the camera, 10 bubbles a second rising 1.2–2.2 studs/s for 4–6 s, near real bubbles' 0.2–0.3 m/s. The box's top stays at least 14 studs under sea level, so bubbles fade out before they could rise into the air.
- Sun rays: a pool of 16 additive Beams (`LightEmission` 1, `LightInfluence` 0, `FaceCamera`, 8 segments) textured with a soft, nearly opaque core and streaks, hanging from 3 studs under sea level, 60–130 studs long and 3–9 studs wide, fading in under the surface and out with depth. They run along the sun's direction bent by refraction (water's index 1.33), then steepened: only 0.4 of the bent direction's sideways part is kept. A low afternoon sun leans true rays 44° off vertical, and from a camera facing away from the sun they shrink to faint smudges; games draw rays steeper, and the motion brief says real ones read best that way. Being parallel, they meet in perspective, towards the sun above and away from it below. Each one's `Brightness` wavers slowly, like light through a moving surface. Rays hang ahead of the camera, within about 29° of its heading and 18–50 studs away, where the fog still lets them show. One that drifts more than 70 studs away fades out over its last 20 studs; one that falls well behind the camera, where nobody sees it go, moves ahead. A slow camera's new rays fade in over 0.5 s; a fast camera (over 12 studs/s) would pass them first, so its rays start at the far edge and brighten as it closes in. A ray within 3 studs of the camera vanishes, fading over the next 9, so swimming through one doesn't white out the screen. Full brightness in the sunlit zone, 0.55 in the middle zone, none deeper. Findings (Studio, 2026-10-30/31): a single-segment beam drew nothing once its lower end passed behind the camera, as rays coming towards it do, so none of the rays showed until they had several segments; and added light barely shows on bright turquoise water, so a ray texture with a core of alpha 0.55 was nearly invisible even at `Brightness` 4.
- Bioluminescence in the deep comes from Neon or emissive masks with additive particle halos, and at most a few shadowless PointLights near the camera.

### Textures [decided]

- Fish textures 256²; hero sharks 512² or smaller. Tint with Color instead of making colour variants.
- Texture memory scales with pixel count: 1024² costs four times as much as 512² [engine].
- Texture streaming has covered all platforms since March 2026, but skips Terrain, Sky, UI and the Water material [engine], so keep skybox and UI images small.

### Fish rendering [decided]

- **Instancing:** identical meshes share one draw call only if they also share the same SurfaceAppearance, texture or material [engine]. Each species is one MeshPart asset with a shared appearance, tinted by `Color`. Check draw calls with Shift+F2.
- **Fish parts:** `Anchored = true`; `CanCollide`, `CanTouch`, `CanQuery` and `CastShadow` all false.
- **Movement:** one preallocated `workspace:BulkMoveTo` call per frame for all rigid fish.
- **Update rate by distance:** every frame near the camera; ≤ 30 Hz mid-range; 10–15 Hz at the fog edge, or merged school impostors there.
- **Skinning:** skinned meshes appear not to instance (one test went from about 300 to over 1,000 draw calls). Only player sharks and the 20–30 nearest fish are skinned, writing 1–3 tail-bone transforms per frame ([animation](animation.md)).
- **LOD:** automatic mesh LOD switches only at 250 and 500 studs, beyond the fog [engine]. Author low-poly fish, and swap in pooled lower-detail meshes ourselves.
- **Never:** Humanoids or Animators on fish; EditableMesh (limited to ID-verified 13+ creators, with strict client memory budgets [engine]).

### Overlays [decided]

- At most 255 Highlights render per client, and disabled ones still take slots [engine]. Use them for one or two temporary targets only.
- Nameplates are pooled and shown only for the nearest few players.

### Client CPU [decided]

- Native code for LocalScripts has shipped on Android only [engine]. Assume iPhones interpret client Luau, and size fish counts for that.
- `PreRender` blocks rendering until it returns [engine]: use it only for the camera.
- Spread distant-fish updates across frames, and never allocate per fish per frame.
- Budget: 2–4 ms of client Luau per frame for fish, effects and UI [target].

### Memory [target]

- About 500–600 MB in total on 2–3 GB phones. A 2 GB phone reportedly leaves Roblox about 800 MB, and Roblox staff say most mobile crashes are memory-related.
- Roblox's own example budget for a baseline device is under 1,000 draw calls and 1 million triangles [engine].

## Invariants

- No Terrain water.
- Every fish part is anchored, with collision, touch, query and shadows off.
- No per-fish Highlights.

## Tests

On-device checks only; see [testing-and-performance](testing-and-performance.md).

## Open questions

- Soft or Realistic lighting, and the exact fog distance.
- The phone cost of `BulkMoveTo` versus writing `Motor6D.Transform`. On PC with 1,000 assemblies, CFrame or BulkMoveTo cost about 6 ms of script plus about 3 ms of engine work, while Motor6D.Transform on parts jointed to Terrain cost about 1 ms.
- Whether skinned meshes can instance at all (undocumented).
- Whether SLIM is out of beta on phones.
- A reported particle cap (16,000 on desktop, 3,600 on mobile) is unverified.

## History

- 2026-10-30 — Retuned the depth zones so colours stay vibrant underwater: a near-neutral tint with added saturation, turquoise-to-blue fog with Haze and Offset above 0, and a less blue ambient, because the developer found the old grade dyed everything blue and pointed to Hungry Shark World's look. Found the fog had never applied, because the look made a second Atmosphere, which Roblox ignored. Replaced the 6 plain light shafts with 16 textured sun rays along the refracted sun, and added drifting bubbles.
- 2026-10-30 — Added depth zones (fog and tint per zone, marine snow, light shafts) and corrected the skybox claim: the docs say only that Atmosphere's Density doesn't directly affect the sky — from the water research report.
- 2026-10-30 — Linked the surface mesh to the new [water](water.md) page — the surface design outgrew one list item.
- 2026-10-30 — Created with the planned design from the tech stack research.
