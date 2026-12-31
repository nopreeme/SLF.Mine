"""The Prismatic Forest Grotto, between Thirdrema and Fourfolkshire: a forest of giant trunks in a cavern like a maze, flowers on every wall (after the anime and the
manga's Strategy Forum). It follows the road of the owner's map at its true length and ends at Fourfolkshire's gate. Halls (`HALLS`) are joined by aisles
(`AISLES`): one way through, some loops and dead ends. Everything is a function of the position, or drawn by chance from a number fixed to its place, so the tiles fit together."""
from __future__ import annotations
import math, random

import numpy as np

from . import land as L
from .land import noise, smooth

GATE = (-988, -25); MOUTH = (-988, -61); TURN = -160; FLOOR, TOP = 70, 122                      # the north-west gate (thirdrema.GATES); where the tunnel begins, at the end of the cutting before it, and where it turns east into the first hall; the ground of the first hall, the highest any roof gets
RED, PALE = "waxed_exposed_copper_grate", "waxed_weathered_copper_grate"; VIOLET, TEAL, PINK, GOLD, CAP = "waxed_oxidized_copper", "waxed_chiseled_copper", "waxed_exposed_chiseled_copper", "waxed_weathered_chiseled_copper", "waxed_oxidized_chiseled_copper"          # (their looks: tools/gen_town.py)
BARK = "dark_oak_wood[axis=y]"
# name: the middle, half its length and width, what it is like, how many trunks and big mushrooms
HALLS = {"first": (-879, -176, 64, 56, "first", 0, 0), "glade": (-966, -261, 36, 32, "", 3, 2), "mushrooms": (-1038, -353, 54, 50, "mushrooms", 4, 13), "bend": (-1094, -445, 32, 32, "", 3, 2), "pool": (-1143, -555, 60, 50, "pool", 5, 3),
         "narrows": (-1182, -640, 30, 28, "", 3, 1), "bees": (-1208, -720, 50, 48, "bees", 6, 3), "ferns": (-1235, -811, 34, 32, "", 3, 2), "tree": (-1277, -903, 64, 62, "tree", 5, 4), "dusk": (-1326, -1008, 38, 36, "", 4, 2), "webs": (-1392, -1093, 44, 42, "webs", 6, 1),
         "lair": (-1457, -1172, 40, 40, "lair", 0, 0), "end": (-1490, -1219, 12, 12, "end", 0, 0),
         "a": (-917, -333, 26, 24, "", 2, 1), "b": (-1005, -474, 26, 26, "", 2, 2), "c": (-1038, -562, 28, 26, "", 2, 1), "blossoms": (-1248, -595, 28, 26, "blossoms", 1, 0), "d": (-1091, -657, 26, 26, "", 2, 2), "e": (-1110, -752, 28, 26, "", 2, 1),
         "f": (-1303, -700, 28, 28, "", 2, 1), "g": (-1150, -857, 28, 26, "", 2, 2), "giant": (-1192, -985, 32, 30, "giant", 1, 0), "h": (-1412, -998, 28, 28, "", 2, 1)}
# from, to, how wide to each side, points in between
AISLES = [("first", "glade", 12, [(-891, -203), (-895, -211), (-933, -239)]), ("glade", "mushrooms", 12, [(-1009, -293)]), ("mushrooms", "bend", 12, [(-1051, -405)]), ("bend", "pool", 12, [(-1130, -484), (-1165, -527)]), ("pool", "narrows", 11, [(-1173, -587), (-1152, -605)]), ("narrows", "bees", 11, [(-1205, -667)]),
          ("bees", "ferns", 12, [(-1189, -766)]), ("ferns", "tree", 12, [(-1265, -851), (-1258, -861), (-1233, -893), (-1252, -941), (-1302, -951)]), ("tree", "dusk", 11, [(-1302, -951), (-1323, -962)]), ("dusk", "webs", 11, [(-1339, -1054)]), ("webs", "lair", 9, [(-1432, -1117)]), ("lair", "end", 7, []),
          ("glade", "a", 9, [(-933, -300)]), ("a", "mushrooms", 9, [(-973, -348)]), ("mushrooms", "b", 9, [(-1002, -418)]), ("b", "c", 9, [(-999, -523)]), ("c", "pool", 9, [(-1081, -543), (-1113, -534), (-1165, -527)]), ("pool", "blossoms", 8, [(-1173, -557), (-1208, -569)]),
          ("narrows", "d", 9, [(-1136, -628)]), ("d", "e", 9, [(-1074, -707)]), ("e", "bees", 9, [(-1156, -733)]), ("bees", "f", 9, [(-1261, -723)]), ("f", "ferns", 9, [(-1290, -759)]), ("ferns", "g", 9, [(-1189, -821)]), ("g", "tree", 9, [(-1189, -903), (-1233, -893)]),
          ("tree", "giant", 8, [(-1252, -941), (-1222, -959)]), ("dusk", "h", 9, [(-1369, -988)]), ("h", "webs", 9, [(-1428, -1047)])]
ROUND = {"tree": [(-1258, -861), (-1302, -951)], "pool": [(-1165, -527), (-1173, -587)]}          # halls with something in the middle: the ways end beside it
GARDEN = (-1395, -788, 60, 60); FIELD = 66; DOOR = (-1329, -700)          # the Hidden Garden, beside hall "f" (here the owner's map has it), its even ground, and its door in that hall's west wall
POND = (-1118, -567, 21); LEVELS = [(-879, -176, 70, 95), (-1143, -555, 66, 75), (-1457, -1172, 64, 60), (-1490, -1227, 64, 40), (-1395, -788, 65, 80)]          # places whose ground has a fixed height, and how far around
END = (-1490, -1231)                                           # where the brick begins again, towards Fourfolkshire



def at(x, z): """The owner's map (tools/world_map.json) in blocks."""; (a, b), (u, v) = L.place("thirdrema"), (1940, 861); return a + (x - u) * L.place("scale"), b + (z - v) * L.place("scale")


