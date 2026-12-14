# Roblox adaptive graphics and device signals (what a LocalScript can read and change, as of 2026-11-12)

Source labels used below: **[official docs]** = create.roblox.com / the Roblox/creator-docs GitHub repo that generates it; **[Roblox staff]** = DevForum announcements or replies by Roblox employees, or posts in Roblox's Announcements / Roblox Staff categories signed by Roblox teams; **[API dump]** = robloxapi.github.io, a community-run mirror of Roblox's own machine-generated API dump (security levels, tags and per-version history, including hidden members the docs leave out); **[community]** = developers' posts. Engine version dates come from the API dump's history (v611 = 2024-02-06, v623 = 2024-04-30, v640 = 2024-08-27, v653 = 2024-12-03, v687 = 2025-08-19, v691 = 2025-09-16, v726 = 2026-06-16, v731 = 2026-07-21, v740 = 2026-09-26, v742 = 2026-10-05, v744 = 2026-10-19). v649 isn't dated on the pages read; it falls between v640 and v653, so about Oct–Nov 2024. v664 and v670 fall between v653 and v687, so early-to-mid 2025.

## 1. Frame timing a LocalScript can read (RunService deltas, Stats counters)

### Takeaway
Every `Stats` frame-time and draw-call property has read security None, with no documented Studio-only or platform restriction. That includes `FrameTime`, `RenderCPUFrameTime`, `RenderGPUFrameTime`, `SceneDrawcallCount`, the shadow and UI draw-call counts, and `InstanceCount`. All of them entered the API in v649 (about Nov 2024). But no source says whether the render CPU and GPU timings hold real values on iOS or Android, and none states their units. Measure that on a phone before the governor relies on it, and treat 0 as "not available".

### Cited Findings
- **Stats properties, all with read and write security None** (all ReadOnly and NotReplicated): `ContactsCount`, `DataReceiveKbps`, `DataSendKbps`, `FrameTime`, `HeartbeatTime`, `InstanceCount`, `MemoryTrackingEnabled`, `MovingPrimitivesCount`, `PhysicsReceiveKbps`, `PhysicsSendKbps`, `PhysicsStepTime`, `PrimitivesCount`, `RenderCPUFrameTime`, `RenderGPUFrameTime`, `SceneDrawcallCount`, `SceneTriangleCount`, `ShadowsDrawcallCount`, `ShadowsTriangleCount`, `UI2DDrawcallCount`, `UI2DTriangleCount`, `UI3DDrawcallCount`, `UI3DTriangleCount`. `HeartbeatTimeMs` and `PhysicsStepTimeMs` are deprecated in favour of `HeartbeatTime` and `PhysicsStepTime` [official docs]. — [Stats.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Stats.yaml)
- What each one measures, per the docs [official docs]:
  - `FrameTime` is the seconds taken to render the most recent frame. It is "only available in client scripts", and 1/FrameTime gives the frame rate.
  - `RenderCPUFrameTime` is the time the CPU takes to process all rendering tasks for a frame.
  - `RenderGPUFrameTime` is the time the GPU takes to process all tasks needed to render a frame.
  - `HeartbeatTime` is the seconds the task scheduler jobs take to update. It is described from the server's point of view.
  - `SceneDrawcallCount` and `SceneTriangleCount` are the draw calls and triangles for the current scene.
  - Only `FrameTime` mentions a context restriction. The page says nothing about Studio, iOS or Android for any stat, and gives no units for `RenderCPUFrameTime` or `RenderGPUFrameTime`.

  — [Stats.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Stats.yaml)
