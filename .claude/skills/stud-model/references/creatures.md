# Creatures

One skill builds every creature in the game. This page covers what changes from the reference shark for each kind: class and budgets, scale, colour variants, rig and face, plus the known traps. Looks that apply to everything stay in [style.md](style.md).

Each kind's section belongs to the session that builds it. Add what you learn there, dated, with the user's words. The sections below are starting points from the wiki and the toolkit, written on 2026-10-30 before any of these creatures existed. The user hasn't reviewed them yet.

## Classes

| `CLASS` | Creatures | Triangles | Colour map | Rig | FBX files |
|---|---|---|---|---|---|
| `"player"` (default) | Player sharks, every size tier | ≤ 5,000 | 512² | The shark rig in [rig-and-export.md](rig-and-export.md), with the same bone names on every tier | `<name>.fbx`, skinned |
| `"npc"` | Fish, pufferfish, crabs and other wildlife | ≤ 600 | 256² | Root plus a few bones. The game moves only 1–3 of them per frame | `<name>.fbx`, skinned, for the 20–30 nearest; `<name>_rigid.fbx`, with no bones, for the anchored pool |
| `"projectile"` | Torpedoes, missiles, spears: dozens in flight at once | ≤ 400 | 256² | Root plus a propeller at most | `<name>.fbx` |
| `"prop"` | Gear avatars wear or hold (scuba kits, surfboards, spearguns), mines, and creatures seen a few dozen at a time (turtles, merfolk, lionfish) | ≤ 1,500 | 256² | As the thing needs | `<name>.fbx`, plus one per accessory piece through `EXPORTS` |
| `"vehicle"` | Boats, subs, aircraft and mini-bosses: a few per server, like a player shark | ≤ 5,000 | 512² | Root plus moving parts (rotors, propellers, booms, cages) | `<name>.fbx`, and `<name>_glass.fbx` for see-through canopies |
| `"boss"` | Giants past XXL, the big ships, planets and stars: one or two in view at a time | ≤ 10,000 | 1,024² | As the creature needs; long bodies take bone chains | `<name>.fbx` |