def _ways():
    out = []
    for a, b, r, via in AISLES:
        pts = [*([] if a in ROUND and via else [HALLS[a][:2]]), *via, *([] if b in ROUND and via else [HALLS[b][:2]])]; out.append((r, L.curve(pts, 5)))
    (a, b), (u, v) = HALLS["first"][:2], HALLS["tree"][:2]; out.append((7, [(a - 72, TURN), (a - 56, TURN), (a, b)])); out.append((9, L.curve([(u + 19, v + 42), (u - 42, v + 6), (u - 25, v - 48)], 6))); return out


WAYS = _ways(); FIRST, LAIR, WEBS = (HALLS[n][:2] for n in ("first", "lair", "webs")); BOX = (min(a - r for a, _, r, *_ in HALLS.values()) - 48, END[1] - 56, FIRST[0] + 77, GATE[1] - 8)


def lane(x, z): return np.min([L.line_distance(x, z, pts) for _, pts in WAYS], axis=0)


def inside(x, z, first=True):
    """How many blocks within the cavern a place is, seen from above (negative: in the rock)."""
    x, z = np.asarray(x, float), np.asarray(z, float); d = [(1 - np.hypot((x - a) / rx, (z - b) / rz)) * min(rx, rz) for n, (a, b, rx, rz, *_) in HALLS.items() if first or n != "first"] + [r - L.line_distance(x, z, pts) for r, pts in WAYS]; return np.max(d, axis=0)


def garden(x, z): a, b, rx, rz = GARDEN; return (1 - np.hypot((x - a) / rx, (z - b) / rz)) * min(rx, rz)


def level(x, z):
    h = FLOOR - 3 - 3.5 * noise(x, z, 85, 410, 2)
    for a, b, y, r in LEVELS: k = smooth((r - np.hypot(x - a, z - b)) / 32); h = h * (1 - k) + y * k
    return h


def ground(x, z, d, way, g):
    h = level(x, z) + (1.8 * noise(x, z, 21, 403, 2) + 4.5 * smooth(1 - d / 15)) * smooth((way - 3) / 7) * np.where(np.hypot(x - END[0], z - END[1]) < 16, 0, 1); h = h - 4 * smooth((POND[2] - np.hypot(x - POND[0], z - POND[1]) + 2 * noise(x, z, 9, 411)) / 6) * smooth((way - 4) / 3)
    return np.where(g > d, FIELD + 0.5, h)


def crags(x, z):
    """How high the pointed crags round the Hidden Garden stand: each place belongs to the nearest of many scattered peaks."""
    i, k = np.floor(x / 5).astype(int), np.floor(z / 5).astype(int); near, high = np.full(x.shape, 99.0), np.zeros(x.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): u, v = i + a, k + b; px, pz = (u + L.rnd(u, v, 445)) * 5, (v + L.rnd(u, v, 446)) * 5; e = np.hypot(x - px, z - pz); m = e < near; near = np.where(m, e, near); high = np.where(m, np.clip((15 - garden(px, pz)) / 12, 0, 1.1) * 27 * (0.5 + 0.75 * L.rnd(u, v, 447)), high)
    return np.where(high > 0, np.maximum(high - 1.9 * near, 0), 0)


def _scatter():
    """The trunks (x, z, thickness, lean) and the big mushrooms (x, z, height, width) of all halls."""
    (X0, Z0), (tx, tz), (gx, gz) = FIRST, HALLS["tree"][:2], HALLS["giant"][:2]; wood = [(X0 + a, Z0 + b, t, q) for a, b, t, q in ((-26, 26, 7.5, (-4, 3)), (22, 24, 6.5, (5, 2)), (-14, -6, 6, (-3, -4)), (17, -4, 8.5, (3, 2)), (-41, -2, 7, (-5, 0)), (43, 8, 6.5, (5, 3)), (-30, -31, 8, (-3, -4)), (4, -33, 6, (2, -3)), (34, -30, 7.5, (4, -4)), (-52, 25, 6, (-3, 4)), (50, -16, 6, (6, -2)))]
    caps = [(X0 + a, Z0 + b, h, w) for a, b, h, w in ((-8, 17, 13, 7), (31, 9, 9, 5), (-27, -14, 8, 4.5), (10, -19, 15, 8), (-36, 15, 6, 3.5), (-15, 37, 5, 3))]; wood.append((tx, tz - 2, 17, (0, 0))); caps.append((gx - 3, gz - 5, 27, 15)); path = lambda x, z: float(lane(np.array([x]), np.array([z]))[0])
    for i, (n, (a, b, rx, rz, like, trunks, shrooms)) in enumerate(HALLS.items()):
        r = random.Random(700 + i)
        for want, out in ((trunks, wood), (shrooms, caps)):
            for _ in range(want * 14):
                if want <= 0: break
                g, q = r.uniform(0, 2 * math.pi), r.uniform(0.15, 0.93) ** 0.5; x, z = a + rx * q * math.cos(g), b + rz * q * math.sin(g); big = out is wood; t = r.uniform(5, 8) if big else r.uniform(3, 9) if like == "mushrooms" else r.uniform(2.5, 6)
                if path(x, z) < (t * 1.5 + 3.5 if big else 5) or any(math.hypot(x - o[0], z - o[1]) < (o[2] + t) * 1.35 + 3 for o in wood) or any(math.hypot(x - o[0], z - o[1]) < (t * 1.6 if big else t + o[3]) + 1.5 for o in caps) or like == "pool" and math.hypot(x - POND[0], z - POND[1]) < POND[2] + t: continue
                out.append((x, z, t, (4 * math.cos(g), 4 * math.sin(g))) if big else (round(x), round(z), round(t * r.uniform(1.5, 2.2)) + 1, t)); want -= 1
    r = random.Random(77)
    for w, pts in WAYS:                                        # half in the rock, along the aisles
        for (a, b), (e, f) in zip(pts[1::3], pts[2::3]):
            n = math.hypot(e - a, f - b) or 1
            for s in (-1, 1):
                t = r.uniform(3.5, 5.5); x, z = a - s * (f - b) / n * (w + 1), b + s * (e - a) / n * (w + 1)
                if float(inside(np.array([x]), np.array([z]))[0]) < 5 and path(x, z) > t + 4 and math.hypot(x - END[0], z - END[1]) > 24 and math.hypot(x - X0, z - Z0) > 70: wood.append((x, z, t, (s * -(f - b) / n * -2, s * (e - a) / n * -2)))
    return wood, caps


