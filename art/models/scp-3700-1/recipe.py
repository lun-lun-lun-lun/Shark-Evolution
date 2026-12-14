"""SCP-3700-1, the benign guardian of the Seas of Orcadia: a guardian boss at the G-C tiers, in the
advanced stud style.

Designed from the words of the SCP Wiki article (https://scp-wiki.wikidot.com/scp-3700, "SCP-3700 - Tides Of
War", by DrBleep per the Seas of Orcadia Hub's byline; CC BY-SA 3.0), never from pictures. The article
describes SCP-3700-1 as a green arthropod with a crescent-shaped anterior segment and a long cylindrical
segment; "blue, yellow, pink, and red markings" along its top that form the likeness of a woman's face; six
prehensile limbs on the crescent, four ending in claws and two in club-like appendages; eight legs on the
cylinder; four orange compound eyes on stalks at the front of the crescent, the lower two (once thought
vestigial) able to fire blasts; appendages round its mouth that rumble; an antenna that droops when it is
exerted; and a carapace heavily scarred, cracked and holed, showing softer tissue, from its endless ritual
battles with SCP-3700-2. It is benign, shows signs of sapience, pushes disabled ships out of danger, and has
won 64 equinox battles in a row while its mass and strength decline.

The design (overnight, 2026-10-31):
- Archetype: The Weary Guardian (sage). Noble and tired: heavy, drooping lids over its big upper eyes,
  drooping brows and antennae, claws folded like a guard at rest; steadfast, never cruel. White sclera
  (a thin ring round each orange compound eye) and one glint: it isn't a villain.
- Signature: the face on its back. The crescent shield carries a serene face in blue, yellow, pink and red
  plates (a crown, almond eyes, rosy cheeks, red lips), and old battle scars run straight across it, one
  through an eye. Its chin is toward the front and its forehead toward the back, so the face reads
  upright to whoever meets the guardian head-on and looks down over its eyes (the hero shot); from behind
  it's upside down.
- Shape: a horseshoe-crab-like crescent whose horns sweep back past the start of the long, ringed
  cylinder; six limbs folded under the crescent (two big claws, two small claws, two mantis-shrimp clubs);
  eight thin legs and a small tail fan on the cylinder. Pushed: the crescent's width and sweep, the eye
  stalks. Toned down: the legs.
- Scars: pale scar plates and dark cracks across the carapace, and small holes showing pink soft tissue.
- Surfaces: carapace (shell), scars dull (matte), soft tissue wet, eyes glossy, markings shell-smooth.

Size: about 530 studs from the eye stalks to the tail fan. Macro studs K = 4.5 (the overnight brief).
Axes: the front faces -Y, +Z is up, 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import h_scp as H  # noqa: E402
from studkit import body, geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402


NAME = "scp-3700-1"
OBJECT_NAME = "SCP3700_1"
PERSONALITY = ("The Weary Guardian (sage): noble and tired, heavy drooping lids over big orange eyes on stalks, "
               "drooping brows and antennae, claws folded at rest, a serene face worn on its scarred back")
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 3701
K = 4.5  # macro studs: see the overnight brief
TILE = (16.0) * 3  # retopo (2026-10-31): one shared tile 3 times as wide, not 3 variants, so plates are cut 3 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["shell", "under", "rim"], variants=1, seed=SEED, ngons=True)
GLOW_PARTS = ["eye_core"]
GLOW_STRENGTH = 0.8

PALETTE = {
    "shell": (78, 146, 98),       # jade-green carapace
    "rim": (48, 102, 70),         # its darker edges and the grooves' steps
    "under": (176, 198, 142),     # pale yellow-green underside
    "limb": (70, 134, 90),
    "joint": (150, 104, 96),      # the soft joints between plates
    "claw_tip": (40, 62, 48),
    "stalk": (88, 156, 108),
    "scar": (214, 224, 204),      # old pale scars
    "crack": (34, 60, 44),
    "wound": (214, 108, 118),     # the softer tissue showing through the holes
    "wound_rim": (120, 50, 60),
    "mark_blue": (66, 136, 232),  # the face: blue eyes,
    "mark_navy": (30, 52, 120),
    "mark_yellow": (246, 208, 66),  # a yellow crown,
    "mark_pink": (240, 140, 176),   # pink cheeks
    "mark_red": (214, 50, 54),      # and red lips
    "mouth": (70, 30, 40),
    "feeler": (160, 112, 100),
    "eye_white": (248, 244, 232),
    "eye_iris": (244, 138, 34),   # orange compound eyes
    "eye_ring": (255, 196, 92),
    "eye_pupil": (40, 20, 12),
    "eye_hi": (255, 252, 240),
    "eye_core": (255, 236, 150),  # the lower eyes' glowing cores: they fire blasts
    "lid": (70, 136, 92),
    "lash": (30, 60, 40),
    "brow": (52, 108, 74),
}
PALETTE_PARTS = ["limb", "joint", "claw_tip", "stalk", "scar", "crack", "wound", "wound_rim", "mark_blue", "mark_navy",
                 "mark_yellow", "mark_pink", "mark_red", "mouth", "feeler", "eye_white", "eye_iris", "eye_ring",
                 "eye_pupil", "eye_hi", "eye_core", "lid", "lash", "brow"]
MATERIALS = {"shell": "shell", "rim": "shell", "under": "shell", "limb": "shell", "claw_tip": "shell",
             "stalk": "shell", "brow": "shell", "lid": "shell", "scar": "matte", "crack": "matte",
             "wound": "wet", "wound_rim": "wet", "joint": "wet", "mouth": "wet", "feeler": "wet",
             "mark_blue": "shell", "mark_navy": "shell", "mark_yellow": "shell", "mark_pink": "shell",
             "mark_red": "shell", "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss",
             "eye_pupil": "gloss", "eye_hi": "gloss", "eye_core": "gloss"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = paint.scale_stamps({
    "shell": dict(field=dict(_FIELD, chance=1.0), alpha=(0.60, 0.90)),
    "rim": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=1.0), alpha=(0.60, 0.90)),
    "under": dict(field=dict(_FIELD, fill=(0.2, 0.6), chance=1.0), alpha=(0.35, 0.60)),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- the crescent shield

XH = 168.0  # the horns' tips, either side
Z0 = 14.0   # the shield's middle plane


def y_front(x):
    """The shield's front edge: a broad curve whose horns sweep far back."""
    return -250.0 + 214.0 * abs(x / XH) ** 2.2


