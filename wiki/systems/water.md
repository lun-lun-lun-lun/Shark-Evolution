---
title: Water
status: planned
code: []
decisions: [D8]
related: [rendering, shark-movement, animation, architecture, testing-and-performance]
last_verified: n/a (no code yet)
---

# Water

## Summary

There is no Terrain water ([D8](../decisions.md#d8-world-rendering)), so each client draws the sea surface itself: one skinned swell patch around the camera, framed by plain parts out to the haze, with one look from above and another from below, a slow swell moved by bones, and splashes made from pooled particles. The look copies Roblox Terrain water, matched against it in the bake-off. Its ripples work the way Terrain water's do, as a loop of normal-map frames, played by switching each part's material variant. The surface is half see-through, so players see fish and sharks under it. It is all client-side decoration driven by server time, so water costs the server nothing and sends nothing over the network. Water tiers scale the effects to the phone. Each ripple frame also has a colour map, so the ripples hold at the lowest graphics level, where Roblox drops normal maps; the evidence for baking is in the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md). Everything here beyond D8 is a proposal, and a bake-off on real phones decides whether D8 is revisited.

## Spec

### Ownership [proposed]

- Water is client-side visuals only. The server never reads swell, ripple or splash state.
- Gameplay (movement, server checks, splash triggers) treats the surface as the flat plane `y = SEA_LEVEL_Y`. The drawn surface stays within `SURFACE_MAX_OFFSET` of it, so what players see never visibly disagrees with gameplay.
- `swellOffset` is a pure function in `src/shared/`, so every client draws the same swell at the same server time, and Lune can test it. The surface, splashes, ripples and water tiers live in `src/client/`.

### Surface [proposed]

- **Swell patch:** one skinned square, `PATCH_SIZE` across, with a 13 × 13 grid of bones `BONE_SPACING` apart, at `SEA_LEVEL_Y`. It steps with the camera in whole `FLIPBOOK_STUDS`, so its centre is never more than half a step from the camera, and it reaches past `SWELL_ZERO_RADIUS` in every direction. Studio's importer took its 170 joints (2026-10-30).
- **Frame:** six plain parts around the patch, at sea level, out to `WATER_EXTENT` from it: two halves west, two halves east, then south and north, none longer than Roblox's 2048-stud part limit. They step with the patch.
- **Why one patch:** changing a skinned mesh's material is expensive, and the ripple frames change material 16 times a second. With the fourth round's 5 × 5 grid of skinned tiles, the render frame that switched them ran 3–5 ms slower in Studio, while one skinned tile or the plain parts cost nothing measurable. One patch keeps the swell and leaves one skinned mesh to switch.
- **Ripple alignment:** a variant maps onto a part, plain or skinned, from the part's corner, not in world space: two parts of different sizes showed the same pattern starting from their own corners (Studio, 2026-10-30). So every corner sits on the `FLIPBOOK_STUDS` grid: the patch's centre steps on it, and `PATCH_SIZE / 2` and `WATER_EXTENT` are multiples of it. The ripples then stay put in the world, seamless across all the parts.
- All parts are anchored, with CanCollide, CanTouch, CanQuery and CastShadow off. The patch and frame move in one `workspace:BulkMoveTo` call when the patch steps; the depth sheets move in a second call.
- From above, the frame takes the top's look; from below, the underside's. The frame parts switch material, colour and transparency when the camera crosses the surface, so one set of parts serves both sides.

### Look [proposed]

The target is Roblox Terrain water's look, compared in the bake-off stills from the same route (PC, 2026-10-30).

- **How Terrain water draws its ripples:** a loop of 24 normal-map frames that ship with the client (`normal_01`–`normal_25.dds` under `PlatformContent/pc/textures/water`; the 25th repeats the first), 256 × 256 pixels each. At the default `WaterWaveSpeed` of 10 the loop takes 2.0 s, and the ripples' main wavelength is about 6 studs (both measured from a top-down recording of Terrain water in Studio, 2026-10-30). A MaterialVariant can't load those `rbxasset://` files ("textures being unavailable"), so the mesh plays frames of its own.
- **Ripple frames:** `FLIPBOOK_FRAMES` frames, 256 × 256, from `tools/make_flipbook.py`: an ocean height field (a Phillips spectrum, the usual FFT-ocean model) made choppy by sideways displacement, so crests come out sharp. Every wave makes whole cycles across the tile and over the loop, so the frames tile and loop with no seam. They match Terrain water's frames on two counts:
  - Steepness: median slope 0.32, as Terrain water's; the 90th percentile is 0.64 against its 0.77.
  - Motion: the frames decorrelate over the loop as Terrain water's do. The correlation after 1/24, 3/24, 6/24 and 12/24 of the loop is 0.91, 0.51, 0.03 and −0.54, against 0.87, 0.43, 0.04 and −0.42.
  - Terrain water's frames measure a lot of fine detail, but it comes from thin, sharp crest lines and texture compression. Fine noise in its place looked like gravel, so the generator keeps broad waves and sharpens their crests instead.
- **Playing the loop:** each frame is a MaterialVariant in `MaterialService.WaterFlipbook`, in two sets: tops (base material `FLIPBOOK_TOP_MATERIAL`) and undersides (`FLIPBOOK_UNDER_MATERIAL`). At each frame step the client sets `MaterialVariant` on what the camera can see: the patch's top or its underside, and the six frame parts. The hidden side of the patch catches up when the camera crosses. The frames repeat every `FLIPBOOK_STUDS`, which makes their broad waves about 11 studs long and matched Terrain water's ripple size side by side in Studio better than 18 studs did. They play at `FLIPBOOK_HZ`, a 2-second loop. Nothing else in the game may use those two materials. Checked in Studio (2026-10-30):
  - A part's `MaterialVariant` takes effect immediately, on skinned MeshParts too. So does `MaterialService:SetBaseMaterialOverride`, which switches every part of a base material at once; on the old tile grid it cost the same as setting each part.
  - Variants may sit in a folder inside MaterialService.
  - A variant maps onto the flat patch mesh by `StudsPerTile` from the part's corner, as on a plain part.
  - A LocalScript may set a variant's `StudsPerTile`, `EmissiveStrength` and `EmissiveTint` [engine] (Roblox API dump), so the client sets them from `WaterConfig`. Its texture maps can only be set in Studio or through Rojo.
- **The patch** is two skinned meshes that share one skeleton: WaterTop (up-facing faces, the view from above) and WaterBottom (down-facing faces, the view from below). One set of bones moves both, at two draw calls. The asset, from `tools/make_tile.py`, carries no textures.
- **From above:** `TOP_COLOUR` with roughness 0.02. The normal frames give the sun's glitter path and the sky reflection, which move as the frames play.
- **The lowest graphics level** drops normal maps, which left the surface flat blue (Graphics Quality 1, 2026-10-30). So each top frame also has a colour map: a grey multiplier of `COLOUR_BASE` 0.8 with light streaks up to 1 along the frame's crests, softened by a 1.6-pixel blur. That is how Terrain water reads at that level: light crest streaks on blue. An earlier version shaded troughs dark instead and read as dark veins. The colour map averages 0.83, so `TOP_COLOUR` is that much brighter than the water should look.
- **From below:** `UNDERSIDE_COLOUR` with roughness 0.12, and no colour map, because Terrain water's underside is even at the lowest level. A down-facing face gets only ambient light, so a white glow mask, at `UNDERSIDE_GLOW` tinted `UNDERSIDE_GLOW_TINT`, gives most of its colour.
- **Reflectance:** set to 0.3 and 0.5, the fourth round's skinned tiles measured the same, so MeshParts appear to ignore it while plain parts don't. It stays 0 everywhere.
- **See-through:** the top is `SURFACE_TRANSPARENCY` see-through, so fish and sharks just under the surface show from above, as in Fisch. The underside is only `UNDERSIDE_TRANSPARENCY` see-through, because the sky behind it is far brighter than the water: at 0.3 the underside read almost white.
- **Depth sheet:** four opaque sheets of `DEPTH_SHEET_COLOUR`, `DEPTH_SHEET_DEPTH` studs below sea level, one per quarter around the patch, out to `WATER_EXTENT`. They show only while the camera is above the surface. They stand in for Terrain water's fade with depth, and they matter for two reasons:
  - Fog thickens with distance from the camera, not with depth under the surface, so without them the seabed and deep fish would show as if through air.
  - They set the colour seen through the surface, because the surface is half sheet.
  - Unlike Terrain water, the cut-off is hard: anything deeper than the sheet vanishes from above.
- **Tuning at run time:** part colours come from `WaterConfig`, and the client sets each variant's `StudsPerTile`, `EmissiveStrength` and `EmissiveTint` at start, so the look can be tuned, or changed per biome, without new textures.
- **Snell's window:** seen from below, the whole sky squeezes into a cone, so the surface shows a bright disc overhead. A Neon disc just under the deepest trough (`SEA_LEVEL_Y − SURFACE_MAX_OFFSET − 0.6`) follows the camera, radius `SNELL_WINDOW_FACTOR` × depth, capped at `SNELL_WINDOW_MAX_RADIUS`. It shows only below `SNELL_WINDOW_MIN_DEPTH`; Terrain water draws its own.
- Roblox has no custom shaders, so the surface can't refract, and shallow water can't fade into the seabed. Two refraction routes failed in Studio (2026-10-30): Glass can't be a MaterialVariant's base material ("not currently supported"), and Glass on the tile mesh, with its SurfaceAppearance, showed no distortion of a checkerboard below. Roblox's Glass refraction needs high graphics levels and isn't supported on phones anyway [engine] ([Materials](https://create.roblox.com/docs/parts/materials)).
- Decals now take normal maps and a script-settable `UVOffset` [engine] (Roblox API dump), which could scroll ripples with no frame swaps. But each such decal redraws the whole face it sits on: in one DevForum test, 40 on a part dropped a GTX 1050 Ti to 20 fps ([DevForum](https://devforum.roblox.com/t/decal-uvoffset-uvscale-causes-significant-performance-impact/4802916)). So the flipbook uses material swaps instead.
- Transparency costs more on phones than anything opaque [engine] ([Android materials guidance](https://developer.android.com/games/optimize/materials)), and the surface can cover half the screen. The bake-off must measure the see-through surface on phones.

### Swell [proposed]

`swellOffset(x, z, t) = Σ A × sin(2π / L × (D · (x, z) − C × t) + φ)`, in studs above `SEA_LEVEL_Y`, summed over the waves below, where `t` is server time. Use plain numbers rather than Vector3: Vector3 components are single-precision, too coarse for server time (about 1.7 × 10⁹ s).

| Wave | A (amplitude) | L (wavelength) | C (speed) | D (direction, x z) | φ (phase) |
|---|---|---|---|---|---|
| 1 | 1.2 studs | 131 studs | 12 studs/s | (1, 0) | 0 rad |
| 2 | 0.6 studs | 89 studs | 9 studs/s | (0.6, 0.8) | 2.1 rad |
| 3 | 0.3 studs | 67 studs | 7 studs/s | (−0.8, 0.6) | 4.2 rad |

- Every wavelength is at least 4 × `BONE_SPACING`, so the bones can draw it. The speeds are about 2.5× slower than deep-water dispersion (c = √(gλ/2π), taking 1 stud ≈ 0.28 m) on purpose: a heavy, calm swell.
- Bones within `SWELL_ZERO_RADIUS` of the camera, at horizontal distance `r` from it, get `Bone.Transform = CFrame.new(up × offset) · rest⁻¹ · tilt · rest`, where `offset = clamp(fade(r) × (swellOffset + ripples), −SURFACE_MAX_OFFSET, SURFACE_MAX_OFFSET)`, `up` is world up in the bone's space, and `rest` is the bone's rest rotation. `tilt` turns world up onto the swell's normal (−∂h/∂x, 1, −∂h/∂z), using the analytic slope scaled by `fade`: moving bones only up and down leaves the surface lit as if flat. `fade` is 1 up to `SWELL_FULL_RADIUS`, 0 from `SWELL_ZERO_RADIUS`, and a smoothstep between. Ripples exist only at tier 2 and don't tilt.
- Updates go round-robin over the patch's bones: each frame writes one slice (a third of the bones at tier 1, half at tier 2), so the per-frame cost is steady. When the patch steps, every bone sits over a new point of the sea, so that frame writes all of them and the drawn swell doesn't jump.
- Bones beyond `SWELL_ZERO_RADIUS` stay flat; a bone is only written when its height changes by more than 0.003 studs.
- When the camera is deeper below `SEA_LEVEL_Y` than the fog distance, the surface can't be seen: stop bone updates and hide the surface until the camera rises back within range.

### Crossing the surface [proposed]

- Each frame, compare the camera's height with the drawn surface at the camera: `SEA_LEVEL_Y + swellOffset(camera x, camera z, t)` at tiers 1–2, or `SEA_LEVEL_Y` at tier 0. Ripples are ignored.
- Switch to the underwater look when the camera is more than `CROSSING_HYSTERESIS` below that height, and back when it is more than `CROSSING_HYSTERESIS` above, so a camera skimming the surface doesn't flicker.
- The underwater look is the depth zones on the [rendering](rendering.md#depth-zones-proposed) page. The switch across the surface is instant; changes between depth zones tween over 1 s. The above-water look isn't designed yet.
- The same crossing switches the frame parts between the top's look and the underside's, and puts the current ripple frame on the side of the patch that has come into view.
- Crossing either way pulses a BlurEffect from size 6 to 0 over 0.3 s. A blur held for as long as the camera is underwater would hurt readability.
- Going under also plays a bubble burst from the splash pool in front of the camera.

### Splashes and wakes [proposed]

- **Detection:** at 30 Hz, for the client's own shark and every shark within the fog distance of the camera. It uses root positions the client already has: its own physics, and engine replication for the rest. No remote events, so network quality doesn't affect splashes.
- **Probes:** each shark has probes along its body at `SPLASH_PROBES` (fractions of half its length: snout, middle, tail). Each probe has its own side (above or below `SEA_LEVEL_Y`), which flips only when the probe is more than `CROSSING_HYSTERESIS` past the plane, and its own cooldown. A long shark re-entering therefore throws a run of splashes along its body.
- **Trigger:** a flip makes a splash if the probe's vertical speed (height change since the last check ÷ time) is at least `SPLASH_MIN_SPEED`, and that probe's last splash was at least `SPLASH_COOLDOWN` ago.
- **Position:** where the probe's path crossed the plane, interpolated between its last two checks. A boosting shark moves about 5 studs between 30 Hz checks.
- **Strength:** `s = clamp(|vertical speed| / SPLASH_FULL_SPEED, 0, 1)`, picking one of three preallocated size and speed curves (small, medium, large), so a splash allocates nothing.
- **Pool:** `SPLASH_POOL` rigs. Each rig is one Attachment with six ParticleEmitters, all with `Rate = 0`. A probe's splash takes a free rig (or the oldest one), moves it, and calls `Emit`. Counts are a probe's share (`share` = 1 ÷ the number of probes) of one whole splash, so a full-body re-entry adds up to one splash's budget:

  | Layer | What it is | Particles |
  |---|---|---|
  | Core | A short bright burst at the impact, 0.35–0.5 s | 1 |
  | Droplets | Stretched along their flight (`VelocityParallel`, `Squash` 1.5), falling under gravity | `max(1, round((2 + 8 × s) × share))` |
  | Mist | Large, faint, slow sprites that give the splash volume | `max(1, round((1 + 2 × s) × share))` |
  | Ring | One flat particle that grows and fades on the water over 1.5 s | 1 |
  | Foam | Flat patches that linger `SPLASH_FOAM_LIFETIME` ± 1 s, fading by spreading and thinning | `max(1, round((1 + 3 × s) × share))` |
  | Bubbles | Pushed down, then rising; downward crossings only | `max(1, round((1 + 5 × s) × share))` |

- **Flat particles:** the Ring and Foam layers use `Orientation = VelocityPerpendicular` [engine] ([ParticleOrientation](https://create.roblox.com/docs/reference/engine/enums/ParticleOrientation)) with a tiny upward speed, so they lie flat on the water.
- **Particle budget:** about 25 particles per full splash. Keep particles few, large and short-lived, because overlapping transparent particles are what slows phones down. On mobile one emitter emits at most 100 particles per second [engine] ([particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)); whether that limits `Emit` bursts is undocumented.
- **Wake:** two Trails at the drawn surface over the shark, textured with soft, ragged alpha (an untextured Trail draws as a solid strip): a wide, faint outer Trail (`WAKE_OUTER_HALF_WIDTH` each side, 1.6 s, widening to 1.8×) and a narrow, brighter inner one (`WAKE_INNER_HALF_WIDTH`, 0.7 s, narrowing to 0.5×). Flat foam particles drop every `WAKE_FOAM_SPACING` studs travelled, at most 4 a frame, so the wake's density doesn't change with speed. The wake runs while the shark is less than `WAKE_DEPTH` below `SEA_LEVEL_Y` and faster than `WAKE_MIN_SPEED`, for every shark near the camera.

### Ripples (tier 2) [proposed]

- A splash with `s ≥ RIPPLE_MIN_STRENGTH` also starts a ripple centred on the splash. At most `MAX_RIPPLES` exist at once; a new ripple replaces the weakest.
- At horizontal distance `r` from the centre and `τ` seconds after the splash, a ripple adds `RIPPLE_AMPLITUDE × s × exp(−τ / RIPPLE_DECAY) × sin(2π × (r − RIPPLE_SPEED × τ) / RIPPLE_WAVELENGTH)` where `r ≤ RIPPLE_SPEED × τ`, and 0 beyond its front.
- A ripple ends when `τ ≥ RIPPLE_LIFETIME`.
- At this bone spacing, only big splashes near the camera show; small splashes rely on the splash ring.

### Water tiers [proposed]

| Tier | Swell | Ripples | Ripple frames | Splashes, wakes, see-through |
|---|---|---|---|---|
| 0 | Off, bones flat | Off | 16 Hz | On |
| 1 | Tilted; a third of the lattice points per frame (each about 20 Hz at 60 FPS) | Off | 16 Hz | On |
| 2 | Tilted; half of the lattice points per frame (each about 30 Hz at 60 FPS) | On | 16 Hz | On |

The ripple frames cost three calls per step at every tier, so they don't scale down; `FLIPBOOK_HZ` is per tier in case phones show otherwise. The baked fallback slides the lattice at `DRIFT_HZ` instead: 10 Hz, 15 Hz and every frame.

- Every client starts at tier 1.
- Frame time is the time between consecutive Heartbeat steps, kept in a preallocated ring buffer of `TIER_WINDOW` frames. At the end of each window, take its p95.
- Two windows in a row above `TIER_DOWN_MS`: drop one tier. Six windows in a row below `TIER_UP_MS`: rise one tier. After two drops in a session, never rise again, so the tier can't oscillate.
- Dropping to tier 0 flattens the bones over the next few frames, one slice at a time.

### Constants [proposed]

These are proposed names, for a `WaterConfig` module.

| Constant | Value | Meaning |
|---|---|---|
| `SEA_LEVEL_Y` | set with the map | Gameplay's flat surface |
| `SURFACE_MAX_OFFSET` | 4 studs | Clamp on the drawn surface (swell plus ripples) |
| `SWELL_MAX_AMPLITUDE` | 3 studs | Cap on the sum of the swell amplitudes |
| `PATCH_SIZE` | 192 studs | Swell patch width; `PATCH_SIZE / 2 − FLIPBOOK_STUDS / 2` must reach past `SWELL_ZERO_RADIUS` |
| `BONE_SPACING` | 16 studs | Bone grid spacing (13 × 13 bones on the patch) |
| `WATER_EXTENT` | 1344 studs | How far the frame and depth sheets reach from the patch's centre |
| `FLIPBOOK_FRAMES` | 32 | Ripple frames in the loop |
| `FLIPBOOK_HZ` | 16, 16, 16 | Frame steps per second at water tiers 0, 1 and 2: a 2-second loop |
| `FLIPBOOK_STUDS` | 32 studs | Ripple frame repeat and the patch's step; divides `PATCH_SIZE / 2` and `WATER_EXTENT` |
| `FLIPBOOK_TOP_MATERIAL`, `FLIPBOOK_UNDER_MATERIAL` | Salt, Pebble | Base materials reserved for the two frame sets |
| `SURFACE_TRANSPARENCY` | 0.5 | How see-through the surface is from above |
| `UNDERSIDE_TRANSPARENCY` | 0.15 | How see-through the surface is from below |
| `DEPTH_SHEET_DEPTH` | 28 studs | Depth of the opaque sheets under the surface |
| `DEPTH_SHEET_COLOUR` | (50, 92, 128) | Colour of the depth sheets |
| `TOP_COLOUR` | (67, 154, 248) | Top colour, before the colour map darkens it by 0.83 on average |
| `TOP_GLOW`, `TOP_GLOW_TINT` | 0, (120, 180, 230) | Variant `EmissiveStrength` and `EmissiveTint` on the tops |
| `UNDERSIDE_COLOUR` | (60, 120, 180) | Underside colour |
| `UNDERSIDE_GLOW`, `UNDERSIDE_GLOW_TINT` | 0.25, (120, 180, 225) | The same on the undersides |
| `SWELL_FULL_RADIUS` | 40 studs | Full swell inside this distance from the camera |
| `SWELL_ZERO_RADIUS` | 72 studs | No swell beyond this; about 64 lattice points lie inside |
| `HIDE_DEPTH` | 160 studs | The fog distance; deeper than this below sea level, the surface is hidden |
| `CROSSING_HYSTERESIS` | 0.5 studs | How far past the surface before a side flips |
| `SPLASH_MIN_SPEED` | 8 studs/s | Slowest vertical speed that splashes |
| `SPLASH_FULL_SPEED` | 60 studs/s | Vertical speed of a full-strength splash |
| `SPLASH_COOLDOWN` | 0.3 s | Shortest time between one shark's splashes |
| `SPLASH_POOL` | 9 | Splash rigs: three sharks' worth of probes at once |
| `SPLASH_PROBES` | 0.8, 0, −0.8 | Probe positions along the body, as fractions of half its length |
| `SPLASH_FOAM_LIFETIME` | 4 s | How long splash foam lingers (± 1 s) |
| `WAKE_DEPTH` | 4 studs | Deepest root that leaves a wake |
| `WAKE_MIN_SPEED` | 10 studs/s | Slowest shark that leaves a wake |
| `WAKE_OUTER_HALF_WIDTH` | 2.6 studs | Half the width of the faint outer wake |
| `WAKE_INNER_HALF_WIDTH` | 0.8 studs | Half the width of the bright inner wake |
| `WAKE_FOAM_SPACING` | 3 studs | Distance travelled per wake foam particle |
| `SNELL_WINDOW_FACTOR` | 1.13 | Window radius per stud of depth: tan of water's 48.6° critical angle |
| `SNELL_WINDOW_MIN_DEPTH` | 6 studs | Shallowest camera depth that shows the window |
| `SNELL_WINDOW_MAX_RADIUS` | 150 studs | Largest window radius |
| `RIPPLE_MIN_STRENGTH` | 0.5 | Weakest splash that starts a ripple |
| `MAX_RIPPLES` | 4 | Ripples alive at once |
| `RIPPLE_AMPLITUDE` | 1.5 studs | Ripple height at `s = 1` and `τ = 0` |
| `RIPPLE_WAVELENGTH` | 64 studs | At least 4 × `BONE_SPACING` |
| `RIPPLE_SPEED` | 24 studs/s | Speed of the ripple front |
| `RIPPLE_DECAY` | 1 s | Time for a ripple to fade to 37% |
| `RIPPLE_LIFETIME` | 3 s | Time until a ripple is removed |
| `TIER_WINDOW` | 300 frames | Frame-time window |
| `TIER_DOWN_MS` | 33.3 ms | A window p95 above this counts towards a drop |
| `TIER_UP_MS` | 22 ms | A window p95 below this counts towards a rise |

## Terrain water bake-off

A side-by-side test on real phones. It replaces forum numbers with our own and decides whether [D8](../decisions.md#d8-world-rendering) stands. Forum tests put bone updates at about 0.4–1 ms per 200 bones per frame on PC ([2021 thread](https://devforum.roblox.com/t/1159345), [research notes](../../research_notes/Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md)). Nobody has published phone numbers for either kind of water.

**Prototype:** [prototypes/water-bakeoff](../../prototypes/water-bakeoff/README.md) implements every variant, the route, the per-leg logging and a screen recorder. The first round added a variant M1s, tier 1 with the drift off, which showed the drift's cost and led to the drift running at tier 2 only; the second round dropped M1s. The fourth round replaced the drift with the ripple frames. So far it has run on a PC in Studio only (see [Measurements](testing-and-performance.md#measurements)); the phone runs below are still to do. In Studio, a playtest renders at the in-game Graphics Quality setting, not at Studio's `Rendering.QualityLevel` or `EditQualityLevel`, and scripts can't change it. Studio's 3D Importer uploads meshes and textures as assets on the account even with Upload to Roblox off, and it puts a glTF material that has only a colour texture into `MeshPart.TextureID` rather than a SurfaceAppearance. For a few minutes after each import, the new textures fail to load while they are processed and moderated; the log says "being generated" or "pending moderation" (seen 2026-10-30).

**Where:** in the first-milestone test place ([D13](../decisions.md#d13-performance-budgets-and-first-milestone)), once it has its fish and sharks, so the numbers include the rest of the client's load. The look and streaming checks can run earlier in a bare place. The test place is the only place allowed Terrain water, and it never ships.

**Variants**, switched by one setting, with everything else identical:

| Variant | Water |
|---|---|
| Off | No surface at all (the baseline) |
| M0, M1, M2 | Mesh water at water tiers 0, 1 and 2 |
| M2 sweep | Tier 2 with `SWELL_ZERO_RADIUS` at 56, 72 and 90 studs (about 38, 64 and 100 lattice points) |
| T | Terrain water filled from the seabed to `SEA_LEVEL_Y`, with default wave settings and the same particle splashes |

Not tested: a thin layer of Terrain water over a dry ocean. Terrain thinner than 16 voxels can vanish under small streaming radii ([rendering](rendering.md#water-decided)), and the workaround for a May 2026 water rendering bug was thicker water.

**Route:** a scripted camera and an anchored stand-in shark moved by CFrame, so every variant follows exactly the same path. Buoyancy is tested separately (see Tests). Each lap:

1. Deep cruise, camera 100+ studs below the surface: 60 s.
2. Surface skim, camera 2–6 studs below the surface, looking up and around: 60 s.
3. Breach loop, crossing the surface every 4 s: 60 s.
4. Above water, camera 10 studs up, panning across the water towards the sun: 60 s.
5. Boost run, a straight line near the surface at 160 studs/s for 60 s and back, crossing streaming radii.

Repeat laps for at least 10 minutes per run, because phones slow down as they heat up. Do three runs per variant per device, on the D13 baseline phones (a 2–3 GB Android and an older iPhone), with a PC run as a reference.

**Logged per leg** by a LocalScript into preallocated buffers:

- Frame time p95 and p99.
- The water code's own time per frame (`os.clock()` around the water update), p95.
- Peak memory: `Stats:GetTotalMemoryUsageMb()`, and `Stats:GetMemoryUsageMbForTag()` for `TerrainVoxels`, `GraphicsTerrain`, `GraphicsMeshParts` and `GraphicsParticles` [engine] ([Stats](https://create.roblox.com/docs/reference/engine/classes/Stats), [DeveloperMemoryTag](https://create.roblox.com/docs/reference/engine/enums/DeveloperMemoryTag)).
- Draw calls and GPU time: `Stats.SceneDrawcallCount` and `Stats.RenderGPUFrameTime` if a LocalScript can read them on a phone; otherwise the MicroProfiler ([testing-and-performance](testing-and-performance.md#device-profiling)).
- Variant T only: every second, read the client's voxels in a 64-stud box at sea level around the camera (`Terrain:ReadVoxels`), and count cells that should be water but aren't. In Studio runs, also capture the screen every 5 s to catch water that is present but drawn wrong.

**Passes if** [target]:

- The water code's p95 is at most 0.5 ms at tier 1 on the baseline phones, and at most 1 ms at tier 2 on any phone that reaches it.
- Frame-time p95 is at most 1 ms above Off's in every leg.
- Water adds at most 30 MB of client memory over Off.
- Variant T also has no missing-water readings and no misdrawn screenshots in 20 boost runs: 10 in Studio under the "Bad Connection (3G)" preset, and 10 on a phone over cellular.

**Then:**

- Record every run as a row in [Measurements](testing-and-performance.md#measurements).
- If the mesh passes and Terrain water doesn't, D8 stands.
- If Terrain water passes everything and looks clearly better in screenshots from the same route, update D8 first (status, date, reason). Then revisit [shark-movement](shark-movement.md) before switching: buoyancy changes the force model, and SwimController becomes an option.
- If no mesh tier passes on a baseline phone, remove tiers for that class of phone (for example, tier 0 only) and measure again.

## Invariants

- The server never reads swell, ripple or splash state; gameplay uses the flat `SEA_LEVEL_Y`.
- Splashes, wakes and ripples send no remote events.
- The swell amplitudes sum to at most `SWELL_MAX_AMPLITUDE`, and the drawn surface never moves more than `SURFACE_MAX_OFFSET` from sea level.
- Every swell and ripple wavelength is at least 4 × `BONE_SPACING`, so the bone grid can draw it.
- The drawn swell never jumps: when the patch steps, every bone is rewritten in the same frame.
- Every water part's corner sits on the `FLIPBOOK_STUDS` grid, so the ripples line up across parts.
- Only one skinned mesh changes material per frame step.
- Nothing but the water is made of the two flipbook base materials.
- Water code allocates nothing per frame or per splash: preallocated buffers, frame names, size curves and pooled rigs.
- No Terrain water outside the bake-off test place ([D8](../decisions.md#d8-world-rendering)).

## Tests

None yet. Planned:

- **Lune specs:**
  - `swellOffset` returns the same value for the same inputs, and stays within the summed amplitudes over a grid of points and times.
  - `WaterConfig` meets the amplitude and wavelength invariants.
  - A ripple is 0 beyond its front and after `RIPPLE_LIFETIME`.
  - The splash trigger fires once per crossing, and never for slow crossings, inside the hysteresis or during the cooldown.
  - The tier controller drops after two bad windows, rises after six good ones, and never rises after two drops.
  - The patch reaches past `SWELL_ZERO_RADIUS` from any camera position: `PATCH_SIZE / 2 − FLIPBOOK_STUDS / 2 ≥ SWELL_ZERO_RADIUS`.
  - The ripple frame for a time is always 1 to `FLIPBOOK_FRAMES`, steps once per `1 / FLIPBOOK_HZ`, and wraps from the last frame to the first.
  - `FLIPBOOK_STUDS` divides `PATCH_SIZE / 2` and `WATER_EXTENT`, and no frame part passes 2048 studs.
- **Jest Roblox** (no physics): writing `Bone.Transform` on the patch moves the bone's world position by the expected height, and the splash pool creates no Instances after warm-up.
- **rodeo** (play mode):
  - Crossing the surface switches the look once per crossing.
  - In the bake-off place, check Terrain water's buoyancy on a shark assembly here, because Open Cloud Luau Execution has no physics ([testing-and-performance](testing-and-performance.md#test-layers-decided)).
- **On phones:** the bake-off above.

## Open questions

- `SEA_LEVEL_Y`, and whether the map has shallow coasts (the map isn't designed). Fog can't fade a shallow seabed by depth, and the depth sheet only hides what is deeper than `DEPTH_SHEET_DEPTH`.
- What the see-through surface costs on phones. The patch and frame are transparent and can cover half the screen. Riptide GP's 2011 phone port was fill-rate bound for exactly that reason, a translucent water mesh over nearly half the screen ([interaction report](../../reports/Game%20water%20interaction%20references.md)).
- The wake's outer Trail widens to 1.8× through `WidthScale`, but Roblox documents `WidthScale` as 0 to 1. The prototype's `TextureMode` Stretch also slides the foam along with the shark, where Static would leave it where it was laid ([interaction report](../../reports/Game%20water%20interaction%20references.md)). Untested which of these Roblox honours.
- The depth sheet's hard cut-off: from above, a shark diving past `DEPTH_SHEET_DEPTH` vanishes at once, where Terrain water fades it out. A second, half see-through sheet at about 12 studs would make a two-step fade, for one more transparent layer.
- How splash particles sort against the see-through surface. Roblox sorts transparent objects one object at a time, so particles near the surface may pop in front of it or vanish behind it.
- The above-water look: fog, Atmosphere, lighting and skybox above the surface. The [rendering](rendering.md) page only covers underwater.
- Breaching: what a shark does above sea level belongs to [shark-movement](shark-movement.md). Splashes assume sharks can cross the surface.
- How splash size grows with shark size (growth isn't designed).
- Whether one skinned patch switching its material 16 times a second is also free on phones. On a PC in Studio it was (fifth round, 2026-10-30): frame p95 matched having no water. The fourth round's grid of 25 skinned tiles made each switching frame 3–5 ms slower, and these tests found why (tier 0, Studio, 2026-10-30):
  - Setting each part's `MaterialVariant` instead of the base material override cost the same.
  - Switching only the eight plain far-frame parts cost nothing measurable, and neither did one skinned tile.
  - All 25 skinned tops cost as much as all 50 tops and undersides.
  - Spreading the switches over render frames, five tiles a frame, made the median frame 7.0 ms instead of 5.0: the cost is mostly per frame in which several skinned meshes change.
- Whether phones on low graphics levels behave like Studio's level 1: normal maps dropped, colour maps kept.
- Whether tilting bones to the slope visibly changes the lighting, and what it costs on a phone. Skinning normally tilts normals only through bone rotation, but Roblox doesn't document its skinning.
- The colour map's crest streaks can't fade with the viewing angle, as reflections do, and on mid and high levels they add to the real glints. At level 1 they read fainter than Terrain water's ripples; a lower `COLOUR_BASE` needs a brighter `TOP_COLOUR` than a `Color3` allows, so stronger streaks would need the glow mask to lift the water instead. Untested.
- Whether the ripple frames' 32-stud repeat shows as a grid pattern far away, especially on phones that load lower-resolution textures.
- Whether the Neon Snell's-window disc reads as light from above or as a lamp, especially close under the surface.
- In Studio, a LocalScript could read `UserGameSettings.SavedQualityLevel` and the `Stats` memory tags. `SceneDrawcallCount`, `RenderCPUFrameTime` and `RenderGPUFrameTime` read as 4–5 and 0, so use the MicroProfiler for draw calls and GPU time. Phones are still to check.
- Bones per skinned mesh: Studio's importer accepted the patch's 170 joints, and all 169 bones mapped in play (2026-10-30); the cap is still undocumented. (The importer adds a third part, a Part named RootPart.)
- From below, Terrain water shows the sky refracted through a moving surface. The underside lets a little sky through, but it can't bend it. Decide whether that matters in a game played mostly underwater.
- How close the look got, measured in the fifth round's stills (PC, 2026-10-30). Near the camera from above, the mesh reads about (37, 114, 201) at Graphics Quality 10 and (31, 117, 197) at 1, against Terrain water's (41, 118, 195) and (27, 119, 195); towards the sun, (69, 132, 203) against (62, 129, 197). The ripples, the glitter path and their motion resemble Terrain water's. Gaps remain:
  - The far water is darker and more saturated than Terrain water's: about (68, 133, 199) against (112, 161, 197) in the upper water at level 10, and (53, 123, 193) against (113, 162, 198) at level 1. Terrain water reflects more sky at low angles.
  - Things a few studs under the surface stay visible at low angles, where Terrain water hides them: the island's underwater slope, a shark's body under its fin. Terrain water absorbs light along the view ray, which a flat depth sheet can't. An untested fix: replace the sheet with an opaque bowl around the camera, deep beneath it and rising towards the surface with distance (depth about L × h / √(r² + h²) for camera height h, distance r and a visibility length L), shaded lighter far out. It needs one more mesh asset.
  - From below at level 10, the underside is brighter and more streaked than Terrain water's: about (54, 130, 202) against (49, 113, 181) mid-screen.
  - At level 1, a thin pale strip shows at the horizon, where the water ends 1344 studs out and the sky shows through before the horizon. The fourth round's lighter band beyond the tile grid is gone now that the frame plays the same frames as the patch. A larger `WATER_EXTENT`, up to 2048 studs within the part size limit, would push the strip further out. Untested.
  - Skimming just under a swell crest, as in the boost leg, the camera sees the patch's underside overhead while the flat water beyond the swell lies below it, so a pale, above-water-looking band fills the lower view. It has been there since the third round. Terrain water has a real volume, so it shows dark water instead.
- Caustics in shallow zones (two scrolled Textures on nearby seabed tiles, as the research notes suggest) aren't designed.
- The reported mobile particle cap (an open question on the [rendering](rendering.md) page) limits the splash budget.

## History

- 2026-10-30 — Replaced the 5 × 5 grid of skinned tiles with one 192-stud skinned swell patch that steps with the camera, framed by six plain parts, because switching the ripple frames on 25 skinned tiles made each switching frame 3–5 ms slower in Studio while plain parts and one skinned mesh cost nothing measurable.
  - Found that a variant maps from each part's corner, so the patch and frame step in whole `FLIPBOOK_STUDS` to keep the ripples put in the world.
  - Frames are set per part, only on the side of the patch the camera can see, and the frame parts swap between the top's and the underside's look when the camera crosses the surface.
  - The far frame's own frames and the baked fallback look and drift are gone.
  - Recorded the fifth bake-off round. Frame p95 now matches having no water, 6.0–7.0 ms at Graphics Quality 10 against 9.2–10.0 in the fourth round, and draw calls fell from 111 to 20.
- 2026-10-30 — Replaced the static baked texture and the sliding lattice with Terrain water's own technique, a loop of normal-map frames, because the developer found the third round still far from Terrain water's realism and asked that the result be compared with Terrain water.
  - Found that Terrain water's ripples are 24 normal-map frames shipped with the client, looping every 2 seconds. Matched our own 32 generated frames to their steepness and motion.
  - The frames play by switching material overrides, the tiles no longer slide, and the far frame plays them too, so the glitter runs to the horizon.
  - Each top frame has a colour map of light crest streaks, because the lowest graphics level drops normal maps and left the surface flat.
  - The far frame has its own frames without the colour map, and Reflectance is 0, because the tiles ignore it.
  - Recorded the fourth bake-off round. The look moved much closer to Terrain water's, and the water's script time fell, but the frame switch costs a 3–5 ms render spike on the skinned tiles (see Open questions).
  - The old look stays as the fallback when the frames are missing.
- 2026-10-30 — Changed the look to copy Roblox Terrain water and made the surface half see-through, because the developer asked for Terrain water's look on the mesh, and for a surface players can see through from above, as in Fisch. This replaces the opaque surface, swirling streaks and light web of the second round.
  - The chop, crests, troughs and colours were matched to Terrain water in the bake-off stills, and the textures now repeat every 64 studs at 1024 pixels.
  - The underside lets 15% of the sky through.
  - Opaque depth sheets 28 studs down stand in for Terrain water's fade with depth.
  - The far frame became see-through over its own sheets, because an opaque one left a visible edge.
  - The drift steps at 10 and 15 Hz on tiers 0 and 1 instead of being off, which costs about 0.2 ms of water code p95 on a PC.
  - SurfaceAppearance tint and glow are set at run time.
- 2026-10-30 — Folded in the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md): the look from above is baked into colour and emissive so it survives graphics level 1, the surface is opaque, the drift runs at tier 2 only, the swell has irregular wavelengths and tilted bones, splashes have six layers and three body probes placed where the path crossed the surface, the wake is two soft Trails plus foam by distance, and a Snell's-window disc shows from below — because the report found these carry the look on the phones that matter, and the first bake-off showed the wake as a solid strip and the drift as the main cost.
- 2026-10-30 — Built the bake-off prototype and ran it in Studio on a PC at Graphics Quality 10 and 1. Changed the Look to two meshes per tile and a light-web underside, because a uniform glow hid the ripples from below. Added M1s and the far frame. Recorded the measurements, and the open questions they raised: the drift is most of the script cost, and at quality 1 the mesh loses its glint while Terrain water keeps its look.
- 2026-10-30 — Created as a proposal: surface tiles, swell, splashes, water tiers and a Terrain water bake-off — to check whether a glossy, glittering surface with waves and splashes can run on low-end phones, and whether Terrain water could do it instead.
