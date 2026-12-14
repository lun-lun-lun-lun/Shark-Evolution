"""Lemon shark: the starter player shark, in the advanced stud style.

References: refs/photos/ls-01 to ls-07, photos and one illustration of real
lemon sharks (Negaprion brevirostris) from Wikimedia Commons; credits and
licences are in art/PROVENANCE.md. The first versions were matched to Hungry
Shark Evolution screenshots (now in refs/old-hse/, unused). Per D14 and the
research report they were retired on 2026-10-30, so nothing here should be
tuned to them again.

This is the pup stage (the starter) of its evolution line. It applies
reports/Shark character design appeal.md:
- Eyes with whites and a bright amber iris instead of black "doll's eyes",
  an iris that looks around, and half-eye lids that close for blinks, squints
  and winks.
- Eyes and brows (v13), the Eager Rookie's: the approved eyes made a little
  rounder (corner cut 0.52), wide open with no resting lids, bigger pupils
  (0.44) in a warm amber iris round a lighter gold ring, and one catchlight
  (sparkle 1, v14: the user took one off). Thin brows arched over them with
  their inner ends raised about 13 degrees against the eye (tilt 30, then
  turned 14 on the skin; arch 0.14), tapering toward the back.
- A smiling mouth line. At rest only four small blunt teeth show; the sharp
  rows sit on the jaw and appear when it bites.
- Posable brows on their own bones, so states (cruise, boost, bite) can change
  the face.
- A rounder body and domed head. Fins end blunt: the needle points belong to
  later stages.
- Outline (v12), an exaggerated, eager lemon shark: the big domed head and a
  deep chest up front, the back arched up behind the head so it leans forward
  into its swim, and the body rising all the way back to a slim tail stock
  that perks up. Pushed: the twin dorsals, two tall sickles, the second nearly
  as tall as the first; broad, swept sickle pectorals; a short, perky tail
  with a strong upper lobe. Toned down: small pelvic and anal fins. Everything
  ahead of the mouth's corner is v11's, as approved.
- Colours moved off the reference screenshots toward the real lemon shark: a
  light sandy yellow-brown back, a cream belly, plain fin tips and a coral-pink
  mouth. One accent (a coral saddle across the back) is the only bright hue.
- The signature, kept on every stage: twin dorsal fins of nearly equal size
  (true of real lemon sharks) plus the saddle. Raised studs on the head are a
  close-up brand mark.
- Quieter stamps, kept off the face.
- A deep mouth (v10, 2026-11-01): the head is built by studkit.shark.Shark,
  so it opens like every other tier shark's, with a trough of a lower jaw,
  fleshy corners and a ridged throat into black, and a clean mouth with no gum
  ridge, as a friendly shark's. Outside the mouth it's v9's face for face.
- v18 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks"): a light touch, since this is the
  approved reference. Its teeth are solid blades, thick at the root, a
  quarter wider and so fewer (39 where there were 53), the biggest a little
  way round from the front; the lips stay parted a little further back
  (slot_close 0.28), a slightly longer grin; and the chin is 0.08 studs deeper
  under the front of the mouth. Still small, neat teeth: the friendly rookie.
  The body, fins, eyes, brows and colours are as they were.

Axes: the shark faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
import math

from studkit import body, geo
from studkit import weights as W
from studkit.shark import (SPARKLE, Shark, belly_line, bend, brow, curve, curved_fin, fin_bone, gill_flap, lift,
                           lift_snout, mirror, sculpt)

NAME = "lemon-shark"
OBJECT_NAME = "LemonShark"
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 11

PALETTE = {
    "body": (220, 178, 100),     # light sandy yellow-brown, like a real lemon shark
    "back": (220, 178, 100),
    "head": (220, 178, 100),
    "head_top": (220, 178, 100),
    "saddle": (228, 94, 66),     # the one accent hue: coral, not a rarity colour
    "ledge": (166, 124, 64),
    "belly": (247, 237, 210),
    "jaw": (244, 232, 204),
    "crest": (247, 237, 210),
    "fin": (212, 168, 92),
    "fin_tip": (212, 168, 92),   # plain tips: the segment stays for skins to use
    "mouth": (150, 48, 64),      # a deep red inside, so an open mouth reads as a mouth, not a pink slab
    "tongue": (214, 104, 118),
    "bag": (72, 20, 32),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black (the deep mouth)
    "gum": (150, 56, 76),        # friendly pink gums behind the teeth that show at rest
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (186, 104, 36),  # bright amber: larger, brighter irises read better
    "eye_ring": (240, 182, 66),  # a lighter gold ring round the pupil: a bright, lit eye
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),   # a slightly warm catchlight (SPARKLE 1)
    "brow": (150, 110, 56),
    "lid": (220, 178, 100),      # eyelids are head-coloured skin
    "lash": (96, 66, 34),        # the dark line along a lid's closing edge
}
# Smooth, flat-colour parts: no stamps, no bevel (style.md, "Smooth parts").
PALETTE_PARTS = ["gum", "bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "gullet"]

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
# Studs carry the style and players like them (user, 2026-10-30). They're
# scattered at random across the whole model and a little see-through: most
# plates get a random patch of classic studs ("field" with "fill" and "drop"),
# and "alpha" keeps them faint, fainter still on the face, belly and jaw so the
# eyes stay the strongest spot.
# Smaller studs than v6 (0.14) fit more per plate, which the patches need.
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))  # small patches where studs must stay quiet
_SOLID = (0.55, 0.85)  # stud strength on the back, saddle, head top, flanks and fins
_FAINT = (0.30, 0.55)  # on the face, belly and jaw
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID, chance=0.40, max=1,
                 kinds={"studs": 3, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "saddle": dict(field=dict(_FIELD, chance=1.0, fill=(0.6, 1.0)), alpha=_SOLID, chance=0.30, max=1,
                   kinds={"studs": 1}, params=_QUIET),
    "head_top": dict(field=dict(_FIELD, chance=0.90), alpha=_SOLID, chance=0.20, max=1,
                     kinds={"studs": 1}, params=_QUIET, seams=(0.25, 1, 0.16)),
    "body": dict(field=dict(_FIELD, chance=0.85), alpha=_SOLID, chance=0.32, max=1,
                 kinds={"studs": 3, "x": 2, "slash": 1, "inlet": 1}, params=_QUIET, seams=(0.35, 1, 0.16)),
    # The face stays quiet: stamps compete with the eyes (report, "Readability").
    "head": dict(field=dict(_SMALL, chance=0.25), alpha=_FAINT, chance=0.06, max=1, kinds={"studs": 1, "x": 1},
                 params=_QUIET, seams=(0.25, 1, 0.16)),
    "belly": dict(field=dict(_SMALL, chance=0.45), alpha=_FAINT, chance=0.12, max=1,
                  kinds={"studs": 2, "x": 1, "inlet": 1, "zigzag": 1}, params=_QUIET,
                  checker=0.012, checker_cell=0.42, seams=(0.30, 1, 0.16)),
    "jaw": dict(field=dict(_SMALL, chance=0.25), alpha=_FAINT, chance=0.10, max=1, kinds={"x": 2, "inlet": 1},
                params=_QUIET),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID, chance=0.30, max=1,
                kinds={"studs": 2, "x": 2, "slash": 1}, params=_QUIET),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=0.75), alpha=_SOLID, chance=0.15, max=1,
                    kinds={"x": 1}, params=_QUIET),
}

# ---------------------------------------------------------------- body

UNDER_EASE, UNDER_FLAT, UNDER_SLOPE = -2.26, -1.10, 0.06


def underside(y):
    """The shark's lower edge as z at y, from the snout tip back to the chest.
    To the middle of the mouth it is one straight line, about 22 degrees, so the
    snout's underside and the lower jaw share one angle like a real shark's
    (user, 2026-10-30). Behind that it eases off evenly until it runs almost
    level into the belly. Dropping into a deep chest behind the jaw read as a
    hooked neck (user, 2026-10-30)."""
    if y <= UNDER_EASE:
        return 0.04 - 0.403 * (y + 3.82)
    t = min(y, UNDER_FLAT) - UNDER_EASE
    ease = (0.403 - UNDER_SLOPE) / (UNDER_FLAT - UNDER_EASE)
    z = 0.04 - 0.403 * (UNDER_EASE + 3.82) - 0.403 * t + 0.5 * ease * t * t
    return z - UNDER_SLOPE * max(0.0, y - UNDER_FLAT)


def _station(y, w, top, cut=None):
    """A body station whose bottom lies on the underside line."""
    bottom = underside(y)
    st = dict(y=y, w=w, h=(top - bottom) * 0.5, zc=(top + bottom) * 0.5)
    if cut is not None:
        st["cut"] = cut
    return st


# y, half width, half height, centre z, and the palate height in the mouth.
# A longer, pointed snout over a slim, recessed lower jaw; the domed head is
# still the widest part of the body. The underside line runs from the snout
# tip to the chest; ahead of the mouth the snout then rises off it (MOUTH).
# These are v11's stations; STATIONS (below) bends and sculpts them behind the
# head.
_REAL = [
    _station(-3.82, 0.07, top=0.12),  # snout tip
    _station(-3.66, 0.22, top=0.27),
    _station(-3.44, 0.42, top=0.44),
    _station(-3.18, 0.62, top=0.60),
    _station(-2.96, 0.78, top=0.72, cut=-0.07),  # front of the mouth
    _station(-2.62, 0.98, top=0.88, cut=-0.15),
    _station(-2.26, 1.12, top=0.98, cut=-0.20),
    _station(-1.96, 1.18, top=1.03, cut=-0.14),  # mouth corner, turned up: a smile
    _station(-1.68, 1.19, top=1.02),
    _station(-1.10, 1.12, top=0.95),
    dict(y=-0.46, w=1.02, h=0.88, zc=0.00),
    dict(y=0.16, w=0.88, h=0.77, zc=0.02),
    dict(y=0.72, w=0.71, h=0.64, zc=0.04),
    dict(y=1.25, w=0.54, h=0.51, zc=0.06),
    dict(y=1.72, w=0.39, h=0.39, zc=0.08),
    dict(y=2.15, w=0.27, h=0.29, zc=0.10),
    dict(y=2.52, w=0.19, h=0.22, zc=0.11),
    dict(y=2.85, w=0.15, h=0.18, zc=0.12),
    # The body runs on into the tail fork and tapers out between the lobes, so
    # there is no flat end cap with a gap behind it.
    dict(y=3.02, w=0.11, h=0.14, zc=0.12),
    dict(y=3.12, w=0.06, h=0.08, zc=0.12),
]
HEAD_END = -1.75  # body faces in front of this are "head": fewer stamps
SADDLE = (-1.05, -0.55)  # y range of the accent saddle: one band of plates under the first dorsal

# The mouth line, where the palate meets the jaw: (y, z). It dips in the middle
# and rises at the corner, so the shark smiles.
MOUTH = [(-2.96, -0.07), (-2.62, -0.15), (-2.26, -0.20), (-1.96, -0.14), (-1.80, -0.10)]
# The snout rises off the upper lip to a round nose, so the front of the mouth
# shows under it (user, 2026-10-31: "the noses look flattened down instead of
# rounded like a sharks"; studkit.shark.lift_snout).
_REAL = lift_snout(_REAL, MOUTH[0][0], MOUTH[0][1], 0.35 * (MOUTH[0][1] - underside(MOUTH[0][0])))
# The colour line waves along the body instead of running straight (user,
# 2026-10-31: "Make the colour and white border not just a straight line";
# studkit.shark.belly_line, with the joints below). Its wave is seeded by v11's
# stations, so it runs over the approved face exactly as before.
_LINE = belly_line(_REAL, -1.96, [-1.68, -0.30, 0.42, 1.02, 1.55, 2.15], 2.85)
# The Eager Rookie's build, pushed past the real shark (user, 2026-10-31: "Try
# to have every sharks' shape be an exaggerated stylized version of the real
# shark and their personality"): the back arches up behind the big head over a
# deep chest, so the shark leans forward into its swim, and the centreline
# rises all the way back until the slim tail stock perks up into the tail.
# Nothing moves ahead of the station behind the mouth's corner (-1.68), so the
# approved face, mouth and jaws stay as they were.
HEAD_BACK = -1.68
RISE = curve([(HEAD_BACK, 0.0), (-0.5, 0.08), (0.8, 0.16), (2.0, 0.30), (3.12, 0.55)])
# v18: a little more chin under the front of the mouth (the one thing that moves
# ahead of the corner: the bump ends at -1.95), so the resting slot has room for
# solid teeth.
CHIN = ("bottom", -2.70, 0.75, 0.08)
STATIONS = bend(sculpt(_REAL, [("top", -0.6, 1.05, 0.22), ("bottom", -0.3, 1.0, 0.09),
                               ("top", 2.0, 1.0, -0.05), ("bottom", 2.0, 1.0, -0.05), CHIN]), RISE)
STATIONS = [dict(st, line=_LINE(st["y"])) for st in STATIONS]


def _profile(st):
    return body.round_profile(st["w"], st["h"], st["zc"], line=st.get("line", -0.20))


BODY = body.Body(STATIONS, _profile)
_V11 = body.Body(_REAL, _profile)


def _dz(y):
    """How far the body's centre moved at y from v11's: hand-placed parts (gills,
    bones, camera focus points) move with it (studkit.shark.lift)."""
    return BODY.params_at(y)["zc"] - _V11.params_at(y)["zc"]
# The jaw narrows toward its tip, so it's slim at the front, not a block.
JAW_TAPER = {-2.96: 0.60, -2.62: 0.82, -2.26: 0.94, -1.96: 1.0, -1.68: 1.0}
# How far the mouth's cut arches down toward the lips at the front
# (studkit.shark.arch_cut): a flat cut made a square mouth (user, 2026-10-31:
# "fix the square mouths").
MOUTH_ARCH = 0.4
JOINTS = [-1.68, -0.30, 0.42, 1.02, 1.55, 2.15]

EYE_Y, EYE_Z, EYE_SIZE = -2.62, 0.30, 0.23


def _mx(p, side):
    return (p[0] * side, p[1], p[2])


def jaw_taper(y):
    keys = sorted(JAW_TAPER)
    if y <= keys[0]:
        return JAW_TAPER[keys[0]]
    for a, b in zip(keys, keys[1:]):
        if a <= y <= b:
            return JAW_TAPER[a] + (JAW_TAPER[b] - JAW_TAPER[a]) * (y - a) / (b - a)
    return JAW_TAPER[keys[-1]]


# The head is built by studkit.shark.Shark on these stations (v10, 2026-11-01),
# so its mouth is a deep one, as every other tier shark's: a trough of a lower
# jaw, fleshy corners and a ridged throat into black (style.md, "Mouths have
# depth"; user, 2026-10-31: "Currently a lot of them look like they just have
# flaps especially for the lower jaw on big bites"). The eager rookie is a
# friendly shark, so its mouth is clean, with no gum ridge and no spare rows
# ("doesnt need to have gums or thick gums for all sharks"), as the blue
# shark's; its throat runs into black and its tongue is the mouth's red. The
# jaws pivot a mouth's length behind the corner (DEEP_HINGE), so the head and
# throat bend with them. Outside the mouth the face is v9's face for face: the
# stations already carry the lifted snout and the colour line (snout_lift=0,
# belly=0), and the jaw keeps the lemon's own taper. The skin walls from the
# palate's back edge down to the throat at each corner showed as cream slivers
# in the open mouth in big bites, and dropped they left holes beside the jaw at
# rest: side_walls paints each wall's inner half, which shows only inside the
# open mouth, as the throat, and its outer half stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
SHARK = Shark(STATIONS, MOUTH, corner=-1.96, eye=(EYE_Y, EYE_Z, EYE_SIZE), joints=JOINTS, tail_end=2.85,
              snout_lift=0, belly=0, arch=MOUTH_ARCH, chin=0.6, gape=65, deep_mouth=DEEP,
              spine_blend="smooth", slot_close=0.28)  # v18: lips parted a little further back, a longer grin
SHARK.jaw_taper = jaw_taper  # the lemon's own taper (JAW_TAPER), not Shark's chin curve


def _part(kind, k, y, i, j):
    """The body's faces, named as v9's were (Shark names the palate and the mouth)."""
    if kind == "cap":
        return "head" if i == 0 else "body"
    p = "belly" if kind == "bottom" else "body" if kind == "top" else body.ROUND_SEGMENT_PARTS[k]
    upper = kind == "top" or (kind == "side" and k <= 1)  # the back, seen from above and behind
    if p == "body" and y < HEAD_END:
        return "head_top" if upper else "head"
    if p == "body" and SADDLE[0] < y < SADDLE[1] and (kind == "top" or k <= 2):
        return "saddle"
    if p == "body" and upper:
        return "back"
    return p


UP = (0.0, 0.0, 1.0)
FWD = (0.0, -1.0, 0.0)
EYE_DEPTH = 0.10  # how far the white stands out from the eye's base centre
EYE_FRONT = geo.eye_front(EYE_DEPTH)  # the eye's outermost surface, the `front` geo.eye returns
EYE_PIVOT = 0.35  # the eye bone's head, this far behind the eye's front
LID_PARK = 0.42  # lids wait this far behind the eye's front, hidden inside the head
EYE_LOOK = (0.0, 0.02)  # resting gaze: a touch up, as a fraction of the eye
# The Eager Rookie's eyes (user, 2026-10-31: "I wanna see the eyes changed per
# shark the same way the bodies were just now"): the approved face's eyes, a
# little rounder and brighter. Round, wide open and lid-free, with bigger pupils
# in a two-tone iris (warm amber round a lighter gold ring) and one catchlight;
# sporty, not babyish, so no droop. The same options as
# studkit.shark.Shark (eye_round, eye_aspect, eye_slant, iris_ring, sparkle).
EYE_ROUND = 0.52  # corner cut: rounder than the old 0.42
EYE_ASPECT = 1.0
EYE_SLANT = 0.0
IRIS = 0.64  # iris half-size as a fraction of the eye
PUPIL = 0.44
IRIS_RING = 0.86  # the gold ring, as a share of the iris
SPARKLE_LEVEL = 1  # studkit.shark.SPARKLE: one glint (user, 2026-10-31: "take one sparkle off the lemon")
# Gaze slides the iris flat across the white instead of turning it, so the flat
# plates never tip into the white (the clipping the user saw, 2026-10-30). This
# is how far it can slide from rest and still leave a sliver of white showing.
GAZE_MAX = EYE_SIZE * (min(1.0, EYE_ASPECT) - IRIS - abs(EYE_LOOK[1])) - 0.02


def eye_frame(side):
    """Where each eye sits and which way it faces: forward of the usual shark
    eye and turned toward the front, so both eyes show from the front.
    Returns (base, u, v, out): the eye's base centre and its axes."""
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    # The head narrows to the snout, so its surface already faces partly
    # forward; turn the eye a little further forward and up from there.
    out = geo.norm(geo.add(n, (0.0, -0.10, 0.09)))
    v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
    return geo.sub(p, geo.mul(out, 0.05)), geo.cross(v, out), v, out