def chord(x):
    return 156.0 * max(0.0, 1.0 - (x / XH) ** 2) ** 0.7 + 8.0


def thick(x):
    return 56.0 * max(0.0, 1.0 - (x / XH) ** 2) ** 0.5 + 6.0


def shield_top(x, t):
    return Z0 + thick(x) * (0.18 + 0.82 * math.sin(math.pi * min(1.0, max(0.0, t))) ** 0.6)


def shield_bot(x, t):
    return Z0 - thick(x) * (0.06 + 0.30 * math.sin(math.pi * min(1.0, max(0.0, t))) ** 0.5)


def _even(fn, n, samples=400):
    """n + 1 shares of the chord (0..1), evenly spaced along the arc of fn(t) (the section's top or underside at
    the shield's middle): the dome rises steeply at its edges, and even shares of the chord left long plates
    there."""
    c = chord(0.0)
    pts = [(c * k / samples, fn(k / samples)) for k in range(samples + 1)]
    arc = [0.0]
    for a, b in zip(pts, pts[1:]):
        arc.append(arc[-1] + math.dist(a, b))
    out, j = [], 0
    for k in range(n + 1):
        target = arc[-1] * k / n
        while j < samples and arc[j + 1] < target:
            j += 1
        f = 0.0 if arc[j + 1] == arc[j] else (target - arc[j]) / (arc[j + 1] - arc[j])
        out.append(min(1.0, (j + f) / samples))
    return out


N_TOP, N_BOT = 13, 11  # plates across the chord, top and underside
T_TOP = _even(lambda t: shield_top(0.0, t), N_TOP)
T_BOT = _even(lambda t: shield_bot(0.0, t), N_BOT)


def _centre(x):
    """The crescent's centreline: the middle of its chord."""
    return (x, y_front(x) + 0.5 * chord(x))


def _ring(x):
    """A section square to the crescent's centreline, so the horns' plates stay square (rings at constant x
    met the swept-back horns at an angle and skewed their plates, stretching the studs)."""
    a, b = _centre(x - 0.25), _centre(x + 0.25)
    t = geo.norm((b[0] - a[0], b[1] - a[1], 0.0))
    n = (-t[1], t[0])  # toward the concave back edge
    cx, cy = _centre(x)
    c = chord(x)
    top = [(cx + n[0] * (t - 0.5) * c, cy + n[1] * (t - 0.5) * c, shield_top(x, t)) for t in T_TOP]
    bot = [(cx + n[0] * (t - 0.5) * c, cy + n[1] * (t - 0.5) * c, shield_bot(x, t)) for t in reversed(T_BOT)]
    return top + bot


