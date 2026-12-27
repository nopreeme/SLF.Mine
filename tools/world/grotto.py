"""The Prismatic Forest Grotto, between Thirdrema and Fourfolkshire: a forest of giant trunks in a cavern like a maze, flowers on every wall (after the anime and the
manga's Strategy Forum). So far the way down from Thirdrema's north gate and the first hall; the gate stays shut until the whole way is there."""
from __future__ import annotations
import math, random

import numpy as np

from . import houses as B, land as L, trees as T
from .land import noise, smooth

GATE = (-2607, 138); FLOOR, TOP = 70, 122                      # the north gate (thirdrema.GATES); the ground of the hall, the highest its roof gets
MID, SIZE = (-2607, 0), (64, 56)                               # the first hall
RED, PALE = "waxed_exposed_copper_grate", "waxed_weathered_copper_grate"; VIOLET, TEAL, PINK, GOLD, CAP = "waxed_oxidized_copper", "waxed_chiseled_copper", "waxed_exposed_chiseled_copper", "waxed_weathered_chiseled_copper", "waxed_oxidized_chiseled_copper"          # (their looks: tools/gen_town.py)
# the trunks: x and z from the middle of the hall, thickness, lean at the top
TRUNKS = [(-26, 26, 7.5, (-4, 3)), (22, 24, 6.5, (5, 2)), (-14, -6, 6, (-3, -4)), (17, -4, 8.5, (3, 2)), (-41, -2, 7, (-5, 0)), (43, 8, 6.5, (5, 3)), (-30, -31, 8, (-3, -4)), (4, -33, 6, (2, -3)), (34, -30, 7.5, (4, -4)), (-52, 25, 6, (-3, 4)), (50, -16, 6, (6, -2))]
TOADSTOOLS = [(-8, 17, 13, 7), (31, 9, 9, 5), (-27, -14, 8, 4.5), (10, -19, 15, 8), (-36, 15, 6, 3.5), (-15, 37, 5, 3)]          # big mushrooms: where, how high, how wide


