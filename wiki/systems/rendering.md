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
- Marine snow: one ParticleEmitter in a 60 × 40 × 60 stud box that follows the camera, about 30 particles a second, 4–8 s life, 0.2-stud flakes in world space, so the shark's speed reads as parallax. The box follows in 4-stud steps rather than every frame. Its flakes spawn anywhere in it, so a step shifts where they spawn by at most 3% of the box. Moving a part costs about 5 µs in a running game on a PC (Studio, 2026-10-31).
- Drifting bubbles: one ParticleEmitter in a 70 × 24 × 70 stud box around the camera, 10 bubbles a second rising 1.2–2.2 studs/s for 4–6 s, near real bubbles' 0.2–0.3 m/s. The box's top stays at least 14 studs under sea level, so bubbles fade out before they could rise into the air. It follows the camera in the same 4-stud steps as the snow.
- Sun rays, shaped after Subnautica's shallows and underwater photos (2026-10-31): curtains of thin, soft shafts that start just under the surface, run along the sunlight and fade with depth. In perspective they meet at the sun above and at the point opposite it below.
  - Each is an additive Beam (`LightEmission` 1, `LightInfluence` 0, `FaceCamera`, 10 segments, `TextureSpeed` 0), textured as six thin shafts of different widths and strengths over a faint glow, unevenly spaced (evenly spaced ones read as the teeth of a comb), fading out towards both sides.
  - 25 of them, 60–110 studs long, 6–14 studs wide at the top and half as wide again at the bottom. Each fades in over its first tenth, the few studs under the surface where the waves bring light to a focus, then out with depth, and turns from white to blue on the way down.
  - Each hangs 0.6 studs under the drawn surface and follows it, swaying up to 1.2 studs across the sunlight. Its far end stays put, so the swell and the sway tilt it a little, as passing waves tilt real shafts.
  - **Direction:** the sunlight's refracted direction (Snell's law, water's index 1.33), so even a sun on the horizon lights the water at most 48.6° off vertical. The prototype's afternoon sun, 23° up, leans them 44°. The look moves the sun to the same direction under water (see [water](water.md#crossing-the-surface-proposed)), so shadows fall along the rays. The rays used to keep only 0.4 of the refracted lean, which made them meet 23° above the sun.
  - **Placement:** a jittered 5 × 5 grid over a square 64 studs either side of the camera, measured where each ray crosses the camera's depth. A ray that leaves the square wraps to its far side, and rays fade out between 34 and 58 studs, so they're gone before they wrap. They stay put in the world, so turning the camera moves none. The earlier rays were placed ahead of the camera and moved there again whenever they fell behind, fading in where the camera looked.
  - **Brightness:** `Brightness` 2.5 × the zone (1 sunlit, 0.55 middle, 0 deep) × the sun's height (0 once it sets) × a strength of 0.6–1 per ray × a slow waver between 0.6 and 1, like light through a moving surface, × the distance fade. A ray whose line passes within half its width plus 2 studs of the camera vanishes, fading over the next 10 studs, so the camera never swims through one or sees one end-on.
  - **Forward scattering:** water scatters light mostly forwards. A ray seen towards the sun is at full brightness, one seen across the sunlight at about a third, and one seen away from the sun at 0.15, judged by the view to a point 8 studs down the ray.
  - **Cost:** each frame updates a third of the rays, writing a top position and a brightness each. On a PC in Studio the underwater dressing as a whole (rays, window, sun's glow, snow and bubble boxes) took 0.03–0.07 ms median and 0.05–0.12 ms p95 per frame under water (2026-10-31). The parts that follow the camera (the window, the sun's glow and the two boxes) now move together in one `BulkMoveTo`. With the boxes' steps, its mean fell from 44–66 to 38–64 µs a frame in tier 1's underwater legs, and its p95 from 67–105 to 58–100 µs (four alternating runs, 2026-10-31).
- Snell's window: a Beam laid flat, textured as a bright disc with a wavy edge and added as light. It sits three quarters of the way from the camera up to the drawn surface, sized to the window's cone. It dims with depth by a factor of e every 80 studs, to about a quarter at 110 studs. It fades in over the 6 studs below `SNELL_WINDOW_MIN_DEPTH`. It replaced a Neon disc that showed as a hard white ellipse at the top of the screen and hid the sun (2026-10-31).
- The sun from under water: the opaque underside ([water](water.md#look-proposed)) hides the engine's sun. A glow stands in for it: a square Beam facing the camera, a bright core in a soft halo 20° across. It sits 1.5 studs under the drawn surface, where the refracted sunlight from the camera meets it, and dims with depth like the window. The window and the glow belong to the mesh surface; Terrain water draws its own.
- Findings (Studio, 2026-10-30/31):
  - A Beam's or Trail's texture runs along its length down the image (y), and across its width along x. The ray textures had their length along x, so the soft edge of the earlier rays ran along them instead of across, and they showed as hard-edged planks.
  - A Beam scrolls its texture along itself by default (`TextureSpeed` 1). It slid dark bands down every ray and broke up the window's disc.
  - Transparent things are sorted by distance, and the see-through underside counted as nearer than the rays beneath it, so it was drawn over them: the rays showed only below the horizon line until the underside was made opaque.
  - A single-segment beam drew nothing once its lower end passed behind the camera, as rays coming towards it do.
  - A Beam that doesn't face the camera spreads its width along its attachments' secondary axis, so turning that axis level lays it flat.
  - Added light barely shows on bright turquoise water, so the shafts' cores are nearly opaque and `Brightness` is 2.5. At Graphics Quality 1, with no HDR, the shafts near the camera come out white, but as shafts, not the planks of before.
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

### Vehicles, gear and giants [proposed]

Proposed on 2026-10-31 for the vehicles, gear and giants the user asked for (the user: "you can also edit the budgets if you want"). The stud-model skill's budget classes, by how many share a screen:

| Class | Triangles | Colour map | For |
|---|---|---|---|
| Projectile | 400 | 256² | Torpedoes, missiles, spears: dozens at once |
| Prop | 1,500 | 256² | Gear avatars wear or hold, mines, creatures seen by the dozen |
| Vehicle | 5,000 | 512² | Boats, subs, aircraft, mini-bosses: a few per server |
| Boss | 10,000 | 1,024² | Giants past XXL, big ships, planets: one or two in view |

- **Surfaces:** a model whose parts differ in material (steel, glass, rubber, wet skin) also gets a MetalnessMap and RoughnessMap on its SurfaceAppearance. Each map costs as much memory as the colour map, so only models that need them get them.
- **Glass:** a canopy, dome or lens that must show the avatar behind it is its own transparent Glass MeshPart, one extra draw call per vehicle. Other windows are painted.
- **Bosses:** a 1,024² map costs four times a 512² one, so the game must keep only one or two bosses loaded near a player at a time.
- **Retopo (2026-10-31):** the user asked for the heaviest models to be retopologised. 14 bosses had cut their stud plates to small shared tiles, and those cuts added triangles but no shape; with one tile two or three times as wide, their studs and outlines stay the same. The other four (Lyngbakr, Jormungandr, the planets and the stars) were simplified by hand: rings fitted to girth, fewer sides, flat-coloured props, and no faces that no pose shows. All 18 dropped from 6,188–9,970 triangles to 2,046–7,474, about 151,000 to 86,000 in all (−43%). A budget is a ceiling, not a target.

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

- 2026-10-31 — The 18 bosses retopologised at the user's request ("Try to 'retopo' the models", "the higher tris models i mean"): one bigger shared stud tile instead of several small ones on 14, hand simplification on four. They're 14–78% lighter, 43% in all, with the same look.
- 2026-10-31 — Budgets proposed for projectiles, props, vehicles and bosses, with metalness and roughness maps for models whose surfaces differ and a separate glass mesh for see-through canopies — the user: "think about materials and surfaces too"; "you can also edit the budgets if you want".
- 2026-10-31 — The marine snow and bubble boxes follow the camera in 4-stud steps, and the underwater parts that follow the camera move in one `BulkMoveTo`, because the developer asked for the water to be as optimized as possible while looking the same. The underwater dressing got about 5–15% cheaper per frame on a PC.
- 2026-10-31 — Rebuilt the sun rays after Subnautica's shallows and underwater photos, because the developer found them buggy: they were hard-edged white planks showing only below the horizon line, met above the sun, and moved whenever the camera turned. Now they are curtains of thin shafts from just under the surface along the refracted sun, fixed in the world, brighter seen towards the sun. The causes were textures drawn sideways (a Beam runs its texture down the image), a default texture scroll, and the see-through underside drawn over them. Snell's window became a soft disc of added light, and a glow stands in for the sun under the now-opaque underside.
- 2026-10-30 — Retuned the depth zones so colours stay vibrant underwater: a near-neutral tint with added saturation, turquoise-to-blue fog with Haze and Offset above 0, and a less blue ambient, because the developer found the old grade dyed everything blue and pointed to Hungry Shark World's look. Found the fog had never applied, because the look made a second Atmosphere, which Roblox ignored. Replaced the 6 plain light shafts with 16 textured sun rays along the refracted sun, and added drifting bubbles.
- 2026-10-30 — Added depth zones (fog and tint per zone, marine snow, light shafts) and corrected the skybox claim: the docs say only that Atmosphere's Density doesn't directly affect the sky — from the water research report.
- 2026-10-30 — Linked the surface mesh to the new [water](water.md) page — the surface design outgrew one list item.
- 2026-10-30 — Created with the planned design from the tech stack research.