BROW_HALF = (0.22, 0.03, 0.06)  # half length, height and thickness, studs: a thin stroke
# How far the brow's back face sits inside the head at its centre: the head
# curves away under its ends, and this keeps them from floating.
BROW_SINK = 0.05
BROW_LIFT = 0.08  # how far above the eye's top the brow's line runs
# Thin, eager brows arched over the eyes with their inner (front) ends raised,
# tapering toward the back (studkit.shark.brow: built in segments that hug the head).
# BROW_TILT turns the brow before it's laid on the head, and the head slopes down
# toward the snout under it, so a tilt of 30 only levels it against the eye (at 10
# it slanted down to the front, a little stern). BROW_TURN then turns it on the
# skin, as studkit.shark.Shark's brow_turn does: 14 raises the inner end about 13
# degrees against the eye.
BROW_TILT = 30.0
BROW_TURN = 14.0
BROW_CURVE = 0.14
BROW_END = 0.0
BROW_TAPER = 0.7


def brow_frame(side):
    """The brow's centre, the head's normal there, and the brow's direction.
    The brow lies flat on the head along its whole length (body.surface_frame
    follows the taper), standing BROW_HALF[2] * 2 - BROW_SINK proud of it."""
    p, n = BODY.surface_frame(EYE_Y + 0.02, EYE_Z + EYE_SIZE + BROW_LIFT, side=side)
    tilt = math.radians(BROW_TILT)  # front (inner) end raised: friendly and eager
    d = (0.0, -math.cos(tilt), math.sin(tilt))
    d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
    up = geo.norm(geo.cross(n, d))  # then turned on the skin, front end up (BROW_TURN)
    if up[2] < 0:
        up = geo.mul(up, -1.0)
    a = math.radians(BROW_TURN)
    d = geo.norm(geo.add(geo.mul(d, math.cos(a)), geo.mul(up, math.sin(a))))
    return geo.add(p, geo.mul(n, BROW_HALF[2] - BROW_SINK)), n, d


