# Client-side crowd rendering on Roblox: drawing and animating thousands of creatures on low/mid-end phones

Research date: 2026-11-03. Scope: the client side only (moving, drawing, hiding, animating and LOD-ing mass entities). It goes deeper than `reports/Roblox shark game mobile tech stack.md` (2026-10-30) and avoids repeating it, except where a newer or more precise number replaces one of its claims. Almost every movement number below was measured on PCs, mostly in Studio. Mobile numbers are rare and are marked as such. Game context used for the inferences: ~790 calm schools / ~5,200 creatures; the client draws at most `MAX_DRAWN` 450 fish within `DRAW_RADIUS` 260 studs, nearest schools first, with one `BulkMoveTo` on PreRender, and unparents parts when a school leaves range; at most 16 people are drawn as cloned R6/R15 avatars with an anchored root and Animator tracks; every school is scanned every frame (wiki/systems/fish-simulation.md, wiki/systems/people.md).

## 1. What moving many anchored parts costs, by method (BulkMoveTo modes, CFrame, Motor6D.Transform, Bone.Transform, PivotTo)

### Takeaway
The freshest benchmark (2026-10-29, PC Studio) puts `BulkMoveTo` with `FireCFrameChanged` at ~2.4 µs per part, against ~5.4 µs for the default `FireAllEvents` and ~5.7 µs for setting `CFrame`. The mode alone halves the cost. Writing `Bone.Transform` on bones inside one skinned mesh is several times cheaper again, because bones skip physics and spatial bookkeeping. `Motor6D.Transform` cuts *script* time sharply, but the engine still spends ~4.5 ms on 1,000 rigs, so the real saving is smaller than script-only profiles suggest. No mobile per-call figures exist.

