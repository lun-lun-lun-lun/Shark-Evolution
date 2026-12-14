# Benchmarks run for this research (2026-11-03)

Measured in real Roblox Studio on the developer's PC (Intel i7-12700F, RTX 3070, 16 GB, Windows 11), with the game's own modules (`src/shared`). Code, raw JSON and tables: `prototypes/entity-bench/` (`bench/*.luau`, `runner.luau`, `run.py`, `render/`, `results/native.json`, `results/interpreted.json`, `results/render.json`, `results/tables.md`).

**These are PC numbers.** They compare ways of doing the same work with each other, on the same machine and clock. They are not phone measurements, and AGENTS.md requires a phone measurement before any performance claim about phones.

## How it was run

- **Headless (`run.py`).** Studio's RunScript task, in edit mode (no rendering, no physics stepping), run twice:
  - "native": `--!native` wherever the code has it, plus on every bench module. This is how servers and Android run.
  - "interpreted": every `--!native` line stripped. This is how iPhones run all client code.
- **Play mode (`render/render.py`).** A Studio window (RenderBench.rbxl) played through Studio's MCP server. The client loads eight of the game's real rigid fish meshes by asset id (Place1's imports: sardine, reef fish, tuna, squid, pufferfish, shrimp swarm, barracuda, hermit crab) with `AssetService:CreateMeshPartAsync`. They fill the view of a fixed camera, 20–250 studs out, in schools of 24. Each variant runs 1.5 s to settle, then 4 s measured. Studio caps play mode at 240 fps, a 4.17 ms frame.
- **A benchmarking trap found on the way.** Once a RunScript job has run 10 s without yielding, every loop iteration and call costs about 110 ns more. Studio's script-timeout watchdog is the likely cause. One probe went from 8 ns per iteration to 121 ns at t = 10 s; one `task.wait()` brought it back to 9 ns.
  - The first runs were skewed by it: sections that ran later looked 5–40× slower, and native code looked as if it did nothing.
  - It looked like a per-game cap on native code, but reordering the sections showed it was time-based, not order-based.
  - Every measurement now yields first when 4 s have passed since the last yield.
  - Game code yields every frame and isn't affected. Any long, non-yielding benchmark in Studio is.

## 1. The client's per-frame calm-school work (existing, interacting)

The layout is a stand-in for Brickwater Bay's: 880 schools and 5,176 creatures of the game's own species, sent through `SchoolCodec` as clients receive them (36,960 bytes); about 10% of fish are dead. Three swims of 600 frames (10 s at 30 studs/s), at the start (dense), past a landmark, and in the open sea, for an M shark (6 studs, class 3) and an XL shark (25 studs, class 6).

**The three ways:**
- **current.** The game as built on 2026-11-03.
  - FishLooks, PeopleLooks, suction and the auto-bite each loop over every school.
  - Each of them evaluates the schools it needs on its own, so a school near the mouth is evaluated up to four times a frame.
  - Faces find their look target by reading every drawn part's `Parent` and `Position`.
- **optimized.** Schools go into a static 2D grid (200-stud cells) when the records arrive; a school's path never moves, so its cells never change.
  - The few schools drawn from far away (giants, ships, aircraft, big NPC sharks) sit in a short list of their own.
  - Each frame, one gather finds the schools near the camera or the mouth.
  - Each school is evaluated at most once a frame into a cache that drawing, people, eating and look targets all read.
- **optimized+lod.** As optimized, but schools past 120 studs are re-evaluated and moved every 2nd frame, and past 200 studs every 4th, staggered by school id. They keep their last positions in between. A school that reaches the mouth is always fresh.

**µs per frame, mean / p95:**

| Swim | Shark | Way | Luau only, native | Luau only, interpreted | With the BulkMoveTo, native | With the BulkMoveTo, interpreted | Fish moved a frame | School evaluations a frame |
|---|---|---|---|---|---|---|---|---|
| start | M | current | 337 / 401 | 467 / 546 | 493 / 610 | 623 / 765 | 176 | 59.3 |
| start | M | optimized | 162 / 204 | 216 / 293 | 312 / 394 | 438 / 523 | 176 | 53.0 |
| start | M | optimized+lod | 111 / 141 | 143 / 179 | 219 / 303 | 290 / 378 | 96 | 26.7 |
| start | XL | current | 322 / 394 | 448 / 537 | 482 / 568 | 610 / 704 | 133 | 55.8 |
| start | XL | optimized+lod | 92 / 122 | 132 / 179 | 202 / 289 | 239 / 306 | 69 | 24.3 |
| landmark | M | current | 267 / 332 | 379 / 450 | 361 / 425 | 480 / 587 | 80 | 50.1 |
| landmark | M | optimized | 90 / 112 | 131 / 166 | 193 / 261 | 225 / 304 | 80 | 42.6 |
| landmark | M | optimized+lod | 59 / 69 | 92 / 127 | 120 / 154 | 149 / 192 | 41 | 21.0 |
| open sea | M | current | 228 / 262 | 336 / 408 | 304 / 365 | 430 / 665 | 52 | 27.7 |
| open sea | M | optimized | 62 / 76 | 90 / 123 | 123 / 163 | 149 / 196 | 52 | 22.9 |
| open sea | M | optimized+lod | 44 / 56 | 64 / 80 | 81 / 117 | 96 / 128 | 26 | 11.1 |
| open sea | XL | current | 238 / 283 | 351 / 423 | 304 / 371 | 412 / 508 | 42 | 27.7 |
| open sea | XL | optimized+lod | 41 / 54 | 60 / 73 | 75 / 111 | 94 / 124 | 21 | 11.2 |

**What it shows:**
- **Interpreted Luau:** a single gather and a shared evaluation cut the client's school work 2.2–4.4×, and the distance-staggered updates make it 3.3–5.9×.
- **With the BulkMoveTo**, the saving is 1.4–3.1× for optimized and 2.1–4.5× for optimized+lod.
- **In the open sea**, about 170–270 µs of the current code's 230–350 µs of Luau goes only on scanning every school four times. That is about 3,500 school checks a frame, whether or not anything is near.
- **The draw budget isn't the limit.** The stand-in layout drew 21–176 fish a frame, far below `MAX_DRAWN` 450. At the start, 48 schools are moved but only 176 fish, because the ships, aircraft and giants drawn from far away are single, big things.
- **Interpreted vs native:** interpreted is only 1.3–1.6× slower here. The per-fish work is dominated by engine calls (`CFrame.fromMatrix`, `math.sin`, Vector3 methods), which native code barely speeds up.

## 2. Moving, hiding, making and asking (engine calls; headless, edit mode)

**Moving N anchored parts in one frame, ns per part (p50 frame; Part and MeshPart alike, within 10%):**

| Parts | `BulkMoveTo` FireCFrameChanged | `BulkMoveTo` FireAllEvents | `CFrame =` each |
|---|---|---|---|
| 450 | 800–860 | 2,440–2,640 | 2,600–2,800 |
| 1,000 | 900–930 | 2,660–2,820 | 2,710–2,850 |
| 2,000 | 1,000–1,050 | 2,720–2,810 | 2,790–2,870 |
| 4,000 | 1,100–1,115 | 2,770–3,120 | 3,080–3,120 |

- FireCFrameChanged is about 3× cheaper than the other two, and the game already uses it.
- The cost per part creeps up about 35% from 450 to 4,000 parts.

**Pooled parts, ns per operation (native / interpreted; engine calls cost the same either way):**

| Operation | ns |
|---|---|
| `Parent = nil`, then back to the folder | 15,100–15,400 (about 7.5 µs per reparent) |
| `Parent = nil` when it's already nil | 77–78 |
| `Transparency` 1, then 0 | 1,190–1,240 (about 0.6 µs a write) |
| `LocalTransparencyModifier` 1, then 0 | 1,070–1,100 |
| `Size` write | 2,130–2,250 |
| read `Position` / `Parent` / `CFrame` | 67–70 / 83–87 / 91–113 |
| read a Vector3 from a Luau array | 8 native, 25 interpreted |
| `Clone()` and parent a part | 17,800–18,700 |
| `Destroy()` a part | 5,200–5,400 |

**Asking the world where the seabed is** (a seabed of 4,696 parts: 64 × 64 blocks 48 studs across, plus 600 rocks and walls):

| Query | ns per call (native / interpreted) |
|---|---|
| `Raycast` down 2,000 studs | 2,800 / 3,250 |
| `Raycast` ahead 40 studs (a wall check) | 1,270 / 1,520 |
| `Spherecast` ahead 40 studs, radius 3 | 1,900 / 2,250 |
| `GetPartBoundsInRadius` 20 studs | 4,000 / 5,130 |
| Height field sample, bilinear, in Luau | 44 / 135 |

- **Height field accuracy:** a field at 12-stud steps (66,049 samples, baked with rays in 230 ms) matched the rays exactly at the median. The 95th percentile was off by 20 studs and the worst point by 58: near the rocks, which are 4–30 studs wide and so fall between samples, and at the block steps.
- **It fits the seabed, not walls:** it is fine for keeping things off the seabed with a margin, but not for thin walls.

**Single Luau operations, ns per call (native / interpreted):**

| Operation | ns |
|---|---|
| `vector.dot` / `vector.cross` / `vector.magnitude` | 13 / 37–40 |
| `v:Dot` / `v:Cross` / `v.Magnitude` (methods and properties) | 28–62 / 48–53 |
| `CFrame.fromMatrix` / `CFrame.lookAt` | 86–90 / 115; 104–117 / 131–138 |
| `math.sin` | 13 / 31 |
| `CalmSchool.hash32` | 34 / 166 |
| reads: x, y, z from three number arrays / a Vector3 from an array / `t.p` from a table per entity / 3 f32 from a buffer | 14 / 37; 22 / 39; 27 / 45; 12 / 40 |
| `CalmSchool.evaluate`, per fish (a school of 32) | 197 / 199 |
| Checking an eat claim: `CalmSchool.fish` (evaluates the whole school of 32) | 6,400 / 6,300 |
| Checking an eat claim: one fish alone (the same arithmetic for fish i only; same position to 0 studs) | 180 / 361 |

**What it shows:**
- The `vector` library is 2–4× faster than Vector3 methods under native code, and about 1.3× faster interpreted.
- Reparenting is the most expensive pool operation, about 12× a Transparency write. Today a school entering range reparents up to 32 parts and writes their Size (about 0.3 ms); one leaving reparents them all again.
- A height field is 64× cheaper than a seabed ray under native code, and 24× cheaper interpreted.
- `CalmSchool.evaluate` gains nothing from native code: it is dominated by Vector3 construction and math calls.
- Checking a claim against one fish instead of its whole school is 18–35× cheaper.

## 3. Drawing real fish meshes (play mode, a Studio window)

Frame time and script time are in ms. Draw calls and triangles come from `Stats.SceneDrawcallCount` / `SceneTriangleCount`; `RenderCPUFrameTime` and `RenderGPUFrameTime` read 0 in Studio.

| Variant | Fish | Frame p50 / p95 / p99 | Script p50 / p95 | Draw calls | Triangles |
|---|---|---|---|---|---|
| empty | 0 | 4.15 / 5.19 / 5.58 | 0.01 | 4 | 40 |
| stand-in parts, moving | 450 / 1,000 / 2,000 | 4.13 / 4.89 / 6.31 (p50) | 0.57 / 1.35 / 2.58 | 4 | 4.6k / 10k / 22k |
| 1 mesh (sardine), moving | 450 | 4.15 / 4.97 / 5.22 | 0.70 / 0.89 | 5 | 181k |
| 1 mesh, moving | 1,000 | 5.11 / 6.00 / 6.45 | 1.48 / 2.00 | 5 | 426k |
| 1 mesh, moving | 2,000 | 6.73 / 7.74 / 8.31 | 2.82 / 3.32 | 5 | 891k |
| 1 mesh, moving | 4,000 | 10.21 / 11.51 / 12.42 | 5.57 / 6.32 | 5 | 1.79M |
| 8 meshes, moving | 450 | 4.17 / 5.01 / 5.53 | 0.70 / 0.87 | 12 | 209k |
| 8 meshes, moving | 2,000 | 6.76 / 7.66 / 8.10 | 2.78 / 3.23 | 12 | 1.01M |
| 8 meshes, moving | 4,000 | 10.21 / 11.50 / 12.29 | 5.42 / 6.08 | 12 | 2.02M |
| 8 meshes, still | 2,000 | 4.13 / 5.26 / 5.84 | 0 | 12 | 998k |
| 8 meshes, still | 4,000 | 4.11 / 5.30 / 5.72 | 0 | 12 | 2.01M |
| 8 meshes, half moved a frame | 2,000 | 5.32 / 6.22 / 6.73 | 1.60 / 1.97 | 12 | 1.03M |
| 8 meshes, half moved a frame | 4,000 | 7.33 / 8.36 / 8.96 | 3.14 / 3.68 | 12 | 2.06M |

**What it shows (PC, Direct3D 11):**
- **Instancing works:** every copy of a mesh with the same MeshId and TextureID drew in one draw call, at any count from 450 to 4,000 (one call per species: 8 meshes, 12 calls in all).
- **Still fish are free:** 4,000 still fish (2 million triangles) stayed at the 240 fps cap. On this GPU the cost is all in moving them.
- **Moving costs about 1.4 µs per fish per update** in a running client (computing the CFrame plus the `BulkMoveTo`), roughly linear: 0.70 ms for 450, 5.4–5.6 ms for 4,000.
- **Moving half the fish each frame halves the script cost** (2.78 → 1.60 ms at 2,000; 5.42 → 3.14 ms at 4,000).
- **Not measured:** phones, other graphics APIs (Vulkan or Metal) and the research's report that Vulkan splits batches every ~73 copies; memory (the Instances tag didn't move in Studio).

