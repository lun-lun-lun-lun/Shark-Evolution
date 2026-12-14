"""Export the player sharks' builds to models/ for the swim viewer, and write models/manifest.json.

    python tools/export.py                 # every player shark that has a build
    python tools/export.py great-white mako-shark

Needs each shark built first (the stud-model skill's build writes art/models/<name>/build/<name>.blend). Runs Blender
once for the whole list. Each shark lands as <name>.glb and as <name>.gltf.json, the same glTF with its binary data
embedded as base64: the published artifact serves .json but not .glb, and three.js loads either. models/ is generated
and not committed.
"""
import base64
import glob
import json
import os
import re
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWER = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(VIEWER, "..", ".."))
OUT = os.path.join(VIEWER, "models")
BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe")
TIERS = ["S", "M", "L", "XL", "XXL", "???"]
CHAIN = ["Root", "Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Tail"]


def model_dir(name):
    return os.path.join(ROOT, "art", "models", name)


def player_sharks():
    out = []
    for path in glob.glob(os.path.join(ROOT, "art", "models", "*", "build", "report.json")):
        rep = json.load(open(path))
        if rep["stats"].get("creature_class") == "player":
            out.append(os.path.basename(os.path.dirname(os.path.dirname(path))))
    return sorted(out)


def tier(name):
    src = open(os.path.join(model_dir(name), "recipe.py"), encoding="utf-8").read()
    m = re.search(r"^SCALE\s*=\s*[0-9.]+\s*#\s*(XXL|XL|L|M|S|\?\?\?)\b", src, re.M)
    if m:
        return m.group(1)
    if re.search(r"^SCALE\s*=", src, re.M):
        return "???"  # scaled past XXL without a tier name: the secret tier
    return "S"  # drawn and built at the template's size


def version(name):
    path = os.path.join(model_dir(name), "feedback.md")
    if not os.path.exists(path):
        return None
    vs = [int(v) for v in re.findall(r"\*\*v(\d+)\b", open(path, encoding="utf-8").read())]
    return max(vs) if vs else None


def embed(glb_path, out_path):
    """A .glb as one glTF JSON file with its buffer embedded as a data URI (its images point into that buffer)."""
    data = open(glb_path, "rb").read()
    assert data[:4] == b"glTF", glb_path
    pos, doc, binary = 12, None, b""
    while pos < len(data):
        size, kind = struct.unpack_from("<I4s", data, pos)
        chunk = data[pos + 8:pos + 8 + size]
        if kind == b"JSON":
            doc = json.loads(chunk)
        elif kind == b"BIN\x00":
            binary = chunk
        pos += 8 + size
    doc["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(binary).decode("ascii")
    json.dump(doc, open(out_path, "w"), separators=(",", ":"))
    return os.path.getsize(out_path)


def label(name):
    return name.replace("-", " ").capitalize()


def main():
    names = sys.argv[1:] or player_sharks()
    os.makedirs(OUT, exist_ok=True)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "export_glb_blender.py"),
                        "--", OUT] + names, capture_output=True, text=True, cwd=ROOT)
    lines = (r.stdout + r.stderr).splitlines()
    for line in lines:
        if line.startswith(("EXPORTED", "EXPORT_FAILED")):
            print(line)
    if r.returncode:
        print("\n".join(lines[-20:]))
        sys.exit(r.returncode)
    path = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(path)) if os.path.exists(path) else {"sharks": []}
    known = {s["name"]: s for s in manifest["sharks"]}
    for name in names:
        bones_path = os.path.join(OUT, name + ".bones.json")
        if not os.path.exists(bones_path):
            continue
        rig = json.load(open(bones_path))
        missing = [b for b in CHAIN if b not in rig["bones"]]
        if missing:
            print("skipped %s: no %s bone" % (name, ", ".join(missing)))
            continue
        rep = json.load(open(os.path.join(model_dir(name), "build", "report.json")))
        size = embed(os.path.join(OUT, name + ".glb"), os.path.join(OUT, name + ".gltf.json"))
        known[name] = dict(name=name, label=label(name), tier=tier(name), version=version(name),
                           triangles=rep["stats"]["triangles"], size_studs=rep["stats"]["size_studs"],
                           file=name + ".gltf.json", bytes=size, box=rig["box"], bones=rig["bones"])
    order = sorted(known.values(), key=lambda s: (TIERS.index(s["tier"]), s["size_studs"]["y"]))
    json.dump({"sharks": order}, open(path, "w"), indent=1)
    print("manifest: %d sharks, %.1f MB of models" % (len(order), sum(s["bytes"] for s in order) / 1e6))


main()
