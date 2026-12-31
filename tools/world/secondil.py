"""Secondil, the crafted city: brick and timber on three terraces, with a castle on top.

Positions are counted from the middle of the town (u to the east, v to the south) and turned for each of its four sides, so a row of houses is
written once. How far out something is counts as in a square with round corners: `out(u, v)`."""
from __future__ import annotations
import math, random

import numpy as np

from . import marsh, rabituza, shops, houses as B, trees as T, weathered as W
from .canvas import Frame
from .land import noise, place

MID = place("secondil")                                           # the owner's spot for it (tools/world/plan.json)
BASE, STEP = 88, 8; HEART = (MID[0], BASE + 1, MID[1])                                             # height of the lowest ground; a terrace is this much higher than the one below
EARTH = "waxed_oxidized_copper_bulb[lit=false,powered=false]"          # trodden earth (tools/gen_town.py)
EDGES = (62, 30)                                               # where the second and the third terrace begin
NOTCH = (49, 17)                                               # the main street goes straight on into the second terrace as far as u = 49, |v| < 17: there stands the inn, with the stairs up on both sides of it
WALL = 101; HIGH = 14; STAIR = 3                                # the town wall; its walk; half the width of the stairs
BOX = (MID[0] - 112, MID[1] - 112, MID[0] + 111, MID[1] + 111)                                                             # (at most 256 chunks: what the game loads at once)
RINGS = ((79.5, 3.2), (46.5, 2.7))                             # the streets round the hill
SIDES = "eswn"; TURN = {"s": 0, "w": 1, "n": 2, "e": 3}; BACK = {"e": "w", "w": "e", "n": "s", "s": "n"}
LOOKS = tuple(f"t_s_{q}" for q in ("half", "half", "half", "tan", "tan", "red", "ochre", "rose"))
# side, row (see ROWS), how far along it, width, depth, floors, look, then what else houses.cottage takes. The rest of a row fills up by itself.
KNOWN = [("e", "low in", -22, 13, 11, 3, "t_s_bar", dict(rooms="bar", sign=["BAR"], gable_front=False)), ("e", "low in", 21, 9, 9, 3, "t_s_half", {}), ("e", "low in", 30, 9, 9, 3, "t_s_rose", {}),
         ("e", "low out", 20, 9, 9, 2, "t_s_florist", dict(rooms="florist", sign=["FLORIST"])), ("e", "high out", -30, 9, 9, 2, "t_s_tan", dict(rooms="weapons", sign=["WEAPONS"])),
         ("w", "low out", -16, 11, 9, 2, "t_s_tan", dict(rooms="guard", sign=["GUARD"], gable_front=False)), ("w", "low out", 16, 9, 9, 2, "t_s_rose", dict(rooms="shop", sign=["MARSH", "OUTFITTER"]))]
# the main street, from the gate to the inn, and the houses at the market square: u, v of the door, way, width, depth, floors, look, more
STREET = [(92, -5, "s", 5, 9, 3, "t_s_lamp", dict(rooms="lamps", sign=["LAMPS"], chimney=False)), (86, -5, "s", 7, 9, 3, "t_s_fruit", dict(rooms="fruits", sign=["FRUITS"], gable_front=False)), (73, -5, "s", 7, 9, 3, "t_s_clothes", dict(rooms="clothes", sign=["TAILOR"], gable_front=False)), (66, -5, "s", 7, 9, 3, "t_s_tool", dict(rooms="tools", sign=["TOOL SHOP"], gable_front=False)),
          (91, 5, "n", 7, 9, 3, "t_s_smith", dict(rooms="smith", sign=["ARMOUR"])), (85, 5, "n", 5, 9, 3, "t_s_maps", dict(rooms="maps", sign=["MAPS"], chimney=False)), (73, 5, "n", 7, 9, 3, "t_s_potion", dict(rooms="potions", sign=["REMEDIES"], chimney=False)), (66, 5, "n", 7, 9, 3, "t_s_bakery", dict(rooms="bakery", sign=["BAKERY"])),
          (38, -28, "n", 11, 9, 4, "t_s_half", {}), (28, -38, "e", 11, 9, 2, "t_s_crimson", dict(gable_front=False))]
INN = (59, 0); TOWER = (38, -14); SQUARE = (38, -38)
ROWS = {"low in": (75, False, 41, 8), "low out": (84, True, 58, 13), "high in": (42, False, 25, 11), "high out": (51, True, 34, 12)}     # name: front wall at, looks inwards, reaches to, free in the middle
STALLS = [(32, -45, "s", "orange", ("melon", "pumpkin", "hay_block[axis=y]"), ["PRODUCE"]), (40, -45, "s", "red", ("cake", "dried_kelp_block", "cake"), ["BREAD"]), (45, -33, "w", "red", ("decorated_pot[facing=south]", "candle[candles=3]", "lantern"), ["POTIONS"]), (45, -40, "w", "orange", ("lectern[facing=south]", "bookshelf", "candle[candles=4]"), ["BOOKS"]),
          (44, 9, "n", "purple", ("amethyst_cluster[facing=up]", "gold_block", "candle[candles=2]"), ["JEWELLERY"]), (-87, -7, "s", "orange", ("lantern", "barrel[facing=up]", "lantern"), ["LAMPS"]), (-87, 7, "n", "red", ("dried_kelp_block", "barrel[facing=up]", "cake"), ["RATIONS"]), (-93, 7, "n", "red", ("potted_fern", "brown_mushroom", "potted_red_mushroom"), ["HERBS"])]
