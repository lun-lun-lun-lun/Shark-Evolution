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

There is no Terrain water ([D8](../decisions.md#d8-world-rendering)), so each client draws the sea surface itself: a grid of skinned mesh tiles around the camera with one look from above and another from below, a slow swell moved by bones, and splashes made from pooled particles. It is all client-side decoration driven by server time, so water costs the server nothing and sends nothing over the network. Water tiers scale the effects to the phone. The look is designed at the lowest graphics level first, where Roblox drops normal maps and specular, and gains glints and ripples on stronger phones; the evidence is in the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md). Everything here beyond D8 is a proposal, and a bake-off on real phones decides whether D8 is revisited.

## Spec

### Ownership [proposed]

- Water is client-side visuals only. The server never reads swell, ripple or splash state.
- Gameplay (movement, server checks, splash triggers) treats the surface as the flat plane `y = SEA_LEVEL_Y`. The drawn surface stays within `SURFACE_MAX_OFFSET` of it, so what players see never visibly disagrees with gameplay.
- `swellOffset` is a pure function in `src/shared/`, so every client draws the same swell at the same server time, and Lune can test it. Tiles, splashes, ripples and water tiers live in `src/client/`.

### Surface tiles [proposed]

- The surface is a `TILE_GRID` × `TILE_GRID` grid of square tiles, `TILE_SIZE` across, at `SEA_LEVEL_Y`: the camera's lattice cell and two cells beyond it on every side. Its edge is always at least 256 studs from the camera, past the fog.
- Every tile is the same skinned plane asset with a 9 × 9 grid of bones, `BONE_SPACING` apart, including bones on the tile edges. Neighbouring tiles' edge bones therefore sit at the same world points.
- Tiles are anchored, with CanCollide, CanTouch, CanQuery and CastShadow off.
- At water tier 2 the lattice slides at `DRIFT` in server time, which makes the ripple normal map flow. At tiers 0 and 1 it stands still: in the first bake-off the drift was most of the water's script time. SurfaceAppearance has no UV offset or scroll property [engine] ([SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)), so moving the mesh is the only way to move its pattern. `TILE_STUDS` divides `TILE_SIZE`, so the pattern is seamless across tiles.
- A tile keeps its lattice cell until that cell leaves the grid; then it moves to the cell entering on the far side. The swell is zero out there, so moving a tile needs no bone writes, and bones never jump: they only slide with the lattice.
- Tiles move in one `workspace:BulkMoveTo` call: every frame while drifting, otherwise only when a tile changes cell.
- Beyond the grid, a frame of eight plain parts at sea level carries the water out to the haze. It is flat colour with no swell or normal map, so above water the glitter path stops at the grid's edge, about 256–370 studs from the camera.

### Look [proposed]

- Each tile is two skinned meshes that share one skeleton: WaterTop (up-facing faces, the view from above) and WaterBottom (down-facing faces, the view from below), each with its own SurfaceAppearance. One set of bones moves both, at two draw calls per tile. One mesh with two UV regions doesn't work: the ripple map repeats by UV wrapping, which would repeat the other region too.
- **From above, at every graphics level:** the look is baked into the colour map and emissive mask, because the lowest graphics level drops the normal map and specular (seen in Studio on a PC at Graphics Quality 1, 2026-10-30). The colour map is a mid blue near #1673C0 with crisp, swirling streak lines (#63B9EC, contour lines of a broad tileable field) and sparse white sparkle flecks (#F2FBFF); the emissive mask is 0.22 × the streaks plus the flecks, so they read without lighting.
- **From above, on mid and high graphics levels:** a ripple normal map that repeats every `TILE_STUDS` and roughness 0.12 add the sun's glittering path and the sky reflection on top.
- **From below:** pale, with a light web: thin bright lines where the ripple height crosses zero, in both the colour map and the emissive mask (`EmissiveMaskContent` [engine]). A down-facing face gets only ambient light, and in the prototype a uniform glow hid the ripples completely. Studio's 3D Importer turns a glTF emissive texture into the emissive mask and folds its colour into the colour map [engine] (importer note, 2026-10-30).
- **Snell's window:** seen from below, the whole sky squeezes into a cone, so the surface shows a bright disc overhead. A Neon disc just under the deepest trough (`SEA_LEVEL_Y − SURFACE_MAX_OFFSET − 0.6`) follows the camera, radius `SNELL_WINDOW_FACTOR` × depth, capped at `SNELL_WINDOW_MAX_RADIUS`. It shows only below `SNELL_WINDOW_MIN_DEPTH`; Terrain water draws its own.
- `Transparency` 0: opaque on every tier. Transparency costs more on phones than anything opaque [engine] ([Android materials guidance](https://developer.android.com/games/optimize/materials)), the surface can cover half the screen, and fog thickens with distance from the camera, not with depth under the surface, so a see-through surface would show submerged fish as if they were in air.
- Roblox has no custom shaders, so the surface can't refract, and shallow water can't fade into the seabed.

### Swell [proposed]

`swellOffset(x, z, t) = Σ A × sin(2π / L × (D · (x, z) − C × t) + φ)`, in studs above `SEA_LEVEL_Y`, summed over the waves below, where `t` is server time. Use plain numbers rather than Vector3: Vector3 components are single-precision, too coarse for server time (about 1.7 × 10⁹ s).

| Wave | A (amplitude) | L (wavelength) | C (speed) | D (direction, x z) | φ (phase) |
|---|---|---|---|---|---|
| 1 | 1.2 studs | 131 studs | 12 studs/s | (1, 0) | 0 rad |
| 2 | 0.6 studs | 89 studs | 9 studs/s | (0.6, 0.8) | 2.1 rad |
| 3 | 0.3 studs | 67 studs | 7 studs/s | (−0.8, 0.6) | 4.2 rad |

- No wavelength divides the 128-stud tile, so the swell never lines up with the tile lattice, and every wavelength is at least 4 × `BONE_SPACING`. The speeds are about 2.5× slower than deep-water dispersion (c = √(gλ/2π), taking 1 stud ≈ 0.28 m) on purpose: a heavy, calm swell.
- Bones within `SWELL_ZERO_RADIUS` of the camera, at horizontal distance `r` from it, get `Bone.Transform = CFrame.new(up × offset) · rest⁻¹ · tilt · rest`, where `offset = clamp(fade(r) × (swellOffset + ripples), −SURFACE_MAX_OFFSET, SURFACE_MAX_OFFSET)`, `up` is world up in the bone's space, and `rest` is the bone's rest rotation. `tilt` turns world up onto the swell's normal (−∂h/∂x, 1, −∂h/∂z), using the analytic slope scaled by `fade`: moving bones only up and down leaves the surface lit as if flat. `fade` is 1 up to `SWELL_FULL_RADIUS`, 0 from `SWELL_ZERO_RADIUS`, and a smoothstep between. Ripples exist only at tier 2 and don't tilt.
- Updates go round-robin over lattice points: each frame writes one slice (a third of the points at tier 1, half at tier 2), so the per-frame cost is steady and adds no p95 spikes. A point on a shared tile edge writes both tiles' bones in the same slice, so seams never open.
- A bone that leaves `SWELL_ZERO_RADIUS` gets one last write to flat. Bones outside the radius are not updated.
- When the camera is deeper below `SEA_LEVEL_Y` than the fog distance, the surface can't be seen: stop bone updates and hide the tiles until the camera rises back within range.

### Crossing the surface [proposed]

- Each frame, compare the camera's height with the drawn surface at the camera: `SEA_LEVEL_Y + swellOffset(camera x, camera z, t)` at tiers 1–2, or `SEA_LEVEL_Y` at tier 0. Ripples are ignored.
- Switch to the underwater look when the camera is more than `CROSSING_HYSTERESIS` below that height, and back when it is more than `CROSSING_HYSTERESIS` above, so a camera skimming the surface doesn't flicker.
- The underwater look is the depth zones on the [rendering](rendering.md#depth-zones-proposed) page. The switch across the surface is instant; changes between depth zones tween over 1 s. The above-water look isn't designed yet.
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

| Tier | Swell | Ripples | Drift | Splashes, wakes, baked look |
|---|---|---|---|---|
| 0 | Off, bones flat | Off | Off | On |
| 1 | Tilted; a third of the lattice points per frame (each about 20 Hz at 60 FPS) | Off | Off | On |
| 2 | Tilted; half of the lattice points per frame (each about 30 Hz at 60 FPS) | On | On | On |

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
| `TILE_SIZE` | 128 studs | Tile width |
| `TILE_GRID` | 5 | Tiles per side |
| `TILE_STUDS` | 32 studs | Ripple normal map repeat; divides `TILE_SIZE` |
| `BONE_SPACING` | 16 studs | Bone grid spacing (9 × 9 bones per tile) |
| `DRIFT` | (1.5, 0.7) studs/s | Lattice slide in x and z |
| `SWELL_FULL_RADIUS` | 40 studs | Full swell inside this distance from the camera |
| `SWELL_ZERO_RADIUS` | 72 studs | No swell beyond this; about 64 lattice points lie inside |
| `HIDE_DEPTH` | 160 studs | The fog distance; deeper than this below sea level, the tiles are hidden |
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

**Prototype:** [prototypes/water-bakeoff](../../prototypes/water-bakeoff/README.md) implements every variant, the route, the per-leg logging and a screen recorder. The first round added a variant M1s, tier 1 with the drift off, which showed the drift's cost and led to the drift running at tier 2 only; the second round dropped M1s. So far it has run on a PC in Studio only (see [Measurements](testing-and-performance.md#measurements)); the phone runs below are still to do. In Studio, a playtest renders at the in-game Graphics Quality setting, not at Studio's `Rendering.QualityLevel` or `EditQualityLevel`, and scripts can't change it.

**Where:** in the first-milestone test place ([D13](../decisions.md#d13-performance-budgets-and-first-milestone)), once it has its fish and sharks, so the numbers include the rest of the client's load. The look and streaming checks can run earlier in a bare place. The test place is the only place allowed Terrain water, and it never ships.

**Variants**, switched by one setting, with everything else identical:

| Variant | Water |
|---|---|
| Off | No surface at all (the baseline) |
| M0, M1, M2 | Mesh tiles at water tiers 0, 1 and 2 |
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
- Bones never jump: a tile only moves to a cell where the swell is zero.
- Water code allocates nothing per frame or per splash: preallocated buffers, size curves and pooled rigs.
- No Terrain water outside the bake-off test place ([D8](../decisions.md#d8-world-rendering)).

## Tests

None yet. Planned:

- **Lune specs:**
  - `swellOffset` returns the same value for the same inputs, and stays within the summed amplitudes over a grid of points and times.
  - `WaterConfig` meets the amplitude and wavelength invariants.
  - A ripple is 0 beyond its front and after `RIPPLE_LIFETIME`.
  - The splash trigger fires once per crossing, and never for slow crossings, inside the hysteresis or during the cooldown.
  - The tier controller drops after two bad windows, rises after six good ones, and never rises after two drops.
  - The tile manager only moves a tile into a cell beyond `SWELL_ZERO_RADIUS`.
- **Jest Roblox** (no physics): writing `Bone.Transform` on a tile moves the bone's world position by the expected height, and the splash pool creates no Instances after warm-up.
- **rodeo** (play mode):
  - Crossing the surface switches the look once per crossing.
  - In the bake-off place, check Terrain water's buoyancy on a shark assembly here, because Open Cloud Luau Execution has no physics ([testing-and-performance](testing-and-performance.md#test-layers-decided)).
- **On phones:** the bake-off above.

## Open questions

- `SEA_LEVEL_Y`, and whether the map has shallow coasts (the map isn't designed). Shallow water would want a see-through surface, and fog can't fade it by depth.
- The above-water look: fog, Atmosphere, lighting and skybox above the surface. The [rendering](rendering.md) page only covers underwater.
- Breaching: what a shark does above sea level belongs to [shark-movement](shark-movement.md). Splashes assume sharks can cross the surface.
- How splash size grows with shark size (growth isn't designed).
- Whether phones on low graphics settings keep the SurfaceAppearance normal map, glint and emissive mask.
- The drift now runs at tier 2 only. On a PC in Studio, water code p95 was about 0.52 ms with it (M1) and 0.08 ms without (M1s), so the spec drops it below tier 2. Untested cheaper ways to keep moving ripples: drift at 10 Hz, or move one welded root instead of every tile. Measure on phones.
- Whether tilting bones to the slope visibly changes the lighting, and what it costs on a phone. Skinning normally tilts normals only through bone rotation, but Roblox doesn't document its skinning.
- The baked streaks look strong next to the glint on high graphics levels. A LocalScript can read `SavedQualityLevel`, so a second tile asset with weaker emissive streaks could be chosen at start on high levels. Untested, and `Automatic` hides the level actually used.
- Whether the Neon Snell's-window disc reads as light from above or as a lamp, especially close under the surface.
- In Studio, a LocalScript could read `UserGameSettings.SavedQualityLevel` and the `Stats` memory tags. `SceneDrawcallCount`, `RenderCPUFrameTime` and `RenderGPUFrameTime` read as 4–5 and 0, so use the MicroProfiler for draw calls and GPU time. Phones are still to check.
- Bones per skinned mesh: Studio's importer accepted the tile's 82 joints, and the cap is still undocumented. The importer also adds a third part to each tile; what it is hasn't been checked.
- At the lowest graphics level, the mesh surface loses its normal map and specular: from above it turns flat navy, and the sun's reflection becomes blocky white smears. The light web underneath survives, because it is in the colour map and emissive mask. Terrain water keeps its rippled, sparkling look at that level. Low-end phones run low levels, so the mesh needs a low-tier look of its own, such as ripple detail baked into the colour map. Seen in Studio on a PC at Graphics Quality 1, 2026-10-30.
- From below, Terrain water shows the sky refracted through a moving surface, which the mesh's opaque underside can't. Decide whether that matters in a game played mostly underwater.
- The light web repeats visibly from deep below. It needs a longer repeat or a second, offset pattern.
- With Upload to Roblox off, Studio's importer still logged generated asset ids. Check what it created before relying on it for shipped assets.
- Caustics in shallow zones (two scrolled Textures on nearby seabed tiles, as the research notes suggest) aren't designed.
- The reported mobile particle cap (an open question on the [rendering](rendering.md) page) limits the splash budget.

## History

- 2026-10-30 — Folded in the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md): the look from above is baked into colour and emissive so it survives graphics level 1, the surface is opaque, the drift runs at tier 2 only, the swell has irregular wavelengths and tilted bones, splashes have six layers and three body probes placed where the path crossed the surface, the wake is two soft Trails plus foam by distance, and a Snell's-window disc shows from below — because the report found these carry the look on the phones that matter, and the first bake-off showed the wake as a solid strip and the drift as the main cost.
- 2026-10-30 — Built the bake-off prototype and ran it in Studio on a PC at Graphics Quality 10 and 1. Changed the Look to two meshes per tile and a light-web underside, because a uniform glow hid the ripples from below. Added M1s and the far frame. Recorded the measurements, and the open questions they raised: the drift is most of the script cost, and at quality 1 the mesh loses its glint while Terrain water keeps its look.
- 2026-10-30 — Created as a proposal: surface tiles, swell, splashes, water tiers and a Terrain water bake-off — to check whether a glossy, glittering surface with waves and splashes can run on low-end phones, and whether Terrain water could do it instead.
