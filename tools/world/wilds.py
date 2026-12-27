"""What stands between the towns: the rope bridge over the gorge and the snake's ground before it, and along the forest road signposts, camps and a spring."""
from __future__ import annotations
import math, random

import numpy as np

from . import houses as B, trees as T
from .canvas import Frame
from .land import noise

SIGNS = [(-150, 40, "e", ["Rampant Forest", "Keep to the", "road"]), (-560, 208, "e", ["Firstia  >", "", "<  Secondil"]), (-985, 178, "e", ["The bridge", "THE SNAKE", "is near. Turn", "back!"]), (-1106, 158, "w", ["Secondil", "The Crafted", "City"])]
CAMPS = [(-438, 172), (-776, 250)]                             # a traveller's fire beside the road
LAIRS = [(-640, 330), (-310, -30), (-930, 60)]                 # the goblins' huts, away from it
SPRING = (-352, 96); SNAKE = 34                                # how wide the snake's ground is


def spots(land): b = land.places["bridge"]; return (b[0] + 28 + SNAKE, b[1]), b


def shape(p):
    """Level ground for the snake, and for the camps."""
    (sx, sz), b = spots(p.land); h = p.F["height"]; hyp = lambda x, z: np.hypot(p.gx - x, p.gz - z); near = lambda x, z: p.near(x, z, -16)                  # (a tile only makes what lies wholly in it; tiles overlap by more than that)
    if p.near(sx, sz, 90): t = np.clip((SNAKE + 22 - hyp(sx, sz)) / 22, 0, 1) * (p.F["gorge"] > 9); h[:] = h * (1 - t) + 90 * t
    for x, z in CAMPS + LAIRS:
        if near(x, z): t = np.clip((15 - hyp(x, z)) / 7, 0, 1); i, k = p.ix(x, z); h[:] = h * (1 - t) + round(float(h[k, i])) * t
    x, z = SPRING
    if near(x, z): i, k = p.ix(x, z); y = round(float(h[k, i])); q = hyp(x, z) + 1.5 * noise(p.gx, p.gz, 7, 81); t = np.clip((14 - q) / 6, 0, 1); h[:] = h * (1 - t) + y * t; h[q < 6] = y - 2; h[q < 3.5] = y - 3; p.spring = y


def ground(p):
    (sx, sz), b = spots(p.land); hyp = lambda x, z: np.hypot(p.gx - x, p.gz - z) + 3 * noise(p.gx, p.gz, 11, 82)
    if p.near(sx, sz, 80):
        q = hyp(sx, sz); p.free &= q > SNAKE; n = noise(p.gx, p.gz, 9, 83, 2); p.paint(np.s_[:], (q < SNAKE - 2) & (n > 0.18) & (p.F["gorge"] > 8), (("coarse_dirt", 50), ("rooted_dirt", 30), ("gravel", 20)), 84)
    for x, z in CAMPS + LAIRS:
        if p.near(x, z, 30): q = hyp(x, z); p.free &= q > 11; p.paint(np.s_[:], q < 6, (("coarse_dirt", 60), ("dirt_path", 25), ("rooted_dirt", 15)), 85)
    if p.near(*SPRING, 30): p.free &= hyp(*SPRING) > 10
    if p.near(b[0], b[1], 60): p.free &= ~((np.abs(p.gz - b[1]) < 9) & (np.abs(p.gx - b[0]) < 48))


def build(p):
    c = p.c; land = p.land; b = land.places["bridge"]; r = random.Random(77); y0 = lambda x, z: int(p.h[p.ix(x, z)[::-1]]) + 1
    if p.near(*b, -60): bridge(p, *b)
    (sx, sz), _ = spots(land)
    if p.near(sx, sz, -44): snakes_ground(p, sx, sz)
    for x, z, way, words in SIGNS:
        if p.near(x, z, -3): f = Frame(c, x, y0(x, z), z, "swne".index(way)); f.set(0, 0, 0, "cobblestone"); f.fill(0, 1, 0, 0, 3, 0, "spruce_fence"); f.set(0, 2, 0, "stripped_spruce_log[axis=x]"); f.set(0, 2, 1, "spruce_wall_sign[facing=south]", words); f.set(0, 4, 0, "lantern[hanging=false]")
    for i, (x, z) in enumerate(CAMPS):
        if p.near(x, z, -16): camp(Frame(c, x, y0(x, z), z, i), r)
    for i, (x, z) in enumerate(LAIRS):
        if p.near(x, z, -16): lair(Frame(c, x, y0(x, z), z, i), random.Random(i))
    x, z = SPRING
    if p.near(x, z, -16):
        for a in range(-9, 10):
            for e in range(-9, 10):
                if y0(x + a, z + e) <= p.spring:
                    for h in range(y0(x + a, z + e), p.spring + 1): c.set(x + a, h, z + e, "water[level=0]")
        for a, e in ((-7, -3), (5, 5), (-4, 6), (7, -2)): T.rock(c, x + a, p.spring, z + e, r)
        for a, e in ((1, 2), (-2, 1), (2, -2)): c.set(x + a, p.spring + 1, z + e, "lily_pad") if c.get(x + a, p.spring, z + e).startswith("water") else None


