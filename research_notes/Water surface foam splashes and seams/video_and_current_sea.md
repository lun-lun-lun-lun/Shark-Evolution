# What the video shows, and what in the game draws it

First-hand notes, 2026-11-24. Not web research: this is the developer's recording read frame by frame, set beside a reading of the game's own water code and wiki. The report's recommendations should be tied to these.

## The developer's words (2026-11-24)

> The water surface in my game looks unrealistic. There are particles/decals on top that dont.. they dont seem to be painted on/a convincing part of the water surface the same way the white texture of the crest of waves are. For example theres flat wave particles I can see turning weirdly, splashes have a circular particle effect and flat 2d splash particle that doesnt look very 3D. Also the water movement doesnt seem to react to big impacts, but idk if that'd be performance anyway. I also sometimes see seams or 'lag/frame skipping' in the water. Do research on how to make realistic water.

Note what they like: the white on wave crests, which "seems painted on / a convincing part of the water surface". That is the bar every other mark on the water has to meet.

## The recording

`C:\Users\surge\Videos\2026-11-24 16-20-28.mp4`: 1920 x 1080, 60 frames a second, 32.7 s. A Studio playtest on a PC (the game view is about 1344 x 551 px of the frame), a small shark at the surface of the lagoon, the camera above and behind it, often looking steeply down. Stills are in `frames/` beside this file.

| Time | What is on screen | Still |
|---|---|---|
| 8.6 to 9.7 s | A wave crest nearest the camera shows flat triangular facets with straight edges; white foam follows it and looks right. | `frames/crest_facets_8.6s.jpg` |
| 10.9 s | A broad patch of white lace lies on the water at the lower left, with hard bright edges, beside water that has none. | `frames/foam_patch_10.9s.jpg` |
| 17.2 to 18.0 s, 21.0 s | A thin, perfectly circular ring of white dashes, about ten shark lengths across, lies flat on the water at one height and cuts across the waves under it; a white disc sits in its middle. It reads as a circle drawn on the screen. | `frames/ring_17.7s.jpg`, `frames/ring_strip_21.0s.jpg` |
| 29.6 to 30.3 s | The shark breaches. A white fan-shaped card with a dead straight lower edge stands on the water; a round cluster of white balls sits beside it; then large matt white ovals fly at the camera. Nothing has thickness, nothing hides anything else, and the water under it keeps its shape. | `frames/splash_30.0s.jpg`, `frames/splash_strip_29.6s.jpg` |
| 30.0 s | A straight line runs from the upper left toward the middle of the view. On one side the water is darker and smooth, on the other brighter with fine glitter. No gap: a change of look along a tile edge. | `frames/splash_30.0s.jpg` |

### Measured: one layer of the water steps at about 16 Hz

With the camera still (5.6 to 6.3 s), the mean absolute change per frame of small patches of near water (64 x 64 px, grey levels 0 to 255) was 3 to 6 on most frames with a spike of 8.7 to 10.5 on about every fourth frame (frames 348, 352, 356, 359, 363, 367, 371, 374, 378 of the recording). That is a beat of 15 to 16 Hz under motion that is otherwise smooth at 60. It matches `RIPPLE_HZ` 16: the fine ripples are 32 normal-map materials swapped on every tile, with a hard cut from one to the next.

### Measured: frames are also unevenly paced when the camera turns

Over the whole recording 14 frames repeated the one before (runs of 1 to 3). With the camera turning at a steady rate (21.0 to 21.3 s) the picture's shift from frame to frame was 21, 18, 12, 21, 19, 20, 17, 17, 17, 24, 12, 18, 17, 16, 6, 24 px: short frames followed by long ones. That is the whole picture, not the water alone, and a screen recording of Studio can't say whether the game or the capture dropped the frame. It needs a look with the frame probe (`tools/perf_playtest.py`) before anything is blamed.

### Not identified from the video alone

"Flat wave particles I can see turning weirdly" can't be pinned to one emitter from stills. By the code (below) the candidates are the particle whitecaps and the wake's foam particles: flat sprites whose facing follows their velocity, on anchors that drift by the old swell's direction. Turning each off in Studio (one at a time) would say which.

## What draws each thing today

From `wiki/systems/water.md` and the water's code (`prototypes/water-bakeoff/src/client/Water/`: `OceanTiles.luau`, `Splashes.luau`, `Foam.luau`, `Whitecaps.luau`, `Droplets.luau`, `Surface.luau`; `src/shared/Water/OceanConfig.luau`).

### The surface

