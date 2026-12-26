"""Moves a mob that is split into bones: each bone is a model (and in the game an item display) of its own, so the game
glides it from one position to the next instead of swapping whole bodies.

    python .claude/skills/minecraft-model/scripts/rig.py tools/ref_models/goblin.json --out DIR      film strips of every animation

A spec with "rig" is built by mobmodel.py as one model per bone, its pivot in the middle of the model:
  "bones": {name: {"pivot": [x, y, z], "parent": bone, "parts": [part names], "group": the group it replaces}}
     "center": [x, y, z] when the part is too long to have its pivot in the middle of its model (which reaches 24 units each way).
     "joint": [x, y, z] when the part is drawn somewhere else than it sits (a long tail, drawn lying down): the point of its
     parent, as the parent is drawn, where its pivot goes.
     "like": bone when it looks the same as another bone (an octopus's arms): it uses that one's model, at its own "joint".
     Without "group" the bone keeps the angle its groups have in the spec, and its keys turn it from there.
     The first bone takes every part no other bone names. A bone with "parts": [] only carries others (the root).
  "view": [width, height, middle height] of the film strips, for something bigger than a goblin.
  "anims": {name: {"len": ticks, "every": ticks between two steps (or the list of ticks they start at), "loop": true, "keys": {tick: {bone: [pitch, yaw, roll], "bone.move": [x, y, z]}}}}
     Degrees and model units. Pitch forward is positive for a body, negative for an arm or leg. What a key leaves out glides
     between the keys that do name it. In between, `at` draws a smooth curve. One step may not turn a bone by more than about
     160 degrees: the game takes the shortest way round.
tools/gen_mob_anim.py writes the same movement as data pack functions.
"""
from __future__ import annotations
import argparse, math, os
import numpy as np
from PIL import Image, ImageDraw


def turn(p, y, r):
    """Rotation matrix: roll first, then pitch, then yaw."""
    (cx, sx), (cy, sy), (cz, sz) = ((math.cos(math.radians(v)), math.sin(math.radians(v))) for v in (p, y, r))
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


def at(anim, track, t):
    """One track (a bone's angles, or its .move) at tick t: a curve through its keys that never overshoots them."""
    ks = sorted((float(k), np.array(v[track], float)) for k, v in anim["keys"].items() if track in v)
    if not ks: return np.zeros(3)
    n = anim["len"]
    if anim.get("loop"): t %= n; ks = [(ks[-1][0] - n, ks[-1][1])] + ks + [(ks[0][0] + n, ks[0][1])]; pre, post = (ks[-3][0] - n, ks[-3][1]) if len(ks) > 3 else ks[0], (ks[2][0] + n, ks[2][1]) if len(ks) > 3 else ks[-1]
    else: pre, post = ks[0], ks[-1]
    if t <= ks[0][0]: return ks[0][1]
    if t >= ks[-1][0]: return ks[-1][1]
    i = max(j for j in range(len(ks)) if ks[j][0] <= t); (t0, a), (t1, b) = ks[i], ks[i + 1]; (tp, p), (tn, q) = ks[i - 1] if i else pre, ks[i + 2] if i + 2 < len(ks) else post
    def slope(tl, l, tm, m, tr, r):                        # flat at a turning point, else the gentler side counts most
        if tm == tl or tr == tm: return np.zeros(3)
        u, v = (m - l) / (tm - tl), (r - m) / (tr - tm); return np.where(u * v <= 0, 0, 2 * u * v / np.where(u + v == 0, 1, u + v))
    m0, m1 = slope(tp, p, t0, a, t1, b), slope(t0, a, t1, b, tn, q); h = t1 - t0; s = (t - t0) / h
    return (2 * s**3 - 3 * s**2 + 1) * a + (s**3 - 2 * s**2 + s) * h * m0 + (3 * s**2 - 2 * s**3) * b + (s**3 - s**2) * h * m1


def pose(rig, name, t):
    """Every bone's rotation matrix and where its pivot is, at one tick of an animation."""
    out, anim = {}, rig["anims"][name]
    def place(b):
        if b in out: return out[b]
        v = rig["bones"][b]; o = np.array(v["pivot"], float); R, m = turn(*at(anim, b, t)), at(anim, b + ".move", t)
        if v.get("parent"): PR, pp = place(v["parent"]); out[b] = (PR @ R, pp + PR @ (np.array(v.get("joint", o), float) - np.array(rig["bones"][v["parent"]]["pivot"], float) + m))
        else: out[b] = (R, o + m)
        return out[b]
    for b in rig["bones"]: place(b)
    for b, v in rig["bones"].items():                      # a model that is not centred on its pivot
        if "center" in v: R, p = out[b]; out[b] = (R, p + R @ (np.array(v["center"], float) - np.array(v["pivot"], float)))
    return out


def steps(anim):
    """(tick a step starts at, the tick it glides to) for the whole animation."""
    e = anim["every"]
    if isinstance(e, list): return list(zip(e, e[1:] + [anim["len"]]))
    return [(k, min(k + e, anim["len"])) for k in range(0, anim["len"], e)]


def quat(R):
    """x, y, z, w of a rotation matrix."""
    w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2; x, y, z = (math.sqrt(max(0, 1 + s @ np.diag(R))) / 2 for s in np.array([[1, -1, -1], [-1, 1, -1], [-1, -1, 1]]))
    if w > 1e-3: return [float(v) for v in (math.copysign(x, R[2, 1] - R[1, 2]), math.copysign(y, R[0, 2] - R[2, 0]), math.copysign(z, R[1, 0] - R[0, 1]), w)]
    if x >= max(y, z): return [float(v) for v in (x, math.copysign(y, R[0, 1]), math.copysign(z, R[0, 2]), w)]
    if y >= z: return [float(v) for v in (math.copysign(x, R[0, 1]), y, math.copysign(z, R[1, 2]), w)]
    return [float(v) for v in (math.copysign(x, R[0, 2]), math.copysign(y, R[1, 2]), z, w)]


def assembled(models, rig, name, t):
    """The bones put together as they stand at one tick, for sheet.render."""
    now = pose(rig, name, t); return [{**e, "_at": (now[b][0], now[b][1], np.array([8.0, 8, 8]))} for b, v in rig["bones"].items() for e in models.get("_" + v.get("like", b), ())]


def strips(spec, models, tex, out, n=10):
    from sheet import render
    w, h, mid = spec["rig"].get("view", (24, 30, 12.5)); scale = 264 / w
    for name, a in spec["rig"]["anims"].items():
        ts = [a["len"] * i / (n if a.get("loop") else n - 1) for i in range(n)]; W, H = 264, int(h * scale); im = Image.new("RGB", (n * W, 2 * H)); d = ImageDraw.Draw(im)
        for i, t in enumerate(ts):
            e = assembled(models, spec["rig"], name, t)
            for r, yaw in enumerate((-35, -90)): im.paste(render(e, tex, yaw, 8, scale=scale, size=(W, H), center=(8, mid, 8)), (i * W, r * H))
            d.text((i * W + 6, 6), f"{name} {t:.1f}", fill=(220, 220, 220))
        im.save(f"{out}/{spec['name']}_{name}.png")


if __name__ == "__main__":
    import mobmodel, refmodel
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--out", required=True); o = ap.parse_args()
    s = refmodel.load(o.spec); os.makedirs(o.out, exist_ok=True); strips(s, *mobmodel.build(s), o.out); print("wrote", ", ".join(s["rig"]["anims"]))
