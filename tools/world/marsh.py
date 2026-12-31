"""The Diremarsh Waste, as the series shows it: level brown mud between banks of pale rock, and horns of rock that curve up like the fins of sharks. A broken boardwalk leads
through it; in the far west lies the Mud Digger's canyon. land.py makes the mud, the pools and the banks (F["bank"] > 0 is rock); everything on them is here."""
from __future__ import annotations
import math, random

import numpy as np

from . import land as L, trees as T, wilds
from .canvas import Frame
from .land import noise

ARENA, FLOOR, LONG = (-600, 232), 40, (64, 26)                 # the Mud Digger's canyon: its middle, the value of canyon() at the foot of its cliffs, and half its length and width
DIG = (-430, 292)                                             # Tomic's dig site, in the eastern reach, south of Secondil
CAMP = (-436, 206)                                            # the Redcaps' camp in the reeds, below Secondil's walls
POOLS = [(-492, 304), (-556, -150), (-654, 122)]              # deep pools, purple with algae
STONE = (("white_terracotta", 38), ("dripstone_block", 28), ("packed_mud", 14), ("tuff", 12), ("granite", 8))          # warm pale rock with brown shadows, as in the anime
DARK = (("dripstone_block", 40), ("tuff", 24), ("andesite", 14), ("stone", 10), ("packed_mud", 12))
PLACES = [(*ARENA, 86), (*DIG, 36), (*CAMP, 24), *((x, z, 24) for x, z in POOLS)]


def off(x, z): return min(math.hypot(x - a, z - b) - r for a, b, r in PLACES)


