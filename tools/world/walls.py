"""Town walls, for a closed line of corners with gates where it runs north to south at x = each of `gates`, z = 0."""
from __future__ import annotations
import math, random

import numpy as np

from . import houses as B
from .canvas import Frame
from .land import TOWN, line_distance

Y = TOWN + 1; TOP = 9                                          # where people stand; how high the walk on the castle's wall is
FIELDSTONE = (("cobblestone", 50), ("stone", 18), ("andesite", 14), ("mossy_cobblestone", 10), ("stone_bricks", 8))


def simple(p, line, gates, within):
    """A plain field stone wall, four and a half blocks high, a square pillar at every corner, and gates of timber."""
    c = p.c; X, Z = np.meshgrid(np.arange(-90, 91), np.arange(-84, 83)); d = within(X, Z); r = random.Random(2)
    for i in np.argwhere(np.abs(d) < 0.98):
        x, z = int(X[tuple(i)]), int(Z[tuple(i)])
        for y in range(-4, 4): c.set(x, Y + y, z, B.pick(r, FIELDSTONE))
        c.set(x, Y + 4, z, "cobblestone_slab[type=bottom]")
    for x, z in line:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): c.fill(x + a, Y - 4, z + b, x + a, Y + 5, z + b, "stone_bricks" if a and b else "cobblestone"); c.set(x + a, Y + 6, z + b, "stone_brick_slab[type=bottom]")
        c.set(x, Y + 6, z, "stone_bricks"); c.set(x, Y + 7, z, "lantern[hanging=false]")
    for g in gates: timber_gate(p, g, lookout=g < 0)


def timber_gate(p, gx, lookout):
    """Two thick posts, a beam and a small roof; its leaves stand open. With a lookout: a platform for a guard on top."""
    out = 1 if gx > 0 else -1; f = Frame(p.c, gx, Y, 0, 3 if out > 0 else 1); wood = "dark_oak_log[axis=y]"     # (+z: out of the town)
    f.fill(-3, 0, -2, 3, 12, 2, "air"); top = 6 if lookout else 5
    for x in (-4, 4): f.fill(x, -3, -1, x, top, 1, "stone_bricks"); f.fill(x, 0, -1, x, top, -1, wood); f.fill(x, 0, 1, x, top, 1, wood); f.fill(x, 4, 0, x, top, 0, "spruce_planks")
    for z in (-1, 1): f.fill(-5, top, z, 5, top, z, "dark_oak_log[axis=x]"); f.set(-3, top - 1, z, f"dark_oak_stairs[facing=west,half=top]"); f.set(3, top - 1, z, f"dark_oak_stairs[facing=east,half=top]")
    f.fill(-3, top, 0, 3, top, 0, "spruce_planks"); base = top
    if lookout:
        base = top + 4; f.fill(-4, top, -2, 4, top, 2, "spruce_planks")
        for x in (-4, 4):
            for z in (-2, 2): f.fill(x, top + 1, z, x, base, z, "dark_oak_log[axis=y]")
        for x in range(-3, 4): f.set(x, top + 1, 2, "spruce_fence"); f.set(x, top + 1, -2, "spruce_fence")
        for z in (-1, 0, 1): f.set(-4, top + 1, z, "spruce_fence"); f.set(4, top + 1, z, "spruce_fence")
        f.fill(4, 0, -2, 4, top, -2, "ladder[facing=north]"); f.fill(4, 0, -1, 4, top, -1, wood); f.set(4, top + 1, -2, "air"); f.set(4, top + 2, -2, "air"); f.set(4, top + 3, -2, "air"); f.set(3, top + 1, -2, "air"); f.set(4, top + 1, -1, "air"); f.set(0, base - 1, 0, "lantern[hanging=true]"); f.set(0, base, 0, "spruce_planks")
        for z in (-2, 2): f.fill(-4, base, z, 4, base, z, "dark_oak_log[axis=x]")
        B.roof(f, 2, -4, 4, base, "spruce", "spruce_planks", "x", False)
    else: B.roof(f, 1, -4, 4, base + 1, "spruce", "spruce_planks", "x", False)
    for x, e in ((-3, "west"), (3, "east")): f.fill(x, 0, -4, x, 3, -2, "spruce_planks"); f.fill(x, 1, -4, x, 1, -2, "stripped_spruce_log[axis=z]"); f.fill(x, 3, -4, x, 3, -2, "stripped_spruce_log[axis=z]")
    f.set(0, top, 2, "dark_oak_wall_sign[facing=south]" if not lookout else "spruce_planks", ["", "FIRSTIA", "Town of", "Beginnings"])
    if lookout: f.set(0, top, 3, "dark_oak_wall_sign[facing=south]", ["", "FIRSTIA", "Town of", "Beginnings"])
    for x in (-4, 4): f.set(x, 3, 2, "wall_torch[facing=south]")


