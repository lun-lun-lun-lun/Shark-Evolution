# Every game event in Shark Evolution that needs a sound effect, from the repository, checked against the genre

Research date 2026-11-07. Read only: nothing in the repository was changed except this notes file. Links to repository files are relative to this file (`../../` is the repository root).

Status labels used throughout:

- **BUILT**: in `src/` and running in the game (Place1 or the default place).
- **BUILT, STAND-IN**: built in `src/client/Hud`, but driven by made-up client data in `Hud/StandIn.luau` (items, hotbar contents, backpack, shop, selling, cash, quests).
- **PROTOTYPE**: only in `prototypes/` (the map and the water). Place1 runs it next to the game. The game's own place has stand-ins instead.
- **MOCKUP**: only in the HUD v2 browser mockup, `prototypes/hud-v2/index.html`.
- **SPEC**: written in the wiki, but no code.
- **NOT DESIGNED**: the wiki lists it as undecided.
- **[S]** marks a suggestion of mine: a sound, or a sound-worthy moment, that the wiki doesn't describe.

The game has no sound effects at all yet. The wiki lists them as "Not designed yet" ([README](../../wiki/README.md)), and a search of `src/` for sound, sfx, audio, haptic and vibrat finds nothing. So every sound below is proposed. The events, timings and numbers come from the wiki and the code.

## 1. Every event that should make a sound, by group: built or planned, exactly when, how often, who hears it, what changes it, and what it must tell the player

### Takeaway
The game already has a dense, exactly timed set of sound-worthy events. The richest are:

- the bite cycle: hold and thrash, tear, throw, yank, nick, needs, death, the last chunk eaten, loose bones falling;
- suction and swallowing;
- leaps, belly flops and dives, which already compute size and strength;
- land hops;
- the boost dash and roll;
- creatures fighting back and gripping the shark;
- hunters;
- the HUD v2 controls, whose mockup already has an 18-sound palette.

Many of these events reach every player through the network, so other players can hear them in 3D. Several of the moments the developer asked about don't exist as mechanics yet: cage-specific behaviour, nets, harpoons, torpedoes, mine explosions, hazard stings, eat combos, weather and riding. They must be marked as planned, or as not designed.

### Cited Findings

