"""What stands between the towns: the rope bridge over the gorge and the snake's ground before it, and along the forest road signposts, camps and a spring."""
from __future__ import annotations
import math, random

import numpy as np

from . import trees as T
from .canvas import Frame
from .land import noise

SIGNS = [(-113, 5, "e", ["Rampant Forest", "Keep to the", "road"]), (-176, 14, "e", ["Firstia  >", "", "<  Secondil"]), (-172, 88, "e", ["The bridge", "THE SNAKE", "is near. Turn", "back!"]), (-284, 50, "e", ["Secondil", "The Crafted", "City"])]
CAMPS = [(-118, -58), (-122, 98)]                             # a traveller's fire beside the road
LAIRS = [(-150, 235), (-68, -322), (-212, 104)]                 # the goblins' huts, away from it
SPRING = (-116, 40); SNAKE, DIRT = 24, 18                                # the snake's clearing, and the round of bare dirt in it (radius)

LAMPS = 20                                                     # blocks between two lanterns along the forest road


def lamps(land):
    """Lantern posts along the forest road, now on this side of it, now on that: (x, z, dx, dz towards the road). None in the towns, in the snake's clearing, on the bridge or before a sign."""
    if hasattr(land, "lamps"): return land.lamps
    P = np.array(land.roads["Forest road"], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; (sx, sz), b = spots(land); s = land.places["secondil"]; out = []
    for i, q in enumerate(np.arange(0, d[-1], LAMPS)):
        x, z = np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1]); a, e = np.interp(q + 2, d, P[:, 0]) - np.interp(q - 2, d, P[:, 0]), np.interp(q + 2, d, P[:, 1]) - np.interp(q - 2, d, P[:, 1]); n = np.hypot(a, e) or 1; k = 1 if i % 2 else -1; nx, nz = -e / n * k, a / n * k; X, Z = round(x + 5 * nx), round(z + 5 * nz); far = lambda u, v, r: np.hypot(X - u, Z - v) > r
        if X > -100 or not far(sx, sz, SNAKE + 6) or not far(*b, 32) or not far(*s, 106) or not all(far(u, v, 8) for u, v, *_ in SIGNS) or not all(far(u, v, 14) for u, v in CAMPS) or not far(*SPRING, 14): continue
        out.append((X, Z, *((-int(np.sign(nx)), 0) if abs(nx) > abs(nz) else (0, -int(np.sign(nz))))))
    land.lamps = out; return out


def spots(land): b = land.places["bridge"]; return (b[0] + 44, b[1]), b


def shape(p):
    """Level ground for the snake, and for the camps."""
    (sx, sz), b = spots(p.land); h = p.F["height"]; hyp = lambda x, z: np.hypot(p.gx - x, p.gz - z); near = lambda x, z: p.near(x, z, -16)                  # (a tile only makes what lies wholly in it; tiles overlap by more than that)
    if p.near(sx, sz, 90):
        q = hyp(sx, sz) + 2 * noise(p.gx, p.gz, 9, 86); ring = (q > SNAKE) & (q < SNAKE + 20) & (p.gx > sx + 4); p.F["forest"][ring] = np.maximum(p.F["forest"][ring], 70)                    # trees behind it; towards the bridge lies open meadow, as in the anime
        t = np.clip((SNAKE + 22 - hyp(sx, sz)) / 22, 0, 1) * (p.F["gorge"] > 9); h[:] = h * (1 - t) + 90 * t
    for x, z in CAMPS + LAIRS:
        if near(x, z): t = np.clip((15 - hyp(x, z)) / 7, 0, 1); i, k = p.ix(x, z); h[:] = h * (1 - t) + round(float(h[k, i])) * t
    x, z = SPRING
    if near(x, z): i, k = p.ix(x, z); y = round(float(h[k, i])); q = hyp(x, z) + 1.5 * noise(p.gx, p.gz, 7, 81); t = np.clip((14 - q) / 6, 0, 1); h[:] = h * (1 - t) + y * t; h[q < 6] = y - 2; h[q < 3.5] = y - 3; p.spring = y


