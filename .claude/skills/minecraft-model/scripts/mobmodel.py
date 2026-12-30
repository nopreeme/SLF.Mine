"""Builds a painted 3D mob (or any rounded thing) from a spec: rounded bodies, tapering limbs, cut-out ears and cloth.

    python .claude/skills/minecraft-model/scripts/mobmodel.py tools/ref_models/vorpal_bunny.json --ref art.png --out DIR [--bake tools/ref_models/baked]

The model faces +z, stands on y = 0 and is centred on x = z = 8 (coordinates must stay within -16..32). +x is the mob's own
left, the viewer's right when it faces you. Parts:
  {"blob": [cx, cy, cz], "r": [rx, ry, rz], "step": 1.2}         a rounded body, built from slabs `step` high
  {"rows": [[y, half_x, half_z, cx, cz], ...], "step": 1}        a limb or neck: cross-sections joined up, `soft` rounds corners
  {"plate": [[a, b], ...], "axis": "z", "at": 8, "d": 1, "cell": 0.6}   an outline with thickness; axis z: (x, y), axis x: (z, y), axis y: (x, z)
  {"box": [x0, y0, z0, x1, y1, z1]}
  {"rows": [[z, half_x, half_y, cx, cy], ...], "along": "z"}     the same as a limb, but lying down: a fish, a muzzle, a tail
  {"tube": [[z, y, half_x, half_y], ...]}                        a bent body (a snake's neck), one straight link per pair of points;
                                                                 a fifth number moves it sideways (a horn that bends outwards)
A plate with "flat": true has no edges (two faces in all: teeth, thin hair); "rim": [width, amount] shades it along its outline;
"whole": true drops loose cubes at thin tips.
"ring": 3 makes a blob, limb or tube rounder. "scales": {"pal", "edge", "period", "size"} paints snake skin: diamond scales on
the back, a banded belly in `pal` up to `edge` degrees from straight down.
Each has name, pal, and optionally group (turned as one by "groups": {name: {"axis", "angle", "pivot"}}; "poses" gives
other angles for a second model on the same texture; {"carry": p, "to": q} instead of a pivot also moves point p to q;
{"follow": group, "carry": p, "angle"} is held at point p by another group), base / light (brightness, contrast), fur (streaks), mirror (a copy on
the other side, named <name>_m). "sides" (whole spec, about 0.15) lightens sides and back, which the
game darkens by itself. "rig" splits it into moving bones (rig.py; a part can name its "bone" itself). "decals" are drawn onto parts from one side ("sides": left and right alike): {"on", "from",
"poly" | "oval" | "line", "pal", "level"}.
"""
from __future__ import annotations
import argparse, json, math, os
import numpy as np
from PIL import Image, ImageDraw
from refmodel import rgb, rects, load, segdist
from sheet import turned

F = {"south": (2, 1), "north": (2, -1), "east": (0, 1), "west": (0, -1), "up": (1, 1), "down": (1, -1)}
VIEW = {"front": ((0, 1), 1, (2, 1)), "back": ((0, 1), 1, (2, -1)), "left": ((2, 1), 1, (0, 1)), "right": ((2, 1), 1, (0, -1)), "sides": ((2, 1), 1, (0, 0)), "top": ((0, 2), 1, (1, 1)), "bottom": ((0, 2), 1, (1, -1))}


def biggest(m):
    """Only the largest connected piece of a mask: thin tips otherwise leave loose cubes behind."""
    left, best = m.copy(), np.zeros_like(m)
    while left.any():
        a = np.zeros_like(m); a[tuple(np.argwhere(left)[0])] = True
        while True:
            q = np.pad(a, 1); b = left & (a | q[2:, 1:-1] | q[:-2, 1:-1] | q[1:-1, 2:] | q[1:-1, :-2])
            if (b == a).all(): break
            a = b
        left &= ~a
        if a.sum() > best.sum(): best = a
    return best


def inside(P, poly):
    """Which points (n, 2) are inside a polygon."""
    c = np.zeros(len(P), bool); x, y = P.T
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ay != by: c ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return c