### Cited Findings
- **Official semantics:** `WorldRoot:BulkMoveTo(partList, cframeList, eventMode)` defaults to `Enum.BulkMoveMode.FireAllEvents`, which fires Changed for Position, Orientation and CFrame. `FireCFrameChanged` fires only the CFrame Changed event. The docs call it "a very fast way to move large numbers of parts" because it avoids per-part property-set overhead. They also say plain CFrame setting is "fast enough in the majority of cases", and to use BulkMoveTo only when movement is a proven bottleneck. Both arrays must be sequential and the same length. The docs give no numbers and nothing about anchored parts or assemblies (fetched 2026-11-03) — [Roblox docs: WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- **2026 benchmark, 1,000 independent parts, one update per sample, PC Studio, Benchmarker v7.3.0, 2026-10-29. Medians with P10–P90:**
  - BulkMoveTo FireCFrameChanged: **2.389 ms** (2.000–3.547)
  - BulkMoveTo FireAllEvents: **5.361 ms** (5.005–6.469)
  - `BasePart.CFrame`: **5.707 ms** (5.297–6.745)
  - The EditableMesh-based "QuickPart": 0.770 ms

  When 1,000 parts move as one rigid model, BulkMoveTo FireCFrameChanged takes 2.500 ms, FireAllEvents 5.504 ms and CFrame 5.824 ms, against 0.017 ms for QuickPart's single-model update. The author labels these "CPU submission timings… not whole-frame rendering times". Hardware and Studio build were not given, and the package is unpublished (0.1.0) — [GitHub: nightcycle/quick-part](https://github.com/nightcycle/quick-part)
- **Earlier claims, possibly outdated:** a 2021 thread found BulkMoveTo faster than per-part CFrame only above ~30 parts (search snippet; thread not opened) — [DevForum 2021](https://devforum.roblox.com/t/bulkmoveto-vs-normal-cframe-ing/1278502). An RTS developer saw +70% FPS rendering 1,000 client NPC HumanoidRootParts with BulkMoveTo and called it "not a serious benchmark" — [DevForum](https://devforum.roblox.com/t/how-we-are-developing-an-rts-game-with-good-performance-for-more-than-200-units/3281168)
- **1,000 zombie assemblies, PC Studio, Dec 31 2025 – Jan 1 2026:**
  - Starting point: BulkMoveTo ~6 ms a frame, plus ~3 ms of engine `notifyVisuallyMovingPrimitives` and ~6 ms rendering, at 45 FPS.
  - Single-part skinned R15 rig (one part instead of ~18 instances per zombie): BulkMoveTo fell to **2.5 ms**, but draw calls rose from **300 to over 1,000**.
  - `Motor6D.Transform` (root unanchored and jointed to Terrain): movement script fell from ~6 to **~1 ms**, but the engine added `applyJointTransforms` ~2 ms and `notifyVisuallyMovingPrimitives` ~2 ms (~4.5 ms engine in all). Simulation was ~6 ms, rendering ~4.5 ms, total ~13 ms.
  - Final result: 180 FPS in Studio with local-server testing.
  - No device was named and no staff replied — [DevForum](https://devforum.roblox.com/t/struggling-to-efficiently-move-1000-assemblies/4203225)
- **Motor6D.Transform in the live player (Jan 2026):** script activity was ~20% with BulkMoveTo and ~7% with `Motor6D.Transform` for 500–700 NPCs. The same poster reported "rendering issues on RobloxPlayer" with the Motor6D approach and planned a bug report — [DevForum](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)
- **Bones vs parts, cube test, PC, Sept 2023 (possibly outdated):**
  - Cost per move: `Bone.Transform` ~0.002 ms, BulkMoveTo ~0.012–0.015 ms per part, direct CFrame ~0.025–0.03 ms. Bones were 6–7.5× faster than BulkMoveTo and 12.5–15× faster than CFrame.
  - An ocean with 3.4k bones took ~1.2 ms a frame to set every transform.
  - 10k R6 bodies driven by control bones took just under 0.6 ms of render update, and under 3 ms of render time with shadows.
  - Bones skip physics/BVH updates, which is why they are cheap. The cost is that raycasts don't see bone-moved geometry — [DevForum (TD entity system, p.2)](https://devforum.roblox.com/t/td-game-entity-system-help-on-optimization/2612100?page=2)
- **Skinned deformation is visual only:** collision geometry does not follow the bones (2020 launch post; search snippet) — [DevForum: Skinned MeshParts are live](https://devforum.roblox.com/t/skinned-meshparts-are-live/831011)
- **Official guidance for procedural rig animation:** update `Motor6D.Transform` rather than `JointInstance.C0/C1`, and avoid changing avatar hierarchies after instantiation. Size or scale changes force FastCluster rebuilds, and an `updateInvalidatedFastClusters` tag over 4 ms in the MicroProfiler signals too many avatar invalidations (fetched 2026-11-03) — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **PivotTo:** no measurement found. A Jan 2026 commenter guessed `PivotTo` is slower than setting CFrame directly — [DevForum](https://devforum.roblox.com/t/10000-physical-npcs-running-with-60-fps-on-low-end-device/3660293). A 2024 Roblox-published guest article skips `PivotTo` for pets whose CFrame hasn't changed — [DevForum (MrChickenRocket, 2024-08-20)](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **2025–2026 engine changes:** none found that are specific to BulkMoveTo, CFrame or BulkMoveMode. The Fall 2026 roadmap lists an "efficient collision pipeline" only for Late 2027 — [DevForum: Creator Roadmap 2026 Fall](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

### Inferences
- **Check the mode first.** If `FishLooks` passes the default (`FireAllEvents`) or omits the third argument, switching to `Enum.BulkMoveMode.FireCFrameChanged` should roughly halve the movement cost, from ~5.4 to ~2.4 µs per part on PC. For 450 fish that is ~2.4 ms → ~1.1 ms on PC. No code here listens to fish Changed events, so nothing is lost.
- **Phones will cost more.** No mobile per-part figure exists, but phones are reliably slower than the PC these figures came from. 450 fish at FireCFrameChanged is plausibly 2–4 ms on an interpreted iPhone, which alone fills the 2–4 ms client Luau budget in the wiki. This needs a phone MicroProfiler capture with the `BulkMoveTo` and `notifyVisuallyMovingPrimitives` tags.
- **Cost scales with parts moved, not calls.** The zombie case fell from 6 to 2.5 ms when each assembly went from ~18 instances to one part. One BulkMoveTo of 16 avatar roots still moves every welded or jointed limb and accessory. A 16-avatar crowd of R15s with accessories could move as many parts as 300–500 fish, so count avatar parts in the movement budget.
- **Bones are the strongest lever for distant fish.** A whole school could be one skinned MeshPart with one bone per fish, moved by `Bone.Transform` writes relative to the school's anchor part. The anchor is moved once per school, so 790 schools need far fewer BulkMoveTo entries than 5,200 fish. Fish are cosmetic and bites use server data, so losing raycast/physics visibility is harmless.
  - **The cost is draw calls.** Skinned meshes appear not to instance (finding 2), so each school-mesh is ≥1 draw call, and "extreme bone counts" can add more.
  - **It's a trade:** ~100–200 school draw calls on screen versus ~450 part moves. Prototype both on a phone.
- **Motor6D.Transform is not a free win.** Its engine-side cost (~4.5 ms for 1,000 rigs on PC) is moved out of script, not removed, and a rendering issue in the live player was reported in Jan 2026. Prefer bones for crowds of rigid fish.
- **Unmeasured detail:** neither QuickPart nor the zombie test separates BulkMoveTo call time from the deferred `notifyVisuallyMovingPrimitives` engine work. Script Profiler numbers alone undercount.

### Gaps
- No per-call or per-part BulkMoveTo, CFrame, Bone.Transform or Motor6D.Transform timings on any phone (iOS or Android) were found.
- No measurement of PivotTo on single parts or small models was found.
- Whether bone writes on a skinned MeshPart are skinned on the CPU or GPU on mobile, and what skinning costs per bone on phones, is undocumented.
- No 2025–2026 release note changing BulkMoveTo was found. Silence is not proof that nothing changed.

## 2. Draw-call instancing rules, per-species draw calls, skinned meshes, mobile budgets, and CPU- vs GPU-bound

### Takeaway
Identical MeshContent instances into shared draw calls when SurfaceAppearance (or, failing that, TextureContent and material) also match. Color, scale, rotation and position don't break batching. Partial transparency does, and instancing happens per spatial cluster. Batch size depends on the graphics API: one report found a new draw call every ~73 instances on Vulkan against ~2,200 per call on D3D11. On a device that renders through Vulkan (which Android phones do is not verified in these sources), a species' draw calls would be roughly ceil(visible count / 73) × clusters it spans. Skinned meshes appear not to instance. The budgets to target are ~500 draw calls and ~500k triangles in scene for 2 GB phones (2024 staff-published guidance). The one mobile crowd test with numbers showed CPU and GPU frame times at about the same level.

### Cited Findings
- **Official batching rule:** multiple meshes with the same MeshContent share a draw call when "SurfaceAppearances are identical if present, otherwise when TextureContents are identical". Materials must match when neither SurfaceAppearance nor TextureID exists. Duplicate meshes imported as whole maps break instancing, because each copy gets its own asset ID (fetched 2026-11-03) — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Color and transform don't split batches:** meshes that share meshId and material batch into one drawcall "even with different color, rotation, scale, or position". Different materials, unique MeshIds, unique TextureIds/DecalIds, each particle emitter, beam and Surface/BillboardGui, and "extreme bone counts on skinned meshes" add drawcalls. Transparency "can cause unexpected extra drawcalls". A reader added that semi-transparent parts with decals or textures do not batch (Roblox-published guest article by MrChickenRocket, 2024-08-20) — [DevForum](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **The original 2018 instancing announcement (likely outdated in detail):**
  - Meshes with the same asset id share geometry.
  - Instancing happens "only… within one cluster", so far-apart meshes render as separate draw calls.
  - Transparent parts are forced to one instance per draw call (search snippets).
  - It listed Color/BrickColor among properties that can split draw calls, which conflicts with the 2024 guidance above — [DevForum: Part Instancing pre-release](https://devforum.roblox.com/t/part-instancing-pre-release-announcement/130333)
- **2019-era Q&A replies (not opened):** semitransparent (Transparency > 0) MeshParts "will not get instanced at all", and MeshPart color does not affect instancing — [DevForum](https://devforum.roblox.com/t/does-roblox-use-mesh-instancing/399564), [DevForum](https://devforum.roblox.com/t/mesh-instancing/281502)
- **Batch size by graphics API (Oct 2025):** identical rocks with only position differing gave 74 instances = 2 draw calls, 147 = 3 and 220 = 4 on **Vulkan**, about one new draw call per 73 instances. On **Direct3D11**, 2,200 instances stayed at 1 draw call. Removing the SurfaceAppearance changed nothing. Metal and OpenGL weren't tested. Community theories (no staff reply) blame per-batch limits and spatial grid clusters — [DevForum](https://devforum.roblox.com/t/why-does-the-same-mesh-use-more-than-1-draw-call-when-duped-a-lot/3988136)
- **Skinned meshes appear not to instance:** 1,000 zombies went from ~300 to over 1,000 draw calls after switching to single-part skinned rigs (Jan 2026, PC) — [DevForum](https://devforum.roblox.com/t/struggling-to-efficiently-move-1000-assemblies/4203225). In 2023, bones were described as "very efficient in terms of CPU draw calls" when many entities share one skinned mesh, with no counts given — [DevForum](https://devforum.roblox.com/t/td-game-entity-system-help-on-optimization/2612100?page=2). A developer packed 49 trees into each skinned grid mesh to spawn 9,800 trees (search snippet) — [DevForum](https://devforum.roblox.com/t/skinned-meshes-to-reduce-instance-count/2333371)
- **Skinning CPU cost:** `UpdateGeometryWithSkinning` took ~5 ms on character rigs and frame time rose from ~6 to ~12.5 ms on high-end PCs. Disabling `LoadCharacterLayeredClothing` was the only workaround, and FastClusters "consume much more memory" (Apr–Jun 2025, no staff reply) — [DevForum](https://devforum.roblox.com/t/updategeometrywithskinning-taking-loads-of-frame-time-with-skinned-mesh-rigs/3629660)
- **Budgets (mid-2024, staff-published guest article):**
  - Scene: 500,000 triangles, 500 drawcalls, client memory under 1.3 GB "so that 2GB phones are supported".
  - UI drawcalls become a concern above ~150. One shadow pass example cost 36 drawcalls and 27k triangles.
  - The example project split the budget into 300k tris / 300 drawcalls for the map and 200k / 200 for dynamic content, and measured ~100 drawcalls / 150k tris in an average view — [DevForum](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **Shadows and transparency (official):** shadows are expensive. Set `CastShadow = false` on small or distant parts, and the engine disables shadows entirely below graphics quality level 4. Partial transparency near other objects forces overdraw (fetched 2026-11-03) — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Community scene tests (May 2026, PC):**
  - Five trees sharing material and textures drew in 2 draw calls.
  - A scene of basic parts in one material used 80 total (8 scene) draw calls, versus 100 (16 scene) with different materials.
  - In Roblox's SLIM example, draw calls fell from 2,402 to 1,454 — [DevForum: definitive optimization tutorial](https://devforum.roblox.com/t/the-definitive-tutorial-to-game-optimization-everything-you-need-to-know/4629258)
- **CPU vs GPU on a phone:** 10,000 client-drawn zombies on an **iPhone 8 Plus** (May 22 2025) ran at 55–60 FPS with CPU 15–27 ms and GPU 17–30 ms. These ms figures are inconsistent with 55–60 FPS as stated, so the readout units or method are unclear. Memory was ~800 MB, with no LOD, throttling or parallelism — [DevForum](https://devforum.roblox.com/t/10000-physical-npcs-running-with-60-fps-on-low-end-device/3660293)
- **Finding the bottleneck:** compare the CPU and GPU ms readouts on device, take the larger as the bottleneck, and note that results are device-specific — [DevForum (MrChickenRocket 2024)](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)

### Inferences
- **Fish draw calls fit the budget.** For tier-A fish on Vulkan Android: draw calls ≈ Σ over species in view of ceil(visible/73) × (spatial clusters the species spans), plus the same again for the shadow pass if the species casts shadows.
  - **Estimate:** with ~15–25 species in view and 450 fish, that is roughly 30–70 fish draw calls, comfortably inside ~500.
  - **What pushes it up:** many species with only a few fish each, and schools spread across many clusters.
  - Each additional species mesh visible at once costs at least one draw call (two with shadows), even for a single fish.
- **Keep `Transparency` exactly 0 on every pooled fish.** Fades should come from fog, Atmosphere or a dither, not `Transparency` between 0 and 1. Partial transparency both breaks instancing and adds overdraw. The glass canopies in rendering.md, at one draw call each, are fine at small counts.
- **Color tints are batch-safe** per the 2024 guidance (the 2018 post disagrees). Verify with Shift+F2 by tinting one species' pool randomly and comparing draw calls.
- **Measure batching on Android Vulkan and iOS Metal**, not on a PC with D3D11, where 2,200 instances can share one draw call and hide the per-73 split.
- **Watch skinned counts.** Each skinned shark (player or NPC) is probably its own draw call. With 20 sharks this is negligible, but a "skinned school mesh" approach (finding 1) turns every visible school into ≥1 draw call. Keep it for distant tiers where schools are few.
- **Avoid layered clothing on pooled people.** People avatars wearing layered clothing could trigger the `UpdateGeometryWithSkinning` cost per clone. Consider stripping WrapLayer accessories from pooled clones, or preferring looks without layered clothing, then measure.
- **Budget against both CPU and GPU.** The one mobile crowd test shows CPU and GPU near parity at 10k entities, so optimizing only Luau may just expose GPU or render-thread limits.

### Gaps
- No official, current statement on the per-draw-call instance limit by API (Vulkan, Metal, GLES), or on cluster size.
- No official confirmation that Color does not break instancing in 2026. The sources conflict (2018 vs 2024).
- No mobile draw-call or triangle measurements of instanced MeshPart crowds were found.
- No source says whether low-end iPhones or Androids are typically CPU- or GPU-bound with crowds. Only the single iPhone 8 Plus test exists, and its numbers are internally inconsistent.

## 3. Pool hide/show costs, memory per instance, and client memory budgets on 2–3 GB phones

### Takeaway
No measured per-operation cost exists for any hide method on current engines. What exists is qualitative. `Parent = nil` takes a part out of rendering, physics and spatial structures, but each in/out reparent costs physics and cluster bookkeeping. Transparency 1 keeps the part in the pipelines, and partial transparency is the worst case. Nobody publishes a per-Part byte cost. Avatars are the big memory and triangle item: Roblox's SLIM test implies ~300 instances and ~13k triangles per average avatar. Memory ceilings for 2 GB phones in current guidance range from ~800 MB available to "aim under 1.3 GB".

### Cited Findings
- **Reparenting is not free:** moving objects in and out of the hierarchy updates physics data structures, so spread large reparent waves over frames (older chunk-loader thread, search snippet) — [DevForum](https://devforum.roblox.com/t/chunk-loader-localtransparency-vs-parenting-to-nil/135872). The 2024 staff-published guide also says to limit how often instances are reparented, because it costs CPU — [DevForum](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **What `Parent = nil` removes:** the part leaves "workspace step" processing (physics, collisions, rendering). An old thread says Transparency 1 is the cheapest transparency to render, then 0, with values in between worst, but invisible parts still hold memory and may still be physics-processed (old threads, possibly outdated) — [DevForum](https://devforum.roblox.com/t/invisible-parts-and-performance/61837), [DevForum](https://devforum.roblox.com/t/even-with-the-parent-being-nil-the-model-can-affect-the-game-performance/1987753)
- **Transparent parts in stats:** a 2023 bug report says fully transparent parts count as unique entities, inflating entity counts (search snippet) — [DevForum](https://devforum.roblox.com/t/fully-transparent-parts-counts-as-unique-entities/2443528)
- **`LocalTransparencyModifier`:** it hides parts locally without overwriting their stored `Transparency`. No frame-time measurement exists for thousands of parts — [DevForum](https://devforum.roblox.com/t/hide-objects-locally/1139730)
- **Official pooling advice:** pool frequently respawned NPCs and spawn NPCs only when players are near (fetched 2026-11-03) — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Off-screen work:** occlusion culling means hidden objects generally aren't rendered, but "Shadows, lights, VFX are not occluded" (May 2026 community tutorial) — [DevForum](https://devforum.roblox.com/t/the-definitive-tutorial-to-game-optimization-everything-you-need-to-know/4629258)
- **Memory categories, not per-instance costs:** Roblox's docs split memory into categories such as Instances, PlaceMemory, LuaHeap and GraphicsMeshParts, and recommend reading the client's Developer Console rather than Studio — [GitHub: creator-docs memory-usage.md](https://github.com/Roblox/creator-docs/blob/main/content/en-us/studio/optimization/memory-usage.md). A feature request for per-instance memory figures shows none are exposed — [DevForum](https://devforum.roblox.com/t/per-instance-memory-usage-insights/2898887)
- **Texture and collision memory (official):** texture memory scales with pixels, so 1024² costs 4× 512². Disabling collisions still leaves "the collision geometry… stored in memory", and Box/Hull collision fidelity uses much less than Default/Precise (fetched 2026-11-03) — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Avatar memory scale (official SLIM docs):** 200 avatars were ~2,600,000 triangles and ~60,000 client instances without SLIM, against ~170,000 triangles and ~4,000 instances with SLIM at far distance. With the audience in near proximity, it was ~670,000 triangles without SLIM and ~100,000 with it (fetched 2026-11-03) — [Roblox docs: SLIM](https://create.roblox.com/docs/workspace/streaming/slim). The May 12, 2026 announcement gives the exact figures 2,639,899 → 173,213 triangles and 59,318 → 4,319 instances — [DevForum](https://devforum.roblox.com/t/introducing-support-for-platform-avatars-in-slim/4632702)
- **Memory ceilings:** the 2024 staff-published guide recommends under 1.3 GB "so that 2GB phones are supported", and was later revised to target 2 GB and up — [DevForum](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146). This conflicts with the ~800 MB available on a 2 GB phone cited in the 2026-10-30 report ([DevForum](https://devforum.roblox.com/t/streaming-enabled-can-run-over-memory-management-to-crash-client/3305729)). The 10k-NPC iPhone 8 Plus test used ~800 MB with unoptimized textures — [DevForum](https://devforum.roblox.com/t/10000-physical-npcs-running-with-60-fps-on-low-end-device/3660293)
- **GUI hide test (2021, GUI objects not parts):** in one GUI benchmark, `Parent = nil` used ~22.4 MB against ~21.8 MB for `Visible = false`, which is of little relevance to parts — [DevForum](https://devforum.roblox.com/t/parenting-to-nil-vs-making-visible-false/1530780)

### Inferences
- **The current pool churns.** The fish pool unparents parts whenever a school leaves range. With 790 schools and a moving camera, boosting sharks cause bursts of reparenting, which is exactly the "spread reparent waves" warning above.
- **Two cheaper alternatives to test, both on a phone:**
  - Keep pooled parts parented and park hidden ones at a fixed out-of-view spot (deep under the seabed). Anchored parts that stop moving cost nothing per frame except culling, and parking can ride in the same BulkMoveTo.
  - Cap reparents per frame, say ≤20–50, with a small hysteresis band around `DRAW_RADIUS`. One community system used 250 studs plus a 20-stud cushion ([DevForum](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)).
- **Parking caveat:** parked parts still count toward the Instances memory category and toward spatial-cluster membership, so park in one corner, not spread out.
- **Don't hide with fractional transparency.** Use 0/1 or a modifier only for brief hides such as a claimed fish awaiting confirmation. Fractional transparency breaks instancing (finding 2).
- **Avatars dominate the people budget.** Scaling Roblox's SLIM figures (~13k triangles and ~300 instances per average platform avatar), **16 people avatars ≈ 210k triangles and ~4,800 instances**. That is ~40% of a 500k-triangle scene budget, while 450 low-poly fish at a few hundred triangles each would be ~100–200k. Accessories also bring unique meshes and textures that never instance.
  - **Possible levers:** cap accessory count per clone, strip layered clothing, prefer R6 looks (fewer body parts), or lower `MAX_DRAWN` people on low-memory devices.
- **The 1.3 GB vs ~800 MB disagreement** probably reflects different devices and OS overhead. The wiki's ~500–600 MB target remains the conservative choice.
- **Measure per-instance memory directly:** spawn N pooled fish MeshParts on a phone and read the Developer Console Instances, PlaceMemory and GraphicsMeshParts deltas ÷ N.

### Gaps
- No measured µs cost for `Parent = nil`/re-parent, Transparency toggles, `LocalTransparencyModifier` or moving-far-away on current engines, on any device.
- No per-Part or per-MeshPart byte cost, and no per-unique-mesh GPU memory figure, was found.
- No official memory budget per device class (2 GB vs 3 GB) exists in 2026 docs.

## 4. Humanoid and avatar crowds: cost per Humanoid, Animator cost, R6 vs R15, how many phones handle, cheaper alternatives

### Takeaway
A Humanoid with its state machine on costs roughly 30 µs/frame; with `EvaluateStateMachine` off and no Animate script it costs about 3 µs (PC, April 2026). Client animation throttling has been permanent since April 29, 2026, and now also throttles client-created ("local") characters, cutting animation CPU 25–30% in crowds. SLIM avatars don't cover NPCs until early 2027. No phone benchmark of N animated avatars exists. Treat 16 animated avatars as safe, but measure their part and triangle load.

### Cited Findings
- **Per-Humanoid cost (April 26 2026, PC, ~50 Humanoid NPCs):**
  - Baseline with no Humanoids: ~0.3 ms.
  - With `EvaluateStateMachine` on: ~2 ms.
  - With no Animate script and `EvaluateStateMachine` off: ~0.45 ms.
  - Adding a dragged-in script raised it from 2 to 6 ms. A ControllerManager replacing the state machine came to ~2 ms.
  - Conclusions: disable `EvaluateStateMachine` on decoration NPCs, and keep the Humanoid only when clothing or `HumanoidDescription:ApplyDescription` needs it — [DevForum](https://devforum.roblox.com/t/exploring-a-bit-of-performance-on-humanoids/4598686)
- **Official NPC guidance (fetched 2026-11-03):**
  - A Humanoid "comes with a significant computation cost". Disable unneeded states with `SetStateEnabled`.
  - Static NPCs should use AnimationController. Create the Animator on the client and animate only nearby NPCs.
  - Embedding a Humanoid in a moving skinned MeshPart model avoids cluster rebuilds but "may introduce memory overhead" — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Humanoid vs AnimationController animators (Dec 21 2025, PC):** one test averaged ~44 FPS playing a walk through AnimationController animators against ~110 FPS through Humanoid animators. A later run used 1,600 characters with LOD off and anchored roots. The cause was unexplained (throttling suspected), with no staff answer — [DevForum](https://devforum.roblox.com/t/humanoids-are-more-performant-than-animation-controllers-when-playing-animations/4170689)
- **ClientAnimatorThrottling Phase 3, announced April 10 2026, live April 29 2026:**
  - Throttling is permanent and "will no longer be toggle-able in Workspace".
  - **Local characters (created on the client and not replicated) are now throttled.**
  - Internal testing shows **25–30% lower animation-related CPU in crowded environments**.
  - `Animator.PreferLodEnabled = false` is "a hint to the LOD controller, not an absolute guarantee".
  - Per community notes, throttling skips posing (tracks and markers still advance), and per-frame procedural offsets on throttled rigs can stack or stutter.
  - Whether non-Humanoid AnimationController or bone rigs count as "characters" went unanswered — [DevForum](https://devforum.roblox.com/t/live-clientanimatorthrottling-phase-3-rollout/4568218)
- **How throttling decides:** it uses performance stats and per-character visibility, and characters that are closer and larger on screen get smoother animation (2021–2022 posts) — [DevForum: Updates to Animation Throttling](https://devforum.roblox.com/t/updates-to-animation-throttling/1672224), [DevForum: New ClientAnimatorThrottling](https://devforum.roblox.com/t/new-clientanimatorthrottling-property/1553697)
- **SLIM avatars (announced May 12 2026; update block Oct 20 2026):**
  - Platform R15 avatars are composited into one lightweight model with cloud-generated LoDs and throttled animation.
  - Rollout phases: opt-in via `Workspace.EnableSLIMAvatars` → opt-out → property removed. No dates are given.
  - Exclusions: R6, custom proportions, and "creator-controlled NPCs… even with the R15 schema"; any Model with a Humanoid isn't SLIM-rendered when streamed out.
  - Draw calls can be slightly *higher* with SLIM on (known bug) — [DevForum](https://devforum.roblox.com/t/introducing-support-for-platform-avatars-in-slim/4632702), [Roblox docs: SLIM](https://create.roblox.com/docs/workspace/streaming/slim)
- **SLIM bugs:** laggy movement on SLIM avatars with post-load modifications (Roblox found the root cause and planned a patch) — [DevForum](https://devforum.roblox.com/t/enableslimavatars-laggy-movement-bug/4633229). Accessories snapping back after leaving the streaming range — [DevForum](https://devforum.roblox.com/t/slim-on-avatar-return-to-default-position-after-moving-out-of-streaming-range/4706896)
- **SLIM for NPC characters is roadmapped for Early 2027:** "lightweight animated representations of streamed-out NPC characters" — [DevForum: Creator Roadmap 2026 Fall](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- **Baked poses instead of live physics:** the 10k-NPC developer replaced ragdoll deaths with animation keyframes baked from physics simulations (~10–13 s each) (Jan 22 2026) — [DevForum](https://devforum.roblox.com/t/10000-physical-npcs-running-with-60-fps-on-low-end-device/3660293)
- **Single-part skinned rigs:** a single-part skinned R15 rig with only root joints cut BulkMoveTo from ~6 to 2.5 ms for 1,000 zombies, but raised draw calls from ~300 to 1,000+ — [DevForum](https://devforum.roblox.com/t/struggling-to-efficiently-move-1000-assemblies/4203225)
- **Layered clothing skinning:** layered clothing drove `UpdateGeometryWithSkinning` to ~5 ms per frame on PCs in 2025, and disabling `LoadCharacterLayeredClothing` fixed it — [DevForum](https://devforum.roblox.com/t/updategeometrywithskinning-taking-loads-of-frame-time-with-skinned-mesh-rigs/3629660)

### Inferences
- **The people setup matches the cheap configuration:** `EvaluateStateMachine` off, anchored, no collisions, no Animate script. At ~3 µs per Humanoid on PC, 16 people cost well under 0.1 ms of Humanoid overhead. The likely real costs are animation posing, skinning (layered clothing), part movement and triangles (finding 3).
- **Throttling now applies to client-cloned people.** Since 2026-04-29, the pooled people are "local characters" and will be throttled automatically. That is free CPU savings, but nearby divers or swimmers that the camera is close to may visibly step at lower rates under load. If any procedural offsets are layered on top of tracks, they can stack. Set `PreferLodEnabled = false` only on the 1–3 nearest people, if at all.
- **Keep the Humanoid animator.** The anecdotal 2.5× FPS gap between Humanoid and AnimationController animators argues against switching people to AnimationController. That fits the current design, since the Humanoid is kept for clothing anyway. For non-avatar creatures, the evidence favours no Animator at all: math-driven bones or rigid poses.
- **Cheaper tiers beyond the 16 drawn people, in order of cost:**
  1. A posed, non-animated clone (a track stopped on one frame) at mid range.
  2. A baked single-mesh or impostor silhouette (one draw call each, instanced if shared) at fog range.
  3. Nothing.
- **R6 looks are cheaper per clone** (fewer parts and joints moving each frame). The gap hasn't been measured.
- **Don't plan on SLIM avatars for people.** Prey avatars are NPCs, so they are excluded until the early-2027 NPC SLIM ships, and even then only for streamed-out instances (client-created clones never stream).

### Gaps
- No phone measurement of N animated avatars (Humanoid + Animator), and no R6 vs R15 cost comparison, was found.
- Whether ClientAnimatorThrottling applies to AnimationController or bone-only rigs and to anchored-root clones, and what update rates it chooses, is undocumented.
- No per-AnimationTrack CPU cost figure was found.

## 5. Distance and update-rate LOD, impostors, mesh LOD (RenderFidelity), SLIM in 2026, and StreamingEnabled with client-created instances

### Takeaway
The engine offers little crowd LOD that this game can use. Automatic mesh LOD switches at 250 and 500 studs, SLIM models exclude anything animated or modified at runtime, SLIM avatars exclude NPCs, and client-created instances never stream. Crowd LOD has to be built in script: distance or frustum culling with hysteresis, round-robin update rates for distant entities, cheaper pooled meshes or impostors at range, and time-sliced scans over a spatial grid. Community systems report roughly 2× FPS from update throttling alone.

### Cited Findings
- **RenderFidelity (fetched 2026-11-03):** Automatic uses highest detail under 250 studs, medium at 250–500 and lowest at 500+. Precise is always highest. Performance "push[es] performance as much as possible", with no thresholds given. There's no note on mobile or quality-level effects — [Roblox docs: RenderFidelity](https://create.roblox.com/docs/reference/engine/enums/RenderFidelity). The official guide says Automatic or Performance lets meshes "fall back to less complex alternatives", and overusing Precise is a listed problem — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **SLIM models (fetched 2026-11-03):**
  - SLIM models exclude models that "play animations" or are "modified at runtime" (parts added or removed, materials or geometry changed), and models containing a Humanoid.
  - SLIM serializes model properties at publish or play time.
  - Unsupported platforms fall back to Disabled. The page doesn't state beta/GA status or name mobile.
  - It describes four zones: full instances; full instances with SLIM where cheaper; streamed out with SLIM composite; placeholder only — [Roblox docs: SLIM](https://create.roblox.com/docs/workspace/streaming/slim)
- **Low-end draw distance:** Roblox plans to raise the minimum draw distance on low-end devices from 200 to 500 studs (Late 2026), plus an adaptive streaming radius by device memory and CPU (Late 2026). Frustum streaming slipped to Late 2026 — [DevForum: Creator Roadmap 2026 Fall](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- **Update-rate throttling (Jan–Feb 2026, device unnamed):** splitting NPC rendering across frames took 1,000 NPCs from ~30 FPS unthrottled to ~60 FPS at ~333 NPCs per frame. The sample throttle is 300 per frame. Expect choppier motion, so the author calls it a last resort. A render-distance sample (July 2026) creates and removes models at 250 studs with a 20-stud cushion against flicker — [DevForum](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)
- **Chunked updates:** one system sends 2,500 NPCs per chunk for ~15 Hz per-NPC smoothness, and a commenter warned of uneven frame pacing (Jan 23 2026) — [DevForum](https://devforum.roblox.com/t/10000-physical-npcs-running-with-60-fps-on-low-end-device/3660293)
- **Distance culling with a frame budget (2024):** ~250 detail objects hidden beyond 300 studs, checking at most 50 per frame, with a spatial hash of 10-stud cells searching 9 cells. Expensive loops re-run only after the camera moves a set distance — [DevForum (MrChickenRocket)](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **Impostors:** BasedLOD (2025) describes impostors as a distinct LOD type, typically a camera-facing plane or octahedral set swapping pre-rendered views, usable as a generated or handmade LOD tier — [DevForum: BasedLOD](https://devforum.roblox.com/t/basedlod-smart-lod-with-runtime-generated-models/3655518). BillboardGuis add a draw call each and are full UI. A tens-of-thousands BillboardGui scene gained a lot by switching to decals, per a comment attributed to staff (search snippet) — [DevForum (MrChickenRocket)](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **Decals, textures and particles batch poorly** and add draw calls (official, fetched 2026-11-03) — [Roblox docs: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Streaming and client instances:** instances created by client scripts never stream out (per the 2026-10-30 report, citing the streaming docs) — [Roblox docs: Instance streaming](https://create.roblox.com/docs/workspace/streaming). SLIM avatars and NPC SLIM both act only on streamed-out instances — [DevForum](https://devforum.roblox.com/t/introducing-support-for-platform-avatars-in-slim/4632702)

### Inferences
- **Automatic LOD never fires inside the fog.** With `DRAW_RADIUS` 260 and fog at ~120–200 studs, every drawn fish is under 250 studs. Exceptions: species with `drawRadius` 500–4,000 (seagulls, boats, aircraft, giants), where Automatic LOD can help.
  - For fish, author a low-poly "far" mesh per species and swap pools beyond ~100–150 studs. Each far mesh is one more instanced draw call per species, so add it only for species common in view.
- **A three-tier crowd LOD that fits calm schools:**
  1. **Near (< ~80 studs):** every fish moved every frame; tail sway or bones on the nearest 20–30.
  2. **Mid (~80–180 studs):** fish moved on alternating frames, or at 20–30 Hz in round-robin. Closed-form positions mean a skipped frame is just a slightly stale pose, nearly invisible in murk.
  3. **Far / fog edge:** 10–15 Hz, or one moving impostor per school (a single instanced "school blob" mesh or a skinned school mesh moved by its anchor).
  - Draw this budget nearest-first, as the game already does.
- **Time-slice the 790-school scan and use a grid.** Bucket schools by the cells their path bounds touch (e.g. 64–128-stud cells), check only cells near the camera, and rebuild the nearest-first order at ~10 Hz or after the camera moves N studs, as the 2024 guide does. Scanning every school every frame is avoidable work on interpreted iPhones.
- **Skip SLIM for creatures.** Every creature is client-created and moving, so SLIM helps only static reef and wreck scenery, and only once confirmed on mobile.
- **The 500-stud minimum draw distance (Late 2026) doesn't change client-drawn fish,** which the game culls itself. It may raise scenery and triangle load on low-end phones, so re-measure after it ships.

### Gaps
- No Roblox-published crowd impostor technique or measured impostor cost on mobile was found.
- No documentation on what RenderFidelity "Performance" does, or whether quality level changes LOD distances.
- SLIM static models' GA or mobile status in Nov 2026 remains unconfirmed by an official post.

## 6. Client Luau budget: RunService event choice, interpreted-iPhone speed, Parallel Luau on phones, native code generation status

### Takeaway
PreRender blocks the render until it returns. The current docs allow "last-minute adjustments such as changing object positions" there, but say to use it "sparingly". Heartbeat runs after physics, where most scripts run. Native code generation runs only on servers and Android clients, per the docs as of 2026-11-03, so iPhones interpret everything. Client Parallel Luau has been reported capped at 3 workers, including on mobile, and setting CFrames isn't parallel-safe. Only the math can go wide; the BulkMoveTo must stay serial.

### Cited Findings
- **Event semantics (RunService docs, fetched 2026-11-03):**
  - **PreRender** fires before the frame renders; "the engine cannot start to render the frame until code running in this event has finished executing". It's "useful for last-minute adjustments such as changing object positions" but should be "used sparingly".
  - **RenderStepped** is "superseded by PreRender".
  - **BindToRenderStep** also blocks rendering.
  - **Order after rendering:** PreAnimation (after rendering, before physics) → PreSimulation → PostSimulation → Heartbeat ("when most scripts run") → replication sends.
  - The fixed-step parallel bindings (`BindToAnimationParallel`, `BindToSimulationParallel`) run due parallel bindings across Actor VMs within each phase, and the docs contradict each other on `task.synchronize` vs `task.desynchronize` — [Roblox docs: RunService](https://create.roblox.com/docs/reference/engine/classes/RunService)
- **Native code generation (fetched 2026-11-03):** "Native code generation is only supported for server-side scripts and client-side scripts on Android devices". Each natively compiled script consumes memory, compilation stops at a predefined code-size limit, and the best candidates are heavy table, `buffer` and typed `Vector3` math with few engine API calls. No speedup figures are given — [Roblox docs: Native code generation](https://create.roblox.com/docs/luau/native-code-gen). The roadmap lists Android native code gen as shipped and nothing for iOS or desktop — [DevForum: Creator Roadmap 2026 Fall](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- **Confusing failures:** an Aug 11 2026 bug report says native code generation shows `[native]` only on the server for that user's (non-Android) client, and warnings for unsupported devices are inconsistent — [DevForum](https://devforum.roblox.com/t/native-code-generation-warning-message-inconsistency-and-confusion-supported-devices-give-no-warning-if-it-chose-not-to-compile-as-ncg/4804395)
- **Native speedup (anecdotal, PC, 2023):** about 2× for arithmetic — [DevForum](https://devforum.roblox.com/t/td-game-entity-system-help-on-optimization/2612100?page=2)
- **iOS interpreter (2019, outdated):** Roblox reported Luau's gains were larger on Android than iOS "due to hardware differences". No current iPhone-vs-PC interpreter figures exist — [DevForum: Luau Recap Nov 2019](https://devforum.roblox.com/t/luau-recap-november-2019/386376?page=2)
- **Client worker threads:**
  - In-game clients were reported at 3 workers (8 in Studio) from Nov 2024 to Apr 2025. Mobile was reported rising "2 → 3", and one user measured 6 on mobile, which conflicts.
  - On Apr 17 2025, a relayed Roblox statement said the count "won't be a fixed number and will be tied to the number of CPU cores", with no timeline — [DevForum](https://devforum.roblox.com/t/worker-count-capped-at-3-in-game/3262835)
  - A Feb 2026 tutorial still states the client parallel cap is 3 and notes CFrame setting isn't parallel-safe — [DevForum](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)
- **Lookups:** `FindFirstChild` in Heartbeat or PreRender paths is ~20% slower than the dot operator and ~8× slower than a cached reference (May 2026 community tutorial) — [DevForum](https://devforum.roblox.com/t/the-definitive-tutorial-to-game-optimization-everything-you-need-to-know/4629258)
- **Interactive frame-time targets:** 33.33 ms at 30 FPS, 16.67 at 60 and 8.33 at 120 (same tutorial) — [DevForum](https://devforum.roblox.com/t/the-definitive-tutorial-to-game-optimization-everything-you-need-to-know/4629258)

### Inferences
- **The wiki contradicts itself on PreRender.** rendering.md says "use PreRender only for the camera", while fish-simulation.md has `FishLooks` drawing on PreRender. The 2026 docs allow position changes in PreRender "sparingly", so neither is wrong in principle. But a 450-fish BulkMoveTo plus a 790-school scan is not "sparing" on an iPhone. Options:
  - **Keep only the final BulkMoveTo in PreRender** (it must see the current server time to stay in sync with the camera). Move the school scan, nearest-first sort and CFrame computation for mid and far tiers into Heartbeat or the parallel phase, writing into a preallocated CFrame array that PreRender just submits.
  - **Move all fish drawing to Heartbeat.** Fish then lag the camera by up to one frame. That's harmless for slow ambient fish, but noticeable for fish the camera is passing quickly, and for eaten-fish borrows attached to the jaw, which should stay in PreRender.
  - **Either way, record the change** in the wiki's History and fix the contradiction.
- **Parallel Luau can compute but not move.** With ≤3 workers, it can compute closed-form positions for mid and far schools into a `buffer` or SharedTable; a serial PreRender BulkMoveTo then applies them. Cross-actor data passing costs money, though, so it only pays if the closed-form math dominates. Measure serial first; on an interpreted iPhone, the math (sin/cos per fish for wander) is likely the dominant Luau cost.
- **`--!native` on the client fish math** is free on Android and a no-op on iOS. Size `MAX_DRAWN` and update tiers for the iPhone interpreter. Consider a lower `MAX_DRAWN` (e.g. 300) when `UserInputService` or device memory hints at a low-end iPhone, while keeping the nearest-first order.
- **Avoid sin/cos where you can.** The closed-form wander costs `sin` per axis per fish. A precomputed sine table, or incremental rotation (complex-multiply) updates kept in preallocated arrays, cuts interpreter cost. That matters most on iOS.

### Gaps
- No ms-level benchmark of Luau interpreter speed on current iPhones versus PC or Android native was found.
- No official 2026 figure for client worker-thread counts on phones exists (the CPU-core-based change has no confirmed ship date).
- No source measures PreRender vs Heartbeat placement on frame time (render-thread overlap) on mobile.

## 7. Roblox games and DevForum posts that draw thousands of client-side NPCs: techniques and numbers

### Takeaway
Every public success follows the same pattern: data-only NPCs on the server, a compact bit-packed or delta stream, clients drawing single-part or skinned representations, BulkMoveTo or bones for movement, interpolation, and update throttling or chunking. The only phone figure remains 10,000 NPCs on an iPhone 8 Plus (May 2025, self-reported, later called outdated). Recent 2026 posts report 1,000–1,750 NPCs at ~60 FPS on unnamed hardware, and say client rendering, not networking, is the bottleneck.

### Cited Findings
- **10,000 zombies, iPhone 8 Plus (May 22 2025):** 55–60 FPS (60 when not all in view), CPU 15–27 ms / GPU 17–30 ms (inconsistent with the FPS, see finding 2), ~800 MB memory, 100–120 KB/s receive, no LOD/throttle/parallel.
  - The client creates NPCs from server data and lerps CFrames at 40 Hz between ~5 Hz server updates.
  - Later versions moved to ~20 Hz, chunked updates, delta coding with an rANS entropy coder, baked ragdoll keyframes, and non-Humanoid raycast walkers (Jan 2026).
  - The author marked the original post "outdated now" — [DevForum](https://devforum.roblox.com/t/10000-physical-npcs-running-with-60-fps-on-low-end-device/3660293)
- **Simulated NPC tutorial (Apr–May 2026, device unnamed):**
  - Performance: 250 NPCs ~150 FPS at ~29 KB/s; 1,000 NPCs ~60 FPS at ~100–105 KB/s; latest 1,750 NPCs ~60 FPS at ~100 KB/s. The author estimates 2,000–3,000 "if client rendering weren't the bottleneck".
  - Each NPC is 64 bits every 0.1 s, and the client lerps toward targets on RenderStepped.
  - Replies: 500 NPCs at ~36 KB/s and 60–70 FPS; 1,000 NPCs at 20–21 KB/s at 20 Hz "with lag from BulkMoveTo" — [DevForum](https://devforum.roblox.com/t/simulating-thousands-of-moving-npcs-with-humanoidsphysics-performantly/4603494)
- **1,000 zombies, PC (Jan 2026):** 45 FPS → 180 FPS in Studio via single-part skinned rigs and `Motor6D.Transform` (finding 1) — [DevForum](https://devforum.roblox.com/t/struggling-to-efficiently-move-1000-assemblies/4203225)
- **Tower-defense entity systems (2023, PC, possibly outdated):** 10k R6 bodies on control bones at <0.6 ms render update; 18k entities tracked by 79 towers at 60 FPS; 150k bodiless entities in just under 16 ms; 10k entities with moving bodies ~6.5 ms. Native code gen gave ~2× on arithmetic — [DevForum](https://devforum.roblox.com/t/td-game-entity-system-help-on-optimization/2612100?page=2)
- **Client NPC rendering tips (Jan–Jul 2026):** BulkMoveTo with FireCFrameChanged, frame-split rendering (1,000 NPCs ~30 → ~60 FPS), dt-scaled lerp (0.05 at 60 FPS), four-frame in-betweening of ~20 Hz updates, and a 250-stud render distance with a 20-stud cushion — [DevForum](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)
- **RTS with 200+ units:** BulkMoveTo for 1,000 client HumanoidRootParts gave +70% FPS, and buffers were used for remote payloads — [DevForum](https://devforum.roblox.com/t/how-we-are-developing-an-rts-game-with-good-performance-for-more-than-200-units/3281168)
- **Roblox-published pet/coin example (2024):**
  - Up to 360 pets and 200 coins per player, kept as server data tables and driven by client math with BulkMoveTo.
  - Pets skip PivotTo and raycasts when unchanged, and coins are anchored after bouncing.
  - Detail objects are culled beyond 300 studs at ≤50 checks per frame — [DevForum (MrChickenRocket)](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **QuickPart (Oct 2026):** redrawing part-like geometry through EditableMesh vertex writes measured ~3× faster than BulkMoveTo FireCFrameChanged for 1,000 independent parts, and ~147× for one rigid model, in Studio. It is unpublished and has no device data — [GitHub](https://github.com/nightcycle/quick-part). (The 2026-10-30 report notes EditableMesh is restricted to ID-verified 13+ creators and has strict client memory budgets.)
- **Astro Force:** beyond the bandwidth article in the earlier report (100 units at 10 Hz with 16-bit positions), no public description of its client rendering technique was found.

### Inferences
- **The game's drawn load is mid-pack.** At 450 drawn fish plus 16 people, it is below the 1,000–1,750-NPC 2026 tests that reached ~60 FPS. But those tests ran on unnamed, probably PC, hardware, and several report BulkMoveTo or client rendering as the limit. The iPhone 8 Plus run hit ~60 FPS only with very simple NPCs and ~800 MB of memory. That is above the wiki's ~500–600 MB target, so don't use it as a capacity promise.
- **Under 1,000 fish, update throttling buys the most.** Splitting a 1,000-NPC update into ~333-per-frame batches doubled FPS. For calm schools, round-robin mid and far tiers (finding 5) should give a similar gain without network cost, since positions are closed-form.
- **Prototypes worth timing on the first-milestone phones** (D13: a 2–3 GB Android and an older iPhone), each against the current FireCFrameChanged-BulkMoveTo-of-450 baseline. Record p95 frame time, MicroProfiler BulkMoveTo / `notifyVisuallyMovingPrimitives` / render tags, draw calls (Shift+F2) and memory:
  - (a) A per-school skinned mesh with one bone per fish for mid and far tiers.
  - (b) Round-robin tiers.
  - (c) A grid-bucketed, time-sliced school scan.
- **EditableMesh-style redraw (QuickPart) is fast on paper**, but restricted and memory-budgeted. Keep it as a watch item, not a plan.

### Gaps
- No 2025–2026 mobile measurement of a client-drawn crowd other than the iPhone 8 Plus test was found. Android-specific crowd numbers are entirely missing.
- Astro Force's and major tower-defense games' client rendering techniques are not publicly documented in detail.
- No open-source, maintained client crowd renderer module with mobile benchmarks was found.
