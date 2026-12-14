"""Write the game's src/shared/Swim/SharkFaces.luau: each player shark's face rig, for the passive face (SharkFace).

    python prototypes/shark-viewer/tools/export.py      # first, if the sharks were rebuilt
    python prototypes/shark-swim/tools/make_faces.py

Everything is in the export's space, as SharkRigs is (+Y up, the snout towards +Z, studs as built), from two
sources that must agree:

- The swim viewer's export (prototypes/shark-viewer/models/manifest.json) has every face bone's head and tail. An
  eye bone points out of its eye, a blink lid's bone points along its eye's up, and a closed lid sits exactly where
  the resting lid's bone does, in front of the eye (studkit.shark: Shark.rig and Shark.lids), so the lids' travel
  comes from the bones themselves.
- Each shark's recipe (art/models/<name>/recipe.py, which loads in plain Python) has the rest: how far the iris
  can slide (gaze_max), where it rests, the head's normal at each brow (the axis the brow swings about), the angry
  and happy brow angles, the wide-eyed move of the resting lids and the smile's move of the mouth corners.

The eye and brow directions are taken from both and checked against each other; a shark whose two disagree fails.
"""
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MANIFEST = os.path.join(ROOT, "prototypes", "shark-viewer", "models", "manifest.json")
OUT = os.path.join(ROOT, "src", "shared", "Swim", "SharkFaces.luau")
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stud-model", "scripts"))

SNOUT = (0.0, 0.0, 1.0)  # the export's forward


def gl(v):
    """Blender's model space (Z up, the snout towards -Y) to the export's (Y up, the snout towards +Z)."""
    return (v[0], v[2], -v[1])


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(v):
    length = math.sqrt(dot(v, v))
    return tuple(x / length for x in v)


def num(x):
    s = "%.4f" % x
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def vec(v):
    return "{ %s }" % ", ".join(num(x) for x in v)


def geo_mul(v, k):
    return tuple(x * k for x in v)


