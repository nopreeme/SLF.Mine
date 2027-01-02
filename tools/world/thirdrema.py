"""Thirdrema, the big city, after the street map in the anime (thirdrema.json) and its views of the city: a wall of short straight pieces with round towers, crooked streets
between closed blocks of houses round their yards, the great gate in the east, the way to the Grotto in the north-west, a second wall round the Upper Tier, and the white
castle on its hill at the back left.

Positions are (u, v) in blocks from the great gate: u to the west, into the city, v to the south."""
from __future__ import annotations
import functools, json, math, random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import castle, houses as B, trees as T
from .canvas import Frame
from .land import line_distance, noise, place, rnd, smooth
from .townhouse import prop

GX, GZ = place("thirdrema")[0] + 105, place("thirdrema")[1] + 2                                         # the great gate, where the marsh road arrives; the owner's spot for the city (plan.json) lies in the middle of the Lower Tier
FRONT, TOP = 84, 114                                           # the ground before the great gate; the walk on the wall there
LOWER_TIER, UPPER_TIER, TOP_TIER = 94, 116, 138                # the ground by the gate (it climbs towards the castle), of the Upper Tier and of the castle
LEVELS = (LOWER_TIER,)
MID = (GX - 178, GZ + 30); HEART = (MID[0], 107, MID[1])       # the middle of the city: of its mark and its banner
BOX = (-1248, GZ - 330, -657, GZ + 405)                        # all the land the city shapes, cliffs included
HOMES = (-1104, -48, -705, 335)                                # where people are
TURN = {"s": 0, "w": 1, "n": 2, "e": 3}; SIDE = {"e": (-1, 0), "w": (1, 0), "s": (0, 1), "n": (0, -1)}           # which way a door looks: as a turn, and as (u, v)
GATES = {"iron": (18, 178, "n", ("To the", "Iron Ruin of", "the Divinity")), "grotto": (252, -116, "s", ("To the", "Prismatic", "Forest Grotto")), "lake": (180, 113, "e", ("To the", "Deathcrater Lake", "of Fortunes"))}       # the three ways on, each on the side its road leaves by on the owner's map (tools/world_map.json); the one to the lake runs under the Upper Tier
WEST = (373.3, 42); UPPER = (212, 75); STAIR = (253, 161)      # where the way to the lake comes out; the gate of the Upper Tier; the head of the stairs to the castle
PASS = 30                                                      # the level from which the guards let someone into the Upper Tier

SANDY = (("slf:city_wall_bricks", 1),); PALE = (("slf:pale_paving", 80), ("calcite", 8), ("polished_diorite", 12)); WHITE = (("slf:white_town_bricks", 86), ("quartz_bricks", 14))
MAIN = (("slf:pale_paving", 1),); SETTS, ACROSS = (("end_stone_bricks", 1),), (("purpur_block", 1),); KERB = "smooth_stone_slab[type=bottom]"
LOWER = ("t_cream", "t_red", "t_grey", "t_red", "t_sage", "t_rose", "t_ochre", "t_ochre", "t_sage", "t_maroon", "t_blue"); UPPER_LOOKS = ("t_white", "t_white", "t_teal", "t_teal", "t_gold", "t_whiteblue", "t_cream", "t_silver", "t_blush")

PLAN = json.loads((Path(__file__).resolve().parent / "thirdrema.json").read_text(encoding="utf-8"))
def _uv(pts): return [(-p[0], p[1]) for p in pts]
RING, INNER, CASTLE, MAIN_LINE, LONG, OLD = (_uv(PLAN[k]) for k in ("ring", "upper", "castle", "main", "long", "old wall"))


def at(u, v): return GX - int(round(u)), GZ + int(round(v))
def local(x, z): return GX - np.asarray(x), np.asarray(z) - GZ


# ---- the city as tables, one value to a block: U0.. and V0.. are their corner
U0, V0, NU, NV = -260, -420, 900, 960
def _mask(*polygons):
    im = Image.new("1", (NU, NV)); d = ImageDraw.Draw(im)
    for q in polygons: d.polygon([(u - U0, v - V0) for u, v in q], fill=1)
    return np.array(im)
def _grid(): return np.meshgrid(np.arange(U0, U0 + NU, dtype=np.float32), np.arange(V0, V0 + NV, dtype=np.float32))
def _signed(q): d = line_distance(*_grid(), [*q, q[0]]); return np.where(_mask(q), d, -d).astype(np.float32)
def _to(line): return line_distance(*_grid(), line).astype(np.float32)


CLEAR = ((8, 160, 28, 186), (243, -120, 261, -98), (160, 107, 184, 119), (186, 69, 228, 81), (350, 35, 380, 49), (222, 156, 254, 166), (-14, 16, 6, 46), (94, 9, 108, 23))          # no houses there: before the gates, on the stairs, round the tower of the square


@functools.cache
def tables():
    """deep: how far inside the city (negative: outside); tier: 1 lower, 2 upper, 3 castle; y: the ground; lot, lawn: where houses stand, and grass."""
    u, v = _grid(); deep = _signed(RING); up, hill = _signed(INNER), _signed(CASTLE); tier = np.where(hill > 0, 3, np.where(up > 0, 2, 1)); far = np.hypot(u - 262, v - 152)
    y = np.where(tier == 3, TOP_TIER, np.where(tier == 2, UPPER_TIER, LOWER_TIER + np.rint(np.clip((205 - far) / 9.5, 0, 12)))).astype(int)
    lot = _mask(*map(_uv, PLAN["lots"])) & (deep > 4); old = _to(OLD); lot &= old > 2.4
    for a, b, c_, e in CLEAR: lot[b - V0:e + 1 - V0, a - U0:c_ + 1 - U0] = False
    return dict(deep=deep, up=up, hill=hill, tier=tier, y=y, lot=lot, lawn=_mask(*map(_uv, PLAN["lawns"])) & (deep > 4), old=old)


def look_up(name, u, v): u, v = np.rint(np.asarray(u, float)).astype(int) - U0, np.rint(np.asarray(v, float)).astype(int) - V0; return tables()[name][np.clip(v, 0, NV - 1), np.clip(u, 0, NU - 1)]
def depth(u, v): return look_up("deep", u, v)
def level(u, v): return look_up("y", u, v)
def floor(q): a, b = SIDE[q[2]]; return int(level(q[0] + a, q[1] + b))            # the ground a house stands on: that of the street before its door


# ---- which house stands where: (u, v of the door, way, width, depth, floors, look, more, name)
MAIN_STREET = {"s": [("t_arch", 7, 3, dict(gable_front=False, chimney=False), "arch house"), ("t_tan", 15, 3, dict(rooms="bar", sign=["TAVERN"], gable_front=False), "tavern"), ("t_awning", 7, 3, dict(rooms="shop", sign=["SWEETS"], gable_front=True, chimney=False), "sweets"),          # the main street of the anime: on the right
                     ("t_gable", 7, 3, dict(gable_front=True, chimney=False), "tan gable"), ("t_sage", 11, 3, dict(rooms="shop", sign=["TAILOR"], gable_front=False), "tailor")],
               "n": [("t_cream", 11, 3, dict(gable_front=False), "timber 1"), ("t_dark", 11, 3, dict(gable_front=False), "timber 2"), ("t_grey", 13, 4, dict(gable_front=False), "tall grey"), ("t_red", 11, 3, dict(gable_front=False), "braces")]}          # and on the left
