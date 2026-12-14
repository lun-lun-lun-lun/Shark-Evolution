# Networking thousands of entities on Roblox to 10–20 players over bad mobile networks

*Researched 2026-11-03. This builds on `reports/Roblox shark game mobile tech stack.md` (2026-10-30) and its notes (`research_notes/Roblox shark game mobile tech stack/networking_libraries_bandwidth.md`), and repeats their facts only where a new conclusion depends on them. "Game" below means Shark Evolution. It already has 42-byte calm-school records sent at join (~33 KB for 790 schools), per-school reliable alive-mask events, and 10-byte hunter records (u16 id, 3 × u16 at 1/8 stud, u8 yaw, u8 pitch) sent in one unreliable buffer per tick with a u16 sequence and an f64 server time. Budget: 10–20 KB/s typical, 32 KiB/s ceiling.*

## 1. Current Roblox replication facts (2025–2026): unreliable payload and rate limits, compression, reliable throttling and queueing, mobile bandwidth, NextGenerationReplication and Server Authority, engine-replicated moving parts versus custom buffer streams

### Takeaway
As of the docs dated 2026-11-02, these limits hold:
- **Payload:** an UnreliableRemoteEvent payload over **1,000 bytes is dropped**. The engine compresses buffers before that check, so you can't know the final size in advance.
- **Rate:** client-to-server sends are capped at **~500 requests/s per client, shared by every remote of the same type**. No server-to-client rate limit is documented.
- **Delivery:** the engine may drop unreliable sends "to maintain optimal engine performance".
- **Compression:** buffers are Zstd-compressed only when "sufficiently large" (2023 statement). A local test found ~950 B of quantized fish records barely compress (−1% to +1%), so plan as if no compression happens.

Engine replication of moving parts costs roughly **1 KB/s per moving part** (community figures). A custom stream at 10 B × 10 Hz costs **100 B/s per fish**, about 10× less, and creates no Instances.

Under NextGenerationReplication, which Server Authority forces on, physics and property data share one stream. Its ordering relative to remotes is not guaranteed.

`GetServerTimeNow` is monotonic and slews at most 0.6% from the local clock. Its absolute offset error is not documented.

