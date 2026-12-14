# Roblox client memory on phones: assets (what loads, what it costs, what frees it), as of 2026-11-14

Companion to `research_notes/Roblox adaptive graphics and device signals/notes.md` (2026-11-12), called **[earlier notes]** below. That file already covers the memory APIs (`Stats:GetTotalMemoryUsageMb`, `GetMemoryUsageMbForTag`, `MemoryTrackingEnabled`), the 1.3 GB guideline, crash points on 2 to 4 GB iPhones, Apple and Android kill behaviour, Harmony, and the EditableMesh budget. It is cited here instead of repeated.

Source labels: **[official docs]** = create.roblox.com or the Roblox/creator-docs repo that generates it. **[Roblox staff]** = a DevForum announcement, or a reply written as the engine team. **[community]** = developers' posts and measurements. **[API dump]** = robloxapi.github.io. **[computed]** = my arithmetic from the cited numbers. **UNVERIFIED** = I could not confirm it from a source I opened.

How the pages were read: each page was fetched and summarised by a tool that returns short exact fragments, so quotes below are fragments, not whole paragraphs. DevForum staff badges do not survive that fetch. Where I call a reply staff, it is because the person authored an Announcements post (staff only) or writes as the team ("we have some code that"), and I say so where it matters.

## Headline numbers

| Thing | Number | Source and date |
|---|---|---|
| Empty baseplate on a phone | about 350 to 650 MB (350 on a Pixel 4 in 2019, 500 in 2022, "a minimum of 650mb" in 2024) | community, section 1 |
| What a 2 GB phone gives Roblox | "only about 800MB is usable" before a crash; staff-category guideline is under 1.3 GB in total | community 2024-12; [earlier notes] |
| Uncompressed texture | 4 bytes a pixel plus one third for mipmaps: 1024×1024 = 4 MB (5.3 MB with mips), 512×512 = 1 MB (1.3), 2048×2048 = 16 MB (21.3) | computed; matches a measured 256×256 at 0.333 MB (community, 2023) |
| Compressed texture on a phone | "50 - 70% less memory than PNG textures" (ETC), so roughly 1.6 to 2.7 MB for a 1024×1024 with mips | staff 2020 for the percentage; the MB is computed and the format today is UNVERIFIED |
| Low-memory tier | under 3.5 GB of device memory: no 4k, avatars capped at 1k; before streaming, mip levels were dropped on devices up to 4 GB | staff 2025-12, 2026-02, 2025-07 |
| Audio held decoded | about 10 MB a minute of stereo (a 42 s clip measured at 7.5 MB) | community measurement 2023; rate computed |
| Audio streamed | "We never have the whole thing in memory at once"; about 0.3 MB for each playing copy of a 150 s file | staff 2017; community 2024 |
| One Part in Workspace | about 3.3 KB of client memory (650 MB for 200,000) | community measurement, PC, 2022 |
| One TextLabel | "roughly 2kb per instance" | staff 2021 |
| CanvasGroup | "an extra texture of size AbsoluteSize.x * AbsoluteSize.y" with DPI scaling: about 11.9 MB for a full phone screen at 4 bytes a pixel | staff 2022; MB computed, format UNVERIFIED |
| EditableImage | 4 MB for 1024×1024, never streamed, never compressed for you | staff 2024 ([earlier notes]); community 2025 |
| Shadow map atlas | "~150-300MB texture atlas depending on how much memory is available", in untracked memory | staff 2023 (PC context; phone figure UNVERIFIED) |
| Unique avatar looks | "approx 1mB - 2mB" for each clothing combination; 200 to 300 MB of cache after about 10 new looks on PC | community 2022 |

## 1. What a client's memory is made of

### Takeaway
The Developer Console's Memory tab splits memory into CoreMemory (the engine), PlaceMemory (what the game builds, with about two dozen subcategories), PlaceScriptMemory, CoreScriptMemory and UntrackedMemory. The `DeveloperMemoryTag` enum mirrors the PlaceMemory subcategories for scripts. An empty baseplate already costs a phone about 350 to 650 MB, most of it Core and Untracked, which the game cannot touch. In real games the part a developer controls is dominated by assets (textures first, then meshes, audio and avatars) and by instance count.

