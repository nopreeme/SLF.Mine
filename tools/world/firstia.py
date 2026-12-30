"""Firstia, the town of beginnings: where everything stands. x to the east, z to the south, the well at 0,0.

HOUSES: (x, z of the front door, the way it faces: s w n e, width, depth, floors, look, then what else houses.cottage takes)."""
from __future__ import annotations
import math, random

import numpy as np

from . import houses as B, trees as T, walls, weathered as W
from .canvas import Frame
from .land import TOWN, noise, rnd, line_distance

Y = TOWN + 1                                                   # where people stand
WALL = [(-79, -30), (-79, 30), (-56, 58), (-8, 70), (46, 62), (79, 32), (79, -28), (58, -58), (6, -72), (-52, -62)]
GATES = (-79, 79); WALLS = "palisade"                        # "palisade": tall planks, gates of huge logs; "castle": high, with towers and gatehouses
STREETS = [([(-79, 0), (-45, 1), (-14, 0), (14, 0), (46, -1), (79, 0)], 4.2), ([(0, -10), (1, -30), (0, -46)], 2.9), ([(0, 10), (-1, 30), (2, 44)], 2.9), ([(0, -46), (34, -44), (60, -26), (62, 0), (60, 26), (34, 47), (2, 45), (-36, 45), (-60, 26), (-60, 0), (-59, -25), (-50, -32)], 1.9),
           ([(5, -44), (-20, -44.2), (-36, -44), (-43, -39.5), (-47, -34), (-51, -31)], 3.7)]            # Boards Lane: the street of the anime's two pictures (see LANE)