# (about where, way, width, depth, floors, look, more, name)
KNOWN = [(30, 34, "e", 15, 11, 3, "t_red", dict(rooms="inn", sign=["INN"], gable_front=False), "inn"), (30, -30, "w", 11, 9, 2, "t_ochre", dict(rooms="shop", sign=["MAPS"]), "maps"), (62, 32, "e", 9, 9, 2, "t_cream", dict(rooms="alchemist", sign=["PHARMACISTS'", "GUILD"]), "pharmacy"),
         (68, -22, "e", 11, 9, 2, "t_stone", dict(rooms="guard", sign=["GUARD"], gable_front=False), "guard"), (150, 0, "e", 13, 11, 2, "t_stone", dict(rooms="bar", sign=["The Serpent's", "Apple"], gable_front=False), "serpent"),
         (112, 28, "n", 11, 9, 3, "t_blue", dict(rooms="weapons", sign=["WEAPONS"]), "weapons"), (80, 28, "n", 11, 9, 3, "t_red", dict(rooms="armour", sign=["ARMOUR"]), "armour"), (118, -8, "e", 9, 9, 2, "t_cream", dict(rooms="florist", sign=["FLORIST"]), "florist"),
         (108, 6, "e", 13, 11, 3, "t_cream", dict(rooms="hall", sign=["ADVENTURERS'", "HALL"], gable_front=False), "hall"), (90, -18, "s", 11, 9, 2, "t_ochre", dict(rooms="bar", sign=["CAFE"]), "cafe"),
         (262, 70, "s", 13, 11, 4, "t_white", dict(rooms="inn", sign=["GRAND INN"], gable_front=False), "grand"), (225, 110, "w", 11, 9, 3, "t_whiteblue", dict(rooms="shop", sign=["JEWELLER"]), "jeweller")]
TURRETS = [(96, 58, 19), (150, -40, 22), (60, 92, 20), (132, 112, 24), (196, -76, 20), (236, 118, 26), (292, 62, 23)]          # small square white towers among the roofs: u, v, height


def lot(u, v, way, w, d): h = w // 2; return (u, v - h, u + d - 1, v + h) if way == "e" else (u - d + 1, v - h, u, v + h) if way == "w" else (u - h, v, u + h, v + d - 1) if way == "n" else (u - h, v - d + 1, u + h, v)          # the ground a house covers: (u0, v0, u1, v1)