- A quadtree of EditableMesh tiles on a fixed world grid: 6 levels, each tile 8 x 8 quads (81 vertices, 128 triangles). Level 0 tiles are 64 studs wide, a vertex every 8 studs, doubling to 2,048 studs. Drawn to 3,000 studs. Pool of 120, 150, 168 or 200 tiles by quality level; one draw call a tile.
- Heights and normals from a baked JONSWAP FFT field: 32 x 32 samples at 8 studs (a 256-stud repeat), 192 snapshots over a 24 s loop, blended. The server bakes the same field and the game's rules read it (`Swell.height`); what is drawn must never change it.
- Where levels meet: no skirts and no stitching. A CDLOD-style morph on the CPU: over the last 0.3 of a level's reach (`MORPH_BAND`) vertices slide onto the coarser grid.
- Written when: the nearest level every frame, the next every 2 frames (1 at the top quality level), each level out half as often again; over a budget of 0.6, 1.0, 1.8 or 2.6 ms a frame the writes are spread across frames. A level decides its splits from the camera position kept at its last write. The wiki admits cracks of about 1.3 studs for one frame between near and far groups of levels, 2.1 studs when over budget.
- Fine ripples: the Salt material with 32 MaterialVariants swapped at 16 Hz on every tile; from level 2 out a still ripple four times larger. A MaterialVariant can't load a local texture, so any new ripple frame is an upload.
- Nothing changes the surface's shape but the field: "no rogue waves and no splash heave" on the tiles. The older swell patch had a heave (`Ripples.luau`), applied to its bones only.

### Crest foam (the part the developer finds convincing)

- Vertex colours: a height ramp whitened in 8 steps by the field's foam, which is the Jacobian's squeeze (starts below 0.66 of the rest area, full at 0.2, fades over 2.2 s).
- The foam layer: a second pool of EditableMesh tiles (0, 24, 40, 40 by quality level) on the nearest 0, 1, 2, 2 levels, 0.15 studs above the water, Fabric material with a white lace in `TextureID`. Its UVs are each vertex's rest position, so the lace moves and stretches with the water, and it fades in by vertex alpha where the field's foam or the crest term says. It was a Decal for a day (2026-11-11 to 12) and was dropped because it "turned and shifted" in straight-edged pieces.

Why it convinces: it is the same mesh as the water (so it bends over every wave and is hidden behind crests), its amount comes from the waves themselves, it is lit like the water, and it has no outline of its own.

### Everything else on the surface (the parts that don't)

| Thing | Built from | Facing | Follows the waves after it appears? |
|---|---|---|---|
| Whitecap patches (quality levels 2 and 3 only; 40 random tests a second, 25 to 200 studs off) | 2 to 4 ParticleEmitter patches, a 4 x 4 one-shot flipbook, on anchor parts | `VelocityPerpendicular` (flat, turned by velocity) | The anchor is moved to the surface height by script, but drifts by the OLD swell's direction and speed (`WAVE_DIR[1]`, `WAVE_SPEED[1]`), not the FFT field's wind. Flat: no bend, one tilt. |
| Splash: sheets | ParticleEmitter, `FxSheet`, 0.8 to 1.2 s | `FacingCameraWorldUp` (an upright card turned toward the camera) | No. From above it is a card standing on the water, its bottom edge a straight line. |
| Splash: droplets, spray, mist, bubbles | ParticleEmitters; droplets `VelocityParallel` | toward the camera | No |
| Splash: droplet parts | up to 14 of a pool of 64 Parts with a SpecialMesh, 0.45 to 1.1 studs, thrown at 24 to 52 studs a second | solid | Freed when they fall through the surface |
| Splash: ring | ParticleEmitter, `FxFoamRing`, 2.2 to 2.8 s | `VelocityPerpendicular` | Given the surface's vertical speed when emitted, then drifts off it by up to about 2 studs. One height, one tilt, a perfect circle. |
| Splash: lingering foam | 2 flipbook patches (`FxFoamAge`) on an anchor, 4 to 6 s | flat | The anchor follows the height; the patch doesn't bend. |
| Wake: the V | a Trail, `FaceCamera` false, 1.6 s, from speed 6 | flat ribbon | Laid at the height the shark was at |
| Wake: fast | a foam-strip Trail (0.8 s), flat `FxFoamAge` particles (1.6 to 2.4 s, 3 to 8 studs), bow spray, from speed 40 | flat | No |
| Coast foam | flat Beams, pool of 40 | flat | No |

A splash is fired when a probe at the shark's snout, middle or tail crosses the surface faster than 8 studs a second (0.3 s cooldown, checks at 30 Hz, a pool of 12 splashes). The swim effects (`src/client/Look/SwimFx.luau`) are under water only.

## Limits any change has to respect

- No custom shaders and no Terrain water. Everything is CPU vertex writes, stock materials and textures, particles, Trails and Beams.
- Phones first: 2 to 3 GB of RAM, iPhones interpret Luau. The sea's write budget is 0.6 to 2.6 ms a frame by quality level, and its EditableMesh memory 15 to 30 MiB of an 80 MiB budget (a fixed copy of a tile is about 129 KiB; a blank growable mesh is charged a flat 10 MiB).
- What is cosmetic takes its numbers from the quality level and skips what's out of view; nothing that decides the game reads it. Whatever is pooled says when it lets go.
- Gameplay reads the baked field. A cosmetic change to the drawn surface must not move the height the rules use, and each client must be able to make it for itself from an event and the clock.
- Every new texture is an upload to Roblox under the developer's account: each one is shown to them flat and needs their yes. Roblox's own catalogue textures need no upload.
- Nothing about the sea has been measured on a phone yet.