PLAZA = 15.5
HOUSES = [
    # the main street, north side, then south side
    (-68, -7, "s", 9, 9, 2, "w_foot", dict(rooms="guard", sign=["GUARD"], gable_front=False)), (-49, -6, "s", 9, 9, 1, "w_boards", dict()), (-37, -7, "s", 9, 11, 2, "w_timber", dict(rooms="alchemist", sign=["ALCHEMIST"])), (-25, -6, "s", 9, 9, 1, "w_clap", dict(gable_front=False)),
    (25, -7, "s", 9, 9, 2, "w_timber", dict()), (37, -7, "s", 11, 9, 1, "w_clap", dict(gable_front=False, rooms="shop", sign=["WEAPONS"])), (50, -8, "s", 9, 11, 2, "w_boards", dict()), (70, -7, "s", 7, 7, 1, "w_boards", dict()),
    (-69, 7, "n", 9, 9, 1, "w_clap", dict(gable_front=False)), (-49, 8, "n", 9, 11, 2, "w_timber", dict()), (-37, 7, "n", 9, 9, 1, "w_clap", dict()), (-25, 8, "n", 9, 9, 2, "w_boards", dict(gable_front=False)),
    (26, 7, "n", 9, 11, 2, "w_timber", dict(rooms="shop", sign=["ARMOUR"])), (53, 6, "n", 7, 9, 1, "w_clap", dict()), (70, 7, "n", 7, 7, 1, "w_clap", dict()),
    # round the square
    (-14, -20, "s", 15, 13, 2, "w_foot", dict(rooms="inn", sign=["INN"], gable_front=False, side=[-2, -8])), (14, -20, "s", 15, 13, 2, "w_timber", dict(rooms="hall", sign=["TOWN HALL"])), (-13, 20, "n", 13, 11, 2, "w_boards", dict(rooms="shop", sign=["BOOKS"])), (13, 20, "n", 13, 11, 1, "w_foot", dict(rooms="shop", sign=["TUTORIAL"], gable_front=False)),
    # the lanes along the wall
    (29, -36, "n", 9, 9, 1, "w_boards", dict()), (20, -53, "s", 9, 7, 1, "w_clap", dict(gable_front=False)), (38, -50, "s", 9, 9, 2, "w_timber", dict()),
    (67, -22, "w", 9, 7, 1, "w_clap", dict(gable_front=False)), (67, 20, "w", 9, 7, 1, "w_boards", dict(gable_front=False)), (-26, 38, "s", 9, 9, 1, "w_boards", dict()), (30, 38, "s", 9, 9, 1, "w_clap", dict()), (-20, 51, "n", 9, 9, 1, "w_boards", dict()), (24, 53, "n", 9, 9, 1, "w_clap", dict()), (-44, 50, "n", 9, 7, 1, "w_clap", dict(gable_front=False)),
    (-67, -23, "e", 9, 7, 1, "w_clap", dict(gable_front=False)), (-67, 23, "e", 9, 7, 1, "w_boards", dict(gable_front=False)),
    # between them, so that the lanes are streets
    (11, -53, "s", 7, 7, 1, "w_boards", dict()), (29, -54, "s", 7, 9, 2, "w_boards", dict()), (50, -43, "s", 9, 9, 2, "w_boards", dict(gable_front=False)), (48, -28, "n", 9, 7, 1, "w_clap", dict(gable_front=False)),
    (66, 31, "w", 7, 7, 1, "w_clap", dict()), (50, 42, "n", 9, 7, 1, "w_boards", dict(gable_front=False)), (37, 53, "n", 9, 7, 2, "w_timber", dict(gable_front=False)), (14, 52, "n", 7, 9, 2, "w_clap", dict()), (46, 31, "s", 9, 7, 1, "w_boards", dict(gable_front=False)), (17, 39, "s", 9, 7, 1, "w_boards", dict(gable_front=False)),
    (-32, 52, "n", 9, 9, 2, "w_timber", dict()), (-54, 42, "n", 7, 7, 1, "w_boards", dict()), (-46, 29, "s", 9, 7, 1, "w_clap", dict(gable_front=False)), (-13, 39, "s", 7, 7, 1, "w_clap", dict()), (-52, -24, "w", 9, 7, 2, "w_boards", dict(gable_front=False)),
    # Boards Lane, as the anime shows it from the flat stone at LANE, looking west; on the left ...
    (-12, -39, "n", 7, 5, 1, "w_clap", dict(gable_front=False, door=-2, front=[1], side=[], dormers=[0, 2], shut=[1], arch=True, low=1, chimney=False, rooms="nook", porch=False, out=False)),
    (-21, -39, "n", 9, 5, 2, "w_boards", dict(gable_front=False, low=1, front=[-3, 3], side=[], dormers=[], shut=[], chimney=False, rooms="loft", porch=False, out=False, lamp=-1)),
    (-32, -39, "n", 9, 5, 1, "w_clap", dict(gable_front=False, door=-3, front=[0, 2], side=[], dormers=[], shut=[], low=1, chimney=False, rooms="nook", porch=False, out=False, icon=(-4, 3, "sign_oval"))),
    # ... and on the right: the ITEM shop, the house behind it, the barn; and the house at the end
    (-19, -53, "e", 7, 7, 1, "w_clap", dict(front=[-2, 2], side=[-1, -3, -5], low=1, attic=1, shut=[], chimney=False, rooms="counter", sign=["ITEM"], out=False)),
    (-31, -50, "s", 7, 5, 1, "w_boards", dict(gable_front=False, front=[2], side=[], door=-1, dormers=[1], low=1, shut=[], chimney=False, rooms="nook", porch=False, out=False)),
    (-45, -49, "e", 7, 7, 1, "w_boards", dict(barn=True, low=1, front=[], side=[], shut=[], chimney=False, rooms="barn", porch=False, out=False)),
    (-55, -42, "e", 7, 5, 1, "w_clap", dict(front=[-2, 2], side=[-2], low=1, attic=1, shut=[], chimney=False, rooms="nook", porch=False, out=False)),
]
LANE = (2, -44)                                                # the flat stone: stand on it, look west, field of view 40
STALLS = [(-7, -10, "s", "red", ("melon", "pumpkin", "red_candle[candles=4]"), ["FRUIT"]), (7, -10, "s", "yellow", ("cake", "hay_block[axis=y]", "cake"), ["BREAD"]), (-11, -4, "e", "green", ("potted_oak_sapling", "potted_fern", "potted_blue_orchid"), ["HERBS"]), (11, 4, "w", "blue", ("decorated_pot[facing=south]", "lantern", "flower_pot"), ["POTIONS"]), (-7, 10, "n", "orange", ("lectern[facing=south]", "bookshelf", "candle[candles=2]"), ["SKILLS"]), (7, 10, "n", "purple", ("flower_pot", "amethyst_cluster[facing=up]", "gold_block"), ["ACCESSORIES"]),
          (-57, 8, "n", "red", ("pumpkin", "melon", "hay_block[axis=y]"), ["PRODUCE"]), (58, -7, "s", "green", ("potted_red_tulip", "potted_allium", "potted_cornflower"), ["FLOWERS"]), (61, 7, "n", "yellow", ("dried_kelp_block", "barrel[facing=up]", "cake"), ["RATIONS"]), (-59, -8, "s", "blue", ("barrel[facing=up]", "flower_pot", "candle[candles=3]"), ["TOOLS"])]
