"""Firstia, the town of beginnings: where everything stands. x to the east, z to the south, the well at 0,0.

HOUSES: (x, z of the front door, the way it faces: s w n e, width, depth, floors, look, then what else houses.cottage takes)."""
from __future__ import annotations
import math, random

import numpy as np

from . import houses as B, trees as T, walls
from .canvas import Frame
from .land import TOWN, noise, rnd, line_distance

Y = TOWN + 1                                                   # where people stand
WALL = [(-79, -30), (-79, 30), (-56, 58), (-8, 70), (46, 62), (79, 32), (79, -28), (58, -58), (6, -72), (-52, -62)]
GATES = (-79, 79); WALLS = "simple"                          # "simple": low and plain, timber gates; "castle": high, with towers and gatehouses
STREETS = [([(-79, 0), (-45, 1), (-14, 0), (14, 0), (46, -1), (79, 0)], 4.2), ([(0, -10), (1, -30), (0, -46)], 2.9), ([(0, 10), (-1, 30), (2, 44)], 2.9), ([(-60, -4), (-58, -28), (-36, -44), (0, -47), (34, -44), (60, -26), (62, 0), (60, 26), (34, 47), (2, 45), (-36, 45), (-60, 26), (-60, 0)], 1.9)]
PLAZA = 15.5
HOUSES = [
    # the main street, north side, then south side
    (-68, -7, "s", 9, 9, 2, "stonefoot", dict(rooms="guard", sign=["GUARD"], gable_front=False)), (-49, -6, "s", 9, 9, 1, "brown", dict()), (-37, -7, "s", 9, 11, 2, "plasterfoot", dict(rooms="alchemist", sign=["ALCHEMIST"])), (-25, -6, "s", 9, 9, 1, "shingle", dict(gable_front=False)),
    (25, -7, "s", 9, 9, 2, "shingle", dict()), (37, -7, "s", 11, 9, 1, "light", dict(gable_front=False, rooms="shop", sign=["WEAPONS"])), (50, -8, "s", 9, 11, 2, "plaster", dict()), (70, -7, "s", 7, 7, 1, "brown", dict()),
    (-69, 7, "n", 9, 9, 1, "shingle", dict(gable_front=False)), (-49, 8, "n", 9, 11, 2, "brown", dict()), (-37, 7, "n", 9, 9, 1, "light", dict()), (-25, 8, "n", 9, 9, 2, "plaster", dict(gable_front=False)),
    (26, 7, "n", 9, 11, 2, "brown", dict(rooms="shop", sign=["ARMOUR"])), (53, 6, "n", 7, 9, 1, "shingle", dict()), (70, 7, "n", 7, 7, 1, "light", dict()),
    # round the square
    (-14, -20, "s", 15, 13, 2, "stonefoot", dict(rooms="inn", sign=["INN"], gable_front=False)), (14, -20, "s", 15, 13, 2, "plasterfoot", dict(rooms="hall", sign=["TOWN HALL"])), (-13, 20, "n", 13, 11, 2, "brown", dict(rooms="shop", sign=["ITEM"])), (13, 20, "n", 13, 11, 1, "stonefoot", dict(rooms="shop", sign=["TUTORIAL"], gable_front=False)),
    # the lanes along the wall
    (-46, -44, "e", 9, 9, 1, "brown", dict()), (-23, -53, "s", 9, 7, 1, "shingle", dict(gable_front=False)), (-28, -36, "n", 9, 9, 1, "light", dict()), (29, -36, "n", 9, 9, 1, "brown", dict()), (20, -53, "s", 9, 7, 1, "light", dict(gable_front=False)), (38, -50, "s", 9, 9, 2, "stonefoot", dict()),
    (67, -22, "w", 9, 7, 1, "shingle", dict(gable_front=False)), (67, 20, "w", 9, 7, 1, "brown", dict(gable_front=False)), (-26, 38, "s", 9, 9, 1, "plaster", dict()), (30, 38, "s", 9, 9, 1, "shingle", dict()), (-20, 51, "n", 9, 9, 1, "brown", dict()), (24, 53, "n", 9, 9, 1, "light", dict()), (-44, 50, "n", 9, 7, 1, "shingle", dict(gable_front=False)),
    (-67, -23, "e", 9, 7, 1, "light", dict(gable_front=False)), (-67, 23, "e", 9, 7, 1, "brown", dict(gable_front=False)),
]
STALLS = [(-7, -10, "s", "red", ("melon", "pumpkin", "red_candle[candles=4]"), ["FRUIT"]), (7, -10, "s", "yellow", ("cake", "hay_block[axis=y]", "cake"), ["BREAD"]), (-11, -4, "e", "green", ("potted_oak_sapling", "potted_fern", "potted_blue_orchid"), ["HERBS"]), (11, 4, "w", "blue", ("decorated_pot[facing=south]", "lantern", "flower_pot"), ["POTIONS"]), (-7, 10, "n", "orange", ("lectern[facing=south]", "bookshelf", "candle[candles=2]"), ["SKILLS"]), (7, 10, "n", "purple", ("flower_pot", "amethyst_cluster[facing=up]", "gold_block"), ["ACCESSORIES"]),
          (-57, 8, "n", "red", ("pumpkin", "melon", "hay_block[axis=y]"), ["PRODUCE"]), (58, -7, "s", "green", ("potted_red_tulip", "potted_allium", "potted_cornflower"), ["FLOWERS"]), (61, 7, "n", "yellow", ("dried_kelp_block", "barrel[facing=up]", "cake"), ["RATIONS"]), (-59, -8, "s", "blue", ("barrel[facing=up]", "flower_pot", "candle[candles=3]"), ["TOOLS"])]
