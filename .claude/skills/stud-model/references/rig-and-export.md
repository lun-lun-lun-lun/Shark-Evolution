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

In the game, `src/client/Look/SharkFace.luau` makes these poses live (the wiki's animation page, Faces), from `src/shared/Swim/SharkFaces.luau`, which `prototypes/shark-swim/tools/make_faces.py` generates from the viewer export's bones and each recipe's `SHARK`. Keep a recipe loadable in plain Python, with its shark in `SHARK`, and rerun the tool after changing a face. The recipe's `look()`, `lids()`, `brows()`, `smile()`, `wide()`, `bite()` and `chomp()` helpers build these poses, and expressions.png shows the set: neutral, gaze, blink, happy, angry, sleepy, surprised, wink, smile, frown and smirk.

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
- **Player sharks bend smoothly** (`Shark(spine_blend="smooth")`, 2026-11-01): each spine joint behind the neck blends over 45% of the shorter bone beside it (`SMOOTH_BLEND`), so the swimming body curves instead of bending at elbows. The neck keeps ±0.22 (`SPINE_BLEND`), so the face, jaws and mouth keep their weights. The user, with a clip of a dragged sea creature: "Make sure the sharks move like this ingame and are able to move like this with the turning twisting and bending and bending fins".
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

## The parts mesh (2026-11-05)

`<name>_parts.fbx` is a second export, one skinned mesh under one armature, in one material with one colour map. Its bones:

- `Root`, at the origin.
- `R01`…: a chain of ring bones along the body from the head, each holding the skeleton inside its stretch. It's what a carcass bends on.
- `S01`…: one per chunk, hanging from the ring it mostly sits in, its skin weighted 100% to it. It's what comes off.
- `Skull`: the head's bones and a copy of the teeth, which wait out of sight until a head chunk goes, or they'd show through an open mouth.
- `L01`…: what hangs from nothing but the flesh round it (`Sk.free` in `studkit/insides.py`): a fin's rays and spine, a limb's rod, a whale's pelvis, a gill cover, a wing's spar and ribs, an engine. At most `MAX_FREE` 12 on a model, each hanging from a ring. They wait out of sight until the chunk that holds them goes, then fall on their own (2026-11-06, the user: "if the bone isnt connected to anything, it should fall off when that part gets bitten off").

Roblox's bones can move and turn but not scale, so a chunk that's gone has its bone moved 100,000 studs away: never scaled, never a `Transparency` change. The colour map is the model's map (S × S) with a band S/2 tall above it, so S × 1.5 S; its UVs change only in the V they're stored at. The importer may centre the mesh differently: `CarcassLooks` measures where it landed from the bones.

**Don't import them without the developer's yes.** On 2026-11-06 importing these got the developer's Roblox account banned for Sexual Content, over a round flesh disc in the colour map, since replaced ([Uploading to Roblox](../../../../AGENTS.md#uploading-to-roblox), [Flesh](../../../../wiki/systems/sections-and-skeletons.md#flesh-proposed)). That import ended with none in the place. Their redrawn versions went up later that day at the developer's word and work in the game (68 of them, in Place1). For a new or changed one, with that yes: `python tools/gather_imports.py parts` copies them to `art/import/parts/` (leaving out what's always swallowed whole; `parts <name>` gathers one); File > Import, and on the next Play the server's `DevImports` moves them to `ReplicatedStorage.PartMeshes`. Until a species is there, it's drawn whole from its rigid mesh, and every rule still runs.

## Importing into Studio

Importing uploads every mesh and colour map to Roblox under the developer's account, where each is judged on its own. Read [Uploading to Roblox](../../../../AGENTS.md#uploading-to-roblox) first: look at each colour map flat and small, and ask.

To import the whole roster at once, run `python tools/gather_imports.py`: it copies each player shark's `.fbx` and each calm-school fish's `_rigid.fbx` (renamed to `<name>.fbx`) into `art/import/`. In Studio, File > Import 3D, open that folder, select every file and Open: they go into the importer's import queue, and one Import brings them all in. The game moves them out of Workspace by name as it starts (`src/server/Dev/DevImports.luau`).

All 45 models (35 sharks, 10 rigid fish) were imported this way into the map prototype's place on 2026-11-01, with the importer's default settings. What it does with this toolkit's exports:

- **Size:** as built. The default settings keep the export's studs, so each model comes in at the length `report.json` gives (the great white 36.15 studs, the tuna 3.08). The game still measures each shark against its rig before sizing it (`SharkRig.scaleOf`), in case a setting changes.
- **Facing:** Roblox's forward. The importer turns each export so its snout, at the FBX's +Z, points to −Z, with up still +Y. Nothing in `studkit/blender_io.py` needs changing. Rigid fish are turned the same way: the game reads the turn off an imported shark's bones (`SharkRig.exportAxes`), and `FishConfig.MESH_FRONT` is −Z.
- **Bones:** every bone of every rig arrives under the MeshPart, and each shark's bones fit its rig with no miss (0.0000). Driving them bends the mesh in the game. Each skinned import also gets an `AnimationController` and an `InitialPoses` folder of CFrameValues, which do no harm.
- **Colour map:** arrives as the MeshPart's `TextureID`, with no SurfaceAppearance.
- **Rigid fish:** each imports as one plain MeshPart named `<Species>_rigid` inside a Model named for the file.
- **Warnings:** the queue marked the dwarf lanternshark and the sixgill shark with a warning icon, without saying why; both imported and fit like the rest.
- **Still to check:** that copies of a rigid mesh share one draw call (Shift+F2), and that a SurfaceAppearance with `AlphaMode` TintMask and different `Color` values tints only the masked areas (creatures.md, "Colour variants are tints").
- **For agents driving Studio:** the file dialog's File name box holds at most 260 characters, so quoted names go in about 13 at a time; the queue's add-file button adds more. Once the Import Queue panel is undocked, plain clicks pass through it to the window behind; a drag that starts and ends on a button presses it.

## Animation

- Pose the `.blend` in Pose Mode to try things out.
- Real animations will come from the Animation Graph described on the animation page, which has an open question about bone count. Keep the bone names above stable, because animations target bones by name.
- The swimming body (the wiki's animation page, "Swimming body"; `prototypes/shark-viewer/swim.js`) poses `Root`, `Head`, `Chest`, `Spine1`–`Spine4`, `Tail`, `Jaw` and the fin bones every frame. It finds them by name and reads the spine as one chain: `Head` runs neck → snout, `Chest` centre → neck, and `Spine1`–`Spine4` and `Tail` from the centre back. Keep that layout, and keep each fin's bones a chain from the body out (`PectoralL` → `PectoralL2`, `TailUpper` → `TailWhip`).
- To see a shark swim, export it to the viewer (`python prototypes/shark-viewer/tools/export.py <name>`) and open the viewer (its README). In Roblox, import its `.fbx` into the swim test place (`prototypes/shark-swim/`), or into the game's place under `ReplicatedStorage.SharkMeshes`, named for its species (`lemon-shark`): the game then draws every shark of that species with the mesh instead of its stand-in of parts.
- After changing a shark's bones, rerun the viewer's export and then `python prototypes/shark-swim/tools/make_rigs.py`. It writes `src/shared/Swim/SharkRigs.luau`, which the game and the test place read each shark's bone tails from, since Roblox keeps only the heads; the game's stand-ins are built from it too.