class Packer:
    """Fills the blocks of the map with houses, wall to wall along their streets; what is left inside a block is its yard. A house covers whole blocks and looks one of four ways,
    so a slanting street gets a row of fronts in small steps."""
    def __init__(self):
        t = tables(); self.r = random.Random(31); self.free = t["lot"].copy(); self.alley = np.zeros(self.free.shape, bool); self.own = np.zeros(self.free.shape, np.int16); self.out = []; self.kept = []
        for q in PLAN["lots"]: self.alleys(_uv(q))
        a, b = _uv(PLAN["alone"])[2]; self.free[round(b) - V0 - 5:round(b) - V0 + 6, round(a) - U0 - 5:round(a) - U0 + 6] = False
        self.street = (t["deep"] > 4) & (~t["lot"] | self.alley) & ~t["lawn"] & (t["hill"] < 0) & (np.abs(t["up"]) > 3.4) & (t["old"] > 2.4)
    def alleys(self, q):
        """Back alleys, three blocks wide, through a block of houses that is too deep for one row on each side."""
        x0, y0 = np.floor(np.min(q, 0)).astype(int) - 2; x1, y1 = np.ceil(np.max(q, 0)).astype(int) + 3; s = np.s_[y0 - V0:y1 - V0, x0 - U0:x1 - U0]; u, v = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32)); M = self.free[s]; d = np.where(M, line_distance(u, v, [*q, q[0]]), 0)
        while d.max() > 14:
            k, i = np.unravel_index(int(d.argmax()), d.shape); ways = []
            for way in (0, 1):
                line = (M[:, i] if way else M[k]) & ~(self.alley[s][:, i] if way else self.alley[s][k]); at_ = k if way else i; a = b = at_
                while a > 0 and line[a - 1]: a -= 1
                while b < len(line) - 1 and line[b + 1]: b += 1
                ways.append((b - a, way, a - 1, b + 1))
            _, way, a, b = min(ways); a, b = max(a, 0), b + 1; w = np.s_[a:b, i - 1:i + 2] if way else np.s_[k - 1:k + 2, a:b]; self.alley[s][w] |= self.free[s][w]; self.free[s][w] = False
            e = [(x0 + i, y0 + a), (x0 + i, y0 + b)] if way else [(x0 + a, y0 + k), (x0 + b, y0 + k)]; d = np.minimum(d, line_distance(u, v, e) - 1.5)
    @staticmethod
    def sums(a): return np.pad(a.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    def scores(self, box, way, w, d):
        """How well a house would stand with its door at every place of the box: -1 where it cannot."""
        a, b, c, e = box; s = np.s_[b:e, a:c]; F, own, S = self.free[s], self.own[s], self.street[s]; k = {"s": 0, "n": 2, "e": 1, "w": 3}[way]; F, own, S = (np.rot90(q, k) for q in (F, own, S)); n, m = F.shape; h = w // 2          # turned so that the door looks down the rows
        out = np.full(F.shape, -1.0)
        if n < d + 3 or m < w + 2: return np.rot90(out, -k)
        f, st = self.sums(F), self.sums(S & (own == 0)); tk = self.sums(own > 0); y = np.arange(d - 1, n - 3); x = np.arange(h + 1, m - h - 1); Y, X = np.meshgrid(y, x, indexing="ij"); box_ = lambda q, y0, y1, x0, x1: q[y1 + 1, x1 + 1] - q[y0, x1 + 1] - q[y1 + 1, x0] + q[y0, x0]
        inside, spill = box_(f, Y - d + 1, Y, X - h, X + h), box_(st, Y - d + 1, Y, X - h, X + h); door = box_(st, Y + 1, Y + 3, X - 1, X + 1); face = box_(st, Y + 1, Y + 1, X - h, X + h)
        good = (inside + spill == w * d) & (spill <= 0.14 * w * d) & (door == 9) & (face >= w - 2); touch = np.minimum(box_(tk, np.maximum(Y - 5, 0), Y, X - h - 1, X - h - 1), 3) + np.minimum(box_(tk, np.maximum(Y - 5, 0), Y, X + h + 1, X + h + 1), 3)
        ends = (box_(f, Y - 2, Y, X - h - 1, X - h - 1) == 0).astype(int) + (box_(f, Y - 2, Y, X + h + 1, X + h + 1) == 0); out[np.ix_(y, x)] = np.where(good, inside * 0.16 - spill * 1.1 + face * 1.6 - 1.6 * (w - face) + 3.2 * touch + 4.0 * ends, -1); return np.rot90(out, -k)
    def put(self, u, v, way, w, d, n, look, more, name):
        a, b, c, e = lot(u, v, way, w, d); s = np.s_[b - V0:e + 1 - V0, a - U0:c + 1 - U0]; self.out.append((u, v, way, w, d, n, look, more, name)); self.own[s] = len(self.out); self.free[s] = False; self.street[s] = False
    def best(self, box, ways, sizes, near=None, within=26):
        top = (-0.5, None)
        for way in ways:
            for w, d in sizes:
                q = self.scores(box, way, w, d)
                if near: k, i = np.indices(q.shape); far = np.hypot(i + box[0] + U0 - near[0], k + box[1] + V0 - near[1]); q = np.where((q >= 0) & (far < within), 100 + 0.3 * q - far, -1)
                m = int(q.argmax()); s = float(q.flat[m])
                if s > top[0]: k, i = divmod(m, q.shape[1]); top = (s, (i + box[0] + U0, k + box[1] + V0, way, w, d))
        return top[1]


@functools.cache
def _packed():
    P = Packer(); r = P.r; line = {round(u): v for (a, b), (c, d) in zip(MAIN_LINE, MAIN_LINE[1:]) for u, v in ((a + (c - a) * k / 200, b + (d - b) * k / 200) for k in range(201))}
    for way, side in (("s", -1), ("n", 1)):                    # the main street, house by house as in the anime
        u = 15
        for look, w, n, more, name in MAIN_STREET[way]:
            for _ in range(60):                                # the first place along the street where it stands on its plot
                c = u + w // 2; v0 = round(line[c]) + side * 6; hit = next((v for v in (v0, v0 + side, v0 + 2 * side, v0 - side) if P.scores((c - U0 - w // 2 - 3, v - V0 - 14, c - U0 + w // 2 + 4, v - V0 + 15), way, w, 9)[14, w // 2 + 3] >= 0), None)
                if hit is not None: break
                u += 1
            else: raise AssertionError(f"no room for {name}")
            P.put(c, hit, way, w, 9, n, look, more, name); u += w
    for u, v, way, w, d, n, look, more, name in KNOWN:
        got = P.best((u - U0 - 50, v - V0 - 50, u - U0 + 51, v - V0 + 51), (way, *(q for q in "sewn" if q != way)), ((w, d),), (u, v), 48) ; assert got, f"no room for {name}"; P.put(*got, n, look, more, name)
    for u, v, high in TURRETS:                                 # each at the nearest place that is free all round
        f = P.sums(P.free); k, i = np.mgrid[v - V0 - 22:v - V0 + 23, u - U0 - 22:u - U0 + 23]; full = f[k + 5, i + 5] - f[k - 4, i + 5] - f[k + 5, i - 4] + f[k - 4, i - 4] == 81; far = np.where(full, np.hypot(k - (v - V0), i - (u - U0)), 1e9); m = int(far.argmin()); assert far.flat[m] < 1e9, (u, v); a, b = int(i.flat[m]) + U0, int(k.flat[m]) + V0
        P.kept.append((a, b, high)); P.free[b - V0 - 4:b - V0 + 5, a - U0 - 4:a - U0 + 5] = False
    for i, q in enumerate(PLAN["lots"]):
        q = np.array(_uv(q)); x0, y0 = np.floor(q.min(0)).astype(int) - 5; x1, y1 = np.ceil(q.max(0)).astype(int) + 6; upper = float(look_up("tier", *q.mean(0))) == 2 or float(look_up("tier", *q[0])) == 2; box = (x0 - U0, y0 - V0, x1 - U0, y1 - V0); n = 0
        while True:
            sizes = r.choice((((9, 9), (7, 9), (11, 9)), ((11, 9), (9, 9), (7, 9)), ((9, 11), (11, 9), (7, 9)))) + ((7, 7), (9, 7)); got = P.best(box, "sewn", sizes)
            if not got: break
            u, v, way, w, d = got; long = min(math.dist((u, v), (a + (c - a) * k / 9, b + (e - b) * k / 9)) for (a, b), (c, e) in zip(LONG, LONG[1:]) for k in range(10)) < 13
            P.put(u, v, way, w, d, 4 if long else r.choice((3, 3, 4) if upper else (2, 3, 3, 3, 4)), r.choice(UPPER_LOOKS if upper else LOWER), dict(gable_front=r.random() < 0.22, chimney=r.random() < 0.6), f"{i}/{n}"); n += 1
    return P


def plots(): return _packed().out
def lane(): return _packed().street


# who stands about: (npc, about where, looks)
FOLK = [("thirdrema_guard", -19, -9, "e"), ("thirdrema_guard", -19, 9, "e"), ("thirdrema_guard", 9, -3, "e"), ("thirdrema_guard", 191, 71, "e"), ("thirdrema_guard", 191, 79, "e"), ("thirdrema_guard", 223, 157, "e"), ("thirdrema_guard", 223, 165, "e"), ("thirdrema_guard", 244, -104, "s"), ("thirdrema_guard", 18, 166, "n"),
        ("merchant", 94, 4, "e"), ("merchant", 99, 24, "n"), ("merchant", 110, 20, "e"), ("merchant", 92, 25, "w"), ("townsman", 20, 3, "s"), ("townswoman", 34, 9, "n"), ("adventurer", 26, 5, "e"), ("adventurer", 27, 1, "s"), ("adventurer", 62, 8, "e"), ("child", 50, 12, "w"), ("child", 52, 14, "e"), ("townswoman", 70, 40, "s"), ("adventurer", 58, 60, "n"), ("townsman", 48, 96, "s"),
        ("townswoman", 22, 140, "w"), ("adventurer", 90, 112, "e"), ("townsman", 140, 115, "n"), ("townsman", 128, -20, "s"), ("townswoman", 176, -30, "n"), ("adventurer", 182, 40, "s"), ("child", 246, -40, "n"), ("townsman", 243, -70, "s"), ("adventurer", 236, -100, "n"), ("townswoman", 190, -90, "e"), ("adventurer", 84, -44, "w"), ("townsman", 40, -36, "s"),
        ("adventurer", 226, 76, "e"), ("townsman", 226, 120, "s"), ("townswoman", 300, 40, "e"), ("adventurer", 330, 42, "s"), ("townswoman", 226, 190, "n")]
INDOORS = {"tavern": [("merchant", 1, -6, "s")], "sweets": [("townswoman", 1, -6, "s")], "tailor": [("merchant", 1, -6, "s")], "inn": [("townswoman", 4, -7, "s")], "maps": [("merchant", 1, -6, "s")], "serpent": [("merchant", 1, -8, "s"), ("adventurer", -1, -4, "s")], "pharmacy": [("townswoman", 1, -6, "s")], "guard": [("thirdrema_guard", 0, -5, "s")],
           "weapons": [("merchant", 1, -6, "s")], "armour": [("merchant", 1, -6, "s")], "florist": [("townswoman", 1, -6, "s")], "hall": [("townswoman", 1, -8, "s")], "cafe": [("townswoman", 1, -6, "s")], "grand": [("townswoman", 4, -7, "s")], "jeweller": [("merchant", 1, -6, "s")]}


def spot(u, v, r=1, taken=None):
    """The nearest place to (u, v) in a street where all is free and level `r` blocks around."""
    P = _packed(); y = tables()["y"]; best = None
    a, b = round(u) - U0, round(v) - V0; R = 24
    for k in range(b - R, b + R + 1):
        for i in range(a - R, a + R + 1):
            d = math.hypot(i - a, k - b)
            if best and d >= best[0]: continue
            s = np.s_[k - r:k + r + 1, i - r:i + r + 1]
            if P.street[s].all() and y[s].min() == y[s].max() and not (taken is not None and taken[s].any()): best = d, i + U0, k + V0
    assert best, (u, v); return best[1:]


STALLS = [(104, 0, "s", "red", ("melon", "pumpkin", "hay_block[axis=y]"), ["PRODUCE"]), (88, 12, "e", "orange", ("cake", "dried_kelp_block", "cake"), ["BREAD"]), (114, 22, "w", "blue", ("decorated_pot[facing=south]", "candle[candles=3]", "lantern"), ["WARES"]), (92, 22, "n", "green", ("potted_fern", "brown_mushroom", "potted_red_mushroom"), ["HERBS"])]


@functools.cache
def _busy():
    """Where the stalls stand, and what is taken by them, the gates and the stairs."""
    t = np.zeros((NV, NU), bool); out = []
    for a, b, c, e in CLEAR[:7]: t[b - V0:e + 1 - V0, a - U0:c + 1 - U0] = True
    a, b = _uv(PLAN["alone"])[1]; t[round(b) - V0 - 6:round(b) - V0 + 7, round(a) - U0 - 6:round(a) - U0 + 7] = True
    for u, v, way, *more in STALLS: u, v = spot(u, v, 3, t); t[v - V0 - 4:v - V0 + 5, u - U0 - 4:u - U0 + 5] = True; out.append((u, v, way, *more))
    return t, out


def people(p=None):
    P = []; taken = _busy()[0].copy()
    for who, u, v, w in FOLK:
        if who == "thirdrema_guard": y = FRONT if u < 0 else int(level(u, v))
        else: u, v = spot(u, v, 1, taken); taken[v - V0, u - U0] = True; y = int(level(u, v))
        x, z = at(u, v); P.append((who, x, y + 1, z, w))
    for q in plots():
        for who, a, b, look in INDOORS.get(q[-1], ()):
            x, z = at(q[0], q[1]); f = Frame(None, x, floor(q) + 1, z, TURN[q[2]]); P.append((who, *f.at(a, 0, b), "swne"[("swne".index(look) + TURN[q[2]]) % 4]))
    return P


# ---- the land
ROCKS = [[(px - 1020) / -3, (py - 462) / 3] for px, py in ((-900, 20), (60, 30), (100, 110), (150, 240), (158, 330), (118, 392), (0, 362), (-900, 330))], [[(px - 1020) / -3, (py - 462) / 3] for px, py in ((790, -40), (830, 60), (960, 85), (1045, 120), (1130, 230), (1280, 300), (1500, 340), (1500, -900), (790, -900))]          # the two bare rocks of the street map, north-west and north-east of the city
NORTH_ROAD = (252, -152)                                       # the road to the Grotto runs in a cutting as far as this, and into the hill


@functools.cache
def _rock(): return np.max([_signed(q) for q in ROCKS], axis=0)


def shape(p):
    x, z, h, F = p.gx, p.gz, p.F["height"], p.F; u, v = local(x, z); near = (x > BOX[0]) & (x < BOX[2]) & (z > BOX[1]) & (z < BOX[3]); d = depth(u, v); inside = d > 0; away = -d; n = noise(x, z, 64, 301, 3); f = noise(x, z, 17, 302, 2)
    foot = np.interp(u, (-10, 10, 70, 180, 260, 330, 430), (84, 84, 90, 94, 96, 107, 112)); s = smooth((34 - np.hypot(u - GATES["iron"][0], v - 196)) / 16); foot = foot * (1 - s) + LOWER_TIER * s
    apron = smooth((74 - away) / 45); base = h * (1 - apron) + foot * apron + 2.2 * n * smooth((away - 6) / 20)
    base = np.maximum(base, foot + 50 * smooth((-v - 146 - 6 * n) / 62) * smooth((u - 40) / 60)); talus = foot + 19 * smooth((26 + 5 * f + d) / 20) * (tables()["hill"][np.clip(np.rint(v).astype(int) - V0, 0, NV - 1), np.clip(np.rint(u).astype(int) - U0, 0, NU - 1)] > -24)          # the hills of the Grotto in the north; rock at the castle's foot
    far = away - 46 + 14 * n; side = np.maximum(smooth((u - 70) / 70) * smooth((v - 40) / 60), smooth((u - 330) / 40) * smooth((v + 60) / 50)); rk = np.where(near, look_up("deep", u, v) * 0 + _rock()[np.clip(np.rint(v).astype(int) - V0, 0, NV - 1), np.clip(np.rint(u).astype(int) - U0, 0, NU - 1)], -99) + 7 * f; os = np.maximum(rk, np.where(side > 0.3, far, -99)); ramp = np.where(rk > 0, 1.0, side) * (os > 0) * (away > 9)
    ridge = 192 + 26 * n + 14 * np.abs(f); up = np.maximum(ridge, foot + 26) - foot; rise = 0.2 + 0.16 * smooth((os + 2 * f) / 7) + 0.62 * np.clip((os - 5 + 7 * f) / 74, 0, 1) ** 0.8; step = 25.0; warp = 0.55 * noise(x, z, 46, 311, 2) + 0.12 * f; t = up * rise / step + warp; k = np.floor(t); cliff = foot + np.maximum((k + smooth((t - k - 0.7) / 0.3) - warp) * step, 0.22 * up)          # sheer faces, with ledges between them
    out = np.maximum(base + np.maximum(cliff - base, 0) * ramp, np.where(inside, 0, talus)); q = np.abs(u - NORTH_ROAD[0]) - 1.2 * noise(x, z, 9, 314); cut = (v < -119) & (v > NORTH_ROAD[1] - 26) & (q < 46) & ~inside
    out = np.where(cut, np.where((q < 6) & (v > NORTH_ROAD[1]), LOWER_TIER, np.maximum(out, 106 + 2 * f + 6 * smooth((q - 6) / 20) * smooth((44 - q) / 20))), out)
    s = near & ~inside; edge = smooth((np.minimum.reduce([(BOX[2] - x) * 1.1, (x - BOX[0]) * 0.8, (z - BOX[1]) * 0.8, (BOX[3] - z) * 0.8]) - 5 + 5 * n) / 46.0) * smooth((158 - away + 26 * n) / 80)          # all of it runs out into the land around
    h[s] = (h * (1 - edge) + out * edge)[s]; h[inside & near] = level(u, v)[inside & near]
    F["mountain"][s | inside & near] *= (1 - edge)[s | inside & near]; F["mountain"][inside & near] = 0; F["forest"][inside & near] = -50; wood = s & (away > 5 + 4 * f) & (away < 122 + 26 * n) & ((u > 14) | (v > 70) & (u > -20) | (v < -60) & (u > -30)); F["forest"][wood] = np.maximum(F["forest"][wood], (64 + 50 * n)[wood]); F["cliff"] = np.where(s & (edge > 0.3), np.maximum(ramp, 0.05), 0)
    for k in ("river", "lake"): F[k] = np.where(near & (edge > 0.5) & s | near & inside, 99.0 if k == "river" else -99.0, F[k])


TAN, GREY = "waxed_exposed_copper", "waxed_weathered_copper"            # (their looks: tools/gen_town.py)


def _part(p): return np.s_[max(HOMES[1] - 32 - p.box[1], 0):HOMES[3] + 33 - p.box[1], max(HOMES[0] - 32 - p.box[0], 0):GX + 40 - p.box[0]]


def ground(p):
    c, h = p.c, p.h; low = np.minimum.reduce([np.roll(h, s, a) for s in (-1, 1) for a in (0, 1)]); k, i = np.nonzero((p.F["cliff"] > 0) & (h - low > 1)); x, z = p.gx[k, i], p.gz[k, i]; tan, grey, moss, grass = (c.id(n) for n in (TAN, GREY, "moss_block", "grass_block[snowy=false]"))        # the cliffs: large faces of bare rock, tan and grey, moss hanging over their edges
    top, hang = h[k, i], 1 + np.rint(2.5 * (noise(x, z, 9, 308, 2) + 0.3)); side = -0.9 * np.tanh((z - GZ) / 120)
    for y in range(int(FRONT) - 4, int(h.max()) + 1):
        s = (y <= top) & (y >= low[k, i] - 1)
        if s.any(): X, Z = x[s], z[s]; v = noise(X + 0.8 * y, Z + 0.8 * y, 44, 306, 2) * 1.6 + side[s] * 0.7; c.a[y - c.LOW, k[s], i[s]] = np.where((y > top[s] - hang[s]) & (h[k, i] - low[k, i] < 9)[s], np.where(y == top[s], grass, moss), np.where(v > 0, tan, grey))
    p.free &= ~((p.F["cliff"] > 0) & (h - low > 3)); s = _part(p); u, v = local(p.gx[s], p.gz[s]); d = depth(u, v); tier = look_up("tier", u, v); P = _packed(); i, k = u - U0, v - V0; way = (d > 0) & (~look_up("lot", u, v) | P.alley[k, i]) & ~look_up("lawn", u, v)
    p.paint(s, way & (tier == 1) | (np.abs(v) < 5) & (u > -16) & (u <= 0), SETTS, 304, 3); p.paint(s, (way & (tier == 1) | (np.abs(v) < 5) & (u > -16) & (u <= 0)) & (u < 62) & (line_distance(u, v, MAIN_LINE) < 13), ACROSS, 304, 3);          # the main street runs west, so its bricks are turned to lie across it
    p.paint(s, way & (tier == 2), MAIN, 305, 3); p.paint(s, way & (tier == 3), MAIN, 305, 3); p.paint(s, (d <= 0) & (np.abs(u - NORTH_ROAD[0]) < 3.4) & (v < -112) & (v > NORTH_ROAD[1] - 2), (("coarse_dirt", 24), ("dirt_path", 62), ("rooted_dirt", 14)), 306, 3)


def keep(p): u, v = local(p.gx, p.gz); p.free &= depth(u, v) < -7; p.free &= ~((np.abs(v) < 22) & (u > -34) & (u < 1)) & ~((np.abs(u - NORTH_ROAD[0]) < 9) & (v < -100) & (v > NORTH_ROAD[1] - 6))


def safe(p): u, v = local(p.gx, p.gz); return (depth(u, v) > -7) | (np.abs(v) < 16) & (u > -22) & (u < 1) | (np.abs(u - NORTH_ROAD[0]) < 7) & (v < -110) & (v > NORTH_ROAD[1])


# ---- the walls
def put(c, x, y0, y1, z, r, table):
    for y in range(y0, y1 + 1): c.set(x, y, z, B.pick(r, table))


def bands(top): return {top - 9: "smooth_quartz", top - 7: "slf:dentil_moulding", top - 6: "smooth_quartz", top - 2: "slf:dentil_moulding", top - 1: "smooth_quartz", top: "smooth_quartz"}          # the white bands round the wall
def shaft(y, foot, top): return "smooth_quartz" if y < foot + 4 or y in (top - 8, top - 6, top - 5, top - 1, top) else "slf:carved_capital" if y in (top - 9, top - 3) else "slf:dentil_moulding" if y in (top - 7, top - 2) else "quartz_pillar[axis=y]"


def town_wall(p, r, line, up, inner=False):
    """Small pale yellow bricks with white mouldings, and pairs of white columns every few steps, one pair above the other; no battlements."""
    c = p.c; us, vs = [q[0] for q in line], [q[1] for q in line]; U, V = np.meshgrid(np.arange(math.floor(min(us)) - 8, math.ceil(max(us)) + 9), np.arange(math.floor(min(vs)) - 8, math.ceil(max(vs)) + 9)); best = np.full(U.shape, 1e9); arc = np.zeros(U.shape); foot = np.zeros(U.shape, int); run = 0.0; top = TOP + up; out = look_up("up" if inner else "deep", U, V) < 0; shafts = set()
    for a, b in zip(line, line[1:]):
        n = math.dist(a, b); t = np.clip(((U - a[0]) * (b[0] - a[0]) + (V - a[1]) * (b[1] - a[1])) / n ** 2, 0, 1); e = np.hypot(U - a[0] - t * (b[0] - a[0]), V - a[1] - t * (b[1] - a[1])); w = (b[1] - a[1]) / n * 7, (a[0] - b[0]) / n * 7; m = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; w = w if look_up("up" if inner else "deep", m[0] + w[0], m[1] + w[1]) < 0 else (-w[0], -w[1])
        g = [p.h[p.ix(*at(a[0] + (b[0] - a[0]) * q + w[0], a[1] + (b[1] - a[1]) * q + w[1]))[::-1]] for q in (0.15, 0.35, 0.5, 0.65, 0.85)]; near = e < best; best[near] = e[near]; arc[near] = (run + t * n)[near]; foot[near] = int(sorted(g)[1]); run += n
    for k, i in zip(*np.nonzero(best < 5.7)):
        x, z = at(U[k, i], V[k, i]); d, far, ft = float(best[k, i]), bool(out[k, i]), int(foot[k, i]); s = float(arc[k, i]) % 22 - 11; pier = abs(s) < 1.6; lo = ft - 8; B_ = {y: w for y, w in bands(top).items() if y > ft + 3}
        if d < 2.7:
            put(c, x, lo, top - 1, z, r, SANDY); c.set(x, top, z, "smooth_sandstone"); c.fill(x, top + 1, z, x, top + 4, z, "air")
            if far and d > 1.6: c.set(x, top + 1, z, "diorite_wall"); [c.set(x, y, z, "smooth_quartz") for y in (ft + 1, ft + 2, top)]
            elif not far and d > 1.7: c.set(x, top + 1, z, "sandstone_wall")
            if far and d > 1.7 and abs(abs(s) - 6.5) < 0.6: [c.set(x, y, z, "light_blue_stained_glass_pane") for y in (top - 12, top - 11, top - 4, top - 3) if y > ft + 4]; [c.set(x, y, z, "polished_andesite") for y in (top - 13, top - 10) if y > ft + 4]
        elif far and d < 3.7:
            for y, what in B_.items(): c.set(x, y, z, what) if y != top - 9 else c.set(x, y, z, "quartz_slab[type=top]")
            for y in range(lo, ft + 3): c.set(x, y, z, "smooth_quartz")
            if pier: put(c, x, ft + 3, top - 3, z, r, SANDY); [c.set(x, y, z, "smooth_quartz") for y in (ft + 3, top - 8, top - 6, top - 5) if y >= ft + 3]; c.set(x, top - 7, z, "slf:dentil_moulding")
        elif far and d < 4.7:
            if pier: shafts.add((x, z)); [c.set(x, y, z, shaft(y, ft, top) if abs(s) > 0.5 or shaft(y, ft, top) in ("smooth_quartz", "slf:dentil_moulding") else "slf:city_wall_bricks") for y in range(lo, top + 1)]
            elif abs(s) < 2.6: [c.set(x, y, z, "smooth_quartz") for y in range(lo, ft + 3)]; [c.set(x, y, z, "smooth_quartz_slab[type=top]") for y in (top - 6, top)]
            else: c.set(x, top, z, "smooth_quartz_slab[type=top]"); c.set(x, top - 6, z, "smooth_quartz_slab[type=top]")
        elif far and abs(s) < 2.6: c.fill(x, lo, z, x, ft + 1, z, "smooth_quartz"); [c.set(x, y, z, "smooth_quartz_slab[type=top]") for y in (top - 6, top)]
    c.shafts |= shafts


def columns(c, places):
    """The columns of the gate and the wall are round: a model for each shaft in place of its blocks."""
    for x, z in sorted(places):
        y = FRONT - 8
        while y < TOP + 60:
            n = 0
            while c.get(x, y + n, z) == "quartz_pillar[axis=y]": n += 1
            if n > 1: c.fill(x, y, z, x, y + n - 1, z, "air"); c.props.append((x + 0.5, y + n / 2, z + 0.5, f'{{Tags:["slf.world_part"],view_range:4f,item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:town/column"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1f,{n}f,1f]}}}}', "item_display"))
            y += n + 1


def around(p, x, z, q=9): i, k = p.ix(x, z); a = p.h[max(k - q, 0):k + q + 1, max(i - q, 0):i + q + 1]; return int(a.min())
def rim(x, z): return depth(*local(x, z)) < -2.6


def square_tower(p, x, z, r, top):
    """A square pier with white corners at a bend of the wall; one walks through it along the wall."""
    c = p.c; foot = around(p, x, z)
    for i in range(-6, 7):
        for k in range(-6, 7):
            e, m = max(abs(i), abs(k)), min(abs(i), abs(k))
            for y in range(foot - 8, top + 7):
                white = "smooth_quartz" if y == top + 5 else "slf:dentil_moulding" if y == top + 4 else bands(top).get(y) if y > foot + 3 else None; low = y < foot + 3
                if e == 6: c.set(x + i, y, z + k, "smooth_quartz_slab[type=top]") if y in (top - 6, top, top + 5) else None
                elif e == 5:
                    if m in (3, 4) and y <= top: c.set(x + i, y, z + k, shaft(y, foot, top)); c.shafts.add((x + i, z + k))
                    elif white or low: c.set(x + i, y, z + k, white or "smooth_quartz")
                elif y == top + 6: c.set(x + i, y, z + k, "smooth_quartz_slab[type=bottom]")
                elif e < 4 and top < y < top + 5 or e == 4 and top < y < top + 4 and m < 2: c.set(x + i, y, z + k, "diorite_wall" if y == top + 1 and rim(x + i, z + k) else "air")
                elif e == 4 and m == 0 and y in (top - 12, top - 11, top - 4, top - 3) and y > foot + 4: c.set(x + i, y, z + k, "light_blue_stained_glass_pane")
                else: c.set(x + i, y, z + k, "smooth_quartz" if white or low or y == top + 5 else "quartz_pillar[axis=y]" if m == 4 else "slf:city_wall_bricks")
    c.set(x, top + 4, z, "lantern[hanging=true]")


def round_tower(p, x, z, r, top, q=5, open_=True, foot=None):
    """A round tower with an orange cap. On the wall it has a round room, open to the walk; one that stands alone is closed, with small windows."""
    c = p.c; foot = around(p, x, z) if foot is None else foot; B_ = {y: w for y, w in bands(top).items() if y > foot + 3}
    for i in range(-q - 2, q + 3):
        for k in range(-q - 2, q + 3):
            e = math.hypot(i, k); X, Z = x + i, z + k
            if e < q + 0.4:
                edge = e > q - 0.7
                for y in range(foot - 8, top + 5):
                    if y <= top: s = "smooth_quartz" if edge and (y < foot + 3 or B_.get(y) == "smooth_quartz") else B_[y] if edge and y in B_ else B.pick(r, SANDY)
                    elif y == top + 4: s = "slf:dentil_moulding" if edge else "smooth_quartz"
                    elif not edge: s = "air" if open_ else "slf:city_wall_bricks"
                    elif not open_: s = "light_blue_stained_glass" if min(abs(i), abs(k)) == 0 and y < top + 3 else "slf:city_wall_bricks"
                    else: a = math.degrees(math.atan2(k, i)) % 45; s = "quartz_pillar[axis=y]" if abs(a - 22.5) < 7 else "diorite_wall" if y == top + 1 and rim(X, Z) else "air"
                    c.set(X, y, Z, s)
                if edge and min(abs(i), abs(k)) == 0:
                    for y in range(foot + 6, top - 9, 7): c.fill(X, y, Z, X, y + 1, Z, "light_blue_stained_glass_pane")
            elif e < q + 1.4:
                for y in (top, top - 6) if top - 6 > foot + 3 else (top,): c.set(X, y, Z, "smooth_quartz_slab[type=top]") if c.get(X, y, Z) == "air" else None
    for y in range(q + 3):
        w = (q + 1.4) * (1 - y / (q + 3))
        for i in range(-q - 2, q + 3):
            for k in range(-q - 2, q + 3):
                if math.hypot(i, k) <= w: c.set(x + i, top + 5 + y, z + k, "waxed_exposed_cut_copper")
    c.set(x, top + 8 + q, z, "lightning_rod[facing=up,powered=false,waterlogged=false]"); c.set(x, top + 3, z, "lantern[hanging=true]") if open_ else None


def old_wall(p, r):
    """What is left of an older wall, inside the city: grey-white, with arches where streets run through it."""
    c = p.c; P = _packed(); k, i = np.nonzero(tables()["old"] < 1.6); top = 116; free = ~tables()["lot"] & ~tables()["lawn"]
    for v, u in zip(k + V0, i + U0):
        x, z = at(u, v); g = int(level(u, v)); a, b = v - V0, u - U0; way = any(free[a + s * dv - (du != 0):a + s * dv + 1 + (du != 0), b + s * du - (dv != 0):b + s * du + 1 + (dv != 0)].all() and free[a - s * dv, b - s * du] for du, dv in ((5, 0), (0, 5)) for s in (1,))
        for y in range(g + (6 if way else -3), top + 1): c.set(x, y, z, "smooth_quartz" if y == top or way and y == g + 6 else B.pick(r, PALE))
        c.set(x, top + 1, z, "diorite_wall" if (u + v) % 4 else "smooth_quartz")
    for u, v in ((177.7, 36.3), (169, 9), (169, -16.7)): x, z = at(u, v); round_tower(p, x, z, r, 119, 4, False, int(level(u, v)))
    x, z = at(209, 18.7); turret(p, x, z, int(level(209, 18.7)), 20, r, 3)


def turret(p, x, z, g, high, r, q=2):
    """A small square white tower with a low pointed roof, as many stand among the roofs."""
    c = p.c; top = g + high; roof = r.choice(("waxed_exposed_cut_copper", "waxed_exposed_cut_copper", "waxed_cut_copper"))
    for i in range(-q - 1, q + 2):
        for k in range(-q - 1, q + 2):
            e, m = max(abs(i), abs(k)), min(abs(i), abs(k))
            if e == q + 1: [c.set(x + i, y, z + k, "smooth_quartz_slab[type=top]") for y in (top, top - 6)]; continue
            for y in range(g - 2, top + 1): c.set(x + i, y, z + k, "smooth_quartz" if y in (top, top - 6) or m == q else "slf:dentil_moulding" if y == top - 1 else f"slf:white_window_{'low' if y % 5 == 1 else 'high'}" if m == 0 and e == q and y % 5 in (1, 2) and y > g + 3 else "slf:white_town_bricks" if e == q else "smooth_quartz")
    for y in range(q + 3):
        w = (q + 1.2) * (1 - y / (q + 3))
        for i in range(-q - 1, q + 2):
            for k in range(-q - 1, q + 2):
                if max(abs(i), abs(k)) <= w: c.set(x + i, top + 1 + y, z + k, roof)
    c.fill(x, top + q + 4, z, x, top + q + 6, z, "iron_bars")


def arch(x, y, w, high): return y < high - w and abs(x) <= w or y >= high - w and math.hypot(x, y - (high - w) + 0.5) <= w + 0.35


def great_gate(c, r):
    """One tall round arch in white stone between two piers with paired columns on three floors; the spiked portcullis hangs in it; broad steps lead up from the marsh road."""
    f = Frame(c, GX, LEVELS[0] + 1, GZ, 3); w, high = 4, 15; n = LEVELS[0] - FRONT; Q, D = "smooth_quartz", "slf:dentil_moulding"
    f.fill(-13, 0, 6, 13, 34, 18, "air"); f.fill(-13, -n, 9, 13, -1, 10, "air")
    def ring(x, y, a, b): return arch(x, y, b, 11 + b) and not arch(x, y, a, 11 + a) and y >= 0
    for x in range(-11, 12):                                   # the house itself
        for z in range(-5, 7):
            if z == 6 and not 6 <= abs(x) <= 10: continue
            for y in range(-14, 28):
                way = arch(x, y, w, high) and y >= 0; f.set(x, y, z, "air" if way else "slf:pale_paving" if y == -1 and abs(x) <= w else "tuff_bricks" if abs(x) <= w + 1 and z < 4 and 0 <= y < high + 1 else Q if y == 27 or y > 16 and abs(x) < 6 and z > 3 else "slf:city_wall_bricks")
    def cornice(y, x0, x1, z):                                 # a moulding that steps out: teeth, a rounded edge and a slab
        for x in range(x0, x1 + 1): f.set(x, y, z, D); f.set(x, y + 1, z, Q); f.set(x, y + 1, z + 1, "smooth_quartz_stairs[facing=north,half=top]"); f.set(x, y + 2, z + 1, "smooth_quartz_slab[type=bottom]")
    for s in (-1, 1):
        a, b = sorted((s * 6, s * 10)); lo, hi = sorted((s * 5, s * 11)); mid = s * 8
        f.fill(lo, -14, 6, hi, -9, 8, Q); f.fill(a, -8, 7, b, -8, 7, Q); [f.set(x, -8, 8, "smooth_quartz_slab[type=bottom]") for x in range(lo, hi + 1)]
        for base, top in ((-7, 6), (12, 16), (23, 24)):        # three floors of columns: foot, shaft, head
            for x in (s * 6, s * 10): f.set(x, base, 7, Q); f.fill(x, base + 1, 7, x, top - 1, 7, "quartz_pillar[axis=y]"); f.set(x, top, 7, "slf:carved_capital")
        for y in (7, 17, 25): f.fill(a, y, 7, b, y, 7, Q); f.set(mid, y, 7, "slf:carved_frieze"); f.fill(a, y, 6, b, y, 6, Q)
        for y in (8, 18, 26):
            cornice(y, a, b, 7)
            for x, way in ((lo, "east"), (hi, "west")):        # its returns round the sides
                for z in (6, 7): f.set(x, y, z, D) if z == 6 and abs(x) == 11 else None; f.set(x, y + 1, z, f"smooth_quartz_stairs[facing={way},half=top]"); f.set(x, y + 2, z, "smooth_quartz_slab[type=bottom]")
        for y in (10, 11, 20, 21, 22): f.fill(a, y, 7, b, y, 7, Q)
        for y in (-5, -2, 3, 13): f.fill(mid, y, 6, mid, y + 1, 6, "light_blue_stained_glass_pane"); f.set(mid, y - 1, 6, "polished_andesite"); f.set(mid, y + 2, 6, "polished_andesite")
        for z in range(-5, 6):                                 # the sides
            for y, what in ((8, D), (9, Q), (18, D), (19, Q), (26, D)): f.set(s * 11, y, z, what)
        f.set(s * 5, 9, 6, D); f.set(s * 5, 10, 6, Q)
        for y in range(0, 9): f.set(s * 5, y, 5, Q if y in (0, 1, 8) else "quartz_pillar[axis=y]")
    for x in range(-5, 6):                                     # round the arch
        for y in range(9, 17):
            if ring(x, y, w, w + 1.25): f.set(x, y, 5, Q); f.set(x, y, 6, Q) if y > 10 else None
            elif not arch(x, y, w, high): f.set(x, y, 5, "chiseled_quartz_block" if y < 16 else Q)
        for y in range(8, high + 1):                           # its inner edge, rounded off
            for z in (-5,):                                    # (in front a model does it: gate_ring)
                if arch(x, y, w, high) and not arch(x, y + 1, w, high) and x and not arch(x + (1 if x > 0 else -1), y, w, high): f.set(x, y, z, f"smooth_quartz_stairs[facing={'east' if x > 0 else 'west'},half=top]")
        f.set(x, 17, 6, Q); f.set(x, 18, 5, "slf:carved_frieze" if x % 2 else "quartz_pillar[axis=y]"); f.set(x, 19, 5, "slf:carved_capital" if not x % 2 else Q); f.set(x, 18, 6, "smooth_quartz_slab[type=bottom]")
        f.set(x, 20, 6, D); f.set(x, 21, 6, Q); f.set(x, 21, 7, "smooth_quartz_stairs[facing=north,half=top]"); f.set(x, 22, 6, "smooth_quartz_slab[type=bottom]")
        for y in range(22, 27): f.set(x, y, 5, "air" if abs(x) < 5 and 22 < y < 26 else Q); f.set(x, y, 4, Q if abs(x) < 5 and 22 < y < 26 else Q)
        f.set(x, 26, 6, D); f.set(x, 27, 6, Q); f.set(x, 27, 7, "smooth_quartz_stairs[facing=north,half=top]")
    columns(c, {f.at(x, 0, 7)[::2] for x in (-10, -6, 6, 10)}); prop(f, 0, 10.5, 7, "gate_ring", 4.0)
    f.set(0, 14, 7, "smooth_quartz_stairs[facing=north,half=top]"); f.fill(0, 15, 7, 0, 16, 7, "chiseled_quartz_block"); f.set(0, 17, 7, "smooth_quartz_slab[type=bottom]")       # the keystone
    for x in range(-11, 12):
        for z in range(-5, 8): f.set(x, 28, z, "smooth_quartz_slab[type=bottom]") if f.get(x, 27, z) != "air" else None
    for x in range(-w, w + 1):                                 # the portcullis, drawn up
        for y in range(11, high + 1):
            if arch(x, y, w, high): f.set(x, y, 3, "polished_blackstone_bricks" if y % 2 else "iron_bars")
        f.set(x, 10, 3, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    for s in (-1, 1): f.set(s * 5, 4, 6, "wall_torch[facing=south]")
    f.fill(-6, -14, 6, 6, -2, 6, "polished_diorite"); f.fill(-5, -1, 6, 5, -1, 6, "polished_diorite")
    for i in range(n):                                         # the steps outside, between smooth cheeks
        for x in range(-6, 7): f.fill(x, -n - 3, 7 + i, x, -2 - i, 7 + i, "polished_diorite" if abs(x) < 6 else Q); f.set(x, -1 - i, 7 + i, "smooth_quartz_stairs[facing=north]" if abs(x) < 6 else Q); f.set(x, -i, 7 + i, "smooth_quartz_stairs[facing=north]") if abs(x) == 6 and (i or x) and i > 0 else None
    for x in (-6, 6): f.fill(x, -n - 3, 7 + n, x, 1 - n, 7 + n, Q); f.set(x, 2 - n, 7 + n, "lantern[hanging=false]")
    for s in (-1, 1): f.set(s * 4, 3, -6, "wall_torch[facing=north]") if s else None
    walk_stairs(c)


def walk_stairs(c):
    """Stairs up to the wall's walk, along the inside of the wall south of the gate."""
    line = _uv(PLAN["walls"][1]["at"])[1:3]; (a, b), (e, f) = line; n = math.dist(*line); high = TOP - LOWER_TIER
    for u in range(-22, 12):
        for v in range(16, 62):
            t = ((u - a) * (e - a) + (v - b) * (f - b)) / n; d = abs((u - a) * (f - b) - (v - b) * (e - a)) / n; h = min(high, math.floor(t) - 2)
            if not (2.6 <= d < 4.9 and depth(u, v) > 0) or h < 1 or h > high or t > 2 + high + 3: continue
            x, z = at(u, v); y = LOWER_TIER + h; c.fill(x, LOWER_TIER, z, x, y, z, "smooth_sandstone"); c.fill(x, y + 1, z, x, y + 4, z, "air")
            if h < high: c.set(x, y, z, "sandstone_stairs[facing=south]")
            elif d < 3.4: X, Z = at(u - 1, v); c.fill(X, y + 1, Z, X, y + 3, Z, "air")


def small_gate(f, w, high, r, wide, deep, tall, table, shut=False, words=None):
    """An arch in a block of masonry, `wide` to each side; +z is where people come from."""
    for x in range(-wide, wide + 1):
        for z in range(-deep, deep + 1):
            for y in range(-6, tall + 1):
                way = 0 <= y and arch(x, y, w, high); ring = not way and y >= 0 and arch(x, y, w + 1.4, high + 1.5)
                if way: f.set(x, y, z, "air" if not shut or z > 0 else "black_concrete" if z < -1 else "polished_blackstone_bricks" if z == -1 else "iron_bars")
                else: f.set(x, y, z, "smooth_quartz" if ring and abs(z) == deep or y in (tall, tall - 3) else "slf:pale_paving" if y == -1 else B.pick(r, table))
    for x in range(-wide - 1, wide + 2):
        for z in (deep + 1, -deep - 1): f.set(x, tall, z, "quartz_slab[type=top]")
    for s in (-1, 1): f.fill(s * (wide - 1), 0, deep + 1, s * (wide - 1), tall - 1, deep + 1, "quartz_pillar[axis=y]"); f.set(s * (wide - 1), 0, deep + 1, "smooth_quartz"); f.set(s * (wide - 1), tall - 3, deep + 1, "smooth_quartz"); f.set(s * (w + 2), 3, deep + 1, "wall_torch[facing=south]")
    if table is castle.CLEAN:                                  # the white gates: teeth under the edge, a balustrade on top
        for x in range(-wide, wide + 1):
            for z in range(-deep, deep + 1):
                if abs(x) == wide or abs(z) == deep: f.set(x, tall - 1, z, "slf:dentil_moulding"); f.set(x, tall + 1, z, "diorite_wall" if x % 5 or abs(z) < deep else "smooth_quartz")
    if words: f.set(0, high + 2, deep + 1, "dark_oak_wall_sign[facing=south]", ["", *words] if len(words) < 4 else [*words])
    if shut: f.set(w + 2, 1, deep + 1, "dark_oak_wall_sign[facing=south]", ["", "The gate is", "shut for now.", ""])


def _xz(u, v, y): x, z = at(u, v); return x, y, z


def hill(p, r):
    """The castle stands on a hill of its own, held by a high cream wall with white pillars; one flight of steps leads up from the Upper Tier."""
    c = p.c; h = tables()["hill"]; k, i = np.nonzero((h > 0) & (h < 1.7))
    for v, u in zip(k + V0, i + U0):
        x, z = at(u, v); outer = h[v - V0, u - U0] < 0.9; low = around(p, x, z, 3); t = (v if abs(u - CASTLE[0][0]) < 3 or abs(u - CASTLE[1][0]) < 3 else u) % 11
        for y in range(low - 3, TOP_TIER + 1): c.set(x, y, z, "smooth_quartz" if y < low + 3 or y >= TOP_TIER - 1 or t in (0, 10) else "slf:dentil_moulding" if y == TOP_TIER - 2 else "slf:cream_plaster")
        if outer: c.set(x, TOP_TIER + 1, z, "smooth_quartz" if t == 0 else "diorite_wall")
    steps(c, r, STAIR[0], STAIR[1], 2, UPPER_TIER, TOP_TIER, WHITE)
    for v in (-3, 3): a, b = at(STAIR[0], STAIR[1] + v); c.fill(a, TOP_TIER + 1, b, a + 4, TOP_TIER + 4, b, "slf:cream_plaster"); c.fill(a, TOP_TIER + 5, b, a + 4, TOP_TIER + 5, b, "smooth_quartz")          # (so that nobody climbs from the steps onto the hill's edge)


def steps(c, r, u, v0, w, low, high, table):
    """A straight flight up to the west; `u`: the head of it, level with `high`, the landing behind it four blocks deep."""
    n = high - low
    for v in range(v0 - w - 1, v0 + w + 2):
        side = abs(v - v0) > w
        for k in range(0, 5): x, z = at(u - k, v); put(c, x, low - 1, high - 1, z, r, table); c.set(x, high, z, "slf:pale_paving"); c.fill(x, high + 1, z, x, high + 5, z, "air"); c.set(x, high + 1, z, "diorite_wall") if side and k else None
        for i in range(n):
            x, z = at(u - 5 - i, v); y = high - i; put(c, x, low - 1, y - 1, z, r, table); c.fill(x, y + 1, z, x, high + 6, z, "air")
            if side: c.set(x, y, z, "polished_diorite"); c.set(x, y + 1, z, "diorite_wall") if i % 6 else (c.set(x, y + 1, z, "smooth_quartz"), c.set(x, y + 2, z, "lantern[hanging=false]"))
            else: c.set(x, y, z, "quartz_stairs[facing=west]")


class Plot(Frame):
    """Draws a house without touching its neighbours, which stand wall to wall with it."""
    def __init__(self, canvas, x, y, z, turn=0, me=0): super().__init__(canvas, x, y, z, turn); self.me = me
    def mine(self, x, z): return _packed().own[z - GZ - V0, GX - x - U0] in (0, self.me)
    def set(self, x, y, z, s, text=None):
        a, b, c = self.at(x, y, z)
        if self.mine(a, c): self.c.set(a, b, c, self.turned(s), text)
    def fill(self, x0, y0, z0, x1, y1, z1, s):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                a, b, c = self.at(x, y0, z)
                if self.mine(a, c): self.c.fill(a, b, c, a, self.at(x, y1, z)[1], c, self.turned(s))
    def sub(self, x, y, z, turn=0): return Plot(self.c, *self.at(x, y, z), self.k + turn, self.me)


def build(p):
    c = p.c; r = random.Random(33); c.shafts = set(); P = _packed(); y = tables()["y"]
    for w in PLAN["walls"]: town_wall(p, r, _uv(w["at"]), w["up"], w["name"] == "inner wall")
    for x, z, kind, half, up in PLAN["towers"]: a, b = at(-x, z); square_tower(p, a, b, r, TOP + up) if kind == "square" else round_tower(p, a, b, r, TOP + up, half)
    hill(p, r); old_wall(p, r)
    for x, z in PLAN["alone"]: a, b = at(-x, z); g = int(level(-x, z)); round_tower(p, a, b, r, g + 19, 4, False, g)
    for u, v, high in P.kept: turret(p, *at(u, v), int(level(u, v)), high, r)
    up = np.zeros(y.shape, bool)
    for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)): up |= (np.roll(y, s, a) == y + 1) & np.roll(P.street, s, a)
    for k, i in zip(*np.nonzero(up & P.street)): x, z = at(i + U0, k + V0); c.set(x, int(y[k, i]) + 1, z, KERB) if c.get(x, int(y[k, i]) + 1, z) == "air" else None          # half a step wherever the street climbs
    for i, q in enumerate(plots()): u, v, way, w, d, n, look, more, name = q; B.cottage(Plot(c, *_xz(u, v, floor(q) + 1), TURN[way], i + 1), w, d, n, look, seed=i + 900, **more)
    great_gate(c, r); columns(c, c.shafts); castle.castle(c, r)
    u, v = UPPER; steps(c, r, u - 3, v, 3, int(level(u - 22, v)), UPPER_TIER, WHITE); small_gate(Frame(c, *_xz(u, v, UPPER_TIER + 1), 3), 3, 8, r, 8, 3, 13, castle.CLEAN, words=("UPPER TIER", f"level {PASS}", "and above")); p.marks["upper"] = (*_xz(u, v, UPPER_TIER + 1), 90)
    for name, (u, v, way, words) in GATES.items(): small_gate(Frame(c, *_xz(u, v, int(level(u, v)) + 1 if name != "grotto" else LOWER_TIER + 1), TURN[way]), *((3, 7, r, 6, 3, 11, PALE) if way == "e" else (4, 9, r, 8, 3, TOP + 5 - LOWER_TIER, SANDY)), name != "grotto", words)
    small_gate(Frame(c, *_xz(*WEST, UPPER_TIER + 1), 3), 3, 9, r, 8, 3, 21, SANDY, True, GATES["lake"][3])
    for i, (u, v, way, colour, goods, sign) in enumerate(_busy()[1]): B.stall(Frame(c, *_xz(u, v, int(level(u, v)) + 1), TURN[way]), colour, goods, i + 80, sign)
    q = next(q for q in plots() if q[-1] == "serpent"); f = Plot(c, *_xz(q[0], q[1], floor(q) + 1), TURN[q[2]], plots().index(q) + 1)       # the Serpent's Apple: its sign glows green and pink
    for x, y, s in ((2, 5, "verdant_froglight[axis=y]"), (3, 6, "verdant_froglight[axis=y]"), (4, 5, "verdant_froglight[axis=y]"), (3, 5, "pearlescent_froglight[axis=y]"), (3, 4, "verdant_froglight[axis=y]")): f.set(x, y, 1, s)
    green(p, r); thicket(p, r); p.displays += c.props