#### 1A. Where sound already appears in the specs
- The bite flow's first step says the client should "Play the chomp and hide the target straight away". The client shows an eat before the server confirms it, so the eat sound is predicted locally — [eating-and-bites#flow-decided](../../wiki/systems/eating-and-bites.md#flow-decided)
- "Every successful eat plays a `HapticEffect` pulse (not built yet)" — [input-and-controls#actions-decided](../../wiki/systems/input-and-controls.md#actions-decided)
- Eating plays no music. The user, 2026-11-07: "eating a fish shouldnt play a thing because its gonna be discordant when youre eating so many fish already". "Eating's sounds are sound effects, which aren't designed." — [music#eating-decided](../../wiki/systems/music.md#eating-decided)
- UI sounds are specified as a pattern, in the HUD v2 "Every input answers" table:
  - hover "ticks quietly";
  - press: "a low click plays";
  - tap: "a higher click plays";
  - hold: "a chime, a 16 ms buzz";
  - refused: "It shakes, a low buzz plays".
  
  The game's sounds would be uploaded audio assets under the upload rules — [ui#every-input-answers-proposed](../../wiki/systems/ui.md#every-input-answers-proposed)
- The built HUD's Settings window has "no Sounds row (the HUD has no sounds yet)" — [ui#hud-v2-in-the-game-built](../../wiki/systems/ui.md#hud-v2-in-the-game-built)
- The HUD v2 mockup synthesises 18 named sounds with Web Audio and plays them on its events: hover, press, tap, hold, open, close, deny, coin, eat, tier, quest, tick, whistle, lift, drop, hurt, ping, splash — [prototypes/hud-v2/index.html:956-1005](../../prototypes/hud-v2/index.html)
  - Its `eat` is three rising sine sweeps and its `tier` five triangle notes, C5 to E6. Both are pitched notes, the kind the user called discordant for eating in the music demo — [index.html:989-990](../../prototypes/hud-v2/index.html); [music#eating-decided](../../wiki/systems/music.md#eating-decided)

#### 1B. The shark's own movement (BUILT unless marked)
Speeds at the reference lemon shark, 7.9 studs:

- cruise 0, swim 30, boost 54 and dash 78 studs/s, turning at 5.4 rad/s;
- an XXL shark at 75.5 studs swims 93, boosts 167 and dashes 241, turning at 2.74.

Speeds scale with length^0.5 and turn rates with length^−0.3. Growing moves a shark half way, on a log scale, toward how one built that size moves — [shark-movement#size-proposed](../../wiki/systems/shark-movement.md#size-proposed); [growth#the-drawn-size-proposed](../../wiki/systems/growth.md#the-drawn-size-proposed)

| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| Swimming | BUILT | Continuous. The tail beats once per stride, so the beat follows speed in body lengths; big sharks beat slowly | Always | Own; others nearby (their speed is read from the root's velocity, eased at 12/s) | Speed; length (big sharks read big from a slow beat); species style | Effort and speed. [S] a water-rush bed by speed, with tail swishes on the beat | [shark-movement#size-proposed](../../wiki/systems/shark-movement.md#size-proposed); [animation](../../wiki/systems/animation.md) (Swimming body) |
| Gliding to a stop (stick let go) | BUILT | `CRUISE_SPEED` 0: about 40% of the speed is left after 0.5 s, stopped within 3 s | Often | Own | — | [S] the rush fades | [shark-movement#swim-step-decided](../../wiki/systems/shark-movement.md#swim-step-decided) |
| Turning, carving, braking fins | BUILT | Turning closes at `TURN_RESPONSE` 7/s, up to the turn rate. Pectorals flare forward to brake at a slowing of 1.5 body lengths/s² | Constant | Own | Turn rate; size | [S] a soft swish on hard turns | [animation](../../wiki/systems/animation.md) (Pectoral jobs) |
| Turning round (half loop, split-S) | BUILT | The stick wants more than 150° away. The shark turns through a half loop, under, or over the top when looking down steeply, holding its depth | Per input | Own | — | [S] a bigger whoosh | [shark-movement#swim-step-decided](../../wiki/systems/shark-movement.md#swim-step-decided) |
| Boost press: dash | BUILT | A press with the meter above 0 starts boosting. With the meter at `BOOST_DASH_COST` 0.1 or more, it also dashes up to `dashSpeed`. No dash in the air or on land | Per press | Own. Others' boosts are read when their eased boost passes 0.5 | Size (dash 78 to 241 studs/s); field of view widens to `BOOST_FOV` | A burst of speed. The camera's field of view widens; the face focuses | [shark-movement#boost-decided](../../wiki/systems/shark-movement.md#boost-decided); [shark-movement#camera-proposed](../../wiki/systems/shark-movement.md#camera-proposed) |
| Boost held | BUILT | Drains `BOOST_DRAIN` 0.22/s. A full meter gives a dash plus about 4.1 s of boost. The jaw opens to 10° and the pectorals tuck 18° | Up to about 4 s at a time | Own; others | Size | [S] a sustained loop; stops when released or empty | [shark-movement#boost-decided](../../wiki/systems/shark-movement.md#boost-decided); [animation](../../wiki/systems/animation.md) |
| Boost meter runs out | BUILT, no UI event | At 0 boosting stops, and doesn't restart until Boost is pressed again. The HUD only turns the meter's segments to the warning colour below 25% | Per boost | Own | — | [S] an "empty" cue, so a held button that stops working isn't silent | [shark-movement#boost-decided](../../wiki/systems/shark-movement.md#boost-decided); [Hud.luau:279-295](../../src/client/Hud/Hud.luau) |
| Boost meter refilled | BUILT, no event | Refills at 0.2/s (5 s from empty), starting 1.2 s after boosting stops | Per boost | Own | — | [S] an optional "ready" cue | [shark-movement#constants-proposed](../../wiki/systems/shark-movement.md#constants-proposed) |
| Boost roll | BUILT | Starting a boost under water plays the `roll` move (0.7 s, a barrel roll), at most once every `BOOST_ROLL_COOLDOWN` 3 s. Only for sharks drawn swimming | At most once every 3 s | Own; others (from their eased boost) | Size | [S] a corkscrew swish, also limited to once every 3 s | [animation](../../wiki/systems/animation.md) (Boost roll); [SharkLooks.luau:47-52, 414-419](../../src/client/Look/SharkLooks.luau) |
| Leaving the water (leap, breach) | BUILT movement; splash is PROTOTYPE | The shark's centre rises above the swell while rising. A leap needs `LEAP_MIN_RISE` 8 studs/s (scaled): from about 9° up boosting, about 16° swimming. The splash is "the skirt dragged up round the body", one share per probe, with no bubbles. A leap out also raises a mound in the water (heave) | Per leap | Own; others within the fog distance (splashes are detected at 30 Hz for every such shark, with no network) | Volume (weight), vertical speed | Breaking the surface | [shark-movement#airborne-decided](../../wiki/systems/shark-movement.md#airborne-decided); [water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed) |
| Airborne: flips and spins | BUILT | Move pitches up to 6.5 rad/s and rolls up to 7.5 rad/s. A held spin winds up to 2.5× after 1 s and 4× from 2 s, and the body curls into a wheel from 1.3× its base spin, fully at 3.5×. A straight-up boost leap rises about 12 studs and lasts about 1.3 s at `AIR_GRAVITY` 55 | Per leap | Own; others (their spin is read from the root's angular velocity) | Spin rate; air time | [S] wind and air whoosh rising with spin rate; the open-air mix | [shark-movement#airborne-decided](../../wiki/systems/shark-movement.md#airborne-decided); [animation](../../wiki/systems/animation.md) (Wheel curl) |
| Re-entry: clean dive, in-between, belly flop | Movement BUILT; splash PROTOTYPE (Place1) | Each of 3 body probes (snout, middle, tail) flips side across the drawn surface. There's a splash if its vertical speed is at least `SPLASH_MIN_SPEED` 8 studs/s, at most once per `SPLASH_COOLDOWN` 0.3 s per shark. `slap` (the sine between body and velocity) picks the style: under 1/3 a **dive** (one crown from the first probe, 1.6× bubbles, then a **jet** 0.3 s × √k after the tail goes in); from 2/3 a **belly flop** (a splash at every probe along the body, a wide low wall, 1.8× mist) | Per landing | Own; others within the fog distance | Strength `s` = vertical speed / (60 × √(length/7.9)); weight from `Volume` (`k`); dive vs flop | Size and how it landed. The developer asked for splashes "equivalent to the size/weight of the shark" and for "belly flop or a good head first dive in" | [water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed); [water constants](../../wiki/systems/water.md#constants-proposed) |
| Re-entry heave (the water dents) | PROTOTYPE | At an entry's first probe with enough strength. The dent forms in about 0.18 s × √k, rebounds, and a ring runs out. At strength 0.8, a flop dents 1.1 studs for a lemon shark (0.4 diving), 5.4 for a great white and 13 for a megalodon | Per strong entry | Own and nearby | Weight (`M`) | [S] a deep whump for big sharks. Phone speakers can't carry low bass, so the weight needs mid-range content | [water#heave-tiers-12-proposed](../../wiki/systems/water.md#heave-tiers-12-proposed); [music#layers-proposed](../../wiki/systems/music.md#layers-proposed) |
| Thrown water droplets landing | PROTOTYPE | Each splash throws `DROPLET_COUNT` blobs on ballistic arcs. Each goes back to the pool where it falls through the drawn surface | Per splash | Nearby | Splash size | [S] tiny plops, very quiet | [water#thrown-water-prototype](../../wiki/systems/water.md#thrown-water-prototype) |
| Skimming just under the surface | BUILT movement; wake PROTOTYPE | A shark rising slower than `leapMinRise` rides `SKIM_DEPTH` 0.3 body lengths under the swell | Often | Own; others near the camera | Speed | [S] a surface-cutting layer (see Wakes) | [shark-movement#swim-step-decided](../../wiki/systems/shark-movement.md#swim-step-decided) |
| Wake: a V of ridges, then white water | PROTOTYPE | The shark's middle is within half a body of the surface. A V of ridges from `WAKE_MIN_SPEED` 6 studs/s × pace; white water and snout spray from `WAKE_FOAM_SPEED` 40 studs/s × pace (between swimming, 34, and boosting, 61). Speed is smoothed over 0.1 s | Continuous near the surface | Own; others near the camera | Speed; size (V half-width 8.4 studs for a lemon shark, 40 for a great white, 100 for a megalodon) | [S] a surface-wash loop whose layers follow those two thresholds | [water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed) |
| Bubble trail | PROTOTYPE | More than 5 bodies under the surface and faster than 25 studs/s × pace: one bubble every 2 × size^0.6 studs, at most 6 a frame | Fast deep swimming | Own; others near the camera | Speed, size | [S] a fizz layer when deep and fast | [water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed) |
| The camera crosses the surface | PROTOTYPE | The camera passes `CROSSING_HYSTERESIS` 0.5 studs beyond the drawn surface. The look switches at once, a blur pulses from size 6 to 0 over 0.3 s, and going under plays 30 bubbles in front of the camera | Every leap the camera follows, plus diving or surfacing near the top | Own (the camera) | — | [S] the natural point to switch between an above-water and an underwater mix | [water#crossing-the-surface-proposed](../../wiki/systems/water.md#crossing-the-surface-proposed) |
| Coming onto land | BUILT | Out of the water and touching the ground, from a ray every physics step. Getting ashore takes a leap, since the shore's terraces stop a swimming shark | Rare | Own; others (a ray every 0.1 s) | Size | [S] a landing thud on sand | [shark-movement#on-land-decided](../../wiki/systems/shark-movement.md#on-land-decided) |
| Hopping and wiggling on land | BUILT | While the stick is pushed and the shark faces within 50° of it: a hop every 0.5 s × k^0.5 (1.6 s at XXL), 0.15 lengths up and 0.5 on (1.2 studs up and 4 on at the reference size). Boost doubles a hop for 0.1 of the meter. The tail thrashes on its belly, harder while hopping; the face goes wide-eyed | 0.6 to 2 hops/s | Own; others | Size (hop interval and weight); boost hop | Stranded and out of water. [S] a slap or flop per landing, and wet flapping | [shark-movement#on-land-decided](../../wiki/systems/shark-movement.md#on-land-decided); [animation](../../wiki/systems/animation.md) (On land) |
| Back into the water from land | BUILT | Swims again once `LAND_WET` 0.15 lengths under the swell | Rare | Own; others | — | [S] a small splash, probably the probes' own | [shark-movement#on-land-decided](../../wiki/systems/shark-movement.md#on-land-decided) |
| Sliding along the seabed or a wall | BUILT physics, no event | Friction 0, so a shark slides; the engine stops it at walls | Common in the reefs and channels | Own | — | [S] a scrape or bump. No event exists to hook it | [shark-movement#body-decided](../../wiki/systems/shark-movement.md#body-decided) |
| Sharks passing through each other | BUILT | Shark-to-shark collisions are off (`Sharks` collision group) | — | — | — | No collision sound: they never touch | [shark-movement#ownership-decided](../../wiki/systems/shark-movement.md#ownership-decided) |
| Reset | BUILT | Roblox's reset button → `RequestReset` → back at the start (the lagoon); at most once every 3 s (`RESET_COOLDOWN`) | Rare | Own | — | [S] a soft "back to start" cue | [shark-movement#reset-decided](../../wiki/systems/shark-movement.md#reset-decided) |
| Server pull-back after a movement violation | BUILT | Through `SharkService.teleport`; on the client the shark stops dead | Rare; may hit honest players on bad networks | Own | — | [S] better silent, so it isn't advertised | [shark-movement#server-checks-decided](../../wiki/systems/shark-movement.md#server-checks-decided) |
| Signature moves (tail slap, thresher whip, ambush strike, goblin slingshot, cookiecutter spin, corkscrew, open-mouthed feed, hunch, breach) | Animations BUILT; no gameplay trigger | Studio keys `Ctrl+1`–`7` only. "breaches and the signatures wait for their gameplay" | — | — | Species | SPEC/NOT DESIGNED as events. [S] a tail slap at the surface is a strong sound if it ever becomes gameplay | [animation](../../wiki/systems/animation.md) (Moves, Open questions) |
| Camera: zoom to first person, shift lock toggle (PC) | BUILT | Zoom by the wheel or a pinch; first person below `FIRST_PERSON` body lengths; Shift toggles shift lock | Per input | Own | — | [S] probably silent | [shark-movement#camera-proposed](../../wiki/systems/shark-movement.md#camera-proposed) |

#### 1C. Eating whole: suction and swallowing (BUILT)
| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| Too small to notice (`ignore`) | BUILT | Length ratio r under 0.05: not drawn at all, and claims on it are refused | — | — | — | No sound: it doesn't exist for that shark | [eating-and-bites#how-prey-is-eaten-proposed](../../wiki/systems/eating-and-bites.md#how-prey-is-eaten-proposed) |
| Suction snap (r under 0.35) | BUILT | Every frame, snap prey whose sphere reaches the suction cone (`SUCK_REACH` 0.4 lengths, 40°) is hidden. A copy flies into the mouth over `SUCK_TIME` 0.18 s, shrinking to 40%. It's claimed, and the bite move plays, at most every `BITE_MOVE_COOLDOWN` 0.3 s | Bursts: schools are at most 5 fish, so a pass can take a whole school in moments. Claims are capped by a bucket of `EAT_BURST` 20, refilling at 15/s. Holding the top size on small prey takes about 7.2 a second | Own, at once (predicted). Others: `FishAlive` tells everyone who ate, so their client bleeds the fish there and the eater's shark plays its bite | Prey size (r), shark size | Food gained. Must stay quiet and varied: the user found eat notes "discordant". [S] a slurp/gulp, rate-limited (the bite move's 0.3 s gives a natural limit) | [eating-and-bites#suction-proposed](../../wiki/systems/eating-and-bites.md#suction-proposed); [growth#mass-and-the-growth-fraction-proposed](../../wiki/systems/growth.md#mass-and-the-growth-fraction-proposed); [Eating.luau:973-985](../../src/client/Eating/Eating.luau) |
| Swallowed whole (r from 0.35 to the top of the shark's rung, below 0.9 of its real size) | BUILT | Bitten on its own: within `BITE_REACH` 0.6 lengths and a 50° cone, every `BITE_COOLDOWN` 0.4 s. A copy flies into the mouth over 2 × `SUCK_TIME` (0.36 s). The bite move plays, and 6 blocky blood cubes fly out and fade over 0.8 s | At most 2.5/s | Own (predicted); others via `FishAlive` | Prey mass; one swallow adds at most 35% of the shark's mass (`SWALLOW_GAIN`) | A bigger gulp. Examples: a starter swallows an ocean sunfish whole; from M a shark swallows a person whole "in a burst of blocky blood"; a great white swallows the whole shark-cage tour boat | [eating-and-bites#how-prey-is-eaten-proposed](../../wiki/systems/eating-and-bites.md#how-prey-is-eaten-proposed); [eating-and-bites#eat-effect-decided](../../wiki/systems/eating-and-bites.md#eat-effect-decided); [food-chain#prey-values-proposed](../../wiki/systems/food-chain.md#prey-values-proposed) |
| `EATEN`: the server confirms | BUILT | `EatResult` code 1 shows a "+3.0%" popup rising in aqua over 0.9 s, and the size ring sloshes (`slosh(3)`) | Per eat | Own only | Growth gained (a reef fish adds 3.0% to a base lemon shark, 0.3% at g 0.7) | [S] the reward cue could wait for this rather than play with the predicted chomp | [Eating.luau:803-811](../../src/client/Eating/Eating.luau); [Hud.luau:543-549](../../src/client/Hud/Hud.luau) |
| `REJECTED` | BUILT | The fish reappears on the eater's screen | Very rare: none of 15,795 claims were rejected in simulation | Own | — | [S] none: the chomp already played | [eating-and-bites#how-old-a-claim-can-be-decided](../../wiki/systems/eating-and-bites.md#how-old-a-claim-can-be-decided) |
| `HUNTER_KILLED`: a hunter swallowed whole | BUILT | A shark at the hunter's "eaten from" class or above, with the hunter below the top of its rung | Rare | Own | Hunter kind | A reward, and the threat is gone | [hunters#biting-back-proposed](../../wiki/systems/hunters.md#biting-back-proposed) |
| "Needs M": too big, or too dangerous | BUILT | Prey with gap 7 or more (`BOUNCE_GAP`) touches the mouth, or a hazard or hunter after you below its `needs`. A dim popup, at most once per `NEEDS_COOLDOWN` 1.5 s. No bite | At most one per 1.5 s | Own | Class needed | Blocked, and which class it takes. [S] a soft deny thunk, distinct from a nick | [eating-and-bites#how-prey-is-eaten-proposed](../../wiki/systems/eating-and-bites.md#how-prey-is-eaten-proposed); [Eating.luau:490-492, 935-936](../../src/client/Eating/Eating.luau) |
| Eat combos, frenzy, multiplier | NOT DESIGNED | No combo or frenzy mechanic appears anywhere in the wiki | — | — | — | Don't invent one. Hungry Shark's Gold Rush is the genre's example | [README](../../wiki/README.md) (Not designed yet) |
| Golden prey eaten | SPEC [decided], not built | "a rare golden version of any prey, worth a bonus", shiny metal. Golden prey appears in the code only in the HUD's stand-in catches | Rare | Own | — | A bonus. [S] a sparkle on eating, a shimmer nearby (spec alert: "Golden reef fish nearby" within 120 studs) | [food-chain#release-set-decided](../../wiki/systems/food-chain.md#release-set-decided); [ui#alerts-proposed](../../wiki/systems/ui.md#alerts-proposed) |

#### 1D. Fights: holding, thrashing, tearing, throwing, the yank, nicks (BUILT; music already goes to its `charge` state during a fight)
| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| Hold starts (`GRABBED`, or `LATCHED` on something already bitten) | BUILT | Bitten by its real body (`FIGHT_REACH` 0.2 lengths), drawn in the jaws at once (predicted). The bite move plays, the jaw clamps to 14°, and the thrash eases in at 14/s | One per bite; a fight is about 3 to 4 bites at equal size | Own; others see it held (`Wounded` with `FLAG_HELD` goes to everyone) | Gap (0 to 3), bite weight 0.3 to 1 | Got hold. [S] a hard clamp | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |
| Thrash while held | BUILT | For `TEAR_TIME` × (length/7.9)^0.2, plus a round trip: 0.8 s at gap 0, 0.95, 1.1 and 1.25 s at gap 3. The head whips ±36° at 4.2 Hz, the body bends ±16° and rolls ±20°. The prey curls ±22° at 3.2 Hz and twists ±30°. Two blood cubes spurt every 0.12 s (none from people). The view shakes at `THRASH_SHAKE` 0.45 × the bite's weight | Continuous for about 1 s, every bite | Own; others nearby (the held prey is drawn on every client) | Bite weight; tug share; prey kind | A struggle. [S] a thrash loop: wet chewing, water churn, and the prey's struggle, intensity by weight | [animation](../../wiki/systems/animation.md) (Thrash); [sections-and-skeletons#drawing-proposed](../../wiki/systems/sections-and-skeletons.md#drawing-proposed) |
| The tug: dragged, or towed | BUILT | Each side's pull is mass^(2/3) × speed. Under a share of `TOW_AT` 0.55 the prey hangs from the shark's jaws; from 0.55 the shark hangs from the prey and is towed. Examples for a lemon shark: a barracuda 0.24, a calm mini-sub 0.62 (it tows), a cachalot 0.99. The stick still turns the shark at `DRAG_TURN` 0.45 | During every hold | Own | Share; who tows whom; boosting pulls harder | Who's winning. [S] a strain layer; being towed sounds different from towing | [eating-and-bites#the-tug-proposed](../../wiki/systems/eating-and-bites.md#the-tug-proposed); [shark-movement#the-tug-proposed](../../wiki/systems/shark-movement.md#the-tug-proposed) |
| Joined at the bite: thrown about by size and strength | BUILT | The bitten spot swings with the ring it's on, and the shark moves by the prey's throw share. For a base lemon shark: a sunfish 10%, a sea turtle 18%, a barracuda 24%, another lemon shark 50%, an orca 83%, a great white 98%, a cretoxyrhina 100%. Grown 3×: 1%, 1%, 2%, 6%, 24%, 76%, 93% | During holds | Own | Throw share | [S] the swing's speed could drive swooshes | [eating-and-bites#the-tug-proposed](../../wiki/systems/eating-and-bites.md#the-tug-proposed) |
| Tear (`TORE`): a chunk comes off | BUILT | The server's time. A portion comes off near the bite point: 0.25 of the body at gap 0, 0.118, 0.056, 0.026 at gap 3; always at least one chunk. It flies to the jaws in `RIP_TIME` 0.16 s and stays `RIP_HOLD` 0.34 s, then is swallowed. The prey spasms. A gore burst of 28 cubes, plus a smaller one at the mouth. The view kicks at `TEAR_KICK` 0.75 × weight. A "+x%" popup | About every 2 s in a fight (hold, throw, the 0.8 s `REBITE` lockout, then back to it) | Own (`TORE` goes to the eater); others see the chunk fly and the gore (`Wounded` to everyone, drawn by `CarcassLooks`) | Portion; bite weight; material, from what it spills | The payoff. [S] the biggest bite sound: a rip and crunch by material, synced to the camera kick | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed); [sections-and-skeletons#drawing-proposed](../../wiki/systems/sections-and-skeletons.md#drawing-proposed); [CarcassLooks.luau:504-522](../../src/client/Eating/CarcassLooks.luau) |
| Thrown out of the mouth | BUILT | Flung forward and to the side the head last swung, at 3 lengths/s (18 to 80 studs/s), slowing over 0.4 s and tumbling once over 0.9 s. Something too heavy to hang isn't thrown; the shark is flung off instead | Per tear | Everyone nearby | Prey size | [S] a whoosh through the water, scaled by size | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |
| Yanked away (recoil) | BUILT | Shoved for `RECOIL_TIME` 0.45 s at 1.6× its swim speed, to the side the prey wasn't thrown and 0.55 as far back. Plays `bite` then `dodge` (a C-start) | Per tear | Own (others see it move) | Size | [S] a whoosh | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed); [Eating.luau:199-212](../../src/client/Eating/Eating.luau) |
| Nick (gap 4 to 6): a sliver, then a bounce | BUILT | Too big to hold: the bite takes a sliver (`CHUNK` 0.002 of the shark's body in food) and the shark bounces off (`NICK_RECOIL` 0.6; kick `NICK_KICK` 0.45 × weight). "+0.xx%" popup. A fighter jet is always a nick for a shark that can't swallow it | Per bite on a giant | Own; others see any chunk fly | Gap | A scratch: too big to fight. [S] a glancing scrape and bounce, clearly weaker than a tear | [eating-and-bites#how-prey-is-eaten-proposed](../../wiki/systems/eating-and-bites.md#how-prey-is-eaten-proposed); [Eating.luau:862-890](../../src/client/Eating/Eating.luau) |
| Released with no bite (`RELEASED`) | BUILT | Something hit the shark, the server moved it, or another shark ate the prey. No popup | Occasional | Own | — | [S] a short lost-grip cue, or silence | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |
| Prey dies | BUILT | Down to `DEATH_SHARE` 0.35 of its body, or the head gone (a person at 0.55). It falls apart: bare rings and all but the biggest stretch of flesh fall away. What's left sinks at 0.12 lengths/s, rolling over in 2.2 s, for `CARCASS_TIME` 25 s, for anyone to finish | Per kill | Everyone nearby | Prey size and kind | A kill. [S] a final crunch, then pieces falling | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |
| Biting a carcass | BUILT | `TEAR_DEAD` 0.35 s hold, thrown half as far, dragging at 0.6 of its strength. It doesn't fight | Per bite | Own; others | — | [S] a quicker, slacker bite | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |
| `FINISHED`: the last chunk eaten | BUILT | Told `FINISHED`; what's left of its bones falls apart and fades over the last `BONE_FADE` 1 s of `BONES_TIME` 5.5 s. If the remainder went down whole (`FLAG_SWALLOWED`), its bones go too. "A person goes in a burst" | Per finish | Own; others (`FLAG_GONE`) | — | Finished. [S] a gulp | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed); [Eating.luau:892-904](../../src/client/Eating/Eating.luau) |
| A second shark scavenges | BUILT | A second shark biting prey another holds takes `SCAVENGE` 0.5 of the portion at once and doesn't hold on | Multiplayer | Everyone nearby | — | [S] a quick snatch | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |
| Wounded prey bleeding | BUILT (visual) | One cube every 0.45 s (every 0.12 s for 1.5 s after a chunk comes off), within 160 studs | Continuous while wounded | Nearby | — | [S] probably silent; perhaps faint panic in the creature's own sounds | [eating-and-bites#eat-effect-decided](../../wiki/systems/eating-and-bites.md#eat-effect-decided) |
| Wounded prey heals and rejoins its school | BUILT | Left alone for 30 s with no shark within 60 studs | — | — | — | Silent | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |

#### 1E. What comes apart: chunks, skeletons, loose bones, limbs (BUILT; 68 parts meshes are in Roblox and in Place1)
| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| A chunk is torn off | BUILT | See Tear. A model has about 12 chunks, from 3 (under 4 studs) up to 30 (400 studs and up). A limbed model (crab, squid, brute) has up to 16 limb pieces; a piece hanging from a limb goes with it | Per tear | Everyone nearby (at most 8 carcasses drawn, within 400 studs) | Model size; limb or body | [S] the material decides the sound: flesh, shell, metal | [sections-and-skeletons#chunks-proposed](../../wiki/systems/sections-and-skeletons.md#chunks-proposed) |
| A loose bone falls ("bone with nothing holding it") | BUILT (63 of the 68 imported meshes have the `L` bones) | When the chunk holding it is bitten off, even from a creature still alive: a fin's rays and spine, the upper tail lobe's column, a limb's rod, a whale's pelvis, a turtle's belly bars, gill covers, a squid's pen and beak, a wing's spar and ribs, **an engine**. At most 12 per model. It falls at 0.9 of the creature's length a second (6 to 30 studs/s), tumbling at 1 to 3 rad/s, lies still on the seabed, and is gone after `BONE_FALL_TIME` 5 s | Per tear that frees one | Everyone nearby | Material (cartilage, bone, shell, metal); size | [S] a soft tick or clatter when it lands on the seabed (it "lies still"); an engine block should thud | [sections-and-skeletons#bone-with-nothing-holding-it-proposed](../../wiki/systems/sections-and-skeletons.md#bone-with-nothing-holding-it-proposed) |
| Ring bones fall | BUILT | Alive: a bare ring past the last flesh at either end falls, so a tail bitten off drops its bones. Dead: each bare ring falls on its own and each stretch of flesh falls as one piece; only the biggest stays. All eaten: every ring falls on its own | At the death and the finish | Everyone nearby | — | [S] a cascade of small clatters, sinking | [sections-and-skeletons#bone-with-nothing-holding-it-proposed](../../wiki/systems/sections-and-skeletons.md#bone-with-nothing-holding-it-proposed) |
| Skull revealed | BUILT | The skull, with a copy of the teeth, waits out of sight until a head chunk goes | Per fight | — | — | Visual only | [sections-and-skeletons#drawing-proposed](../../wiki/systems/sections-and-skeletons.md#drawing-proposed) |
| A person loses a limb, or part of one (R6 and R15) | BUILT | Only a shark in class S fights a person. Shares: hand or foot 3%, forearm or shin 5%, upper arm or thigh 7%, head and body 40%. R15 hides the part; R6 shortens the limb from its far end. A copy of the part flies at the mouth. Head and body go last, in one swallow with the blood burst. Plain burst, no spurts. "Nothing is added to a person: no flesh and no bones show" | Per bite on a person | Everyone nearby | Rig | Content-sensitive: the riskiest thing in the game for the Mild label. [S] keep any sound as cartoonish as the visuals | [sections-and-skeletons#people-decided](../../wiki/systems/sections-and-skeletons.md#people-decided); [sections-and-skeletons#content-proposed](../../wiki/systems/sections-and-skeletons.md#content-proposed); [people#bitten-decided](../../wiki/systems/people.md#bitten-decided) |
| Big creatures swim on their bones near the camera | BUILT | Every 0.2 s up to `LIVE_MAX` 6 of the biggest-looking (NPC sharks, giants, barracuda hunters) swim on their skinned meshes | Continuous | Local view | Size | Visual only. [S] these are the natural 3D sound sources for big creature calls | [fish-simulation#drawing-proposed](../../wiki/systems/fish-simulation.md#drawing-proposed) |

#### 1F. Biting each kind of creature: what it is made of, what it spills, how each size bites it
- **What's inside** each kind of model:

  | Kind | Inside |
  |---|---|
  | Sharks | Cartilage: skull, jaws with teeth, gill arches, block vertebrae, fin radials |
  | Fish | Bone: skull, gill cover, column with ribs and spines |
  | Rays | A flat skull and radials across the disc |
  | Whales | A huge skull, big ribs, flipper bones |
  | Turtles | A roof of flat ribs over the backbone, belly bars |
  | Birds | Skull, keel, wing bones |
  | Crabs | The shell is the skeleton, with a rod down every limb |
  | Squid | No bones: a pen and a beak |
  | Jellies | Nothing hard |
  | Serpents | A long column with ribs |
  | Brutes | Skull, spine, ribs, limb rods |
  | Boats, subs, planes, ships | Frames from the hull's outline, a keel and stringers, an engine block; a sub's bulkheads; a plane's spars and ribs |

  — [sections-and-skeletons#whats-inside-proposed](../../wiki/systems/sections-and-skeletons.md#whats-inside-proposed)
- **What spills** from a bite (`EatConfig.SPILL`):
  - grey (150, 156, 160) from the mini-sub, attack sub, big sub, **shark cage**, cruise ship and aircraft carrier;
  - brown (150, 118, 84) from the fishing boat;
  - orange sparks (255, 176, 64) from the helicopter, fighter jet and airliner;
  - blue from crabs and squid, pale and cyan from jellies, green from Cthulhu, ink from the umibōzu;
  - everything else bleeds blocky red.

  The wiki: "grey or sparks from vehicles" — [EatConfig.luau:343-370](../../src/shared/Eating/EatConfig.luau); [sections-and-skeletons#flesh-proposed](../../wiki/systems/sections-and-skeletons.md#flesh-proposed)
- **The shark cage** ("Shark Tours") is a sunny cage-diving catamaran. Its galvanised steel cage hangs on two cables from a stern A-frame with a winch drum; the cage's bars are already bent by a bite and a shark's tooth is wedged in them. Plastic floats, life rings and a trampoline net sit between the bows. The watchers, crew and tourist are stand-ins that are never exported, so no people ride it in the game. Its rig can swing, crush or drop the cage on its own, but the game draws the whole model as one creature. The recipe's intent: "L sharks crush the cage; XL sharks smash the boat" — [art/models/shark-cage/recipe.py:1-36](../../art/models/shark-cage/recipe.py); [shark-cage/feedback.md](../../art/models/shark-cage/feedback.md)
- **The shark cage in play** is a surface calm-school species, L class, 35 studs. Its insides are `{'kind': 'boat', 'frames': 8}`. Its temper is none, so it carries on along its path when bitten, and it can tow the shark. How each shark bites it:

  | Shark | How it bites the cage |
  |---|---|
  | A starter lemon shark | A fight, 3 rungs up: the smallest portion, the longest thrash of 1.25 s |
  | The same lemon shark grown to L | A fight, 1 rung up |
  | The same lemon shark grown 3× | A fight |
  | A blacktip | A fight, 1 rung up |
  | A bull shark | A fight |
  | A great white, a whale shark, a megalodon | Swallows it whole |

  — [food-chain#prey-values-proposed](../../wiki/systems/food-chain.md#prey-values-proposed); [art/models/shark-cage/recipe.py:618](../../art/models/shark-cage/recipe.py); [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed)
- **Other vehicles:**

  | Vehicle | Habitat | Size and class | How it's bitten |
  |---|---|---|---|
  | Fishing boat | Surface | 32 studs, L | A fight from S up to bull size; whole from the whale shark |
  | Mini-sub | Open water | 11.8 studs, S | Flees when calm; a hunter, needs L |
  | Attack sub | Open water | 40.9 studs, L | Fights back; a hunter, needs SP |
  | Helicopter | Air, 50 to 120 studs up | 38.2 studs, L | A fight |
  | Fighter jet | Air, 150 to 300 up | 47.8 studs, XL; `fast` | A nick until a shark can swallow it |
  | Cruise ship, aircraft carrier | Surface, far out; rare | MG and G | Nick or can't for most sharks |
  | Airliner | Air, 400 to 700 up | SPL | — |
  | Big sub | Rare | H | — |

  The sea mine stands on its chain on the seabed and can never be bitten (needs ???) — [fish-simulation#habitats-proposed](../../wiki/systems/fish-simulation.md#habitats-proposed); [food-chain#prey-values-proposed](../../wiki/systems/food-chain.md#prey-values-proposed)
- **Living creatures in the bay**, by group (all calm-school species, `FishConfig.ORDER`):

  | Group | Species |
  |---|---|
  | Small fish | Sardine, reef fish, tuna, shrimp swarm |
  | Bigger fish | Barracuda, lionfish, stingray, ocean sunfish, pufferfish, leedsichthys |
  | Invertebrates | Jellyfish, volt jelly, squid, giant squid, hermit crab, giant crab |
  | Electric eel | — |
  | Turtles | Sea turtle, ancient turtle |
  | Whales | Orca, cachalot, Moby |
  | Birds | Seagulls, flying and resting |
  | NPC sharks | All 34 roster sharks, 2 of each, homed by tier |
  | People | Beach walker, beach idler, swimmer, diver, mermaid, siren |
  | Giants and monsters | Shark brute, Cthulhu (asleep on the Abyss floor), umibōzu, kraken, Lyngbakr, leviathan, Jörmungandr, SCP-169, -1128, -3000, -3700-1, -3700-2 |

  — [FishConfig.luau:1014-1102](../../src/shared/Fish/FishConfig.luau); [fish-simulation#habitats-proposed](../../wiki/systems/fish-simulation.md#habitats-proposed)
- **Never bitten apart**: reef fish, sardine, squid, hermit crab, seagull, tuna, jellyfish, pufferfish, electric eel and volt jelly. Every shark at every size swallows them whole or can't bite them, so they only ever need whole-eat sounds — [sections-and-skeletons#which-models-proposed](../../wiki/systems/sections-and-skeletons.md#which-models-proposed)
- **People are prey by class alone.** A shark in class S fights one, tearing limbs; from M, it swallows one whole. People weigh 1.5 studs³ (divers 2). Beach people stand on the ground or walk loops on Studport's beaches. Swimmers lie face down on the surface. Divers swim 6 to 90 studs down, mermaids 4 to 40, and sirens hang upright 10 to 90 down. People "hang still in the jaws, their walk or swim playing on" (a flail is an open question). No names are shown — [people#as-built-proposed](../../wiki/systems/people.md#as-built-proposed); [people#open-questions](../../wiki/systems/people.md#open-questions)
- **Hazards don't hurt yet.** Jellyfish and pufferfish need M, electric eels M, volt jellies L and sea mines ???. Below that they can't be bitten, but "they don't sting". There is no sting, shock, puff-up or explosion in the game — [food-chain#prey-values-proposed](../../wiki/systems/food-chain.md#prey-values-proposed)

#### 1G. Prey reactions: scattering, fighting back, charging, gripping the shark (BUILT 2026-11-07)
| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| A school scatters | BUILT | Server checks run 4×/s. A shark that could eat or bite the school's fish has its mouth within `SCATTER_SENSE` 1.2 lengths + 8 studs of the school's edge (17.5 studs for a starter); eating or biting one scatters the rest at once. `FishScatter` goes to everyone and begins 0.25 s later. Fish dart sideways 10 to 40 studs (5 drawn lengths), most of the way in 0.35 s, hold until 2 s, and are back by 4.5 s | Once per school per 6 s at most (`SCATTER_COOLDOWN`); schools are at most 5 | Everyone near the school (a reliable event to everyone) | Who flees: sardines, reef fish, tuna, pufferfish, squid, stingrays, sea turtles, shrimp swarms, mini-subs, people in the water (mermaids, sirens, swimmers, divers), resting seagulls | Prey noticed you. [S] a burst of fins or bubbles; for people a splashy panic (screams are a moderation risk, see 2); for resting gulls a flap; for a mini-sub a motor rev | [fish-simulation#scatter-decided](../../wiki/systems/fish-simulation.md#scatter-decided); [FishConfig.luau:1234-1274](../../src/shared/Fish/FishConfig.luau) |
| Wounded prey flees between bites | BUILT | Dashes at its flee speed (2.2× its cruise, 10 to 60 studs/s), slowing over 2.5 s to 0.3 of it, drawn bending 14° at 3 Hz. Something too big to care carries on along its path | Per tear | Everyone nearby | Size | [S] a quick swim-away | [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed) |
| A fighter turns on the shark | BUILT | Fighters are every NPC shark, the orca, barracuda, giant squid, giant crab, electric eel, shark brute and attack sub. Angry for `FIGHT_TIME` 15 s after its last bite. It swims off for 1.2 s, then **charges**: toward a point 0.3 s ahead of the shark at up to 1.1× what a shark its length swims (lemon shark 32.7, barracuda 37.3, orca 46.5, great white 70.3 studs/s, at most 90), handling at 0.7 of a player's turn and acceleration. A charge lasts up to 2.5 s and is re-aimed at most every 0.5 s. It gives up after 15 s or past 200 studs | During fights with fighters | Everyone nearby (`Wounded` with `FLAG_STEERED`) | Species, size | Danger coming at you, and fair to dodge. [S] a charge telegraph from the creature, in 3D | [eating-and-bites#fight-back-proposed](../../wiki/systems/eating-and-bites.md#fight-back-proposed) |
| It grips the shark ("bitten back") | BUILT | Its nose reaches within 0.45 of the shark's length plus half its own: it takes hold of the nearest point of the shark's body for the tear time of the gap (about 0.8 s at a starter's size). Its head whips ±24° at 2.6 Hz and it drags the shark by its share (a lemon shark on a lemon shark drags it half). The view shakes at 0.45 × (0.5 + share/2); blood spurts where the teeth are in. The shark lets go of what it held and can't bite back after a 0.5 s grace | Per creature bite | Everyone (`EnemyGrip` goes to everyone); the shark's owner feels it most | Biter's share and kind | You're caught. [S] a clamp plus a struggle loop, sounding different from your own bite | [eating-and-bites#bitten-back-proposed](../../wiki/systems/eating-and-bites.md#bitten-back-proposed) |
| `GRIP_TORE`: a piece of you comes away | BUILT | When its time's up: the shark is thrown off at 1.4× its swim speed for 0.45 s, the view kicked (`TEAR_KICK`), a burst of blood where it was bitten. Then `HURT` or `KILLED` | Per creature bite | Own (the result is the eater's); others see the throw and the blood | Damage by gap: 0.05, 0.08, 0.12, 0.15, then 0.2 of growth | Hurt. [S] a tear plus an impact | [eating-and-bites#bitten-back-proposed](../../wiki/systems/eating-and-bites.md#bitten-back-proposed); [Eating.luau:943](../../src/client/Eating/Eating.luau) |
| Prey that fights back by its own means | NOT BUILT | "stingray barbs, a marlin's bill, squid ink. Not built". The squid "escapes in an ink cloud" and the pufferfish "puffs up when chased", in the food chain's design only | — | — | — | Mark as planned | [eating-and-bites#open-questions](../../wiki/systems/eating-and-bites.md#open-questions); [food-chain#release-set-decided](../../wiki/systems/food-chain.md#release-set-decided) |

#### 1H. Being bitten, losing size (growth is health), dying, respawning
| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| `HURT` | BUILT | Code 9 with what hit you. A red flash round the screen's edge for 0.45 s and a "hit by a lemon shark" popup in red. The size ring's water flashes coral for 0.7 s and sloshes (`slosh(5)`) for a drop of more than 2% within a class | Per hit; up to every few seconds with 4 hunters on you | Own | Damage: barracuda 0.08, mini-sub 0.12, attack sub 0.15, fighters 0.05 to 0.2; the attacker's name | Health lost, and who did it. The mockup's `hurt` is a noise sweep plus a sawtooth, with a 60 ms buzz | [Eating.luau:949-970](../../src/client/Eating/Eating.luau); [growth#mass-and-the-growth-fraction-proposed](../../wiki/systems/growth.md#mass-and-the-growth-fraction-proposed); [hunters#kinds-proposed](../../wiki/systems/hunters.md#kinds-proposed) |
| At the base, one hit from death | BUILT rule; no cue | At g 0, any hit kills, except an equal fighting back, which can't kill | — | Own | — | [S] a "fragile" state cue. The spec's alert "Health low. Eat to heal." (priority 2, below 25%) isn't built; the mockup says "eat to heal" at g ≤ 5% | [growth#mass-and-the-growth-fraction-proposed](../../wiki/systems/growth.md#mass-and-the-growth-fraction-proposed); [ui#alerts-proposed](../../wiki/systems/ui.md#alerts-proposed) |
| Hunger: shrinking | BUILT (server) | Starts `HUNGER_DELAY` 3 s after the last eat; g falls 1/120 a second (all the way back from the top in 120 s; never kills). The server sets the `Hungry` attribute. The drawn length steps down every 1/28 of g, about every 4.3 s | Continuous whenever not eating | Own (attributes replicate, so others could too) | — | [S] a subtle cue when hunger starts, not one per step | [growth#mass-and-the-growth-fraction-proposed](../../wiki/systems/growth.md#mass-and-the-growth-fraction-proposed); [growth#what-clients-see-proposed](../../wiki/systems/growth.md#what-clients-see-proposed) |
| Shrinking back a class | BUILT, no hook | The size ring's letter changes silently (no branch for a class down) | Rare | Own | — | [S] a downward cue | [SizeRing.luau:229-245](../../src/client/Hud/SizeRing.luau) |
| `KILLED`: eaten, back to the start | BUILT | A hit bigger than the growth left. Toast "eaten by a barracuda. back to the start" for 3 s. The server moves the shark to the start (the lagoon) at its base, and nothing can hurt it for `SPAWN_SAFE` 3 s. Music's death sting cuts the layers and plays a gong, a low note and a falling line (9 s); the layers come back after 7 s | Per death | Own (others see only a teleport) | Killer's name | Death. The music already marks it: SFX must not fight the sting | [growth#mass-and-the-growth-fraction-proposed](../../wiki/systems/growth.md#mass-and-the-growth-fraction-proposed); [music#stings-proposed](../../wiki/systems/music.md#stings-proposed); [eating-and-bites#eat-effect-decided](../../wiki/systems/eating-and-bites.md#eat-effect-decided) |
| Respawn at the start | BUILT | Teleported to the map's `SharkSpawn` in the lagoon, which by design has no threats placed in it | Per death or reset | Own | — | [S] a soft arrival | [shark-movement#where-sharks-start-proposed](../../wiki/systems/shark-movement.md#where-sharks-start-proposed); [map invariants](../../wiki/systems/map.md#invariants) |
| Death screen, cost of dying | NOT DESIGNED | "whether there's a death screen" is open | — | — | — | — | [growth#open-questions](../../wiki/systems/growth.md#open-questions) |

#### 1I. Growing and size tiers
| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| A growth step eases in | BUILT | 28 steps from base to 3×, each about 4% of length. A new `Length` eases in over about 1 s (`GROW_EASE` 4/s) and the camera draws back | Often while feeding (about 20 small prey to reach M at the start) | Own; others see it | — | [S] none per step; too frequent | [growth#the-drawn-size-proposed](../../wiki/systems/growth.md#the-drawn-size-proposed) |
| Class up (S to M to L) | BUILT HUD; music chime planned | `EatClass` rises at step 10 (1.48×) and step 20 (2.19×). The letter pops 1.25 → 1 over 0.5 s, the water jumps full and drains, and a gold alert "you grew to M" shows for 3 s. Music plays its tier chime: four notes of the chord playing, -27 LUFS, at least 3 LU under the calm music, no duck | At most two up per climb; repeats after shrinking | Own; others (the `Length` and `EatClass` attributes replicate) | Class | A big moment, which the music already marks. The user found the old flourish "too loud" | [growth#size-class-proposed](../../wiki/systems/growth.md#size-class-proposed); [SizeRing.luau:229-236](../../src/client/Hud/SizeRing.luau); [music#stings-proposed](../../wiki/systems/music.md#stings-proposed) |
| Reached MAX | BUILT text, no event | At the top class with g at 1: "MAX" in gold | Rare | Own | — | [S] a quiet cap cue | [growth#hud-proposed](../../wiki/systems/growth.md#hud-proposed) |
| Evolving to a new species or tier, unlocks | NOT DESIGNED | "whether a shark moves up to a new species or tier for good" | — | — | — | The UI's proposed tier-up banner with shark cards assumes it | [README](../../wiki/README.md); [ui#tier-up-proposed](../../wiki/systems/ui.md#tier-up-proposed) |

#### 1J. Hunters (BUILT: barracuda, then the military's mini-subs and attack subs)
| Event | Status | Exactly when | How often | Heard by | Changes with | Must tell / [S] | Source |
|---|---|---|---|---|---|---|---|
| Heat and a secret spawn | BUILT | From g 0.2. The first comes about 14 s after the shark crosses it, then one every 28 s (heat 0) to 9 s (heat 1) × 0.75 to 1.25, up to 1 to 4 per shark and 20 per server. Each appears 170 to 230 studs away, mostly behind, with no shark within 120. "Nothing tells the player a hunter has come" | Every 9 to 28 s while grown | — | Heat | **No sound at the spawn.** Music's `close` layer only rises within 120 studs, so it "can't give a spawn away" | [hunters#heat-and-spawning-proposed](../../wiki/systems/hunters.md#heat-and-spawning-proposed); [music#states-proposed](../../wiki/systems/music.md#states-proposed) |
| Stalking | BUILT | Toward the shark at 0.8 (barracuda), 0.7 (mini-sub) or 0.65 (attack sub) × the shark's swim speed. It thinks 3×/s | Continuous | Everyone (the stream goes to all players) | Kind | [S] an approach sound audible only inside 120 studs, the music's rule | [hunters#behaviour-proposed](../../wiki/systems/hunters.md#behaviour-proposed) |
| Charge | BUILT | Within 4 of the shark's base lengths plus its own, after at least 1 s of stalking. Aimed 0.3 s ahead, at 1.3, 1.2 or 1.15 × the shark's speed, for up to 1.4 s. Music goes to `charge` | Per attack | Everyone | Kind | [S] a fair telegraph: a darting barracuda, a sub's engine surging | [hunters#behaviour-proposed](../../wiki/systems/hunters.md#behaviour-proposed) |
| Grip and tear (the hunter's bite) | BUILT | Takes hold like a fighter (see 1G), drags and shakes the shark by size and strength, then the shark's thrown off and loses the kind's damage, which can kill. "Subs ram for now; firing torpedoes needs projectiles" | Per hit | Everyone (`EnemyGrip`) | Barracuda: teeth. Sub: metal ramming, then holding | [S] a barracuda bite vs a hull ram, clearly different | [hunters#behaviour-proposed](../../wiki/systems/hunters.md#behaviour-proposed); [hunters#open-questions](../../wiki/systems/hunters.md#open-questions) |
| Retreat, then stalk again | BUILT | Backs off for 1.6 s at stalk speed | Per attack | Everyone | — | [S] a receding engine for subs | [hunters#behaviour-proposed](../../wiki/systems/hunters.md#behaviour-proposed) |
| Gives up and leaves | BUILT | At g 0, past 450 studs, or after 150 s. It swims on and vanishes after 8 s, or once no shark is within 180 studs | — | — | — | Silent | [hunters#behaviour-proposed](../../wiki/systems/hunters.md#behaviour-proposed) |
| Biting back, or eating one | BUILT | From its "eaten from" class (barracuda M, mini-sub L, attack sub SP). Swallowed whole (`HUNTER_KILLED`), or a fight: taken out of the hunt, held and torn. The barracuda and attack sub then fight back; the mini-sub doesn't. Below the class: "Needs M" | — | Own; others | Kind | Turning the tables | [hunters#biting-back-proposed](../../wiki/systems/hunters.md#biting-back-proposed) |
| What hunters are | BUILT | Barracuda 10.1 studs, hunts S to M. Mini-sub 11.8 studs, military, hunts M to L. Attack sub 40.9 studs, military, hunts XL to SPL. Subs are drawn from their stud models once imported, else as grey cylinders | — | — | — | Fish vs machine. [S] engine hum loops for the subs | [hunters#kinds-proposed](../../wiki/systems/hunters.md#kinds-proposed) |
| Threat arrows, "Barracuda hunting you" | SPEC; open | "Whether a hunter that has found you shows an arrow is still open. None do now" | — | — | — | — | [hunters#open-questions](../../wiki/systems/hunters.md#open-questions); [ui#world-markers-proposed](../../wiki/systems/ui.md#world-markers-proposed) |
| Spear divers' harpoons, helicopters, sea mines, torpedoes, orca pods as hunters | NOT BUILT | "aren't hunters yet" (stud models exist: `spear-diver`, `torpedo`, `missile`, `sea-mine`) | — | — | — | Mark as planned | [hunters#open-questions](../../wiki/systems/hunters.md#open-questions); [art/models](../../art/models) |

#### 1K. Other players nearby
- Every client draws every shark with its swimming body. Others' speed, boosting, leaps and spins are read from their replicated root; their time on land comes from a ray every 0.1 s. So others' swimming, boost rolls, leaps, splashes and land hops can all be placed in 3D at no network cost — [animation](../../wiki/systems/animation.md) (Speed, boost and leaps); [water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed)
- Others' eats: `FishAlive` carries the eater's UserId, and the client bleeds the fish and plays that shark's bite (at most every 0.3 s) — [Eating.luau:973-985](../../src/client/Eating/Eating.luau)
- Others' fights, tears, carcasses, falling bones: `Wounded` goes to everyone. `EnemyGrip` (something holding a shark) goes to everyone. So does `FishScatter` — [networking](../../wiki/systems/networking.md#channel-1-blink-events-reliable)
- Others' growth: the `Length`, `Growth`, `EatClass` and `Hungry` attributes are on each shark's model. A teleport sets `TeleportCFrame` and increments `TeleportId`. That's the same for a death, a reset and a pull-back, so another player's death can't be told from a reset with today's data — [growth#what-clients-see-proposed](../../wiki/systems/growth.md#what-clients-see-proposed); [shark-movement#server-moves-proposed](../../wiki/systems/shark-movement.md#server-moves-proposed)
- Players joining or leaving add or remove a face on the depth meter, instantly, with no animation. Holding a face tracks that player on the compass ("tracking X" alert) — [DepthMeter.luau:213-248, 410-438](../../src/client/Hud/DepthMeter.luau)
- PvP isn't built: "both clients own their sharks, so a shark can't hold another yet". The outcome of a PvP bite isn't designed — [eating-and-bites#open-questions](../../wiki/systems/eating-and-bites.md#open-questions)
- Music raises its `close` layer for a hunter within 120 studs even when it's after another shark ("a hunter is near", not "you're being hunted") — [music#states-proposed](../../wiki/systems/music.md#states-proposed)

#### 1L. The world: places, depth, time of day, sea state, creatures as sound sources
- **Brickwater Bay**, by place (PROTOTYPE, `prototypes/map/`). Place1 has the test tank instead (2026-11-03), and nothing lives there by itself — [map#layout-proposed](../../wiki/systems/map.md#layout-proposed); [map#the-test-tank-decided-for-the-prototype](../../wiki/systems/map.md#the-test-tank-decided-for-the-prototype)

  | Place | What it is |
  |---|---|
  | The Lagoon (spawn) | Bright, safe, 14 to 24 studs deep. Swimmers and snorkellers |
  | Rainbow Reef | Densest coral; reef fish, pufferfish, lionfish, divers. The surf breaks on it |
  | Reef channels and passes | Through the reef's crest: channels 36 to 50 studs wide, passes 160 to 210 |
  | The Blue Hole | 172 across, open from the lagoon floor down to the grotto |
  | The Sunless Grotto | 540 studs down. Glowing crystals and plants, a giant stone head, cave life |
  | Studport Island | The town (82 buildings), the beach with palms, umbrellas, huts and lifeguard towers, a pier |
  | Studpoint islet | The lighthouse, its light about 140 studs up |
  | Turtle Flats | Seagrass meadows, turtles and stingrays |
  | The Drowned District | The old town the sea took: streets 60 studs down, 63 faded buildings (a third collapsed), a drowned clock tower. Divers, eels, giant crabs |
  | Kelpwood | 100 studs down. Sardines, squid, barracuda |
  | The Galleon Graveyard | 152 studs down. Spear divers, mines, treasure, the big galleon's masts |
  | The open shelf | About 112 studs down. Tuna, orcas, sunfish; four seamounts |
  | The North Drop | 140 to 720 studs down: the shelf's edge |
  | The Abyss | 720 studs down, a trench to about 1,100. Giants, jellies, giant squid, a 420-stud whale fall |
  | Mount Brimstud | Smoke, lava falls, hot vents, a lava bowl |
  | The Rusty Rig | Deck 30 studs up, a flare, mines and debris |
  | The south shelf | Open water south of the island |
  | The Edge | Near-black, falling to 2,000 studs down. "The Edge has no threat yet" |

  Props include black smokers, vents, basalt pillars, crystals, kelp and seagrass — [map#props-proposed](../../wiki/systems/map.md#props-proposed); [prototypes/map/README.md](../../prototypes/map/README.md)
- **Depth.** Every look dims linearly from 40 studs down to 600; deep places are dark because their ambient light is low and their fog dim. The depth meter runs 0 to 320 m, at 1 stud ≈ 0.28 m — [map#biomes-and-looks-proposed](../../wiki/systems/map.md#biomes-and-looks-proposed); [ui#hud-v2-proposed](../../wiki/systems/ui.md#hud-v2-proposed)
- **Time of day.** Four presets with no running clock: Day (ClockTime 14.3), Golden hour (17.7), Night (0.6) and Dawn (6.4). "At night the deep's glow takes over." Music's Moonlit Sea replaces three songs at night — [map#sky-and-time-of-day-proposed](../../wiki/systems/map.md#sky-and-time-of-day-proposed); [music#songs-proposed](../../wiki/systems/music.md#songs-proposed)
- **No weather.** Rain, storms and wind appear nowhere in the wiki as a mechanic. The only sea-state talk is an open question about foam, where "A sea-state setting could scale the chance, the foam's lifetime and the swell together" — [water#open-questions](../../wiki/systems/water.md#open-questions)
- **The swell** (PROTOTYPE water, shared `Swell`). Four waves sum to at most about 8.9 studs from trough to crest. It stills toward shores (1 to 2 studs within 42 studs of the shore against about 10 in open water) — [water#swell-proposed](../../wiki/systems/water.md#swell-proposed)
- **Whitecaps.** The client tests `WHITECAP_HZ` 40 random points a second ahead of a camera above water, 25 to 200 studs out. About 9 anchors are in use on average, surging to 24. Each biome's roughness scales them: lagoon 0.06, flats 0.5, reef 1.8, land 0. Breaking comes in groups about once a minute — [water#whitecaps-tiers-12-proposed](../../wiki/systems/water.md#whitecaps-tiers-12-proposed); [map#biomes-and-looks-proposed](../../wiki/systems/map.md#biomes-and-looks-proposed)
- **Shores** get foam strips and swash along the map's coast lines — [water#foam-proposed](../../wiki/systems/water.md#foam-proposed)
- **Rogue waves** (PROTOTYPE; on in Place1 and the Shark Playtest place). A wave group about twice the swell's height, up to `ROGUE_AMPLITUDE` 10 studs above it. One at least 3 studs tall reaches a given spot about every 2 minutes, and one at least 5 studs about every 3. Gameplay rides it. `Rogue.nextNear` exists "for anything that warns players" — [water#rogue-waves-prototype](../../wiki/systems/water.md#rogue-waves-prototype)
- **Music leaves room for ambience.** After 3 passes of a loop in `swim`, the music is to rest for 60 to 120 s: "A rest is the sea's ambience" (not built) — [music#silence-proposed](../../wiki/systems/music.md#silence-proposed)
- **Creatures and machines as constant 3D sources.** Every calm school moves along a closed-form path. Draw radii are 500 studs for seagulls and 900 to 4,000 for boats, ships, aircraft and giants. Helicopters fly 50 to 120 studs up, jets 150 to 300, airliners 400 to 700. Up to 16 people are drawn within 220 studs — [fish-simulation#habitats-proposed](../../wiki/systems/fish-simulation.md#habitats-proposed); [people#as-built-proposed](../../wiki/systems/people.md#as-built-proposed)

#### 1M. HUD and menus (BUILT in `src/client/Hud`, silent; items, shop, sell, cash and quests are STAND-IN)
- **Press feedback, shared by every control (`Press.luau`), silent today:**

  | Input | What it does now |
  |---|---|
  | Hover (mouse only) | Grows to 1.06 over 0.28 s with a Back easing; a tooltip after 0.38 s |
  | Press | Shrinks to 0.9 in 0.08 s |
  | Tap | Springs back over 0.28 s |
  | Slide off | Past 28 px lets go silently |
  | Hold | 12 gold studs light from 0.12 s to 0.52 s, about one every 33 ms; completes at 0.52 s |
  | Hold to confirm | Fills over 1 s to drop a quest, 1.2 s to sell everything, 0.9 s to buy at once |
  | Right-click | Does what hold does |
  | Drag | Starts past 10 px (the ghost pops 0.6 → 1.08 over 0.22 s); a hotbar slot under it turns gold; a drop is accepted, or the ghost springs home over 0.38 s |
  | `Press.flash` | A 0.37 s bounce |

  `Press.flash` means four things: a key that did a tap's job, a cooldown finished, a refusal, and a cash change. So a sound must come from the caller, not from `flash` — [Press.luau:76-376](../../src/client/Hud/Press.luau); [HudConfig.luau:164-171](../../src/client/Hud/HudConfig.luau)
- **The hotbar** (`Hotbar.luau`): 3 + 3 slots on phones, 4 + 4 on PC.

  | Event | When | Status |
  |---|---|---|
  | Select a slot | The slot lifts 6 px, its glow breathes on a 2.6 s cycle, its name shows for 1.4 s | BUILT |
  | Use an item | — | STAND-IN |
  | Sonar | An info alert counting the real schools within 220 studs; 8 s cooldown | STAND-IN, real count |
  | Chum | 6 s cooldown | STAND-IN |
  | Flare | 4 s cooldown | STAND-IN |
  | Hold up a catch | A card that scales in over 0.35 s and lasts 2 s | STAND-IN |
  | Refused: "getting ready" | A warn alert and a flash | STAND-IN |
  | Refused: "out of Xs" | A warn alert | STAND-IN |
  | Cooldown finished | A flash | STAND-IN |
  | Swap slots, equip, clear a slot | By dragging | STAND-IN |
  | Mouse wheel over the bar | Changes slot; not throttled in the game (the mockup throttles to 70 ms) | BUILT |
  | Keys 1 to 8 | Tap their slot; 4 and 8 ignored on phones | BUILT |
  | Count changes (×12 → ×11) | Text only | STAND-IN |

  — [Hotbar.luau](../../src/client/Hud/Hotbar.luau); [StandIn.luau:39-210](../../src/client/Hud/StandIn.luau)
- **The size ring** (BUILT on real values, read 12×/s). The water eases at 3.2/s and sloshes on:

  | Event | Slosh |
  |---|---|
  | A whole eat (`EATEN` only; not tears or finishes) | `slosh(3)` |
  | Hurt | `slosh(5)` |
  | A tap | `slosh(4)` |

  Class up is in 1I. Shrinking a class and reaching MAX have no event. The hurt branch "also fires on reset or respawn" — [SizeRing.luau:185-279](../../src/client/Hud/SizeRing.luau); [Hud.luau:543-549](../../src/client/Hud/Hud.luau)
- **The boost orb** (phones and touch screens): scales to 0.88 on press, back to 1 on release, instantly. Its 20-segment meter turns the warning colour below 25%, with no hysteresis. The joystick appears where the thumb lands — [Hud.luau:257-295](../../src/client/Hud/Hud.luau); [TouchControls.luau](../../src/client/Movement/TouchControls.luau)
- **The alert line** (BUILT). It slides down 6 px over 0.3 s, holds 2.2 s, fades over 0.2 s, then waits 0.26 s, so at most one alert about every 2.9 s. The order is first in, first out; at most 3 wait. The sound should fire when an alert shows (`nextAlert`), not when it's queued. Colours:

  | Kind | Colour |
  |---|---|
  | info | aqua |
  | good | kelp green |
  | warn | orange |
  | danger | red |
  | gold | gold |

  The game raises these alerts:

  | Alert | Kind | Status |
  |---|---|---|
  | "you grew to X" | gold | BUILT |
  | "new in your Field Guide: X" | gold | real eats, stand-in guide |
  | "eaten by a X. back to the start" | danger | BUILT |
  | "the X is getting ready", "out of Xs" | warn | STAND-IN |
  | "sonar found N schools nearby" | info | STAND-IN, real count |
  | "chum tipped out" / "flare lit" | info | STAND-IN |
  | "tracking X", "stopped tracking", "dropped X" | info | STAND-IN |
  | "quest complete: X" | gold | STAND-IN |
  | "tracking PLAYER" | info | BUILT |
  | "sold X for $N" | gold | STAND-IN |
  | "you need $N more" | warn | STAND-IN |
  | "bought X" | good | STAND-IN |
  | "pick some catches first" / "hold to sell everything" | warn | STAND-IN |

  Spec-only alerts: Edge "Turn back. Nothing lives past here.", "Health low. Eat to heal.", "Barracuda hunting you", a hazard within 30 studs, golden prey within 120 studs, and biome names (2.5 s, once per visit) — [Alerts.luau:13-137](../../src/client/Hud/Alerts.luau); [ui#alerts-proposed](../../wiki/systems/ui.md#alerts-proposed)
- **Quests** (three fixed quests; eat and depth objectives are real, sell and buy are stand-in):

  | Event | What happens |
  |---|---|
  | Objective +1 | The box fills over 0.45 s; the count pops over 0.4 s. Up to about 2.5/s while an eat objective is open |
  | Objective done | A check mark |
  | Quest complete | The row turns gold, "Complete", a gold alert for 2.6 s; cash is added in the same frame, so the counter rolls; the row folds away after 1.7 s |
  | Row removed | Shrinks over 0.3 s |
  | Fold or unfold (header tap, or Q) | Instant |
  | Hold a row | Track or untrack, or "hold to drop" over 1 s |
  | New quest | Not in the game; mockup only |
  | Reward claim | There's no claim step |

  — [Quests.luau](../../src/client/Hud/Quests.luau); [StandIn.luau:259-462](../../src/client/Hud/StandIn.luau)
- **Cash** (STAND-IN, starts at $46,602). It turns gold going up and coral going down, counting over 0.65 s with a Cubic Out easing, whatever the amount, plus a flash. It changes on a buy, a sale and a quest reward. In the mockup coins fly in and each lands with `coin`; the spec says "Teeth fly from the button into the counter, which rolls up". Currency: cash now, starfish later. What it buys isn't designed — [Rail.luau:62-66, 215-231](../../src/client/Hud/Rail.luau); [ui#hud-v2-proposed](../../wiki/systems/ui.md#hud-v2-proposed); [README](../../wiki/README.md)
- **Windows** (BUILT): Backpack `B`, Shop `N`, Sell `V`, Field Guide `F`, Settings.

  | Event | What happens |
  |---|---|
  | Open | A spring (response 0.42, damping 0.72): peak about 0.30 s, settled about 0.5 s, growing 0.12 → 1 out of its button |
  | Close (X, a scrim tap, the toggle) | A spring with no overshoot (0.3, damping 1): about 0.23 s |
  | Switch to another window | Instant |
  | Pull down by the header | Flung away past 0.45 × its height, or springs back |
  | Backpack tabs (all, catches, gear) | Rebuild instantly |
  | Esc | Not bound in the game (spec and mockup only) |

  A rebuild reopens a window with `instant`, which must stay silent. `Windows.open` has three outcomes: toggle-close, swap and a true open — [Windows.luau](../../src/client/Hud/Windows.luau); [HudConfig.luau:174-178](../../src/client/Hud/HudConfig.luau)
- **Cards**: a details card grows in 0.26 s and closes instantly and silently. A confirm card ("buy this?", "sell this catch?", "sell these?") offers a gold or green Yes and a Cancel — [Popups.luau:174-304](../../src/client/Hud/Popups.luau)
- **Backpack, Shop, Sell** (STAND-IN):

  | Window | Events |
  |---|---|
  | Backpack | Search box focus; per-keystroke filter; pick a cell; put on hotbar; sell from the detail; an item goes in. "Backpack full" isn't implemented (capacity 24, never checked) |
  | Shop | Tap a price for a confirm, or hold 0.9 s to buy. Bought: a good alert and the cash rolls down. Can't afford: a flash plus "you need $N more". An owned item's button is silently dead. The "new stock" pip is static. Prices: chum $120, flare $300, Deep Sonar $2,500, Bubble Trail $5,000, Kelp Saddle $12,000, Abyss Lantern $60,000 |
  | Sell | Toggle a row; sell picked (with a confirm); sell all (a 1.2 s hold). With no catches it still says "sold 0 catches for $0" in gold |

  — [Panes.luau](../../src/client/Hud/Panes.luau); [StandIn.luau](../../src/client/Hud/StandIn.luau)
- **The Field Guide and Settings.** In the Field Guide, tapping a card shows its note and holding shows a hint; a new card wears a ring. Settings has a Reduce motion switch, which rebuilds the whole HUD, so sounds must not fire on the rebuild. Its HUD size slider has seven 5% notches from 85% to 115% and changes only when the value does: a natural tick. Not built: Sounds, Blood, Haptics, Text size, Colour-blind mode, Reduce flashing — [Panes.luau:696-908](../../src/client/Hud/Panes.luau); [ui#hud-v2-in-the-game-built](../../wiki/systems/ui.md#hud-v2-in-the-game-built)
- **The compass and depth pill** (BUILT). A mark shows its name within 12° of centre, with no hysteresis, so a sound on each toggle would chatter. The depth pill's biome name changes at 7, 23, 45 and 200 m with no alert — [Compass.luau](../../src/client/Hud/Compass.luau); [HudConfig.luau:161, 191-197](../../src/client/Hud/HudConfig.luau)
- **In-world popups** (BUILT, from `EatEffects`): "+X%" rising 40 px over 0.9 s; "needs S", dim, at most every 1.5 s; "hit by a X" in red; the red edge flash for 0.45 s — [eating-and-bites#eat-effect-decided](../../wiki/systems/eating-and-bites.md#eat-effect-decided)
- **Keys on PC** (BUILT):

  | Key | Does |
  |---|---|
  | 1 to 8 | Hotbar slots |
  | B, N, V, F | Backpack, Shop, Sell, Field Guide; pressing again closes, and each flashes its rail button |
  | Q | Folds the quest list |
  | WASD and the arrows | Swim |
  | Space | Boost |
  | Shift | Shift lock |
  | The wheel | Zoom, or slots over the hotbar |
  | Right-click | Hold |

  On a gamepad only move, look and Boost (A or R2) exist, with no HUD navigation — [Hud.luau:407-437](../../src/client/Hud/Hud.luau); [input-and-controls#bindings-proposed](../../wiki/systems/input-and-controls.md#bindings-proposed)
- **Mockup-only events** (MOCKUP):
  - riding: the whistle to call or send away your shark, on R, with the ring draining over 0.5 s;
  - the new-quest slide-in;
  - flying coins and items;
  - the deny shake (0.38 s);
  - ripples from presses;
  - double-click to equip;
  - Esc closing the top card, then the modal, then the window;
  - arrow keys moving through grids;
  - Enter/Space pressing the focused element.

  The old v1 mockup also has the Fin Tag, a tier-up banner with shark cards, target lock, threat arrows, golden-prey marks and a pulsing low-health vignette — [prototypes/hud-v2/index.html](../../prototypes/hud-v2/index.html); [prototypes/hud-mockup](../../prototypes/hud-mockup/index.html)
- **Studio-only dev panels** (the spawner on P, Ctrl+N/Ctrl+B species swap, = and − growth, J sends a hunter, I infinite boost) need no sounds — [input-and-controls#studio-keys](../../wiki/systems/input-and-controls.md#studio-keys)

#### 1N. Moments the developer named that have no mechanic yet
| Moment | Status | Source |
|---|---|---|
| Biting a cage | The cage tour boat exists as an L-class prey you can bite, tear, nick or swallow by size (1F), and spills grey. Nothing in the game models the cage separately or puts people in it | [food-chain#prey-values-proposed](../../wiki/systems/food-chain.md#prey-values-proposed); [shark-cage/recipe.py](../../art/models/shark-cage/recipe.py) |
| Nets | No net exists anywhere in the wiki or the game; the only net is the cage boat's trampoline, which is decoration | [shark-cage/recipe.py:16](../../art/models/shark-cage/recipe.py) |
| Harpoons, spear divers, torpedoes, missiles, helicopters attacking, orca pods hunting | Not hunters yet; projectiles don't exist | [hunters#open-questions](../../wiki/systems/hunters.md#open-questions) |
| Sea mines exploding, jellyfish stinging, eels shocking, pufferfish puffing, squid ink | "Hazards don't hurt yet" | [food-chain#prey-values-proposed](../../wiki/systems/food-chain.md#prey-values-proposed) |
| Leaving the sea | Music has a sting ready, but "No mechanic for it exists yet" | [music#open-questions](../../wiki/systems/music.md#open-questions) |
| Evolution and unlocks, the economy, purchases, Robux products, leaderboards, onboarding, riding and life off the shark | Not designed | [README](../../wiki/README.md); [persistence](../../wiki/systems/persistence.md) |

### Inferences
- The fight cycle gives a designer exact sync points, all from the spec:
  - hold start (bite move, peak gape at 0.13 s);
  - a thrash of 0.8 to 1.25 s;
  - `TORE` (camera kick, chunk at the jaws in 0.16 s, swallowed 0.34 s later);
  - throw (0.4 s) and yank (0.45 s);
  - a 0.8 s rebite lockout.

  A whole fight with an equal-size creature is about 3 to 4 of these cycles. The sound design can be one recipe parameterised by the bite's weight, its gap, the tug share and the spill material.
- "Metal" in this game means the creatures whose `SPILL` is grey or sparks. Those are the subs, the shark cage, the cruise ship, the aircraft carrier and the aircraft. The fishing boat spills brown, which reads as wood. Their insides add a frames-and-engine break-up, and an engine block falls as a loose bone. So "the crash of metal when you bite a cage" maps onto the existing tear event on the shark-cage species, and onto loose-bone falls of its frames.
- Prey eaten whole needs a light, very varied sound, because it comes in bursts of up to 5 at once from schools. A tear needs a heavy, rarer one. The size ratio r, already in `Growth.eatMode`, cleanly separates snap, swallow, fight and nick.
- The hunter rule matters most: no sound may reveal a spawn. Any approach sound should obey the music's 120-stud `CLOSE_RANGE`, and a charge sound is the fair warning the "worse handling" tuning intends.
- People, giants and engines are the moderation-risk sound sources (see 2). People's bites are already toned down visually (no spurts, no flesh), and their sounds probably should be too.
- The HUD's sound hooks should sit in callers (`Hud.ate`, `nextAlert`, `Windows.open` with three branches, `buy`, `sell`) rather than in shared feedback like `Press.flash`, which means four different things.

### Gaps
- No wiki page decides any gameplay sound. This inventory is the events and their timings. The sounds marked [S] are proposals, and the developer hasn't judged any of them.
- Several events have no code hook: boost meter empty or full, shrinking a class, MAX, a wall or seabed scrape, biome entry in the game. Another player's death can't be told from a reset or pull-back with today's replicated data.
- `ui.md` still lists "Got away!" among the built stand-ins ([ui#hud-layout-proposed](../../wiki/systems/ui.md#hud-layout-proposed)). Since 2026-11-06, eating says `RELEASED` shows no popup and being shaken off is gone. The UI page is stale there.
- How the water's splashes, wakes and crossing reach the game's own place is pending: "Until the map and the water system move over from `prototypes/`, the place builds its own" ([shark-movement#dev-stand-ins](../../wiki/systems/shark-movement.md#dev-stand-ins)).

## 2. Cross-cutting: how often each kind of event happens, who hears it, what scales it, and the limits on sound

### Takeaway
Events range from per-frame loops to once a session, so the design needs layers:

- continuous loops (swimming, boost, drag, wake, ambience);
- rate-limited one-shots with variations (snaps, bites, splashes, hops, UI ticks);
- rare, distinct cues (tears, kills, deaths, class ups, hunter charges).

Which events reach other players is already settled by the network design. Every shark model carries size attributes that can drive pitch and weight. Phone speakers, voice limits, memory and Roblox moderation constrain all of it.

### Cited Findings
- **Fastest events.**

  | Event | Rate |
  |---|---|
  | Suction | Checked every frame; eats capped by the server's bucket at 20 in a burst, refilling at 15/s |
  | Bite moves | At most one every 0.3 s per shark (`BITE_MOVE_COOLDOWN`) |
  | Bites | At most one every 0.4 s (`BITE_COOLDOWN`) |
  | Blood spurts | Every 0.12 s while teeth are in |
  | Mockup hover ticks | At least 60 ms apart |

  — [eating-and-bites#constants-proposed](../../wiki/systems/eating-and-bites.md#constants-proposed); [prototypes/hud-v2/index.html:1002](../../prototypes/hud-v2/index.html)
- **Middle-rate events.**

  | Event | Rate |
  |---|---|
  | A tear | About every 2 s in a fight |
  | Splashes | One per probe, at most every 0.3 s per shark |
  | Land hops | Every 0.5 to 1.6 s |
  | Boost roll | At most every 3 s |
  | "Needs" | At most every 1.5 s |
  | A school's scatter | At most every 6 s |
  | Alerts | At most one every 2.9 s |
  | Hunters | One every 9 to 28 s |
  | Rogue waves at a spot | Every 2 to 3 minutes |

  — [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed); [water#constants-proposed](../../wiki/systems/water.md#constants-proposed); [shark-movement#on-land-decided](../../wiki/systems/shark-movement.md#on-land-decided); [fish-simulation#scatter-decided](../../wiki/systems/fish-simulation.md#scatter-decided); [Alerts.luau](../../src/client/Hud/Alerts.luau); [hunters#heat-and-spawning-proposed](../../wiki/systems/hunters.md#heat-and-spawning-proposed); [water#rogue-waves-prototype](../../wiki/systems/water.md#rogue-waves-prototype)
- **Rare events.**
  - A class up: at most two upward per climb (S to M to L for an S shark);
  - MAX;
  - death and respawn;
  - hunger from the top back to the base takes 120 s.

  — [growth#size-class-proposed](../../wiki/systems/growth.md#size-class-proposed)
- **How much eating sustains a size.** A lemon shark holding the top size on small prey needs about 7.2 small prey a second; at two classes up, 2.6 a second. So eat sounds can run for long stretches — [growth#mass-and-the-growth-fraction-proposed](../../wiki/systems/growth.md#mass-and-the-growth-fraction-proposed)
- **Who receives what.**

  | Message | Goes to | Carries |
  |---|---|---|
  | `EatResult` | The eater only | Its own eats, tears, nicks, finishes, needs, hurt, killed, grip tore |
  | `FishAlive` | Everyone | The eater's id |
  | `Wounded` | Everyone | Bitten creatures' changes |
  | `FishScatter` | Everyone | A school scattering |
  | `EnemyGrip` | Everyone | Something holding a shark |
  | The hunter stream | Everyone | Every hunter, 15 times a second |
  | Splashes | Each client works them out itself | For every shark within the fog distance, no network |

  — [networking](../../wiki/systems/networking.md#channel-1-blink-events-reliable); [hunters#network-proposed](../../wiki/systems/hunters.md#network-proposed); [water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed)
- **Music reads only the client.** The client decides music from what it knows and sends nothing; the same approach would keep 3D SFX free of network cost — [music#on-roblox-proposed](../../wiki/systems/music.md#on-roblox-proposed)
- **What scales a sound.**
  - **On each shark's model:** `Length`, `BaseLength`, `Volume` (the body's volume in studs³, which already sizes splashes), `Species`, `Growth`, `EatClass`, `BaseClass` and `Hungry`.
  - **Splashes:** strength `s`, weight ratio `k` and `flop`.
  - **Wakes:** pace and size.
  - **Bites:** weight (0.3 to 1), gap (0 to 6) and tug share.
  - **Prey:** its real length (not its drawn one) and its `SPILL` colour.

  — [shark-movement#body-decided](../../wiki/systems/shark-movement.md#body-decided); [growth#what-clients-see-proposed](../../wiki/systems/growth.md#what-clients-see-proposed); [water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed); [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed)
- **Tiers and sizes.**
  - S to XXL is 34 sharks; S holds three built sizes (about 7.7 to 18.2 studs at base), M 22 to 27, L 36 to 43, XL 51 to 58, XXL 73 to 80.
  - Growth adds up to 3× length and two classes.
  - Big sharks are faster in studs but slower in body lengths, and beat slowly: "When a big shark must feel fast, move the camera, not the tail."

  — [eating-and-bites#size-categories-proposed](../../wiki/systems/eating-and-bites.md#size-categories-proposed); [size-tiers#roster](../../wiki/systems/size-tiers.md#roster); [shark-movement#size-proposed](../../wiki/systems/shark-movement.md#size-proposed)
- **Drawn size isn't real size.** Small fish are drawn up to 2.4× their real length so they're easy to see. Classes, size gaps and worth all go by real length, so a sound keyed to prey size should use the real `length` — [fish-simulation#tier-a-calm-schools](../../wiki/systems/fish-simulation.md#tier-a-calm-schools)
- **Phone speakers.** "A phone speaker plays little below about 230 Hz." Music therefore keeps its melody and danger cues from octave 3 up — [music#layers-proposed](../../wiki/systems/music.md#layers-proposed)
- **Voices and memory.**
  - One studio's experience puts 20 to 30 simultaneous voices as the risk zone on mobile, with an example capping a sound type at three. So "hundreds of fish need a retrigger limit".
  - Make effects short and mono. Mono costs about 88 KB per second of sound in memory if decoded.
  - `PreloadAsync` reportedly did nothing for AudioPlayers, so keep pooled players alive.
  - Roblox's docs have an underwater muffling example with wired effects.

  — [reports/Game music and sound effect tools.md](../../reports/Game%20music%20and%20sound%20effect%20tools.md)
- **Moderation.**
  - "This game's natural sound list sits in the risky group: screaming people, growling giants, and boat and aircraft engines."
  - Developers report bans for screaming or high-pitched audio, zombie groans and full-volume engine loops.
  - "Screams and heard violence also count toward the maturity label."
  - Testing audio without uploading is unproven.

  — [reports/Game music and sound effect tools.md](../../reports/Game%20music%20and%20sound%20effect%20tools.md)
- **Upload rules** (one at a time, after the developer's yes, look first, no batches) cover audio too, by the music page's practice — [music#on-roblox-proposed](../../wiki/systems/music.md#on-roblox-proposed); [AGENTS.md](../../AGENTS.md)
- **What music already marks, and doesn't.**

  | Moment | Music |
  |---|---|
  | A tier up | A quiet chime |
  | Death | Layers cut, a gong, a falling line |
  | Leaving the sea | A cadence; no mechanic yet |
  | A hunter within 120 studs | The `close` layer |
  | A hunter charging, or any fight | The `charge` layer, the loudest at -15 LUFS |
  | Eating | No music |

  — [music#states-proposed](../../wiki/systems/music.md#states-proposed); [music#stings-proposed](../../wiki/systems/music.md#stings-proposed); [music#eating-decided](../../wiki/systems/music.md#eating-decided)
- **Haptics planned to go with sounds.**
  - An eat pulse;
  - the hold's 16 ms buzz;
  - a refusal buzz;
  - the v1 mockup's 60 ms hurt and 25 ms eat buzzes.

  — [input-and-controls#actions-decided](../../wiki/systems/input-and-controls.md#actions-decided); [ui#every-input-answers-proposed](../../wiki/systems/ui.md#every-input-answers-proposed)
- **Accessibility.** "No state is shown by colour alone: every marker also has its own shape, and every alert says what it is in words". The HUD "speaks only when the player has to act, one line at a time, without voice lines" — [ui](../../wiki/systems/ui.md) (lines 48 and 319)

### Inferences
- Fights put SFX on top of the loudest music state, while snaps and swims sit over the quietest. So bite and tear sounds need presence in the 230 Hz to 3 kHz band rather than sub-bass, and should be mixed against `charge`.
- A sound should only ever back up what's on screen, never carry meaning alone, following the UI's invariant. So every cue listed already has a visual twin: popup, flash, slosh, alert or camera kick.
- Rate limits already in the code can double as sound limits:
  - `BITE_MOVE_COOLDOWN` 0.3 s for eats;
  - `SPLASH_COOLDOWN` 0.3 s per shark;
  - `BOOST_ROLL_COOLDOWN` 3 s;
  - `NEEDS_COOLDOWN` 1.5 s;
  - `SCATTER_COOLDOWN` 6 s;
  - the alert gap of 2.9 s.
- For others' events, the cap of 8 carcasses drawn within 400 studs and 16 people within 220 already limits how many sources can play at once.

### Gaps
- Nothing has been measured on a phone for audio: memory, voice count, latency, or whether `LoopRegion` loops seamlessly.
- Nobody has measured how a Roblox sound's distance rolloff should map onto studs at these scales. A lemon shark is 7.9 studs and an XXL is 80, and boats are drawn out to 900 to 4,000 studs.

## 3. Spec details that change the sound: thrash, throw and yank, drag and tow, nicks and bounces, bones by ring, big creatures on their bones, the devour sphere, schools of 5, hunters' gear and catches, limbs, cages, nets, harpoons, boats and aircraft

### Takeaway
The specs give hard numbers for every physical beat a sound can sync to:

- thrash frequencies (4.2 Hz head, 3.2 Hz prey curl, 2.6 Hz grip wobble);
- the throw and recoil timings;
- the tow threshold (share 0.55);
- the nick and needs gates (gaps 4 to 6 and 7);
- bone sinking speeds;
- the devour sphere;
- school sizes.

These set what a sound must convey: weight, who's winning, material, and danger.

### Cited Findings
- **Your thrash.** Your head whips ±36° at 4.2 Hz × the clock, the body bends ±16°, rolls ±20° at half rate and bobs ±8°. The tail sweeps 0.5 wider and beats 1.6× faster. It eases in at 14/s and out at 7/s. The user: "you trash more violently than you do now for a bit" — [animation](../../wiki/systems/animation.md) (Thrash)
- **The prey's struggle in the jaws.** It curls ±22° at 3.2 Hz, the whole body bending one way then the other, and twists ±30° at 0.6 of that rate. A chunk coming off adds a spasm that fades at 6/s. Dead prey doesn't move — [sections-and-skeletons#drawing-proposed](../../wiki/systems/sections-and-skeletons.md#drawing-proposed)
- **Something gripping the shark** whips its head ±24° at 2.6 Hz — [eating-and-bites#bitten-back-proposed](../../wiki/systems/eating-and-bites.md#bitten-back-proposed)
- **The throw and the yank.** The prey flies 3 of its lengths a second, between 18 and 80 studs/s, for 0.4 s, and tumbles once over 0.9 s. The shark is shoved at 1.6× its swim speed for 0.45 s and plays `dodge`. A thrown-off grip shoves the shark at 1.4× for 0.45 s — [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed)
- **Drag and tow.** Below a share of 0.55 the prey hangs from your jaws; from 0.55 you're towed, your mouth pulled to the bite at 0.94 of the prey's velocity. The prey's pull weakens with each piece lost. Boosting pulls harder, and a stopped shark is dragged — [eating-and-bites#the-tug-proposed](../../wiki/systems/eating-and-bites.md#the-tug-proposed)
- **Nicks and bounces.** Gap 4 to 6: "Too big to hold: a bite takes a sliver and the shark bounces off" (`NICK_RECOIL` 0.6, `NICK_KICK` 0.45). From gap 7, "Needs" with no bite. Fighter jets are nicks so a fight can't tow a shark past the speed check — [eating-and-bites#how-prey-is-eaten-proposed](../../wiki/systems/eating-and-bites.md#how-prey-is-eaten-proposed)
- **The bite's weight.** √(piece / 0.5 of the shark's mass), from 0.3 to 1. For a base lemon shark:

  | Bite | Weight |
  |---|---|
  | First bite on another lemon shark | 0.71 |
  | Sea turtle | 0.68 |
  | Barracuda | 0.41 |
  | Giant squid | 0.52 |
  | Orca, or a nick off a whale shark | 1 |
  | The last twentieth of a lemon shark | 0.32 |
  | A second shark's bite | 0.5 |

  It scales the camera's shake and kick, and is the obvious parameter for bite loudness — [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed)
- **Bones by ring.** Ring bones are 1 to 9 per model. A bare ring past the flesh falls; at death each bare ring falls separately; the biggest stretch stays. Falling pieces keep half the creature's velocity, sink at 0.9 lengths/s (6 to 30 studs/s), tumble at 1 to 3 rad/s × the size clock, lie still on the seabed, and are gone after 5 s. Loose `L` bones (up to 12; the giant crab has 12) fall alone when their chunk goes — [sections-and-skeletons#bone-with-nothing-holding-it-proposed](../../wiki/systems/sections-and-skeletons.md#bone-with-nothing-holding-it-proposed); [sections-and-skeletons#tests](../../wiki/systems/sections-and-skeletons.md#tests)
- **Big creatures on their bones.** Up to 6 of the biggest-looking near the camera swim on their skinned meshes (NPC sharks on the swimming body, others bending their ring bones), picked every 0.2 s. Wounded creatures bend 14° at 3 Hz fleeing or charging, against 7° at 1.1 Hz swimming — [fish-simulation#drawing-proposed](../../wiki/systems/fish-simulation.md#drawing-proposed); [sections-and-skeletons#drawing-proposed](../../wiki/systems/sections-and-skeletons.md#drawing-proposed)
- **The devour sphere.** Prey that goes down whole is hit as a sphere 1.2× the sphere holding its whole drawn body, and counts as soon as any of it touches the mouth. A lemon shark sucks in a sardine from about 5.3 studs. Fights use the real body, chunk by chunk. So whole eats happen generously at a distance, and fights only on contact — [eating-and-bites#the-mouth-proposed](../../wiki/systems/eating-and-bites.md#the-mouth-proposed)
- **Schools of 5.** At most 5 fish a school (`MAX_COUNT`). The user: "Smaller schools. Maximum 5 fish. But make the fish visually bigger." The bay estimate is about 2,500 creatures in about 790 schools — [fish-simulation#tier-a-calm-schools](../../wiki/systems/fish-simulation.md#tier-a-calm-schools); [fish-simulation#laying-out-schools-proposed](../../wiki/systems/fish-simulation.md#laying-out-schools-proposed)
- **Hunters' gear.** Barracuda use teeth. Mini-subs and attack subs "ram for now". They hold the shark for a tear time and throw it off. No torpedoes (they need projectiles), no harpoons, no nets — [hunters#open-questions](../../wiki/systems/hunters.md#open-questions)
- **What happens when they catch a shark.** Growth loss by kind (0.08, 0.12, 0.15), which can kill. Then a retreat for 1.6 s and another stalk — [hunters#behaviour-proposed](../../wiki/systems/hunters.md#behaviour-proposed)
- **"Catches" are stand-in items.** In the HUD they're backpack items with weights (`3.2kg`), sold for cash. No catching mechanic exists — [ui#hud-v2-proposed](../../wiki/systems/ui.md#hud-v2-proposed); [README](../../wiki/README.md)
- **People's limbs.** Limb parts come off in the order hands before arms, the body last. R6 shortens a whole limb (a `CharacterMesh` limb goes whole with its first part). A copy of the part flies at the mouth. The report advised against sectioning avatars; the user asked for it, and the risk was flagged — [sections-and-skeletons#people-decided](../../wiki/systems/sections-and-skeletons.md#people-decided); [people#history](../../wiki/systems/people.md#history)
- **Cages.** The tour boat's cage is galvanised steel on cables, with bars already bent by a bite. Its insides are a boat's frames (8) and keel, and it spills grey. Biting it is a fight for most S to L sharks and a whole swallow from the great white up — [shark-cage/recipe.py](../../art/models/shark-cage/recipe.py); [food-chain#prey-values-proposed](../../wiki/systems/food-chain.md#prey-values-proposed)
- **Boats and aircraft.**
  - Surface species ride the swell and rogue waves.
  - Aircraft fly at fixed bands (helicopters 50 to 120 studs up), so biting one means leaping. A straight-up boost leap at the reference size rises only about 12 studs.
  - Fighter jets are nicks.
  - The harbour's boats on the map prototype stand on cradles rather than riding the swell.

  — [fish-simulation#habitats-proposed](../../wiki/systems/fish-simulation.md#habitats-proposed); [shark-movement#airborne-decided](../../wiki/systems/shark-movement.md#airborne-decided); [prototypes/map/README.md](../../prototypes/map/README.md)
- **Never out of the water.** Prey let go in the air falls back in under the air's gravity and swims down from where it went in, so a bitten creature dropped mid-leap splashes back in — [eating-and-bites#fights-proposed](../../wiki/systems/eating-and-bites.md#fights-proposed)

### Inferences
- Thrash sounds can be built on the 4.2 Hz head whip, so about 8 swings a second, but they shouldn't be one sound per swing at that rate. A loop with an intensity control (the bite's weight) is safer for voices and fatigue.
- A towed bite (share 0.55 or more) is a distinct state worth its own sound: a mini-sub dragging a starter (0.62) should sound like being pulled by a machine. A barracuda in your jaws (0.24) should sound like you're in control.
- A nick needs a sound clearly weaker and more glancing than a tear, and "Needs" a non-bite. Then players learn the size gates by ear as well as from popups.
- Loose bones and rings are a small, frequent clatter, a few per fight. They sink at 6 to 30 studs/s and "lie still" on the seabed, so a landing tick is possible. They vanish in 5 s, so it must stay very quiet.
- Prey dropped from a leap splashing back in may already get a splash from the water system only if it tracks creatures. The water's probes track sharks only, so a falling creature's splash would need a new hook. [S]

### Gaps
- The water's splash detection covers sharks only ("for the client's own shark and every shark within the fog distance"). The wiki doesn't say whether thrown prey, falling bones or surface creatures splash ([water#splashes-and-wakes-proposed](../../wiki/systems/water.md#splashes-and-wakes-proposed)).
- What a sub's "ram" looks like in its grip isn't described beyond the shared grip behaviour.

## 4. Benchmark: which events games in the genre mark with sound

### Takeaway
Reliable public sources on which events genre games give sounds to are scarce.

- The Hungry Shark, SharkBite and Fisch Fandom wikis were unreachable (HTTP 402), TV Tropes refused (403), and Steam was age-gated.
- Confirmed: Maneater's bite is built to feel powerful rather than accurate, and it has separate above- and below-water soundscapes and a narrator. Hungry Shark World's people scream and gurgle, and its mines have an explosion sound. Depth's divers hear the shark's tail and hull breaches.
- Most other genre events (warnings, low health, rank-ups, combos) exist as mechanics in those games, but no source I could reach ties a sound to them.

### Cited Findings
- **Maneater.**
  - The chomp layers many sounds, partly big cats, because a real shark bite is quiet; a growl is layered on although real sharks don't growl. This is second-hand, from write-ups of a VentureBeat interview with John Gibson — [GoNintendo](https://gonintendo.com/stories/361779-maneater-devs-say-they-used-lion-noises-to-create-sound-of-a-shar); [Nintenderos](https://www.nintenderos.com/2020/05/los-desarrolladores-de-maneater-afirman-que-usaron-ruidos-de-leones-para-crear-el-sonido-de-un-tiburon-masticando/)
  - Separate soundscapes above and below water: muffled sound with a background drone underwater, changing when the shark breaks the surface. From the senior sound designer's dev diary — [Shacknews dev diary](https://shacknews.com/article/117789/maneater-exclusive-dev-diary-explores-meaty-story-bits-the-shark-experience)
  - A narrator (Chris Parnell) comments on the shark's life in short bursts — [Shacknews](https://shacknews.com/article/117789/maneater-exclusive-dev-diary-explores-meaty-story-bits-the-shark-experience); Game Informer found him underused — [Game Informer review](https://gameinformer.com/review/maneater/maneater-review-king-of-the-sea)
  - Mechanics that could carry sound:
    - bounty hunters dispatched as the shark causes havoc, with ten lead hunters;
    - evolutions unlocked in grottos;
    - tail whips to stun;
    - knocking people off jet skis.

    — [Wikipedia: Maneater](https://en.wikipedia.org/wiki/Maneater_(video_game))
  - Credits list an Audio Director (Mark Muraski) and a Senior Sound Designer (Andrew Dearing) — [MobyGames credits](https://www.mobygames.com/game/maneater_/credits)
  - From reviews, as search excerpts only (weak):
    - a person held in the jaws sounds muffled — [PSFanatic](https://psfanatic.com/maneater-review-its-shark-tastic/);
    - one reviewer heard crunching but couldn't tell whether the shark was actually eating, a lesson about eat feedback — [rotorob](https://rotorob.com/?p=74163) or [gamingfurever](https://gamingfurever.com/reviews/maneater-review) (the agent couldn't tell which).
- **Hungry Shark World and Evolution.**
  - A children's-media review says people scream when attacked and make dying sounds, gurgling included — [Children and Media Australia](https://childrenandmedia.org.au/app-reviews/apps/hungry-shark-world)
  - A warning shows when a creature is too big to eat. The FAQ doesn't say whether a sound comes with it — [Ubisoft FAQ](https://ubisoft-mobile.helpshift.com/hc/en/29-hungry-shark-world/faq/145-can-i-eat-everything-in-the-game)
  - The fan wiki's mine page has an audio section listing an explosion sound. Seen only in a search summary, since the page itself returned 402 — [Hungry Shark Wiki: Mine](https://hungry-shark.fandom.com/wiki/Mine)
  - Enemy bites show on-screen words such as "Chomp!" (visual) — [Hungry Shark Wiki: Enemy Alan](https://hungry-shark.fandom.com/wiki/Enemy_Alan)
  - Gold Rush lets a shark destroy mines safely; no sound mentioned — [Hungry Shark Wiki: Mine](https://hungry-shark.fandom.com/wiki/Mine)
- **Depth.**
  - A diver hiding hears the shark's tail thrashing, or the shark breaking through a hull, to build tension. From the developer's description, mirrored — [weloveeverygame](https://weloveeverygame.com/games/274940-depth.html)
  - Audio by Engine Audio, music by Nicholas Singer — [Depth press page](https://www.depthgame.com/press)
  - IGN praised the sound design — [Wikipedia: Depth](https://en.wikipedia.org/wiki/Depth_(video_game))
- **Weak or missing sources.**
  - SharkBite: only a "Jaws-style theme" mention (probably figurative) and an automated video summary saying players track the shark by its sound — [Destructoid](https://destructoid.com/?p=474944); [briefy summary](https://briefy.ai/summary/v2/nr70jxwcvdqtp50n0kirauey/en/build-a-boat-to-escape-from-the-brutal-sharks-roblox-shark-bite-2)
  - Fisch, Feed and Grow and the .io games: no source found for sound events. One weak listing mentions predator roars and splashes in Feed and Grow — [oceanol listing](https://oceanol.com/game/18483.html)
- **Mobile UI sound conventions,** from how asset packs sort their sounds (weak):
  - button click, coin pickup, collectible, achievement, badge, daily reward, a countdown tick, energy refill, drag and drop, error or fail — [Fab pack](https://www.fab.com/listings/61ef6c50-4ce9-4473-ac84-1f9b957c3a58);
  - notifications split into info, error and success — [GameMaker pack](https://marketplace.gamemaker.io/assets/11472/simple-game-ui-sounds);
  - UI sounds should start instantly — [Unreal marketplace](https://docs.unrealengine.com/marketplace/ja/product/tiny-ui-sfx-pack1);
  - an over-bright coin sound turns harsh — [Morphic](https://morphic.com/resources/sounds/coin-sound-effects).
- **This game's own originality rule.** Audio must be original. Subnautica 2's sounds may not be used. Hungry Shark's art, text and numbers aren't copied — [decisions D14](../../wiki/decisions.md#d14-name-and-originality); [ui#where-the-look-comes-from-decided](../../wiki/systems/ui.md#where-the-look-comes-from-decided)

### Inferences
These map genre events onto this game's existing or planned events; none are sourced as sounds in those games.

| Genre event | In this game |
|---|---|
| A too-big warning (Hungry Shark World, visual) | "Needs M" (built) |
| An above/below-water mix switch (Maneater) | The surface crossing (prototype) |
| Prey that can hear the predator coming (Depth) | Scatter, which is built, triggered at 17.5 studs for a starter |
| People reacting out loud (Hungry Shark World) | People as prey (built; moderation-risky) |
| Mine explosions (Hungry Shark World) | Sea mines placed but harmless (planned) |
| Bounty-hunter waves (Maneater) | Hunters (built, but secret by design: no spawn cue) |
| Gold Rush, frenzy (Hungry Shark) | Nothing in this game; not designed |
| Narrator voice (Maneater) | Ruled out: the HUD speaks "without voice lines" |
| Coin and quest UI sounds (asset-pack conventions) | Cash, quests, shop, sell (built, stand-in) |

- Events this game has that the genre sources don't mention, so a design here can't lean on precedent:
  - the boost roll;
  - Rocket League-style air spins winding into a wheel;
  - belly flop vs clean dive splashes;
  - land hops;
  - loose bones falling by ring;
  - the tug and tow;
  - enemies gripping the player with the player's own bite mechanics.
- Following D14 and the music report's stance on *Jaws*, take only the list of events from these games, never their sounds. Maneater's "big cat in the chomp" is a design idea, a layered bite that exaggerates power, not a sound to copy.

### Gaps
- No primary source lists the sound events of Hungry Shark Evolution or World, SharkBite, Fisch, Feed and Grow or the .io games: their wikis were unreachable from here. Someone with a browser could read the Hungry Shark Wiki's "Audio" tables (the Shark Man and Mine pages have them) and SharkBite's wiki.
- Whether any of those games plays a warning sound for an approaching bigger predator, a low-health heartbeat, or a combo counter wasn't confirmed by any source found. Those remain inferences.
- The original VentureBeat interview behind Maneater's bite-sound claim wasn't found; only write-ups of it.
