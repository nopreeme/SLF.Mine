"""Paints worn armour from a spec: the two equipment textures, at 2x or 4x the vanilla 64x32 (the game takes any multiple).

    python .claude/skills/minecraft-model/scripts/armorpaint.py tools/ref_models/splitblade.json --out DIR      # both textures + a sheet of a player wearing them

Coordinates are skin pixels. Each box's four sides are one strip that wraps round the body: x = 0 is the middle of the
front, positive toward the wearer's LEFT (the viewer's right), so a shape can run from the front round to the back;
y = 0 is the top edge. `top` shapes use x the same way and y from the back edge to the front edge.
"pieces" lists the pieces of a set that isn't whole; "rings": true turns a shape into chain mail. "icon_3d" draws the helmet's icon from its 3D model;
"icon_point": [widths] puts a point on the helmet's icon, row by row.
A cloak that hangs down the back is a "wings" layer with the box "wing": the game draws it on the elytra's two flat boxes, crossed at
the shoulders. Draw the LEFT half: its outside is x = 7 (the outer edge) to 17, the inside x = -5 to 5. The middle of the back runs from
x = 12 at the top to x = 17 at the bottom.
For arms and legs draw the wearer's RIGHT limb: x < 0 is its outer side. The game mirrors it for the left.
"""
from __future__ import annotations
import argparse, json, math, os
import numpy as np
from PIL import Image, ImageDraw
from refmodel import rgb, segdist

BOX = {"head": (0, 0, 8, 8, 8), "body": (16, 16, 8, 12, 4), "arm": (40, 16, 4, 12, 4), "leg": (0, 16, 4, 12, 4), "wing": (22, 0, 10, 20, 2)}
SS = 4


def shape_mask(q, W, H, ox, res):
    """Coverage of one shape on a region W x H texels, sampled SS times each way."""
    im = Image.new("1", (W * SS, H * SS)); d = ImageDraw.Draw(im); k = res * SS; full = W / res
    for dx in (-full, 0, full):                            # shapes may run past the seam at the back
        for sg in ((1, -1) if q.get("mirror") else (1,)):
            f = lambda pts: [((sg * x + ox + dx) * k, y * k) for x, y in pts]
            if "poly" in q: d.polygon(f(q["poly"]), fill=1)
            elif "band" in q: d.rectangle([0, q["band"][0] * k, W * SS, q["band"][1] * k - 1], fill=1)
            elif "line" in q:
                r = q["w"] * k / 2; P = f(q["line"]); d.line(P, fill=1, width=max(1, round(2 * r)), joint="curve")
                for x, y in P: d.ellipse([x - r, y - r, x + r, y + r], fill=1)
    return np.array(im).reshape(H, SS, W, SS).mean((1, 3)) >= q.get("cover", 0.5)


