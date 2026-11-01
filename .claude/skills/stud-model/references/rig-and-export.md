# Rig and export

## Axes and units

- 1 Blender unit = 1 stud.
- Models face −Y with +Z up, so the model's left side is +X. Blender's front view looks the model in the face.
- The origin is the model's centre of mass, and the Root bone sits there.

## Shark bone layout

Every player shark uses these bone names, on every size tier, because animations target bones by name and must carry over from tier to tier. NPC rigs (fish, crabs, pufferfish) are smaller; each kind's layout is in [creatures.md](creatures.md).

| Bone | Parent | Runs from → to | Drives |
|---|---|---|---|
| Root | none | origin → forward | Whole-model orientation. **No weights** (Roblox rule). |
| Chest | Root | centre → neck | Front body and pectoral roots |
| Head | Chest | neck → snout | The back of the head, between the jaws' pivots and the neck |
| Jaw | Head | pivot → chin | Lower jaw, lower teeth, the throat's floor and the throat skin behind the mouth corner. Its pivot sits behind the corner and down in the throat (below). |
| UpperJaw | Head | pivot → snout | The upper jaw: snout, palate, upper teeth, eyes, brows and the head above the mouth line. Its pivot sits behind the corner, or behind the eyes, and up in the head. A big bite swings it up (`chomp()`; user, 2026-10-31: "let the sharks move their upper jaw up as well for big bites and exaggerated stylized animations"). |
| BrowL, BrowR | UpperJaw | brow centre → forward | Expression. Swing about the head's surface normal at the brow, so the brow stays flat on the head: dropping the front end gives the angry V, raising it reads as friendly. A turn about the armature X axis tips one end into the head. |
| EyeL, EyeR | UpperJaw | behind the eye → out through the eye | Gaze. Iris, pupil and catchlight slide flat across the white while the white stays put. A move, not a rotation (see below). |
| LidUpperL/R, LidLowerL/R | UpperJaw | closing edge → away from the eye | Blink lids. Each is a thin shell over one half of the eye (`geo.eyelid`), waiting inside the head straight behind its closed spot. Closing it is a move, not a rotation (see below). |
| LidRestL/R | UpperJaw | eye front → up | Resting lids: the skin that covers part of the eye at rest on a sleepy, sly or smug face (`Shark(lid_rest=)`). Moving the bone back into the head opens the eye wide (`wide()`). Sharks without resting lids keep the bone, unweighted. |
| MouthUpperL/R | UpperJaw | mouth corner → back | The mouth corners' upper lips. With MouthLowerL/R they bend the lips, teeth and cheek near each corner: up and back is a smile, down is a frown, and one side alone is a smirk (`smile()` moves both). |
| MouthLowerL/R | Jaw | mouth corner → back | The mouth corners' lower lips. Riding the jaw, they let the corners part as the mouth opens (user, 2026-10-31: "the mouth should open up"). |
| Spine1 → Spine4 | Root, then each other | centre → tail | Body bend |
| Tail | Spine4 | → tail base | Tail base |
| TailUpper, TailLower | Tail | lobe root → lobe tip | Tail lobes |
| PectoralL, PectoralR | Chest | fin root → fin middle | Fin pose |
| PectoralL2, PectoralR2 | PectoralL/R | fin middle → tip | Fin curl |
| Dorsal | Spine1 | fin base → tip | Dorsal sway |
| Dorsal2 | Spine3 | fin base → tip | Second dorsal sway, on species where it's large (the lemon shark's signature) |

The anal and pelvic fins follow the body.

States and emotes (style.md, "States" and "Faces") are poses of the Jaw, Brow, Eye, Lid and Mouth bones:

- **Gaze:** move EyeL/R in the eye's own plane (its side and up axes), at most `GAZE_MAX` studs from rest, so a sliver of white always shows. Don't rotate it: the iris plates are flat, and a turn about a point behind the eye tips their edges into the white, which reads as clipping (user, 2026-10-30).
- **Lids:** move each lid bone straight out along the eye's facing direction by the park distance (`LID_PARK` in the recipe), so the lid covers its half of the eye.
  - Upper lids alone give an angry or sleepy squint, lower alone a happy squint, and both a blink.
  - Blink lids have only two positions, hidden and closed. A lid stopped halfway would stick out past the eye.
  - For a blink, key the move with Constant easing: the lid passes behind the eye plates on the way, so a quick swap looks cleanest.
  - **Resting lids** (2026-10-31) give a face its half-closed look at rest. They are separate from the blink lids, so blinks close in front of them. Move LidRestL/R back into the head to open the eyes wide for surprise (`wide()`).
