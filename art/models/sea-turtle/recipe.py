"""Sea turtle: "The Chill Drifter", prey from M that glides through the shallows without a care.

Built overnight from the user's list (2026-10-31), from what a green sea turtle looks like rather than a
photo. A laid-back, sleepy-happy old soul: heavy-lidded smiling eyes, a gentle beak smile, the head lifted
a little as it drifts, long front flippers held out like a glider's wings.

- Signature: a high domed shell of raised scute plates with grooved borders (the green turtle's 5 vertebral
  and 4 pairs of costal scutes, a ring of marginals round the rim), pushed higher and rounder than the
  real one's; and long paddle front flippers, pushed longer, over small rear ones.
- Colours from the green turtle: olive and amber scutes with dark mottling (the mottling is the studs
  themselves, a stud field in its own colour), dark grooves between them, a pale cream-yellow plastron,
  and cream skin scales outlined dark on the head and flippers (each scale is a plate, and the plates'
  baked contact shade draws the dark outlines: SHADE contact 0.35).
- Face: big soft eyes, warm brown with two glints, half closed by heavy upper lids and
  raised lower lids, so they smile; level, kindly brows; a small horn beak with an upturned smile line.
- Surfaces (MATERIALS): shell on the scutes, marginals and beak, wet skin on the head and flippers, matte
  on the plastron, gloss on the eyes.

Rig: Root, Body, Head, FlipperL/FlipperL2, FlipperR/FlipperR2 (the front flippers bend in the middle for a
flying stroke), RearL, RearR. No jaw: its smile is closed, and it never needs to bite.

Size (brief, 2026-10-31): a 5-stud shell and 6 studs across the front flippers' tips. A prop: 1,500
triangles and a 256 map, with the shell's big plates on shared stud tiles (1.2 studs, 2 variants) so the
head's and flippers' small scale plates keep their own islands and outlines. Tints recolour the shell, so
the golden prey is a gold-shelled turtle with cream skin. Axes: it faces -Y, +Z is up, its left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import body, geo  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import brow as shaped_brow, curve, station  # noqa: E402
import sea_life as SL  # noqa: E402

NAME = "sea-turtle"
OBJECT_NAME = "SeaTurtle"
PERSONALITY = ("The Chill Drifter (chill): laid-back and sleepy-happy, heavy-lidded smiling eyes, a gentle beak "
               "smile, head lifted as it drifts on long glider flippers")
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 307
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.2
# Only the scutes' two colours are tiled (the marginals share them); the plastron is flat, matte and seldom seen.
STUD_TILES = dict(size=TILE, parts=["scute", "scute_warm"], variants=2, seed=SEED, ngons=True)

PALETTE = {
    "scute": (146, 128, 66),      # olive-amber
    "scute_warm": (178, 132, 60), # amber
    "scute_side": (96, 76, 40),   # the scutes' raised edges
    "groove": (50, 40, 26),       # the dark grooves between scutes
    "plastron": (238, 222, 160),  # pale cream-yellow belly shell
    "skin": (232, 218, 176),      # cream scales, outlined dark by the baked contact shade
    "skin_dark": (150, 124, 82),  # the darker scales on the crown and the flippers' leading edges
    "beak": (176, 150, 100),      # horn: a pale beak round the mouth, not a dark nose
    "mouth_line": (60, 40, 30),
    "eye_white": (250, 248, 240),
    "eye_iris": (132, 82, 40),    # warm brown
    "eye_pupil": (24, 16, 12),
    "eye_hi": (255, 255, 250),
    "lid": (214, 198, 152),
    "lash": (70, 52, 36),
    "brow": (124, 104, 64),
    "claw": (220, 204, 160),
}
PALETTE_PARTS = ["plastron", "scute_side", "groove", "mouth_line", "eye_white", "eye_iris", "eye_pupil", "eye_hi",
                 "lid", "lash", "brow", "claw", "beak"]

MATERIALS = {
    "scute": "shell", "scute_warm": "shell", "scute_side": "shell", "groove": "shell",
    "beak": "shell", "claw": "shell", "plastron": "matte",
    "skin": "wet", "skin_dark": "wet", "lid": "wet", "brow": "wet", "mouth_line": "wet",
    "eye_white": "gloss", "eye_iris": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}

# The shell carries the variants: the golden prey is a gold-shelled turtle with its cream skin.
TINT_PARTS = ["scute", "scute_warm", "scute_side", "groove"]
TINTS = [
    ("LOGGERHEAD", (230, 150, 110)),
    ("DEEP OLIVE", (150, 190, 120)),
    ("TORTOISESHELL", (255, 190, 120)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
MOTTLE = dict(_FIELD, fill=(0.6, 1.0), drop=0.5, chance=1.0, color=(74, 56, 30),  # dark mottling, made of studs,
              untinted=True)  # and kept in every tinted variant (it vanished from them in v1)
STAMPS = {
    "scute": dict(field=MOTTLE, alpha=(0.6, 0.9)),
    "scute_warm": dict(field=dict(MOTTLE, color=(92, 60, 28)), alpha=(0.6, 0.9)),
    "skin": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.35), alpha=(0.30, 0.55)),
    "skin_dark": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.35), alpha=(0.4, 0.7)),
}
SHADE = dict(contact=0.35, bevel=0.055)  # every untiled plate gets a dark rim: the outlined scales

UP = (0.0, 0.0, 1.0)
BODY_W = {"Body": 1.0}

# ---------------------------------------------------------------- shell

# Half width and dome height along the shell: wide at the front third, tapering to the back, from above a
# rounded heart like a green turtle's; the dome pushed high.
SHELL_W = curve([(-2.42, 0.66), (-2.10, 1.32), (-1.50, 1.70), (-0.60, 1.82), (0.50, 1.76), (1.40, 1.52),
                 (2.10, 1.06), (2.52, 0.50)])
SHELL_TOP = curve([(-2.42, 0.42), (-2.00, 1.00), (-1.20, 1.46), (0.00, 1.62), (1.10, 1.46), (1.90, 1.04),
                   (2.52, 0.40)])
RIM_Z, LOW_Z = 0.10, -0.10   # the marginal band's top and bottom edge
PLASTRON_Z = -0.48
SHELL_YS = [-2.42, -2.02, -1.48, -0.88, -0.24, 0.42, 1.06, 1.70, 2.52]
DOME_U = (0.20, 0.52, 0.80, 0.95)  # where the profile samples the dome, as shares of the half width


def dome(u):
    """The dome's height above the rim at a share u of the half width: a high round dome."""
    u = min(1.0, abs(u))
    return (1.0 - u ** 2.4) ** 0.55