def _xs():
    """Stations along the crescent, close enough that no plate's side runs longer than a tile."""
    out = [-XH + 0.5]
    while out[-1] < XH - 0.5:
        a = _ring(out[-1])
        x = out[-1]
        while x < XH - 0.5:
            b = _ring(min(XH - 0.5, x + 0.25))
            if max(math.dist(p, q) for p, q in zip(a, b)) > TILE:
                break
            x = min(XH - 0.5, x + 0.25)
        out.append(max(x, out[-1] + 0.25))
    return out


SHIELD_RINGS = [_ring(x) for x in _xs()]
SHIELD_TOP = H.HeightField([(r0[k], r0[k + 1], r1[k + 1], r1[k]) for r0, r1 in zip(SHIELD_RINGS, SHIELD_RINGS[1:])
                            for k in range(N_TOP)])


def _shield(mb):
    rings = SHIELD_RINGS

    def part(i, j, pts):
        if j == -1:
            return "rim"
        if j < N_TOP:
            return "shell"
        if j == N_TOP or j == len(rings[0]) - 1:
            return "rim"  # the back and front edges
        return "under"

    geo.loft(mb, rings, lambda p, i: {"Shield": 1.0}, part, name="shield")


# ---------------------------------------------------------------- the cylinder

R = H.curve([(-120.0, 46.0), (-40.0, 47.0), (40.0, 45.0), (110.0, 41.0), (160.0, 35.0), (195.0, 27.0),
             (215.0, 14.0)])
ZC = H.curve([(-120.0, 6.0), (60.0, 8.0), (215.0, 12.0)])
GROOVES = [-62.0, -16.0, 30.0, 76.0, 120.0, 162.0, 196.0]


def cyl_half(st):
    s = st.get("shrink", 1.0)
    w, zc = st["w"], st["zc"]
    pts = body.round_profile(w, 0.92 * w, zc, ledge=3.0, line=-0.25)
    return [(x * s, zc + (z - zc) * s) for x, z in pts]


def _cst(y, shrink=1.0):
    return dict(y=y, w=R(y), zc=ZC(y), shrink=shrink)


def _cyl_stations():
    out = [_cst(-120.0)]
    for g in GROOVES:
        out += [_cst(g - 1.0), _cst(g + 3.0, 0.90), _cst(g + 8.0, 0.90), _cst(g + 13.0, 0.985)]
    out += [_cst(205.0), _cst(212.0), _cst(215.0)]
    return out


CYL_STATIONS = _cyl_stations()
CYL = body.Body([s for s in CYL_STATIONS if s.get("shrink", 1.0) > 0.98], cyl_half)
CHAIN = ["Shield", "Abd1", "Abd2", "Abd3", "Abd4"]
CHAIN_JOINTS = [-62.0 + 4.0, -16.0 + 4.0, 76.0 + 4.0, 162.0 + 4.0]


def cyl_w(p, *_):
    return W.chain(p[1], CHAIN, CHAIN_JOINTS, 6.0)


def cyl_part(kind, k, a, b, pts):
    sa, sb = a.get("shrink", 1.0), b.get("shrink", 1.0)
    if kind == "cap":
        return "rim"
    if sa > 0.98 and sb < 0.98:
        return "rim"
    if sa < 0.98 and sb < 0.98:
        return "joint"
    if kind == "bottom" or (kind == "side" and k >= 5):
        return "under"
    if kind == "side" and k == 4:
        return "rim"
    return "shell"


# ---------------------------------------------------------------- the face and the scars

def _surface(x, y):
    """The top of whatever is under (x, y): the shield, or the cylinder behind it."""
    z = SHIELD_TOP.z(x, y)
    if z is not None:
        return z
    st = CYL.params_at(y)
    r = st["w"]
    return st["zc"] + 0.92 * r * math.sqrt(max(0.0, 1.0 - (x / r) ** 2)) - 1.0


FACE_Y = -177.0  # the face's middle; it's drawn chin to the front, forehead to the back