def _eyes(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        base, u, v, out = eye_frame(s)
        fx, fy = geo.dot(FWD, u), geo.dot(FWD, v)
        fsign = 1.0 if fx >= 0 else -1.0
        # The white stays on the head; iris, gold ring, pupil and catchlights
        # ride the eye bone so the shark can look around. The catchlights and
        # any slant mirror by side, as studkit.shark.Shark.build_eyes does.
        frame = geo.eye(mb, base, out, UP, EYE_SIZE, SHARK.jaw_mix({"Head": 1.0}, base),
                        moving_weights={"Eye" + L: 1.0}, iris=IRIS, pupil=PUPIL, look=EYE_LOOK,
                        highlights=tuple((x * fsign, y, h) for x, y, h in SPARKLE[SPARKLE_LEVEL]),
                        base_depth=EYE_DEPTH, chamfer=EYE_ROUND, aspect=EYE_ASPECT, slant=-EYE_SLANT * fsign,
                        ring=(IRIS_RING, "eye_ring"))
        # Lids are halves of the eye block itself (geo.eyelid): hidden in the
        # head, they slide straight out so that half of the eye turns to skin.
        # Upper alone is an angry or sleepy squint, lower alone a happy squint,
        # both a blink. They take the eye's rounder outline.
        for upper in (True, False):
            name = ("LidUpper" if upper else "LidLower") + L
            geo.eyelid(mb, base, frame, EYE_SIZE, {name: 1.0}, upper=upper, park=LID_PARK, chamfer=EYE_ROUND)
        c, n, d = brow_frame(s)
        brow(mb, c, n, d, BROW_HALF, {"Brow" + L: 1.0}, curve=BROW_CURVE, end=BROW_END, taper=BROW_TAPER,
             sink=BROW_SINK, surface=lambda q, s=s: BODY.surface_frame(q[1], q[2], side=s))


def _crest(mb):
    """The signature mark: four raised classic studs on top of the head. It
    stays on every evolution stage (style.md, "Signature")."""
    for dx in (-0.12, 0.12):
        for dy in (-0.12, 0.12):
            y = -2.38 + dy
            c = (dx, y, BODY.top_z(y) - 0.02)
            base = geo.rounded_square(c, (1, 0, 0), (0, 1, 0), 0.075, 0.03)
            geo.prism(mb, base, (0, 0, 0.08), SHARK.jaw_mix({"Head": 1.0}, c), "crest", name="crest")


# ---------------------------------------------------------------- fins

def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin: fins root on the
    body wherever its shape puts it."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _low(y, up):
    """A height `up` above the body's underside at y."""
    return BODY.bottom_z(y) + up


# The fins, pushed and toned down by role (user, 2026-10-31: "the fins shape is
# differently exaggerated or lessed or curved or positioned between all sharks
# too"; studkit.shark.curved_fin). The twin dorsals are the signature: two tall
# sickles, the second nearly as tall as the first. The pectorals are broad
# sickles swept back, and the tail short and perky with a strong upper lobe;
# the pelvic and anal fins stay small.
PECTORAL = curved_fin(_side(-1.42, _low(-1.42, 0.42)), _side(-0.58, _low(-0.58, 0.40)), (2.20, 0.02, -0.98),
                      bow=0.10, hollow=0.18, tip_chord=0.10, thick=(0.20, 0.06),
                      arc=(0.0, 0.0, -0.06))  # left fin (+X); the right one is mirrored
DORSAL = curved_fin(_top(-0.92), _top(0.28), (0, 0.64, BODY.top_z(0.0) + 1.42), bow=0.06, hollow=0.24,
                    tip_chord=0.08, thick=(0.22, 0.06))
DORSAL2 = curved_fin(_top(1.12, 0.05), _top(1.86, 0.05), (0, 2.20, BODY.top_z(1.5) + 1.26), bow=0.06,
                     hollow=0.24, tip_chord=0.07, thick=(0.18, 0.05))  # nearly as tall: the signature
PELVIC = curved_fin(_side(0.52, _low(0.52, 0.10)), _side(0.88, _low(0.88, 0.10)), (0.80, 1.00, _low(0.88, -0.24)),
                    n=3, bow=0.05, hollow=0.12, tip_chord=0.05, thick=(0.10, 0.04))  # left fin (+X)
ANAL = curved_fin(_under(1.58, 0.03), _under(1.94, 0.03), (0, 1.98, _low(1.9, -0.24)), n=3, bow=0.05, hollow=0.12,
                  tip_chord=0.04, thick=(0.09, 0.04))
# Roots sit inside the tapering tail and overlap its end, so the fork shows no
# notch; tips end blunt, not pointed.
CAUDAL_UPPER = curved_fin(_top(2.58, 0.03), (0, 3.08, BODY.params_at(3.08)["zc"]),
                          (0, 3.92, BODY.params_at(3.08)["zc"] + 1.66), bow=0.08, hollow=0.16, tip_chord=0.12,
                          thick=(0.15, 0.05))
CAUDAL_LOWER = curved_fin(_under(2.80, 0.02), (0, 3.10, BODY.params_at(3.10)["zc"]),
                          (0, 3.44, BODY.params_at(3.10)["zc"] - 0.86), n=4, bow=0.06, hollow=0.14, tip_chord=0.08,
                          thick=(0.13, 0.05))


def _fins(mb):
    for s in (1, -1):
        st = [dict(d, le=_mx(d["le"], s), te=_mx(d["te"], s)) for d in PECTORAL]
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            t = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - t), ({b: 1.0}, t))

        geo.fin(mb, st, pec, hint=(0.25 * s, 0, 1), tip_s=0.75, name="pectoral")
        st = [dict(d, le=_mx(d["le"], s), te=_mx(d["te"], s)) for d in PELVIC]
        geo.fin(mb, st, lambda p, sp: SHARK.weights(p), hint=(0.4 * s, 0, 1), tip_s=0.65, name="pelvic")

    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal")
    geo.fin(mb, DORSAL2, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal2": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal2")
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), hint=(1, 0, 0), tip_s=0.65, name="anal")

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal")
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.50, root_cap=True, name="caudal")


