---
title: Testing and performance
status: planned
code: []
decisions: [D12, D13]
related: [networking, rendering, fish-simulation, water]
last_verified: n/a (no code yet)
---

# Testing and performance

## Summary

Three test layers (Lune headless specs, Jest Roblox in the engine, rodeo in play mode) plus checks on real phones over real cellular. A performance number counts only if it was measured on a device and recorded in the Measurements table below.

## Spec

### Test layers [decided]

| Layer | Tool | Where it runs | Use it for |
|---|---|---|---|
| Headless logic | Lune 0.11.1 specs | Locally and in CI | Codecs, closed-form schools, hashes, `step()`, validation, byte budgets |
| Engine context | Jest Roblox 3.20.1 (`roblox/jest`, dev dependency) through Open Cloud Luau Execution | CI, against a test place in a separate test universe | Code that needs real engine APIs |
| Play mode | rodeo 1.5.1 | Locally, on Windows or macOS (not Linux) | Client-server flows in Studio |

- Open Cloud Luau Execution [engine]: no physics, no scripts start automatically, at most 5 new tasks per minute and 10 unfinished tasks per place, a 5-minute default timeout, and it can touch real DataStores. So batch every spec into one task and use a separate test universe.
- rodeo's CLI, server and plugin must be the same build [engine].
- Studio's Server & Clients mode runs at most 8 clients [engine]. Testing with 20 players needs live test servers.

### Network testing [decided]

- Studio's Network Simulator (generally available since 2026-10-16), using the "Bad Connection (3G)" preset: 150 ms latency with 70 ms jitter inbound, 180 ms with 90 ms jitter outbound [engine].
- The simulator caps packet loss at 0.5% and can't limit bandwidth [engine], so also play on real phones over cellular, in 10–15-minute sessions.
- Watch data ping against network ping in the Developer Console, or with Shift+F3 on a client.

### Device profiling

- MicroProfiler on the phone, viewed from a desktop browser at the phone's IP address on port 1338 [engine].
- Creator Hub performance dashboard: memory use by device type, out-of-memory exits, and the Client CPU Time chart.
- Studio's device emulator is inaccurate for memory [engine], so validate memory only on hardware.

### Budgets [target]