def horns(land):
    """Every horn of the marsh: (x, z, how wide, how high, which way it curves). The same list for every piece of the map."""
    if "horns" in land.cache: return land.cache["horns"]
    x0, z0, x1, z1 = -756, -144, -252, 396; q = 36; g = [(i, k) for i in range(x0 // q, x1 // q) for k in range(z0 // q, z1 // q)]; u = lambda s: np.array([float(L.rnd(i, k, s)[()] if np.ndim(L.rnd(i, k, s)) == 0 else np.ravel(L.rnd(i, k, s))[0]) for i, k in g])
    X = np.array([i * q for i, _ in g]) + (u(201) * q).astype(int); Z = np.array([k * q for _, k in g]) + (u(202) * q).astype(int); F = land.fields(X[None], Z[None]); f = {k: F[k][0] for k in ("wet", "road", "river", "lake", "bank", "mountain")}; a, b, c = u(203), u(204), u(205); out = []
    for n in range(len(g)):
        x, z = int(X[n]), int(Z[n]); bank = f["bank"][n]
        if f["wet"][n] < 0.75 or f["river"][n] < 26 or f["lake"][n] > -18 or f["mountain"][n] > 6 or off(x, z) < 0 or F["height"][0][n] > 80: continue
        if bank > 0.05 and a[n] < 0.58: w = 6 + 14 * b[n] ** 1.6 * min(1, 0.5 + bank * 2); tall = w * (2.1 + 0.9 * c[n])
        elif bank < 0.02 and a[n] < 0.62: w = 2 + 5.5 * b[n] ** 2.2; tall = w * (1.7 + 1.1 * c[n])
        else: continue
        if f["road"][n] > w * 1.5 + 7: out.append((x, z, w, tall, 6.283 * float(noise(x, z, 260, 206)) + 1.6 * (c[n] - 0.5)))
    land.cache["horns"] = out; return out


def horn(p, x, z, w, tall, turn, base=L.WATER - 2, rock=None):
    """One horn: a broad foot, narrowing in a bow to a point that hangs over."""
    c = p.c; reach = int(w * 2.6) + 3; X0, X1, Z0, Z1 = max(x - reach, c.x0), min(x + reach, c.x1), max(z - reach, c.z0), min(z + reach, c.z1)
    if X0 >= X1 or Z0 >= Z1: return
    gz, gx = np.mgrid[Z0:Z1, X0:X1]; cs, sn = math.cos(turn), math.sin(turn); u = (gx - x) * cs + (gz - z) * sn; v = -(gx - x) * sn + (gz - z) * cs; rib = noise(u, v, max(2.5, w * 0.34), 210, 2); top = int(tall)
    k, i = slice(Z0 - c.z0, Z1 - c.z0), slice(X0 - c.x0, X1 - c.x0); pick = noise(gx, gz, 5, 211) * 0.7
    for y in range(top + 1):
        t = y / tall; r = w * (0.22 * (1 - t) ** 5 + 0.98 * (1 - t) ** 0.95) + (0.55 if t < 0.97 else 0.3); mid = w * (1.45 * t ** 2.1 - 0.15); hit = ((u - mid) / (r * 1.15)) ** 2 + (v / (r * 0.78)) ** 2 < 1 + (0.5 * rib + 0.12 * noise(gx + 3 * y, gz - 2 * y, 6, 212)) * min(1, r / 3)
        if hit.any(): layer = c.a[base + y - c.LOW][k, i]; layer[hit] = (stone(p, gx, gz, base + y, pick) if not rock else np.where(rib + pick > -0.55, c.id(rock[0]), c.id(rock[1])))[hit]


def stone(p, gx, gz, y, pick):
    """The marsh's rock, in slanting bands: pale outside, dark in the Mud Digger's canyon."""
    v = np.clip(0.5 + 0.42 * noise(gx * 0.5 + gz * 0.3, y * 1.4 + gx * 0.35, 6, 213) + 0.3 * pick * 0.6 + 0.1 * (L.rnd(gx + 31 * y, gz, 214) - 0.5), 0, 0.999)
    pale, dark = (np.array([p.c.id(n) for n, _ in s])[np.searchsorted(np.cumsum([w for _, w in s]), v * sum(w for _, w in s), side="right")] for s in (STONE, DARK)); return np.where(canyon(gx, gz) < FLOOR + 26, dark, pale)


def canyon(x, z):
    """The Mud Digger's canyon, long and narrowing to a gap at both ends: how far a spot lies from its middle line, where FLOOR is the foot of the cliffs."""
    x, z = np.asarray(x, float) - ARENA[0], np.asarray(z, float) - ARENA[1]; a, b = np.abs(-0.986 * x + 0.169 * z), np.abs(0.169 * x + 0.986 * z); return FLOOR + np.maximum(b - (LONG[1] - 15 * np.clip(a / LONG[0], 0, 1) ** 2), a - LONG[0])


def shape(p):
    h, F = p.F["height"], p.F; d = lambda s: np.hypot(p.gx - s[0], p.gz - s[1])
    if p.near(*ARENA, 110):                                    # a river of mud between high cliffs that fold like curtains, open where the track comes in and goes out
        q = canyon(p.gx, p.gz); q = q + 2.5 * noise(p.gx, p.gz, 16, 220, 2) - 7 * np.maximum(0, 0.35 - np.abs(noise(p.gx, p.gz, 11, 226))) * L.smooth((FLOOR + 14 - q) / 8); gap = L.smooth((F["road"] - 7 - 3 * noise(p.gx, p.gz, 9, 221)) / 6); wall = (33 + 8 * noise(p.gx, p.gz, 21, 222, 2) + 5 * noise(p.gx, p.gz, 7, 223)) * (0.35 * L.smooth((q - FLOOR) / 4) + 0.65 * L.smooth((q - FLOOR - 4) / 6)) * (1 - L.smooth((q - FLOOR - 22) / 20)); t = L.smooth((FLOOR + 40 - q) / 22)
        h[:] = h * (1 - t) + (L.WATER + np.maximum(wall, 0) * gap) * t; h[q < FLOOR - 1] = L.WATER; F["bank"][:] = np.where(q < FLOOR, -0.1, np.where((t > 0.3) & (gap > 0.2), np.maximum(F["bank"], 0.3), F["bank"])); F["wet"][q < FLOOR + 30] = 1; F["biome"][q < FLOOR + 30] = L.MARSH
    if p.near(*DIG, 60):                                       # level rock, and the hillock the adit goes into
        t = L.smooth((26 - d(DIG)) / 9); h[:] = h * (1 - t) + (L.WATER + 3) * t; q = np.hypot((p.gx - DIG[0]) / 1.35, p.gz - DIG[1] + 19) + 2 * noise(p.gx, p.gz, 7, 224); h[:] = np.where(q < 13, np.maximum(h, L.WATER + 3 + 12 * L.smooth((13 - q) / 9)), h); F["bank"][d(DIG) < 30] = 0.3
    if p.near(*CAMP, 40): t = L.smooth((17 - d(CAMP)) / 6); h[:] = h * (1 - t) + (L.WATER + 1) * t; F["bank"][d(CAMP) < 17] = 0.02
    for s in POOLS:
        if p.near(*s, 40): q = d(s) + 3 * noise(p.gx, p.gz, 10, 225, 2); t = L.smooth((24 - q) / 7); h[:] = h * (1 - t) + L.WATER * t; h[q < 13] = L.WATER - 1; h[q < 10.5] = L.WATER - 4; h[q < 8] = L.WATER - 9; F["bank"][q < 20] = -0.2


def ground(p):
    c, F, h = p.c, p.F, p.h; I = c.id; wet = F["biome"] == L.MARSH
    if not wet.any(): return
    k, i = np.nonzero(wet); X, Z, H = p.gx[k, i], p.gz[k, i], h[k, i]; low = H <= L.WATER; n = noise(X, Z, 11, 230, 2); s = L.rnd(X, Z, 231); road = F["road"][k, i]; pick = noise(X, Z, 5, 211) * 0.7
    for q in range(6): y = H - q; hill = ~low & (y > c.LOW); c.a[y[hill] - c.LOW, k[hill], i[hill]] = stone(p, X[hill], Z[hill], y[hill], pick[hill])
    top = c.a[H - c.LOW, k, i]; top[low] = np.where(0.5 * n[low] + 0.35 * noise(X[low], Z[low], 4, 233) + 0.3 * (s[low] - 0.5) > 0.02, I("soul_soil"), I("mud")); bed = H < L.WATER; algae = noise(X, Z, 15, 232, 2) > 0.22; algae |= np.min([np.hypot(X - a, Z - b) for a, b in POOLS], axis=0) < 14
    top[bed & algae] = np.where(s < 0.6, I("purple_terracotta"), np.where(s < 0.8, I("purple_wool"), I("mud")))[bed & algae];
    steep = np.max(np.abs(np.gradient(h.astype(float))), axis=0)[k, i]; green = ~low & (steep < 1.1) & (n > 0.16); top[green] = np.where(s < 0.7, I("grass_block[snowy=false]"), I("moss_block"))[green]; loose = ~low & (steep < 1.1) & (n < -0.42); top[loose] = np.where(s < 0.5, I("gravel"), I("coarse_dirt"))[loose]
    t = road < 2.6; top[t & ~low] = np.where(s < 0.45, I("gravel"), np.where(s < 0.75, I("coarse_dirt"), I("cobblestone")))[t & ~low]; top[t & low] = I("mud"); c.a[H - c.LOW, k, i] = top; p.free[wet] = False; p.plain[wet & (F["road"] < 3)] = False


def track(p):
    """The boardwalk where the track crosses mud: planks on the mud, with pieces missing where one has to wade."""
    c, F, h = p.c, p.F, p.h; on = (F["biome"] == L.MARSH) & (F["road"] < 1.7) & (h == L.WATER) & (canyon(p.gx, p.gz) > FLOOR + 4); gone = noise(p.gx, p.gz, 17, 240, 2) > 0.16; k, i = np.nonzero(on & ~gone); s = L.rnd(p.gx, p.gz, 241)
    for a, b in zip(k, i):
        if s[a, b] < 0.93: c.a[L.WATER + 1 - c.LOW, a, b] = c.id(("spruce_slab" if s[a, b] < 0.6 else "dark_oak_slab" if s[a, b] < 0.8 else "oak_slab") + "[type=bottom,waterlogged=false]")
    edge = (F["biome"] == L.MARSH) & (F["road"] > 1.9) & (F["road"] < 2.9) & (h == L.WATER) & ~gone & (s > 0.93) & (canyon(p.gx, p.gz) > FLOOR + 4)
    for a, b in zip(*np.nonzero(edge)): c.fill(int(p.gx[a, b]), L.WATER, int(p.gz[a, b]), int(p.gx[a, b]), L.WATER + 1 + (s[a, b] > 0.97), int(p.gz[a, b]), "stripped_spruce_log[axis=y]")


def plants(p):
    """Reeds round the pools, dead trees on the rims of the mud, scrub on the banks."""
    c, F, h = p.c, p.F, p.h; I = c.id; wet = F["biome"] == L.MARSH; pool = wet & (h < L.WATER); by = np.zeros(h.shape, bool)
    for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): by |= np.roll(pool, d, ax)
    by[0] = by[-1] = False; by[:, 0] = by[:, -1] = False; s = L.rnd(p.gx, p.gz, 250); clump = noise(p.gx, p.gz, 13, 251, 2); camp = np.hypot(p.gx - CAMP[0], p.gz - CAMP[1]); k, i = np.nonzero(by & (h == L.WATER) & wet & (clump > -0.1) & (s < 0.62) & (F["road"] > 3) & (camp > 11))
    for a, b in zip(k, i):
        y = L.WATER + 1 - c.LOW
        if c.a[y - 1, a, b] in (I("mud"), I("soul_soil")) and not c.a[y:y + 4, a, b].any(): c.a[y:y + 2 + int(s[a, b] * 4.8), a, b] = I("sugar_cane[age=0]")
    over = lambda q: c.a[h + q - c.LOW, *np.indices(h.shape)]; top = over(0); bare = wet & (over(1) == 0) & (over(2) == 0) & p.plain; soil = bare & np.isin(top, [I("grass_block[snowy=false]"), I("moss_block"), I("coarse_dirt")]); low = bare & (h == L.WATER) & np.isin(top, [I("mud"), I("soul_soil")]) & (F["road"] > 3.5) & (canyon(p.gx, p.gz) > FLOOR)
    for where, name in ((soil & (s > 0.95), "short_dry_grass"), (soil & (s > 0.90) & (s <= 0.95), "short_grass"), (soil & (s > 0.84) & (s <= 0.90), "bush"), (soil & (s > 0.82) & (s <= 0.84), "firefly_bush"), (soil & (s < 0.3), "short_grass"), (low & (clump > 0.25) & (s > 0.90), "short_grass"), (low & (s > 0.997), "brown_mushroom")): a, b = np.nonzero(where & (over(1) == 0)); c.a[h[a, b] + 1 - c.LOW, a, b] = I(name)
    tall = low & (clump > 0.3) & (s > 0.62) & (s < 0.82) & (over(1) == 0); a, b = np.nonzero(tall)
    for q, half in ((1, "lower"), (2, "upper")): c.a[h[a, b] + q - c.LOW, a, b] = I(f"tall_grass[half={half}]")
    x0, z0, x1, z1 = p.box
    for gx in range(x0 // 19, x1 // 19 + 1):
        for gz in range(z0 // 19, z1 // 19 + 1):
            r = random.Random(gx * 91193 + gz); x, z = gx * 19 + r.randrange(19), gz * 19 + r.randrange(19)
            if not p.holds(x, z) or not p.holds(x - 1, z - 1): continue
            a, b = p.ix(x, z); m = float(F["bank"][b, a])
            if wet[b, a] and -0.2 < m < 0.12 and h[b, a] >= L.WATER and F["road"][b, a] > 6 and r.random() < 0.5 and off(x, z) > -8 and c.get(x, int(h[b, a]) + 1, z) in ("air", "short_grass"): dead(c, x, int(h[b, a]) + 1, z, r)


def limb(c, a, b, name):
    """A branch whose blocks all touch by their sides."""
    n = 4 * max(1, *(abs(q - p) for p, q in zip(a, b))); last = tuple(a)
    for i in range(n + 1):
        q = tuple(round(p + (e - p) * i / n) for p, e in zip(a, b))
        for ax in (1, 0, 2):
            if q[ax] != last[ax]: last = tuple(q[v] if v == ax else last[v] for v in range(3)); T.wood(c, *last, f"{name}[axis={'xyz'[ax]}]")


def dead(c, x, y, z, r):
    """A bare, twisted tree."""
    name = r.choice(("dark_oak_wood", "dark_oak_wood", "spruce_wood")); tall = r.randint(5, 10); a = r.uniform(0, 6.28); q = [x + 0.0, y - 1.0, z + 0.0]; way = [0.16 * math.cos(a), 1, 0.16 * math.sin(a)]; spine = []
    for _ in range(tall + 1):
        spine.append(tuple(q)); T.wood(c, *(round(v) for v in q), f"{name}[axis=y]"); way[0] += r.uniform(-0.28, 0.28); way[2] += r.uniform(-0.28, 0.28); q = [q[0] + way[0], q[1] + 1, q[2] + way[2]]
        if len(spine) > 1: limb(c, tuple(round(v) for v in spine[-2]), tuple(round(v) for v in spine[-1]), name)
    for i in range(r.randint(3, 5)):
        s = spine[r.randint(tall // 2, tall)]; b = r.uniform(0, 6.28); n = r.uniform(2.2, 4.2); e = (s[0] + n * math.cos(b), s[1] + r.uniform(0.6, 2.6), s[2] + n * math.sin(b)); limb(c, tuple(round(v) for v in s), tuple(round(v) for v in e), name)
        if r.random() < 0.6: limb(c, tuple(round(v) for v in e), (round(e[0] + r.uniform(-1.5, 1.5)), round(e[1] + r.uniform(1, 2.5)), round(e[2] + r.uniform(-1.5, 1.5))), name)
    for b in range(4):
        if r.random() < 0.7: T.wood(c, x + (1, 0, -1, 0)[b], y, z + (0, 1, 0, -1)[b], f"{name}[axis=y]")


def cliffs(p):
    """Green on the canyon's walls, and rocks to stand on in its mud."""
    c, (x, z) = p.c, ARENA; r = random.Random(5); spot = lambda a, b: (x + round(-0.986 * a + 0.169 * b), z + round(0.169 * a + 0.986 * b)); wide = lambda a: LONG[1] - 15 * (a / LONG[0]) ** 2
    for i, (a, s, w) in enumerate(((-48, 1, 2.6), (-30, -1, 3.4), (-14, 1, 3.8), (4, -1, 3.0), (20, 1, 3.4), (34, -1, 3.2), (50, 1, 2.4), (10, 1, 2.6))): X, Z = spot(a, s * (wide(a) - 4)); horn(p, X, Z, w, 4 + 2 * (i % 3), a + 0.6)
    for a, b in ((-44, -2), (-24, 4), (8, -5), (30, 6), (-6, 9), (44, -3)):            # low rocks to climb on in the open mud, set into it
        X, Z = spot(a, b); rock = "andesite" if a % 4 else "stone"; T.blob(c, X, L.WATER + 1, Z, 1.8, 0.8, rock, a + 90)
        for u in range(-3, 4):
            for v in range(-3, 4):
                if math.hypot(u, v) < 2.5 + 0.8 * L.rnd(X + u, Z + v, 227): c.set(X + u, L.WATER, Z + v, rock)
    for _ in range(420):                                       # bushes and moss on every ledge
        a, q = r.uniform(-LONG[0], LONG[0]), r.uniform(0, 17); X, Z = spot(a, (wide(a) + q) * r.choice((-1, 1))); s, e = r.uniform(1.1, 2.2), r.randrange(1 << 30)
        if p.holds(X - 3, Z - 3) and p.holds(X + 3, Z + 3) and p.F["road"][p.ix(X, Z)[::-1]] > 11: T.blob(c, X, int(p.h[p.ix(X, Z)[::-1]]) + (1 if e % 4 else 0), Z, s, 1.1, ("moss_block", "azalea_leaves", "oak_leaves", "azalea_leaves", "moss_block")[e % 5], e)


def dig(p):
    """Tomic's dig: an adit into the hillock, his cart, his fire. He is gone."""
    f = Frame(p.c, DIG[0], L.WATER + 4, DIG[1], 0)
    for z in range(-26, -4):
        for x in (-1, 0, 1):
            for y in range(3): f.set(x, y, z, "air")
            f.set(x, -1, z, "gravel" if (x + z) % 3 else "cobblestone")
        if z % 4 == 1:
            for x in (-2, 2): f.fill(x, 0, z, x, 2, z, "stripped_spruce_log[axis=y]")
            f.fill(-2, 3, z, 2, 3, z, "stripped_spruce_log[axis=x]")
        f.set(0, 0, z, "rail[shape=north_south,waterlogged=false]") if z > -24 else None
    f.fill(-2, 0, -27, 2, 3, -27, "tuff"); f.set(1, 2, -12, "lantern[hanging=true]"); f.set(-1, 2, -20, "soul_lantern[hanging=true]"); [f.set(0, 0, z, "rail[shape=north_south,waterlogged=false]") for z in range(-8, -2)]
    for x, y, z, b in ((3, 0, -5, "barrel[facing=up]"), (4, 0, -5, "barrel[facing=south]"), (3, 1, -5, "lantern[hanging=false]"), (-5, 0, -4, "raw_iron_block"), (-6, 0, -4, "cobblestone"), (-5, 0, -5, "cobblestone"), (-6, 0, -5, "gravel"), (-5, 1, -5, "gravel"), (4, 0, 2, "campfire[lit=false,facing=south,signal_fire=false,waterlogged=false]"), (6, 0, 1, "stripped_spruce_log[axis=z]"), (6, 0, 2, "stripped_spruce_log[axis=z]"), (3, 0, 5, "stripped_spruce_log[axis=x]"), (4, 0, 5, "stripped_spruce_log[axis=x]"), (-4, 0, 4, "crafting_table"), (-1, 0, -2, "cauldron")): f.set(x, y, z, b)
    for z in range(3, 8):                                      # his tent
        for d in range(3): f.set(-8 - d, 2 - d, z, "brown_wool"); f.set(-8 + d, 2 - d, z, "brown_wool")
    f.fill(-9, 0, 7, -7, 1, 7, "brown_wool"); f.set(-8, 0, 5, "white_carpet"); f.set(-8, 0, 6, "white_wool")
    f.fill(1, 0, 11, 1, 2, 11, "spruce_fence"); f.set(1, 2, 11, "stripped_spruce_log[axis=x]"); f.set(1, 2, 12, "spruce_wall_sign[facing=south]", ["Tomic's dig", "Garren's ore.", "Hands off!"])
    p.marks["miner"] = (DIG[0], L.WATER + 4, DIG[1] + 1, 0)


def redcaps(p):
    f = Frame(p.c, CAMP[0], L.WATER + 2, CAMP[1], 1)
    for x, z in ((-7, -3), (6, -5)):
        for d in range(3):
            for q in range(4): f.set(x - d, 2 - d, z + q, "red_wool" if (q + d) % 3 else "brown_wool"); f.set(x + d, 2 - d, z + q, "red_wool" if (q + d) % 3 else "brown_wool")
    f.set(0, 0, -1, "campfire[lit=true,facing=south,signal_fire=false,waterlogged=false]"); f.fill(-3, 0, -6, -3, 3, -6, "dark_oak_fence"); f.set(-3, 3, -5, "red_wall_banner[facing=south]"); f.set(-3, 4, -6, "skeleton_skull[powered=false,rotation=0]")
    for x, z in ((-9, 5), (-5, 8), (0, 9), (5, 8), (9, 4), (10, -1), (-10, 0)): f.fill(x, 0, z, x, 1 + (x % 2), z, "dark_oak_log[axis=y]"); f.set(x, 2 + (x % 2), z, "dark_oak_fence")
    for x, z, b in ((3, 3, "barrel[facing=up]"), (4, 3, "hay_block[axis=x]"), (-3, 4, "bone_block[axis=x]")): f.set(x, 0, z, b)
    p.marks["redcaps"] = (CAMP[0], L.WATER + 2, CAMP[1] + 3, 0)


SIGNS = [(-532, 57, "e", ["Diremarsh", "Waste", "Stay on rock", "or planks"]), (-514, 224, "e", ["The canyon", "MUD DIGGER", "Not alone!"]), (-678, 176, "s", ["Thirdrema", "Its great gate", "is just ahead"])]


def veins(p):
    """Where ore grows: rock with free air over it, out of the mud. Gray everywhere, silver farther from the track, fossils by the deep pools and far out. (kind, x, y, z) of the block that becomes the vein."""
    c, h, F = p.c, p.h, p.F; q = 44; x0, z0, x1, z1 = p.box; rock = [c.id(n) for n, _ in STONE[:4]]
    for gx in range(x0 // q, x1 // q + 1):
        for gz in range(z0 // q, z1 // q + 1):
            r = random.Random(gx * 7703 + gz * 13); spots = [(gx * q + r.randrange(q), gz * q + r.randrange(q)) for _ in range(90)]; kind = r.random(); lot = r.random()
            if not (p.holds(gx * q - 2, gz * q - 2) and p.holds(gx * q + q + 2, gz * q + q + 2)): continue             # (another tile has all of it)
            for x, z in spots:
                i, k = p.ix(x, z); y = int(h[k, i]); road = float(F["road"][k, i]); a = c.a[:, k, i]
                if F["biome"][k, i] != L.MARSH or y < L.WATER + 1 or y > 82 or road < 6 or off(x, z) < -30 or a[y - c.LOW] not in rock or a[y + 1 - c.LOW:y + 4 - c.LOW].any() or np.ptp(h[k - 1:k + 2, i - 1:i + 2]) > 2: continue
                near = min(math.hypot(x - a, z - b) for a, b in POOLS)
                if lot < (0.75 if road < 150 else 0.55): p.veins.append(("fossil" if near < 60 or (road > 90 and kind < 0.3) else "silver" if road > 40 and kind < 0.45 else "gray", x, y, z))
                break


def build(p):
    if not (p.F["biome"] == L.MARSH).any(): return
    for q in horns(p.land): horn(p, *q)
    if p.near(*ARENA, 40): cliffs(p)
    if p.near(*ARENA, -44): p.marks["digger"] = (ARENA[0], L.WATER + 1, ARENA[1], 0)
    track(p)
    if p.near(*DIG, -28): dig(p)
    if p.near(*CAMP, -14): redcaps(p)
    for x, z, way, words in SIGNS:
        if p.near(x, z, -3): wilds.sign(p, x, z, way, words)
    plants(p); veins(p)