FIELDS = [(-74, 94, -38, 122, "wheat"), (-74, 130, -38, 158, "wheat"), (-30, 124, 6, 150, "carrots"), (14, 124, 44, 146, "potatoes"), (22, 90, 54, 116, "wheat"), (-30, 92, 16, 116, "beetroots"), (-36, -122, 8, -94, "wheat"), (24, -118, 66, -92, "carrots")]          # south-west of the town, by the woods: east of it is the sea
FARM = [(-88, 104, "e", 11, 9, 1, "w_boards", dict(gable_front=False)), (-88, 126, "e", 13, 11, 1, "w_clap", dict(rooms="barn", chimney=False)), (-22, 162, "n", 9, 9, 1, "w_clap", dict())]
MILL = (-108, 154); TURN = {"s": 0, "w": 1, "n": 2, "e": 3}
PEOPLE = [                                                     # who (slf:npc/body/<who>), x, z, the way they look
    ("elder", 9, -17, "s"), ("alchemist", -34, -5, "s"), ("guard_captain", -65, -5, "s"), ("farmer", -85, 109, "e"), ("town_guard", -74, -3, "e"), ("town_guard", -86, 5, "w"), ("town_guard", -86, -5, "w"), ("town_guard", 86, 5, "e"), ("town_guard", 86, -5, "e"),
    ("merchant", -7, -11, "s"), ("merchant", 7, -11, "s"), ("merchant", -12, -4, "e"), ("merchant", 12, 4, "w"), ("adventurer", -7, 11, "n"), ("merchant", 7, 11, "n"), ("merchant", -57, 9, "n"), ("merchant", 58, -8, "s"), ("merchant", 61, 8, "n"), ("merchant", -59, -9, "s"),
    ("townsman", -22, 2, "e"), ("townswoman", -20, 2, "w"), ("adventurer", 4, -5, "w"), ("child", -4, 5, "n"), ("child", -2, 6, "w"), ("townswoman", 33, 3, "n"), ("townsman", 44, -3, "s"), ("adventurer", -43, 3, "w"), ("townswoman", 2, 32, "n"), ("townsman", -2, -34, "s"), ("adventurer", 4, 17, "n"),
    # Boards Lane, as in the anime's evening picture
    ("townswoman", -13, -42, "s"), ("adventurer", -11, -43, "e"), ("townsman", -18, -42, "e"), ("townsman", -31, -44, "w"), ("adventurer", -31, -46, "s"), ("townswoman", -11, -48, "w"), ("townsman", -13, -51, "s")]