def region(shapes, light, pals, W, H, ox, res, w, d, sides=True):
    """RGBA for one strip (or one top/bottom face)."""
    ys, xs = np.mgrid[0:H, 0:W]; x = (xs + 0.5) / res - ox; y = (ys + 0.5) / res; h = H / res
    if sides:                                              # each face gently rounded, lit from the front and above
        half = w / 2; f = np.where(np.abs(x) <= half, 0, np.where(np.abs(x) <= half + d, 1, 2))
        c = np.where(f == 0, x / half, np.where(f == 1, (np.abs(x) - half - d / 2) / (d / 2), (np.abs(x) - half - d - half) / half))
        k = np.where(f == 0, 0.62, np.where(f == 1, 0.52, 0.46)) - 0.16 * np.abs(c) ** 3 - np.where(f == 0, 0.05 * c, 0) + 0.10 * (1 - 2 * y / h)
    else: k = np.full((H, W), 0.68) - 0.05 * np.abs(x)
    full = W / res
    for b in light:                                        # soft light and shadow: muscles, folds, brows
        for sg in ((1, -1) if b.get("mirror") else (1,)):
            for dx in ((-full, 0, full) if sides else (0,)):
                if "line" in b: r = segdist(x, y, [(sg * a + dx, q) for a, q in b["line"]]) / b["w"]
                else: r = np.hypot((x - sg * b["at"][0] - dx) / b["r"][0], (y - b["at"][1]) / b["r"][1])
                k = k + b["k"] * np.clip(1 - r * r, 0, 1)
    idx = np.full((H, W), -1); lev = np.zeros((H, W))
    for i, q in enumerate(shapes):
        m = shape_mask(q, W, H, ox, res)
        if q.get("pal") is None: idx[m] = -1; continue     # a cut-out: skin shows
        idx[m] = i; lev[m] = q.get("level", 0)
        if q.get("rings"): lev[m] += np.where(ys % 2 == 1, -0.16, np.where((xs + ys) % 4 < 2, 0.1, -0.04))[m]    # chain mail
    P = np.pad(idx, 1, mode="edge"); z = np.array([q.get("ink", 0.0) for q in shapes] + [0.0])
    if sides: P[1:-1, 0], P[1:-1, -1] = idx[:, -1], idx[:, 0]
    out = np.zeros((H, W, 4), np.uint8)
    for yy in range(H):
        for xx in range(W):
            i = idx[yy, xx]
            if i < 0: continue
            drop = 0
            for dy, dx, f in ((-1, 0, 1.0), (0, -1, 0.8), (0, 1, 0.8), (1, 0, 0.35)):    # contact shadow from whatever lies on top
                j = P[yy + 1 + dy, xx + 1 + dx]
                if j > i: drop = max(drop, z[j] * f)
            ramp = pals[shapes[i]["pal"]]; n = len(ramp); out[yy, xx] = (*ramp[int(np.clip(round((k[yy, xx] + lev[yy, xx] - drop) * (n - 1)), 0, n - 1))], 255)
    return out


def paint_layer(layer, pals, res):
    img = np.zeros((32 * res, 64 * res, 4), np.uint8)
    for name, s in layer.items():
        u, v, w, h, d = BOX[name]
        side = region(s.get("shapes", []), s.get("light", []), pals, 2 * (w + d) * res, h * res, w / 2 + d, res, w, d)
        img[(v + d) * res:(v + d + h) * res, u * res:(u + 2 * (w + d)) * res] = side
        for key, x0 in (("top", u + d), ("bottom", u + d + w)):
            if key in s: img[v * res:(v + d) * res, x0 * res:(x0 + w) * res] = region(s[key], s.get(key + "_light", []), pals, w * res, d * res, w / 2, res, w, d, sides=False)
    return Image.fromarray(img, "RGBA")


# ---------------------------------------------------------------------------- a player wearing it
BODY = [("head", (-4, 24, -4), False), ("body", (-4, 12, -2), False), ("arm", (-8, 12, -2), False), ("arm", (4, 12, -2), True), ("leg", (-4, 0, -2), False), ("leg", (0, 0, -2), True)]
SKIN = {"head": "#c99b7a", "body": "#8d8f98", "arm": "#c99b7a", "leg": "#c08f6f"}


def wearing(outer, inner, helmet=None, hide=()):
    """(elements, one texture) for a plain mannequin with the two layers on it. helmet = (elements, texture): a 3D one."""
    res = outer.width // 64; n = 128 * res; at = Image.new("RGBA", (n, n)); at.paste(outer, (0, 0)); at.paste(inner, (0, 32 * res))
    for i, c in enumerate(SKIN.values()): at.paste(rgb(c) + (255,), (i * 8 * res, 64 * res, (i + 1) * 8 * res, 72 * res))
    els = []
    def add(name, o, g, mir, v0):
        u, v, w, h, d = BOX[name]; v += v0; A = {"west": (u, v + d, d, h), "south": (u + d, v + d, w, h), "east": (u + d + w, v + d, d, h), "north": (u + 2 * d + w, v + d, w, h), "up": (u + d, v, w, d), "down": (u + d + w, v, w, d)}
        if mir: A["west"], A["east"] = A["east"], A["west"]
        g -= 0.02 if name == "arm" else 0                      # the arms are not exactly level with the body in game either
        els.append({"from": [o[0] - g, o[1] - g, o[2] - g], "to": [o[0] + w + g, o[1] + h + g, o[2] + d + g],
                    "faces": {f: {"uv": [k / 8 for k in ((a + c, b, a, b + e) if mir else (a, b, a + c, b + e))]} for f, (a, b, c, e) in A.items()}})
    for i, (name, o, mir) in enumerate(BODY):
        j = list(SKIN).index(name); u, v, w, h, d = BOX[name]
        els.append({"from": list(o), "to": [o[0] + w, o[1] + h, o[2] + d], "faces": {f: {"uv": [j + .1, 8.1, j + .9, 8.9]} for f in ("north", "south", "east", "west", "up", "down")}})
        if name in ("body", "leg"): add(name, o, 0.5, mir, 32)
        if name not in hide: add(name, o, 1.0, mir, 0)
    return els, at