def links(p):
    """A tube's straight links, each lying along z and turned into place by a group of its own."""
    T, out, groups, s = np.array(p["tube"], float), [], {}, 0.0; d = T[1:, :2] - T[:-1, :2]; ln = np.hypot(*d.T); ang = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    for i in range(len(d)):
        (z, y), n, q = (T[i, :2] + T[i + 1, :2]) / 2, ln[i], {k: v for k, v in p.items() if k != "tube"}; g = f"{p['name']}{i}"
        more = [T[i + (j > 0), 3] * math.tan(math.radians(min(80, abs(ang[i] - ang[i + j])) / 2)) * 0.8 if 0 <= i + j < len(d) else 0 for j in (-1, 1)]
        odd = 0.05 * (i % 2)                               # links overlap at a bend: never in the same plane
        q.update(name=g, group=g, along="z", lit=True, s0=round(s - (z - n / 2), 3), rows=[[round(float(v), 3) for v in (z + e, T[j, 2] + odd, T[j, 3] + odd, T[j, 4] if T.shape[1] > 4 else p.get("x", 8), y)] for e, j in ((-n / 2 - more[0], i), (n / 2 + more[1], i + 1))])
        groups[g] = {"axis": "x", "angle": round(-ang[i], 2) or 0.1, "pivot": [p.get("x", 8), round(y, 3), round(z, 3)]}; out.append(q); s += n
    return out, groups


def expand(spec):
    """Mirrored copies become parts of their own (and groups turn the other way round)."""
    out, groups = [], dict(spec.get("groups", {})); poses = {k: dict(v) for k, v in spec.get("poses", {}).items()}
    def flip(g): return {**g, "angle": g["angle"] * (1 if g["axis"] == "x" else -1), "pivot": [16 - g["pivot"][0], *g["pivot"][1:]]}
    todo = []
    for p in spec["parts"]:
        if "tube" in p: q, g = links(p); todo += q; groups.update(g)
        else: todo.append(p)
    for p in todo:
        out.append(p)
        if not p.get("mirror"): continue
        q = {**p, "name": p["name"] + "_m"}
        if "blob" in q: q["blob"] = [16 - q["blob"][0], *q["blob"][1:]]
        if "rows" in q: q["rows"] = [[y, a, b, 16 - cx, cz] for y, a, b, cx, cz in q["rows"]]
        if "box" in q: b = q["box"]; q["box"] = [16 - b[3], b[1], b[2], 16 - b[0], b[4], b[5]]
        if "plate" in q:
            if q["axis"] == "x": q["at"] = 16 - q["at"]
            else: q["plate"] = [[16 - a, b] for a, b in q["plate"]]
        if "group" in q and "follow" not in groups[q["group"]]:      # (what follows another group turns about x: both sides alike)
            g = q["group"]; q["group"] = g + "_m"; groups.setdefault(g + "_m", flip(groups[g]))
            for v in poses.values():
                if g in v and g + "_m" not in v: v[g + "_m"] = flip({**groups[g], **v[g]})
        out.append(q)
    return out, groups, poses


def pivot_for(g):
    """{"carry": point, "to": point}: the pivot that turns the group by its angle AND brings `carry` to `to` (x-axis groups)."""
    if "carry" not in g: return g["pivot"]
    a = math.radians(g["angle"]); M = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); h, t = np.array(g["carry"][1:], float), np.array(g["to"][1:], float)
    return [g["carry"][0], *[round(float(v), 3) for v in np.linalg.solve(np.eye(2) - M, t - M @ h)]]


def stance(groups, over):
    """Every group's axis, angle and pivot in one pose. {"follow": "arm", "carry": point, "angle": a}: held by another group
    (an axe in a hand): it goes where that group takes the point, turned `a` further."""
    out = {}
    def depth(v): return 1 + depth(groups[v["follow"]]) if "follow" in v else 0
    for g, v in sorted(groups.items(), key=lambda q: depth(q[1])):
        r = {**v, **over.get(g, {})}
        if "follow" in r:
            h = out[r["follow"]]; a = math.radians(h["angle"]); (_, py, pz), (cx, cy, cz) = h["pivot"], r["carry"]; dy, dz = cy - py, cz - pz
            r["to"] = [cx, py + dy * math.cos(a) - dz * math.sin(a), pz + dy * math.sin(a) + dz * math.cos(a)]; r["axis"] = "x"; r["angle"] = r["angle"] + h["angle"] or 0.1
        out[g] = {"axis": r["axis"], "angle": r["angle"], "pivot": pivot_for(r)}
    return out