def lane(p):
    """What stands along Boards Lane: `d` blocks from the flat stone, `s` to the right of the middle of the street."""
    c = p.c; x0, z0 = LANE; at = lambda d, s: (x0 - d, z0 - s); left = lambda d, s, turn=2: Frame(c, x0 - d, Y, z0 - s, turn); r = random.Random(12)
    c.set(x0, Y, z0, "smooth_stone_slab[type=bottom]")
    # the left side: a board fence with a hedge behind it, the notice, the jar, the fruit, a slate, a crate
    for s in range(-8, -4): x, z = at(9, s); c.set(x, Y, z, "dark_oak_trapdoor[facing=east,open=true,half=bottom]"); x, z = at(10, s); c.set(x, Y, z, "oak_leaves[persistent=true]"); c.set(x, Y + 1, z, "moss_carpet")
    W.prop(left(10, -5, 3), 0, 2, 0, "notice_big"); W.put(left(11, -4), 0, 0, 0, "clay_jar", 1.1)
    for d, what in ((14, "red"), (15, "gold"), (16, "red")): W.put(left(d, -4), 0, 0, 0, f"fruit_{what}")
    W.put(left(18, -4, 3), 0, 0, 0, "a_board"); x, z = at(28, -4); c.set(x, Y, z, "barrel[facing=up]")
    # the right side: rails along the street, the barrels and a stool by the shop, its notice
    for d in (12, 13, 14, 15, 16, 17): x, z = at(d, 5); c.set(x, Y, z, "spruce_fence")
    for s in range(5, 10): x, z = at(8, s); c.set(x, Y, z, "spruce_fence")
    for d in (23, 25): x, z = at(d, 5); c.set(x, Y, z, "barrel[facing=up]")
    W.put(left(21, 5), 0, 0, 0, "stool"); W.put(left(19, 11, 3), 0, 0, 0, "notice_post"); x, z = at(20, 12); c.set(x, Y, z, "spruce_fence"); x, z = at(20, 13); c.set(x, Y, z, "spruce_fence")
    # chimneys
    for d, s, y0, y1 in ((22, -8, 7, 9), (24, 8, 6, 7), (60, -2, 5, 8)): x, z = at(d, s); c.fill(x, Y + y0, z, x, Y + y1, z, "bricks"); c.set(x, Y + y1 + 1, z, "brick_slab[type=bottom]")
    # trees and bushes behind, grass and stones at the edges
    for d, s, kind in ((19, 15, "pine"), (23, 17, "pine"), (29, 14, "oak"), (35, 14, "oak"), (39, 13, "pine"), (45, 11, "oak"), (15, 13, "pine")):
        x, z = at(d, s)
        if kind == "pine": T.pine(c, x, Y, z, r)
        else: T.broad(c, x, Y, z, r, 0)
    for d, s in ((7, 7), (6, 9), (17, 13), (43, 3), (54, 4)): x, z = at(d, s); T.blob(c, x, Y, z, 1.4, 1.2, "azalea_leaves", r.randrange(1 << 30))
    for d in range(6, 56):
        for s in (-8, -7, -6, -5, -4, -3, 3, 4, 5, 6):
            x, z = at(d, s); under, here = c.get(x, Y - 1, z), c.get(x, Y, z)
            if 5 < d < 20 and s < -2:                          # by the first house nothing hides the jar, the fruit and the fence
                if here in ("short_grass", "fern", "tall_grass[half=lower]", *W.FLOWERS): c.set(x, Y, z, "air"); c.set(x, Y + 1, z, "air") if here.startswith("tall") else None
                i, k = p.ix(x, z); p.plain[k, i] = False
            elif here == "air" and under.startswith("grass_block") and r.random() < 0.55: c.set(x, Y, z, "short_grass")
            elif here == "air" and under == W.EARTH and r.random() < 0.05: W.prop(Frame(c, x, Y, z, r.randrange(4)), 0, 0, 0, "pebbles", r.uniform(0.7, 1.1))
    for d in range(-4, 56):                                    # the grass creeps over the edges
        for s in range(-7, 8):
            x, z = at(d, s)
            if c.get(x, Y - 1, z) != W.EARTH or c.get(x, Y, z) != "air": continue
            for k, (a, b) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if c.get(x + a, Y - 1, z + b).startswith("grass_block"): W.prop(Frame(c, x, Y, z, k), 0, 0, 0, "grass_edge")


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


