"""Turns a traced reference (a spec) into a Minecraft Java item model with its own painted texture, real depth and icon.

    python .claude/skills/minecraft-model/scripts/refmodel.py tools/ref_models/togetsu.json --ref ref.png --out DIR
    ... --bake tools/ref_models/baked        # also write the finished model, texture and icon the pack generators use

How it works. The spec holds outlines read off the reference in image pixels (grid.py). The engine turns the weapon
upright, lays it on a texel grid and, for each texel, decides which part it belongs to, what colour it gets (the
reference's own light and dark, snapped to that part's short palette) and how thick the weapon is there (flat, bevelled
to an edge, or round). Only the visible surface is written, in as few quads as possible: one
front and one back per thickness, and the edges row by row, in the colour of the texel they belong to. See SKILL.md for the spec format and the quality checklist.
"""
from __future__ import annotations
import argparse, json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SS = 6                                                    # samples per texel, each way
FACES = ("north", "south", "east", "west", "up", "down")
PIXEL = 32                                                # STYLE.md: a pixel of a held weapon is 1/32 block, half a vanilla one


def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lum(c): c = np.asarray(c, float); return c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114


class Frame:
    """Reference pixels -> texels. The spec's `up` (a direction in the image, grip to tip) becomes straight up."""
    def __init__(self, spec, texels=None, angle=0.0, pad=0, size=None):
        if spec.get("grid") and not size:                 # drawn in texels already: x from the middle, y down from the tip
            P = np.array([q for p in spec["parts"] for q in p["poly"]], float); self.M = np.eye(2); self.s = 1.0; self.o = np.floor(P.min(0) + 1e-6)
            self.W, self.H = (int(v) for v in np.ceil(P.max(0) - 1e-6) - self.o); return
        u = np.array(spec["up"], float); u /= np.linalg.norm(u); r = np.array([-u[1], u[0]])
        if spec.get("mirror"): r = -r
        self.M = np.array([r, -u])                        # rows: texel x, texel y (down)
        if angle:
            a = math.radians(angle); self.M = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) @ self.M
        P = np.array([q for p in spec["parts"] for q in p["poly"]], float) @ self.M.T
        lo, hi = P.min(0), P.max(0); n = texels or spec["texels"]
        self.s = n / ((hi - lo).max() if size else (hi - lo)[1])
        self.W, self.H = (size, size) if size else (math.ceil((hi - lo)[0] * self.s + 0.02) + 2 * pad, n + 2 * pad)
        self.o = lo - ((np.array([self.W, self.H]) / self.s) - (hi - lo)) / 2

    def fwd(self, pts): return (np.asarray(pts, float) @ self.M.T - self.o) * self.s
    def back(self, pts): return (np.asarray(pts, float) / self.s + self.o) @ np.linalg.inv(self.M).T