def ground(p):
    (sx, sz), b = spots(p.land); hyp = lambda x, z: np.hypot(p.gx - x, p.gz - z) + 3 * noise(p.gx, p.gz, 11, 82)
    if p.near(sx, sz, 80):
        q = np.hypot(p.gx - sx, p.gz - sz); p.free &= q + 1.5 * noise(p.gx, p.gz, 11, 82) > SNAKE
        tuft = (q > DIRT - 4) & (noise(p.gx, p.gz, 3, 87) > 0.62); bare = q + 0.9 * noise(p.gx, p.gz, 4, 83) < DIRT; bare |= (np.abs(p.gz - sz) < 4 + noise(p.gx, p.gz, 4, 88)) & (p.gx < sx) & (p.gx > sx - 21)
        p.paint(np.s_[:], bare & ~tuft, (("packed_mud", 34), ("coarse_dirt", 34), ("dirt", 24), ("rooted_dirt", 8)), 84)
    for x, z in CAMPS + LAIRS:
        if p.near(x, z, 30): q = hyp(x, z); p.free &= q > 11; p.paint(np.s_[:], q < 6, (("coarse_dirt", 60), ("dirt_path", 25), ("rooted_dirt", 15)), 85)
    if p.near(*SPRING, 30): p.free &= hyp(*SPRING) > 10
    for x, z, *_ in lamps(p.land):
        if p.near(x, z, 6): p.free &= np.hypot(p.gx - x, p.gz - z) > 2.5
    if p.near(b[0], b[1], 60): p.free &= ~((np.abs(p.gz - b[1]) < 9) & (np.abs(p.gx - b[0]) < 48))


def build(p):
    c = p.c; land = p.land; b = land.places["bridge"]; r = random.Random(77); y0 = lambda x, z: int(p.h[p.ix(x, z)[::-1]]) + 1
    if p.near(*b, -60): bridge(p, *b)
    (sx, sz), _ = spots(land)
    if p.near(sx, sz, -44): p.marks["snake"] = (sx, 91, sz, 90)
    for x, z, way, words in SIGNS:
        if p.near(x, z, -3): sign(p, x, z, way, words)
    for x, z, a, e in lamps(land):
        if p.near(x, z, -3): y = y0(x, z); c.set(x, y - 1, z, "cobblestone"); c.set(x, y, z, "cobblestone_wall"); c.fill(x, y + 1, z, x, y + 3, z, "spruce_fence"); c.set(x + a, y + 3, z + e, "spruce_fence"); c.set(x + a, y + 2, z + e, "lantern[hanging=true]")
    for i, (x, z) in enumerate(CAMPS):
        if p.near(x, z, -16): camp(Frame(c, x, y0(x, z), z, i), r)
    for i, (x, z) in enumerate(LAIRS):
        if p.near(x, z, -16): lair(Frame(c, x, y0(x, z), z, i), random.Random(i)); p.marks[f"lair_{i + 1}"] = (*Frame(c, x, y0(x, z), z, i).at(0, 0, 4), 90 * i)          # (for the goblins of the camp: 5 x 5 free and level)
    x, z = SPRING
    if p.near(x, z, -16):
        for a in range(-9, 10):
            for e in range(-9, 10):
                if y0(x + a, z + e) <= p.spring:
                    for h in range(y0(x + a, z + e), p.spring + 1): c.set(x + a, h, z + e, "water[level=0]")
        for a, e in ((-7, -3), (5, 5), (-4, 6), (7, -2)): T.rock(c, x + a, p.spring, z + e, r)
        for a, e in ((1, 2), (-2, 1), (2, -2)): c.set(x + a, p.spring + 1, z + e, "lily_pad") if c.get(x + a, p.spring, z + e).startswith("water") else None


def sign(p, x, z, way, words):
    f = Frame(p.c, x, int(p.h[p.ix(x, z)[::-1]]) + 1, z, "swne".index(way)); f.set(0, 0, 0, "cobblestone"); f.fill(0, 1, 0, 0, 3, 0, "spruce_fence"); f.set(0, 2, 0, "stripped_spruce_log[axis=x]"); f.set(0, 2, 1, "spruce_wall_sign[facing=south]", words); f.set(0, 4, 0, "lantern[hanging=false]")


ROPE = "stripped_oak_log"