def sheet(outer, inner, scale=13):
    from sheet import render
    els, at = wearing(outer, inner); v = [("front", 0, 4), ("three-quarter", 35, 12), ("side", 90, 4), ("back", 180, 4), ("back three-quarter", -145, 12)]
    ims = [render(els, at, yaw=-a, pitch=b, scale=scale, size=(22 * scale + 20, 38 * scale)) for _, a, b in v]
    out = Image.new("RGB", (sum(i.width for i in ims), ims[0].height + 24), (46, 48, 56)); d = ImageDraw.Draw(out); x = 0
    for (t, *_), i in zip(v, ims): out.paste(i, (x, 24)); d.text((x + 6, 6), t, fill=(220, 220, 220)); x += i.width
    return out


def front_of(helmet, pals):
    """A 3D helmet from the front, two texels to the unit, for its icon."""
    import skinpaint                                       # it needs this file too
    els, tex = skinpaint.head({"palettes": pals, "head": helmet}); t = np.array(tex.convert("RGBA")); k = tex.width / 16; n = 64; out = np.zeros((n, n, 4), np.uint8); far = np.full((n, n), -99.0)
    for e in els:
        q = e["faces"].get("south"); (x0, y0, _), (x1, y1, z) = e["from"], e["to"]
        if not q or "rotation" in e: continue
        u0, v0, u1, v1 = (c * k for c in q["uv"])
        for yy in range(n):
            y = 24 - (yy + 0.5) / 2
            if not y0 <= y < y1: continue
            for xx in range(n):
                x = (xx + 0.5) / 2 - 8
                if x0 <= x < x1 and z > far[yy, xx]:
                    c = t[int(np.clip(v0 + (v1 - v0) * (y1 - y) / (y1 - y0), 0, tex.height - 1)), int(np.clip(u0 + (u1 - u0) * (x - x0) / (x1 - x0), 0, tex.width - 1))]
                    if c[3]: out[yy, xx] = c; far[yy, xx] = z
    out[(far < 5.2) & (far > -99), :3] = out[(far < 5.2) & (far > -99), :3] * 0.4            # the inside of the back, seen through the opening
    return Image.fromarray(out, "RGBA")


