"""Bull shark: a Medium (M) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
3.09 times it (M), on shared stud tiles.

The real bull shark (Carcharhinus leucas) is the tough one: stocky and heavy,
with a short, blunt, broad snout, small eyes and a big, wide first dorsal, and
it swims up rivers into fresh water. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band):
- Signature: a tank of a shark. The heaviest body of its tier, with a blunt,
  bulldog snout and heavy brows, and a bite taken out of its big dorsal, a
  battle scar.
- Outline (v6, an exaggerated bulldozer): pushed are a massive hump of neck
  and shoulders right behind the head, the head tipped down to charge, a deep,
  chunky belly, and a fast taper to a short, thick tail stock, the back half
  drawn shorter than the real one; broad, wide-based wedge fins with straight
  edges and a big triangular dorsal. Toned down: a short, compact tail and a
  small second dorsal and anal fin. The snout stays a rounded cone.
- River colours: an olive-grey back over a white belly, and red-brown eyes.
- Eyes and brows (v7, "eyes changed per shark", user 2026-10-31): small,
  square-cornered eyes squinting under a heavy upper lid tilted into a scowl,
  tiny pupils and one glint in a warm red-brown iris with a copper ring, under
  a thick, blocky brow set low in a V. Tough, not evil, so the whites stay.
- Pattern: battle scars, paler plates of healed scratches over its head and
  front half.
- Mouth (v9): a deep mouth with realistic gums, the Jaws look: thick pink gums
  carrying short, broad, heavy triangles, two spare rows folded behind each,
  a trough of a lower jaw, fleshy corners and a ridged throat into black.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the head and snout much
  wider, a shovel seen from above, under shoulders wider and humped higher
  still; a heavy, square bulldog jaw, deep under the front of the mouth and
  nearly as wide at its tip as the lips; the mouth run back behind the eye
  with its lips parted nearly to the corner; 23 solid blades (12 over 11),
  broad as they are tall, the upper row hanging low; shorter, broader
  pectorals and a lower, wider dorsal with two bites out of its back edge;
  and old cuts built on the skin: a rake of three down the right cheek, a long
  one along the left shoulder and a nick over the snout.

Size (proposed): 22.8 studs, stubbier than before. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, scatter, sculpt, station, torn

NAME = "bull-shark"
OBJECT_NAME = "BullShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Bulldozer (tough): small, scowling eyes under a low, heavy brow, a square jaw and a set mouth "
               "with a full row of broad teeth, head down to charge")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1103  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 103  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 3.09114  # M: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "back": (112, 118, 98),      # river olive-grey
    "scar": (174, 178, 158),     # scarred hide, paler, with healed scratches
    "body": (136, 142, 122),
    "head": (136, 142, 122),
    "ledge": (100, 106, 88),
    "belly": (242, 242, 236),
    "jaw": (236, 236, 228),
    "gills": (136, 142, 122),
    "fin": (118, 124, 104),
    "fin_tip": (96, 102, 86),    # dusky fin tips
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (140, 52, 34),   # warm red-brown, a river-mud rust
    "eye_ring": (178, 84, 48),  # a lighter copper ring round the pupil: tough, but a warm, live eye
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (70, 74, 60),        # heavy brows
    "lid": (136, 142, 122),
    "lash": (56, 60, 48),
    "gum": (222, 110, 124),      # thick, wet, flesh-pink gums: the Jaws look (realistic gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
    "cut": (228, 230, 216),      # old cuts, pale on the olive: built plates (SHARK.scars), beside the scarred hide
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "gum", "gullet", "cut"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "scar", "jaw", "fin", "fin_tip"],
                  variants=2, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    # Scars: one or two long healed scratches, no studs.
    "scar": dict(chance=1.0, max=2, kinds={"slash": 1}, params={"slash": dict(length=0.46, width=0.034, depth=0.6)}),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a short, blunt, broad
# snout and a deep, heavy body.
_RAW = [
    station(-3.95, 0.36, 0.18, -0.18),  # the blunt snout: very wide, a shovel seen from above
    station(-3.84, 0.66, 0.42, -0.36),
    station(-3.66, 0.90, 0.62, -0.54),
    station(-3.42, 1.06, 0.78, -0.80),  # front of the mouth: a heavy square jaw under it
    station(-3.14, 1.16, 0.92, -0.88),
    station(-2.84, 1.22, 1.02, -0.92),
    station(-2.54, 1.26, 1.10, -0.94),
    station(-2.20, 1.28, 1.16, -0.95),  # mouth corner, back behind the eye
    station(-1.60, 1.28, 1.22, -0.96),
    station(-0.90, 1.16, 1.20, -0.94),  # deep and heavy
    station(-0.20, 1.04, 1.10, -0.84),
    station(0.50, 0.86, 0.94, -0.70),
    station(1.15, 0.64, 0.74, -0.52),
    station(1.70, 0.44, 0.55, -0.35),
    station(2.15, 0.29, 0.40, -0.22),
    station(2.50, 0.19, 0.30, -0.12),
    station(2.75, 0.13, 0.25, -0.05),
    station(2.92, 0.07, 0.22, 0.00),
    station(3.02, 0.03, 0.21, 0.02),
]
_REAL = sculpt(_RAW, [('bottom', -2.9, 0.8, 0.10), ('top', -1.5, 1.0, 0.08)])  # the v5 shape


def _shorten(y, start=0.4, k=0.86):
    """The back half drawn shorter: a stubby tail stock behind the bulk."""
    return y if y <= start else start + (y - start) * k


# The bulldozer, pushed past the real shark: a massive hump of neck and
# shoulders right behind the head, the head tipped down to charge, a deep
# chunky belly, and a fast taper to a short, thick tail stock. The rise tips the
# head down and the tail up, so the mouth, eyes, gills and camera focus points
# are lifted with it.
RISE = curve([(-3.95, -0.20), (-2.6, -0.07), (-1.7, 0.0), (0.0, 0.05), (1.5, 0.10), (2.7, 0.15)])
STATIONS = bend(sculpt([dict(s, y=_shorten(s["y"])) for s in _REAL],
                       [("top", -1.85, 1.15, 0.58), ("bottom", -0.85, 1.40, 0.16), ("width", -1.45, 1.25, 0.20),
                        ("top", 0.95, 0.85, -0.15), ("bottom", 0.85, 0.85, -0.09), ("width", 1.0, 1.0, -0.08),
                        ("top", 2.15, 0.55, 0.04), ("bottom", 2.15, 0.55, 0.03)]), RISE)
MOUTH = lift([(-3.42, -0.34), (-3.14, -0.46), (-2.84, -0.52), (-2.54, -0.50), (-2.20, -0.38), (-2.05, -0.30)], RISE)
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough under thick,
# wet, flesh-pink gums, two spare rows folded behind each front row, fleshy
# corners, and a ridged throat into black. Realistic gums because the
# bulldozer is the tier's brute, the Jaws look the user asked for ("the
# realistic gums read as more scary, menacing, or evil like jaws"). Painted
# darker the deeper it goes (DEEP_PARTS): red at the lips, then dark, then
# black, so the open mouth reads as a hole ringed by pink gums and white teeth.
# The skin walls from the palate's back edge down to the throat at each
# corner stay skin (side_walls=True): dropped, they opened a hole in the
# big bite's 3/4 view, and most of what shows of them is their outer half,
# which stays skin when they're painted.
DEEP = dict(gums="realistic", side_walls=True,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
SHARK = Shark(STATIONS, MOUTH, corner=-2.20, eye=(-3.05, 0.34 + RISE(-3.05), 0.144),
              joints=[-2.10, -0.70, 0.30] + [_shorten(y) for y in (1.10, 1.75, 2.30)], tail_end=_shorten(2.80),
              brow_half=(0.24, 0.085, 0.08), brow_lift=0.06, brow_tilt=-15.0, brow_curve=-0.04, scale=SCALE,
              tile=TILE, arch=0.30, chin=0.92, iris=0.62, pupil=0.26, iris_ring=0.60, lid_rest=(0.38, 0.12),
              lid_tilt=(20.0, 0.0), eye_aspect=1.12, eye_round=0.22, sparkle=1, gape=70, deep_mouth=DEEP,
              slot_close=0.2, hinge=(0.55, 0.5, 0.5), spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.12
GILL_YS = (-2.06, -1.93, -1.80, -1.67, -1.55)
GILLS = (-2.46, -1.15)  # 0.4 past the first and last slit, so every plate under a slit is a gill plate
# Battle scars (user, 2026-10-31: "give some sharks patterned
# bodies/fins, depends on the shark, pattern shouldnt be the same"):
# a brawler's paler plates of healed scratches, on its head and front half.
SCARS = SHARK.joints[1]  # scars ahead of this


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if GILLS[0] < y < GILLS[1] and k in (2, 3):
        return "gills"
    if (kind == "top" or k <= 3) and y < SCARS and scatter(i, j, 5) < 0.18:
        return "scar"
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _bitten(stations, k, share):
    """The dorsal's battle scar: station k's trailing edge pulled `share` of the
    way to its leading edge, a bite out of the fin's back edge."""
    return [dict(st, te=geo.lerp(st["te"], st["le"], share)) if i == k else st for i, st in enumerate(stations)]


