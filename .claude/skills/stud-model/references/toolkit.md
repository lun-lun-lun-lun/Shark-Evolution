# studkit and recipes

A recipe is a Python file at `art/models/<name>/recipe.py`. `scripts/build.py` puts `scripts/` on the import path, loads the recipe inside Blender, and runs `studkit.pipeline.run`. A recipe imports helpers with `from studkit import body, geo` and `from studkit import weights as W`. Copy `art/models/lemon-shark/recipe.py` as a starting point, or the closest recipe for your kind of creature, and read its section in [creatures.md](creatures.md).

## What a recipe defines

| Name | Required | Meaning |
|---|---|---|
| `NAME` | yes | Output file stem in kebab-case, e.g. `lemon-shark` |
| `OBJECT_NAME` | no | Mesh object name in the FBX, which becomes the MeshPart's name. Defaults to `NAME`. |
| `CLASS` | no | `"player"` (default) for player sharks, `"npc"` for fish, crabs, pufferfish and other wildlife. Sets the budgets below ([creatures.md](creatures.md)). |
| `TEXTURE_SIZE` | yes | 512 for player sharks, 256 for NPCs |
| `TRI_BUDGET` | no | The build fails above this. Default from `CLASS`: 5,000 player, 600 npc. |
| `TEXTURE_BUDGET` | no | The build fails if `TEXTURE_SIZE` is larger. Default from `CLASS`: 512 player, 256 npc. |
| `STUD_TILES` | no | `dict(size, parts, variants=4, seed=1, ngons=False)`: shared stud tiles for a model too big to hold fixed-size studs in its map (the build's "smallest stud" check fails). Each tiled part gets `variants` square tiles of `size` studs in the map. Every quad of those parts shows a true-scale patch of one of them, at a random spot and quarter turn, instead of an island of its own; `ngons=True` does the same for their triangles and other faces, which on a very big model (the scaled-up tiers, 2026-10-31) outgrew the map as islands of their own. Build the loft with `body.refine` and fins with `tile=`, so plates come out about tile-sized. Each part costs a tile set, so tile as few parts as you can: the sunfish uses 4 parts with 3 variants. Tiles carry no bevel, since a plate shows any patch of one. Explicit stamps (gills) must land on untiled parts. |
| `GLOW_PARTS`, `GLOW_STRENGTH` | no | Parts that glow, such as bioluminescence: the build writes `<name>_glow.png`, an emissive mask (white over those parts) for the SurfaceAppearance's emissive settings, and previews the glow in the renders at `GLOW_STRENGTH` (default 2.0). On the jellyfish, 1.6 blew the glowing parts out to white, and 0.45 kept their colour. The rendering page allows emissive masks for glow in the deep, so it stays one mesh with one material. |
| `TINT_PARTS` | no | Parts that colour variants tint. The build also writes `<name>_tint.png`: these parts as neutral greys that keep their relative lightness, with alpha 1, and every other part in its own colour with alpha 0. In Studio it's a SurfaceAppearance ColorMap with `AlphaMode` TintMask (creatures.md, "Colour variants are tints"). |
| `TINTS` | no | `[(label, (r, g, b)[, {metal, rough}])]`, preview tints (0–255). Renders `variants.png`: the hero shot with the plain colour map, then once per tint through a TintMask preview material. A third item makes that variant metal, like golden prey (`dict(metal=1.0, rough=0.18)`): the build then also writes `<name>_metal.png` and `<name>_rough.png` for its SurfaceAppearance, and the preview renders it in a neutral light-to-dark surround so the metal has something to reflect. Needs `TINT_PARTS` and `HERO`. |
| `EXPORTS` | no | `[{suffix, rig, drop_parts, object_suffix}]`: extra FBX files made from the same faces and colour map. `dict(suffix="_rigid")` writes `<name>_rigid.fbx` with no bones, which every NPC needs for the anchored pool. `drop_parts` leaves out the faces of those parts, such as lids that only work with bones. `rig=True` keeps the skin. The mesh object is named `OBJECT_NAME` plus `object_suffix` (default: the suffix). |
| `SEED` | no | Seed for random stamp placement. Change it to reshuffle the stamps. |
| `PALETTE` | yes | part → sRGB colour (0–255). Every part a face uses needs an entry. |
| `PALETTE_PARTS` | yes | Parts drawn as flat swatches, with no bevel and no stamps (teeth, eyes, mouth bag) |
| `STAMPS` | no | part → placement rule (see Stamps) |
| `SHADE` | no | Overrides for `paint.SHADE_DEFAULTS` (bevel width and strength, plate variation, stamp margin) |
| `build(mb)` | yes | Builds the geometry into a `geo.MeshBuilder` |
| `BONES` | yes | `[{name, head, tail, parent?, roll?}]`. The first bone must be the Root at the origin. |
| `CAMERA` | no | `{distance, height, target, lens, size, sun, ambient}` for the comparison renders |
| `REF_CROP` | no | Crop applied to every reference, as fractions `(x0, y0, x1, y1)` from the top-left. `None` shows each reference whole, letterboxed without stretching. |
| `VIEWS` | no | `[{ref, pose, crop?, camera?, focus?}]`, one per reference, in order; these become compare-N.png. `ref` is a path under `refs/`. `crop` overrides `REF_CROP` for that view. `camera` (`distance`, `height`) matches the photo's framing; a negative height puts the camera below, and a tiny distance with a large height looks straight down. `focus` aims the camera at a rest-pose point that follows the pose. |
| `POSE_TESTS` | no | `[(label, pose)]`, rendered into poses.png |
| `POSE_CAMERA` | no | Camera for the pose tests |
| `DETAILS` | no | `[{label, pose, focus, camera}]` close-ups for details.png. `focus` is a rest-pose point; the camera follows it into the pose. |
| `HERO` | no | `{pose, focus, camera, phone_px}`: the showcase 3/4 shot. readability.png shows it, its silhouette, greyscale and underwater versions, and the shot at each `phone_px` width with hard pixels. |
| `FOLLOW` | no | `{pose, focus, camera}`: the view from the gameplay camera behind the shark (rotate Root 180° and raise the camera). readability.png adds it full size and at 48 px through the underwater grade. |
| `SIDE_VIEW` | no | Index (from 1) of the `VIEWS` entry that is a plain side view. Its silhouette is added to readability.png. |

## Geometry (`studkit.geo`, `studkit.body`)

`mb` is a `geo.MeshBuilder`, and every face carries a part name.

| Call | Builds |
|---|---|
| `geo.loft(mb, rings, weight_fn, part_fn, caps=(True, True))` | Quads between rings of points. `part_fn(i, j, pts)` returns the part, or None to skip the face; caps are called with `j = -1`. |
| `geo.fin(mb, stations, weight_fn, parts=("fin", "fin_tip"), tip_s=0.7, hint=(0, 0, 1), section="slab", root_cap=False, tip_cap=True, tile=None, cut_edges=False)` | A fin through chord stations `{le, te, t, s}`, from root (`s = 0`) to tip (`s = 1`). `hint` says which way the fin's upper side faces. Segments from `tip_s` on use the tip part. With `tile`, its span is refined and its broad faces cut into tile-sized strips; `cut_edges=True` cuts its bevelled leading and trailing strips too and spaces the span by its longest edge, so no plate stretches a tile's studs (2026-10-31; every tiled shark passes it). |
| `geo.prism`, `geo.box`, `geo.rounded_square`, `geo.rounded_rect` | Closed blocks: highlights, brows, studs, slit pupils |
| `geo.tooth(mb, root, along, down, out, width, height, depth, weights, tip=0.0)` | A wedge tooth. `tip > 0` gives it a flat square end that fraction of its width wide: a blunt tooth for resting faces. |
| `geo.scale_mesh(mb, s)` | Scales everything built so far by `s` about the origin, explicit stamps included, so a recipe drawn at one size builds at another. A bigger tier's shark is drawn on the lemon shark's template and scaled at the end of `build()`; the recipe scales its `BONES`, pose moves, focus points and cameras by the same factor. Field studs keep their size. |
| `studkit.shark.Shark(stations, mouth, corner, eye, joints, tail_end, scale=1.0, …)` | A tier shark on the lemon shark's rig: give it a shape and it builds the rest. `station(y, w, top, bottom)` makes the stations; `mouth` is the mouth line front to back and `corner` its corner station, and every station between them is cut into the palate. Its methods build the head (`build_head(mb, part_fn, tongue="tongue", **mouth)`: the body, where `part_fn(kind, k, y, i, j)` names each face, then the jaw, whose floor's middle is `tongue`, and the mouth), eyes, lids and brows, and gills, then `finish(mb)` scales the mesh. `bones(extra)` returns the shark bone set plus your fin bones, scaled. The pose helpers (`swing`, `pitch`, `fins_down`, `brows`, `look`, `lids`, `expressions`) match the lemon shark's. Options: `eye_turn`, `brow_half`, `brow_lift`, `brow_tilt` and `lid_park` for the face; `arch` and `chin` for the mouth's shape (how far the cut arches toward the lips, and how narrow the jaw's tip is); `build_head(mb, part_fn, upper=, lower=, …)` for each tooth row's front tooth size, with counts and shapes (see Personality, below). The mouth helpers are module functions too (`arch_cut`, `cut_half`, `jaw_half`, `jaw_part`, `jaw_x`, `lips`, `groove`, `raise_cut`, `teeth`, `throat`, `corner_mix`), so a recipe with its own head, like the lemon shark's, gets the same mouth. For a shark with `STUD_TILES`, `tile=` (the tile size in built studs) refines the stations so plates come out about tile-sized, and `fin_tile` is the size to pass to `geo.fin(tile=)`; `plates_under(ys)` gives the ring indices of the plates under the gill slits, to keep exactly those off the tiles. The dwarf lanternshark's recipe shows the pattern, and the megalodon's a tiled one. **Personality** (2026-10-31; creatures.md, "Personality"): `pupil`, `pupil_aspect`, `gaze`, `lid_rest` and `lid_tilt` (resting lids on LidRestL/R), `brow_cock`, `rest_smile` (resting or lopsided mouth corners, built into the mesh), `rest_gape` (lips parted at rest), `gape` (its bite angle) and `palate_lip`. `build_head`'s mouth options (`upper=, lower=, bite=, count=, lower_count=, shrink=, upper_style=, lower_style=, seed=, lower_rows=`) set the interlocking tooth rows: `bite` is one of BITES (grin, overbite, underbite, closed, none) and the styles override TOOTH_STYLE (rake, crooked, cusps, cusp_heights, fangs, fang_scale, tip, tip_front, gap). Pose helpers `smile(k, sides)` (the mouth corner bones; one side is a smirk), `wide()` (resting lids away), `bite()` and `chomp(deg, upper)` (a big bite, the upper jaw swinging up too) join the others. Module functions: `teeth()`, `throat()` and `corner_mix()` for recipes with their own head, like the lemon shark's, and `sculpt(stations, bumps)` to push a silhouette (a heavy jaw, a hump, a pot belly). **Noses, mouth fronts and meshing teeth** (2026-10-31; style.md): `nose` rounds the snout's tip into a dome (`dome_depth`, `nose_dome`; 0 keeps a flat tip); `snout_lift` and `lip` raise the snout's underside off the upper lip so the front of the mouth shows (`lift_snout`; set `snout_lift=0` for a hammer or bonnet); `front_round` curves the front of the lips, palate and chin into a U (`front_bend`, `bend_jaw`, `chin_fan`, and `lips(…, bend=)`). `teeth()` spaces both rows along the upper lip so they alternate. A recipe with its own head calls the same functions; the lemon shark's shows how. **Mouths, jaws, gills and patterns** (2026-10-31; style.md, rig-and-export.md): a grin or overbite rests with its lips parted over a slot as tall as its teeth (`plan_mouth`, `slot_at`, `palate_cut`; `raise_cut` lifts the upper lip and `groove` shapes the palate under it), so the teeth sit in the mouth; `lower_rows` adds rows of teeth inside the lower jaw; `throat()` runs a ridged tunnel back from the mouth's corners into a dark gullet; `belly` waves the colour line (`belly_line`, a station's `line`); `gills(mb, ys, z, length, width, sizes=, lean=, flap=, drop=, stamp=, cover=, slit=)` cuts the slits with a raised flap in front of each (`gill_flap`); `slit=` (a palette part, with `stamp=False`) builds each slit as a thin dark plate laid on the skin (`gill_slit`) instead of stamping it, so a big shark's gill plates can share the stud tiles; dropping the back ones over the pectoral fin, or one gill cover (`cover=True`); the jaws pivot behind the mouth's corner (`hinge=(back, up, down)`, `jaw_hinges`), and `jaw_fields` / `jaw_mix` share the head's weight between UpperJaw and Jaw, so a recipe weights its own head parts (barbels, lures) with `SHARK.jaw_mix({"Head": 1.0}, p)`; `mouth_mix` adds the corner bones, and `corner_mix(…, tie=)` holds the lips together at the corners; `scatter(i, j, salt)` is a fixed random number per body plate, for a `part_fn` that draws a pattern. **Outlines** (2026-10-31; style.md, "Silhouettes"): `curve(points)` is a smooth function of y through `(y, value)` points; `bend(stations, rise)` curves the body's centreline by it, and `lift(thing, rise)` moves points, mouth lines, fin stations and bones with the bend; `curved_fin(root_le, root_te, tip, n, bow, hollow, tip_chord, thick, arc)` gives a fin's stations with a bowed leading edge and a hollow trailing edge (negative `hollow` for a paddle), bent out of its plane by `arc`; `fin_bone(name, stations, parent, span)` lays a bone along a fin's mid-chord. The great white's recipe shows the pattern: its real stations (`_REAL`) sculpted and bent, every fin rooted on the body (`BODY.surface_x`, `top_z`, `bottom_z`), and the fin bones taken from the fins. **Eyes by shark** (2026-10-31; style.md, "Eyes by shark"). The defaults build the old eye. Shape: `eye_aspect` (wide or tall; the lids follow), `eye_round` (corner cut: soft or hard) and `eye_slant` (the back corner up or down). `sparkle`: 0–3 glints, from `SPARKLE`. `eye_rim`: a glow or socket round the white, in the palette part `eye_rim`. `iris_ring`: a two-tone iris, in `eye_ring`. `pupil`: a number, or `(left, right)` for mismatched pupils. Brows: `brow_curve` (an arch or dip), `brow_end` (a flick or droop at the back), `brow_taper` and `brow_tufts` (bushy). The module function `brow(mb, c, n, d, half, weights, curve=, end=, taper=, tufts=, surface=)` builds a shaped brow in segments laid on the skin, for recipes with their own face, like the lemon shark's. New palette parts must also go in `PALETTE_PARTS`, as flat swatches. `brow_cock_side="R"` cocks the right brow, the one the hero and face close-ups show; the default left one is the far side there. A brow lies along the head, so its tilt reads steeper from the front where the head narrows (a −12° tilt looked like a 25–40° V on the megalodon) and shallower on a flat head (Ptychodus needed +50° to raise its inner ends): judge tilts in the renders. `brow_turn` turns the brow on the skin instead, so its angle reads against the eye as given, even on a head that slopes under it (the swell shark needed a `brow_tilt` of 66 to look worried). Shaped brows (`brow()`) lay each joint on the skin at its own height, so on a flat head the joints slide sideways: the bonnethead's arched brow hooked at the bonnet's tip. Keep shaped brows plain on flat heads until `brow()` lays joints along the head's normal. The ANGRY expression swings brows to the same V on every shark, less on one already set in a V. Glints are kept clear of the resting lids (`_glints`), so a heavy lid never leaves a friendly shark's eye without one. The great white's recipe shows them. |
| `body.round_profile(w, h, zc)` | A rounder 9-point section with the countershading ledge, for creatures (`ROUND_SEGMENT_PARTS` names its segments) |
| `body.refine(stations, half_fn, tile)`, `body.refine_half(half, counts, caps=(0, 0))`, `body.refine_caps(stations, half_fn, tile)`, `body.ring_edge(j, half_count, caps=(0, 0))` | `refine_caps` gives the extra points per side that cut the faces across the top and bottom centre lines into tile-sized pieces (an odd number, so none ends on the centre line); pass them to `refine_half` and `ring_edge`, which then calls those pieces "top" and "bottom" too. `studkit.shark` does this, and cuts its jaw the same way, on every tiled shark (2026-10-31). For a model with `STUD_TILES`: `refine` adds interpolated stations wherever a gap along Y is longer than `tile` and works out how many pieces each profile segment is cut into. It returns `(stations, counts, seg_map)`. Build rings with `refine_half(half_fn(st), counts)`, and use `seg_map[k]` to turn a refined segment back into the original one for part names. The ocean sunfish shows the pattern. |
| `geo.fin(..., tile=size)` | The same for a fin: extra stations along the span, and its broad faces cut along the chord, so its plates come out tile-sized. |
| `body.fish_profile(w, h, zc)` | A flattened 5-point section for fish: narrow back, one tall flat flank plate, chamfered belly (`FISH_SEGMENT_PARTS`). Big flank plates carry fixed-size studs on a small fish. |
| `geo.eye(mb, center, out, up, size, weights, parts=(white, iris, pupil, highlight), iris=0.68, pupil=0.40, look=(x, y), highlights=((x, y, s), …), base_depth=0.08, layer=0.006, moving_weights=None, pupil_aspect=1.0, aspect=1.0, slant=0.0, rim=None, ring=None)` | An eye made of stacked plates, each `layer` proud of the one below. `aspect` makes the white wide or tall; `slant` turns the whole eye in its plane; `rim=(fraction, part)` puts a plate round the white, behind it, for a glow or socket; `ring=(fraction, part)` lays a two-tone ring on the iris under the pupil (2026-10-31; style.md, "Eyes by shark"). `look` sets the resting gaze. `moving_weights` puts the iris, pupil and catchlight on an eye bone so it can look around. A `None` part skips that layer, for example `(None, None, "eye_pupil", "eye_hi")` for a solid dark eye. The default is one small catchlight. Keep `layer` thin: a closed lid sits in front of the whole stack. Returns the eye's frame `dict(u, v, o, front)` for placing lids; `front` is the outermost surface. `pupil_aspect` below 1 makes the pupil a cat's slit. |
| `geo.eye_front(base_depth, layer, parts)` | The same `front` as `geo.eye` returns, without building anything, for placing bones at module level |
| `geo.eyelid(mb, center, frame, size, weights, upper=True, park=0.42, back=0.06, plate=0.008)` | An eyelid that belongs to the eye, built as a thin shell: a `plate`-thick half outline just in front of the eye, walls down the eye's sides to `back` studs inside the head, and a lash line on the closing edge, which has no wall so it stays thin. It's built parked `park` studs straight behind its closed spot; close it with a `"loc"` move of `park` along the eye's facing direction. Pass the frame `geo.eye` returned. The lower lid is built a touch wider and further out, so closed lids never z-fight. `lift_extra` sets it further out, to close in front of resting lids. |
| `geo.rounded_half(center, u, v, half, chamfer, upper=True, overlap=0.0, half_w=None)` | One half of `rounded_square`'s outline (the shape of `geo.eyelid`), crossing the middle by `overlap`; `half_w` makes it a half of `rounded_rect`, for a wide or tall eye |
| `mb.vert(co, weights)`, `mb.face(idx, part, inside=… or outward=…)` | Custom pieces such as the mouth bag. The winding flips to face away from `inside`, or toward `outward`. |
| `mb.stamp(kind, at, normal, align="up" or "edge", angle=deg, **params)` | An explicit stamp at a surface point. `normal` picks the face it lands on. The build reports any stamp that misses every face. |
| `body.ledge_profile(w, h, zc)` | The chamfered cross-section with the countershading ledge |
| `body.ring_from_half(half, y)`, `body.ring_edge(j, n)`, `body.LEDGE_SEGMENT_PARTS` | Mirror a half profile into a ring, and tell which segment each ring edge is |
| `body.Body(stations, half_fn)` | Surface queries for placing things on a lofted body: `params_at(y)`, `surface_x(y, z)`, `surface_frame(y, z, side)`, `top_z(y)`, `bottom_z(y)`. `surface_frame`'s normal follows the body's taper along Y as well as the cross-section, so a part laid along it lies flat on a narrowing head. |