### Cited Findings
- **Console categories** [official docs]. — [Memory usage](https://create.roblox.com/docs/studio/optimization/memory-usage)
  - CoreMemory: "Memory usage by the core building processes of the engine" (networking, avatars, GUI elements the engine owns).
  - PlaceMemory: how the game is built (models, terrain, parts, scripts, custom elements).
  - UntrackedMemory: "Memory allocations that the system can't easily attribute to a particular source."
  - PlaceScriptMemory: scripts and custom memory tags. CoreScriptMemory: "internal engine scripts that you don't have direct control over."
  - "PlaceMemory and PlaceScriptMemory are the most important ones for performance optimization."
- **PlaceMemory subcategories, as the console page words them** [official docs]. — [Memory usage](https://create.roblox.com/docs/studio/optimization/memory-usage)

  | Subcategory | What the page says it holds |
  |---|---|
  | HttpCache | "Assets (images, meshes, etc.) loaded from Roblox servers and now held in a cache in memory." |
  | Instances | Instances in the place |
  | Signals | "Signals that fire between instances" |
  | LuaHeap | "Heap memory for both core scripts (scripts that ship with the Roblox client) and custom scripts." |
  | Script | "Luau scripts." |
  | PhysicsCollision | "Collision data for physics simulations." |
  | PhysicsParts | "Physics geometry and kinetics." |
  | GraphicsSolidModels | "Graphics data to render solid models." |
  | GraphicsMeshParts | Graphics for MeshPart objects |
  | GraphicsParticles | "Graphics for particle systems." |
  | GraphicsParts | "Graphics for parts." |
  | GraphicsSpatialHash | "General rendering." |
  | GraphicsTerrain | "Graphics for terrain." |
  | GraphicsTexture | "Texture memory." |
  | GraphicsTextureCharacter | "Texture memory for characters." |
  | Sounds | "In-memory sounds." |
  | StreamingSounds | "Streaming sounds." |
  | TerrainVoxels, TerrainPhysics | Terrain voxels and terrain physics |
  | Gui | "Memory used by common GUI elements." |
  | Animation | Poses and cached KeyframeSequence data for avatar animations |
  | Navigation | Supporting structures for PathfindingService |

- **`DeveloperMemoryTag` in 2026** [official docs]: Internal 0, HttpCache 1, Instances 2, Signals 3, LuaHeap 4, Script 5, PhysicsCollision 6, BaseParts 7, GraphicsSolidModels 8, GraphicsMeshParts 10, GraphicsParticles 11, GraphicsParts 12, GraphicsSpatialHash 13, GraphicsTerrain 14, GraphicsTexture 15, GraphicsTextureCharacter 16, Sounds 17, StreamingSounds 18, TerrainVoxels 19, Gui 21, Animation 22, Navigation 23, GeometryCSG 24, GraphicsSlimModels 25. The enum's summaries add detail the console page lacks: Signals is "events, signals, and connections"; GraphicsTextureCharacter is the texture composition maps generated for Humanoids; Sounds is sound data and StreamingSounds is sound playback; Gui is GUI element data and rendering; GraphicsSpatialHash is the lookup tables used for rendering. — [DeveloperMemoryTag.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/DeveloperMemoryTag.yaml)
  - The two lists do not match exactly: the console page has PhysicsParts and TerrainPhysics, the enum has BaseParts (7) instead and no TerrainPhysics, and the enum's GeometryCSG and GraphicsSlimModels are missing from the console page. Values 9 and 20 are unused.
  - No tag exists for EditableMesh, EditableImage, fonts or shadow maps ([earlier notes], section 3).
- **Graphics memory is its own pool** [Roblox staff, CycloneUprising, 2017-07-21]: asked for target values for each category, the answer was "So short answer, no"; limits vary by platform, and graphics memory is reserved separately, so memory freed there cannot be spent on sounds. — [Client Memory Management: A Roblox Developer Guided Meditation](https://devforum.roblox.com/t/client-memory-management-a-roblox-developer-guided-meditation/43894)
- **What sits in Untracked** [Roblox staff, TigerRabbit2, 2023-07-07 and 2023-07-11, writing as the engine team]:
  - "This is largely due to systems determining how much memory is available and using it as well as features."
  - "texture cache uses more memory when it is available to limit the amount of texture reloads require."
  - "systems like shadow maps, use a ~150-300MB texture atlas depending on how much memory is available."
  - "So this is expected behavior." Tracking "will improve in the future."
  - The reporter's numbers for an empty baseplate: untracked "goes up to 300-400" on PC and "around 150" on mobile (no units given; MB by context).

  — [Unusual high untracked client memory in empty baseplate](https://devforum.roblox.com/t/unusual-high-untracked-client-memory-in-empty-baseplate/2452797)
- **Empty baseplate on phones** [community, all anecdotal]:
  - 2019-11: 230 MB on a client with one player; "my Pixel 4 was at 350 MB".
  - 2022-06: "core memory is 256MB, untracked is 200MB"; an empty baseplate on a phone "uses 500 MB".
  - 2024-01: "a minimum of 650mb of ram on mobile devices" and "over 1gb of ram on pc"; "the Roblox core uses a minimum of 465Mb on pc".

  — [As a Roblox developer it's currently impossible to hit the 200.00 MB memory target](https://devforum.roblox.com/t/as-a-roblox-developer-its-currently-impossible-to-hit-the-20000-mb-memory-target-set-by-the-performance-stats/386183)
  - 2020: mobile untracked memory of 200 to 300 MB against 0 on desktop for the same game; 400 MB in a popular game on joining. — [Mobile devices use 2x (or more) memory than PC?](https://devforum.roblox.com/t/mobile-devices-use-2x-or-more-memory-than-pc/747866)
  - 2025-07: "You can even notice baseplates taking around 1.5GB of RAM these days" (device not stated, probably a PC). — [All materials VERY blurry on 2 GB ram mobile devices](https://devforum.roblox.com/t/all-materials-and-many-textures-and-decals-very-blurry-on-2-gb-ram-mobile-devices-even-in-a-baseplate-game/3414955)
- **How much of the phone Roblox gets** [official docs]: "Roblox does not have access to all of a device's memory", and low-end devices "have severe memory limitations and are susceptible to crashes due to out of memory (OOM) errors." — [Design for performance](https://create.roblox.com/docs/performance-optimization/design) A bug reporter measured "only about 800MB is usable by Roblox" on a 2 GB device: "If it hits that limit, it crashes mid-game" [community, KnightMB, 2024-12-14]. A staff reply a year later: "We've made many improvements to memory management in low RAM scenarios" [Roblox staff, 2025-11-13]. — [Streaming Enabled Can Run Over Memory Management to Crash Client](https://devforum.roblox.com/t/streaming-enabled-can-run-over-memory-management-to-crash-client/3305729)
- **What dominates the controllable part:**
  - The docs' own order of asset problems: duplicated assets, too many assets, audio ("Audio files can be a surprising contributor to memory usage, particularly if you load all of them into the client at once"), and high-resolution textures; and "The highest impact mechanism available to creators to improve client memory usage is to enable instance streaming" [official docs]. — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
  - Roblox's Modern City template: 280 MB of texture memory without texture streaming, 155 MB with it [Roblox staff, 2025-12-12]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
  - A game with 1024×1024 textures: "when running on new android devices our texture memory jumps from 500MB to 1.3GB!" [community, 2020-05]. — [Issues with too much usage of memory and large textures](https://devforum.roblox.com/t/issues-with-too-much-usage-of-memory-and-large-textures/579522)
  - Engine regressions can dwarf all of it: in January 2024 GraphicsParts grew to seven times its size on mobile at the 20 minute mark until staff shipped a workaround [community and Roblox staff, 2024-01 to 2024-02]. — [Increase in memory causing crashing on mobile devices](https://devforum.roblox.com/t/increase-in-memory-causing-crashing-on-mobile-devices/2805203)
- Animation can grow too: one developer saw the Animation category go from about 6 MB to 116 MB in a server; a common cause is calling `LoadAnimation` each time instead of once per character [community, 2023-04]. — [Every time a new unique character mesh loads in it leaks memory](https://devforum.roblox.com/t/1992097)

### Inferences
- **The budget a game really has on a 2 to 3 GB phone** is the ceiling (800 MB by one measurement on 2 GB, 1.3 GB by the staff-category guideline) minus an engine floor of 350 to 650 MB. That leaves somewhere between 150 MB and 900 MB for every texture, mesh, sound, avatar and instance the game adds. Plan for the low end: about 300 to 400 MB.
- Untracked memory scales with what the device has. A phone's 150 MB against a PC's 300 to 400 MB shows the engine already shrinks its own caches and the shadow atlas, so PC readings overstate a phone's baseline and understate how tight the rest is.

### Gaps
- No official or staff figure for an empty baseplate on any phone, and no 2026 measurement at all. Measure Test1's baseline on the target phones with the Memory tab before and after the game's own assets load.
- No source ranks categories for a typical game with numbers.

## 2. Textures

### Takeaway
Texture memory depends only on pixel count. An uncompressed texture is 4 bytes a pixel plus a third for mipmaps. Phones get compressed textures (staff said ETC in 2020, 50 to 70% smaller), UI on PC is exempt from compression, and nobody at Roblox has named today's formats.

Since December 2025 the engine streams world textures inside a memory budget that Harmony sets each frame, so on a phone the world's textures shrink themselves. What is **not** in that budget is what a game must size by hand: 2D UI images, SurfaceGui textures, the Sky, Terrain, classic clothing, thumbnails and EditableImages. ParticleEmitter and Beam textures joined streaming in March 2026.

### Cited Findings
- **Pixels decide, not file size** [official docs]: "Graphics memory consumption for a texture is unrelated to the size of the texture on the disk"; "the number of pixels in the texture determines memory usage"; "a 1024x1024 pixel texture consumes four times the graphics memory of a 512x512 texture". Uploads are transcoded to a fixed format, "so there is no memory benefit to uploading images in a color model associated with fewer bytes per pixel." "Unless an image is occupying a large amount of physical space on the screen, it usually needs at most 512x512 pixels"; "Most minor images should be smaller than 256x256 pixels." — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Measured bytes** [community, SamSwifthoof, 2023-03-13 to 2023-03-14, PC, inspected with RenderDoc]: a 256×256 8-bit RGBA texture was reported at 0.333 MB where the plain sum gives 256 KB. The fix to match the console's GraphicsTexture figure: "just calculate and sum all the mipmap levels." Formats differ by texture and are "platform specific since they are DX11 formats." — [How is memory usage calculated for textures in Roblox?](https://devforum.roblox.com/t/how-is-memory-usage-calculated-for-textures-in-roblox/2216842)
- **Computed sizes** [computed], 4 bytes a pixel, with the full mip chain in brackets:

  | Size | Uncompressed | At 1 byte a pixel (8 bits a pixel compressed) | At half a byte a pixel |
  |---|---|---|---|
  | 256×256 | 0.25 MB (0.33) | 0.06 MB (0.08) | 0.03 MB (0.04) |
  | 512×512 | 1 MB (1.33) | 0.25 MB (0.33) | 0.13 MB (0.17) |
  | 1024×1024 | 4 MB (5.33) | 1 MB (1.33) | 0.5 MB (0.67) |
  | 2048×2048 | 16 MB (21.3) | 4 MB (5.33) | 2 MB (2.67) |
  | 4096×4096 | 64 MB (85.3) | 16 MB (21.3) | 8 MB (10.7) |

  Which compressed column applies on a given phone is UNVERIFIED: 8 bits a pixel is what ETC2 with alpha, ASTC 4×4 and BC3 or BC7 use, and 4 bits a pixel is ETC1, ETC2 without alpha and BC1 (general graphics knowledge, not a Roblox source).
- **Compression on phones** [Roblox staff, pbloxi, 2020-08-12]: the 2018 mobile work moved to native ETC textures, and "The native ETC textures use 50 - 70% less memory than PNG textures on mobile devices." Native DXT on Windows was to "reduce the memory used by your games by up to 50%". — [Upcoming Platform-wide native DXT textures for Windows Clients Experiment](https://devforum.roblox.com/t/upcoming-platform-wide-native-dxt-textures-for-windows-clients-experiment/717554)
- **What is exempt** [Roblox staff, fnublox, 2023-09-14, writing as the team]: "We applied compression to most textures (there's exception e.g. UI on PC) for both memory and performance reasons." "So this isn't technically a bug." — [Texture compression and weird pixel grains after importing to studio](https://devforum.roblox.com/t/texture-compression-and-weird-pixel-grains-after-importing-to-studio/2591486)
- **UI images on phones are compressed** [Roblox staff, m0bsterlobster, 2025-07-01, in a thread about ImageLabel sprite sheets on mobile]: compression is "inherently lossy" and "unavoidable for performance on certain platforms", and "we currently do not have specific work planned to directly address this particular artifact." The developer in that thread measured 100 to 200 MB of typical use and 400 MB with everything loaded for a sprite-sheet game, and added that "EditableImages now compresses themselves on mobile as well" [community, 2025-07-02, UNVERIFIED]. — [Compression of pixelated ImageLabels on mobile](https://devforum.roblox.com/t/compression-of-pixelated-imagelabels-on-mobile-unavoidably-ruins-our-games-aesthetic-graphics/2506241)
- **Low-memory phones before streaming** [Roblox staff, TigerRabbit2, 2025-07-17 to 2025-07-28]:
  - "We have had a lot of issues with devices going Out Of Memory and crashing when using lots of large textures."
  - "So we have some code that on low memory devices drops some mip levels and uses less memory, but does look a bit blurrier."
  - "(This includes 4GB devices, due to rules on how operating systems distribute actual memory to apps." "just because your device is 4GB, doesn't mean your app gets 4GB memory".
  - UI is spared: "we filter certain textures out (like text textures) to prevent this issue." A Decal showing text is not: "we assume world usage and not UI, so on low memory devices the texture resolution is lowered." The fix offered: "use SurfaceGUI".

  — [All materials VERY blurry on 2 GB ram mobile devices](https://devforum.roblox.com/t/all-materials-and-many-textures-and-decals-very-blurry-on-2-gb-ram-mobile-devices-even-in-a-baseplate-game/3414955) Developers saw the same on devices "with up to 3 GB of Ram", skybox included, from about November 2024 [community]. — [The skybox is blurry on many mobile devices](https://devforum.roblox.com/t/the-skybox-is-blurry-on-many-mobile-devices-even-on-graphics-quality-10/3248184)
- **Texture streaming** [Roblox staff, FGmm_r2, 2025-12-12, updated 2026-03-23]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
  - "textures rapidly load in at a baseline quality first and in order of importance"; the system "biases toward retrieving a minimally acceptable mip resolution on all instances first".
  - Each texture's ideal resolution comes from the importance of what it is mapped to, "(e.g., screen footprint)" and distance from the camera. Advice: "Use near-uniform texel density in your UV-mapped meshes."
  - When the budget runs short "it will first trim mip levels above the ideal resolution on less important objects", then "it will continue trimming mips below the ideal resolution".
  - "If a low-memory event occurs, the system can safely drop back down to the green line with no quality loss", and in the worst case "all the way down to the grey line" (the baseline).
  - The load spike at join is "One of the leading causes of OOM crashes on low-end devices"; with streaming "these spikes are smoothed out over time".
  - Textures are transcoded in the cloud into "Mippacks"; "Everything the engine does download is compressed in flight and at rest", from the CDN "or from the local disk cache".
  - Measured on the Modern City template: 280 MB of texture memory without streaming and 155 MB with; ideal quality at the spawn point needs about 50 MB.
  - No per-tier budget in MB is published. See [earlier notes], section 3, for Harmony and the absence of any script API or opt-out.
- **What streams and what does not** (status table of 2026-03-23) [Roblox staff]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855); [the same thread, post 89](https://devforum.roblox.com/t/introducing-texture-streaming/4144855?page=5)

  | Status | Instances |
  |---|---|
  | Streaming, with 4k | "MeshPart (Skinned and Unskinned meshes), SurfaceAppearance, Texture, Decal, MaterialVariant" |
  | Streaming | "Beam, ParticleEmitter" ("Beam and ParticleEmitter instances now support Texture Streaming", 2026-03-23) |
  | Streaming, no 4k yet | Base materials on PartOperation and BasePart |
  | "Work in Progress" | "2D UI Textures, SurfaceGUI textures, Terrain, TerrainDetail, Sky" |
  | "No plans to enable" | "Classic clothing" (Shirts, Pants), "Thumbnails" (rbxthumb://) and "EditableImage" |

  Two community posts from April 2026 speak of UI textures loading slowly on 3G and of "UI texture streaming" not refreshing a CanvasGroup, which suggests UI streaming began rolling out after the table. No staff post confirms it. Whether 2D UI textures stream in November 2026 is UNVERIFIED.
- **Maximum resolution.**
  - Before June 2024 uploads over 1k were downsized. Since then "we are now preserving images uploaded at resolutions up to 8k", at first only for Creator Store previews, with "no timeline to support high-resolution images in-experience yet" [Roblox staff, 2024-06-27]. — [Retaining High Fidelity Images](https://devforum.roblox.com/t/retaining-high-fidelity-images/3042460)
  - 4k rendering came with streaming: Studio beta 2025-12-12, published experiences 2026-01-30. "Every instance that supports texture streaming will also support 4k texture rendering." Imports up to 8k "are stored at original quality, and will be transcoded down to 4k today". On a device without the memory, "Texture Streaming will automatically serve a lower-resolution version that fits its memory budget." Assets already uploaded above 1k upgrade automatically [Roblox staff, FGmm_r2]. — [[Studio Beta] 4k Texture rendering](https://devforum.roblox.com/t/studio-beta-4k-texture-rendering/4144950)
  - Android under 3.5 GB: "now support Texture Streaming but not 4k textures" [Roblox staff, 2026-03-23]. — [Introducing Texture Streaming, post 89](https://devforum.roblox.com/t/introducing-texture-streaming/4144855?page=5)
  - The docs now say "Roblox supports up to 4096×4096 pixel texture resolutions (4K)", while their UV section still says "up to 1024×1024 pixel spaces for texture maps" [official docs]. — [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)
  - UI images are outside streaming, so they have no route to more than 1024×1024 that I could find. That UI images are still delivered at 1024 or less in 2026 is UNVERIFIED (community posts only, mostly older). The upload limit is 8192 pixels a side [community, 2026-01]. — [ContentProvider doesn't preload ImageLabels](https://devforum.roblox.com/t/contentprovider-doesnt-preload-imagelabels/4039525)
- **SurfaceAppearance** [official docs]: "the engine bakes its individual texture maps into a single texture pack asset", which "stores the compressed runtime texture data". Maps are ColorMap, NormalMap, MetalnessMap, RoughnessMap and an emissive mask. Scripts cannot change the maps, "as the necessary pre-processing is usually too expensive during runtime." `Color` "Applies a tint to your existing colormap." — [SurfaceAppearance.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SurfaceAppearance.yaml) Source formats: colour and normal are RGB (24-bit), roughness, metalness and the emissive mask are single-channel 8-bit; the budget rule is 256×256 for every 2×2×2 units an asset fills, with 1024×1024 the stated maximum for full-body characters [official docs]. — [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)
- **One texture, many tints** [official docs]: "Instead of using separate textures for different colors, upload a single texture and use the SurfaceAppearance.Color property to apply various tints to it." Built-in materials "use far less memory than custom textures." — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve); [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- **Sprite sheets are the documented UI practice** [official docs]: "You might also consider using sprite sheets to load many smaller UI images as a single image", with `ImageRectOffset` and `ImageRectSize`. — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Sky**: the Sky class page gives no resolution limit; its default faces are named `sky512_bk.tex`, so the engine's own sky is 512 a face [official docs]. — [Sky.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sky.yaml)

### Inferences
- **A 1024×1024 UI sheet on a phone** costs between about 1 MB (8 bits a pixel, no mips) and 2.7 MB (staff's 50% saving off an uncompressed sheet with mips), against 4 to 5.3 MB on PC where UI is exempt from compression. A 2048×2048 sheet, if the engine keeps it at that size, would be four times those figures; nothing shows UI images above 1024 being kept. Five HUD sheets at 1024 are therefore about 5 to 14 MB on a phone and 20 to 27 MB on PC. Worth trimming, but not where hundreds of MB hide. Measure with `GraphicsTexture` (or `Gui`) before and after the HUD builds.
- **Why UI images matter more than their size suggests:** they are outside the streaming budget and are spared the low-memory mip drop, so they stay at full size on exactly the phones where everything else shrinks. An ImageLabel flipbook sheet behaves like any UI image. A ParticleEmitter flipbook sheet is a world texture: since March 2026 it streams, so on a low-memory phone it may be drawn from a lower mip (blurrier bubbles) and costs less.
- **A SurfaceAppearance with all four maps** is at most four textures' worth of pixels: about 4 MB at 1024×1024 if every map is 8 bits a pixel with mips, less if roughness and metalness share a packed texture. The pack layout is UNVERIFIED. With only a colour map the engine's cost for the missing maps is unknown; compare `GraphicsTexture` for a mesh with `TextureID` against the same mesh with a colour-only SurfaceAppearance.
- **The Sky is the one large world texture that does not stream.** Six faces at 1024×1024 are 24 MB uncompressed (32 MB with mips) or 6 to 8 MB at 8 bits a pixel; at 512 they are a quarter of that. Each different sky a place swaps to is a second set, held by the texture cache until memory runs short.
- A game cannot pin a texture's quality or opt out, so art that depends on crisp detail at low mips (text on a Decal, pixel art) should move to UI objects, which are filtered out of the reduction.

### Gaps
- The compression formats Roblox uses on iOS and Android in 2026, whether UI images get mipmaps, and the texture budget in MB for each device tier: none published.
- Whether 2D UI textures are streamed as of November 2026.
- What a colour-only SurfaceAppearance costs beside a plain `TextureID`.

## 3. Assets outside Workspace, and when anything is unloaded

### Takeaway
Instances in ReplicatedStorage always exist on every client, but their heavy data mostly does not load until something uses it: textures load when drawn, mesh geometry when the part is in Workspace. **Sounds are the exception: a Sound with a SoundId loads wherever it sits.** Once loaded, assets sit in caches that have their own budgets. The engine frees them when memory runs short, not when the last user is destroyed, and no script can force it. Textures that nothing draws are the one thing the engine collects by itself, which is why preloading invisible UI images does not stick. `Visible = false` frees nothing that a CanvasGroup holds.

### Cited Findings
- **When content loads** [official docs]: "Usually, content is loaded only when it starts being used." Assets "are streamed in as required". `RequestQueueSize`: "Items are added to the client's request queue when an asset is used for the first time". — [ContentProvider.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ContentProvider.yaml)
- **`PreloadAsync`** [official docs]: it yields until the assets of the given Instances have loaded ("such as a Decal or a Sound"). For textures, "the Engine will download and store textures used by those Instances in its disk cache", and "the Engine may reduce memory consumption by unloading the textures after preloading them." SurfaceAppearance and MaterialVariant "are not supported": calling it on one "will not do anything, but the associated textures will still be streamed in during runtime." — [ContentProvider.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ContentProvider.yaml)
- **Unused textures are collected** [Roblox staff, LuigiBurger, 2025-11-14 to 2026-02-06]: preloading ImageLabels in a disabled ScreenGui does not keep them, because "the engine will think these textures are unused and collect them". "This saves memory and reduces out-of-memory crashes." A fix that would "forcibly mark preloaded textures as used, preventing collection" was dropped because "this is at odds with conserving memory." The advice given instead: sprite sheets with `ImageRectOffset` and `ImageRectSize`. — [ContentProvider doesn't preload ImageLabels](https://devforum.roblox.com/t/contentprovider-doesnt-preload-imagelabels/4039525)
- **Everything else is cached until memory is short** [Roblox staff, TigerRabbit2, 2022-08-31]: "this increase in memory is largely due to caching", "But this should not result in memory leaks". Caches are emptied only when memory use is high enough, "for different asset types and for the different levels of cache independently"; the system "will decide at some point that it needs to free some memory". He admits "the occasional out of memory crash" when games preload more than the device has free, his example being "some experiences preload say 1000MB of data, while the system only has 500MB of free memory available". An earlier reply in the same thread, written as Roblox but unconfirmed as staff: "ContentProvider and it's various counterparts cache textures, meshes, etc, for a certain period of time" [teapotsandpie, 2022-08-28, UNVERIFIED as staff]. No duration is given anywhere. — [Memory leak: client not releasing memory used by textures](https://devforum.roblox.com/t/memory-leak-client-not-releasing-memory-used-by-textures-even-when-all-references-to-the-given-texture-have-been-removed/1941777)
- **Several caches, each with its own budget** [Roblox staff, igHunterKiller, 2022-10-24]: "I can confirm we are seeing cache behavior here." "I've got some internal tooling to flush the caches and yep, the memory dropped back down", "so far I've not been able to find any legitimate leaks." The caches (meshes, Luau, network messaging, instance counts) each have a budget and a collection period. — [Every time a new unique character mesh loads in it leaks memory (200-300 MB)](https://devforum.roblox.com/t/1992097)
- **The texture cache grows to fit the device** [Roblox staff, TigerRabbit2, 2023-07-07]: "texture cache uses more memory when it is available to limit the amount of texture reloads require." — [Unusual high untracked client memory in empty baseplate](https://devforum.roblox.com/t/unusual-high-untracked-client-memory-in-empty-baseplate/2452797)
- **No manual unload exists.** The 2022 request "Allow us to locally unload Meshes, Images, and Sounds from memory" got only "we've passed it on to the team" [community and Roblox staff, 2022-08]. — [the request](https://devforum.roblox.com/t/allow-us-to-locally-unload-meshes-images-and-sounds-from-memory/1933121) A 2024 request for "an official API to eagerly unload the memory associated with an audio asset" has no staff answer [community, 2024-02-23]. — [New Audio API thread, post 149](https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873?page=8)
- **Meshes in ReplicatedStorage** [community, 2023-03-25]: "ReplicatedStorage will always load its contents locally so that client-side scripts can access them", but by one developer's test the "Geometry (50 MB+ data) won't load till you load it into Workspace", because "the actual geometry data is kept externally and referenced via the meshId" and "will only start loading when inserted into workspace" unless `PreloadAsync` is called. — [Do Meshes in ReplicatedStorage take up Memory before they load into Workspace?](https://devforum.roblox.com/t/do-meshes-in-replicatedstorage-take-up-memory-before-they-load-into-workspace/2225408)
- **Sounds load anywhere** [Roblox staff, ReallyLongArms, 2025-04-26; he authored the Audio API announcement]: answering a complaint that "sounds sitting in ReplicatedStorage autoload just sitting there doing nothing but wasting memory", he wrote "Sounds are playable from anywhere in the DataModel", "we have to assume somebody might :Play() it", and "The newer AudioPlayer API has an AutoLoad property, which can be set to false". — [Change Sound Behavior in ReplicatedStorage](https://devforum.roblox.com/t/change-sound-behavior-in-replicatedstorage/3625900)
- **Destroying the user does not free the texture at once** [community, 2021-06]: after a ScreenGui was destroyed "these textures are still present in the client memory". — [Images on ScreenGui that is Destroyed Still Remain in Client Memory](https://devforum.roblox.com/t/images-on-screengui-that-is-destroyed-still-remain-in-client-memory/1312941)
- **Streaming out instances does not free their textures** [community, 2022-08-27]: streamed-in textures stay in memory after stream-out, and Opportunistic stream-out mainly reduces mesh and part memory. — [the texture thread above](https://devforum.roblox.com/t/memory-leak-client-not-releasing-memory-used-by-textures-even-when-all-references-to-the-given-texture-have-been-removed/1941777) This predates texture streaming, which now trims world textures by budget.
- **`Visible = false` on a CanvasGroup frees nothing** [community, 2025-02-24]: CanvasGroups "continue to consume memory, even when their Visible property is set to disabled", and "the only way to clear CanvasGroups from texture memory is to simply destroy them." — [Using many CanvasGroups is unworkable](https://devforum.roblox.com/t/using-many-canvasgroups-is-unworkable-until-proper-memory-management-methods-are-implemented/3502537)

### Inferences
- **By asset type:**

  | Asset | Loads when | Freed when |
  |---|---|---|
  | UI image (ImageLabel, ImageButton) | first drawn (a disabled ScreenGui or hidden frame does not load it, per staff 2026) | collected once nothing draws it, on the engine's schedule; timing unpublished |
  | World texture (Decal, Texture, MeshPart, SurfaceAppearance) | streamed in by importance | trimmed by the texture budget and on low-memory events |
  | Mesh geometry | part enters Workspace (community test) or `PreloadAsync` | mesh cache, when its budget or memory pressure says so |
  | Sound with a SoundId | as soon as it exists in the DataModel, wherever it is parented | under memory pressure only (section 4) |
  | AudioPlayer with `AutoLoad = false` | first play | "extreme memory pressure" |
  | CanvasGroup texture | while the CanvasGroup exists | Destroy |

- **`Transparency = 1` on a part or image**: no source. A fully transparent ImageLabel inside a visible CanvasGroup is a known trick to keep an image loaded [community, 2026-02], which implies an invisible-but-drawn image stays in memory. Treat transparency as freeing nothing. UNVERIFIED either way for parts.
- **For a phone the cache policy cuts both ways.** Assets a client has ever used stay until the engine decides memory is short, and on a 2 GB phone that decision and an out-of-memory kill are close together. So the working set that matters is everything loaded since joining, not what is on screen now. Loading fewer different assets over a session helps more than destroying them afterwards.
- A game with dozens of mesh templates in ReplicatedStorage pays for the Instances at once, and for each mesh's geometry and textures from the first time one is drawn.

### Gaps
- No published cache sizes, eviction thresholds or times ("for a certain period of time" is the only wording).
- Whether mesh geometry in ReplicatedStorage is still unloaded in 2026: one community test from 2023 and no staff statement.
- Whether a hidden (`Visible = false`) ImageLabel whose image was drawn earlier keeps its texture, and for how long.

## 4. Audio

### Takeaway
The engine holds a sound one of two ways. Either it is decoded into memory whole ("like a wav file", fastest to play, about 10 MB a minute of stereo), or it is streamed from the disk cache with only a small window buffered. The engine chooses by itself: "large, long assets will be streamed, whereas small assets might get decompressed directly into memory", and "it's not perfect". No threshold is published. A Sound loads as soon as it has a SoundId, played or not. Nothing unloads it short of memory pressure. The only control a script has is not creating it yet, or `AudioPlayer.AutoLoad = false`.

### Cited Findings
- **The two kinds** [Roblox staff, CycloneUprising, 2017-07-21]: "Sound is like a wav file packaged up with your game, kept in memory, played on demand." Streaming: the client fetches chunks as needed, "We never have the whole thing in memory at once." These are the `Sounds` and `StreamingSounds` tags. — [Client Memory Management: A Roblox Developer Guided Meditation](https://devforum.roblox.com/t/client-memory-management-a-roblox-developer-guided-meditation/43894)
- **How the engine chooses** [Roblox staff, ReallyLongArms, 2023-02-24]: "the best thing for CPU time would be for all audio assets to be kept uncompressed, in-memory." "Streaming audio assets from disk can use substantially less memory", at the cost of CPU and disk speed. "large, long assets will be streamed, whereas small assets might get decompressed directly into memory." The engine decides from context and "it's not perfect". Several Sounds streaming the same asset at different positions each buffer their own window, which in heavily duplicated cases can cost more than decoding once. — [User-uploaded audios use much more client memory than Roblox-uploaded audios](https://devforum.roblox.com/t/user-uploaded-audios-use-much-more-client-memory-than-roblox-uploaded-audios/2196654)
- **The same, in 2026** [Roblox staff, ReallyLongArms, 2026-10-05]: "we stream larger audio files (buffer up a small portion of audio around the TimePosition)", so "each new clone would need to refill that buffered window"; "I wouldn't expect that to affect short sounds, though." — [Random Delay on Cloned Sound Instances](https://devforum.roblox.com/t/random-delay-on-cloned-sound-instances/4079207)
- **Measured: decoded** [community, LeonightsTV, 2023-02-24]: "User-uploaded 42 seconds audio in 38kbps bitrate uses around 7.5mb", while a "Roblox-uploaded 91 seconds audio in full bitrate quality uses around 0.1mb". Playing from ReplicatedStorage gave the same result. — [the same thread](https://devforum.roblox.com/t/user-uploaded-audios-use-much-more-client-memory-than-roblox-uploaded-audios/2196654)
  - [computed] 42 s of 16-bit stereo at 44.1 kHz is 42 × 176,400 bytes = 7.4 MB. The measurement matches a fully decoded stereo clip to within rounding. The file's bitrate (38 kbps, about 0.2 MB on disk) made no difference. Decoded audio therefore costs about 10.6 MB a minute in stereo and 5.3 MB in mono, whatever the upload's quality.
- **Measured: streamed and shared** [community, Dev_Peashie, 2024-04-21]: 5,000 Sounds of one 1.5 s asset moved the Sounds figure from 1 MB to 2 MB once and then not at all ("5000 Instances of 1.5 sec = 0mb impact on Memory"). Ten Sounds of one 150 s asset added "around 300kb" each ("10 Instances of 150 sec = 3mb impact Memory"). — [Memory and Sound instances asset ID question](https://devforum.roblox.com/t/memory-and-sound-instances-asset-id-question/2940244)
- **Loading does not wait for Play** [Roblox staff, ReallyLongArms, 2025-04-26]: "Sounds are playable from anywhere in the DataModel", "we have to assume somebody might :Play() it". — [Change Sound Behavior in ReplicatedStorage](https://devforum.roblox.com/t/change-sound-behavior-in-replicatedstorage/3625900) The Sound page: `IsLoaded` is true "when the Sound has loaded from Roblox servers and is ready to play"; `TimeLength` is 0 until then [official docs]. — [Sound.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml) A community answer says the opposite, "Only once you play a sound instance will Roblox fetch the data from the cloud" [2024-12-16]; the staff statement and the `IsLoaded` behaviour ("becomes true soon after they're created", community 2024-11) outweigh it. — [Efficient ways to handle Sounds at Runtime?](https://devforum.roblox.com/t/efficient-ways-to-handle-sounds-at-runtime/3307856)
- **The new Audio API** [official docs]: `AudioPlayer.AutoLoad`: "If false, the asset will load upon the first attempt to play"; when true, "the asset loads immediately once this property is assigned." `IsReady` can go false again, because players "may have their assets unloaded at runtime if there is extreme memory pressure". — [AudioPlayer.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml) `AutoLoad` is a bool, default true, added in v588 (2023-08-02); the class has no Load or Unload method [API dump]. — [robloxapi AudioPlayer](https://robloxapi.github.io/ref/class/AudioPlayer.html)
- **`PreloadAsync` and AudioPlayers** [community, 2026-08-19]: "AudioPlayers do not do anything when Preloaded"; an unused sound "unloads it from the game immediately", and the workaround was to play it at volume 0. No staff reply. UNVERIFIED. — [Can't Preload Audio Players using PreloadAsync](https://devforum.roblox.com/t/can%E2%80%99t-preload-audio-players-using-preloadasync/4819196)
- **Official warning** [official docs]: "Audio files can be a surprising contributor to memory usage, particularly if you load all of them into the client at once". — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Community practice** [community, 2024-12-16]: "Keep cheap sound effects loaded for quick response times and flexibility, and only load music when it's needed"; keep SoundIds in a table or module and create the Sound when it is wanted. — [Efficient ways to handle Sounds at Runtime?](https://devforum.roblox.com/t/efficient-ways-to-handle-sounds-at-runtime/3307856)

### Inferences
- **What a file costs depends on which path the engine picked, and only measurement says which.**
  - Decoded: length × about 10.6 MB a minute in stereo. Thirty 20-second banks would be about 106 MB; twenty-eight 90-second music layers would be about 445 MB.
  - Streamed: a fraction of a MB for each playing or loaded copy (about 0.3 MB in the 2024 test).
  - So the same audio set can cost 10 MB or several hundred. Read the `Sounds` and `StreamingSounds` tags after every Sound has loaded; `Sounds` rising by about 10 MB for each minute of audio means decoded.
- **A long bank of many short effects is a bet on the streaming path.** If the engine streams it, memory is small, but every playing clone refills its own buffer (the 2026 staff reply) and first-play latency rises. If it decodes it, the whole bank's minutes are held even when one effect is used. Short separate assets are decoded once and shared by every Sound that uses them (the 5,000-copy test).
- **Stereo doubles decoded cost.** Mono uploads halve it. That Roblox keeps mono uploads mono in memory is UNVERIFIED; the measurement to make is one mono and one stereo upload of the same clip.
- **For dozens of long music tracks:** do not give every track a Sound at startup. Hold asset ids in data, create (or assign `SoundId` to) only the tracks the current place needs, and prefer `AudioPlayer` with `AutoLoad = false` for the rest so nothing loads until first play. Destroying a Sound returns nothing promptly (section 3), so the saving comes from never loading what a session does not reach.
- Sound memory is not graphics memory (staff, 2017), so cutting audio helps the total but not a texture budget.

### Gaps
- The length or size at which the engine switches from decoding to streaming: unpublished, and "it's not perfect".
- Whether layered music (several Sounds playing in sync) streams each layer separately: follows from the staff description but is not stated.
- No measurement of audio memory on a phone.

## 5. Meshes

### Takeaway
A mesh's vertices are stored once however many MeshParts use it. Geometry is cheap next to textures: about 36 to 48 bytes a vertex in the asset file, so a 5,000-triangle model is a few hundred KB. LODs are extra index ranges in the same file, not copies. Collision data is separate, set by `CollisionFidelity`, and kept even when collisions are off.

### Cited Findings
- **Shared geometry** [Roblox staff, zeuxcg, 2017-09-29]: "rendering memory of MeshPart/CSG objects now depends on the number of unique instances of these objects"; "cloning these objects consumes minimal amount of extra memory"; "each MeshPart or CSG only has its vertices in memory once on the GPU", "instead of having a baseline CPU copy and many GPU-side copies in various clusters." — [Rendering Updates - September 2017](https://devforum.roblox.com/t/rendering-updates-september-2017/54148)
- **The same mesh uploaded twice is two meshes** [official docs]: duplicated uploads "can lead to the same content being loaded into memory multiple times"; "The Importer doesn't do any de-duplication of meshes". — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **File layout** [community, MaximumADHD's unofficial specification, revised 2025-03-30]: a vertex is 36 or 40 bytes (position, normal, UV, tangent, optional colour); a face is three 32-bit indices (12 bytes); skinning adds 8 bytes a vertex (four bone indices, four weights); a bone record is about 60 bytes; LODs are ranges in one shared face array marked by `lodOffsets` (the example has a main mesh and two LODs), generated automatically (`lodType` names the simplifier). — [Roblox FileMesh Format Specification](https://devforum.roblox.com/t/roblox-filemesh-format-specification/326114)
- **RenderFidelity** [official docs]: Automatic draws Highest under 250 studs, Medium from 250 to 500 and Lowest beyond; Precise always draws the highest; Performance trades appearance for speed. Nothing on memory. — [RenderFidelity.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/RenderFidelity.yaml)
- **CollisionFidelity** [official docs]: Default is "a voxel-based convex-hull decomposition", Hull "the convex hull of the visual mesh", Box "a bounding box", PreciseConvexDecomposition a decomposition by "a variation of an algorithm called HACD". — [CollisionFidelity.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/CollisionFidelity.yaml) On memory: "The default and precise collision detection modes consumes significantly more memory than the two other modes"; "Box has the lowest memory overhead"; "It's generally safe to set any small anchored part's collision fidelity to Box"; and for parts with collisions off, "use box or hull fidelity, since the collision geometry is still stored in memory." — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Bones**: skinning data, including the bind pose, lives "in the mesh itself"; "you can have thousands of animated bones on a single part" [Roblox staff, ContextLost, 2020-08-04]. — [Skinned MeshPart Studio Beta, post 115](https://devforum.roblox.com/t/skinned-meshpart-studio-beta/705528/115) No source gives the memory of a Bone Instance.

### Inferences
- [computed, from the unofficial file layout; what the engine holds in memory may be packed differently, so UNVERIFIED] A 5,000-triangle mesh with about 3,500 vertices: 3,500 × 40 bytes = 140 KB of vertices, 60 KB of indices, and 28 KB of skinning if rigged. Roughly 0.2 to 0.25 MB a mesh. A hundred and fifty such meshes loaded at once are about 30 to 40 MB, less than eight uncompressed 1024×1024 textures.
- A Bone is an Instance like an Attachment, so a fair guess is 1 to 3 KB each (section 6). A 30-bone rig cloned 100 times is 3,000 Instances, perhaps 3 to 10 MB. UNVERIFIED. Pooled, bone-free copies avoid it.
- LOD levels cost index data only, so `RenderFidelity` is a triangle and frame-time knob, not a memory one.
- Collision data matters where there are many distinct collision shapes. For meshes that are anchored, never collide and are never queried, Box removes it. Whether instances of one MeshId share collision data the way they share vertices is not stated.

### Gaps
- No official or measured bytes per vertex in memory, and no per-Bone figure.
- No measured MB for Default against Box collision data on a given mesh.

## 6. Instances, attributes, ReplicatedStorage and streaming

### Takeaway
An Instance costs kilobytes, not bytes. The best measurements are about 3.3 KB of client memory for a plain Part in Workspace (PC, 2022) and "roughly 2kb" for a TextLabel (staff, 2021). Nobody has published figures for Folders, Attachments, Bones, attributes or tags. Everything in ReplicatedStorage exists on every client for the whole session and is never streamed. Instance streaming is the one official lever that frees instance memory, and Opportunistic stream-out frees it before memory runs short.

### Cited Findings
- **Measured parts** [community, manddilu, 2022-07-31, PC, a bare scene of plain parts, baseline of 380 MB subtracted]:

  | Parts | In Workspace | In a ViewportFrame |
  |---|---|---|
  | 10,000 | about 35 MB | about 22 MB |
  | 100,000 | about 322 MB | about 212 MB |
  | 200,000 | about 650 MB | about 422 MB |

  "~0.0033Mb/part" in Workspace and "~0.0021Mb/part consistently" in a ViewportFrame. — [A comparison of client memory and CPU/GPU time with workspace and ViewportFrame](https://devforum.roblox.com/t/a-comparison-of-client-memory-and-cpugpu-time-with-workspace-and-viewportframe/1900605)
- **UI objects** [Roblox staff, 0xabcdef1234, 2021-10-19]: a TextLabel is "roughly 2kb per instance". — [All about text best practices](https://devforum.roblox.com/t/all-about-text-best-practices/1515743)
- **A script's reference is small, the Instance is not** [Roblox staff, WheretIB, 2024-01-25]: a Player takes "32 bytes of memory inside Luau" but "links to an engine class that uses multiple kilobytes of memory". Instances unparented but still referenced by scripts stay alive; "Often, this is caused by signal connections not being disconnected." — [Introducing the Luau VM memory exploration tools](https://devforum.roblox.com/t/introducing-the-luau-vm-memory-exploration-tools/2808362)
- **Attributes and tags**: no measured figure exists. One developer reported a place dropping "from 5GB to 4GB" after moving from ValueObjects to attributes, with no method given [community, 2023-09, UNVERIFIED]. — [How much do Attributes Reduce Memory usage, if at all?](https://devforum.roblox.com/t/how-much-do-attributes-reduce-memory-usage-if-at-all/2620377)
- **Streaming** [official docs]. — [Instance streaming](https://create.roblox.com/docs/workspace/streaming)
  - "Streaming logic and features apply exclusively to instances that are descendants of Workspace." ReplicatedStorage and ReplicatedFirst are not eligible.
  - "When an instance streams out, it is parented to nil so that any existing Luau state will reconnect if the instance streams back in."
  - `StreamingMinRadius`: "Use the default of 64 to maximize how much the engine can scale the game down for low-end devices." `StreamingTargetRadius`: default 1024; the engine may keep content beyond it, "memory permitting."
  - LowMemory: "the client only streams out regions beyond the minimum radius in a low memory situation." Opportunistic: regions beyond the target radius "can be removed on the client even when there is no memory pressure", letting "the client to aggressively garbage collect content, significantly reducing memory usage and helping prevent out-of-memory crashes."
  - "Instances which are created or cloned by client-side scripts are exempted from streaming out", unless parented under a server-created instance.
  - Persistent models "are never streamed out."
- "The highest impact mechanism available to creators to improve client memory usage is to enable instance streaming"; also reduce Persistent models and the two radii [official docs]. — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- The 2021 announcement said Default stream-out would move to Opportunistic over time [Roblox staff, CorvusCoraxx, 2021-08-26]; the enum still calls Default "subject to change" ([earlier notes], section 3). — [Stream Out Behavior: New Property for Streaming Enabled](https://devforum.roblox.com/t/stream-out-behavior-new-property-for-streaming-enabled/1439473)
- Instance streaming and texture streaming are separate: texture streaming is "a separate (un-related) system" from `Workspace.StreamingEnabled` [Roblox staff, FGmm_r2, 2025-12-18]. — [Introducing Texture Streaming, page 3](https://devforum.roblox.com/t/introducing-texture-streaming/4144855?page=3)

### Inferences
- At 2 to 3.3 KB each, 10,000 Instances are 20 to 35 MB and 100,000 are 200 to 330 MB. On a phone with 300 to 400 MB to spend, instance count is a first-order cost once it passes a few tens of thousands. Things kept as data instead of Instances (a script's arrays and buffers) cost bytes instead of kilobytes.
- Instances a client creates for itself (pooled meshes, effects) are never streamed out, so their count is entirely the game's to manage: pool sizes are memory, not only frame time.
- Templates in ReplicatedStorage cost their Instances on every client from join to leave. A rigged template with dozens of Bones and an `InitialPoses` folder is hundreds of Instances for each model; trimming import leftovers is a real saving when there are a hundred templates.
- In a map small enough to fit inside `StreamingTargetRadius`, streaming frees little by itself; shrinking the radii or the map's instance count does the work.

### Gaps
- Bytes for a Folder, Attachment, Bone, MeshPart, attribute or tag: unmeasured in any source found. A Studio test (create 100,000 of each, read the `Instances` tag) would settle it in minutes.
- How much memory Opportunistic stream-out returns in a measured game.

## 7. UI memory traps

### Takeaway
The trap with a number is CanvasGroup: each one allocates a texture the size of its own rectangle in real pixels, keeps it while hidden, and on phones can hit a cap and draw blank. Text has a shared glyph atlas of fixed size, so too many font and size combinations cause flicker more than growth, though UIStroke on text has been blamed for large `gui/freetype` memory on phones. A ScreenGui caches its draw list until anything in it changes, which is a CPU matter. No source gives memory figures for UIGradient, ClipsDescendants, 9-slice, RichText, BillboardGui or SurfaceGui.

### Cited Findings
- **CanvasGroup** [Roblox staff, 0xabcdef1234, 2022-05-19]: each one allocates "an extra texture of size AbsoluteSize.x * AbsoluteSize.y", with DPI scaling applied. At low quality (client level 3 or below) output may be downscaled and animation throttled "if you are using a lot of CanvasGroup instances". It "will be subjected to down-res fallbacks when the system is high on texture memory pressure", and if allocation fails it "will be displayed as a blank texture." — [CanvasGroup Beta: Group Transparency on UI Groups](https://devforum.roblox.com/t/canvasgroup-beta-group-transparency-on-ui-groups/1797885)
- [official docs]: "CanvasGroup consumes extra texture memory." Quality and total memory are limited by the client's quality level. "When exceeding the memory cap, CanvasGroup will render as a blank texture." "It's recommended to use CanvasGroup with static sizes", since each new size needs a new texture. — [CanvasGroup.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CanvasGroup.yaml)
- Hidden CanvasGroups keep their memory and only Destroy returns it; the cap "is much lower" at lower graphics settings; in 2026 developers still report canvases vanishing and flicker "at lower quality levels" [community, 2025-02 to 2026-10]. — [Using many CanvasGroups is unworkable](https://devforum.roblox.com/t/using-many-canvasgroups-is-unworkable-until-proper-memory-management-methods-are-implemented/3502537) On a real phone two CanvasGroups failed to draw where Studio's emulator showed them, and replacing them with Frames fixed it [community, 2025-11]. — [CanvasGroup not being rendered in mobile devices](https://devforum.roblox.com/t/canvasgroup-not-being-rendered-in-mobile-devices/4040119)
- **Text and the font atlas** [Roblox staff, 0xabcdef1234, 2021-10-19, updated 2023-08-11]. — [All about text best practices](https://devforum.roblox.com/t/all-about-text-best-practices/1515743)
  - All text draws from "one large texture, called the font atlas". Each combination of glyph, font, text size and device DPI scale takes its own space.
  - "when the font atlas gets full, it will delete old glyphs to make room for the new ones", which shows as flicker, most often on mobile, where DPI scale is higher.
  - "TextScaled takes about 10x more time to layout", and makes more unique sizes. Tweening `TextSize` makes a new size every frame.
  - Advice: few fonts and sizes, fixed sizes with `AutomaticSize`, `MaxVisibleGraphemes` for typewriter effects, `BillboardGui.MaxDistance`, lower `SurfaceGui.PixelsPerStud`.
  - 2023-08-11: "we recently enabled a change that allows a bit more memory space for text".
  - The atlas is described elsewhere as a fixed 2048×2048 sheet [community, from a search summary, thread not opened, UNVERIFIED]. — [Increase max text size](https://devforum.roblox.com/t/increase-max-text-size/2949969/5)
- **UIStroke on text** [official docs]: tweening `Thickness` on text "renders and stores many glyph sizes each frame, potentially causing performance issues or text flickering." — [UIStroke.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIStroke.yaml) A 2021 report: "gui/freetype Is using an insane amount of memory on my ipad/phone", far more than on PC, unchanged by deleting every TextLabel, and then "Turns out the new UIStrokes are the issue!" The figures were in screenshots [community, 2021-09-14, UNVERIFIED for 2026]. — [Gui/freetype using insane amount of memory on mobile devices](https://devforum.roblox.com/t/guifreetype-using-insane-amount-of-memory-on-mobile-devices/1467880)
- **Fonts**: "Fonts consistently in every game take up ~40MBs" on a 4 GB Android phone [community, 2025-12-12, UNVERIFIED]. — [Introducing Texture Streaming, page 2](https://devforum.roblox.com/t/introducing-texture-streaming/4144855?page=2) The console shows font memory under `CoreMemory/gui/FontData` (a crash on opening it was fixed in November 2025) [community and Roblox staff]. — [Inspecting font memory usage causes a hard crash](https://devforum.roblox.com/t/inspecting-font-memory-usage-causes-a-hard-crash/3977190)
- **ScreenGui caching** [Roblox staff, Homeomorph, 2019-01-09]: "Gui appearances are cached until they change"; "Changing any GuiObject causes the entire LayerCollector's appearance to need recomputing." Advice: keep mostly static and mostly changing UI in different ScreenGuis. "This is just a performance improvement": memory is not discussed. — [Static UI Performance Improvements](https://devforum.roblox.com/t/static-ui-performance-improvements/222557)
- **ViewportFrame** [official docs]: no shadows or post effects; Neon and Glass draw at the lowest quality; nothing about memory. — [ViewportFrame.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ViewportFrame.yaml) A community test noted a "1024x1024 texture render limit" [2022-07, UNVERIFIED]. — [the ViewportFrame comparison](https://devforum.roblox.com/t/a-comparison-of-client-memory-and-cpugpu-time-with-workspace-and-viewportframe/1900605)
- UI images: see sections 2 and 3 (compressed on phones, outside the streaming budget, collected when not drawn).

### Inferences
- [computed; the texture's format is UNVERIFIED, 4 bytes a pixel assumed] A CanvasGroup's cost in real pixels: a 300×300-point panel on a phone with a DPI scale of 3 is 900×900 pixels, 3.2 MB. A CanvasGroup covering an 844×390-point screen at scale 3 is 2532×1170 pixels, 11.9 MB. Five window-sized CanvasGroups that are built at startup and only hidden hold tens of MB for the whole session. Create them when a window opens and Destroy them when it closes, or use plain Frames.
- **Shrink-to-fit text is the same hazard as TextScaled.** Any rule that draws a label "smaller until it fits" makes many distinct text sizes, each of which rasterises its own glyphs into the atlas. Snapping fitted sizes to a short ladder (for example five sizes) keeps the atlas small. Outlined text adds a stroked glyph set for each size.
- If UIStroke on text still inflates font memory on phones as it did in 2021, a HUD whose every word is outlined is a candidate for tens of MB. This is measurable in a minute: read `CoreMemory/gui/FontData` on a phone with the strokes on and off.
- ViewportFrames, BillboardGuis and SurfaceGuis have no documented off-screen textures; their known costs are draw calls and layout ([earlier notes], section 5).

### Gaps
- The CanvasGroup texture's format, the memory cap for each quality level, and whether the cap is shared with other textures.
- The font atlas size in 2026 and what a FontFace costs before any glyph is drawn.
- Any memory figure for UIGradient, ClipsDescendants, 9-slice images, RichText, BillboardGui or SurfaceGui.

## 8. EditableMesh and EditableImage

[earlier notes], section 4, has the budget's rules: device-specific, creation returns nil when it is exhausted, FixedSize meshes cost less, about 8 blank meshes fit, `Destroy` reclaims at once, `CreateDataModelContentAsync` takes content off the budget, and the Mesh and Image APIs toggle. What this pass adds:

### Cited Findings
- **An EditableImage is a raw RGBA buffer**: "(512 x 512 x 4(for RGBA)) = ~1MB", and "it still holds the full RGBA buffer in memory, even if you're only using it for display"; "there isn't any built-in way to compress that memory" [community, 2025-05-06]. — [Reducing Memory Consumption of EditableImage Once Static?](https://devforum.roblox.com/t/reducing-memory-consumption-of-editableimage-once-static/3639609)
- **How many fit** [community]: "roughly 5-6" EditableImages of 1024×1024 before "reaching memory budget limits", which the poster reckoned at about 25 MB (2025-02). — [Failed to create empty EditableImage](https://devforum.roblox.com/t/failed-to-create-empty-editableimage-that-was-requested-due-to-reaching-memory-budget-limits-error/3490799) Another developer estimated the EditableImage budget at about 84 MB (2025-12-16) and got no staff answer. — [Introducing Texture Streaming, page 3](https://devforum.roblox.com/t/introducing-texture-streaming/4144855?page=3) The two figures disagree; both are UNVERIFIED and may be different devices.
- **Never streamed**: EditableImage is under "No plans to enable" for texture streaming [Roblox staff, 2025-12-12]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
- **A reported leak that was not one**: blank (not fixed-size) EditableMeshes seemed to stay in memory after `Destroy` (27 chunks with fixed and blank meshes against 38 with only one kind), until "i closed my studio and reopened it and now it works fine" after three days of uptime [community, 2026-01-01 to 2026-01-02]. — [EditableMesh fails to destroy](https://devforum.roblox.com/t/editablemesh-fails-to-destroy/4203502)
- A fixed-size copy can be made from a blank mesh with `CreateEditableMeshAsync(Content.fromObject(editableMesh))`, then the blank one destroyed [community, 2025-03-06]. — [Client Beta thread, post 365](https://devforum.roblox.com/t/client-beta-in-experience-mesh-image-apis-now-available-in-published-experiences/3267293/365)

### Inferences
- Editable objects are the one kind of asset memory with no engine safety net: not streamed, not trimmed under pressure, not tagged, and (for images) not compressed. Every EditableImage is its full size in bytes on every phone.
- Long Studio sessions can show phantom budget exhaustion. Restart Studio before trusting a count of how many editable objects fit.
- MeshParts made at runtime from EditableMeshes hold budget for as long as the EditableMesh lives. Anything that never changes after it is built is a candidate for `CreateDataModelContentAsync` ([earlier notes]), or for building once and sharing the content between parts.

### Gaps
- The budget in MB on any phone, and whether meshes and images share it: still unpublished.
- No confirmed engine leak in 2025 or 2026 found.

## 9. Particles, Trails and Beams

### Takeaway
No source gives memory per emitter or per particle. What can be sized is the texture, and since March 2026 particle and beam textures stream within the texture budget. The known cap is a draw limit, not a memory limit.

### Cited Findings
- **Flipbook textures** [Roblox staff, LightBeamRays, 2022-10-21]: square, power of two, "minimum 8x8 and maximum 1024x1024"; the size rule was loosened to give "more control over the memory footprint of your animated particles." — [Particles' Flipbook Release](https://devforum.roblox.com/t/particles%E2%80%99-flipbook-release/2029388)
- **Custom layouts** [Roblox staff, macabaneenbois, 2025-10-13, client beta]: the square requirement "has been removed"; `FlipbookLayout = Custom` with `FlipbookSizeX` and `FlipbookSizeY` (1 to 64); non-power-of-two textures are supported; meant "to improve performance by allowing for better texture memory optimization." — [[Client Beta] Optimize your particle animations with custom flipbook layouts](https://devforum.roblox.com/t/client-beta-optimize-your-particle-animations-with-custom-flipbook-layouts/4005128) A search summary of the `ParticleFlipbookTextureCompatible` enum page (updated October 2026) still describes a 1024×1024 requirement; I did not open it, so which rule the release client applies is UNVERIFIED.
- **Streaming** [Roblox staff, FGmm_r2, 2026-03-23]: "Beam and ParticleEmitter instances now support Texture Streaming". A developer then reported particles looking more pixelated and server-triggered emitters sometimes not emitting while textures load [community, 2026-05-06]. — [Introducing Texture Streaming, page 5](https://devforum.roblox.com/t/introducing-texture-streaming/4144855?page=5)
- **Draw limit** [community, colbert2677, 2021-12-11]: "Particles have a maximum draw limit. It's 16000 for PC and it's 3600 for both mobile and consoles", and past it particles vanish. Another reply says the cap follows the graphics setting. No official source; UNVERIFIED for 2026. — [Why do they partially start disappearing when i use a lot of Particle Emitter?](https://devforum.roblox.com/t/why-do-they-partially-start-disappearing-when-i-use-a-lot-of-particle-emitter/1585054)
- Quality level scales particle limits and trail fidelity ([earlier notes], section 5).

### Inferences
- A particle's own data is small: tens of bytes each (general knowledge, not a Roblox source), so even the 3,600 cap is well under 1 MB. The cost is the textures. One shared flipbook sheet for every bubble emitter is the cheap design; a 1024×1024 sheet is 1 to 5 MB and streams down on weak phones.
- Emitters, Trails and Beams are Instances (2 to 3 KB each, section 6) and one draw call each. A thousand pooled emitters are a few MB. `GraphicsParticles` shows what the engine holds.

### Gaps
- Memory for each ParticleEmitter, Trail or Beam and for each live particle or trail segment: no source.
- The current mobile particle cap from an official source.

## 10. Avatars

### Takeaway
An avatar's textures are composited into one atlas for each character, which the engine downscales on weak devices. Phones under 3.5 GB are capped at 1k avatar textures. The only per-avatar figures are old and from PC: 1 to 2 MB for each distinct clothing combination, and 200 to 300 MB of cache growth after about ten new avatar looks. Classic shirts and pants never stream. SLIM avatars cap an avatar's cost but exclude R6, NPCs and custom proportions, and need instance streaming.

### Cited Findings
- **Composite atlas** [community, PeZsmistic, 2023-11-01, UNVERIFIED as a Roblox statement]: "Textures for an entire humanoid character are composited into one texture." "Sometimes this texture is downscaled by the engine depending on device, memory pressure, etc." 2D shirts and pants "also use up space in the character texture atlas." A reply written as Roblox (V4_Ap3Dud3, 2023-11-03) says a SurfaceAppearance on an item will "avoid it getting downscaled when applied to an R15". — [Strange compression on textures on R15 assets](https://devforum.roblox.com/t/strange-compression-on-textures-on-r15-assets/2669681) The enum describes `GraphicsTextureCharacter` as the composition maps generated for Humanoids [official docs]. — [DeveloperMemoryTag.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/DeveloperMemoryTag.yaml)
- **Per look** [community, 2022-08-27]: "Every unique combination of clothing items worn adds approx 1mB - 2mB of memory usage", not returned when the clothing is removed, "leading to crashes on low end devices". Staff's answer was the cache explanation in section 3. — [Memory leak: client not releasing memory used by textures](https://devforum.roblox.com/t/memory-leak-client-not-releasing-memory-used-by-textures-even-when-all-references-to-the-given-texture-have-been-removed/1941777)
- **Per new avatar, with meshes** [community, Quenty, 2022-09-21]: the thread's title is "Every time a new unique character mesh loads in it leaks memory (200-300 MB)", after "10ish costume changes, or 10 player joins"; "this leads to crashes on many low-end devices". Staff: it is the caches, which flush back down [Roblox staff, igHunterKiller, 2022-10-24]. — [the thread](https://devforum.roblox.com/t/1992097)
- **Texture caps** [Roblox staff, yungzrk, 2026-02-12]: heads, bodies, layered clothing and rigid accessories may now use "up to 2048x2048 (2k) texture resolutions for albedo, metal, roughness, and bump maps", delivered "via texture streaming when appropriate"; devices under 3.5 GB "will continue to receive a max texture resolution of 1k". R6 accessories are SpecialMeshes limited to 256 textures [community, same thread]. — [Higher Texture Resolutions for Platform Avatars, Layered Clothing, and Rigid Accessories](https://devforum.roblox.com/t/higher-texture-resolutions-for-platform-avatars-layered-clothing-and-rigid-accessories/4358444)
- **What streams**: skinned MeshParts and SurfaceAppearances do; classic clothing has "No plans to enable" [Roblox staff, 2025-12-12]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
- **SLIM avatars** [official docs]: `Workspace.EnableSLIMAvatars = Enabled`; the engine "Renders a SLIM version when an actual avatar model streams out" and "Swaps between SLIM and full-resolution representations based on available resources, even inside the streaming radius." Excluded: "R6 avatars", "NPC characters (even those with a standard or advanced R15 rig)", avatars with custom proportions, body scaling or experience-applied avatar settings, and changes made after `CharacterAppearanceLoaded`. Needs `StreamingEnabled`, a place saved to Roblox and Team Create. The page's crowd figures: about 170,000 triangles and 4,000 client instances with SLIM in a far view, against about 2,600,000 and 60,000 without. "Composite meshes dramatically reduce draw calls, triangle counts, and memory usage", with no MB given. — [SLIM](https://create.roblox.com/docs/workspace/streaming/slim) A third-party article's "memory consumption by 60%" for SLIM R15 avatars could not be traced to a Roblox post: UNVERIFIED.
- **Rendering work** [Roblox staff, chimig1984, 2025-12-12]: FastCluster and layered clothing changes reduce "memory overhead" (no figures); equipping layered clothing, respawns and scale changes still cost frames until an asynchronous rewrite planned for early 2026. — [Making Avatar Rendering More Performant](https://devforum.roblox.com/t/making-avatar-rendering-more-performant/4147160)
- Destroy characters when players leave or respawn: "Enable Workspace.PlayerCharacterDestroyBehavior to automatically destroy player objects" [official docs]. — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)

### Inferences
- [computed, UNVERIFIED] On a phone under 3.5 GB an avatar's composite is at most 1024×1024: 1 to 2.7 MB compressed, 4 to 5.3 MB if composites are kept uncompressed (they are built at runtime, which makes uncompressed plausible). Add accessory and layered clothing meshes with their own textures. A fair planning range is 3 to 10 MB for each distinct avatar on a phone, and the PC cache figure (20 to 30 MB for each new look) as the worst case. Twenty players are then 60 to 200 MB, a large share of a 300 to 400 MB budget.
- Identical avatars share: a composite is per look, so twenty copies of one outfit cost about one. NPC "people" drawn as avatars cost by the number of distinct looks loaded over a session, since the caches hold each one until memory is short.
- **Ways to cut it that sources support:** show fewer distinct avatars at once (and fewer over a session); give NPC avatars a small fixed wardrobe so looks repeat; strip layered clothing and accessories from far or low-level avatars by applying a simplified HumanoidDescription (the game's choice, not an engine feature); prefer R15 parts with plain colours over classic clothing, which never streams. SLIM avatars do not apply to NPCs or R6, and avatars with experience-applied settings are excluded.
- Read `GraphicsTextureCharacter` with 1, 5 and 20 avatars loaded on a phone: the slope is the real per-avatar texture cost.

### Gaps
- No official MB for an avatar on any device, and no measurement on a phone.
- The composite's size and format on a phone, and whether layered clothing adds a second texture set.

## What this means for a game

Ranked by the MB a phone is likely to get back. The ranges are estimates from the sources named, and every one of them needs a reading on a real phone before code is changed for it.

1. **Find out how the audio is held, then stop loading all of it (tens to several hundred MB).** Decoded audio is about 10.6 MB a minute in stereo (a 42 s clip measured at 7.5 MB), streamed audio a fraction of a MB, the engine picks and "it's not perfect", and a Sound loads the moment it has a SoundId. Read `Sounds` and `StreamingSounds` on a phone. Then create Sounds only for the music the current place needs, use `AudioPlayer.AutoLoad = false` for the rest, and upload mono where stereo adds nothing. (Section 4: ReallyLongArms 2023, 2025, 2026; LeonightsTV 2023; CycloneUprising 2017; AudioPlayer docs.)
2. **Cap distinct avatars (60 to 200 MB at twenty players).** One composite for each look, 1 to 2 MB for each clothing combination, 200 to 300 MB of cache after ten new looks on PC, 1k cap under 3.5 GB. Fewer looks on screen and over a session, simplified outfits at low quality levels, a small fixed wardrobe for NPC avatars. (Section 10.)
3. **Keep instance counts down (20 to 35 MB for every 10,000).** About 3.3 KB for a Part, 2 KB for a TextLabel. Trim templates in ReplicatedStorage, pool no more than is drawn, keep things as data. Enable instance streaming with Opportunistic stream-out and small radii where the map is larger than the radius. (Section 6: manddilu 2022; 0xabcdef1234 2021; streaming docs.)
4. **Test whether shadows cost a phone an atlas (unknown; 150 to 300 MB on PC).** Staff put the shadow map atlas at "~150-300MB" where memory is plentiful. Read total memory on a phone with `GlobalShadows` on and off at each quality level; if it moves, shadows off is the largest single switch. (Section 1: TigerRabbit2 2023.)
5. **Avoid CanvasGroups, or create and Destroy them with their windows (3 to 12 MB each).** The texture is the group's size in real pixels, hidden ones keep it, and phones hit the cap and draw blank. (Section 7: 0xabcdef1234 2022; CanvasGroup docs; community 2025.)
6. **Size what texture streaming does not cover (5 to 40 MB).** Sky faces, UI sheets, SurfaceGui images, Terrain, classic clothing and thumbnails get no budget and no mip drop. Sky faces at 512 instead of 1024 save three quarters of 6 to 32 MB for each sky; UI sheets at the size they are drawn; one sprite sheet instead of many images. (Section 2: FGmm_r2 2025 and 2026; TigerRabbit2 2025; Improve performance.)
7. **Treat editable objects as fixed-cost (4 MB for each 1024×1024 image; meshes by budget).** Not streamed, not compressed, not tagged. FixedSize meshes, Destroy on tier changes, bake what never changes. (Section 8 and [earlier notes], section 4.)
8. **Load fewer different assets in a session (tens of MB).** Caches keep whatever was used until the engine judges memory short, and no script can unload. Do not `PreloadAsync` everything; bring templates into Workspace only when needed; keep one upload of each asset. (Section 3: TigerRabbit2 2022; igHunterKiller 2022; LuigiBurger 2026; Improve performance.)
9. **Keep world textures at 512 or below anyway (a quarter the cost of 1024).** Streaming shrinks them on weak phones, but the ideal size it aims for, the download and the cache all scale with the source. One texture with `SurfaceAppearance.Color` tints instead of several recoloured ones. (Section 2: Improve performance; texture streaming.)
10. **Check text on a phone: outlined words and many sizes (possibly tens of MB, certainly flicker).** UIStroke on text was blamed for large `gui/freetype` memory on phones in 2021; every font, size and DPI combination takes atlas space. Snap fitted text to a few sizes, read `CoreMemory/gui/FontData` with strokes on and off. (Section 7: 0xabcdef1234 2021 and 2023; UIStroke docs; community 2021.)
11. **Box collision on meshes that never collide (a few MB to tens).** Collision geometry is stored even with collisions off; Default and Precise "consumes significantly more memory". (Section 5: Improve performance.)
12. **One flipbook sheet for each kind of particle, sized to need (1 to 5 MB each).** Particle and beam textures stream since March 2026; custom layouts allow smaller, non-square sheets. (Section 9.)
13. **Mesh geometry is not where the memory is (about 0.2 MB for a 5,000-triangle mesh).** Triangle budgets matter for frame time; for memory, spend the effort on the items above. Bone-free copies save Instances, not geometry. (Section 5: zeuxcg 2017; file format, computed.)
14. **Measure the floor first.** An empty baseplate is 350 to 650 MB on a phone and a 2 GB device may give Roblox only about 800 MB. Record Test1's total and tags at spawn on the target phones; the difference from an empty place is the only number the game can change. (Section 1 and [earlier notes], section 3.)