def _stamps(mb):
    # Five inset gill slits per side, leaning back a little (real sharks have
    # five; the refs draw three lines).
    for s in (1, -1):
        for k, y in enumerate((-1.58, -1.47, -1.36, -1.25, -1.16)):
            p, n = BODY.surface_frame(y, _dz(y), side=s)
            size = 0.32 * (0.85, 0.95, 1.0, 0.95, 0.8)[k]
            mb.stamp("gill", p, n, length=size, width=0.04, depth=0.32, align="up", angle=-8 * s)
            # A raised skin flap along each slit, so the gills read in relief (user,
            # 2026-10-31: "Add a bit more detail to the gills on the sharks, specified
            # to each shark type"): five medium slits, a requiem shark's.
            gill_flap(mb, p, n, size, 0.04, 8.0, s, 0.02, SHARK.weights(p), "body")


def build(mb):
    # Bigger, pointed teeth that show (user, 2026-10-31: "Make the teeth bigger
    # and scarier and more visible on the sharks"): an overbite, the upper row
    # hanging in the resting slot over the lower one, as v9's.
    # v18: solid blades, thick at the root, a little bigger and fewer, the biggest a little way round from the
    # front; still small and neat, the friendly rookie's.
    T = dict(form="blade", thick=0.5, profile=[(0.0, 0.9), (0.2, 1.0), (0.75, 0.85), (1.0, 0.55)])
    SHARK.build_head(mb, _part, upper=(0.15, 0.19), lower=(0.15, 0.21), bite="overbite", shrink=0.2,
                     upper_style=T, lower_style=T)
    _eyes(mb)
    _crest(mb)
    _fins(mb)
    _stamps(mb)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig


def _eye_bones(side):
    """EyeL/R slides the iris, pupil and catchlight across the white (look()).
    LidUpper/Lower start hidden inside the head and slide out over the eye
    (lids()). Both move with "loc" in a pose, never rotate."""
    L = "L" if side > 0 else "R"
    base, _u, v, out = eye_frame(side)
    pivot = geo.add(base, geo.mul(out, EYE_FRONT - EYE_PIVOT))
    bones = [dict(name="Eye" + L, head=pivot, tail=geo.add(pivot, geo.mul(out, 0.25)), parent="UpperJaw")]
    for upper in (True, False):
        c = geo.add(base, geo.mul(out, EYE_FRONT - LID_PARK))  # parked middle of the closing edge
        tip = geo.add(c, geo.mul(v, 0.15 if upper else -0.15))
        bones.append(dict(name=("LidUpper" if upper else "LidLower") + L, head=c, tail=tip, parent="UpperJaw"))
    # The tier sharks' resting lids ride on LidRestL/R; the lemon shark has none,
    # but keeps the bone so one set of animations drives every shark.
    c = geo.add(base, geo.mul(out, EYE_FRONT))
    bones.append(dict(name="LidRest" + L, head=c, tail=geo.add(c, geo.mul(v, 0.12)), parent="UpperJaw"))
    return bones


