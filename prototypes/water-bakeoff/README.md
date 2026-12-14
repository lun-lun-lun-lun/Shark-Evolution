# Water bake-off prototype

A throwaway test place that runs every water variant from [wiki/systems/water.md](../../wiki/systems/water.md) along one scripted camera route, so they can be compared side by side. It is the only place allowed Terrain water, and it never ships.

| Variant | What runs |
|---|---|
| Off | No water surface (the baseline) |
| M0 | Mesh water, tier 0: one 384-stud swell patch that steps with the camera, framed by plain parts out to the haze; Terrain water's kind of ripples, a 32-frame normal-map loop played by switching each part's material variant; half see-through over depth sheets, with splashes and wakes. Gameplay follows the swell, so tier 0 draws it too, with untilted bones at a lower rate |
| M1 | Tier 1: the swell's full form, peaked waves up to about 9 studs high drawn by bones that are lifted, tilted to the slope and shifted towards the crests, with whitecaps on the crests, foam along the island's shore, and big splashes heaving the water (a dent that rebounds and a ring that runs out) |
| M2 | Tier 2: updates the bones more often, with more foam and a glow under fresh foam |
| T | Terrain water from the seabed to sea level, with the same particle splashes |

Every variant also gets the underwater depth zones, marine snow, drifting bubbles and sun rays, and the same splashes and wakes; the mesh variants add the Snell's-window disc and a glow for the sun under their opaque underside. In the skim, above-water and boost legs the stand-in shark rides the drawn swell, and in skim and boost the camera does too, so the bigger waves don't wash over them. Earlier rounds' recordings are kept: `recordings/v1` (with an M1s variant, tier 1 with the drift off), `recordings/v2` (a stylized, opaque surface with swirling streaks) and `recordings/v3` (Terrain water's look baked into a static texture that slid with the tiles) and `recordings/v4` (the ripple loop on a 5 × 5 grid of skinned tiles, whose frame switches cost a 3–5 ms render spike) and `recordings/v5` (the 192-stud patch with a gentle swell and the first splashes). `recordings/v4-tuning` holds the single-variant runs used to tune round 4 against round 3's Terrain stills, and `recordings/v6-tuning` the runs used to tune round 6, including a first full run in which the sun rays didn't draw, `recordings/v7-rays` the M1 runs that rebuilt the sun rays, with a before-and-after sheet, `recordings/v8-foam` the runs that rebuilt the foam, and `recordings/v9-optimize` the runs that measured the water code's optimization (`base1` at server time, then `base2` and `opt` with the clock below, side by side in `compare_*.png`).

The route has eight legs: deep cruise, surface skim from below, sun rays from 16 studs down, looking towards the sun and then turning away from it, breaches seen from above, following a breach through the surface, above water towards the sun, foam (whitecaps, the island's shore and a fast wake, from 15 studs up), and a boost run. Rounds up to the fifth had six; the rays leg came in the sixth and the foam leg after it. A full run takes about 8 minutes, and `tools/record.py run` records 510 s by default.

## Run it

1. `python tools/make_tile.py` writes `assets/WaterPatch.glb`: a 384-stud swell patch with 169 bones 32 studs apart, as two skinned meshes (WaterTop and WaterBottom) that share one skeleton, with no textures.
2. `python tools/make_flipbook.py` writes the ripple loop: `assets/WaterFlipbook.glb` (32 normal-map frames, three roughness maps and a glow mask) and `assets/WaterFlipbookColour.glb` (the same 32 frames baked into colour maps, for the lowest graphics level). It prints the frames' statistics next to the numbers measured from Terrain water's own frames. A fixed seed means rerunning writes the same frames.
3. `python tools/make_fx_textures.py` writes `assets/WaterFx.glb`: the splash, foam, wake, shore, bubble and sun-ray textures, drawn after real footage, with a preview in `assets/WaterFx_preview.png`. Each texture draws from its own seed, so changing one leaves the others' images alone, and Studio's importer keeps the ids of images it has seen before; re-run step 7 after every import all the same.
4. Run `rojo serve` in this folder, then click Connect in Studio's Rojo plugin.
5. In Studio, import `assets/WaterPatch.glb`, `assets/WaterFlipbook.glb`, `assets/WaterFlipbookColour.glb` and `assets/WaterFx.glb` with the 3D Importer, with Upload to Roblox off. The importer still uploads every mesh and texture as an asset on your account, and new textures don't load for a few minutes while Roblox processes and moderates them. Leave the `WaterPatch` model in Workspace; the server moves it to ReplicatedStorage when play starts. Without it, the mesh variants fall back to a flat patch with no swell.
6. Print the uploaded texture ids with the command-bar line at the top of `tools/flipbook_variants.py`, then run `python tools/flipbook_variants.py`. It reads the ids from Studio's log and writes `assets/WaterFlipbook.model.json`: 64 MaterialVariants (tops and undersides, 32 frames each), which Rojo puts in `MaterialService.WaterFlipbook`. The ids belong to the account that imported the textures, so anyone else must re-import and rerun this step. Without the variants, the surface shows plain colour with no ripples.
7. Do the same for the effect textures with the line at the top of `tools/fx_textures.py`, then run `python tools/fx_textures.py`. It writes `src/client/Water/FxTextures.luau`. Move the imported `WaterFx` model out of Workspace (to ServerStorage, say), or its squares show in the scene.
8. Press Play. The HUD names each variant and leg, and every leg prints a `BAKEOFF|...` line with frame time, water code time and memory. The water code's time is also split by part, each as a mean and a p95: `fx` (the camera's surface height, the look and the underwater dressing, timed apart from the water code), `surface`, `splashes`, `whitecaps`, `foam` and `shore`.

The water's clock counts from the run's start (`BakeoffStart`), which every client shares, so every run shows the same waves at the same moment and two recordings can be compared frame by frame. Splashes, whitecaps and other particles stay random.

Set `ONLY` in `src/shared/Bakeoff/BakeoffConfig.luau` to run a single variant. The server removes a default `Baseplate` and `SpawnLocation` during play, because the baseplate sits exactly at sea level; the saved place keeps them.

Graphics level: a Studio playtest renders at the in-game Graphics Quality setting (Esc, Settings, Graphics Quality). Studio's `Rendering.QualityLevel` and `EditQualityLevel` don't change it, and scripts can't set it.

## Record it

With Studio maximised and uncovered:

1. `python tools/record.py run --label high` waits for the magenta corner markers during the intro, then records the viewport with the ffmpeg bundled in imageio-ffmpeg.
2. `python tools/record.py split --label high` finds the Studio log holding the run's `BAKEOFF_MARK` lines. It cuts one clip per variant, one still per leg, a contact sheet (`recordings/contact_high.png`) and `results_high.json`. If another window covers the right side of the viewport, pass `--width N` to keep only the left N pixels.
3. `python tools/report.py high low` builds `recordings/index.html` with every clip, still and the per-variant numbers.

Numbers from Studio on a PC compare variants with each other; they say nothing about phones. Studio also carries memory over between playtests, so memory differences are only rough. Phone numbers go in [testing-and-performance](../../wiki/systems/testing-and-performance.md#measurements).
