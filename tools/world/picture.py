"""The plan drawn as maps: python tools/gen_world.py continent | plan"""
from __future__ import annotations
import json

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from . import land as L

COLOURS = {L.PLAINS: (171, 190, 104), L.FOREST: (62, 128, 62), L.DEEP: (36, 92, 52), L.MARSH: (122, 96, 58), L.PEAKS: (176, 172, 164), L.RIVER: (171, 190, 104), L.BEACH: (226, 212, 160), L.OCEAN: (226, 212, 160), L.GROTTO: (120, 120, 120), L.GARDEN: (120, 160, 90), L.RABITUZA: (171, 190, 104), L.MEADOW: (186, 184, 92)}


def font(size, bold=True):
    for f in (f"DejaVuSans{'-Bold' if bold else ''}.ttf", "Arial.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)


def ground(land, width):
    x0, z0, x1, z1 = land.box; step = (x1 - x0) / width; x, z = np.meshgrid(x0 + np.arange(width) * step, z0 + np.arange(round((z1 - z0) / step)) * step); F = land.fields(x, z); h = F["height"]
    im = np.array([COLOURS[i] for i in range(len(COLOURS))], float)[F["biome"]]; t = L.smooth(F["mountain"] / 40)[..., None]; im = im * (1 - t) + t * np.array((150, 160, 128)); t = L.smooth((h - 150) / 45)[..., None]; im = im * (1 - t) + t * np.array((238, 240, 238))
    dark = (F["biome"] == L.MARSH) & (L.noise(x, z, 60, 40, 3) > 0.05); im[dark] = (98, 74, 44)
    trees = (F["forest"] > 0) & (L.rnd(np.arange(width)[None] // 3, np.arange(h.shape[0])[:, None] // 3, 5) > 0.6); im[trees] *= 0.86
    gz, gx = np.gradient(h, step); im *= np.clip(1 - 0.42 * (gx + gz), 0.55, 1.35)[..., None]
    wet = h < L.WATER + 0.5; deep = np.clip((L.WATER - h) / 9, 0, 1)[..., None]; im = np.where(wet[..., None], np.array((92, 150, 206)) * (1 - deep) + deep * np.array((52, 100, 172)), im); pool = wet & (F["biome"] == L.MARSH); im[pool] = (92, 92, 66)
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), step


def text(d, at, s, f, fill="white", edge="#1c2430", anchor="mm", w=4): d.text(at, s, font=f, fill=fill, stroke_width=w, stroke_fill=edge, anchor=anchor)
def minutes(blocks, speed): m = blocks / speed / 60; return f"{m:.0f} min" if m >= 9.5 else f"{m:.1f} min".replace(".0 ", " ")


def places(d, land, P, step, names):
    for k, (dx, dy, an) in names.items():
        x, y = P(land.places[k]); r = 15
        if k == "bridge": d.ellipse([x - r, y - r, x + r, y + r], fill="#d8423a", outline="white", width=4)
        else: r = (150 if k == "thirdrema" else 85) / step; d.ellipse([x - r, y - r, x + r, y + r], fill="#d9c7a0", outline="#40362a", width=6); d.rectangle([x - 11, y - 5, x + 11, y + 13], fill="#7a4a2a"); d.polygon([(x - 17, y - 4), (x + 17, y - 4), (x, y - 21)], fill="#a8442e")
        text(d, (x + dx, y + dy), "Ravenous Snake's bridge" if k == "bridge" else k.upper(), font(30 if k == "bridge" else 44), anchor=an)


def compass(d, x, y): d.polygon([(x, y - 60), (x - 22, y + 20), (x, y + 6), (x + 22, y + 20)], fill="white", outline="#1c2430"); text(d, (x, y + 48), "N", font(40))


def region(land, out, width=2100):
    """The first region, from the generator itself."""
    im, step = ground(land, width); foot = 210; W, H = im.size; page = Image.new("RGB", (W, H + foot), "#1c2430"); page.paste(im); d = ImageDraw.Draw(page); s = land.scale; P = lambda p: ((p[0] - land.box[0]) / step, (p[1] - land.box[1]) / step)
    for w, c in ((11, "#3a2a18"), (6, "#f0d9a0")):
        for r in land.roads.values(): d.line([P(p) for p in r], fill=c, width=w, joint="curve")
    for x in range(-(-land.box[0] // 500) * 500, land.box[2], 500): d.line([P((x, land.box[1])), P((x, land.box[3]))], fill=(28, 36, 48), width=1); text(d, (P((x, 0))[0] + 4, H - 6), f"x {x}", font(20, False), anchor="lb", w=2)
    for z in range(-(-land.box[1] // 500) * 500, land.box[3], 500): d.line([P((land.box[0], z)), P((land.box[2], z))], fill=(28, 36, 48), width=1); text(d, (6, P((0, z))[1] + 2), f"z {z}", font(20, False), anchor="lt", w=2)
    for t, p, z in (("RAMPANT FOREST", (-66, 62), 44), ("DIREMARSH WASTE", (-228, 84), 44), ("Sea", (62, -110), 40)): text(d, P((p[0] * s, p[1] * s)), t, font(z))
    places(d, land, P, step, {"firstia": (0, 78, "mm"), "secondil": (0, 78, "mm"), "bridge": (26, 0, "lm"), "thirdrema": (0, 112, "mm")}); compass(d, W - 80, 100); b = 500 / step; d.line([(W - 60 - b, H - 50), (W - 60, H - 50)], fill="white", width=8); text(d, (W - 60 - b / 2, H - 78), "500 blocks", font(28))
    d.text((40, H + 30), f"The first region at {s:g} blocks to a map unit: {land.box[2] - land.box[0]} x {land.box[3] - land.box[1]} blocks", font=font(38), fill="white"); d.text((40, H + 88), "    ".join(f"{k}: {v:,.0f} blocks, {minutes(v, L.WALK)}" for k, v in land.distances().items()), font=font(24), fill="#8fe4ff")
    d.text((40, H + 134), "Towns, roads and coast follow the owner's map. Forest, marsh, rivers and mountains are a proposal, after the maps shown in the anime.", font=font(24, False), fill="#b8c4d4"); page.save(out, optimize=True); return page.size


def routes(m):
    """Length of every road in map units, and the shortest way between two towns."""
    import heapq
    G = {}
    for r in m["roads"]: pts = [m["towns"][r["from"]]["at"], *r["via"], m["towns"][r["to"]]["at"]]; n = L.length(pts); G.setdefault(r["from"], []).append((r["to"], n)); G.setdefault(r["to"], []).append((r["from"], n))
    def way(a, b):
        q = [(0, a)]; seen = set()
        while q:
            n, t = heapq.heappop(q)
            if t == b: return n
            if t not in seen: seen.add(t); [heapq.heappush(q, (n + e, u)) for u, e in G[t]]
    return way


def continent(out, width=2700):
    """The whole continent, after the owner's map (tools/world_map.json), with the outer lands, the first region and the ways from Firstia."""
    scale = L.Land().scale
    m = json.loads(L.MAP.read_text(encoding="utf-8")); lands = m["outer_lands"]; every = [p for q in [m["coast"], *lands.values()] for p in q]; x0, y0, x1, y1 = min(p[0] for p in every) - 70, min(p[1] for p in every) - 60, max(p[0] for p in every) + 90, max(p[1] for p in every) + 60
    z = width / (x1 - x0); W, H = width, round((y1 - y0) * z); foot = 380; P = lambda p: ((p[0] - x0) * z, (p[1] - y0) * z); gx, gy = np.meshgrid(np.arange(W) / z + x0, np.arange(H) / z + y0); sea = L.noise(gx, gy, 120, 1, 3)[..., None]; a = np.array((78, 138, 196)) + 7 * sea
    def cover(pts): q = Image.new("L", (W, H)); ImageDraw.Draw(q).polygon([P(p) for p in pts], fill=255); return q
    main = cover(m["coast"]); outer = Image.new("L", (W, H))
    for q in lands.values(): outer = ImageChops.lighter(outer, cover(q))
    glow = np.array(ImageChops.lighter(main, outer).filter(ImageFilter.GaussianBlur(16)), float)[..., None] / 255; a = a + glow * np.array((58, 48, 30)); shade = 9 * L.noise(gx, gy, 90, 2, 4)[..., None]; k = np.array(outer)[..., None] > 0; a = np.where(k, np.array((196, 194, 178)) + shade, a); k = np.array(main)[..., None] > 0; a = np.where(k, np.array((158, 184, 112)) + 1.6 * shade, a)
    page = Image.new("RGB", (W, H + foot), "#1c2430"); page.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); d = ImageDraw.Draw(page)
    for q in lands.values(): d.line([P(p) for p in q], fill="#6a6656", width=4, joint="curve")
    d.line([P(p) for p in m["coast"] + m["coast"][:1]], fill="#3c4a2c", width=6, joint="curve")
    sea = np.array(main) == 0
    for q in lands.values(): k, i = np.nonzero((np.array(cover(q)) > 0) & sea); text(d, (i.mean(), k.mean()), "unnamed land", font(22, False), fill="#f4f0dc", edge="#4a4638", w=3)
    T = m["towns"]; labels = []
    for r in m["roads"]:
        pts = [P(p) for p in (T[r["from"]]["at"], *r["via"], T[r["to"]]["at"])]
        for w, c in ((11, "#4a3820"), (6, "#f0d9a0")): d.line(pts, fill=c, width=w, joint="curve")
        half = L.length(pts) / 2
        for p, q in zip(pts, pts[1:]):
            n = L.length([p, q])
            if half <= n: labels.append(((p[0] + (q[0] - p[0]) * half / n, p[1] + (q[1] - p[1]) * half / n), r["area"])); break
            half -= n
    fx, fy = T["Firstia"]["at"]; R = L.Land(scale); q = R.plan["bounds"]; c = [*P((fx + q[0], fy + q[1])), *P((fx + q[2], fy + q[3]))]; d.rectangle(c, outline="#ff5a4a", width=6); text(d, (c[2], c[3] + 24), "First region", font(30), fill="#ffb0a6", anchor="rm")
    for at, name in labels:
        words, L1 = name.split(), [""]
        for w in words: L1[-1:] = [f"{L1[-1]} {w}".strip()] if len(L1[-1]) + len(w) < 19 else [L1[-1], w]
        for i, w in enumerate(L1): text(d, (at[0], at[1] + (i - (len(L1) - 1) / 2) * 23 - 34), w, font(20), fill="#eaf6d8", edge="#2c3a22", w=3)
    for p in m["places"]:
        if "same_as" not in p: x, y = P(p["at"]); d.polygon([(x, y - 13), (x + 13, y), (x, y + 13), (x - 13, y)], fill="#d8423a" if "boss" in p else "#b48ae0", outline="white"); text(d, (x, y + 27), p["name"], font(20), fill="#ffe2dc" if "boss" in p else "#eee2ff", w=3)
    for n, t in T.items(): x, y = P(t["at"]); r = 10 + t["size"] * 0.3 * z; d.ellipse([x - r, y - r, x + r, y + r], fill="#fff6dc", outline="#a8442e", width=6); text(d, (x, y + r + 24), n, font(34 if t["size"] > 50 else 29))
    compass(d, W - 80, 100); text(d, (40, P((0, 1230))[1]), "Severed Sea", font(34), fill="#dcecff", anchor="lm"); b = 1000 / scale * z; d.line([(W - 60 - b, H - 40), (W - 60, H - 40)], fill="white", width=8); text(d, (W - 60 - b / 2, H - 66), "1000 blocks", font(26))
    way = routes(m); xs, ys = zip(*m["coast"]); w, h = (max(xs) - min(xs)) * scale, (max(ys) - min(ys)) * scale; cols = (40, 560, 980, 1400)
    d.text((40, H + 28), "The whole continent, after the owner's map", font=font(40), fill="white"); d.text((40, H + 82), f"{scale:g} blocks to a map unit: {w:,.0f} x {h:,.0f} blocks without the outer lands. The outer lands are kept free, their names and contents are still to come.", font=font(25, False), fill="#b8c4d4")
    for x, q in zip(cols, ("From Firstia to", "Shortest way", "Walking", "Sprinting")): d.text((x, H + 130), q, font=font(24), fill="#8fe4ff")
    for i, q in enumerate(("Secondil", "Thirdrema", "Nineshill", "Fifticia")):
        n = way("Firstia", q) * scale
        for x, v in zip(cols, (q, f"{n:,.0f} blocks", minutes(n, L.WALK), minutes(n, L.SPRINT))): d.text((x, H + 168 + 38 * i), v, font=font(24, False), fill="white")
    d.text((40, H + foot - 48), "At base speed and without fights: skill points, armour and items make it quicker.", font=font(23, False), fill="#b8c4d4"); page.save(out, optimize=True); return page.size