def bridge(p, bx, bz):
    """The rope bridge: planks on ropes, sagging in the middle, three wide."""
    c = p.c; y = 91; ground = lambda x: int(p.h[p.ix(x, bz)[::-1]]); a, e = bx, bx
    while ground(a) < y - 1: a -= 1
    while ground(e) < y - 1: e += 1
    n = e - a; r = random.Random(4); sag = max(3, n // 12); deck = {}
    for x in range(a - 1, e + 2):
        t = np.clip((x - a) / n, 0, 1); deck[x] = round(2 * (y - 0.5 - sag * 4 * t * (1 - t))) / 2            # height of the walk, in halves
    for x, h in deck.items():
        whole = int(math.floor(h)); s = "[type=bottom]" if h > whole else "[type=top]"; q = whole if h > whole else whole - 1                                 # a slab whose top is at h
        for d in (-1, 0, 1): c.set(x, q, bz + d, ("spruce_slab" if (x * 7 + d) % 9 else "dark_oak_slab") + s)
        for d in (-2, 2):
            c.set(x, q, bz + d, "stripped_dark_oak_log[axis=x]" if q < y - 1 else "spruce_planks"); c.set(x, q + 1, bz + d, "spruce_fence")
            if (x - a) % 4 == 0: c.set(x, q + 2, bz + d, "spruce_fence")
    for x, out in ((a - 1, -1), (e + 1, 1)):                   # the posts, with ropes running down to the ground
        for d in (-2, 2):
            c.fill(x, y - 3, bz + d, x, y + 5, bz + d, "stripped_spruce_log[axis=y]"); c.set(x, y + 6, bz + d, "spruce_slab[type=bottom]"); c.set(x, y + 3, bz + d // 2 * 3, "lantern[hanging=true]"); c.set(x, y + 4, bz + d // 2 * 3, "spruce_fence")
            for i in range(1, 6): c.set(x + out * i, y + 5 - i, bz + d, "spruce_fence")
            for i in range(1, 6):
                if c.get(x - out * i, y + 5 - i, bz + d) == "air": c.set(x - out * i, y + 5 - i, bz + d, "spruce_fence")
        c.fill(x, y + 5, bz - 1, x, y + 5, bz + 1, "stripped_spruce_log[axis=z]")
        c.fill(x, y - 1, bz - 1, x, y - 1, bz + 1, "spruce_planks"); c.fill(x, y, bz - 1, x + out * 3, y + 3, bz + 1, "air")
    # a way up for whoever falls: a ladder in the rock on the forest's side
    z = bz + 16; x = bx
    while int(p.h[p.ix(x, z)[::-1]]) < 60: x += 1
    while int(p.h[p.ix(x, z)[::-1]]) < y - 1 and x < bx + 60: x += 1
    top = int(p.h[p.ix(x, z)[::-1]]); w = x
    while int(p.h[p.ix(w, z)[::-1]]) >= 62: w -= 1
    for i in range(w, x):
        for d in (-1, 0, 1):
            c.fill(i, 63, z + d, i, top + 3, z + d, "air")
            c.fill(i, 58, z + d, i, 62, z + d, "stone")
    for d in (-1, 0, 1): c.fill(x, 58, z + d, x, top, z + d, "stone_bricks" if d else "stone")
    c.fill(x - 1, 63, z, x - 1, top, z, "ladder[facing=west]"); c.set(x, top + 1, z - 1, "spruce_fence"); c.set(x, top + 2, z - 1, "lantern[hanging=false]"); c.set(x, top + 1, z + 1, "spruce_fence"); c.fill(x, top + 1, z, x, top + 3, z, "air")


def snakes_ground(p, x, z):
    """Open ground before the bridge: bones, broken carts and shields of those who tried."""
    c = p.c; r = random.Random(9); y = lambda a, b: int(p.h[p.ix(a, b)[::-1]]) + 1
    for i in range(9):                                         # a ring of rocks, open towards the road
        a = 0.6 + i * 0.63 + r.uniform(-0.15, 0.15); u, v = x + round(SNAKE * 0.95 * math.cos(a)), z + round(SNAKE * 0.95 * math.sin(a))
        if abs(v - z) > 9: T.rock(c, u, y(u, v), v, r)
    for u, v, ax in ((-12, -14, "x"), (9, 17, "z"), (-4, 20, "x")):                                                          # ribs
        for i in range(0, 9, 2):
            for s in (-2, 2): a, b = (x + u + i, z + v + s) if ax == "x" else (x + u + s, z + v + i); h = y(a, b); c.fill(a, h, b, a, h + 2, b, "bone_block[axis=y]"); d = -s // 2; e = (a, b + d) if ax == "x" else (a + d, b); c.set(e[0], h + 3, e[1], "bone_block[axis=%s]" % ("z" if ax == "x" else "x"))
        for i in range(-2, 10): a, b = (x + u + i, z + v) if ax == "x" else (x + u, z + v + i); c.set(a, y(a, b), b, "bone_block[axis=%s]" % ax) if i % 3 else None
    for u, v in ((14, -18), (-18, 12)): B.cart(Frame(c, x + u, y(x + u, z + v), z + v, r.randrange(4)))
    for i in range(16):
        a, d = r.uniform(0, 6.28), r.uniform(8, SNAKE - 5); u, v = x + round(d * math.cos(a)), z + round(d * math.sin(a))
        if c.get(u, y(u, v), v) == "air" and abs(v - z) > 4: c.set(u, y(u, v), v, r.choice(("skeleton_skull[rotation=3]", "cobweb", "dead_bush", "bone_block[axis=x]", "skeleton_skull[rotation=9]")))


def camp(f, r):
    f.set(0, 0, 0, "campfire[lit=true,facing=south]")
    for x, z, w in ((-3, 0, "z"), (3, 0, "z"), (0, 3, "x")): f.fill(x - (w == "x"), 0, z - (w == "z"), x + (w == "x"), 0, z + (w == "z"), f"spruce_log[axis={w}]")
    for z in range(-7, -3):                                    # a tent
        for i in range(3): f.set(-2 + i, i, z, "white_wool" if i < 2 else "brown_wool"); f.set(2 - i, i, z, "white_wool" if i < 2 else "brown_wool")
    f.set(0, 0, -6, "green_bed[facing=north,part=head]"); f.set(0, 0, -5, "green_bed[facing=north,part=foot]"); f.set(5, 0, -3, "barrel[facing=up]"); f.set(5, 1, -3, "lantern[hanging=false]"); f.set(5, 0, -4, "crafting_table")


def lair(f, r):
    """Two crooked huts of sticks and hide round a fire."""
    f.set(0, 0, 0, "campfire[lit=true,facing=south]"); f.set(1, 0, 1, "cobblestone"); f.set(-1, 0, 1, "cobblestone")
    for ox, oz in ((-6, -3), (5, -5)):
        for x in range(-2, 3):
            for z in range(-2, 3):
                e = max(abs(x), abs(z)); q = 3 - e
                if e == 2 and (x or z != 2): f.set(ox + x, 0, oz + z, r.choice(("dark_oak_log[axis=y]", "stripped_spruce_log[axis=y]", "spruce_planks", "coarse_dirt"))); f.set(ox + x, 1, oz + z, r.choice(("brown_wool", "spruce_planks", "brown_wool", "oak_leaves[persistent=true]")))
                f.set(ox + x, 1 + q if e < 2 else 2, oz + z, "brown_wool" if r.random() < 0.7 else "gray_wool") if e < 2 or r.random() < 0.8 else None
        f.fill(ox, 0, oz + 2, ox, 1, oz + 2, "air"); f.set(ox + 1, 0, oz - 1, "barrel[facing=up]"); f.set(ox - 1, 0, oz, "hay_block[axis=x]")
    for x, z in ((4, 3), (-4, 4)): f.fill(x, 0, z, x, 2, z, "dark_oak_fence"); f.set(x, 3, z, "skeleton_skull[rotation=0]")
    f.set(2, 0, -2, "cobblestone"); f.set(3, 0, -1, "bone_block[axis=x]")