def segdist(X, Y, pts):
    """Distance from each point to a polyline."""
    best = np.full(X.shape, 1e9)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy or 1e-9
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1)
        best = np.minimum(best, np.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


def paint(spec, fr, ref=None):
    """Returns (part index per texel, -1 = empty; RGB per texel; half thickness per texel in model units)."""
    W, H = fr.W, fr.H; parts = spec["parts"]; layer = np.full((H * SS, W * SS), -1)
    for i, p in enumerate(parts):
        im = Image.new("1", (W * SS, H * SS)); ImageDraw.Draw(im).polygon([tuple(q) for q in fr.fwd(p["poly"]) * SS], fill=1)
        layer[np.array(im)] = i
    blocks = layer.reshape(H, SS, W, SS).transpose(0, 2, 1, 3).reshape(H, W, -1)
    counts = np.stack([(blocks == i).sum(-1) for i in range(len(parts))], -1); solid = counts.sum(-1)
    keep = spec.get("coverage", 0.45) * SS * SS
    part = np.where(solid >= keep, counts.argmax(-1), -1)
    for i, p in enumerate(parts):                         # thin features (tips, spikes) keep their texels
        if p.get("thin"): part = np.where((part < 0) & (counts[..., i] >= p["thin"] * SS * SS), i, part)
    ys, xs = np.mgrid[0:H, 0:W]; X, Y = xs + 0.5, ys + 0.5
    col = np.zeros((H, W, 3), np.uint8); depth = np.zeros((H, W)); shade = np.zeros((H, W))
    if ref is not None:                                   # the reference's own colour under every sample
        g = np.stack(np.meshgrid((np.arange(W * SS) + 0.5) / SS, (np.arange(H * SS) + 0.5) / SS), -1)
        q = np.floor(fr.back(g.reshape(-1, 2))).astype(int); a = np.asarray(ref.convert("RGB"), float)
        ok = (q[:, 0] >= 0) & (q[:, 1] >= 0) & (q[:, 0] < a.shape[1]) & (q[:, 1] < a.shape[0])
        s = np.full((len(q), 3), np.nan); s[ok] = a[q[ok, 1], q[ok, 0]]
        s = s.reshape(H, SS, W, SS, 3).transpose(0, 2, 1, 3, 4).reshape(H, W, SS * SS, 3)
    unit = spec["unit"]
    for i, p in enumerate(parts):
        m = part == i
        if not m.any(): continue
        # ---- thickness
        t = p.get("depth", {"type": "flat", "d": 0.5}); outline = fr.fwd(p["poly"] + p["poly"][:1])
        if t["type"] == "flat": z = np.full((H, W), float(t["d"]))
        elif t["type"] == "bevel":                        # thin at `edge` (default: the whole outline), full after `width` texels
            dist = segdist(X, Y, fr.fwd(t["edge"]) if "edge" in t else outline)
            z = t["lo"] + (t["hi"] - t["lo"]) * np.clip((dist - 0.5) / t["width"], 0, 1)
        else:                                             # round, about a centre line: a grip, a bead, a horn
            R = segdist(X, Y, outline); c = segdist(X, Y, fr.fwd(t["axis"])); f = c / np.maximum(c + R, 1e-6)
            z = t["d"] * np.sqrt(np.clip(1 - f * f, 0.12, 1))
        depth[m] = z[m]
        # ---- colour
        ramp = np.array([rgb(h) for h in spec["palettes"][p["pal"]]], float); n = len(ramp); mode = p.get("paint", "ref" if ref is not None else "shade")
        if mode == "ref":
            inside = (blocks == i)[..., None]; v = np.nanmean(np.where(inside, s, np.nan)[m], axis=1); L = lum(np.nan_to_num(v))
            lo, hi = p.get("levels") or np.percentile(L, [4, 96]); k = (L - lo) / max(hi - lo, 1e-6)
        else:                                             # no art to sample: light it from the upper left as if gently rounded
            puff = p.get("puff", 2.5); h = np.sqrt(np.clip(np.where(m, segdist(X, Y, outline), 0) / puff, 0, 1)); gy, gx = np.gradient(np.pad(h, 1))
            a, b = p.get("grad", [0, 0]); yy = Y[m]; along = (yy - yy.min()) / max(np.ptp(yy), 1)
            k = p.get("base", 0.55) + (gx * 0.9 + gy * 0.6)[1:-1, 1:-1][m] * p.get("light", 0.9) + a + (b - a) * along
        shade[m] = k; col[m] = ramp[np.clip(np.round(k * (n - 1)), 0, n - 1).astype(int)]
    for f in spec.get("patterns", []): PATTERNS[f["type"]](f, spec, fr, part, col, depth, X, Y)
    for st in spec.get("strokes", []):                    # drawn lines: seams, cracks, engraving, highlights
        c = rgb(spec["palettes"][st["pal"]][st.get("shade", 0)]); d = segdist(X, Y, fr.fwd(st["pts"])); hit = (d <= st.get("w", 0.55)) & (part >= 0)
        if "on" in st: hit &= np.isin(part, [j for j, p in enumerate(parts) if p["name"] in st["on"]])
        col[hit] = c; depth[hit] = np.maximum(depth[hit] - st.get("cut", 0), 0.1)
    step = spec.get("depth_step", 0.25 if spec.get("pixel") else 0.15); depth = np.where(part >= 0, np.maximum(np.round(depth / step), 1) * step, 0)
    if spec.get("pixel"): depth = depth * unit            # thickness is given in texels too
    return part, col, depth


def pat_wrap(f, spec, fr, part, col, depth, X, Y):
    """Bands wound round a grip: a dark seam every `every` texels along the axis, slanted, a light line after it."""
    m = np.isin(part, [i for i, p in enumerate(spec["parts"]) if p["name"] in f["on"]]); pal = spec["palettes"][f["pal"]]
    k = np.floor(Y + X * f.get("slant", 0.5)).astype(int) % f["every"]
    col[m & (k == 0)] = rgb(pal[f.get("dark", 0)]); col[m & (k == 1)] = rgb(pal[f.get("light", -1)])
    depth[m & (k == 0)] -= f.get("cut", 0.15)


def pat_scales(f, spec, fr, part, col, depth, X, Y):
    """Overlapping scales, `w` x `h` texels each, every other row shifted half a scale."""
    m = np.isin(part, [i for i, p in enumerate(spec["parts"]) if p["name"] in f["on"]]); pal = [rgb(h) for h in spec["palettes"][f["pal"]]]
    w, h = f["w"], f["h"]; row = np.floor(Y / h).astype(int); x = np.floor(X + (row % 2) * w / 2).astype(int) % w; y = np.floor(Y).astype(int) % h
    edge = (y == h - 1) | ((x == 0) & (y >= h // 2)); top = (y == 0) & (x > 0)
    col[m] = np.array(pal)[np.where(edge, 0, np.where(top, len(pal) - 1, 1 + (len(pal) > 3) * ((x + y) % 2 == 0)))[m]]
    depth[m & edge] -= f.get("cut", 0.15)


PATTERNS = {"wrap": pat_wrap, "scales": pat_scales}


# ---------------------------------------------------------------------------- texels -> boxes
def rects(mask):
    """Greedy cover of a mask with rectangles, tallest runs first merged sideways."""
    m = mask.copy(); H, W = m.shape; out = []
    for y in range(H):
        for x in range(W):
            if not m[y, x]: continue
            best = None; wmax = W - x
            for h in range(1, H - y + 1):
                row = m[y + h - 1, x:x + wmax]; w = int(np.argmin(row)) if not row.all() else wmax
                if w == 0: break
                wmax = w
                if best is None or w * h > best[0]: best = (w * h, w, h)
            _, w, h = best; m[y:y + h, x:x + w] = False; out.append((x, y, w, h))
    return out


def surfaces(spec, fr, part, col, depth):
    """The visible surface as few quads as possible, and their texture. Every thickness gets its own cut-out copy of the
    painting (only the texels exactly that thick). Its front and back are then one quad each, and each row or column of
    edges is one more, taking its colours from the same copy: the texels between two edges are transparent or buried."""
    u, W, H = spec["unit"], fr.W, fr.H; x0, top = 8 - W * u / 2, spec.get("top", 31.5)
    assert H * u <= 47.5 and W * u <= 47.5, "too long: 48 units is the most a model can span; lower unit"
    D = np.pad(np.where(part >= 0, np.round(depth, 4), 0), 1); C = D[1:-1, 1:-1]; layers = []
    for d in sorted(set(C[C > 0])):
        m = C == d; ys, xs = np.where(m); layers.append((d, m, xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    p2 = lambda n: next(k for k in (16, 32, 64, 128, 256, 512) if k >= n)
    best = None
    for tw in (32, 64, 128, 256):                          # the painting itself first, then the cut-outs, tallest first, on shelves
        if tw < W: continue
        x = y = row = 0; at = {}
        for k, w, h in [(-1, W, H)] + sorted(((i, l[4] - l[2], l[5] - l[3]) for i, l in enumerate(layers)), key=lambda v: -v[2]):
            if x + w > tw: x, y, row = 0, y + row, 0
            at[k] = (x, y); x += w; row = max(row, h)
        if y + row > 512: continue
        th = p2(y + row)
        if best is None or (tw * th, max(tw, th)) < (best[0] * best[1], max(best[:2])): best = (tw, th, at)
    tw, th, at = best; T = np.zeros((th, tw, 4), np.uint8); T[:H, :W, :3] = col; T[:H, :W, 3] = np.where(part >= 0, 255, 0); els = []
    def quad(face, lo, hi, box):
        X, Y = lambda v: round(x0 + v * u, 4), lambda v: round(top - v * u, 4)
        els.append({"from": [X(lo[0]), Y(hi[1]), round(8 + lo[2], 4)], "to": [X(hi[0]), Y(lo[1]), round(8 + hi[2], 4)],
                    "faces": {face: {"uv": [round(float(v) * 16 / n, 4) for v, n in zip(box, (tw, th, tw, th))], "texture": "#0"}}})
    for i, (d, m, a, b, c, e) in enumerate(layers):
        px, py = at[i]; T[py:py + e - b, px:px + c - a, :3] = col[b:e, a:c]; T[py:py + e - b, px:px + c - a, 3] = np.where(m[b:e, a:c], 255, 0); U, V = px - a, py - b
        quad("south", (a, b, d), (c, e, d), (a + U, b + V, c + U, e + V)); quad("north", (a, b, -d), (c, e, -d), (c + U, b + V, a + U, e + V))
        for face, near in (("west", D[1:-1, :-2]), ("east", D[1:-1, 2:]), ("up", D[:-2, 1:-1]), ("down", D[2:, 1:-1])):
            edge = m & (near < d); side = face in ("west", "east")
            for k in np.where(edge.any(0 if side else 1))[0]:
                r = np.where(edge[:, k] if side else edge[k])[0]; p, q = r[0], r[-1] + 1; z = k + (face in ("east", "down"))
                if side: quad(face, (z, p, -d), (z, q, d), (k + U, p + V, k + 1 + U, q + V))
                else: quad(face, (p, z, -d), (q, z, d), (p + U, k + V, q + U, k + 1 + V))
    return els, Image.fromarray(T, "RGBA")


def icon(spec, ref=None, size=32):
    """The inventory icon: the same painting on a diagonal grid (tip upper right), with a dark outline in each part's own hue."""
    s = {**spec, "patterns": [], "coverage": 0.4}
    fr = Frame(s, texels=size - 2, angle=spec.get("icon_angle", 45), size=size)
    part, col, _ = paint(s, fr, ref); a = np.zeros((size, size, 4), np.uint8); m = part >= 0
    a[m, :3] = col[m]; a[m, 3] = 255; P = np.pad(part, 1, constant_values=-1)
    for y in range(size):
        for x in range(size):
            if m[y, x]: continue
            near = [P[y + 1 + dy, x + 1 + dx] for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if P[y + 1 + dy, x + 1 + dx] >= 0]
            if near: a[y, x, :3] = [int(v * 0.5) for v in rgb(spec["palettes"][spec["parts"][near[0]]["pal"]][0])]; a[y, x, 3] = 255
    return Image.fromarray(a, "RGBA")


# ---------------------------------------------------------------------------- how it is held
def _r(a, i, j):
    M = np.eye(3); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); M[i, i] = M[j, j] = c; M[i, j], M[j, i] = -s, s; return M
def R(r): return _r(r[0], 1, 2) @ _r(r[1], 2, 0) @ _r(r[2], 0, 1)
C = np.array([8.0, 8, 8])


def held(T, s, rot, at, turn, grip, size):
    """Vanilla's pose (T, s, rot; `at` = the point of its diagonal sprite that sits in the fist) for an upright model
    held at `grip`. turn = how far the vanilla sprite is turned from upright. Returns (rotation, translation)."""
    T, s = np.array(T, float), np.array(s, float); r2 = [rot[0], rot[1], rot[2] + turn]
    return r2, T + R(rot) @ (s * (np.array(at, float) - C)) - R(r2) @ (size * (np.array(grip, float) - C))


def display(spec, b):
    """All display poses. pose "handheld" (swords, axes, daggers; `size` relative to a vanilla handheld item, or [third, first person]) or "spear"
    (`size` = [third, first person] scale; the vanilla spear pose, so its own jab and charge animations fit) or "bow" (drawn upright, the arrow
    pointing to -x and the string on the +x side, held where the vanilla bow is; one spec for each stage of the draw)."""
    f = lambda r, t, s: {"rotation": [round(v, 3) for v in r], "translation": [round(float(v), 3) for v in t], "scale": [round(s, 4)] * 3}
    P = np.array([q for e in b["elements"] for q in (e["from"], e["to"])], float); lo, hi = P.min(0), P.max(0); mid = (lo + hi) / 2; big = (hi - lo).max(); g = b["grip"]
    cen = lambda r, s, lift=0: f(r, -s * (R(r) @ (mid - C)) + [0, lift, 0], s); out = {}
    if spec.get("pose", "handheld") == "spear":
        for ctx, T, s, rot, size in (("thirdperson", [0, 2, 2], [1.7, 1.7, .85], [5, 270, -40], spec["size"][0]), ("firstperson", [3.13, 2, .13], [1.36, 1.36, .68], [-20, 90, -35], spec["size"][1])):
            r, t = held(T, s, rot, [9.63, 6.37, 8], 45, g, size); off = t - T
            out[ctx + "_righthand"] = f(r, t, size); out[ctx + "_lefthand"] = f([r[0], -r[1], -r[2]], [T[0] - off[0], t[1], t[2]], size)
    elif spec.get("pose") == "bow":
        for ctx, T, s, right, left, size in (("thirdperson", [-1, -2, 2.5], .9, [-80, 260, -40], [-80, 280, -40], spec["size"][0]), ("firstperson", [1.13, 3.2, 1.13], .68, [0, -90, 25], [0, -90, 25], spec["size"][1])):
            for side, rot, m in (("righthand", right, 1), ("lefthand", left, -1)):          # the game turns a left hand's x, yaw and roll round
                r, t = held([T[0] * m, T[1], T[2]], [s] * 3, rot, [5.9, 9.8, 8], -45, g, size); out[f"{ctx}_{side}"] = f([r[0], r[1] * m, r[2] * m], [t[0] * m, t[1], t[2]], size)
    else:
        for ctx, T, s, rot, tilt, yaw in (("thirdperson", [0, 4, .5], .85, [0, -90, 55], 0, 0), ("firstperson", [1.13, 3.2, 1.13], .68, [0, -90, 25], 12, 10)):
            z = spec["size"]; size = s * (z if isinstance(z, (int, float)) else z[ctx == "firstperson"]); r = [rot[0], rot[1] + yaw, rot[2] - 45 + tilt]
            t = np.array(T) + s * (R(rot) @ (np.array([3.0, 3, 8]) - C)) - size * (R(r) @ (np.array(g) - C)); y = r[1] + 180; o = [r[0], y - 360 if y > 180 else y, -r[2]]
            if spec.get("edge", "down") == "up": r, o = o, r   # +x (the viewer's right in the spec) is the sharp side
            out[ctx + "_righthand"], out[ctx + "_lefthand"] = f(o, t, size), f(r, t, size)
    if spec.get("pose") == "upright":                          # a staff or halberd carried upright by someone standing still
        r = spec.get("turn", [64, 0, 0]); size = spec["size"][0] if isinstance(spec["size"], list) else spec["size"]; T = np.array([0, 4, .5]) + .85 * (R([0, -90, 55]) @ (np.array([3.0, 3, 8]) - C))
        for side in ("righthand", "lefthand"): out[f"thirdperson_{side}"] = f(r, T - size * (R(r) @ (np.array(g) - C)), size)
    out.update({"ground": cen([0, 0, 0], min(0.5, 14 / big), 2), "fixed": cen([0, 180, -45], min(0.9, 20 / big)), "head": cen([0, 0, 0], 1, 14)})
    return out


def item_model(spec, b, texture):
    return {"credit": "SLF.Mine", "textures": {"0": texture, "particle": texture}, "elements": b["elements"], "display": display(spec, b)}


SHARED = Path(__file__).resolve().parents[4] / "tools" / "ref_models" / "palettes.json"


def load(path):
    """A spec; {"extends": "other.json", ...} takes everything it does not set from the other one (palettes merge). For
    mobs, "drop": [names] leaves out parts of the other one, "change": {name: {...}} alters them and "add": [...] adds more;
    "repaint": [names] forgets the decals on those parts and "add_decals": [...] adds new ones.
    A palette may be "@name", a shared material from palettes.json. A weapon without "unit" and "size" gets the pack's own pixel
    size (STYLE.md): its thickness is then given in texels as well. Without "texels" it is drawn on the grid itself, in texels: x from
    the middle, y down from the tip. "first" (default 0.8) is its size in first person, less for a wide head. "mirror": true on a part or stroke adds its copy on the other side (x to -x)."""
    s = json.loads(Path(path).read_text(encoding="utf-8"))
    if "extends" in s:
        o = load(Path(path).parent / s.pop("extends")); s["palettes"] = {**o["palettes"], **s.get("palettes", {})}; s = {k: v for k, v in {**o, **s}.items() if v is not None}    # null: leave the other one's out
        drop, change, add = (s.pop(k, v) for k, v in (("drop", ()), ("change", {}), ("add", [])))
        if drop or change or add: s["parts"] = [{**p, **change.get(p["name"], {})} for p in s["parts"] if p["name"] not in drop] + add
        gone = {*drop, *s.pop("repaint", ())}; s["decals"] = [d for d in s.get("decals", []) if not gone & set(d["on"])] + s.pop("add_decals", [])
    shared = json.loads(SHARED.read_text(encoding="utf-8")); s["palettes"] = {k: shared[v[1:]] if isinstance(v, str) else v for k, v in s.get("palettes", {}).items()}
    if any("poly" in p and "depth" in p for p in s.get("parts", ())) and "unit" not in s and "density" not in s:
        flip = lambda pts: [[-x, y] for x, y in pts][::-1]; parts = []
        for p in s["parts"]:
            parts.append(p)
            if p.pop("mirror", False):
                q = {**p, "poly": flip(p["poly"]), "depth": {k: flip(v) if k in ("axis", "edge") else v for k, v in p["depth"].items()}}
                if "axis" in q["depth"]: q["depth"]["axis"] = q["depth"]["axis"][::-1]
                parts.append(q)
        s["parts"] = parts; s["strokes"] = [t for k in s.get("strokes", []) for t in ([k, {**k, "pts": flip(k["pts"])}] if k.pop("mirror", False) else [k])]
        s["grid"] = "texels" not in s; s.setdefault("up", [0, -1]); s["pixel"] = PIXEL; fr = Frame(s)
        if s["grid"]: s["texels"] = fr.H
        s["unit"] = u = round(min(1, 47 / max(fr.W, fr.H)), 4); hand = 1 if s.get("pose") in ("spear", "shield", "bow") else 0.85     # 0.85: vanilla's handheld scale
        s["size"] = [round(16 / PIXEL / 0.9375 / hand / u, 4), round(16 / PIXEL / 0.9375 / hand / u * s.get("first", 0.8), 4)]                     # 0.9375: a player's own scale
    return s


def build(spec, ref=None, repaint=None):
    fr = Frame(spec); part, col, depth = paint(spec, fr, ref)
    if repaint is not None: col = np.asarray(repaint.convert("RGB"))[:fr.H, :fr.W]      # colours polished by hand
    els, tex = surfaces(spec, fr, part, col, depth)
    g = fr.fwd([spec["grip"]])[0]; u = spec["unit"]
    grip = [round(8 - fr.W * u / 2 + g[0] * u, 3), round(spec.get("top", 31.5) - g[1] * u, 3), 8]
    return {"frame": fr, "part": part, "col": col, "depth": depth, "elements": els, "texture": tex, "grip": grip}


if __name__ == "__main__":
    import sheet
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--ref"); ap.add_argument("--out", required=True); ap.add_argument("--bake"); ap.add_argument("--repaint", help="a texture polished by hand: its top left painting replaces the colours"); a = ap.parse_args()
    spec = load(a.spec); ref = Image.open(a.ref) if a.ref else None; os.makedirs(a.out, exist_ok=True)
    b = build(spec, ref, Image.open(a.repaint) if a.repaint else None); n = spec["name"]; ic = icon(spec, ref)
    b["texture"].save(f"{a.out}/{n}.png"); ic.save(f"{a.out}/{n}_icon.png")
    sheet.sheet(spec, b, ic, ref).save(f"{a.out}/{n}_sheet.png")
    print(n, f"{b['frame'].W}x{b['frame'].H} texels,", len(b["elements"]), "faces, texture", "%dx%d" % b["texture"].size, sheet.score(spec, b, ref) if ref else "")
    if a.bake:
        b["texture"].save(f"{a.bake}/{n}.png"); ic.save(f"{a.bake}/{n}_icon.png")
        with open(f"{a.bake}/{n}.json", "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(item_model(spec, b, spec.get("texture", f"slf:item/{n}"))) + "\n")
