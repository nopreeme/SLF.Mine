"""Thirdrema, the big city: three tiers in a valley between two cliffs, a white castle on top (after the anime's view of it from the marsh side).

Positions are (u, v): u blocks in from the front wall (to the west, uphill), v to the south of the main street. The terraces are arcs round the castle,
so what counts for a height is q = u - bow(v). Terraces 1 to 3 are the Lower Tier, 4 and 5 the Upper Tier, the last one belongs to the castle."""
from __future__ import annotations
import math, random

import numpy as np

from . import castle, houses as B, trees as T
from .canvas import Frame
from .land import line_distance, noise, place, rnd, smooth
from .townhouse import prop

GX, GZ = place("thirdrema")[0] + 133, place("thirdrema")[1] + 2                                         # the great gate, where the marsh road arrives; the owner's spot for the city (plan.json) is in the middle of it
MID = (GX - 165, GZ)
EDGES = (58, 112, 166, 216, 262)                               # where a terrace ends and the next begins (q)
LEVELS = (94, 100, 106, 118, 126, 142)                          # the ground of each terrace; before the wall it is 84
FRONT, TOP, END = 84, 114, 345                                 # the ground before the wall; the wall's walk; where the city ends at the back
HALF = ((0, 24, 62, 150, 180, 262, 345), (62, 112, 142, 142, 124, 84, 64))      # half the width of the city at each u
WALL = [(152, -142), (62, -142), (24, -112), (0, -62), (0, 62), (24, 112), (62, 142), (152, 142)]
BOX = (GX - 540, GZ - 411, GX + 35, GZ + 420)                               # all the land the city shapes, cliffs included
HOMES = (GX - 380, GZ - 171, GX + 35, GZ + 180); HEART = (MID[0], 107, MID[1])                                      # where people are; the middle of the banner
LANES = (-64, 64)                                              # the side stairs of the Lower Tier
STREETS = [(e + 2, e + 9.8) for e in (0, *EDGES[:4])] + [(e + 30.8, e + 39.6) for e in (0, *EDGES[:4])]          # streets along the terraces (q)
TURN = {"s": 0, "w": 1, "n": 2, "e": 3}
GATES = {"iron": (89, 142, "n", ("To the", "Iron Ruin of", "the Divinity")), "grotto": (171, -129, "s", ("To the", "Prismatic", "Forest Grotto")), "lake": (169, -64, "e", ("To the", "Deathcrater Lake", "of Fortunes"))}       # the three ways on, shut for now: each on the side its road leaves by on the owner's map (tools/world_map.json): north, west, south
PASS = 30                                                      # the level from which the guards let someone into the Upper Tier

SANDY = (("slf:city_wall_bricks", 1),); PALE = (("slf:pale_paving", 80), ("calcite", 8), ("polished_diorite", 12)); WHITE = (("slf:white_town_bricks", 86), ("quartz_bricks", 14))
MAIN = (("slf:pale_paving", 1),); SETTS = (("slf:street_bricks", 1),); KERB = (("smooth_stone", 1),)
LOWER = ("t_cream", "t_red", "t_grey", "t_red", "t_sage", "t_rose", "t_ochre", "t_ochre", "t_sage", "t_maroon", "t_blue"); UPPER = ("t_white", "t_white", "t_teal", "t_teal", "t_gold", "t_whiteblue", "t_cream", "t_silver", "t_blush")


def bow(v): return 14 * (np.asarray(v, float) / 130) ** 2
def half(u): return np.interp(u, *HALF)
def level(q): return np.array(LEVELS)[np.searchsorted(EDGES, np.asarray(q, float), side="right")]
def at(u, v): return GX - int(round(u)), GZ + int(round(v))
def local(x, z): return GX - np.asarray(x), np.asarray(z) - GZ
def depth(u, v):
    """How far inside the city (negative: outside), roughly."""
    u, v = np.asarray(u, float), np.abs(np.asarray(v, float)); front = np.where(v < 62, u, (u - np.interp(v, (62, 112, 142), (0, 24, 62))) * 0.85); return np.minimum.reduce([front, half(np.maximum(u, 0)) - v, END - u])


