"""Rabituza, the rabbits' kingdom, after the anime's pictures: a round town in the forest, a straight avenue from the outer gate to the inner wall, behind
it the giant tree with Vysache's palace (tools/gen_palace.py), the Vorpal Colosseum in a hill to the left, white rabbit towers to the right.

It stands on no road: only the magic doors lead here (slf:town/magic_door). Where it lies is not on the owner's map either; it has a spot of its own far out
in the southern sea. Positions are counted from the middle of the town (u to the east, v to the south)."""
from __future__ import annotations
import functools, math, random

import numpy as np

from . import houses as B, trees as T, weathered as W
from .canvas import Canvas, Frame, HOLDS
from .land import RABITUZA, noise, smooth

MID = (4096, 7168); G = 70                                     # the middle of the town; the ground (people stand on 71)
AREA = (MID[0] - 320, MID[1] - 320, MID[0] + 320, MID[1] + 320); BOX = (MID[0] - 192, MID[1] - 192, MID[0] + 191, MID[1] + 191); HEART = (MID[0], G + 1, MID[1])
ROUND = 181; TREE = (0, -100); HILL = 7; WALL = 78; ARENA = (-98, 22); BOWL = 70; SAND = 27.5                   # the town; the tree, on its rise, with the wall round it; the colosseum: its hill, its floor
AVENUE = 8; MAIN = 5; LANE = 3
# side, middle line (v), how far and how fast it winds, half width
LANES = [("e", 62, 0, 1, MAIN), ("e", 30, 3, 60, LANE), ("e", -4, 4, 50, LANE), ("e", -42, 4, 44, LANE), ("e", -78, 3, 40, LANE), ("e", -112, 3, 36, LANE), ("e", 95, 4, 48, LANE), ("e", 128, 3, 40, LANE), ("e", 158, 2, 40, LANE),
         ("w", 104, 4, 52, LANE), ("w", 136, 3, 44, LANE), ("w", 163, 1, 40, LANE), ("w", -64, 4, 40, LANE), ("w", -98, 3, 36, LANE), ("w", -130, 2, 30, LANE)]
TOWERS = [(52, -12, "plain", 1.0), (112, 44, "carrot", 1.0), (-150, -84, "small", 0.62), (-66, 150, "small", 0.62), (150, -62, "small", 0.62)]
TREES = [(47, -72, "rabbit"), (30, 14, "rabbit"), (-128, 122, "rabbit"), (92, -20, "carrot")]
PUMPKIN = (-22, 136); INN = (23, 55); PEATZ = (30, 69); DOOR_IN = (INN[0] - 6, G + 1, INN[1] - 5)                 # the inn: the middle of its front; the magic door hangs on the wall of its room
RED = "waxed_oxidized_cut_copper"; BEAM = "stripped_dark_oak_log"; B.TILES["t_rose"] = (RED, RED)
KINDS = {                                                      # wall: the foot, the ground floor, the upper floor, the gable
    "stone": ("slf:dark_boards", "slf:tan_flagstones", "slf:grey_house_bricks", "waxed_oxidized_copper_grate"), "cream": ("slf:white_town_bricks", "slf:cream_plaster", "slf:cream_plaster", "slf:cream_plaster"),
    "grey": ("slf:grey_house_bricks",) * 4, "tan": ("slf:dark_boards", "slf:cream_plaster", "waxed_oxidized_copper_grate", "waxed_oxidized_copper_grate"), "flag": ("slf:tan_flagstones", "slf:tan_flagstones", "slf:cream_plaster", "slf:cream_plaster")}
ROOMS = ("home", "home", "home", "home", "florist", "bakery", "fruits", "clothes", "potions", "lamps", "tools", "maps")
FIXED = [("rabbit", INN[0] + 3, INN[1] - 3, "s"), ("rabbit", PEATZ[0], PEATZ[1] + 1, "n"), ("rabbit", 4, -14, "s"), ("rabbit", -4, -14, "s"), ("rabbit", 3, 172, "s"), ("rabbit", ARENA[0] + 76, ARENA[1] - 5, "e"), ("rabbit", ARENA[0] + 1, ARENA[1] - 33, "s"), ("rabbit", ARENA[0] - 1, ARENA[1] - 34, "s")]


def lane(q, u): _, v, amp, size, _ = q; return v + amp * np.sin(np.asarray(u, float) / size + v)
def far(u, v, at): return np.hypot(np.asarray(u, float) - at[0], np.asarray(v, float) - at[1])


