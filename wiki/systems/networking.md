---
title: Networking
status: in progress
code: [net.blink, tools/blink.py, src/server/Net/Blink.luau, src/client/Net/Blink.luau, src/server/Net/NetGuard.luau, src/server/Net/NetConfig.luau, src/server/Net/NetFrames.luau, src/shared/Hunters/HunterCodec.luau]
decisions: [D5, D6, D7]
related: [architecture, fish-simulation, eating-and-bites, hunters, testing-and-performance]
last_verified: 2026-11-21 (uncommitted, branch stud-model-sharks; Lune specs, ree and the eat playtest offline; in Studio, on Test1, with what a client receives read off the engine's counters, last on 2026-11-09)
---

# Networking

## Summary

There are two channels. Typed, low-rate events (bites, eats, schools, growth) go through Blink over reliable remotes, behind a size and rate guard. Continuous fish and predator state goes through one hand-written stream of 10-byte quantized records over an UnreliableRemoteEvent, filtered per player by an interest grid. There are no acknowledged delta snapshots and no codec generator, and nothing runs at 60 Hz.

## Spec

### Engine facts [engine]

- An UnreliableRemoteEvent payload can be at most 1,000 B (raised from 900 B on 2025-03-12). The engine compresses before checking, so the real limit is unpredictable: keep packets ≤ 950 B. Measured 2026-11-03 (a live server, and Studio): buffers of 950 random bytes all arrived; every buffer of 1,000 or 1,100 bytes was dropped, so a buffer's own 1,000 bytes are already over the limit once its overhead is counted.
- Unreliable messages that are too big or throttled are dropped, not delayed, and they can arrive out of order. Reliable remotes stay in order and get delayed instead of dropped.
- `buffer` reads and writes are little-endian.
- The old "50 KB/s" figure was the legacy physics sender's throttle, not a remote-event limit. On weak links the limit is the link itself: data waits in queues and data ping rises above network ping.
- NextGenerationReplication (forced by Server Authority) no longer guarantees that property changes arrive before a remote fired after them. Refer to entities by numeric id in every remote, never by Instance.
- Blink 0.18 makes one remote call per unreliable fire, so the state stream is one hand-written buffer per packet, not a Blink event.

### Channel 1: Blink events (reliable)

Blink 0.18.9, run with the stock generator; no custom generator [decided].

**The schema** is `net.blink` at the repository root (built 2026-11-02). Events are numbered in the order they're written there, so new ones are appended, never reordered or removed. Payloads [proposed]:

| Event | Direction | Payload | Used for |
|---|---|---|---|
| RequestReset | client → server | — | Reset ([shark-movement](shark-movement.md#reset-decided)) |
| EatClaim | client → server | u8 kind, u16 a, u16 b, f64 time, 3 f32 position, 3 i8 look (28 B) | Eat claims ([eating-and-bites](eating-and-bites.md#messages-proposed)) |
| DevShark | client → server | u8 species index (1 B) | Studio only: swap species |
| DevTeleport | client → server | f32 × 3 position, f32 × 3 look (24 B) | Studio only: move the shark |
| DevEat | client → server | u8 action, f32 value (5 B) | Studio only: set growth, send a hunter |
| EatResult | server → the eater | u8 code, u16 a, u16 b, f32 value | Eat results and hits |
| FishAlive | server → everyone | u16 school, u32 mask, f64 eater's UserId | A school's alive mask changed |
| FishSchools | server → one player, or everyone | buffer (Blink's u16 length, then the records) | The first chunk of a new set of calm-school records, as they join, and to everyone when the spawner changes them ([fish-simulation](fish-simulation.md#records-proposed)) |
| FishSchoolsMore | server → one player, or everyone | buffer | The rest of the set, `SEND_CHUNK` 120 records at a time, every `SEND_INTERVAL` 0.25 s, nearest the start first (appended 2026-11-03) |
| DevSpawn | client → server | u8 action, u16 index, u8 count (4 B) | Studio only: the spawner ([fish-simulation](fish-simulation.md#the-spawner-decided-for-studio-tools)) |
| Wounded | server → everyone, and each joiner | A bitten creature's record (88 B, [eating-and-bites](eating-and-bites.md#messages-proposed)) | Whenever one changes: a chunk off, held, dead, let go or gone, and a fighter re-aimed at the shark it fights, at most every 0.5 s (appended 2026-11-05) |
| FishScatter | server → everyone | u16 school, f64 start time, 3 f32 origin, u32 seed, f32 distance (30 B) | A school scatters from a shark, from a moment after it's sent ([fish-simulation](fish-simulation.md#scatter-decided); appended 2026-11-07) |
| EnemyGrip | server → everyone | u8 what, u16 id, f64 the shark's owner, 3 f32 point, 3 f32 heading, f32 share, u32 seed, f32 seconds (47 B) | Something has hold of a shark, or let go (seconds 0) ([eating-and-bites](eating-and-bites.md#bitten-back-proposed); appended 2026-11-07) |
| BreakClaim | client → server | u8 kind, u16 thing, u8 piece, f64 time, 3 f32 point, 3 i8 way, f32 speed (31 B) | A crash into a thing that breaks or a vehicle in a school, or a loose piece of one eaten ([destruction](destruction.md#messages-proposed); appended 2026-11-11) |
| BreakResult | server → the claimer | u8 code, u16 thing, u8 piece, f32 value | What the server made of it |
| Broke | server → everyone, and each joiner | u16 thing, u32 standing, u32 off, f64 time, 3 f32 point, 3 f32 velocity, f64 UserId (50 B) | A thing's state after a hit, or whole again |
| PiecesGone | server → everyone | u16 thing, u32 loose, f64 eater's UserId (14 B) | A loose piece was eaten |
| Wrecked | server → everyone, and each joiner | u16 thing, u16 species, u16 school, u8 index, f64 time, 3 f32 position, 3 f32 heading, f32 floor (43 B) | A vehicle left its school and became a wreck ([destruction](destruction.md#vehicles-proposed)) |
| WreckGone | server → everyone | u16 thing (2 B) | A wreck is gone |
| FishPush | server → everyone, and each joiner | u16 school, u8 its place there, f64 start time, 3 f32 how far off its place it is then, 3 f32 its velocity off it (35 B) | A fish is shoved off its place and eases back: a vehicle a shark pushes ([fish-simulation](fish-simulation.md#shoves-proposed), [destruction](destruction.md#pushing-proposed)) |

- The planned events became these: BiteClaim is `EatClaim`, BiteRejected and the eater's half of Eaten are `EatResult`, and Eaten for everyone is `FishAlive`. Scatter is `FishScatter`, with a distance too (2026-11-07); SchoolEnter and SchoolLeave wait for relevancy; growth needs no event, since it's attributes on the shark ([growth](growth.md#what-clients-see-proposed)).
- **Compiling:** `python tools/blink.py` runs the pinned Blink from `rokit.toml` on `net.blink` and writes `src/server/Net/Blink.luau`, `src/client/Net/Blink.luau` and `src/server/Net/NetFrames.luau`. The generated modules are committed, so building the place or installing it into Place1 doesn't need the Blink CLI; `tools/check.sh` fails if they're out of date (`python tools/blink.py check`). StyLua and selene skip the two generated modules (`.styluaignore`, `selene.toml`); luau-lsp checks them.
- **Using it:** server code requires `src/server/Net/Blink` and client code `src/client/Net/Blink`, and nothing else sends typed events. Blink's server sends each player's queued events once a frame, on Heartbeat; `FireAll` encodes an event once and copies the bytes to each player. Its remotes are `ReplicatedStorage.SHARK_BLINK_RELIABLE_REMOTE` and `..._UNRELIABLE_REMOTE` (`RemoteScope` "SHARK").
- **Studio tools from outside the game's scripts:** the map prototype's explorer and the playtests can't require the game's Blink module (a playtest's script VM would start a second copy), so they set attributes on the player and the game's dev panel sends the events: `DevSharkCommand`, `DevTeleportCommand` (a CFrame), `DevEatCommand` ("hunter" or "growth 0.5", anything after ignored), `DevResetCommand`, and the spawner's `DevSpawnCommand` ("sardine 3", "hunter barracuda 1", "clear").

**The guard [decided]:** on every client-to-server event, before Blink decodes anything:

1. Reject any buffer longer than the largest legal encoding of that event.
2. Apply a per-player token bucket per event, and drop over-rate packets.

Why: Blink 0.18 issue #45 lets an oversized buffer crash the server, and the maintainer has deferred the fix to Blink 1.0. Its server also queues events that have no listener without limit.

**As built [proposed]:** Blink's stock compiler has no hook before its decoder, so `tools/blink.py` adds one line at the top of each generated receive handler, `if not NetGuard.allow(Player, Buffer, Instances, reliable) then return end`, and fails if the generated code ever changes shape. Nothing else in Blink's output is changed. `NetGuard.allow` (`src/server/Net/NetGuard.luau`) passes a packet only if all of these hold, and otherwise drops it whole:

- it's a buffer, its instance list is empty, and it came on the reliable remote (there are no client-to-server unreliable events);
- it's 1 to `MAX_PACKET` 1,024 bytes (a frame's worth of claims is about 580);
- it's whole frames of known client events: each an id byte and that event's fixed size, from `NetFrames` (which `tools/blink.py` reads off the generated readers; client-to-server events must be fixed-size), ending exactly at its end;
- each event is allowed here (Studio-only events are dropped on live servers, where they have no listener);
- each event's per-player bucket covers all its frames.

Every dropped packet is counted, and every 20th (`WARN_EVERY`) warns in the output. It never kicks.

- **The count is shown on the player's `NetDropped` attribute, written at most once every `TELL_EVERY` 1 s [built 2026-11-21].** A change to an attribute goes to every client, and until then each drop wrote it, so a client flooding the server with junk had the server tell every player of every packet. Now a drop that comes a second or more after the last write is written at once (so one stray packet shows straight away, as `tools/eat_playtest.py` reads it), and any after it inside that second are written together when the second is up, with every drop counted: `NetGuard.drop` says which, `NetGuard.told` gives the count for the late write, and one timer a player waits for it. The count itself (`state.dropped`) is exact at every moment; the attribute is at most a second behind it. The module that says who's an admin is also fetched once now, not on every packet.

| Event | Rate a second | Burst | Where |
|---|---|---|---|
| RequestReset | 2 | 4 | Everywhere |
| EatClaim | 40 | 200 | Everywhere (eating's own bucket is 15 a second). The burst holds what a client saves up through the longest stall a claim outlives: `CLAIM_MAX_AGE` 10 s × 15 + 20 = 170 ([eating-and-bites](eating-and-bites.md#how-old-a-claim-can-be-decided)). A dropped claim gets no answer, so it isn't left to chance |
| DevShark, DevTeleport, DevEat, DevSpawn | 10 | 10 | Studio only |

- **One big reliable event holds up everything behind it [measured 2026-11-03, live, 35 ms ping]:** a 37 KB buffer took 241 ms to arrive and a small event sent straight after it arrived with it; sent as 5 KB chunks, each took 27–39 ms and the small event behind the first 36. This is why calm-school records go out in chunks (`FishSchoolsMore`); on a 3G link the gap would be wider. On the developer's iPhone 17 Pro Max on university Wi-Fi (ping 73 ms) the whole payload took 412 ms, the first chunk 176 ms, and 950-byte unreliable buffers arrived in 47 ms (p50), 80 (p95), with none lost.

### Channel 2: the state stream (unreliable)

- One UnreliableRemoteEvent; each fire carries one `buffer` [decided].
- Packets are ≤ 950 B [decided].
- Every packet carries a u16 sequence number. Receivers compare with wraparound and drop anything older than the newest packet already applied [decided].
- The rest of the header isn't designed yet (see Open questions).

Record layout, 10 B, for tier-B fish and tier-C predators:

| Bytes | Field | Type | Encoding | Tag |
|---|---|---|---|---|
| 0–1 | id | u16 | Entity id, unique among live streamed entities | [decided] |
| 2–3 | x | u16 | round((x − mapMin.X) × 8), clamped to 0–65,535: 1/8-stud steps | [decided] |
| 4–5 | y | u16 | Same encoding for y | [decided] |
| 6–7 | z | u16 | Same encoding for z | [decided] |
| 8 | yaw | u8 | 256 steps per full turn (1.40625° each) | [proposed] |
| 9 | pitch | u8 | 256 steps from −90° to +90° (about 0.70° each) | [proposed] |

- A u16 at 1/8 stud covers 8,192 studs per axis from `mapMin`. As built for hunters, `mapMin` is −4,096 on every axis: Brickwater Bay spans ±3,072 studs across and reaches 2,432 down. If the map grows past that, use coarser steps or coordinates relative to the cell.
- One packet holds about 90 records: (950 B − header) / 10 B.

Send rates [decided]: 10–20 Hz for entities near the player, 2–5 Hz farther out.

Interpolation on the client [decided]:

- Draw streamed entities about 3 send intervals behind server time, plus a margin for jitter: about 300–350 ms at 10 Hz, about 150 ms at 20–30 Hz. That survives two lost packets in a row.
- Use Hermite interpolation, which removes the wobble that linear interpolation shows at 10 Hz. The record carries no velocity, so estimate it from neighbouring samples [proposed].

### Interest management

- A uniform grid with cells 128–256 studs across [target; pick by measurement].
- Each player's interest radius matches the fog distance, about 200 studs [decided].
- An entity becomes relevant inside the radius, and stops being relevant only beyond the radius plus a 20–40-stud hysteresis band [target].
- Priority accumulator [decided]: priority grows every tick until something is sent; packets fill in priority order up to the byte budget; whatever didn't fit goes first next tick. Because cells are encoded once (below), priority accumulates per (player, cell) [proposed].
- When something becomes relevant, send its full state: SchoolEnter for a school; tier-B and tier-C records in the next packet, at raised priority [proposed].

### Encode once [decided]

Each tick, encode every active cell's records once into a shared buffer. Build each player's packet by copying in the cells they need (`buffer.copy`). Never re-encode per player: per-player encoding is the kind of server work SMASH couldn't afford.

**Evidence against it (2026-11-03, PC, [testing-and-performance](testing-and-performance.md#measurements)), recorded on D5 for a decision:** under native code, as servers run, choosing each player's records exactly and encoding them per player was the fastest of five ways for 20 players up to 2,000 streamed entities (85 µs a tick at 500, 311 at 2,000) and level with shared 128-stud columns at 5,000, while copying whole columns sent 4–30% more records than the radius asked for. Shared encoding won only in interpreted code. Nothing streams many entities yet; the hunters' stream, one small group for everyone, is encoded once as before.

### Budget

- Per-client ceiling: 32 KiB/s [decided]. It's a monitored limit, not a target to fill.
- Typical: 10,000–20,000 B/s per player [target]. Example: 100 nearby records × 10 B × 10 Hz = 10,000 B/s, before engine compression.
- **What a client receives now [measured 2026-11-09, Studio, PC, the engine's own counters; [testing-and-performance](testing-and-performance.md#the-frame-probe-built-2026-11-09)]:**
  - **Other players' sharks are most of it, and it isn't ours to shape.** A shark's root reaches other clients as Roblox's own physics replication: 14.2 packets a second whose size grows with the sharks in range, 906 B with 19 sharks moving near the client, so 12.9 KB a second in all, 0.68 KB a second (48 B, 14 times a second) a shark. A client's own shark costs it 0.8 KB a second up (54 B a packet). With every player near and moving that's most of the typical budget on its own. A client that draws fewer frames gets less of it: held at 30 frames a second the same 19 sharks came to 10.0 KB a second in 11 packets.
  - **The hunters' stream:** 0.56-0.70 KB a second with four hunters (15 packets of 38-46 B), sent to everyone wherever they are; nothing while there are none.
  - **Blink's events:** 20-40 B a second in play (eats, alive masks), bursts aside.
  - **Idle:** 0.4 to 0.5 KB a second with 73 schools near and nothing happening.
  - **Growth** is an attribute on the shark, and an attribute's every change goes to every client near it: hunger's drain is told in steps of 0.004 or 0.005, 2 changes a second for a hungry shark instead of 4 ([growth](growth.md#what-clients-see-proposed)).
  - **Joining:** the importer's leftovers are gone from the imported models before a joiner is sent them, 12,393 fewer instances ([rendering](rendering.md#imported-models-built-2026-11-09)).

## Invariants

- No client-to-server packet reaches Blink's decoder without passing the size and rate guard.
- No unreliable packet exceeds 950 B.
- A state packet older than the newest one applied is never applied.
- Remotes refer to entities by numeric id, never by Instance.
- Shared state is encoded once per tick, not once per player.

## Tests

- Lune spec: the record codec round-trips, clamps at the map edges, and compares sequence numbers correctly across wraparound. Round-trips are covered (`tests/Growth.spec.luau`, hunters); the clamping and wraparound aren't yet.
- `tests/NetGuard.spec.luau` (Lune): every client event has a limit; a frame's worth of claims passes; non-buffers, instances, unreliable packets, empty, oversized, unknown and cut-off packets are dropped; Studio-only events pass only in Studio; a flood is dropped whole and the bucket refills. Since 2026-11-21, the telling of drops: the first is told at once; 5,000 junk packets in 10 s are counted to the last and told in 11 writes, each at least `TELL_EVERY` after the one before and none with nothing new to say; drops more than a second apart are each told at once; a second drop inside the second is told when the second is up.
- `python tools/eat_playtest.py Place1` (Studio, 2026-11-02): the guard dropped none of the game's packets, and 2,000 bytes fired straight at the reliable remote were dropped before decoding, with no error. Since 2026-11-21 it also fires five more at once: every one is counted, and they're told when their second is up (offline in `ree`: `NetDropped` nil with none dropped, 1 after the first, 2 at once and 6 a second later after the five; not yet run in Studio).
- Byte-budget spec: a 20-player, 300-fish scene stays inside the per-client budget.

## Open questions

- **Whether sharks should leave Roblox's physics replication for a stream of our own.** The planned 10-byte record with a roll added, 12 B a shark at 15 Hz, is 3.4 KB a second for 19 sharks against the 12.9 measured, and it could be sent less often to far players and drawn with our own interpolation on bad links. The price is rebuilding how movement replicates: each client's body would be its own local part, reporting its state to the server on an unreliable remote; the server would keep each shark's state in a part clients aren't sent, check it as `MovementGuard` does now and relay everyone's in one buffer; clients would draw other sharks from that; and every server reader of a shark's root (eating, wounds, hunters, the guard) and both ree harnesses would move onto it. It touches [D4](../decisions.md#d4-movement-authority). Not started: worth it only if phones on real cellular show shark physics crowding out the reliable events.
- Header layout. The hunters' stream uses a u16 sequence and an f64 server time (10 B); the count follows from the length, and the kind from the id ([hunters](hunters.md#network-proposed)). Decide whether every stream shares it.
- How u16 entity ids are allocated and reused, and how a stale packet referring to a reused id is rejected. Hunters use the top 4 bits for their kind and the next free slot of 4,095 below.
- How `targetId` encodes a tier-A fish (school id + fish index) versus a tier-B or tier-C entity id.
- Where "near" ends for the 10–20 Hz rate versus 2–5 Hz.
- Cell size, and whether cells are 2D columns or 3D boxes.
- Whether other players' sharks stay on engine physics replication or move into this stream ([architecture](architecture.md)).
- Whether estimated velocities are smooth enough, or the record needs a quantized velocity (3–6 more bytes).
- A time-boxed trial of BlinkBlox: a Blink 0.18 fork with size caps checked before parsing, rate limits, quantized floats and per-player send budgets. It's one month old and its benchmarks are self-reported.
- Moving to Blink 1.0 once it ships quantized numbers, bit-packing and size checks.

## History

- 2026-11-21 — A player's `NetDropped` attribute is written at most once every `TELL_EVERY` 1 s, at once for a first drop and together for those inside the second, with the count still exact; each dropped packet had written it, and an attribute's change goes to every client. `NetGuard` also fetches the admin module once, not for every packet — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-14 — `NetGuard.allow` drops a packet whose player has already left, before any handler: one would give the player a state again in the guard and wherever a handler answers or keeps a time for them, kept for the server's life with the Player it's keyed by — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-11 — `FishPush` appended (35 B), a shove on a fish's course, and `BreakClaim` takes a fourth kind, `PUSH`, which is answered by no `BreakResult` ([destruction](destruction.md#pushing-proposed)).
- 2026-11-11 — Two more events appended for wrecks, `Wrecked` (43 B) and `WreckGone` (2 B), and `BreakClaim` takes a third kind, a crash into a vehicle in a school ([destruction](destruction.md#vehicles-proposed)) — the user, asked whether to build ramming for vehicles next: "Yes, vehicles".
- 2026-11-11 — Four events appended for breaking things: `BreakClaim` (31 B), `BreakResult`, `Broke` (50 B) and `PiecesGone` (14 B), with `BreakClaim`'s limit in the guard (40 a second, a burst of 260) and at most 6 break claims a frame, so a frame's packet stays under 1,024 B ([destruction](destruction.md#messages-proposed)) — the user: "add prefabricated destruction Physics to the game".
- 2026-11-09 — Measured what a full server sends a client (19 other sharks: 12.9 KB a second of Roblox's physics, 48 B a shark 14 times a second) and recorded a stream of our own for sharks as an open question; hunger's drain is told to clients in bigger steps — the user: "Analyze my game for where its weakest and improve its performance, memory, recv, and other things so that low performance devices such as old phones can run it perfectly."
- 2026-11-07 — `Wounded` records carry a steered path (`FLAG_STEERED`, was `FLAG_CHARGING`): its aim, speed and top speed (68 B → 88 B), so every side works out the same turn from one record instead of the server sending one each time the line moves. A fighter is re-aimed at most every 0.5 s: 1.5 records a second in `ree` against a shark holding still, from 1.3 — the user: "Give the enemies fair actual turning and movement", "Make it somewhat worse handling than players so it feels fair".
- 2026-11-07 — `EnemyGrip`, a reliable event when something takes hold of a shark and when it lets go (47 B each), so every client draws it on that shark from the shark's own replicated root rather than the hunters' stream or a record per frame — the user: "let the enemies work with the exact same biting thing I do".
- 2026-11-07 — `FishScatter`, a reliable event per scatter (30 B), so a school's burst is one closed form on every side; `Wounded` records carry `FLAG_CHARGING`, a creature charging the shark it fights, re-aimed only when it's off its line (1.3 a second in `ree` against a shark holding still) — the user: "Make certain enemy species swim away when you get near or when you attack one. Make others fight back, like the enemy sharks".
- 2026-11-06 — `EatClaim` carries the shark's position and look (13 B → 28 B) and its burst goes from 60 to 200, so what a long stall saves up isn't dropped ([eating-and-bites](eating-and-bites.md#how-old-a-claim-can-be-decided)) — the user: "Yes, build it".
- 2026-11-05 — `Wounded`, a reliable event per change to a bitten creature's record. Nothing about one goes out per frame, since everyone works out where it is from the record and the clock or from its holder's replicated root — the user: "I want to upgrade my bite system in game", and low-end phones on bad networks being the top priority.
- 2026-11-03 — Measured on a live server: 1,000-byte unreliable buffers are dropped (950 pass), and one 37 KB reliable event delays what follows it about 7 times as long as chunks do — the user: "Is there a way you can use computer control and test in a published place?", "That way you can see if maybe parallel only works in a published game or something or other tests?".
- 2026-11-03 — `FishSchoolsMore` appended to `net.blink`: calm-school records go to players in 5 KB chunks, nearest the start first, a quarter-second apart, instead of one 33 KB event that blocked every reliable event behind it on a slow link. Measured packet builders against the encode-once rule, and noted the evidence on D5 — the user: "Yes build every optimization", "Then test all the different possible considerations for further optimizations that may or may not boost performance".
- 2026-11-03 — `DevSpawn`, a Studio-only event for the spawner, appended to `net.blink`, with its guard bucket; `FishSchools` also goes to everyone when the spawner adds or clears schools — the user: "dont make the test tank spawn any mobs. Give me a spawner gui where I can choose to spawn them myself".
- 2026-11-02 — Built Channel 1: every typed event (reset, eat claims and results, alive masks, the schools at join, Studio tools) is a Blink event in `net.blink`, compiled by `tools/blink.py`, which puts `NetGuard` in front of the server's decoder. The generated modules are committed. The first stream on Channel 2 is the hunters', on the decided record layout — the user: "make the eating and other remotes use blink, im not sure why you made the choice to not have it that way".
- 2026-10-30 — Created with the planned design from the tech stack research.