def castle(p, line, gates, within):
    """A high wall with a walk on it, a round tower at every corner and two-towered gatehouses."""
    c = p.c; X, Z = np.meshgrid(np.arange(-88, 89), np.arange(-82, 81)); d = within(X, Z); at = 0.0; run = np.zeros(X.shape); best = np.full(X.shape, 1e9); mid = (0, 0); r = random.Random(1)
    for a, b in zip(line, line[1:] + line[:1]): e = line_distance(X, Z, [a, b]); L = math.dist(a, b); t = ((X - a[0]) * (b[0] - a[0]) + (Z - a[1]) * (b[1] - a[1])) / L; k = e < best; run[k] = (at + t)[k]; best = np.minimum(best, e); at += L
    for i in np.argwhere(np.abs(d) < 3):
        x, z, q = int(X[tuple(i)]), int(Z[tuple(i)]), float(d[tuple(i)]); s = float(run[tuple(i)])
        if q > 1.6 or q < -2.6: continue
        for y in range(-6, TOP): 
            if q >= -1.6 or y < 2: c.set(x, Y + y, z, B.pick(r, B.STONES))
        if q < -1.6: c.set(x, Y + 2, z, "stone_brick_slab[type=bottom]"); continue
        c.set(x, Y + TOP - 1, z, "stone_bricks" if q < 1 else "polished_andesite")
        if q < -0.6: c.set(x, Y + TOP, z, B.pick(r, B.STONES)); c.set(x, Y + TOP + 1, z, B.pick(r, B.STONES)) if s % 4 < 2 else None
    for x, z in line: tower(p, x, z, d, X, Z)
    for x in gates: gatehouse(p, x)


def tower(p, tx, tz, d, X, Z):
    c = p.c; r = random.Random(tx * 100 + tz); high = TOP + 4; n = 5
    for a in range(-n - 1, n + 2):
        for b in range(-n - 1, n + 2):
            q = math.hypot(a, b); x, z = tx + a, tz + b
            if q > 4.7:
                if q <= 5.7: 
                    for y in (high, high + 1): c.set(x, Y + y, z, B.pick(r, B.STONES) if y == high or (a + b) % 2 else "air")
                continue
            for y in range(-6, high + 1): c.set(x, Y + y, z, B.pick(r, B.STONES) if q > 3.6 or y < 0 or y in (TOP - 1, high) else "air")
            for y in range(high + 1, high + 4): c.set(x, Y + y, z, "air")
            along = abs(float(d[tz + b + 82, tx + a + 88])) < 0.95
            if q > 3.6 and along:
                for y in (TOP, TOP + 1): c.set(x, Y + y, z, "air")
    for a, b in ((-3, -3), (3, -3), (-3, 3), (3, 3)): c.fill(tx + a, Y + high + 1, tz + b, tx + a, Y + high + 3, tz + b, "spruce_fence")
    for i in range(7):                                         # the pointed roof
        q = 5.6 - i * 0.86
        for a in range(-6, 7):
            for b in range(-6, 7):
                e = math.hypot(a, b)
                if e <= q: c.set(tx + a, Y + high + 4 + i, tz + b, "dark_oak_planks" if e <= q - 1.1 else f"dark_oak_stairs[facing={('west' if a > 0 else 'east') if abs(a) > abs(b) else ('north' if b > 0 else 'south')}]")
    c.set(tx, Y + high + 10, tz, "dark_oak_fence"); c.set(tx, Y + TOP + 2, tz, "lantern[hanging=true]"); c.set(tx, Y + TOP + 3, tz, "iron_chain[axis=y]"); c.set(tx, Y + 6, tz, "lantern[hanging=true]"); c.set(tx, Y + 7, tz, "iron_chain[axis=y]")
    out, away = ((1, 0), "west") if tx > 0 else ((-1, 0), "east")                                                                       # a door towards the town, a ladder on the far side
    for i in (3, 4, 5): c.fill(tx - out[0] * i, Y, tz, tx - out[0] * i, Y + 1, tz, "air")
    for y in range(high + 1): c.set(tx + out[0] * 3, Y + y, tz, f"ladder[facing={away}]")
    c.fill(tx + out[0] * 4, Y, tz, tx + out[0] * 4, Y + high, tz, "stone_bricks")