@functools.lru_cache(None)
def plan():
    """The streets (1 paving, 2 kerb, 3 the avenue) over the box -192..191, what is taken, and every house: u, v of its door, way, width, depth, floors, kind, roof, rooms, seed."""
    n = 384; u, v = np.meshgrid(np.arange(n) - 192, np.arange(n) - 192); town = far(u, v, (0, 0)); tree, arena = far(u, v, TREE), far(u, v, ARENA); ways = np.zeros((n, n), np.uint8); ok = (town < ROUND) & (tree > WALL + 3) & (arena > BOWL + 1)
    for q in LANES: d = np.abs(v - lane(q, u)); on = (u > 0) == (q[0] == "e"); ways[on & (d < q[4] + 0.5)] = 1; ways[on & (d >= q[4] + 0.5) & (d < q[4] + 1.5) & (ways == 0)] = 2
    for d, w in ((np.abs(tree - WALL - 7), LANE), (np.abs(town - 172), LANE)): ways[d < w + 0.5] = 1; ways[(d >= w + 0.5) & (d < w + 1.4) & (ways == 0)] = 2
    ways[~ok] = 0; a = np.abs(u); av = (v > -26) & (v < 192); ways[av & (a <= AVENUE + 2)] = 2; ways[av & (a <= AVENUE - 1)] = 3; free = ok & (ways == 0) & (town < ROUND - 3)
    path = (np.abs(v - ARENA[1]) <= 3) & (u > ARENA[0] + BOWL - 2) & (u < 0) | (np.abs(u - ARENA[0]) <= 3) & (v > ARENA[1] + BOWL - 2) & (v < 104); ways[path & (ways == 0)] = 1; free &= ~path
    for x, z, _, k in TOWERS: free &= far(u, v, (x, z)) > 11 * k + 3; m = (far(u, v, (x, z)) < 11 * k + 1) & (ways == 0); ways[m] = 1
    for x, z, _ in TREES: free &= far(u, v, (x, z)) > 6
    free &= far(u, v, PUMPKIN) > 7; r = random.Random(41); H = []
    def fits(a, b, way, w, d, side):
        s = 1 if way in "se" else -1; g = 0 if side else 1; q = (b - d + 1, b) if way == "s" else (b, b + d - 1) if way == "n" else (a - d + 1, a) if way == "e" else (a, a + d - 1); p = (a - w // 2 - g, a + w // 2 + g) if way in "sn" else (b - w // 2 - g, b + w // 2 + g)
        box = (slice(q[0] + 192, q[1] + 193), slice(p[0] + 192, p[1] + 193)) if way in "sn" else (slice(p[0] + 192, p[1] + 193), slice(q[0] + 192, q[1] + 193)); part = free[box]; return (part.size == (q[1] - q[0] + 1) * (p[1] - p[0] + 1) and part.all()), box
    def add(a, b, way, w, d, floors, kind, roof, rooms):
        good, box = fits(a, b, way, w, d, roof == "side")
        if good: free[box] = False; H.append((a, b, way, w, d, floors, kind, roof, rooms, r.randrange(1 << 20)))
        return good
    def some(): return r.choice(("stone", "stone", "cream", "cream", "grey", "tan", "flag"))
    assert add(*INN, "s", 15, 11, 1, "flag", "side", "inn"), "no room for the inn"
    for u, v, way in ((16, -36, "n"), (30, -42, "n"), (44, -52, "n"), (61, -74, "w"), (62, -96, "w"), (61, -118, "w")):      # small ones inside the wall, at the foot of the rise
        for s in (-1, 1): H.append((s * u, v, way if way == "n" or s > 0 else "e", 7, 9, 1, r.choice(("cream", "stone", "tan")), "front", r.choice(ROOMS), r.randrange(1 << 20)))
    for s in (-1, 1):                                          # small houses that stand by themselves along the avenue, as in the picture from the hill
        b = -14
        while b < 168:
            w, roof = r.choice(((7, "front"), (7, "front"), (7, "barrel"), (9, "front"), (9, "barrel"))); b += w // 2 + 1
            if add(s * (AVENUE + 3), b, "w" if s > 0 else "e", w, 9, 1 if roof == "barrel" or r.random() < 0.75 else 2, r.choice(("cream", "cream", "stone", "tan", "flag")), roof, r.choice(ROOMS)): b += w // 2 + 2
            else: b -= w // 2
    for q in LANES + [("ring", 1), ("ring", -1)]:
        if q[0] == "ring": continue
        sign = 1 if q[0] == "e" else -1; hw = q[4]
        for way in "sn":
            t = AVENUE + 14
            while t < 178:
                roof = r.choice(("side", "side", "side", "side", "front", "barrel", "barrel" if hw == MAIN else "front")); w = r.choice((9, 11, 13) if roof == "side" else (7, 9, 9, 11)); d = 9 if roof != "side" else r.choice((9, 9, 11)); g = 0 if roof == "side" else 1; a = sign * (t + w // 2 + g); line = float(lane(q, a)); b = round(line) + (-1 if way == "s" else 1) * (hw + 2)
                floors = 1 if roof == "barrel" else r.choice((1, 1, 2)); d = 9 if (w // 2, d) not in ((3, 9), (3, 11), (4, 9), (4, 11), (5, 11)) and roof == "barrel" and w < 11 else 11 if roof == "barrel" and w == 11 else d
                if add(a, b, way, w, d, floors, some(), roof, r.choice(ROOMS)): t += w + 2 * g + (r.choice((0, 0, 0, 2, 3)) if roof == "side" else 0)
                else: t += 1
    return ways, free, H


def shape(p):
    F = p.F; u, v = p.gx - MID[0], p.gz - MID[1]; r, tree, arena = far(u, v, (0, 0)), far(u, v, TREE), far(u, v, ARENA)
    for k in F:
        if k in ("forest", "coast", "shore", "road", "gorge", "river", "marsh", "lake", "mountain", "wet", "bank"): F[k] = np.full(r.shape, {"forest": -99, "marsh": -999, "lake": -999, "mountain": 0, "wet": 0, "bank": -1}.get(k, 9999), float)
    F["forest"] = r - 196 + 7 * noise(u, v, 30, 91, 2); h = G + smooth((r - 205) / 60) * (13 + 17 * noise(u, v, 85, 92, 2)); h = np.maximum(h, G - 1); h = h + 24 * smooth((r - 245) / 60) * (0.4 + noise(u, v, 60, 95, 2)); h = h + HILL * smooth((58 - tree) / 21)
    rim = 16.5 + 3 * noise(u, v, 13, 93, 2); h = np.where(arena < BOWL + 1, G + rim * smooth((BOWL + 0.5 - arena) / 9), h); F["height"] = np.where(arena < 59.5, G, h); F["biome"] = np.full(r.shape, RABITUZA)


def ground(p):
    u, v = p.gx - MID[0], p.gz - MID[1]; ways, free, _ = plan(); i, k = np.clip(u + 192, 0, 383), np.clip(v + 192, 0, 383); inside = (np.abs(u) < 192) & (np.abs(v) < 192); w = np.where(inside, ways[k, i], 0); s = np.s_[:]
    p.paint(s, w == 1, (("slf:warm_paving", 1),), 301); p.paint(s, w == 2, (("slf:pale_paving", 1),), 302); p.paint(s, w == 3, (("slf:warm_paving", 1),), 303)
    arena = far(u, v, ARENA); tree = far(u, v, TREE); lawn = inside & (far(u, v, (0, 0)) < 190); p.free[lawn] = False
    p.paint(s, (arena < BOWL + 1) & (arena > 57) & (noise(p.gx, p.gz, 11, 304, 2) < 0.22), (("waxed_exposed_copper", 46), ("waxed_weathered_copper", 14), ("moss_block", 40)), 305); p.plain[arena < 58] = False
    way = (np.abs(u) <= 3) & (tree < WALL + 6) & (tree > 26) & (v > TREE[1]); p.paint(s, way, (("slf:pale_paving", 1),), 306)


def keep(p): pass
def safe(p): return far(p.gx - MID[0], p.gz - MID[1], (0, 0)) < 200


# ------------------------------------------------------------------ putting things up
def show(f, x, y, z, name, k, turn=0, sky=False, block=0):
    """A model whose middle is at x, y, z of the frame (0, 0, 0: the middle of the block's floor)."""
    a, b, c = f.at(x, 0, z); t = W.show(name, k, Frame(f.c, 0, 0, 0, f.k + turn)); f.c.props.append((round(a + 0.5, 3), round(b + y, 3), round(c + 0.5, 3), t.replace("view_range:4f,", "view_range:4f,brightness:{sky:15,block:%d}," % block) if sky else t, "item_display"))
def fro(p, u, v, way=0, y=G + 1): return Frame(p.c, MID[0] + u, y, MID[1] + v, "swne".index(way) if isinstance(way, str) else way)


def magic_door(f):
    """White, rose and gold, on the wall behind whoever stands at 0, 0, 0 and looks out of the frame (slf:town/magic_door)."""
    show(f, 0, 0.02, -0.47, "r_door", 2.4, sky=True, block=15); a, b, c = f.at(0, 0, 0); q = f.at(0, 0, 1); out = -0.36
    # the same picture as a letter (font slf:magic_door): letters shine, models get shade
    f.c.props.append((round(a + 0.5 + (q[0] - a) * out, 3), b + 0.02, round(c + 0.5 + (q[2] - c) * out, 3), f'{{Tags:["slf.world_part"],view_range:4f,Rotation:[{f.yaw()}f,0f],text:{{text:"\\ue000",font:"slf:magic_door"}},line_width:400,background:0,shadow:0b,brightness:{{sky:15,block:15}}}}', "text_display")); f.set(0, 3, 0, "light[level=13,waterlogged=false]")


def gable(f, h, v0, v1, y, wall, along, ends, RED=RED):
    """A roof of red tiles; `ends`: it reaches one block past the gables."""
    P = (lambda u, a, t, s: f.set(u, a, t, s)) if along == "z" else (lambda u, a, t, s: f.set(t, a, u, s)); hi, lo = ("west", "east") if along == "z" else ("north", "south"); o = 1 if ends else 0
    for i in range(h + 1):
        for t in range(v0 - o, v1 + 1 + o): P(h + 1 - i, y + i, t, f"{RED}_stairs[facing={hi}]"); P(-(h + 1 - i), y + i, t, f"{RED}_stairs[facing={lo}]")
        for t in (v0, v1):
            for u in range(-(h - i), h - i + 1): P(u, y + i, t, wall) if i else None
    for t in range(v0 - o, v1 + 1 + o): P(0, y + h + 1, t, f"{RED}_slab[type=bottom]"); P(0, y + h, t, wall if t in (v0, v1) else BEAM + f"[axis={along}]")


def house(f, w, d, floors, kind, roof, rooms, seed):
    """One of the town's houses; the middle of its front is at x = 0, z = 0. Returns nothing: every door opens."""
    r = random.Random(seed); foot, low, high, tip = KINDS[kind]; h, b = w // 2, 1 - d; top = 4 * floors - 1; mid = b / 2; tile = "waxed_cut_copper" if r.random() < 0.13 else RED; post = BEAM + "[axis=y]"
    f.fill(-h, -2, 0, h, -2, b, "cobblestone"); f.fill(-h, -1, 0, h, -1, b, "spruce_planks"); f.fill(-h, 0, 0, h, top, b, "air")
    for n in range(floors):
        y = 4 * n
        for x in range(-h, h + 1):
            for z in range(b, 1):
                edge = x in (-h, h) or z in (b, 0); corner = x in (-h, h) and z in (b, 0)
                if corner: f.fill(x, y, z, x, y + 3, z, post)
                elif edge:
                    for i in range(3): f.set(x, y + i, z, high if n else foot if i == 0 else low)
                    f.set(x, y + 3, z, BEAM + ("[axis=x]" if z in (b, 0) else "[axis=z]"))
                else: f.set(x, y + 3, z, "dark_oak_planks")
        if (high if n else low) == "slf:cream_plaster":          # dark timber in the plaster
            for z in (0, b):
                for x in range(-h + 2, h, 2 if n else 4):
                    if x or n: f.fill(x, y + (0 if n else 1), z, x, y + 2, z, post)
    for y, part in ((0, "lower"), (1, "upper")): f.set(0, y, 0, f"waxed_exposed_copper_door[facing=north,half={part},hinge=left]")
    for x in (-1, 1): f.fill(x, 0, 0, x, 2, 0, post)
    f.set(0, 2, 0, BEAM + "[axis=x]"); f.set(0, -1, 1, "polished_diorite")
    for x in range(-h + 1, h):
        if abs(x) in (2, 3) and abs(x) < h and (h < 4 or abs(x) == 3): [f.set(x, 1 + i, 0, "slf:white_window_" + q) for i, q in enumerate(("low", "high"))]
    for n in range(1, floors):
        for x in (-h + 2, 0, h - 2) if h > 3 else (-h + 2, h - 2): show(f, x, 4 * n + 1.6, 0.5, "r_window", 1.05, sky=True)
    for x in range(-h + 1, h):                                 # planters under the windows, a barrel by the door
        if abs(x) > 1 and r.random() < 0.6: f.set(x, 0, 1, r.choice(("azalea_leaves[persistent=true]", "azalea_leaves[persistent=true]", "flowering_azalea_leaves[persistent=true]", "oak_leaves[persistent=true]")))
    if r.random() < 0.3 and h > 2: f.set(r.choice((-2, 2)), 0, 1, "barrel[facing=up]")
    if roof == "barrel":
        R = h + 0.78; i = 0
        while R * R - (i + 1) ** 2 > 0.3:                      # blocks under the arch of the model; from afar they are the roof
            q = int(math.sqrt(R * R - (i + 1) ** 2) - 0.5); above = int(math.sqrt(max(0, R * R - (i + 2) ** 2)) - 0.5) if R * R > (i + 2) ** 2 + 0.3 else -1
            for x in range(-q, q + 1):
                for z in range(b, 1): f.set(x, top + i, z, tip if z in (b, 0) else RED if abs(x) > above else "dark_oak_planks" if i == 0 else "air")
            i += 1
        show(f, 0, top, mid, f"r_barrel_{h}_{d}", d / 2 + 1, sky=True)
    elif roof == "front":
        gable(f, h, b, 0, top, tip, "z", True, tile); show(f, 0, top, 1.5, f"r_verge_{h}", (h + 3) / 1.45, sky=True); show(f, 0, top, b - 1.5, f"r_verge_{h}", (h + 3) / 1.45, 2, True)
        if h > 3: show(f, 0, top + 2.35, 0.5, "r_window", 1.75, sky=True); [show(f, x, top + 1.35, 0.5, "r_window", 1.0, sky=True) for x in (-1.75, 1.75)]
        else: show(f, 0, top + 1.7, 0.5, "r_window", 1.2, sky=True)
    else:
        g = f.sub(0, 0, b // 2); q = d // 2; gable(g, q, -h, h, top, tip, "x", False, tile); what = r.random(); z = q + 1
        if what < 0.24 and h > 3: show(g, 0, top + 0.7, z + 0.15, "r_eyebrow", 3, sky=True)
        elif what < 0.40: show(g, r.choice((-2, 0, 2)), top + 1.55, z - 1.35, "r_board", 1.4, sky=True)
        elif what < 0.86:
            for x in range(-h + 2, h - 1, 4 if r.random() < 0.6 else 6): show(g, x, top + 1.45, z - 0.9, "r_dormer", 2, sky=True)
    if r.random() < 0.55:
        x, z = (h - 1, b + 2) if roof != "side" else (r.choice((-h + 1, h - 1)), b // 2 - 2); peak = top + (h if roof == "front" else h - 1 if roof == "barrel" else d // 2) + 2; f.fill(x, top + 1, z, x, peak, z, "waxed_oxidized_copper_grate"); f.set(x, peak + 1, z, "polished_diorite_slab[type=bottom]")
    if floors > 1: f.fill(-h + 1, 0, b + 1, -h + 1, 4 * (floors - 1) - 1, b + 1, "ladder[facing=south]")
    for n in range(floors): f.set(*((-h + 1, 2, -2) if n == 0 and rooms in B.shops.ROOMS else (0, 4 * n + 2, b // 2)), "lantern[hanging=true]")
    B.furnish(f, h, b, floors, rooms, r)


def inn(f):
    """The Rabituza Inn: its room as Sunraku sees it, a bed to the back, the door and the hearth to the street, and on the left wall the magic door."""
    r = random.Random(5); h, b, wall = 7, -10, "slf:tan_flagstones"; post = "dark_oak_log[axis=y]"; f.fill(-h, -2, 0, h, -2, b, "cobblestone"); f.fill(-h, 0, 0, h, 4, b, "air"); f.fill(-h, -1, 0, h, -1, b, "slf:tan_flagstones")
    for x in range(-h, h + 1):
        for z in range(b, 1):
            if x in (-h, h) or z in (b, 0): f.fill(x, 0, z, x, 3, z, post if x in (-h, h) and z in (b, 0) else wall); f.set(x, 4, z, BEAM + ("[axis=x]" if z in (b, 0) else "[axis=z]"))
            else: f.set(x, 4, z, "dark_oak_log[axis=z]" if x % 3 == 0 else "dark_oak_planks")
    for y, part in ((0, "lower"), (1, "upper")): f.set(3, y, 0, f"dark_oak_door[facing=north,half={part},hinge=left]")
    f.fill(2, 0, 0, 2, 2, 0, post); f.fill(4, 0, 0, 4, 2, 0, post); f.set(3, 2, 0, "dark_oak_log[axis=x]"); f.set(3, -1, 1, "polished_diorite")
    g = f.sub(0, 0, b // 2); gable(g, 5, -h, h, 4, "waxed_oxidized_copper_grate", "x", False); show(g, -2, 4.7, 6.15, "r_eyebrow", 3, sky=True); show(g, 3, 5.6, 4.7, "r_board", 1.4, sky=True); show(g, -6, 5.5, 5.1, "r_dormer", 2, sky=True)
    f.set(5, 2, 1, "spruce_wall_hanging_sign[facing=east]", ["", "RABITUZA", "INN"]); f.set(5, 2, 0, wall)
    for x in (-6, -5, -1, 0, 6): f.set(x, 0, 1, "azalea_leaves[persistent=true]")
    for x in (-5, 0): f.set(x, 1, 0, "glass_pane")
    # the bed's wall, from left to right
    f.set(-5, 0, b + 1, "spruce_stairs[facing=south]"); f.fill(-4, 0, b + 1, -3, 1, b + 1, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]"); show(f, -4, 2, b + 1, "r_plush_white", 1.1); show(f, -3.2, 2, b + 1, "r_plush_pink", 1.1)
    f.set(-2, 0, b + 1, "decorated_pot[facing=south]"); [f.set(x, 0, b + z, f"pink_bed[facing=east,part={q}]") for z in (1, 2) for x, q in ((0, "foot"), (1, "head"))]; show(f, 0.4, 2.3, b + 1 - 0.47, "r_picture", 1.0); f.fill(3, 0, b + 1, 4, 1, b + 1, "barrel[facing=south]"); f.set(3, 2, b + 1, "potted_cactus"); f.set(4, 2, b + 1, "potted_oxeye_daisy"); f.set(-1, 2, b + 1, "spruce_trapdoor[facing=south,half=top,open=false]"); f.set(-1, 3, b + 1, "potted_azure_bluet")
    show(f, 0.5, 0.02, b + 4, "r_rug", 3, 1)
    # the door's wall: hearth, banner
    for x in (-3, -2, -1): f.set(x, 0, -1, "bricks"); f.set(x, 1, -1, "dark_oak_slab[type=bottom]")
    f.set(-2, 0, -1, "campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]"); f.set(-4, 0, -1, "stripped_dark_oak_log[axis=z]"); show(f, 1, 2.1, -0.52, "r_banner", 1.4, 2); f.set(5, 0, -1, "potted_cactus"); f.set(6, 0, -1, "composter")
    for z in (-3, -6): show(f, 6.47, 2.0, z, "r_picture", 1.0, 1)
    f.set(0, 3, -5, "lantern[hanging=true]"); f.set(-5, 3, -3, "lantern[hanging=true]"); f.set(5, 3, -8, "lantern[hanging=true]"); f.set(5, 0, -6, "spruce_fence"); f.set(5, 1, -6, "spruce_pressure_plate"); f.set(5, 0, -5, "spruce_stairs[facing=south]")


def ball(c, x, y, z, rx, ry, rz, s, hollow=0.0):
    for a in range(-int(rx) - 1, int(rx) + 2):
        for b in range(-int(ry) - 1, int(ry) + 2):
            for d in range(-int(rz) - 1, int(rz) + 2):
                if (a / rx) ** 2 + (b / ry) ** 2 + (d / rz) ** 2 <= 1 and not (hollow and (a / (rx - hollow)) ** 2 + (b / (ry - hollow)) ** 2 + (d / (rz - hollow)) ** 2 <= 1): c.set(round(x + a), round(y + b), round(z + d), s)


def tower(p, u, v, look, k):
    """A white tower that is a rabbit: a round body, a ruff, a head with two windows for eyes. The smooth outside is a model (tools/rabituza_models.py), with
    blocks close behind it. One can climb up into the large ones."""
    f = fro(p, u, v); q = "smooth_quartz"; R = 6.6 * k - 0.6; body = round(14 * k); rb = lambda y: R - y * 0.06
    def disc(y, r, s, inner=-1): [f.set(x, y, z, s) for x in range(-9, 10) for z in range(-9, 10) if inner * abs(inner) < x * x + z * z <= r * r]
    for y in range(-1, body + 1): disc(y, rb(y), "slf:pale_paving" if y < 0 else "air"); disc(y, rb(y), q, rb(y) - 1.3) if y >= 0 else None
    for i in range(1, 4): disc(body + i, (R + 0.6) * 1.05 - 0.6, q)
    head = 22.4 * k; rx, ry = 7.8 * k - 0.6, 5.8 * k - 0.6; ball(f, 0, head, 0, rx, ry, rx, q, 1.4); top = round(head - ry * 0.6); front = int(R + 1e-6); back = -int(rb(body) - 0.2)
    for y, n in ((0, "lower"), (1, "upper")): f.fill(0, y, front - 1, 0, y, front + 1, "air"); f.set(0, y, front, f"dark_oak_door[facing=north,half={n},hinge=left]")
    show(f, 0, 20, 0, f"r_tower_{look}", 17, sky=True); show(f, 0, body - 3.5 * k, (R + 0.6) - (body - 3) * 0.06 + 0.02, "r_window", 2.0 * k, sky=True)
    for s in (-1, 1): show(f, s * 3.0 * k, head + 0.9 * k, math.sqrt(1 - (3.0 / 7.8) ** 2) * 7.8 * k + 0.2 * k, "r_window", 2.8 * k, sky=True)
    if k < 0.9: f.fill(0, 0, 0, 0, 1, 0, "air"); f.set(0, 4, 0, "lantern[hanging=true]"); f.set(0, 5, 0, q); return
    disc(6, rb(6) - 1.2, "birch_planks"); disc(top, rx * 0.8 - 1, "birch_planks"); f.fill(0, 0, back - 1, 0, top, back - 1, q); f.fill(0, 0, back, 0, top, back, "ladder[facing=south]"); f.fill(0, top + 1, back, 0, top + 2, back, "air")
    for y in (5, body): f.set(0, y, 0, "lantern[hanging=true]")
    f.set(0, top + 1, 1, "lantern[hanging=false]")
    for x, s in ((-3, "bookshelf"), (3, "barrel[facing=up]")): f.set(x, 7, 0, s); f.set(x, 0, -1, s)


def topiary(p, u, v, look):
    f = fro(p, u, v); y = int(p.h[p.ix(MID[0] + u, MID[1] + v)[::-1]]) - G; f = f.sub(0, y, 0); leaf = "oak_leaves[persistent=true]"
    if look == "rabbit":
        f.fill(0, 0, 0, 0, 5, 0, "oak_wood[axis=y]"); ball(f, 0, 8, 0, 5.2, 4.6, 4.6, leaf); [ball(f, s * 2.6, 15, 0, 1.8, 4.6, 1.6, leaf) for s in (-1, 1)]
    else:                                                      # a trunk like a bottle, with a tuft on top
        for i in range(15): r = 0.6 + 1.9 * math.sin(math.pi * min(1, (i + 1) / 13)) ** 1.2; [f.set(a, i, b, "stripped_oak_wood[axis=y]") for a in range(-3, 4) for b in range(-3, 4) if a * a + b * b <= r * r]
        ball(f, 0, 17, 0, 3.6, 2.6, 3.6, leaf)


def pumpkin(p, u, v):
    """The small round orange house with rabbit's ears on its roof."""
    f = fro(p, u, v)
    for y in range(-1, 4): [f.set(x, y, z, ("slf:pale_paving" if y < 0 else "slf:cream_plaster" if x * x + z * z > 8 else "air")) for x in range(-4, 5) for z in range(-4, 5) if x * x + z * z <= 17]
    ball(f, 0, 4, 0, 5.4, 4.4, 5.4, "stripped_acacia_wood[axis=y]", 1.3); [f.set(x, y, z, "air") for x in range(-6, 7) for z in range(-6, 7) for y in range(-1, 4) if 17 < x * x + z * z and y >= 0]; [ball(f, s * 2, 11, 0, 1.1, 3.4, 1.0, "stripped_acacia_wood[axis=y]") for s in (-1, 1)]
    [f.fill(x, 0, z, x, 5, z, "air") for x in range(-2, 3) for z in range(-2, 3) if x * x + z * z <= 8]
    for y, n in ((0, "lower"), (1, "upper")): f.set(0, y, 4, f"dark_oak_door[facing=north,half={n},hinge=left]")
    f.fill(0, 0, 3, 0, 1, 3, "air"); f.set(0, 3, 0, "lantern[hanging=true]"); f.set(0, 4, 0, "stripped_acacia_wood[axis=y]"); f.fill(0, 5, 0, 0, 7, 0, "stripped_acacia_wood[axis=y]"); f.set(-2, 0, -1, "red_bed[facing=north,part=foot]"); f.set(-2, 0, -2, "red_bed[facing=north,part=head]"); f.set(2, 0, -1, "crafting_table"); show(f, 0, 3.4, 4.45, "r_window", 1.4, sky=True)


def gate(p, v, high, wings=0):
    """A square frame of pale stone round an arch, with a carved panel over the opening."""
    f = fro(p, 0, v); q = "slf:white_town_bricks"; f.fill(-9, -1, -2, 9, high, 2, q); f.fill(-10, high + 1, -3, 10, high + 1, 3, "smooth_quartz"); f.fill(-9, high + 2, -2, 9, high + 2, 2, "quartz_slab[type=bottom]"); f.fill(-3, -1, -2, 3, -1, 2, q)
    for x in range(-4, 5):
        for y in range(high): f.fill(x, y, -2, x, y, 2, "air") if y < 6 or math.hypot(x, y - 5) < 4.6 else None
    for z in (-3, 3):
        for x in (-9, -5, 5, 9): f.fill(x, -1, z, x, high, z, "quartz_pillar[axis=y]")
        for x in (-7, 7): f.set(x, 3, z - (1 if z > 0 else -1), "slf:rabbit_crest"); f.set(x, 6, z - (1 if z > 0 else -1), "slf:rabbit_crest")
    for x in range(-4, 5):                                     # the half-round panel
        for y in range(5, 10):
            if math.hypot(x, y - 5) < 4.6: f.set(x, y, 0, "slf:rabbit_crest" if (x, y) in ((0, 7), (-2, 6), (2, 6)) else "chiseled_quartz_block" if y == 5 else "smooth_quartz")
    for s in (-1, 1):
        if wings: f.fill(s * 10, 0, -1, s * wings, 5, 1, q); f.fill(s * 10, 6, -1, s * wings, 6, 1, "quartz_slab[type=bottom]"); [f.fill(s * x, 0, z, s * x, 5, z, "quartz_pillar[axis=y]") for x in range(14, wings + 1, 6) for z in (-2, 2)]


def wall(p):
    """Round the tree: smooth and pale, about two houses high, with thin pillars."""
    c, S = p.c, p.c.set; X, Z = MID[0] + TREE[0], MID[1] + TREE[1]
    for a in range(-WALL - 4, WALL + 5):
        for b in range(-WALL - 4, WALL + 5):
            d = math.hypot(a, b); t = math.degrees(math.atan2(a, b)) * math.pi * WALL / 180; pillar = abs((t + 4.5) % 9 - 4.5) < 0.8
            if abs(d - WALL) < 1.5 or (pillar and abs(d - WALL) < 2.4):
                x, z = X + a, Z + b
                for y in range(G - 1, G + 8): S(x, y, z, "slf:white_town_bricks" if abs(d - WALL) < 1.5 else "quartz_pillar[axis=y]")
                S(x, G + 8, z, "smooth_quartz"); S(x, G + 9, z, "quartz_slab[type=bottom]") if pillar else None


def palace(p):
    """The tree with the palace, block by block from tools/gen_palace.py; its roofs are one model."""
    import gen_blocks, gen_palace as Q
    r = Q.plan(); V = Q.V; c = p.c; o = (MID[0] + TREE[0], G + HILL + 1, MID[1] + TREE[1]); word = {"{n}": "south", "{s}": "north", "{e}": "west", "{w}": "east"}
    for n in np.unique(V):
        if not n: continue
        s = Q.names[n]
        for a, b in word.items(): s = s.replace(a, b)
        s = s.replace("spruce_wood", "acacia_wood")                       # (paler bark, as in the picture of the whole town)
        s = s.removeprefix("minecraft:"); i, j, k = np.nonzero(V == n); x, y, z = o[0] - (i + Q.LO[0]), o[1] + j + Q.LO[1], o[2] - (k + Q.LO[2])
        if s in gen_blocks.BLOCKS: s = "slf:" + s
        if s.startswith("slf:"):
            for odd in (0, 1): m = (x + y + z) % 2 == odd; c.a[y[m] - c.LOW, z[m] - c.z0, x[m] - c.x0] = c.id(gen_blocks.block(s[4:], odd)[10:])
        elif s.partition("[")[0] in HOLDS or "banner" in s or "sign" in s or any(w in s for w in ("_wall", "fence", "stairs", "pane")): [c.set(int(a), int(b), int(d), s) for a, b, d in zip(x, y, z)]
        else: c.a[y - c.LOW, z - c.z0, x - c.x0] = c.id(s)
    f = Frame(c, *o, 0); kx, kz = Q.KEEP
    def put(x, y, z, item, k, extra): f.c.props.append((o[0] - x + 0.5, o[1] + y, o[2] - z + 0.5, f'{{Tags:["slf.world_part"],Rotation:[180f,0f],{extra}item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"{item}"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,1f,0f,0f],scale:[{k}f,{k}f,{k}f],right_rotation:[0f,0f,0f,1f]}}}}', "item_display"))
    put(0, Q.MID, 0, "slf:build/palace", round(16 / Q.UNIT, 5), "view_range:8f,brightness:{sky:15,block:0},"); put(kx, 51.5, kz + 8.9, "slf:build/palace_screen", 9, "view_range:2f,")
    for item, x, y, z in Q.RACK: put(kx + x, y, kz + z, f"slf:{item}", 1.1, 'view_range:0.6f,item_display:"fixed",')
    for w, x, y, z in (("vysache", kx, 49, kz + 6), ("emul", kx + 3, 49, kz + 5), ("rabbit", kx - 4, 49, kz + 5), ("bilac", kx - 1, 58, kz), ("rabbit", kx - 2, 67, kz + 2), ("rabbit", -2, 48, -9), ("rabbit", 3, 46, -22)): p.court.append((w, o[0] - x, o[1] + y, o[2] - z, "s"))
    for y in range(5, 47, 6):                                  # the crown keeps the daylight off the trunk: faint light round it
        for i in range(12):
            a = math.radians(i * 30 + y * 5); q = next((d for d in range(8, 40) if c.get(round(o[0] + d * math.cos(a)), o[1] + y, round(o[2] + d * math.sin(a))) == "air"), None)
            if q: c.set(round(o[0] + (q + 1) * math.cos(a)), o[1] + y, round(o[2] + (q + 1) * math.sin(a)), "light[level=12,waterlogged=false]") if c.get(round(o[0] + (q + 1) * math.cos(a)), o[1] + y, round(o[2] + (q + 1) * math.sin(a))) == "air" else None
    x = MID[0]                                                 # steps up the rise, from the gate to the door in the trunk
    for v in range(-24, -72, -1):
        i, k = p.ix(x, MID[1] + v); a, b = int(p.h[k, i]), int(p.h[k - 1, i])
        if b > a: [c.set(x + s, a + 1, MID[1] + v, "stone_brick_stairs[facing=north]") for s in range(-3, 4)]


def arena(p):
    """The Vorpal Colosseum: a floor of sand, a wall of grey bricks, three tiers of steps, four gates."""
    c, S = p.c, p.c.set; X, Z = MID[0] + ARENA[0], MID[1] + ARENA[1]; r = random.Random(77); step = lambda n: ("x")
    for a in range(-60, 61):
        for b in range(-60, 61):
            d = math.hypot(a, b); x, z = X + a, Z + b
            if d >= 60: continue
            for y in range(G + 1, G + 26): S(x, y, z, "air")
            if d < SAND: S(x, G, z, "calcite" if any(abs(d - q) < 0.42 for q in (11, 18, 24.5)) else "smooth_sandstone"); S(x, G - 1, z, "sandstone"); continue
            t = math.degrees(math.atan2(b, a)) % 360; near = lambda first: min(abs((t - q + 180) % 360 - 180) for q in range(first, 360 + first, 30)) * math.pi / 180 * d
            if d < SAND + 1.2:
                for y in range(4): S(x, G + y, z, r.choice(("stone_bricks",) * 5 + ("slf:grey_town_stone", "cracked_stone_bricks", "andesite")))
                continue
            q = d - SAND - 1.2; tier = min(2, int(q // 10)); i = min(8, int(q - 10 * tier) + 1); n = 8 * tier + i; gap = tier == 2 and near(0) < 3.2; n = 16 if gap else n; full, half = 3 + n // 2, n % 2; ramp = near(15); side = 1.1 <= ramp < 2.1
            for y in range(G, G + full + 1): S(x, y, z, "smooth_quartz" if y > G + full - 2 else "stone")
            if side and i < 8 and not gap: S(x, G + full + 1, z, "smooth_stone")
            elif half: S(x, G + full + 1, z, "smooth_quartz_slab[type=bottom]")
            if gap and d > 57.6 and abs(b) + abs(a) % 2 and r.random() < 0.6 and not (abs(a) < 3 and b > 0): [S(x, G + full + 1 + y, z, "stripped_spruce_log[axis=y]") for y in range(r.choice((1, 2, 2)))]
            if tier == 0 and i == 1 and r.random() < 0.10: S(x, G + full + 1 + half, z, "stripped_spruce_log[axis=y]")
    show(fro(p, *ARENA), 0, 0.03, 0, "r_soul", 8, sky=True); wood = "stripped_oak_log[axis=y]"
    for way in "nesw":
        k = "swne".index(way); g = Frame(c, X, G + 1, Z, k).sub(0, 0, -29, 0); g = Frame(c, *Frame(c, X, G + 1, Z, (k + 2) % 4).at(0, 0, 29), k); lit = way == "w"
        # (the frame looks towards the middle of the sand; its front stands half a block before the wall)
        for x in range(-3, 4):
            for z in range(-7, 2): g.fill(x, 0, z, x, 9, z, "air")
        for x in (-3, 3): g.fill(x, 0, -7, x, 6, 1, "slf:palace_boards"); g.fill(x, 0, 1, x, 6, 1, wood)
        g.fill(-3, 6, 1, 3, 6, 1, "stripped_oak_log[axis=x]"); g.fill(-2, -1, -7, 2, -1, 1, "smooth_sandstone"); g.fill(-2, 0, -7, 2, 5, -7, "black_concrete"); g.fill(-2, 6, -7, 2, 6, 0, "slf:palace_boards")
        for i in range(4):
            for z in range(-7, 3): g.set(4 - i, 6 + i, z, "acacia_stairs[facing=west]"); g.set(-4 + i, 6 + i, z, "acacia_stairs[facing=east]")
            for z in (-7, 1): g.fill(-(3 - i), 6 + i, z, 3 - i, 6 + i, z, "slf:palace_boards") if i else None
        g.fill(0, 10, -7, 0, 10, 2, "acacia_slab[type=bottom]"); show(g, 0, 6, -2.5 + 0.1, "r_gate_roof", 4.6, sky=True)
        if way == "w": g.fill(-2, 0, -7, 2, 4, -7, "air")          # (the gate at the east side, which looks west: raised, the way in)
        else: g.fill(-2, 0, 0, 2, 5, 0, "barrier")
        for x in (-1.25, 1.25): show(g, x, 3 + (5.2 if way == "w" else 0), 0.3 if way != "w" else -3.2, "r_portcullis", 4) if x < 0 else None
    for u in range(ARENA[0] + 35, ARENA[0] + BOWL + 4):        # the passage under the stands to the avenue
        x = MID[0] + u
        for b in range(-3, 4):
            for y in range(G, G + 7):
                e = abs(b) == 3 or y in (G, G + 6)
                if u < ARENA[0] + BOWL + 1: S(x, y, Z + b, ("slf:pale_paving" if y == G else "slf:grey_town_stone") if e else "air")
                elif not e or y > G: S(x, y, Z + b, "air")
        if u % 7 == 0 and u < ARENA[0] + BOWL: S(x, G + 5, Z, "lantern[hanging=true]")
    x = ARENA[0] + BOWL + 1; f = fro(p, x, ARENA[1], "e"); f.fill(-4, 0, 0, -3, 7, 0, "slf:white_town_bricks"); f.fill(3, 0, 0, 4, 7, 0, "slf:white_town_bricks"); f.fill(-4, 6, 0, 4, 8, 0, "slf:white_town_bricks"); f.fill(-5, 9, -1, 5, 9, 1, "smooth_quartz"); show(f, 0, 7.5, 0.55, "r_disc", 2.4, sky=True)
    for k in range(13):                                        # and stairs over the hill to the top tier, from the lane in the south
        z = Z + 59 + k; y = G + 11 - k
        for a in range(-3, 4):
            for q in range(G + 1, G + 26): S(X + a, q, z, "air") if q > y else S(X + a, q, z, "stone_bricks")
            if y >= G: S(X + a, y + 1, z, "stone_brick_stairs[facing=north]" if abs(a) < 3 else "stone_brick_wall") if k else S(X + a, y, z, "stone_bricks")
    for a in range(-BOWL - 2, BOWL + 3):                       # blocks hold the hill back where the town begins
        for b in range(-BOWL - 2, BOWL + 3):
            d = math.hypot(a, b)
            if BOWL - 0.6 <= d < BOWL + 0.9 and (a > 8 or b > 30) and abs(b) > 4 and not (abs(a) < 4 and b > 0):
                for y in range(G, G + 7): S(X + a, y, Z + b, "slf:grey_town_stone")
                S(X + a, G + 7, Z + b, "polished_andesite_slab[type=bottom]")


def build(p):
    p.court = []; ways, free, H = plan(); c = p.c; r = random.Random(3)
    for u, v, way, w, d, floors, kind, roof, rooms, seed in H: f = fro(p, u, v, way); inn(f) if rooms == "inn" else house(f, w, d, floors, kind, roof, rooms, seed)
    wall(p); gate(p, TREE[1] + WALL, 12); gate(p, 181, 13, 34); palace(p); arena(p)
    for q in TOWERS: tower(p, *q)
    for q in TREES: topiary(p, *q)
    pumpkin(p, *PUMPKIN); f = fro(p, *PEATZ, "n"); show(f, 0, 0.02, 0, "r_rug", 3, 1)                       # Peatz sells from a sheet on the ground
    for x, s in ((-1, "decorated_pot[facing=south]"), (0, "potted_red_tulip"), (1, "candle[candles=3,lit=false]")): f.set(x, 0, 0, s)
    left = free.copy(); n = 0                                  # trees and bushes on what is left between the houses
    for _ in range(5200):
        i, k = r.randrange(6, 378), r.randrange(6, 378); u, v = i - 192, k - 192; q = 3 if r.random() < 0.55 else 1
        if left[k - q:k + q + 1, i - q:i + q + 1].all():
            x, z = MID[0] + u, MID[1] + v; left[k - q - 1:k + q + 2, i - q - 1:i + q + 2] = False; n += 1
            if q == 3: T.broad(c, x, G + 1, z, r, 0, "oak_leaves", "oak_log")
            else: ball(c, x, G + 1, z, 1.7, 1.5, 1.7, r.choice(("oak_leaves[persistent=true]", "azalea_leaves[persistent=true]", "flowering_azalea_leaves[persistent=true]")))
    for v in range(-10, 172, 14):                              # lamps along the avenue
        for u in (-AVENUE - 1, AVENUE + 1):
            f = fro(p, u, v)
            if f.get(0, 0, 0) == "air": f.set(0, 0, 0, "quartz_pillar[axis=y]"); f.fill(0, 1, 0, 0, 2, 0, "dark_oak_fence"); f.set(0, 3, 0, "lantern[hanging=false]")
    for u in range(24, 168, 16):
        while any(abs(h[0] - u) < 2 and abs(h[1] - 62) < 10 for h in H): u += 1                               # not before a door
        f = fro(p, u, 62 + (MAIN + 1) * (1 if u % 32 else -1))
        if f.get(0, 0, 0) == "air": f.fill(0, 0, 0, 0, 2, 0, "dark_oak_fence"); f.set(0, 3, 0, "lantern[hanging=false]")
    x, y, z = DOOR_IN; magic_door(fro(p, x, z, "e", y))
    p.displays += c.props
    x, y, z = DOOR_IN; p.marks["magic_in"] = (MID[0] + x, y, MID[1] + z, 270); p.marks["colosseum"] = (MID[0] + ARENA[0], G + 1, MID[1] + ARENA[1], 0)


def people(p):
    L = [(w, MID[0] + u, G + 1, MID[1] + v, way) for w, u, v, way in FIXED] + p.court; r = random.Random(9); ways = plan()[0]; n = 0
    while n < 46:
        u, v = (r.randint(-6, 6), r.randint(-14, 170)) if n < 16 else (r.randint(14, 150), r.randint(58, 66)) if n < 32 else (r.randint(-160, 160), r.randint(-140, 165)); x, z = MID[0] + u, MID[1] + v
        if ways[v + 192, u + 192] in (1, 3) and p.c.get(x, G + 1, z) == p.c.get(x, G + 2, z) == "air" and all(abs(x - q[1]) + abs(z - q[3]) > 2 for q in L): L.append(("rabbit", x, G + 1, z, r.choice("nsew"))); n += 1
    return L