Things that go wrong:

- A fin root outside the body shows a hole. Keep roots inside the body, or set `root_cap=True`.
- At the tail fork, run the body past the joint (taper it to a small cap between the lobes) and root both lobes inside it. A body that ends in a flat cap where the lobes start leaves a notch (user, 2026-10-30). Add a close-up of every joint to `DETAILS`, like the lemon shark's TAIL JOINT.
- Anything that covers another part, such as a lid over an eye, needs that part's outline and walls down its sides. A plate alone in front of it reads as floating; a solid block reads as thick (user, 2026-10-30). `geo.eyelid` is the pattern: a thin shell.
- Something that moves over a flat surface, like an iris over the white, should slide in that surface's plane, clamped to stay inside it. Rotating it about a pivot behind the surface tips its edge into the surface. The lemon shark's `look()` and `GAZE_MAX` show how.
- A head profile: give each station its own `top` and take its bottom from one underside function, as the lemon shark's `underside(y)` and `_station()` do. That function is a straight line from the snout tip to mid-mouth, so the snout's underside and the jaw's underside share an angle. Behind that it eases off evenly into the belly, so the chest never sags below the jaw (a hooked neck, user 2026-10-30). A cut height per station (`MOUTH`) splits the jaw off. Run the jaw's last ring back to the first full body station, so its underside meets the chest's with no notch. Narrow the jaw's front with a per-station width factor (`JAW_TAPER`), applied to the teeth and mouth bag as well.
- A straight block laid on a curved head, like a brow, touches only at its middle: the head curves away under its ends. Place it with `surface_frame` (whose normal includes the taper), sink its back face just enough that the ends touch, and check the corners' heights above the surface in plain Python before building. Pose it with `"axes"` about that normal so it swings in the surface's plane. The lemon shark's `brow_frame`, `BROW_SINK` and `brows()` show how (user, 2026-10-30).
- Faces narrower than a stamp plus the margin never get random stamps. That's intended, since thin bevel strips stay clean.
- Two consecutive ring points at the same place make a degenerate face. Clamp to distinct x values, as the head's palate cut does.