def gatehouse(p, gx):
    c = p.c; r = random.Random(gx); out = 1 if gx > 0 else -1; S = lambda: B.pick(r, B.STONES); high = TOP + 5
    for x in range(gx - 4, gx + 5):
        for z in range(-11, 12):
            passage = abs(z) <= 3; edge = abs(x - gx) == 4 or abs(z) in (4, 11)
            for y in range(-6 if not passage else -1, high):
                if passage and 0 <= y < 6 - (abs(z) == 3): c.set(x, Y + y, z, "air")
                elif y < 0 and passage: c.set(x, Y + y, z, r.choice(("cobblestone", "stone_bricks", "gravel")))
                elif edge or y < 0 or y in (6, 7, TOP - 1, high - 1): c.set(x, Y + y, z, S())
                else: c.set(x, Y + y, z, "air")
            if abs(x - gx) == 4 or abs(z) == 11:
                c.set(x, Y + high, z, S())
                if (x + z) % 3: c.set(x, Y + high + 1, z, S())
    for z in (-3, 3):
        for x in (gx - 4, gx + 4): c.set(x, Y + 5, z, f"stone_brick_stairs[facing={'south' if z > 0 else 'north'},half=top]")
    for z in range(-3, 4): c.set(gx + out * 2, Y + 5, z, "iron_bars"); (c.set(gx + out * 2, Y + 4, z, "iron_bars") if abs(z) < 3 or 1 else None)
    f = Frame(c, gx + 5 * out, Y, 0, 3 if out > 0 else 1)
    for a in (-6, 6): f.set(a, 9, 0, "blue_wall_banner[facing=south]"); f.set(a, 4, 0, "wall_torch[facing=south]")
    f.set(0, 8, 0, "dark_oak_wall_sign[facing=south]", ["", "FIRSTIA", "Town of", "Beginnings"]); f.set(-1, 9, 0, "blue_wall_banner[facing=south]"); f.set(1, 9, 0, "blue_wall_banner[facing=south]")
    g = Frame(c, gx - 5 * out, Y, 0, 1 if out > 0 else 3)
    for a in (-5, 5): g.set(a, 3, 0, "wall_torch[facing=south]")
    for s in (-1, 1):                                          # the two guard rooms: a door to the town, a ladder up to the walk and the roof
        z = 7 * s; c.fill(gx - out * 4, Y, z, gx - out * 4, Y + 1, z, "air"); lx = gx + out * 3; [c.set(lx, Y + y, z, f"ladder[facing={'west' if out > 0 else 'east'}]") for y in range(high)]
        c.set(gx, Y + 5, z, "lantern[hanging=true]"); c.set(gx, Y + TOP + 3, z, "lantern[hanging=true]"); c.set(gx - out * 3, Y, z + 3, "barrel[facing=up]"); c.set(gx - out, Y, z + 3, "crafting_table" if s > 0 else "target")
        for i in (-1, 0, 1): c.fill(gx + i, Y + TOP, 11 * s, gx + i, Y + TOP + 1, 11 * s, "air"); c.fill(gx + i, Y + TOP, 4 * s, gx + i, Y + TOP + 1, 4 * s, "air")
    c.fill(gx + 4 * out, Y + TOP + 1, -1, gx + 4 * out, Y + TOP + 1, 1, "iron_bars"); c.fill(gx - 4 * out, Y + TOP + 1, -1, gx - 4 * out, Y + TOP + 1, 1, "iron_bars")