FOLK = [("secondil_guard", 106, -6, "e"), ("secondil_guard", 106, 6, "e"), ("secondil_guard", -106, -6, "w"), ("halvor", -96, 6, "w"), ("secondil_guard", 34, -5, "e"), ("secondil_guard", 34, 5, "e"), ("lysa", 82, 24, "w"), ("townswoman", 81, 30, "w"),
        ("merchant", 32, -46, "s"), ("merchant", 40, -46, "s"), ("merchant", 46, -33, "w"), ("merchant", 46, -40, "w"), ("merchant", 44, 10, "n"), ("merchant", -87, -8, "s"), ("merchant", -87, 8, "n"), ("merchant", -93, 8, "n"),
        ("townsman", 78, 2, "n"), ("townswoman", 78, 0, "s"), ("adventurer", 83, -2, "w"), ("townswoman", 86, -3, "n"), ("adventurer", 69, 2, "w"), ("townsman", 65, 1, "e"), ("adventurer", 40, -34, "w"), ("townswoman", 34, -42, "s"), ("child", 36, -33, "w"), ("child", 34, -33, "e"), ("townswoman", 2, 78, "e"), ("townsman", 4, -79, "w"), ("adventurer", -79, -3, "n"), ("secondil_guard", -47, 2, "w"), ("townsman", -46, -12, "s"), ("townswoman", 3, 47, "w"), ("merchant", -4, -47, "e")]
INDOORS = {("e", "low in", -22): [("bartender", 1, -8, "s"), ("borric", -1, -2, "w")], "t_s_smith": [("garren", 0, -6, "s")], "t_s_fruit": [("townswoman", 0, -5, "s")], "t_s_bakery": [("townsman", 0, -5, "s")], **{f"t_s_{q}": [("merchant", 0, -6, "s")] for q in ("clothes", "tool", "maps", "potion")}, ("e", "high out", -30): [("forgemaster", 1, -6, "s")], "inn": [("marrow", 1, -6, "s")]}       # inside a house: from its door, x and z as in houses.py


def out(u, v): u, v = np.asarray(u, float), np.asarray(v, float); return (u ** 4 + v ** 4) ** 0.25
def deep(u, v):
    """How far out a spot counts, with the cut for the main street: there one is as low as at the foot of the hill."""
    u, v = np.asarray(u, float), np.asarray(v, float); s = np.minimum(u - NOTCH[0], NOTCH[1] - np.abs(v)); return np.maximum(out(u, v), np.where(s > -4, EDGES[0] + s, 0))
def turned(side, r, t): return {"e": (r, t), "s": (-t, r), "w": (-r, -t), "n": (t, -r)}[side]
def level(d): return BASE + STEP * (np.asarray(d) < EDGES[0]) + STEP * (np.asarray(d) < EDGES[1])
def within(x, z): return WALL - out(np.asarray(x) - MID[0], np.asarray(z) - MID[1])
def spot(row, side, t): r, inwards, _, _ = ROWS[row]; u, v = turned(side, r, t); return u, v, BACK[side] if inwards else side