- **Smiles and frowns** (user, 2026-10-31: "You can make the rigs animate smiles and frowns if you want"): move both corner bones on a side (MouthUpper and MouthLower) together, up and a little back for a smile and down for a frown, by about a quarter of the mouth's length (`smile(k)`, -1 to 1). One side alone is a smirk.
  - The resting mouth line is built into the mesh (the recipe's MOUTH, or `rest_smile` for a lopsided resting grin). These bones move it from there.
- **Bites:** a standard bite opens the Jaw by the shark's `gape` (55–100°, by personality and species; `bite()`). The research proposes these angles by state: cruise 0–3°, boost 8–15°, nibble 25–35°, bite 55–75°, signature bite 80–95°, mega gape 100–115°.
- **Big bites** (`chomp(deg, upper)`): open the mouth `deg` degrees in all, a third more than `gape` and at most 100° unless given, `upper` of it (0.35) on UpperJaw swinging up (rx < 0) and the rest on Jaw dropping (rx > 0). The jaws pivot inside the head, so the snout and head arch up, the throat drops and the corners part. Pitching Root up 10° as well reads as a lunge.
- **What bones can't do:** Roblox bones move by CFrame (rotation and position) and can't scale, so pupils can't shrink. Swap the eye mesh instead if a frenzy state needs it.

The recipe's `look()`, `lids()`, `brows()`, `smile()`, `wide()`, `bite()` and `chomp()` helpers build these poses, and expressions.png shows the set: neutral, gaze, blink, happy, angry, sleepy, surprised, wink, smile, frown and smirk.

The layout follows [animation](../../../../wiki/systems/animation.md). It plans one skinned MeshPart "with a few bones: spine, tail, jaw and fins", animated by an Animator through one Animation Graph. The spine bones radiate from the centre, so the head can steer while the tail sweeps. A bite is a single Jaw rotation, and a big bite adds UpperJaw. The fins get their own bones because the user wants them posable.

## How the head opens

The jaws don't hinge at the mouth's corner (user, 2026-10-31: "the body doesnt bend or open with how the jaw parts bend and the mouth should open up"). Hinged there, they swung as two plates while the head and throat behind them stayed still. Instead (`Shark(hinge=(back, up, down))`, `jaw_hinges()`):

- Jaw pivots `back` (0.3) of the mouth's length behind the corner, `down` (0.5) of the way from the mouth line to the underside.
- UpperJaw pivots as far back, or 0.25 studs behind the eyes if they sit further back, `up` (0.5) of the way to the head's top.
- Pivots up in the head and down in the throat swing the skin between in a curve. A pivot level with the mouth line would shove the top of the head back into a crease.
- `rest_gape` hangs the jaw open about the Jaw pivot too.
- **A deep mouth's jaws pivot a whole mouth's length back** (`DEEP_HINGE`, (1.0, 0.5, 0.5), the default with `deep_mouth`). The user, 2026-10-31, on the first deep mouth's big bite from the side: "it still feels like the body doesnt adjust with the jaw and head how it'd make sense to", circling a crease across the top of the head behind the eyes and the throat breaking off under the jaw. At 0.3 each jaw's pull faded out over a sliver of skin, so 35° of upper jaw and 65° of jaw bent there. A mouth's length back, the head lifts in one curve from the snout into the back and the throat drops with the jaw in one slope into the belly. The same angle opens the mouth wider from further back, so `chomp()` opens `DEEP_CHOMP` (0.8) of the old big bite by default. Animate bites on these sharks with that in mind: the Jaw bone alone drops the throat too.

## Weights

- **Body vertices:** by their position along Y. Each joint region gets one bone, blended over ±0.2 studs at each joint (`studkit.weights.chain`).
- **Rigid pieces** (jaw, teeth, eyes, brows): 100% on one bone, so they don't smear when the body bends.
  - **Teeth are rigid on one jaw** (`Shark.tooth_mix`, `teeth(rigid=True)`; a deep mouth's teeth, its spare rows' too, 2026-11-01): each tooth takes one set of weights, its root's: the jaws' share without the cheek's split behind the corner, so an upper tooth rides UpperJaw and a lower one Jaw, plus the corner bones near a corner. Weighted corner by corner, a tooth at a mouth corner whose tip and root fell on different jaws stretched up to 8 times long in a big bite (the mako's).