BOX = (-112, -112, 111, 143)                                   # with the farm; at most 256 chunks: what the game loads at once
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
        x0, z0, x1, z1 = min(a for a, _ in pts) - 6, min(b for _, b in pts) - 6, max(a for a, _ in pts) + 6, max(b for _, b in pts) + 6; (i0, k0), (i1, k1) = p.ix(x0, z0), p.ix(x1, z1); s = np.s_[k0:k1, i0:i1]; d = line_distance(p.gx[s], p.gz[s], pts) + 0.9 * noise(p.gx[s], p.gz[s], 5, 31) + 0.75 * noise(p.gx[s], p.gz[s], 2.2, 36); p.paint(s, d < w, ((W.EARTH, 1),), 32)
    (i0, k0), (i1, k1) = p.ix(-20, -20), p.ix(20, 20); s = np.s_[k0:k1, i0:i1]; d = np.hypot(p.gx[s], p.gz[s]) + 0.8 * noise(p.gx[s], p.gz[s], 4, 33); p.paint(s, d < PLAZA, ((W.EARTH, 54), ("andesite", 14), ("stone_bricks", 20), ("cobblestone", 12)), 34); p.paint(s, d < 5.2, (("stone_bricks", 60), ("cobblestone", 25), ("mossy_stone_bricks", 15)), 35)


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


def street(x, z):
    """How far from the edge of the nearest street (negative: on it), and from the square."""
    return np.minimum(np.min([line_distance(x, z, pts) - w for pts, w in STREETS], 0), np.hypot(x, z) - PLAZA)


def paths(p):
    """A trodden path from each door to its street."""
    for x, z, way, w, d, floors, look, more in HOUSES:
        if more.get("out") is False: continue          # (Boards Lane stays as the anime has it)
        a, _, b = Frame(None, x, 0, z, TURN[way]).at(more.get("door", 0), 0, 1); dx, dz = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "w": (-1, 0)}[way]
        for t in range(16):
            u, v = a + dx * t, b + dz * t
            if float(street(np.array(float(u)), np.array(float(v)))) < 0: break
            for s in ((0, 0), (dz, dx)): (i, k) = p.ix(u + s[0], v + s[1]); p.c.set(u + s[0], Y - 1, v + s[1], W.EARTH if (u + v) % 7 else "coarse_dirt"); p.free[k, i] = p.plain[k, i] = False


def yards(p):
    """Gardens and yards behind and beside the houses, wherever there is room; and things against the bare walls."""
    c = p.c; X, Z = np.meshgrid(np.arange(-84, 85), np.arange(-76, 77)); room = (within(X.astype(float), Z.astype(float)) > 4) & (street(X.astype(float), Z.astype(float)) > 1.2)
    def box(a, b, e, g): return np.s_[max(b, -76) + 76:g + 77, max(a, -84) + 84:e + 85]
    for l in lots(): room[box(*map(int, l))] = False
    room[box(-38, -66, 6, -34)] = False; room[box(-11, 43, 11, 57)] = False                # Boards Lane is as the anime has it; the training yard
    for who, x, z, _ in PEOPLE: room[box(x - 2, z - 2, x + 2, z + 2)] = False
    for x, z, way, w, d, _, _, more in HOUSES:                 # the way to each door
        q = Frame(None, x, 0, z, TURN[way]); a, b = q.at(more.get("door", 0) - 1, 0, 1), q.at(more.get("door", 0) + 1, 0, 9); room[box(min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2]))] = False
    for x in range(-84, 85):
        for z in range(-76, 77):
            if c.get(x, Y, z).split("[")[0] not in ("air", "short_grass", "fern", "tall_grass", "poppy", "dandelion"): room[z + 76, x + 84] = False
    n = 0; r = random.Random(77); kinds = ("crops", "flowers", "wash", "wood", "crops", "flowers")
    for i, (x, z, way, w, d, floors, look, more) in enumerate(HOUSES):
        if more.get("out") is False: continue
        f = Frame(c, x, Y, z, TURN[way]); h, b = w // 2, 1 - d
        def fits(x0, z0, x1, z1): a, e = f.at(x0, 0, z0), f.at(x1, 0, z1); s = box(min(a[0], e[0]), min(a[2], e[2]), max(a[0], e[0]), max(a[2], e[2])); return s if room[s].all() else None
        for house, gate, spot in (("s", "e", lambda k: (-h, b - 1 - k, h, b - 1)), ("w", "s", lambda k: (h + 1, b, h + 1 + k, -1)), ("e", "s", lambda k: (-h - 1 - k, b, -h - 1, -1))):
            for k in range(9, 2, -1):
                s = fits(*spot(k))
                if s is not None:
                    room[s] = False; W.yard(f, *spot(k), house, gate, kinds[n % len(kinds)], r); n += 1; break
            else:
                if house == "s": continue
                s = fits(h + 1, b + 1, h + 1, b + 3) if house == "w" else fits(-h - 1, b + 1, -h - 1, b + 3)
                if s is not None: room[s] = False; W.flank(f, h + 1 if house == "w" else -h - 1, "east" if house == "w" else "west", b + 1, b + 3, ("shed", "ivy", "goods")[n % 3]); n += 1
    todo = np.argwhere(room); r.shuffle(todo := todo.tolist()); used = []
    for k, i in todo:                                          # trees and bushes on what is left
        x, z = i - 84, k - 76; e = room[max(k - 2, 0):k + 3, max(i - 2, 0):i + 3]
        if e.size < 25 or not e.all() or any(abs(x - a) + abs(z - b) < 9 for a, b in used): continue
        used.append((x, z)); v = r.random(); T.broad(c, x, Y, z, r, 0) if v < 0.45 else T.pine(c, x, Y, z, r) if v < 0.7 else T.bush(c, x, Y, z, r)
    return n, len(used)