def plots():
    """Every house: (u, v of the door, way, width, depth, floors, look, more, its key)."""
    L = [(*spot(row, s, t), w, d, n, look, more, (s, row, t)) for s, row, t, w, d, n, look, more in KNOWN] + [(*q, q[6]) for q in STREET] + [(*INN, "e", 17, 9, 3, "inn", {}, "inn")]; r = random.Random(12)
    busy = {("e", "low in"): [(-15, 16)], ("e", "low out"): [(-15, 15)], ("e", "high in"): [(-31, 14)], ("e", "high out"): [(-19, 19)], ("n", "high in"): [(16, 40)]}
    for row, (_, _, reach, free) in ROWS.items():
        for s in SIDES:
            taken = [(t - w // 2, t + w // 2) for a, b, t, w, *_ in KNOWN if (a, b) == (s, row)] + busy.get((s, row), []) + ([] if (s, row) in busy and s == "e" else [(-free + 1, free - 1)] if s in "ew" else [(-6, 6)])
            for sign in (-1, 1):
                t = 0
                while True:
                    w = r.choice((9, 9, 11)); a = t
                    while a + w <= reach + 5 and any(sign * a - (w - 1 if sign < 0 else 0) <= q + 2 and p - 2 <= sign * a + (w - 1 if sign > 0 else 0) for p, q in taken): a += 1
                    if a + w > reach + 5: break
                    c = sign * (a + w // 2); taken.append((c - w // 2, c + w // 2)); t = a + w
                    L.append((*spot(row, s, c), w, 9, r.choice((2, 3, 3) if row == "low in" else (2, 2, 3)), r.choice(LOOKS), dict(gable_front=r.random() < 0.65), (s, row, c)))
    return L


def people(p=None):
    P = [(who, MID[0] + u, int(level(deep(u, v))) + 1, MID[1] + v, w) for who, u, v, w in FOLK]
    for u, v, way, *_, key in plots():
        for who, x, z, look in INDOORS.get(key, ()):
            f = Frame(None, MID[0] + u, int(level(deep(u, v))) + 1, MID[1] + v, TURN[way]); P.append((who, *f.at(x, 0, z), "swne"[("swne".index(look) + TURN[way]) % 4]))
    return P


def shape(p):
    u, v = p.gx - MID[0], p.gz - MID[1]; d = out(u, v); s = d < WALL + 6; p.F["height"][s] = level(deep(u, v))[s]; p.F["mountain"][s] = 0


SETTS = (("slf:street_bricks", 1),)


def ground(p):
    s = np.s_[p.ix(0, BOX[1])[1]:p.ix(0, BOX[3])[1], p.ix(BOX[0], 0)[0]:p.ix(BOX[2], 0)[0]]; u, v = p.gx[s] - MID[0], p.gz[s] - MID[1]; d = out(u, v); street = np.zeros(d.shape, bool)
    for r, w in RINGS: street |= np.abs(d - r) < w + 0.35 * noise(u, v, 7, 41)
    street |= (np.abs(v) < 4) & (d < WALL + 8); street |= (np.abs(u) < 3) & (d < 84); street |= (np.abs(v) < 12) & (u > 38) & (u < 58); street |= (d < EDGES[1] - 1); street |= (np.abs(v) < 12) & (u < -81) & (d < WALL - 3)
    street |= (np.abs(v) < 5) & (u > 48) & (u < 98); street |= (np.abs(v) < NOTCH[1]) & (u > 37) & (u < 63); street |= (u > 27) & (u < 52) & (v < -27) & (v > -52) & (d < 58); street |= (v > 13) & (v < 17) & (u > 62) & (u < 78); street |= (u > 62) & (u < 67) & (v > 13) & (v < 30)
    for a, b, way, w, dd, *_ in plots():                       # a paved step before every door
        x, z = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "w": (-1, 0)}[way]; along = (u - a) * x + (v - b) * z; across = np.abs((u - a) * z - (v - b) * x); street |= (along > 0) & (along < 5) & (across < 2)
    p.paint(s, street & (d < WALL + 5), SETTS, 42, 3)


def outskirts(p):
    """The ground before both gates. It reaches further than the town's own tile, so every tile of the map asks for it."""
    if not p.near(*MID, 200): return
    X, Z = p.gx - MID[0], p.gz - MID[1]; e = out(X, Z); n = noise(p.gx, p.gz, 9, 45, 2); road = p.F["road"] + 2.2 * n
    if p.near(MID[0] + WALL, MID[1], 60): p.paint(np.s_[:], (e > WALL + 4.4) & (X > 0) & (X < WALL + 60) & ((road < 6.5) | (np.abs(Z) < 7 + 2 * n) & (X < WALL + 14)), (("dirt_path", 70), ("packed_mud", 18), ("coarse_dirt", 12)), 46)          # a broad dirt road up to the gate
    if p.near(MID[0] - WALL, MID[1], 90):                      # dry rock before the marsh gate, with tufts of grass
        dry = (e > WALL + 3) & (X < -60) & (X > -WALL - 62 + 14 * n) & (np.abs(Z) < 84 + 16 * n) & (noise(p.gx, p.gz, 8, 48, 2) < 0.36); K, I = np.nonzero(dry); earth = p.c.id(EARTH)
        for q in range(1, 5): p.c.a[p.h[K, I] - q - p.c.LOW, K, I] = earth
        p.paint(np.s_[:], dry, ((EARTH, 66), ("packed_mud", 8), ("dirt_path", 26)), 49)


def horns(p):
    for u, v, w, tall, turn in HORNS:
        x, z = MID[0] + u, MID[1] + v; marsh.horn(p, x, z, w, tall, turn, int(np.rint(p.land.fields(np.array([[x]]), np.array([[z]]))["height"][0, 0])) - 1, (EARTH, "packed_mud"))


def keep(p): u, v = p.gx - MID[0], p.gz - MID[1]; p.free &= (out(u, v) > WALL + 8) & ~((np.abs(v) < 24) & (u > 0) & (u < WALL + 42))                                                    # (no wild trees in town)
def safe(p): return within(p.gx, p.gz) > -2


def build(p):
    c = p.c; r = random.Random(8); X = lambda u, v: (MID[0] + u, MID[1] + v); steps = set()
    for u, v, way, *_ in plots():                              # before a door nothing may stand
        a, b = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "w": (-1, 0)}[way]; steps |= {(u + a * i + b * q, v + b * i + a * q) for i in range(1, 4) for q in (-1, 0, 1)}
    terraces(c, r); town_wall(c, r)
    for i, (u, v, way, w, d, n, look, more, _) in enumerate(plots()): x, z = X(u, v); g = Frame(c, x, int(level(deep(u, v))) + 1, z, TURN[way]); shops.inn(g) if look == "inn" else B.cottage(g, w, d, n, look, seed=i + 400, **{"door": 0, **more})
    for i, (u, v, way, colour, goods, sign) in enumerate(STALLS): x, z = X(u, v); B.stall(Frame(c, x, int(level(deep(u, v))) + 1, z, TURN[way]), colour, goods, i + 50, sign)
    castle(c, r); main_street(c); x, z = X(*TOWER); shops.tower(Frame(c, x, BASE + STEP + 1, z, TURN["n"])); x, z = X(*SQUARE); fountain(Frame(c, x, BASE + STEP + 1, z)); x, z = X(*spot("high in", "e", 32)[:2]); B.smithy(Frame(c, x + 1, BASE + STEP + 1, z + 4, TURN["e"]))
    for s in SIDES:
        for ra, ts in ((82, (-46, -30, 30, 46)), (75.9, (-52, 52)), (49.7, (-20, 20)), (43, (-29, 29))):
            for t in ts:
                u, v = turned(s, round(ra), t); x, z = X(u, v); y = int(level(deep(u, v))) + 1
                if (u, v) not in steps and c.get(x, y, z) == "air" and c.get(x, y + 1, z) == "air": street_lamp(Frame(c, x, y, z))
    for u, v in ((97, -5), (97, 5), (77, -5), (77, 5), (61, -9), (61, 9), (40, -6), (40, 6), (33, -34), (43, -43), (32, -40), (44, -29), (-97, -5), (-84, -5), (-84, 5), (-72, -5), (-72, 5), (-57, -5), (-57, 5), (-40, -5), (-40, 5)): x, z = X(u, v); street_lamp(Frame(c, x, int(level(deep(u, v))) + 1, z))
    for a in (1, 3, 5, 7):                                     # gardens in the corners between the rows
        for q, many in ((88, 5), (68, 4), (53, 4), (38, 3)) if a != 7 else ((88, 5), (68, 4)):
            for i in range(many):
                w = a * math.pi / 4 + (i - (many - 1) / 2) * 0.13; k = q / float(out(math.cos(w), math.sin(w))); u, v = round(k * math.cos(w)), round(k * math.sin(w)); x, z = X(u, v); y = int(level(deep(u, v))) + 1
                if c.get(x, y - 1, z).startswith("grass_block") and all(c.get(x + e, y + 2, z + g) == "air" for e in range(-3, 4) for g in range(-3, 4)): (T.pine(c, x, y, z, r) if r.random() < 0.2 else T.broad(c, x, y, z, r, 0, *(("birch_leaves", "birch_log") if r.random() < 0.3 else ())))
        w = a * math.pi / 4
        for q in (91, 57) if a != 7 else (91,):
            k = q / float(out(math.cos(w), math.sin(w))); x, z = X(round(k * math.cos(w)), round(k * math.sin(w))); y = int(level(q)) + 1
            for e in (-1, 0, 1): c.set(x + e, y, z + 2, "spruce_stairs[facing=south]") if c.get(x + e, y, z + 2) == "air" else None
    x, z = X(-72, 9); x, z = X(81, -8); signpost(Frame(c, x, BASE + 1, z, TURN["e"]))
    x, z = X(46, -47); T.broad(c, x, BASE + STEP + 1, z, r, 1)                              # the market's own tree
    for v, far in ((-13, 119), (14, 121), (-19, 126), (20, 129)):                       # the great trees on both sides of the road to the gate
        x, z = X(far, v); i, k = p.ix(x, z); T.broad(c, x, int(p.h[k, i]) + 1, z, r, 1)
    x, z = X(65, 28); rabituza.magic_door(Frame(c, x, BASE + 1, z, TURN["n"])); p.marks["magic_out"] = (x, BASE + 1, z, 180)              # the end of the back alley
    p.displays += c.props


def terraces(c, r):
    """The retaining walls with a parapet, and the flights of stairs through them."""
    for n, e in enumerate(EDGES):
        low = BASE + STEP * n; reach = e + 4
        for u in range(-reach, reach + 1):
            for v in range(-reach, reach + 1):
                d = float(deep(u, v) if n == 0 else out(u, v))
                if not e - 2.0 < d < e + 0.9: continue
                x, z = MID[0] + u, MID[1] + v; edge = d > e - 0.75
                if d >= e or edge:
                    for y in range(low - 2, low + STEP + 1): c.set(x, y, z, B.pick(r, TOWN_STONE))
                    c.set(x, low + STEP, z, BAND); c.set(x, low + STEP + 1, z, "sandstone_wall")
        for s in SIDES:
            if n == 1 and s in "sn": continue
            for mid, half, edge in ((-12, 2, NOTCH[0]), (12, 2, NOTCH[0])) if (n, s) == (0, "e") else ((0, STAIR, e),): flight(c, r, s, edge, mid, half, low)


def flight(c, r, s, e, mid, half, low):
    for t in range(-half - 1, half + 2):
        for i in range(-3, STEP + 1):                          # i: steps down from the top
            u, v = turned(s, e + 1 + i, mid + t); x, z = MID[0] + u, MID[1] + v; y = low + STEP - max(i, 0) - (i >= 0)
            if i >= STEP: continue
            c.fill(x, y + 1, z, x, low + STEP + 6, z, "air")
            if i < 0: c.set(x, low + STEP, z, "stone_bricks")
            else:
                for q in range(low - 1, y + 1): c.set(x, q, z, B.pick(r, TOWN_STONE))
            if abs(t) > half: c.set(x, y + 1, z, "sandstone_wall") if i % 7 or i < 0 else (c.set(x, y + 1, z, BAND), c.set(x, y + 2, z, "lantern[hanging=false]"))
            elif i >= 0: c.set(x, y + 1, z, f"sandstone_stairs[facing={ {'e': 'west', 'w': 'east', 's': 'north', 'n': 'south'}[s]}]")


def main_street(c):
    """Kerbs along the main street, and behind its south side the narrow back alley: it bends once and ends at a wall of brown brick, where the door to Rabituza is (rabituza.magic_door)."""
    X, Z = MID; y = BASE + 1
    for u in [*range(62, 76), *range(83, 97)]:
        for v in (-3, 3): c.set(X + u, BASE, Z + v, "polished_tuff")
    for v in range(14, 30):                                    # the side towards the hill: a house front that hides the terrace
        for h in range(STEP):
            post = v % 4 == 2; c.set(X + 63, y + h, Z + v, "stripped_dark_oak_log[axis=y]" if post else "dark_oak_planks" if h in (3, 7) else f"slf:oak_window_{'low' if h % 4 == 1 else 'high'}" if v % 4 == 0 and h % 4 in (1, 2) else "slf:cream_plaster" if v < 22 else "slf:grey_plaster")
    for u in range(64, 67):
        for h in range(9): c.set(X + u, y + h, Z + 29, "mud_bricks")
        for v in range(14, 29): c.set(X + u, BASE, Z + v, "mud_bricks")
    for u in range(67, 77):
        for v in range(14, 17): c.set(X + u, BASE, Z + v, "mud_bricks")
    for u, v in ((66, 27), (66, 26), (64, 19), (74, 16), (70, 14), (70, 15)):
        if c.get(X + u, y, Z + v) == "air" and (u, v) != (70, 15): c.set(X + u, y, Z + v, "barrel[facing=up]")
    for u, v, turn, h in ((65, 20, 0, 7), (65, 24, 0, 8), (72, 15, 1, 8)): W.model(Frame(c, X + u, y, Z + v, turn), 0, h, 0, "washing", 2.0)
    for u, v in ((64, 23), (68, 14)): c.set(X + u, y + 2, Z + v, "wall_torch[facing=%s]" % ("east" if u == 64 else "south"))


TAN = "waxed_oxidized_copper_grate"                          # tan bricks (tools/gen_town.py)
TOWN_STONE = ((TAN, 1),); BAND = "smooth_sandstone"
CASTLE = (("slf:grey_town_stone", 74), ("stone_bricks", 20), ("polished_andesite", 6))


BRICK, LEDGE, CORBEL, FOOT, SLIT, ARCH = "dead_tube_coral_block", "dead_brain_coral_block", "dead_bubble_coral_block", "dead_horn_coral_block", "dead_fire_coral_block", "oxidized_cut_copper"          # the wall's own blocks (tools/gen_town.py)
HORNS = [(-134, -30, 5.5, 13, 0.6), (-128, 34, 4.5, 10, 2.4), (-146, 52, 6.5, 15, -0.9), (-118, -58, 4, 8, 1.9), (-152, -14, 3.2, 6, 3.4)]          # curved rocks on the dry ground before the marsh gate, from the town's middle: how wide, how high, which way they lean
LINES = (5, 10)                                                # the thin mouldings that run round the wall: how high


def outline():
    """The wall's face as a line round the town, from the middle of the east gate: how far along it, and where (u, v). And the spots on it: towers every 25 blocks, a buttress in every gap, a pair of slits on both sides of that."""
    a = np.linspace(0, 2 * np.pi, 20001); k = (WALL + 1.1) / (np.cos(a) ** 4 + np.sin(a) ** 4) ** 0.25; P = np.stack([k * np.cos(a), k * np.sin(a)], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; half = s[-1] / 2
    n = round((half - 26) / 25); step = (half - 26) / n; towers, props, slits = [], [], []
    for g in (0, half):
        for i in range(n):
            q = g + 13 + step * i; towers += [q] if i else []; props.append(q + step / 2); slits += [q + step * f + o for f in (0.31, 0.69) for o in (-1.1, 1.1)]
    return s, P, towers, props, slits


def town_wall(c, r):
    top = BASE + HIGH; s, P, towers, props, slits = outline(); spot = lambda q: (np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])); face = {}
    for u in range(-WALL - 4, WALL + 5):
        for v in range(-WALL - 4, WALL + 5):
            q = float(out(u, v)) - WALL
            if not -2.4 < q < 2.7: continue
            x, z = MID[0] + u, MID[1] + v; at = float(s[np.argmin((P[:, 0] - u) ** 2 + (P[:, 1] - v) ** 2)]) if q > 0.55 else 0
            if q >= 1.6:                                        # the buttresses
                if min(abs(at - w) for w in props) < 1.1:
                    for y in range(BASE - 8, top - 1): c.set(x, y, z, FOOT if BASE - 2 <= y <= BASE + 2 else LEDGE if y - BASE in LINES or y == top - 2 else BRICK)
                continue
            for y in range(BASE - 8, top): c.set(x, y, z, FOOT if q > 0.55 and BASE - 2 <= y <= BASE + 2 else LEDGE if q > 0.55 and y - BASE in LINES else BRICK)
            c.set(x, top, z, BRICK if q > 0.55 else "slf:street_bricks")
            if q > 0.55: tooth = at % 3.2 < 1.9; c.set(x, top + 1, z, BRICK if tooth else LEDGE); c.set(x, top + 2, z, LEDGE) if tooth else None; face[u, v] = at
    for w in slits:
        u, v = min(face, key=lambda k: (k[0] - spot(w)[0]) ** 2 + (k[1] - spot(w)[1]) ** 2); c.fill(MID[0] + u, BASE + 7, MID[1] + v, MID[0] + u, BASE + 8, MID[1] + v, SLIT)
    for w in towers: u, v = spot(w); k = (WALL - 0.6) / (WALL + 1.1); square_tower(c, MID[0] + round(u * k), BASE + 1, MID[1] + round(v * k), 3, 17, inside=True)
    for s_ in "ew": gatehouse(c, s_, r)
    ivy(c, r)


