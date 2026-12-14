"""Skinning weight helpers. Weights are {bone_name: weight} dicts."""


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def normalize(w, max_influences=4):
    items = sorted(((b, v) for b, v in w.items() if v > 1e-4), key=lambda kv: -kv[1])[:max_influences]
    total = sum(v for _, v in items)
    if total <= 0:
        raise ValueError("vertex with no weight")
    return {b: v / total for b, v in items}


def chain(y, bones, joints, blend=0.2):
    """Weight along a bone chain laid out in +Y order.

    bones:  names in +Y order, e.g. ["Head", "Chest", "Spine1", ..., "Tail"]
    joints: the Y of each boundary between consecutive bones (len(bones) - 1)
    blend:  half-width of the blend zone around each joint, in studs, or a
            list with one per joint
    """
    for i, j in enumerate(joints):
        b = blend[i] if isinstance(blend, (list, tuple)) else blend
        if abs(y - j) < b:
            t = smoothstep((y - (j - b)) / (2.0 * b))
            return normalize({bones[i]: 1.0 - t, bones[i + 1]: t})
    k = sum(1 for j in joints if y >= j)
    return {bones[k]: 1.0}


def mix(*pairs):
    """Blend weight dicts: mix((w1, 0.3), (w2, 0.7))."""
    out = {}
    for w, f in pairs:
        for b, v in w.items():
            out[b] = out.get(b, 0.0) + v * f
    return normalize(out)


def ramp(s, s0, s1):
    """0 below s0, 1 above s1, smooth in between."""
    return smoothstep((s - s0) / (s1 - s0))
