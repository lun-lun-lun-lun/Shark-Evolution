---
title: Swim effects
status: in progress
code: [src/client/Look/SwimFx.luau, src/client/Look/SwimFxConfig.luau, tools/bubble_flipbook.py]
decisions: [D18]
related: [animation, rendering, water, riders]
last_verified: 2026-11-14, uncommitted; in Test1, in Studio, with the bubble flipbook uploaded
---

# Swim effects

## Summary

What a swimming shark leaves in the water: ribbons of fine streaks off its fins, bubbles of every size shed by its tail, a ring of bubbles and a burst where a boost starts, bubbles from its jaws as it bites, and its rider's breath. It is drawn on each client from the shark that client draws, and nothing in it decides the game. The user asked for it with a video of a Roblox swimmer (2026-11-12): "try to get underwater looking as good as this video with trails on the appropriate parts and realistic bubbles and particles on the correct places".

## Spec

### What the video shows [reference, 2026-11-12]

A 30-second clip of an avatar swimming under bright blue water. Read frame by frame:

- Each limb leaves a ribbon about as wide as the limb, made of many fine white-cyan streaks along its length. A ribbon is faint or absent while the swimmer drifts and long and bright in a dash, two to four body lengths.
- Bubbles are bold: bright uneven rims, see-through middles, of many sizes, wobbling as they rise, often in strings and clusters. Strokes throw sprays of tiny ones.
- A dash leaves a ring of foam and bubbles standing across the swimmer's path, and a cloud of short bright streaks. The camera swims through them.
- Small fish and specks drift about, and the surface overhead carries a soft pattern of light.

### The bubbles in the second video [reference, 2026-11-14]

A clip of another Roblox game's swimmer, sent with "Look at the ambient bubbles in this video and their differences". Read at four frames a second and in crops at full size:

- Every size at once: specks, small round ones, lumpy middling ones and a few soft ones bigger than the swimmer's head, side by side.
- No two alike and none a perfect circle: lumpy, capped, stretched, some running into each other. Their edges glow, brighter on one side, round clear middles with arcs of light inside; the small ones are a bright rim and a glint.
- The small ones come in strings and clusters; the big ones are scattered on their own.

### What is drawn [built 2026-11-12]