def ivy(c, r):
    """Creepers up the wall in patches, bushes at its foot."""
    s, P, *_ = outline(); half = s[-1] / 2; way = {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}
    for w in np.arange(14, s[-1] - 14, 1.0):
        if abs(w - half) < 14: continue
        n = float(noise(np.array([w]), np.array([7.0]), 6, 47)[0]); u, v = np.interp(w, s, P[:, 0]), np.interp(w, s, P[:, 1]); x, z = MID[0] + round(u), MID[1] + round(v)
        if n > 0.28:
            for a in range(-2, 3):
                for b in range(-2, 3):
                    for (dx, dz), side in way.items():
                        X, Z = x + a, z + b
                        if c.get(X, BASE + 1, Z) in ("air", "short_grass", "fern") and c.get(X - dx, BASE + 1, Z - dz) == FOOT:
                            for h in range(1, int(2 + 11 * (n - 0.28) + r.random() * 5)):
                                if c.get(X, BASE + h, Z) not in ("air", "short_grass", "fern") or c.get(X - dx, BASE + h, Z - dz) not in (FOOT, BRICK, LEDGE): break
                                if r.random() < 0.85: c.set(X, BASE + h, Z, f"vine[{side}=true]")
        elif n < -0.3 and r.random() < 0.3: k = 1 + 3.4 / WALL; T.bush(c, MID[0] + round(u * k), BASE + 1, MID[1] + round(v * k), r)


