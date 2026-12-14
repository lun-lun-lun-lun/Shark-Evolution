# Water physics tests

Tests of richer water for [wiki/systems/water.md](../../wiki/systems/water.md): whether finer, moving water is cheaper drawn with parts, Terrain voxels, bones or an EditableMesh, and what rogue waves, thrown water and flowing water look like and cost on the game's water. The modules themselves live with the rest of the water: `src/shared/Water/Rogue.luau` (copied to `../water-bakeoff/src/shared/Water/`), and `Flow.luau` and `Droplets.luau` in `../water-bakeoff/src/client/Water/`.

These are PC numbers (Studio on the developer's PC). They compare methods with each other; they aren't phone measurements.

## What's here

| File | What it does |
|---|---|
| `race.py`, `src/Race.luau` | The water-drawing race: one flowing-water simulation (`Flow`) in a 96-stud tank (a pool fed by the sea, a beach, a sill and a basin, with craters dug every 0.8 s and two surges), drawn each frame by bones in tiles of the swell patch, one EditableMesh, a part per cell (see-through or opaque) or Terrain water written as voxels, at 2-stud and 1-stud cells. Records frame time, the simulation's and the drawing's script time and the engine's stats per method, and screenshots each |
| `assets/WaterPatch.rbxm` | The game's swell patch (two skinned meshes, 170 bones), exported from the Shark Playtest place with `SerializationService`, for the bones method. Its meshes are asset ids on the developer's account |
| `push_playtest.py` | Puts the bake-off's water code and the map's client into a copy of the game on the map that's open in Studio, in edit mode, without the Rojo plugin. Saves and publishes nothing |
| `rogue_playtest.py` | Plays that place, teleports the shark to open water, forces a rogue wave just ahead of it (Workspace's Studio-only `DevRogue` attribute), photographs it building, peaking and passing, times the rogue-wave code, then leaps and photographs the thrown droplets |
| `droplet_timing.py` | Times the droplets in Studio's client, with a separate copy of the module |
| `results/` | `race-native.json`, `race-interpreted.json` (every `--!native` line removed, as iPhones run it), `race-sequence.json`, `bay.json`, `bay-droplets.json`, `droplets.json` |
| `shots/` | `native/` (each race method), `sequence/` (the flow filling the basin, opaque), `bay/` (the rogue wave and the droplets on the game's water) |

## Run it

From this folder, with Studio installed and logged in as the developer (the patch's meshes are on that account):

- `python race.py` builds two places in a temporary folder (native and interpreted), opens each in Studio, plays it through Studio's MCP server and writes `results/race-<build>.json` and `shots/native/` (about 5 minutes each). A place already open gets this build's scripts pushed in first. `python race.py sequence` runs only the flow sequence, opaque, into `shots/sequence/`.
- With the game on the map open in Studio (the Shark Playtest place, or Place1 after `prototypes/map/tools/game.py`): `SE_STUDIO_NAME="Shark Playtest" python push_playtest.py`, then `SE_STUDIO_NAME="Shark Playtest" python rogue_playtest.py` (or `... rogue_playtest.py droplets` for only the leap), and `SE_STUDIO_NAME="Shark Playtest" python droplet_timing.py`.

## Results (2026-11-03)

The full tables are in the water page's [Water drawing race](../../wiki/systems/water.md#water-drawing-race-2026-11-03) and the [Rogue waves](../../wiki/systems/water.md#rogue-waves-prototype), [Thrown water](../../wiki/systems/water.md#thrown-water-prototype) and [Flowing water](../../wiki/systems/water.md#flowing-water-prototype) sections. In short: bones and an EditableMesh cost about the same per point drawn, parts two to three times more and look blocky, and Terrain water is cheap per voxel but coarse (4-stud cells), keeps 37 MB of graphics memory and can't be shaped wave by wave.

## Limits

- Studio's play mode on a PC hides GPU costs a phone would pay, and Studio moves parts and bones several times slower than the phone's player did in the entity bench, so the ratios between methods matter more than the absolute numbers.
- The bones method tiles the whole 4,608-triangle swell patch, so it draws far more triangles than a purpose-made tile would.
- Nothing here has run on a phone yet.