FIELDS = [(98, -62, 152, -30, "wheat"), (98, 24, 140, 58, "wheat"), (146, 26, 180, 56, "carrots"), (100, 66, 140, 96, "potatoes"), (28, 88, 74, 118, "wheat"), (-30, 92, 16, 116, "beetroots"), (172, -70, 206, -40, "wheat"), (24, -118, 66, -92, "carrots")]
FARM = [(120, -16, "s", 11, 9, 1, "brown", dict(gable_front=False)), (160, -26, "s", 13, 11, 1, "shingle", dict(rooms="barn", chimney=False)), (152, 74, "w", 9, 9, 1, "light", dict())]
MILL = (118, -88); TURN = {"s": 0, "w": 1, "n": 2, "e": 3}
PEOPLE = [                                                     # who (slf:npc/body/<who>), x, z, the way they look
    ("elder", 9, -17, "s"), ("alchemist", -34, -5, "s"), ("guard_captain", -65, -5, "s"), ("farmer", 116, -13, "s"), ("town_guard", -74, -3, "e"), ("town_guard", -86, 5, "w"), ("town_guard", -86, -5, "w"), ("town_guard", 86, 5, "e"), ("town_guard", 86, -5, "e"),
    ("merchant", -7, -11, "s"), ("merchant", 7, -11, "s"), ("merchant", -12, -4, "e"), ("merchant", 12, 4, "w"), ("adventurer", -7, 11, "n"), ("merchant", 7, 11, "n"), ("merchant", -57, 9, "n"), ("merchant", 58, -8, "s"), ("merchant", 61, 8, "n"), ("merchant", -59, -9, "s"),
    ("townsman", -22, 2, "e"), ("townswoman", -20, 2, "w"), ("adventurer", 4, -5, "w"), ("child", -4, 5, "n"), ("child", -2, 6, "w"), ("townswoman", 33, 3, "n"), ("townsman", 44, -3, "s"), ("adventurer", -43, 3, "w"), ("townswoman", 2, 32, "n"), ("townsman", -2, -34, "s"), ("adventurer", 4, 17, "n")]


