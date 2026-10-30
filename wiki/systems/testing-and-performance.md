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

- 2026-10-30 — Recorded the second water bake-off round, after the water page took in the research report.
- 2026-10-30 — Recorded the first water bake-off runs, on a PC in Studio — the prototype now exists.
- 2026-10-30 — Added the water bake-off to the first milestone — it needs the milestone's fish and sharks for realistic numbers.
- 2026-10-30 — Created with the planned design from the tech stack research.