- **When they arrived.** `RenderCPUFrameTime`, `RenderGPUFrameTime`, `FrameTime`, `HeartbeatTime`, `PhysicsStepTime`, `SceneDrawcallCount`, `SceneTriangleCount`, `ShadowsDrawcallCount` and the UI draw-call counts are all recorded as "Add" in v649, and the Ms variants were deprecated then. `MemoryTrackingEnabled` was added in v687 (2025-08-19). Every Stats property shows only "Change Default" entries since, in v726 (2026-06-16) and v731 (2026-07-21) [API dump]. — [robloxapi Stats](https://robloxapi.github.io/ref/class/Stats.html)
- A 2022 feature request asked for exactly this: Heartbeat-based frame time "is obviously going to be capped at 16.6" on a 60 fps client, so it hides spare capacity and can't tell CPU-bound from GPU-bound. The poster's use case was "you could LOD more or less aggressively based on GPU frametime". The same post also asked for an API giving the memory available to the app. No staff reply appears on the page [community, 2022-04-07]. — [Allow developers to read CPU and GPU frametimes](https://devforum.roblox.com/t/allow-developers-to-read-cpu-and-gpu-frametimes/1747133)
- **The CPU/GPU split method.** The in-game overlay (Ctrl+F2; Ctrl+Shift+F2 in Studio) shows Draw (Scene), CPU and GPU milliseconds, and "the higher of CPU or GPU ms indicates the bottleneck". The article's example: "if the CPU is taking 20 ms and your GPU takes 3 ms, your project is CPU limited". This is a guest article by MrChickenRocket in the Roblox Staff category, 2024-08-20 [Roblox staff-category guest article]. — [Real world building and scripting optimization for Roblox](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- **RunService events** [official docs]:
  - `PreRender(deltaTimeRender)` is client-only. It gives the time since the previous frame, and "the engine cannot start to render the frame until code running in this event has finished executing". `RenderStepped` is superseded by `PreRender` and `Stepped` by `PreSimulation`; neither is marked deprecated.
  - `Heartbeat(deltaTime)` gives the time since the previous frame.
  - `PreSimulation` and `PostSimulation` pass `deltaTimeSim`, "not accounting for physics throttling", which "may deviate from the actual time between frames ... when framerate is very low".
  - `BindToRenderStep` binds to `PreRender`.

  — [RunService.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RunService.yaml)
- The physics engine runs at 240 Hz [Roblox staff reply, 2024]. — [Introducing the Maximum Framerate setting](https://devforum.roblox.com/t/introducing-the-maximum-framerate-setting/2995965)
- Stats also has internal methods: `GetHarmonyQualityLevel()` ("the engine's dynamic quality level as a score from 0 (lowest) to 100 (highest)"), `SetHarmonyMemoryTarget(targetMB)`, `ResetHarmonyMemoryTarget()`, `GetMemoryCategoryNames()` and `GetMemoryUsageMbAllCategories()`. Each has security None but requires the `InternalTest` capability, and the docs call them internal-only [official docs]. — [Stats.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Stats.yaml)
- `GetHarmonyQualityLevel` was added in v664 and changed from RobloxScriptSecurity to None in v670. `GetMemoryUsageMbFiltered(dmId, vmClass)` and `GetMemoryUsageMbAllCategoriesFiltered` were added in v742 (2026-10-05). `GetBrowserTrackerId` is RobloxScriptSecurity [API dump]. — [robloxapi Stats](https://robloxapi.github.io/ref/class/Stats.html)
- The capabilities documentation lists no `InternalTest` capability among those an experience can use. A script missing a capability gets an error of the form "The current thread cannot call 'X' (lacking capability Y)" [official docs]. — [Script capabilities](https://create.roblox.com/docs/scripting/capabilities)
- Studio is unreliable for some counters. MrChickenRocket's article says memory "cannot be measured accurately inside of Roblox Studio" [Roblox staff-category guest article, 2024-08-20]. — [Real world building...](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)

### Inferences
- The project's two Studio readings conflict (0 on 2026-11-03, real values on 2026-11-11), and nothing in the docs gates these properties. So the zeros were more likely a state of the engine or a weekly client build than a security block. Roblox ships an engine version about every week; v744 was 2026-10-19, so several builds landed between the two readings. The governor should treat `RenderCPUFrameTime == 0 and RenderGPUFrameTime == 0` as "not available on this client" and fall back to frame deltas alone.
- **Telling GPU-bound from CPU-bound** (if the values are real on phones). Compare `RenderGPUFrameTime` and `RenderCPUFrameTime`, plus the game's own Luau time from the frame probe, against the frame delta from `PreRender`:
  - **GPU-bound:** GPU time close to the delta while CPU time is well below it. Cut overdraw, transparency, water tiers and post effects.
  - **CPU-bound:** render CPU time or script time close to the delta. Cut draw calls, fish counts and animation rates.
  - **Held by a cap:** both far below a steady delta of about 16.7 ms or 33.3 ms. The device is capped or vsync-bound; don't step down.
- Units are probably seconds, like `FrameTime`, `HeartbeatTime` and `PhysicsStepTime`. The Ms twins were deprecated when the seconds versions were added in v649. Check against the 2026-11-11 Studio readings.
- `GetHarmonyQualityLevel()` is the only engine reading of the dynamic quality level that exists. It probably throws "lacking capability InternalTest" in a game script. It's a one-line `pcall` to try in Studio and on a phone; if it ever works, it's unsupported and may change without notice.
- On mobile, GPU timers (Metal on iOS, Vulkan or GLES timer queries on Android) may be missing or coarse on some Android GPUs. Expect `RenderGPUFrameTime` to vary in quality by device. This is unverified general knowledge, not from a Roblox source.

### Gaps
- No source (official, staff or community) reports what `RenderCPUFrameTime`, `RenderGPUFrameTime`, `SceneDrawcallCount` or `FrameTime` read in a live iOS or Android client. The searches for "RenderGPUFrameTime" and "RenderCPUFrameTime" found only the docs and the 2022 request. A device test is needed: a private test place with the probe on, as in AGENTS.md.
- Units of `RenderCPUFrameTime` and `RenderGPUFrameTime` aren't documented.
- Whether `HeartbeatTime` read on a client measures the client's own scheduler: the docs describe it for the server only.

## 2. Device signals: quality level, frame-rate cap, display, input, platform, hardware

### Takeaway
A LocalScript can read:
- the player's *saved* setting, `UserGameSettings.SavedQualityLevel`. Under Automatic it reads `Automatic` (0).
- the screen class (`GuiService.ViewportDisplaySize`: Small, Medium or Large).
- the likely input (`UserInputService.PreferredInput`), touch, keyboard and sensor flags.
- accessibility preferences (`GuiService.PreferredTextSize`, `PreferredTransparency`, `ReducedMotionEnabled`).

It cannot read the effective automatic level (`GraphicsQualityLevel`), the Performance/Balanced/Quality mode, the frame-rate cap (`FramerateCap`), or the platform (`GetPlatform`). All of those are RobloxScriptSecurity. No API exposes device RAM, GPU, model, refresh rate, battery or thermal state.

### Cited Findings
- **UserGameSettings** comes from `UserSettings():GetService("UserGameSettings")` and is meant for the client [official docs]. — [UserGameSettings.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UserGameSettings.yaml)
  - `SavedQualityLevel` (enum `SavedQualitySetting`) is "The graphics quality level set by the client" and has read and write security None.
  - `GraphicsQualityLevel`, "The current graphics quality level being used by the client", is RobloxScriptSecurity for both read and write.
  - `GraphicsOptimizationMode` and `MaxQualityEnabled` are RobloxScriptSecurity.
  - Also readable: `ComputerMovementMode`, `TouchMovementMode`, `RotationType`, `MouseSensitivity`, and the methods `InFullScreen()` and `InStudioMode()`.
- **Under Automatic, `SavedQualityLevel` reads Automatic**, not the level in use [community, 2023-11-27 and 2024-04-27; no staff replies; bumped 2025-05-24, 2025-12-28 and 2026-03-25]. — [Need a way to detect effective graphics level](https://devforum.roblox.com/t/need-a-way-to-detect-effective-graphics-level/2719633); [Ability to query the SavedQualityLevel when it's set to Auto](https://devforum.roblox.com/t/ability-to-query-the-savedqualitylevel-when-its-set-to-auto/2947801)
- **Hidden members of UserGameSettings** [API dump]. — [robloxapi UserGameSettings](https://robloxapi.github.io/ref/class/UserGameSettings.html)

  | Member | Security | Tags | Added |
  |---|---|---|---|
  | `FramerateCap` (int) | RobloxScriptSecurity | Hidden, NotReplicated ("not meant to be used") | v611, 2024-02-06 |
  | `GetDefaultFramerateCap()` | RobloxScriptSecurity | | v623, 2024-04-30 |
  | `GraphicsOptimizationMode` | RobloxScriptSecurity | | v640, 2024-08-27 |
  | `MaxQualityEnabled` | RobloxScriptSecurity | | v640, 2024-08-27 |
  | `QualityResetLevel` | RobloxScriptSecurity | Hidden | v617 |
  | `ReducedMotion` | RobloxScriptSecurity | Hidden | |
  | `PreferredTextSize` | RobloxScriptSecurity | Hidden | |
  | `PreferredTransparency` | RobloxScriptSecurity | Hidden | |
  | `HapticStrength` | RobloxScriptSecurity | Hidden | v628, 2024-06-04 |
  | `PerformanceStatsVisible` | RobloxScriptSecurity | Hidden | |

  `UIScaleMultiplierHundredths` was added in v734, with its security not read.
- **GraphicsOptimizationMode** is Performance (0, "manual render quality levels 1–3"), Balanced (1, levels 4–7, the default) or Quality (2, levels 8–10). It applies only when the player uses manual graphics quality [official docs]. — [GraphicsOptimizationMode.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/GraphicsOptimizationMode.yaml)
- **The engine's own quality machinery is PluginSecurity for read and write throughout `RenderSettings`.** That covers `QualityLevel`, `EditQualityLevel`, `EnableFRM` (the frame-rate manager that "adjusts quality during gameplay to hold a stable framerate"), `FrameRateManager` (Automatic, On or Off) and `AutoFRMLevel` (the manager's starting level) [official docs]. — [RenderSettings.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RenderSettings.yaml)
- **QualityLevel** runs from Automatic (0) through Level01 to Level21. Higher levels raise rendering distance, shading quality, geometry and texture detail, particle limits, trail fidelity and post-effect quality. "On low quality levels some post effects may be completely disabled and objects that are far away will not be rendered", and the effects "are platform- and device- specific and can not be relied upon" [official docs]. — [QualityLevel.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/QualityLevel.yaml)
- **GuiService, all security None** [official docs]. — [GuiService.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml)
  - `ViewportDisplaySize` (enum `DisplaySize`) is "the physical rendering size of the viewport", ReadOnly.
  - `IsTenFootInterface()` is deprecated, superseded by `ViewportDisplaySize`. It is "hardcoded to return `true` whenever the client runs on a console".
  - `PreferredTextSize` is ReadOnly.
  - `PreferredTransparency` (0–1) and `ReducedMotionEnabled` are Hidden and ReadOnly, but security None.
  - `TopbarInset`, `GetGuiInset()` and `GetInsetArea()` are readable too.
- **DisplaySize** values [official docs]. The categories aren't defined by inches or pixels. — [DisplaySize.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/DisplaySize.yaml)
  - Small (0): most tablets, mobile and handheld devices.
  - Medium (1): most laptops and monitors.
  - Large (2): "most TVs or larger".
- **UserInputService** [official docs]. — [UserInputService.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UserInputService.yaml); [PreferredInput.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/PreferredInput.yaml)
  - `PreferredInput` is the **primary** input type a player is likely using: KeyboardAndMouse, Gamepad, Touch (touch capable and nothing else available or recently used) or MicroGamepad.
  - `TouchEnabled`, `KeyboardEnabled`, `MouseEnabled`, `GamepadEnabled`, `AccelerometerEnabled`, `GyroscopeEnabled` and `OnScreenKeyboardVisible` are all security None.
  - `TouchEnabled` reports false on some touch-capable Windows laptops. `TouchScreenEnabled`, which reflects real touch hardware, is RobloxScriptSecurity.
  - The page doesn't document `GetPlatform`.
- **`UserInputService:GetPlatform()` is RobloxScriptSecurity** [community, 2024-02-19 to 2024-02-22; no staff reply]. — [Allow us to use :GetPlatform()](https://devforum.roblox.com/t/allow-us-to-use-getplatform/2840962?page=2)
- **Harmony** "is continuously monitoring the available memory resources on the device" and sets a total texture budget each frame. "Devices under 3.5GB of memory" are the low-end tier, and low-end Android has 4K textures disabled [Roblox staff announcement, 2025-12-12, updated 2026-03-23]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)

### Inferences
- **A starting level from device signals alone has to be heuristic.** Candidates:
  - `PreferredInput == Touch` together with `ViewportDisplaySize == Small` (a phone, or a small tablet treated as a phone).
  - `ViewportDisplaySize == Medium` with a keyboard and mouse (PC).
  - `SavedQualityLevel`: if the player set it manually, levels 1–3 read as "they chose performance" (the Performance band) and 8–10 as "they chose looks".

  None of these tells a 2 GB phone from an 8 GB one. Only measured frame time and memory headroom can.
- A player who manually picks a low `SavedQualityLevel` is telling the game something. Starting one level down for manual levels 1–3, and allowing the top level at 8–10, honours that. Automatic (0) gives no information.
- Don't write `SavedQualityLevel` even though the docs list write security None. It's the player's own saved Roblox setting, and nothing shows that a write changes rendering (see Gaps).

### Gaps
- No source found on whether writing `SavedQualityLevel` from a LocalScript changes rendering or persists. The docs list write security None, but every engine control behind it (`RenderSettings`) is PluginSecurity.
- No API, official or community, for device RAM, GPU model, device model, display refresh rate, battery level, battery-saver or Low Power Mode, or thermal state. The 2022 request for "memory available to the app" has no visible answer. Searched: the Stats, UserGameSettings, GuiService and UserInputService references.
- `Camera.ViewportSize` was not re-fetched in this pass.
- No date found for when `PreferredInput` and `ViewportDisplaySize` were introduced.

## 3. Memory: script APIs, thresholds on 2–4 GB phones, and Roblox's own reaction

### Takeaway
Scripts can read the OS-reported total (`Stats:GetTotalMemoryUsageMb()`) and per-category tags (`GetMemoryUsageMbForTag`), but get no low-memory signal and no "available memory" figure. The tags read 0, with a warning, when `MemoryTrackingEnabled` is false.

The most citable budget: a guest article in Roblox's Staff category (2024-08-20) says "Aim for < 1.3GB client memory usage in order to support 2 GB phones". Community crash reports cluster around 1.4–1.5 GB on 2–4 GB iPhones and iPads.

Roblox staff say "the overwhelming majority of crashes on mobile are memory-related" (2025-11-10). The engine itself reacts to memory pressure through texture streaming (Harmony budgets, Dec 2025) and instance stream-out (`StreamOutBehavior.LowMemory`).

### Cited Findings
- **The memory APIs** [official docs]. — [Stats.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Stats.yaml)
  - `GetTotalMemoryUsageMb()` returns total MB "as reported by the operating system". It can differ significantly from the sum of tagged categories, because paged-out memory may be excluded.
  - `GetMemoryUsageMbForTag(tag)` returns MB for a `DeveloperMemoryTag`, or 0 with a warning if memory tracking is disabled.
  - `MemoryTrackingEnabled` is fixed until the Roblox client restarts.
- **DeveloperMemoryTag values (2026):** Internal 0, HttpCache 1, Instances 2, Signals 3, LuaHeap 4, Script 5, PhysicsCollision 6, BaseParts 7, GraphicsSolidModels 8, GraphicsMeshParts 10, GraphicsParticles 11, GraphicsParts 12, GraphicsSpatialHash 13, GraphicsTerrain 14, GraphicsTexture 15, GraphicsTextureCharacter 16, Sounds 17, StreamingSounds 18, TerrainVoxels 19, Gui 21, Animation 22, Navigation 23, GeometryCSG 24, GraphicsSlimModels 25 (SLIM models). There is **no tag for EditableMesh or EditableImage** [official docs]. — [DeveloperMemoryTag.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/DeveloperMemoryTag.yaml)
- **The Developer Console's categories** are CoreMemory, PlaceMemory and its subcategories, UntrackedMemory, PlaceScriptMemory and CoreScriptMemory. The page warns: "When memory usage reaches engine limits, the user's device or server may crash". It gives no mobile limits or thresholds [official docs]. — [Memory usage](https://create.roblox.com/docs/studio/optimization/memory-usage)
- **The Performance dashboard** [official docs]. — [Performance dashboard](https://create.roblox.com/docs/production/analytics/performance)
  - It shows client memory, "client memory usage percentage" of available device memory (near 100% means "the majority of Android devices running your game are at risk of running out of memory"), and "unexpected out-of-memory exits": crashes from OOM errors or "exits after a low-memory warning".
  - "To hit a client frame rate of 60, your CPU time must be below 16 ms."
  - Its charts need at least 100 daily active users.
- **Staff figures:**
  - "Aim for < 1.3GB client memory usage in order to support 2 GB phones." Elsewhere: a 500k-triangle scene budget, 500 draw calls, concern above about 150 UI draw calls, and "Games that run well will usually stay on graphics mode 10" [guest article in the Roblox Staff category, MrChickenRocket, 2024-08-20]. A commenter in the same thread reports Roblox using 2–3 GB on a high-RAM phone on an empty baseplate [community]. — [Real world building and scripting optimization for Roblox](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
  - Analytics flags "<2GB memory Android devices" as the low-end bucket, shown when "5% or more of your concurrent users are on <2GB Android devices". "One of the most common reasons for crashes on low end devices is due to out of memory errors." A staff reply: "There are many Experiences that run well on < 2 GB Android" [Roblox staff, 2024-09-03]. — [Analytics: Optimize low-end Android crash rates...](https://devforum.roblox.com/t/analytics-optimize-low-end-android-crash-rates-server-memory-and-cpu-performance/3145364)
  - Mobile crashes include sessions "terminated by the OS for any reason (e.g. low memory killer)". "The overwhelming majority of crashes on mobile are memory-related", and they "can be reduced by lowering the amount of memory used by the game". The Studio emulator mimics lower mobile memory in some features, such as streaming. Android crash tracking was reclassified on 2025-11-04, as a telemetry change only [Roblox staff, 2025-11-07 and 2025-11-10]. — [[PSA] Mobile Client Crash Reclassification](https://devforum.roblox.com/t/psa-mobile-client-crash-reclassification-in-creator-hub/4053071)
  - 2 GB Android devices make up a larger share of players than expected, and a 1024×1024 EditableImage is a 4 MB buffer [Roblox staff, 2024-09-26]. — [[Studio Beta] Updates to In-experience Mesh & Image APIs, post 28](https://devforum.roblox.com/t/studio-beta-updates-to-in-experience-mesh-image-apis/3172217/28)
- **Roblox reacts on its own, through texture streaming.** It loads baseline textures first and raises quality as memory allows. Harmony sets the total texture budget each frame. Under a low-memory event textures can drop "to the baseline level and ramp back up once memory frees". It is on for all platforms (Studio, PC, Mac, consoles, high- and low-end Android and iOS) as of 2026-03-23, with no opt-out and no script API. In the Modern City template, texture memory went from 280 to 155 MB. **EditableImage is "not planned"** for streaming [Roblox staff, 2025-12-12 and 2026-03-23]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)
- **Instance stream-out:** `StreamOutBehavior` is Default (0, "subject to change"), LowMemory (1, "Only stream out when memory is low") or Opportunistic (2, stream out content "significantly outside" `StreamingTargetRadius`) [official docs]. — [StreamOutBehavior.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/StreamOutBehavior.yaml)
- Instance streaming "helps the client avoid crashes under memory pressure". Texture memory scales with pixels: "a 1024x1024 pixel texture consumes four times the graphics memory of a 512x512 texture". Most images need at most 512×512, and minor ones under 256×256 [official docs]. — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- **Player-facing errors:** Error 292 is a mid-game low-memory warning that lets the player leave or keep playing, and they may crash if they continue. The help page blames too many background apps or a device "isn't powerful enough for the experience" [official help center, as summarized by search; page not opened]. — [Roblox Help: iOS App Memory Error](https://en.help.roblox.com/hc/en-us/articles/203313540) Third-party guides add that Error 286 stops an experience loading at all [community guides, unverified]. — [Pro Game Guides: error 292](https://progameguides.com/roblox/how-to-fix-error-code-292-on-roblox/)
- **Community crash points on iOS:**
  - On an iPad 9th gen (3 GB) and iPhone 11 (4 GB), memory stayed under 1,000 MB on a first join but "quickly rises to over 1400 MB of RAM used, and crashes afterwards" on later joins. An iPhone 7 stayed under 1,000 MB, a Fire HD 8 2020 under 1,100 MB, and a Pixel 6a and a laptop under 1,400 MB without crashing [community, 2024-10-25; staff ticket 2024-11-06, closed 2025-10-08 without a fix]. — [High memory use to the point of crashing... iPad 9th gen and iPhone 11](https://devforum.roblox.com/t/high-memory-use-to-the-point-of-crashing-except-on-initial-install-of-the-roblox-app-on-ipad-9th-gen-and-iphone-11/3227476)
  - Other reports seen only in search snippets (threads not opened): a crash "if it exceeds roughly 1400-1500 MB" on a 5th-gen iPad (2 GB); "Mobile users usually get 900-1500mb of memory" against 400–700 on PC; an empty baseplate using about 500 MB on a phone. — [Increase in memory causing crashing on mobile devices](https://devforum.roblox.com/t/increase-in-memory-causing-crashing-on-mobile-devices/2805203); [Mobile devices use 2x (or more) memory than PC?](https://devforum.roblox.com/t/mobile-devices-use-2x-or-more-memory-than-pc/747866)
- **Apple's per-app limits:**
  - Apple publishes no per-device limit table. The `com.apple.developer.kernel.increased-memory-limit` entitlement (iOS 15+) lets an app exceed "the default app memory limit on supported devices". "An increased memory limit is only available on some device models." Apple says to call `os_proc_available_memory` for the available amount [Apple official]. — [Apple: increased-memory-limit entitlement](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.kernel.increased-memory-limit)
  - Developers report `jetsam mem limit: ActiveHard 2098 MB (fatal)` on 4 GB iPhones (12 / 12 mini); a 2 GB iPhone 7, 3 GB XR and 6 GB 12 Pro ran the same app without problems [community, 2021-08/09]. — [Apple forums 688973](https://developer.apple.com/forums/thread/688973)
  - Seen in search snippets only: about 6,144 MB on a 12 GB iPhone 17 Pro Max with the entitlement ([Apple forums 834805](https://developer.apple.com/forums/thread/834805)); iPadOS 26.4 reportedly halving one 8 GB iPad's per-app limit from 6 GB to 3 GB ([Apple forums 826325](https://developer.apple.com/forums/thread/826325)); iPad Pro 9.7" (2 GB) at 1,395 of 1,971 MB, 71%, on iOS 10 ([MacRumors](https://forums.macrumors.com/threads/practical-uses-of-16-gb-of-ram.2297219/page-2)) [community].
- **Android's mechanism** [Google official]. — [Android: memory allocation among processes](https://developer.android.com/topic/performance/memory-management)
  - Android has no fixed per-app native memory limit. Under pressure, `kswapd` and zRAM reclaim pages. Then `onTrimMemory()` asks apps to reduce allocations. Then the low-memory killer kills processes in `oom_adj_score` order: background apps first, the foreground app near last ("Killing the foreground app looks like an application crash").
  - "Device manufacturers can change the behavior of LMK."
  - CPU and GPU share the same RAM.

### Inferences
- **A practical ceiling for `GetTotalMemoryUsageMb()`** on a 2–3 GB phone: about 1.0–1.3 GB in total, including CoreMemory and the app shell. Three sources point there: the staff-category 1.3 GB figure for 2 GB phones, community crashes from about 1.4 GB on 2–4 GB iOS devices, and 2021 jetsam reports of about 2.1 GB on 4 GB iPhones (with 2 GB devices at about 1.4 GB). The engine's own share isn't under the game's control, so the game's budget is what's left after reading the baseline at spawn.
- Since there's no low-memory event, **memory-aware budgets have to be polled**:
  - Read `GetTotalMemoryUsageMb()` every few seconds, off the hot path, and act on the trend.
  - Good triggers for shedding EditableMesh tiles, drawn-fish caps and avatars: crossing a fixed MB line (for example 1,100 MB on a touch/Small device), or a rise of a few hundred MB above the spawn baseline.
  - `GraphicsTexture` and `GraphicsMeshParts` tags show where it goes, unless `MemoryTrackingEnabled` is false, in which case they read 0.
- The total is "as reported by the operating system", and Roblox's numbers differ by device, so a fixed threshold per device class is a guess until a 2–3 GB Android and an older iPhone have been measured.
- EditableMesh and EditableImage memory has no tag. It shows only in the total (and maybe Internal or Untracked). Measure it as the difference in `GetTotalMemoryUsageMb()` with the sea's tiles on and off.

### Gaps
- No official or staff memory limit for 3 GB or 4 GB Android phones, and no published Roblox crash threshold in MB for any device.
- Whether the Roblox iOS app uses Apple's increased-memory-limit entitlement is unknown.
- No reliable, fetchable per-device iOS jetsam table. The common Stack Overflow table ("iOS app maximum memory budget") couldn't be fetched here, so none of its numbers are used.
- Whether `MemoryTrackingEnabled` is false by default on any mobile client is unknown.

## 4. EditableMesh and EditableImage memory budgets in 2026

### Takeaway
The budget is client-side and "device-specific". When it's exhausted, `CreateEditableMesh`, `CreateEditableMeshAsync`, `CreateEditableImage` and `CreateEditableImageAsync` return nil rather than throw. Developers report the output then shows "Failed to create EditableMesh that was requested due to reaching memory budget limits". There is no API to query what's left. The budget applies in Studio play mode too, but needn't match a phone's.

Fixed-size meshes cost less. Blank `CreateEditableMesh` meshes hit a ceiling of about 8 per client in community reports from 2025 and April 2026, which matches the project's 8 blank versus 220 fixed-size copies. Baked `CreateDataModelContentAsync` content (live 2026-05-18) doesn't count against the editable budget.

Published use still needs the "Enable Mesh / Image APIs" toggle and an owner who is 13+ and ID-verified. No source shows that requirement dropped.

### Cited Findings
- **Creation calls return nil on an exhausted budget.** "If the device‑specific editable memory budget is exhausted, creation will fail and this method will return `nil`." This applies to `CreateEditableMesh`, `CreateEditableMeshAsync`, `CreateEditableImage` and `CreateEditableImageAsync` [official docs]. — [AssetService.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AssetService.yaml)
  - `CreateEditableMeshAsync` takes `FixedSize` (default true). Setting it false allows topology changes but "uses more memory".
  - `CreateEditableMesh` has no options, and its meshes are never fixed-size.
  - `CreateMeshPartAsync` throws on failure. `CreateDataModelContentAsync` returns `StorageLimitExceeded` instead of throwing.
- **The EditableMesh class page** [official docs]. — [EditableMesh.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/EditableMesh.yaml)
  - "Editable assets are currently expensive for memory usage."
  - "EditableMesh has strict client-side memory budgets", though "the server, Studio, and plugins operate with unlimited memory".
  - "Fixed-size meshes are more efficient in terms of memory" and "Using FixedSize may help you stay within the memory budget".
  - Converting a mesh that no longer changes to Opaque content "can save a significant amount of memory budget". `Destroy()` is "immediately reclaiming used memory".
  - Limits: 60,000 vertices and 20,000 triangles a mesh, with an error past them.
  - "using EditableMesh fails by default in published games" until "Allow Mesh / Image APIs" (Studio) or "Enable Mesh / Image APIs" (Creator Dashboard) is on.
  - No budget-query API appears among the members.
- EditableImage has the same client-side budget wording, a 1024×1024 maximum, and the same toggle [official docs]. — [EditableImage.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/EditableImage.yaml)
- **The budgeting system** [Roblox staff announcement, 2024-11-20]. — [[Client Beta] In-experience Mesh & Image APIs now available in published experiences](https://devforum.roblox.com/t/client-beta-in-experience-mesh-image-apis-now-available-in-published-experiences/3267293)
  - Creation is governed by "a dynamic memory budgeting system within experiences" **and in Studio Play Mode**; edit-mode plugins are exempt.
  - Calls may return nil if "the device (or server) is out of memory reserved for `Editable*` objects".
  - Budget scales with size: "one 1k x 1k image uses the same budget as four 512 x 512 images".
  - "We'll keep iterating on the memory budget system to make it more dynamic."
  - Publishing requires that "you must be 13+, ID-verified, and explicitly opted-in". For group games, "the group owner will need to be ID-verified".
- What can be allocated "may differ per client". The system starts conservative and becomes more dynamic, because mobile memory is hard to predict; 2 GB Android is a larger share than expected [Roblox staff, 2024-09-26]. — [Studio Beta updates thread, post 28](https://devforum.roblox.com/t/studio-beta-updates-to-in-experience-mesh-image-apis/3172217/28)
- "Memory budget limits" and "ID Verification requirements" are among the usability impediments under investigation, with no timeline [Roblox staff announcement, 2025-07-16]. — [EditableMesh and EditableImage Improvements](https://devforum.roblox.com/t/editablemesh-and-editableimage-improvements/3818624)
- **CreateDataModelContent** went into Studio beta 2026-03-27 and live in published experiences 2026-05-18. Baked content does "not use up Editable* memory budgets" and "is paged to disk instead of being stored in memory". Server-created content is capped at 200 MB; client-created content is limited by disk space [Roblox staff announcement]. — [[Full Release] Introducing CreateDataModelContent](https://devforum.roblox.com/t/full-release-introducing-createdatamodelcontent-convert-editable-mesh-and-image-data-into-static-content/4541898)
- **The ceiling of about 8** [community]:
  - 2025-06-08: about 8 EditableMeshes a client session; the 9th fails, still fails a minute later, and gives "Failed to create EditableMesh that was requested due to reaching memory budget limits". A reply: "there isn't a hard limit but instead any call ... can fail when the memory budget is exhausted". — [Bypassing 8 EditableMesh limit on client?](https://devforum.roblox.com/t/bypassing-8-editablemesh-limit-on-client/3683517)
  - 2025-02/03: "Failed to create empty editable mesh"; the limit "appears to be 8 meshes". The poster suggested budgeting by triangles used, since they used under 100 of the 20,000 allowed. — [Editable mesh memory budget reached](https://devforum.roblox.com/t/editable-mesh-memory-budget-reached/3469104)
  - 2026-04-09: a LocalScript "reaches the memory budget limit of 8 EditableMesh's". A reply recommends CreateDataModelContent for "higher budgets". — [EditableMesh restrictions](https://devforum.roblox.com/t/editablemesh-restrictions/4566101)
- A search summary attributes to staff the line "if you are using CreateEditableMesh, it is not fixed size and is currently expensive for memory estimate". I couldn't locate the post to verify it [unverified].
- No 2026 source shows the ID-verification or 13+ requirement removed [search, 2026-11-12]. — [Remove required id verification for editablemeshes/images (request)](https://devforum.roblox.com/t/remove-required-id-verification-for-editablemeshesimages/3981479/20)

### Inferences
- **What explains "8 blank, 220 fixed copies".** The budget seems to charge a blank, growable mesh near its maximum capacity (60k vertices, 20k triangles), and a fixed-size copy only for what it holds: 81 vertices for a 9×9 tile. So the sea's design (fixed-size copies of one small template) is the right one for the budget.
- On a 2–3 GB phone the budget is likely smaller than Studio's. Staff say it's per device and conservative, and the low-end tier for textures is under 3.5 GB. So the 150-tile sea could get nil part-way through on some phones.
- **Since nothing reports the remaining budget:**
  - Create tiles one by one at startup and stop at the first nil.
  - Keep a fallback: fewer or bigger tiles, a lower water tier, or the swell patch.
  - Never assume a count that passed in Studio.
  - Destroy copies when dropping a water tier, to return the budget. `Destroy` reclaims immediately.
- Tiles that stop moving could be baked with `CreateDataModelContentAsync`, which takes them off the editable budget, for example far rings frozen at the lowest tier. The sea's moving tiles, written with `BatchSetValues` every frame, must stay editable. A community feature request's title says applying baked mesh Content to a MeshPart causes a lag spike ([request, search result only](https://devforum.roblox.com/t/allow-applying-baked-mesh-content-to-a-meshpart-without-a-lag-spike/4752538)), so swapping baked frames at runtime may hitch. Test before relying on it.

### Gaps
- The budget's size in MB, how it scales with device RAM, and whether it is shared between EditableMesh and EditableImage: no official or staff figures exist.
- Whether `FixedSize` copies are charged by vertex count or by a per-mesh minimum: not documented.
- Whether a phone's budget allows 150 fixed 9×9 copies: no device data found. Measure on the target phones.

## 5. What a LocalScript can change at runtime to cut GPU or CPU cost

### Takeaway
No game script can set the engine's graphics quality level: every `RenderSettings` control is PluginSecurity, and `GraphicsQualityLevel` is RobloxScriptSecurity.

Scripts can turn these knobs:
- Lighting's `GlobalShadows`, `ShadowSoftness`, `EnvironmentDiffuseScale`/`EnvironmentSpecularScale`, `Brightness`/`ExposureCompensation` and fog.
- Post-effect objects.
- `BasePart.CastShadow` and `Light.Shadows`.
- Particle emitters, Beams and Trails.
- Since v742 (2026-10-05), `MeshPart.RenderFidelity`, per the API dump.
- Since v740 (2026-09-26), `Lighting.LightingStyle` and `PrioritizeLightingQuality`, per the API dump.

The last two are new, with no announcement found. Verify them in a live client.

### Cited Findings
- **Lighting** [official docs]. — [Lighting.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml)
  - Security None for read and write: `GlobalShadows`, `ShadowSoftness` ("Works only in ShadowMap or Future mode on capable devices"), `EnvironmentDiffuseScale`, `EnvironmentSpecularScale`, `Brightness`, `ExposureCompensation`, `FogStart`, `FogEnd`, `LightingStyle` (Soft or Realistic) and `PrioritizeLightingQuality`.
  - `PrioritizeLightingQuality`: "As the rendering quality level reduces, a setting of `true` prioritizes features such as advanced shadows and high‑quality shaders at closer distances", rather than view distance.
  - `Technology` is RobloxScriptSecurity, deprecated, "non‑scriptable and only modifiable in Studio".
- **History of the lighting style properties** [API dump]. — [robloxapi Lighting](https://robloxapi.github.io/ref/class/Lighting.html)
  - `LightingStyle` and `PrioritizeLightingQuality` were added in v653 (2024-12-03) as NotScriptable.
  - In v691 (2025-09-16) NotScriptable came off, but write security became RobloxScriptSecurity.
  - In v740 (2026-09-26) write security changed to **None**.
  - `Technology` became RobloxScriptSecurity in v631 (2024-06-25) and Deprecated in v744 (2026-10-19), with `LightingStyle` as its preferred replacement.
- At Unified Lighting's launch, "neither of these properties are scriptable" [Roblox staff announcement, as summarized by search]. — [Unified Lighting is Fully Live](https://devforum.roblox.com/t/let-there-be-unified-light-unified-lighting-is-fully-live/3401512)
- **MeshPart.RenderFidelity** has read and write security None and is NotReplicated. Automatic picks Highest under 250 studs, Medium from 250 to 500, and Lowest at 500 or more [official docs]. — [MeshPart.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MeshPart.yaml) Its write security changed from PluginSecurity to None in v742 (2026-10-05), and its default changed from Precise to Automatic in v635 (2024-07-23) [API dump]. — [robloxapi MeshPart](https://robloxapi.github.io/ref/class/MeshPart.html) This contradicts older community reports that scripts get "Script write access is restricted" (2022 threads, from search summaries). — [Editing RenderFidelity from script](https://devforum.roblox.com/t/editing-renderfidelity-from-script/1898160); [Change Mesh.RenderFidelity to Performance at runtime?](https://devforum.roblox.com/t/change-meshrenderfidelity-to-performance-at-runtime/2072584)
- **Official cost advice** [official docs]. — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
  - Fewer draw calls per frame. Identical meshes batch only with matching textures or SurfaceAppearances.
  - "decals, textures, and particles don't batch well", and "property changes to ParticleEmitters can have a dramatic impact on performance".
  - Partially transparent objects near each other force "the engine to render the overlapping pixels multiple times".
  - Set `CastShadow` false on small or distant parts and on moving objects; set `Light.Shadows` false where it isn't needed. The engine degrades shadows with quality level and disables them "at quality levels below 4".
  - Use `RenderFidelity` Automatic or Performance. For models and avatars at a distance, use `Model.LevelOfDetail` = SLIM and `Workspace.EnableSLIMAvatars`, with instance streaming.
- MrChickenRocket's article [Roblox staff-category guest article, 2024-08-20] — [Real world building...](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146):
  - "all particle emitters take one drawcall each". Beams also cost one draw call each.
  - SurfaceGuis and BillboardGuis "can chew up drawcalls very quickly".
  - `Part.Transparency` "can cause unexpected extra drawcalls".
  - "On lower quality settings, you'll get removed shadows, a reduced draw distance, simpler particles, simpler beams".
  - A commenter notes that older docs said `CastShadow` does nothing for performance, which conflicts with the current docs above [community].
- QualityLevel scales "particle limits, trail fidelity, and post-effect quality", and at low levels "some post effects may be completely disabled" [official docs]. — [QualityLevel.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/QualityLevel.yaml)
- The ParticleEmitter reference doesn't say how quality levels affect `Rate` or `Emit()` [official docs]. — [ParticleEmitter.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml)
- **Community low-graphics modes** (2021–22) [community]. — [How would you create an effective "low graphics mode"?](https://devforum.roblox.com/t/how-would-you-create-an-effective-low-graphics-mode/1496192)
  - What scripts turn off: `CastShadow`, light shadows and `GlobalShadows`; Glass swapped for plain materials; SunRays, Clouds, Blur, Bloom, ColorCorrection and DepthOfField off; decals hidden; particle and trail lifetimes cut; fog used to shorten view distance.
  - The same thread notes "scripts cannot change lighting technology".
- The engine's quality controls (`QualityLevel`, `EnableFRM`, `FrameRateManager`, `AutoFRMLevel`) are all PluginSecurity, so game scripts can't use them [official docs]. — [RenderSettings.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RenderSettings.yaml)

### Inferences
- **RenderFidelity is now a per-client knob.** It's NotReplicated and, since v742, writable, so a client can set its own copies of meshes to Performance at low levels, if the change takes effect at runtime (untested). The game's fish are pooled anchored meshes drawn by the client, so this could cut triangles on weak phones without touching the server.
- **The lighting style properties at runtime.** If writable now, setting `PrioritizeLightingQuality = true` on low levels keeps close-up quality and gives up distance, which suits an underwater game that already fogs the distance. Switching `LightingStyle` mid-session may cost a shader or lighting rebuild, so test for a hitch.
- **What scripts control directly on a tile-based mobile GPU:** overdraw from the transparent water, foam and Beams, post effects (Atmosphere, Bloom, ColorCorrection, DepthOfField, SunRays), and shadow casters. That makes them the GPU knobs for a governor that finds it's GPU-bound. Cutting draw calls and animation work is the CPU side. The point about tile-based GPUs is general knowledge, not a Roblox source.
- Changing ParticleEmitter properties often is itself costly (official). Prefer toggling `Enabled` or switching to `Emit()` counts by level over rewriting many properties every frame.

### Gaps
- No release note or announcement found for the v740 and v742 changes. Whether runtime writes to `LightingStyle`, `PrioritizeLightingQuality` and `RenderFidelity` take effect in a live client (and on mobile, without a reload or hitch) is untested.
- How much each post effect (Atmosphere, Bloom, DepthOfField, SunRays, ColorCorrection) costs on phones: no measurements found.
- The security of the post-effect objects' `Enabled` property wasn't re-fetched. Community scripts toggle it from LocalScripts.

## 6. How well-known games and Roblox's own docs adapt to the device

### Takeaway
No source documents what specific top games (Pet Simulator 99, Blox Fruits, Doors and so on) do. The documented practice is coarse:
- Games add their own "Low Detail" or "Performance" toggles, because the engine's slider is a single gauge the game can't read under Automatic.
- Roblox's guidance is to build within budgets everywhere: about 500 draw calls, 500k triangles, under 1.3 GB of client memory for 2 GB phones, textures at 512 or below, streaming and SLIM, shadows off on small parts.
- The engine scales the rest itself: the frame-rate manager under Automatic, Harmony for textures.

### Cited Findings
- Roblox's official performance guidance covers draw calls, batching, transparency, shadows, RenderFidelity and SLIM LOD, texture sizes and streaming, but gives no mobile-specific recommendations [official docs]. — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Budgets from a working phone demo (Cardboard Box Simulator, uncopylocked):
  - About 100 draw calls and 150k triangles a zone; 500 draw calls and 500k triangles a scene; under 1.3 GB for 2 GB phones; under 50 KB/s received.
  - The game runs "on most phones at graphics quality 10 at 60 FPS".
  - Distance culling removes small details beyond 300 studs, at most 50 a frame.

  [Roblox staff-category guest article, 2024-08-20] — [Real world building...](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- The engine's Automatic mode is the frame-rate manager: `EnableFRM` "adjusts quality during gameplay to hold a stable framerate", and `FrameRateManager` Automatic lets the engine decide [official docs]. — [RenderSettings.yaml](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RenderSettings.yaml)
- Developers report that Automatic adjusts on frame rate alone and can misjudge an unfocused window [community, search summaries]. — [How do you read what quality settings a player has set if they have automatic on?](https://devforum.roblox.com/t/how-do-you-read-what-quality-settings-a-player-has-set-if-they-have-automatic-on/101291); [The frame-rate manager still samples data when the game window is unfocused](https://devforum.roblox.com/t/the-frame-rate-manager-still-samples-data-when-the-game-window-is-unfocused/35178)
- Long-running requests for finer graphics options ("It's 2023, please give us discrete graphics options"; "Allow Players To Fine Tune Graphic Settings") show games build their own settings because the one slider "is practically useless" for them [community, from search summaries]. — [It's 2023, *please* give us discrete graphics options](https://devforum.roblox.com/t/its-2023-please-give-us-discrete-graphics-options/2239284); [Allow Players To Fine Tune Graphic Settings](https://devforum.roblox.com/t/allow-players-to-fine-tune-graphic-settings/3971160)
- Typical toggles in community low-detail modes: shadows, Glass, post effects, decals, particles, fog [community, 2021]. — [How would you create an effective "low graphics mode"?](https://devforum.roblox.com/t/how-would-you-create-an-effective-low-graphics-mode/1496192)
- Texture streaming (Harmony) and SLIM are Roblox's own device adaptation, with no developer API. The low-end tier is under 3.5 GB [Roblox staff, 2025-12-12]. — [Introducing Texture Streaming](https://devforum.roblox.com/t/introducing-texture-streaming/4144855)

### Inferences
- The project's governor (stepping down on a sustained low frame rate, detecting a held device) is more than most published Roblox games document doing. The usual practice is a manual toggle plus building within budget. A manual "Performance / Quality" choice in the HUD, written to the player's `QualityLevel` attribute (already supported), matches what players expect from other games.
- Graphics quality 10 holding 60 fps on most phones in a well-built game (MrChickenRocket) means the engine's own level rarely drops in a game that stays within the budgets. The game's own cosmetic budgets (fish, sea tier, effects) are what decide the frame rate.

### Gaps
- No primary source on the graphics or performance systems of named top-earning games. Their settings menus, wikis or Discords weren't accessible as sources here.
- No Roblox doc on "adapting to device" beyond the Improve performance page. That page, the memory page and the analytics page give no thresholds for phones by RAM.

## 7. Frame-rate caps in 2026, and telling a capped device from a struggling one

### Takeaway
Roblox's Maximum Framerate setting (Windows, May 2024) offers Default (60), 60, 120, 144 and 240. Phones have no such setting and are described by developers as hard-capped at 60, with requests for 120 Hz still open in October 2026. A script can't read the cap: `FramerateCap` and `GetDefaultFramerateCap` are RobloxScriptSecurity.

A capped device has to be inferred: steady deltas at about 16.7 ms or 33.3 ms with spare CPU and GPU time, and no change in rate when the level changes. That is what the governor's "held device" logic does. `RenderCPUFrameTime` and `RenderGPUFrameTime` would make it direct if they read on phones.

### Cited Findings
- **The Maximum Framerate setting** [Roblox staff announcement, 2024-05-30]. — [Introducing the Maximum Framerate setting](https://devforum.roblox.com/t/introducing-the-maximum-framerate-setting/2995965)
  - Options: Default, 60, 120, 144 and 240 FPS. Default means 60 FPS, "not your refresh rate".
  - Windows only at launch, with Mac planned.
  - On mobile and console: "There's nothing functionally stopping it, but I would not expect it to come soon." Uncapping: "Nothing planned."
  - A device that can't reach the chosen cap sees no difference. External unlockers change "an internal dynamic flag ... never meant to be a stable public API".
  - No developer API to read the cap is mentioned.
- `FramerateCap` (int) is RobloxScriptSecurity, Hidden, added v611 (2024-02-06). `GetDefaultFramerateCap()` is RobloxScriptSecurity, added v623 (2024-04-30) [API dump]. — [robloxapi UserGameSettings](https://robloxapi.github.io/ref/class/UserGameSettings.html)
- **On phones** [community]:
  - Request threads say "the Roblox mobile client applies a hard 60 FPS cap on all devices", and one developer reports a stable 60 on a 120 Hz iPad Pro M5 (search summaries; threads not opened). — [Allow Mobile Clients to Uncap Frame Rates (90Hz/120Hz)](https://devforum.roblox.com/t/allow-mobile-clients-to-uncap-frame-rates-support-for-90hz120hz-displays/4750090); [Unlock FPS Limits for High-End Mobile Devices](https://devforum.roblox.com/t/unlock-fps-limits-for-high-end-mobile-devices-eg-120hz-support/4757070); [Ability to set Maximum Frame Rate on High-End Mobile Devices](https://devforum.roblox.com/t/ability-to-set-maximum-frame-rate-allow-60-fps-on-high-end-mobile-devices/4741361)
  - A 2026-10-04 request for an optional 120 FPS mobile setting has no staff reply. Its author says their iPhone 17 Pro "can reach 120 FPS in Roblox", with "almost every game ... above 100 FPS" (2026-11-12), which may be a limited test or a misreading (unverified). — [Add an optional 120 FPS setting for supported mobile devices](https://devforum.roblox.com/t/add-an-optional-120-fps-setting-for-supported-mobile-devices/4914159)
- No Roblox source describes a 30 FPS cap, or how iOS Low Power Mode or Android battery savers affect Roblox's frame rate. Only low-quality guides claim 30 FPS on low power [search, 2026-11-12].
- Heartbeat-based frame time is capped at 16.6 ms on a 60 fps client and hides headroom, which is why CPU and GPU times were requested [community, 2022]. — [Allow developers to read CPU and GPU frametimes](https://devforum.roblox.com/t/allow-developers-to-read-cpu-and-gpu-frametimes/1747133)

### Inferences
- **Telling capped from struggling without the cap value:**
  1. **The delta distribution.** A capped or vsync-bound device shows tightly clustered deltas at a whole multiple of the display interval (16.7 ms at 60, 33.3 ms at 30) with low jitter. A struggling device shows variable deltas between multiples, and spikes.
  2. **Headroom.** If `RenderCPUFrameTime`, `RenderGPUFrameTime` and the game's own script time sum to well under the delta, the device is held, not loaded.
  3. **Response to level.** The rate doesn't change when the level drops. The governor already uses this.

  Check 1 is cheap and needs no new API. Check 2 needs the Stats values to be real on phones (Gap in section 1).
- Treat 60 as the phone target and don't plan for 120 on phones. On PCs the target is whatever the player's cap allows. The governor should judge against the observed steady rate (as it already does for held devices) rather than assume 60. A PC capped at 144 that runs at 110 is still running well.
- A phone running at a steady 30 is most likely a battery saver or thermal limit rather than this game's load. Lowering levels won't help it, and the "held device" path should catch it.

### Gaps
- Whether Roblox's mobile client drops to 30 in iOS Low Power Mode, under Android battery savers or game modes, or when hot: no Roblox or platform source was found that applies to Roblox.
- No official confirmation of the 60 FPS mobile cap: it comes only from community requests and the 2024 staff remark that mobile support was not expected soon.