def _mouth_bones():
    """Two bones at each mouth corner, the upper lip's on UpperJaw and the lower
    lip's on Jaw, so the corners part as the mouth opens: smile() lifts both, a
    negative smile drops them (studkit.shark.corner_mix)."""
    x_e, y, z_e = SHARK.corner_point()
    return [dict(name="Mouth" + lip + ("L" if s > 0 else "R"), head=(s * x_e, y, z_e), tail=(s * x_e, y + 0.15, z_e),
                 parent=parent) for s in (1, -1) for lip, parent in (("Upper", "UpperJaw"), ("Lower", "Jaw"))]


def _brow_bone(side):
    c, _n, d = brow_frame(side)
    return dict(name="Brow" + ("L" if side > 0 else "R"), head=c, tail=geo.add(c, geo.mul(d, 0.2)),
                parent="UpperJaw")


BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.6, 0)),
    lift(dict(name="Chest", head=(0, -0.30, 0), tail=(0, -1.68, 0.04), parent="Root"), _dz),
    dict(name="Head", head=(0, -1.68, 0.04), tail=(0, -3.78, 0.10), parent="Chest"),
    # The jaws pivot a mouth's length behind its corner, the lower one down in
    # the throat and the upper one up in the head (Shark.jaw_hinges, chomp()).
    dict(name="Jaw", head=(0, *SHARK.hinges[1]), tail=(0, -2.96, -0.07), parent="Head"),
    dict(name="UpperJaw", head=(0, *SHARK.hinges[0]), tail=(0, -2.96, 0.08), parent="Head"),
    _brow_bone(1),
    _brow_bone(-1),
    *_eye_bones(1),
    *_eye_bones(-1),
    *_mouth_bones(),
    # The spine follows the bent body; the fin bones run along their fins
    # (studkit.shark.fin_bone).
    *lift([
        dict(name="Spine1", head=(0, -0.30, 0), tail=(0, 0.42, 0.03), parent="Root"),
        dict(name="Spine2", head=(0, 0.42, 0.03), tail=(0, 1.02, 0.05), parent="Spine1"),
        dict(name="Spine3", head=(0, 1.02, 0.05), tail=(0, 1.55, 0.07), parent="Spine2"),
        dict(name="Spine4", head=(0, 1.55, 0.07), tail=(0, 2.15, 0.10), parent="Spine3"),
        dict(name="Tail", head=(0, 2.15, 0.10), tail=(0, 2.85, 0.12), parent="Spine4"),
    ], _dz),
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine1"),
    fin_bone("Dorsal2", DORSAL2, "Spine3"),
]