def round_tower(c, x, y, z, r0, high, r, stone=TOWN_STONE, roof="deepslate_tile", flag=None):
    """A round tower with a pointed roof."""
    for a in range(-r0 - 1, r0 + 2):
        for b in range(-r0 - 1, r0 + 2):
            q = math.hypot(a, b)
            if q <= r0 + 0.35:
                for h in range(-9, high + 1): c.set(x + a, y + h, z + b, B.pick(r, stone) if q > r0 - 0.9 or h < 7 or h == high else "air")
            elif q <= r0 + 1.3:
                c.set(x + a, y + high, z + b, "stone_bricks"); c.set(x + a, y + high - 1, z + b, "stone_brick_slab[type=top]")
    for h in range(3, high - 2, 5):
        for a, b in ((r0, 0), (-r0, 0), (0, r0), (0, -r0)):
            if h >= 7: c.fill(x + a, y + h, z + b, x + a, y + h + 1, z + b, "glass_pane")
    n = r0 + 2
    for i in range(int(n * 1.9)):
        q = n - i / 1.9
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                e = math.hypot(a, b)
                if e <= q: c.set(x + a, y + high + 1 + i, z + b, f"{roof}s" if e <= q - 0.8 or i % 2 else f"{roof}_stairs[facing={('west' if a > 0 else 'east') if abs(a) > abs(b) else ('north' if b > 0 else 'south')}]")
    t = y + high + 1 + int(n * 1.9); c.set(x, t, z, "spruce_fence"); c.set(x, t + 1, z, "spruce_fence")
    if flag: c.set(x, t + 2, z, "spruce_fence"); [c.set(x + i, t + 2 - (i > 2), z, flag) for i in (1, 2, 3)]; [c.set(x + i, t + 1, z, flag) for i in (1, 2)]