# ---- which house stands where: (q of the door, v, way, width, depth, floors, look, more, name)
KNOWN = [(12, -8, "s", 7, 9, 3, "t_arch", dict(gable_front=False, chimney=False), "arch house"), (24, -8, "s", 15, 9, 3, "t_tan", dict(rooms="bar", sign=["TAVERN"], gable_front=False), "tavern"),          # the main street of the anime: on the right
         (42, -8, "s", 7, 9, 3, "t_awning", dict(rooms="shop", sign=["SWEETS"], gable_front=True, chimney=False), "sweets"), (50, -8, "s", 7, 9, 3, "t_gable", dict(gable_front=True, chimney=False), "tan gable"), (84, -8, "s", 11, 9, 3, "t_sage", dict(rooms="shop", sign=["TAILOR"], gable_front=False), "tailor"),
         (14, 8, "n", 11, 9, 3, "t_cream", dict(gable_front=False), "timber 1"), (26, 8, "n", 11, 9, 3, "t_dark", dict(gable_front=False), "timber 2"), (45, 8, "n", 13, 9, 4, "t_grey", dict(gable_front=False), "tall grey"), (84, 8, "n", 11, 9, 3, "t_red", dict(gable_front=False), "braces"),          # and on the left
         (9.6, 25, "e", 15, 11, 3, "t_red", dict(rooms="inn", sign=["INN"], gable_front=False), "inn"), (9.6, -23, "e", 11, 9, 2, "t_ochre", dict(rooms="shop", sign=["MAPS"]), "maps"), (9.6, 42, "e", 9, 9, 2, "t_cream", dict(rooms="alchemist", sign=["PHARMACISTS'", "GUILD"]), "pharmacy"),
         (9.6, -36, "e", 11, 9, 2, "t_stone", dict(rooms="guard", sign=["GUARD"], gable_front=False), "guard"), (31, 87, "w", 13, 11, 2, "t_stone", dict(rooms="bar", sign=["The Serpent's", "Apple"], gable_front=False), "serpent"),
         (68, 14, "e", 11, 9, 3, "t_blue", dict(rooms="weapons", sign=["WEAPONS"]), "weapons"), (68, -14, "e", 11, 9, 3, "t_red", dict(rooms="armour", sign=["ARMOUR"]), "armour"), (68, 27, "e", 9, 9, 2, "t_cream", dict(rooms="florist", sign=["FLORIST"]), "florist"),
         (93.5, -121, "s", 11, 9, 3, "t_cream", dict(gable_front=False, chimney=False), "end house"), (122, 15, "e", 13, 11, 3, "t_cream", dict(rooms="hall", sign=["ADVENTURERS'", "HALL"], gable_front=False), "hall"), (122, -14, "e", 11, 9, 2, "t_ochre", dict(rooms="bar", sign=["CAFE"]), "cafe"),
         (176, 20, "e", 13, 11, 4, "t_white", dict(rooms="inn", sign=["GRAND INN"], gable_front=False), "grand"), (176, -20, "e", 11, 9, 3, "t_whiteblue", dict(rooms="shop", sign=["JEWELLER"]), "jeweller")]


def lot(q, v, way, w, d): u = round(q + float(bow(v))); h = w // 2; return (u, v - h, u + d - 1, v + h) if way == "e" else (u - d + 1, v - h, u, v + h) if way == "w" else (u - h, v, u + h, v + d - 1) if way == "n" else (u - h, v - d + 1, u + h, v)          # the ground a house covers: (u0, v0, u1, v1)