## Weights (`studkit.weights`)

- `chain(y, bones, joints, blend)`: body weights from position along Y. `bones` are in +Y order, `joints` are the boundaries between them, and each joint blends over ±`blend` studs.
- `mix((w1, f1), (w2, f2))` blends weight dicts. `ramp(s, s0, s1)` is a smooth 0→1 step. `normalize(w)` keeps the 4 largest influences and normalises them.
- Never weight the Root bone. Weight rigid pieces to a single bone.

## Stamps (`studkit.paint`)

`STAMPS[part]` is a dict with these keys:

| Key | Meaning |
|---|---|
| `field` | `{chance, size, gap, fill, drop}`: the probability that a face gets classic studs on a grid (`paint.stud_field`) instead of single stamps, and their size and spacing in studs. Without `fill` the grid covers the face. `fill=(lo, hi)` keeps a random patch spanning that fraction of the grid's columns and rows, and `drop` is the chance each stud in it is left out; together they scatter studs instead of tiling them. `color=(r, g, b)` paints the studs in that colour instead of shading the part's own, for spots: the whale shark's are white. Lift comes from `params["studs"]`. A studded face gets no seams. |
| `alpha` | `(lo, hi)`: how strongly this part's studs and inlets show, drawn per stamp; 1 is full contrast. Lower reads as a see-through stud texture. |
| `chance` | Probability that a face gets any single stamps |
| `max` | Most stamps per face |
| `kinds` | `{kind: weight}`, the relative odds of each stamp kind |
| `params` | `{kind: {param: value}}` overrides for that part |
| `seams` | `(chance, max_count, min_brick_studs)`: extra brick seams across long faces |
| `checker`, `checker_cell` | Faint checker amplitude (±fraction) and cell size in studs |
| `variation` | Plate shade variation, ±fraction |

