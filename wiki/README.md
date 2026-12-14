# Shark Evolution wiki

The exact, current description of how the game works, written so an AI agent (or a person) can change a mechanism without reverse-engineering it from code. **If something isn't written here, treat it as undecided.**

## Reading order

1. [AGENTS.md](../AGENTS.md): project rules.
2. [decisions.md](decisions.md): what was decided, why, and when to revisit it.
3. [systems/architecture.md](systems/architecture.md): how the pieces fit together.
4. The page for the mechanism you're changing.
5. [glossary.md](glossary.md) for any term you don't recognize.

## Pages

| Page | Covers | Status |
|---|---|---|
| [architecture](systems/architecture.md) | Who owns what, loop rates, data flow, place settings | planned |
| [networking](systems/networking.md) | Blink events and their schema, the guard before decoding, the state stream and its record format, interest management, budgets | in progress |
| [fish-simulation](systems/fish-simulation.md) | Fish tiers, closed-form schools, habitats (water, seabed, surface, air, beach) and where every entity lives, reacting fish, predators, server cost | in progress |
| [eating-and-bites](systems/eating-and-bites.md) | Size categories, eating whole, fights and the tug, what a bite takes, claims, server validation, rewind clamps, fish coming back, blood and popups | in progress |
| [sections-and-skeletons](systems/sections-and-skeletons.md) | How a creature comes apart: chunks that look torn at random, the skeleton and flesh under them, the parts mesh and its pipeline, drawing, limbs on R6 and R15, content limits | in progress |
| [destruction](systems/destruction.md) | Breaking things by crashing into them: things prefabricated in pieces, each kind's toughness, partial breaks and crashing through, loose pieces on closed-form paths that can be eaten, whole things, repair, the map's props gathered into things, and vehicles that come apart into their chunks as wrecks | in progress |
| [growth](systems/growth.md) | Growth as health: mass from eating, up to 3× and two classes up, hunger, hits and death, the growth HUD, upgrades | in progress |
| [hunters](systems/hunters.md) | Hunters sent after grown sharks: heat, secret spawns, kinds (barracuda, the military's subs), behaviour, biting back, their stream | in progress |
| [shark-movement](systems/shark-movement.md) | Swim step, steering, boost, leaps and air control, the chase camera, client ownership, reset, server movement checks | in progress |
| [input-and-controls](systems/input-and-controls.md) | Input Action System actions and bindings, the touch joystick and buttons | in progress |
| [rendering](systems/rendering.md) | Fog, streaming, lighting, fake water, fish rendering, quality levels picked from the frame rate, what's out of view, imported models, client budgets | in progress |
| [water](systems/water.md) | Sea surface look, swell, splashes, water tiers, Terrain water bake-off, the FFT tile water prototype | planned |
| [animation](systems/animation.md) | Shark rig and Animation Graph, the swimming body, procedural fish motion | in progress |
| [persistence](systems/persistence.md) | Player profiles, migrations, purchases, leaderboards, analytics | planned |
| [ui](systems/ui.md) | The stud glass look after Subnautica 2, the phone HUD layout, calm fade, alerts, world markers, tier up, the Fin Tag menus, vide, safe areas, touch sizes | planned |
| [testing-and-performance](systems/testing-and-performance.md) | Test layers, the frame probe and perf playtest, bot sharks, network and device testing, budgets, measurements, first milestone | in progress |
| [offline-tools](systems/offline-tools.md) | ree, rur and ror: the first stop for checking a change. The whole game and its playtests in ree, the HUD in rur, models and recorded sessions in ror; which to run for which job, what each can't see, how far each agrees with Studio | in progress |
| [size-tiers](systems/size-tiers.md) | The 13 shark size tiers from Small to the secret "???", badges, fixed-size studs, the S to XXL roster | in progress |
| [food-chain](systems/food-chain.md) | What each tier eats at release, each prey's class and mass, hazards and AI hunters, golden prey | in progress |
| [people](systems/people.md) | People as prey: Roblox avatars from friends lists or a curated list, on the beach, swimming and diving, how clients draw them, budgets | in progress |
| [riders](systems/riders.md) | Players riding their sharks as their own R6 or R15 avatars: avatars built on the server, the seat on each shark's back, ways of sitting (astride, legs out, lying, kneeling), the procedural pose from the shark's motion, review hooks | in progress |
| [swim-effects](systems/swim-effects.md) | What a swimming shark leaves in the water: ribbons of streaks off its fins, tail bubbles, a boost's ring and burst, bite bubbles, its rider's breath, and the numbers per quality level | in progress |
| [map](systems/map.md) | Brickwater Bay: layout, biomes and their looks, scale for avatars and every tier, terraced stud terrain, landmarks, time of day, the build tools | in progress |
| [music](systems/music.md) | Music that follows the shark: seven songs by place, three looping layers each, stings for a new tier, death and leaving the sea, what Roblox can and can't do | planned |
| [sound-effects](systems/sound-effects.md) | Every sound that isn't music: rules for all effects, where they come from, pitch by size, and the bite prototype built two ways | planned |

Keep the Status column in sync with each page's front matter. Recent changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Not designed yet

Nothing below has been decided, so none of it has a page. When you design one, create its page from [_template.md](_template.md) and add it to the table above.

- Evolution: whether a shark moves up to a new species or tier for good, and XP (growing by eating is on [growth](systems/growth.md), the ladder and roster on [size-tiers](systems/size-tiers.md))
- Shark unlocks (original designs only, see [D14](decisions.md#d14-name-and-originality))
- Prey sizes next to their tiers' sharks (classes and masses are on [food-chain](systems/food-chain.md#prey-values-proposed))
- Hazard behaviour, and hunters beyond barracuda and subs (which ones exist is on [food-chain](systems/food-chain.md); hunters on [hunters](systems/hunters.md))
- PvP rules beyond bite validation
- Economy: sources, sinks, prices. Currencies: cash for now, starfish later (the user, 2026-11-07); what each buys isn't designed
- Getting on and off your shark, and what a player does off it (the [ui](systems/ui.md#hud-v2-proposed) mockup assumes a whistle; riding itself is on [riders](systems/riders.md))
- Items, catches, inventory, quests, the shop and selling (the [ui](systems/ui.md#hud-v2-proposed) mockup shows them with made-up content)
- Monetization: developer products and passes
- Onboarding and tutorial
- Exploit handling beyond movement and bite checks
- Asset provenance list ([D14](decisions.md#d14-name-and-originality))

## How to write a page

The goal: another agent reads one page and knows exactly how the mechanism works, without opening the code.

**Structure.** Every page starts with front matter, then uses these sections in order: Summary, Spec, Invariants, Tests, Open questions, History. Extra sections, such as Measurements, go between Spec and Invariants. Copy [_template.md](_template.md).

| Front matter | Meaning |
|---|---|
| `status` | `planned` (designed, not built) · `in progress` (Spec says which parts exist) · `implemented` (Spec matches the code) · `deprecated` (kept for history; links its replacement) |
| `code` | Files that implement the mechanism |
| `decisions` | Related entries in decisions.md |
| `related` | Other wiki pages |
| `last_verified` | Date and commit when someone last checked the page against the code |

**The Spec is exact.** Byte layouts, formulas, the order of steps, edge cases, and which side is authoritative. Anything undecided goes under Open questions, never in the Spec.

**Every number has a unit and a tag.** A tag on a table column or list heading covers every value under it.

| Tag | Meaning |
|---|---|
| `[decided]` | A design choice. Change it by editing the page (and decisions.md, if it's listed there). |
| `[proposed]` | A detail suggested while planning that nobody has confirmed. Confirm or change it when implementing, then retag it. |
| `[target]` | A budget or goal that hasn't been measured. |
| `[measured YYYY-MM-DD, device or setup]` | An observed value. Link the test or capture. |
| `[engine]` | A Roblox limit, default or behaviour. Link the doc or source. |

Once code exists, name the constant that holds each tunable value, for example: `~10 Hz [decided] (FishConfig.TIER_B_HZ)`.

**Units:** studs; s or ms; Hz; bytes (B). Write bandwidth as B/s or KiB/s (1 KiB = 1,024 B).

**History** goes at the bottom of each page, newest first, one line per change: `YYYY-MM-DD — what changed — why`. Add the commit or PR if you know it.

**Also:**

- One page per mechanism. Link to other pages instead of repeating them, so each fact lives in one place.
- Add one line per change to [CHANGELOG.md](CHANGELOG.md).
- Use the terms in [glossary.md](glossary.md), and add new ones there.
- Split a page that grows past about 400 lines.
- Never rename or delete a page; leave a one-line pointer to its replacement.
- Evidence and sources belong in decisions.md or the research report, not in the Spec.