def footprint(x, z, way, w, d, more=1):
    """The ground a house takes, with `more` blocks around it: x0, z0, x1, z1."""
    a, b = (-(w // 2) - more, 1 - d - more), (w // 2 + more, more)
    for _ in range(TURN[way]): a, b = (-a[1], a[0]), (-b[1], b[0])
    return min(a[0], b[0]) + x, min(a[1], b[1]) + z, max(a[0], b[0]) + x, max(a[1], b[1]) + z
def lots(more=0): return [footprint(x, z, way, w, d, more) for x, z, way, w, d, *_ in HOUSES + FARM] + [footprint(x, z, way, 5, 4, more) for x, z, way, *_ in STALLS] + [footprint(0, -49, "s", 9, 17, more), footprint(43, 11, "n", 11, 9, more)]
def within(x, z):
    """How far inside the town wall (negative: outside)."""
    x, z = np.asarray(x, float), np.asarray(z, float); d = line_distance(x, z, WALL + WALL[:1]); odd = np.zeros(d.shape, bool)
    for (ax, az), (bx, bz) in zip(WALL, WALL[1:] + WALL[:1]):
        if az != bz: odd ^= ((az > z) != (bz > z)) & (x < (bx - ax) * (z - az) / (bz - az) + ax)
    return np.where(odd, d, -d)


BOX = (-112, -112, 143, 111)                                   # with the farm; at most 256 chunks: what the game loads at once
def people(p): return [(who, x, int(p.h[p.ix(x, z)[::-1]]) + 1, z, way) for who, x, z, way in PEOPLE]
def safe(p): return within(p.gx, p.gz) > -3
def keep(p):
    """Where nothing may grow by itself."""
    inner = within(p.gx, p.gz); p.free &= (inner < -7) | (inner > 6); a, b = p.ix(*MILL); p.free[b - 14:b + 15, a - 14:a + 15] = False
    for x0, z0, x1, z1 in lots(3): (a, b), (d, e) = p.ix(x0, z0), p.ix(x1, z1); p.free[b:e + 1, a:d + 1] = False


def shape(p):
    """Before anything is built: level fields."""
    for x0, z0, x1, z1, _ in FIELDS:
        X0, Z0 = p.ix(x0, z0); X1, Z1 = p.ix(x1, z1); h = p.F["height"]; y = float(np.median(h[Z0:Z1 + 1, X0:X1 + 1])); gx, gz = p.gx, p.gz; d = np.maximum(np.maximum(x0 - gx, gx - x1), np.maximum(z0 - gz, gz - z1)); t = np.clip(1 - d / 7, 0, 1); h[:] = h * (1 - t) + round(y) * t
    for x, z, way, w, d, *_ in FARM: x0, z0, x1, z1 = footprint(x, z, way, w, d, 2); d = np.maximum(np.maximum(x0 - p.gx, p.gx - x1), np.maximum(z0 - p.gz, p.gz - z1)); t = np.clip(1 - d / 7, 0, 1); a, b = p.ix(x, z); y = round(float(p.F["height"][b, a])); p.F["height"][:] = p.F["height"] * (1 - t) + y * t
    a, b = p.ix(*MILL); t = np.clip((16 - np.hypot(p.gx - MILL[0], p.gz - MILL[1])) / 8, 0, 1); p.F["height"][:] = p.F["height"] * (1 - t) + round(float(p.F["height"][b, a])) * t


def ground(p):
    """Streets and the square, painted on the grass."""
    for pts, w in STREETS:
        x0, z0, x1, z1 = min(a for a, _ in pts) - 6, min(b for _, b in pts) - 6, max(a for a, _ in pts) + 6, max(b for _, b in pts) + 6; (i0, k0), (i1, k1) = p.ix(x0, z0), p.ix(x1, z1); s = np.s_[k0:k1, i0:i1]; d = line_distance(p.gx[s], p.gz[s], pts) + 0.9 * noise(p.gx[s], p.gz[s], 5, 31); p.paint(s, d < w, (("coarse_dirt", 24), ("dirt_path", 60), ("packed_mud", 16)), 32)
    (i0, k0), (i1, k1) = p.ix(-20, -20), p.ix(20, 20); s = np.s_[k0:k1, i0:i1]; d = np.hypot(p.gx[s], p.gz[s]) + 0.8 * noise(p.gx[s], p.gz[s], 4, 33); p.paint(s, d < PLAZA, (("coarse_dirt", 12), ("dirt_path", 42), ("andesite", 14), ("stone_bricks", 20), ("cobblestone", 12)), 34); p.paint(s, d < 5.2, (("stone_bricks", 60), ("cobblestone", 25), ("mossy_stone_bricks", 15)), 35)


def field(p, x0, z0, x1, z1, crop):
    c = p.c; full = 3 if crop == "beetroots" else 7
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            i, k = p.ix(x, z); y = int(p.h[k, i])
            if x in (x0, x1) or z in (z0, z1): c.set(x, y, z, "dirt_path" if (x + z) % 5 else "coarse_dirt"); p.plain[k, i] = False
            elif (z - z0) % 9 == 5: c.set(x, y, z, "water[level=0]")
            else: c.set(x, y, z, "farmland[moisture=7]"); v = rnd(x, z, 51); w = float(noise(x, z, 14, 52)); c.set(x, y + 1, z, f"{crop}[age={int(np.clip(full - (w < -0.25) * full * 0.4 - (v < 0.2), 0, full))}]") if v > 0.03 else None
            p.plain[k, i] = p.free[k, i] = False
    m = Frame(c, (x0 + x1) // 2, int(p.h[p.ix((x0 + x1) // 2, (z0 + z1) // 2)[::-1]]) + 1, z0 + 9 + 2 * ((z1 - z0) > 25)); B.scarecrow(m); c.set(*m.at(0, -1, 0), "coarse_dirt")


def build(p):
    c = p.c; getattr(walls, WALLS)(p, WALL, GATES, within)
    for i, (x, z, way, w, d, floors, look, more) in enumerate(HOUSES + FARM): a, k = p.ix(x, z); B.cottage(Frame(c, x, int(p.h[k, a]) + 1, z, TURN[way]), w, d, floors, look, seed=i + 5, **{"door": 0, **more})
    for i, (x, z, way, colour, goods, sign) in enumerate(STALLS): B.stall(Frame(c, x, Y, z, TURN[way]), colour, goods, i, sign)
    B.well(Frame(c, 0, Y, 0)); B.chapel(Frame(c, 0, Y, -49)); B.smithy(Frame(c, 43, Y, 11, 2)); B.windmill(Frame(c, MILL[0], int(p.h[p.ix(*MILL)[::-1]]) + 1, MILL[1]))
    for f in FIELDS: field(p, *f)
    for x, z in ((-70, 4), (-43, -5), (-31, 6), (-19, -6), (19, 6), (31, -6), (44, -6), (64, -5), (-5, -22), (5, -32), (-5, 26), (4, 37), (-55, -30), (40, -40), (-40, 41), (44, 40), (58, 20), (57, -20), (-100, 7), (-100, -7), (98, 6)): i, k = p.ix(x, z); B.lamp(Frame(c, x, int(p.h[k, i]) + 1, z))
    B.cart(Frame(c, 32, Y, 5, 1)); B.cart(Frame(c, -31, Y, 3, 3)); B.cart(Frame(c, 142, int(p.h[p.ix(142, -14)[::-1]]) + 1, -14, 0))
    r = random.Random(5)
    for x, z in ((-52, 3), (-51, 5), (22, -4), (23, -4), (22, -5), (30, 5), (66, 4), (-20, -5), (-29, -5), (62, -5)): c.set(x, Y, z, r.choice(("barrel[facing=up]", "barrel[facing=up]", "hay_block[axis=y]", "composter")))
    for x in (-6, -3, 3, 6): c.set(x, Y, 52, "target"); c.set(x, Y + 1, 52, "target")                                                    # the training yard at the end of the south street
    for x in range(-9, 10): c.set(x, Y, 54, "spruce_fence")
    for x in (-9, 9): c.fill(x, Y, 47, x, Y, 54, "spruce_fence")
    for x, z in ((-7, 48), (7, 48)): c.set(x, Y, z, "spruce_fence"); c.set(x, Y + 1, z, "hay_block[axis=y]"); c.set(x, Y + 2, z, "carved_pumpkin[facing=north]")
    for x, z in ((-15, -39), (15, -41), (-46, 34), (46, 32), (-47, -24), (48, -29), (-16, 36), (17, 38), (-66, 38), (66, 36), (-38, 28), (38, 25)):  # trees in the yards
        i, k = p.ix(x, z)
        if p.free[k, i]: T.broad(c, x, Y, z, r, 0) if r.random() < 0.7 else T.pine(c, x, Y, z, r)