TRUNKS, TOADSTOOLS = _scatter()


def _boughs():
    out = []; r = random.Random(5)
    for i, a in enumerate(TRUNKS):
        near = sorted((math.dist(a[:2], b[:2]), k) for k, b in enumerate(TRUNKS) if k != i)[:4]
        for n, (d, k) in enumerate(near):
            b = TRUNKS[k]; high = n < 3
            if d > (54 if high else 36) or k < i and (k + i) % 3 or float(inside(np.array([(a[0] + b[0]) / 2]), np.array([(a[1] + b[1]) / 2]))[0]) < 3 or math.hypot(a[0] - GARDEN[0], a[1] - GARDEN[1]) < 75: continue
            h0, h1, sag, th = (r.uniform(20, 38), r.uniform(20, 38), r.uniform(3, 9), r.uniform(1.5, 2.8)) if high else (0.5, 0.5, r.uniform(-2, 1), 1.5)
            out += [(a[0] + (b[0] - a[0]) * s + 4 * math.sin(3 * s + i), a[1] + (b[1] - a[1]) * s, h0 + (h1 - h0) * s + sag * math.sin(math.pi * s), th) for s in np.linspace(0, 1, 26)]
    return np.array(out)


BOUGHS = _boughs()


def clefts(x0, z0, x1, z1):
    """Where tall gaps in the walls let red or pale light through: x, z, red, height."""
    i, k = np.meshgrid(np.arange(x0 // 13 - 1, x1 // 13 + 2), np.arange(z0 // 13 - 1, z1 // 13 + 2)); x, z = i * 13 + 13 * L.rnd(i, k, 420), k * 13 + 13 * L.rnd(i, k, 421); d = inside(x, z); s = (d > -2.5) & (d < 2.5) & (garden(x, z) < -20) & (np.hypot(x - END[0], z - END[1]) > 20) & ((np.hypot(x - LAIR[0], z - LAIR[1]) > 48) | (np.hypot(x - LAIR[0] + 21, z - LAIR[1] + 33) < 14))
    return [(a, b, c < 0.5 or math.hypot(a - LAIR[0], b - LAIR[1]) < 50, 22 + 16 * e) for a, b, c, e in zip(x[s], z[s], L.rnd(i, k, 422)[s], L.rnd(i, k, 423)[s])]


def shape(p):
    """The highland over the cavern: high enough everywhere that nothing shows and nobody falls in."""
    x, z, F = p.gx, p.gz, p.F
    if p.box[0] > FIRST[0] + 207 or p.box[1] > GATE[1] + 2: return
    s = np.maximum(inside(x[::4, ::4], z[::4, ::4], False), garden(x[::4, ::4], z[::4, ::4])); d = np.repeat(np.repeat(s, 4, 0), 4, 1)[: x.shape[0], : x.shape[1]]
    n = noise(x, z, 62, 431, 3); t = smooth((d + 66 + 14 * n) / 46) * smooth((FIRST[1] + 34 - z) / 40); f = noise(x, z, 15, 432, 2); high = 143 + 17 * n + 6 * np.abs(f); h = F["height"]; F["height"] = np.maximum(h, h * (1 - t) + high * t); on = t > 0.3
    F["forest"] = np.where(on, np.maximum(F["forest"], 45 + 50 * n), F["forest"]); F["mountain"] = np.where(on, 0, F["mountain"])
    for k in ("river", "lake"): F[k] = np.where(on, 99.0 if k == "river" else -99.0, F[k])
    F["biome"] = np.where(on, L.FOREST, F["biome"])


def build(p):
    c = p.c; X0, Z0, X1, Z1 = max(p.box[0], BOX[0]), max(p.box[1], BOX[1]), min(p.box[2], BOX[2]), min(p.box[3], BOX[3])
    if X0 >= X1 or Z0 >= Z1: return
    p.F.setdefault("under", np.full(p.gx.shape, -1)); p.F["lid"] = 128; N = 96
    cells = [(x, z) for x in range(X0 // N * N, X1, N) for z in range(Z0 // N * N, Z1, N)]; used = []
    for x, z in cells:
        g = np.meshgrid(np.arange(x - 8, x + N + 9, 4), np.arange(z - 8, z + N + 9, 4))
        if (np.maximum(inside(*g), garden(*g)) > -14).any(): used.append((x, z)); carve(p, max(x, p.box[0]), max(z, p.box[1]), min(x + N, p.box[2]), min(z + N, p.box[3]))
    top = lambda x, z: _top(c, x, z)
    for i, (x, z, high, wide) in enumerate(TOADSTOOLS):
        if p.near(x, z, 24): toadstool(c, x, z, high, wide, top(x, z))
    for i, (x, z, y, s) in enumerate((HALLS["bees"][0] + a, HALLS["bees"][1] + b, y, s) for a, b, y, s in ((-18, -12, 101, 7), (18, 24, 104, 6), (26, -20, 98, 5), (-28, 24, 106, 5))):
        if p.near(x, z, 16): hive(c, x, y, z, s, i)
    if p.holds(*DOOR) and p.holds(*GARDEN[:2]): passage(p, top)
    for x, z in used: small(p, x, z, N, top)
    webs(p)
    if p.near(*GARDEN[:2], 70): night(p)
    if p.holds(MOUTH[0] - 8, TURN - 8) and p.holds(FIRST[0], MOUTH[1] + 8): tunnel(c, random.Random(47), top); p.F["under"][TURN - 6 - p.box[1]:MOUTH[1] - 4 - p.box[1], MOUTH[0] - 6 - p.box[0]:MOUTH[0] + 7 - p.box[0]] = L.GROTTO
    if p.near(*END, 40): way_out(c, random.Random(48))


def _top(c, x, z):
    """The highest ground one can stand on at the bottom of the cavern there, or None."""
    if not c.inside(x, 60, z): return None
    col = c.a[:, z - c.z0, x - c.x0]; soft = c.soft
    for y in range(FLOOR - 14 - c.LOW, FLOOR + 14 - c.LOW):
        if col[y] not in soft and col[y + 1] in soft and col[y + 2] in soft: return y + c.LOW
    return None


def carve(p, x0, z0, x1, z1):
    """One square of the cavern: the hollow, its trunks, skins, lights and flowers."""
    c = p.c; I = c.id; e = 9; lo, hi = 50, TOP + 9; Y, Z, X = np.mgrid[lo:hi, z0 - e:z1 + e, x0 - e:x1 + e].astype(float); x, z = X[0], Z[0]; way, d, g = lane(x, z), inside(x, z), garden(x, z); moon = g > d; d = np.maximum(d, g)
    wob = noise(X + 1.3 * Y, Z - 0.9 * Y, 19, 401, 3); fine = noise(X + 2 * Y, Z + 1.7 * Y, 6, 402, 2); base = ground(x, z, d, way, g); up = Y - base; lair = np.hypot(x - LAIR[0], z - LAIR[1]) < 46; calm = np.where(lair, 0.45, 1.0) * np.where(np.hypot(x - END[0], z - END[1]) < 14, 0.2, 1); D = d + (7 * wob + 2 * fine) * calm; D = np.where(moon, D, np.maximum(D, 4.6 - way + 0 * Y))
    roof = base + 47 * np.sqrt(1 - (1 - np.clip(D / 42, 0, 1)) ** 2) + 5 * wob * np.clip(D / 10, 0, 1); hollow = (D > 0) & (up > 0) & (Y < np.minimum(np.maximum(roof, np.where(way < 4, base + 7, 0)), TOP)); hollow = np.where(moon, (g > 0) & (Y < TOP) & (Y > FIELD + crags(x, z)), hollow); t = np.clip(up / 44, 0, 1.2); wood = np.zeros(hollow.shape, bool)
    for a, b, thick, (la, lb) in TRUNKS:                       # each one wider at its foot and under the roof, with ridges that run into roots
        if not (x0 - 40 < a < x1 + 40 and z0 - 40 < b < z1 + 40): continue
        A, C = X - a - la * t, Z - b - lb * t; turn = np.arctan2(C, A); wide = thick * (0.74 + 1.0 * np.exp(-np.maximum(up, 0) / 5.0) * min(1, 7.5 / thick) + 1.1 * np.clip(t - 0.55, 0, 1) ** 1.6) * (1 + 0.13 * np.sin(5 * turn + a + up / 13) + 0.08 * np.sin(9 * turn - up / 9)); wood |= np.hypot(A, C) + 0.8 * fine < wide
    for a, b, h, th in BOUGHS[(BOUGHS[:, 0] > x0 - e - 4) & (BOUGHS[:, 0] < x1 + e + 4) & (BOUGHS[:, 1] > z0 - e - 4) & (BOUGHS[:, 1] < z1 + e + 4)]:
        s = np.s_[:, max(int(b - z0 + e) - 4, 0):max(int(b - z0 + e) + 5, 0), max(int(a - x0 + e) - 4, 0):max(int(a - x0 + e) + 5, 0)]; wood[s] |= (X[s] - a) ** 2 + (Z[s] - b) ** 2 + (up[s] - h) ** 2 < th * th
    wood &= ~((way < 3.6) & (up < 7) & (up > 0)) & ~moon; air = hollow & ~wood; full = np.full(hollow.shape, -1, int)
    # ---- the rock round it: never thinner than eight blocks
    shell = hollow.copy()
    for ax in range(3):
        cum = shell.copy()
        for s in range(1, 9): cum |= np.roll(shell, s, ax) | np.roll(shell, -s, ax)
        shell = cum
    V = full; stone = -2; V[shell] = stone; V[hollow] = I(BARK); V[air] = 0
    # ---- skins: moss, bark and flowers in patches of one colour each
    def beside(m): return np.roll(m, 1, 1) | np.roll(m, -1, 1) | np.roll(m, 1, 2) | np.roll(m, -1, 2)
    wall = ~air & beside(air); under = ~air & np.roll(air, 1, 0); floor = ~air & np.roll(air, -1, 0); dark = np.broadcast_to(moon, air.shape); web = smooth((60 - np.hypot(x - WEBS[0], z - WEBS[1])) / 30) + smooth((60 - np.hypot(x - LAIR[0], z - LAIR[1])) / 14)
    skin = wall | under; hue = noise(X * 0.9 + 0.35 * Y, Z * 0.9 - 0.35 * Y, 15, 404, 2) + 0.5 * noise(x, z, 75, 424); lush = noise(X + 0.4 * Y, Z + 0.6 * Y, 8, 405, 2) + 0.28 * noise(X + 3 * Y, Z - 3 * Y, 3, 406) - 0.32 * np.minimum(web, 1); dice = L.rnd((X * 731 + Y * 57).astype(int), (Z * 911 + Y * 13).astype(int), 407)
    V[skin] = np.where(lush < -0.3, I(BARK), np.where(dice < 0.5, I("moss_block"), I(BARK)))[skin]; flower = skin & (lush > -0.2) & (dice < 0.95) & (up < 46); names = np.array([I(s) for s in (TEAL, VIOLET, PINK, GOLD)]); V[flower] = names[np.digitize(hue + 0.5 * (dice - 0.43), (-0.32, -0.06, 0.18))][flower]
    fuzz = air & beside(flower) & (dice < 0.15) & (up > 2) & (way > 4); V[fuzz] = np.where(hue > 0.04, I("flowering_azalea_leaves[persistent=true,distance=7]"), I("azalea_leaves[persistent=true,distance=7]"))[fuzz]; V[floor] = np.where(dice < 0.42, I("moss_block"), I("grass_block[snowy=false]"))[floor]
    # ---- light from behind: tall red and pale green clefts in the outer wall
    for a, b, red, tall in clefts(x0 - e, z0 - e, x1 + e, z1 + e):
        m = wall & ~wood & (np.hypot(x - a, z - b) < 5.8 * np.clip(1 - up / tall, 0, 1) ** 0.6 + 0.6 * fine) & (up < tall) & (up > 1); V[m] = np.where(dice[m] < 0.1, I("mangrove_roots[waterlogged=false]") if red else I("mangrove_wood[axis=y]"), I(RED) if red else I(PALE)); b2 = beside(m) & (V == stone); V[b2] = I("shroomlight") if red else I("verdant_froglight[axis=y]")
    # ---- the ground: a carpet of flowers, thinner on the way through
    over = air & np.roll(floor, 1, 0); d2 = L.rnd(X.astype(int), Z.astype(int), 408); bed = noise(X, Z, 9, 409, 2); four = lambda s: np.array([I(f"{s}[flower_amount={a},facing={f}]") for a in (3, 4) for f in ("north", "south", "east", "west")]); path = np.broadcast_to(way < 2.4, air.shape)
    grass = I("short_grass"); few = np.array([I(s) for s in ("allium", "pink_tulip", "orange_tulip", "red_tulip", "azure_bluet", "cornflower", "blue_orchid", "lily_of_the_valley")]); ps = np.clip((bed + 1) * 4 + 2 * (d2 - 0.5), 0, 7.99).astype(int); k8 = (d2 * 7919 % 8).astype(int); s = over & (d2 < 0.92) & (V == 0) & ~dark
    V[s] = np.where(path, grass, np.where(d2 < 0.3, few[ps], np.where(d2 < 0.56, four("pink_petals")[k8], np.where(d2 < 0.8, four("wildflowers")[k8], grass))))[s]; V[over & path & (d2 > 0.4) & ~dark] = 0; dim = over & (web > 0.6) & ~dark & (V > 0); V[dim] = np.where(d2 < 0.55, grass, np.where(d2 < 0.62, I("blue_orchid"), 0))[dim]
    wet = air & (Y <= 65) & (np.hypot(x - POND[0], z - POND[1]) < POND[2] + 9); V[wet] = I("water[level=0]"); lily = air & np.roll(wet, 1, 0) & ~wet; V[lily] = np.where(d2 < 0.13, I("lily_pad"), 0)[lily]; bottom = wet & np.roll(floor, 1, 0); V[bottom & (d2 < 0.12)] = I("sea_pickle[pickles=3,waterlogged=true]"); V[floor & np.roll(wet, -1, 0)] = np.where(dice < 0.5, I("moss_block"), I("clay"))[floor & np.roll(wet, -1, 0)]
    # ---- the Hidden Garden: dark crags, and an even field of red spider lilies (the look of the torchflower: tools/gen_town.py)
    s = skin & dark; V[(s | floor) & dark] = np.where(fine > 0.25, I("tuff"), np.where(dice < 0.75, I("deepslate[axis=y]"), I("cobbled_deepslate")))[(s | floor) & dark]; V[fuzz & dark] = 0; flat = np.broadcast_to(crags(x, z) < 1, air.shape); s = floor & dark & flat & (Y == FIELD); V[s] = I("podzol[snowy=false]"); V[over & dark] = np.where(flat & (d2 < 0.93), I("torchflower"), 0)[over & dark]
    # ---- soft light everywhere, brighter low down, so that no monsters of the plain world appear
    lit = (V == 0) & air & (Y % 5 == 0) & (X % 5 == 0) & (Z % 5 == 0); V[lit] = np.where(dark, I("light[level=15,waterlogged=false]"), np.where(up < 20, I("light[level=15,waterlogged=false]"), I("light[level=12,waterlogged=false]")))[lit]
    s = np.s_[:, e:-e, e:-e]; W = c.a[lo - c.LOW:hi - c.LOW, z0 - c.z0:z1 - c.z0, x0 - c.x0:x1 - c.x0]; v = V[s]; W[(v == stone) & (W != 0)] = I("stone"); m = v >= 0; W[m] = v[m]; q = hollow[s].any(axis=0); U = p.F["under"][z0 - p.box[1]:z1 - p.box[1], x0 - p.box[0]:x1 - p.box[0]]; U[q] = np.where(moon[e:-e, e:-e], L.GARDEN, L.GROTTO)[q]
    c.soft = {c.ids[k] for k in c.ids if k.split("[")[0] in SOFT}


SOFT = {"air", "light", "short_grass", "pink_petals", "wildflowers", "allium", "pink_tulip", "orange_tulip", "red_tulip", "azure_bluet", "cornflower", "blue_orchid", "lily_of_the_valley", "torchflower", "pale_hanging_moss", "hanging_roots", "cobweb"}
HARD = (VIOLET, TEAL, PINK, GOLD, "moss_block", BARK)


def toadstool(c, x, z, high, wide, y):
    if y is None: return
    s = 1 if wide < 5 else 2 if wide < 11 else 4; free = lambda *q: c.a[q[1] - c.LOW, q[2] - c.z0, q[0] - c.x0] in c.soft if c.inside(*q) else False
    for h in range(-2, high + 1):
        e = s * (1.25 if h < 2 else 1 if h < high - 3 else 1.15)
        for i in range(-6, 7):
            for k in range(-6, 7):
                if math.hypot(i, k) <= e: c.set(x + i + round(1.5 * math.sin(max(h, 0) / high * 1.6)), y + h, z + k, "bone_block[axis=y]")
    x += 1; R = math.ceil(wide) + 1
    for i in range(-R, R + 1):
        for k in range(-R, R + 1):
            e = math.hypot(i, k)
            if e > wide + 0.3: continue
            for h in range(0, 2 + round((wide * 0.34) * math.sqrt(max(0, 1 - (e / (wide + 0.5)) ** 2)))):
                if free(x + i, y + high + h, z + k): c.set(x + i, y + high + h, z + k, CAP if h or e > wide - 1 else "pearlescent_froglight[axis=y]" if (i + 2 * k) % 5 == 0 and e > s + 1 else "calcite")


def hive(c, x, y, z, s, seed):
    """A nest of the Empire Bees, hanging from the roof."""
    r = random.Random(seed)
    for h in range(-round(1.6 * s), 26):
        w = s * math.sqrt(max(0, 1 - (h / (1.6 * s)) ** 2)) * (1 + 0.12 * math.sin(h * 1.7)) if h < 1.3 * s else 1.3
        for i in range(-s - 1, s + 2):
            for k in range(-s - 1, s + 2):
                e = math.hypot(i, k)
                if e > w or not c.inside(x + i, y + h, z + k): continue
                if h > 1.3 * s and c.get(x + i, y + h, z + k) not in ("air", "light[level=12,waterlogged=false]"): continue
                c.set(x + i, y + h, z + k, BARK if h > 1.3 * s else "ochre_froglight[axis=y]" if e > w - 1.3 and (h * 3 + i * 5 + k * 7) % 13 == 0 else "honeycomb_block" if r.random() < 0.8 else "honey_block")


def small(p, x0, z0, N, top):
    """Shelves of mushrooms up the trunks, hanging roots, and flowers as large as a table, in one square."""
    c = p.c; r = random.Random(x0 * 7919 + z0); core = getattr(p, "core", None) or p.box; n = 0; props = []; where = lambda x, z: float(inside(np.array([x]), np.array([z]))[0]) > -4; hard = lambda x, y, z: c.get(x, y, z) in HARD
    for _ in range(3000):
        x, y, z = x0 + r.randrange(N), FLOOR - 4 + int(3 + 28 * r.random() ** 1.5), z0 + r.randrange(N); s, many, pick, j, turn = r.uniform(1.6, 4.6), r.randint(1, 4), r.random(), r.uniform(-0.8, 0.8), r.uniform(0, 180)
        if n > 62 or not hard(x, y, z): continue
        side = [d for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if c.get(x + d[0], y, z + d[1]) == "air"]
        if len(side) != 1: continue
        (dx, dz), = side
        for step in range(many):
            if not hard(x, y + 2 * step, z): break
            props.append((x + 0.5 + dx * (0.4 + s * 0.3) + (j if dz else 0), y + 2 * step + 0.5, z + 0.5 + dz * (0.4 + s * 0.3) + (j if dx else 0), show("shelf_mushroom" if pick < 0.66 else "shelf_mushroom_pale", s, turn + 31 * step), "item_display")); n += 1; s *= 0.8
    for _ in range(420):
        x, y, z, n = x0 + r.randrange(N), r.randint(FLOOR + 14, TOP), z0 + r.randrange(N), r.randint(2, 12)
        if c.get(x, y, z) == "air" and hard(x, y + 1, z):
            for h in range(n):
                if c.get(x, y - h, z) != "air" or c.get(x, y - h - 1, z) != "air": break
                c.set(x, y - h, z, f"pale_hanging_moss[tip={'true' if h == n - 1 else 'false'}]" if x % 3 else "mangrove_roots[waterlogged=false]" if h < n // 2 else "hanging_roots[waterlogged=false]" if h == n // 2 else "air")
    many = 170 if math.hypot(x0 + 48 - HALLS["blossoms"][0], z0 + 48 - HALLS["blossoms"][1]) < 90 else 46
    for _ in range(many):
        x, z, s, kind, turn = x0 + r.randrange(N), z0 + r.randrange(N), r.uniform(4, 8.5), r.choice(("pink", "pink", "magenta", "magenta", "orange")), r.uniform(0, 360); y = top(x, z)
        if y is None or float(lane(np.array([x]), np.array([z]))[0]) < 3.5 + s / 3 or not all(top(x + a, z + b) == y for a in (-1, 0, 1) for b in (-1, 0, 1)) or garden(x, z) > -8 or math.hypot(x - LAIR[0], z - LAIR[1]) < 50 or math.hypot(x - POND[0], z - POND[1]) < POND[2] + 6: continue
        props.append((x + 0.5, y + 0.95 + s / 2, z + 0.5, show("giant_flower_" + kind, s, turn), "item_display"))
    p.displays += [q for q in props if core[0] <= q[0] < core[2] and core[1] <= q[2] < core[3]]


def webs(p):
    """Threads across the last two halls, above head height."""
    c = p.c; r = random.Random(91)
    for x, z, rad, n in ((*WEBS, 40, 13), (*LAIR, 39, 22)):
        for _ in range(n):
            a, b = r.uniform(0, 6.283), r.uniform(0.6, 2.4); h0, h1 = r.uniform(76, 104), r.uniform(74, 104); A = (x + rad * math.cos(a), h0, z + rad * math.sin(a)); B = (x + rad * math.cos(a + b), h1, z + rad * math.sin(a + b)); m = int(math.dist(A, B) * 1.1)
            if not p.near(x, z, 60): continue
            for i in range(m + 1):
                t = i / m; q = [round(A[k] + (B[k] - A[k]) * t) for k in range(3)]; q[1] -= round(4 * math.sin(math.pi * t))
                if q[1] > 71 and c.get(*q).startswith(("air", "light")): c.set(*q, "cobweb")


def night(p):
    """What stands in the Hidden Garden: one huge old tree in the middle, and behind the crags the night sky with a moon larger than any real one."""
    c = p.c; r = random.Random(62); gx, gz = GARDEN[:2]; foot = FIELD; core = getattr(p, "core", None) or p.box; bark = lambda a, q: "oak_wood[axis=y]" if a > q else "spruce_wood[axis=y]"
    def put(x, y, z, b):
        if c.inside(x, y, z) and (c.get(x, y, z).split("[")[0] in SOFT or y <= foot + 1): c.set(x, y, z, b)
    def limb(x, y, z, yaw, lift, w, n, curl, k=0):
        while n > 0:
            e = math.ceil(w)
            for i in range(-e, e + 1):
                for h in range(-e, e + 1):
                    for q in range(-e, e + 1):
                        if i * i + h * h + q * q <= w * w + 0.3: put(round(x + i), round(y + h), round(z + q), bark(math.sin(3 * math.atan2(q, i) + (y + h) / 2.2 + k), -0.1))
            x += math.cos(yaw) * math.cos(lift); z += math.sin(yaw) * math.cos(lift); y += math.sin(lift); yaw += curl + r.uniform(-0.16, 0.16); lift += r.uniform(-0.12, 0.12) - (0.05 if lift > 0.9 else 0); w = max(0.6, w * 0.962); n -= 1
            if w > 0.9 and r.random() < 0.12 and curl: limb(x, y, z, yaw + r.choice((-1, 1)) * r.uniform(0.6, 1.2), min(0.9, max(-0.25, lift - r.uniform(0.1, 0.7))), w * 0.62, n * 0.7 + 5, r.uniform(-0.13, 0.13), k + 1)
    for a in range(9): limb(gx + 6 * math.cos(a * 0.7), foot + 2, gz + 6 * math.sin(a * 0.7), a * 0.7 + r.uniform(-0.15, 0.15), -0.17, r.uniform(1.6, 2.4), r.randint(9, 15), 0)
    for h in range(-2, 23):                                    # the trunk: ridges as deep as a man, spreading into roots
        m = max(h, 0); w = 5.0 + 6.5 * math.exp(-m / 3.6) + 1.3 * smooth((m - 14) / 8); la, lb = 1.6 * math.sin(m / 9), 1.2 * math.sin(m / 7 + 1)
        for i in range(-15, 16):
            for k in range(-15, 16):
                t = math.atan2(k - lb, i - la); e = math.sin(7 * t + m / 6.5) * 0.6 + math.sin(12 * t - m / 9) * 0.4
                if math.hypot(i - la, k - lb) < w * (1 + 0.17 * e): put(gx + i, foot + h, gz + k, bark(e, -0.05))
    for yaw, lift, w, n, curl in ((0.5, 0.95, 3.4, 26, 0.03), (2.4, 0.75, 3.1, 30, -0.06), (3.9, 1.1, 2.9, 24, 0.05), (5.4, 0.6, 2.7, 28, 0.07), (1.5, 1.25, 2.6, 22, -0.05)): limb(gx + 1 + 2.2 * math.cos(yaw), foot + 19, gz + 2.2 * math.sin(yaw), yaw, lift, w, n, curl)
    if not (core[0] <= gx < core[2] and core[1] <= gz < core[3]): return
    far = lambda model, s, turn: show(model, s, turn).replace("item:{", "view_range:4f,brightness:{sky:15,block:15},item:{", 1); R = GARDEN[2] - 2.5; w = 2 * R * math.tan(math.pi / 16) + 0.1
    for i in range(16):
        a = i * math.pi / 8
        for row in (0, 1): p.displays.append((gx + 0.5 + R * math.sin(a), TOP - w * (1.5 - row) + 0.4, gz + 0.5 + R * math.cos(a), far("night_sky", w, math.degrees(a)), "item_display"))
    for i in range(-2, 3):
        for k in range(-2, 3): p.displays.append((gx + 0.5 + i * w, TOP - 0.6, gz + 0.5 + k * w, far("night_top", w, 0), "item_display"))
    a = math.radians(198); p.displays.append((gx + 0.5 + 52 * math.sin(a), 104.0, gz + 0.5 + 52 * math.cos(a), far("moon", 32, 198), "item_display"))


def passage(p, top):
    """The way into the Hidden Garden: a wall of glowing moss in hall "f"; the middle of it (three by three) is the door of slf:town/moon_door, and behind it a passage winds through the rock."""
    c = p.c; x0, z0 = DOOR; y0 = top(x0 + 14, z0); air = "air"
    if y0 is None: return
    for x in range(x0 - 3, x0 + 15):                           # an even floor up to the wall, and the wall
        for z in range(z0 - 9, z0 + 10):
            b = abs(z - z0) + (0.8 * L.rnd(x, z, 440) if x > x0 else 0)
            if x > x0 and b < 6.5:
                for y in range(y0 - 6, y0 + 1):
                    if c.get(x, y, z).split("[")[0] in SOFT or y == y0: c.set(x, y, z, "moss_block" if L.rnd(x, z, 448) < 0.5 else "grass_block[snowy=false]")
                for y in range(y0 + 1, y0 + 2 + round(7 * math.sqrt(1 - (b / 7) ** 2))): c.set(x, y, z, "light[level=13,waterlogged=false]" if y == y0 + 4 and x % 4 == z % 4 == 0 else air)
            elif x <= x0:
                for y in range(y0 - 2, y0 + 11): c.set(x, y, z, (TEAL if math.hypot(z - z0, (y - y0 - 2.5) * 0.9) < 6 + 1.6 * L.rnd(y, z, 441) and y > y0 else "moss_block") if x == x0 else "deepslate[axis=y]")
    line = L.curve([(x0, z0), (x0 - 10, z0), (x0 - 26, z0 + 6), (x0 - 42, z0 - 4), (x0 - 46, z0 - 24), (GARDEN[0] + 26, GARDEN[1] + 34)], 40); n = len(line)
    for i, (a, b) in enumerate(line):
        y = round(y0 + (FIELD - y0) * smooth(np.array((i - 8) / (n - 40)))) if n > 40 else y0; wide = 2.4 if i > 6 else 1.6
        for x in range(math.floor(a) - 5, math.ceil(a) + 6):
            for z in range(math.floor(b) - 5, math.ceil(b) + 6):
                e = math.hypot(x - a, z - b)
                if x >= x0 or e > 4.6 or garden(x, z) > 22: continue
                for h in range(0, 7):
                    e2 = math.hypot(e, max(0, h - 2.4) * 1.1) + 0.7 * L.rnd(x * 3 + y + h, z, 442); old = c.get(x, y + h, z).split("[")[0]
                    if h == 0:
                        if e < wide + 1 and old in ("stone", "deepslate", "air", "cobbled_deepslate", "blackstone", "tuff"): c.set(x, y, z, "podzol[snowy=false]" if L.rnd(x, z, 443) < 0.4 + 0.6 * i / n else "moss_block")
                    elif e2 < wide + 0.5 and old not in ("light", "torchflower"): c.set(x, y + h, z, air)
                    elif old == "stone": c.set(x, y + h, z, "deepslate[axis=y]" if L.rnd(x + h, z - h, 444) < 0.7 else "cobbled_deepslate")
        if i % 6 == 3 and i > 4: c.set(round(a), y + 3, round(b), "light[level=11,waterlogged=false]")
        if i > n * 0.35 and i % 2: q = (round(a + 1.6 * math.sin(i * 2.4)), round(b + 1.6 * math.cos(i * 2.4))); c.get(q[0], y, q[1]).startswith("podzol") and c.get(q[0], y + 1, q[1]) == air and c.set(q[0], y + 1, q[1], "torchflower")
    p.marks["moon"] = (x0, y0 + 2, z0, 90)


def way_out(c, r):
    """The far end: brick again, and a gate that waits for Fourfolkshire."""
    x0, y = END[0], 65
    for z in range(END[1] + 6, END[1] - 27, -1):
        k = END[1] - z
        for a in range(-5, 6):
            for h in range(-2, 9):
                way = 0 <= h and abs(a) <= 3 and (h < 4 or math.hypot(a, h - 3.5) < 3.4)
                if way: c.set(x0 + a, y + h, z, "air" if k < 22 else "iron_bars" if k == 22 else "polished_blackstone_bricks" if k == 23 else "black_concrete")
                elif k >= 0 or h == -1 or c.get(x0 + a, y + h, z) == "stone": c.set(x0 + a, y + h, z, r.choice(("bricks", "bricks", "mud_bricks", "mossy_stone_bricks", "bricks")))
        if z % 4 == 0 and k < 21: c.set(x0, y + 5, z, "light[level=12,waterlogged=false]")
    c.set(x0 + 3, y + 1, END[1] - 21, "dark_oak_wall_sign[facing=south]", ["To", "Fourfolkshire", "The gate is", "shut for now."])


def show(model, s, turn):
    a = math.radians(turn / 2); return f'{{Tags:["slf.world_part"],item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:town/{model}"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,{math.sin(a):.3f}f,0f,{math.cos(a):.3f}f],right_rotation:[0f,0f,0f,1f],scale:[{s:.2f}f,{s:.2f}f,{s:.2f}f]}}}}'


def tunnel(c, r, ground_at):
    """The way down: steps in a vaulted passage of old brick, with glowing moss, more and more roots towards the hall. It goes north, then turns east."""
    z = MOUTH[1]; y = 95
    def slice_(place, along, tall=9):                          # one step of it: the vault and its brick
        near = min(1.0, max(0, (95 - y) / 24))
        for a in range(-5, 6):
            for h in range(-2, tall):
                x, q = place(a); way = 0 <= h and abs(a) <= 3 and (h < 4 or math.hypot(a, h - 3.5) < 3.4)
                if way: c.set(x, y + h, q, "air")
                elif c.get(x, y + h, q) != "air" or h < 8 and abs(a) < 5: c.set(x, y + h, q, r.choice(("moss_block", TEAL, VIOLET, "dark_oak_wood[axis=y]")) if r.random() < near ** 2 else r.choice(("bricks", "bricks", "mud_bricks", "mossy_stone_bricks", "bricks")))
        if along % 4 == 0: x, q = place(0); c.set(x, y + 5, q, "light[level=12,waterlogged=false]")
    lichen = lambda side: "glow_lichen[down=false," + ",".join(f"{w}={'true' if w == side else 'false'}" for w in ("east", "north", "south")) + f",up=false,waterlogged=false,west={'true' if side == 'west' else 'false'}]"
    while z >= TURN - 3:
        slice_(lambda a: (MOUTH[0] + a, z), z)
        if z % 3 == 0 and z < MOUTH[1] - 1: [c.set(MOUTH[0] + a, y + 1 + (z // 3) % 3, z, lichen("east" if a > 0 else "west")) for a in (-3, 3)]
        if y > FLOOR + 1 and z < MOUTH[1] - 4 and z % 12 < 10:
            for a in range(-3, 4): c.set(MOUTH[0] + a, y - 1, z, "brick_stairs[facing=south]")
            y -= 1
        z -= 1
    for a in range(-5, 6):                                     # the end of it, where it turns
        for h in range(-2, 9): c.set(MOUTH[0] + a, y + h, TURN - 4, r.choice(("bricks", "mud_bricks", "mossy_stone_bricks")))
    x = MOUTH[0] + 4
    while x < FIRST[0] - 40:
        if x > MOUTH[0] + 7 and all(ground_at(x + b, TURN + a) in (FLOOR - 1, FLOOR) for a in (-3, 0, 3) for b in (0, 1, 2)): break
        slice_(lambda a: (x, TURN + a), x); [c.set(x, y + 1 + (x // 3) % 3, TURN + a, lichen("south" if a > 0 else "north")) for a in (-3, 3) if x % 3 == 0]; x += 1