| Kind | Parameters (studs) | Looks like |
|---|---|---|
| `x` | arm, width, depth, count (1 or 2) | Weld-style X mark, single or doubled |
| `slash` | length, width, depth | Scratch or crack |
| `zigzag` | length, width, depth, teeth | Zigzag scratch |
| `studs` | size, gap, grid (nx, ny), lift, alpha | Raised classic studs; the grid is random if not given |
| `inlet` | size, gap, grid, lift, alpha | Recessed squares |
| `gill` | length, width, depth | Long inset slit (explicit stamps only) |

Random stamps go near a face's corners, never in its centre, and stay `margin` studs inside its edges. A stud field replaces them: its grid lines up with the face's long edge and is sized to the room inside the margin, so a narrow plate still gets one row. A full field needs at least 2 studs and a patch at least 1, or the face falls back to single stamps. To check how many studs a set of rules gives per part before building, run `scripts/stamp_count.py` on the recipe: it uses the recipe's `SEED`, as the build does, so its counts match the painted map. Explicit stamps go exactly where they're placed.

## Poses

A pose is `{bone: (rx, ry, rz)}`: degrees about the armature's X, Y and Z axes, applied relative to the parent and through the bone's head. For more control, a bone's value can be a dict:

- `"rot"`: the same (rx, ry, rz).
- `"axes"`: `[((x, y, z), degrees), …]`, rotations about armature-space axes in order, for turning about a part's own axes. Brows swing about the head's surface normal this way.
- `"loc"`: `(x, y, z)`, an armature-space move in studs. Gaze slides the iris across the white this way and lids slide shut this way. Roblox animations can key bone positions too.