## 4. The planned tier-B step (thinking, interacting; headless)

N reacting fish near 20 sharks, stepped once at 10 Hz:
- a spatial hash of 8-stud 3D cells (integer keys, linked lists in arrays) rebuilt every step;
- at most 7 neighbours within 8 studs from the 27 cells round each fish;
- separation, alignment, cohesion, and fleeing the nearest shark within 40 studs;
- a speed clamp, depth limits, and a 16-slot history ring.

Fish start in balls of 24 fish, 5 studs across. "Fleeing": the schools scatter from the sharks, averaging 1.6–4.2 neighbours. "Tight": dt 0 and no sharks near, so every fish has its full 7 neighbours, the worst case for the neighbour search. Two rounds were run with the layouts in opposite orders; the table takes the faster, and they agreed within 0–14% (23% once).

**µs per fish per step, native / interpreted:**

| Layout | Fleeing, 300 → 4,000 fish | Tight, 300 → 4,000 fish |
|---|---|---|
| numbers in parallel arrays (`px, py, pz…`) | 1.10 → 0.96 / 1.95 → 1.97 | 0.49 → 0.60 / 1.39 → 1.46 |
| f32 buffer | 1.10 → 0.95 / 2.15 → 2.25 | 0.43 → 0.56 / 1.60 → 1.70 |
| Vector3 in parallel arrays | 1.81 → 1.71 / 2.12 → 2.15 | 1.07 → 1.21 / 1.51 → 1.59 |
| a table per fish | 1.67 → 1.83 / 2.05 → 2.15 | 1.14 → 1.23 / 1.37 → 1.46 |