def square_tower(c, x, y, z, n, high, inside=False, line=LINES[1]):
    """A square tower of the wall, as the anime draws it: a plastered foot, two thin mouldings, slits low down and a small arched window high up, and a top on corbels with three teeth to a side. `inside`: open to the wall's walk."""
    for a in range(-n - 1, n + 2):
        for b in range(-n - 1, n + 2):
            e = max(abs(a), abs(b)); m = min(abs(a), abs(b))
            if e <= n:
                for h in range(-9, high + 1): c.set(x + a, y + h, z + b, "air" if e < n and HIGH <= h < high else BRICK if e < n else FOOT if -3 <= h <= 1 else LEDGE if h + 1 in (LINES[0], line) else BRICK)
            else:
                c.set(x + a, y + high - 2, z + b, CORBEL); c.set(x + a, y + high - 1, z + b, BRICK); c.set(x + a, y + high, z + b, BRICK if m != 2 else LEDGE)
                if m != 2: c.set(x + a, y + high + 1, z + b, BRICK); c.set(x + a, y + high + 2, z + b, LEDGE)
    for a, b in ((n, 0), (-n, 0), (0, n), (0, -n)):
        c.fill(x + a, y + 3, z + b, x + a, y + 5, z + b, SLIT); c.set(x + a, y + line, z + b, SLIT); c.set(x + a, y + line + 1, z + b, ARCH)
    if inside:
        for a in range(-n - 1, n + 2):
            for b in range(-n - 1, n + 2):
                if max(abs(a), abs(b)) >= n and abs(float(out(x + a - MID[0], z + b - MID[1])) - WALL + 0.9) < 1.1: c.fill(x + a, y + HIGH, z + b, x + a, y + HIGH + 1, z + b, "air")
    c.set(x, y + high - 1, z, "lantern[hanging=true]")


