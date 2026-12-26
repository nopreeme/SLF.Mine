"""The palace of Rabituza on its giant tree: about 110 x 95 x 110 blocks.

    python tools/gen_palace.py

/function slf:build/palace asks first and then builds it in front of the player, a piece every few ticks; slf:build/palace/remove takes it away.
Far too many blocks for a list of commands, so they are structure files (data/slf/structure/palace): p<n> holds the ordinary blocks and is
turned by the game; o<turn>_<n> holds our own blocks (states of mushroom blocks, whose sides the game would turn as well, so there is
one set for each direction). The tree always stands on an even spot (x + y + z), which keeps the chessboard of gen_blocks.py right.
All roofs together are one item display (models/build/palace), on barriers that let you walk there.

Axes as in gen_buildings.py: x to the player's left, y up from the ground, z away from the player; the trunk's middle is x = z = 0.
"""
from __future__ import annotations
import gzip, math, re, struct, sys
from itertools import product
from pathlib import Path
import numpy as np

TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import gen_blocks, palace_art  # noqa: E402
from png_out import save_png  # noqa: E402

A = ROOT / "resource_pack" / "assets" / "slf"; FN = ROOT / "data_pack" / "data" / "slf" / "function" / "build" / "palace"; ST = ROOT / "data_pack" / "data" / "slf" / "structure" / "palace"
LO, HI = (-58, -4, -58), (58, 100, 58); DATA_VERSION = 4903; TOP = 46; FLOOR = 48         # you walk on y = 46 on top of the tree and on 48 inside
SHAPE = tuple(h - l + 1 for l, h in zip(LO, HI)); X, Y, Z = np.meshgrid(*[np.arange(l, h + 1) for l, h in zip(LO, HI)], indexing="ij"); names = [None]


def nid(b):
    b = b if b.startswith("minecraft:") or b in gen_blocks.BLOCKS else "minecraft:" + b
    if b not in names: names.append(b)
    return names.index(b)


V = np.zeros(SHAPE, np.int16)
def put(mask, b): V[mask] = nid(b) if b else 0
def fill(x0, y0, z0, x1, y1, z1, b): V[tuple(slice(min(a, c) - l, max(a, c) - l + 1) for a, c, l in zip((x0, y0, z0), (x1, y1, z1), LO))] = nid(b) if b else 0
def at(x, y, z): return V[x - LO[0], y - LO[1], z - LO[2]]


# ------------------------------------------------------------------ the tree
def tree():
    R, P = np.hypot(X, Z), np.arctan2(Z, X); fade = np.clip((44 - Y) / 10, 0, 1); base = np.interp(Y, [-6, 0, 4, 10, 20, 30, 37, 42, 45], [27, 23, 19.5, 16.5, 14.5, 16, 21, 28, 32])
    groove = np.sin(13 * P + 0.06 * Y + 1.6 * np.sin(3 * P)); root = 13 * np.exp(-np.maximum(Y, 0) / 5) * np.cos(3.5 * P + 0.5) ** 4
    lim = base * (1 + fade * (0.05 * groove + 0.04 * np.sin(5 * P + 2))) + root; trunk = (R <= lim) & (Y < TOP)
    # the limb that carries the stairs, with a ledge at its end
    s = np.where(Z < -38, 29, np.minimum(45, 30 + Z + 38)); half = 11 - 1.2 * np.sin(Z * 0.7) ** 2; low = s - 8 * np.sqrt(np.clip(1 - (X / half) ** 2, 0, 1)) - 1
    rim = np.where(np.abs(X) >= 5, np.maximum(s + 2 + (np.sin(Z * 1.3 + X) > 0.4), 34), s); limb = (np.abs(X) <= half) & (Z >= -38) & (Z < -6) & (Y >= low) & (Y <= np.where(R < 32, 45, rim))
    r2 = np.hypot(X, (Z + 43)); ledge = (r2 <= 9.5) & (Y <= 29) & (Y >= 29 - 5 * np.sqrt(np.clip(1 - (r2 / 9.6) ** 2, 0, 1)))
    wood = trunk | limb | ledge; put(wood, "oak_wood[axis=y]"); put(wood & (groove < -0.45), "spruce_wood[axis=y]"); put(wood & (groove > 0.35) & (np.sin(Y * 0.23 + 4 * P) > -0.5), "acacia_wood[axis=y]")
    n = np.sin(X * 0.31 + 2) + np.sin(Y * 0.17 + 1 + 2 * np.sin(P * 3)) + np.sin(Z * 0.29) + 0.6 * np.sin(6 * P + Y * 0.1); put(wood & (n > 1.75), "moss_block")
    put(ledge & (Y == 29), "moss_block"); put(ledge & (Y < 29), "stone"); put(ledge & (Y < 29) & (np.sin(X * 1.7 + Y * 2 + Z) > 0.3), "cobblestone"); put(ledge & (Y == 29) & (r2 < 7), "pale_paving")
    put(limb & (np.abs(X) >= 5) & (Y >= rim) & (n > 0), "moss_block")
    # the top: white sand in a rim of moss
    top = trunk & (Y == TOP - 1); put(top, "moss_block"); put(top & (R < 29.5), "smooth_sandstone"); put(top & (np.abs(X) <= 3) & (Z < 0), "pale_paving")
    # leaves, in clumps round the rim; hollow inside
    rng = np.random.default_rng(7); B = []
    for i, a in enumerate(range(-50, 231, 20)): B.append((36 * math.cos(math.radians(a)), 39 + (i % 3) * 3 - 3, 36 * math.sin(math.radians(a)), 13 + i % 2 * 2, 11 + i % 3, 13))
    for i, a in enumerate(range(-40, 221, 26)): B.append((29 * math.cos(math.radians(a)), 29 + i % 2 * 3, 29 * math.sin(math.radians(a)), 10, 7.5, 10))
    for i, a in enumerate(range(25, 156, 26)): B.append((35 * math.cos(math.radians(a)), 54 + (i * 5) % 7, 35 * math.sin(math.radians(a)), 9, 9, 8.5))
    for x, y, z, r in ((17, 37, -37, 10), (-17, 37, -37, 10), (13, 29, -28, 8), (-13, 29, -28, 8), (47, 33, 4, 8), (-47, 34, 8, 8), (0, 40, 47, 8), (44, 50, -8, 7), (-43, 51, -6, 7)): B.append((x, y, z, r, r * 0.85, r))
    best = np.full(SHAPE, 9.0); up = np.zeros(SHAPE); wob = 0.16 * np.sin(X * 0.9 + 1) * np.sin(Z * 0.8 + 2) + 0.12 * np.sin(Y * 1.1 + X * 0.5) + 0.05 * rng.standard_normal(SHAPE)
    for x, y, z, a, b, c in B: d = ((X - x) / a) ** 2 + ((Y - y) / b) ** 2 + ((Z - z) / c) ** 2 + wob; m = d < best; best[m] = d[m]; up[m] = ((Y - y) / b)[m]
    U = best < 1; inner = U.copy()
    for _ in range(2):
        q = inner.copy()
        for ax in range(3): q &= np.roll(inner, 1, ax) & np.roll(inner, -1, ax)
        inner = q
    path = (np.abs(X) <= 5) & (Z < -20) & (Y >= 30) | (np.hypot(X, Z + 43) < 8.5) & (Y >= 30) & (Y < 42); yard = (R < 30) & (Y >= TOP); leaf = U & ~inner & (V == 0) & ~path & ~yard & (rng.random(SHAPE) > 0.05)
    tone = up + 0.35 * np.sin(X * 0.6) * np.sin(Z * 0.5) + 0.2 * rng.standard_normal(SHAPE)
    put(leaf, "dark_oak_leaves[persistent=true]"); put(leaf & (tone > -0.3), "oak_leaves[persistent=true]"); put(leaf & (tone > 0.25), "jungle_leaves[persistent=true]")      # all three take their green from the biome
    # bushes at the foot
    for a in range(10, 360, 23):
        if 230 < a < 310: continue
        x, z, r = 37 * math.cos(math.radians(a)), 37 * math.sin(math.radians(a)), 2.6 + a % 3 * 0.7; m = ((X - x) ** 2 + (Z - z) ** 2 + (Y * 1.3) ** 2 < r * r) & (Y >= 0) & (V == 0); put(m, "azalea_leaves[persistent=true]"); put(m & ((X * 7 + Y * 5 + Z * 3) % 9 == 0), "flowering_azalea_leaves[persistent=true]")