def plots():
    """Every house that has room: the known ones first, then rows of three to a terrace, wall to wall with an alley now and then."""
    if plots.done: return plots.done
    r = random.Random(31); out = []; lots = []
    def fits(a, edges, slack=1.2):
        us, vs = (a[0], a[2]), (a[1], a[3]); q = [u - float(bow(v)) for u in us for v in vs]; lo, hi = edges
        if min(q) < lo + 5.6 or max(q) > hi - 2.6 or min(float(depth(u, v)) for u in us for v in vs) < 5.4: return False
        if any(a[1] - 1 <= s + 3 and a[3] + 1 >= s - 3 for s in LANES) and hi <= EDGES[2]: return False
        if a[1] - 1 <= 6 and a[3] + 1 >= -6: return False
        return all(a[0] > b[2] + 1 or b[0] > a[2] + 1 or a[1] > b[3] + 1 or b[1] > a[3] + 1 for b in lots)
    for q, v, way, w, d, n, look, more, name in KNOWN:
        k = int(np.searchsorted(EDGES, q)); a = lot(q, v, way, w, d); assert fits(a, ((0, *EDGES)[k], EDGES[k])), f"no room for {name}"; lots.append(a); out.append((round(q + float(bow(v))), v, way, w, d, n, look, more, name))
    for k, (e, f) in enumerate(zip((0, *EDGES), EDGES)):
        up = k > 2
        for row, (q, way) in enumerate(((e + 9.6, "e"), (e + 31, "w"), (e + 39.4, "e"))):
            for side in (-1, 1):
                v = 7 if row or k else 20; run = 0
                while v < 140:
                    w = r.choice((7, 9, 9, 11) if not up else (9, 11, 11)); d = r.choice((9, 9, 11) if row < 2 else (9,)); c = side * (v + w // 2); a = lot(q, c, way, w, d)
                    if not fits(a, (e, f)): v += 1; continue
                    n = r.choice((2, 2, 3, 3) if not up else (3, 3, 4)); lots.append(a); out.append((round(q + float(bow(c))), c, way, w, d, n, r.choice(UPPER if up else LOWER), dict(gable_front=r.random() < 0.22, chimney=r.random() < 0.6), f"{k}/{row}/{c}")); run += 1; v += w + (1 if run % 4 else 4)
    plots.done = out; return out
plots.done = None


# who stands about: (npc, q, v, looks)
FOLK = [("thirdrema_guard", -19, -9, "e"), ("thirdrema_guard", -19, 9, "e"), ("thirdrema_guard", 12, -4, "e"), ("thirdrema_guard", 163.4, -7, "e"), ("thirdrema_guard", 163.4, 7, "e"), ("thirdrema_guard", 258, -7, "e"), ("thirdrema_guard", 258, 7, "e"), ("thirdrema_guard", 180, 3, "w"),
        ("merchant", 33, -13, "w"), ("merchant", 33, 13, "w"), ("merchant", 55, -11, "s"), ("merchant", 55, 11, "n"), ("merchant", 65, 40, "e"), ("merchant", 65, -40, "e"), ("townsman", 5, 30, "n"), ("townswoman", 6, -30, "s"), ("adventurer", 17, 2, "e"), ("adventurer", 18, -3, "s"), ("adventurer", 35, 40, "n"),
        ("child", 35, -26, "w"), ("child", 36, -24, "e"), ("townswoman", 34, -60, "s"), ("adventurer", 35, 84, "s"), ("townsman", 63, 20, "s"), ("townswoman", 62, -20, "n"), ("adventurer", 62, 5, "e"), ("townsman", 93, 30, "n"), ("townswoman", 94, -34, "s"), ("child", 92, 52, "w"), ("townsman", 93, -80, "s"),
        ("adventurer", 117, 12, "w"), ("adventurer", 116, -9, "s"), ("townswoman", 117, 50, "n"), ("townsman", 147, -30, "n"), ("adventurer", 147, 100, "s"), ("adventurer", 147, -100, "n"), ("townswoman", 171, 30, "n"), ("adventurer", 171, -34, "s"), ("adventurer", 200, 14, "w"), ("townsman", 221, -20, "s"), ("adventurer", 221, 24, "n")]
INDOORS = {"tavern": [("merchant", 1, -6, "s")], "sweets": [("townswoman", 1, -6, "s")], "tailor": [("merchant", 1, -6, "s")], "inn": [("townswoman", 4, -7, "s")], "maps": [("merchant", 1, -6, "s")], "serpent": [("merchant", 1, -8, "s"), ("adventurer", -1, -4, "s")], "pharmacy": [("townswoman", 1, -6, "s")], "guard": [("thirdrema_guard", 2, -2, "s")], "jeweller": [("merchant", 1, -6, "s")]}


def ground_at(q): return FRONT if q < -8.5 else int(LEVELS[0]) if q < 0 else int(level(q))


def people(p=None):
    P = []
    for who, q, v, w in FOLK: x, z = at(q + (float(bow(v)) if q > 0 else 0), v); P.append((who, x, ground_at(q) + 1, z, w))
    for u, v, way, *_, name in plots():
        for who, a, b, look in INDOORS.get(name, ()):
            x, z = at(u, v); f = Frame(None, x, int(level(u - float(bow(v)))) + 1, z, TURN[way]); P.append((who, *f.at(a, 0, b), "swne"[("swne".index(look) + TURN[way]) % 4]))
    return P


# ---- the land
def shape(p):
    x, z, h, F = p.gx, p.gz, p.F["height"], p.F; u, v = local(x, z); near = (x > BOX[0]) & (x < BOX[2]) & (z > BOX[1]) & (z < BOX[3]); d = depth(u, v); q = u - bow(v); inside = d > 0; n = noise(x, z, 64, 301, 3); f = noise(x, z, 17, 302, 2)
    os = np.where(u > END, np.hypot(np.maximum(np.abs(v) - 64, 0), u - END), np.abs(v) - half(np.maximum(u, 0)))                       # how far up the cliff, beside the city and behind it
    slab = np.floor((u + 5 * noise(x, z, 30, 312)) / 10); bump = np.maximum(half(np.maximum(slab * 10 - 5, 0)), half(np.maximum(slab * 10 + 15, 0))) + 3.5 * rnd(slab.astype(int), (v > 0).astype(int), 313); bump = np.minimum(bump, half(np.maximum(u, 0)) + 7); true = os; os = np.where(u > END, os, np.where(u > 150, np.abs(v) - bump, os)); pocket = (true > 0) & (os <= 0)          # the rock stands in slabs ten blocks wide, not in a fine zigzag along the city
    foot = np.interp(q, (0, 60, 115, 170, 220, 265, 345, 420), (84, 94, 102, 112, 122, 138, 142, 154)); ridge = 204 + 26 * n + 14 * np.abs(f) - 44 * np.exp(-(v / 60) ** 2)
    foot = np.maximum(foot, level(q)); ditch = (true < 7) & (u < 149)                                   # sheer at the foot; a gap between the wall and the cliff, so that nobody walks from one onto the other
    up = np.maximum(ridge, foot + 26) - foot; rise = 0.24 + 0.14 * smooth((os + 2 * f) / 7) + 0.62 * np.clip((os - 5 + 7 * f) / 62, 0, 1) ** 0.8; step = 25.0; warp = 0.55 * noise(x, z, 46, 311, 2) + 0.12 * f; t = up * rise / step + warp; k = np.floor(t); cliff = foot + np.maximum((k + smooth((t - k - 0.7) / 0.3) - warp) * step, 0.22 * up)          # sheer faces, with ledges between them
    ramp = np.where(v < 0, smooth((u - 6 + 26 * n) / 62), smooth((u - 128 + 12 * n + 22 * n * smooth((os - 20) / 30)) / 46)) * (1 - smooth((os - 105 + 18 * n) / 125)) * (1 - smooth((u - 395 + 20 * n) / 130)) * (os > 0) * ~ditch
    apron = smooth((34 + d) / 26); base = h * (1 - apron) + FRONT * apron; south = smooth((26 - np.hypot(u - GATES["iron"][0], v - 156)) / 12); base = np.where(v > 0, base * (1 - south) + LEVELS[1] * south, base); out = base + np.maximum(cliff - base, 0) * ramp
    out = np.where(pocket, level(q), out); s = near & ~inside & (d > -230); edge = smooth(np.minimum.reduce([x - BOX[0], BOX[2] - x, z - BOX[1], BOX[3] - z]) / 14.0); h[s] = (h * (1 - edge) + out * edge)[s]; h[inside & near] = level(q)[inside & near]
    F["mountain"][s | inside & near] = 0; F["forest"][inside & near] = -50; high = s & (ramp > 0.12); F["forest"][high] = np.maximum(F["forest"][high], (70 + 50 * n)[high]); F["cliff"] = np.where(near, ramp, 0)


TAN, GREY = "waxed_exposed_copper", "waxed_weathered_copper"            # (their looks: tools/gen_town.py)


def ground(p):
    c, h = p.c, p.h; low = np.minimum.reduce([np.roll(h, s, a) for s in (-1, 1) for a in (0, 1)]); k, i = np.nonzero((p.F["cliff"] > 0) & (h - low > 1)); x, z = p.gx[k, i], p.gz[k, i]; tan, grey, moss, grass = (c.id(n) for n in (TAN, GREY, "moss_block", "grass_block[snowy=false]"))        # the cliffs: large faces of bare rock, tan to the north and grey to the south, moss hanging over their edges
    top, hang = h[k, i], 1 + np.rint(2.5 * (noise(x, z, 9, 308, 2) + 0.3)); side = -0.9 * np.tanh((z - GZ) / 120)
    for y in range(int(FRONT) - 4, int(h.max()) + 1):
        s = (y <= top) & (y >= low[k, i] - 1)
        if s.any(): X, Z = x[s], z[s]; v = noise(X + 0.8 * y, Z + 0.8 * y, 44, 306, 2) * 1.6 + side[s] * 0.7; c.a[y - c.LOW, k[s], i[s]] = np.where((y > top[s] - hang[s]) & (h[k, i] - low[k, i] < 9)[s], np.where(y == top[s], grass, moss), np.where(v > 0, tan, grey))
    p.free &= ~((p.F["cliff"] > 0) & (h - low > 3))
    s = np.s_[max(GZ - 150 - p.box[1], 0):GZ + 151 - p.box[1], max(GX - END - 4 - p.box[0], 0):GX + 14 - p.box[0]]; u, v = local(p.gx[s], p.gz[s]); q = u - bow(v); d = depth(u, v); lane = np.zeros(q.shape, bool); a = np.abs(v)
    for lo, hi in STREETS: lane |= (q > lo) & (q < hi + 0.4 * noise(u, v, 7, 303)) & (d > 4)
    for w in LANES: lane |= (np.abs(v - w) < 2.6) & (q > 3) & (q < EDGES[2]) & (d > 4)
    for U, V, way, *_ in [q for q in plots() if q[2] in "ew"]: k = 1 if way == "e" else -1; lane |= ((U - u) * k > 0) & ((U - u) * k < 4) & (np.abs(v - V) < 1.6)
    for U, V, way, _ in GATES.values(): lane |= (way != "e") & (np.abs(u - U) < 5) & (np.abs(v - V) < 13) & (d > 0)
    kerb = np.logical_or.reduce([((q > lo + 1) & (q < lo + 2) | (q > hi - 2) & (q < hi - 1)) for lo, hi in STREETS]) & (d > 4) & ~(np.abs(np.abs(v) - 64) < 2.6); p.paint(s, lane & (d > 0), SETTS, 304, 3); p.paint(s, kerb, KERB, 309, 3); p.paint(s, (d > 0) & ((a < 6.6) & (q < EDGES[4]) | (a < 17) & (q < 25) & (q > 2) | (q > 262)) | (a < 5) & (u > -20) & (u <= 0), MAIN, 305, 3); p.free &= ~((p.F["cliff"] > 0) & (depth(*local(p.gx, p.gz)) > -7))


def keep(p): p.free &= depth(*local(p.gx, p.gz)) < -5; u, v = local(p.gx, p.gz); p.free &= ~((np.abs(v) < 22) & (u > -34) & (u < 1))


def safe(p): u, v = local(p.gx, p.gz); return (depth(u, v) > -7) | (np.abs(v) < 16) & (u > -22) & (u < 1)


# ---- the walls
def put(c, x, y0, y1, z, r, table):
    for y in range(y0, y1 + 1): c.set(x, y, z, B.pick(r, table))


STRINGS = {105: "smooth_quartz", 107: "slf:dentil_moulding", 108: "smooth_quartz", TOP - 2: "slf:dentil_moulding", TOP - 1: "smooth_quartz", TOP: "smooth_quartz"}          # the white bands round the wall
def shaft(y): return "smooth_quartz" if y < FRONT + 4 or y in (106, 108, 109, TOP - 1, TOP) else "slf:carved_capital" if y in (105, TOP - 3) else "slf:dentil_moulding" if y in (107, TOP - 2) else "quartz_pillar[axis=y]"


def town_wall(c, r):
    """Small pale yellow bricks with white mouldings, and pairs of white columns every few steps, one pair above the other; no battlements."""
    X, Z = np.meshgrid(np.arange(GX - 156, GX + 9), np.arange(GZ - 150, GZ + 151)); u, v = local(X, Z); best = np.full(X.shape, 1e9); arc = np.zeros(X.shape); run = 0.0
    for a, b in zip(WALL, WALL[1:]):
        n = math.dist(a, b); t = np.clip(((u - a[0]) * (b[0] - a[0]) + (v - a[1]) * (b[1] - a[1])) / n ** 2, 0, 1); e = np.hypot(u - a[0] - t * (b[0] - a[0]), v - a[1] - t * (b[1] - a[1])); near = e < best; best[near] = e[near]; arc[near] = (run + t * n)[near]; run += n
    out = depth(u, v) < 0; shafts = set()
    for k, i in zip(*np.nonzero(best < 5.7)):
        x, z, d, far = int(X[k, i]), int(Z[k, i]), float(best[k, i]), bool(out[k, i]); s = float(arc[k, i]) % 22 - 11; pier = abs(s) < 1.6
        if d < 2.7:
            put(c, x, FRONT - 8, TOP - 1, z, r, SANDY); c.set(x, TOP, z, "smooth_sandstone")
            if far and d > 1.6: c.set(x, TOP + 1, z, "diorite_wall"); [c.set(x, y, z, "smooth_quartz") for y in (FRONT + 1, FRONT + 2, TOP)]
            elif not far and d > 1.7: c.set(x, TOP + 1, z, "sandstone_wall")
            if far and d > 1.7 and abs(abs(s) - 6.5) < 0.6: [c.set(x, y, z, "light_blue_stained_glass_pane") for y in (102, 103, 110, 111)]; [c.set(x, y, z, "polished_andesite") for y in (101, 104)]
        elif far and d < 3.7:
            for y, what in STRINGS.items(): c.set(x, y, z, what) if y != 105 else c.set(x, y, z, "quartz_slab[type=top]")
            for y in range(FRONT - 8, FRONT + 3): c.set(x, y, z, "smooth_quartz")
            if pier: put(c, x, FRONT + 3, TOP - 3, z, r, SANDY); [c.set(x, y, z, "smooth_quartz") for y in (FRONT + 3, 106, 108, 109)]; c.set(x, 107, z, "slf:dentil_moulding")
        elif far and d < 4.7:
            if pier:
                shafts.add((x, z)); [c.set(x, y, z, shaft(y) if abs(s) > 0.5 or shaft(y) in ("smooth_quartz", "slf:dentil_moulding") else "slf:city_wall_bricks") for y in range(FRONT - 8, TOP + 1)]
            elif abs(s) < 2.6: [c.set(x, y, z, "smooth_quartz") for y in range(FRONT - 8, FRONT + 3)]; [c.set(x, y, z, "smooth_quartz_slab[type=top]") for y in (108, TOP)]
            else: c.set(x, TOP, z, "smooth_quartz_slab[type=top]"); c.set(x, 108, z, "smooth_quartz_slab[type=top]")
        elif far and abs(s) < 2.6: c.fill(x, FRONT - 8, z, x, FRONT + 1, z, "smooth_quartz"); [c.set(x, y, z, "smooth_quartz_slab[type=top]") for y in (108, TOP)]
    for a in WALL[1:-1]: corner(c, *at(*a), r); x, z = at(*a); shafts |= {(x + i, z + k) for i in range(-5, 6) for k in range(-5, 6) if max(abs(i), abs(k)) == 5 and min(abs(i), abs(k)) in (3, 4)}; c.shafts = shafts


def columns(c, places):
    """The columns of the gate and the wall are round: a model for each shaft in place of its blocks."""
    for x, z in sorted(places):
        y = FRONT - 8
        while y < TOP + 40:
            n = 0
            while c.get(x, y + n, z) == "quartz_pillar[axis=y]": n += 1
            if n > 1: c.fill(x, y, z, x, y + n - 1, z, "air"); c.props.append((x + 0.5, y + n / 2, z + 0.5, f'{{Tags:["slf.world_part"],view_range:4f,item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:town/column"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1f,{n}f,1f]}}}}', "item_display"))
            y += n + 1


def corner(c, x, z, r):
    for i in range(-6, 7):
        for k in range(-6, 7):
            e, m = max(abs(i), abs(k)), min(abs(i), abs(k))
            for y in range(FRONT - 8, TOP + 7):
                white = "smooth_quartz" if y == TOP + 5 else "slf:dentil_moulding" if y == TOP + 4 else STRINGS.get(y); low = y < FRONT + 3
                if e == 6: c.set(x + i, y, z + k, "smooth_quartz_slab[type=top]") if y in (108, TOP, TOP + 5) else None
                elif e == 5:
                    if m in (3, 4) and y <= TOP: c.set(x + i, y, z + k, shaft(y))
                    elif white or low: c.set(x + i, y, z + k, white or "smooth_quartz")
                elif y == TOP + 6: c.set(x + i, y, z + k, "smooth_quartz_slab[type=bottom]")
                elif e < 4 and TOP < y < TOP + 5 or e == 4 and TOP < y < TOP + 4 and m < 2: c.set(x + i, y, z + k, "diorite_wall" if y == TOP + 1 and depth(*local(x + i, z + k)) < -2.6 else "air")
                elif e == 4 and m == 0 and y in (102, 103, 110, 111): c.set(x + i, y, z + k, "light_blue_stained_glass_pane")
                else: c.set(x + i, y, z + k, "smooth_quartz" if white or low or y == TOP + 5 else "quartz_pillar[axis=y]" if m == 4 else "slf:city_wall_bricks")
    c.set(x, TOP + 4, z, "lantern[hanging=true]")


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
    for i in range(TOP - LEVELS[0]):                           # stairs up to the wall's walk, along the inside of the wall
        for q in (-4, -3): f.fill(16 + i, 0, q, 16 + i, i, q, "smooth_sandstone"); f.set(16 + i, i, q, "sandstone_stairs[facing=east]"); f.fill(16 + i, i + 1, q, 16 + i, i + 4, q, "air")
    n = 16 + TOP - LEVELS[0]; f.fill(n, 0, -4, n + 2, TOP - LEVELS[0] - 1, -3, "smooth_sandstone"); f.fill(n, TOP - LEVELS[0], -4, n + 2, TOP - LEVELS[0] + 2, -1, "air")


# ---- the terraces
def terraces(c, r):
    for k, e in enumerate(EDGES):
        low, high = LEVELS[k], LEVELS[k + 1]; table = PALE if k < 2 else WHITE; w = int(half(e)) + 6
        for v in range(-w, w + 1):
            for u in range(int(e + bow(v)) - 3, int(e + bow(v)) + 4):
                q = u - float(bow(v)); x, z = at(u, v)
                if depth(u, v) < 0: continue
                if -1.6 < q - e < 1:
                    put(c, x, low - 2, high - 1, z, r, table); c.set(x, high, z, "smooth_quartz" if k > 1 else "polished_diorite")
                    if q - e < -0.5: c.set(x, high + 1, z, "diorite_wall") if v % 9 else (c.set(x, high + 1, z, "smooth_quartz"), c.set(x, high + 2, z, "lantern[hanging=false]"))
                    if q - e < -0.5 and k > 1:             # the white walls: pillars, a row of teeth, a blind arch between two pillars
                        m = v % 9; c.set(x, high - 1, z, "slf:dentil_moulding"); c.set(x, high - 2, z, "smooth_quartz")
                        if m == 0: c.fill(x, low + 1, z, x, high - 2, z, "quartz_pillar[axis=y]")
                        elif q - e < -0.8 and arch(m - 4.5, 0, 3, 7): [c.set(x, low + 1 + y, z, "air") for y in range(high - low - 3) if arch(m - 4.5, y, 3, 7)]
        flight(c, r, k, 0, 4, table)
        if k < 2: [flight(c, r, k, v, 2, table) for v in LANES]


def flight(c, r, k, v0, w, table):
    """A flight of steps up through the edge of terrace k."""
    e, low, high = EDGES[k], LEVELS[k], LEVELS[k + 1]; ue = round(e + float(bow(v0))) - 1; n = high - low
    for v in range(v0 - w - 1, v0 + w + 2):
        side = abs(v - v0) > w
        for u in range(ue, ue + 5): x, z = at(u, v); c.fill(x, high + 1, z, x, high + 5, z, "air") if not side or u > ue + 2 else None; c.set(x, high, z, "slf:pale_paving")
        for i in range(n):
            x, z = at(ue - 1 - i, v); y = high - i; put(c, x, low - 1, y - 1, z, r, table); c.fill(x, y + 1, z, x, high + 6, z, "air")
            if side: c.set(x, y, z, "polished_diorite"); c.set(x, y + 1, z, "diorite_wall") if i % 6 else (c.set(x, y + 1, z, "smooth_quartz"), c.set(x, y + 2, z, "lantern[hanging=false]"))
            else: c.set(x, y, z, "quartz_stairs[facing=west]")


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


def build(p):
    c = p.c; r = random.Random(33); terraces(c, r); town_wall(c, r)
    for i, (u, v, way, w, d, n, look, more, name) in enumerate(plots()): B.cottage(Frame(c, *_xz(u, v, int(level(u - float(bow(v)))) + 1), TURN[way]), w, d, n, look, seed=i + 900, **more)
    great_gate(c, r); columns(c, c.shafts); castle.castle(c, r)
    small_gate(Frame(c, *_xz(EDGES[2] + 3, 0, LEVELS[3] + 1), 3), 4, 9, r, 10, 3, 14, castle.CLEAN, words=("UPPER TIER", f"level {PASS}", "and above"))
    p.marks["upper"] = (*_xz(EDGES[2] + 3, 0, LEVELS[3] + 1), 90)
    for name, (u, v, way, words) in GATES.items():
        if way == "e": small_gate(Frame(c, *_xz(u, v, LEVELS[2] + 1), TURN[way]), 3, 7, r, 6, 3, 11, WHITE, True, words); continue          # the western one goes under the Upper Tier
        small_gate(Frame(c, *_xz(u, v, int(level(u - float(bow(v)))) + 1), TURN[way]), 4, 9, r, 8, 3, 14, SANDY if abs(v) == 142 else PALE, name != "grotto", words)
    for i, (q, v, way, colour, goods, sign) in enumerate(STALLS): B.stall(Frame(c, *_xz(q + float(bow(v)), v, int(level(q)) + 1), TURN[way]), colour, goods, i + 80, sign)
    u, v, way, w, d, *_ = next(q for q in plots() if q[-1] == "serpent"); f = Frame(c, *_xz(u, v, int(level(u - float(bow(v)))) + 1), TURN[way])       # the Serpent's Apple: its sign glows green and pink
    for x, y, s in ((2, 5, "verdant_froglight[axis=y]"), (3, 6, "verdant_froglight[axis=y]"), (4, 5, "verdant_froglight[axis=y]"), (3, 5, "pearlescent_froglight[axis=y]"), (3, 4, "verdant_froglight[axis=y]")): f.set(x, y, 1, s)
    green(p, r); thicket(p, r); p.displays += c.props


STALLS = [(34, -13, "w", "red", ("melon", "pumpkin", "hay_block[axis=y]"), ["PRODUCE"]), (34, 13, "w", "orange", ("cake", "dried_kelp_block", "cake"), ["BREAD"]), (55, -10, "s", "blue", ("decorated_pot[facing=south]", "candle[candles=3]", "lantern"), ["WARES"]), (55, 10, "n", "green", ("potted_fern", "brown_mushroom", "potted_red_mushroom"), ["HERBS"])]


def green(p, r):
    """Trees and bushes where grass is left between the houses."""
    c = p.c; done = []
    for _ in range(2600):
        u, v = r.uniform(4, 262), r.uniform(-138, 138); x, z = at(u, v)
        if depth(u, v) < 6 or any(math.hypot(u - a, v - b) < 13 for a, b, *_ in GATES.values()) or any(math.hypot(x - a, z - b) < 8 for a, b in done): continue
        y = int(level(u - float(bow(v)))) + 1; w = 2
        if not c.get(x, y - 1, z).startswith("grass_block") or any(c.get(x + a, y + h, z + b) != "air" for a in range(-w, w + 1) for b in range(-w, w + 1) for h in (0, 3, 6)): continue
        done.append((x, z)); (T.pine if r.random() < 0.2 else lambda *q: T.broad(*q, 0, *(("birch_leaves", "birch_log") if r.random() < 0.3 else ())))(c, x, y, z, r)


def thicket(p, r):
    """Round, dense green on the ledges of the cliffs, spilling over their edges."""
    c, h, F = p.c, p.h, p.F["cliff"]
    for _ in range(9000):
        u, v = r.uniform(20, END + 90), r.uniform(-250, 250); x, z = at(u, v); i, k = x - p.box[0], z - p.box[1]
        if not (6 < k < h.shape[0] - 6 and 6 < i < h.shape[1] - 6) or F[k, i] < 0.3 or float(depth(u, v)) > -15: continue
        a = h[k - 3:k + 4, i - 3:i + 4]
        if a.max() - a.min() > 16 or abs(int(h[k, i]) - int(a.max())) > 3: continue
        q = r.uniform(2.2, 4.2); T.blob(c, x, int(h[k, i]) + 1, z, q, q * 0.7, r.choice(("oak_leaves", "oak_leaves", "oak_leaves", "azalea_leaves", "jungle_leaves")), r.randrange(1 << 30))