def tower_stairs(f, h=0):
    """A stair round the inside of a tower 5 x 5 within, from a door in its side at -z up to the wall's walk. Flat in the corners, so that nobody has to jump."""
    ring = [(0, -2), (1, -2), (2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2)]; i = 0
    while h < HIGH:
        x, z = ring[i % 16]; px, pz = ring[(i - 1) % 16]; corner = abs(x) == 2 == abs(z)
        if i and not corner: f.fill(x, h + 1, z, x, h + 3, z, "air"); f.set(x, h, z, f"sandstone_stairs[facing={ {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[x - px, z - pz]}]"); h += 1
        else: f.fill(x, h, z, x, h + 2, z, "air"); f.set(x, h - 1, z, "slf:street_bricks")
        if corner and i % 8 == 6: f.set(x, h + 2, z, "lantern[hanging=true]")
        i += 1
    f.fill(0, 0, -3, 0, 1, -3, "air"); f.set(0, -1, -3, "slf:street_bricks"); f.set(1, 2, -4, "wall_torch[facing=north]"); f.set(-1, 2, -4, "wall_torch[facing=north]")


def gatehouse(c, side, r):
    """The gate as the anime shows it, in three layers: two square towers that stand far out before the wall, behind their fronts two broad piers with long red cloths over their flat tops, and deeper still the middle with its door in a heavy frame."""
    f = Frame(c, MID[0] + (WALL if side == "e" else -WALL), BASE + 1, MID[1], TURN[side]); front, pier, bay = 9, 4, 1          # (+z: out of the town; how far out each layer stands)
    for s in (-1, 1):
        m = 10 * s; x, y, z = f.at(m, 0, 0); square_tower(c, x, y, z, 3, 20, True, 12); X, _, Z = f.at(m, 0, front - 3); square_tower(c, X, y, Z, 3, 20, line=12); tower_stairs(Frame(c, x, y, z, f.k))      # the one with the stairs, in the wall, and the one before it
        f.fill(m - 2, HIGH, 3, m + 2, 19, front - 1, BRICK); f.fill(m, 3, 3, m, 13, 3, BRICK); f.fill(m - 3, 21, 2, m + 3, 22, 4, "air"); f.fill(m - 3, 20, 2, m + 3, 20, 4, BRICK)                             # one long flat top on both, and nothing hollow in the front one
        for a, y0, y1 in ((m, 3, 6), (m, 12, 13)):             # deep windows in pale frames
            f.fill(a - 1, y0 - 1, front, a + 1, y1 + 1, front, FOOT); f.fill(a, y0, front, a, y1, front, "air"); f.fill(a, y0, front - 1, a, y1, front - 1, SLIT)
        f.set(m, 13, front - 1, ARCH); f.set(m, 2, front, LEDGE); f.set(m, 11, front, LEDGE)
    for x in range(-6, 7):
        side_, high = abs(x) > 3, 17 if abs(x) > 3 else 15; out_ = pier if side_ else bay
        for z in range(-3, out_ + 1):
            for y in range(-3, high + 1): f.set(x, y, z, "slf:street_bricks" if y == -1 and abs(x) <= 2 else FOOT if z in (-3, out_) and -1 <= y <= 1 else LEDGE if z in (-3, out_) and (y in ((4, 11) if side_ else (12,)) or y == high and side_) else BRICK)
            if z in (-3, out_) and not side_: f.set(x, high + 1, z, LEDGE if x % 2 else BRICK); f.set(x, high + 2, z, LEDGE) if x % 2 == 0 else None
    for x in (-5, 5): f.fill(x, 0, pier, x, 5, pier, "air"); f.fill(x, 0, pier - 1, x, 5, pier - 1, SLIT); f.set(x, 6, pier, FOOT)
    f.fill(-3, 0, bay + 1, 3, 7, bay + 1, FOOT); f.fill(-3, 8, bay + 1, 3, 8, bay + 2, LEDGE); f.fill(-3, 7, bay + 2, 3, 7, bay + 2, "smooth_sandstone_slab[type=top]")                                           # the frame of the door, and its cornice
    for x in (-3, 3): f.set(x, 0, bay + 2, FOOT); f.set(x, 1, bay + 2, "smooth_sandstone_slab[type=bottom]"); f.set(x, 6, bay + 2, "smooth_sandstone_slab[type=top]")
    f.fill(-3, 0, -4, -3, 7, -4, FOOT); f.fill(3, 0, -4, 3, 7, -4, FOOT); f.fill(-3, 7, -4, 3, 7, -4, FOOT)
    f.fill(-2, 0, -4, 2, 6, bay + 1, "air"); f.fill(-2, -1, bay, 2, -1, pier, "slf:street_bricks")
    for z in (-2, bay): f.set(0, 6, z, "lantern[hanging=true]")
    for x in (-5, 5): f.set(x, 5, pier + 2, "light[level=13]")
    b = f.sub(0, 0, 0, 2); f.fill(-1, 9, bay, 1, 11, bay, "smooth_sandstone")
    for x in (-5, 5): W.model(b, x, 12.7, -pier - 1, "gate_banner", 4.5)
    W.model(b, 0, 10.5, -bay - 1, "gate_crest", 1.25); W.model(f, 0, 10.0, -4, "gate_crest", 1.1)
    f.set(-4, 2, pier + 1, "dark_oak_wall_sign[facing=south]", ["", "SECONDIL", "The Crafted", "City"])
    if side == "w": f.set(4, 2, -4, "dark_oak_wall_sign[facing=north]", ["", "To the", "Diremarsh Waste", "Mind the mud"])


