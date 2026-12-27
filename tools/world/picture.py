"""The plan drawn as a map: python tools/gen_world.py plan [out.png]"""
from __future__ import annotations
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import land as L

COLOURS = {L.PLAINS: (171, 190, 104), L.FOREST: (62, 128, 62), L.DEEP: (36, 92, 52), L.MARSH: (122, 96, 58), L.PEAKS: (176, 172, 164), L.RIVER: (171, 190, 104)}


def font(size, bold=True):
    for f in (f"DejaVuSans{'-Bold' if bold else ''}.ttf", "Arial.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)


def ground(land, width):
    x0, z0, x1, z1 = land.box; step = (x1 - x0) / width; x, z = np.meshgrid(x0 + np.arange(width) * step, z0 + np.arange(round((z1 - z0) / step)) * step); F = land.fields(x, z); h = F["height"]
    im = np.array([COLOURS[i] for i in range(6)], float)[F["biome"]]; t = L.smooth(F["mountain"] / 40)[..., None]; im = im * (1 - t) + t * np.array((150, 160, 128)); t = L.smooth((h - 150) / 45)[..., None]; im = im * (1 - t) + t * np.array((238, 240, 238))
    dark = (F["biome"] == L.MARSH) & (L.noise(x, z, 60, 40, 3) > 0.05); im[dark] = (98, 74, 44)
    trees = (F["forest"] > 0) & (L.rnd(np.arange(width)[None] // 3, np.arange(h.shape[0])[:, None] // 3, 5) > 0.6); im[trees] *= 0.86
    gz, gx = np.gradient(h, step); im *= np.clip(1 - 0.42 * (gx + gz), 0.55, 1.35)[..., None]
    wet = h < L.WATER + 0.5; deep = np.clip((L.WATER - h) / 9, 0, 1)[..., None]; im = np.where(wet[..., None], np.array((92, 150, 206)) * (1 - deep) + deep * np.array((52, 100, 172)), im); pool = wet & (F["biome"] == L.MARSH); im[pool] = (92, 92, 66)
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), step


def text(d, at, s, f, fill="white", edge="#1c2430", anchor="mm", w=4): d.text(at, s, font=f, fill=fill, stroke_width=w, stroke_fill=edge, anchor=anchor)
def minutes(blocks, speed): m = blocks / speed / 60; return f"{m:.0f} min" if m >= 9.5 else f"{m:.1f} min".replace(".0 ", " ")


def draw(land, out, width=2100, scales=((0.75, "Compact"), (1.5, "Recommended"), (3.0, "Grand"))):
    im, step = ground(land, width); foot = 420; W, H = im.size; page = Image.new("RGB", (W, H + foot), "#1c2430"); page.paste(im); d = ImageDraw.Draw(page); P = lambda p: ((p[0] - land.box[0]) / step, (p[1] - land.box[1]) / step)
    for name, r in land.roads.items():
        pts = [P(p) for p in r]
        for a, b in list(zip(pts, pts[1:]))[::1]: d.line([a, b], fill="#3a2a18", width=11)
        for a, b in list(zip(pts, pts[1:])): d.line([a, b], fill="#f0d9a0", width=6)
    grid = 500
    for x in range(-(-land.box[0] // grid) * grid, land.box[2], grid): d.line([P((x, land.box[1])), P((x, land.box[3]))], fill=(28, 36, 48), width=1); text(d, (P((x, 0))[0] + 4, H - 6), f"x {x}", font(20, False), anchor="lb", w=2)
    for z in range(-(-land.box[1] // grid) * grid, land.box[3], grid): d.line([P((land.box[0], z)), P((land.box[2], z))], fill=(28, 36, 48), width=1); text(d, (6, P((0, z))[1] + 2), f"z {z}", font(20, False), anchor="lt", w=2)
    s = land.scale
    for t, p, z in (("RAMPANT FOREST", (-730, 200), 52), ("DIREMARSH WASTE", (-2010, -1130), 52), ("Mountains", (-760, -900), 34), ("Mountains", (-2870, -1300), 34), ("Plains", (-190, -1000), 34)): text(d, P((p[0] * s, p[1] * s)), t, font(z))
    for k, (dx, dy, an) in {"firstia": (0, 78, "mm"), "secondil": (-64, 30, "rm"), "bridge": (30, -44, "lm")}.items():
        x, y = P(land.places[k]); r = 52 if k != "bridge" else 15
        if k == "bridge": d.ellipse([x - r, y - r, x + r, y + r], fill="#d8423a", outline="white", width=4)
        else: r = 85 / step; d.ellipse([x - r, y - r, x + r, y + r], fill="#d9c7a0", outline="#40362a", width=6); d.rectangle([x - 11, y - 5, x + 11, y + 13], fill="#7a4a2a"); d.polygon([(x - 17, y - 4), (x + 17, y - 4), (x, y - 21)], fill="#a8442e")
        text(d, (x + dx, y + dy), {"firstia": "FIRSTIA", "secondil": "SECONDIL", "bridge": "Rope bridge: the Ravenous Snake"}[k], font(44 if k != "bridge" else 30), anchor=an)
    x, y = P(land.places["to_thirdrema"]); d.polygon([(x, y - 34), (x - 20, y), (x + 20, y)], fill="#f0d9a0", outline="#3a2a18"); text(d, (x + 34, y - 10), "to Thirdrema", font(34), anchor="lm")
    x, y = W - 90, 100; d.polygon([(x, y - 60), (x - 22, y + 20), (x, y + 6), (x + 22, y + 20)], fill="white", outline="#1c2430"); text(d, (x, y + 48), "N", font(40))
    b = 1000 / step; d.line([(W - 60 - b, H - 50), (W - 60, H - 50)], fill="white", width=8); text(d, (W - 60 - b / 2, H - 78), "1000 blocks", font(28))
    y = H + 34; d.text((40, y), f"SLF.Mine: the first region, 1 map unit = {land.scale:g} blocks ({land.box[2] - land.box[0]} x {land.box[3] - land.box[1]} blocks)", font=font(38), fill="white"); d.text((40, y + 52), "PROPOSAL, joined from the two maps shown in the anime. The land in this picture comes from the world generator itself.", font=font(26, False), fill="#b8c4d4")
    cols = [40, 340, 560, 1080, 1600]; rows = [("Size", "Region", *L.Land(land.scale, land.plan).distances())]; y += 112
    for c, t in zip(cols, rows[0]): d.text((c, y), t, font=font(26), fill="#8fe4ff")
    for i, (sc, name) in enumerate(scales):
        o = L.Land(sc, land.plan); D = o.distances(); yy = y + 48 + 54 * i; here = abs(sc - land.scale) < 1e-6
        if here: d.rectangle([24, yy - 8, W - 24, yy + 42], fill="#2f4660")
        for c, t in zip(cols, (f"{name} (x{sc:g})", f"{o.box[2] - o.box[0]} x {o.box[3] - o.box[1]}", *(f"{v:,.0f} blocks: {minutes(v, L.WALK)} walk, {minutes(v, L.SPRINT)} sprint" for v in D.values()))): d.text((c, yy), t, font=font(24 if c < 500 else 20, here), fill="white")
    d.text((40, H + foot - 42), "Times without fights, along the road. The marsh takes longer: its mud slows everyone down. Towns are the same size in every option.", font=font(24, False), fill="#b8c4d4"); page.save(out, optimize=True); return page.size