def recipe(name):
    path = os.path.join(ROOT, "art", "models", name, "recipe.py")
    spec = importlib.util.spec_from_file_location("recipe_" + name.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.SHARK


def same(a, b, what, name, problems, tol=0.02):
    if dot(norm(a), norm(b)) < 1 - tol:
        problems.append("%s: %s differs between the bones and the recipe (cos %.3f)" % (name, what, dot(norm(a), norm(b))))


def face(name, bones, problems):
    shark = recipe(name)
    k = shark.scale
    out = {"eyes": {}, "lids": {}, "wide": {}, "brows": {}, "smile": {}}
    for s, L in ((1, "L"), (-1, "R")):
        eye, upper, lower, rest = (bones.get(n + L) for n in ("Eye", "LidUpper", "LidLower", "LidRest"))
        if not (eye and upper and lower and rest):
            problems.append("%s: no eye rig on side %s" % (name, L))
            continue
        o = norm(sub(eye["tail"], eye["head"]))
        v = norm(sub(upper["tail"], upper["head"]))
        u = cross(v, o)
        _base, ru, rv, ro = shark.eye_frame(s)
        same(o, gl(ro), "eye %s's facing" % L, name, problems)
        same(v, gl(rv), "eye %s's up" % L, name, problems)
        out["eyes"][L] = {
            "o": o,
            "u": u,
            "v": v,
            "gazeMax": shark.gaze_max * k,
            "rest": shark.gaze,
            "toward": 1 if dot(u, SNOUT) >= 0 else -1,
        }
        for lid in (upper, lower):
            out["lids"][("LidUpper" if lid is upper else "LidLower") + L] = sub(rest["head"], lid["head"])
        out["wide"]["LidRest" + L] = gl(shark.wide(L)["LidRest" + L]["loc"])
        brow = bones.get("Brow" + L)
        if brow:
            pose = shark.brows(1.0)["Brow" + L]["axes"][0]
            c, n, _d = shark.brow_frame(s)
            # A brow may be turned on the skin by its recipe, so check it lies flat across the head's normal there
            # (the axis it swings about) and sits where the recipe has it, rather than matching its direction.
            along = norm(sub(brow["tail"], brow["head"]))
            if abs(dot(along, norm(gl(n)))) > 0.1:
                problems.append("%s: brow %s doesn't lie flat on the head (cos %.3f)" % (name, L, dot(along, norm(gl(n)))))
            if math.dist(brow["head"], gl(geo_mul(c, k))) > 0.05 * k:
                problems.append("%s: brow %s's centre differs between the bones and the recipe" % (name, L))
            out["brows"]["Brow" + L] = {"axis": gl(n), "sign": 1 if pose[1] > 0 else -1}
        for lip in ("Upper", "Lower"):
            bone = "Mouth" + lip + L
            if bone in bones:
                out["smile"][bone] = gl(shark.smile(1.0, L)[bone]["loc"])
    # The recipe's own check of its lids' travel against the bones'.
    for bone, move in shark.lids(upper=True, lower=True).items():
        if bone in out["lids"] and math.dist(gl(move["loc"]), out["lids"][bone]) > 0.01 * k:
            problems.append("%s: %s's travel differs between the bones and the recipe" % (name, bone))
    out["angry"] = max(6.0, 22.0 + min(0.0, shark.brow_tilt))
    out["happy"] = -12.0
    return out


def main():
    sharks = json.load(open(MANIFEST))["sharks"]
    problems = []
    lines = [
        "--!strict",
        "-- Generated by prototypes/shark-swim/tools/make_faces.py from the swim viewer's export and each shark's recipe:",
        "-- don't edit, rerun it. Each player shark's face rig in the export's space (+Y up, the snout towards +Z, studs",
        "-- as built), for SharkFace. eyes: each eye's facing (o), side (u) and up (v), how far its iris can slide",
        "-- (gazeMax, studs), its resting gaze (ahead, up, shares of gazeMax) and which way along u is towards the snout.",
        "-- lids: each blink lid's move from hidden to closed. wide: each resting lid's move back into the head, eyes wide.",
        "-- brows: the axis each brow swings about and the sign that drops its front end (the angry V); angry and happy are",
        "-- the brow angles for those faces, degrees. smile: each mouth corner's move for a full smile.",
        "",
        "export type Eye = { o: { number }, u: { number }, v: { number }, gazeMax: number, rest: { number }, toward: number }",
        "export type Face = {",
        "\teyes: { [string]: Eye },",
        "\tlids: { [string]: { number } },",
        "\twide: { [string]: { number } },",
        "\tbrows: { [string]: { axis: { number }, sign: number } },",
        "\tsmile: { [string]: { number } },",
        "\tangry: number,",
        "\thappy: number,",
        "}",
        "",
        "local faces: { [string]: Face } = {",
    ]
    for s in sharks:
        f = face(s["name"], s["bones"], problems)
        lines.append('\t["%s"] = {' % s["name"])
        lines.append("\t\teyes = {")
        for L, e in f["eyes"].items():
            lines.append("\t\t\t%s = { o = %s, u = %s, v = %s, gazeMax = %s, rest = %s, toward = %d }," % (
                L, vec(e["o"]), vec(e["u"]), vec(e["v"]), num(e["gazeMax"]), vec(e["rest"]), e["toward"]))
        lines.append("\t\t},")
        for key in ("lids", "wide", "smile"):
            lines.append("\t\t%s = {" % key)
            for bone, move in f[key].items():
                lines.append("\t\t\t%s = %s," % (bone, vec(move)))
            lines.append("\t\t},")
        lines.append("\t\tbrows = {")
        for bone, b in f["brows"].items():
            lines.append("\t\t\t%s = { axis = %s, sign = %d }," % (bone, vec(b["axis"]), b["sign"]))
        lines.append("\t\t},")
        lines.append("\t\tangry = %s," % num(f["angry"]))
        lines.append("\t\thappy = %s," % num(f["happy"]))
        lines.append("\t},")
    lines += ["}", "", "return faces", ""]
    if problems:
        print("\n".join(problems))
        raise SystemExit("not written: the bones and the recipes disagree")
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    stylua = os.environ.get("STYLUA") or shutil.which("stylua") or os.path.expanduser("~/.rokit/bin/stylua.exe")
    if os.path.exists(stylua):
        subprocess.run([stylua, OUT], check=True)
    print("wrote %s: %d sharks" % (os.path.relpath(OUT, ROOT), len(sharks)))


main()