def shell_z(x, y):
    w = max(1e-6, SHELL_W(y))
    return RIM_Z + (SHELL_TOP(y) - RIM_Z) * dome(x / w)


def shell_half(y):
    """Half section of the shell at y, top to bottom: dome (under the scutes), the marginal band, plastron."""
    w = SHELL_W(y)
    pts = [(u * w, shell_z(u * w, y)) for u in DOME_U]
    pts += [(w, RIM_Z), (0.985 * w, LOW_Z), (0.74 * w, 0.62 * PLASTRON_Z + 0.38 * LOW_Z), (0.30 * w, PLASTRON_Z)]
    return pts


SHELL_PARTS = ("groove", "groove", "groove", "scute", "scute", "plastron", "plastron")


def _shell(mb):
    rings = [body.ring_from_half(shell_half(y), y) for y in SHELL_YS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "groove" if i == 0 else "scute"
        kind, k = body.ring_edge(j, n_half)
        if kind == "top":
            return "groove"
        if kind == "bottom":
            return "plastron"
        p = SHELL_PARTS[k]
        if p == "groove" and i in (0, len(SHELL_YS) - 2):
            p = "scute"  # the nuchal plates over the neck and the supracaudals over the tail: no bare groove
        if p == "scute" and (i + (j > n_half)) % 2:
            return "scute_warm"  # the marginals alternate shades, so the rim reads as a ring of plates
        return p

    geo.loft(mb, rings, lambda p, i: BODY_W, part, name="body")


# Scutes: 5 vertebrals down the middle (hexagons, wider than long) and 4 costals a side, set in the
# vertebrals' zigzag, as polygons in (u, y): u a share of the half width.
VERT_YS = [-2.00, -1.18, -0.32, 0.55, 1.38, 2.08]
VERT_A, VERT_B = 0.28, 0.36   # a vertebral's half width at its ends and at its middle (shares of the half width)
COST_YS = [-1.86, -0.76, 0.12, 1.00, 1.86]
COST_OUT = 0.93


def vert_edge(y):
    """The vertebrals' outer edge (as u) at y: a zigzag, widest at each scute's middle."""
    for a, b in zip(VERT_YS, VERT_YS[1:]):
        if a <= y <= b:
            t = (y - a) / (b - a)
            return VERT_A + (VERT_B - VERT_A) * (1.0 - abs(2.0 * t - 1.0))
    return VERT_A


def _on_shell(u, y):
    x = u * SHELL_W(y)
    return (x, y, shell_z(x, y))


def shell_normal(x, y):
    e = 0.01
    dx = (shell_z(x + e, y) - shell_z(x - e, y)) / (2 * e)
    dy = (shell_z(x, y + e) - shell_z(x, y - e)) / (2 * e)
    return geo.norm((-dx, -dy, 1.0))


GAP, RAISE, SINK = 0.06, 0.07, 0.14  # the groove's half width, how far a scute stands up, its walls' depth


def _scute(mb, uv, part):
    """A raised scute that follows the dome: its outline (u, y) pulled GAP studs in from its neighbours, a
    fan of facets from its middle, all RAISE above the dome, and walls down into it. A flat plate across a
    costal sank under the dome's curve and hid (v1's first try)."""
    cu = sum(u for u, _ in uv) / len(uv)
    cy = sum(y for _, y in uv) / len(uv)
    c = _on_shell(cu, cy)
    # Long edges get points along them, so the facets keep above the dome's curve: a straight edge across a
    # costal dipped under it and the dark groove showed through in wedges.
    fine = []
    for (u1, y1), (u2, y2) in zip(uv, uv[1:] + uv[:1]):
        k = max(1, math.ceil(math.dist(_on_shell(u1, y1), _on_shell(u2, y2)) / 0.66 - 1e-6))
        fine += [(u1 + (u2 - u1) * i / k, y1 + (y2 - y1) * i / k) for i in range(k)]
    uv = fine

    def lifted(q, h):
        return geo.add(q, geo.mul(shell_normal(q[0], q[1]), h))

    ring = []
    for u, y in uv:
        d = math.dist(_on_shell(u, y), c)
        t = max(0.3, 1.0 - GAP / max(d, 1e-6))
        ring.append(_on_shell(cu + (u - cu) * t, cy + (y - cy) * t))
    top = [mb.vert(lifted(q, RAISE), BODY_W) for q in ring]
    low = [mb.vert(lifted(q, -SINK), BODY_W) for q in ring]
    mid = mb.vert(lifted(c, RAISE), BODY_W)
    n = len(ring)
    inside = lifted(c, -0.5 * SINK)
    for i in range(n):
        j = (i + 1) % n
        mb.face([mid, top[i], top[j]], part, outward=shell_normal(c[0], c[1]), prism="scute")
        mb.face([top[i], top[j], low[j], low[i]], "scute_side", inside=inside, prism="scute")


def _scutes(mb):
    for k, (a, b) in enumerate(zip(VERT_YS, VERT_YS[1:])):
        m = 0.5 * (a + b)
        ua = VERT_A if 0 < k < 4 else VERT_A * 0.8
        uv = [(-ua, a), (ua, a), (VERT_B, m), (ua, b), (-ua, b), (-VERT_B, m)]
        if k == 0:  # the front one is rounder at its front
            uv = [(-0.10, a - 0.06), (0.10, a - 0.06), (ua, a), (VERT_B, m), (ua, b), (-ua, b), (-VERT_B, m),
                  (-ua, a)]
        _scute(mb, uv, "scute")
    for s in (1, -1):
        for k, (a, b) in enumerate(zip(COST_YS, COST_YS[1:])):
            inner = [(vert_edge(y), y) for y in [b] + [v for v in reversed(VERT_YS) if a < v < b] +
                     [0.5 * (v1 + v2) for v1, v2 in zip(VERT_YS, VERT_YS[1:]) if a < 0.5 * (v1 + v2) < b] + [a]]
            inner.sort(key=lambda q: -q[1])
            uv = [(COST_OUT * 0.92 if k == 0 else COST_OUT, a), (COST_OUT, b)] + inner
            uv = [(u * s, y) for u, y in uv]
            if s < 0:
                uv.reverse()
            _scute(mb, uv, "scute_warm" if k % 2 == 0 else "scute")


# ---------------------------------------------------------------- head

# (y, half width, top, bottom): the neck runs out from under the shell's front into a big round head with a
# short, round snout (v2: it tapered to a point and read as a nozzle from the front); lifted a little, as it
# drifts.
HEAD_ST = [station(*v) for v in (
    (-2.28, 0.31, 0.37, -0.21),   # just inside the shell's front, where the neck comes out
    (-2.48, 0.33, 0.41, -0.21),   # the neck
    (-2.74, 0.43, 0.59, -0.24),
    (-3.00, 0.46, 0.65, -0.22),   # widest, at the eyes
    (-3.30, 0.38, 0.53, -0.13),   # a short, round snout, as a green turtle's
    (-3.47, 0.29, 0.40, -0.08),
    (-3.56, 0.17, 0.27, -0.04),   # the snout's round front
    (-3.60, 0.05, 0.15, -0.01),
)]
FRONT_Y = -3.60
HEAD = body.Body(HEAD_ST, lambda st: SL.bird_profile(st["w"], st["h"], st["zc"]))
NECK_PIVOT = (0.0, -2.05, 0.08)


def head_w(p, *_):
    t = W.ramp(-p[1], 2.30, 2.60)
    return W.normalize({"Body": 1.0 - t, "Head": t}) if t < 1.0 else {"Head": 1.0}


def _head(mb):
    rings = [body.ring_from_half(SL.bird_profile(s["w"], s["h"], s["zc"]), s["y"]) for s in HEAD_ST]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "beak"
        if i == 0:
            return "groove"  # the neck's base, in the shadow of the shell's opening
        kind, k = body.ring_edge(j, n_half)
        y = geo.centroid(pts)[1]
        z = geo.centroid(pts)[2]
        if y < -3.22 and -0.07 < z < 0.13:
            return "beak"  # a horn band along the jaws' edges, above and below the mouth line; skin above and below
        if (kind == "top" or k == 0) and -3.30 < y < -2.6:
            return "skin_dark"  # the big dark scales on the crown
        return "skin"

    geo.loft(mb, rings, head_w, part, caps=(False, True), name="head")


EYE_Y, EYE_Z, EYE_SIZE = -3.02, 0.31, 0.135
EYE_TURN = (-0.34, 0.10)
LIDS = [(0.40, -6.0, True), (0.24, -10.0, False)]  # heavy and drooping above, raised below: sleepy-happy
SPOTS = ((0.20, 0.26, 0.16), (-0.20, -0.20, 0.08))   # two glints: a soft, kind eye


def _face(mb):
    hw = {"Head": 1.0}
    for s in (1, -1):
        p, n = HEAD.surface_frame(EYE_Y, EYE_Z, side=s)
        out = geo.norm(geo.add(n, (0.0, EYE_TURN[0], EYE_TURN[1])))
        base = geo.sub(p, geo.mul(out, 0.05))
        v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
        u = geo.cross(v, out)
        fsign = 1.0 if u[1] < 0 else -1.0
        look = (0.04 * fsign, -0.02)
        fr = geo.eye(mb, base, out, UP, EYE_SIZE, hw, iris=0.66, pupil=0.40, look=look,
                     highlights=SL.glints(SPOTS, look, LIDS, 0.66, fsign), base_depth=0.06, layer=0.006,
                     chamfer=0.55)
        for cover, tilt, upper in LIDS:
            SL.resting_lid(mb, base, fr, EYE_SIZE, cover, tilt, upper, fsign, hw, chamfer=0.55, depth=0.05,
                           lash="lash" if upper else None)
        # A kindly brow: a raised scale over each eye, level with its inner end a touch up.
        bp, bn = HEAD.surface_frame(EYE_Y + 0.01, EYE_Z + EYE_SIZE + 0.07, side=s)
        d = geo.norm(geo.sub((0.0, -math.cos(math.radians(8)), math.sin(math.radians(8))),
                             geo.mul(bn, geo.dot((0.0, -math.cos(math.radians(8)), math.sin(math.radians(8))), bn))))
        shaped_brow(mb, geo.add(bp, geo.mul(bn, 0.012)), bn, d, (0.16, 0.035, 0.03), hw, curve=0.12, taper=0.85,
                    sink=0.018, segments=1, surface=lambda q, s=s: HEAD.surface_frame(q[1], q[2], side=s))
    _smile(mb)
    _nostrils(mb)


# (y, z) along the mouth line from a corner to the front: it runs right round the beak and curls up at the
# corners, with a little dip at the middle where the upper beak hooks (v2).
SMILE = [(-3.13, 0.14), (-3.34, 0.065), (-3.50, 0.05), (-3.575, 0.04)]
SMILE_MID = (0.0, FRONT_Y - 0.008, 0.0)  # the upper beak's little hook


def _smile(mb):
    """The closed beak's mouth line: thin dark plates laid on the head from one corner round the front of the
    beak to the other. Ending at the sides, it left the snout's front blank, and the head read as a nozzle."""
    right = [HEAD.surface_frame(y, z, side=-1) for y, z in SMILE]
    left = [HEAD.surface_frame(y, z, side=1) for y, z in reversed(SMILE)]
    path = right + [(SMILE_MID, geo.norm((0.0, -1.0, -0.2)))] + left
    SL.ridge(mb, path, 0.032, 0.014, {"Head": 1.0}, "mouth_line", sink=0.012, name="mouth")


def _nostrils(mb):
    """Two tiny nostrils high on the snout's front, on the skin above the beak. Big ones on the horn read as a
    pig's snout (v2's first try)."""
    for s in (1, -1):  # set into the round front of the snout so they poke out of it
        geo.box(mb, (0.045 * s, -3.574, 0.232), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.014, 0.012, 0.02),
                {"Head": 1.0}, "mouth_line", name="nostril")