# Broad, wide-based wedges with straight edges, not sickles (style.md,
# "Silhouettes"): the bulldozer's fins, and a short, powerful tail.
PECTORAL = curved_fin(_side(-1.98, -0.56), _side(-0.80, -0.72), (2.42, -0.84, -1.26), n=4, bow=0.03, hollow=0.02,
                      tip_chord=0.26, thick=(0.21, 0.06), arc=(0.0, 0.0, -0.04))  # left (+X): short, broad wedges
# A low, wide-based triangle with two bites out of its back edge (torn): the old _bitten pulled one station in.
DORSAL = torn(curved_fin(_top(-1.42, 0.12), _top(0.30, 0.12), (0, -0.20, BODY.top_z(-0.60) + 1.46), n=6, bow=0.03,
                         hollow=0.02, tip_chord=0.12, thick=(0.22, 0.06)), [(0.40, 0.42, 0.20), (0.72, 0.34, 0.12)])
DORSAL2 = curved_fin(_top(1.40, 0.03), _top(1.76, 0.03), (0, 1.72, BODY.top_z(1.60) + 0.30), n=3, bow=0.03,
                     hollow=0.04, tip_chord=0.06, thick=(0.10, 0.04))  # small
PELVIC = curved_fin(_side(0.80, BODY.bottom_z(0.80) + 0.10), _side(1.26, BODY.bottom_z(1.26) + 0.10),
                    (0.72, 1.26, BODY.bottom_z(1.10) - 0.30), n=3, bow=0.03, hollow=0.04, tip_chord=0.08,
                    thick=(0.11, 0.04))  # left fin (+X): a broad wedge
