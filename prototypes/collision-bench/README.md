# Collision bench

Times Roblox's own spatial queries against our own collision tests in Luau, with shapes limited to spheres, oriented boxes and slopes. It answers one question: would taking collisions off the engine make the game faster?

```bash
python prototypes/collision-bench/tools/run.py
```

It takes about 40 s and needs Studio installed, Rojo, and the saved test tank's map (`.cache/place/Test1/Workspace.Map.rbxm`, from `tools/place_split.luau`). It builds a throwaway place and runs it in Studio's RunScript task, beside any open Studio window. Nothing in an open place changes and nothing is uploaded.

## What's in it

- `src/Collide.luau`: the tests. A static world of spheres, boxes and slopes in a tree of bounding boxes, with rays, swept spheres and sphere overlaps against it. Moving boxes (hurtboxes) are plain arrays, tested one against all: sphere against box, and box against box by the separating axis test. Nothing allocates per query.
- `src/Bench.luau`: the jobs. Each runs as a batch, eight times, and the middle time of the last seven is kept. `Collide` is timed twice: compiled (`--!native`, as servers and Android run Luau) and interpreted (as iPhones do).
- `tools/run.py`: builds the place, runs it, prints the table. `--json FILE` keeps the rows.
- `results-2026-11-10.json`: the rows from the third run on the day below.

## What it found (2026-11-10)

On a PC (i7-12700F), in Studio's edit-mode DataModel, three runs. Microseconds, lower is better.

Against the test tank's map (2,472 collidable parts: 2,306 blocks, 145 cylinders taken as their boxes, 16 balls, 4 wedges):

| Query | Roblox | Ours, compiled | Ours, interpreted |
|---|---|---|---|
| Ray straight down, 60 studs | 3.1 to 4.1 | 1.2 to 1.3 | 6.7 to 7.2 |
| Ray any way, 40 studs | 3.6 to 4.3 | 1.3 | 6.7 to 7.2 |
| Sphere swept 4 studs (a frame's travel) | 3.0 to 3.5 | 1.0 to 1.2 | 5.5 to 5.6 |
| Sphere swept 40 studs | 5.2 to 5.7 | 1.3 to 1.4 | 6.6 to 6.9 |
| Sphere overlap, radius 1.2 | 1.3 to 1.9 | 0.7 to 0.8 | 3.1 to 3.5 |
| Sphere overlap, radius 6 | 5.3 to 5.9 | 1.0 to 1.1 | 4.3 to 4.4 |

A field of 1,500 slopes gave the same picture (rays 3.0 to 3.9 against 1.1 to 1.4 compiled and 6.2 to 7.1 interpreted).

Shark-sized hurtboxes that move, as anchored Parts Roblox queries and as our arrays. A tick or a frame, in microseconds:

| Job | Count | Roblox | Ours, compiled | Ours, interpreted |
|---|---|---|---|---|
| Every mouth against every body | 20 | 105 to 152 (16 to 29 by bounding boxes) | 2.9 to 4.0 | 15 to 18 |
| | 200 | 1,400 to 2,160 (184 to 321) | 218 to 262 | 1,330 to 1,530 |
| | 1,000 | 7,800 to 10,600 (1,300 to 2,600) | 5,500 to 8,300 | 34,000 to 41,000 |
| Every body against every body | 20 | 19 to 24 | 7.5 to 11 | 29 to 31 |
| | 200 | 201 to 229 (1,941 once) | 650 to 860 | 2,500 to 3,100 |
| | 1,000 | 1,700 to 2,600 | 18,000 to 19,700 | 69,000 |
| Move them all | 20 | 50 to 56 | 0.4 | 0.7 to 1.0 |
| | 200 | 615 to 720 | 2.8 | 6.1 to 7.2 |
| | 1,000 | 5,500 to 6,200 | 13 to 14 | 31 to 44 |

So:

- **Compiled, our tests beat the engine's queries** by 2 to 6 times against a static world.
- **Interpreted, they lose** by up to 2 times, except a big overlap.
- **Either way a query is a few microseconds.** A shark's own step (one overlap, one short sweep, one ray down) is 3 µs compiled or 16 µs interpreted against 8 µs of Roblox's queries.
- **The real gap is in moving things.** A hurtbox that's a Part costs 2.5 to 6 µs a frame just to move; one that's data costs 0.01 to 0.05.
- **One against all is fine for a server's worth of sharks** and stops being fine between 200 and 1,000, where it needs a broad phase of its own (the tree here is for a static world: building it over the map took 6 to 8 ms).

## How far the answers agree

- **Rays** give Roblox's answer 98.2% and 99.2% of the time on the map (within 0.05 studs, or both miss), where cylinders are taken as boxes, and 100% on slopes.
- **Swept spheres** are within 0.15 studs 93% to 97% of the time on the map and 87% to 97% on slopes. Ours grows each shape by the sphere's radius with square corners, so near an edge it stops early: the safe side.
- **Overlaps** agree 99.8% to 100% on the map. On slopes 89% and 94%: Roblox's `GetPartBoundsInRadius` goes by each part's bounding box and ours by the shape.
- **Hurtboxes** gave the same hit counts in every run.

## What it doesn't show

- **A phone.** These are one PC's times. Interpreted Luau on this PC stands in for an iPhone's way of running it, not for its speed.
- **The physics step.** A query isn't a simulation. What Roblox's physics costs the game is measured separately in `wiki/systems/testing-and-performance.md`: 0.15 to 0.46 ms a frame on the client, of which 20 sharks' boxes are about 0.06.
- **Collision response.** Nothing here slides a shark along a wall or keeps it out of the seabed.
- **Bolt**, the library this was asked about. It wasn't downloaded or run; its page says it has hand-written tests for these same shapes and falls back to GJK for others.
