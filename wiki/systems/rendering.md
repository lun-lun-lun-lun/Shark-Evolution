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

Underwater colour is two layers, as in Maneater: Atmosphere for the distance the light travels, and a ColorCorrection `TintColor` that cuts red first with depth. Both change only when the camera changes zone, tweened over 1 s. The values are starting points from the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md), not yet tuned on a phone.

| Zone | Depth below sea level | Atmosphere Color / Decay | Density | `TintColor` (R, G, B) | Grade | What it shows |
|---|---|---|---|---|---|---|
| Sunlit | 0–40 studs | #2C9ED8 / #1B5FAA | 0.40 | 0.85, 0.97, 1.0 | Contrast +0.03, Brightness +0.02 | Light shafts, the bright window overhead |
| Middle | 40–100 studs | #1B5FAA / #123A78 | 0.46 | 0.6, 0.85, 1.0 | Saturation −0.05, Contrast +0.04 | Fewer shafts, schools, reef edges |
| Deep | Below 100 studs | #123A78 / #0A1A3D | 0.52 | 0.4, 0.65, 0.9 | Saturation −0.15, Contrast −0.03, Brightness −0.02 | Drop-offs, giant silhouettes, bioluminescence |

- A boundary moves 3 studs away from the side the camera is on, so zones don't flicker at the edges.
- `TintColor` scales every pixel, the player's shark and blood included, so its red stays at 0.4 or more. It also scales the fog, so the two darken together: judge the final on-screen colour on a phone screenshot, not the numbers.
- Fog lightness steps down by zone but never reaches black, so silhouettes still read. Fog must reach full density inside the streaming and fish render radii, or pop-in breaks the illusion.
- Marine snow: one ParticleEmitter in a 60 × 40 × 60 stud box that follows the camera, about 30 particles a second, 4–8 s life, 0.2-stud flakes in world space, so the shark's speed reads as parallax.
- Light shafts: a pool of 6 additive Beams (`LightEmission` 1, `LightInfluence` 0) on a ring around the camera, 55 studs long, wider at the bottom and fading out downward. All 6 in the sunlit zone, 3 in the middle zone, none deeper. SunRays can't do this: it needs a visible sun and is off at low graphics levels.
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

- 2026-10-30 — Added depth zones (fog and tint per zone, marine snow, light shafts) and corrected the skybox claim: the docs say only that Atmosphere's Density doesn't directly affect the sky — from the water research report.
- 2026-10-30 — Linked the surface mesh to the new [water](water.md) page — the surface design outgrew one list item.
- 2026-10-30 — Created with the planned design from the tech stack research.