# ---------------------------------------------------------------- poses
# Rotations are (rx, ry, rz) degrees about the armature axes, relative to the
# parent. Root rz > 0 turns the snout toward +X (screen right when it faces the
# camera); Root rx < 0 lifts the snout; Jaw rx > 0 opens the mouth; tail bones
# rz < 0 swing the tail toward +X; left pectoral ry > 0 lowers it. Brows, gaze
# and lids have helpers below: brows(), look() and lids().

TAIL_BONES = ("Spine1", "Spine2", "Spine3", "Spine4", "Tail")
GAPE = 65  # how wide it opens to bite


def swing(total, toward_left=True):
    """Spread a tail swing over the spine, more toward the tail."""
    share = (0.10, 0.18, 0.24, 0.26, 0.22)
    sign = -1.0 if toward_left else 1.0
    return {b: (0.0, 0.0, sign * total * f) for b, f in zip(TAIL_BONES, share)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def fins_down(deg):
    return {"PectoralL": (0, deg, 0), "PectoralR": (0, -deg, 0)}


def brows(deg):
    """Swing both brows about their centre in the plane of the head's surface:
    deg > 0 drops the front (inner) end into an angry V, deg < 0 raises it
    (friendlier). Turning them about the armature's X axis instead would tip
    one end into the head."""
    pose = {}
    for s in (1, -1):
        _c, n, d = brow_frame(s)
        sign = -1.0 if geo.cross(n, d)[2] > 0 else 1.0  # +angle about n turns d toward n x d
        pose["Brow" + ("L" if s > 0 else "R")] = {"axes": [(n, sign * deg)]}
    return pose


ANGRY = brows(22)
HAPPY = brows(-12)


def look(ahead=0.0, up=0.0):
    """Gaze as a fraction of the room the iris has: ahead > 0 looks toward the
    snout, up > 0 looks up, 1 is as far as it goes. The iris slides flat
    across the white and is clamped so it never leaves it."""
    pose = {}
    length = math.hypot(ahead, up)
    if length > 1.0:
        ahead, up = ahead / length, up / length
    for s in (1, -1):
        _b, u, v, _out = eye_frame(s)
        toward_snout = 1.0 if geo.dot(FWD, u) > 0 else -1.0
        offset = geo.add(geo.mul(u, ahead * toward_snout * GAZE_MAX), geo.mul(v, up * GAZE_MAX))
        pose["Eye" + ("L" if s > 0 else "R")] = {"loc": offset}
    return pose


def smile(k=1.0, sides="LR"):
    """Mouth corners up and back (k > 0) or down (k < 0); one side is a smirk."""
    d = k * 0.26 * (SHARK.corner - SHARK.front)
    return {"Mouth" + lip + L: {"loc": (0.0, 0.3 * abs(d), d)} for L in sides for lip in ("Upper", "Lower")}


def chomp(deg=None, share=0.35):
    """A big bite: the mouth open `deg` degrees in all, `share` of it the upper
    jaw swinging up (UpperJaw rx < 0) and the rest the lower jaw dropping
    (studkit.shark.Shark.chomp): by default a third more than GAPE, at most 100,
    times DEEP_CHOMP, since the jaws swing from a mouth's length back."""
    return SHARK.chomp(deg, share)


def lids(upper=False, lower=False, sides="LR"):
    """Close lids over their half of each eye. A lid is either hidden or
    closed: a half-closed flat lid would stick out above the eye. Upper alone
    is an angry or sleepy squint, lower alone a happy squint, both a blink."""
    pose = {}
    for L in sides:
        _b, _u, _v, out = eye_frame(1 if L == "L" else -1)
        for closed, name in ((upper, "LidUpper"), (lower, "LidLower")):
            if closed:
                pose[name + L] = {"loc": geo.mul(out, LID_PARK)}
    return pose

CAMERA = dict(distance=20.0, height=1.0, target=(0, 0, 0.15), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=14.0, height=0.8, target=(0, 0, 0.15))
REF_CROP = None  # the photos are framed differently, so crops are per view

# Real lemon sharks (refs/photos, credits in art/PROVENANCE.md). Each view poses
# the model and moves the camera to roughly match its photo. These are for
# anatomy (snout, eye, gills, twin dorsals, fin shapes), not for copying a look:
# the model stays stylised.
VIEWS = [
    # 1: U.S. Fish and Wildlife Service side profile (Duane Raver)
    dict(ref="photos/ls-01.png", pose=pose({"Root": (0, 0, -90)}),
         camera=dict(distance=13.5, height=0.3)),
    # 2: swimming right, turned a little toward the camera, seen slightly from below
    dict(ref="photos/ls-02.jpg", pose=pose({"Root": (0, 0, 72), "Jaw": (6, 0, 0)}, swing(10, False)),
         camera=dict(distance=15.0, height=-1.0)),
    # 3: three-quarter front from below, snout left
    dict(ref="photos/ls-03.jpg", pose=pose({"Root": (0, 0, -48), "Jaw": (8, 0, 0)}, fins_down(8)),
         camera=dict(distance=13.0, height=-3.0)),
    # 4: the same photo cropped to the head, for the face
    dict(ref="photos/ls-04.jpg", crop=(0.10, 0.28, 0.50, 0.62), pose=pose({"Root": (0, 0, -48), "Jaw": (8, 0, 0)}),
         focus=(0, -2.5, 0.0), camera=dict(distance=6.5, height=-1.4)),
    # 5: from above, snout right, body curved
    dict(ref="photos/ls-05.jpg", pose=pose({"Root": (0, 0, 90)}, swing(40, True)),
         camera=dict(distance=0.6, height=17.0)),
    # 6: resting over sand, snout left, seen slightly from above
    dict(ref="photos/ls-06.jpg", pose=pose({"Root": (0, 0, -78)}, fins_down(10)),
         camera=dict(distance=15.0, height=3.0)),
    # 7: cruising over sand, snout left
    dict(ref="photos/ls-07.jpg", pose=pose({"Root": (0, 0, -86)}, swing(8, False)),
         camera=dict(distance=17.0, height=1.5)),
]

POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 14), "Head": (0, 0, 10)}, swing(44, True))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)},
                   {b: (f * 40, 0, 0) for b, f in zip(TAIL_BONES, (0.10, 0.18, 0.24, 0.26, 0.22))})),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]

