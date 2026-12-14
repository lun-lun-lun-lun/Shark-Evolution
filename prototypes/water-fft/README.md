# FFT tile water

A replica of the water in tyridge77's "NewWater2026" video (https://youtu.be/BoBajX2WqsU), built to find out how it works, what it costs and whether it would suit this game. The findings, the spec and the measurements are in the water page's [FFT tile water](../../wiki/systems/water.md#fft-tile-water-prototype) section. It replaces nothing: the game's sea is still the swell patch.

The sea is a pool of small EditableMesh tiles, 9 × 9 vertices each, laid out as a quadtree round the camera out to 3,000 studs. Every vertex reads a looping FFT wave field baked once at the start. Levels of detail meet without cracks or pops, the tiles stay drawn past the engine's draw distance at low graphics levels, and a millisecond budget slows the far tiles first.

## What's here

| File | What it does |
|---|---|
| `../../src/shared/Water/OceanConfig.luau` | Every tunable number. The game's file: this place mounts it |
| `../../src/shared/Water/OceanField.luau` | The wave field: a JONSWAP spectrum, an inverse FFT a snapshot, a loop of snapshots with coarser copies, foam and surface slopes. Pure; with a place's sea swap on, the server and clients read gameplay's surface from it (`OceanField.height`, through `Swell.height`) |
| `../water-bakeoff/src/client/Water/OceanTiles.luau` | The tiles: the pool, the quadtree, the levels of detail, what's in view, the budget, the ripple frames. The map's water client's file: this place mounts it |
| `src/client/init.client.luau` | The test place's client: bakes (with the video's taller sea), starts the tiles, and takes orders from the tools through Workspace attributes |
| `../../tests/OceanField.spec.luau` | Lune specs for the field (10 checks), in the game's suite |
| `tools/run.py` | Builds the place in a temporary folder, opens it in its own Studio window, plays it, photographs it and measures it |
| `tools/make_textures.py` | Paints the foam lace (`assets/ocean_lace.png`) and a sheet to judge it by (`assets/preview.png`). Not uploaded: see Textures |
| `shots/sea/` | The sea from seven views at graphics level 10, with the uploaded lace |
| `shots/motion/` | Strips of the sea a quarter second apart, and under a camera gliding forward |
| `shots/lace_preview/` | The foam lace previewed from a local file, as each tile's own texture: the lace alone, without the ripple maps |
| `shots/quality/` | Graphics level 1: the sea without its ripple maps, and a row of posts every 250 studs that the engine stops drawing while the sea stays |
| `results/` | `perf-native.json` and `perf-interpreted.json` |

## Run it

From the repository root, with Studio installed:

- `lune run tests/run.luau` checks the wave field with no Studio, among the game's specs.
- `python prototypes/water-fft/tools/run.py open` builds the place and opens it in a new Studio window named WaterFft. `--interpreted` builds it with every `--!native` line removed, as iPhones run client code (WaterFftInterpreted).
- `python prototypes/water-fft/tools/run.py shots --name sea --time 5` plays it and photographs the views into `shots/sea/`.
- `python prototypes/water-fft/tools/run.py perf` flies the camera over the sea and prints the tiles' cost at each quality level, each beside a row with the sea frozen.
- `python prototypes/water-fft/tools/run.py push` puts changed scripts into the open place. A new script needs `open` again, since Studio's MCP server can't add one.
- `python prototypes/water-fft/tools/run.py close` ends that Studio window. It only ever ends the window it opened.

In the playing place, Workspace attributes drive it: `OceanQuality` (0 to 3), `OceanFreeze`, `OceanTime` (hold the sea's clock), `OceanFly` (fly the camera towards the sun), `OceanCam` (`"x y z  x y z"`, stand the camera and aim it). `OceanStats` reports tiles, vertices written and milliseconds twice a second.

## Textures

One image is uploaded: the first foam lace, at the developer's yes on 2026-11-11 (`rbxassetid://118813559511199`, in `assets/lace_id.txt`; the file is kept as `assets/ocean_lace_v1_uploaded.png`). `assets/ocean_lace.png` is a second lace, of uneven pools where the first was a net of polygons, uploaded at the developer's yes the same day (`rbxassetid://70767474854894`, which `assets/lace_id.txt` names). The ripples are the current water's own 32 frames, MaterialVariants over normal and roughness maps already on the developer's account (`../water-bakeoff/assets/WaterFlipbook.model.json`), built into the place with the lace as their colour map in place of their own.

`assets/ocean_foam.png` (`make_textures.py foam`) is a third image, not uploaded: the second lace's web as white foam with clear pools, for the sunlit sea's foam layer, which is a decal (wiki, The sunlit sea). `make_textures.py foam-local` copies it into Studio's content folder to try it; `upload-foam` uploads it, only at the developer's yes to that upload.

The foam lace (`assets/ocean_lace.png`) is one opaque texture, a white web on aqua, meant as the ripple frames' colour map. Its web sits mostly in the red channel, which the sea's own colours lack, so it only shows where a vertex is pale: the vertex colours mask it.

A SurfaceAppearance or MaterialVariant can't take a texture from a local file in a running client, so before the upload it was judged as each tile's own texture (`shots/lace_preview/`), which a local file is allowed for but which drops the ripple maps. `run.py open` builds with the id in `assets/lace_id.txt`, and `--lace none` without the lace. A changed lace is a new upload: `python tools/make_textures.py upload`, only at the developer's yes to that upload (AGENTS.md, Uploading to Roblox).

## Limits

- PC numbers, Studio play mode. Nothing here has run on a phone.
- The place is bare: a sky, the sea and a camera. The cost of the tiles beside the game's fish and sharks isn't measured.
- The underside is the top seen from below. The game's underside look, sun rays and Snell's window aren't here.
