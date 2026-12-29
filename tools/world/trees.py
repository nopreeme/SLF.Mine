"""Trees, bushes and rocks. A tree only takes the place of air, so it never eats into a house or a hill."""
from __future__ import annotations
import math, random

import numpy as np


def blob(c, x, y, z, rx, ry, leaf, seed):
    """A rounded, slightly ragged lump of leaves."""
    n = math.ceil(max(rx, ry)) + 1; X0, X1, Y0, Y1, Z0, Z1 = max(x - n, c.x0), min(x + n + 1, c.x1), max(y - n, c.LOW), min(y + n + 1, c.LOW + c.TALL), max(z - n, c.z0), min(z + n + 1, c.z1)
    if X0 >= X1 or Z0 >= Z1 or Y0 >= Y1: return
    gy, gz, gx = np.mgrid[Y0:Y1, Z0:Z1, X0:X1]; v = c.a[Y0 - c.LOW:Y1 - c.LOW, Z0 - c.z0:Z1 - c.z0, X0 - c.x0:X1 - c.x0]
    rag = np.random.default_rng(seed).random(gx.shape) * 0.32; v[(((gx - x) / rx) ** 2 + ((gy - y) / ry) ** 2 + ((gz - z) / rx) ** 2 + rag < 1.08) & (v == 0)] = c.id(f"{leaf}[persistent=true,distance=7]" if leaf.endswith("leaves") else leaf)


def wood(c, x, y, z, s):
    if c.inside(x, y, z) and (c.get(x, y, z) == "air" or "leaves" in c.get(x, y, z)): c.set(x, y, z, s)


def branch(c, a, b, name):
    n = max(1, round(max(abs(q - p) for p, q in zip(a, b)))); d = [abs(q - p) for p, q in zip(a, b)]; ax = "xyz"[d.index(max(d))]
    for i in range(n + 1): wood(c, *(round(p + (q - p) * i / n) for p, q in zip(a, b)), f"{name}[axis={ax}]")


def broad(c, x, y, z, r, big, leaf="oak_leaves", trunk="oak_log"):
    """An oak: `big` 0 is a small one, 1 a tall one, 2 a giant with a trunk of two by two and roots."""
    h = (r.randint(5, 7), r.randint(10, 14), r.randint(17, 23))[big]; lean = (0, r.uniform(-2, 2), r.uniform(-2.5, 2.5))[big], (0, r.uniform(-2, 2), r.uniform(-2.5, 2.5))[big]; w = 2 if big == 2 else 1
    p = lambda t: (round(x + lean[0] * t * t), round(y + h * t), round(z + lean[1] * t * t))
    for i in range(h + 1):
        q = p(i / h)
        for a in range(w):
            for b in range(w): wood(c, q[0] + a, y + i, q[2] + b, f"{trunk}[axis=y]")
    if w == 2:
        for a, b in ((-1, 0), (2, 1), (0, 2), (1, -1), (-1, 1), (2, 0)):
            for i in range(-2, r.randint(1, 3)): wood(c, x + a, y + i, z + b, f"{trunk.replace('_log', '_wood')}[axis=y]")
    top = p(1); s = r.randrange(1 << 30)
    if big == 0: blob(c, top[0], y + h, top[2], r.uniform(2.3, 3), 2.2, leaf, s); return
    size = (0, 3.3, 4.6)[big]; blob(c, top[0], y + h, top[2], size, size * 0.72, leaf, s)
    turn = r.uniform(0, 6.28); n = r.randint(3, 4) if big == 1 else r.randint(5, 6)
    for i in range(n):
        t = r.uniform(0.58, 0.88); a = turn + 6.28 * i / n + r.uniform(-0.4, 0.4); d = size * r.uniform(0.95, 1.4); q = p(t); e = (round(q[0] + d * math.cos(a)), q[1] + r.randint(1, 3), round(q[2] + d * math.sin(a))); branch(c, q, e, trunk); blob(c, *e, size * r.uniform(0.62, 0.85), size * 0.55, leaf, s + i + 1)


def pine(c, x, y, z, r):
    h = r.randint(10, 17)
    for i in range(h): wood(c, x, y + i, z, "spruce_log[axis=y]")
    k = 0
    for i in range(h + 1, 2, -1): q = min(0.6 + (h + 1 - i) * 0.24, 3.6) * (1 if k % 2 else 0.68); k += 1; blob(c, x, y + i, z, q, 0.75, "spruce_leaves", r.randrange(1 << 30))


def bush(c, x, y, z, r): blob(c, x, y, z, r.uniform(1.2, 2.3), r.uniform(1.1, 1.7), r.choice(("oak_leaves", "oak_leaves", "azalea_leaves", "flowering_azalea_leaves")), r.randrange(1 << 30))


def rock(c, x, y, z, r):
    q = r.uniform(1.2, 2.8); n = 3
    for a in range(-n, n + 1):
        for b in range(-n, n + 1):
            for h in range(-2, n):
                if (a / q) ** 2 + (b / q / 0.8) ** 2 + (h / q / 0.75) ** 2 + r.random() * 0.25 < 1: c.set(x + a, y + h, z + b, r.choice(("stone", "stone", "andesite", "mossy_cobblestone", "cobblestone")))


def fallen(c, x, y, z, r, ground):
    ax = r.choice("xz")
    for i in range(r.randint(4, 7)):
        a, b = (x + i, z) if ax == "x" else (x, z + i)
        if not c.inside(a, y, b) or abs(ground(a, b) + 1 - y) > 1: return
        wood(c, a, y, b, f"oak_log[axis={ax}]")
        if r.random() < 0.4: wood(c, a, y + 1, b, r.choice(("moss_carpet", "brown_mushroom", "moss_carpet")))