# ---------------------------------------------------------------- flippers

FRONT = [  # left front flipper, held out like a glider's wing: long and broad, swept back to a point (pushed)
    dict(s=0.00, le=(1.25, -1.56, -0.10), te=(1.25, -0.78, -0.16), t=0.17),
    dict(s=0.30, le=(2.02, -1.50, -0.20), te=(1.96, -0.82, -0.26), t=0.14),
    dict(s=0.65, le=(2.92, -1.20, -0.30), te=(2.80, -0.70, -0.34), t=0.10),
    dict(s=1.00, le=(3.72, -0.70, -0.38), te=(3.58, -0.50, -0.40), t=0.07),
]
REAR = [  # small rounded rear paddles
    dict(s=0.00, le=(0.84, 2.00, -0.20), te=(0.62, 2.36, -0.22), t=0.12),
    dict(s=1.00, le=(1.36, 2.64, -0.26), te=(0.98, 2.88, -0.28), t=0.07),
]


def _m(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


def _flippers(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        a, b = "Flipper" + L, "Flipper" + L + "2"

        def front_w(p, sp, a=a, b=b):
            if sp < 0.12:
                return W.normalize({"Body": 1.0 - sp / 0.12, a: sp / 0.12}) if sp > 0 else BODY_W
            r = W.ramp(sp, 0.45, 0.65)
            return W.normalize({a: 1.0 - r, b: r}) if 0 < r < 1 else ({a: 1.0} if r <= 0 else {b: 1.0})

        f0 = len(mb.faces)
        geo.fin(mb, _m(FRONT, s), front_w, parts=("skin", "skin"), hint=UP, tip_s=2.0, root_cap=False,
                name="flipper", tile=0.78)
        _edge_scales(mb, f0)
        f0 = len(mb.faces)
        geo.fin(mb, _m(REAR, s), lambda p, sp, L=L: {"Rear" + L: 1.0} if sp > 0.1 else BODY_W, parts=("skin", "skin"),
                hint=UP, tip_s=2.0, root_cap=False, name="flipper", tile=0.62)
        _edge_scales(mb, f0)


def _edge_scales(mb, f0):
    """The flippers' leading-edge plates are the darker scales, as on a real flipper's front."""
    for fi in range(f0, len(mb.faces)):
        pts = [mb.verts[i] for i in mb.faces[fi]]
        n = geo.newell(pts)
        if n[1] < -0.55:
            mb.parts[fi] = "skin_dark"


def build(mb):
    _shell(mb)
    _scutes(mb)
    _head(mb)
    _face(mb)
    _flippers(mb)


# ---------------------------------------------------------------- rig


def _fin_bone(name, st, parent, span):
    def mid(t):
        for a, b in zip(st, st[1:]):
            if t <= b["s"] + 1e-9:
                k = (t - a["s"]) / max(1e-9, b["s"] - a["s"])
                return geo.lerp(geo.lerp(a["le"], a["te"], 0.5), geo.lerp(b["le"], b["te"], 0.5), k)
        return geo.lerp(st[-1]["le"], st[-1]["te"], 0.5)
    return dict(name=name, head=mid(span[0]), tail=mid(span[1]), parent=parent)


def _bones():
    out = [
        dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
        dict(name="Body", head=(0, 0.2, 0.2), tail=(0, -1.6, 0.2), parent="Root"),
        dict(name="Head", head=NECK_PIVOT, tail=(0, -3.50, 0.18), parent="Body"),
    ]
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        out += [_fin_bone("Flipper" + L, _m(FRONT, s), "Body", (0.0, 0.55)),
                _fin_bone("Flipper" + L + "2", _m(FRONT, s), "Flipper" + L, (0.55, 1.0)),
                _fin_bone("Rear" + L, _m(REAR, s), "Body", (0.0, 1.0))]
    return out


BONES = _bones()


def stroke(deg, curl=0.0, rear=0.0):
    """The front flippers sweep up (+) or down (-) together, the outer half curling (+ down) on the stroke;
    the rear paddles trail."""
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        out["Flipper" + L] = (0, -deg * s, 0)
        out["Flipper" + L + "2"] = (0, curl * s, 0)
        out["Rear" + L] = (rear, 0, 0)
    return out


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=14.0, height=2.0, target=(0, -0.4, 0.4), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=13.0, height=4.0, target=(0, -0.4, 0.3))
POSE_TESTS = [
    ("GLIDE", {"Root": (0, 0, 30)}),
    ("STROKE UP", pose({"Root": (0, 0, 30)}, stroke(30, curl=-12, rear=10))),
    ("STROKE DOWN", pose({"Root": (0, 0, 30)}, stroke(-30, curl=14, rear=-10))),
    ("HEAD UP, CONTENT", pose({"Root": (-6, 0, 30)}, {"Head": (-18, 0, -12)})),
    ("LOOKING ROUND", pose({"Root": (0, 0, 30)}, {"Head": (0, 0, 35)})),
    ("FROM BEHIND", pose({"Root": (0, 0, 160)}, stroke(12))),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, -0.4, 0.4), camera=dict(distance=12.0, height=0.6)),
    dict(label="FACE", pose={"Root": (0, 0, 40)}, focus=(0, -3.10, 0.22), camera=dict(distance=3.4, height=0.5)),
    dict(label="FACE, SIDE", pose={"Root": (0, 0, -80)}, focus=(0, -3.10, 0.22), camera=dict(distance=3.2, height=0.3)),
    dict(label="SHELL FROM ABOVE", pose={}, focus=(0, 0.0, 0.0), camera=dict(distance=1.0, height=12.0)),
    dict(label="SCUTES, CLOSE", pose={"Root": (0, 0, 50)}, focus=(0.6, -0.4, 1.2), camera=dict(distance=4.4, height=2.4)),
    dict(label="UNDERSIDE", pose={"Root": (0, 0, 20)}, focus=(0, -0.2, -0.3), camera=dict(distance=11.0, height=-6.0)),
    dict(label="FLIPPER SCALES", pose={}, focus=(2.5, -1.0, -0.3), camera=dict(distance=3.2, height=2.6)),
    dict(label="FRONT", pose={}, focus=(0, -1.0, 0.3), camera=dict(distance=11.0, height=1.0)),
    dict(label="FACE, FRONT", pose={}, focus=(0, -3.40, 0.22), camera=dict(distance=2.6, height=0.3)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, -0.4, 0.3), camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-8, 0, 34)}, stroke(8, curl=-4), {"Head": (-14, 0, -10)}), focus=(0, -0.6, 0.4),
            camera=dict(distance=11.0, height=6.0), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, stroke(8)), focus=(0, -0.4, 0.4), camera=dict(distance=11.0, height=4.5))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'turtle', 'view': {'turn': (26, 0, 30), 'back': (26, 0, -60), 'height': 0.2}}
