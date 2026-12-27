"""Pictures and models of the ore veins (tools/gen_ore.py). Original art; the shapes of Gray Ore, Stone and the Marshcoffin Fossil follow the
series: a pointed crystal like cut glass with dark windows in it, a lump of rock with sharp black cracks, and a dark green chunk shot with pale
cracks, like the Marsh Daggers made from it. Silver Ore is never shown: ours is a cluster of slim bright crystals.

    python tools/ore_art.py out.png      every picture, enlarged
"""
from __future__ import annotations
import math, sys
from PIL import Image, ImageDraw

# dark to light, and the glint
GRAY = ("#2b2c3b", "#4c4f63", "#7d8296", "#aab0c1", "#d3d8e3", "#f6f8fc")
SILVER = ("#3c5478", "#6b8bb0", "#9dbbd6", "#c4dbec", "#e6f3fb", "#ffffff")
FOSSIL = ("#0b2424", "#12443d", "#1d6a5a", "#319079", "#72cfb8", "#d2fff0")
ROCK = ("#26242c", "#47444a", "#6d696a", "#8c8783", "#aca59d", "#c9c1b6")
MARSH = ("#2a2729", "#4a4543", "#645e59", "#7b746c", "#928a7f", "#aba294")     # the rock the veins sit in


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def trace(polys, pal, box, size=32, pad=1):
    """Shapes given in the art's own pixels, drawn back to front into a size x size icon, with a dark outline."""
    x0, y0, x1, y1 = box; k = (size - 2 * pad - 1) / max(x1 - x0, y1 - y0); ox, oy = (size - (x1 - x0) * k) / 2, (size - (y1 - y0) * k) / 2
    im = Image.new("RGBA", (size, size)); d = ImageDraw.Draw(im)
    for tone, pts in polys: d.polygon([(round((x - x0) * k + ox - .5), round((y - y0) * k + oy - .5)) for x, y in pts], fill=rgb(pal[tone]))
    px, out = im.load(), im.copy(); q = out.load()
    for y in range(size):
        for x in range(size):
            if not px[x, y][3] and any(0 <= x + a < size and 0 <= y + b < size and px[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[x, y] = tuple(round(v * .55) for v in rgb(pal[0])[:3]) + (255,)
    return out


CRYSTAL = [                                                     # traced from the shot of the ore in Sunraku's hand
    (3, [(1255, 255), (1330, 270), (1425, 480), (1450, 665), (1305, 650), (1230, 470)]), (1, [(1300, 330), (1345, 330), (1405, 490), (1300, 520)]), (1, [(1325, 540), (1400, 530), (1425, 640), (1330, 630)]),
    (3, [(1147, 65), (975, 350), (1000, 560), (1115, 715), (1260, 640), (1295, 355)]),
    (4, [(1147, 65), (975, 350), (1095, 480)]), (2, [(1147, 65), (1095, 480), (1295, 355)]),
    (1, [(1125, 215), (1030, 330), (1075, 420)]), (0, [(1195, 190), (1270, 345), (1150, 415)]),
    (3, [(975, 350), (1000, 560), (1115, 715), (1095, 480)]), (1, [(1025, 440), (1035, 560), (1090, 640), (1078, 500)]),
    (2, [(1095, 480), (1115, 715), (1260, 640), (1295, 355)]), (0, [(1135, 510), (1255, 420), (1235, 610), (1140, 670)]),
    (5, [(1147, 85), (1120, 150), (1085, 470), (1105, 470), (1155, 150)]), (4, [(975, 345), (1095, 475), (1295, 350), (1295, 368), (1095, 492), (975, 362)]),
]
SHARDS = [                                                      # Silver Ore: three crystals in one root
    (1, [(120, 560), (300, 470), (560, 560), (520, 660), (180, 670)]), (2, [(150, 565), (300, 500), (420, 560), (330, 610)]),
    (3, [(330, 560), (270, 250), (350, 40), (440, 230), (430, 570)]), (5, [(350, 40), (270, 250), (330, 560), (350, 560), (330, 250)]), (1, [(365, 150), (415, 250), (405, 520), (370, 500), (360, 280)]),
    (3, [(230, 570), (110, 400), (120, 260), (220, 370), (300, 570)]), (5, [(120, 260), (110, 400), (150, 455), (150, 340)]), (1, [(190, 400), (250, 550), (215, 520), (165, 420)]),
    (3, [(410, 570), (470, 380), (580, 280), (580, 430), (490, 575)]), (5, [(580, 280), (470, 380), (450, 440), (555, 350)]), (0, [(550, 390), (555, 430), (475, 545), (460, 510)]),
]
LUMP = [                                                        # traced from the shot of the stone
    (2, [(1195, 375), (1280, 420), (1322, 560), (1240, 610), (1150, 560)]), (0, [(1235, 485), (1300, 470), (1308, 530), (1240, 500)]),
    (3, [(845, 335), (965, 270), (1100, 280), (1175, 345), (1235, 480), (1235, 570), (1085, 640), (900, 590), (750, 560), (755, 530), (800, 430)]),
    (4, [(860, 345), (965, 280), (1050, 285), (1010, 400), (880, 450), (810, 470)]), (5, [(880, 350), (965, 290), (1020, 295), (960, 340)]),
    (2, [(850, 500), (1010, 520), (1230, 470), (1235, 570), (1085, 640), (900, 590)]), (1, [(755, 560), (800, 490), (870, 520), (930, 600), (800, 590)]),
    (0, [(870, 325), (900, 300), (905, 350), (950, 430)]), (0, [(1060, 285), (1112, 325), (1075, 395), (1085, 325)]), (0, [(1075, 450), (1062, 530), (1105, 555), (1085, 640), (1050, 560), (1020, 520)]), (0, [(815, 435), (830, 510), (815, 540), (800, 490)]),
]


CHUNK = [                                                       # traced from the shot of the fossil in the weapon smith's hand; its lower half is hidden there
    (2, [(175, 113), (207, 101), (238, 110), (258, 99), (272, 120), (305, 137), (340, 158), (347, 175), (335, 215), (318, 262), (250, 285), (205, 272), (180, 200)]),
    (3, [(180, 114), (207, 103), (236, 112), (222, 138), (188, 146)]), (3, [(240, 112), (258, 101), (270, 121), (300, 137), (268, 150), (236, 140)]), (1, [(178, 150), (218, 143), (232, 190), (196, 215), (182, 200)]),
    (1, [(272, 156), (330, 165), (322, 215), (282, 205)]), (0, [(196, 220), (236, 196), (262, 230), (250, 283), (206, 270)]), (1, [(268, 228), (322, 220), (314, 260), (258, 280)]), (3, [(236, 146), (264, 154), (276, 205), (262, 224), (238, 190)]),
    (4, [(236, 110), (243, 110), (231, 142), (272, 153), (340, 160), (340, 166), (272, 160), (224, 146), (182, 151), (182, 146), (222, 138)]), (4, [(230, 146), (236, 146), (240, 190), (266, 226), (262, 232), (234, 196)]), (4, [(266, 226), (322, 216), (322, 221), (266, 232), (256, 284), (250, 284)]),
    (5, [(330, 160), (345, 172), (334, 214), (328, 212), (338, 175)]), (5, [(246, 112), (257, 104), (262, 112), (250, 122)]),
]


def rock_block(pal=None, crack=0):
    """32 x 32 for a whole block of the marsh's rock: big calm plates with sharp cracks between them. It meets itself at the edges."""
    pal = pal or MARSH
    n = 32; seeds = [(4, 5, 3), (17, 3, 2), (27, 9, 4), (9, 17, 2), (21, 18, 3), (3, 27, 4), (15, 28, 1), (28, 26, 2)]; im = Image.new("RGBA", (n, n)); px = im.load(); own = {}
    wrap = lambda a, b: min(abs(a - b), n - abs(a - b))
    for y in range(n):
        for x in range(n): own[x, y] = min(range(len(seeds)), key=lambda i: (wrap(x, seeds[i][0]) + .6 * wrap(y, seeds[i][1])) + .8 * max(wrap(x, seeds[i][0]), wrap(y, seeds[i][1])))
    for (x, y), i in own.items():
        up, left, down, right = own[x, (y - 1) % n], own[(x - 1) % n, y], own[x, (y + 1) % n], own[(x + 1) % n, y]
        px[x, y] = rgb(pal[crack if i != down or i != right else min(5, seeds[i][2] + 1) if i != up or i != left else seeds[i][2]])
    return im


def facets(pal, side):
    """16 x 32 for one side of a crystal: light edges, a ridge down the middle and dark windows with a glint across. side: 0 the lit one .. 2 the dark one."""
    w, h = 16, 32; im = Image.new("RGBA", (w, h), rgb(pal[3 - side])); d = ImageDraw.Draw(im); lo = max(0, 1 - side // 2)
    d.rectangle([0, 0, 1, h], fill=rgb(pal[5 - side])); d.rectangle([7, 0, 8, h], fill=rgb(pal[4 - side])); d.rectangle([14, 0, 15, h], fill=rgb(pal[2 - side // 2]))
    for x0, y0, y1, t in ((3, 5, 14, lo), (10, 8, 19, 0), (3, 18, 28, lo), (10, 23, 31, lo)):
        d.polygon([(x0, y0 + 3), (x0 + 2, y0), (x0 + 2, y1 - 2), (x0, y1)], fill=rgb(pal[t])); d.line([(x0, y0 + 6), (x0 + 2, y0 + 4)], fill=rgb(pal[4 - side]))
    return im


# ---------------------------------------------------------------- models: elements in sixteenths of a block; the block is 0..16
def cut(pal):
    """16 x 16 for the pointed end of a crystal: a square standing on its corner, light on one side of the ridge and dark on the other."""
    im = Image.new("RGBA", (16, 16)); px = im.load()
    for y in range(16):
        for x in range(16): px[x, y] = rgb(pal[5 if abs(x + y - 15) < 1 else 4 if x + y < 6 else 3 if x + y < 15 else 1 if 19 < x + y < 26 else 2])
    return im


GLOW = 3                                                        # crystals stay faintly visible at night
FACES = {"north": 0, "west": 0, "south": 1, "east": 2}


def tiers(x, z, y0, w, h, turn, axis):
    """One crystal, leaning by `turn` degrees round `axis`: a thick stem with a slimmer one growing out of it, each ending in a cut tip."""
    out, a = [], math.radians(turn)
    for k, top in ((1, .6), (.62, 1)):
        ww = w * k; s = ww / 2; body = h * top - s; u = 8 * k
        f = {n: {"uv": [round(8 - u, 2), round(16 - body / h * 16, 2), round(8 + u, 2), 16], "texture": f"#c{i}"} for n, i in FACES.items()}
        out.append({"from": [round(x - s, 3), y0, round(z - s, 3)], "to": [round(x + s, 3), round(y0 + body, 3), round(z + s, 3)], "rotation": {"origin": [x, y0, z], "axis": axis, "angle": turn}, "light_emission": GLOW, "faces": f})
        # the tip: a box standing on its edge, where the leaning stem ends
        cx, cy, cz = (x - body * math.sin(a), y0 + body * math.cos(a), z) if axis == "z" else (x, y0 + body * math.cos(a), z + body * math.sin(a)); r = ww / math.sqrt(8); d = s * .985
        half = (r, r, d) if axis == "z" else (d, r, r); plain = lambda i: {"uv": [2.2, 1, 3, 4], "texture": f"#c{i}"}; ends = ("south", "north") if axis == "z" else ("east", "west")
        g = {n: plain(i) for n, i in {"up": 0, "north": 0, "west": 0, "south": 1, "east": 2}.items()}; g[ends[0]] = {"uv": [0, 0, 16, 16], "texture": "#cut"}; g[ends[1]] = {"uv": [16, 0, 0, 16], "texture": "#cut"}
        out.append({"from": [round(c - e, 3) for c, e in zip((cx, cy, cz), half)], "to": [round(c + e, 3) for c, e in zip((cx, cy, cz), half)], "rotation": {"origin": [round(cx, 3), round(cy, 3), round(cz, 3)], "axis": axis, "angle": turn + 45 if turn < 0 else turn - 45},
                    "light_emission": GLOW, "faces": g})
    return out


def boulder(x0, y0, z0, x1, y1, z1, turn=0, axis="y", tex="rock"):
    f = {}
    for n, (a, b) in {"north": (x1 - x0, y1 - y0), "south": (x1 - x0, y1 - y0), "west": (z1 - z0, y1 - y0), "east": (z1 - z0, y1 - y0), "up": (x1 - x0, z1 - z0), "down": (x1 - x0, z1 - z0)}.items():
        o = (abs(int(x0 * 3 + z0 * 5 + y0)) % 5); f[n] = {"uv": [o, o, min(16, o + a), min(16, o + b)], "texture": f"#{tex}"}
    return {"from": [x0, y0, z0], "to": [x1, y1, z1], "rotation": {"origin": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], "axis": axis, "angle": turn}, "faces": f}


def lumps():
    """Rock that breaks up the block's outline."""
    return [boulder(-2.5, 0, 1, 4, 7, 8, 14), boulder(10.5, 0, 8.5, 18, 6, 16.8, -18), boulder(3, 0, -2.2, 11, 4.5, 3, 8), boulder(2, 0, 12.5, 9, 8.5, 18, -11), boulder(9.5, 11, -1, 16.8, 17, 6, 20), boulder(-.9, 12.5, 9.5, 6, 17.2, 16.8, -13)]


RUBBLE = [boulder(1, 0, 2, 7, 3, 7.5, 14), boulder(8.5, 0, 7, 15, 2.6, 14, -22), boulder(2, 0, 9, 8, 2, 15, 9), boulder(9, 0, 1, 14, 1.8, 6, 30), boulder(5, 0, 5, 11, 3.4, 10, -12)]


# Every vein: what is seen when it is whole, half way back and empty. A crystal is x, z, y0, width, height, turn, axis
def gray():
    """A few thick crystals, like the one in the series."""
    full = [(7.5, 7.5, 14, 8, 17, -7, "z"), (11.5, 9.5, 14, 6, 13, -31, "z"), (4.5, 9.5, 14, 5.4, 11.5, 33, "z"), (9, 4, 14, 5, 10, -34, "x"), (1.5, 9, 6, 4.6, 10, 62, "z"), (14.5, 5, 7, 4, 9, -64, "z")]
    return lumps() + sum((tiers(*c) for c in full), []), RUBBLE + tiers(7.5, 7.5, 2, 4.8, 8, -8, "z") + tiers(10.5, 9, 2, 3.6, 6, -32, "z"), RUBBLE + tiers(12, 4, 1, 2.6, 3.4, 40, "x")[:1]


def silver():
    """Many slim ones, standing like a crown."""
    full = [(8, 8, 14, 4.6, 17.5, 4, "z"), (5, 7, 14, 3.8, 14, 15, "z"), (11, 9, 14, 4, 14.5, -14, "z"), (8, 4.5, 14, 3.6, 12, -20, "x"), (7.5, 11.5, 14, 3.6, 12.5, 19, "x"), (3, 10, 13.5, 3, 9, 34, "z"), (13, 6, 13.5, 3, 9.5, -33, "z"), (1, 7, 8, 2.8, 8, 58, "z"), (6, 1, 7, 2.8, 8, -58, "x")]
    return lumps() + sum((tiers(*c) for c in full), []), RUBBLE + tiers(8, 8, 2, 3, 8, 4, "z") + tiers(5.5, 7, 2, 2.6, 5.5, 17, "z") + tiers(10.5, 9, 2, 2.6, 6, -16, "z"), RUBBLE + tiers(4.5, 11, 1, 2.2, 3.4, -30, "z")[:1]


def fossil():
    """The rock has cracked open on something green: plates of it, and what may once have been a row of spines."""
    b = lambda *a: boulder(*a, tex="green")
    plates = [b(2.5, 13, 3, 13.5, 19.5, 13, 9), b(4.5, 18, 5, 11.5, 22.5, 11, -14), b(-.8, 5, 4, 4, 12, 11.5, -10), b(12, 4, 4.5, 16.9, 11, 12, 12), b(4.5, 6, -.9, 11.5, 12, 4, -8)]
    spines = [(8, 4.8, 20, 3.4, 8.5, -30, "x"), (8, 8, 21, 3.8, 10, -8, "x"), (8, 11.3, 19, 3.4, 8, 22, "x")]
    return lumps() + plates + sum((tiers(*c) for c in spines), []), RUBBLE + [b(4.5, 1.5, 4.5, 11, 5.5, 10.5, 9)], RUBBLE + [b(10.5, .4, 2.5, 13, 2.4, 4.8, 25)]


SHAPES = {"gray": (gray, GRAY), "silver": (silver, SILVER), "fossil": (fossil, FOSSIL)}


def pictures():
    out = {"item/gray_ore": trace(CRYSTAL, GRAY, (975, 65, 1450, 715)), "item/silver_ore": trace(SHARDS, SILVER, (110, 40, 580, 670)), "item/marshcoffin_fossil": trace(CHUNK, FOSSIL, (175, 99, 347, 285)),
           "item/stone_lump": trace(LUMP, ROCK, (750, 270, 1322, 640)), "block/marsh_rock": rock_block(), "block/marshcoffin": rock_block((FOSSIL[1], FOSSIL[1], FOSSIL[2], FOSSIL[1], FOSSIL[3], FOSSIL[3], FOSSIL[4]), 6)}
    for name, (_, pal) in SHAPES.items():
        for i in range(3): out[f"block/vein_{name}_{i}"] = facets(pal, i)
        out[f"block/vein_{name}_cut"] = cut(pal)
    return out


if __name__ == "__main__":
    P = pictures(); W = Image.new("RGBA", (260 * len(P), 270), (120, 130, 110, 255))
    for i, im in enumerate(P.values()): k = 8 if im.width == 32 else 8; big = im.resize((im.width * k, im.height * k), 0); W.alpha_composite(big, (i * 260 + 2, 6))
    W.save(sys.argv[1])