def green(p, r):
    """Trees and bushes where grass is left between the houses and on the lawns."""
    c = p.c; done = []; t = tables(); k, i = np.nonzero((t["lawn"] | t["lot"] & (_packed().own == 0)) & (t["deep"] > 6)); order = list(range(len(k))); r.shuffle(order)
    for j in order:
        u, v = int(i[j]) + U0, int(k[j]) + V0; x, z = at(u, v); y = int(level(u, v)) + 1; w = 2; lawn = bool(t["lawn"][k[j], i[j]])
        if any(math.hypot(x - a, z - b) < (9 if lawn else 6) for a, b in done) or not c.get(x, y - 1, z).startswith("grass_block") or any(c.get(x + a, y + h, z + b) != "air" for a in range(-w, w + 1) for b in range(-w, w + 1) for h in (0, 3, 6)): continue
        done.append((x, z)); (T.pine if r.random() < 0.2 else lambda *q: T.broad(*q, 0, *(("birch_leaves", "birch_log") if r.random() < 0.3 else ())))(c, x, y, z, r)


def thicket(p, r):
    """Round, dense green on the ledges of the cliffs, spilling over their edges."""
    c, h, F = p.c, p.h, p.F["cliff"]
    for _ in range(9000):
        u, v = r.uniform(-40, 520), r.uniform(-310, 390); x, z = at(u, v); i, k = x - p.box[0], z - p.box[1]
        if not (6 < k < h.shape[0] - 6 and 6 < i < h.shape[1] - 6) or F[k, i] < 0.3 or float(depth(u, v)) > -15: continue
        a = h[k - 3:k + 4, i - 3:i + 4]
        if a.max() - a.min() > 16 or abs(int(h[k, i]) - int(a.max())) > 3: continue
        q = r.uniform(2.2, 4.2); T.blob(c, x, int(h[k, i]) + 1, z, q, q * 0.7, r.choice(("oak_leaves", "oak_leaves", "oak_leaves", "azalea_leaves", "jungle_leaves")), r.randrange(1 << 30))