**Whole steps (native, parallel numbers):** 331 µs for 300 fish, 1.07 ms for 1,000, 1.99 ms for 2,000, 3.83 ms for 4,000. Time-sliced over the 6 server frames of a 10 Hz step, that is 0.06, 0.18, 0.33 and 0.64 ms a frame.

**What it shows:**
- The wiki's "pessimistic 5 µs per update" was about 5× too pessimistic on this PC.
- On a native server, scalar parallel arrays or buffers are 1.6–2.2× faster than Vector3 arrays or a table per fish. Interpreted, all four layouts are within about 15%.
- Even 4,000 reacting fish fit the 3 ms fish budget when time-sliced.
- Fleeing costs more than a tight school even with fewer neighbours: the flee test, square roots, and neighbours found later in the 27-cell walk.

## 5. AI predators thinking (headless)

Hunters step as `HunterService` does, at 15 Hz:
- the nearest shark among 20;
- stalk / charge / retreat states;
- turns toward the goal with `CFrame.fromAxisAngle`;
- a wall ray every 0.25 s and a seabed ray twice a second;
- a history ring.

**The variants:**
- **rays:** as built, every predator's ray timers starting together (as hunters sent at once do).
- **rays, staggered:** the same rays, with timers offset by index.
- **field:** staggered, with the seabed from the height field and walls from a 16-stud blocked-cell grid instead of rays.
- **decide:** as field, but the target and state are decided at 3 Hz, staggered, while steering runs every step.

