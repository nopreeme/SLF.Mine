"""Secondil's main street from the inside, after the anime's pictures: the inn that closes the view, the tower behind it, and the rooms of the shops.
Drawn like the houses (houses.py): facing south around the front door, x to the east, the house at negative z."""
from __future__ import annotations

from . import townhouse, weathered as W

PLANKS, DARK, POST = "spruce_planks", "dark_oak_planks", "stripped_dark_oak_log[axis=y]"
BRICKS, STONE = "slf:white_town_bricks", "polished_andesite"


def words(f, x, y, z, out, text, scale, ink="#33281c"):
    """Words on a board, `out` blocks before the middle of the block at x, z, read from the front."""
    a, b, c = f.at(x, 0, z); q = f.at(x, 0, z + 1); s = f"{scale}f"
    f.c.props.append((a + 0.5 + (q[0] - a) * out, b + y, c + 0.5 + (q[2] - c) * out, f'{{Tags:["slf.world_part"],Rotation:[{f.yaw()}f,0f],text:{{text:"{text}",color:"{ink}"}},line_width:300,background:0,shadow:0b,transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[{s},{s},{s}]}}}}', "text_display"))


def ware(f, x, y, z, item, scale=0.8, out=0.0, lean=0.0, flat=False):
    """A thing for sale: standing up (or lying `flat`), turned by `lean` (sine of half the angle)."""
    a, b, c = f.at(x, 0, z); q = f.at(x, 0, z + 1); s = f"{scale}f"; k = (1 - lean * lean) ** 0.5; what = f'id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"{item}"}}' if ":" in item else f'id:"minecraft:{item}",count:1'
    turn = "[-0.7071f,0f,0f,0.7071f]" if flat else f"[0f,0f,{lean:.4f}f,{k:.4f}f]"
    f.c.props.append((a + 0.5 + (q[0] - a) * out, b + y, c + 0.5 + (q[2] - c) * out, f'{{Tags:["slf.world_part"],Rotation:[{(f.yaw() + 180) % 360}f,0f],item:{{{what}}},transformation:{{translation:[0f,0f,0f],left_rotation:{turn},right_rotation:[0f,0f,0f,1f],scale:[{s},{s},{s}]}}}}', "item_display"))


def panelling(f, x0, x1, z0, z1, free=()):
    """Dark boards along the walls, as high as one's waist."""
    for x in range(x0, x1 + 1):
        for z, way in ((z0, "south"), (z1, "north")):
            if (x, z) not in free and f.get(x, 0, z) == "air": f.set(x, 0, z, f"dark_oak_trapdoor[facing={way},half=bottom,open=true]")
    for z in range(z0 + 1, z1):
        for x, way in ((x0, "east"), (x1, "west")):
            if (x, z) not in free and f.get(x, 0, z) == "air": f.set(x, 0, z, f"dark_oak_trapdoor[facing={way},half=bottom,open=true]")


# ---- the shops: h half the width, b the back wall; the ladder stands at (-h + 1, b + 1), the chimney at (h - 1, b + 1); the front row z = -1 is street where the upper floor juts out
def counter(f, h, z, what=PLANKS): f.fill(-h + 2, 0, z, h - 1, 0, z, what); f.set(-h + 1, 0, z, "spruce_fence_gate[facing=south]")


def armour(f, h, b, r):
    """The smith's: a thick counter with drawings pinned to it, a hearth of dark stone, a chest with a padlock, arms on a brown wall."""
    counter(f, h, -5, DARK); f.fill(h - 1, 0, b + 1, h - 1, 3, b + 1, "deepslate_bricks"); f.fill(h - 2, 2, b + 1, h - 2, 2, b + 1, "deepslate_bricks"); f.set(h - 2, 0, b + 1, "campfire[facing=south,lit=true]"); f.set(h - 1, 0, -6, "anvil[facing=east]")
    f.set(-h + 2, 0, b + 1, "chest[facing=south]"); W.prop(f, 0, 1, b + 1, "weapon_panel"); f.fill(-1, -1, -3, 1, -1, -3, PLANKS); W.prop(f, 0, 0, -3, "rug_small"); f.set(h - 1, 1, -5, "soul_lantern[hanging=false]")
    for x in (-1, 1): W.prop(f, x, 0, -4, "papers")
    for y, item, lean in ((1.95, "slf:mire_straight_sword", 0.38), (1.35, "iron_sword", 0.38), (0.9, "iron_axe", 0.38)): ware(f, 0, y, b + 1, item, 0.9, -0.36, lean)