def _fy(y):
    """Flip a y drawn with the forehead at the front, so the forehead lies toward the back instead."""
    return 2.0 * FACE_Y - y


def _flip(outline):
    return [(x, _fy(y)) for x, y in outline]


def _face(mb):
    """The serene face on the shield (the article's markings), forehead toward the back and chin toward the
    front, so it reads upright to whoever meets the guardian head-on and looks down over its eyes: a yellow
    crown, big blue almond eyes with navy irises, pink cheeks and red lips. Thin plates lying on the dome."""
    sw = {"Shield": 1.0}
    lift = 0.7
    # the crown: a band across the back of the face with three points
    H.decal(mb, _flip(H.ellipse(0.0, -226.0, 96.0, 9.0, n=16)), _surface, lift, sw, "mark_yellow")
    for x, h in ((0.0, 22.0), (-46.0, 14.0), (46.0, 14.0)):
        H.decal(mb, _flip([(x, -229.0 - h), (x - 10.0, -228.0), (x, -220.0), (x + 10.0, -228.0)]), _surface,
                lift + 0.3, sw, "mark_yellow", rings=1)
    for s in (1, -1):
        H.decal(mb, _flip(H.ellipse(s * 46.0, -192.0, 30.0, 14.0, n=14, angle=-10.0 * s, pinch=0.55)), _surface, lift,
                sw, "mark_blue")
        H.decal(mb, _flip(H.ellipse(s * 43.0, -196.0, 9.5, 9.5, n=10)), _surface, lift + 0.5, sw, "mark_navy")
        H.decal(mb, _flip(H.ellipse(s * 80.0, -158.0, 16.0, 13.0, n=12)), _surface, lift, sw, "mark_pink")
        H.decal(mb, _flip(H.ellipse(s * 11.0, -133.0, 13.0, 6.5, n=10, angle=-14.0 * s)), _surface, lift, sw,
                "mark_red")
    H.decal(mb, _flip(H.ellipse(0.0, -123.5, 20.0, 7.0, n=12)), _surface, lift, sw, "mark_red")


SCARS = [((-104.0, -206.0), (8.0, -118.0), 12.0),   # the old scar across the face's right eye
         ((70.0, -238.0), (140.0, -160.0), 9.0), ((-140.0, -170.0), (-86.0, -104.0), 8.0),
         ((22.0, -112.0), (110.0, -100.0), 7.0), ((-34.0, -36.0), (30.0, 34.0), 9.0), ((24.0, 96.0), (-30.0, 148.0), 8.0),
         ((-150.0, -120.0), (-120.0, -80.0), 6.0)]
CRACKS = [[(118.0, -214.0), (100.0, -196.0), (112.0, -178.0), (94.0, -158.0)],
          [(-60.0, -244.0), (-78.0, -230.0), (-64.0, -214.0)],
          [(-20.0, 58.0), (-4.0, 74.0), (-24.0, 92.0), (-10.0, 108.0)],
          [(126.0, -132.0), (140.0, -116.0), (128.0, -100.0)]]
HOLES = [(100.0, -130.0, 10.0), (-114.0, -136.0, 8.0), (42.0, -108.0, 6.0), (-8.0, 12.0, 9.0), (26.0, 128.0, 7.0),
         (-120.0, -204.0, 6.0), (-30.0, 160.0, 5.5)]


def _battle_damage(mb):
    def wts(p):
        return {"Shield": 1.0} if p[1] < -110.0 else cyl_w(p)

    for p0, p1, wdt in SCARS:
        H.ribbon(mb, p0, p1, wdt, _surface, 1.3, wts, "scar")
        H.ribbon(mb, p0, p1, 0.32 * wdt, _surface, 1.7, wts, "crack")  # a dark seam down its middle
    for line in CRACKS:
        for a, b in zip(line, line[1:]):
            H.ribbon(mb, a, b, 3.8, _surface, 1.5, wts, "crack")
    for x, y, r in HOLES:
        H.decal(mb, H.ellipse(x, y, r * 1.35, r * 1.15, n=9), _surface, 1.0, wts, "wound_rim", rings=1)
        H.decal(mb, H.ellipse(x, y, r, r * 0.8, n=8), _surface, 1.4, wts, "wound", rings=1)


# ---------------------------------------------------------------- eyes on stalks