def solids(p):
    """A part as boxes (lo, hi) plus a function giving the smooth surface normal it stands for."""
    soft = p.get("soft", 0.32); ring = ((1, 0.38), (0.78, 0.76), (0.38, 1)) if p.get("ring") == 3 else ((1, 1 - soft), (1 - soft, 1)) if soft else ((1, 1),)
    if p.get("along") == "z":                              # lying down: build it standing, then swap y and z
        bs, nr = solids({k: v for k, v in p.items() if k != "along"}); sw = [0, 2, 1]
        return [([a[j] for j in sw], [b[j] for j in sw]) for a, b in bs], lambda P, nf: nr(P[:, sw], nf[:, sw])[:, sw]
    def slabs(rows, step):
        rows = sorted(rows); y0, y1 = rows[0][0], rows[-1][0]; n = max(1, round((y1 - y0) / step)); R = np.array(rows, float); out = []
        for i in range(n):
            a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; hx, hz, cx, cz = (np.interp((a + b) / 2, R[:, 0], R[:, j]) for j in (1, 2, 3, 4))
            for fx, fz in ring: out.append(((cx - hx * fx, a, cz - hz * fz), (cx + hx * fx, b, cz + hz * fz)))
        return out
    if "blob" in p:
        c, r = np.array(p["blob"], float), np.array(p["r"], float); e = p.get("power", 2.3); n = max(2, round(2 * r[1] / p.get("step", 1.2))); rows = []
        for i in range(n):
            t = abs((i + 0.5) / n * 2 - 1); k = (1 - t ** e) ** (1 / e); a = c[1] - r[1] + 2 * r[1] * i / n; rows.append((a, a + 2 * r[1] / n, r[0] * k, r[2] * k))
        bs = [((c[0] - x * fx, a, c[2] - z * fz), (c[0] + x * fx, b, c[2] + z * fz)) for a, b, x, z in rows for fx, fz in ring]
        return bs, lambda P, nf: (P - c) / r ** 2
    if "rows" in p:
        R = np.array(sorted(p["rows"]), float)
        def nrm(P, nf):
            v = [np.interp(P[:, 1], R[:, 0], R[:, j]) for j in (1, 2, 3, 4)]; e = 0.3; s = np.interp(P[:, 1] + e, R[:, 0], R[:, 1]) - np.interp(P[:, 1] - e, R[:, 0], R[:, 1])
            return np.stack([(P[:, 0] - v[2]) / v[0], -s / (2 * e), (P[:, 2] - v[3]) / v[1]], 1) + 0.25 * nf
        return slabs(p["rows"], p.get("step", 1.2)), nrm
    if "plate" in p:
        k = {"z": (0, 1, 2), "x": (2, 1, 0), "y": (0, 2, 1)}[p["axis"]]; c = p.get("cell", 0.6); Q = np.array(p["plate"], float); lo = Q.min(0); W, H = np.ceil((Q.max(0) - lo) / c - 1e-6).astype(int)
        gx, gy = np.meshgrid(lo[0] + (np.arange(W) + 0.5) * c, lo[1] + (np.arange(H) + 0.5) * c); m = inside(np.stack([gx.ravel(), gy.ravel()], 1), p["plate"]).reshape(H, W); bs = []
        if p.get("whole"): m = biggest(m)
        for x, y, w, h in rects(m):
            a, b = np.zeros(3), np.zeros(3); a[k[0]], b[k[0]] = lo[0] + x * c, lo[0] + (x + w) * c; a[k[1]], b[k[1]] = lo[1] + y * c, lo[1] + (y + h) * c; a[k[2]], b[k[2]] = p["at"] - p["d"] / 2, p["at"] + p["d"] / 2; bs.append((a, b))
        p["_mask"] = (m, k, lo, c); return bs, lambda P, nf: np.repeat(nf, len(P), 0)
    b = p["box"]; c, r = (np.array(b[:3]) + b[3:]) / 2, (np.array(b[3:]) - b[:3]) / 2 + 0.01
    return [(b[:3], b[3:])], lambda P, nf: nf + 0.5 * ((P - c) / r) ** 3