def potions(f, h, b, r):
    """Honey-brown boards, a booth with a heavy beam over it, shelves of blue and green bottles from wall to wall."""
    counter(f, h, -5); f.fill(-h + 2, 3, -5, h - 1, 3, -5, POST.replace("y", "x")); f.fill(h - 1, 1, -5, h - 1, 2, -5, POST); f.set(1, 1, -5, "lantern[hanging=false]"); f.set(-1, 1, -5, "brewing_stand")
    for x in range(-h + 2, h - 1): f.set(x, 0, b + 1, "barrel[facing=south]"); [W.prop(f, x, y, b + 1, "bottles") for y in (1, 2)]
    f.set(h - 1, 0, -2, "water_cauldron[level=3]")


def maps(f, h, b, r):
    """Boards all round, a counter that turns a corner, maps on it, barrels full of rolls."""
    counter(f, h, -5); W.prop(f, 0, 1, -5, "map_sheet"); W.prop(f, h - 1, 1, -5, "map_sheet"); W.prop(f, 0, 1, b + 1, "map_wall")
    for x, z in ((h - 1, -2), (-h + 1, -2)): f.set(x, 0, z, "barrel[facing=up]"); W.prop(f, x, 1, z, "rolls")
    f.set(-1, 1, -5, "lantern[hanging=false]") if h > 2 else None


def fruits(f, h, b, r):
    counter(f, h, -4)
    for i, x in enumerate(range(-h + 2, h)): W.put(f, x, 1, -4, "fruit_red" if i % 2 else "fruit_gold", 0.8, False)
    for x in range(-h + 2, h - 1): f.set(x, 0, b + 1, "barrel[facing=up]"); f.set(x, 1, b + 1, ("melon", "pumpkin", "composter")[x % 3])
    f.set(h - 1, 0, -2, "potted_red_tulip")


def clothes(f, h, b, r):
    counter(f, h, -5); f.set(0, 1, -5, "red_carpet"); f.set(1, 1, -5, "light_blue_carpet"); f.set(h - 1, 0, -2, "loom[facing=west]")
    for x, c in zip(range(-h + 2, h - 1), ("green", "white", "blue", "red", "yellow")): f.set(x, 0, b + 1, f"{c}_wool"); f.set(x, 1, b + 1, f"{('brown', 'cyan', 'white', 'orange', 'lime')[x % 5]}_wool")
    for x, item in ((-1, "leather_chestplate"), (0, "leather_helmet"), (1, "leather_boots")): ware(f, x, 2.5, b + 1, item, 0.75, -0.42)


def tools_(f, h, b, r):
    counter(f, h, -5); f.set(1, 1, -5, "lantern[hanging=false]"); f.set(h - 1, 0, -2, "smithing_table")
    for x in range(-h + 2, h - 1): f.set(x, 0, b + 1, "barrel[facing=south]")
    for x, item in ((-1, "iron_pickaxe"), (0, "iron_shovel"), (1, "iron_hoe")): ware(f, x, 1.6, b + 1, item, 0.9, -0.42)
    f.set(-h + 1, 0, -2, "barrel[facing=up]"); ware(f, -h + 1, 1.3, -2, "fishing_rod", 0.8)


def bakery(f, h, b, r):
    counter(f, h, -4); f.set(h - 1, 0, b + 1, "smoker[facing=south,lit=true]"); f.set(h - 2, 0, b + 1, "furnace[facing=south,lit=true]")
    for x, item in zip(range(-h + 2, h), ("bread", "cookie", "bread", "pumpkin_pie", "bread")): ware(f, x, 1.05, -4, item, 0.7, 0, 0, True)
    for x in range(-h + 2, h - 2): f.set(x, 0, b + 1, "barrel[facing=south]"); f.set(x, 1, b + 1, ("cake", "hay_block[axis=x]")[x % 2])


def lamps(f, h, b, r): f.set(h - 1, 0, -3, "barrel[facing=up]"); f.set(h - 1, 1, -3, "lantern[hanging=false]"); f.set(h - 1, 0, -4, "barrel[facing=up]"); f.set(h - 1, 1, -4, "soul_lantern[hanging=false]"); f.set(0, 0, b + 1, "barrel[facing=south]"); f.set(0, 1, b + 1, "lantern[hanging=false]")


ROOMS = {"smith": armour, "potions": potions, "maps": maps, "fruits": fruits, "clothes": clothes, "tools": tools_, "bakery": bakery, "lamps": lamps}