def stairs():
    """From the ledge up to the yard, and the way up to the ledge: a winding stair inside the trunk."""
    for k in range(16): fill(-4, 30 + k, -38 + k, 4, 30 + k, -38 + k, "stone_brick_stairs[facing={s}]"); fill(-4, 31 + k, -38 + k, 4, 50, -38 + k, None)
    R, P = np.hypot(X, Z), np.degrees(np.arctan2(Z, X)) % 360; core = (R <= 4.6) & (Y >= 0) & (Y <= 33); put(core, "air")
    for h in range(60):                                       # half a block a step, 15 degrees each, ending at x > 0, 30 up
        a = (180 - 15 * (h + 1) - 7.5) % 360; m = core & (R >= 1) & ((P - a) % 360 < 15) & (Y == h // 2); put(m, "stone_brick_slab[type=%s]" % ("top" if h % 2 else "bottom"))
    put(core & (R < 1), "polished_andesite"); put(core & (R < 1) & (Y % 5 == 3), "shroomlight"); put((R <= 4.6) & (Y == -1), "stone_bricks")
    fill(4, 29, -1, 8, 29, 1, "stone_bricks"); fill(5, 30, -1, 8, 32, 1, "air"); fill(6, 29, -38, 8, 29, 1, "stone_bricks"); fill(6, 30, -38, 8, 32, 1, "air")
    for z in range(-34, 1, 7): fill(9, 31, z, 9, 31, z, "shroomlight")
    # the door at the foot of the tree
    fill(-1, -1, -36, 1, -1, -4, "stone_bricks"); put((np.abs(X) <= 1) & (Y >= 0) & (Y <= 3) & (Z < -4) & (Z > -34) & (V > 0) & (V != nid("azalea_leaves[persistent=true]")), "air")
    for z in range(-20, -6, 6): fill(2, 2, z, 2, 2, z, "shroomlight"); fill(-2, 2, z, -2, 2, z, "shroomlight")
    # a round frame where the passage comes out, on the ledge and at the foot; next to the upper one a red door that stays shut
    front = min(z for z in range(-36, -6) if at(4, 1, z) > 0) - 1
    for x0, y0, z in ((7, 30, -39), (-7, 30, -39), (0, 0, front)):
        fill(x0 - 2, y0, z, x0 + 2, y0 + 3, z, "white_town_bricks"); fill(x0 - 1, y0 + 4, z, x0 + 1, y0 + 4, z, "white_town_bricks"); fill(x0 - 1, y0, z, x0 + 1, y0 + 2, z, "air"); fill(x0, y0 + 3, z, x0, y0 + 3, z, "rabbit_crest")
    fill(-8, 30, -38, -6, 32, -38, "palace_boards"); fill(-7, 30, -38, -7, 32, -38, "palace_wood"); fill(-1, -1, front - 3, 1, -1, front, "stone_bricks")
    for x in (-5, 5): fill(x, 30, -40, x, 30, -40, "stone_brick_wall"); fill(x, 31, -40, x, 31, -40, "lantern[hanging=true]"); fill(x, 32, -40, x, 32, -40, "stone_brick_slab")


# ------------------------------------------------------------------ the palace, in blocks
WOOD, KEEP = "palace_wood", (6, 12)
def tier(cx, cz, a, b, y0, y1, step=4, ceiling=True):
    """One storey: red posts, boards and paper windows between them, a ceiling."""
    fill(cx - a, y0, cz - b, cx + a, y1, cz + b, "air")
    for x in range(-a, a + 1):
        for z in range(-b, b + 1):
            if abs(x) != a and abs(z) != b: continue
            i = z if abs(x) == a else x; n = b if abs(x) == a else a; post = (i % step == 0) or abs(i) == n
            for y in range(y0, y1 + 1): fill(cx + x, y, cz + z, cx + x, y, cz + z, WOOD if post or y in (y0, y1) else "paper_window" if y0 + 2 <= y <= min(y0 + 3, y1 - 2) else "palace_boards")
    if ceiling: fill(cx - a, y1, cz - b, cx + a, y1, cz + b, WOOD)


RACK = (("vorpal_chopper", -2.8, 60.6, 6.4), ("vorpal_chopper", -1.4, 60.6, 6.4), ("ravenous_serpent_spear", 2, 61.2, 6.4))      # weapons on the wall of the smithy: item, x, y, z from the keep's middle
def furnish():
    """The three storeys over Vysache's hall, after the wiki's words on the forge and the Skill Garden: Bilac's smithy, the Skill Garden, and
    Vysache's lookout. The ladders come up at (8, 6), (6, 4) and (4, 3) from the keep's middle: keep the way between them clear."""
    kx, kz = KEEP; box = lambda x0, y0, z0, x1, y1, z1, b: fill(kx + x0, y0, kz + z0, kx + x1, y1, kz + z1, b); one = lambda x, y, z, b: box(x, y, z, x, y, z, b)
    # the smithy: setts, a brick hearth with a hood, a water pit, the anvil, firewood, ore, a workbench under the windows
    box(-8, 57, -6, 8, 57, 6, "grey_setts"); one(8, 57, 6, "ladder[facing={n}]")
    box(-8, 58, -3, -6, 58, 3, "bricks"); box(-8, 59, -3, -6, 59, 3, "bricks"); box(-7, 59, -1, -6, 59, 1, "air"); box(-7, 58, -1, -7, 58, 1, "magma_block"); box(-6, 58, -1, -6, 58, 1, "brick_stairs[facing={w}]"); box(-7, 59, -1, -7, 59, 1, "campfire[lit=true,facing={e}]")
    for z in (-3, 3): box(-8, 60, z, -6, 61, z, "bricks")
    box(-8, 60, -2, -8, 61, 2, "bricks"); box(-8, 62, -3, -6, 62, 3, "bricks"); box(-7, 62, -1, -7, 62, 1, "air"); box(-8, 63, -2, -7, 63, 2, "bricks"); one(-7, 63, 0, "air"); box(-8, 64, -1, -7, 64, 1, "bricks"); box(-5, 62, -3, -5, 62, 3, "brick_slab[type=bottom]"); box(-6, 63, -3, -6, 63, 3, "brick_slab[type=bottom]")
    one(-8, 58, 5, "blast_furnace[facing={e},lit=true]"); one(-8, 59, 5, "blast_furnace[facing={e},lit=false]"); one(-8, 58, -5, "barrel[facing={e}]")
    one(-3, 58, 0, "anvil[facing={n}]"); one(-3, 58, 2, "water_cauldron[level=3]")
    box(6, 58, -6, 8, 58, -3, "stone_bricks"); box(7, 58, -5, 8, 58, -4, "water[level=0]"); one(6, 59, -6, "decorated_pot[facing={w}]")
    for x, b in zip(range(-6, 5), ("coal_block", "raw_iron_block", "barrel[facing=up]", "spruce_slab[type=top]", "smithing_table", "spruce_slab[type=top]", "grindstone[face=floor,facing={s}]", "spruce_slab[type=top]", "crafting_table", "raw_copper_block", "raw_gold_block")): one(x, 58, -6, b)
    one(-5, 59, -6, "coal_block"); one(-3, 59, -6, "lantern"); one(1, 59, -6, "candle[candles=3,lit=true]"); one(-1, 59, -6, "flower_pot")
    box(-6, 58, 6, -4, 58, 6, "spruce_log[axis=z]"); box(-6, 59, 6, -5, 59, 6, "spruce_log[axis=z]"); one(-6, 60, 6, "stripped_spruce_log[axis=z]"); box(1, 58, 6, 3, 58, 6, "barrel[facing={n}]"); one(2, 59, 6, "barrel[facing={n}]")
    for x in (0, 4): one(x, 61, 6, "orange_wall_banner[facing={n}]")
    for x in (-4, 5): one(x, 64, 0, "lantern[hanging=true]")
    # the Skill Garden: mats, file cabinets, the desk with a blue and a pink cloth, jars, and beds of flowers
    box(-6, 66, -4, 6, 66, 4, "bamboo_mosaic"); one(6, 66, 4, "ladder[facing={n}]")
    book = lambda *on: "chiseled_bookshelf[facing={n}," + ",".join(f"slot_{i}_occupied={str(i in on).lower()}" for i in range(6)) + "]"; shelf = (book(0, 1, 2, 4), book(0, 2, 3, 4, 5), book(1, 3, 4)); drawer = "barrel[facing={n}]"
    for x in range(-6, 3):
        for y in (67, 68): one(x, y, 4, drawer if (x + y) % 2 else shelf[(x + 6) // 2 % 3])
    for x, b in ((-6, "potted_fern"), (-5, "decorated_pot[facing={n}]"), (-3, "potted_blue_orchid"), (-2, "decorated_pot[facing={n}]"), (0, "potted_allium"), (1, "decorated_pot[facing={n}]")): one(x, 69, 4, b)
    for x in (-4, -1, 2): one(x, 70, 4, "magenta_wall_banner[facing={n}]")
    box(-4, 67, 1, 0, 67, 1, "stripped_spruce_wood"); box(-4, 68, 1, -3, 68, 1, "light_blue_carpet"); box(-2, 68, 1, -1, 68, 1, "pink_carpet"); one(0, 68, 1, "potted_pink_tulip"); one(1, 67, 1, "lectern[facing={n},has_book=false]"); one(0, 67, -3, "enchanting_table")
    for x, d, fl in ((-6, "{e}", ("blue_orchid", "flowering_azalea", "allium", "pink_petals[facing={n},flower_amount=4]", "azure_bluet", "azalea")), (6, "{w}", ("azalea", "cornflower", "pink_petals[facing={s},flower_amount=4]", "lily_of_the_valley", "flowering_azalea"))):
        s = -1 if x > 0 else 1
        for z, b in zip(range(-4, 2), fl): one(x, 67, z, "moss_block"); one(x, 68, z, b); one(x + s, 67, z, f"spruce_trapdoor[facing={d},half=bottom,open=true]")
    # Vysache's lookout: mats, a low table between two cushions, his alcove with a bonsai and a scroll, and his bed
    box(-4, 74, -3, 4, 74, 3, "bamboo_mosaic"); one(4, 74, 3, "ladder[facing={n}]")
    box(-1, 75, -1, 1, 75, -1, "dark_oak_slab[type=bottom]"); box(-1, 75, 0, 1, 75, 0, "red_carpet"); box(-1, 75, -2, 1, 75, -2, "red_carpet")
    box(-4, 75, 3, 0, 75, 3, WOOD); one(-4, 76, 3, "potted_flowering_azalea_bush"); one(-2, 77, 3, "white_wall_banner[facing={n}]"); one(0, 76, 3, "decorated_pot[facing={n}]"); one(1, 75, 3, "barrel[facing={n}]"); one(1, 76, 3, "candle[candles=2,lit=true]")
    one(-4, 75, -2, "red_bed[facing={n},part=foot,occupied=false]"); one(-4, 75, -3, "red_bed[facing={n},part=head,occupied=false]"); one(4, 75, -3, "potted_cherry_sapling"); one(-3, 75, -3, "barrel[facing=up]"); one(-3, 76, -3, "lantern")


def palace():
    kx, kz = KEEP
    # stone foot, veranda and the front hall
    fill(-24, 46, -18, 24, 46, 0, "polished_andesite"); fill(-24, 47, -18, 24, 47, 0, WOOD); fill(kx - 12, 46, 0, kx + 12, 47, kz + 10, "polished_andesite"); fill(-23, 46, -17, 23, 46, -1, "polished_andesite")
    fill(-22, 47, -16, 22, 47, -2, "bamboo_mosaic")
    for x in range(-24, 25):
        if x % 4: fill(x, 46, -18, x, 46, -18, "air")
        if abs(x) > 4: fill(x, 48, -18, x, 48, -18, "mangrove_fence")
    for z in range(-17, 1):
        for x in (-24, 24): fill(x, 48, z, x, 48, z, "mangrove_fence")
    fill(-3, 46, -20, 3, 46, -18, "polished_andesite"); fill(-3, 46, -20, 3, 46, -20, "stone_brick_stairs[facing={s}]"); fill(-3, 47, -19, 3, 47, -19, "stone_brick_stairs[facing={s}]"); fill(-3, 47, -18, 3, 47, -18, "polished_andesite")
    fill(-22, 48, -16, 22, 53, -2, "air")
    for x in range(-22, 23):
        for z in range(-16, -1):
            if abs(x) != 22 and z not in (-16, -2): continue
            i = abs(x) if z in (-16, -2) else z + 9; post = i in (4, 10, 16, 22) if z in (-16, -2) else abs(i) in (7, 1)
            for y in range(48, 54): fill(x, y, z, x, y, z, WOOD if post or y in (51, 53) else "palace_boards" if y == 52 else "paper_window")
    fill(-1, 48, -16, 1, 50, -16, "air"); fill(-22, 53, -16, 22, 53, -2, WOOD)
    for x in (-4, 4): fill(x, 46, -21, x, 46, -21, "gold_block"); fill(x, 47, -21, x, 53, -21, WOOD); fill(x, 53, -21, x, 53, -16, WOOD)
    fill(-4, 53, -21, 4, 53, -21, WOOD)
    for x in (-16, -8, 0, 8, 16): fill(x, 52, -9, x, 52, -9, "lantern[hanging=true]")
    for x in (-6, 6):                                         # the red lantern posts by the steps
        fill(x, 46, -21, x, 46, -21, "polished_andesite"); fill(x, 47, -21, x, 47, -21, "mangrove_fence"); fill(x, 48, -21, x, 48, -21, "lantern[hanging=true]"); fill(x, 49, -21, x, 49, -21, "stone_brick_slab")
    # the keep: Vysache's hall at the bottom, three storeys above it, and the small tower
    tier(kx, kz, 12, 10, 48, 57); tier(kx, kz, 9, 7, 58, 66); tier(kx, kz, 7, 5, 67, 74, 3); tier(kx, kz, 5, 4, 75, 81, 5); tier(-18, 10, 4, 4, 46, 56); tier(-18, 10, 3, 3, 57, 62, 3)
    fill(kx - 11, 56, kz - 9, kx + 11, 56, kz + 9, WOOD); fill(kx - 8, 65, kz - 6, kx + 8, 65, kz + 6, WOOD); fill(kx - 6, 73, kz - 4, kx + 6, 73, kz + 4, WOOD)     # ceilings of their own: the floors above are of stone and mats
    fill(kx - 11, 47, kz - 9, kx + 11, 47, kz + 9, "bamboo_mosaic"); fill(kx - 1, 47, kz - 9, kx + 1, 47, kz + 6, "red_wool"); fill(kx - 5, 48, kz + 4, kx + 5, 48, kz + 9, WOOD); fill(kx - 4, 48, kz + 4, kx + 4, 48, kz + 8, "bamboo_mosaic")
    fill(kx - 2, 46, -1, kx + 2, 47, 1, WOOD); fill(kx - 2, 48, -2, kx + 2, 51, 2, WOOD); fill(kx - 1, 48, -2, kx + 1, 50, 2, "air")
    for x in (kx - 8, kx + 8):
        for z in (kz - 5, kz + 5): fill(x, 48, z, x, 56, z, WOOD); fill(x, 48, z, x, 48, z, "gold_block")
    for x in (kx - 5, kx, kx + 5):
        for z in (kz - 4, kz + 3): fill(x, 55, z, x, 55, z, "iron_chain[axis=y]"); fill(x, 54, z, x, 54, z, "lantern[hanging=true]")
    for x, z, y0, y1 in ((kx + 8, kz + 6, 48, 57), (kx + 6, kz + 4, 58, 66), (kx + 4, kz + 3, 67, 74)): fill(x, y0, z + 1, x, y1, z + 1, WOOD); fill(x, y0, z, x, y1, z, "ladder[facing={n}]")
    for y in (64, 72, 80): fill(kx, y, kz, kx, y, kz, "lantern[hanging=true]")
    furnish()
    for x, z in ((-18, 6),): fill(x, 46, z, x, 47, z, "air")
    fill(-18, 55, 10, -18, 55, 10, "lantern[hanging=true]"); fill(-18, 61, 10, -18, 61, 10, "lantern[hanging=true]")


# ------------------------------------------------------------------ the roofs, as one model
PROFILE = ((0, 0), (2.5, 0.8), (5, 2.0), (8, 4.1), (12, 7.6)); MID = 69; UNIT = 0.84
def curve(d): return float(np.interp(d, *zip(*PROFILE)))


class Roof:
    SIZE = {"palace_roof": 4, "palace_eaves": 4}                # blocks across a texture (1 for the others)
    def __init__(self): self.e, self.tex, self.cuts, self.solid = [], {}, {}, []
    def t(self, tex): return self.tex.setdefault(tex, f"t{len(self.tex)}")
    def strip(self, side, t0, t1, p0, h0, p1, h1, end=None, under=True):
        """A sloping strip that looks to `side`: from t0 to t1 along it, from (p0, h0) at its lower edge to (p1, h1). end: this piece is a hip's end."""
        run = abs(p1 - p0); L = math.hypot(run, h1 - h0); ang = math.degrees(math.atan2(h1 - h0, run)); ns = side in "ns"; w = t1 - t0; c = ((t0 + t1) / 2, (h0 + h1) / 2, (p0 + p1) / 2) if ns else ((p0 + p1) / 2, (h0 + h1) / 2, (t0 + t1) / 2)
        if not end and w > 4.001:
            n = math.ceil(w / 4 - 1e-6)
            for i in range(n): self.strip(side, t0 + w * i / n, t0 + w * (i + 1) / n, p0, h0, p1, h1, None, under)
            return
        lo = (c[0] - w / 2, c[1], c[2] - L / 2) if ns else (c[0] - L / 2, c[1], c[2] - w / 2); hi = (c[0] + w / 2, c[1], c[2] + L / 2) if ns else (c[0] + L / 2, c[1], c[2] + w / 2)
        rot = ("x", -ang if side == "n" else ang, c) if ns else ("z", -ang if side == "e" else ang, c); f = {}
        for face, turn, tex in (("up", {"n": 180, "s": 0, "e": 270, "w": 90}, "palace_roof"), ("down", {"n": 0, "s": 180, "e": 270, "w": 90}, "palace_eaves")):
            if face == "down" and not under: continue
            if end:
                key = f"{'roof' if face == 'up' else 'eaves'}_{round(w * 4)}_{round(L * 32)}"; self.cuts[key] = (face == "up", w, L); right = (end == "R") == (face == "up"); u = [0, w * 4] if right else [w * 4, 0]; uv = [u[0], 0, u[1], L * 4]; tx = "palace_" + key
            else: uv, tx = [0, 0, w * 4, L * 4], tex
            f[face] = {"uv": [round(q, 3) for q in uv], "texture": "#" + self.t(tx), "rotation": turn[side]}
        self.e.append((lo, hi, f, rot))
    def bar(self, p, q, w, h, tex):
        """A beam from p to q, `w` wide and `h` high."""
        d = [b - a for a, b in zip(p, q)]; L = math.dist(p, q); n = max(1, math.ceil(L / 4)); ax, ay = -math.degrees(math.asin(d[1] / L)), math.degrees(math.atan2(d[0], d[2])); ay += 0.1 * (round(abs(ay)) % 90 == 45); k = 16 / self.SIZE.get(tex, 1)
        for i in range(n):
            c = [a + b * (i + 0.5) / n for a, b in zip(p, d)]; l = L / n; f = {}
            for face, (a, b) in {"up": (w, l), "down": (w, l), "east": (l, h), "west": (l, h), "north": (w, h), "south": (w, h)}.items():
                if face == "north" and i or face == "south" and i < n - 1: continue
                f[face] = {"uv": [0, 0, round(min(16, a * k), 3), round(min(16, b * k), 3)], "texture": "#" + self.t(tex)}
            self.e.append(((c[0] - w / 2, c[1] - h / 2, c[2] - l / 2), (c[0] + w / 2, c[1] + h / 2, c[2] + l / 2), f, ("xyz", (round(ax, 3), round(ay, 3)), c)))
    def box(self, x, y, z, w, h, d, tex): self.e.append(((x - w / 2, y, z - d / 2), (x + w / 2, y + h, z + d / 2), {f: {"uv": [0, 0, min(16, 16 * a), min(16, 16 * b)], "texture": "#" + self.t(tex)} for f, (a, b) in {"up": (w, d), "down": (w, d), "north": (w, h), "south": (w, h), "east": (d, h), "west": (d, h)}.items()}, None))

    def segs(self, d0, d1): p = [d0] + [d for d, _ in PROFILE if d0 < d < d1] + [d1]; return list(zip(p, p[1:]))
    def hip(self, cx, cz, a, b, y0, d1):
        """Four sloping sides round a middle, from the eaves (a, b away from it) `d1` inwards."""
        for d, e in self.segs(0, d1):
            for side, s, half, off in (("n", -1, a, b), ("s", 1, a, b), ("w", -1, b, a), ("e", 1, b, a)):
                m, o = (cx, cz) if side in "ns" else (cz, cx); h0, h1 = y0 + curve(d), y0 + curve(e); p0, p1 = o + s * (off - d), o + s * (off - e); self.strip(side, m - half + e, m + half - e, p0, h0, p1, h1, None, d < 4); plus = {"n": "L", "s": "R", "e": "L", "w": "R"}[side]
                for sg in (-1, 1): t = sorted((m + sg * (half - e), m + sg * (half - d))); self.strip(side, *t, p0, h0, p1, h1, plus if sg > 0 else "LR"[plus == "L"], d < 4)
            for sx in (-1, 1):
                for sz in (-1, 1): self.bar((cx + sx * (a - d), y0 + curve(d) + 0.1, cz + sz * (b - d)), (cx + sx * (a - e), y0 + curve(e) + 0.1, cz + sz * (b - e)), 0.42, 0.34, "roof_ridge")
        for sz in (-1, 1): self.bar((cx - a, y0 - 0.12, cz + sz * b), (cx + a, y0 - 0.12, cz + sz * b), 0.3, 0.26, "palace_ends"); self.bar((cx - a, y0 + 0.08, cz + sz * b), (cx + a, y0 + 0.08, cz + sz * b), 0.34, 0.16, "roof_ridge")
        for sx in (-1, 1): self.bar((cx + sx * a, y0 - 0.12, cz - b), (cx + sx * a, y0 - 0.12, cz + b), 0.3, 0.26, "palace_ends"); self.bar((cx + sx * a, y0 + 0.08, cz - b), (cx + sx * a, y0 + 0.08, cz + b), 0.34, 0.16, "roof_ridge")
        self.solid.append(("hip", cx, cz, a, b, y0, d1))
    def gable(self, axis, c, t0, t1, half, y0, d0=0, fronts=(0,), inset=0.7, rabbit=1.0, crest=True):
        """Two slopes up to a ridge along `axis`, from t0 to t1 (t0: the front); the red gable stands `inset` behind the edge. d0: how far up the profile it starts."""
        g = lambda d: curve(d + d0) - curve(d0); q = lambda s, t, h: (c + s, h, t) if axis == "z" else (t, h, c + s); up = y0 + g(half)
        for d, e in self.segs(d0, d0 + half):
            d, e = d - d0, e - d0
            for s in (-1, 1): self.strip(("we" if axis == "z" else "ns")[s > 0], t0, t1, c + s * (half - d), y0 + g(d), c + s * (half - e), y0 + g(e), None, half > 6.2)
            for i in fronts:
                t = (t0, t1)[i]
                for s in (-1, 1): self.bar(q(s * (half - d), t, y0 + g(d) - 0.14), q(s * (half - e), t, y0 + g(e) - 0.14), 0.26, 0.42, "palace_ends"); self.bar(q(s * (half - d), t, y0 + g(d) + 0.14), q(s * (half - e), t, y0 + g(e) + 0.14), 0.5, 0.2, "roof_ridge")
        self.bar(q(0, t0 - 0.2, up + 0.16), q(0, t1 + 0.2 * (1 in fronts), up + 0.16), 0.6, 0.5, "roof_ridge"); key = f"gable_{round(half * 4)}_{round(d0 * 4)}"; self.cuts[key] = (g, 2 * half, g(half), crest)
        for i in fronts:
            t = (t0 + inset, t1 - inset)[i]; lo, hi = q(-half, t, y0), q(half, t, up); f = {"uv": [0, 0, 16, 16], "texture": "#" + self.t("palace_" + key)}; self.e.append((lo, hi, {k: f for k in (("north", "south") if axis == "z" else ("east", "west"))}, None))
            if rabbit: self.rabbit(*q(0, (t0 - 0.1, t1 + 0.1)[i], up + 0.36), rabbit)
        self.solid.append(("gable", axis, c, t0, t1, half, y0, d0))
    def rabbit(self, x, y, z, k):
        self.box(x, y, z, 0.95 * k, 0.8 * k, 0.8 * k, "rabbit_white"); self.box(x, y + 0.06 * k, z, 1.0 * k, 0.45 * k, 0.9 * k, "rabbit_white")
        for sz in (-1, 1):
            for s in (-1, 1): self.box(x + s * 0.24 * k, y + 0.48 * k, z + sz * 0.4 * k, 0.15 * k, 0.18 * k, 0.06 * k, "dark_ends")
        for s in (-1, 1): self.box(x + s * 0.24 * k, y + 0.8 * k, z, 0.22 * k, 0.75 * k, 0.2 * k, "rabbit_white")

    def write(self):
        o = (0, MID, 0); f = lambda p: [round((v - q) * UNIT + 8, 4) for v, q in zip(p, o)]; out = []
        for lo, hi, faces, rot in self.e:
            e = {"from": f(lo), "to": f(hi), "faces": faces}; assert min(e["from"]) >= -16 and max(e["to"]) <= 32, (e["from"], e["to"])
            if rot and rot[0] == "xyz": e["rotation"] = {"x": rot[1][0], "y": rot[1][1], "z": 0, "origin": f(rot[2])}
            elif rot: e["rotation"] = {"axis": rot[0], "angle": round(rot[1], 3), "origin": f(rot[2])}
            out.append(e)
        where = lambda k: "minecraft:block/gold_block" if k == "gold" else f"slf:block/{k}"; T = A / "textures" / "block"
        gen_blocks.dump(A / "models" / "build" / "palace.json", {"credit": "SLF.Mine", "textures": {**{v: where(k) for k, v in self.tex.items()}, "particle": "slf:block/palace_roof"}, "elements": out}); gen_blocks.dump(A / "items" / "build" / "palace.json", {"model": {"type": "minecraft:model", "model": "slf:build/palace"}})
        P = palace_art; save_png(P.img(P.tiles()), T / "palace_roof.png"); save_png(P.img(P.boards()), T / "palace_eaves.png"); save_png(P.img(np.tile(P.BLUE[3], (32, 32, 1))), T / "roof_ridge.png"); save_png(P.img(np.tile(P.WHITE[4], (32, 32, 1))), T / "rabbit_white.png"); save_png(P.screen(), T / "palace_screen.png")
        for k, v in self.cuts.items(): save_png(P.gable(*v) if k.startswith("gable") else P.corner(P.tiles() if v[0] else P.boards(), v[1], v[2]), T / f"palace_{k}.png")
        return len(out), sum(len(e["faces"]) for e in out)
    def barriers(self):
        """Something to stand on under the tiles (only where no block is yet)."""
        H = np.full((SHAPE[0], SHAPE[2]), -99.0); x, z = X[:, 0, :], Z[:, 0, :]
        for s in self.solid:
            if s[0] == "hip": _, cx, cz, a, b, y0, d1 = s; d = np.minimum(a - np.abs(x - cx), b - np.abs(z - cz)); h = np.where((d > 0.4) & (d <= d1), y0 + np.interp(d, *zip(*PROFILE)), -99)
            else: _, ax, c, t0, t1, half, y0, d0 = s; u, t = (x, z) if ax == "z" else (z, x); d = half - np.abs(u - c); h = np.where((d > 0.4) & (t >= t0) & (t <= t1), y0 + np.interp(d + d0, *zip(*PROFILE)) - curve(d0), -99)
            for i, k in zip(*np.nonzero(h > 0)):
                y = int(round(h[i, k])) - 1 - LO[1]
                if V[i, y, k] == 0: V[i, y, k] = nid("barrier")


def roofs():
    r = Roof(); kx, kz = KEEP
    r.hip(0, -9, 25.5, 10.5, 53.4, 4.5); r.gable("x", -9, -19, 19, 6, 53.4 + curve(4.5), 4.5, fronts=(0, 1), rabbit=1.4)                       # the front hall
    r.gable("z", 0, -23.5, -9, 6.5, 53.6, fronts=(0,), rabbit=1.35)                                                                             # its porch
    r.hip(kx, kz, 15.5, 13.5, 57.3, 6); r.hip(kx, kz, 12.5, 10.5, 66.2, 5); r.hip(kx, kz, 10.5, 8.5, 74.2, 5)
    r.hip(kx, kz, 8.5, 7.5, 81.3, 3); r.gable("z", kx, kz - 6, kz + 6, 5.5, 81.3 + curve(3), 3, fronts=(0, 1), rabbit=0)
    for x in (kx - 6.5, kx + 6.5): r.gable("z", x, kz - 13.2, kz - 7, 4.5, 58.0, rabbit=0.9)
    r.gable("z", kx, kz - 10.2, kz - 5, 5, 67, rabbit=1.0); r.gable("z", kx, kz - 8.2, kz - 4, 3.2, 74.9, rabbit=0, crest=False)
    r.hip(-18, 10, 7.5, 7.5, 56.3, 4); r.hip(-18, 10, 6.5, 6.5, 62.3, 2.5); r.gable("z", -18, 5.2, 14.8, 4, 62.3 + curve(2.5), 2.5, fronts=(0, 1), rabbit=0); r.gable("z", -18, 3, 7, 3.4, 57, rabbit=0.8)
    for x, y, z in ((kx, 81.3 + curve(8.5) + 0.4, kz), (-18, 62.3 + curve(6.5) + 0.4, 10)): r.box(x, y, z, 0.7, 0.5, 0.7, "gold"); r.box(x, y + 0.5, z, 0.4, 1.0, 0.4, "gold"); r.box(x, y + 1.5, z, 0.2, 1.2, 0.2, "gold")
    return r


# ------------------------------------------------------------------ structure files
def nbt(tag, v):
    s = lambda t: struct.pack(">H", len(t.encode())) + t.encode()
    if tag == 3: return struct.pack(">i", v)
    if tag == 8: return s(v)
    if tag == 9: return struct.pack(">bi", v[0], len(v[1])) + b"".join(nbt(v[0], q) for q in v[1])
    return b"".join(struct.pack(">b", t) + s(k) + nbt(t, q) for k, (t, q) in v.items()) + b"\0"


def structure(path, size, cells, palette):
    """cells: [(x, y, z, palette index)]."""
    pal = [{"Name": (8, n.split("[")[0]), **({"Properties": (10, {k: (8, v) for k, v in (q.split("=") for q in n.split("[")[1][:-1].split(","))})} if "[" in n else {})} for n in palette]
    raw = b"\x0a\0\0" + nbt(10, {"DataVersion": (3, DATA_VERSION), "size": (9, (3, list(size))), "palette": (9, (10, pal)), "blocks": (9, (10, [{"pos": (9, (3, [int(c) for c in q[:3]])), "state": (3, int(q[3]))} for q in cells])), "entities": (9, (10, []))})
    if path.exists() and gzip.decompress(path.read_bytes()) == raw: return                                                    # another zlib packs the same thing differently
    path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(gzip.compress(raw, 9, mtime=0))


def turned(b, k):
    """The state to save so that the game's own k quarter turns make it `b` again."""
    s = dict(gen_blocks.STATE[b]); ring = ("north", "east", "south", "west")
    for i, d in enumerate(ring): s[d] = gen_blocks.STATE[b][ring[(i + k) % 4]]
    return s


def structures():
    way = lambda b: b.replace("{n}", "north").replace("{s}", "south").replace("{e}", "east").replace("{w}", "west"); P, O = [], []; made = set(); kept = V.copy(); step = 39
    for j in range(0, SHAPE[1], step):
        for i in range(0, SHAPE[0], step):
            for k in range(0, SHAPE[2], step):
                part = V[i:i + step, j:j + step, k:k + step]; ids = [n for n in np.unique(part) if n]; own = [n for n in ids if names[n] in OURS]; rest = [n for n in ids if names[n] not in OURS]; pos = (i + LO[0], j + LO[1], k + LO[2])
                if rest:
                    m = np.isin(part, rest); c = np.argwhere(m); c = c[np.lexsort((c[:, 2], c[:, 0], c[:, 1]))]; f = f"p{len(P)}"; structure(ST / f"{f}.nbt", part.shape, [(*q, rest.index(part[tuple(q)])) for q in c], [way(names[n]) for n in rest]); P.append((f, pos)); made.add(f)
                    f = f.replace("p", "x"); c = np.argwhere(part > 0); c = c[np.lexsort((c[:, 2], c[:, 0], c[:, 1]))]; structure(ST / f"{f}.nbt", part.shape, [(*q, 0 if q[1] + pos[1] >= 0 else 1 if q[1] + pos[1] == -1 else 2) for q in c], ["minecraft:air", "minecraft:grass_block", "minecraft:dirt"]); made.add(f)
                if own:
                    c = np.argwhere(np.isin(part, own)); f = f"_{len(O)}"; O.append((f, pos))
                    for t in range(4):
                        pal = [f"minecraft:{gen_blocks.TYPES[odd]}[{','.join(f'{a}={b}' for a, b in turned(names[n], t).items())}]" for n in own for odd in (0, 1)]
                        structure(ST / f"o{t}{f}.nbt", part.shape, [(*q, own.index(part[tuple(q)]) * 2 + (int(q.sum()) + sum(pos)) % 2) for q in c], pal); made.add(f"o{t}{f}")
    for p in ST.glob("*.nbt"):
        if p.stem not in made: p.unlink()
    return P, O


BIOME = {"has_precipitation": True, "temperature": 0.7, "downfall": 0.6, "effects": {"water_color": "#5fc4d8", "foliage_color": "#a6ffb4", "grass_color": "#8fd873"}, "attributes": {"minecraft:visual/sky_color": "#a9d4f2"}, "spawners": {}, "spawn_costs": {}, "carvers": [], "features": []}
OURS = gen_blocks.BLOCKS; GEN = "# GENERATED by tools/gen_palace.py: edit that, not this file.\n"
def functions(P, O):
    c = lambda p: "^{} ^{} ^{}".format(*[v or "" for v in p]); w = gen_blocks.write; tell = lambda **k: "tellraw @a[distance=..140] " + gen_blocks.json.dumps([{"text": "[Rabituza] ", "color": "gold"}, k]); kx, kz = KEEP; ahead = 57
    w(FN.parent / "palace.mcfunction", GEN + "# Asks first: the tree needs a lot of room.\n" + "tellraw @s " + gen_blocks.json.dumps(["", {"text": "[Rabituza] ", "color": "gold"}, {"text": "The palace on its giant tree is 110 blocks wide and 95 high. It replaces whatever stands within 110 blocks in front of you, so use open, flat ground. ", "color": "yellow"}, {"text": "[Build it here]", "color": "green", "bold": True, "click_event": {"action": "run_command", "command": "/function slf:build/palace/start"}, "hover_event": {"action": "show_text", "value": "Builds it in front of you, its door towards you (takes a few seconds)"}}]) + "\n")
    ways = ((0, "-45..44.999", "none"), (90, "45..134.999", "clockwise_90"), (180, "135..-135.001", "180"), (-90, "-135..-45.001", "counterclockwise_90"))
    w(FN / "start.mcfunction", GEN + "# As the player: the middle of the trunk goes %d blocks ahead of them.\n" % ahead + 'execute if entity @e[tag=slf.palace_new] run return run tellraw @s {text:"A palace is being built already.",color:"red"}\nexecute if score #palace_want slf.timer matches 1.. run return run tellraw @s {text:"A palace is still being built or removed: try again in a moment.",color:"red"}\n'
      + "".join(f"execute if entity @s[y_rotation={r}] rotated {y} 0 positioned ^ ^ ^{ahead} align xyz positioned ~0.5 ~ ~0.5 run return run function slf:build/palace/at {{turn:\"{t}\",n:{i},yaw:{y}}}\n" for i, (y, r, t) in enumerate(ways)))
    w(FN / "at.mcfunction", GEN + "# Where the trunk goes, looking away from the player.\n" + "".join(f"execute positioned ^{x} ^ ^{z} run function slf:build/palace/load\n" for x in range(-64, 65, 16) for z in range(-64, 65, 16))
      + "function slf:block/parity\n# (its ground may not be there yet, so the marker gets its direction right away: @e would not find it)\n$execute if score #odd slf.timer matches 1 positioned ^ ^ ^1 run summon minecraft:marker ~ ~ ~ {Tags:[\"slf.palace\",\"slf.palace_new\"],Rotation:[$(yaw)f,0f]}\n$execute if score #odd slf.timer matches 0 run summon minecraft:marker ~ ~ ~ {Tags:[\"slf.palace\",\"slf.palace_new\"],Rotation:[$(yaw)f,0f]}\n"
      + '$data modify storage slf:build palace set value {turn:"$(turn)",n:$(n)}\nscoreboard players set #palace slf.timer 0\n' + tell(text="The palace is growing ...", color="yellow").replace("@a[distance=..140]", "@s") + "\nschedule function slf:build/palace/step 10t\n")
    w(FN / "load.mcfunction", GEN + "# Keeps this chunk loaded while the palace is being built; the marker remembers that it was us (slf:build/palace/unload).\nexecute store success score #forced slf.timer run forceload query ~ ~\nexecute if score #forced slf.timer matches 1 run return fail\nforceload add ~ ~\nsummon minecraft:marker ~ ~ ~ {Tags:[\"slf.palace_load\"]}\nscoreboard players add #palace_want slf.timer 1\n")
    w(FN / "ready.mcfunction", GEN + "# Succeeds once all the ground is there. A chunk can take seconds to load, and @e only finds its marker after that; without waiting,\n# pieces would be left out and chunks stay loaded for good. After two minutes it goes on regardless.\nexecute store result score #palace_have slf.timer if entity @e[type=minecraft:marker,tag=slf.palace_load]\nexecute if score #palace_have slf.timer < #palace_want slf.timer run scoreboard players add #palace_wait slf.timer 1\nexecute if score #palace_have slf.timer < #palace_want slf.timer unless score #palace_wait slf.timer matches 600.. run return fail\nreturn 1\n")
    wait = lambda f: f"execute store success score #palace_ready slf.timer run function slf:build/palace/ready\nexecute if score #palace_ready slf.timer matches 0 run return run schedule function slf:build/palace/{f} 4t\n"
    w(FN / "unload.mcfunction", GEN + "execute as @e[type=minecraft:marker,tag=slf.palace_load] at @s run forceload remove ~ ~\nkill @e[type=minecraft:marker,tag=slf.palace_load]\nscoreboard players set #palace_want slf.timer 0\nscoreboard players set #palace_wait slf.timer 0\n")
    w(FN / "step.mcfunction", GEN + "# One piece every four ticks, once the ground is loaded.\n" + wait("step") + "execute as @e[tag=slf.palace_new,limit=1] at @s run function slf:build/palace/piece with storage slf:build palace\nscoreboard players add #palace slf.timer 1\nexecute if entity @e[tag=slf.palace_new] run return run schedule function slf:build/palace/step 4t\nfunction slf:build/palace/unload\n")
    jobs = [[f"fill {c((-30, y, -30))} {c((30, y + 7, 30))} minecraft:air"] for y in range(TOP, 96, 8)] + [[f"$place template slf:palace/o$(n){f} {c(p)} $(turn)"] for f, p in O] + [[f"$place template slf:palace/{f} {c(p)} $(turn)"] for f, p in P]        # ours first: lanterns and ladders hang on them
    disp = lambda n, p, item, k, extra: f'summon minecraft:item_display {c(p)} {{Tags:["slf.palace_part","slf.palace_fresh"],{extra}item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:build/{item}"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,1f,0f,0f],scale:[{k}f,{k}f,{k}f],right_rotation:[0f,0f,0f,1f]}}}}'
    jobs.append(["function slf:build/palace/biome", disp("roofs", (0, MID, 0), "palace", round(16 / UNIT, 5), "view_range:8f,brightness:{sky:15,block:0},"), disp("screen", (kx, 51.5, kz + 8.9), "palace_screen", 9, "view_range:2f,"), *[disp("rack", (kx + x, y, kz + z), item, 1.1, "view_range:0.6f,item_display:\"fixed\",").replace("slf:build/", "slf:") for item, x, y, z in RACK], "execute as @e[tag=slf.palace_fresh] run rotate @s ~ 0", "tag @e[tag=slf.palace_fresh] remove slf.palace_fresh"])
    jobs.append([f"execute positioned ^{x} ^{y} ^{z} rotated ~{r} 0 run function slf:npc/body/{n}" for n, x, y, z, r in (("vysache", kx, 49, kz + 6, 180), ("emul", kx + 3, 49, kz + 5, 180), ("rabbit", kx - 4, 49, kz + 5, 180), ("bilac", kx - 1, 58, kz, 230), ("rabbit", kx - 2, 67, kz + 2, 180), ("rabbit", -2, 48, -9, 160), ("rabbit", 3, 46, -25, 180))] + [tell(text="The palace of Rabituza stands. The way up starts at the door in the trunk.", color="green"), "function slf:build/palace/unload", "tag @s remove slf.palace_new"])
    w(FN / "piece.mcfunction", GEN + "# As the palace's marker, with the direction: whatever is due now.\n" + "".join(("$" if "$(" in q else "") + f"execute if score #palace slf.timer matches {i} run " + q.lstrip("$") + "\n" for i, j in enumerate(jobs) for q in j))
    load = "".join(f"execute positioned ^{x} ^ ^{z} run function slf:build/palace/load\n" for x in range(-64, 65, 16) for z in range(-64, 65, 16))
    w(FN / "remove.mcfunction", GEN + '# Takes the nearest palace within 130 blocks away, back to grass.\nexecute if entity @e[tag=slf.palace_new] run return run tellraw @s {text:"Wait until the palace stands.",color:"red"}\nexecute unless entity @e[tag=slf.palace,distance=..130] run return run tellraw @s {text:"No palace here: go closer to its middle.",color:"gray"}\n'
      + "tag @n[tag=slf.palace,distance=..130] add slf.palace_gone\nexecute as @e[tag=slf.palace_gone] at @s run function slf:build/palace/reload\nschedule function slf:build/palace/gone 10t\n")
    w(FN / "reload.mcfunction", GEN + "# As a palace's marker: keep its ground loaded.\n" + load)
    w(FN / "gone.mcfunction", GEN + wait("gone") + "".join(f"execute as @e[tag=slf.palace_gone] at @s if entity @s[y_rotation={r}] run function slf:build/palace/clear {{turn:\"{t}\"}}\n" for y, r, t in ways) + "function slf:build/palace/unload\n")
    w(FN / "clear.mcfunction", GEN + "# As a palace's marker.\n" + f"execute positioned {c((kx, 49, 8))} run kill @e[tag=slf.npc,distance=..40]\nkill @e[tag=slf.palace_part,distance=..80]\nfunction slf:build/palace/biome_off\n" + "".join(f"$place template slf:palace/x{f[1:]} {c(p)} $(turn)\n" for f, p in P) + "kill @e[type=minecraft:item,distance=..90,nbt={Age:0s}]\nkill @s\n")
    # Rabituza's air: green leaves, a pale sky, no monsters. In a file of its own: a biome only arrives with a restart, and until then this one function fails, not all of them
    gen_blocks.dump(ROOT / "data_pack" / "data" / "slf" / "worldgen" / "biome" / "rabituza.json", BIOME); boxes = [((x, y, z), (x + 27, y + 23, z + 27)) for y in range(0, 96, 24) for x in range(-56, 56, 28) for z in range(-56, 56, 28)]
    w(FN / "biome.mcfunction", GEN + "".join(f"fillbiome {c(a)} {c(b)} slf:rabituza\n" for a, b in boxes)); w(FN / "biome_off.mcfunction", GEN + "".join(f"fillbiome {c(a)} {c(b)} minecraft:plains\n" for a, b in boxes))
    # the gold screen behind Vysache
    gen_blocks.dump(A / "models" / "build" / "palace_screen.json", {"credit": "SLF.Mine", "textures": {"t": "slf:block/palace_screen", "particle": "slf:block/palace_screen"}, "elements": [{"from": [0, 1, 7.9], "to": [16, 9, 8.1], "faces": {k: {"uv": [0, 0, 16, 16], "texture": "#t"} for k in ("north", "south")}}]}); gen_blocks.dump(A / "items" / "build" / "palace_screen.json", {"model": {"type": "minecraft:model", "model": "slf:build/palace_screen"}})
    return len(jobs)


def lights():
    """Invisible lights in the open space under the leaves, which would be pitch dark by day; also up in the keep and the passage."""
    free = V == 0; near = free.copy()
    for ax in range(3): near &= np.roll(free, 1, ax) & np.roll(free, -1, ax)
    R = np.hypot(X, Z); roof = np.zeros(SHAPE, bool); roof[:, :-1] = np.cumsum((V > 0)[:, ::-1], 1)[:, ::-1][:, 1:] > 0; put(near & roof & (R < 50) & (Y >= 1) & (Y <= 34) & (X % 7 == 0) & (Z % 7 == 0) & (Y % 8 == 2), "light[level=12]")
    kx, kz = KEEP
    for cx, cz, xs, zs, ys in ((0, -9, range(-20, 21, 5), (-5, 0, 5), (50,)), (kx, kz, (-10, -4, 0, 4, 10), (-7, 0, 7), (50, 54)), (kx, kz, (-6, 0, 6), (-4, 4), (62,)), (kx, kz, (-4, 4), (-3, 2), (70,)), (kx, kz, (-3, 3), (-2, 2), (78,)), (-18, 10, (-2, 2), (-2, 2), (49, 53)), (-18, 10, (-1, 1), (0,), (59,))):
        for x, z, y in product(xs, zs, ys):
            if at(cx + x, y, cz + z) in (0, nid("air")): fill(cx + x, y, cz + z, cx + x, y, cz + z, "light[level=14]")


def plan(): V[:] = 0; tree(); palace(); stairs(); lights(); r = roofs(); r.barriers(); return r


def main():
    r = plan(); n, faces = r.write(); P, O = structures(); jobs = functions(P, O)
    print(f"gen_palace: {int((V > 0).sum())} blocks ({int(np.isin(V, [i for i, q in enumerate(names) if q in OURS]).sum())} of our own) in {len(P)} + {len(O)} pieces, {jobs} steps; roofs {n} boxes, {faces} faces")


if __name__ == "__main__":
    main()