- **Fins:** by span. The root blends with the body bone and the tip with the second fin bone.
- **The jaws** (`Shark.jaw_fields`, `jaw_mix`): the head's share of a vertex (Head and Chest) moves onto the jaws.
  - Ahead of the mouth's corner, everything on the body is UpperJaw's: snout, palate and upper lip. So are the eyes, brows, barbels and other head parts (a recipe weights its own head parts with `SHARK.jaw_mix({"Head": 1.0}, p)`).
  - Behind the corner, the skin splits at the mouth line. The head above it rides UpperJaw and the throat below it rides Jaw, blended over a cheek band either side of the line.
  - Each jaw's share fades out toward its pivot, so the skin bends rather than creases.
  - The jaw piece behind the corner follows the throat the same way, so its back stays inside the head when it opens. A deep mouth's takes the body's own weights there (it lies on the body's skin), and its lip there lies on the cheek's edge, so the two can't tear apart when the far pivots open the corners wide.
- **Mouth corners:** everything within about two-thirds of the mouth's length of a corner (body, jaw, teeth, throat) blends up to 85% onto that side's corner bones, fading out with distance (`studkit.shark.corner_mix`).
  - A vertex's Jaw share picks between MouthLower and MouthUpper.
  - `tie` (0.5) holds the lips half together right at the corner and lets go along them, so the open mouth rounds off at its corners rather than ending in straight sides. A deep mouth's tie is 0: its folds round the corners instead, and the tie, blended unevenly along the lip, pulled the folds' edges off the lips into slits.
- **Throat:** the tunnel behind the mouth (`throat()`) has its floor on Jaw by a share that shrinks toward the gullet, its roof on UpperJaw, and its sides blended round between them.
  - The body has no wall from the palate's back down to the throat. The jaw covers that gap when the mouth is shut; open, the wall stretched across the tunnel as a flat slab.
- **Mouth corner, when the jaw is the whole lower head** (orca, 2026-10-31): the jaw piece and the body share a ring just behind the corner. Give that ring's vertices below the mouth line 50% body bone and 50% Jaw, in both pieces, so they move together. With 100% on each, opening the jaw tears a dark crack across the belly there.

Weights are normalised to at most 4 influences, the most Roblox allows. Near a mouth corner a vertex can have six (Head, Chest, both jaws, both corner bones), so `normalize` keeps the four largest.

## Roblox rules the build checks

From Roblox's [mesh specifications](https://create.roblox.com/docs/art/modeling/specifications):

- At most 20,000 triangles per mesh. Our budgets are far lower (see SKILL.md).
- At most 4 bone influences per vertex.
- The Root bone sits at 0, 0, 0 with no influences.
- Bones and objects are frozen at scale 1 and rotation 0.
- At most one animation track per FBX. We export none.

## FBX settings

These follow Roblox's [export requirements](https://create.roblox.com/docs/art/modeling/export-requirements): Path Mode Copy with Embed Textures, Apply Scalings "FBX Unit Scale", Add Leaf Bones off and Bake Animation off. The toolkit also triangulates before export, exports flat face smoothing, and keeps the non-deforming Root bone.

NPCs also export `<name>_rigid.fbx` through `EXPORTS` (toolkit.md): the same faces and colour map with no armature, for the anchored pool. Skinned meshes appear not to instance, so only the 20–30 nearest NPCs use the skinned file ([D9](../../../../wiki/decisions.md#d9-fish-and-shark-rendering)).

## Importing into Studio (not verified yet)

No model from this toolkit has been imported yet. On the first import, check each of these and write down the answer here:

- Which importer scale setting makes the model the length that `report.json` gives.
- Which way the model faces. Roblox's forward is −Z. If the model faces backward, change the FBX forward axis in `studkit/blender_io.py`.
- That the importer creates the bones, and that rotating Jaw and the Spine bones deforms the mesh.
- That the colour map arrives. If it doesn't, set it as the MeshPart's TextureID or a SurfaceAppearance ColorMap.
- That a `_rigid.fbx` imports as a plain MeshPart, and that copies of it share one draw call (Shift+F2).
- For a tinted NPC: that a SurfaceAppearance with `AlphaMode` TintMask and different `Color` values tints only the masked areas (creatures.md, "Colour variants are tints").

## Animation

- Pose the `.blend` in Pose Mode to try things out.
- Real animations will come from the Animation Graph described on the animation page, which has an open question about bone count. Keep the bone names above stable, because animations target bones by name.