def skin(p, P, k, end):
    """Snake skin on something lying along z: which texels are belly, and how bright each one is."""
    c = p["scales"]; R = np.array(sorted(p["rows"]), float); rx, ry, cx, cy = (np.interp(P[:, 2], R[:, 0], R[:, j]) for j in (1, 2, 3, 4))
    s = P[:, 2] + p.get("s0", 0); a = np.degrees(np.arctan2(np.abs(P[:, 0] - cx) / rx, -(P[:, 1] - cy) / ry)); t, z = c.get("period", 4), c.get("size", 3); r = (rx + ry) / 2
    saw = np.abs((s / t) % 1 - 0.5) * 2; edge = c.get("edge", 75) + c.get("tip", 16) * (saw - 0.5); belly = a < edge; arc = np.radians(a) * r
    f = (s / t + 0.5 + 0.1 * np.cos(np.radians(a))) % 1; w = 0.36 / t; kb = k + 0.16 - 0.42 * (f < w) + 0.12 * ((f > w) & (f < 2.2 * w))
    u, v = (s / z + arc / z) % 1, (s / z - arc / z) % 1; cell = noise(np.stack([np.floor(s / z + arc / z), np.floor(s / z - arc / z), 0 * s], 1), 5)
    kg = k + 0.14 * (cell - 0.5) - 0.2 * ((u < 0.15) | (v < 0.15)) + 0.12 * ((u > 0.72) & (v > 0.6))
    row = (a - edge) * np.pi / 180 * r; kg = np.where(row < 1.9, k + 0.1 - 0.4 * (np.abs((s / t + 0.5) % 1 - 0.5) > 0.44) - 0.45 * (row < 0.34) - 0.3 * ((row > 1.6) & (row < 1.9)), kg)     # the big scales along the belly
    if end: return belly, k - 0.12                         # the end of a link: plain
    return belly, np.where(belly, kb, kg)


def noise(P, seed=0):
    q = np.floor(P).astype(np.int64); h = (q[:, 0] * 73856093 ^ q[:, 1] * 19349663 ^ q[:, 2] * 83492791 ^ seed * 2654435761) & 0xffffffff
    h = (h ^ h >> 13) * 1274126177 & 0xffffffff; return ((h ^ h >> 16) & 0xffff) / 65535


