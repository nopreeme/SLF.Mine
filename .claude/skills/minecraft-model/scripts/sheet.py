"""The check sheet: the reference turned upright beside the model from the front, two turned views, the edge, and the icon."""
from __future__ import annotations
import math
import numpy as np
from PIL import Image, ImageDraw
import refmodel as rm

SHADE = {"south": 0.94, "north": 0.94, "east": 0.72, "west": 0.8, "up": 1.0, "down": 0.6}


def corners(e):
    """Per face: top-left, top-right, bottom-left as the face is seen from outside (the uv directions)."""
    (x0, y0, z0), (x1, y1, z1) = e["from"], e["to"]
    return {"south": ((x0, y1, z1), (x1, y1, z1), (x0, y0, z1)), "north": ((x1, y1, z0), (x0, y1, z0), (x1, y0, z0)),
            "west": ((x0, y1, z0), (x0, y1, z1), (x0, y0, z0)), "east": ((x1, y1, z1), (x1, y1, z0), (x1, y0, z1)),
            "up": ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1)), "down": ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0))}


def turned(e, pts):
    """Apply an element's own rotation (one axis, or 26.2's x/y/z) to points."""
    if "_at" in e:                                         # part of a bone (rig.py): turned about the middle of its model, then put in place
        R, to, mid = e["_at"]; return [R @ (np.array(p, float) - mid) + to for p in turned({k: v for k, v in e.items() if k != "_at"}, pts)]
    r = e.get("rotation")
    if not r: return pts
    o = np.array(r["origin"], float); ang = {r["axis"]: r["angle"]} if "axis" in r else {k: r.get(k, 0) for k in "xyz"}; M = np.eye(3)
    for k, v in ang.items():
        c, s = math.cos(math.radians(v)), math.sin(math.radians(v))
        M = {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[k] @ M
    return [M @ (np.array(p, float) - o) + o for p in pts]


def render(els, tex, yaw=0, pitch=0, roll=0, scale=12, size=None, center=None, bg=(46, 48, 56)):
    """Orthographic textured render with a depth buffer."""
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); R = Rx @ Rz @ Ry
    P = np.array([v for e in els for t in corners(e).values() for v in turned(e, t)], float); mid = np.array(center if center is not None else (P.min(0) + P.max(0)) / 2)
    if size is None:
        cs = np.array([[x, y, z] for x in (P[:, 0].min(), P[:, 0].max()) for y in (P[:, 1].min(), P[:, 1].max()) for z in (P[:, 2].min(), P[:, 2].max())])
        q = (cs - mid) @ R.T; w = (q.max(0) - q.min(0)) * scale; size = (int(w[0]) + 24, int(w[1]) + 24)
    W, H = size; img = np.empty((H, W, 3), np.uint8); img[:] = bg; zb = np.full((H, W), -1e9)
    T = np.asarray(tex.convert("RGBA")); n = np.array([T.shape[1], T.shape[0]] * 2)
    for e in els:
        for name, (p, q, r) in corners(e).items():
            f = e["faces"].get(name)
            if not f: continue
            p, q, r = (R @ (np.array(v, float) - mid) for v in turned(e, (p, q, r))); U, V = q - p, r - p; N = np.cross(V, U)
            if N[2] <= 1e-9: continue
            sx = lambda v: (W / 2 + v[0] * scale, H / 2 - v[1] * scale)
            pts = np.array([sx(p), sx(q), sx(r), sx(q + r - p)]); lo = np.maximum(np.floor(pts.min(0)).astype(int), 0); hi = np.minimum(np.ceil(pts.max(0)).astype(int), (W, H))
            if (hi <= lo).any(): continue
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
            A = np.array([pts[1] - pts[0], pts[2] - pts[0]]).T; det = np.linalg.det(A)
            if abs(det) < 1e-9: continue
            I = np.linalg.inv(A); dx, dy = gx - pts[0][0], gy - pts[0][1]; s, t = I[0, 0] * dx + I[0, 1] * dy, I[1, 0] * dx + I[1, 1] * dy
            z = p[2] + s * U[2] + t * V[2]; ok = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1); zs = zb[lo[1]:hi[1], lo[0]:hi[0]]; ok &= z > zs
            u0, v0, u1, v1 = (np.array(f["uv"]) * n / 16); lim = lambda k, a, b: np.clip(np.floor(k), min(a, b), max(a, b) - 1).astype(int)
            a_, b_ = {0: (s, t), 90: (t, 1 - s), 180: (1 - s, 1 - t), 270: (1 - t, s)}[f.get("rotation", 0)]
            tx = T[lim(v0 + b_ * (v1 - v0), v0, v1), lim(u0 + a_ * (u1 - u0), u0, u1)]; ok &= tx[..., 3] > 0
            zs[ok] = z[ok]; img[lo[1]:hi[1], lo[0]:hi[0]][ok] = (tx[..., :3] * SHADE[name]).astype(np.uint8)[ok]
    return Image.fromarray(img)


def upright(spec, b, ref, scale):
    """The reference, turned and scaled to match the model's front view."""
    fr = b["frame"]; k = scale * spec["unit"]; W, H = int(fr.W * k), int(fr.H * k)
    g = np.stack(np.meshgrid((np.arange(W) + 0.5) / k, (np.arange(H) + 0.5) / k), -1).reshape(-1, 2); q = np.floor(fr.back(g)).astype(int)
    a = np.asarray(ref.convert("RGB")); ok = (q[:, 0] >= 0) & (q[:, 1] >= 0) & (q[:, 0] < a.shape[1]) & (q[:, 1] < a.shape[0])
    o = np.full((len(q), 3), 46, np.uint8); o[ok] = a[q[ok, 1], q[ok, 0]]; return Image.fromarray(o.reshape(H, W, 3))


def score(spec, b, ref):
    """How well the texels follow the traced outline (overlap, 1 = exact)."""
    fr = b["frame"]; S = 8; im = Image.new("1", (fr.W * S, fr.H * S)); d = ImageDraw.Draw(im)
    for p in spec["parts"]: d.polygon([tuple(q) for q in fr.fwd(p["poly"]) * S], fill=1)
    t = np.array(im); m = np.kron(b["part"] >= 0, np.ones((S, S), bool)); return f"outline overlap {(t & m).sum() / (t | m).sum():.3f}"


def sheet(spec, b, icon, ref=None, scale=20):
    v = [("model, front", render(b["elements"], b["texture"], 0, 0, scale=scale)), ("turned 40", render(b["elements"], b["texture"], 40, 14, scale=scale)),
         ("turned -40", render(b["elements"], b["texture"], -40, 14, scale=scale)), ("edge", render(b["elements"], b["texture"], 86, 0, scale=scale)),
         ("icon", icon.resize((288, 288), Image.NEAREST))]
    if ref is not None: v.insert(0, ("reference, turned upright", upright(spec, b, ref, scale)))
    H = max(i.height for _, i in v) + 30; W = sum(i.width + 14 for _, i in v); out = Image.new("RGB", (W, H), (46, 48, 56)); d = ImageDraw.Draw(out); x = 0
    for t, i in v:
        d.text((x + 6, 6), t, fill=(220, 220, 220)); out.paste(i.convert("RGB") if i.mode != "RGBA" else i, (x, 26), i if i.mode == "RGBA" else None); x += i.width + 14
    return out
