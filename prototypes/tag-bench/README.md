# Tag benchmark

What it costs to tag many moving things, such as a rarity tag reading "1 in 180,000 / Megalodon" over each fish, with each of six methods, and what each method still draws at each graphics level. The results are recorded in [testing-and-performance](../../wiki/systems/testing-and-performance.md#measurements), and the rules drawn from them in [ui](../../wiki/systems/ui.md#engine-and-budgets) and [rendering](../../wiki/systems/rendering.md).

## Methods

| Name | What it is |
|---|---|
| `none` | The moving entities alone, the baseline |
| `bb_text` | A BillboardGui with two TextLabels, the odds and the name |
| `bb_image` | A BillboardGui with one ImageLabel showing a pre-made image of both lines |
| `screen` | A ScreenGui label per entity, placed with `Camera:WorldToViewportPoint` every frame |
| `particle` | A ParticleEmitter per entity, `LockedToPart`, one particle from `Emit(1)` with `Lifetime` 100,000 |
| `particle_frozen` | The same, frozen with `TimeScale = 0` after `Emit(1)` |
| `particle_rate` | A steady stream (`Rate` 2, `Lifetime` 1), shown in the screenshots only |
| `quad_decal` | An invisible Part with a Decal of the image, turned to face the camera each frame in the entities' `BulkMoveTo` |
| `quad_plain` | The same quad without a texture: a stand-in for text built from geometry |

Each entity is a small anchored part circling its own point 30–240 studs in front of a fixed camera, moved with one `BulkMoveTo` a frame. Ten species' tags take turns.

## Run it

With Studio open, from this folder:

1. `rojo build default.project.json -o TagBench.rbxl` builds the empty test place (gitignored).
2. `python make_labels.py` draws the tag images into Studio's `content/textures/tagbench/`, where the place loads them as `rbxasset://` paths without uploading anything.
3. `python bench.py open` opens the place in Studio and waits for it; `python bench.py probe` checks the particle and quality settings.
4. `python bench.py perf` plays the place: a screenshot of each method, a check that frozen particles follow moving parts, then every method at 100, 300 and 1,000 entities, two rounds in opposite orders (about 7 minutes). It writes `results/results.json`; `python analyze.py` prints the table, and `python analyze.py show` makes a contact sheet of the screenshots.
5. `python bench.py vis` builds every method at 25, 50, 100, 200, 400 and 800 studs in edit mode (`visibility.luau`) and screenshots it at Editor Quality Levels 1 to 21; `python analyze.py vis` makes a contact sheet. Scripts can't set the in-game graphics level, and Roblox's particle docs suggest the editor level for testing.
6. `python life.py` checks how long a particle with `Lifetime` 100,000 really lasts.
7. `python make_labels.py clean` deletes the images from Studio's content folder.

The controller (`controller.luau`) runs in the Client datamodel through Studio's MCP server and takes its commands from the LocalPlayer's `BenchCmd` attribute. Screenshots go to `shots/` (gitignored); `results/` keeps the ones the wiki cites.

## Limits

- Studio's play mode stops at 240 fps, which hides costs smaller than the headroom: most of the 100- and 300-tag rows read as no cost.
- Studio's `Stats` read draw calls as 4–5, so draw calls weren't measured, and phones are where they matter most.
- Phone runs aren't set up: the controller is sent through Studio's MCP server, and the images exist only in Studio's content folder. A phone run needs the controller as a LocalScript, the images uploaded, and a published test place.