# ---- the inn
def inn(f):
    """Three white floors with brown corners and bands under a pale hipped roof with one dormer, 宿屋 in blue light on it. x -7..8, z 0..-8."""
    X0, X1, B = -7, 8, -8; wall, band = "slf:cream_plaster", "dark_oak_planks"; f.fill(X0 - 1, 0, 1, X1 + 1, 24, B, "air"); f.fill(X0, -2, 0, X1, -2, B, "cobblestone"); f.fill(X0, -1, 0, X1, -1, B, PLANKS)
    glass = (-5, -2, 3, 6)
    for n in range(3):
        for x in range(X0, X1 + 1):
            for z in range(B, 1):
                y = 4 * n; side = x in (X0, X1); end = z in (B, 0); f.set(x, y + 3, z, band if side or end else PLANKS)
                if not (side or end): continue
                for i in range(3):
                    seen = i > 0 and ((end and x in glass and not (n == 0 and z == B and x in (-5, 6))) or (side and z in (-2, -6))); f.set(x, y + i, z, POST if side and end else (f"slf:white_window_{'low' if i == 1 else 'high'}" if seen else wall))
    # the door, white and double, between flat columns
    for x, hinge in ((0, "right"), (1, "left")):
        for y, p in ((0, "lower"), (1, "upper")): f.set(x, y, 0, f"pale_oak_door[facing=north,half={p},hinge={hinge}]")
        f.set(x, 2, 0, "smooth_quartz"); f.set(x, -1, 1, "smooth_stone"); f.set(x, 3, 1, "smooth_quartz_slab[type=bottom]")
    for x in (-1, 2): f.fill(x, 0, 0, x, 2, 0, "quartz_pillar[axis=y]"); f.set(x, 3, 1, "smooth_quartz_slab[type=bottom]"); f.set(x, 2, 1, "light[level=13,waterlogged=false]"); townhouse.prop(f, x, 1, 1, "wall_lamp", 1.1, True)
    for i in range(6):                                         # the roof, hipped, one block out all round
        a, b, p, q = X0 - 1 + i, X1 + 1 - i, 1 - i, B - 1 + i; y = 12 + i
        for x in range(a, b + 1):
            for z in range(q, p + 1):
                if q == p or z in (p, q) or x in (a, b): way = "north" if z == p else "south" if z == q else "east" if x == a else "west"; f.set(x, y, z, "polished_andesite" if q == p else f"polished_andesite_stairs[facing={way},half=bottom]")
                elif i == 0: f.set(x, y, z, PLANKS)
    for x in range(X0, X1 + 1): f.set(x, 11, 1, "dark_oak_stairs[facing=north,half=top]") if x % 2 else None
    f.fill(-1, 13, -1, 2, 15, -3, wall); f.fill(-1, 13, 0, -1, 15, 0, POST); f.fill(2, 13, 0, 2, 15, 0, POST); f.fill(0, 13, 0, 1, 13, 0, "slf:white_window_low"); f.fill(0, 14, 0, 1, 14, 0, "slf:white_window_high"); f.fill(0, 15, 0, 1, 15, 0, band)
    for z in range(1, -5, -1):                                 # the dormer's gable
        for i in range(3): f.set(-2 + i, 15 + i, z, "acacia_stairs[facing=east]"); f.set(3 - i, 15 + i, z, "acacia_stairs[facing=west]")
        f.set(0, 16, z, "stripped_oak_wood[axis=y]") if z <= 0 else None; f.set(1, 16, z, "stripped_oak_wood[axis=y]") if z <= 0 else None
    W.shop_light(f, 3, 18.6, 0, 1.2, 0, "blue", "宿屋", "Inn", "#b4dcff", 3.2)
    # ---- the reception room
    x0, x1, z0 = X0 + 1, X1 - 1, B + 1
    f.fill(-2, 0, -5, 4, 0, -5, PLANKS); f.fill(-2, 0, -6, -2, 0, -6, "spruce_fence_gate[facing=east]"); f.fill(-2, 0, -7, -2, 0, -7, PLANKS); f.fill(4, 0, -7, 4, 0, -6, PLANKS); f.set(-1, 1, -5, "lantern[hanging=false]"); f.set(4, 1, -5, "potted_fern")
    W.prop(f, 2, 1, -5, "desk_sign"); words(f, 2, 1.1, -5, 0.23, "Reception", 0.42); W.model(f, 0, 1.6, z0, "notice_board", 1.6); W.prop(f, 1, 0, -3, "rug", 2.0); W.model(f, 1, 2.72, -3, "chandelier", 1.15)
    f.set(6, 0, -7, "barrel[facing=up]"); f.set(7, 0, -7, "barrel[facing=south]"); f.set(7, 0, -6, "barrel[facing=up]"); f.set(7, 0, -4, "dark_oak_stairs[facing=east]"); f.set(7, 0, -2, "dark_oak_stairs[facing=east]")
    for i in range(4): f.fill(x0, 0, -3 - i, x0, i, -3 - i, PLANKS); f.set(x0, i, -3 - i, "spruce_stairs[facing=north]")
    f.fill(x0, 3, -3, x0, 3, -5, "air"); f.fill(x0, 0, -7, x0, 2, -7, PLANKS); f.fill(x0 + 1, 4, -2, x0 + 1, 4, -5, "dark_oak_fence"); f.set(x0, 4, -2, "dark_oak_fence")
    panelling(f, x0, x1, z0, -1, {(0, -1), (1, -1), (x0, -1), (x0, -2), (x0 + 1, -1), (x0 + 1, -2)})
    # ---- upstairs: two bedrooms on the street, a landing behind
    for x in (-4, 1, 6): f.fill(x, 4, -1, x, 6, -4, wall)
    f.fill(-4, 4, -5, 6, 6, -5, wall)
    for x, to in ((-3, 1), (2, 1)):
        d = x + 3
        for y, p in ((4, "lower"), (5, "upper")): f.set(d, y, -5, f"spruce_door[facing=south,half={p},hinge=left]")
        f.set(x + 1, 4, -1, "white_bed[facing=south,part=head]"); f.set(x + 1, 4, -2, "white_bed[facing=south,part=foot]"); f.set(x, 4, -1, "spruce_fence"); f.set(x, 5, -1, "lantern[hanging=false]"); f.set(x + 2, 4, -1, "barrel[facing=north]"); f.set(x + 2, 5, -1, "potted_dandelion"); f.set(x, 4, -4, "spruce_stairs[facing=west]"); f.set(x + 1, 6, -3, "lantern[hanging=true]")
        f.set(x, 6, -4, "light[level=12,waterlogged=false]")
    f.set(2, 6, -7, "lantern[hanging=true]"); f.set(-4, 6, -7, "lantern[hanging=true]"); f.set(7, 4, -7, "bookshelf"); f.set(7, 4, -1, "chest[facing=west]"); f.set(1, 10, -4, "lantern[hanging=true]")