| Metric | Budget |
|---|---|
| Server frame, p95 | ≤ 10 ms |
| Fish simulation + packet building, p95 | ≤ 3 ms |
| Client memory on 2–3 GB phones | ≤ 500–600 MB |
| Client Luau per frame (fish, effects, UI) | 2–4 ms |
| Draw calls / triangles | < 1,000 / < 1 million (Roblox's baseline example) |
| One player shark's mesh | ≤ 5,000 triangles and one 512² colour map; NPCs ≤ 600 triangles. The 34 T–XXL sharks came to 2,094–3,362 [measured 2026-10-31, studkit build] |
| Network per client | Typically 10,000–20,000 B/s; ceiling 32 KiB/s |

Always report p95 (and p99), never only averages: SMASH failed on p95.

### First milestone [decided]

Before any content production: a vertical slice with 300 fish and 20 sharks, running on a 2–3 GB Android phone and an older iPhone over a real cellular connection, judged against the budgets above. The [water bake-off](water.md#terrain-water-bake-off) runs in the same test place.

### CI pipeline [decided]

- **Every pull request:** `setup-rokit` → `wally install` → `rojo sourcemap` → `luau-lsp analyze`, `selene`, `stylua --check` → Lune specs.
- **Every merge:** `rojo build` → publish to the test place with `versionType=Saved` through the Open Cloud place-publishing API → run Jest Roblox through Luau Execution → promote to `Published` behind a gate.
- Roblox's publishing guide says places containing SurfaceAppearance, PartOperation (unions) or EditableMesh should be published from Studio after changes [engine]. Keep art in a Studio-authored base place, or prove in the test universe that the automated publish preserves it.

## Measurements

Add a row for every measurement, newest first. PC rows compare variants with each other; they don't count as phone measurements.

| Date | Device / setup | Build or commit | Scenario | Result | Link |
|---|---|---|---|---|---|
| 2026-10-31 | Same PC, Graphics Quality 10, M1 only, two recorded runs on the same clock | 9dc85d4 against the foam fix: patches spread over a box on the anchor part instead of stacking on one spot | [Water bake-off](water.md#terrain-water-bake-off): M1 × 8 legs, twice | Foam pixels (lighter than 170 in every channel, lower half of the frame), mean of 39 frames a leg: breaches 6.3 → 6.3%, above water 13.8 → 13.5% (mostly the sun's glitter), foam 2.9 → 3.3%, following 11.6 → 11.9%; the foam spreads in lacy fields instead of round blobs. The foam's time moved by about 5% against the unchanged surface's on the same frames, within the noise: the PC's load swung the surface's own time from −20% to +36% between the runs, leg by leg. Draw calls unchanged. | `prototypes/water-bakeoff/recordings/v9-optimize/foam*` (gitignored) |
| 2026-10-31 | Same PC, Graphics Quality 10, M1 only, four runs alternating the committed water code and the optimized one, no recorder | Uncommitted prototype: the swell sampled a row at a time, one CFrame per bone from a quaternion, heights from eight sines and cosines, four frame parts, batched moves, underwater boxes in 4-stud steps; both builds count the swell's clock from the run's start | [Water bake-off](water.md#terrain-water-bake-off): M1 × 8 legs, four times | Water code mean, median of legs: committed 92 and 101 µs, optimized 89 and 101 µs; the PC slowed about 4% a run, so the optimized code is about 6% faster allowing for that. The surface 44 and 50 → 38 and 43 µs, about 20% faster allowing for it; the underwater dressing 44–66 → 38–64 µs mean in the underwater legs. Splashes, foam and shore unchanged within the noise. Median frame 4.0–5.0 ms either way. | `prototypes/water-bakeoff/recordings/v9-optimize/` (gitignored) |
| 2026-10-31 | Same PC, Graphics Quality 10, all variants | Same, recorded, against the committed code with the same clock | [Water bake-off](water.md#terrain-water-bake-off): Off, M0, M1, M2, T × 8 legs | Water code mean, median of legs: M0 96 → 66, M1 132 → 91, M2 140 → 110, T 32 → 30 µs; p95 M0 166 → 115, M1 230 → 167, M2 251 → 193 µs. The committed run's M0 legs ran under extra load (median frame 6.3 ms against 4.5), so these overstate the gain; the alternating runs above are the better measure. Draw calls unchanged: four frame parts drew as many as six. Frames lined up with the committed run's differed by 4.0–5.4 levels of 255 per pixel (median of legs) for M0–M2, against 2.3 for Off and 4.0 for T, which the changes don't reach: random particles and frame timing. | `prototypes/water-bakeoff/recordings/v9-optimize/` (gitignored) |
| 2026-10-31 | Same PC, Studio play-mode client, tight loops; native code, then interpreted as on iPhones | Same | Committed against optimized hot paths, and single engine calls | Per call, committed → optimized: bone transform math 348 → 90 ns (interpreted 385 → 157), same result to 4 × 10⁻⁷; surface height 353 → 220 ns (998 → 533), bit-identical; swell sample in a row 177 → 98 ns a point (530 → 410), within 3 × 10⁻⁶. A sample at server time 170 ns, at a small time 108 ns (530 and 428 interpreted). Engine calls in the loop: `Bone.Transform` 121 ns, a part in `BulkMoveTo` about 560 ns, `Part.CFrame` 1.3 µs, an attachment's position 0.32–0.40 µs, `Beam.Brightness` 0.31 µs. In the running game, moving a foam anchor took about 5 µs (0.051 ms for 9.7 a frame in M2's breaches leg), the same with the anchors under the Camera. | `prototypes/water-bakeoff/recordings/v9-optimize/` (gitignored) |
| 2026-10-31 | Same PC, Graphics Quality 10, all variants | Uncommitted prototype: foam rebuilt (foam ageing from churn to lace on anchors that ride the swell, whitecaps on crests all over the sea, the island's swash, surf, and rings round stacks and posts); eight legs | [Water bake-off](water.md#terrain-water-bake-off): Off, M0, M1, M2, T × 8 legs | Frame p95, median of legs: Off 6.8, M0 6.1, M1 6.9, M2 6.4, T 7.0 ms (sixth round: 6.0, 7.0, 7.0, 7.0, 8.0); median frame 5.0 ms for every mesh variant. Water code p95: M0 0.116, M1 0.187, M2 0.219, T 0.053 ms (M0 0.099 after D15; M1 0.116, M2 0.148, T 0.025 in the sixth round), up to 0.29 in the breaches leg. Draw calls: mesh 28–43, up to 81 (M1) and 108 (M2) in the breaches leg, one per foam anchor in use; Off 11, T 397. Foam covered about 1–4% of the sea in view in M1's breaches leg (pixels lighter than 170 in every channel). | `prototypes/water-bakeoff/recordings/v8-foam/` (gitignored) |
| 2026-10-31 | Same PC, Graphics Quality 10, M1 only | Uncommitted prototype: rebuilt sun rays (25 curtains of thin shafts fixed in the world), opaque underside, Snell's window as a soft disc, a glow for the sun | [Water bake-off](water.md#terrain-water-bake-off): M1 × 7 legs, the rays leg 14 s with a turn away from the sun | Frame time about as in the sixth round: median 5.0 ms on every leg, p95 6.0–7.2 ms (sixth round 6.0–7.0). With the underwater dressing (rays, window, sun's glow, snow and bubble boxes) timed alongside the water code, water p50 rose 0.03–0.07 ms and p95 0.05–0.12 ms on the underwater legs, and p50 about 0.01 ms above water. One run's boost leg read 6.0 / 8.0 ms; a rerun read 5.0 / 7.0 ms. | `prototypes/water-bakeoff/recordings/v7-rays/` (gitignored) |
| 2026-10-31 | Same PC, Graphics Quality 10, M0 only | Uncommitted prototype: tier 0 draws the swell (a quarter of the bones a frame, untilted) | [Water bake-off](water.md#terrain-water-bake-off): M0 × 7 legs | Water code p95, median of legs: 0.099 ms (0.058 with tier 0 flat in the sixth round); peak 1.4 ms in the breaches leg. Frame p95 6.0–8.0 ms; median frame 5.0 ms. | `prototypes/water-bakeoff/recordings/v6-tuning/results_tier0.json` (gitignored) |
| 2026-10-31 | Same PC, Graphics Quality 1, sixth round | Uncommitted prototype: 384-stud patch with the peaked swell and whitecaps, spray-sheet splashes, foam that rides the swell, V wakes and white water, bubbles, sun rays, and underwater fog that now applies; seven legs | [Water bake-off](water.md#terrain-water-bake-off): Off, M0, M1, M2, T × 7 legs | Frame p95, median of legs: every variant 6.0 ms, as in round 5; median frame 4.0 ms. Water code p95: M0 0.057, M1 0.117, M2 0.145, T 0.023 ms (round 5: 0.056, 0.092, 0.110, 0.021). Draw calls: mesh 30–32, Off 12, T 159 (round 5: mesh 18, Off 6, T 148). | `prototypes/water-bakeoff/recordings/results_low.json` (gitignored) |
| 2026-10-31 | Same PC, Graphics Quality 10, sixth round | Same | Same | Frame p95, median of legs: Off 6.0, M0 7.0, M1 7.0 (legs 6.0–7.0), M2 7.0 (6.0–9.0), T 8.0 ms (round 5: Off 6.0, M0 7.0, M1 6.1, M2 6.0, T 7.6); median frame 5.0 ms for the mesh variants, as before. Worst frame p99: M1 7.9, M2 10.0, T 12.0 ms. Water code p95: M0 0.058, M1 0.116, M2 0.148, T 0.025 ms (round 5: 0.065, 0.092, 0.107, 0.022); it peaks at 1.3 ms in the boost leg. Draw calls: Off 15, mesh 30–32, up to 65 in the breaches leg (round 5: 7 and 20). | `prototypes/water-bakeoff/recordings/results_high.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 1, fifth round | Uncommitted prototype: one 192-stud swell patch and six plain frame parts, ripple frames set per part | [Water bake-off](water.md#terrain-water-bake-off): Off, M0, M1, M2, T × 6 legs | Every variant at the 240 fps cap: frame p95, median of legs, 6.0 ms for all (round 4: mesh 8.3–9.0). Water code p95: M0 0.056, M1 0.092, M2 0.11, T 0.021 ms. Draw calls: mesh 18, T 148 (round 4: mesh 109). | `prototypes/water-bakeoff/recordings/results_low.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 10, fifth round | Same | Same | Frame p95, median of legs: Off 6.0, M0 7.0 (legs 6.0–7.1), M1 6.1, M2 6.0, T 7.6 ms (round 4: mesh 9.2–10.0); median frame time 5.0 ms for the mesh variants. Worst frame p99: mesh 7.0–8.7, T 10.0 ms. Water code p95: M0 0.065, M1 0.092, M2 0.11, T 0.022 ms. Draw calls: mesh 20, T 393 (round 4: mesh 111). A quick M1-only run before it measured frame p95 5.9–6.0 ms in every leg. | `prototypes/water-bakeoff/recordings/results_high.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 10, M0 only | Uncommitted prototype, fourth round's look | How the ripple frame switch costs, one run per change | Frame p95 per leg: all parts by override 9.0–10.0 ms; each part's `MaterialVariant` 8.1–10.0 ms; only the 8 far-frame parts 6.0 ms; one skinned tile plus the far frame 6.0 ms; 25 skinned tops 8.6–10.0 ms; skinned tiles spread 5 per render frame 8.0–9.0 ms with the median up from 5.0 to 7.0 ms. | Studio log `BAKEOFF` lines (not kept) |
| 2026-10-30 | Same PC, Graphics Quality 1, fourth round | Uncommitted prototype: ripple frames by material override, no drift | [Water bake-off](water.md#terrain-water-bake-off): Off, M0, M1, M2, T × 6 legs | Water code p95, median of legs: M0 0.050, M1 0.12, M2 0.13, T 0.021 ms. Frame p95, median of legs: Off 6.0, M0 8.3, M1 9.0, M2 8.3, T 6.0 ms (round 3: every variant 6.0); median frame time unchanged at 4.0 ms. Worst frame p99: mesh 10.0–12.9, T 8.0 ms. | `prototypes/water-bakeoff/recordings/results_low.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 10, fourth round | Same | Same | Water code p95: M0 0.051, M1 0.11, M2 0.14, T 0.022 ms (round 3: 0.23, 0.31, 0.46, 0.024). Frame p95: Off 6.0, M0 9.2, M1 9.4, M2 10.0, T 7.2 ms (round 3: mesh 6.5–7.0); median frame time unchanged at 5.0 ms, so the cost is a spike in each frame-step's render frame. Worst frame p99: mesh 11.0–12.1, T 10.0 ms. GraphicsTexture 69.9 MB in every variant (63.9 in round 3; rough, as Studio carries memory over). | `prototypes/water-bakeoff/recordings/results_high.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 1, third round | Uncommitted prototype: Terrain-like look, half see-through, stepped drift | [Water bake-off](water.md#terrain-water-bake-off): Off, M0, M1, M2, T × 6 legs | Every variant near the 240 fps cap (frame p95 about 6.0 ms). Water code p95, median of legs: M0 0.075, M1 0.30, M2 0.48, T 0.023 ms. M0 looks cheap only because at about 233 fps its 10 Hz drift lands on under 5% of frames; at 60 fps it would land on 17%. | `prototypes/water-bakeoff/recordings/results_low.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 10, third round | Same | Same | Water code p95: M0 0.23 (0.034 in round 2 without drift), M1 0.31 (0.10), M2 0.46, T 0.024 ms; water code peaks at 2–2.5 ms in the mesh variants. Frame p95, median of legs: Off 6.0, M0 7.0, M1 7.0, M2 6.5, T 7.5 ms; worst frame p99: mesh 8.0–9.1, T 11.0 ms. GraphicsTexture 63.9 MB in every variant (about 50.6 MB with round 2's 512-pixel textures; Studio carries memory over between variants, so this is rough). Terrain water added about 31 MB GraphicsTerrain and 10 MB TerrainVoxels. | `prototypes/water-bakeoff/recordings/results_high.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 1, second round | Uncommitted prototype, after folding in the water research report | [Water bake-off](water.md#terrain-water-bake-off): Off, M0, M1, M2, T × 6 legs | Water code p95, median of legs: M0 0.036, M1 0.098, M2 0.52, T 0.022 ms. Every variant at the 240 fps cap. | `prototypes/water-bakeoff/recordings/results_low.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 10, second round | Same | Same | Water code p95: M0 0.034 (0.48 in the first round, with drift), M1 0.10 (bone tilt adds about 0.02), M2 0.57, T 0.019 ms. Frame p95, median of legs: about 7.0 ms for every water variant, 6.0 for Off; worst frame p99: M0 and M1 10.1, M2 8.0, T 9.9 ms. Water code also spikes to about 2 ms at most in the mesh variants. | `prototypes/water-bakeoff/recordings/results_high.json` (gitignored) |
| 2026-10-30 | PC (i7-12700F, RTX 3070, 16 GB), Studio playtest, in-game Graphics Quality 1, 240 fps cap, screen recorder running | Uncommitted prototype | [Water bake-off](water.md#terrain-water-bake-off): 6 variants × 6 legs | Water code p95, median of legs: M0 0.45, M1 0.49, M1s 0.08, M2 0.50, T 0.02 ms. Every variant sat at the 240 fps cap. Terrain water added about 32 MB GraphicsTerrain and 8.7 MB TerrainVoxels. | `prototypes/water-bakeoff/recordings/results_low.json` (gitignored) |
| 2026-10-30 | Same PC, Graphics Quality 10 | Uncommitted prototype | Same | Water code p95: M0 0.48, M1 0.53, M1s 0.08, M2 0.53, T 0.02 ms. Frame p95, median of legs: Off 6.0, mesh 7.0–7.1, T 7.6 ms; worst frame p99: mesh 8.0–9.0, T 11.0 ms. Terrain water added 32–68 MB GraphicsTerrain and about 9 MB TerrainVoxels; Studio carries memory over between playtests, so this is rough. | `prototypes/water-bakeoff/recordings/results_high.json` (gitignored) |

## Invariants

- No performance claim without a row in Measurements.

## Tests

This page defines the test layers; each system page lists its own specs.

## Open questions

- Which exact phones are the baseline devices.
- How to simulate bandwidth limits, since the Network Simulator has none.

## History

- 2026-10-31 — Recorded the foam fix's runs: foam coverage and cost against the committed foam.
- 2026-10-31 — Recorded the water code's optimization: alternating tier-1 runs against the committed code, a recorded full run, and per-call timings with and without native code.
- 2026-10-31 — Added the player-shark mesh budget, raised from 3,000 to 5,000 triangles so the sharks could carry throats, upper jaws, gill flaps and patterns; 20 sharks at 5,000 is 100,000 triangles, a tenth of Roblox's 1-million example — the user: "Also, see if the limit can be upped".
- 2026-10-31 — Recorded the sixth water bake-off round, with the rougher sea, the new splashes, wakes, bubbles and sun rays, and the underwater fog that now applies.
- 2026-10-30 — Recorded the fifth water bake-off round, with the swell patch that fixed the ripple frames' render spike.
- 2026-10-30 — Recorded the fourth water bake-off round, with the ripple frames, and the tests of what the frame switch costs.
- 2026-10-30 — Recorded the third water bake-off round, with the Terrain-like, see-through mesh water.
- 2026-10-30 — Recorded the second water bake-off round, after the water page took in the research report.
- 2026-10-30 — Recorded the first water bake-off runs, on a PC in Studio — the prototype now exists.
- 2026-10-30 — Added the water bake-off to the first milestone — it needs the milestone's fish and sharks for realistic numbers.
- 2026-10-30 — Created with the planned design from the tech stack research.
