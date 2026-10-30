# Water bake-off prototype

A throwaway test place that runs every water variant from [wiki/systems/water.md](../../wiki/systems/water.md) along one scripted camera route, so they can be compared side by side. It is the only place allowed Terrain water, and it never ships.

| Variant | What runs |
|---|---|
| Off | No water surface (the baseline) |
| M0 | Mesh tiles, tier 0: still surface with the look baked into colour and emissive, splashes and wakes |
| M1 | Tier 1: adds the bone swell, with bones tilted to the slope |
| M2 | Tier 2: adds the ripple drift and ripples from big splashes |
| T | Terrain water from the seabed to sea level, with the same particle splashes |

Every variant also gets the underwater depth zones, marine snow and light shafts; the mesh variants add the Snell's-window disc. The first round's recordings, which had an M1s variant (tier 1 with the drift off), are in `recordings/v1`.

The route has six legs: deep cruise, surface skim from below, breaches seen from above, following a breach through the surface, above water towards the sun, and a boost run.

## Run it

1. `python tools/make_tile.py` writes `assets/WaterTile.glb`: a 128-stud tile with 81 bones, as two skinned meshes (WaterTop and WaterBottom) that share one skeleton.
2. Run `rojo serve` in this folder, then click Connect in Studio's Rojo plugin.
3. In Studio, import `assets/WaterTile.glb` with the 3D Importer. Turn Upload to Roblox off for local testing. Leave the resulting model, named `WaterTile`, in Workspace; the server moves it to ReplicatedStorage when play starts. Without it, the mesh variants fall back to flat parts with no swell.
4. Press Play. The HUD names each variant and leg, and every leg prints a `BAKEOFF|...` line with frame time, water code time and memory.

Set `ONLY` in `src/shared/Bakeoff/BakeoffConfig.luau` to run a single variant. The server removes a default `Baseplate` and `SpawnLocation` during play, because the baseplate sits exactly at sea level; the saved place keeps them.

Graphics level: a Studio playtest renders at the in-game Graphics Quality setting (Esc, Settings, Graphics Quality). Studio's `Rendering.QualityLevel` and `EditQualityLevel` don't change it, and scripts can't set it.

## Record it

With Studio maximised and uncovered:

1. `python tools/record.py run --label high` waits for the magenta corner markers during the intro, then records the viewport with the ffmpeg bundled in imageio-ffmpeg.
2. `python tools/record.py split --label high` finds the Studio log holding the run's `BAKEOFF_MARK` lines. It cuts one clip per variant, one still per leg, a contact sheet (`recordings/contact_high.png`) and `results_high.json`. If another window covers the right side of the viewport, pass `--width N` to keep only the left N pixels.
3. `python tools/report.py high low` builds `recordings/index.html` with every clip, still and the per-variant numbers.

Numbers from Studio on a PC compare variants with each other; they say nothing about phones. Studio also carries memory over between playtests, so memory differences are only rough. Phone numbers go in [testing-and-performance](../../wiki/systems/testing-and-performance.md#measurements).