ANAL = curved_fin(_under(1.48, 0.03), _under(1.78, 0.03), (0, 1.76, BODY.bottom_z(1.62) - 0.22), n=3, bow=0.03,
                  hollow=0.04, tip_chord=0.05, thick=(0.08, 0.03))  # small
CAUDAL_UPPER = curved_fin(_top(2.00, 0.02), (0, 2.48, RISE(2.48) + 0.14), (0, 3.30, RISE(3.30) + 1.50), bow=0.07,
                          hollow=0.05, tip_chord=0.12, thick=(0.18, 0.05))  # short, broad and strong
CAUDAL_LOWER = curved_fin(_under(2.08, 0.02), (0, 2.48, RISE(2.48) + 0.10), (0, 2.94, RISE(2.94) - 0.98), n=4,
                          bow=0.05, hollow=0.08, tip_chord=0.10, thick=(0.16, 0.05))


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.25 * s, 0, 1), tip_s=0.75, name="pectoral",
                tile=t, cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.4 * s, 0, 1), tip_s=0.65,
                name="pelvic", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.8, name="dorsal", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL2, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal2": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal2", tile=t, cut_edges=True)
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), hint=(1, 0, 0), tip_s=0.65, name="anal", tile=t, cut_edges=True)

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.50, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # Short, broad, heavy triangles, as a real bull shark's: v9 (user,
    # 2026-10-31: "teeth shapes specifc to the shark") makes the upper row
    # wider than it's tall, a band of broad blades hanging low for the brute's
    # overbite, over a narrower, pointed lower row.
    # The lower row stands up from its lip, square to it (2026-11-01): leaning all the way out to the upper
    # lip, the side teeth lay on the gum as slanted sticks, as the megalodon's did.
    # v14: solid blades (TOOTH_STYLE form), broad as they are tall and thick at the root, fewer and bigger, the
    # biggest a little way round from the front, on a square jaw deep enough to carry them.
    T = dict(form="blade", thick=0.55, profile=[(0.0, 0.9), (0.25, 1.0), (0.75, 0.85), (1.0, 0.55)])
    SHARK.build_head(mb, part, upper=(0.30, 0.32), lower=(0.24, 0.26), bite='overbite', shrink=0.15,
                     upper_style=dict(T), lower_style=dict(T, square=True, stand=0.35))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five deep slits on a bulky neck, along the middle of the flank as
    # it rises into the hump.
    zc = [BODY.params_at(y)["zc"] for y in GILL_YS]
    SHARK.gills(mb, GILL_YS, z=zc[0], length=0.42, sizes=(0.85, 0.95, 1.0, 0.95, 0.8), lean=8, flap=0.028,
                drop=zc[0] - zc[-1])
    # Old cuts (SHARK.scars): a rake of three down the right cheek, where the hero shot looks, one long cut along
    # the left shoulder, and a nick over the snout.
    eye_z = 0.34 + RISE(-3.05)
    SHARK.scars(mb, [(-2.74, eye_z - 0.02, 0.50, 34), (-2.60, eye_z + 0.04, 0.60, 34), (-2.46, eye_z - 0.02, 0.48, 34)],
                side=-1, part="cut")
    SHARK.scars(mb, [(-1.0, 0.75, 1.0, 66), (-3.45, eye_z + 0.12, 0.34, -30)], side=1, part="cut")
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Chest"),
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def here(y, z):
    """A focus point drawn on the v5 body, moved with the bend."""
    return at(*lift((0, y, z), RISE))

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.2))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 14), "Head": (0, 0, 10)}, swing(44, True))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (6, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=here(-0.6, 0.4), camera=cam(11.0, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=here(0.0, 0.6), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=here(-3.0, 0.3), camera=cam(4.6, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=here(-3.2, 0.0), camera=cam(6.4, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=here(-2.9, 0.05),
         camera=cam(6.8, 0.6)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=here(-3.0, -0.5), camera=cam(8.2, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.79, -0.30),
         camera=cam(10.2, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.79, -0.30),
         camera=cam(10.2, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.30, -0.50),
         camera=cam(10.6, 0.15)),
    dict(label="SCARRED DORSAL", pose={"Root": (0, 0, 90)}, focus=at(*geo.lerp(DORSAL[0]["le"], DORSAL[-1]["te"], 0.5)),
         camera=cam(4.4, 0.6)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=here(-0.4, 0.3), camera=cam(7.0, 0.5)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=here(2.40, 0.35), camera=cam(6.6, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=here(0.0, 0.3), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED}
