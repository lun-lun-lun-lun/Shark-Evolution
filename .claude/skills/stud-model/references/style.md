# Stud style

How Shark Evolution's models look, and why. Two sources:

- **The user's reference set of 2026-10-30:** pets from Grow a Garden, Steal an Egg, Steal a Brainrot and Fisch, and environment builds by the TikTok builder "mint".
- **The research report** [Shark character design appeal](../../../../reports/Shark%20character%20design%20appeal.md) (2026-10-30), which covers what makes shark characters appealing to ages 8–15. It has the evidence and sources; this page keeps only the rules.

Later corrections come from the user's comments, logged in each model's `art/models/<name>/feedback.md`. When a comment changes a rule, add the date to it. What differs by kind of creature (fish, crabs, pufferfish, shark tiers) is in [creatures.md](creatures.md).

## The idea

The style puts classic Roblox plastic (the old Studs, Inlet and Weld surfaces) on chunky, faceted, low-poly models. The user chose the *advanced* version, which uses the classic textures as small, sparse stamps over plates that each have a slightly different shade, the way mint's brick walls do. Roblox's docs describe the Weld and Glue surfaces as adding "an 'X' pattern", and Universal as "a checker pattern … using studs and inlets" ([SurfaceType](https://create.roblox.com/docs/reference/engine/enums/SurfaceType)). The SurfaceType enum is deprecated and only applies to Parts, so the toolkit puts these patterns into the colour map instead, stamping the studs and inlets from Roblox's own surface texture (`art/roblox/surfaces.png`, below).

## Three axes: size tier, state, rarity (2026-10-30, from the report)

Keep these separate, so a rare small shark still reads as small and a bite reads as a threat at every size.

| Axis | What it covers | Carried by |
|---|---|---|
| **Size tier** | The user's 15 tiers, T → … → ??? (see "Size tiers") | Geometry: size, proportions, outline, teeth, fins. Each tier's shark is its own mesh, with the same bone names on every tier. |
| **State** | cruise, eating, boost, bite, hit | Moving face parts: brows, lids, gaze and jaw. Never baked into the colour map. |
| **Rarity** | colourways and tiers | Surface only: colour, then pattern or material, then glow, then motion and sound. Never a new outline. |

## Shapes

- Build from a few chunky pieces: lofted bodies with chamfered cross-sections (`body.round_profile` for creatures), slab fins, plate eyes and wedge teeth. Flat shading throughout; the facets are the look.
- Keep the body rounded. Fins carry the triangles, and the sharpness of the fins grows with tier. The smallest tiers lean toward paddle-tipped pectoral and tail fins, and points and serrations come later. Each fin's shape still comes from its species and personality first (Silhouettes, below).
- Make colour regions separate geometry or whole plates. The jaw is its own chunk with a lip, the belly sits below a small ledge, the fin tips are their own segment, and markings are whole plates.
- Let pieces intersect. Players see silhouette and colour, not topology.
- **Sharks keep a real shark's head profile** (user, 2026-10-30: "a slimmer less blocky front of a lower jaw and a longer snout, both on around the same angle"). The snout is long and comes to a rounded point. The lower jaw starts well behind the snout tip, and its underside runs on at the snout's angle: one straight lower edge from the chin to the throat, about 20–25° from level. Taper the jaw's front narrower than the head above it.
- **Noses are round, and rise off the mouth** (user, 2026-10-31: "the noses look flattened down instead of rounded like a sharks"). The snout's tip rounds into a dome; a cone ending in a flat cap read as a pig's nose. Ahead of the mouth, the snout's underside rises from just above the upper lip to the nose, so the front of the mouth shows under it. A snout hanging below the front of the mouth hid it, tucking the front teeth up behind a drooping nose (studkit `nose`, `snout_lift`; a hammer or a bonnet is the head's front, not a nose, and keeps its shape). A square jaw that reaches as far forward as the snout reads as a box or a fish, not a shark. Behind the mouth, the underside eases off evenly into an almost level belly, and the deepest point is mid-belly. A chest that drops below the jaw's line right behind it reads as a hooked neck (user, 2026-10-30: "the 'neck' looks weird and almost hooked").
- **Gills stand out in relief, and differ by species** (user, 2026-10-31: "Add a bit more detail to the gills on the sharks, specified to each shark type"). Each slit is painted in and has a raised skin flap along its front edge. The species sets the rest:
  - **Count:** five, or six on the sixgill.
  - **Length:** huge on the whale and basking sharks, tiny on the dwarfs.
  - **Lean and spacing:** fast lamniforms' slits run long and straight; on catsharks and carpet sharks the last ones drop over the pectoral fin.
  - **Flap height.**
  - **Helicoprion:** a single gill cover, like its ratfish kin.

  Each recipe's `SHARK.gills` call says what its gills follow.
- Each character is built around **one clear idea and one signature feature** that no skin removes (Riot's rule for champions). For the lemon shark that is twin dorsal fins of nearly equal size plus a coral saddle across the back.

## Silhouettes (user, 2026-10-31)

The user asked for this in two notes: "Try to have every sharks’ shape be an exaggerated stylized version of the real shark and their personality ... certain parts limbs sizes and bends are exaggerated while others are less pronounced"; and "the fins shape is differently exaggerated or lessed or curved or positioned between all sharks too". Their Hungry Shark World screenshots showed the qualities. Take the qualities, never its sharks (Originality, below).

- **No straight tubes.** Every shark's centreline curves (studkit `bend`, `curve`). The back arches over a deep chest or a hump, then sweeps down a long concave line to a thin tail stock, which may rise again into the tail. Back and belly lines differ: a hunter's arched back over a flatter belly, a napper's sagging belly under a flat back.
- **Push two or three traits per shark and tone the rest down.** Find the species' most distinctive shapes and push them 1.5–2× past the real animal: the blue shark's scythe pectorals, the hammerhead's towering dorsal, the bull's shoulders, the thresher's tail. Keep the second dorsal, anal and pelvic fins small unless one of them is the signature.
- **The posture follows the personality.**
  - Proud sharks carry the chest and chin up.
  - Tough ones lower the head under a hump.
  - Lazy ones get a sagging belly and a drooping tail.
  - Eager ones lean forward with the tail perked up.
  - Shy ones tuck the head.
  - Aces stay a long, tense arrow.
- **Fins differ in size, shape, curve, sweep and placement** (studkit `curved_fin`).
  - Shape: sickles with a bowed front edge and a hollow back edge for speed, broad wedges for bulk, paddles for the seabed, and scythes where the real shark has them.
  - Placement: swept back for speed, upright when alert or proud, splayed flat on bottom-dwellers, drooping when lazy.
  - Tails by family: crescents on the mackerel sharks, a long upper lobe on requiem sharks, a whip on the thresher, a low ribbon on carpet sharks and eel-like sharks.
- **Taper where the species does.** A fast predator's chest is at least four times as deep as its tail stock. Carpet sharks keep thick tails.
- **Still a shark's head.** A blunt species gets a shorter, rounder snout, never a box, a flat cap or a fish face, and the belly eases down behind the jaw ("What looks wrong in this style").
- Each shark's pushed traits are in its recipe's docstring and its feedback log. The great white's recipe shows how they're built.

## Eyes by shark (user, 2026-10-31)

The user asked: "I wanna see the eyes changed per shark the same way the bodies were just now. Different shapes, pupil sizes, sparliness, innocence or evil, colour, eyebrow shape, etc". Every shark's eyes and brows are its own, pushed like its outline, and tier-mates differ. studkit's eye options are listed in toolkit.md.

- **Shape:**
  - `eye_aspect`: wide or tall.
  - `eye_round`: soft round corners or hard square ones.
  - `eye_slant`: tipped up at the back reads sly, fierce or cool; drooping reads sweet, sad or sleepy.
  - Resting lids (`lid_rest`, `lid_tilt`) cut the shape further: heavy, focused, smug or sleepy.
- **Pupils:**
  - Big reads soft, innocent or dreamy; small reads alert, fierce or scared.
  - Slits suit ambush hunters and cats.
  - Mismatched pupils are for the psycho alone.
- **Sparkle:** 0–3 glints (Faces, above).
- **Colour:**
  - Every shark gets an iris colour of its own, often two-tone (`iris_ring`).
  - A rim round the eye (`eye_rim`) is a coloured glow on the bioluminescent and eerie sharks, and a dark socket only on the two evil ones.
  - The eye stays the highest-contrast spot on the shark.
- **Brows:** thick or thin, short or long, arched or dipped (`brow_curve`), flicked or drooping at the back (`brow_end`), tapering (`brow_taper`), bushy (`brow_tufts`) or none (the frilled shark).
- **Hunters keep an edge** (user, 2026-10-31: "wait, the great white looks too kind"). Big hunters and fast predators stay confident, sly, fierce or cool even when friendly: harder eye corners, a focused lid, one glint and firmer brows.
  - Round, soft, sparkly eyes under raised inner brows are for the gentle and sunny sharks and the filter feeders.
  - The great white's recipe shows a predator's stare that isn't evil.
- **Evil and psycho are the megalodon and goblin shark only.** They may drop the white sclera and use pinpoint pupils, no glint, dark rims and hard brows. Every other shark keeps white sclera and at least one glint.
- **Glints stay clear of the lids.** A heavy resting lid covered the glint high in the iris, leaving a dull, dead eye on a friendly shark, so studkit moves each glint below the upper lid's edge and above a smiling lower lid (`Shark._glints`). A white iris ring hides a glint where they overlap, so keep a white ring small.

## Faces

- **Eyes have whites.** Use a white plate, an iris about two-thirds of the eye and a dark pupil. Children aim about half their gaze at the eyes, and whites make gaze readable. All-dark "doll's eyes" read as cold. Reserve them for AI hunters and bosses, so players learn that dead eyes mean an AI hunter and bright eyes mean another player.
  - **White sclera on every player shark** except the two the user made evil: the megalodon (evil) and the goblin shark (psycho) (user, 2026-10-31: "Keep the white though for sharks not meant to be explicitly ‘evil’. The megalodon and goblin shark are the only ones I want to be ‘evil’ or ‘psycho’ for now"; "white sclera, i mean").
- **Sparkle by personality** (user, 2026-10-31: "sparliness"). It was one small catchlight on every shark (user, 2026-10-30: two big ones read as permanently sparkly and anime-like).
  - Now `sparkle` sets each shark's glints: 1 is that single small glint, and 2 and 3 read wetter and more innocent.
  - 0 is a dull, cold eye, for the two evil sharks only.
  - The innocent and sunny sharks sparkle most, and the hunters keep one hard glint (Eyes by shark, below).
  - Go easy on it: the user took a glint off the eager lemon shark and the hungry tiger shark (user, 2026-10-31: "take one sparkle off the lemon and tiger shark"). Two or more glints are for sharks whose innocence or wonder is their point.
- **Eyes move and emote.** Each lid is one half of the eye's outline (`geo.eyelid`). It waits hidden in the head and closes over its half, so a closed half reads as the eye turning to skin.
- **Gaze slides, never turns** (user, 2026-10-30: "the eye looks to be clipping when it moves"). The iris, pupil and catchlight ride an eye bone that moves them flat across the white, clamped so a sliver of white always shows. Turning flat plates about a pivot tips their edges into the white.
- **Lids are part of the eye, never a plate in front of it** (user, 2026-10-30). A lid parked in front of a raised eye shows its own edges and a gap, so it reads as floating. Give it the eye's outline and walls down the eye's sides. The same goes for anything that covers another part: give it that part's outline and depth. Resting lids get those walls too, down every edge but the one they close along; without them the eye poked out past the lid from the side (user, 2026-10-31: "Fix the thing with the eyelids on sharks where the eye still pokes past the eyelid").
- **Lids are thin** (user, 2026-10-30: "the eyelids look thick, which eyelids arent"). A lid is a shell: a thin plate over the front and thin walls, never a solid block. Keep the eye's plates shallow too (`geo.eye` layer 0.006), because a closed lid must sit in front of all of them. A deep stack makes a shut eye bulge out of the head and the lid's edge stand proud of the white.
- **Emotes** combine lids, brows, gaze and jaw:

  | Emote | Lids | Brows | Gaze | Jaw |
  |---|---|---|---|---|
  | Blink | both | — | — | — |
  | Happy | lower | raised | — | slight smile |
  | Angry | upper | V | — | slightly open |
  | Sleepy | upper | level | down | — |
  | Surprised | none | high | — | open |
  | Wink | one eye, both lids | raised | — | — |

  The lid-and-brow pairing does the work: an upper lid is angry with a V brow and sleepy with a level one.
- Put eyes forward and turn them toward the front, so both show in a three-quarter front view. A starter's eye height is about 28–35% of head length, and nothing past about 40% without a player test. Don't simply enlarge eyes or heads on a finished design: children rejected bolt-on 1.4× heads and 1.5× eyes.
- **Brows on bones.** Each shark's resting brow comes from its personality (Personality, below; 2026-10-31): inner (front) ends raised read eager or worried, level reads calm, a V reads tough. States swing every brow to a V for boost and bite, so menace is a state all sharks share.
- **Brows sit on the face, not in it** (user, 2026-10-30: "fix the eyebrow clipping so much into the face"). Lay a brow along the head's real surface there. A head narrows toward the snout, so a brow set square to the cross-section alone dips into the head at one end and floats at the other. Sink it just enough that its ends touch, and swing it in the surface's plane.
- **The mouth is closed at rest with the corners turned up**, unless the shark's personality says otherwise: a frown for the grouch, a lopsided grin for a trickster, lips parted for the goblin and basking sharks. Mouth size and visible teeth grow with tier.
- **Mouths are round, not square** (user, 2026-10-31: "fix the square mouths. Sharks should have different mouth shapes of course, but theyre usually not square"). Seen from the front, the upper lip arches and the lower jaw is a U with a rounded chin. A flat cut across the head gave a straight lip, a boxy jaw and teeth in straight lines. Shape varies by species: a whale shark's mouth is wide and flat, a mako's a narrow U.
- **The front of the mouth curves round** (user, 2026-10-31: "the front of the mouth looks flattened in"). From below, the lips, the palate and the chin turn the front in a U, and the chin ends rounded. A straight front edge and a flat plate of a chin read as a face pressed flat (studkit `front_round`).
- **No walls inside the mouth** (user, 2026-10-31: "Remove the side mouth things on the sharks"). Walls between the jaws to hide the gap read as boxes standing in the open mouth. Only a throat closes its back, and nothing stands across the throat either: a flat wall from the palate down to the throat stretched over its opening as a slab.
- **Mouths have insides** (user, 2026-10-31: "Give the sharks an interior"). Behind the corners a throat runs back into the head, ridged with gill arches in pale pink over dark red, and narrows into a dark gullet. An open mouth shows the palate, a tongue with a darker floor round it, and that tunnel, rounded at its sides.
- **The head opens with the jaws** (user, 2026-10-31: "the body doesnt bend or open with how the jaw parts bend and the mouth should open up"). The jaws pivot inside the head, not at the mouth's corner. In a big bite the snout and the top of the head arch up in one curve, the jaw and throat drop in another, and the corners part, so the mouth opens into a rounded gape. Hinged at the corner, the jaws swung as two plates on a body that stayed still, and the mouth pinched shut at its corners.
- **Big bites swing the upper jaw too** (user, 2026-10-31: "let the sharks move their upper jaw up as well for big bites and exaggerated stylized animations"). The upper jaw carries the snout, the upper teeth, the eyes and the brows, so the whole face lifts with it.
- **Teeth are big, sharp and visible** (user, 2026-10-31: "Make the teeth bigger and scarier and more visible on the sharks (and potentially more teeth in places where theyre missing on sharks that would normally have teeth there"). This replaces the first report's softer advice to keep teeth hidden at rest. Teeth follow the curved lips in two rows that interlock, upper between lower, over dark gums wherever they show at rest. Teeth fit the species: blades for the Cretoxyrhina, crushers behind the horn shark's front teeth, none on the filter feeders.
- **Teeth mesh like a zip and never clip** (user, 2026-10-31: "The teeth on the sides look to be clipping up or down and not interlocking/interlockable"). Both rows are spaced along one lip, so they alternate all the way round, getting smaller and closer together toward the corners. Spaced along their own lips, they drifted until teeth met tip to tip at the sides. Every tip stops short of the other row's rim.
- **Teeth sit in the mouth, not on the lips** (user, 2026-10-31: "it looks almost like they're glued onto its lips right now, instead of being in their mouth"). A shark that shows its teeth at rest (a grin or an overbite) rests with its lips parted over a slot as tall as its front teeth, closing toward the corners. The teeth root just inside each lip and show in the slot, against the dark mouth. Teeth on the outside of a shut mouth read as stuck on.
- **Some sharks keep extra rows** behind the first, as real sharks do: the megalodon has three rows inside its lower jaw (user, 2026-10-31: "Give the megalodon is extra lower teeth").

## Personality (user, 2026-10-31)

The user asked for "more personality" from "the side profiles of the sharks and their shapes and faces". Their notes:
- "teeth that'd properly interlock with eachother"
- "distinct personalities based on the kind of shark they are, visible from just their model and faces. The eyes change, the expressions do too. And the mouths can open really wide."
- "Some dont have teeth because their real world counterparts dont. Others have more or less teeth, of varying sizes and shapes."
- "The designs and faces of the sharks should be stylized to the sharks personality."

They shared Hungry Shark screenshots as examples of these qualities. Take the qualities, never the designs (Originality, below). The findings and their sources are in `reports/Shark character personality design.md`.

- **One archetype per shark, from the real animal.** Build it on a true fact a child could say out loud: nurse sharks nap in piles, swell sharks puff up when scared, tiger sharks eat almost anything. creatures.md, "Personality", lists all 34.
- **No two sharks of one built size share a temperament.** S holds three sizes, which count apart. The families are sunny, gentle, chill, trickster, tough, leader, sage, explorer, foodie and ace. Pair size-mates as opposites (the shy lanternshark and the eager lemon shark), and let each family come back at other sizes.
- **Personality grows up with the tier.** Pups get big emotions, adults calm confidence and the giants unhurried power, each keeping one lovable flaw. Real shark biology agrees: the biggest sharks are all calm. So the tier sets the geometry (proportions, tooth size, fin sharpness, outline) and the personality sets the resting brow, lids and mouth: a giant gets calm, not cruel.
- **A resting face is read as a trait**, and children read it as adults do. Every face has a signature resting look built into the mesh (resting lids, gaze, brows, mouth line, which teeth show). Emotes move from there; animate on events and keep the resting face still.
- **Push one proportion, one posture and one face feature, not everything.** Examples: a heavy jaw and lowered head for the bulldozer, a sagging belly for the napper, a hunch for the ancient, the chin up for the king (`sculpt`, the hero pose).
- **At phone size, the outline, posture, brows and mouth carry personality.** Happy and surprised faces survive at 48 px; anger and sadness don't. So a menacing shark shows it through its silhouette and teeth, not a subtle scowl.
- **Brows matter as much as the eyes.** They're the most readable feature at small sizes. A face seen from above, as the follow camera sees it, reads lower-browed and more menacing, so judge resting brows from there too.
- **The eyes change by personality:**
  - Resting lid height: heavy is sleepy, sly or unimpressed; a raised lower lid is smug or happy.
  - The lid's slant: down toward the snout is focused or angry; drooping at the back is sad or sleepy.
  - Pupil size: pinpoints are alarmed, manic or eerie; big pupils are soft.
  - Pupil shape: cat's slits for ambush hunters and catsharks.
  - Resting gaze: sideways is nervous or shifty, up is dreamy, down is shy or sullen.
  - Size: big for the shy, curious and young; small for brutes.
  - Asymmetry: one cocked brow for tricksters.
- **The mouth carries the attitude.** The resting mouth line smiles or frowns, a lopsided grin marks a trickster, and lips parted at rest read manic or gormless. The rig can also animate smiles, frowns and smirks (the mouth corner bones).
- **Teeth are a personality tool, not just a threat.** Every toothy shark shows teeth, so how they're arranged tells sharks apart:

  | Personality | Teeth |
  |---|---|
  | Cocky, manic or leader | A zipper grin of interlocking rows over dark gums |
  | Brute | A long upper row in a band hanging low, the lower row's tips between (overbite) |
  | Ace | Long daggers jutting out |
  | Gentle or chill | Small pegs, or none showing |
  | Creepy | Crooked or splayed fangs |
  | Sly | Oblique blades all leaning one way |
  | Filter feeder | No teeth at all |

  Never make teeth look human: crushers always sit behind pointed front teeth. Teeth stay white, with no blood on them.
- **Mouths open wide and read as mouths.** Bites open 55–100° by species, and a big bite up to 100° with the upper jaw. The inside is dark red: a tongue with a darker floor around it, and a throat at the back that drops with the jaw. A long jaw that hangs wide open, like the basking shark's, gets a floor as dark as the roof, or it reads as a tongue hanging out.
- **Keep clear of famous sharks' personalities for the same species.** Avoid Finding Nemo's jolly great white leader, cynical hammerhead and hyperactive mako; Finding Dory's clumsy, nearsighted whale shark; and Shark Tale's mob boss and gentle son. Only two sharks are villains, at the user's request: the megalodon is evil and the goblin shark psycho (user, 2026-10-31). Every other shark is a character to like (the conservation pitfalls are in the report).

## Mouths have depth (user, 2026-10-31)

The user sent five pictures of open mouths (a mako, great whites) and wrote: "Okay, now I want the mouths and interior on creatures to be more accurate to the specific animal and menacing. Currently a lot of them look like they just have flaps especially for the lower jaw on big bites". An open mouth is a hole with depth, not two plates (studkit.shark `deep_mouth`, toolkit.md):

- **The lower jaw is a trough, not a lid.** A thick rim carries the teeth; inside, a wall drops to a dark floor with a small tongue at the back. Looking in, you see the jaw's thickness.
- **The corners close.** Fleshy folds join the lips at each corner and stretch as the mouth opens, so the gape is a rounded hole with walls all round. They're folds of flesh along the lips, not the flat walls across the gap the user had removed ("Remove the side mouth things on the sharks").
- **The throat fills the middle.** Seen from the front, a ridged tunnel of gill arches runs from red to black behind the open mouth, under a palate crossed by ridges.
- **Menacing means dark and deep:** a dark throat, flesh-pink gums, white teeth, and a gape that looks like it could swallow you. The red is flesh, never blood or wounds.
- **Gums are personality** (user: "doesnt need to have gums or thick gums for all sharks, the realistic gums read as more scary, menacing, or evil like jaws"). Realistic gums, thick and wet with two spare rows folded behind each front row, go to the menacing, fierce and evil sharks (the great white and the mako first; the megalodon and the goblin shark too). At rest they show pink over and under the teeth, the Jaws look, in place of the dark gums of an ordinary grin. Friendly, shy and comic sharks keep a clean mouth with no gum ridge (the blue shark). Every shark gets the trough, the folds and the throat.
- **Species still differ:** slender daggers in rows on the mako, broad triangles on the great white, no teeth on the filter feeders, whose open mouths are a huge tube with gill rakers.
- **Paint the depth in.** The first deep mouth's palate, floor and throat were all mid red, so from the front the open mouth read as a red box crossed by ladder rungs. The references read as white teeth round pink gums round a black hole. Low-end phones draw no shadows, so the inside is painted darker the deeper it goes: red at the lips, then dark, then black at the throat (`DEEP_PARTS` ramps). Keep the palate's ridges and the gill arches only a shade off their background, so they read as ridges and not stripes.
- **The head and throat bend with the jaws** (user, on the first deep mouth's big bite: "Looks better but it still feels like the body doesnt adjust with the jaw and head how it'd make sense to", circling a crease across the top of the head behind the eyes and the throat breaking off under the jaw, beside a picture of an open-mouthed shark whose snout lifts in one curve and whose throat drops with its jaw). The jaws pivot a whole mouth's length behind the corners (`DEEP_HINGE`), so the head lifts in one curve from the snout into the back, and the throat drops with the jaw in one slope into the belly. The mouth's corners stretch wide open, and the folds and the cheek close them.
- **Teeth are species-shaped and exaggerated to the personality** (user: "certain sharks (ex: Megalodon, great white) could do with bigger more exaggerated teeth or teeth shapes specifc to the shark"). Size the front teeth for the archetype, not for realism: the megalodon's are the biggest and broadest of all (it's the evil one), and the great white's are broad triangles as wide as they're tall, a quarter bigger than the rest of its tier. Shapes by species: the mako's slender daggers hook back into the mouth (`hook`) and snag even at rest; the tiger shark's cockscombs lean toward the corners (`rake`) with a notch (two cusps); the sand tiger's ragged needles stick out every way (`crooked`); the goblin shark's are long nails; the bull shark's short, broad triangles; the cookiecutter's a saw along the lower jaw; the frilled shark's tridents (three cusps).
- **Teeth stay inside the mouth** (user, 2026-11-01, circling lower teeth that poked out below the megalodon's lower lip, through the white skin under the pink gum, and past its jaw's skin: "also try to reposition or reorient or reshape/cut the teeth so they dont clip through the lips and out of the mouth"). Every base sits inside its own lip and on it, never below it on the skin, and every tip stays behind the opening between the lips; a tip that reaches past the other lip (a hooked tooth, a fang) goes into the other jaw, never out through its skin. A lip lowered over the resting slot moves in with the head as it drops, so a round head's lip never stands out as a shelf, and across the front the jaw's whole top lowers with the slot, so the front teeth stand on it. When a tooth still pokes out, move it in, then tip it in toward the throat, and only then shorten it: never shrink a whole row, and the big teeth stay big. On round heads the lower lip ends up well inside the upper one, so the rows lean along the opening to meet.

## Each shark its own, on jaws built for their teeth (user, 2026-11-24)

The user: "Improve the models of the sharks. I want each one to feel more unique from each-other while still best representing the shark. Also I feel like the teeth and jaw are a bit lacking for a lot of sharks." Then, with four pictures from Hungry Shark World and Evolution: "Hungry shark world, a great example, has so much more unique and interesting designs while still appealing to the audience and really matching each shark". Take the qualities, never the designs (Originality, below): the pictures show mouths that are the biggest thing on the face, few big teeth on thick gums, heavy jaws, proportions pushed until no two sharks share an outline, and wear that makes a character: ragged fins, scars, brow ridges.

- **A hunter's mouth is the biggest feature on its face.** The grin runs back under the eye or behind it, and the lips stay parted on the teeth nearly to the corner (`slot_close`), so both rows show all the way round at rest, not only across the front.
- **Few big teeth, not many small ones.** A hunter shows 10 to 16 in its upper row. The biggest stand a little way round from the front (`profile`), as on a real jaw, and the side teeth stay big (`shrink` about 0.15).
- **Teeth are solid** (`form`): thick at the root, with facets that catch the light. The flat plate is for squared crushers and pegs.
- **The jaw is a mass.** The head is deep under the front of the mouth, a chin, which is also what gives the teeth a slot to stand in: a showing tooth is never taller than the slot, and the slot takes at most half the jaw's depth. The snout still comes to a rounded point ahead of it, and the jaw's front is still narrower than the head above. This replaces "one straight lower edge from the chin to the throat" for the toothy sharks (Shapes, above): a chin breaks that line.
- **A small mouth stays small.** The nurse shark, the thresher, the zebra shark and the other small-mouthed species are told apart by not having the grin. Their uniqueness comes from their outline and their own features.
- **Every shark has something no other has, besides its colour.** One feature of its own from the real animal or its archetype, on top of its outline: the great white's notched dorsal and scars, a bull shark's shoulders, a mako's snaggle daggers. Check a new shark against its size-mates and against the sharks nearest it in shape, not only its tier (`scripts/lineup.py`).
- **Wear is for the old, the tough and the fighters**: notches out of fins (`torn`), scars (`scars`), heavy brows. Pups, gentle sharks and filter feeders stay clean.
- **Push further than feels safe, then check the species still reads.** Shoulders and jaw muscles from above (`sculpt`'s `"width"`), a hump, a waist, a thin tail stock, a tail or a fin half again as long. If a child who knows sharks couldn't name it from the silhouette, it went too far or the wrong way.

## Surface (advanced stud)

These layers are all baked into one colour map, in this order:

1. **Base colour:** one flat colour per part.
2. **Plate variation:** each face is 3–5% lighter or darker than its neighbours.
3. **Baked bevel:** a thin band along every face edge. Edges facing the key light are lighter, edges facing away are darker, and there's a faint dark contact shade. This stands in for the shadows that low-end phones won't draw.
4. **Stud fields and stamps:** whole plates covered in a grid of classic studs on the top surfaces, plus sparse Weld-style X marks, small stud clusters (1×1 to 2×2), inlet squares and slashes elsewhere. Large plain areas also get a very faint checker (±1–2%).
   - **Every stud and inlet is Roblox's own** (user, 2026-11-01: "for any models or builds that use studs, make sure it uses one of the roblox official stud textures"). The engine draws a Part's Studs, Inlet, Universal and Weld surfaces from one texture in its client, and `art/roblox/surfaces.png` is that texture, copied unchanged by `scripts/roblox_surfaces.py` (the provenance is in `art/PROVENANCE.md`).
   - studkit stamps each stud or inlet from its cell (`studkit.surfaces`): scaled so the stud is the stamp's size, and turned in quarter turns so its lit side faces the key light, the way the old drawn studs were lit. Never draw a stud or inlet of your own.
   - A Roblox stud is a square with a lit edge on two sides and a shadowed edge on the other two, not a circle. At a colour map's 5–6 px per stud it reads as a small outlined square.
   - The map's textures use the same cells (`prototypes/map/tools/textures.py`).
5. **Smooth parts** (no stamps, no bevel): eyes, lids, teeth, brows, the mouth interior, and anything that glows.

**Studs carry the style, and players like them.** The user asked for "the stud texture should be included more. People seem to like it", then for "more studs but … more randomly assorted across the model and a bit more transparent" (both 2026-10-30). So:

- **Scatter random patches of classic studs over nearly every plate** (the `field` stamp rule with `fill` and `drop`). A patch covers part of a plate's grid at a random spot, with the odd stud missing, so studs never tile plate by plate. On the lemon shark: every back and saddle plate, 9 in 10 head-top and fin plates, most flank plates, and small faint patches on some face, belly and jaw plates.
- **Draw studs partly see-through**, so they read as a faint texture over the plate, not as solid bumps. Use `alpha` 0.55–0.85 over a stud lift of 0.28, and 0.30–0.55 on the face, belly and jaw. Alpha 1 and lift 0.28 show Roblox's stud at its full contrast; lower values only blend that same stud in more faintly.

Studs are also high-frequency detail of exactly the kind that drowns a design at range (keep X marks low in contrast too, depth about 0.30). Up close they should say "Roblox toy"; at 48 px they should drop out, and the eye must stay the highest-contrast spot. Check all three on `readability.png`.

### Materials and surfaces (user, 2026-10-31)

Asked for vehicles, gear and giants, the user added: "think about materials and surfaces too". The colour map still carries the look, and each part also says what it is made of (`MATERIALS`, toolkit.md):

- **Name the material of every part.** Painted steel, bare steel, rust, chrome, brass, glass, rubber, rope, wood, stone, feathers, keratin, wet skin, slime. Wet or dry and new or worn are part of it: a whale's back is wet, a turtle's shell is keratin, a trawler's hull is chipped paint with rust.
- **Paint is not metal.** A painted hull or tank is `"paint"` (no metalness); only bare metal (chrome rails, brass propellers, a steel cage) is metal.
- **Draw glass and chrome, don't only reflect them.** Phones at low graphics settings reflect little, so glass, chrome and gloss also get painted glints (`glint`), the cartoon's two light streaks. Windows are deep blue-grey, not black, with the glints on top.
- **See-through only where someone shows through.** Cockpits, domes and mask lenses that must show their avatar become `GLASS_PARTS`, one extra draw call. Every other window is painted.
- **Glow is a material too:** lights, screens, fire, electricity and bioluminescence go in `GLOW_PARTS`.
- **Studs stay on the painted and plastic surfaces.** Leave glass, chrome, rubber, rope and glowing parts smooth, like eyes and teeth.

### Personality for things that aren't animals (2026-10-31)

Vehicles and objects get personality from shape language and a face made of their real parts: windows and lights as eyes, a bow, grille or intake as a mouth, a raked or drooping brow line. Round and chunky reads friendly; sharp, low and slit-eyed reads hostile. Stuck-on cartoon eyes don't belong on a machine. The exception is nose art, where real crews paint faces: a torpedo's grin, a fighter's shark mouth. Exaggerate like a toy: oversized cabins and canopies, stubby hulls, chunky propellers and big lights, so the type reads at 48 px.

### Where stamps go (from mint's builds)

- **Stud fields:** a grid lined up with the plate's long edge, keeping only studs that fit inside the plate's margin, then a random patch of it with the odd stud dropped. A narrow plate gets part of a single row. A studded plate is one brick, so it gets no brick seams.
- **Single stamps** (X, slash, inlet, small clusters): near a corner or edge of a face, never in the centre, 0–1 per face. Most faces get none.
- More at fin roots and around the gills, fewer on big plain areas such as the belly.
- Sizes are in studs at the model's base size: field stud 0.12 with a 0.05 gap (0.11 on fins), single stud 0.13, X arm 0.085, line width 0.026. Field studs are smaller than single ones so that more fit on each plate.

## Colour

- Base the palette on the real species, kept light: brightness drives pleasantness, while darker colours read as dominant, so higher tiers get darker.
- Use a muted, readable base, a lighter belly, and **one accent hue in one place**, the signature mark (and the iris if wanted). The accent must survive the blue underwater grade (warm, light colours do). It must not be a rarity colour (grey, green, blue, purple, gold, rainbow), and it must not repeat Baby Shark's pink-on-yellow family colours.
- Make the mouth interior coral-pink rather than blood red: it reads friendlier at rest.
- **Small fish are vibrant** (user, 2026-11-06: "Use more vibrant, easier to see colours for fish."), the exception to a muted base, and each species has a colour of its own. The game's water eats red and adds cyan, so measure rather than guess: on Place1's test tank by day, white came out (164, 220, 237) with almost no contrast against the water, so silver flanks vanish, and pure hues hold at 25 to 100 studs: red (255, 0, 0), magenta (255, 0, 180), violet (190, 0, 255), lime (170, 255, 0), and yellow (255, 215, 0) out to about 50. Any green in a red turns it brown, and a dark navy back still reads. Try them with `tools/fish_local.py`; the numbers are in testing-and-performance. Prey colours aren't rarity colours: golden prey is told apart by its metal.
- **The colour line waves** (user, 2026-10-31: "Make the colour and white border not just a straight line"). The ledge where the back's colour meets the belly's dips behind the gills, rises over the pectoral fins and falls again toward the tail, a little differently on each shark (studkit `belly_line`). A ruler-straight line read as a toy's seam.
- **Some sharks wear a pattern, and no two the same** (user, 2026-10-31: "Also give some sharks patterned bodies/fins, depends on the shark, pattern shouldnt be the same"). The user shared Hungry Shark screenshots showing ragged white belly edges and white blotches on fins; take the qualities, never the designs. Draw each pattern from the real animal where it has one (the horn shark's spots, the sand tiger's rust spots, the whale shark's white spots). For a fossil, draw it from what the shark was (Ptychodus's pavement of crushing teeth).
  - **Patterns are plates and studs.** Either whole plates in a second colour, chosen in the recipe's `part_fn` (`scatter(i, j)` for a fixed random scatter), or stud fields with their own `color`.
  - On sharks with shared stud tiles, stamps repeat with the tiles, so use plate patterns there. A new part costs tiles, so on a shark near the 4.5 px floor, reuse its own colours.
  - **Keep scattered plates regular on small samples.** A thin body has few plates per row, and a random scatter there gave runs and gaps: a band on one side and nothing on the other. A step pattern (every third plate, shifting a plate per row) stays even.
  - **The patterns so far:**
    - **Spots:** the angel shark's freckles, the leopard's spots and saddles, the sand tiger's rust spots, the spiny dogfish's white spots, the swell shark's pale spots and saddles, the whale shark's white spots and ridges, and the horn shark's dense dark spots, fins too.
    - **Bands and bars:** the bamboo shark's bands, the tiger shark's bars, the zebra shark's stripes and ridges, and the basking shark's dark gill bands.
    - **Blotches:** the wobbegong's blotches and saddles, and the Greenland shark's frost.
    - **Flashes, collars and marks:** the blacktip's and thresher's flashes, the cookiecutter's and frilled shark's collars, the epaulette's eyespot, and the lemon shark's saddle.
    - **Lines:** the great white's jagged colour line, grey teeth hanging into the white, and the mako's speed stripe.
    - **Plates:** the blue shark's sunlight dapples, the bull shark's battle scars, Ptychodus's checkered pavement and Helicoprion's dark chevrons.
    - **Fins and saws:** the thresher's white-speckled fin tips, and the sawshark's saw, marked like a ruler.
  - The megalodon stays plain: its signature is the jaw. A jagged line is the great white's, and white plates rising into a dark flank read as patches stuck on, because the ledge's shaded step cuts them off (the great white's recipe found this first).
  - A species pattern is part of the shark's base look. A rarity's pattern channel goes over it and never replaces it.
- **Blood is blocky, never realistic** (user, 2026-10-30: "Roblox allows blood at low maturity level as long as its unrealistic and blocky, and can be disabled in settings"). A bite throws out a burst of small red cubes or stud-shaped bits that fade quickly, with no splatter, pools or lasting stains, and a Blood setting switches it to bubbles. Roblox counts blocky or pixelated blood as unrealistic, which its low maturity labels allow; realistic blood raises the label, so never make it. The rule and Roblox's wording are on the wiki's [eating-and-bites](../../../../wiki/systems/eating-and-bites.md#eat-effect-decided) page.
- A darker fin-tip segment is fine as a modelling technique for skins, but not as the default colour combination.

## Size tiers (the user's ladder, 2026-10-30)

The user set 13 tiers, smallest first (T and XS merged into S, 2026-11-05): **S** (Small), **M** (Medium), **L** (Large), **XL** (Extra Large), **XXL** (Extra Extra Large), **SP** (Super), **SPL** (Super Large), **H** (Huge), **MG** (Mega), **G** (Giga), **C** (Colossal), **U** (Unbound, shown as ∞) and a secret top tier, **???**. For now the roster stops at XXL: 34 sharks, 4 to 15 per tier, approved by the user on 2026-10-30, with a first wave to build first. S keeps three built sizes, about 8, 12 and 19 studs. The wiki page [size-tiers](../../../../wiki/systems/size-tiers.md) holds the ladder, the roster with what each shark is known for, and the open questions.

The proportion bands below come from the research report. Which tiers fall in which band is a working assumption until the user reviews the first sharks:

| Lever | Pup band: S's two smaller sizes | Juvenile band: S's biggest size, M, L | Adult band: XL, XXL | Final-form band: SP to ??? |
|---|---|---|---|---|
| Silhouette | Teardrop, paddle fins | Torpedo; first points on the fins | Tall triangular fins; serrated trailing edges | One signature outline change per tier (blade fins, a crest, a flared snout), not more bulk |
| Head ÷ body | About 26–33% | About 23% | About 20% | About 17–19%, heavier jaw |
| Eye ÷ head | About 28–35% | About 25–28% | About 20–25%, upper lid angled | About 18–22%, narrowed, a catchlight kept |
| Brow at rest | By personality; pups lean eager | By personality | By personality; giants lean calm | By personality |
| Teeth at rest | Small: which ones show, and how, is set by personality (Personality, above) | Mid-size, by personality | Big, by personality | Larger teeth |
| Armour, spikes | None | None | Light ridges on the head | Slim plates or spines that change the outline |
| Colour | Lightest | More contrast | Darker back | Darkest base, brightest accent |

Every shark keeps its species' signature mark and one rounded feature, such as the eye shape. Every visible change between tiers needs a reason a child could say out loud, tied to play ("plates because it rams now"). Middle tiers get a full design pass, because players spend most of their time in them. The final-form band holds eight tiers, all bigger than any real shark, so each needs its own design and outline (creatures.md, "Player sharks").

The tier names are the user's choice (2026-10-30). S to XXL are generic size letters that Hungry Shark World also uses, which is fine, but don't add its top tier "Apex", and don't put the same species in the same tiers as its roster.

## States (faces need bones; see rig-and-export.md)

Every state starts from the shark's resting face (Personality, above), so a sleepy shark cruises half-lidded and a grinning one grins.

| State | Lids | Brows | Mouth | Jaw and teeth | Notes |
|---|---|---|---|---|---|
| Cruise | resting, with an occasional blink | The shark's resting angle | Resting line | Resting gape (0–18°) | Soft tail sway; eyes glance around |
| Eating | lower (happy squint) | Raised | Smile | Nibble, 25–35° | Prey bursts into blocky red bits, or bubbles with blood switched off (see "Colour") |
| Boost | upper (squint) | V | Resting line | 8–15° open, front teeth showing | Fins swept back |
| Bite | resting lids pulled back (`wide()`) | Deep V | Resting line | The shark's gape (55–100°), with the snout lifted 15–25° | A short bright flash and a puff of blocky red bits on a hit |
| Hit | blink | Inner ends up | Frown | Closed | A flinch, then recovery |

## Rarity (surface only)

The ladder runs Common (grey), Uncommon (green), Rare (blue), Epic (purple), Legendary (gold), Mythic (animated rainbow). Each tier adds one channel: colourway, then pattern or material, then glow on fin edges or gills, then sheen with a sound, then colour cycling. Put rarity colour on the fins, the signature mark and the eyes, which survive fog and read from the follow camera. Particles only on top tiers and near the camera. Rarity is earned through play; never sell paid random boxes.

## Readability tests (readability.png runs the first, second and fourth)

1. **Silhouette:** black on white, side and three-quarter, at 48 and 96 px. Each tier must differ by outline, not only by size.
2. **Greyscale and underwater grade:** the eye is the highest-contrast spot, and back and belly separate by value.
3. **Crowd:** 20 sharks and a school in Studio's phone emulation. Not automated yet.
4. **Follow camera:** the signature, tier and rarity channel read from behind the player's shark.
5. **Player thumbnails:** shown to 8–15-year-olds split 8–11 and 12–15. Both halves prefer the same version, and nobody says "Baby Shark".

## Scale

**Studs keep one size everywhere** (user, 2026-10-30: "Fixed size studs"). A field stud is 0.12 studs wide on a lemon shark, a Colossal one and a sardine alike, so big things read big, the way Grow a Garden's giant pets do: a bigger shark carries more studs, not bigger ones.

- Stamps are sized in studs at the model's base size, and a baked colour map scales them with the mesh. So build every creature at its size in the game, keep the lemon shark's stamp sizes, and don't let the game scale a finished mesh. Two things do: a shark growing (user, 2026-11-02: "Studs scale"), and small fish, drawn up to 2.4 times as long so they're easy to see (user, 2026-11-06: "make the fish visually bigger").
- **The catch is pixels.** A shark twice as long has four times the surface, so it needs four times the pixels to draw studs of the same size. The lemon shark's 512² map gives 45 px per stud, which makes its smallest studs (0.11 studs) about 5 px wide, already about the smallest that reads. The build fails below 4.5 px (the "smallest stud" check).
- **Big models use shared stud tiles** (user, 2026-10-30: "whatever the cheapest option is for big sharks will work"). Big plates are cut into tile-sized pieces that reuse a few studded tiles in the one 512² map. It costs no texture memory and no draw calls, only triangles. Those grow with the shark's surface: at about 10× the starter's length (XXL since the tiers were spread out, 2026-10-31), it takes bigger tiles, fewer variants and built gill slits to stay in 5,000. Big sharks then read as built from same-size studded bricks, but only if every plate is cut to its tile's size. A bigger plate stretches the tile's studs (creatures.md; `scripts/stretch.py`). How to build it, and what it costs, is in creatures.md, "Fixed-size studs on big tiers".

### Giants past XXL: macro studs [proposed, 2026-10-31]

Past XXL (about 80 studs), studs of one size no longer fit any budget: plates are cut to tile size, so triangles grow with the square of the length, and a 500-stud kraken would need about 40 times the megalodon's. So giants get **macro studs**, K times bigger, with K about the length over 80 (over 110 for a 10,000-triangle boss): the giant then carries about as many studs as an XXL shark and reads at its distance as an XXL shark does at its own, as a bigger toy built of bigger bricks. It breaks the fixed-size rule for giants only, so it is waiting for the user's go-ahead (the alternatives: a tiling material on the mesh, if a Studio test shows it works, or far bigger budgets). Built with `paint.scale_stamps` (toolkit.md). Keep every model's longest side under 2,000 studs, below Roblox's 2,048-stud limit on a part.

## Originality

References show anatomy, proportions, poses and readability. Don't reproduce a specific existing character: its face, expression, signature markings, exact colour combination, accessories or name. Hungry Shark Evolution and Hungry Shark World are off-limits by D14: their characters, their roster order (which species sits in which tier), the "Apex" tier name and their accessory set (jetpack, laser, top hat). The generic size letters S to XXL in the user's tier ladder are allowed (user's choice, 2026-10-30). Leave every famous shark's signature behind:

- Jeff's four-legged land shark
- Gura's toothed hood
- Tralalero's sneakers
- Bruce's grin used as a logo
- Baby Shark's family colour coding

Take the patterns, not the traits. Record where each asset came from in `art/PROVENANCE.md`.

The same goes past sharks (2026-10-31): vehicles are original designs of a generic type, with no real ship, sub or aircraft model, livery, flag, roundel, insignia, number or lettering. Myths and folklore are public domain but each design is ours. SCP Foundation creatures are CC BY-SA 3.0 text: design from the article's words, never its pictures, and credit the article and its author. Creatures from other games (Deepwoken's, Tasty Blue's goldfish) inspire a role, never a look or a name.

## Torn, not sliced (user, 2026-11-05)

The user: "make the sections feel like actual parts ripped off randomly". So a model comes apart in uneven chunks at odd angles, with wandering jagged edges, rags of skin and lumpy meat, never tidy rings or mirrored halves. Under them it stays in the style: chunky blocks and square rods stamped with Roblox's own studs and inlets.

To stay inside Roblox's Mild label ([sections-and-skeletons](../../../../wiki/systems/sections-and-skeletons.md#content-proposed), and the report's reasons), flesh is flat, pale where the animal really is but not in skin tones, and stamped with inlets, with no wet shine, veins or tendons, and no animal has organs in it, however blocky. People are avatars: limbs and parts of limbs come off (user: "for humanoids, limbs and parts of limbs will be ripped off"), and nothing is added to them.

Flesh can't be painted as rings on a round disc. Pale pink with a darker centre looks like a nipple in the flat colour map, and that got the developer's Roblox account banned for Sexual Content on 2026-11-06 ([Uploading to Roblox](../../../../AGENTS.md#uploading-to-roblox)). It's straight cream bands now.

## What looks wrong in this style

- Smooth shading, gradients in the base colour, realistic skin or wet eyes on a blocky body.
- Stamps everywhere at the same density, or stamps on the face.
- Thin realistic fins and tiny or all-dark eyes on a player shark.
- Parts that hover in front of others (lids, plates) instead of sitting in or on them, and gaps where fins meet the body. The tail fork is the usual place: a body that stops in a flat cap leaves a notch between the lobes (user, 2026-10-30).
- An eye that bulges when it shuts, a lid whose edge stands well proud of the white, or an iris whose edge dips into the white when it looks around (user, 2026-10-30).
- A blocky jaw that reaches as far forward as the snout, a short, blunt snout on a shark, or a throat that sags below the jaw's line into a hooked neck (user, 2026-10-30).
- A nose ending in a flat cap, a snout drooping below the front of the mouth, a mouth whose front runs straight across, or teeth that poke past their gums or meet tip to tip (user, 2026-10-31).
- A face part half sunk into the head, like a brow buried at one end (user, 2026-10-30).
- Sections in tidy rings or mirrored halves, straight seams, wet red flesh, or organs (user and report, 2026-11-05).
- A colour map or silhouette that could be taken for something bannable: a swastika or hate symbol, a terrorist or extremist mark, a threat or any written text, nudity, nipples, genitals or other body parts. Roblox judges the flat image on its own, and a 3D asset from renders at several angles, so check every map flat and small and every model from several sides before anything goes up (the developer, 2026-11-06; [Uploading to Roblox](../../../../AGENTS.md#uploading-to-roblox)).
- A body in skin tones where another colour would do. Flat, a map of peach, tan or flesh pink reads as bare skin, more so with dark slits on it, and Roblox judges the flat image. The real goblin shark is pink and it's orchid here for that reason, the cookiecutter is taupe and the epaulette khaki. A quick check is the common RGB skin rule: red over 95, green over 40, blue over 20, red the largest, and red more than 15 above green. Keep red within 15 of green, or below blue, and it's off (the developer, 2026-11-06: "fix the flagged sharks and remaining risks"). The lemon shark and other sandy sharks keep their colours: maps like theirs weren't flagged on 2026-11-06, which is weak evidence, as the ban may have stopped them being judged.
- A loft's end cap or a fin's root cap with stamps on it. Each unwraps to a round or oval island in the colour map with a darker rim, and a stud or freckle can land in its middle: a round shape with a distinct centre is what got flagged, whatever it is on the model. Put caps on a flat palette part: a loft's `part_fn` for `j == -1`, `geo.fin(root_part=)` (the giant squid's mantle ends and the angel shark's tail fin roots, the developer, 2026-11-06: "Yes, redraw them"). Or set `ngons=True` in `STUD_TILES`, which keeps a chin's or a cap's faces off the map as islands: on 14 models that took off pairs of pale humps with small dark marks, like the zebra shark's. Check the flat map of every new model for humps side by side.
- Too few studs: a few scattered clusters read as noise rather than as the stud style (user, 2026-10-30).
- Studs tiled in the same full rows on plate after plate, or at full contrast: that reads as a printed pattern instead of a texture (user, 2026-10-30).
- A babyish starter: preschool cues such as candy family colours are a bigger risk for ages 8–15 than looking scary. Pitch the look at about 11–13.
