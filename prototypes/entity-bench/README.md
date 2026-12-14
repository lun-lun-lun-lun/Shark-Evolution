# Entity benchmark

What it costs to have thousands of entities exist, interact and think in the game, measured in real Roblox Studio, and what the cheaper ways of doing the same work save. Results feed [testing-and-performance](../../wiki/systems/testing-and-performance.md#measurements) and the research report [Roblox mass entity optimization](../../reports/Roblox%20mass%20entity%20optimization.md).

These are PC numbers (Studio on the developer's PC). They compare ways of doing the same work with each other; they aren't phone measurements.

## What it measures

| Section | Module | What |
|---|---|---|
| `client` | `bench/ClientScan.luau`, `bench/Layout.luau` | The client's per-frame calm-school work on a stand-in for Brickwater Bay's layout (about 880 schools, 5,200 creatures, through `SchoolCodec` as clients get them), along three 10-second swims (the start, a landmark, the open sea) for an M and an XL shark. `current` copies the game as built on 2026-11-03 (FishLooks, PeopleLooks, suction and the auto-bite each loop over every school and evaluate the ones they want; faces read every drawn part's Position). `optimized` gathers the schools near the camera from a static grid once a frame and evaluates each at most once for everything. `optimized+lod` also re-evaluates far schools every 2nd frame (past 120 studs) or 4th (past 200). With and without the frame's `BulkMoveTo` |
| `tierb` | `bench/TierB.luau` | The planned tier-B step for 300–4,000 fleeing fish near 20 sharks: a spatial hash rebuilt every step, at most 7 neighbours each, steering, fleeing, a 16-slot history ring. Four data layouts: numbers in parallel arrays, Vector3 in parallel arrays, a table per fish, an f32 buffer |
| `engine` | `bench/Engine.luau` | Moving 450–4,000 parts (BulkMoveTo either mode, or CFrame each); hiding, showing, reading, cloning and destroying pooled parts; rays, a spherecast and `GetPartBoundsInRadius` against a seabed of about 4,700 parts, against a 12-stud height field sampled in Luau |
| `predators` | `bench/Predators.luau` | 20–1,000 hunters thinking as `HunterService` does (nearest shark, states, `CFrame.fromAxisAngle` turns, wall and floor rays), against fields instead of rays, and with deciding split from steering (3 Hz against 15 Hz) |
| `interest` | `bench/Interest.luau` | Building 20 players' 950-byte packets from 500–5,000 streamed entities: every entity's distance per player and encoding per player, against a counting sort into 128-stud columns, each encoded once and copied into packets |
| `micro` | `bench/Micro.luau` | Single operations: vector math by method and by the `vector` library, CFrame construction, reads from arrays, tables and buffers, `hash32`, and checking an eat claim (the whole school against one fish) |
| `experiments` | `bench/Experiments.luau` | After the optimization pass (2026-11-03): the shipped client frame (the game's own `src/client/Fish/SchoolView.luau`, copied in by `run.py`) against the code before it and with its distance updates or frustum skipping off; six update schedules with the on-screen error each leaves; grid squares of 50–800 studs; five ways to build a fish's CFrame and what a CFrame costs the heap; `BulkMoveTo` batching and hidden parts; four ways to hide a pooled part; bones against parts; tier-B neighbour-search variants (caps, cell sizes, 2D columns, a dense counting-sort grid); five packet builders; three predator turns; sorting near schools |
| render experiments | `render/experiments.luau`, `render/parallel/` | Play mode: Parallel Luau (1–8 Actor workers moving 2,000–4,000 fish) against the main thread; hidden pooled parts lying about; shadows on big fish |
| live | `live/` | The bench in a published place, on a real Roblox server and client: native-code checks, the client and render tests, Parallel Luau on both sides, the tier-B step, packets, seabed queries, predators, the server's frame under load, and the network (unreliable packets at and over the cap, a big reliable payload whole and in chunks) |
| render | `render/` | Play mode in a Studio window: 450–4,000 of the game's real fish meshes (loaded by asset id with `AssetService:CreateMeshPartAsync`) moving in view of a fixed camera, 1 or 8 species, moving every frame, half of them a frame, or still; frame time, script time and the engine's stats |

## Run it

From this folder:

- `python run.py` builds two places (as the game is, and with every `--!native` line removed, as iPhones run all client code), runs `runner.luau` in Studio's headless RunScript task for each and writes `results/native.json` and `results/interpreted.json` (about 40 s each). It never touches an open Studio window.
- `BENCH_ORDER="interest,predators,engine,tierb,client,micro" BENCH_TAG=-reversed python run.py native` runs the sections in another order, to see whether modules loaded later still get native code.
- `BENCH_ORDER=experiments BENCH_TAG=-experiments python run.py` runs only the experiments, writing `results/native-experiments.json` and `results/interpreted-experiments.json`; `python analyze.py experiments` prints them (`results/experiments.md`).
- `python render/render.py experiments` runs the play-mode experiments into `results/render-experiments.json`; the place's eight Actor workers come from `render/default.project.json`.
- `python render/render.py` builds `render/RenderBench.rbxl` (gitignored), opens it in Studio, plays it through Studio's MCP server and writes `results/render.json` (about 2 minutes). The meshes are the imports' asset ids from Place1's `FishMeshes`, so it needs the developer's Studio login.

## Live, in a published place

`live/` is a place published as the private experience "Entity Bench (private test)" (place 121990881972905, universe 10774487366; only the developer can join). Its server half (`LiveServer.server.luau`, with eight Actor workers) runs phase 1 as it starts and phase 2 once the client says it's done; its client half (`LiveClient.client.luau`, with eight Actor workers from `render/parallel`) runs the client tests, then shows every result as JSON in a text box.

- `python live/studio_run.py` plays the place in Studio first and writes `results/live-studio.json`.
- After changing its scripts: `python live/push.py` copies them into the place open in Studio, then File › Publish.
- To run it live: launch `roblox://experiences/start?placeId=121990881972905` (the Roblox Player opens it), wait for the status line to say DONE (about 8 minutes), click the box, Ctrl+A, Ctrl+C, and save the clipboard as `results/live.json`. A phone joins the same place.

## Limits

- Every measurement yields first once 4 s have passed (`Util.breathe`): after 10 s without a yield, Studio's script-timeout watchdog adds about 110 ns to every loop iteration and call.
- RunScript runs in edit mode: nothing renders and physics doesn't step, so the `engine` rows count the script and engine work of a call, not drawing.
- Studio's play mode stops at 240 fps, hiding costs smaller than the headroom, and an RTX 3070 hides GPU costs a phone would pay.
- The interpreted build stands in for an iPhone's interpreter on a PC CPU; a phone is several times slower again.