The keys combine: the goblin shark's jaw swings open and slides forward in one pose (`{"Jaw": {"rot": …, "loc": …}}`). Since rotations are about armature axes, a part that spins on an axle gets a bone with its head at the axle's centre, and spins with a rotation about the axle's axis: the Helicoprion's saw turns in the YZ plane with `{"Saw": (degrees, 0, 0)}`.

`EXPRESSIONS` (`{base_pose, focus, camera, items: [(label, pose)]}`) renders expressions.png: face close-ups from one camera, one per emote. Rotating Root turns the whole model, which is how the views match the references while the camera stays fixed. For a model facing −Y:

- Root `rz > 0` turns the snout toward +X, which is screen right when the model faces the camera.
- Root `rx < 0` lifts the snout.
- Jaw `rx > 0` opens the mouth.
- Tail bones `rz < 0` swing the tail toward +X.
- Left pectoral `ry > 0` lowers it.

Rotations compose as X, then Y, then Z (extrinsic).

## Outputs and checks

`report.json` lists stats (class, triangles, vertices, bones, max influences, texel density in px/stud, size in studs, each extra export's triangles) and the checks: budget, Roblox's cap, influences, unweighted vertices, weight sums, root at origin with no weights, identity transforms, one material, texture size, explicit stamps landing, each extra export's budget, and the smallest stud or inlet the `STAMPS` rules can paint, which must be at least 4.5 px wide at the model's texel density (`blender_io.MIN_STUD_PX`). Studs keep one size on every model (style.md, "Scale"), so this check is what fails when a big model's map runs out of pixels. Its `fingerprint` holds short hashes of the mesh, weights, UVs, rig and colour map: the same recipe and toolkit always give the same fingerprint.

`scripts/verify_fbx.py` re-imports an exported FBX into an empty Blender and prints bones, weight groups, UVs, the embedded texture and the size. A rigid export passes with no bones. Run it after changing anything in the export:

```bash
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python .claude/skills/stud-model/scripts/verify_fbx.py -- art/models/<name>/build/<name>.fbx
```

Three plain-Python tools (no Blender needed to run them):

| Tool | What it does |
|---|---|
| `scripts/check_models.py` | Rebuilds every model with an `approved.json` (headless, no renders, into a temporary folder) and compares its fingerprint with the approved one. `OK` or `CHANGED: mesh, texture, …` per model; exit status 1 if any changed. `--approve <name> --note "<version, the user's words>"` records the current build as approved. Set `BLENDER` if Blender isn't at the default path. |
| `scripts/stamp_count.py <recipe.py>` | Per part: plates, plates with studs, studs, other stamps and mean stud alpha, from the same placement code and seed the build paints with. Use it to tune stud density before building. |
| `scripts/zoom.py <sheet.png> x0 y0 x1 y1 [--scale 3]` | Crops a region of a sheet and enlarges it with hard pixels, to judge a joint, a lid or the stamps up close. |
| `scripts/scale_sheet.py <recipe.py>` | After a build with renders: puts the model beside the lemon shark at the same scale and writes `build/scale.png`. The recipe needs a `DETAILS` entry labelled `"AT SHARK SCALE"`, posed side-on (`Root (0, 0, -90)`). Its camera distance is 13.5 to match the shark's side view, or larger for a big model, and the shark shrinks to match. |
| `scripts/lineup.py <name> <name> … [--out file.png] [--px 36]` | No build needed: runs each recipe's `build()` and draws the rest-pose meshes side by side at one scale, from the side in flat palette colours, and as side, top and front silhouettes. Use it to check that sharks sharing a tier differ by outline. Writes `art/lineup.png` by default. |
| `scripts/estimate.py <name> … [--scale S] [--tile T] [--variants V] [--texture N]` | No Blender: builds the mesh and lays out its map as the build does, and prints the triangles and smallest stud px the build will report (exactly), plus its length. The options swap the recipe's SCALE, TILE, variants or TEXTURE_SIZE before it runs, to fit a big tiled model to its budgets without editing it. |
| `scripts/stretch.py <name> …` | No Blender: for a tiled model, the worst stud stretch and the share of tiled area stretched over 1.25 times, by group (body, the strips across its centre line, jaw, fins, the rest). A plate bigger than its tile stretches the tile's studs. |
| `scripts/true_size.py --out file.png [--px 8] LABEL=name,name …` | Renders each model's HERO pose through an orthographic camera at one scale (a recipe copy in its git-ignored `build/true-size/`, three Blender runs at a time) and lays them out in one line at their true relative size, groups smallest first, with names, lengths and a 10-stud bar. `--skip-render` reuses the renders. Keep it under 8,000 px wide to send. |

## Extending studkit

- **New stamp kind:** add a branch to `paint.stamp_factor` and `paint.stamp_radius`, defaults to `STAMP_DEFAULTS`, and a row to the table above.
- **New primitive:** add it to `geo.py`. Keep `geo`, `body`, `weights` and `uvpack` free of `bpy`, so they stay plain Python.
- **Blender-side changes** (export settings, materials, renders) belong in `blender_io.py` and `render.py`.

Several sessions use studkit at once, each on its own creature, and approved models depend on it. So:

- **Add, don't change.** New behaviour goes in a new function or behind a new parameter whose default keeps today's output. Don't rename, remove or re-tune anything an existing recipe uses.
- **Run `scripts/check_models.py` after every studkit change.** Every approved model must come back `OK`. If a change should alter an approved model (a fix the user asked for), ask the user first, rebuild and resend that model's sheets, then re-approve it.
- **Re-read a shared file before editing it.** Another session may have changed it since you last read it.