def build(p):
    c = p.c; r = random.Random(47); x0, z0 = MID[0] - 84, MID[1] - 76; x1, z1 = MID[0] + 85, GATE[1] - 3
    if not (p.holds(x0, z0) and p.holds(x1, z1)): return
    lo, hi = FLOOR - 8, TOP + 8; Y, Z, X = np.mgrid[lo:hi, z0:z1, x0:x1]; X, Z = X.astype(float), Z.astype(float); u, w = X - MID[0], Z - MID[1]; I = c.id
    wob = noise(X + 1.3 * Y, Z - 0.9 * Y, 19, 401, 3); fine = noise(X + 2 * Y, Z + 1.7 * Y, 6, 402, 2)
    ground = FLOOR + 1.8 * noise(X, Z, 21, 403, 2) + 5 * smooth((np.hypot(u / SIZE[0], w / SIZE[1]) - 0.72) / 0.3); ground = FLOOR + (ground - FLOOR) * np.where(w > 25, smooth((np.abs(u) - 5) / 8), 1); up = (Y - ground)          # level where the tunnel comes in
    q = np.hypot(u / SIZE[0], w / SIZE[1]) + 0.17 * wob + 0.05 * fine; roof = FLOOR + 47 * np.sqrt(np.clip(1.02 - q ** 2, 0, 1)) + 5 * wob; hollow = (q < 1) & (up > 0) & (Y < np.minimum(roof, TOP))
    t = np.clip(up / 44, 0, 1.2); wood = np.zeros(hollow.shape, bool)
    for a, b, thick, (la, lb) in TRUNKS:                       # each one wider at its foot and under the roof, with ridges that run into roots
        A, C = u - a - la * t, w - b - lb * t; turn = np.arctan2(C, A); wide = thick * (0.74 + 1.0 * np.exp(-up / 5.0) + 1.1 * np.clip(t - 0.55, 0, 1) ** 1.6) * (1 + 0.13 * np.sin(5 * turn + a + up / 13) + 0.08 * np.sin(9 * turn - up / 9)); wood |= np.hypot(A, C) + 0.8 * fine < wide
    n = len(TRUNKS); rr = random.Random(5)
    for i in range(16):                                        # boughs between them, high up; roots across the ground
        a, b = TRUNKS[i % n], TRUNKS[(i * 3 + 2) % n]; high = i < 11
        if a is b or math.dist(a[:2], b[:2]) > (56 if high else 40): continue
        h0, h1, sag, th = (rr.uniform(22, 38), rr.uniform(22, 38), rr.uniform(3, 9), rr.uniform(1.5, 2.8)) if high else (0.5, 0.5, -rr.uniform(-1, 2), 1.5)
        k = np.array([(a[0] + (b[0] - a[0]) * s + 4 * math.sin(3 * s + i), a[1] + (b[1] - a[1]) * s, FLOOR + h0 + (h1 - h0) * s + sag * math.sin(math.pi * s)) for s in np.linspace(0, 1, 26)])
        for px, pz, py in k:
            s = np.s_[max(int(py - lo) - 4, 0):int(py - lo) + 5, max(int(pz + MID[1] - z0) - 4, 0):int(pz + MID[1] - z0) + 5, max(int(px + MID[0] - x0) - 4, 0):int(px + MID[0] - x0) + 5]; wood[s] |= (u[s] - px) ** 2 + (w[s] - pz) ** 2 + (Y[s] - py) ** 2 < th * th
    air = hollow & ~wood
    # ---- the rock round it: never thinner than eight blocks
    V = c.a[lo - c.LOW:hi - c.LOW, z0 - c.z0:z1 - c.z0, x0 - c.x0:x1 - c.x0]; shell = hollow.copy()
    for ax in range(3):
        for s in range(1, 8): shell[tuple(slice(s, None) if i == ax else slice(None) for i in range(3))] |= hollow[tuple(slice(None, -s) if i == ax else slice(None) for i in range(3))]; shell[tuple(slice(None, -s) if i == ax else slice(None) for i in range(3))] |= hollow[tuple(slice(s, None) if i == ax else slice(None) for i in range(3))]
    V[shell & ((V == 0) | ~np.isin(V, [0]))] = I("stone"); V[hollow] = I("dark_oak_wood[axis=y]"); V[air] = 0
    # ---- skins: moss, bark and flowers in patches of one colour each
    def beside(m, *steps):
        o = np.zeros(m.shape, bool)
        for d, s in steps: o |= np.roll(m, s, d) & True
        return o
    sides = ((1, 1), (1, -1), (2, 1), (2, -1)); wall = ~air & beside(air, *sides); under = ~air & np.roll(air, 1, 0); floor = ~air & np.roll(air, -1, 0); wall[[0, -1]] = under[[0, -1]] = floor[[0, -1]] = False
    skin = wall | under; hue = noise(X * 0.9 + 0.35 * Y, Z * 0.9 - 0.35 * Y, 15, 404, 2); lush = noise(X + 0.4 * Y, Z + 0.6 * Y, 8, 405, 2) + 0.28 * noise(X + 3 * Y, Z - 3 * Y, 3, 406); dice = L.rnd((X * 731 + Y * 57).astype(int), (Z * 911 + Y * 13).astype(int), 407)
    V[skin] = np.where(lush < -0.28, I("dark_oak_wood[axis=y]"), np.where(dice < 0.5, I("moss_block"), I("dark_oak_wood[axis=y]")))[skin]
    flower = skin & (lush > -0.12) & (dice < 0.94) & (up < 44); names = [TEAL, VIOLET, PINK, GOLD]; pick = np.digitize(hue + 0.5 * (dice - 0.43), (-0.26, 0.04, 0.3)); V[flower] = np.array([I(s) for s in names])[pick][flower]
    fuzz = air & beside(flower, *sides) & (dice < 0.16) & (up > 2); V[fuzz] = np.where(hue > 0.04, I("flowering_azalea_leaves[persistent=true,distance=7]"), I("azalea_leaves[persistent=true,distance=7]"))[fuzz]
    V[floor] = np.where(dice < 0.42, I("moss_block"), I("grass_block[snowy=false]"))[floor]
    # ---- light from behind: tall red and pale green clefts in the outer wall
    for i, (deg, red) in enumerate(((20, 1), (62, 0), (100, 1), (148, 0), (200, 1), (238, 0), (262, 1), (290, 0), (325, 1), (350, 0))):
        g = math.radians(deg); dx, dz = math.cos(g), math.sin(g); along = (u / SIZE[0]) * dx + (w / SIZE[1]) * dz; off = np.abs((w * dx - u * dz)); tall = 26 + 5 * (i % 3); wide = 5.5 * np.clip(1 - up / tall, 0, 1) ** 0.6 + 0.6 * fine
        m = wall & ~wood & (along > 0.45) & (off < wide) & (up < tall) & (up > 1); V[m] = np.where(dice[m] < 0.1, I("mangrove_roots[waterlogged=false]") if red else I("mangrove_wood[axis=y]"), I(RED) if red else I(PALE))
        for ax, s in sides: b = np.roll(m, s, ax) & ~air & ~m; V[b] = I("shroomlight") if red else I("verdant_froglight[axis=y]")
    # ---- the ground: a carpet of flowers, thinner on the way through
    over = air & np.roll(floor, 1, 0); way = np.abs(u - 9 * np.sin(w / 15.0)) < 2.6; d2 = L.rnd(X.astype(int), Z.astype(int), 408); bed = noise(X, Z, 9, 409, 2); four = lambda s: [I(f"{s}[flower_amount={a},facing={f}]") for a in (3, 4) for f in ("north", "south", "east", "west")]
    small = [I(s) for s in ("allium", "pink_tulip", "orange_tulip", "red_tulip", "azure_bluet", "cornflower", "blue_orchid", "lily_of_the_valley")]; petals, wilds_ = four("pink_petals"), four("wildflowers"); ps = np.clip((bed + 1) * 4 + 2 * (d2 - 0.5), 0, 7.99).astype(int); k8 = (d2 * 7919 % 8).astype(int)
    V[over & (d2 < 0.92)] = np.where(way, I("short_grass"), np.where(d2 < 0.3, np.array(small)[ps], np.where(d2 < 0.56, np.array(petals)[k8], np.where(d2 < 0.8, np.array(wilds_)[k8], I("short_grass")))))[over & (d2 < 0.92)]; V[over & way & (d2 > 0.4)] = 0
    tops = {(int(a), int(b)): int(y) + lo for y, b, a in zip(*np.nonzero(floor))}; ground_at = lambda x, z: tops.get((x - x0, z - z0))
    solid = lambda x, y, z: c.get(x, y, z) in (VIOLET, TEAL, PINK, GOLD, "moss_block", "dark_oak_wood[axis=y]"); free = lambda x, y, z: not c.get(x, y, z).startswith(("dark_oak", "moss_block", "stone", "waxed", "grass_block"))
    # ---- big mushrooms, and shelves of them up the trunks
    for a, b, high, wide in TOADSTOOLS:
        x, z = MID[0] + a, MID[1] + b; y = ground_at(x, z)
        if y is None: continue
        s = 1 if wide < 5 else 2
        for h in range(-1, high + 1):
            e = s * (1.25 if h < 2 else 1 if h < high - 3 else 1.15)
            for i in range(-3, 4):
                for k in range(-3, 4):
                    if math.hypot(i, k) <= e: c.set(x + i + round(1.5 * math.sin(h / high * 1.6)), y + h, z + k, "bone_block[axis=y]")
        x += 1; R = math.ceil(wide) + 1
        for i in range(-R, R + 1):
            for k in range(-R, R + 1):
                e = math.hypot(i, k)
                if e > wide + 0.3: continue
                top = 1 + round((wide * 0.34) * math.sqrt(max(0, 1 - (e / (wide + 0.5)) ** 2)))
                for h in range(0, top + 1):
                    if free(x + i, y + high + h, z + k): c.set(x + i, y + high + h, z + k, CAP if h or e > wide - 1 else "pearlescent_froglight[axis=y]" if (i + 2 * k) % 5 == 0 and e > s + 1 else "calcite")
    n = 0
    for _ in range(9000):                                      # shelves of them up the trunks and walls, a few above one another
        x, y, z = r.randint(x0 + 4, x1 - 5), FLOOR + int(3 + 28 * r.random() ** 1.5), r.randint(z0 + 4, z0 + 146)
        if n > 210 or not solid(x, y, z): continue
        side = [d for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if c.get(x + d[0], y, z + d[1]) == "air"]
        if len(side) != 1: continue
        (dx, dz), = side; s = r.uniform(1.6, 4.6)
        for step in range(r.randint(1, 4)):
            if not solid(x, y + 2 * step, z): break
            j = r.uniform(-0.8, 0.8); c.props.append((x + 0.5 + dx * (0.4 + s * 0.3) + (j if dz else 0), y + 2 * step + 0.5, z + 0.5 + dz * (0.4 + s * 0.3) + (j if dx else 0), show(r.choice(("shelf_mushroom", "shelf_mushroom", "shelf_mushroom_pale")), s, r.uniform(0, 180)), "item_display")); n += 1; s *= r.uniform(0.6, 0.95)
    for _ in range(900):                                       # vines of root and moss from the boughs and the roof
        x, y, z = r.randint(x0 + 4, x1 - 5), r.randint(FLOOR + 18, TOP), r.randint(z0 + 4, z0 + 146)
        if c.get(x, y, z) == "air" and solid(x, y + 1, z):
            n = r.randint(2, 11)
            for h in range(n):
                if c.get(x, y - h, z) != "air" or c.get(x, y - h - 1, z) != "air": break
                c.set(x, y - h, z, f"pale_hanging_moss[tip={'true' if h == n - 1 else 'false'}]" if x % 3 else "mangrove_roots[waterlogged=false]" if h < n // 2 else "hanging_roots[waterlogged=false]" if h == n // 2 else "air")
    for _ in range(150):                                       # flowers as large as a table
        x, z = r.randint(x0 + 6, x1 - 7), r.randint(z0 + 6, z0 + 144); y = ground_at(x, z)
        if y is None or not all(free(x + a, y + 1, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) or abs(x - MID[0] - 9 * math.sin((z - MID[1]) / 15)) < 4: continue
        s = r.uniform(3.2, 6); c.props.append((x + 0.5, y + 0.95 + s / 2, z + 0.5, show("giant_flower_" + r.choice(("pink", "pink", "magenta", "orange")), s, r.uniform(0, 360)), "item_display"))
    # ---- soft light everywhere, brighter low down, so that no monsters of the plain world appear
    a = c.a[lo - c.LOW:hi - c.LOW, z0 - c.z0:z1 - c.z0, x0 - c.x0:x1 - c.x0]; near = (a == 0) & hollow; lit = near & (Y % 5 == 0) & (X % 5 == 0) & (Z % 5 == 0); a[lit] = np.where(up < 20, I("light[level=15,waterlogged=false]"), I("light[level=12,waterlogged=false]"))[lit]
    tunnel(c, r, ground_at); k, i = np.nonzero(hollow.any(axis=0)); g = p.F.setdefault("under", np.full(p.h.shape, -1)); g[k + z0 - p.box[1], i + x0 - p.box[0]] = L.GROTTO; p.F["lid"] = 128
    for z in range(GATE[1] - 90, GATE[1] - 6): g[z - p.box[1], GATE[0] - 6 - p.box[0]:GATE[0] + 7 - p.box[0]] = L.GROTTO


def show(model, s, turn):
    a = math.radians(turn / 2); return f'{{Tags:["slf.world_part"],item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:town/{model}"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,{math.sin(a):.3f}f,0f,{math.cos(a):.3f}f],right_rotation:[0f,0f,0f,1f],scale:[{s:.2f}f,{s:.2f}f,{s:.2f}f]}}}}'


def tunnel(c, r, ground_at):
    """The way down: steps in a vaulted passage of old brick, with glowing moss, more and more roots towards the hall."""
    x0, z = GATE[0], GATE[1] - 4; y = 107
    while z > MID[1] + 30:
        if y == FLOOR + 1 and all(ground_at(x0 + a, z - b) in (FLOOR - 1, FLOOR) for a in (-3, 0, 3) for b in (0, 1, 2)): break
        near = min(1.0, max(0, (107 - y) / 34))
        for a in range(-5, 6):
            for h in range(-2, 9):
                way = 0 <= h and abs(a) <= 3 and (h < 4 or math.hypot(a, h - 3.5) < 3.4)
                if way: c.set(x0 + a, y + h, z, "air")
                else: c.set(x0 + a, y + h, z, r.choice(("moss_block", TEAL, VIOLET, "dark_oak_wood[axis=y]")) if r.random() < near ** 2 else r.choice(("bricks", "bricks", "mud_bricks", "mossy_stone_bricks", "bricks")))
        for a in (-3, 3):
            if z % 3 == 0: c.set(x0 + a, y + 1 + (z // 3) % 3, z, f"glow_lichen[down=false,east={'true' if a > 0 else 'false'},north=false,south=false,up=false,waterlogged=false,west={'true' if a < 0 else 'false'}]")
        if z % 4 == 0: c.set(x0, y + 5, z, "light[level=12,waterlogged=false]")
        if y > FLOOR + 1 and z < GATE[1] - 9 and z % 12 < 10:
            for a in range(-3, 4): c.set(x0 + a, y - 1, z, "brick_stairs[facing=south]")
            y -= 1
        z -= 1
