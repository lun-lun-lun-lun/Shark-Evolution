# Changelog

Every change to how the game works gets one line here, newest date first. The details go in the changed page's History section.

Format: `- [page](link) — what changed`

## 2026-10-31

- [water](systems/water.md), [testing-and-performance](systems/testing-and-performance.md) — Whitecap and splash foam spreads along the crest and behind it as designed, instead of stacking every patch on one spot, and two crests breaking in one frame each throw their own spray.
- [water](systems/water.md), [rendering](systems/rendering.md), [testing-and-performance](systems/testing-and-performance.md) — The water code is cheaper with the same look: the swell sampled a row at a time, one CFrame per bone from a quaternion, heights from half the trigonometry, four frame parts instead of six, and underwater boxes that follow the camera in steps. About 6% less water code time and 20% less for the surface at tier 1 on a PC; the rest is engine calls the look needs. Splash emitters stay pooled, because Roblox sorts each emitter as one object.
- [water](systems/water.md), [testing-and-performance](systems/testing-and-performance.md) — Foam rebuilt after real photos and footage: it ages from dense churn to lace and islands, rides the swell on anchors, breaks on crests all over a rough sea, and lines shores with swash, surf and rings round stacks and posts.
- [rendering](systems/rendering.md), [water](systems/water.md), [testing-and-performance](systems/testing-and-performance.md) — Rebuilt the sun rays after Subnautica's and real ones: curtains of thin shafts from just under the surface along the refracted sun, fixed in the world, brighter towards the sun. The surface's underside is opaque, Snell's window is a soft disc, a glow stands in for the sun, and the sun moves to its refracted direction under water. Trail and Beam textures now run down the image.
- [decisions](decisions.md), [water](systems/water.md), [glossary](glossary.md), [testing-and-performance](systems/testing-and-performance.md) — Gameplay follows the swell (D15): the sea surface is the swell's height from one shared function, and every water tier draws the swell.
- [decisions](decisions.md), [water](systems/water.md) — The developer chose mesh water over Terrain water: D8 stands, and the water bake-off's phone runs now size the mesh water tiers.

## 2026-10-30

- [water](systems/water.md), [rendering](systems/rendering.md), [testing-and-performance](systems/testing-and-performance.md) — Rougher sea and effects shaped after real water: a 384-stud swell patch with peaked waves about 9 studs high and whitecaps, spray-sheet splashes, marbled foam that rides the swell, V wakes and white water, bubbles, textured sun rays, and underwater fog that finally applies (the look had made a second Atmosphere, which Roblox ignored) with colours that stay vibrant. The sixth bake-off round is recorded.
- [water](systems/water.md), [testing-and-performance](systems/testing-and-performance.md) — The mesh water is now one 192-stud swell patch that steps with the camera, framed by six plain parts, with ripple frames set per part; this removed the frame switch's render spike. The fifth bake-off round is recorded.
- [water](systems/water.md), [testing-and-performance](systems/testing-and-performance.md) — The mesh water's ripples are now a 32-frame normal-map loop like Terrain water's, played by switching material overrides, with colour-map frames for the lowest graphics level; the lattice no longer drifts. The fourth bake-off round and the frame switch's render cost are recorded.
- [water](systems/water.md), [testing-and-performance](systems/testing-and-performance.md) — The mesh water now copies Terrain water's look and is half see-through over depth sheets, the drift steps at 10 and 15 Hz on the lower tiers, and the third bake-off round is recorded.
- [water](systems/water.md), [rendering](systems/rendering.md) — Folded in the water research report: a baked look that survives graphics level 1, an opaque surface, drift at tier 2 only, tilted bones and irregular swell wavelengths, six-layer splashes with body probes, a two-Trail wake, a Snell's-window disc, and underwater depth zones with marine snow and light shafts.
- [water](systems/water.md), [testing-and-performance](systems/testing-and-performance.md) — First bake-off runs on a PC: two meshes per tile, a light-web underside, the far frame, variant M1s, and the measurements.
- [water](systems/water.md) — Created as a proposal: surface tiles, swell, splashes, water tiers and the Terrain water bake-off.
- [decisions](decisions.md) — D8 links the water page, and lists fixes to Terrain water's streaming bugs and the water bake-off as reasons to revisit.
- [rendering](systems/rendering.md), [testing-and-performance](systems/testing-and-performance.md), [shark-movement](systems/shark-movement.md), [glossary](glossary.md) — Linked the water page; breaching is a new open question for shark movement.
- [decisions](decisions.md) — Recorded D1–D14 from the tech stack research.
- [All system pages](README.md#pages) — Created with the planned design. Nothing is implemented yet.
- [AGENTS.md](../AGENTS.md) — Added the project rules for AI agents and this wiki.