def tower(f):
    """Tall and pale over the roofs: a brick shaft, a deep arch with a window on each side, small columns at the corners, a pointed roof of blue-grey."""
    n, high = 3, 27
    for y in range(-3, high + 1):
        for x in range(-n, n + 1):
            for z in range(-n, n + 1):
                e = max(abs(x), abs(z)); m = min(abs(x), abs(z)); s = "air" if e < n and y > high - 9 else BRICKS
                if y in (-1, 0, high - 10, high): s = "smooth_quartz" if e == n else s
                if high - 9 <= y < high and e == n:
                    if m == n: s = "quartz_pillar[axis=y]"
                    elif m < 2 and y < high - 2 or m == 0 and y == high - 2: s = "air"
                if high - 9 <= y < high - 2 and e == n - 1 and (m < 2): s = "light_blue_stained_glass" if m == 0 else BRICKS
                f.set(x, y, z, s)
        if y in (5, 11): [f.set(a, y, b, "brown_stained_glass") for a, b in ((n, 0), (-n, 0), (0, n), (0, -n))]
    for x in range(-n - 1, n + 2):
        for z in range(-n - 1, n + 2):
            if max(abs(x), abs(z)) == n + 1: f.set(x, high, z, "smooth_quartz_slab[type=top]")
    for i in range(12):                                        # the roof, steep, and its spire
        q = max(4 - (i * 2 + 1) // 5, 0)
        for x in range(-q, q + 1):
            for z in range(-q, q + 1):
                if i == 0 or max(abs(x), abs(z)) == q or q == 0: f.set(x, high + 1 + i, z, "light_blue_terracotta" if (i % 3) else "waxed_weathered_cut_copper")
    f.fill(0, high + 13, 0, 0, high + 15, 0, "iron_bars"); f.set(0, high - 1, 0, "lantern[hanging=true]")
    for y, p in ((0, "lower"), (1, "upper")): f.set(0, y, n, f"dark_oak_door[facing=north,half={p}]")
    f.set(0, -1, n + 1, "smooth_stone")