def rope(p, a, b, thick=0.11):
    """A straight piece of rope between two points: a block drawn thin and turned (a display), since the game has no rope that hangs freely."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = float(np.linalg.norm(d)); d /= n; q = np.array([d[2], 0, -d[0], 1 + d[1]]); q /= np.linalg.norm(q); v, w = q[:3], q[3]; o = np.array([-thick / 2, 0, -thick / 2]); o = o + 2 * np.cross(v, np.cross(v, o) + w * o)
    display(p, (a + b) / 2, ROPE, o + (a - b) / 2, q, (thick, n, thick))                                 # (it takes its light from where it is: the middle, not the wood it is tied to)


def hang(p, a, b, sag, parts):
    a, b = np.array(a, float), np.array(b, float); P = [a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, parts + 1)]
    for u, v in zip(P, P[1:]): rope(p, u, v)


def wound(p, x, y, z, out): display(p, (x + 0.5 + out, y, z + 0.5), ROPE, (-0.57 - out, 0, -0.57), (0, 0, 0, 1), (1.14, 0.17, 1.14))


def display(p, at, block, move, turn, scale):
    f = lambda v: "[" + ",".join(f"{float(q):.4f}f" for q in v) + "]"; p.displays.append((*(round(float(v), 3) for v in at), f'{{Tags:["slf.world_part"],view_range:2f,block_state:{{Name:"minecraft:{block}"}},transformation:{{translation:{f(move)},left_rotation:{f(turn)},right_rotation:[0f,0f,0f,1f],scale:{f(scale)}}}}}'))


def bridge(p, bx, bz):
    """The rope bridge: planks on ropes, sagging in the middle, three wide."""
    c = p.c; y = 91; ground = lambda x: int(p.h[p.ix(x, bz)[::-1]]); a, e = bx, bx
    while ground(a) < y - 1: a -= 1
    while ground(e) < y - 1: e += 1
    n = e - a; r = random.Random(4); sag = max(3, n // 12); deck = {}
    for x in range(a - 1, e + 2):
        t = np.clip((x - a) / n, 0, 1); deck[x] = round(2 * (y - 0.5 - sag * 4 * t * (1 - t))) / 2            # height of the walk, in halves
    p.marks["gate"] = (e + 1, y, bz, 90)
    rail = []
    for x, h in deck.items():
        whole = int(math.floor(h)); s = "[type=bottom]" if h > whole else "[type=top]"; q = whole if h > whole else whole - 1                                 # a slab whose top is at h
        for d in (-1, 0, 1): c.set(x, q, bz + d, ("spruce_slab" if (x * 7 + d) % 9 else "dark_oak_slab") + s)
        post = (x - a) % 3 == 0 and a < x < e; rail += [(x + 0.5, q + 1, h)] if post else []
        for d in (-2, 2):                                      # (between the posts are only ropes to see, but nobody falls through)
            c.set(x, q, bz + d, "stripped_dark_oak_log[axis=x]" if q < y - 1 else "spruce_planks")
            if a <= x <= e: c.fill(x, q + 1, bz + d, x, q + 2, bz + d, "barrier")
            if post: c.set(x, q + 1, bz + d, "spruce_fence")
    for x, out in ((a - 1, -1), (e + 1, 1)):                   # an arch at each end: tall posts that stand out over the crossbeam
        c.fill(x, y, bz - 2, x + out * 3, y + 3, bz + 2, "air"); c.fill(x, y - 1, bz - 2, x, y - 1, bz + 2, "spruce_planks"); c.fill(x, y + 5, bz - 2, x, y + 5, bz + 2, "stripped_spruce_log[axis=z]")
        for d in (-3, 3):
            c.fill(x, y - 3, bz + d, x, y + 7, bz + d, "stripped_spruce_log[axis=y]"); X, Z, s = x + 0.5, bz + d + 0.5, 1 if d > 0 else -1
            for h in (0.55, 0.85, 1.15, 4.55, 4.8, 6.0, 6.25, 6.5): wound(p, x, y + h, bz + d, out)
            rope(p, (X + out * 0.45, y + 6.2, Z), (X + out * 5.5, y - 0.1, Z + s * 0.8)); near = rail[0] if out < 0 else rail[-1]
            hang(p, (X - out * 0.45, y + 6.1, Z), (near[0] - out * 6, [q for q in rail if q[0] == near[0] - out * 6][0][1] + 0.95, bz + (2 if d > 0 else -2) + 0.5), 1.6, 5)
            for k in (0.5, 0.95): rope(p, (X - out * 0.4, y + k + 0.3, Z - s * 0.3), (near[0], near[1] + k, bz + (2 if d > 0 else -2) + 0.5))
    for (xa, ya, _), (xb, yb, _) in zip(rail, rail[1:]):
        for d in (-2, 2):
            for k in (0.5, 0.95): hang(p, (xa, ya + k, bz + d + 0.5), (xb, yb + k, bz + d + 0.5), 0.12, 2)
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