# Readability: a 3/4 hero shot, its silhouette, the side silhouette (VIEWS index
# SIDE_VIEW) and the hero shown at phone-screen sizes.
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=lift((0, -0.4, 0.2), _dz), camera=dict(distance=11.0, height=0.6), phone_px=(96, 48))
SIDE_VIEW = 1
# The gameplay camera follows behind the player's own shark: the signature
# (twin dorsals and saddle) has to read from here.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=lift((0, 0.2, 0.4), _dz),
              camera=dict(distance=10.0, height=3.2))

# Close-ups for judging the stud detail; focus is a rest-pose point on the model.
EXPRESSIONS = dict(
    base_pose={"Root": (-4, 0, 22)}, focus=(0, -2.55, 0.25), camera=dict(distance=4.4, height=0.4),
    items=[
        ("NEUTRAL", {}),
        ("LOOK AHEAD", look(ahead=1.0)),
        ("LOOK UP", look(up=1.0)),
        ("BLINK", lids(upper=True, lower=True)),
        ("HAPPY", pose(lids(lower=True), HAPPY, smile(0.8), {"Jaw": (8, 0, 0)})),
        ("ANGRY", pose(lids(upper=True), ANGRY, smile(-0.6), {"Jaw": (14, 0, 0)})),
        ("SLEEPY", pose(lids(upper=True), brows(6), look(up=-0.7))),
        ("SURPRISED", pose(brows(-22), {"Jaw": (24, 0, 0)}, look(up=0.3))),
        ("WINK", pose(lids(upper=True, lower=True, sides="R"), HAPPY, smile(0.6), {"Jaw": (6, 0, 0)})),  # R faces us
        ("SMILE", pose(HAPPY, smile(1.0))),
        ("FROWN", pose(brows(8), smile(-1.0))),
        ("SMIRK", pose(brows(-8), smile(1.0, sides="R"), look(ahead=0.6))),
    ],
)

DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=(0, -2.6, 0.2),
         camera=dict(distance=5.2, height=0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=(0, -2.3, 0.2),
         camera=dict(distance=6.2, height=0.6)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed so the
    # whole open head shows.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, chomp(), ANGRY), focus=(0, -2.21, 0.05),
         camera=dict(distance=9.5, height=0.2)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, chomp(), ANGRY), focus=(0, -2.21, 0.05),
         camera=dict(distance=9.5, height=0.4)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, chomp(), ANGRY), focus=(0, -1.9, -0.15),
         camera=dict(distance=9.5, height=0.15)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=lift((0, -0.9, 0.1), _dz),
         camera=dict(distance=5.8, height=0.5)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=lift((0, 2.4, 0.4), _dz),
         camera=dict(distance=7.0, height=0.8)),
    dict(label="TAIL JOINT", pose={"Root": (0, 0, 70)}, focus=lift((0, 2.95, 0.1), _dz),
         camera=dict(distance=3.2, height=0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