STALKS = {  # name: (base, tip, bulb radius, eye size, eye facing)
    "L1": ((30.0, -236.0, 34.0), (54.0, -262.0, 76.0), 25.0, 17.5, (0.42, -0.86, 0.22)),
    "R1": ((-30.0, -236.0, 34.0), (-54.0, -262.0, 76.0), 25.0, 17.5, (-0.42, -0.86, 0.22)),
    "L2": ((62.0, -228.0, 20.0), (92.0, -254.0, 24.0), 13.0, 8.6, (0.62, -0.76, -0.05)),
    "R2": ((-62.0, -228.0, 20.0), (-92.0, -254.0, 24.0), 13.0, 8.6, (-0.62, -0.76, -0.05)),
}


def _eyes():
    eyes = {}
    for name, (base, tip, r, size, face) in STALKS.items():
        o = geo.norm(face)
        upper = name.endswith("1")
        eye_base = geo.add(tip, geo.mul(o, 0.78 * r))
        if upper:  # the big upper eyes: weary, heavy lids drooping at their outer ends
            eyes[name] = H.BossEye(eye_base, o, size, name, {"Stalk" + name: 1.0}, iris=0.78, pupil=0.30,
                                   look=(0.0, -0.10), sparkle=1, ring=(0.55, "eye_ring"), aspect=1.0, round_=0.52,
                                   rest=(0.44, 0.10), tilt=(-14.0, 0.0), park=0.75)
        else:  # the small lower eyes, "thought vestigial": a glowing core where the blast charges
            eyes[name] = H.BossEye(eye_base, o, size, name, {"Stalk" + name: 1.0}, iris=0.80, pupil=0.40,
                                   sparkle=1, round_=0.5, lids=False,
                                   parts=("eye_white", "eye_iris", "eye_core", "eye_hi"))
    return eyes


EYES = _eyes()


def _stalks(mb):
    for name, (base, tip, r, size, face) in STALKS.items():
        wts = {"Stalk" + name: 1.0}
        geo.limb(mb, [base, tip], (0.36 * r, 0.30 * r), wts, "stalk", overlap=0.2 * r, name="stalk")
        H.ball(mb, tip, r, wts, "stalk", seg=10, rows=6)
        EYES[name].build(mb)
        if name.endswith("1"):  # a heavy brow over each big eye, drooping at its outer end: weary
            e = EYES[name]
            f = e.frame
            u, v, o = f["u"], f["v"], f["o"]
            c = geo.add(e.base, geo.add(geo.mul(o, f["front"] - 0.30 * size), geo.mul(v, 1.16 * size)))
            a = math.radians(-16.0 * e.fsign)
            d = geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a)))
            n = geo.norm(geo.add(o, geo.mul(v, 0.5)))
            geo.box(mb, c, (d, geo.norm(geo.cross(n, d)), n), (1.05 * size, 0.20 * size, 0.24 * size),
                    {"Brow" + name: 1.0}, "brow", name="brow")