def castle(c, r):
    """Closed for now: a wall with four towers, and the keep, high enough to be seen from the whole town."""
    y = BASE + 2 * STEP + 1; X, Z = MID; n = 21
    for a in range(-n, n + 1):
        for b in range(-n, n + 1):
            e = max(abs(a), abs(b))
            if e >= n - 1:
                for h in range(-1, 9): c.set(X + a, y + h, Z + b, B.pick(r, CASTLE))
                if e == n: c.set(X + a, y + 9, Z + b, "stone_bricks"); c.set(X + a, y + 10, Z + b, "stone_bricks") if (a if abs(b) == n else b) % 3 else None
    for a in (-n, n):
        for b in (-n, n): round_tower(c, X + a, y, Z + b, 5, 18, r, stone=CASTLE, flag="blue_wool")
    for s in "ew":                                             # the gates, shut
        f = Frame(c, X + (n if s == "e" else -n), y, Z, TURN[s])
        for x in range(-5, 6):
            for z in range(-2, 2): f.fill(x, 0, z, x, 11, z, "slf:grey_town_stone") if abs(x) > 2 else f.fill(x, 6, z, x, 11, z, "slf:grey_town_stone")
            f.set(x, 12, 1, "stone_bricks") if x % 2 else None
        f.fill(-2, 0, 0, 2, 5, 0, "dark_oak_planks"); f.fill(-2, 0, 1, 2, 5, 1, "air"); f.fill(-2, 0, 1, 2, 4, 1, "iron_bars"); f.fill(-2, 5, 1, 2, 5, 1, "stone_brick_stairs[facing=north,half=top]"); f.set(3, 2, 2, "dark_oak_wall_sign[facing=south]", ["", "The castle is", "closed.", ""])
        for x in (-4, 4): f.set(x, 8, 2, "blue_wall_banner[facing=south]"); f.set(x, 3, 2, "wall_torch[facing=south]")
    k, high = 10, 27                                           # the keep
    for a in range(-k, k + 1):
        for b in range(-k, k + 1):
            e = max(abs(a), abs(b))
            for h in range(-1, high + 1):
                if e == k: c.set(X + a, y + h, Z + b, "polished_andesite" if h in (9, 18) else B.pick(r, CASTLE))
                elif h in (-1, 8, 17, high): c.set(X + a, y + h, Z + b, "spruce_planks" if h < high else "stone_bricks")
            if e == k: c.set(X + a, y + high + 1, Z + b, "stone_bricks") if (a + b) % 3 else None
    for i in (-6, -2, 2, 6):
        for h in (3, 11, 20):
            for a, b in ((k, i), (-k, i), (i, k), (i, -k)): c.fill(X + a, y + h, Z + b, X + a, y + h + 3, Z + b, "light_blue_stained_glass_pane" if h == 11 else "glass_pane")
    for a in (-k, k):
        for b in (-k, k): round_tower(c, X + a, y, Z + b, 3, high + 7, r, stone=CASTLE)
    round_tower(c, X, y + high, Z, 5, 12, r, stone=CASTLE, flag="blue_wool")
    for s, w in (("e", 3), ("w", 1)): f = Frame(c, X + (k if s == "e" else -k), y, Z, w); f.fill(-1, 0, 0, 1, 2, 0, "dark_oak_planks"); f.set(-2, 2, 1, "wall_torch[facing=south]"); f.set(2, 2, 1, "wall_torch[facing=south]"); [f.set(i, h, 1, "blue_wall_banner[facing=south]") for i in (-4, 0, 4) for h in (8, 16)]


def street_lamp(f):
    """Tall lamps of black iron."""
    f.fill(0, 0, 0, 0, 2, 0, "barrier"); f.set(0, 4, 0, "light[level=14,waterlogged=false]"); W.model(f, 0, 2.4, 0, "street_lamp", 1.7)


def signpost(f):
    """The board that names the two shopping streets."""
    f.fill(0, 0, 0, 0, 2, 0, "barrier"); W.model(f.sub(0, 0, 0, 2), 0, 2.1, 0, "signpost", 1.8)
    for x, colour, words, under, ink in ((-1, "green", "武器屋通り", "Weapon Shop Avenue", "#9cffc0"), (1, "magenta", "道具屋通り", "Item Shop Avenue", "#ff9cf4")): W.shop_light(f, x, 2.8, 0, 0.36, 0, colour, words, under, ink, 1.26, 1.42)


def fountain(f):
    for x in range(-4, 5):
        for z in range(-4, 5):
            q = math.hypot(x, z)
            if q <= 4.3: f.set(x, -1, z, "stone_bricks"); f.set(x, 0, z, "stone_bricks" if q > 3.2 else "water[level=0]")
    f.fill(0, 0, 0, 0, 3, 0, "chiseled_stone_bricks"); f.set(0, 4, 0, "water[level=0]")
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)): f.set(x, 2, z, "stone_brick_slab[type=top]")