def icons(spec):
    """32x32 inventory icons cut from the same painting: mask, chest, pants, boots, or only the spec's "pieces"."""
    pals = {k: [rgb(c) for c in v] for k, v in spec["palettes"].items()}
    def front(layer, box, r):
        t = paint_layer({box: spec["layers"].get(layer, {}).get(box, {})}, pals, r); u, v, w, h, d = BOX[box]; return t.crop(((u + d) * r, (v + d) * r, (u + d + w) * r, (v + d + h) * r))
    def finish(parts):
        im = Image.new("RGBA", (64, 64)); x0 = min(x for _, x, _ in parts); y0 = min(y for *_, y in parts)
        for p, x, y in parts: im.alpha_composite(p, (x - x0, y - y0))
        b = im.getbbox()
        if not b: return Image.new("RGBA", (32, 32))
        im = im.crop(b); o = Image.new("RGBA", (32, 32)); o.alpha_composite(im, ((32 - im.width) // 2, (32 - im.height) // 2)); a = np.array(o); s = a[..., 3] > 0; P = np.pad(a, ((1, 1), (1, 1), (0, 0)))
        for y in range(32):
            for x in range(32):
                n = [P[y + 1 + q, x + 1 + r, :3] for q, r in ((0, 1), (0, -1), (1, 0), (-1, 0)) if P[y + 1 + q, x + 1 + r, 3] and 0 <= y + q < 32 and 0 <= x + r < 32]
                if not s[y, x] and n: a[y, x] = (*(np.min(n, 0) * 0.45).astype(int), 255)
        return Image.fromarray(a, "RGBA")
    def cut(im, corners):                                  # round the silhouette: n texels off the corners named
        a = np.array(im); H, W = a.shape[:2]
        for (cx, cy), n in corners.items():
            for i in range(n):
                for j in range(n - i): a[(j if cy == 0 else H - 1 - j), (i if cx == 0 else W - 1 - i), 3] = 0
        return Image.fromarray(a, "RGBA")
    H, L = "humanoid", "humanoid_leggings"; f = front(H, "head", 3); body, arm = front(H, "body", 2), front(H, "arm", 2); mir = lambda i: i.transpose(Image.FLIP_LEFT_RIGHT)
    hip, leg, boot = front(L, "body", 3), front(L, "leg", 3), front(H, "leg", 3); arm = cut(arm, {(0, 0): 3})
    mask = cut(f, {(0, 0): 5, (1, 0): 5, (0, 1): 4, (1, 1): 4}); point = spec.get("icon_point", [])
    if point:                                              # a pointed helmet: rows of these widths go on top, the last one is the tip
        a = np.array(mask); up = np.repeat(np.array(f)[:1], len(point), 0)
        for y, w in enumerate(reversed(point)): up[y, np.abs(np.arange(24) - 11.5) > w / 2] = 0
        mask = Image.fromarray(np.concatenate([up, a]), "RGBA")
    if spec.get("icon_3d"): im = front_of(spec["helmet"], spec["palettes"]); im = im.crop(im.getbbox()); x = max(0, (im.width - 32) // 2); mask = im.crop((x, 0, x + min(32, im.width), min(32, im.height)))
    cloak = []
    if "wings" in spec["layers"]:                          # hangs behind, a little longer than the rest
        w = paint_layer(spec["layers"]["wings"], pals, 2).crop((72, 4, 92, 44)); w = cut(w.crop((0, 0, 20, 14)).resize((15, 30), Image.NEAREST), {(0, 1): 3}); cloak = [(w, 0, 1), (mir(w), 15, 1)]
    made = {"mask": finish([(mask, 0, 0)]),
            "chest": finish([*cloak, (body, 7, 0), (arm, 0, 1), (mir(arm), 22, 1)]),
            "pants": finish([(hip, 0, 0), (leg, -1, 36), (mir(leg), 13, 36)]), "boots": finish([(boot, 0, 0), (mir(boot), 15, 0)])}
    return {k: v for k, v in made.items() if k in spec.get("pieces", made)}


def build(spec):
    res = spec["res"]; pals = {k: [rgb(c) for c in v] for k, v in spec["palettes"].items()}
    return [paint_layer(spec["layers"].get(n, {}), pals, res) for n in ("humanoid", "humanoid_leggings", "wings")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--out", required=True); ap.add_argument("--res", type=int); ap.add_argument("--bake", help="folder for the finished textures and icons gen_armor.py uses"); a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8")); spec["res"] = a.res or spec["res"]; os.makedirs(a.out, exist_ok=True)
    o, i, wings = build(spec); n = spec["name"]; o.save(f"{a.out}/{n}_humanoid.png"); i.save(f"{a.out}/{n}_humanoid_leggings.png"); w = sheet(o, i); ic = icons(spec); big = Image.new("RGB", (w.width, w.height + 270), (46, 48, 56)); big.paste(w)
    for k, (t, c) in enumerate(ic.items()): c.save(f"{a.out}/{t}_{n}.png"); c = c.resize((256, 256), Image.NEAREST); big.paste(c, (20 + k * 280, w.height), c)
    big.save(f"{a.out}/{n}_worn.png"); print(n, o.size)
    for d in [a.bake] if a.bake else []:
        for im, layer in ((o, "humanoid"), (i, "humanoid_leggings"), (wings, "wings")):
            if layer in spec["layers"] and spec.get("pieces") != ["mask"]: im.save(f"{d}/{n}_{layer}.png")
        for t, c in ic.items(): c.save(f"{d}/{t}_{n}.png")