def build(p):
    c = p.c; paths(p); getattr(walls, WALLS)(p, WALL, GATES, within)
    for i, (x, z, way, w, d, floors, look, more) in enumerate(HOUSES + FARM): a, k = p.ix(x, z); B.cottage(Frame(c, x, int(p.h[k, a]) + 1, z, TURN[way]), w, d, floors, look, seed=i + 5, **{"door": 0, **more})
    for i, (x, z, way, colour, goods, sign) in enumerate(STALLS): B.stall(Frame(c, x, Y, z, TURN[way]), colour, goods, i, sign)
    B.well(Frame(c, 0, Y, 0)); B.chapel(Frame(c, 0, Y, -49)); B.smithy(Frame(c, 43, Y, 11, 2)); B.windmill(Frame(c, MILL[0], int(p.h[p.ix(*MILL)[::-1]]) + 1, MILL[1]))
    for f in FIELDS: field(p, *f)
    lane(p)
    for x, z in ((-70, 4), (-43, -5), (-31, 6), (-19, -6), (19, 6), (31, -6), (44, -6), (64, -5), (-5, -22), (5, -32), (-5, 26), (4, 37), (-55, -30), (40, -40), (-40, 41), (44, 40), (58, 20), (57, -20), (-100, 7), (-100, -7), (98, 6)): i, k = p.ix(x, z); B.lamp(Frame(c, x, int(p.h[k, i]) + 1, z))
    B.cart(Frame(c, 32, Y, 5, 1)); B.cart(Frame(c, -31, Y, 3, 3)); B.cart(Frame(c, 142, int(p.h[p.ix(142, -14)[::-1]]) + 1, -14, 0))
    r = random.Random(5)
    for x, z in ((-52, 3), (-51, 5), (22, -4), (23, -4), (22, -5), (30, 5), (66, 4), (-20, -5), (-29, -5), (62, -5)): c.set(x, Y, z, r.choice(("barrel[facing=up]", "barrel[facing=up]", "hay_block[axis=y]", "composter")))
    for x in (-6, -3, 3, 6): c.set(x, Y, 52, "target"); c.set(x, Y + 1, 52, "target")                                                    # the training yard at the end of the south street
    for x in range(-9, 10): c.set(x, Y, 54, "spruce_fence")
    for x in (-9, 9): c.fill(x, Y, 47, x, Y, 54, "spruce_fence")
    for x, z in ((-7, 48), (7, 48)): c.set(x, Y, z, "spruce_fence"); c.set(x, Y + 1, z, "hay_block[axis=y]"); c.set(x, Y + 2, z, "carved_pumpkin[facing=north]")
    yards(p)
    p.displays += c.props