def _antennae(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        ctrl = [(s * 14.0, -246.0, 30.0), (s * 40.0, -268.0, 96.0), (s * 150.0, -236.0, 92.0), (s * 196.0, -150.0, 6.0)]
        H.tentacle(mb, ctrl, 8, (4.6, 1.6), lambda t, L=L: {"Antenna" + L: 1.0} if t < 0.4 else
                   {"Antenna" + L + "2": 1.0}, "stalk", overlap=1.0, name="antenna")


def _mouth(mb):
    """Under the crescent's front: a mouth ringed by six little feelers, which rumble."""
    y, z = -222.0, shield_bot(0.0, (-222.0 - y_front(0.0)) / chord(0.0)) - 1.0
    geo.box(mb, (0.0, y, z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (16.0, 9.0, 3.0), {"Shield": 1.0}, "mouth",
            name="mouth")
    for k in range(6):
        a = math.radians(-150.0 + 60.0 * k)
        root = (22.0 * math.cos(a), y + 12.0 * math.sin(a), z - 1.0)
        tip = (34.0 * math.cos(a), y + 20.0 * math.sin(a) - 6.0, z - 22.0)
        geo.limb(mb, [root, tip], (3.4, 1.4), {"Mouthparts": 1.0}, "feeler", name="feeler")


# ---------------------------------------------------------------- limbs

def _claw(mb, name, joints, radii, palm, finger_bone, size):
    """A jointed arm ending in a claw: a palm, a fixed finger and a moving one on its own bone."""
    wts = {name: 1.0}
    geo.limb(mb, joints, radii, wts, "limb", overlap=2.0, name="arm")
    wrist = joints[-1]
    d = geo.norm(geo.sub(palm, wrist))
    side = geo.norm(geo.cross(d, (0.0, 0.0, 1.0)))
    up = geo.cross(side, d)
    geo.box(mb, geo.lerp(wrist, palm, 0.5), (side, d, up), (0.55 * size, 0.5 * geo.length(geo.sub(palm, wrist)) + 2.0,
                                                            0.62 * size), wts, "limb", name="palm")
    tip = geo.add(palm, geo.mul(d, 1.5 * size))
    geo.limb(mb, [geo.sub(palm, geo.mul(up, 0.28 * size)), geo.sub(tip, geo.mul(up, 0.18 * size))],
             (0.30 * size, 0.06 * size), wts, "claw_tip", name="finger")
    geo.limb(mb, [geo.add(palm, geo.mul(up, 0.30 * size)), geo.add(tip, geo.mul(up, 0.10 * size))],
             (0.26 * size, 0.05 * size), {finger_bone: 1.0}, "claw_tip", name="finger")


ARMS = {  # the six prehensile limbs, folded under the crescent at rest
    "ArmL1": ([(64.0, -196.0, -2.0), (104.0, -232.0, -36.0), (92.0, -176.0, -58.0)], (12.0, 11.0, 9.0),
              (86.0, -212.0, -62.0), 15.0),
    "ArmL2": ([(112.0, -150.0, -4.0), (152.0, -170.0, -38.0), (140.0, -128.0, -54.0)], (8.5, 7.5, 6.0),
              (134.0, -156.0, -57.0), 10.0),
}
CLUBS = {"ClubL": ([(52.0, -132.0, -10.0), (82.0, -152.0, -52.0), (66.0, -104.0, -68.0)], (10.0, 9.0, 8.0), 16.0)}


def _limbs(mb):
    for s in (1, -1):
        for nm, (joints, radii, palm, size) in ARMS.items():
            name = nm.replace("L", "L" if s > 0 else "R")
            j = [(s * x, y, z) for x, y, z in joints]
            _claw(mb, name, j, radii, (s * palm[0], palm[1], palm[2]), "Finger" + name[3:], size)
        for nm, (joints, radii, r) in CLUBS.items():
            name = nm.replace("L", "L" if s > 0 else "R")
            j = [(s * x, y, z) for x, y, z in joints]
            geo.limb(mb, j, radii, {name: 1.0}, "limb", overlap=2.0, name="arm")
            H.ball(mb, geo.add(j[-1], (0.0, -6.0, -4.0)), r, {name: 1.0}, "limb", seg=8, rows=5,
                   scale=(0.85, 1.25, 0.9))  # a mantis shrimp's club, folded


LEG_YS = [-46.0, 8.0, 62.0, 112.0]


def _legs(mb):
    for k, y in enumerate(LEG_YS):
        r, zc = R(y), ZC(y)
        bone = cyl_w((0.0, y, 0.0))
        for s in (1, -1):
            j = [(s * 0.62 * r, y, zc - 0.6 * r), (s * (0.95 * r + 14.0), y + 22.0, zc - 0.7 * r - 18.0),
                 (s * (0.80 * r + 16.0), y + 54.0, zc - 0.7 * r - 50.0), (s * (0.60 * r + 12.0), y + 74.0,
                                                                         zc - 0.7 * r - 62.0)]
            geo.limb(mb, j[:3], (7.0, 6.0, 4.6), bone, "limb", overlap=2.0, name="leg")
            geo.limb(mb, j[2:], (4.6, 1.2), bone, "claw_tip", overlap=1.5, name="leg")


FAN = [dict(s=0.0, le=(6.0, 196.0, 12.0), te=(4.0, 220.0, 12.0), t=5.0),
       dict(s=1.0, le=(44.0, 222.0, 8.0), te=(30.0, 250.0, 8.0), t=3.0)]


def _tail(mb):
    for s in (1, -1):
        st = [dict(d, le=(s * d["le"][0], d["le"][1], d["le"][2]), te=(s * d["te"][0], d["te"][1], d["te"][2]))
              for d in FAN]
        geo.fin(mb, st, lambda p, sp: {"Abd4": 1.0} if sp < 0.2 else {"Tail": 1.0}, parts=("rim", "rim"),
                hint=(0, 0, 1), tip_s=2.0, name="fan", tile=TILE, cut_edges=True)


def build(mb):
    _shield(mb)
    H.tiled_loft(mb, CYL_STATIONS, cyl_half, TILE, cyl_w, cyl_part, caps=(False, True), name="cylinder")
    _face(mb)
    _battle_damage(mb)
    _stalks(mb)
    _antennae(mb)
    _mouth(mb)
    _limbs(mb)
    _legs(mb)
    _tail(mb)


# ---------------------------------------------------------------- rig

def _bones():
    out = [dict(name="Root", head=(0, 0, 0), tail=(0, -40.0, 0)),
           dict(name="Shield", head=(0.0, -80.0, Z0), tail=(0.0, -250.0, Z0), parent="Root")]
    pts = [(0.0, y, ZC(y)) for y in (-58.0, -12.0, 80.0, 166.0, 215.0)]
    out += H.chain(["Abd1", "Abd2", "Abd3", "Abd4"], pts, parent="Root")
    out.append(dict(name="Tail", head=(0.0, 200.0, 12.0), tail=(0.0, 250.0, 10.0), parent="Abd4"))
    for name, (base, tip, r, size, face) in STALKS.items():
        out.append(dict(name="Stalk" + name, head=base, tail=tip, parent="Shield"))
        out += EYES[name].bones("Stalk" + name)
        if name.endswith("1"):
            c = geo.add(EYES[name].base, geo.mul(EYES[name].v, 1.16 * size))
            out.append(dict(name="Brow" + name, head=c, tail=geo.add(c, geo.mul(EYES[name].u, 10.0)),
                            parent="Stalk" + name))
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        a0, a1 = (s * 14.0, -246.0, 30.0), (s * 86.0, -256.0, 88.0)
        out.append(dict(name="Antenna" + L, head=a0, tail=a1, parent="Shield"))
        out.append(dict(name="Antenna" + L + "2", head=a1, tail=(s * 196.0, -150.0, 6.0), parent="Antenna" + L))
        for nm, (joints, radii, palm, size) in ARMS.items():
            name = nm.replace("L", L)
            j0 = (s * joints[0][0], joints[0][1], joints[0][2])
            out.append(dict(name=name, head=j0, tail=(s * joints[1][0], joints[1][1], joints[1][2]), parent="Shield"))
            p = (s * palm[0], palm[1], palm[2])
            out.append(dict(name="Finger" + name[3:], head=p, tail=geo.add(p, (0.0, -1.5 * size, 0.0)), parent=name))
        for nm, (joints, radii, r) in CLUBS.items():
            name = nm.replace("L", L)
            out.append(dict(name=name, head=(s * joints[0][0], joints[0][1], joints[0][2]),
                            tail=(s * joints[1][0], joints[1][1], joints[1][2]), parent="Shield"))
    out.append(dict(name="Mouthparts", head=(0.0, -222.0, Z0 - 8.0), tail=(0.0, -240.0, Z0 - 8.0), parent="Shield"))
    return out


BONES = _bones()

# ---------------------------------------------------------------- poses and sheets

pose = H.pose


def arms_up(k=1.0):
    """Claws raised to fight: the big claws swing forward and up, the clubs cock back."""
    out = {}
    for L, s in (("L", 1), ("R", -1)):
        out["Arm" + L + "1"] = (-62.0 * k, 0.0, 18.0 * s * k)
        out["Arm" + L + "2"] = (-40.0 * k, 0.0, 10.0 * s * k)
        out["Club" + L] = (-30.0 * k, 0.0, 0.0)
        out["Finger" + L + "1"] = (-24.0 * k, 0.0, 0.0)
    return out


def guard(k=1.0):
    """On guard: the eye stalks rise, the antennae lift, the claws come up (arms_up)."""
    return pose(stalks(k), antennae(k))


def club_strike():
    return {"ClubL": (-95.0, 0, 0), "ClubR": (-95.0, 0, 0)}


def stalks(k):
    """Eye stalks: k > 0 lifts them (alert), k < 0 lets them droop (exhausted)."""
    return {"Stalk" + n: (-12.0 * k, 0, 0) for n in STALKS}


def antennae(k):
    return {"AntennaL": (-14.0 * k, 0, 0), "AntennaR": (-14.0 * k, 0, 0), "AntennaL2": (-10.0 * k, 0, 0),
            "AntennaR2": (-10.0 * k, 0, 0)}


def eyes(fn):
    out = {}
    for n in ("L1", "R1"):
        out.update(fn(EYES[n]))
    return out


SWIM = pose(H.wave(["Abd1", "Abd2", "Abd3", "Abd4"], 10.0, phase=0.6, waves=0.8, axis=0), {"Tail": (14.0, 0, 0)})
CAMERA = dict(distance=900.0, height=200.0, target=(0, -20, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
VIEWS = [
    dict(ref="none.png", pose={"Root": (0, 0, -90)}, focus=(0, -20, -10), camera=dict(distance=820.0, height=30.0)),
    dict(ref="none.png", pose={}, focus=(0, -20, 0), camera=dict(distance=1.0, height=850.0)),
    dict(ref="none.png", pose={}, focus=(0, -150, 0), camera=dict(distance=640.0, height=80.0)),
]
SIDE_VIEW = 1
POSE_CAMERA = dict(distance=820.0, height=380.0, target=(0, -40, -10))
POSE_TESTS = [
    ("AT REST, WEARY", {"Root": (0, 0, 30)}),
    ("GUARD", pose({"Root": (0, 0, 30)}, guard(1.0), arms_up(1.0), eyes(H.BossEye.wide))),
    ("CLUB STRIKE", pose({"Root": (0, 0, 30)}, arms_up(0.6), club_strike(), eyes(H.BossEye.wide))),
    ("SWIM", pose({"Root": (0, 0, 30)}, SWIM)),
    ("EXHAUSTED", pose({"Root": (0, 0, 30)}, stalks(-1.0), antennae(-1.2), eyes(lambda e: e.blink(True, False)))),
    ("SPIRAL TURN", pose({"Root": (0, 0, 30)}, H.spread(["Abd1", "Abd2", "Abd3", "Abd4"], 60.0), {"Tail": (0, 0, 20)})),
]
HERO = dict(pose=pose({"Root": (-4, 0, 26)}, arms_up(0.45), eyes(lambda e: e.gaze(0.2, 0.3))),
            focus=(0, -130, 20), camera=dict(distance=760.0, height=420.0), phone_px=(96, 48))
FOLLOW = dict(pose={"Root": (0, 0, 180)}, focus=(0, -60, 20), camera=dict(distance=620.0, height=420.0))
_FACE = (0.0, -262.0, 50.0)
EXPRESSIONS = dict(base_pose={"Root": (-4, 0, 20)}, focus=_FACE, camera=dict(distance=230.0, height=40.0),
                   items=[("WEARY (REST)", {}), ("BLINK", eyes(lambda e: e.blink())),
                          ("ALERT", pose(eyes(H.BossEye.wide), stalks(1.0), antennae(1.0))),
                          ("LOOK AHEAD", eyes(lambda e: e.gaze(1.0))),
                          ("EXHAUSTED", pose(eyes(lambda e: e.blink(True, False)), stalks(-1.0), antennae(-1.2))),
                          ("BLAST", pose(eyes(H.BossEye.wide), stalks(1.0)))])
DETAILS = [
    dict(label="THE FACE ON ITS BACK", pose={}, focus=(0, -175, 60), camera=dict(distance=60.0, height=380.0)),
    dict(label="EYES ON STALKS", pose={"Root": (0, 0, 26)}, focus=(0, -255, 40), camera=dict(distance=300.0,
                                                                                               height=40.0)),
    dict(label="CLAWS AND CLUBS", pose={"Root": (0, 0, 50)}, focus=(0, -180, -50), camera=dict(distance=360.0,
                                                                                                 height=-40.0)),
    dict(label="SCARS AND WOUNDS", pose={"Root": (0, 0, 150)}, focus=(30, -130, 60), camera=dict(distance=300.0,
                                                                                                   height=160.0)),
    dict(label="CYLINDER AND LEGS", pose={"Root": (0, 0, -90)}, focus=(0, 60, -10), camera=dict(distance=460.0,
                                                                                                  height=40.0)),
    dict(label="FROM BELOW", pose={"Root": (0, 0, 30)}, focus=(0, -40, -40), camera=dict(distance=640.0,
                                                                                          height=-420.0)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'turtle',
 'flesh': 'pearl',
 'palette': {'bone': (217, 227, 200), 'bone_dark': (191, 163, 106)},
 'view': {'turn': (22, 0, 30), 'back': (22, 0, -60), 'height': 0.2}}