Everything is the engine's: Trails and ParticleEmitters on Attachments under one anchored, invisible part (`Workspace.SwimFx`), moved each frame. Particles come from `Emit`, never `Rate`, whose particles the lowest graphics levels don't draw ([rendering](rendering.md#depth-zones-proposed)). The ribbons' streaks and the wobbling bubbles are two textures painted for it and uploaded on 2026-11-12, and a bubble flipbook painted and uploaded on 2026-11-14 (below); the rest are the water effects' own, uploaded on 2026-10-30 and 31.

It runs after the sharks and their riders are posed (`SharkLooks.afterRiders`), and reads each shark's swimming body: a fin's tip and base are where the body last swam them ([animation](animation.md)).

Sizes below are for a shark `REFERENCE_LENGTH` (8 studs) long, a lemon shark. With k the shark's length over that: widths go by its length, bubbles' sizes and spacings by k^`BUBBLE_GROWTH` (0.6), and speeds and times by √k (times by at most 2.5), as its swimming speeds do ([shark-movement](shark-movement.md)). A shark whose length has changed by more than 8% is sized again.

| Effect | Where | When | What |
|---|---|---|---|
| Ribbons | The tip of each tail lobe, each pectoral fin and the second dorsal fin: every fin that carries no other, but those `TRAIL_SKIP` names (the first dorsal, in the middle of the back, since 2026-11-13) | Swimming under water, by speed (below) | A Trail between the tip and a point `TRAIL_WIDTH` (0.16 of the shark's length; `TRAIL_WIDTH_FIN` 0.11 for a pectoral or dorsal fin) back along the fin, facing the camera, textured with a ribbon of fine streaks stretched its whole length, added as light (`TRAIL_BRIGHTNESS` 2.2), white to pale blue, lasting `TRAIL_LIFE` (0.55 s) × √k, at most `TRAIL_LIFE_MAX` (1.5 s) |
| Tail bubbles | Between the tail lobes' tips, thrown back down the shark's path | Faster than `BUBBLE_FROM` (0.7) of its swimming speed | One bubble every `BUBBLE_SPACING` (1.4 studs) travelled, at most `BUBBLE_FRAME_MAX` (4) a frame, each from one of five bands of size, from specks to huge (below) |
| Boost burst | The tail | The shark's boost (0 to 1, eased) rising through `BURST_AT` (0.3), at most once every `BURST_COOLDOWN` (0.9 s) | A ring of bubbles across its path, spreading from `RING_START` (0.3) to `RING_END` (1.25) of its length over 0.9–1.3 s (below); `BURST_SPARKS` (16) streaks thrown back at 14–32 studs a second; `BURST_BUBBLES` (16) bubbles from the bands; `BURST_PUFFS` (3) puffs of fine bubbles |
| Boost streaks | The tail | While its ribbons are at their brightest | A streak every `SPARK_SPACING` (0.45) lengths travelled and a puff every `PUFF_SPACING` (1.5) |
| Bite bubbles | The drawn jaws | As any of `BITE_MOVES` (bite, strike, slingshot, spin) starts | `BITE_BUBBLES` (6) bubbles, 0.3 studs across give or take 0.18, thrown all ways |
| Rider's breath | Just ahead of the rider's head | Every `BREATH_EVERY` (3.5–6.5 s) | `BREATH_BUBBLES` (4–7) bubbles of `BREATH_SIZE` (0.3 studs, whatever it rides), rising |

- **A ribbon's strength** goes by the shark's speed, eased as the swimming body reads it: none below `TRAIL_FROM` (0.5) of its swimming speed, faint from there, clear past `TRAIL_DASH` (1.2) of it, and bright from `TRAIL_BOOST` (0.8) of its boosting speed. A strength is kept until the speed falls under `TRAIL_BACK` (0.85) of where it came on, so a speed sitting on a line doesn't flicker. Faint, clear and bright are three fades made once and shared (`TRAIL_CLEAR`: 0.775, 0.65 and 0.54 see-through at the ribbon's strongest point since 2026-11-13, each letting half as much show as the 0.55, 0.3 and 0.08 before; the user: "Make the swim trails 50% more transparent").
- **Under water only.** The sea's height over a shark is worked out every `SURFACE_EVERY` (0.1 s) at its root (`SwimStep.surfaceY`); a shark wholly under the lowest the sea can be (`SwimStep.surfaceFloor`) skips that. A tip leaves a ribbon, and the tail, jaws and rider's head let bubbles go, only `TRAIL_DEPTH` (0.3 studs) or more under it. So a leaping shark trails nothing in the air, and its ribbons end at the surface.
- **Moved, not swum:** a tip that moves more than `TRAIL_JUMP` (0.75) of the shark's length in a frame has been teleported or rebuilt, and its ribbon is cleared so no streak crosses the jump.
- **Which sharks:** your own always. Another shark has effects while it is swimming, could be on screen, and is among the `fxSharks` biggest on screen ([rendering](rendering.md#quality-levels-built-2026-11-09)); otherwise its ribbons are switched off, and what's drawn of them fades out. A shark drawn at rest (too small on screen to swim) has none. A frame its body sits out moves no ribbon.
- **Quality levels:** `fxSharks` 1, 3, 6, 12; `fxTrails` 1, 2, 3, 3 (which fins trail: the tail lobes; the pectoral fins too; the second dorsal too); `fxBubbles` 0.4, 0.6, 1, 1 (the share of bubbles and streaks that come).
- **The map's water** shed a plain trail of bubbles behind a deep, fast shark (`Splashes`). The game sets Workspace's `SwimFx` when its effects start, and the map's trail stays off while it is set ([water](water.md#splashes-and-wakes-proposed)).
- **In Studio:** Workspace's `DevSwimFx` set to false leaves the effects out, for measuring a frame with and without them. Your own shark's effects are counted on the player for the playtest: `DebugFxRibbons`, `DebugFxStrength`, `DebugFxBursts`, `DebugFxBites`, `DebugFxBreaths`, and `DebugFxTrails`, the bones its ribbons come off.
- **No ribbon off the middle of the back [built 2026-11-13]** (the user: "Remove swim trail from middle back fin"): the first dorsal fin (`Dorsal`) leaves none (`TRAIL_SKIP`). The second (`Dorsal2`), near the tail, still does. The frilled shark, the sixgill and Helicoprion have only the one dorsal fin, so none of theirs trails.

### Bubbles of every size [built 2026-11-14]

The user, 2026-11-14: "make the ambient bubbles able to be different sizes", "like ambient bubbles can have larger bubbles or slightly smaller than now, a wide range", then "make the bubbles rise at different speeds, just vary more in general".

Every bubble the tail lets go comes from one of six bands, each an emitter of its own on the tail, picked at random by its share (`BUBBLE_BANDS`; studs at the reference length; the shares are taken against their sum):

| Band | Share | Across, give or take | Rises at | Thrown at, within | Lasts | Changes shape |
|---|---|---|---|---|---|---|
| Specks | 34% | 0.11, 0.05 | 0.5 studs/s | 0.3–2.6 studs/s, 85° | 0.7–2.2 s | 1–3 frames/s |
| Small | 30% | 0.24, 0.09 | 1.1 | 0.4–3.2, 70° | 0.9–2.4 | 2–5 |
| Middling | 20% | 0.46, 0.16 | 2.1 | 0.4–3, 60° | 1.1–2.6 | 3–7 |
| Large | 11% | 0.85, 0.28 | 3.2 | 0.3–2.4, 55° | 1.4–2.9 | 4–9 |
| Huge | 5% | 1.45, 0.45 | 4.9 | 0.2–1.8, 50° | 1.6–3.2 | 4–10 |
| Giant | 2% | 4.8, 2.8 | 5.0 | 0.2–1.4, 45° | 1.6–2.6 | 3–8 |

- **Rises at** is where the band's push upwards (`rise`: 1, 1.8, 2.7, 3.6, 4.4 and 4.2 studs a second each second) and its drag (`drag`: 2.8, 2.3, 1.9, 1.6, 1.3 and 1.2) settle: rise ÷ (drag × ln 2). The bigger rise faster, as real bubbles do. Within a band every bubble rises at the same speed once its throw has died away, in about a second; what differs within a band is how hard and which way it was thrown, its size, how long it lasts and how fast it changes shape.
- **Size over its life:** a bubble starts at 0.6 of its size, is full by 18% of its life and ends 12% bigger. The bigger wobble more (`wobble`, 0.02 to 0.28: squeezed one way and the other, less each time). Each starts turned up to 25° either way and turns at up to 30° a second.
- **With the shark's size:** sizes grow by k^`BUBBLE_GROWTH`, throws and rises by √k, lives by √k up to 2.5 times (above).
- **Nothing changes between bubbles.** Each band's emitter is set once for the shark's length (`fit`). An emitter's Size, Squash, Transparency, Acceleration and Drag belong to every one of its live particles at once: the first try at many sizes set Size before each bubble, and every bubble in the water jumped to the newest one's size (the user: "looked like the bubbles were flickering different sizes"). Speed, Lifetime, Rotation, the flipbook's frame rate and the spread of a Size sequence are each particle's own, and are what varies within a band.
- The large wobbling bubbles (one every 9 studs, `BLOB_*`) are gone: the bands' large and huge ones replace them.
- **Giant** (since later on 2026-11-14; the user: "Make the possible max size of the ambient bubbles 4x bigger"): the biggest bubble is 8.5 studs across at the reference length as it fades, 4 times the 2.1 the huge band tops out at; in Studio one is a little taller than a lemon shark beside it, rising clear of it and gone in about two seconds (`tools/shots/bubbles/giant3/`).
- **Room to rise** (the same day): a bubble is let go only where it has room to rise for `BUBBLE_ROOM` (0.75) of its band's longest life, at the speed it settles at, plus half its biggest width, under the surface; where it hasn't, the biggest smaller band that has is used, so near the surface there are only small ones. At the reference length that's 0.9 studs of water for specks, 2.2 small, 4.3 middling, 7.7 large, 12.8 huge and 14.1 giant. A giant let go just under the surface rose through it within a second and was cut flat by it from below (Studio, `tools/shots/bubbles/giant2/`).

### The bubble flipbook [uploaded 2026-11-14]

`python tools/bubble_flipbook.py` paints `art/fx/bubble_flip.png`: sixty-four frames of 128 px in an 8 × 8 sheet (1,024 px square), white with alpha, of a bubble changing shape as it rises, after the second video. It is lumpy (five ripples round its outline, each swelling and shrinking a whole number of times over the sixty-four frames, so the loop never jumps), now capped with a flatter bottom, now stretched, now bulging on one shoulder, with a soft edge glowing brighter up and to the left and below, an arc of light inside the upper left, a short one lower right, faint streaks inside and a clear middle. Every bubble plays it as a looping flipbook (`Grid8x8`) from a frame of its own, so no two look alike. `art/fx/bubble_flip_preview.png` shows it flat over dark water and over grey, a row of frames, and one frame at 48 and 24 px.

- **Uploaded** at the developer's "upload and install" (2026-11-14), after they were shown it flat with what might be flagged (rows of pale round shapes, a shallow dent along the bottom edge of a few frames): byte for byte as shown, through Test1's Studio, it is `rbxassetid://83836041024716` (`TEXTURE_BUBBLE_FLIP`), and `art/fx/ids.txt` keeps the id. With `TEXTURE_BUBBLE_FLIP` "", every bubble plays the wobbling sheet (`TEXTURE_BLOBS`, uploaded 2026-11-12, `Grid2x2`), as it did until then. `bubble_flipbook.py local` copies the image on disk into Studio's content folder and prints an `rbxasset://` address; Workspace's `DevBubbleFlip` set to that has Studio's effects play it with nothing uploaded (every shark's effects are rebuilt when it changes), and `clean` takes the copy out. `bubble_flipbook.py upload` puts it up through the open Studio and writes its id into `art/fx/ids.txt`. A changed image is a new upload and needs the developer's yes to it ([AGENTS.md](../../AGENTS.md#uploading-to-roblox)).
- **Looked at flat** before anyone was shown it, for what a stranger could take it for: round shapes with clear middles, never darker in the middle than at the edge, lights that are arcs and not dots, and no text or symbol. The first sixty-four frames had a second bubble running deep into the first, which made two-lobed shapes with a cleft between them; the lumps and that bulge were made shallower so no frame has a cleft.
- Tried in Studio, it reads as soft, lumpy bubbles where the uploaded sheet reads as bolder outlines (`tools/shots/bubbles/flip_vs_uploaded.png`).

### The ring of bubbles [built 2026-11-14]

The user, 2026-11-14: "make the rings rings of bubbles". (Taken as the boost's ring of foam; the speed rings the server lays out are another thing, unchanged.)

Where a boost starts, `RING_ARMS` (8) points are put evenly round a circle `RING_START` (0.3) of the shark's length across, across its path at its tail and turned at random. Each sprays its share of `RING_BUBBLES` (64; times the quality level's share of bubbles, at least `RING_LEAST`, 16) out from the middle within `RING_ARC` (24°) either way, so the sprays join into a ring that spreads to `RING_END` (1.25) of its length and thickens as it goes, each bubble a little faster or slower than the rest (`RING_SPREAD`, 0.15). Each is `RING_SIZE` (0.34 studs) across, give or take `RING_VARY` (0.22), lasts `RING_LIFE` (0.9–1.3 s), slows by `RING_DRAG` (2.5) and floats up a little (0.8 studs a second each second).

- **Its speed** is worked out so the ring is `RING_END` wide as its bubbles fade. The engine's drag halves a speed each 1/drag seconds, a decay of c = drag × ln 2 a second, so a bubble thrown at v0 goes v0 ÷ c × (1 − e^(−c × life)): v0 = spread × c ÷ (1 − e^(−c × life)), for the middle of `RING_LIFE`.
- **One attachment a point.** `Emit` puts its particles where its attachment is at the end of the frame, not where it was at the call: in Studio on 2026-11-14, four Emits from one attachment moved between them came out together at its last place. So each point is an attachment of its own. They are put in place one frame and spray the next.
- **Not a disc.** A Disc emitter (Surface, Outward, `ShapePartial` 0) emits from its rim but sends its particles along the disc's axis, not out from the rim, and a Cylinder didn't spread out either: tried the same day.
- The ring of lacy foam it replaces (the water effects' texture, see-through, `RING_BRIGHTNESS`) is gone.

### Findings (Studio, 2026-11-12, a local copy of Test1)

Some name constants gone or changed since 2026-11-14 (`BLOB_*` and `RING_BRIGHTNESS` are gone, `BUBBLE_BRIGHTNESS` is 2.6): the bubbles and the ring were rebuilt (above).

- The thin-shaft texture as a Trail at brightness 1 hardly showed against bright water; at 3 with nothing see-through it burnt white when the camera chasing the shark was close behind. 2.2, with the fades above, shows at a distance and holds up close.
- The bubble texture is a thin rim: at its own brightness a large one read as a faint hoop. Rims are lit at `BUBBLE_BRIGHTNESS` (2.5) and large ones at `BLOB_BRIGHTNESS` (2.8). A soft disc tried for the large ones came out as solid white balls.
- The chase camera follows the shark through its own ring, so the ring is see-through (0.35 at its clearest, `RING_BRIGHTNESS` 1): brighter, it filled the screen white on a boost towards the surface. The burst's streaks and puffs are lit at `BURST_BRIGHTNESS` (1.2) for the same reason.
- A megalodon's ribbons are wide waves, since its tail sweeps far; its effects are in proportion.
- The bubble texture is a perfect circle, so a large one near the camera reads as a hoop however it's squeezed; at 1.1 studs they were too many hoops, so `BLOB_SIZE` is 0.9.

### Textures painted for it [uploaded 2026-11-12]

`python tools/swimfx_textures.py` paints two images into `art/fx/`, white with alpha, with `preview.png` showing both flat:

- `swim_bubbles.png`: four wobbling bubbles in a 2 × 2 sheet, each an uneven bright rim, a faint middle and two arcs of light along the rim. With `SwimFxConfig.TEXTURE_BLOBS` set to it, the large bubbles played it as a flipbook (`Grid2x2`, looping from a random frame), so each changed shape as it rose; since 2026-11-14 every bubble plays it until the flipbook above is uploaded. Its glints were dots at first; flat, a pale blob with a spot in it could be taken for a body, so they were redrawn as arcs before anyone was shown it.
- `swim_streaks.png`: a ribbon of 26 fine streaks of many widths and strengths over a faint glow, its length down the image, for `TEXTURE_STREAKS`.

Tried first in the local copy from Studio's own content folder (`swimfx_textures.py local` prints the addresses; a ParticleEmitter and a Trail both load a local file): the large bubbles read as wobbling bubbles where the built-in ones read as hoops, and the ribbons are a little finer (`tools/shots/underwater/painted_vs_built_in.png`).

Shown that picture and the two images flat, with the risk to their account, the user said "upload all as much at once" (2026-11-12), and both went up through Test1's Studio in one call with the sunlit sea's foam lace, byte for byte as shown: `swim_bubbles.png` is `rbxassetid://116064211395642` (`TEXTURE_BLOBS`) and `swim_streaks.png` is `rbxassetid://106154564251493` (`TEXTURE_STREAKS`); `art/fx/ids.txt` keeps the ids. Test1's client loaded both and drew them a few minutes later (`tools/shots/uploads_2026-11-12/boards.png`). The water effects' own bubble, `rbxassetid://125472469990684`, was the small bubbles until 2026-11-14; the shafts of light that stood in for the streaks are `rbxassetid://123905494680428`. A changed image is a new upload and needs the developer's yes to it ([AGENTS.md](../../AGENTS.md#uploading-to-roblox)).

### Cost

Studio client, a local copy of Test1, PC, quality level 3, client code interpreted (as iPhones run it), `tools/perf_playtest.py`, 2026-11-12. The effects' own script time, mean a frame:

| Scene | `SwimFx` |
|---|---|
| Your own shark at rest, nothing else | 0.006 ms |
| 20 player sharks with riders, swimming and boosting (effects on up to 12) | 0.118 ms |
| The same sharks in view, with fish and creatures | 0.175 ms |

Most of it is moving the ribbons' ends: two Attachments a ribbon a frame. For scale, drawing the same sharks (`SharkLooks`) took 0.5 to 0.8 ms in those scenes.

Since 2026-11-14 each shark with effects has five bubble emitters where it had two, and a ring of eight points with an emitter each where it had one emitter: not measured again. A frame's script work is what it was (one `Emit` a bubble, the band picked by one random number); the ring's points move only when a boost starts. The bubble flipbook is one image 1,024 px square (4 MB as raw pixels), shared by every shark's bubbles, where the wobbling sheet it replaces is 512 px; what it takes in a phone's memory wasn't measured.

What the engine spends drawing the ribbons and particles isn't known. The two runs, with the effects left out (`DevSwimFx` false) and in, weren't comparable as whole frames: what their scenes held differed, and other systems' times moved by 10% to 200% between them. With only your own shark, the frame's median was 4.96 ms without and 5.00 ms with. Nothing was measured on a phone.

- **A shark with no turn loses its set [2026-11-14].** A shark's trails and emitters (about 42 instances) are destroyed once it has had no turn for `SwimFxConfig.IDLE_KEEP` 12 s (off screen, drawn at rest, or one too many for the level's `fxSharks`), longer than its slowest bubble lasts, and made again the next time it has one. Until then a shark that had ever left a trail kept its set while it was there: at the lowest level, one shark's in use and up to 19 kept.

## Invariants

- Nothing here changes what happens in the game: no effect is read by movement, eating or the server.
- A shark that can't be on screen, or is drawn at rest, has no ribbon switched on.
- No ribbon is on in the air.
- Nothing is emitted by `Rate`.
- What an emitter holds for all its live particles at once (Size, Squash, Transparency, Acceleration, Drag) is set when the shark is sized, never between bubbles.

## Tests

- `python tools/swimfx_playtest.py [window]`: at rest no ribbons; swimming, ribbons off the fins, faint, none off the first dorsal and one off the second (since 2026-11-13); boosting, bright ribbons and a burst; a bite's bubbles; the rider's breath; fewer ribbons at quality 0 than 3; none in the air; no script errors. 9 of 9 in a local copy of Test1 in Studio and offline in ree (`python tools/offline.py swimfx_playtest.py`, in `offline.py all`), 2026-11-12. It checks that effects come and go when they should; how they look is for its shots and a person.
- In Test1 itself, in Studio, 2026-11-12, with the uploaded textures: 9 of 9.
- 2026-11-13, with the fainter ribbons and none off the first dorsal: 10 of 10 offline (`offline.py all`) and in a local copy of Test1 in Studio (`DebugFxTrails` read `PectoralL2,PectoralR2,Dorsal2,TailUpper,TailLower` on the lemon shark), and 10 of 10 in Test1 once installed there. How faint is enough is the user's to judge in play.
- 2026-11-14, with the bands and the ring of bubbles: 10 of 10 offline (`offline.py all`, 268 of 268) and in a local copy of Test1 in Studio. Shots of the trail and the ring from behind and from the side in `tools/shots/bubbles/`: `bands1/` with the flipbook from Studio's content folder, `fallback1/` with the uploaded sheet, `flip_vs_uploaded.png` the two side by side.
- In Test1 itself once installed, 2026-11-14, with the flipbook uploaded: 10 of 10. Its client loads the flipbook (`ContentProvider`: Success) and all thirteen bubble emitters of a shark (five bands, eight points of the ring) play it as an 8 × 8 flipbook; the trail and the ring drawn there: `tools/shots/bubbles/test1_uploaded/`.
- `tools/shots/underwater/`: the shark at rest, swimming, boosting and leaping, before and after, from the chase camera and beside it.

## Open questions

- In Test1 since 2026-11-12, with everything else on disk, at the user's "try to make sure test 1 has all the latest additions, then i'll publish". Publishing it is theirs.
- Not seen on a phone. Trails and particles are see-through layers, which phones pay most for; the numbers per quality level are guesses until one is measured.
- Whether five bands give rises varied enough is the user's to judge in play: within a band, bubbles end up rising together. More bands would be more emitters.
- The bands, the flipbook and the ring of bubbles are in Test1 since 2026-11-14, at the user's "upload and install". Publishing it is theirs.
- Whether Trails draw at the lowest graphics levels wasn't checked.
- A big shark's tail ribbons wave widely. Whether they should be straighter (hung from the tail's base, not its tips) is the user's to judge in play.
- Other creatures (hunters, NPC sharks, fish) leave nothing.
- The reference's small drifting fish and the light on the surface overhead are other systems' ([fish-simulation](fish-simulation.md), [rendering](rendering.md#depth-zones-proposed)); the drifting bubbles there were made bolder with this.

## History

- 2026-11-14 — A shark's trails and emitters are destroyed after 12 s without a turn (`IDLE_KEEP`) and made again when it next has one — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-14 — A sixth, giant band of tail bubbles, the biggest 4 times the biggest before, and bubbles let go only where they have room to rise under the surface — the user: "Make the possible max size of the ambient bubbles 4x bigger". The map's drifting bubbles round the camera, which the map's own code calls the ambient bubbles, got the same in [water](water.md).
- 2026-11-14 — The bubble flipbook was uploaded at the user's "upload and install", and every bubble plays it; the bubbles and the ring of bubbles went into Test1.
- 2026-11-14 — Bubbles of every size in five bands, each its own emitter, from specks to huge, rising faster the bigger they are; a sixty-four-frame bubble flipbook painted (not uploaded); the boost's ring a ring of bubbles from eight points; the large wobbling bubbles and the ring of foam gone — the user: "make the ambient bubbles able to be different sizes, make the bubble texture/flipbook more realistic, and make the rings rings of bubbles", "like ambient bubbles can have larger bubbles or slightly smaller than now, a wide range", then "looked like the bubbles were flickering different sizes" (one emitter's Size changed between bubbles, which changes them all: fixed by the bands) and "make the bubbles rise at different speeds, just vary more in general. Look at the ambient bubbles in this video and their differences".
- 2026-11-13 — The ribbons let half as much show (`TRAIL_CLEAR` 0.775, 0.65, 0.54), and none comes off the first dorsal fin, in the middle of the back (`TRAIL_SKIP`); `DebugFxTrails` names the fins that trail, which `swimfx_playtest.py` checks — the user: "Make the swim trails 50% more transparent", "Remove swim trail from middle back fin".
- 2026-11-12 — The two painted textures were uploaded at the user's "upload all as much at once" and are the ribbons' streaks and the large bubbles; the effects went into Test1 with the rest of the game.
- 2026-11-12 — Added: ribbons off the fins, tail bubbles, the boost's ring and burst, bite bubbles and the rider's breath, from a video the user sent — "try to get underwater looking as good as this video with trails on the appropriate parts and realistic bubbles and particles on the correct places".
