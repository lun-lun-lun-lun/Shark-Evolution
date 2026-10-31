---
title: Water
status: planned
code: []
decisions: [D8, D15]
related: [rendering, shark-movement, animation, architecture, testing-and-performance]
last_verified: n/a (no code yet)
---

# Water

## Summary

There is no Terrain water ([D8](../decisions.md#d8-world-rendering)), so each client draws the sea surface itself: one skinned swell patch around the camera, framed by plain parts out to the haze, with one look from above and another from below, a swell of peaked, surfer-sized waves moved by bones, whitecaps breaking on the crests, foam that rides the swell and ages from dense churn to lace and islands, foam along shores, and splashes, wakes and bubbles made from pooled particles and shaped after real footage. The look copies Roblox Terrain water, matched against it in the bake-off. Its ripples work the way Terrain water's do, as a loop of normal-map frames, played by switching each part's material variant. The surface is half see-through from above, so players see fish and sharks under it, and opaque from below, where sun rays, Snell's window and a glow for the sun are drawn under it. Gameplay follows the swell ([D15](../decisions.md#d15-gameplay-follows-the-swell)): the sea surface is the swell's height, from one pure function that every client and the server compute from server time. Everything else is client-side decoration, so water sends nothing over the network. Water tiers scale the effects to the phone. Each ripple frame also has a colour map, so the ripples hold at the lowest graphics level, where Roblox drops normal maps; the evidence for baking is in the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md). The developer chose this mesh water over Terrain water after the bake-off's sixth round (2026-10-31), so D8 stands. Everything here beyond D8 is still a proposal; the bake-off's phone runs will set the water tiers.

## Spec

### Ownership [proposed]

- Gameplay's sea surface is the swell ([D15](../decisions.md#d15-gameplay-follows-the-swell)): `SEA_LEVEL_Y + Swell.height(x, z, t)`, not the flat plane `y = SEA_LEVEL_Y`. Client physics and the server's position checks use it to tell whether a shark is in the water, so what players see matches gameplay. The developer chose this over shrinking the waves to about ±2 studs (2026-10-31).
- The server reads only the swell's height. Ripples, splashes, wakes, whitecaps and the look are client-side visuals; splash, wake and whitecap detection read the drawn surface.
- The drawn surface fades the swell out between `SWELL_FULL_RADIUS` and `SWELL_ZERO_RADIUS` from the camera, but gameplay's doesn't, so a distant shark bobs on the swell over water drawn flat. Fog hides most of it.
- The swell is pure functions in `src/shared/` (`Swell.height` for gameplay's surface, `Swell.sample` for height, slope and sideways shift, `Swell.sampleRow` for a row of samples at once, `Swell.offset` for the plain height, `Swell.shift` for the plain shift), so every client and the server compute the same swell at the same server time, and Lune can test it. The surface, splashes, whitecaps, ripples and water tiers live in `src/client/`.

### Surface [proposed]

- **Swell patch:** one skinned square, `PATCH_SIZE` (384 studs) across, with a 13 × 13 grid of bones `BONE_SPACING` (32 studs) apart, at `SEA_LEVEL_Y`, and a vertex every 8 studs. It steps with the camera in whole `FLIPBOOK_STUDS`, so its centre is never more than half a step from the camera, and it reaches past `SWELL_ZERO_RADIUS` in every direction. Studio's importer took its 170 joints (2026-10-30).
- **Why 384 studs:** the earlier 192-stud patch, with bones 16 studs apart, faded the swell out 72 studs from the camera, so big waves would have shown as a mound around it. The same 169 bones spread 32 studs apart carry the swell more than twice as far for the same script time. The cost is resolution: bones 32 studs apart can only draw waves of 128 studs or more, and the ripple frames draw everything up to 32 studs, so waves between 32 and 128 studs long are missing.
- **Frame:** four plain parts around the patch, at sea level, out to `WATER_EXTENT` from it: a pinwheel of west, north, east and south, each 1152 × 1536 studs and reaching past one corner of the patch, so none passes Roblox's 2048-stud part limit. They step with the patch. The six parts before them (two halves west, two halves east, south, north) showed the same draw-call count in Studio, so the engine batches them, but took two more material changes at every ripple frame (2026-10-31).
- **Why one patch:** changing a skinned mesh's material is expensive, and the ripple frames change material 16 times a second. With the fourth round's 5 × 5 grid of skinned tiles, the render frame that switched them ran 3–5 ms slower in Studio, while one skinned tile or the plain parts cost nothing measurable. One patch keeps the swell and leaves one skinned mesh to switch.
- **Ripple alignment:** a variant maps onto a part, plain or skinned, from the part's corner, not in world space: two parts of different sizes showed the same pattern starting from their own corners (Studio, 2026-10-30). So every corner sits on the `FLIPBOOK_STUDS` grid: the patch's centre steps on it, and `PATCH_SIZE / 2` and `WATER_EXTENT` are multiples of it. The ripples then stay put in the world, seamless across all the parts.
- All parts are anchored, with CanCollide, CanTouch, CanQuery and CastShadow off. The patch and frame move in one `workspace:BulkMoveTo` call when the patch steps; the depth sheets move in a second call.
- From above, the frame takes the top's look; from below, the underside's. The frame parts switch material, colour and transparency when the camera crosses the surface, so one set of parts serves both sides.

### Look [proposed]

The target is Roblox Terrain water's look, compared in the bake-off stills from the same route (PC, 2026-10-30).

- **How Terrain water draws its ripples:** a loop of 24 normal-map frames that ship with the client (`normal_01`–`normal_25.dds` under `PlatformContent/pc/textures/water`; the 25th repeats the first), 256 × 256 pixels each. At the default `WaterWaveSpeed` of 10 the loop takes 2.0 s, and the ripples' main wavelength is about 6 studs (both measured from a top-down recording of Terrain water in Studio, 2026-10-30). A MaterialVariant can't load those `rbxasset://` files ("textures being unavailable"), so the mesh plays frames of its own.
- **Ripple frames:** `FLIPBOOK_FRAMES` frames, 256 × 256, from `tools/make_flipbook.py`: an ocean height field (a Phillips spectrum, the usual FFT-ocean model) made choppy by sideways displacement, so crests come out sharp. Every wave makes whole cycles across the tile and over the loop, so the frames tile and loop with no seam. They match Terrain water's frames on two counts:
  - Steepness: median slope 0.32, as Terrain water's; the 90th percentile is 0.64 against its 0.77.
  - Motion: the frames decorrelate over the loop as Terrain water's do. The correlation after 1/24, 3/24, 6/24 and 12/24 of the loop is 0.91, 0.51, 0.03 and −0.54, against 0.87, 0.43, 0.04 and −0.42.
  - Terrain water's frames measure a lot of fine detail, but it comes from thin, sharp crest lines and texture compression. Fine noise in its place looked like gravel, so the generator keeps broad waves and sharpens their crests instead.
- **Playing the loop:** each frame is a MaterialVariant in `MaterialService.WaterFlipbook`, in two sets: tops (base material `FLIPBOOK_TOP_MATERIAL`) and undersides (`FLIPBOOK_UNDER_MATERIAL`). At each frame step the client sets `MaterialVariant` on what the camera can see: the patch's top or its underside, and the four frame parts. The hidden side of the patch catches up when the camera crosses. The frames repeat every `FLIPBOOK_STUDS`, which makes their broad waves about 11 studs long and matched Terrain water's ripple size side by side in Studio better than 18 studs did. They play at `FLIPBOOK_HZ`, a 2-second loop. Nothing else in the game may use those two materials. Checked in Studio (2026-10-30):
  - A part's `MaterialVariant` takes effect immediately, on skinned MeshParts too. So does `MaterialService:SetBaseMaterialOverride`, which switches every part of a base material at once; on the old tile grid it cost the same as setting each part.
  - Variants may sit in a folder inside MaterialService.
  - A variant maps onto the flat patch mesh by `StudsPerTile` from the part's corner, as on a plain part.
  - A LocalScript may set a variant's `StudsPerTile`, `EmissiveStrength` and `EmissiveTint` [engine] (Roblox API dump), so the client sets them from `WaterConfig`. Its texture maps can only be set in Studio or through Rojo.
- **The patch** is two skinned meshes that share one skeleton: WaterTop (up-facing faces, the view from above) and WaterBottom (down-facing faces, the view from below). One set of bones moves both, at two draw calls. The asset, from `tools/make_tile.py`, carries no textures.
- **From above:** `TOP_COLOUR` with roughness 0.02. The normal frames give the sun's glitter path and the sky reflection, which move as the frames play.
- **The lowest graphics level** drops normal maps, which left the surface flat blue (Graphics Quality 1, 2026-10-30). So each top frame also has a colour map: a grey multiplier of `COLOUR_BASE` 0.8 with light streaks up to 1 along the frame's crests, softened by a 1.6-pixel blur. That is how Terrain water reads at that level: light crest streaks on blue. An earlier version shaded troughs dark instead and read as dark veins. The colour map averages 0.83, so `TOP_COLOUR` is that much brighter than the water should look.
- **From below:** `UNDERSIDE_COLOUR` with roughness 0.12, and no colour map, because Terrain water's underside is even at the lowest level. A down-facing face gets only ambient light, so a white glow mask, at `UNDERSIDE_GLOW` tinted `UNDERSIDE_GLOW_TINT`, gives most of its colour.
- **Reflectance:** set to 0.3 and 0.5, the fourth round's skinned tiles measured the same, so MeshParts appear to ignore it while plain parts don't. It stays 0 everywhere.
- **See-through:** the top is `SURFACE_TRANSPARENCY` see-through, so fish and sharks just under the surface show from above, as in Fisch. The underside is opaque (`UNDERSIDE_TRANSPARENCY` 0). Outside Snell's window real water mirrors the depths, and a see-through underside counts as nearer than the transparent things beneath it, so it was drawn over them: at 0.15 it hid the sun rays' upper halves (Studio, 2026-10-31). From below, the window and a glow for the sun are drawn under it ([rendering](rendering.md#depth-zones-proposed)). Earlier, at 0.3, the underside read almost white.
- **Depth sheet:** four opaque sheets of `DEPTH_SHEET_COLOUR`, `DEPTH_SHEET_DEPTH` studs below sea level, one per quarter around the patch, out to `WATER_EXTENT`. They show only while the camera is above the surface. They stand in for Terrain water's fade with depth, and they matter for two reasons:
  - Fog thickens with distance from the camera, not with depth under the surface, so without them the seabed and deep fish would show as if through air.
  - They set the colour seen through the surface, because the surface is half sheet.
  - Unlike Terrain water, the cut-off is hard: anything deeper than the sheet vanishes from above.
- **Tuning at run time:** part colours come from `WaterConfig`, and the client sets each variant's `StudsPerTile`, `EmissiveStrength` and `EmissiveTint` at start, so the look can be tuned, or changed per biome, without new textures.
- **Snell's window:** seen from below, the whole sky squeezes into a cone, so the surface shows a bright disc overhead. A flat Beam textured as a soft disc with a wavy edge adds it as light. It follows the camera three quarters of the way up to the drawn surface over it, with radius `SNELL_WINDOW_FACTOR` × its height above the camera (the same cone as at the surface), capped at `SNELL_WINDOW_MAX_RADIUS`. It fades in below `SNELL_WINDOW_MIN_DEPTH` under the drawn surface and dims with depth; Terrain water draws its own. A disc at a fixed height just under the deepest trough ended up right over a camera in a trough of the bigger swell and filled the screen white (Studio, 2026-10-30). The Neon disc before the Beam showed as a hard white ellipse and hid the sun (2026-10-31).
- Roblox has no custom shaders, so the surface can't refract, and shallow water can't fade into the seabed. Two refraction routes failed in Studio (2026-10-30): Glass can't be a MaterialVariant's base material ("not currently supported"), and Glass on the tile mesh, with its SurfaceAppearance, showed no distortion of a checkerboard below. Roblox's Glass refraction needs high graphics levels and isn't supported on phones anyway [engine] ([Materials](https://create.roblox.com/docs/parts/materials)).
- Decals now take normal maps and a script-settable `UVOffset` [engine] (Roblox API dump), which could scroll ripples with no frame swaps. But each such decal redraws the whole face it sits on: in one DevForum test, 40 on a part dropped a GTX 1050 Ti to 20 fps ([DevForum](https://devforum.roblox.com/t/decal-uvoffset-uvscale-causes-significant-performance-impact/4802916)). So the flipbook uses material swaps instead.
- Transparency costs more on phones than anything opaque [engine] ([Android materials guidance](https://developer.android.com/games/optimize/materials)), and the surface can cover half the screen. The bake-off must measure the see-through surface on phones.

### Swell [proposed]

Each wave has phase `θ = 2π / L × (D · (x, z) − C × t) + φ` at the sea's point (x, z) and server time `t`, and wave number `k = 2π / L`. Summed over the waves below, in studs:

- Height above `SEA_LEVEL_Y`: `h = Σ A × sin θ` (`Swell.offset`).
- Sideways shift towards the crests, as in a Gerstner wave: `Σ (S / k) × D × cos θ`, where `S` is the wave's steepness. Drawing the surface shifted gives peaked crests and wide troughs, as real waves have.
- Slope: `Σ A × k × D × cos θ`, divided by `max(1 − Σ S × sin θ, 0.3)`, because near a crest the shift squeezes the surface together and steepens it.

Use plain numbers rather than Vector3: Vector3 components are single-precision, too coarse for server time (about 1.7 × 10⁹ s).

At server time the phases pass 10⁸ radians, and the sine of an angle that large costs more to take: a sample took 170 ns, against 108 ns with `t` counted from a recent start (Studio, native code, 2026-10-31; 530 against 428 ns interpreted, as iPhones run it). The bake-off counts `t` from its start, `BakeoffStart`, which every client shares, so every run also shows the same waves at the same moment. The game's clock is an open question.

| Wave | A (amplitude) | L (wavelength) | C (speed) | D (direction, x z) | φ (phase) | S (steepness) |
|---|---|---|---|---|---|---|
| 1 | 4.5 studs | 256 studs | 14 studs/s | (1, 0) | 0 rad | 0.35 |
| 2 | 2.2 studs | 176 studs | 11 studs/s | (0.8, 0.6) | 2.1 rad | 0.25 |
| 3 | 1.2 studs | 128 studs | 9 studs/s | (0.5, −0.866) | 4.2 rad | 0.15 |
| 4 | 1 stud | 144 studs | 10 studs/s | (−0.3, 0.954) | 1.3 rad | 0.12 |

- The developer asked for actual, surfer-like waves (2026-10-30). The first wave is about 9 studs from trough to crest, against a 12-stud shark, and the four add up to 8.9 studs at most. Real wind waves are usually under 1/20 as tall as they are long, at most about 1/7; the first wave is about 1/28.
- Every wavelength is at least 4 × `BONE_SPACING`, so the bones can draw it. The steepnesses add up to 0.87, under 1, so the surface never folds over itself. The speeds are about 2.7× slower than deep-water dispersion (c = √(gλ/2π), taking 1 stud ≈ 0.28 m) on purpose: a heavy swell.
- Bones within `SWELL_ZERO_RADIUS` of the camera, at horizontal distance `r` from it, get `Bone.Transform = CFrame.new(up × height + east × shiftX + south × shiftZ) · rest⁻¹ · tilt · rest`, where `height = clamp(fade(r) × (h + ripples), −SURFACE_MAX_OFFSET, SURFACE_MAX_OFFSET)`, the shift is scaled by `fade(r)` too, `up`, `east` and `south` are the world axes in the bone's space, and `rest` is the bone's rest rotation. `tilt` turns world up onto the swell's normal (−∂h/∂x, 1, −∂h/∂z), using the slope above scaled by `fade`: moving bones only up and down leaves the surface lit as if flat. The client builds that as one CFrame from a position and a quaternion: the tilt turns by atan(s) about the level axis (−∂h/∂z, 0, ∂h/∂x) / s, where s is the steepness, and rest⁻¹ · tilt · rest is the same turn about that axis seen from the bone, `east × −∂h/∂z + south × ∂h/∂x`. The half angle's cosine and sine come from cos θ = 1 / √(1 + s²), with no trigonometry. It matches the CFrame chain to 4 × 10⁻⁷ and took 90 ns against 348 (Studio, native code; 157 against 385 interpreted, 2026-10-31). `fade` is 1 up to `SWELL_FULL_RADIUS`, 0 from `SWELL_ZERO_RADIUS`, and a smoothstep between. A long fade, from 56 to 168 studs, shrinks the waves gradually with distance; fading only from 112 studs left a mound of water around the camera against the flat sea beyond (PC stills, 2026-10-30). Ripples exist only at tier 2 and don't tilt.
- Updates go round-robin over the patch's bones: each frame writes one slice (a third of the bones at tier 1, half at tier 2), so the per-frame cost is steady. When the patch steps, every bone sits over a new point of the sea, so that frame writes all of them and the drawn swell doesn't jump. A slice's bones in one row are sampled together (`Swell.sampleRow`): each wave's sine and cosine are taken once for the row and carried from bone to bone by the angle-sum formulas. That agrees with `Swell.sample` to within 3 × 10⁻⁶ and took 98 ns a bone against 177 (410 against 530 interpreted).
- Bones beyond `SWELL_ZERO_RADIUS` stay flat. A bone is only written when its height or its shift changes by more than 0.003 studs; near a crest the height barely changes while the shift changes fastest.
- When the camera is deeper below `SEA_LEVEL_Y` than the fog distance, the surface can't be seen: stop bone updates and hide the surface until the camera rises back within range.
- **The height at a point:** the shift moves the sea's points sideways, so the point drawn over (x, z) is found by undoing the shift once: `h(x − shiftX(x, z), z − shiftZ(x, z))`. That is `Swell.height`, gameplay's surface, which the bake-off's stand-in sharks ride. `Surface.drawnHeight` is the same faded by distance from the camera, as drawn; crossing tests, splashes and foam use it. Both take the shift from the waves' cosines alone (`Swell.shift`) and the height from their sines alone (`Swell.offset`), eight sines and cosines in place of two full samples' sixteen, for bit-identical results in 220 ns against 353 (533 against 998 interpreted).

### Whitecaps (tiers 1–2) [proposed]

- Real whitecaps cover a few percent of the sea at most, on short, sharp stretches of crest, and their foam fades in about 1.5–5 s ([motion brief](../../research_notes/Game%20water%20interaction%20references/real_water_motion.md), 2026-10-30).
- `WHITECAP_HZ` times a second, the client picks a random point ahead of a camera above water, within ±52° of its heading and 15 to `WHITECAP_RADIUS` studs away. The point breaks with a chance of `WHITECAP_CHANCE` × c², where c runs from 0 in a deep trough to 1 on a crest 0.6 of the summed amplitudes high, by the sea's own height (`Swell.height`), not the drawn one, which flattens the swell with distance. In a simulation over 300 camera spots that gives about 1.9 whitecaps a second in view, 60% of them on crests; at a chance of 0.12 (1.3 a second), a 5-second window with none came up 1% of the time.
- A break lays a crest patch of foam ([Foam](#foam-proposed)) and throws two puffs of spray blown along the first wave's direction. An emitter emits where its attachment is at its next particle update, so a second crest breaking in the same frame throws its spray a frame later; thrown in the same frame, both sprays would come from the second crest (Studio, 2026-10-31).
- Whitecaps come from short wind waves breaking all over a rough sea, most often where the swell lifts and steepens them. Until 2026-10-31 a point broke only where the swell's four waves added up past 0.62 of their summed amplitudes. That is 4% of the sea on average, but such tall crests come in groups, so a camera saw none at all for long stretches: no whitecaps showed in any recording, and in one 5-second count none of 164 tests broke.
- Each test costs two swell samples.

### Foam [proposed]

Shaped after the developer's photos (a ship's wake, a breaking wave, a storm seen from above, a beach) and drone footage of beaches and a stormy sea (2026-10-31):

- Fresh foam is a dense, cloudy white churn with soft, veil-like gaps where the water shows through. As it ages the gaps grow and sharpen, so it opens into streaky lace, thins to threads and breaks into islands, thin parts first. Real whitecap foam does this over about 1.5–5 s ([motion brief](../../research_notes/Game%20water%20interaction%20references/real_water_motion.md)).
- Whitecap foam forms along the breaking crest and is left behind as the crest moves on, drawn out into streaks along the wind.
- On a beach the swash runs up as a bright, bubbly front edge with dense foam behind it, then drains back as lace; breaking waves just offshore leave bands of white water.

**Textures** (`tools/make_fx_textures.py`): every foam texture is built from the same layers: irregular, warped cells for the holes (fewer across than along, so holes are drawn out along the wind), fine specks, a little grain, cloudy shading and broad patchiness, and one function that turns an age and a density into foam.
  - `FxFoamAge`: a 4 × 4 flipbook of one patch ageing from churn to lace to islands and fading, 256² per frame, played once over each particle's life (`FlipbookMode` OneShot). Its leading edge (+x) is firmer than its ragged tail.
  - `FxFoamRing`, `FxFoamStrip`, `FxShore`: a lacy ring for splashes, white water for a fast wake (a dense middle opening to lace at the edges), and the swash along a waterline.
  - Earlier foam was marbled veins from warped noise, which read as marble rather than foam. A version with small round bubble cells read as a leopard print, and one with nearly solid fresh foam showed as a flat white blanket up close (Studio, 2026-10-31).

**Foam on the swell** (`Foam.luau`): free particles riding the swell drift off it after about 2 s, so whitecap and splash foam sits on anchors that ride it instead.
  - A pool of `FOAM_ANCHORS` anchor parts per tier. A patch takes a free anchor, or the one whose foam ends soonest. It sits `FOAM_LIFT` over the drawn surface, tilted with it, with its x axis along the wind, so the patches' firm edges face downwind.
  - Its patches are locked to the anchor (`LockedToPart`), so they ride the swell for their whole life. Each frame a third of the anchors move to the drawn surface under them, drifting downwind at `FOAM_DRIFT`, in one `BulkMoveTo`. Anchors past `SWELL_ZERO_RADIUS`, where the swell is drawn flat, don't move.
  - Crest foam: 5 patches spread up to 10 studs either way along the crest and up to 6 behind it, each 11 × (0.6–1.2) studs across, lasting 4–7 s. Splash foam: 2 patches over 2.5 studs either way and 2.5 behind, 8 × (0.6–1.2) studs, 4–6 s. A patch fades in over its first 6% of life and the flipbook thins it away.
  - The patches land anywhere on the anchor part, which the foam emitter sits on with a box shape: the part is sized to the kind's area and set back behind the spot, so the area's front edge lies where the crest broke. A locked emitter's particles stay on their attachment, wherever it moves, so the first build's patches, emitted from one attachment moved between them, all sat on the last patch's spot, one round blob per whitecap (Studio, 2026-10-31).
  - At tier 2, a faint turquoise glow `FOAM_GLOW_DEPTH` under the surface, where fresh foam pushed bubbles under, shows through the see-through top. A stronger one read as a flat cyan disc.
  - The patches are `FOAM_COLOUR`, a little under white, so sunlit foam keeps its shading instead of clipping to flat white, with `ZOffset` `FOAM_ZOFFSET` so they draw in front of the surface they lie on.

**Foam where the water meets something** (`Shore.luau`, tiers 1–2, above water within `SHORE_RANGE` of an island):
  - A swash line round an island's waterline: `SHORE_SEGMENTS` flat Beams, `SHORE_WIDTH` studs wide, their lace repeating every `SHORE_TILE` studs. The band's bright front edge sits where the drawn surface meets the sand, so the line runs up and down the beach with the swell: dense on the way up, lacier on the way back.
  - Surf: where a crest more than `SURF_HEIGHT` over sea level reaches the shore, a crest patch of foam 3–9 studs out, at most `SURF_RATE` a second per island.
  - A ring of lace round every sea stack and post that cuts the surface.
  - The prototype's island is a ball, so this finds the waterline from its radius. Real coastlines need their waterline stored with the map.
  - Each frame a quarter of the swash points and rings move to the drawn surface, the rings in one `BulkMoveTo`; out where the swell is drawn flat, a waterline is placed once and left. Each point's direction from the island's centre is worked out once.

**Splash and wake foam:** a splash's lingering foam is 2 crest-style patches on an anchor ([Splashes and wakes](#splashes-and-wakes-proposed)). A fast wake leaves the ageing flipbook as free particles, 1.6–2.4 s, short enough that they stay on the swell, beside its white-water strip.

**Findings (Studio, 2026-10-31):**
  - The scenery streams in from the server a part at a time, so the shore foam takes what has arrived and each part that arrives later. Looking once took the island and missed every post and stack.
  - A dock post is a cylinder lying along its x axis turned upright, so whether a part cuts the surface goes by its rotated extent, not `Size.Y`.
  - On a flat Beam the texture's +x side lies against the attachments' secondary axis, not along it: the swash's bright edge faced out to sea until it was flipped.
  - A ModuleScript required from the command bar is a separate copy from the running game's, so live foam can't be poked from there.


### Crossing the surface [proposed]

- Each frame, compare the camera's height with the drawn surface at the camera (`Surface.drawnHeight`), at every tier. Ripples are ignored.
- Switch to the underwater look when the camera is more than `CROSSING_HYSTERESIS` below that height, and back when it is more than `CROSSING_HYSTERESIS` above, so a camera skimming the surface doesn't flicker.
- The underwater look is the depth zones on the [rendering](rendering.md#depth-zones-proposed) page. The switch across the surface is instant; changes between depth zones tween over 1 s. The above-water look isn't designed yet.
- The same crossing switches the frame parts between the top's look and the underside's, and puts the current ripple frame on the side of the patch that has come into view.
- Crossing either way pulses a BlurEffect from size 6 to 0 over 0.3 s. A blur held for as long as the camera is underwater would hurt readability.
- Going under also moves the sun, client-side, to where it shows from under water: along the sunlight's refracted direction, so shadows fall along the sun rays. The `ClockTime` and `GeographicLatitude` that put it there come from Gauss-Newton steps against `Lighting:GetSunDirection()`, solved once for each above-water setting. Coming up restores the server's settings. Not with Terrain water, which draws its own underwater look; a day cycle would need the solve repeated as the sun moves.
- Going under also plays a burst of 30 bubbles from the splash pool in front of the camera.

### Splashes and wakes [proposed]

Shaped after real photos and footage (2026-10-30): a breaching shark throws up a tall, wide skirt of streaky spray, with droplets flung high and mist that hangs on; foam is a lacy web with holes and denser patches, not round blobs ([Foam](#foam-proposed)); a fin at cruising speed leaves a crisp V of light-catching ridges with no foam, and only a fast one turns the water white, with spray off the bow. The [motion brief](../../research_notes/Game%20water%20interaction%20references/real_water_motion.md) adds timings: a shark-sized splash takes about 1–2 s to rise and fall, foam fades in about 1.5–5 s, and bubbles of about 1 mm rise at 0.2–0.3 m/s.

- **Textures:** drawn by `tools/make_fx_textures.py`, white with alpha so the effects colour them, and uploaded through Studio's importer: a bubble, foam ageing from churn to lace, a ring of lacy foam, a foam strip, a shore's swash, a V of wake ridges, a fan of spray streaks, a droplet cluster, a single droplet, a curtain of light shafts, Snell's window, the sun's glow and a soft blob for the glow under fresh foam. Each texture draws from its own seed, taken from its name, so changing one leaves the others alone. A Trail's or Beam's texture runs along its length down the image (y) and across it along x (Studio, 2026-10-31), so the strip, V and shaft textures have their length down the image. Until then they were drawn along x, which turned them sideways: the foam strip's dense middle and the V's bright edges ran across the wakes.
- **Detection:** at 30 Hz, for the client's own shark and every shark within the fog distance of the camera. It uses root positions the client already has: its own physics, and engine replication for the rest. No remote events, so network quality doesn't affect splashes.
- **Probes:** each shark has probes along its body at `SPLASH_PROBES` (fractions of half its length: snout, middle, tail). Each probe has its own side (above or below the drawn surface over it), which flips only when the probe is more than `CROSSING_HYSTERESIS` past the surface, and its own cooldown. A long shark re-entering therefore throws a run of splashes along its body.
- **Trigger:** a flip makes a splash if the probe's vertical speed relative to the surface (height change since the last check ÷ time) is at least `SPLASH_MIN_SPEED`, and that probe's last splash was at least `SPLASH_COOLDOWN` ago.
- **Position:** where the probe's path crossed the surface, interpolated between its last two checks. A boosting shark moves about 5 studs between 30 Hz checks.
- **Strength:** `s = clamp(|vertical speed| / SPLASH_FULL_SPEED, 0, 1)`, picking one of three preallocated size and speed curves (small, medium, large), so a splash allocates nothing.
- **Pool:** `SPLASH_POOL` rigs. Each rig is three Attachments (on the surface, above it at the middle of the spray sheets, and 4 studs under it for bubbles) with six ParticleEmitters, all with `Rate = 0`. A probe's splash takes a free rig (or the oldest one), moves it, and calls `Emit`. Counts are a probe's share (`share` = 1 ÷ the number of probes) of one whole splash, so a full-body re-entry adds up to one splash's budget:

  | Layer | What it is | Particles |
  |---|---|---|
  | Sheets | The skirt of streaky spray, upright and facing the camera (`FacingCameraWorldUp`), growing 4–15 studs tall by strength over 0.8–1.2 s | 2 per probe at `s ≥ 0.6`, else 1 |
  | Droplets | Stretched along their flight (`VelocityParallel`), flung up and out, falling under gravity, 0.8–1.4 s | `max(1, round((4 + 18 × s) × share))` |
  | Spray | Clusters of fine droplets that spread and hang a moment, 0.7–1.1 s | `max(1, round((2 + 5 × s) × share))` |
  | Mist | Large, faint, slow puffs that give the splash volume and hang on, 1.6–2.6 s | `max(1, round((1 + 2 × s) × share))` |
  | Ring | A ring of lacy foam that spreads on the water and thins, 2.2–2.8 s | 1 |
  | Foam | Two patches ageing from churn to lace on an anchor that rides the swell ([Foam](#foam-proposed)), 4–6 s | One anchor per probe |
  | Bubbles | Dragged down on entry, then rising slowly and fading before they reach the air; downward crossings only | `max(1, round((4 + 16 × s) × share))` |

- **Near the camera:** a splash within 12 studs of the camera leaves out its sheets and mist. A camera following a shark through its own breach passed through them and the screen went white (Studio, 2026-10-30).
- **Flat particles:** the Ring layer and all foam use `Orientation = VelocityPerpendicular` [engine] ([ParticleOrientation](https://create.roblox.com/docs/reference/engine/enums/ParticleOrientation)) with a vertical velocity, so they lie flat on the water.
- **Riding the swell:** a particle can't follow the surface by itself. Lingering foam sits on anchors that do ([Foam](#foam-proposed)); the splash's ring and a wake's foam, which are short-lived, are given the drawn surface's vertical speed and acceleration where it emits, read from the drawn height 0.25 s before and after (`Surface.ride`). The foam then rises and falls with the swell; with 9-stud waves it drifts off the surface by up to about 2 studs by the end of a 5-second life, when it is nearly faded. Untested whether the particles flip when their velocity passes zero.
- **Particle budget:** about 70 particles per full splash, most of them short-lived. Keep particles few, large and short-lived, because overlapping transparent particles are what slows phones down. On mobile one emitter emits at most 100 particles per second [engine] ([particle emitters guide](https://create.roblox.com/docs/effects/particle-emitters)); whether that limits `Emit` bursts is undocumented.
- **Wake:** for every shark near the camera whose middle is between 1 stud above and `WAKE_DEPTH` below the drawn surface:
  - From `WAKE_MIN_SPEED`: a V of ridges, a Trail textured with the V's ridges, narrow at the fin (`WidthScale` 0.15) and opening to its full width over `WAKE_V_LIFETIME`. Its half-width is speed × lifetime × tan 19.5°, the Kelvin wake's angle, within 3 and `WAKE_V_HALF_WIDTH` studs, so a fast fin's V comes out narrower, as real ones do. `TextureMode` Static keeps the ridges where they were laid on the water.
  - From `WAKE_FOAM_SPEED` (down to 0.8× of it once on): white water. A Trail with a churned foam strip, `WAKE_FOAM_HALF_WIDTH` each side, 0.8 s; flat foam patches ageing from churn to lace every `WAKE_FOAM_SPACING` studs travelled, 1.6–2.4 s, at most 20 a second and 4 a frame, riding the swell; and spray off the snout, one puff every 2.5 studs.
  - `WidthScale` stays within the documented 0 to 1.
- **Bubble trail:** a shark more than 5 studs under the drawn surface and faster than `BUBBLE_TRAIL_SPEED` trails bubbles from its tail, one every 2 studs travelled, at most 6 a frame, rising and fading in 1–1.6 s.

### Ripples (tier 2) [proposed]

- A splash with `s ≥ RIPPLE_MIN_STRENGTH` also starts a ripple centred on the splash. At most `MAX_RIPPLES` exist at once; a new ripple replaces the weakest.
- At horizontal distance `r` from the centre and `τ` seconds after the splash, a ripple adds `RIPPLE_AMPLITUDE × s × exp(−τ / RIPPLE_DECAY) × sin(2π × (r − RIPPLE_SPEED × τ) / RIPPLE_WAVELENGTH)` where `r ≤ RIPPLE_SPEED × τ`, and 0 beyond its front.
- A ripple ends when `τ ≥ RIPPLE_LIFETIME`.
- With bones 32 studs apart, a ripple must be at least 128 studs long to draw, so it reads as a heave of the water around a big splash rather than a ripple. Small splashes rely on the foam ring.

### Water tiers [proposed]

| Tier | Swell | Ripples | Ripple frames | Splashes, wakes, see-through | Foam |
|---|---|---|---|---|---|
| 0 | Untilted, no whitecaps; a quarter of the lattice points per frame (each about 15 Hz at 60 FPS) | Off | 16 Hz | On | 8 anchors, for splashes; no shore foam |
| 1 | Peaked and tilted, with whitecaps; a third of the lattice points per frame (each about 20 Hz at 60 FPS) | Off | 16 Hz | On | 24 anchors; shore foam |
| 2 | Peaked and tilted, with whitecaps; half of the lattice points per frame (each about 30 Hz at 60 FPS) | On | 16 Hz | On | 36 anchors; shore foam; the glow under fresh foam |

The ripple frames cost three calls per step at every tier, so they don't scale down; `FLIPBOOK_HZ` is per tier in case phones show otherwise. The baked fallback slides the lattice at `DRIFT_HZ` instead: 10 Hz, 15 Hz and every frame.

- Every client starts at tier 1.
- Frame time is the time between consecutive Heartbeat steps, kept in a preallocated ring buffer of `TIER_WINDOW` frames. At the end of each window, take its p95.
- Two windows in a row above `TIER_DOWN_MS`: drop one tier. Six windows in a row below `TIER_UP_MS`: rise one tier. After two drops in a session, never rise again, so the tier can't oscillate.
- Every tier draws the swell, because gameplay follows it ([D15](../decisions.md#d15-gameplay-follows-the-swell)): a flat tier 0 would leave sharks bobbing on an invisible swell. Dropping to tier 0 only slows the bone updates and stops the tilt.

### Constants [proposed]

These are proposed names, for a `WaterConfig` module.

| Constant | Value | Meaning |
|---|---|---|
| `SEA_LEVEL_Y` | set with the map | The sea's mean level; gameplay's surface is the swell around it (D15) |
| `SURFACE_MAX_OFFSET` | 10 studs | Clamp on the drawn surface (swell plus ripples) |
| `SWELL_MAX_AMPLITUDE` | 9 studs | Cap on the sum of the swell amplitudes |
| `PATCH_SIZE` | 384 studs | Swell patch width; `PATCH_SIZE / 2 − FLIPBOOK_STUDS / 2` must reach past `SWELL_ZERO_RADIUS` |
| `BONE_SPACING` | 32 studs | Bone grid spacing (13 × 13 bones on the patch) |
| `WATER_EXTENT` | 1344 studs | How far the frame and depth sheets reach from the patch's centre |
| `FLIPBOOK_FRAMES` | 32 | Ripple frames in the loop |
| `FLIPBOOK_HZ` | 16, 16, 16 | Frame steps per second at water tiers 0, 1 and 2: a 2-second loop |
| `FLIPBOOK_STUDS` | 32 studs | Ripple frame repeat and the patch's step; divides `PATCH_SIZE / 2` and `WATER_EXTENT` |
| `FLIPBOOK_TOP_MATERIAL`, `FLIPBOOK_UNDER_MATERIAL` | Salt, Pebble | Base materials reserved for the two frame sets |
| `SURFACE_TRANSPARENCY` | 0.5 | How see-through the surface is from above |
| `UNDERSIDE_TRANSPARENCY` | 0 | How see-through the surface is from below: opaque, so the sun rays under it draw |
| `DEPTH_SHEET_DEPTH` | 28 studs | Depth of the opaque sheets under the surface |
| `DEPTH_SHEET_COLOUR` | (50, 92, 128) | Colour of the depth sheets |
| `TOP_COLOUR` | (67, 154, 248) | Top colour, before the colour map darkens it by 0.83 on average |
| `TOP_GLOW`, `TOP_GLOW_TINT` | 0, (120, 180, 230) | Variant `EmissiveStrength` and `EmissiveTint` on the tops |
| `UNDERSIDE_COLOUR` | (60, 120, 180) | Underside colour |
| `UNDERSIDE_GLOW`, `UNDERSIDE_GLOW_TINT` | 0.25, (120, 180, 225) | The same on the undersides |
| `SWELL_FULL_RADIUS` | 56 studs | Full swell inside this distance from the camera |
| `SWELL_ZERO_RADIUS` | 168 studs | No swell beyond this; about 85 lattice points lie inside |
| `HIDE_DEPTH` | 160 studs | The fog distance; deeper than this below sea level, the surface is hidden |
| `CROSSING_HYSTERESIS` | 0.5 studs | How far past the surface before a side flips |
| `SPLASH_MIN_SPEED` | 8 studs/s | Slowest vertical speed that splashes |
| `SPLASH_FULL_SPEED` | 60 studs/s | Vertical speed of a full-strength splash |
| `SPLASH_COOLDOWN` | 0.3 s | Shortest time between one shark's splashes |
| `SPLASH_POOL` | 9 | Splash rigs: three sharks' worth of probes at once |
| `SPLASH_PROBES` | 0.8, 0, −0.8 | Probe positions along the body, as fractions of half its length |
| `WHITECAP_CHANCE` | 0.18 | Chance a point on a tall crest breaks; it falls with the square of how high on the swell the point is |
| `WHITECAP_HZ` | 40 | Random points tested for whitecaps per second |
| `WHITECAP_RADIUS` | 150 studs | Farthest whitecap from the camera |
| `FOAM_ANCHORS` | 8, 24, 36 | Foam anchors at water tiers 0, 1 and 2 |
| `FOAM_LIFT` | 0.3 studs | Height of foam over the drawn surface |
| `FOAM_DRIFT` | 0.6 studs/s | Foam's drift downwind |
| `FOAM_GLOW_DEPTH` | 1.2 studs | Depth of the glow under fresh foam (tier 2) |
| `FOAM_ZOFFSET` | 2 | Draws foam in front of the surface it lies on |
| `FOAM_COLOUR`, `FOAM_GLOW_COLOUR` | (236, 244, 247), (95, 215, 205) | Foam, a little under white; the glow |
| `SHORE_SEGMENTS` | 24 | Flat Beams in an island's swash line |
| `SHORE_WIDTH`, `SHORE_TILE` | 16 studs, 24 studs | The swash band's width, and how often its lace repeats along it |
| `SHORE_RANGE` | 320 studs | Farthest an island's centre can be from the camera for its shore foam to draw |
| `SURF_HEIGHT`, `SURF_RATE` | 2 studs, 1.2 a second | How high over sea level a crest must be to break as surf at the shore, and how often per island |
| `WAKE_DEPTH` | 4 studs | Deepest root that leaves a wake |
| `WAKE_MIN_SPEED` | 6 studs/s | Slowest shark that leaves a V of ridges |
| `WAKE_V_HALF_WIDTH` | 9 studs | Widest the V opens on each side |
| `WAKE_V_LIFETIME` | 1.6 s | How long the V's ridges last |
| `WAKE_FOAM_SPEED` | 30 studs/s | Slowest shark that leaves white water |
| `WAKE_FOAM_HALF_WIDTH` | 2.4 studs | Half the width of the white-water strip |
| `WAKE_FOAM_SPACING` | 3 studs | Distance travelled per wake foam patch |
| `BUBBLE_TRAIL_SPEED` | 25 studs/s | Slowest shark that trails bubbles underwater |
| `SNELL_WINDOW_FACTOR` | 1.13 | Window radius per stud of depth: tan of water's 48.6° critical angle |
| `SNELL_WINDOW_MIN_DEPTH` | 12 studs | Shallowest camera depth under the drawn surface that shows the window |
| `SNELL_WINDOW_MAX_RADIUS` | 150 studs | Largest window radius |
| `RIPPLE_MIN_STRENGTH` | 0.5 | Weakest splash that starts a ripple |
| `MAX_RIPPLES` | 4 | Ripples alive at once |
| `RIPPLE_AMPLITUDE` | 1.2 studs | Ripple height at `s = 1` and `τ = 0` |
| `RIPPLE_WAVELENGTH` | 128 studs | At least 4 × `BONE_SPACING` |
| `RIPPLE_SPEED` | 32 studs/s | Speed of the ripple front |
| `RIPPLE_DECAY` | 1 s | Time for a ripple to fade to 37% |
| `RIPPLE_LIFETIME` | 3 s | Time until a ripple is removed |
| `TIER_WINDOW` | 300 frames | Frame-time window |
| `TIER_DOWN_MS` | 33.3 ms | A window p95 above this counts towards a drop |
| `TIER_UP_MS` | 22 ms | A window p95 below this counts towards a rise |

## Terrain water bake-off

A side-by-side test on real phones. It replaces forum numbers with our own. It was also to decide whether [D8](../decisions.md#d8-world-rendering) stands; the developer settled that after the sixth round on a PC by choosing the mesh water (2026-10-31), so the phone runs now size the mesh water's tiers, and variant T stays only as a reference for the look. Forum tests put bone updates at about 0.4–1 ms per 200 bones per frame on PC ([2021 thread](https://devforum.roblox.com/t/1159345), [research notes](../../research_notes/Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md)). Nobody has published phone numbers for either kind of water.

**Prototype:** [prototypes/water-bakeoff](../../prototypes/water-bakeoff/README.md) implements every variant, the route, the per-leg logging and a screen recorder. The first round added a variant M1s, tier 1 with the drift off, which showed the drift's cost and led to the drift running at tier 2 only; the second round dropped M1s. The fourth round replaced the drift with the ripple frames. So far it has run on a PC in Studio only (see [Measurements](testing-and-performance.md#measurements)); the phone runs below are still to do. In Studio, a playtest renders at the in-game Graphics Quality setting, not at Studio's `Rendering.QualityLevel` or `EditQualityLevel`, and scripts can't change it. Studio's 3D Importer uploads meshes and textures as assets on the account even with Upload to Roblox off, and it puts a glTF material that has only a colour texture into `MeshPart.TextureID` rather than a SurfaceAppearance. For a few minutes after each import, the new textures fail to load while they are processed and moderated; the log says "being generated" or "pending moderation" (seen 2026-10-30).

**Where:** in the first-milestone test place ([D13](../decisions.md#d13-performance-budgets-and-first-milestone)), once it has its fish and sharks, so the numbers include the rest of the client's load. The look and streaming checks can run earlier in a bare place. The test place is the only place allowed Terrain water, and it never ships.

**Variants**, switched by one setting, with everything else identical:

| Variant | Water |
|---|---|
| Off | No surface at all (the baseline) |
| M0, M1, M2 | Mesh water at water tiers 0, 1 and 2 |
| M2 sweep | Tier 2 with `SWELL_ZERO_RADIUS` at 56, 72 and 90 studs (about 38, 64 and 100 lattice points) |
| T | Terrain water filled from the seabed to `SEA_LEVEL_Y`, with default wave settings and the same particle splashes |

Not tested: a thin layer of Terrain water over a dry ocean. Terrain thinner than 16 voxels can vanish under small streaming radii ([rendering](rendering.md#water-decided)), and the workaround for a May 2026 water rendering bug was thicker water.

**Route:** a scripted camera and an anchored stand-in shark moved by CFrame, so every variant follows exactly the same path. Buoyancy is tested separately (see Tests). Each lap:

1. Deep cruise, camera 100+ studs below the surface: 60 s.
2. Surface skim, camera 2–6 studs below the surface, looking up and around: 60 s.
3. Breach loop, crossing the surface every 4 s: 60 s.
4. Above water, camera 10 studs up, panning across the water towards the sun: 60 s.
5. Boost run, a straight line near the surface at 160 studs/s for 60 s and back, crossing streaming radii.

Repeat laps for at least 10 minutes per run, because phones slow down as they heat up. Do three runs per variant per device, on the D13 baseline phones (a 2–3 GB Android and an older iPhone), with a PC run as a reference.

**Logged per leg** by a LocalScript into preallocated buffers:

- Frame time p95 and p99.
- The water code's own time per frame (`os.clock()` around the water update), p95.
- Peak memory: `Stats:GetTotalMemoryUsageMb()`, and `Stats:GetMemoryUsageMbForTag()` for `TerrainVoxels`, `GraphicsTerrain`, `GraphicsMeshParts` and `GraphicsParticles` [engine] ([Stats](https://create.roblox.com/docs/reference/engine/classes/Stats), [DeveloperMemoryTag](https://create.roblox.com/docs/reference/engine/enums/DeveloperMemoryTag)).
- Draw calls and GPU time: `Stats.SceneDrawcallCount` and `Stats.RenderGPUFrameTime` if a LocalScript can read them on a phone; otherwise the MicroProfiler ([testing-and-performance](testing-and-performance.md#device-profiling)).
- Variant T only: every second, read the client's voxels in a 64-stud box at sea level around the camera (`Terrain:ReadVoxels`), and count cells that should be water but aren't. In Studio runs, also capture the screen every 5 s to catch water that is present but drawn wrong.

**Passes if** [target]:

- The water code's p95 is at most 0.5 ms at tier 1 on the baseline phones, and at most 1 ms at tier 2 on any phone that reaches it.
- Frame-time p95 is at most 1 ms above Off's in every leg.
- Water adds at most 30 MB of client memory over Off.

**Then:**

- Record every run as a row in [Measurements](testing-and-performance.md#measurements).
- D8 stands whatever Terrain water scores: the developer chose the mesh water (2026-10-31).
- If no mesh tier passes on a baseline phone, remove tiers for that class of phone (for example, tier 0 only) and measure again. If even tier 0 misses the budgets, revisit D8.

## Invariants

- Gameplay's surface is `Swell.height` on every client and the server; the drawn surface uses the same `Swell` functions, so the two agree near the camera. The server never reads ripple or splash state.
- Splashes, wakes and ripples send no remote events.
- The swell amplitudes sum to at most `SWELL_MAX_AMPLITUDE`, and the drawn surface never moves more than `SURFACE_MAX_OFFSET` from sea level.
- Every swell and ripple wavelength is at least 4 × `BONE_SPACING`, so the bone grid can draw it.
- The swell's steepnesses add up to less than 1, so the shifted surface never folds over itself.
- The drawn swell never jumps: when the patch steps, every bone is rewritten in the same frame.
- Every water part's corner sits on the `FLIPBOOK_STUDS` grid, so the ripples line up across parts.
- Only one skinned mesh changes material per frame step.
- Nothing but the water is made of the two flipbook base materials.
- Water code allocates nothing per frame or per splash: preallocated buffers, frame names, size curves and pooled rigs.
- No Terrain water outside the bake-off test place ([D8](../decisions.md#d8-world-rendering)).

## Tests

None yet. Planned:

- **Lune specs:**
  - `Swell.offset` and `Swell.sample` return the same values for the same inputs, agree on the height, and stay within the summed amplitudes over a grid of points and times.
  - `Swell.shift` returns `Swell.sample`'s shift exactly, `Swell.height` equals two full samples' height exactly, and `Swell.sampleRow` agrees with `Swell.sample` at every point of a row to within 10⁻⁵, at small times and at server time. A Studio check found 0 and 3 × 10⁻⁶ (2026-10-31).
  - The bone transform built from a quaternion matches `CFrame.new(move) · rest⁻¹ · tilt · rest` to within 10⁻⁶ for random rests, heights, shifts and slopes. A Studio check over the patch's 169 bones and 32 random rests found 4 × 10⁻⁷ (2026-10-31).
  - `Swell.height` lands within 0.5 studs of the height drawn by the shifted bones at full fade, over a grid of points and times.
  - `WaterConfig` meets the amplitude, wavelength and steepness invariants.
  - A ripple is 0 beyond its front and after `RIPPLE_LIFETIME`.
  - The splash trigger fires once per crossing, and never for slow crossings, inside the hysteresis or during the cooldown.
  - The tier controller drops after two bad windows, rises after six good ones, and never rises after two drops.
  - The patch reaches past `SWELL_ZERO_RADIUS` from any camera position: `PATCH_SIZE / 2 − FLIPBOOK_STUDS / 2 ≥ SWELL_ZERO_RADIUS`.
  - The ripple frame for a time is always 1 to `FLIPBOOK_FRAMES`, steps once per `1 / FLIPBOOK_HZ`, and wraps from the last frame to the first.
  - `FLIPBOOK_STUDS` divides `PATCH_SIZE / 2` and `WATER_EXTENT`, and no frame part passes 2048 studs.
- **Jest Roblox** (no physics): writing `Bone.Transform` on the patch moves the bone's world position by the expected height, and the splash pool creates no Instances after warm-up.
- **rodeo** (play mode):
  - Crossing the surface switches the look once per crossing.
  - In the bake-off place, check Terrain water's buoyancy on a shark assembly here, because Open Cloud Luau Execution has no physics ([testing-and-performance](testing-and-performance.md#test-layers-decided)).
- **On phones:** the bake-off above.

## Open questions

- What following the swell costs: client physics needs `Swell.height` (eight sines and cosines) each step near the surface, and the server once per position check near it: 220 ns a call on a PC with native code, 533 ns interpreted (Studio, 2026-10-31). Untested on a phone or a busy server.
- The game's clock for the swell. [D15](../decisions.md#d15-gameplay-follows-the-swell) says server time; counting it from an epoch that every client and the server share, such as the server's start, keeps the phases small and made a sample a third cheaper with native code and a fifth cheaper interpreted (2026-10-31). The bake-off counts from its start. After a day the phases are near 3 × 10⁴ radians, which cost the same as small ones.
- Most of the water code's time is engine calls the look needs, not Luau math. In a running game on a PC, moving a foam anchor's part took about 5 µs against 0.56 µs in a tight loop, and the surface took about 1 µs for each bone it moved, against 0.31 µs for the math and the write in a tight loop (Studio, 2026-10-31). Parenting the anchors to the Camera didn't change it. Skipping foam and shore foam out of view saved nothing on the bake-off's route, where they are almost always in view, and reading the camera for the test cost about 5 µs a frame, so the prototype doesn't cull them; a game camera that turns away from foam more often might gain.
- Distant sharks bob on gameplay's swell over water drawn flat beyond `SWELL_ZERO_RADIUS`. A bigger patch, or a second, coarser one further out, would draw the swell further.
- How big the swell may get before it gets in the way of play: eating fish at the surface, aiming bites, and breaching. Calm and rough sea states (the Beaufort steps in the motion brief) could be presets.
- Breaking, curling waves like surfers ride only happen near a shore, where the water gets shallow. The open sea gets peaked swell and whitecaps; a surf break at a coast would be its own mesh and effect.
- `SEA_LEVEL_Y`, and whether the map has shallow coasts (the map isn't designed). Fog can't fade a shallow seabed by depth, and the depth sheet only hides what is deeper than `DEPTH_SHEET_DEPTH`.
- What the see-through surface costs on phones. The patch and frame are transparent and can cover half the screen. Riptide GP's 2011 phone port was fill-rate bound for exactly that reason, a translucent water mesh over nearly half the screen ([interaction report](../../reports/Game%20water%20interaction%20references.md)).
- The depth sheet's hard cut-off: from above, a shark diving past `DEPTH_SHEET_DEPTH` vanishes at once, where Terrain water fades it out. A second, half see-through sheet at about 12 studs would make a two-step fade, for one more transparent layer.
- How splash particles sort against the see-through surface. Roblox sorts transparent objects one object at a time, so particles near the surface may pop in front of it or vanish behind it. It does happen: the see-through underside counted as nearer than the sun rays beneath it and was drawn over them (2026-10-31). A particle emitter sorts as one object at its attachment's current position: a particle in front of a half see-through wall drew behind it once its emitter's attachment had moved behind the wall (Studio, 2026-10-31). So splashes keep a pool of emitters, one set per splash, rather than sharing one set. Sharing would have cut the splashes' worst case from 54 emitters drawing to 16, but made older splashes' particles jump in front of or behind the water as new ones moved the emitters.
- The above-water look: fog, Atmosphere, lighting and skybox above the surface. The [rendering](rendering.md) page only covers underwater.
- Breaching: what a shark does above sea level belongs to [shark-movement](shark-movement.md). Splashes assume sharks can cross the surface.
- How splash size grows with shark size (growth isn't designed).
- Whether one skinned patch switching its material 16 times a second is also free on phones. On a PC in Studio it was (fifth round, 2026-10-30): frame p95 matched having no water. The fourth round's grid of 25 skinned tiles made each switching frame 3–5 ms slower, and these tests found why (tier 0, Studio, 2026-10-30):
  - Setting each part's `MaterialVariant` instead of the base material override cost the same.
  - Switching only the eight plain far-frame parts cost nothing measurable, and neither did one skinned tile.
  - All 25 skinned tops cost as much as all 50 tops and undersides.
  - Spreading the switches over render frames, five tiles a frame, made the median frame 7.0 ms instead of 5.0: the cost is mostly per frame in which several skinned meshes change.
- Whether phones on low graphics levels behave like Studio's level 1: normal maps dropped, colour maps kept.
- Whether tilting bones to the slope visibly changes the lighting, and what it costs on a phone. Skinning normally tilts normals only through bone rotation, but Roblox doesn't document its skinning.
- The colour map's crest streaks can't fade with the viewing angle, as reflections do, and on mid and high levels they add to the real glints. At level 1 they read fainter than Terrain water's ripples; a lower `COLOUR_BASE` needs a brighter `TOP_COLOUR` than a `Color3` allows, so stronger streaks would need the glow mask to lift the water instead. Untested.
- Whether the ripple frames' 32-stud repeat shows as a grid pattern far away, especially on phones that load lower-resolution textures.
- Whether the window disc and the sun's glow read as light from above on a phone screen, especially close under the surface.
- In Studio, a LocalScript could read `UserGameSettings.SavedQualityLevel` and the `Stats` memory tags. `SceneDrawcallCount`, `RenderCPUFrameTime` and `RenderGPUFrameTime` read as 4–5 and 0, so use the MicroProfiler for draw calls and GPU time. Phones are still to check.
- Bones per skinned mesh: Studio's importer accepted the patch's 170 joints, and all 169 bones mapped in play (2026-10-30); the cap is still undocumented. (The importer adds a third part, a Part named RootPart.)
- From below, Terrain water shows the sky refracted through a moving surface. The mesh's underside is opaque and shows the sky only as the window disc, and a shark leaping overhead can't be seen from below. Decide whether that matters in a game played mostly underwater.
- How close the look got, measured in the fifth round's stills (PC, 2026-10-30). Near the camera from above, the mesh reads about (37, 114, 201) at Graphics Quality 10 and (31, 117, 197) at 1, against Terrain water's (41, 118, 195) and (27, 119, 195); towards the sun, (69, 132, 203) against (62, 129, 197). The ripples, the glitter path and their motion resemble Terrain water's. Gaps remain:
  - The far water is darker and more saturated than Terrain water's: about (68, 133, 199) against (112, 161, 197) in the upper water at level 10, and (53, 123, 193) against (113, 162, 198) at level 1. Terrain water reflects more sky at low angles.
  - Things a few studs under the surface stay visible at low angles, where Terrain water hides them: the island's underwater slope, a shark's body under its fin. Terrain water absorbs light along the view ray, which a flat depth sheet can't. An untested fix: replace the sheet with an opaque bowl around the camera, deep beneath it and rising towards the surface with distance (depth about L × h / √(r² + h²) for camera height h, distance r and a visibility length L), shaded lighter far out. It needs one more mesh asset.
  - From below at level 10, the underside is brighter and more streaked than Terrain water's: about (54, 130, 202) against (49, 113, 181) mid-screen.
  - At level 1, a thin pale strip shows at the horizon, where the water ends 1344 studs out and the sky shows through before the horizon. The fourth round's lighter band beyond the tile grid is gone now that the frame plays the same frames as the patch. A larger `WATER_EXTENT`, up to 2048 studs within the part size limit, would push the strip further out. Untested.
  - Skimming just under the surface, as in the boost leg, a pale band filled the lower view from the third round to the fifth. It was the fog: the look's Atmosphere was a second one, which Roblox ignored, so the template's grey haze stayed. Using the template's Atmosphere, with Haze and Offset above 0, makes it blue (2026-10-30).
- Caustics in shallow zones (two scrolled Textures on nearby seabed tiles, as the research notes suggest) aren't designed. The bake-off's seabed is 160 studs down, too deep to show them.
- Waves between 32 and 128 studs long are missing: too long for the ripple frames and too short for the 32-stud bones. A second, finer swell patch near the camera would add them, for one more skinned mesh to switch.
- At Graphics Quality 1, with no bloom or HDR, the sun rays near the camera come out white, as shafts rather than the planks of before (Studio, 2026-10-31). A LocalScript can read the saved quality level, but not the level Automatic picks, so dimming the rays on low levels needs another signal, such as the measured frame time.
- Foam's cost on phones. On a PC the foam added about 0.1 ms of water script time at p95 in the above-water legs (0.07 ms in the median of all legs) and up to about 80 draw calls in view at tier 1, 108 at tier 2; overlapping transparent foam patches near the camera are the overdraw risk. Measure on phones before raising `FOAM_ANCHORS` or `WHITECAP_CHANCE`.
- How much foam the game's sea state wants. At `WHITECAP_CHANCE` 0.18 foam covers about 1–4% of the sea in view, a moderately rough sea; the developer's storm photo is far whiter. A sea-state setting could scale the chance, the foam's lifetime and the swell together.
- Foam up close is soft, since each flipbook frame is 256² over up to 13 studs. A 2 × 2 flipbook of 512² frames would be sharper but would step visibly between ages.
- The rays' cost on phones: 25 wide additive beams can cover much of the screen when the camera looks along the surface, and phones feel overdraw more than a PC. The lowest tiers may need fewer of them.
- The sixth round's numbers (PC, Studio, 2026-10-31): the water code's p95 rose about 0.025 ms at tier 1 and 0.04 ms at tier 2 with the fourth wave, Gerstner shift, whitecaps and splash checks against the drawn surface, and frame p95 at Graphics Quality 10 sat at 7.0 ms instead of about 6.0 for tiers 1 and 2, with a median frame unchanged at 5.0 ms. The extra cost is probably the transparent particles and rays drawing over each other, which phones feel more: measure on phones.
- Whether the swell's fade with distance reads as natural from a shark's-eye camera, or as calm water beyond a rough patch. Beyond 168 studs the sea is flat.
- The reported mobile particle cap (an open question on the [rendering](rendering.md) page) limits the splash budget.

## History

- 2026-10-31 — Crest and splash foam now spread over their area as designed, because the developer asked for the stacked patches to be fixed.
  - Each whitecap had left one round blob: a locked emitter's particles stay on their attachment, so moving one attachment between patches put every patch on the last spot. The note that recorded the bug blamed `Emit` landing at the next particle update, which holds for emitters that aren't locked.
  - The foam emitter now sits on the anchor part with a box shape, sized to the kind's area, so one `Emit` spreads the patches along the crest and behind it.
  - In two recordings on the same clock the foam lay in lacy fields along the crests instead of round blobs. In the foam leg, foam pixels went from 2.9% to 3.3% of the lower half of the view, and the foam's time didn't change beyond the noise.
  - A second crest breaking in the same frame now throws its spray a frame later, so it comes from its own crest.
- 2026-10-31 — Made the water code cheaper without changing its look, because the developer asked for it to be as optimized as possible while still looking the same.
  - The surface samples the swell a row of bones at a time, and builds each bone's transform as one CFrame from a quaternion. Heights take eight sines and cosines instead of sixteen. The frame is four parts instead of six, and the shore's rings move together.
  - Per call, the math got 1.6–3.9× faster with native code and 1.3–2.5× interpreted, with the same results to within 3 × 10⁻⁶.
  - In a running game on a PC (four alternating tier-1 runs, allowing for the PC slowing about 4% a run), the water code got about 6% faster and the surface about 20%. Counting the swell's clock from the run's start adds a few percent against the committed code. Details are in [testing-and-performance](testing-and-performance.md#measurements).
  - Recordings matched the committed version frame by frame, within the noise from random particles. Most of the time left is engine calls the look needs.
  - Tried and dropped: sharing splash emitters, which would have changed how splashes sort against the water, and skipping foam out of view, which saved nothing on the bake-off's route.
- 2026-10-31 — Rebuilt the foam after the developer's photos and drone footage of beaches and a stormy sea, because the developer asked whether realistic ocean foam could be replicated: foam that ages from dense churn to lace to islands on a flipbook, rides the swell on anchors, forms on crests all over a rough sea rather than only where the swell's waves pile up, and lines the island's shore with a swash band, surf and rings round stacks and posts. Splash and wake foam use the same textures. The bake-off route gained a foam leg.
- 2026-10-31 — The underside is opaque, so the rebuilt sun rays draw up to the surface: a see-through underside was drawn over them ([rendering](rendering.md)). Snell's window is a soft disc of added light instead of a Neon disc, a glow stands in for the sun under the surface, and the sun moves to its refracted direction while the camera is under water. The effects' strip and V textures now run down the image, as Trails and Beams map them. The bake-off's rays leg turns to look away from the sun in its second half.
- 2026-10-31 — Gameplay follows the swell ([D15](../decisions.md#d15-gameplay-follows-the-swell)), as the developer chose over shrinking the waves: the sea surface is `Swell.height`, one shared function for client physics, the server's checks and the stand-ins, and tier 0 now draws the swell too, untilted and with a quarter of the bones a frame. On a PC, tier 0's water code p95 went from 0.058 to 0.099 ms.
- 2026-10-31 — The developer chose the mesh water over Terrain water, so [D8](../decisions.md#d8-world-rendering) stands. The bake-off's phone runs now size the mesh water's tiers, and variant T stays only as a reference for the look.
- 2026-10-30 — Made the sea rougher and the effects shaped after real water, because the developer asked for actual waves like surfer waves, bigger and foamier splashes, better wakes, more bubbles and sun rays, and pointed to real footage.
  - The swell patch grew to 384 studs with bones 32 studs apart (same bone count), and the swell to four peaked, Gerstner-style waves about 9 studs from trough to crest, faded from 56 to 168 studs. Whitecaps break on the tallest crests.
  - Splashes, wakes and foam use textures drawn after photos: a skirt of spray sheets, droplets and mist, marbled foam that rides the swell, a V of ridges at cruising speed and white water with bow spray when fast, and bubble trails underwater.
  - Splash and wake detection read the drawn surface. The Snell's-window disc sits under the surface over the camera, after a fixed-height disc filled the screen white in a trough.
  - Found that the look's Atmosphere had been a second one, which Roblox ignored, so the zones' fog never applied; the look now uses the template's Atmosphere, with Haze and Offset above 0 so the fog takes the zone's colour.
  - The prototype's route gained a seventh leg, looking towards the sun from 16 studs down, for the sun rays; cameras near the surface ride the swell, as a 9-stud crest swamped the above-water camera.
- 2026-10-30 — Replaced the 5 × 5 grid of skinned tiles with one 192-stud skinned swell patch that steps with the camera, framed by six plain parts, because switching the ripple frames on 25 skinned tiles made each switching frame 3–5 ms slower in Studio while plain parts and one skinned mesh cost nothing measurable.
  - Found that a variant maps from each part's corner, so the patch and frame step in whole `FLIPBOOK_STUDS` to keep the ripples put in the world.
  - Frames are set per part, only on the side of the patch the camera can see, and the frame parts swap between the top's and the underside's look when the camera crosses the surface.
  - The far frame's own frames and the baked fallback look and drift are gone.
  - Recorded the fifth bake-off round. Frame p95 now matches having no water, 6.0–7.0 ms at Graphics Quality 10 against 9.2–10.0 in the fourth round, and draw calls fell from 111 to 20.
- 2026-10-30 — Replaced the static baked texture and the sliding lattice with Terrain water's own technique, a loop of normal-map frames, because the developer found the third round still far from Terrain water's realism and asked that the result be compared with Terrain water.
  - Found that Terrain water's ripples are 24 normal-map frames shipped with the client, looping every 2 seconds. Matched our own 32 generated frames to their steepness and motion.
  - The frames play by switching material overrides, the tiles no longer slide, and the far frame plays them too, so the glitter runs to the horizon.
  - Each top frame has a colour map of light crest streaks, because the lowest graphics level drops normal maps and left the surface flat.
  - The far frame has its own frames without the colour map, and Reflectance is 0, because the tiles ignore it.
  - Recorded the fourth bake-off round. The look moved much closer to Terrain water's, and the water's script time fell, but the frame switch costs a 3–5 ms render spike on the skinned tiles (see Open questions).
  - The old look stays as the fallback when the frames are missing.
- 2026-10-30 — Changed the look to copy Roblox Terrain water and made the surface half see-through, because the developer asked for Terrain water's look on the mesh, and for a surface players can see through from above, as in Fisch. This replaces the opaque surface, swirling streaks and light web of the second round.
  - The chop, crests, troughs and colours were matched to Terrain water in the bake-off stills, and the textures now repeat every 64 studs at 1024 pixels.
  - The underside lets 15% of the sky through.
  - Opaque depth sheets 28 studs down stand in for Terrain water's fade with depth.
  - The far frame became see-through over its own sheets, because an opaque one left a visible edge.
  - The drift steps at 10 and 15 Hz on tiers 0 and 1 instead of being off, which costs about 0.2 ms of water code p95 on a PC.
  - SurfaceAppearance tint and glow are set at run time.
- 2026-10-30 — Folded in the [water research report](../../reports/Game%20water%20visuals%20and%20techniques.md): the look from above is baked into colour and emissive so it survives graphics level 1, the surface is opaque, the drift runs at tier 2 only, the swell has irregular wavelengths and tilted bones, splashes have six layers and three body probes placed where the path crossed the surface, the wake is two soft Trails plus foam by distance, and a Snell's-window disc shows from below — because the report found these carry the look on the phones that matter, and the first bake-off showed the wake as a solid strip and the drift as the main cost.
- 2026-10-30 — Built the bake-off prototype and ran it in Studio on a PC at Graphics Quality 10 and 1. Changed the Look to two meshes per tile and a light-web underside, because a uniform glow hid the ripples from below. Added M1s and the far frame. Recorded the measurements, and the open questions they raised: the drift is most of the script cost, and at quality 1 the mesh loses its glint while Terrain water keeps its look.
- 2026-10-30 — Created as a proposal: surface tiles, swell, splashes, water tiers and a Terrain water bake-off — to check whether a glossy, glittering surface with waves and splashes can run on low-end phones, and whether Terrain water could do it instead.