### Cited Findings
**UnreliableRemoteEvent: the current official text (page `last_updated: 2026-11-02`)**
- It is "best used for ephemeral events… or for replicating continuously changing data". Messages "are not resent if they are lost and they do not wait for previously fired events". "Events with payloads larger than 1000 bytes are dropped", and Studio logs how many bytes over the limit an event was. The methods "encode and compress certain object types, such as buffers, which shrinks the payload size and can make it difficult to verify whether you are under the limit prior to firing the event" — [UnreliableRemoteEvent reference (.md)](https://create.roblox.com/docs/en-us/reference/engine/classes/UnreliableRemoteEvent.md)
- Delivery is not guaranteed "even if one of the above methods are called. This can occur due to packet loss or to maintain optimal engine performance." Order "is not guaranteed" to match `FireClient()`/`FireAllClients()` call order — [UnreliableRemoteEvent reference (.md)](https://create.roblox.com/docs/en-us/reference/engine/classes/UnreliableRemoteEvent.md)
- Rate limits apply "when sent from the client to the server with the FireServer() method": "approximately 500 requests per second, per client… shared among all remote events of the same type". The page does not say how unreliable events are prioritized against other traffic, and documents no server-to-client limit — [UnreliableRemoteEvent reference (.md)](https://create.roblox.com/docs/en-us/reference/engine/classes/UnreliableRemoteEvent.md)
- History: launched 2023-11-29 with a 900-byte limit. On 2025-03-12 the payload limit rose "to 1000 bytes on both Client and Server" — [Introducing UnreliableRemoteEvents](https://devforum.roblox.com/t/introducing-unreliableremoteevents/2724155)
- Community observations (no staff replies; 2025-09-26 to 2025-12-26): sustained high client send rates log `Player "Username" appears to be spamming unreliable events`. One developer reports the client "is treated as spamming above about 60 per second" while the docs say 500. This is unconfirmed — [DevForum: UnreliableRemoteEvent docs don't mention packets per second](https://devforum.roblox.com/t/unreliableremoteevent-documentation-doesn%E2%80%99t-mention-any-limit-to-packets-per-second/3959995)
- Per-call overhead (unofficial, 2023): about 9 B per remote event, +5 for client-to-server, plus a 1-byte type tag per argument. **May be outdated** — [Pyseph RemotePacketSizeCounter](https://github.com/Pyseph/RemotePacketSizeCounter/blob/main/src/init.luau)

**Buffer compression**
- Roblox staff (WheretIB, 2023-11-30): "Current compression method that's being used is Zstd." The announcement says: "A sufficiently large buffer will be compressed before sending", and recommends "grouping smaller buffers into larger buffers… to take maximum advantage of the compression". It advises keeping buffers sent over remotes "under 50 MB". On 2023-12-13: "Replication of the buffer type will receive updates to reduce data size even further". No threshold or compression level is given. **This is a 2023 source and may be outdated** — [Introducing Luau buffer type](https://devforum.roblox.com/t/introducing-luau-buffer-type-beta/2724894)
- Scripts can now compress explicitly: `EncodingService` offers Zstd at levels −7 to 22. (This comes from a search snippet of the API mirror; I did not fetch the page) — [EncodingService (robloxapi mirror)](https://robloxapi.github.io/ref/class/EncodingService.html)
- A July 2024 report found buffers above the stated unreliable limit could still be sent, which fits the limit applying after compression — [DevForum t/3048788](https://devforum.roblox.com/t/incorrect-size-of-data-being-sent-limit-specified-when-using-unreliableremoteevent/3048788/4)

**Reliable RemoteEvents and large payloads**
- No size limit is published for reliable RemoteEvents. Community answers describe an ordered queue in which each message waits for confirmation before the next is sent, and they recommend splitting large initial transfers into chunks. **Community and older posts** — [DevForum: Remote event data limit](https://devforum.roblox.com/t/remote-event-data-limit/1638382); [DevForum: Remote event limitations?](https://devforum.roblox.com/t/remote-event-limitations/3882204)
- Official guidance: client sends over the throttle are processed later, in order, not dropped. Order holds across different RemoteEvent instances. This was in the earlier notes, citing [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote).

**NextGenerationReplication (NGR) and Server Authority**
- Official (2026-11-02): NGR "enables an alternate replication system that alters and improves how properties are replicated under the hood"; "when `true`, you should not rely on the ordering of property replication and remote events" — [Workspace reference (.md)](https://create.roblox.com/docs/reference/engine/classes/Workspace.md)
- Roblox engineer Khanovich (2026-03-09) said that network receive rising with NPC count under NGR is intended. The system "unifies all Roblox Data and Physics Data into a single update stream". He called NGR "still in beta". The report's test cloned a rig every 2 s, and receive grew "rapidly" — [DevForum t/4186233](https://devforum.roblox.com/t/workspacenextgenerationreplication-will-make-network-recive-be-affected-by-npc-amounts/4186233)
- Khanovich (2026-07-09): the old Physics Sender throttled at about 50 KB/s, while NGR puts physics and property updates "on the same bandwidth limit (much higher than 50KB/s)". He added "I think physics replication jumps from 15Hz to 60Hz", about 4× the bandwidth. In a 12-player Server Authority shooter, receive ran "near 100 KB/s" with spikes above 200 — [DevForum t/4728153](https://devforum.roblox.com/t/4728153)
- Open NGR issues in 2026, seen only in search summaries:
  - May 2026: attributes go through one size-limited path, which engineers say exists "to fit data into one network packet" — [DevForum t/4647479](https://devforum.roblox.com/t/nextgenerationreplications-attribute-limits-punish-games-using-attributes-for-non-simulation-state/4647479)
  - Aug 2026: "a single server write to a client-owned object is delivered and applied many times", scaling with latency — [DevForum t/4779616](https://devforum.roblox.com/t/nextgenerationreplication-a-single-server-write-to-a-client-owned-object-is-delivered-and-applied-many-times/4779616)
  - CFrame rubberbanding — [DevForum t/4795364](https://devforum.roblox.com/t/workspacenextgenerationreplication-causes-rubberbands-when-manipulating-a-players-cframe/4795364)
- Engineer statement (2025-12-09): NGR "does a lot of extra CPU work on the Server", and "Server Performance with 20+ player games needs a lot of work!" — [DevForum t/4139321](https://devforum.roblox.com/t/4139321)

**Engine-replicated moving parts compared with custom streams (bytes)**
- MrChickenRocket's kinematic replicator (Dec 2022) runs at 20 Hz: "Each kinematic instance uses 0 bandwidth when idle, and up to ~1kb/s when moving." Note that it sends 7 f32 values per update over a RemoteEvent, not engine physics. **Older source; it gives no measurement method** — [MrChickenRocket gist](https://gist.github.com/MrChickenRocket/19d21c1786503b3c8a7b685368db64de)
- Earlier-report figures for the same comparison:
  - 2,000 server-moved MeshParts sent about 2,500 KB/s to clients (about 1.25 KB/s per part) — [DevForum t/4629258](https://devforum.roblox.com/t/the-definitive-tutorial-to-game-optimization-everything-you-need-to-know/4629258)
  - Humanoid NPCs moved with MoveTo cost about 110 KB/s at 200 NPCs and 160 KB/s at 500 — [DevForum t/4202236](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)
  - Astro Force cut 100 units from 35 to 10 KB/s using 10 Hz and 16-bit positions — [DevForum t/1202300](https://devforum.roblox.com/t/how-we-reduced-bandwidth-usage-by-60x-in-astro-force-roblox-rts/1202300)
- The Chrono project claims physics replicates at 20 Hz by default. It measures with `Stats.DataSendKbps + Stats.PhysicsSendKbps`, sampled every 0.1 s and averaged over 60 s. That method is reusable for an A/B test. Its own numbers have unclear units — [GitHub Parihsz/Chrono](https://github.com/Parihsz/Chrono)
- CPU on the engine side: the MicroProfiler tags `interpolateNetworkedAssemblies` (client) and `Dispatch Physics Senders and TouchSenders` (server) scale with the number of moving assemblies — [MicroProfiler tag table](https://create.roblox.com/docs/performance-optimization/microprofiler/tag-table)

**Time base**
- `Workspace:GetServerTimeNow()` "returns the client's best approximation of the current time on the server". It is "useful for creating synchronized experiences, as every client will get roughly the same results"; "It is monotonic; its value will never decrease"; "It moves at the same rate as the local clock to within 0.6%". It is "not suitable for things like timed rewards". For precision the docs point to `os.clock()`. No offset accuracy is stated — [Workspace reference (.md)](https://create.roblox.com/docs/reference/engine/classes/Workspace.md)
- Community estimates (Sept 2025, no staff) are "accurate down to a few milliseconds", with "a few milliseconds of variation across clients". These are unmeasured — [DevForum t/3926695](https://devforum.roblox.com/t/about-how-accurate-is-getservertimenow/3926695)

### Inferences
**Local Zstd test**
- **Method:** Python 3.14's standard-library `compression.zstd` (libzstd) compressed synthetic 950-byte packets: a 10-byte header (u16 seq + f64 time) followed by 94 records of 10 B each.
- **Results:**
  - Absolute u16 positions clustered within 200 studs of a player, ids sorted: 941 B (−1%).
  - Uniformly random records: **960 B (+1%)**.
  - Sorted id deltas with positions as offsets from a cell origin: 881 B (−7%).
  - 94 all-zero records: 19 B.
  - Levels 1, 3 and 9 gave identical results.
- **What it implies:** library benchmarks that resend identical data overstate compression. For live fish state, the 1,000-byte cap is effectively a raw-size cap. It is not Roblox's engine, whose level and threshold are unknown.
- **Packet rule:** keep the raw unreliable buffer at **≤ 950 B**, as the game already does. Never count on compression to fit more. If Roblox ever compresses an incompressible buffer without falling back to raw, a 990 B packet could cross 1,000.

**Server-to-client rate.** No documented limit exists, but unreliable sends can be dropped "to maintain optimal engine performance".
- Send **one coalesced buffer per player per tick**, two at most when the budget allows, rather than many small fires.
- At 20 Hz this is 20 calls/s per player, or 400 calls/s server-wide for 20 players, each about 9 B of overhead.
- Blink 0.18's one-remote-call-per-unreliable-fire (earlier notes) is the pattern to avoid for the fish stream.

**Bytes: engine parts compared with custom records**

| | Engine-replicated part | Custom tier-B record |
|---|---|---|
| Size per update | ~50 B (1 KB/s at 20 Hz) | 10 B |
| Cost per fish | about 1 KB/s at 20 Hz | 200 B/s at 20 Hz, 40 B/s at 4 Hz |
| 200 fish near one player | ~200 KB/s | 40 KB/s at 20 Hz, 8 KB/s at 4 Hz |
| Under NGR | Possibly 60 Hz, about 4× | Unchanged |
| Instances | One per fish | None, which also removes `interpolateNetworkedAssemblies` work on phones |

- **The ~1 KB/s figure is community data**, not a Roblox measurement.
- **Under NGR**, engine-replicated fish would also compete in the same prioritized stream as player sharks. Custom state keeps fish out of it.

**Ordering hazard.** Server Authority forces NGR on, and NGR drops ordering between property replication and remotes.
- **Never pair fish state with Instances or Attributes.** Keep join records, alive-mask events and the unreliable stream all on remotes, referring to schools and fish only by numeric id.
- Reliable RemoteEvents remain ordered among themselves, so a join record sent before an alive-mask event arrives first, provided both travel over reliable RemoteEvents.

**Join payload (~33 KB).** A reliable queue that blocks in order means a single 33 KB event on a 300 ms link with 2–5% loss delays every reliable event behind it, bites and eats included, until it is fully delivered.
- Split it into ≤ 4–8 KB chunks.
- Send the schools nearest the spawn first (see question 4).

**Time sync.**
- **Slew rate:** the 0.6% rate bound means `GetServerTimeNow` corrects at most about 6 ms per second of wall time. Calm-school fish evaluated from it never jump or run backwards. A 100 ms offset error, though, would take about 17 s to slew out.
- **Bites:** the server rewinds within a capped window, so a few-ms clock error is negligible beside 150–300 ms round trips. An offset in the tens of ms would show as calm fish drawn slightly "ahead" or "behind" the server's evaluation, still inside bite tolerance.
- **Check:** compare each unreliable packet's f64 server time with `GetServerTimeNow()` on receipt. The minimum of (receipt − sent) over a window estimates one-way latency plus clock offset.

### Gaps
- Roblox does not document:
  - the Zstd threshold, level or raw fallback for remotes
  - per-call wire overhead in 2026
  - server-to-client unreliable rate or byte limits
  - how unreliable traffic is prioritized against reliable, property and physics data under NGR
- No 2025–2026 official per-client downstream budget for mobile exists. Only the engineer's "much higher than 50KB/s" is on record.
- I found no clean measurement of bytes per anchored-part CFrame update under legacy replication or NGR. The ~1 KB/s per moving part figure comes from community tools. A Stats-service A/B test in the game's own place is needed.
- `GetServerTimeNow` offset accuracy, sync interval and behaviour after a latency spike are undocumented. Community claims of "a few ms" are unmeasured.
- The NGR attribute-limit and duplicate-write threads were read only through search summaries.

## 2. Interest management and prioritization: priority accumulators, relevancy sets and hysteresis, distance-tiered rates, per-player byte budgets, sharing one encoded buffer across players

### Takeaway
Every large-scale system converges on the same design:
1. A **spatial index** (grid cells or "chunks").
2. **Relevance per cell rather than per entity**.
3. A **priority that accumulates** each tick for anything not yet sent.
4. **Packets filled in priority order up to a byte budget** that can change at runtime, with skipped items carried over.
5. **Expensive work done once and shared** across connections.

Tribes (1998) set a per-client rate and size (10 packets/s × 200 B ≈ 2 KB/s for a 28.8k modem). Gaffer's accumulator resets only what was sent. Unreal Iris accumulates priority across ticks, with a sphere falloff (inner 10 m at priority 1.0, outer 50 m at 0.2, beyond that 0.1). Unity scores importance per chunk, not per entity. The Replication Graph shares per-cell lists across Fortnite's 100 connections and ~50,000 actors.

### Cited Findings
**Priority accumulator (Glenn Fiedler, *State Synchronization*, 2015-01-05; older but foundational)**
- Each frame, every object gets a priority:
  - player cube: 1,000,000
  - cubes interacting with the player: 100
  - cubes at rest: 1
- The priority is added to a per-object accumulator that persists between frames. Objects are sorted largest first, and "the first n objects in this sorted list are the objects you should send that frame".
- Packet filling:
  - The budget is the bandwidth target minus the measured header and preamble size, computed conservatively.
  - An update that doesn't fit is skipped and the next one is tried.
  - Only the objects that were sent are reset: "reset the priority accumulator to zero for objects that fit".
  - The bandwidth target "can be changed at runtime", lowered under congestion and raised again afterwards.
  - Recently at-rest objects get a temporary priority boost until an ack confirms that their final position arrived.
- The example limit is 256 kbit/s, at 60 Hz, with at most 64 state updates per packet and 901 cubes.

  — [Gaffer On Games: State Synchronization](https://gafferongames.com/post/state_synchronization/)

**The Tribes networking model (Frohnmayer & Gift; Starsiege TRIBES, Dec 1998; up to 128 players; foundational)**
- **Per-client byte budget:** "each Stream manager has a packet update rate and size… set by the remote host's Stream manager and represent the amount of data it's capable of receiving." A 28.8 modem client "could set a rate of 10 packets per second with a size of 200 to produce about 2K of data per second". "The client may change these parameters on the fly in response to changes in line quality", and "the server imposes a maximum bandwidth per client".
- **Stream priority:** the Move, Event and Ghost managers fill each packet in a fixed order, which "forms a fixed priority among them".
- **Ghost update list:** it includes every object with a status change or a nonzero State Mask, "ordered first by status change, then by object priority". It is written "until the packet is filled".
- **Scoping (relevance):** objects "potentially visible to a client" are found through a spatial database. An object in scope then computes its own priority from "current ghost state mask, distance from the scoping object, projected radius… relative velocity, animation state and interest modifiers". Objects entering scope are created on the client as ghosts and deleted when they leave scope. "Ghost always" objects are always in scope.
- **Overhead:** the sliding-window ack protocol costs "an average overhead of 3 bytes per packet".

  — [The TRIBES Engine Networking Model (PDF)](https://www.gamedevs.org/uploads/tribes-networking-model.pdf)

**Unreal Iris (UE5; prioritization is labelled Experimental)**
- Priority "0.0 up to, but not including 1.0: Object is not considered for replication this frame". "Replication priority accumulates across network ticks until an object is replicated and its priority is reset". Prioritization runs "with batches of objects to encourage minimal code and data cache misses".
- Sphere prioritizer defaults: `InnerRadius = 1000.0`, `OuterRadius = 5000.0` (Unreal units, so 10 m and 50 m), `InnerPriority = 1.0`, `OuterPriority = 0.2`, `OutsidePriority = 0.1`. Priority between the spheres "falls off with the squared distance". There is also an owner-boost variant and an object-count limiter (`MaxObjectCount = 2`).

  — [Iris prioritization](https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-prioritization-in-unreal-engine)
- Iris does its expensive operations once and shares the results across connections. Each object type has one shared replication protocol, and serialization happens after objects are scheduled and sorted by priority. **This comes from a search summary of the page** — [Components of Iris](https://dev.epicgames.com/documentation/en-us/unreal-engine/components-of-iris-in-unreal-engine)

**Unreal Replication Graph (Fortnite)**
- Fortnite Battle Royale "starts each game with 100 connected players and about 50,000 replicated Actors". Checking each actor against every connection bottlenecks server CPU.
- Graph nodes are persistent, so data "can be stored across multiple frames and shared between client connections".
- Spatial grid: actors go into every cell from which they could be seen or heard, and each client receives the precomputed list for its cell.
- Dormant actors need no updates until they change. Always-relevant actors get their own lists.

  — [Replication Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/replication-graph-in-unreal-engine)

**Unity Netcode for Entities (1.4 docs)**
- The server "sends a single packet with snapshot data of customizable size on every network tick" and "fills the packet with the entities of the highest importance". Base importance per ghost type is "scale[d] by age", so skipped entities rise.
- "Netcode calculates importance only per chunk, not per entity". `GhostDistanceImportance.Scale` groups entities into tiles; the sample uses `TileBorderWidth = (1,1,1)`.
- `MaxSendRate` caps the resend interval per prefab type; for example, 10 means at most every tenth snapshot. `NetworkStreamSnapshotTargetSize` stops serialization once the byte size is exceeded.
- Limits apply *after* a chunk is added. With `MaxSendEntities = 100` and two chunks of 99, it sends 198.
- An irrelevant ghost is destroyed on the client, so gameplay death should use a separate state such as `IsDead`.

  — [Unity Netcode optimizations](https://docs.unity3d.com/Packages/com.unity.netcode@1.4/manual/optimizations.html)

**Halo: Reach (GDC 2011, Aldridge; secondary summaries only)**
- The team traced its design to the Tribes model. Packets are filled in priority order. The player's own grenades were given higher priority than threat alone would justify. Most of the reported >80% bandwidth cut from Halo 3 came from design changes. **These come from a secondary write-up, which I saw only as a search summary** — [Edgegap: Halo Reach deep dive](https://edgegap.com/blog/game-backend-deep-dive-halo-reach-netcode-host-migration)

**Roblox engine precedent**
- NGR "each player will receive the higher priority updates more frequently" (Khanovich, 2025-12-09) — [DevForum t/4139321](https://devforum.roblox.com/t/4139321)
- BlinkBlox adds a per-player outbound byte budget in which only `Priority: Low` events and streams may be held back — [GitHub XopoIII/BlinkBlox](https://github.com/XopoIII/BlinkBlox)

### Inferences
**Accumulate per (player, cell), not per (player, fish).**
- Unity scores per chunk and the Replication Graph builds per-cell lists. Both keep server cost at O(players × nearby cells) instead of O(players × fish).
- Example: 20 players × ~25 cells is about 500 accumulator updates per tick. Per-fish accumulators would be 20 × 5,200 = 104,000, or 20 × ~600 tier-B fish = 12,000, per tick.
- A tier-A school costs nothing per tick. Only cells that hold tier-B fish, hunters or other sharks enter the accumulator.

**Encode once per cell, at the highest rate any player needs, and let each player sample it.**
- If a cell is near any player, encode it at 20 Hz. Players for whom it is far simply copy the latest encoding when their accumulator selects it, for example every ~5th tick.
- Encoding cost is then independent of player count, as in Iris's "once and shared". Per-player work becomes priority sorting plus `buffer.copy` calls.
- Keep cells small enough that one cell's block (3 B header + n × 10 B) is ≤ ~300–400 B. Then whole-cell packing never strands more than a third of a 950 B packet. This is Unity's "limits apply after a chunk" overshoot in reverse.

**Priority formula (mixing Tribes, Iris and Fiedler).** `priority = tierBase × distanceFalloff + boosts`. The accumulator adds it each tick and resets to 0 when the cell is sent.

| Part | Proposed values |
|---|---|
| Inner radius | ~60 studs (bite range plus a boost), weight 1.0 |
| Outer radius | ~200 studs (the fog limit), weight 0.2 |
| Outside interest | 0, not sent |
| Boost: fish this player is chasing, or inside its mouth cone | Large boost |
| Boost: cells whose fish just changed tier (calm to fleeing) | Large boost, like Tribes' "status change first" |
| Boost: hunters targeting this player | Large boost |

- **Resulting rates:** with a 20 Hz tick, a cell scoring 1.0 every tick is sent every tick, and a 0.2 cell about every 5th tick (4 Hz). That matches the planned 10–20 Hz near and 2–5 Hz far without a separate rate table. Iris and Unity both use the same accumulate-then-threshold idea.

**Per-player budget.** Each player gets a byte budget per tick, like Tribes' rate × size and Fiedler's runtime target.
- **Default:** 20 Hz × 800 B = 16 KB/s.
- **Range:** lower it to 10 Hz × 600 B = 6 KB/s when loss or data ping climbs (sequence gaps, receive jitter), and raise it to the 950 B cap (19 KB/s) when the link is clean.
- **Per player:** the client reports its loss rate. Tribes lets the client set rate and size, and the server caps them.
- **Ceiling:** 32 KiB/s is about 34 packets/s × 950 B. Over that, send two packets per tick only for clean links.

**Worked per-player estimate (my arithmetic, 20 Hz tick):**

| Traffic | Calculation | Bytes/s |
|---|---|---|
| 50 tier-B fish near | 50 × 10 B × 20 Hz | 10,000 |
| 150 tier-B fish far | 150 × 10 B × 4 Hz | 6,000 |
| 10 hunters | 10 × 10 B × 20 Hz | 2,000 |
| 19 other sharks | 19 × ~12 B × 20 Hz | 4,560 |
| Headers | 20 × (10 B + ~9 B overhead) | ~400 |
| **Total** | | **~23 KB/s** |

- This sits above the typical band, so the accumulator's budget is what keeps a crowded feeding frenzy inside 16–20 KB/s by degrading far cells first.

**Hysteresis.**
- Relevance: enter at r ≤ R and leave at r > R + h. With R about 200 studs, h should cover at least one far-tier interval of motion. At 4 Hz and 30 studs/s for a boosting shark, that is ~8 studs, so 20–40 studs is ample.
- Cell membership: a fish keeps its old cell until it is a border width past the edge. This is presumably what Unity's `TileBorderWidth` does. (I infer this from the field name; the page does not explain it.)
- Without hysteresis, a fish swimming along a cell boundary would flip between two cells' encodings, and clients would see id churn.

**Distance tiers also govern client CPU on iPhones (interpreted Luau).** Decoding 200 records × 20 Hz = 4,000 record decodes/s. That should be measured on device; see the gaps.

### Gaps
- I could not open Valve's Source networking wiki (HTTP 403) or the UCL Halo: Reach notes, which gave only an index page. Fortnite's GDC Replication Graph talk numbers, such as cell size and per-connection CPU, were not found beyond the Unreal doc.
- No source gives recommended hysteresis widths. The 20–40 stud figure in the earlier report is community practice, and Unity's `TileBorderWidth` semantics are not explained on the page.
- No Roblox source measures the server CPU of per-player custom encoding against shared encoding. The O() comparison above is my reasoning.
- How Iris shares serialization across connections with different filtering was not documented in what I read.

## 3. Compression: position and rotation quantization, deltas against acknowledged baselines versus absolute values, bit-packing in Luau buffers, measured savings, and the status of networking libraries in late 2026

### Takeaway
- **Already good:** the game's 10-byte record (u16 id, 3 × u16 at 1/8 stud, u8 yaw, u8 pitch) is close to the Gaffer/Tribes sweet spot for orientation-poor entities.
- **Positions:** coordinates relative to the cell plus `buffer.writebits` can shrink a record to ~7 B (−30%), at an unmeasured interpreter cost on iPhone.
- **Rotation:** smallest-three quaternions (29 bits at 9 bits per component) only pay off when roll matters.
- **Deltas against acknowledged baselines** fit poorly. They are per-player by construction, which breaks encode-once, and need an ack channel. Swimming fish change every tick, and on 150–300 ms links the baseline is 3–6 ticks old.
- **Libraries (Nov 2026):**
  - Blink: stable is still **0.18.9**, and 1.0 is in pre-release (pre.10, 19 Sep) with no quantized types announced.
  - Zap: **0.6.29** (23 Jun 2026), with bit-packing and ordered unreliable events.
  - BlinkBlox: has quantized floats, `CFrame<quat>` in 7 B, unreliable batching and outbound budgets, but almost no adoption (4 stars).

### Cited Findings
**Quantization numbers (Fiedler)**
- *Snapshot Compression* (2015-01-04): position at "512 values per meter" over a bounded volume uses 18 + 18 + 14 bits. Orientation uses smallest-three at 9 bits per component, 29 bits in all. Each cube drops to 80 bits (10 B). Deltas against "the most recent snapshot the receiver has acknowledged" (about one RTT old) cost one bit per unchanged object. A resting scene costs "about 15 kbps", mostly header — [Gaffer On Games: Snapshot Compression](https://gafferongames.com/post/snapshot_compression/)
- *State Synchronization* (2015-01-05): when the client also simulates, precision rises to "4096 position values per-meter, up from 512" and smallest-three to 15 bits per component, up from 9. The delta base is "a 5-bit offset relative to the latest acked packet". At 60 Hz that covers a base about 0.5 s old, and older bases fall back to absolute encoding — [Gaffer On Games: State Synchronization](https://gafferongames.com/post/state_synchronization/)

**Bit-packing precedent (Tribes)**
- A bit stream class provides bit-level reads and writes for "a single bit, variable length integers, variable length normalized floats, and Huffman compressed strings"; "virtually all data is transmitted using the smallest number of bits possible". Each object's State Mask lets it send partial updates, for example "1 bit" for a damage flag and 2 bits for state — [Tribes Networking Model (PDF)](https://www.gamedevs.org/uploads/tribes-networking-model.pdf)

**Luau buffers**
- The `buffer` library includes `readbits(b, bitOffset, bitCount)` and `writebits(b, bitOffset, bitCount, value)` beside the byte-aligned u8/i16/u32/f32/f64 accessors and `buffer.copy(target, targetOffset, source, sourceOffset?, count?)`. It has no f16 accessor. The fetched page did not show the maximum `bitCount` — [buffer library reference](https://create.roblox.com/docs/reference/engine/libraries/buffer)

**Library status as of late 2026**
- **Blink**
  - The latest stable release is **v0.18.9 (19 Sep 2026)**, which fixes NaN scalars and vectors bypassing range checks.
  - The 1.0 line is in pre-release, from **v1.0.0-pre.4 (9 Feb) to pre.10 (19 Sep)**:
    - pre.6 added an `integer` type behind a Luau FFlag
    - pre.8 "Removed stale `*_library` options and the `stable` and `bitpack` attributes"
    - pre.9 disabled write validations in the `release` profile and fixed "malformed outgoing buffers"
    - pre.10 added `@profile(...)` gating
  - No release note mentions quantized numerals or unreliable size checks.

  — [Blink releases](https://github.com/1Axen/blink/releases)
- **Zap**
  - Latest is v0.6.29 (2026-06-23), which allows requiring Zap in edit mode.
  - v0.6.24 (2025-07-11) "Added bitpacking", and v0.6.25 fixed "a bitpacking mismatch".
  - v0.6.20 added "ordered unreliable events" and fixed buffer length checks with `write_checks`.
  - v0.6.28 (2025-12-13) made `Reliable` the default event type.
  - No quantized or fixed-point types appear in the release notes.

  — [Zap releases](https://github.com/red-blox/zap/releases). The releases page omits years; the years come from the earlier notes' reading of the [repo](https://github.com/red-blox/zap)
- **BlinkBlox**
  - An MIT-licensed fork of Blink from v0.18.8. Its benchmark section names 0.42.0 (2026-09-28) and links a "What's new in 1.0" page.
  - Quantized float `f32<0.01>(-1..1)` takes 1 byte. `CFrame<quat>` takes 7 bytes. `vector<f24>` takes 9 B against 12. It adds `u24`/`i24`/`f24`.
  - Booleans, optional flags and tags share a bitfield, and `boolean[]` packs 8 per byte.
  - `BatchUnreliable` gathers a frame's unreliable events into one call. Clients send at most 60 times per second. An unreliable event that cannot fit is rejected at compile time.
  - Packet size and events per packet are capped before parsing, with an inbound byte budget per player.
  - Self-reported benchmark (LuneBlox, i7-13700K, 1,000 client-to-server events per frame, median of 3 runs): 100 entities took 12.1 ms to send and 3.6 ms to decode, in **602 bytes**.
  - Adoption: 4 stars, 0 forks, 743 commits.

  — [GitHub XopoIII/BlinkBlox](https://github.com/XopoIII/BlinkBlox)
- **ByteNet:** no commits since 2025-08-01, no release since v0.4.3, and an open crash issue (#34). This is from the earlier notes and I did not re-check it — [ffrostfall/ByteNet](https://github.com/ffrostfall/ByteNet); [ByteNet #34](https://github.com/ffrostfall/ByteNet/issues/34)
- **Blink benchmark caveat:** Blink's own benchmark (last updated 2025-04-30) fires "1000 times per frame with the same data every frame". That repetition flatters engine compression — [Blink benchmarks](https://github.com/1Axen/blink/blob/main/benchmark/Benchmarks.md)

### Inferences
**Angles: what one byte buys (my arithmetic).**
- A u8 yaw is 360/256 = **1.41° per step**. A u8 pitch over ±90° is **0.70° per step**.
- Over a 4-stud fish, a 1.41° error moves the tail tip by ~0.05 stud. At 50+ studs it is invisible. That justifies keeping 2 bytes of orientation.
- Roll can be derived on the client from turn rate, as the swimming body already bends the spine.
- Smallest-three (29 bits, about 4 B) or BlinkBlox's 7-byte `CFrame<quat>` only pays for player sharks during the boost roll. A u8 roll would cost 1 B.

**Position: precision per byte (my arithmetic).**
- 3 × u16 at 1/8 stud covers 8,192 studs at 0.125-stud steps, 48 bits.
- Coordinates relative to a 256-stud cell need 2,048 steps, 11 bits per axis, 33 bits.
- Candidate tier-B record layouts:

| Layout | Fields | Bytes |
|---|---|---|
| Current | u16 id + 3 × u16 + u8 yaw + u8 pitch | 10 |
| Byte-aligned | u8 index within the cell (≤ 256 slots) + 3 × u16 relative to the cell, at 1/8 stud if cells ≤ 8,192 studs + u8 + u8 | 9 |
| Bit-packed with `writebits` | 7-bit index within the cell + 3 × 11-bit position + 8-bit yaw + 7-bit pitch = 55 bits | 7 (padded) |

- **Saving:** the bit-packed layout is −30%, so 94 → ~130 records per 950 B packet. That is +38% fish per packet, or the same fish for ~6 KB/s less in the worked example.
- **Cost:** each `readbits` call is a builtin call in the interpreter on iPhone. Benchmark 4,000 records/s of `readbits` against `readu16`/`readu8` decoding on a low-end iPhone before adopting it.

**Velocity for Hermite (see question 5).**
- A u8 speed (0–63.75 studs/s in 0.25 steps) plus the existing yaw and pitch gives a full velocity vector for 1 extra byte.
- Sending 3 × i16 velocity instead would cost 6 B.

**Deltas against acknowledged baselines: skip them for the fish stream.**
- **No sharing:** each player acknowledges different packets, so a delta is per-player and cannot be encoded once per cell.
- **Uplink:** it needs a client-to-server ack stream, which uses the shared ~500/s budget and the uplink.
- **Little to compress:** at 20 Hz and 300 ms RTT the base is ≥ 6 ticks old. A fish at 10 studs/s has then moved ~3 studs, about 24 steps at 1/8 stud, so the delta needs ~6 bits per axis plus a flag. That saves ~40% on position only when nothing is lost.
- **Where it shines:** only on mostly static scenes (Gaffer's "1 bit per unchanged object"). Calm schools are already sent at 0 B/s, because they are evaluated from time.

**Dead reckoning: a cheaper "delta" that still encodes once.**
- Evaluate on the server exactly what clients will extrapolate for each tier-B fish (last sent position + velocity × dt).
- Mark the fish dirty only when the prediction error exceeds a threshold, for example 0.5 stud near and 2 studs far.
- This is Tribes' State Mask idea using shared state, not per-player state. It is still encoded once per cell, and lost packets are self-healing because the next dirty update supersedes them, which is Tribes' "most recent state".
- The saving depends on how smooth fleeing paths are. Measure it in `tools/eat_playtest.py` runs.

**Library choice is unchanged by late-2026 status.**
- Keep the hand-written per-tick stream.
- Keep Blink 0.18.9 for typed low-rate events behind the guard.
- Re-evaluate when Blink 1.0 goes stable. It has had seven pre-releases in 2026 and still announces no quantized types.
- If quantized event fields matter sooner, BlinkBlox's syntax is the reference, but its adoption is minimal.

**Local Zstd test (repeated from question 1):** sorted id deltas and cell-relative offsets saved 7% under Zstd, against 1% for absolute values. Cell-relative encoding therefore also helps whatever compression the engine applies.

### Gaps
- No measured Luau cost of `buffer.readbits`/`writebits` against byte-aligned reads, on device or in Lune, was found. Nor was the maximum `bitCount`.
- No source reports Roblox-specific measured byte savings from bit-packing quantized NPC state on live servers. Self-reported library benchmarks use repetitive data.
- I found no current Blink 1.0 roadmap date or confirmation that quantized numerals (#104) are still planned. The release notes are silent.
- I did not fetch BlinkBlox's "What's new in 1.0" page, so whether BlinkBlox 1.0 has shipped and when is unconfirmed.

## 4. Sending parameters instead of state: seeded deterministic entities, event-driven state changes, join payload size, streaming school records by relevance instead of all at join, and how other games handle late joiners

### Takeaway
The game's calm-school design follows the old Tribes "datablock" pattern: send static parameters once and refer to them by id. It also sidesteps the late-join problem that sinks deterministic lockstep games like Factorio.
- **No history:** a closed-form f(seed, params, t) needs no replay, so a late joiner costs O(records) and no catch-up.
- **Join payload:** the remaining risk is the size and ordering of the ~33 KB reliable payload on a 300 ms lossy link. Send it nearest-first in chunks, tag records and mask events with per-school versions, and coalesce alive-mask changes into one buffer per tick.
- **Relevance:** Unity and Tribes both treat leaving relevance as destroying the ghost on the client. Keep "out of interest" separate from "eaten".

### Cited Findings
**Tribes datablocks and ghost scoping**
- Static attribute data ("Datablocks") is "normally only transmitted to the client once at connect time". A ghosted object "sends only its datablock's ID along with other dynamic data… This results in huge savings in bandwidth". Datablocks are sent "when the simulation is effectively stopped, more bandwidth is available".
- Objects "come in and out of scope". Entering scope creates the ghost and leaving deletes it. Status changes are written before ordinary updates.

  — [Tribes Networking Model (PDF)](https://www.gamedevs.org/uploads/tribes-networking-model.pdf)
- For loss handling, Tribes resends a state bit after loss only if "no subsequently-sent packet contained the same state bit for that object… Since we guarantee only the latest state". This is the "most recent state" class, distinct from guaranteed events — [Tribes Networking Model (PDF)](https://www.gamedevs.org/uploads/tribes-networking-model.pdf)

**Factorio (deterministic lockstep), the counter-example**
- On join, the server saves the map at a tick and sends it while streaming later inputs. The download is limited by the slower connection, and the joiner simulates at the same speed as the server, so it struggles to catch up — [Alt-F4 #41 (2021-07-09)](https://alt-f4.blog/ALTF4-41/)
- Factorio 2.0 added "auto-pause when a player is joining" because of this pain point — [Friday Facts #415 (via devtrackers)](https://devtrackers.gg/factorio/p/3f33c62d-friday-facts-415-fix-improve-optimize)
- Developers have said full client-server state sync is impractical for Factorio's map sizes, hence determinism — [FFF #46 forum thread](https://forums.factorio.com/viewtopic.php?p=43018). **These are older and community-summarised; the details may have changed.**

**Unity relevancy and Replication Graph dormancy**
- When a ghost becomes irrelevant, "that client will be notified that this entity has been destroyed". Gameplay death should use a separate component such as `IsDead` — [Unity Netcode optimizations](https://docs.unity3d.com/Packages/com.unity.netcode@1.4/manual/optimizations.html)
- Dormant actors (a placed tree) need no updates until something changes — [Replication Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/replication-graph-in-unreal-engine)

**Roblox reliable payloads**
- No published size limit applies. The reliable queue is ordered, and chunking large initial transfers is the common advice (community) — [DevForum t/1638382](https://devforum.roblox.com/t/remote-event-data-limit/1638382)
- Buffers over remotes should stay "under 50 MB" (2023) — [Luau buffer announcement](https://devforum.roblox.com/t/introducing-luau-buffer-type-beta/2724894)

### Inferences
**Late joiners are cheap here because the stream carries parameters, not history.**
- Factorio must ship the whole state and then replay inputs. A calm school needs only its 42-byte record and the current server time.
- At 16 KB/s, 33 KB is ~2 s of one player's budget, delivered once. That is roughly 1/10 of a minute of the tier-B stream.
- **Bandwidth is not the problem with join size.** Head-of-line blocking on the ordered reliable queue is.

**Stream school records by relevance at join:**
1. **First chunk:** schools within ~2 × the interest radius of the spawn, for example within 400 studs. With 790 schools over the ocean, that is probably tens of schools, a few KB.
2. **Then:** the rest in ~4–8 KB chunks, nearest first, at a background rate such as 4 KB/s, so the full set lands in ~8 s without starving bite and eat events.
3. **Alternative:** never send far schools at all, and send each school when the player's interest first reaches it, Tribes-style scoping. That trades join bytes for a small reliable burst whenever a player swims into new water.
   - The client would draw a school only once it holds its record.
   - Bites on unseen schools are impossible anyway, because the server validates against its own evaluation.

**Version every school.**
- Put a u8 or u16 version in each 42-byte record and in each alive-mask event.
- The client ignores a mask whose version is ≤ the one it holds.
- This makes join chunks, relevance-streamed records and mask events commutative. It matters if any of them ever moves to the unreliable channel. On reliable RemoteEvents alone, order is already guaranteed.

**Coalesce alive-mask events.**
- Gather every school whose mask changed during a tick into one reliable buffer: (u16 school id, u8 version, mask bytes) per entry.
- Per-call overhead (~9 B) then drops from once per eat to once per tick.
- Example: 20 sharks eating 1 fish/s is ~20 entries/s × ~5 B ≈ 100 B/s per client. That is negligible, so sending it to everyone, not only to interested players, is fine.

**Send respawn as a parameter.**
- When a fish is eaten, include its respawn server time in the same event: (school, slot, respawnAt). The client then flips the bit back itself when `GetServerTimeNow() ≥ respawnAt`.
- This halves alive-mask traffic and makes respawns land on the same frame for every client. It extends "parameters, not state" to the alive mask.

**Keep "irrelevant" separate from "eaten."** A school leaving a player's interest should stop drawing its fish, not clear their alive bits. This is Unity's `IsDead` warning, and it keeps a stale mask from showing eaten fish when the player returns.

**Tier handoff (A to B).** When a calm fish starts fleeing:
- The server's first tier-B record should start exactly at the closed-form position at the handoff time.
- The same reliable or unreliable message should mark the slot as "detached" from the school.
- The client then switches sources without a visible correction, because both sides evaluate the same f(seed, t) at the handoff.

### Gaps
- No Roblox source gives a reliable-RemoteEvent size limit, the per-message overhead for large buffers, or how large reliable messages fragment and retransmit over a lossy link.
- I found no Roblox experience documenting its join-time NPC payload sizes, such as KB at join or seconds to first fish.
- No primary source covers how MMO-style games (for example procedural-seed games such as No Man's Sky) stream seeded content to late joiners. I did not search for them, given the call budget.

## 5. Client-side smoothing of NPCs at 150–300 ms with jitter and loss: interpolation delay, Hermite versus linear, extrapolation limits, time-sync accuracy of `GetServerTimeNow`, hiding corrections

### Takeaway
**Buffer size:** buffer enough to survive two consecutive losses: about 3 send intervals plus a margin for jitter.
- On Roblox's "Bad Connection (3G)" preset (70–90 ms jitter), a 20 Hz near tier needs about 150 + 90 ≈ 240 ms of delay.
- A 4 Hz far tier would need ~750 ms+. So far cells should either share the near playback clock and extrapolate briefly, using velocity, or blend their timeline when a fish moves to the near tier.

**Interpolation:**
- **Hermite with velocity** removes the artifacts linear interpolation shows at ~10 Hz.
- Extrapolation over ~200 ms produced visible errors in Gaffer's tests.

**Corrections:** hide them with Fiedler's decaying error offsets, using a per-frame factor of 0.95 for small errors and 0.85 for large ones. Snap beyond a threshold.

**Clock:** `GetServerTimeNow` is monotonic and slews at most 0.6%. Its absolute accuracy is undocumented, so measure it.

### Cited Findings
**Interpolation buffer (Fiedler, *Snapshot Interpolation*, 2014-11-30; foundational)**
- "Buffer enough snapshots to survive two consecutive lost packets". At 2–5% loss, the best delay was 3× the send interval.
  - 10 pps → 300 ms plus 1–2 frames (the videos used 350 ms)
  - 30 pps → ~150 ms
  - 60 pps → ~85 ms
- Hermite interpolation (which also sends linear velocity) removes the artifacts linear interpolation shows at 10 pps.
- Extrapolating 200 ms reduced delay to 150 ms but caused visible errors.
- A lost snapshot should be skipped, not waited for.

  — [Gaffer On Games: Snapshot Interpolation](https://gafferongames.com/post/snapshot_interpolation/)

**Jitter buffer and visual smoothing (Fiedler, *State Synchronization*, 2015-01-05)**
- The jitter buffer holds packets ~4–5 frames at 60 Hz (~67–83 ms) and then delivers them by sequence number, evenly spaced.
- Rendering uses the simulated position plus a position error offset, which decays per frame. 0.9 is the example factor, and it is cleared to zero when tiny to avoid denormals.
- A single factor "was unsatisfactory". Instead:
  - Position uses 0.95 for errors ≤ 25 cm and 0.85 for errors ≥ 1 m, blended linearly between.
  - Orientation is slerped toward identity, with the factor blended on the dot product over 0.1–0.5.
  - On each update, the new error is chosen so the visual position doesn't jump.
- When the network stops delivering, for example for ~¼ s, "pops can and will occur".

  — [Gaffer On Games: State Synchronization](https://gafferongames.com/post/state_synchronization/)

**Tribes**
- The simulation advances in 32 ms ticks. To render between ticks, "ghost objects maintain backwards interpolation information which is used to 'tween' frames".
- For non-controlled ghosts such as items, the client simulates locally. On a server update "it interpolates its current position smoothly to the server's updated position and continues from there".

  — [Tribes Networking Model (PDF)](https://www.gamedevs.org/uploads/tribes-networking-model.pdf)

**Unreal character smoothing**
- `NetworkSimulatedSmoothLocationTime` is how long to "smoothly interpolate from the old pawn position on the client to the corrected one sent by the server" (clamped 0–1 s). `NetworkMaxSmoothUpdateDistance` and `NetworkNoSmoothUpdateDistance` decide whether a correction is smoothed or snapped. I did not retrieve the defaults — [UCharacterMovementComponent API (5.4)](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/GameFramework/UCharacterMovementComponent/NetworkSimulated-?application_version=5.4)

**Roblox community practice**
- MrChickenRocket's replicator uses exponential smoothing (`smoothfactor` 0.99) toward the latest position. He calls it smoothing "versus true interpolation". **This is a 2022 source** — [MrChickenRocket gist](https://gist.github.com/MrChickenRocket/19d21c1786503b3c8a7b685368db64de)

**Roblox test conditions**
- The Network Simulator's "Bad Connection (3G)" preset uses 150 ms latency with 70 ms jitter inbound and 180 ms with 90 ms jitter outbound. Packet loss is capped at 0.5% and bandwidth is not limited. It has been generally available since 2026-10-16. **This is from the earlier report** — [Network Simulator docs](https://create.roblox.com/docs/studio/network-simulator)

**Clock**
- `GetServerTimeNow`: "best approximation", "monotonic", rate "within 0.6%" of the local clock — [Workspace reference (.md)](https://create.roblox.com/docs/reference/engine/classes/Workspace.md)

### Inferences
**Delay per tier on the 3G preset (my arithmetic, using Fiedler's 3-interval rule plus a jitter margin):**

| Send rate | Interval | 3 intervals | + ~90 ms jitter |
|---|---|---|---|
| 20 Hz | 50 ms | 150 ms | **~240 ms** |
| 10 Hz | 100 ms | 300 ms | **~390 ms** |
| 4 Hz | 250 ms | 750 ms | **~840 ms** |

- The planned 150–350 ms window fits only the near tier at 20 Hz, and 10 Hz only on clean links.
- Tier-B fish are not hit-critical on the client, since the server rewinds, so a ~250 ms delay is acceptable. Hunters near the player may warrant the 20 Hz tier.

**Far cells: one playback clock, short extrapolation, blend on promotion.**
- Rendering far fish ~840 ms in the past and near fish ~240 ms in the past would make a fish that crosses tiers jump about 600 ms along its path.
- Better: render everything at `t_render = GetServerTimeNow() − D_near`.
- For far fish whose newest sample is older than t_render, extrapolate with Hermite and the sent velocity, capped at about one far interval (250 ms) plus margin. Past the cap, hold or fade out.
- Errors at 100–200 studs, inside the fog, are hard to see. When a far fish is promoted, Fiedler's error offset absorbs the correction.

**Hermite needs velocity.**
- **Option 1:** reconstruct it from yaw, pitch and a u8 speed (+1 B per record). Fish swim roughly along their heading, which is one-byte velocity for free.
- **Option 2:** finite differences between consecutive samples (Catmull-Rom style). This costs 0 B, but needs 3–4 samples and lags turns.
- For fleeing fish that turn sharply, the sent speed is worth 1 B.

**Adaptive delay instead of fixed.**
- Track inter-arrival jitter per stream: the difference between the packet's f64 server time and `GetServerTimeNow()` on receipt.
- Set D = k × interval + p95 jitter, with k = 2–3.
- Move D slowly by time-scaling playback (for example ±5%) rather than jumping it. That mirrors how `GetServerTimeNow` itself slews ≤ 0.6%.
- On clean Wi-Fi this cuts D to ~120 ms. On 3G it grows to ~250 ms.

**Hiding corrections, with values for 60 fps phones:**
- **Error offset:** on a correction, add `errorOffset += oldRendered − newRendered` and decay it by 0.95 per frame (≤ 0.25 stud) to 0.85 per frame (≥ 1 stud). These are Fiedler's metre thresholds rescaled. The rescaling is my choice: studs are not metres, and ~0.28 m per stud is a common assumption that I did not source here.
- **Snap** beyond ~8–16 studs, as Unreal's NoSmooth distance does; the exact value needs tuning. Very large errors should not slide across the screen.
- **Lost or late packets:** skip them, as Fiedler does. The newest sequence wins, and stale packets are dropped by u16 sequence with wraparound compare.

**Extrapolation cap.** Gaffer saw visible errors at 200 ms. For fish, cap extrapolation at ~150–250 ms, then freeze in place and fade out after ~1 s without data. Pooled meshes make fading cheap.

**Calm schools need no buffer.**
- Tier-A fish render at `GetServerTimeNow()` with zero interpolation delay, because their positions are computed, not received.
- Tier-B fish render ~240 ms in the past. When a calm fish detaches into tier B, the client will see a ~240 ms "rewind" unless it does one of the following:
  1. Keeps rendering the closed-form path until t_render catches up to the handoff time (the server sent the handoff time).
  2. Renders detached fish with a short extrapolation during the first D_near.
- Option 1 is exact and free, so prefer it.

**Time-sync accuracy test (proposed; there is no source).**
- In Studio with the 3G preset, log min, p50 and p95 of (`GetServerTimeNow()` at receipt − packet server time) over 10 minutes.
- The minimum approximates one-way latency plus offset. If it is ≪ 75 ms on a 150 ms round trip, the offset is biased.
- Repeat on a real phone over cellular, as AGENTS.md requires for performance claims.

### Gaps
- No primary Valve source was readable (developer.valvesoftware.com returned HTTP 403 twice). The Source defaults for interpolation delay and extrapolation limits therefore remain uncited here.
- I did not retrieve Unreal's default smoothing distances and times, nor Overwatch's or Rocket League's GDC numbers on adaptive buffers.
- No measurement exists of `GetServerTimeNow` offset error, its re-sync behaviour after latency spikes, or its behaviour on mobile cellular.
- No source quantifies the cost of Hermite interpolation of hundreds of entities per frame in interpreted Luau on low-end iPhones. The client's per-frame budget for decoding and interpolating 200–400 fish must be measured on device.
