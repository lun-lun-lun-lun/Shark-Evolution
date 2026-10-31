# Creatures

One skill builds every creature in the game. This page covers what changes from the reference shark for each kind: class and budgets, scale, colour variants, rig and face, plus the known traps. Looks that apply to everything stay in [style.md](style.md).

Each kind's section belongs to the session that builds it. Add what you learn there, dated, with the user's words. The sections below are starting points from the wiki and the toolkit, written on 2026-10-30 before any of these creatures existed. The user hasn't reviewed them yet.

## Classes

| `CLASS` | Creatures | Triangles | Colour map | Rig | FBX files |
|---|---|---|---|---|---|
| `"player"` (default) | Player sharks, every size tier | ≤ 5,000 | 512² | The shark rig in [rig-and-export.md](rig-and-export.md), with the same bone names on every tier | `<name>.fbx`, skinned |
| `"npc"` | Fish, pufferfish, crabs and other wildlife | ≤ 600 | 256² | Root plus a few bones. The game moves only 1–3 of them per frame | `<name>.fbx`, skinned, for the 20–30 nearest; `<name>_rigid.fbx`, with no bones, for the anchored pool |

**Why NPCs need two files:** "skinned meshes appear not to instance (one test went from about 300 to over 1,000 draw calls). Only player sharks and the 20–30 nearest fish are skinned" ([rendering](../../../../wiki/systems/rendering.md#fish-rendering-decided), [D9](../../../../wiki/decisions.md#d9-fish-and-shark-rendering)). Every NPC recipe sets `EXPORTS = [dict(suffix="_rigid")]`. The rigid file has the same faces and colour map, minus any `drop_parts`, such as lids parked inside the head that can't move without bones.

AI predators and bosses aren't designed yet. Pick their class with the user: there are only a few of them, but they're big and animated.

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

- The user's ladder, smallest first: T, XS, S, M, L, XL, XXL, SP (Super), SPL (Super Large), H, MG, G, C, U (∞) and a secret top tier, "???". [size-tiers](../../../../wiki/systems/size-tiers.md) holds it with the picks so far and the open questions: sizes, the rest of the roster and where the lemon shark sits.
- **Roster** (user, 2026-10-30): for now it stops at XXL, with 34 sharks, 4 to 6 per tier, listed on the size-tiers page with a first wave of three per tier and what each shark is known for. Build the first wave in tier order. Most are well-known real species that Hungry Shark also uses, so each needs our own face, colours and signature, never theirs (style.md, "Originality"). Later, SP gets a monster in the spirit of the one in the game *Iron Lung*: ours takes the role and the dread but gets its own design (D14).
- **Several sharks share a tier**, so make them differ at a glance: by outline first (a hammer head, a saw snout, a giant open mouth), then by colour and markings.
- Each tier's shark is its own mesh with the shark bone names, so animations carry over between tiers.
- Proportions and outline by tier: style.md, "Size tiers". Every tier must differ from its neighbours by outline, not only by size (readability test 1).
- SP and above are bigger than any real shark, so they need designs of their own: prehistoric, mythic, and something cosmic for Unbound. Keep them original (style.md, "Originality").
- Don't mirror Hungry Shark World's roster, which puts specific species in each of its XS–XXL tiers. Check the roster against it before fixing ours.
- **Building a tier shark** (2026-10-31, all 34 from T to XXL):
  - **Each shark gets its own body plan** (user, 2026-10-31: "I feel like the sharks so far have had very similar shapes, I want them to be more different"). Copying the lemon shark's recipe gave the first two its head, mouth line and body in other colours. Start from what the real species looks like and push it: snout length, head shape, cross-section (round, flat or tall), where the thickness sits along the body, fin sizes and places, and the tail. The T and XS sharks show the range: a low dart with a spoon snout (lanternshark), a round-nosed tube (cookiecutter), and a flat, long-tailed walker with leg-like fins (epaulette).
  - **Build it with `studkit.shark`** (toolkit.md). It holds the lemon shark's bones, face rig, mouth, jaw and pose helpers as functions of a shape, so a recipe is mostly stations, a mouth line, eyes, fins and joints, and animations still carry over. The lemon shark keeps its own recipe.
  - **Exaggerate the outline** (user, 2026-10-31; style.md, "Silhouettes"). Keep the real stations as `_REAL`, then sculpt and bend them. Root every fin on the body with `curved_fin`, and take the fin bones from the fins (`fin_bone`), so fins and bones follow the shape. Anything placed in absolute coordinates moves with a bend (`lift`): the gills' height, the eye, the mouth line, custom parts and camera focus points. Or keep the bend level over the head, so the face stays put. The great white's recipe shows the pattern.
  - **Compare the shapes** with `scripts/lineup.py`, which draws sharks side by side from the side, from above and head-on, as silhouettes at one scale. Tier-mates must differ there, not only in colour.
  - **Size:** T sharks share the lemon shark's 7.9 studs, and each tier is 1.2 × 3.2^(1/6) ≈ 1.457 times the one below, so XXL is 9.56 times T (user, 2026-10-31: "make the size difference between the biggest and smallest sharks 3.2x bigger (bigger sharks scale up accordingly, no scaling down)"; it was 1.2 times, XXL 2.99). Draw every shark at the template's scale and pass `scale`: XS 1.456709, S 2.122002, M 3.09114, L 4.502893, XL 6.559406, XXL 9.555149. The wiki's size-tiers page holds the lengths. A `DETAILS` entry labelled "AT SHARK SCALE" (distance 13.5 times the scale, height 0.3) lets `scripts/scale_sheet.py` put the shark beside the lemon shark.
  - **Stud tiles from XS up:** a shark bigger than about 10 studs can't hold fixed-size studs in its map ("Fixed-size studs on big models", below). Since the tiers were spread out, that's every tier but T. Pass `tile=` to `Shark` with a matching `STUD_TILES`.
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

Each of the 34 sharks has an archetype drawn from its real behaviour, set in its recipe as `PERSONALITY` (style.md, "Personality"; the research is in `reports/Shark character personality design.md`). No two sharks in a tier share a temperament family:

| Tier | Shark | Archetype | What its face and shape show |
|---|---|---|---|
| T | Lemon shark | The Eager Rookie (sunny) | The starter, eyes forward and wide open, eager raised brows, an upturned grin of small pointed teeth |
| T | Dwarf lanternshark | The Night-Light (gentle) | Shy and wide-eyed, the roster's biggest eyes glancing down and away, worried brows, a small smile of tiny needles |
| T | Cookiecutter shark | The Cheeky Nibbler (trickster) | A cocked brow, a smug lower lid and a lopsided grin with its lips parted on a saw of huge lower teeth |
| T | Bamboo shark | The House Cat (chill) | Drowsy half-lidded cat's-slit eyes, whisker barbels, a tiny smile of small pegs |
| XS | Epaulette shark | The Little Cadet (explorer) | Brave and determined, level brows, a steady focused look ahead and its chin up, the eyespots worn like shoulder badges |
| XS | Horn shark | The Grouch (tough) | Horn brows in a scowl over half-shut glaring eyes, a downturned mouth and purple-stained teeth, head lowered |
| XS | Bonnethead | The Beachcomber (foodie) | Mellow and friendly, relaxed lids, an easy smile, nibbling teeth with crushers behind |
| XS | Swell shark | The Scaredy-Puff (gentle) | Huge round gold cat's eyes with tiny pupils glancing back, pinched worried brows, a nervous little grimace of teeth |
| XS | Spiny dogfish | The Pack Pup (sunny) | Perky and happy, smiling eyes and raised brows, an open-mouthed pant showing a zigzag of small blades |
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
- **Big fish:** a 256² map draws fixed-size studs at a readable size only on fish up to about 3.5 studs long (the tuna is 3.1). Bigger fish use shared stud tiles: the ocean sunfish (5.4 studs), the barracuda (10.1) and Leedsichthys (13.3). Tile only a few parts, with 3 variants each, or the studs drop under the 4.5 px floor.
- **Markings on a tiled body** are thin flat plates or whole plates in another part, not painted stamps. The barracuda's bars started as stamps, which need the flank's own plates in the map, and that pushed its studs under the floor.

## Pufferfish

- **Two states, calm and puffed:** radial puff bones (`art/models/pufferfish/`, 2026-10-31). Roblox bones move but can't scale (rig-and-export.md), so a pose can't simply grow the body.
  - **How:** six bones around the centre move outward with `"loc"` to balloon the body. The skin follows them at 75%, with the rest on Body, and the spines at 100%. So the spines lie nearly flush when calm and stand out when puffed. It's one mesh, and the bones move only when it puffs.
  - **Rejected:** a second, inflated mesh swapped in with a pop (two assets), and tweening the MeshPart's Size (uniform, so the eyes and fins grow too).
- **Spines cost triangles:** 27 spines came to 836; 14 fit the 700 budget.
- **Readability:** the puffed silhouette must read at 48 px, so the puffed pose is in `POSE_TESTS` and is the hero shot. It reads as a spiky ball.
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