**Why NPCs need two files:** "skinned meshes appear not to instance (one test went from about 300 to over 1,000 draw calls). Only player sharks and the 20–30 nearest fish are skinned" ([rendering](../../../../wiki/systems/rendering.md#fish-rendering-decided), [D9](../../../../wiki/decisions.md#d9-fish-and-shark-rendering)). Every NPC recipe sets `EXPORTS = [dict(suffix="_rigid")]`. The rigid file has the same faces and colour map, minus any `drop_parts`, such as lids parked inside the head that can't move without bones.

The last four classes were added on 2026-10-31 for the vehicles, gear and giants the user asked for overnight (the user: "you can also edit the budgets if you want"). They are sized by how many share a phone's screen, and a boss's 1,024² map and 10,000 triangles assume only one or two are in view; the game has to keep it that way. Each is waiting for a measurement on a real phone ([testing-and-performance](../../../../wiki/systems/testing-and-performance.md)). Pick the cheapest class that fits.

## Scale

Stamps are sized in studs, so a creature's size decides how many studs it carries.

- **NPCs:** build at their size in the game world, next to the starter shark (the lemon shark is 7.9 studs long). A small fish then gets a few studs and a big one many, and creatures that swim together carry studs of one size. Sizes aren't designed yet (food chain, wiki "Not designed yet"), so agree each one with the user and write it in the recipe's docstring.
- **Player sharks:** also built at their size in the game, with the lemon shark's stamp sizes, because studs keep one size on every tier (user, 2026-10-30; style.md, "Scale"). The bigger tiers get them from shared stud tiles: see "Fixed-size studs on big tiers" below.

## Colour variants are tints

D9 decides that "each fish species is one MeshPart asset with a shared appearance, tinted by Color". Roblox's [SurfaceAppearance guide](https://create.roblox.com/docs/art/modeling/surface-appearance) says:

- With `AlphaMode` TintMask, "the tinting is strongest where the alpha channel is fully visible and not applied where the alpha channel is transparent".
- "SurfaceAppearance.Color tinting applies as a multiplier."
- "Tinting does not affect performance and you can save on memory by reusing a single color map with different tints."

So a colour variant is a tint of one colour map, never a second texture. A tint-ready map has:

- alpha 1 where the tint applies (body, fins) and 0 where it mustn't (eyes, teeth, mouth);
- the tinted areas painted light and neutral, so the tint sets the hue while the baked bevel and studs keep their shading.

studkit makes tint maps (2026-10-31; toolkit.md, `TINT_PARTS` and `TINTS`):

- The build writes `<name>_tint.png` beside the plain colour map, and `variants.png` with the hero shot in each preview tint.
- In Studio, the tint map goes on the MeshPart as a SurfaceAppearance ColorMap with `AlphaMode` TintMask, and `SurfaceAppearance.Color` sets each variant.
- **Golden prey is metal** (user, 2026-10-31: "shiny and reflective like gold"). Give every prey a metallic gold entry in `TINTS`, such as `("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18))`. Its SurfaceAppearance also takes the build's `<name>_metal.png` and `<name>_rough.png`. Gold reflects a blue surround as olive-green, so judge it in the neutral preview and check it in Studio.
- Leave the light belly, eyes and mouth out of `TINT_PARTS`. A tinted belly turned the flank's colour and lost the light underside on the reef fish.
- Until a tinted fish has been checked in Studio, keep shipping the plain colour map too, since the FBX embeds it.

## Player sharks: the size tiers

- The user's ladder, smallest first: S, M, L, XL, XXL, SP (Super), SPL (Super Large), H, MG, G, C, U (∞) and a secret top tier, "???". [size-tiers](../../../../wiki/systems/size-tiers.md) holds it with the picks so far and the open questions: sizes, the rest of the roster and where the lemon shark sits.
- **Roster** (user, 2026-10-30): for now it stops at XXL, with 34 sharks, 4 to 15 per tier, listed on the size-tiers page with a first wave for each tier and what each shark is known for. Build the first wave in tier order. Most are well-known real species that Hungry Shark also uses, so each needs our own face, colours and signature, never theirs (style.md, "Originality"). Later, SP gets a monster in the spirit of the one in the game *Iron Lung*: ours takes the role and the dread but gets its own design (D14).
- **Several sharks share a tier**, so make them differ at a glance: by outline first (a hammer head, a saw snout, a giant open mouth), then by colour and markings.
- Each tier's shark is its own mesh with the shark bone names, so animations carry over between tiers.
- Proportions and outline by tier: style.md, "Size tiers". Every tier must differ from its neighbours by outline, not only by size (readability test 1).
- SP and above are bigger than any real shark, so they need designs of their own: prehistoric, mythic, and something cosmic for Unbound. Keep them original (style.md, "Originality").
- Don't mirror Hungry Shark World's roster, which puts specific species in each of its XS–XXL tiers. Check the roster against it before fixing ours.
- **Building a tier shark** (2026-10-31, all 34 from S to XXL):
  - **Each shark gets its own body plan** (user, 2026-10-31: "I feel like the sharks so far have had very similar shapes, I want them to be more different"). Copying the lemon shark's recipe gave the first two its head, mouth line and body in other colours. Start from what the real species looks like and push it: snout length, head shape, cross-section (round, flat or tall), where the thickness sits along the body, fin sizes and places, and the tail. The smaller S sharks show the range: a low dart with a spoon snout (lanternshark), a round-nosed tube (cookiecutter), and a flat, long-tailed walker with leg-like fins (epaulette).
  - **Build it with `studkit.shark`** (toolkit.md). It holds the lemon shark's bones, face rig, mouth, jaw and pose helpers as functions of a shape, so a recipe is mostly stations, a mouth line, eyes, fins and joints, and animations still carry over. The lemon shark keeps its own recipe.
  - **Exaggerate the outline** (user, 2026-10-31; style.md, "Silhouettes"). Keep the real stations as `_REAL`, then sculpt and bend them. Root every fin on the body with `curved_fin`, and take the fin bones from the fins (`fin_bone`), so fins and bones follow the shape. Anything placed in absolute coordinates moves with a bend (`lift`): the gills' height, the eye, the mouth line, custom parts and camera focus points. Or keep the bend level over the head, so the face stays put. The great white's recipe shows the pattern.
  - **Compare the shapes** with `scripts/lineup.py`, which draws sharks side by side from the side, from above and head-on, as silhouettes at one scale. Tier-mates must differ there, not only in colour. S's sizes are far apart, so line up its sharks of one size.
  - **Size:** the smallest S sharks share the lemon shark's 7.9 studs, and each step of size is 1.2 × 3.2^(1/6) ≈ 1.457 times the one below, so XXL is 9.56 times the lemon shark (user, 2026-10-31: "make the size difference between the biggest and smallest sharks 3.2x bigger (bigger sharks scale up accordingly, no scaling down)"; it was 1.2 times, XXL 2.99). Draw every shark at the template's scale and pass `scale`: S 1, 1.456709 or 2.122002 (it has three sizes, user, 2026-11-05), M 3.09114, L 4.502893, XL 6.559406, XXL 9.555149. The wiki's size-tiers page holds the lengths. A `DETAILS` entry labelled "AT SHARK SCALE" (distance 13.5 times the scale, height 0.3) lets `scripts/scale_sheet.py` put the shark beside the lemon shark.
  - **Stud tiles from 10 studs up:** a shark bigger than about 10 studs can't hold fixed-size studs in its map ("Fixed-size studs on big models", below). Since the tiers were spread out, that's every shark but S's smallest size. Pass `tile=` to `Shark` with a matching `STUD_TILES`.
    - Bigger tiles make bigger plates and fewer triangles; each variant costs map room.
    - The first wave used tiles of 1.2 studs at S and M, 1.5 at L and 1.8 at XL and XXL, with 3 variants, cut to 2 where studs fell under the floor.
    - At the spread-out sizes, the megalodon (79 studs) fits only with 3.4-stud tiles and 1 variant: 4,810 triangles, 5.24 px studs. Each recipe's docstring and feedback log give its tiles.
    - On a very big shark, give `STUD_TILES` `ngons=True`, so its triangles and other non-quad faces (nose domes, fin tips, caps) share the tiles instead of each taking its own island.
    - **A plate bigger than its tile stretches the tile's studs** (uvpack shrinks the whole tile onto it), which breaks the fixed stud size. Once the tiers were spread out, these strips ran several tiles long, stretching studs up to 2.8 times on the megalodon:
      - the strip along the spine (just what the follow camera sees);
      - the strip along the belly;
      - the jaw's skin;
      - the fins' bevelled edges.

      `studkit.shark` now cuts the body's centre strips (`body.refine_caps`) and the jaw on every tiled shark. Fins need `geo.fin(..., tile=t, cut_edges=True)`, which every tiled shark passes. Check with `scripts/stretch.py`, which measures every tiled face's longest side against the tile.
    - **Those cuts cost triangles.** The basking, Greenland and sixgill sharks needed bigger tiles and fewer variants.
      - The megalodon and Ptychodus fit 5,000 triangles only with plates cut up to 1.25 times a tile: `Shark(tile=CUT)` with `CUT = TILE * 1.25`, while `STUD_TILES` keeps `TILE`, so their studs stretch at most that much.
      - Only their dorsal's edges are cut.
  - **Gills on a tiled shark:** explicit stamps can't land on a tiled plate.
    - Small sharks: the slits need plates of an untiled "gills" part. Use `SHARK.plates_under(GILL_YS)` to untile exactly the plates under the slits; a wider range costs map room (the whale shark fell under the 4.5 px floor until its gill plates were exact).
    - Big sharks (L and up since the tiers were spread out): even exact untiled plates outgrow the map. The megalodon's needed 263 square studs against 58 for all its tiles. Build the slits instead, `SHARK.gills(..., stamp=False, slit="gill_slit")`, thin dark plates on the skin in a palette part, and let the plates under them share the tiles.
  - **A pattern across plates** (the great white's jagged line): grey teeth hanging from the back into the white read as a ragged line. White teeth rising into the grey read as white patches stuck on the flank, since the ledge's shaded step cuts them off.
  - **Spots on a tiled part:** a stud field with `color` paints its studs in that colour, so the whale shark's white spots ride the shared tiles (toolkit.md, Stamps).
  - **Patterns** (user, 2026-10-31: "Also give some sharks patterned bodies/fins, depends on the shark, pattern shouldnt be the same"): style.md, "Colour", lists each shark's. Plate patterns go in the recipe's `part_fn`. A new part costs a set of tiles, as the mako's stripe, the blue shark's dapples and the bull shark's scars do. On a shark near the 4.5 px floor, reuse its own colours instead: Ptychodus's pavement swaps back and body plates, and Helicoprion's chevrons are fin-tip plates.
  - **Mouth and teeth** (user, 2026-10-31: no walls inside the mouth, bigger and more visible teeth, round mouths). `studkit.shark` cuts the mouth along an arch (`arch`) and narrows the jaw to a rounded chin (`chin`). It sets the teeth in rows along the curved lips: `build_head(mb, part, upper=, lower=)` gives each row's front tooth size. Set the mouth's shape per species, for example:
    - default (0.4, 0.6) for a rounded U;
    - the whale shark (0.15, 0.92) for a wide, flat mouth;
    - the mako (0.45, 0.55) for a narrow, pointed U;
    - the cookiecutter (0.55, 0.8) for a round sucker.

    Check it with the jaw open from the front, and from below with it shut. Where the narrower jaw leaves the palate showing from below, `palate_part` paints it in the jaw's skin, because red there read as a mouth open at the sides. Hanging teeth stop short of the chin's underside (`floor`), so the front corners' teeth come out shorter.
  - **A part that moves by itself** gets its own bone: the Helicoprion's saw sits on `Saw`, a child of `Jaw`, with its head at the axle's centre and pointing along the axle, so a bite can spin it (toolkit.md, Poses). Other examples:
    - The thresher's scythe tail: its outer half is on `TailWhip`, a child of `TailUpper`, so it cracks like a whip.
    - The swell shark's puff: `PuffL`, `PuffR` and `PuffDown` push its belly and flanks out. The recipe overrides `SHARK.weights` so that stretch of body sits on them as well as the spine. They ride on `Chest`, and the swelling stretch is kept inside `Chest`'s span, or the body would bend stiffly there.
  - **Thin sheets,** like the frilled shark's frills, are two-sided strips: add each quad twice, facing opposite ways.
  - **Eyes on top of a flat head** (the angel shark): the lids wait behind each eye, which is straight down through the thin head, so park them close (`lid_park` about 0.12) or they poke out underneath. On a head lower than its eyes (the frilled shark), bring the brows down onto it with a negative `brow_lift`, or they float.
  - **A signature that sticks out of the body,** like the sawshark's saw, has to read side-on at phone size, not only from above. Make it thick enough.
  - **Extra teeth as a signature,** like the sand tiger's crooked fangs and Ptychodus's cobblestone pavement, go on top of `build_head`'s rows. Keep a pavement inside the jaw's edge so it hides while the mouth is shut.
  - **Flat sharks** carry their eyes on top, so give their hero shot a higher camera, or the face doesn't show.
  - **Thin heads** (the bonnethead's bonnet): the eyelids wait inside the head behind each eye until they close, so a head thinner than the eye shows them. Pass a bigger `lid_park`, keep the eye level (no upward `eye_turn`), and thicken the head where the lids wait.
  - **A signature can be a face part:** the horn shark's horns are its brows, so they tilt into its faces. Set big brows higher (`brow_lift`) so they clear the eyes in an angry V.
  - **The signature must show from the follow camera,** which sits behind and above. A belly can't be seen from there, and a mark on the head hides behind the first dorsal. The lanternshark's glowing belly also rises up the flank in a narrow band and rings the tail's base. The cookiecutter's collar is a ring round the body, with nothing in front of it on the back.
  - **A dark shark** needs stronger stamps (alpha up to about 0.95) and brows lighter than its head, or neither shows.
  - **Small dorsals** read as a fish's. Real cookiecutter dorsals are tiny; the model's are a little taller so it still reads as a shark.

### Personality

Each of the 34 sharks has an archetype drawn from its real behaviour, set in its recipe as `PERSONALITY` (style.md, "Personality"; the research is in `reports/Shark character personality design.md`). No two sharks of one built size share a temperament family:

| Tier | Shark | Archetype | What its face and shape show |
|---|---|---|---|
| S | Lemon shark | The Eager Rookie (sunny) | The starter, eyes forward and wide open, eager raised brows, an upturned grin of small pointed teeth |
| S | Dwarf lanternshark | The Night-Light (gentle) | Shy and wide-eyed, the roster's biggest eyes glancing down and away, worried brows, a small smile of tiny needles |
| S | Cookiecutter shark | The Cheeky Nibbler (trickster) | A cocked brow, a smug lower lid and a lopsided grin with its lips parted on a saw of huge lower teeth |
| S | Bamboo shark | The House Cat (chill) | Drowsy half-lidded cat's-slit eyes, whisker barbels, a tiny smile of small pegs |
| S | Epaulette shark | The Little Cadet (explorer) | Brave and determined, level brows, a steady focused look ahead and its chin up, the eyespots worn like shoulder badges |
| S | Horn shark | The Grouch (tough) | Horn brows in a scowl over half-shut glaring eyes, a downturned mouth and purple-stained teeth, head lowered |
| S | Bonnethead | The Beachcomber (foodie) | Mellow and friendly, relaxed lids, an easy smile, nibbling teeth with crushers behind |
| S | Swell shark | The Scaredy-Puff (gentle) | Huge round gold cat's eyes with tiny pupils glancing back, pinched worried brows, a nervous little grimace of teeth |
| S | Spiny dogfish | The Pack Pup (sunny) | Perky and happy, smiling eyes and raised brows, an open-mouthed pant showing a zigzag of small blades |
| S | Blacktip reef shark | The Lookout (gentle) | Jumpy and alert, wide eyes with small pupils, high brows, a small worried mouth, head up |
| S | Zebra shark | The Yogi (chill) | Serene half-closed eyes, a faint smile, its mouth resting slightly open |
| S | Wobbegong | The Shaggy Stubborn (tough) | Unimpressed flat lids over slit-pupil ambush eyes, a flat mouth in its beard with two upper and three lower fangs peeking out |
| S | Leopard shark | The Sun-Chaser (sunny) | Sociable and bright, smiling eyes, an easy grin of neat teeth, head up |
| S | Angel shark | The Sand Ninja (sage) | Patient and calm, level lids over slit-pupil eyes watching up from the sand, needle tips peeking from a closed trap of a mouth |
| S | Sawshark | The Tinkerer (explorer) | Big curious eyes sighting along its saw, raised brows, a pleased little smile |
| M | Mako shark | The Hotshot (ace) | Confident narrowed eyes with huge dark irises, a one-sided smirk and long daggers jutting from its grin |
| M | Bull shark | The Bulldozer (tough) | Small eyes under a low, heavy brow, a square jaw and a set mouth with a full row of broad teeth, head down to charge |
| M | Goblin shark | The Jack-in-the-Box (psycho) | One of the user's two villains (2026-10-31): an unhinged clown with wide, staring, sickly yellow eyes in plum sockets, mismatched pinpoint pupils and one brow cocked wildly high, a lopsided grin hanging open on splayed nail fangs, ready to spring |
| M | Nurse shark | The Napper (chill) | The laziest, heavy drooping lids, eyes drifting down, a slack mouth under its moustache, belly sagging |
| M | Blue shark | The Wanderer (explorer) | Big soft eyes gazing far away, a gentle smile, slim teeth |
| M | Frilled shark | The Phantom (sage) | Calm, browless and eerie, big level-lidded eyes, a half-smile parted on rows of trident teeth |
| L | Great white | The Curious Champion (leader) | A predator's stare, fierce but not evil (user, 2026-10-31: "the great white looks too kind"): hard-cornered eyes tipped up under a heavy focused lid, one glint, a firm V brow, and a wide grin of big interlocking triangles |
| L | Tiger shark | The Bottomless Foodie (foodie) | Eyes lit up at food, raised brows, a huge grin of hooked can-opener teeth and a round belly |
| L | Great hammerhead | The Stoic (tough) | A loner, heavy unimpressed lids at the hammer's ends, a flat downturned mouth |
| L | Thresher shark | The Fox (trickster) | The tier's showman, big clever eyes, a cocked brow and a sly lopsided grin |
| L | Sand tiger | The Softie (gentle) | Scary snaggle teeth always showing, but soft smiling eyes and raised inner brows |
| XL | Whale shark | The Big Friend (sunny) | Warm and kind, big smiling eyes, the widest smile of all, no teeth |
| XL | Basking shark | The Daydreamer (chill) | Spacey, drowsy eyes gazing up at nothing, its huge toothless mouth always hanging open |
| XL | Greenland shark | The Ancient (sage) | Heavy calm lids over cloudy eyes, bushy old brows, a faint wise smile with needle tips, a slight hunch |
| XL | Sixgill shark | The Night Watchman (tough) | Gruff, a flat thick dark brow over glowing green lantern eyes, a steady stare, comb teeth in the lower jaw |
| XXL | Megalodon | The King (evil) | One of the user's two villains (2026-10-31): a cruel tyrant, chin up, glaring from black eyes in red sockets, each burning round a pinpoint under heavy angry lids and hard V brows, over the biggest teeth in the sea |
| XXL | Helicoprion | The Puzzle (trickster) | Odd and quizzical, one brow cocked, eyes rolled up in thought, a lopsided grin and a spinning saw |
| XXL | Cretoxyrhina | The Ace (ace) | Sleek and focused, very large eyes narrowed to slits, a straight mouth and long clean blades |
| XXL | Ptychodus | The Gentle Strongman (gentle) | Humble and shy, raised inner brows, soft eyes looking down, a big closed smile of cobblestone teeth |

How the faces are built (toolkit.md, `studkit.shark`):
- **Eyes:** `lid_rest` and `lid_tilt` for resting lids, `gaze`, `pupil` and `pupil_aspect` for slits. A bigger or smaller eye goes in the `eye` tuple.
- **Brows:** `brow_tilt` (positive raises the inner ends: eager, worried, shy; negative is a V) and `brow_cock` for one raised brow.
- **Mouth:** the recipe's MOUTH line smiles or frowns at rest; `rest_smile` lifts one corner for a lopsided grin, and `rest_gape` parts the lips.
- **Teeth:** `build_head`'s `bite` (grin, overbite, underbite, closed, none), sizes, counts and `TOOTH_STYLE` shapes (rake, crooked, cusps, fangs, crusher tips).
- **Silhouette:** `sculpt()` bumps on STATIONS (a heavy jaw, a hump, a pot belly, a forehead), and the hero pose's head pitch for posture.
- **Gape:** `gape` sets each shark's bite angle.

Lessons from the first pass (2026-10-31):
- A grin needs the lips to meet: `chin` 0.9 or more, and `palate_lip="gum"` so a slightly open mouth shows gums, not a white strip of palate.
- Hidden teeth lean in with the jaw's flank, or their tips poke out of it.
- Teeth couldn't show at rest on an underslung mouth's front while the snout hung over it; lifting the snout off the lip fixed that. An underbite's teeth jut forward to clear it (the cookiecutter's saw).
- A big pavement of crushers costs triangles: Ptychodus went over 3,000 until its pavement went from 5 by 5 to 4 by 4. With the limit raised to 5,000 (2026-10-31), it went back to 5 by 5. At XXL's spread-out size its broad body's plates left no room again, so it's 4 by 4 bigger stones (v7).
- Teeth spaced along each jaw's own lip drift apart, because the lips differ in length, until teeth meet tip to tip at the sides. Space both rows along one lip.
- A closed mouth's band of gums on the skin read as teeth glued onto the lips, so it's gone: a grin or overbite rests with its lips parted over a slot, the teeth inside (style.md, "Teeth sit in the mouth"). Teeth still stop short of a floor taken at the mouth's front, not the lifted snout's.
- A hammer or a bonnet is the head's front, not a nose: lifting its underside moved the eyes and brows on it. Those keep `snout_lift=0`.
- The round nose, the chin and a second strip of gums cost about 150 triangles on a tiled shark. Ptychodus's pavement went from 4 by 4 to 3 by 4 to stay under 3,000.
- **Jaws, 2026-10-31:** with the jaws pivoting inside the head (rig-and-export.md, "How the head opens"), a part on the face that sits on plain Head stays behind when the snout lifts. Barbels, lures, lamps, extra teeth and the hammer's eyes ride the jaws through `SHARK.jaw_mix({"Head": 1.0}, p)`.
- An untiled shark maps the mouth's inside into its colour map unless "mouth" and "tongue" are palette parts. The bigger throat pushed the bonnethead's studs under 4.5 px until they were.
- When the colour line started to wave, it dipped behind the zebra shark's head, and its first gill slit fell on a tiled belly plate and missed. Set gills a little above the line's dip.
- A wide filter-feeding mouth shows its palate's outer strip in a gape: the basking shark's is mouth-red (`palate_lip="mouth"`), since its mouth hangs open anyway.
- A big bite stops at 100°: the basking shark's 90° gape plus a third flipped its jaw past vertical.
- A long jaw dropped wide on its own reads as a pink tongue hanging out. That was the basking shark's hero shot, its jaw down 68° with the resting gape. Its floor is now as dark as its roof (`build_head(…, tongue="mouth")`), and its feeding pose opens both jaws, the lower 32° in all and the upper 22°, so the mouth gapes round.
- **Outlines, 2026-10-31.** Things the exaggerated outlines turned up:
  - `belly_line`'s wave is seeded from the stations, so reshaping a body reshuffles the colour line and nudges the face's lines with it. To keep the old wave, pass its points as `belly`.
  - A gill slit that lands exactly on a plate seam misses its stamp. Move it 0.01.
  - With the shark turned side-on, a camera target's y only moves the camera nearer. Shift it along x to centre a longer tail.
  - The thresher's curved whip kinked into a zigzag while its skin weights stepped from bone to bone. Spread them along the blade.
  - `check_models --approve` builds in Blender too, so count it against any limit on parallel builds.
- **Eyes, 2026-10-31.** Things the eye round turned up (style.md, "Eyes by shark"):
  - A heavy resting lid hid the single glint high in the iris on 14 friendly sharks, the nurse and bull sharks worst. Their eyes read dead until `Shark._glints` kept glints clear of the lids.
  - `brow_tilt` turns a brow before it's laid on the head, so on a head that slopes under the brow it flattens away. The swell shark's worried brows and the sand tiger's kind ones rendered as stern V's. Use `brow_turn`, and measure the brow's angle against the eye in the renders.
  - A brow thinner than `brow_sink` sinks into the head. Keep `brow_sink` under the brow's thickness, as the angel shark's 0.025 under 0.035 does.
  - A brow set above the top of the head floats over it, as the sawshark's v5 brows did.
  - A cocked brow (`brow_cock`) on the default left side is the far one in every hero and face view. Use `brow_cock_side="R"`.
  - Parked blink lids can poke out of thin parts of the head. Look from below with the mouth open too: the thresher's lids showed through the roof of its open mouth there, and the hammerhead's out of the hammer's underside.
  - On a hammer, resting lids pulled back (SURPRISED, bites) show as thin folds above and below the eye, because the eye is taller than the hammer's tip. That's still open.
  - A glow rim as deep as the white read as goggles on the sixgill shark. `geo.eye`'s rim is now a thin plate behind the white's face.
- **Each shark its own, 2026-11-24.** Things the round turned up (style.md, "Each shark its own, on jaws built for their teeth"; toolkit.md, "Solid teeth, heavy jaws and marks"):
  - Count the teeth before rendering: a tooth is three quarters of its spacing, so width and `shrink` set how many fit. A hunter's upper row reads best at 10 to 17.
  - The front teeth are the hardest to make big. The slot at the front of the mouth is limited by the snout above and by half the jaw's depth below, so a slim snout (the blue shark's, Cretoxyrhina's) keeps short front teeth however deep its chin; the side teeth are the ones that show.
  - On a round head the lower lip sits well inside the upper one, so the upper side teeth lean in and read smaller than the lower ones from three-quarters (the megalodon's, the sixgill's). A lower tooth's width is capped at the upper row's spacing, so a saw grows taller, not broader (the cookiecutter's).
  - A fang taller than the resting slot is tipped back into the mouth out of sight. One row takes one tooth form, so dagger fangs can't stand among blade side teeth; `fangs` picks an off-centre pair when the row's count is odd, so tune the width for parity.
  - A long thin dagger with more `bend` than its root is deep turns its lower faces inside out (the winding check catches it). The goblin shark's nails are `bend=0.18, thick=0.8`.
  - White teeth on a wide white rim don't read: the tiger shark and the sand tiger paint the lower rim as gum (`gums="realistic"` with `gum=` and `rows=` held at the light level). That makes a face fiercer, so use it where the archetype can take it.
  - Moving the mouth corner back moves what hangs off it: the eye and its parked lids, the first gill slit (keep it behind the corner and off station seams), barbels, the colour line's dip, `HEAD_END`-style constants in a `part()` function, `joints[0]`, and every bite camera. The swell shark's puff tore at its new corners until a station that doesn't swell went in behind them; the frilled shark's throat came out under its neck until `throat=0.5`.
  - A snout drawn out to a needle reads as a bill (the mako's first try, shortened on review), and two long snouts in one tier stop being a signature. Compare a tier's outlines with `scripts/lineup.py` before settling one shark's.
  - Barbels that hang straight down in front of the mouth read as tusks. Sweep them out and back (the bamboo, epaulette and nurse sharks').
  - `geo.fin` paints two parts, so a fin with a pale band under a dark tip is built in two lengths meeting on one station (the blacktip's). `SHARK.gills` and `SHARK.scars` lay three pieces a mark, 36 triangles; a shark at the limit calls `gill_slit` with two (the megalodon). `torn()` adds three stations a notch, which the megalodon's budget couldn't take: its recipe has its own `_bitten`.
  - A body's front edge can't be notched: the hammerhead's notch is two flat lobes in the hammer's plane, and reads from above only.
  - Pointed teeth made the gentle Ptychodus look fierce, so its lip teeth stay blunt plates: solid teeth are for sharks whose archetype shows them.
  - Lengths moved with the outlines (the thresher 43 to 47 studs, the goblin 27.5 to 31.5, Cretoxyrhina 80 to 84.5 and others). The wiki's size-tiers page, `SharkSeats`, `SharkHulls` and `SectionData` describe the meshes in the game, which are the old ones until these are imported, at the developer's yes.
- Archetype names and hooks must be original too. The hammerhead was first called "The Lone Ranger", a famous character's name, so it's The Stoic. The great white's hook is its curiosity, an idle that spy-hops to look around, not its grin, which would lean on Finding Nemo's great white.

### Fixed-size studs on big models

Studs keep one size on every model (user, 2026-10-30), and each doubling of a model's length needs four times the pixels. The lemon shark's 512² map is already at the smallest readable stud, and a 256² NPC map runs out at about 3.5 studs of fish. Past that, the "smallest stud" check fails.

**Decision: shared stud tiles**, the cheapest option (user, 2026-10-30: "whatever the cheapest option is for big sharks will work"). The same goes for big NPCs. Each tiled part gets a few studded tiles in the model's one map, and every plate of that part shows a patch of one of them at true scale. Compared with the alternatives:

| Option | Extra cost per big shark | Why not |
|---|---|---|
| **Shared stud tiles** (chosen) | Triangles only. No texture memory, no draw calls. | — |
| A 1024² map | 4× the texture memory; would change the wiki's 512² limit ([rendering](../../../../wiki/systems/rendering.md#textures-decided)) | Only reaches about 2× the starter's length, since 1024² is the largest the Roblox docs give |
| Several MeshParts, each with a map | Draw calls and texture memory | Still runs out at the top tiers |
| A tiling material (MaterialVariant) | Possibly nothing | Untested: whether it tiles by studs on a MeshPart and combines with a colour map on a skinned mesh. If a Studio test shows it does, it replaces the tiles. |

**How it's built** (2026-10-31, first used on the ocean sunfish; toolkit.md, `STUD_TILES`):

- **Geometry:** build the loft with `body.refine` and the fins with `geo.fin(..., tile=)`, so plates come out about tile-sized. The extra triangles go with the model's surface area. The 5.4-stud sunfish came to 548 triangles at 1-stud tiles.
- **UVs:** each tiled quad shows a true-scale patch of one of its part's tiles, at a random spot and quarter turn, so the repeats are hard to spot. Stretching whole tiles onto plates squashed the studs into bars. Faces that aren't quads, such as caps, and faces with explicit stamps keep their own islands.
- **Paint:** each tile is the part's colour with a shade variant and a stud patch from its `STAMPS` rule. It has no bevel band, because a plate shows any patch of a tile, so the tile's edges aren't plate edges; the facets still read by lighting.
- **Map space:** every tiled part costs a tile set, so tile as few parts as you can and drop separate head parts. On the sunfish, 6 parts with 4 variants pushed studs under the 4.5 px floor, and 4 parts with 3 variants passed.
- **Budget:** big NPCs and the bigger shark tiers will go past their triangle budgets as they grow. Raise the budget per recipe with a comment saying why: big models are few on screen. For sharks, check the total against 5,000 and raise it with the user, or cap the size (wiki size-tiers, open questions).

## Fish

The reference fish is `art/models/reef-fish/`, approved at v2 (2026-10-31).

- **Body:** a lofted body with `body.fish_profile`: a narrow back, one tall flat flank plate and a chamfered belly, about 20 triangles per station gap.
  - **Why that profile:** studs keep one size, so a small fish needs big plates to carry any. `round_profile` cut the reef fish's flanks into plates too small for a single stud.
  - **Proportions:** 6 stations; make it chunkier than the real species, since a real damselfish reads as a sliver from above.
  - **Fins:** `geo.fin` slab fins and the tail-fork rule from toolkit.md.
  - **Budget:** the reef fish came to 472 triangles and carries about 6 studs.
- **Fins that read:** broad paddle tail lobes and pectorals. Narrow lobes read as two sticks, and small pelvic fins under the belly read as legs, so leave them out.
- **Face:** eyes with whites and one catchlight (style.md, "Faces"). Prey should look friendly and edible, and the eye must still be the highest-contrast spot at 48 px. A cool iris on a warm fish keeps it so. No lids or brows: NPCs get no face bones.
- **Rig:** Root (no weights), a body bone and one or two tail bones. The game sways the tail bones on the nearest fish, and sways rigid fish by CFrame ([animation](../../../../wiki/systems/animation.md)).
- **Variants:** a species is one recipe; colour variants are tints (above). Different body shapes are different recipes.
- **Size:** build at the game size. A `DETAILS` entry with the lemon shark's side-view camera (distance 13.5, height 0.3) renders the fish at the shark's scale for a side-by-side check.
- **Drawn bigger, and vibrant** (user, 2026-11-06): the game draws small fish up to 2.4 times as long as they're built (`drawScale`, [fish-simulation](../../../../wiki/systems/fish-simulation.md#tier-a-calm-schools)), so keep building them at their real size, and give each species a saturated colour of its own that holds in the water (style.md, "Colour"). No silver flanks and no pale bodies: they vanish. A new or changed colour map is a new upload (AGENTS.md).
- **Big fish:** a 256² map draws fixed-size studs at a readable size only on fish up to about 3.5 studs long (the tuna is 3.1). Bigger fish use shared stud tiles: the ocean sunfish (5.4 studs), the barracuda (10.1) and Leedsichthys (13.3). Tile only a few parts, with 3 variants each, or the studs drop under the 4.5 px floor.
- **Markings on a tiled body** are thin flat plates or whole plates in another part, not painted stamps. The barracuda's bars started as stamps, which need the flank's own plates in the map, and that pushed its studs under the floor.

## Pufferfish

- **Two states, calm and puffed:** radial puff bones (`art/models/pufferfish/`, 2026-10-31). Roblox bones move but can't scale (rig-and-export.md), so a pose can't simply grow the body.
  - **How:** six bones around the centre move outward with `"loc"` to balloon the body. The skin follows them at 75%, with the rest on Body, and the spines at 100%. So the spines lie nearly flush when calm and stand out when puffed. It's one mesh, and the bones move only when it puffs.
  - **Rejected:** a second, inflated mesh swapped in with a pop (two assets), and tweening the MeshPart's Size (uniform, so the eyes and fins grow too).
- **Spines cost triangles:** 27 spines came to 836; 14 fit the 700 budget.
- **Readability:** the puffed silhouette must read at 48 px, so the puffed pose is in `POSE_TESTS` and is the hero shot. It reads as a spiky ball.
- **The puffed pose as a mesh of its own (2026-11-13):** pooled fish are rigid, so the puff bones can't move them. The recipe also exports the puffed pose baked into a bone-free mesh, `pufferfish_puffed_rigid.fbx` (`EXPORTS` with `pose=puffed()`: the same faces, UVs and colour map, 680 triangles, 1.35 × 1.54 × 1.20 studs against the calm 0.90 × 1.41 × 0.80), which the game swaps in while a pufferfish is puffed ([fish-simulation](../../../../wiki/systems/fish-simulation.md#scatter-decided)). It's an upload of its own: the developer sees it and says yes to it first.
- It's probably a hazard, but hazards aren't designed yet (wiki "Not designed yet"). Warning cues such as spines and contrasting spots can sit on a friendly face.

## Crabs

- **Body plan:** a wide carapace (a flattened lofted body or a chamfered box), 8 walking legs in 2–3 segments, 2 claws and eye stalks. Legs eat triangles, so use 4-sided segments and skip end caps that can't be seen.
- **Toolkit:** `geo.limb`, a chain of square-section segments between joint points, builds the legs, claw arms and eye stalks (toolkit.md).
- **Rig:** drive the gait from 2 bones. Weight legs L1, R2, L3 and R4 to one bone and the other four to the second, then rock the two against each other. That reads as scuttling and costs only 2 bone moves per frame. Rock them about 26°: 16° was too small to see. The claws get finger bones for a snap on near crabs.
- **Face:** plate eyes on stalks; no lids or brows. Prey crabs get whites; the giant crab's small dark eyes are a danger sign.
- **Built (2026-10-31):**
  - **Hermit crab:** 392 triangles. The tinted shell carries the colour variants and the crab stays red. The shell's opening must be dark so it reads as a hole: a pale flat plane read as a lid.
  - **Giant crab:** 740 triangles, with a tiled carapace and eight three-segment legs. `TRI_BUDGET` is 1,000.
- Crabs walk on the seabed, which the fish simulation doesn't cover yet ([fish-simulation](../../../../wiki/systems/fish-simulation.md), open questions).

## People

**Don't build people with this skill.** They're real Roblox avatars, R6 or R15 with their clothing and accessories, taken from the friends of the players in the server or a curated list of 100+ accounts (user, 2026-10-30). The wiki's [people](../../../../wiki/systems/people.md) page has the design. What the skill decides for people is only how their eat effect looks: blocky red bits (style.md, "Colour").

## Sections and skeletons (user, 2026-11-05)

The user: "split sharks and other enemies into around 12 sections (potentially much less or much more depending on size) that can be bit apart to reveal the skeleton. Do research and find references for the flesh and skeletons of each." Each new creature that can be bitten needs an `INSIDES` block ([toolkit.md](toolkit.md#sections-and-skeletons-2026-11-05)), with its anatomy looked up first. The [report](../../../../reports/Shark%20bites%20flesh%20and%20skeletons.md) has what's inside every model built so far, with sources. In short:

- **Sharks:** cartilage, so blocky tile-stamped blue-white, no ribs to speak of, and white flesh with a strip of plum. A shark's skeleton isn't bone: don't draw it like a fish's.
- **Fish:** real bone, long ribs, spines and rays. **Whales:** cream blubber over plum meat, a huge skull, flukes with no bone beyond the column. **Turtles:** the shell is the skeleton's roof. **Crabs:** the shell is the skeleton, so struts under it. **Squid and jellies:** no bones at all (a pen and a beak, or loops and a core).
- **Giants and vehicles:** their own kind: dark or glowing bones; hull frames from the hull's real outline, with no blood.
- **People** have no sections and aren't built here: they lose limbs and parts of limbs as avatars ([people](../../../../wiki/systems/people.md#bitten-decided)).

## Other release creatures

The rest of the release food chain ([food-chain](../../../../wiki/systems/food-chain.md)). Each is an NPC (`CLASS = "npc"`), built on 2026-10-31 and waiting for the user's review. Prey get tints and a golden version; hunters and hazards that aren't eaten don't.

### Shrimp swarm

- **One mesh, 12 shrimp,** so a whole swarm costs as much as one fish: 576 triangles. Two shimmer bones each take half the shrimp.
- **No studs:** the shrimp are too small for fixed-size studs, so they're flat colour and the swarm reads by its count.
- **Budget:** 3-segment bodies with two eye boxes came to 864 triangles. 2 segments and one eye bar fit the 600.

### Squid and giant squid

- **Arms:** each arm is one segment, with its base on Arms1 and its tip on Arms2, so two bone moves curl all eight. The fins and tentacles get a bone each.
- **The ink cloud** is a game effect, not part of the model.
- **Giant squid:** the squid's design grown to 14.2 studs, on shared stud tiles, with two-segment arms. Its signature is a pair of huge golden eyes, since real giant squid have the biggest eyes of any animal. 924 triangles; `TRI_BUDGET` is 1,000.

### Jellyfish

- **Glow:** `GLOW_PARTS` writes an emissive mask (toolkit.md). Keep `GLOW_STRENGTH` low: 1.6 blew the glowing parts out to white, and 0.45 keeps their colour.
- **Rig:** the game bobs the bell by CFrame. Two bones sway the oral arms and the tentacles.

### Orca

- **A hunter:** dark eyes, and no tints or golden version. On a real orca the white eye patch is the face's strongest spot, so the patches carry the read.
- **Patches are whole plates** in the white part, chosen by plate row and position along the body (`_region` in the recipe). Pick rows for the patch's shape: the eye patch is one row tall and two plates long, while two rows made a tall square.
- **Swimming:** it sweeps its tail and flukes up and down, so the Tail and Flukes bones bend about X, not Z like a fish's.
- **Flukes** are broad swept blades with a notch in the middle; thin lobes read as sticks. The tail stock is deep and narrow, like a keel, not a cone.
- **Mouth:** cut the head at the mouth line, as on the lemon shark.
  - In front of the corner, the body's profile folds into a flat, dark rose palate.
  - The jaw is the part of the head below the line, on the Jaw bone, so it closes flush.
  - The upper teeth hang from the palate's edge and the lower teeth stand on the jaw. Each set hides inside the other piece until the jaw opens.
  - The corner needs blended weights (rig-and-export.md, "Weights").
- **Budget:** 1,032 triangles, with `TRI_BUDGET` raised to 1,200, since a server has only a few pods.

## Vehicles and gear for avatars (2026-10-31)

This section and the six after it cover the 42 models that nine helper sessions built on the night of 2026-10-31 from the user's list: "I need these modelled. You decide the size/tier of each. Can even be much bigger than the biggest sharks. I'll go to sleep while you work on each. Do the same stylization and exaggeration and personality for each, but also think about materials and surfaces too." **The user hasn't reviewed any of them yet**; a few changed after the coordinator's review. Each folder's `feedback.md` holds its decisions and open questions, and each recipe's docstring its design. The studkit gaps the helpers hit and the code they share in `art/models/_kits/` are in toolkit.md, "Known gaps" and "Kits".

People are avatars, so these are the vehicles and gear around them. `studkit.standin` figures show the riders, crews and wearers in the renders and never export.

| Folder | Archetype | Signature | Size (studs) | Class | Triangles (+ glass) |
|---|---|---|---|---|---|
| `surfer` | The Beach Bum | A bite out of the rail: five tooth scallops over the foam core | Board 7 | prop | 1,146 |
| `diver` | The Curious Tourist | A coral-orange camera rig with a glowing strobe | Kit for one avatar, 8.3 with fins | prop | 1,154 + 10 |
| `spear-diver` | The Hunter | The speargun; its spear rides its own bone | 12 overall (gun 4.1, spear 3) | prop | 1,144 |
| `shark-cage` | Shark Tours | The cage, a corner caved in by a bite | Boat 30, 35 with the cage | vehicle | 4,614 |
| `fishing-boat` | The Old Tub | The wheelhouse's weary face under a sagging visor | 32 | vehicle | 3,805 + 6 |
| `mini-sub` | The Curious Bubble | A bubble dome wider than the sub, the driver inside | 11.8 | vehicle | 2,372 + 156 |
| `attack-sub` | The Hunter-Killer | A shark's outline (flat chined hull, swept dorsal, manta wings) and red slit eyes | 40.9 | vehicle | 2,532 + 168 |
| `helicopter` | The Pest | Two glass bug-eye domes, the crew as pupils | 38 (rotor 28) | vehicle | 3,352 + 232 |
| `fighter-jet` | The Hotshot | Shark-mouth nose art | 47.8 (span 34) | vehicle | 3,854 + 164 |
| `airliner` | The Big Cheerful Bus | Windscreen eyes with the pilots behind them, a painted smile | 152 (span 131) | vehicle | 4,688 + 40 |
| `big-sub` | The Iron Leviathan | One burning sonar eye under a steel brow; missile hatches on bones | 232 | boss | 9,114 |
| `cruise-ship` | The Party Host | A rainbow waterslide corkscrewing off the top deck | 340 | boss | 9,452 |
| `aircraft-carrier` | The Iron Warden | The island's bridge windows scowling under a V visor | 420 | boss | 6,188 |

- **Class, tiles and K:** gear is `prop` (1,500 triangles, 256²), with one FBX per accessory through `EXPORTS`. Boats, subs and aircraft are `vehicle`; the big sub, cruise ship and carrier are `boss`. K is 1 up to the fighter jet; the airliner, big sub, cruise ship and carrier have macro studs ("Giants past XXL", below). Tile the big surfaces (hull, deck, cabin walls, roof, net) at 1.2–2.2 studs and make every small part a palette part (rails, rings, windows, bars, ropes), then cut every tiled face to the tile and run `stretch.py`. The divers' kits are untiled; a 7-stud surfboard fits 256² only on 0.8-stud tiles.
- **Size it to the stand-ins.** Every seat, deck, rail, door and cockpit fits the 5.2-stud figures: that's what shows the scale. A seated figure stands 3.7 studs above its seat (hip pivot 0.5, torso 2, head 1.2) and is 4 studs across the arms. Under a narrow canopy, sink the seat until the shoulders are inside the hull and hang the arms (`limbs=dict(right_arm=(4, -4), …)`), and leave 0.1–0.15 more headroom than the smooth curve says, since flat facets cut inside it. Colour the figures' shirts and trousers (`torso_part`, `legs_part`), or they read as part of a grey hull.
- **A face from real parts** (style.md, "Personality for things that aren't animals"): windows and domes as eyes with the crew as pupils, a grin of bridge windows, a V visor for a scowl, nose art on the jet. Bunting that frames the face beat a rope across it. Two round lamps at a bubble's upper corners read head-on as a famous cartoon mouse's ears: keep paired lights close together, overlapping the main outline.
- **Paint as geometry** (`decal` in `c_subs` and `d_air_ships`): convex shapes clipped to the faces and laid on them as palette parts, so nose art, windows, deck lines, balconies, portholes and logos cost no map space. Lift them 0.03–0.08 off the surface at K 1 and 0.3–0.7 on the big ships, or far cameras z-fight.
- **Glass** (`GLASS_PARTS`): clear acrylic at opacity 0.16 (0.22 read milky in the studio world); smoked at rgb (64, 74, 90) and 0.42 still shows heads. Glass inside an opaque hull doesn't show, so a canopy can be a whole ellipsoid sunk halfway in. Glass is a palette part and takes no painted glint: lay two thin white strips just outside it (`streak`). A painted glint also repeats on every plate of a curved part (chevrons on the surfboard's nose), so keep it for single big faces: tank facets, a lens cap, opaque bridge windows.
- **Cockpits seen through glass** need an inside that faces in (`d_air_ships.loft_in`), since Roblox draws one side of a face. The renders draw both, so a wall between the glass and the pilots hides them in the sheets but not in the game: build nothing in front of them. Pick a window's hole faces by their outline seen from the front, not by depth; a y-range missed the nose's front faces, which then hid the eyes.
- **Drop hidden faces** (part None): the carrier's hull top under its deck saved about 1,700 triangles, and leaving out each cruise-ship deck under the next tier kept it under 10,000.
- **Swept fins** stretch tiles past their cut, because their plates are sheared: pass `geo.fin(tile=TILE * 0.72)` to `0.8`, and put the thin tip caps on a flat palette part. Choose a ring section whose arcs come just under the tile: the airliner's 8-point section refined to 30 edges, a 10-point one to 20.
- **Moving parts get bones.** The cage swings under the A-frame like a pendulum (counter-rotate it against its parent's tilt so it hangs plumb), the winch cable is three overlapping lengths on two bones (it pays out 11 studs without scaling), the jet's flames are parked inside the nozzles and slide out, and hatch lids are built open on a bone whose head sits on the hinge. Signs on a leaning bone are easy to get backwards (the A-frame first tilted out): check every pose in `poses.png`.
- **Gear on an avatar** rides bones named after the R6 parts (Torso, Head, RightArm…), with the stand-in on `Standin*` children, so a kick swings the fins (`b_surface.figure`; studkit's figure rides one bone). Each accessory is its own export from the one map, and two can't share a part name. The kits are built where they sit on the swimming stand-in, so each needs its attachment set once in Studio. The R6 swim pose nods the head back 60°, into a tank's valve: set the tank low (the valve's top about 1.7 studs up the torso) or nod less (the spear-diver's −52).
- **A bite reads on the outline:** the surfboard's crescent from above and below, the cage's only once it caved in a corner post.
- **Hero cameras:** the signature nearest the camera and in profile (the cage boat from a rear three-quarter); the surfer from steeply below, as a shark sees it.
- **No text and no real liveries:** no names, numbers, flags or roundels (the trawler's bow is plain, the carrier's deck markings are lines only), and logos are plain shapes: a fin, a yellow fish, a smiling sun. The helicopter's sunshade brows read as a floating bar and its side windows floated off the facets, so both went.

## Projectiles and mines (2026-10-31)

None reviewed by the user yet. Dozens can be in view at once, so they take the cheapest classes that fit, and each ships a bone-free `_rigid` copy. K is 1. The spear-diver's spear (92 triangles) is an export of that kit.

| Folder | Archetype | Signature | Size (studs) | Class | Triangles |
|---|---|---|---|---|---|
| `torpedo` | The Grinning Fish | Nose art: a wide grin with a zip of teeth, lazy-lidded eyes | 7.1 | projectile | 394 |
| `missile` | The Screamer | An angry face on a blunt nose: chevron brows, red seeker eyes, a screaming scoop | 12.2 with the flame | projectile | 380 |
| `sea-mine` | The Grump | A red warning-lamp eye under an iron brow on its own bone, in a crown of brass horns | Ball 6, 19.2 tall with chain and sinker | prop | 1,368 |

- **Studs at 256²:** a 7-stud torpedo holds fixed-size studs untiled if only its body carries them: with the nose under flat decals and flat-coloured fins, its studs went from 3.5 to 5.0 px. A 12-stud missile needs tiles (2.6 studs). Tile slots quantise: three 2-stud slots fit a row of a 256² map, so 3 variants of 2 parts capped the missile's studs at 4.7 px, and 2 variants gave 6.1. The mine tiles its ball, flange and sinker at 1.2 studs.
- **A face that reads head-on and side-on:** paint on a long pointed cone shows only from the side, so the missile's brows vanished head-on until its nose went blunt, a bullet that looks forward. Brows that make a V head-on and a scowl in profile run from low near the tip to high and back.
- **Paint on a revolved body** (`c_subs.decal`): convex polygons in (y, angle), clipped to each facet. Split crescents into quads (`strip`), and keep the paint between the first and last ring, since a cone tip's fan isn't covered.
- **Count triangles before adding a part:** a lamp with 8 sides and a lens is 56 (two seeker lamps pushed the missile past 400), a decal disc 6–8, a 6-sided horn 30, a chain link 32, a 9-blade rotor 162.
- **Rust in patches, not a pattern:** a regular plate pattern read as a disco ball on the mine; a few patch centres with ragged edges, bigger low down, read as rust.
- **Rigs:** the torpedo's two propellers turn opposite ways on bones of their own; the missile's flame rides a bone for a flicker (bones can't scale, so the game jiggles it or swaps it for an effect). The mine's Root is the ball's centre, so the game moves it by its ball; three chain bones sway the chain, Anchor rides its end, and the brow drops on its own bone as a shark comes near.
- No warning text or numbers. Wakes, smoke trails and explosions are game effects, not mesh.
- **Open questions** (feedback.md): flames as particles instead of mesh, and whether the mine's sinker should sit on the seabed with the chain rigged up from it.

## Giants past XXL (2026-10-31)

None reviewed by the user yet. Every model past XXL (about 80 studs) has macro studs, K times the usual size, which is still a proposal waiting for the user's go-ahead (style.md, "Giants past XXL"; toolkit.md, "Macro studs"). This section gives every giant's K, then covers the whales, the ancient turtle and the mythic giants; the big vehicles, the SCPs and the ??? tier have sections of their own.

| Model | Size (studs) | Class, map | K: brief → built | Why it moved, or what it costs |
|---|---|---|---|---|
| `cachalot` | 116 long | vehicle, 512² | 1.4 → 1.4 | At K 1 (2.4-stud tiles) it came to 6,800 triangles |
| `ancient-turtle` | 141 long, 152 across | boss, 1,024² | 1.4 → 1.4 | 9,354, once the plastron went palette |
| `airliner` | 152 | vehicle, 512² | 1.9 → 1.9 | 95% of its triangles |
| `big-sub` | 232 | boss, 1,024² | 2.1 → 1.5 | A body of revolution is cheap per area: 9,114 (K 1.6 gives 7,906) |
| `moby` | 249 | boss, 1,024² | 2.2 → 1.9 | The smallest that fits: 9,928 |
| `cruise-ship` | 340 | boss, 1,024² | 3.1 → 3.1 | 95% |
| `aircraft-carrier` | 420 | boss, 1,024² | 3.8 → 3.8 | 62%, so a smaller K would fit (untried) |
| `umibozu` | 431 tall | boss, 512² | 3.8 → 5 | Its huge round body |
| `kraken` | 503 across | boss, 512² | 4.5 → 5.5 | Eight long arms, suckers and a reef |
| `scp-3700-1` | 548 | boss, 1,024² | 4.5 → 4.5 | 8,109 |
| `lyngbakr` | 655 | boss, 512² | 6 → 6.5 | Its round body |
| `cthulhu` | 664 tall | boss, 1,024² | 6 → 6 | K 5 fitted only while plates stretched tiles up to 11 times; cut to the tile, it cost 10,216 |
| `scp-1128` | 752 | boss, 1,024² | 6.4 → 6.4 | 7,752 |
| `leviathan` | 798 | boss, 1,024² | 7.3 → 7.3 | K 6 cost 10,670 and K 7 8,790 |
| `jormungandr` | 1,375 | boss, 512² | 12.7 → 10 | A thin serpent costs few triangles for its length |
| `goldfish` | 1,552 | player, 512² | 20 → 22 | Its double tail |
| `scp-3000` | 1,605 | boss, 1,024² | 14.5 → 14.5 | Kept to match its tier; the map had room for about 6 |
| `scp-3700-2` | 1,900 | boss, 1,024² | 17 → 17 | Kept to match its tier |
| `scp-169` | 2,000 | boss, 1,024² | 18 → 18 | 8,535 |
| `planets` | 140–1,900 | boss, 1,024² | per body → 20 or 27 | 20 on the Moon, Mars and Earth; 27 on Jupiter and Saturn, to fit the map |
| `stars` | 316–1,867 | boss, 1,024² | per body → 24 | 6,912 for all three |

- **Choosing K.** Length ÷ 80 (5,000 triangles) and length ÷ 110 (10,000) are starting points. A K costs the triangles of plates cut to its tile, so run `stretch.py` before trusting a count (Cthulhu). Thin serpents and bodies of revolution fit a smaller K; round, bulky bodies need a bigger one. On a fully tiled model the smallest stud's px is the same at any K (the big sub's stayed 16.55 from K 1.3 to 1.8): triangles set K, not the map. `estimate.py` has no K option, so edit K in the recipe (`--tile` swaps the TILE line). Explicit stamps' sizes take K too.
- **One K per tier, or the smallest that fits?** The brief asked for the smallest K the budget allows, and the cachalot, Moby and the big sub went below its suggestion. The SCP helper kept the brief's K on thin bodies with room for much less, so their studs match their tier's (creatures that swim together carry studs of one size). Nobody has decided: ask the user.
- **512² or 1,024²:** with macro studs the limit was always triangles. The kraken, Jormungandr, Lyngbakr and umibozu draw 5.4–8 px studs on 512², a quarter of the texture memory, and the same saving again on each MATERIALS and GLOW map. Try 512² first on any boss. The 1,024² giants with studs over 10 px (Moby, the big sub, the ancient turtle, Cthulhu, the cruise ship and every SCP but SCP-169) would probably still pass at 512² with studs half as wide; that's untried (`estimate.py --texture 512`).
- **Bones:** the kraken has 56 (four per arm, five per hunting tentacle, ten for the face), Jormungandr 47 (28 in its spine), Cthulhu 40, the leviathan 39, Lyngbakr 30, the ancient turtle 17, and the umibozu, cachalot and Moby 15. A player shark has 31–35. Roblox publishes no bone limit ([animation](../../../../wiki/systems/animation.md), open questions), and only one or two bosses should be in view, but measure it.

| Folder | Archetype | Signature | Size (studs) | Class | Triangles |
|---|---|---|---|---|---|
| `cachalot` | The Grumpy Bruiser | A battering-ram head 40% of its length over a narrow peg-toothed jaw | 116 long | vehicle | 4,896 |
| `moby` | The Legend | A forest of rusted harpoons trailing ropes, a crooked jaw, a pyramid hump | 249 long | boss | 9,928 |
| `ancient-turtle` | The Elder | A reef and a crumbling shrine on its back, sized for avatars | 141 long, 152 across | boss | 9,354 |
| `kraken` | The Ancient Schemer | An island on its back; two hunting tentacles raised like hooks | 503 across | boss | 8,752 |
| `jormungandr` | The World Serpent | A gold two-strand interlace down its back; it can bite its own tail | 1,375 long | boss | 6,294 |
| `lyngbakr` | The Sleeping Island | Heather, pines, a hut and a campfire on its back | 655 long | boss | 7,869 |
| `umibozu` | The Silent Monk | The giant ladle, and pale glowing eyes in a bald dome | 431 tall | boss | 9,158 |
| `leviathan` | The Armoured Wrath | Rows of keeled bronze shields; fire behind its teeth | 798 long | boss | 8,702 |
| `cthulhu` | The Dreamer Awakening | An octopus head whose face is a mass of feelers | 664 tall | boss | 9,528 |

- **studkit.shark carries more than sharks.** Lyngbakr is a `Shark` on whale stations: its baleen is an upper tooth row (`bite="closed"`, thin `tip=0.5` plates in a dark colour) that shows when it yawns, and `lower=(0.05, 0.01)` leaves the lower row out. Its horizontal flukes are two `curved_fin` lobes with `hint=(0, 0, 1)` on FlukeL and FlukeR. Jormungandr and the leviathan are Shark subclasses on a long spine chain (`Serpent` in `e_mythic` and `f_mythic`): keep the base's first six joints for the jaw and throat, override `weights()` and `bones()`, and pass `belly=`. On a head of its own, `e_mythic.Face` puts Shark's eyes, lids and brows on any surface.
- **One soft mass has no seams.** The umibozu's first head, a ball on narrower shoulders, shaded as a visor ring, and squarish sections gave it a box of a chest (the coordinator: "reads as a black robot in a helmet"). Now every station from the belly up is a little narrower than the one below, the sections are round (sq 2), the lean comes from tilted rings, and the arms are rooted deep inside and capped.
- **Plates on curves stretch:** a leaning body lofted from level rings, the outside of a bend and a bulging dome all shear or lengthen plates past their cut. Space rings by the longest distance on the skin, turn them square to the lean, and close round ends with shrinking rings, not an n-gon cap (toolkit.md, "Known gaps"). Cthulhu still has 22% of its mantle stretched 1.4–2 times, and the leviathan's ribbed fins up to 1.6.
- **Small parts read at boss scale when thick and flat-coloured:** barnacle clusters, hex suckers, coral, pines, hanging drops. Moby's harpoons only showed at 96 px once they went from 1.2 to about 3 studs thick. A stud tile on a 4-stud barnacle reads as noise.
- **Faces:** eyes past about 30 studs need more than `geo.eye`'s eight sides, or they read as goggles (`e_mythic.round_eye`, `round_lid`). Lids parked behind eyes high on a long flat head poked into the open mouth: the leviathan's `lid_park` is 0.16, not 0.42. On a sloped head start brow tilts near 0; the kraken's −16° stood its brows on end. A side-eyed giant's expressions need a `base_pose` turn that shows the eye.
- **Surfaces:** wet (0.35) and slime (0.18) mirror the studio world's horizon as white patches on big round bodies; roughness 0.5 reads as an old whale, 0.32 as glossy black. A pale strip down one side of each ink stream reads as wet gloss in any light. The leviathan's furnace glows on the gums, throat ridges and gullet, with the jaw's floor kept dark: glowing, it read as a yellow plank of a tongue.
- **Framing.** POSE_TESTS share one camera, so move a long pose to the origin with Root `"loc"` and push it back to fit; `e_mythic.unpose` finds a moved pose's focus. Flukes seen edge-on read as a spike or a tusk: give them thickness at the root and a deep tail stock that ends blunt between them, and pose the hero mid-stroke (flukes about 30° up; for a bone pointing +Y, rx > 0 lifts its end) with the camera about 25° above and 50° off head-on, and the follow camera high behind. A flat coil reads as a swim ring: show a serpent as a long S receding on a diagonal ("SCP creatures", below). Avatar-sized things on a giant (a hut, sailors, a rowboat) are specks in a whole-body shot, so give them their own DETAILS close-up.

## Merfolk (2026-10-31)

Neither reviewed by the user yet. Two characters for ages 8–15, not pin-ups (the brief): the mermaid wears a fitted top of scales and the siren a dark scale bodice, from the neck to the waist. Both are `prop` (1,500 triangles, 256²) at K 1, with 31 bones: hips, spine, chest, neck, head, five tail bones and a fluke, arms and hands, three hair bones and the face. Variants are tints of the tail, fins and top, plus golden prey; the hair and skin keep their colours (more skin tones would need a second map or tint mask, an open question).

| Folder | Archetype | Signature | Size (studs) | Class | Triangles |
|---|---|---|---|---|---|
| `mermaid` | The Playful Explorer (sunny trickster) | An iridescent checkered tail to a scalloped fan fluke, and coral-pink brick hair | 5.9, crown to fluke | prop | 1,448 |
| `siren` | The Lure (eerie trickster) | The song: glowing chevrons down the throat and glowing ringed eyes, over a jaw that drops much too wide | 6.8, crown to barbs | prop | 1,496 |

- **Tile every textured part, even at 6 studs.** Untiled, about 700 small islands with 3 px of padding each filled the 256² map, though the faces total only 20 square studs: 2 px studs. With every textured part on 0.9-stud tiles (2 variants, `ngons=True`) they're 5.5 px, with no stretch.
- **Glossy hair** can't take a painted `glint` on tiled parts, so each strand gets one thin highlight quad in a palette part (`hair_hi`).
- **Eyes on a budget:** `geo.eye` costs about 150 triangles an eye and `geo.eyelid` about 40, a quarter of a prop's budget for two eyes. `f_mythic.flat_eye` (about 50) and `flat_lid` (about 16) look the same in every sheet.
- **A smile that runs too far round:** split the head loft at a mouth ring whose points rise with their angle round the head (`f_mythic.HeadLoft`), so the cranium and jaw are two lofts sharing it, and inset flat two-sided needle teeth (`flat_tooth`, 2 triangles each) in each rim, hidden until the jaw drops. Trace the lip line on the real faceted ring, not an ellipse, which runs inside the facets and vanishes.
- **Marks on a faceted limb** follow its facets (the song chevrons): a straight quad cut under the chamfer's corner, and only its ends showed.
- **Spines along a body** are a fin whose stations run along the body, alternating tall and short: the siren's lionfish crest. `geo.fin(section="diamond")` is a third cheaper than "slab" and right for spines.
- **No whites:** dark sclera with a dark rim read as goggles again (the sixgill lesson), on the siren and on Cthulhu. Use a big iris (0.9 of the eye) or resting lids that cut the outline, and keep any rim thin (0.07).
- **A tall figure in a landscape hero:** the 800 × 560 frame at 50 mm shows about 28° vertically, so 13 studs back it holds 6.5 studs of height; the siren lost her head and read as a thin line at 48 px. Stand the camera back about 1.2 × height ÷ 0.5, and give the pose shape: a diagonal lean, an S through the body in the plane the camera sees, and a limb reaching out of the outline 25–35° off the camera's axis (straight at it, a limb foreshortens to nothing).
- **Open questions** (feedback.md): a shell top instead of scales, and how wide the siren's jaw may open for ages 8–15.

## The ??? tier (2026-10-31)

None reviewed by the user yet. The secret top tier is a goldfish that eats planets and then stars (the user: "The Goldfish (Tasty Blue, its so big it could eat earth)"). Tasty Blue is another game: nobody looked at its goldfish, and ours is drawn from real fancy goldfish (an oranda: a round body, a bumpy hood, a double tail). The tier is 1,575 studs (1.457 × U), and everything stays under the 2,000-stud part limit. Real ratios hold for the Moon, Mars and Earth; the gas giants are squeezed so the one tier can eat them all (Jupiter is really 11 Earths across).

| Folder | Archetype | Signature | Size (studs) | Class | Triangles |
|---|---|---|---|---|---|
| `goldfish` | The Bottomless Appetite (foodie) | A bumpy raspberry crown (an oranda's wen), and a gape wider than Earth | 1,552 long | player | 4,842 |
| `planets` | Food, no face | One idea a planet: the Moon's seas and craters, Mars's canyon and volcanoes, Earth's continents standing on the ocean, Jupiter's stepped bands and Red Spot, Saturn's hexagon and ring gaps | Moon 140, Mars 280, Earth 520, Saturn 900 (rings 1,900), Jupiter 1,100 | boss | 9,970 for all five |
| `stars` | Food, no face | The Sun's corona of broad gold flames; a calm red dwarf; a blue star in thin spikes | Sun 1,560 (1,867 with flames), red dwarf 500, blue star 316 | boss | 6,912 for all three |

- **The goldfish rides the shark rig** (`studkit.shark`, the same 32 bones), so the sharks' animations drive it. A terminal mouth is a tiny snout station just ahead of the mouth, with `nose=0`, `snout_lift=0` and the snout's faces in the mouth's colour. For a tiny pout over a huge gape, keep the shark's long mouth cut, with `chin=1.0` and the jaw close to the head's colour so the shut seam reads as a cheek line, and add a ring of lips split into halves on UpperJaw and Jaw, their sides weighted up to 60% to the corner bones. Moving the four corner bones out (`"loc"`) opens far past `chomp()`: GULP is 120° between the jaws with the corners 160 studs out, a mouth about 620 studs wide. Parts in the throat (a goldfish's teeth are there) copy the throat's own weights, or they float out of its floor.
- **Studs per plate set the map, not plate size.** A tile needs about 6.4 px per stud across (0.17 pitch ÷ 0.12 stud × 4.5 px), and a plate shows plate ÷ (0.17 K) studs across. The goldfish's 84-stud plates at K 22 fit 512² on 8 tiled parts with one variant each (162 px tiles): 5.09 px.
- **Per-part macro studs from one tile** (`g_cosmic.stud_rules`): uvpack shrinks a whole tile onto a bigger plate by its longest side, so with one 8-stud tile and each part's studs painted K × tile ÷ plate as big, five planets with plates from 16 to 80 studs share one 1,024² map and each shows studs of its own size (about 41 across the Moon, 150 across Earth, 240 across Jupiter). Keep each part's plates about one size. `stretch.py` reports them as stretched, by design.
- **Cube spheres** (`g_cosmic.sphere`): plates on an equal-angle cube read better than a UV sphere's slivers at the poles and stay within 0.8–1.0 of one size. A height per plate, with walls where neighbours differ, makes raised continents, sunk canyons and stepped bands. Keep heights for real features: random heights everywhere (the Sun's first granules) walled nearly every edge and doubled its triangles.
- **Several bodies in one recipe:** build each round the origin on a bone of its own, and give each an `EXPORTS` entry that drops the others' parts. Review poses `"loc"` them into a lineup, or send the rest 100,000 studs down, out of the clip range (`g_cosmic.solo`). The game uses the per-body files; the main FBX is for the renders.
- **Food has no face:** two sunspots side by side read as eyes, so spread them unevenly. Thin, pale, even spikes read as a sea mine; broad gold flames, long and short in turn, blaze at the rim (the blue star keeps thin spikes on purpose). Continents at about 9° a plate still read as Earth at 48 px if their outlines are right, and brown cliff walls under green plates read as land. The stars are plasma: no MATERIALS, the glow mask is their surface, and `GLOW_STRENGTH` 0.6 keeps their colours.
- **Scales, not a chessboard:** a checkerboard of lighter plates read as a chessboard on the goldfish; single lighter plates on every other ring, shifting each time, read as scales.
- **Stations:** `body.refine` cuts each gap into ceil(gap ÷ tile) pieces, so space body stations just under the tile (0.5 apart on a 0.42 tile became 0.25 apart; 0.40 saved about 300 triangles). Put a custom station key on every station, or `Body.params_at` returns None. `Shark.gills(cover=True)` builds a straight flap in the skin's tiled part, which stretches the goldfish's tile 2.3 times; a curved, untiled cover would suit a fish.
- **Open questions** (feedback.md): a more cosmic goldfish, the pout opening on small bites, Saturn's tilt, and whether stars sit under water (the grade turns the Sun green).

## SCP creatures (2026-10-31)

None reviewed by the user yet. Five bosses from SCP Wiki articles, designed from the articles' words, never from their images, which carry licences of their own (style.md, "Originality"). Each is `boss` (1,024²) at the brief's K ("Giants past XXL"). The hostile ones may menace: SCP-3000 and SCP-3700-2 have no whites, and SCP-1128's eyes are blank. The benign ones (SCP-169, SCP-3700-1) keep white sclera and one glint.

| Folder | Archetype | Signature | Size (studs) | Class | Triangles |
|---|---|---|---|---|---|
| `scp-169` | The Sleeping Continent (sage) | Its back an island chain: a rocky, wooded peak on each of twelve plates | 2,000 long | boss | 8,535 |
| `scp-3000` | The Forgetting Deep (hunter) | A small moray head on a titanic coiled body, its eyes ringed in a pale glow | 1,605 long (about 600 across coiled) | boss | 3,926 |
| `scp-3700-1` | The Weary Guardian (sage) | The face on its back, crossed by old scars | 548 | boss | 8,109 |
| `scp-3700-2` | The Storm-Bringer (villain) | Pelican-eel jaws with blue fire in the throat; a face of light scowling on each flank | 1,900 | boss | 6,700 |
| `scp-1128` | The Unseen (dread) | A silhouette of torn shadow fins | 752 (body 620) | boss | 7,752 |

**Credits** (CC BY-SA 3.0; also in each `feedback.md` and in `art/PROVENANCE.md`):
- "SCP-169 - The Leviathan" by Unknown Author (the page's citation box and the wiki's attribution table): https://scp-wiki.wikidot.com/scp-169
- "SCP-3000 - Anantashesha" by A Random Day, djkaktus and Joreth (the attribution table): https://scp-wiki.wikidot.com/scp-3000
- "SCP-3700 - Tides Of War" (SCP-3700-1 and SCP-3700-2) by DrBleep: the Seas of Orcadia hub lists it under DrBleep's name, and the wiki's attribution-metadata page has no other credit for it (checked 2026-10-31): https://scp-wiki.wikidot.com/scp-3700
- "SCP-1128 - Aquatic Horror" by MrCobalt (the citation box): https://scp-wiki.wikidot.com/scp-1128

**The licence question, for the user.** Each model adapts CC BY-SA 3.0 text. An adaptation needs the credit (title, author, URL, licence) wherever the game lists its sources, and share-alike means the model itself may have to be released under CC BY-SA 3.0 too. Nothing is decided: ship them on those terms, rework them into original creatures, or leave them out. Ask the user before an SCP model goes into the game.

- **Design from the words, and say what's ours.** The docstring and feedback quote what the article says. Where it says nothing (SCP-169 has no eye, face, legs or colours; SCP-1128's look is kept secret by design), the design is ours and the feedback says so. Push what wouldn't read: SCP-3700-2's torso is a ninth of its length tall, not the article's thirtieth, and SCP-3000's head is over half the body's height, where the article's is a quarter of its width.
- **Size:** SCP-169 is at the 2,000-stud cap, so anything ahead of the head pushed it over, and its antennae trail back. SCP-3000 is 1,605 straight but usually seen coiled, about 600 across.
- **Lofts along X:** `body` and `studkit.shark` loft along Y only, so SCP-3700-1's crescent, whose horns sweep back, is a `geo.loft` along X with rings square to its curved centreline and points spaced by arc length: its stretch fell from 1.8 to 1.12 times.
- **Flat colour where tiles stretch:** `geo.limb` segments are long quads that stretched tiles 4 times, so limbs and legs are palette parts, as on the giant crab. SCP-1128's fins are flat colour too: they're its shadow.
- **Markings on curved skin** (`h_scp`): a flat strip sank under a convex dome between its corners. `decal` drops a fan onto a height function, `ribbon` lays a ladder of quads every few studs for scars, `decal_on` takes any surface's point and normal, and `HeightField` looks heights up in a loft's own quads.
- **Islands:** crags with green lower slopes under rocky peaks read as islands, plain cones as spires and flat tops as towers. Trees at true size (18–28 studs) and one stand-in on a hill sell the scale in a close-up.
- **A segmented back in one loft:** three extra stations per joint (full, shrunk, shrunk, nearly full) make a dark rim step and a band of flesh between the plates, and each plate rides its own bone.
- **Eyes on a dome** sit in it, front flush, with the dome big enough to hide the parked lids (about 1.05 × the eye's size inside).
- **Moray spots:** whole-plate blotches read as pixel camouflage; dark stud fields read as speckles.
- **Torn fins:** `curved_fin` with a wide `tip_chord` and every other station's trailing edge pulled in 35–75% (`h_scp.ragged`) reads as tattered cloth; narrow tips read as quills.
- **Pelican-eel jaws:** an upper-jaw loft with its palate underneath, and a lower-jaw loft whose pouch sags far below the mouth line; the gape swings Jaw down and Head up a third as much.
- **Serpent heroes:** SCP-3000's flat coil read as "an inflatable swim ring with a snake head on it" (the coordinator's review). A long S receding on a diagonal reads as a colossal eel. Drive it by heading (yaw = the change in a bounded sine heading): turning each spine bone by a sine added the turns up and swung the body round.
- **A face on a carapace reads one way up.** SCP-3700-1's reads to whoever meets it head-on, and upside down from the follow camera (an open question); lifting the front to present it shows the belly instead.
- Glossy dark parts read white in the studio world (a black eye, the Y-909 film): keep dark parts at roughness 0.3 or more. A recipe with its own head copies `finish()`'s resting gape, and its sign is easy to flip.

## New creatures (2026-10-31)

None reviewed by the user yet. Sea life and creatures seen by the dozen. The volt-jelly, lionfish and shark brute take roles from the Roblox game Deepwoken (an electric jellyfish, a lionfish that fires a beam, a bipedal shark monster). Nobody looked at Deepwoken's creatures, and the designs and names are ours (style.md, "Originality"): the brute is Gnasher, with no pale skin and no coral spikes.

| Folder | Archetype | Signature | Size (studs) | Class | Triangles |
|---|---|---|---|---|---|
| `seagull` | The Chip Thief (trickster) | A chunky yellow bill with a red spot, on a big white head | 2.5 long, 5.3 across the wings | npc (allowed 800) | 776 |
| `sea-turtle` | The Chill Drifter (chill) | A high dome of raised scutes; long front flippers | 6.5 long (shell 5), 7.4 across | prop | 1,498 |
| `volt-jelly` | The Live Wire | Lightning: zig-zag veins, bolt tentacles and coiled phone-wire arms | Bell 5.3, 15.9 tall | prop | 1,480 |
| `electric-eel` | The Short Fuse | Glowing yellow charge bands down each flank | 8.3 | npc | 570 |
| `stingray` | The Gentle Glider | The smile underneath, its nostrils as eyes | Disc 6, 12 with the tail | npc | 570 |
| `lionfish` | The Diva | A mohawk crest of banded spines; a hot-pink beam charging between its lips | 9.2 long, 8 tall | prop | 1,472 |
| `shark-brute` | The Bully (Gnasher) | A massive shark head on a hunched gorilla's body, a torn dorsal like a battle flag | 13 tall | vehicle | 2,093 |

- **Class, tiles and K:** NPCs for what crowds a screen (the gull at a raised 800 triangles), props for what's seen by the dozen, vehicle for the mini-boss, aimed under 3,000. K is 1. All have MATERIALS and tints with a metal golden version, and all but the brute ship a `_rigid` copy. The gull is untiled. The turtle tiles only its scutes (1.2 studs, 2 variants), so the small scales on its head and flippers keep their islands and outlines; the rest tile at 1.0–1.5 studs in 3 variants. The ray's underside round its face stays untiled for its gill stamps, and the brute's big fins are an untiled part of their own (tiled with `ngons=True`, a 13-gon took one tile and stretched its studs 2.7 times).
- **Faces on an NPC budget:** `i_creatures.plate_eye` (36–76 triangles an eye, against `geo.eye`'s 96–108) and `rest_lid` fit faces with lids into 600; `sea_life.resting_lid` is 20 triangles to the Shark's 42. A resting lid in the gull's orbital-ring colour reads on a white head without a lash.
- **An NPC rests in its commonest state,** since the `_rigid` copy is its rest pose: the gull rests folded, floating, and its flying poses unfold the wings through rotations worked out from target frames (`sea_life.turn`, `moved`). A slab fin's underside gets its own colour if the faces whose normal points down are recoloured before the part moves (the pale underwing).
- **Snouts seen head-on:** a loft tapering to a dark point read as a nozzle, and a dome with two dark nostrils on a tan disc as a pig. The turtle's reads with a round front, a horn band only along the jaws' edges, the mouth line carried round the front with a hook in the middle, and tiny nostrils on the skin above (after the coordinator's review). A FACE, FRONT close-up catches it.
- **Raised plates on a curve** (the scutes): a fan of facets from each plate's middle, its corners on the surface plus a raise, walls into the surface and no bottom. Long edges need a point every 0.6 studs or their chords dip under the dome; a flat plate across a strongly curved region sank and hid. On untiled parts, SHADE contact 0.35 outlines every plate dark for free (the turtle's scales), but SHADE is global.
- **Flush on facets:** compute points on the flat facets, not on the round surface they're cut from (`on_bell` in the volt-jelly's recipe); a zig-zag between ring corners and chord midpoints keeps each stroke inside one facet. Lightning is long leaning strokes with short jogs back (`i_creatures.zigzag`), not a wave, and concave outlines (a bolt, a zig-zag grin, a serrated barb) need `i_creatures.plate`, whose walls are wound from the outline.
- **Split heads at the mouth** (eel, brute): an upper-head loft whose bottom is the palate and a jaw loft whose top is its floor. A dark band on both lips' edges reads as the mouth line from the side; either alone hid under the overhang.
- **Free glow:** the eel's dashes are body plates alternating between the glowing band and the skin, stepped ring by ring so they slant.
- **Keep apart from the neighbours:** the volt-jelly is a tall 12-sided bulb, not the jellyfish's low 1.5-stud pastel dome.
- **Roughness:** big flat facets glared white at slime 0.18, then 0.32, then wet 0.35 in the studio world; about 0.42 keeps a sheen.
- **Stretch:** two-ring fans, crest webs under a tile high and a tile of 1.15 instead of 1.0 took the lionfish from 1.85 to 1.08 times.
- **The brute** has R15 bone names (LowerTorso, UpperTorso, …, Root at the hips), so Roblox's tools understand it. A stand-in beside it comes up to its chest; keep it clear of the silhouette, since it shows in readability.png.
- **Traps:** coloured stud fields (the turtle's mottling, the ray's freckles) vanish in tinted variants, and variants.png uses the hero pose, so the ray's from-below hero shows mostly its untinted belly (toolkit.md, "Known gaps"). `body.ring_edge` gives k = −1 for top and bottom faces, so test `kind` first.
- **Open questions** (feedback.md): the eel's bands compete with its tiny eyes at 48 px, and the sizes of the volt-jelly (16 studs against 25-stud M sharks) and the 13-stud brute.