**µs per step, p50 / p95, native (interpreted in brackets):**

| Predators | rays | rays, staggered | field | decide |
|---|---|---|---|---|
| 20 | 17 / 81 (22 / 89) | 26 / 36 | 29 / 36 | 15 / 21 |
| 100 | 85 / 440 (114 / 538) | 139 / 219 | 91 / 103 | 47 / 72 |
| 400 | 353 / 1,950 (472 / 2,329) | 590 / 833 | 360 / 428 | 160 / 243 |
| 1,000 | 879 / 4,959 (1,211 / 5,991) | 1,387 / 2,106 | 888 / 1,064 | 407 / 578 |

**What it shows:**
- At the game's 20 hunters, AI costs almost nothing: under 0.1 ms a step.
- The as-built p95 is 5× its p50, because every predator raycasts on the same steps. Staggering the timers cuts the p95 2.4×.
- Fields cut it 4.7×, and splitting decisions from steering cuts it 8.6×.
- About 0.4–0.9 µs per predator a step is left without rays: the shark search and the `CFrame.fromAxisAngle` turn.

## 6. Interest management and packet building (headless)

20 players in 6 groups; 500–5,000 streamed entities, three quarters of them near players. Every tick, each player's packet is built from the 10-byte records within 200 studs, capped at 95 records (950 B), with the rest counted as deferred.
- **naive:** each player checks every entity's distance and encodes its own buffer.
- **cells:** a counting sort into 128-stud columns, each column encoded once into a shared buffer, and each player's packet copied together from the nearby columns with `buffer.copy`.

| Entities | Way | µs per tick, native p50 / p95 | Interpreted p50 / p95 | Records a player a tick | Deferred | B/s a player at 10 Hz |
|---|---|---|---|---|---|---|
| 500 | naive | 85 / 99 | 441 / 653 | 50 | 0 | 5,021 |
| 500 | cells | 113 / 125 | 291 / 420 | 65 | 2 | 6,521 |
| 2,000 | naive | 307 / 335 | 1,511 / 1,986 | 87 | 114 | 8,669 |
| 2,000 | cells | 355 / 468 | 747 / 1,061 | 91 | 180 | 9,144 |
| 5,000 | naive | 758 / 851 | 3,426 / 4,276 | 95 | 401 | 9,489 |
| 5,000 | cells | 721 / 912 | 1,739 / 2,331 | 95 | 577 | 9,500 |

**What it shows:**
- On a native server, per-player scanning and encoding is as cheap as sharing encoded columns up to about 5,000 entities: under 0.35 ms a tick at 2,000. Sharing pays off only in interpreted code or at larger scale.
- The column version sends whole columns, so 4–30% more records than the exact radius.
- The 950-byte cap binds from about 1,000 streamed entities near 20 players. Deferral (a priority accumulator) and rates by distance matter more than how the packets are built.