def build(spec):
    parts, groups, poses = expand(spec); den = spec.get("density", 3); pals = {k: np.array([rgb(c) for c in v]) for k, v in spec["palettes"].items()}
    faces = []; els = []; L = np.array([0, 0.8, 0.6]); allb = []
    for i, p in enumerate(parts):
        bs, nrm = solids(p); allb += [(p.get("group"), i, np.array(a, float), np.array(b, float), nrm) for a, b in bs]
    lo, hi = np.array([b[2] for b in allb]), np.array([b[3] for b in allb]); grp = np.array([str(b[0]) for b in allb]); own = np.array([b[1] for b in allb])
    def covered(P, mask):                                  # which points are inside any of the masked boxes
        o = np.zeros(len(P), bool)
        for a, b in zip(lo[mask], hi[mask]): o |= ((P > a) & (P < b)).all(1)
        return o
    def turns(over):                                       # each group's rotation matrix and pivot in one pose
        T = {"None": (np.eye(3), np.zeros(3))}
        for g, r in stance(groups, over).items(): T[g] = (np.array(turned({"rotation": {"axis": r["axis"], "angle": r["angle"], "origin": [0, 0, 0]}}, list(np.eye(3)))).T, np.array(r["pivot"], float))
        return T
    stances = [turns(over) for over in [{}] + list(poses.values())]
    rig = spec.get("rig"); bone = [p.get("bone") or next((b for b, v in rig["bones"].items() if p["name"] in v.get("parts", ())), next(b for b, v in rig["bones"].items() if "parts" not in v)) if rig else None for p in parts]
    limb = np.array([str(bone[i]) for i in own])
    held = {b: turns({v["group"]: {"angle": 0}} if "group" in v else {}) for b, v in rig["bones"].items()} if rig else {}     # how each bone's model stands (posed, below)
    def buried(P, g, i):                                   # inside some part in every pose: never seen
        near = limb == str(bone[i]) if rig else np.ones(len(limb), bool)     # bones may turn any way: only the same bone hides something
        for T in [held[bone[i]]] if rig else stances:
            M, o = T[str(g)]; Q = (P - o) @ M.T + o; hid = np.zeros(len(P), bool)
            for h in set(grp[near]): m, c = T[h]; hid |= covered((Q - c) @ m + c, near & (grp == h))
            if not hid.all(): return False
        return True
    def shade(P, nf, p, i, nrm, same):
        N = nrm(P, nf); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6) * 0.8 + nf * 0.2
        W = N @ stances[0][str(p.get("group"))][0].T if p.get("lit") else N     # a tube is turned a lot: light it as it stands
        k = p.get("base", 0.55) + p.get("light", 0.34) * (W @ L) + spec.get("sides", 0) * np.maximum(np.abs(N[:, 0]), -N[:, 2])
        for d, amt in ((0.5, 0.12), (1.2, 0.09)): k -= amt * covered(P + (N + nf) * d * 0.6, same & (own != i))     # dark where parts meet
        if p.get("fur"):
            q = P * den; q[:, 1] = q[:, 1] / 2.5 + 7 * noise(np.stack([q[:, 0], 0 * q[:, 0], q[:, 2]], 1), 3); r = noise(q, 1); k += p["fur"] * ((r > 0.8) * 1.0 - (r < 0.2))
        if p.get("rim"): w, amt = p["rim"]; k_ = {"z": (0, 1), "x": (2, 1), "y": (0, 2)}[p["axis"]]; q = [list(v) for v in p["plate"]]; k = k + amt * (segdist(P[:, k_[0]], P[:, k_[1]], q + q[:1]) < w)
        if "scales" in p: belly, k = skin(p, P, k, abs(nf[0, 2]) > 0.5)
        pal = pals[p["pal"]]; col = pal[np.clip(np.round(k * (len(pal) - 1)), 0, len(pal) - 1).astype(int)].copy()
        if "scales" in p: pb = pals[p["scales"]["pal"]]; col[belly] = pb[np.clip(np.round(k * (len(pb) - 1)), 0, len(pb) - 1).astype(int)][belly]
        base = p["name"][:-2] if p["name"].endswith("_m") else p["name"]
        for q in spec.get("decals", []):
            if p["name"] not in q["on"] and not (base in q["on"] and base != p["name"]): continue
            (c0, c1), _, (dax, dsg) = VIEW[q["from"]]; ok = (N[:, dax] * dsg if dsg else np.abs(N[:, 0])) > q.get("facing", 0.12)
            if not ok.any(): continue
            m = np.zeros(len(P), bool)
            for mir in ((False, True) if q.get("mirror") else (p["name"] != base,)):
                R = P[:, [c0, c1]].copy()
                if mir and c0 == 0: R[:, 0] = 16 - R[:, 0]
                if "poly" in q: m |= inside(R, q["poly"])
                elif "oval" in q: x, y, rx, ry = q["oval"]; m |= ((R[:, 0] - x) / rx) ** 2 + ((R[:, 1] - y) / ry) ** 2 <= 1
                else: m |= segdist(R[:, 0], R[:, 1], q["line"]) <= q.get("w", 0.35) / 2
            m &= ok; dp = pals[q["pal"]]; lv = k + q.get("level", 0) if "at" not in q else np.full(len(P), q["at"])
            col[m] = dp[np.clip(np.round(lv * (len(dp) - 1)), 0, len(dp) - 1).astype(int)][m]
        return col
    def add(a, b, name, g, i, nrm, w=None, h=None, cut=None):
        """One face of a box, painted; cut(P) says which of its texels exist (a cut-out)."""
        p = parts[i]; ax, sg = F[name]; u, v = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; w, h = w or max(1, round((b[u] - a[u]) * den)), h or max(1, round((b[v] - a[v]) * den))
        s, t = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h); s, t = s.ravel(), t.ravel(); P = np.zeros((w * h, 3)); P[:, ax] = b[ax] if sg > 0 else a[ax]
        P[:, u] = b[u] - s * (b[u] - a[u]) if name in ("north", "east") else a[u] + s * (b[u] - a[u])
        P[:, v] = (a[v] + t * (b[v] - a[v])) if name == "up" else b[v] - t * (b[v] - a[v])
        nf = np.zeros((1, 3)); nf[0, ax] = sg; on = cut(P) if cut else np.ones(len(P), bool)
        if not on.any() or buried(P[on] + nf * 0.02, g, i): return
        c = np.zeros((w * h, 4), np.uint8); c[:, :3] = shade(P, nf, p, i, nrm, grp == str(g)); c[:, 3] = 255 * on
        l, u_ = [round(float(q), 3) for q in a], [round(float(q), 3) for q in b]
        assert rig or min(l) >= -16 and max(u_) <= 32, (p["name"], l, u_)     # (a rig: each bone is checked by itself)
        l[ax] = u_[ax] = (u_ if sg > 0 else l)[ax]; els.append({"from": l, "to": u_, "faces": {name: {"_c": c.reshape(h, w, 4)}}, "_g": (g, bone[i])})
    done = set()
    for g, i, a, b, nrm in allb:
        if "_mask" not in parts[i]:
            for name in F: add(a, b, name, g, i, nrm)
        elif i not in done:                                # a cut-out: two sides, then its edges a whole row or column at a time
            done.add(i); m, k, o, c = parts[i]["_mask"]; mine = own == i; A, B = lo[mine].min(0), hi[mine].max(0); (H, W), px = m.shape, max(1, round(c * den)); q = np.pad(m, 1)
            def cell(P): x = np.clip(np.floor((P[:, k[0]] - o[0]) / c + 1e-6).astype(int), 0, W - 1); y = np.clip(np.floor((P[:, k[1]] - o[1]) / c + 1e-6).astype(int), 0, H - 1); return x, y
            for name, (ax, sg) in F.items():
                if ax == k[2]: add(A, B, name, g, i, nrm, W * px, H * px, cut=lambda P: m[cell(P)[1], cell(P)[0]]); continue
                if parts[i].get("flat"): continue
                along = ax == k[0]; edge = m & ~(q[1:-1, 2:] if sg > 0 else q[1:-1, :-2]) if along else m & ~(q[2:, 1:-1] if sg > 0 else q[:-2, 1:-1])
                for j in np.where(edge.any(0 if along else 1))[0]:
                    r = np.where(edge[:, j] if along else edge[j])[0]; a_, b_ = A.copy(), B.copy(); f, s0 = (k[1], o[1]) if along else (k[0], o[0])
                    a_[f], b_[f] = s0 + r[0] * c, s0 + (r[-1] + 1) * c; a_[ax] = (o[0] if along else o[1]) + j * c; b_[ax] = a_[ax] + c; n = int(r[-1] + 1 - r[0]) * px; line = m[:, j] if along else m[j]
                    ui = {0: 2, 1: 0, 2: 0}[ax]
                    add(a_, b_, name, g, i, nrm, *((n, None) if f == ui else (None, n)), cut=lambda P: line[np.clip(np.floor((P[:, f] - s0) / c + 1e-6).astype(int), 0, len(line) - 1)])
    # ---- faces in one plane, one above the other (a rounded body has the same outline above and below its middle), become one
    lanes = {}
    for e in els:
        for name, f in e["faces"].items():
            ax, sg = F[name]; o = 2 if ax == 0 else 0; pl = (e["to"] if sg > 0 else e["from"])[ax]
            key = (e["_g"], name, pl, e["from"][o], e["to"][o], round(e["to"][1] - e["from"][1], 2), f["_c"].shape) if ax != 1 else (id(f),)
            lanes.setdefault(key, []).append((e["from"], e["to"], name, f["_c"], e["_g"]))
    els, faces = [], []
    for v in lanes.values():
        v.sort(key=lambda q: -q[1][1]); run = []
        def flush():
            if not run: return
            lo, hi, name = list(run[-1][0]), list(run[0][1]), run[0][2]; ax, sg = F[name]; pl = (hi if sg > 0 else lo)[ax]; lo[ax] = hi[ax] = pl; hs = run[0][3].shape[0]; c = run[0][3]
            if len(run) > 1:
                t = hi[1] - run[0][0][1]; n = round((hi[1] - lo[1]) / t); c = np.zeros((n * hs, c.shape[1], 4), np.uint8)
                for q in run: i = round((hi[1] - q[1][1]) / t); c[i * hs:(i + 1) * hs] = q[3]
            f = {"_c": c}; faces.append(f); els.append({"from": lo, "to": hi, "faces": {name: f}, "_g": run[0][4]}); run.clear()
        for q in v:
            if run:
                t = run[0][1][1] - run[0][0][1]; k = (run[0][1][1] - q[1][1]) / t
                if abs(k - round(k)) > 0.02 or round(k) < 1: flush()
            run.append(q)
        flush()
    # ---- pack the faces into one square texture (identical ones share)
    uniq = {}
    for f in faces: uniq.setdefault((f["_c"].shape, f["_c"].tobytes()), []).append(f)
    order = sorted(uniq.values(), key=lambda v: (-v[0]["_c"].shape[0], -v[0]["_c"].shape[1])); n = 32
    while True:
        x = y = row = 0; spots = []; fits = True
        for v in order:
            h, w = v[0]["_c"].shape[:2]
            if x + w > n: x, y, row = 0, y + row, 0
            if w > n or y + h > n: fits = False; break
            spots.append((x, y)); x += w; row = max(row, h)
        if fits: break
        n *= 2
    T = np.zeros((n, n, 4), np.uint8)
    for v, (x, y) in zip(order, spots):
        c = v[0]["_c"]; h, w = c.shape[:2]; T[y:y + h, x:x + w] = c
        for f in v: f["uv"] = [round(q * 16 / n, 4) for q in (x, y, x + w, y + h)]; f["texture"] = "#0"; del f["_c"]
    def posed(over, only=None):
        out, now = [], stance(groups, over)
        for e in els:
            e = {**e}; g, b = e.pop("_g")
            if only and b != only: continue
            if g: e["rotation"] = {"angle": now[g]["angle"], "axis": now[g]["axis"], "origin": now[g]["pivot"]}
            out.append(e)
        return out
    if rig:                                                # one model per bone, not turned, its pivot in the middle
        out = {}
        for b, v in rig["bones"].items():
            es = posed({v["group"]: {"angle": 0}} if "group" in v else {}, b); d = [8 - q for q in v.get("center", v["pivot"])]
            mv = lambda q: [round(x + y, 3) for x, y in zip(q, d)]
            if es: out["_" + b] = [{**e, "from": mv(e["from"]), "to": mv(e["to"]), **({"rotation": {**e["rotation"], "origin": mv(e["rotation"]["origin"])}} if e.get("rotation", {}).get("angle") else {})} for e in es]
            for e in out.get("_" + b, ()):
                if not e.get("rotation", {}).get("angle"): e.pop("rotation", None)
                assert min(e["from"]) >= -16 and max(e["to"]) <= 32, (b, e["from"], e["to"])
        return out, Image.fromarray(T, "RGBA")
    return {"": posed({}), **{f"_{k}": posed(v) for k, v in poses.items()}}, Image.fromarray(T, "RGBA")


def sheet(models, tex, ref=None, scale=17, rig=None):
    from sheet import render
    ims = []
    if rig: import rig as R; models = {"": R.assembled(models, rig, next(iter(rig["anims"])), 0)}
    for n, els in models.items():
        for t, y, p in (("front", 0, 5), ("three-quarter", -35, 12), ("side", -90, 5), ("back", 145, 14)): ims.append((f"{n[1:]} {t}".strip(), render(els, tex, y, p, scale=scale)))
    W = 4; rows = [ims[i:i + W] for i in range(0, len(ims), W)]; cw = max(i.width for _, i in ims); hs = [max(i.height for _, i in r) + 22 for r in rows]
    rw = 0
    if ref is not None: ref = ref.convert("RGBA"); k = min(560 / ref.width, hs[0] / ref.height); ref = ref.resize((int(ref.width * k), int(ref.height * k))); rw = ref.width
    out = Image.new("RGB", (rw + cw * W, sum(hs)), (46, 48, 56)); d = ImageDraw.Draw(out); y = 0
    if ref is not None: out.paste(ref, (0, 0), ref)
    for r, h in zip(rows, hs):
        for i, (t, im) in enumerate(r): out.paste(im, (rw + i * cw + (cw - im.width) // 2, y + 20)); d.text((rw + i * cw + 6, y + 4), t, fill=(220, 220, 220))
        y += h
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--ref"); ap.add_argument("--out", required=True); ap.add_argument("--bake"); a = ap.parse_args()
    spec = load(a.spec); models, tex = build(spec); n = spec["name"]; os.makedirs(a.out, exist_ok=True)
    sheet(models, tex, Image.open(a.ref) if a.ref else None, rig=spec.get("rig")).save(f"{a.out}/{n}_sheet.png"); print(n, {k or "stand": len(v) for k, v in models.items()}, "faces, texture", tex.width)
    if a.bake:
        tex.save(f"{a.bake}/{n}.png"); t = spec.get("texture", f"slf:item/{n}")
        for k, v in models.items():
            with open(f"{a.bake}/{n}{k}.json", "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps({"credit": "SLF.Mine", "textures": {"0": t, "particle": t}, "elements": v}) + "\n")
