"""What stands in Firstia: cottages, stalls, the chapel, the smithy, farm buildings. Each is drawn facing south around its front door:
x to the east, y 0 is where people stand, z = 0 is the front wall, the house lies at negative z. Doors and rooms are real: everything can be entered."""
from __future__ import annotations
import random

from . import shops, townhouse, weathered

WOODS = {                                                      # wall boards, posts and beams, roof, ground floor
    "brown": ("spruce_planks", "dark_oak_log", "dark_oak", "spruce_planks"), "shingle": ("spruce_planks", "stripped_dark_oak_log", "spruce", "spruce_planks"), "light": ("oak_planks", "spruce_log", "dark_oak", "oak_planks"),
    "plaster": ("slf:cream_plaster", "dark_oak_log", "spruce", "slf:cream_plaster"), "stonefoot": ("spruce_planks", "dark_oak_log", "dark_oak", "stone_bricks"), "plasterfoot": ("slf:cream_plaster", "spruce_log", "dark_oak", "stone_bricks"), "stone": ("stone_bricks", "dark_oak_log", "dark_oak", "stone_bricks")}
for _look, _tiles in (("cream", "t_orange"), ("red", "t_orange"), ("rose", "t_orange"), ("maroon", "t_red"), ("sage", "t_orange"), ("ochre", "t_orange"), ("grey", "t_orange"), ("stone", "t_red"), ("blue", "t_blue"), ("white", "waxed_cut_copper"), ("whiteblue", "t_blue"), ("teal", "waxed_cut_copper"), ("gold", "t_orange"), ("silver", "waxed_cut_copper"), ("blush", "t_orange"), ("arch", "t_red"), ("tan", "t_orange"), ("awning", "t_orange"), ("gable", "t_orange"), ("dark", "t_red")):
    _wall = townhouse.STYLES[f"t_{_look}"][0]; WOODS[f"t_{_look}"] = (_wall, "stripped_dark_oak_log", _tiles, _wall)                     # Thirdrema: the fronts are townhouse.py's
for _look, _tiles in (("half", "t_orange"), ("tan", "t_orange"), ("red", "t_orange"), ("ochre", "t_red"), ("rose", "t_orange"), ("bar", "t_orange"), ("florist", "t_orange"), ("armour", "deepslate_tile"), ("lamp", "t_orange"), ("fruit", "t_red"), ("clothes", "t_red"), ("tool", "t_orange"), ("bakery", "t_red"), ("potion", "t_orange"), ("maps", "t_orange"), ("smith", "deepslate_tile"), ("crimson", "t_orange")):
    _wall = townhouse.STYLES[f"t_s_{_look}"][0]; WOODS[f"t_s_{_look}"] = (_wall, "stripped_dark_oak_log", _tiles, _wall)               # Secondil
TILES = {"orange": ("slf:orange_roof_tiles", "acacia"), "red": ("slf:red_roof_tiles", "mangrove"), "blue": ("lapis_block", "deepslate_tile"),
         "t_orange": ("waxed_exposed_cut_copper",) * 2, "t_blue": ("waxed_weathered_cut_copper",) * 2, "t_red": ("slf:red_roof_tiles", "mangrove")}            # roofs of whole blocks, and the slabs that go with them
WOODS.update(weathered.LOOKS)                                  # Firstia: weathered boards
FLOWERS = ("potted_poppy", "potted_dandelion", "potted_cornflower", "potted_red_tulip", "potted_oxeye_daisy", "potted_allium")
STONES = (("stone_bricks", 45), ("cobblestone", 20), ("andesite", 10), ("cracked_stone_bricks", 12), ("mossy_stone_bricks", 8), ("mossy_cobblestone", 5))


def pick(r, table): return r.choices([a for a, _ in table], [b for _, b in table])[0]
def log(name, axis): return f"{name}[axis={axis}]"


def roof(f, half, v0, v1, y, wood, gable, along, window=True, bare=False):
    """A steep roof over walls at u = -half..half whose tops are at y; the ridge runs along v0..v1 (local z, or x if `along` is "x").
    `bare`: nothing overhangs, as a model with the eaves will lie over it."""
    P = (lambda u, h, v, s: f.set(u, h, v, s)) if along == "z" else (lambda u, h, v, s: f.set(v, h, u, s)); hi, lo = ("west", "east") if along == "z" else ("north", "south")
    city = wood.startswith("t_"); whole, wood = TILES.get(wood, (None, wood)); whole = None if city else whole          # (in Thirdrema stairs, so that the slope is even)
    o = 0 if bare else 1
    for i in range(1 - o, half + 1):
        for v in range(v0 - o, v1 + 1 + o): P(half + 1 - i, y + i, v, whole or f"{wood}_stairs[facing={hi}]"); P(-(half + 1 - i), y + i, v, whole or f"{wood}_stairs[facing={lo}]")
        if i:
            for u in range(-(half - i), half - i + 1):
                for v in (v0, v1): P(u, y + i, v, gable)
    for v in range(v0 - o, v1 + 1 + o): P(0, y + half + 1, v, f"{wood}_slab[type=bottom]")
    if window and half >= 3:
        for v in (v0, v1): P(0, y + 2, v, "glass_pane")


def window(f, x, y, z, side, r, shutters=True, box=True):
    """Glass, two high, in a wall; `side`: which way the wall looks (as turns from south)."""
    f.fill(x, y, z, x, y + 1, z, "glass_pane"); g = f.sub(x, y, z, side)
    if shutters:
        for s in (-1, 1):
            for h in (0, 1):
                if g.get(s, h, 1) == "air": g.set(s, h, 1, "spruce_trapdoor[facing=south,open=true,half=bottom]")
    if box and r.random() < 0.6 and g.get(0, -1, 1) == "air": g.set(0, -1, 1, r.choice(("flowering_azalea_leaves[persistent=true]", "azalea_leaves[persistent=true]") if y > 2 else ("flowering_azalea_leaves[persistent=true]", "azalea_leaves[persistent=true]", "oak_leaves[persistent=true]", "barrel[facing=up]")))


def openings(f, h, b, d, floors, top, tiles, post, gable_front, door, r):
    """The door with its frame and little roof, and the windows."""
    w = 2 * h + 1
    f.fill(door, 0, 1, door, 1, 1, "air")
    for y, p in ((0, "lower"), (1, "upper")): f.set(door, y, 0, f"spruce_door[facing=north,half={p},hinge=left]")
    for x in (door - 1, door + 1): f.fill(x, 0, 0, x, 2, 0, log(post, "y"))
    f.set(door, 2, 0, log(post, "x")); f.set(door, -1, 1, "cobblestone")
    if gable_front or floors > 1:
        for x in (-1, 0, 1): f.set(door + x, 3, 1, f"{TILES.get(tiles, (0, tiles))[1]}_slab[type=bottom]")
    f.set(door + 1, 2, 1, "lantern[hanging=true]")
    front = [x for x in range(-h + 2, h - 1, 3 if w > 9 else 2) if abs(x - door) > 2] or [x for x in (door - 3, door + 3) if -h < x < h]
    for n in range(floors):
        y = 4 * n + 1
        for x in (front if n == 0 else [x for x in range(-h + 2, h - 1, 3)]): window(f, x, y, 0, 0, r, box=n == 0)
        for z in range(-2, b + 1, -3 if d > 8 else -4):
            if z >= b + 2: window(f, h, y, z, 3, r, box=n == 0); window(f, -h, y, z, 1, r, box=n == 0)
        window(f, 0, y, b, 2, r, box=False)


def cottage(f, w, d, floors=1, look="brown", gable_front=True, seed=0, sign=None, chimney=True, rooms="home", door=0, low=0, barn=False, **dress):
    """A house w wide and d deep (both odd). `sign`: words on the board over the street. `low`: how much lower the upper floor is
    (its people walk under the roof). `barn`: a broken roof. `dress`: for weathered.dress."""
    assert w % 2 and d % 2; r = random.Random(seed); wall, post, tiles, foot = WOODS[look]; h, b = w // 2, 1 - d; top = 3 + 4 * (floors - 1) - low; city = look.startswith("t_"); old = look.startswith("w_")
    f.fill(-h - 1, 0, 1, h + 1, top + 12, b - 1, "air"); f.fill(-h, -2, 0, h, -2, b, "cobblestone"); f.fill(-h, -1, 0, h, -1, b, "spruce_planks")
    for n in range(floors):
        y = 4 * n; m = foot if n == 0 else wall; ceiling = y + 3
        for x in range(-h, h + 1):
            for z in range(b, 1):
                edge = x in (-h, h) or z in (b, 0); corner = x in (-h, h) and z in (b, 0)
                if corner: f.fill(x, y, z, x, y + 3, z, log(post, "y"))
                elif edge:
                    for i in range(3): f.set(x, y + i, z, (pick(r, STONES) if m == "stone_bricks" or (n == 0 and i == 0) else m))
                    f.set(x, ceiling, z, log(post, "x" if z in (b, 0) else "z"))
                else: f.set(x, ceiling, z, "spruce_planks")
        if "plaster" in wall and "timbered" not in wall and (n or foot == wall) and not city:          # half-timbering
            for x in range(-h, h + 1, max(2, h)):
                for z in (0, b): f.fill(x, y + (n == 0), z, x, y + 2, z, log(post, "y"))
    if low: f.fill(-h - 1, top + 2, 1, h + 1, top + 6, b - 1, "air")
    if barn: weathered.gambrel(f, h, b, 0, top, wall)
    elif gable_front: roof(f, h, b, 0, top, tiles, wall, "z", not old, old)
    else:
        g = f.sub(0, 0, b // 2); roof(g, d // 2, -h, h, top, tiles, wall, "x", not old, old)
    if old: weathered.dress(f, w, d, floors, look, gable_front, door, rooms, sign, seed, top, barn=barn, low=low, **dress)
    elif city: townhouse.dress(f, w, d, floors, look, gable_front, door, rooms, sign, seed, top, TILES.get(tiles, (tiles, tiles)))
    else: openings(f, h, b, d, floors, top, tiles, post, gable_front, door, r)
    # ---- inside
    if chimney:
        cx, cz = h - 1, b + 1; peak = top + (h if gable_front else d // 2) + 2; f.set(cx, 0, cz, "furnace[facing=south,lit=true]"); f.fill(cx, 1, cz, cx, peak, cz, "bricks"); f.set(cx, peak + 1, cz, "brick_wall")
    if floors > 1:
        for y in range(0, 4 * (floors - 1)): f.set(-h + 1, y, b + 1, "ladder[facing=south]")
    for n in range(floors): f.set(*((-h + 1, 2, -2) if n == 0 and rooms in shops.ROOMS else (0, 4 * n + 2, b // 2)), "lantern[hanging=true]")          # (in a shop not before the keeper's face)
    furnish(f, h, b, floors, rooms, r)
    if sign and not old and not (look.startswith("t_s_") and sign[0] in townhouse.SHOPS): f.set(door - 2 if door - 2 > -h else door + 2, 1 if city else 2, 1, "spruce_wall_hanging_sign[facing=east]", ["", *sign])
    return peak + 1 if chimney else top + h + 2


def table(f, x, y, z, r): f.set(x, y, z, "spruce_fence"); f.set(x, y + 1, z, "spruce_pressure_plate"); f.set(x - 1, y, z, "spruce_stairs[facing=west]"); f.set(x + 1, y, z, "spruce_stairs[facing=east]")
def bed(f, x, y, z, colour): f.set(x, y, z, f"{colour}_bed[facing=north,part=head]"); f.set(x, y, z + 1, f"{colour}_bed[facing=north,part=foot]")


def furnish(f, h, b, floors, rooms, r):
    colour = r.choice(("red", "green", "blue", "brown", "yellow")); up = 4 * (floors - 1); mid = b // 2
    if rooms == "home":
        bed(f, h - 2 if floors == 1 and h > 3 else (0 if floors == 1 else h - 1), up, b + 1, colour)
        if floors > 1: f.set(h - 1, up, b + 3, "chest[facing=west]"); bed(f, h - 3, up, b + 1, colour); f.set(-h + 1, up, -1, "bookshelf")
        table(f, -h + 2 if h > 3 else -1, 0, mid + 1, r); f.set(-h + 1, 0, -1, "crafting_table"); f.set(h - 1, 0, -1, "barrel[facing=up]"); f.set(h - 1, 1, -1, r.choice(FLOWERS))
        if floors == 1: f.set(-h + 1, 0, b + 1, "chest[facing=south]")
    elif rooms == "shop":
        f.fill(-h + 2, 0, mid, h - 1, 0, mid, "spruce_planks"); f.set(-h + 1, 0, mid, "spruce_fence_gate[facing=south]"); f.set(-1, 1, mid, "lantern[hanging=false]"); f.set(2, 1, mid, r.choice(FLOWERS))
        for x in range(-h + 2, h - 1): f.set(x, 0, b + 1, "barrel[facing=south]"); f.set(x, 1, b + 1, "bookshelf" if x % 2 else "barrel[facing=south]")
        f.set(h - 1, 0, -1, "decorated_pot[facing=west]")
    elif rooms in ("armour", "weapons"):
        f.fill(-h + 2, 0, mid, h - 1, 0, mid, "polished_andesite"); f.set(-1, 1, mid, "lantern[hanging=false]"); f.set(2, 0, mid, "smithing_table" if rooms == "armour" else "anvil[facing=east]")
        for x in range(-h + 2, h - 1): f.set(x, 0, b + 1, "barrel[facing=south]"); f.set(x, 1, b + 1, ("iron_block" if x % 2 else "chiseled_bookshelf[facing=south]") if rooms == "armour" else ("target" if x % 2 else "bookshelf"))
        f.set(-h + 1, 0, -1, "grindstone[face=floor,facing=south]"); f.set(h - 1, 0, -1, "decorated_pot[facing=west]")
    elif rooms == "florist":
        f.fill(-h + 2, 0, mid, h - 1, 0, mid, "spruce_planks")
        for i, x in enumerate(range(-h + 2, h)): f.set(x, 1, mid, FLOWERS[i % 6])
        for i, x in enumerate(range(-h + 2, h - 1)): f.set(x, 0, b + 1, "moss_block"); f.set(x, 1, b + 1, ("azalea", "flowering_azalea")[i % 2])
        f.set(h - 1, 0, -1, "potted_azure_bluet"); f.set(-h + 1, 0, -1, "water_cauldron[level=3]"); f.set(h, 0, 1, "potted_flowering_azalea_bush"); f.set(-h, 0, 1, "potted_flowering_azalea_bush")
    elif rooms == "bar":
        f.fill(-h + 2, 0, b + 3, h - 2, 0, b + 3, "dark_oak_planks"); f.set(-1, 1, b + 3, "candle[candles=3,lit=true]"); f.set(3, 1, b + 3, "cake")
        for x in range(-h + 2, h - 1): f.set(x, 0, b + 1, "barrel[facing=south]"); f.set(x, 1, b + 1, "barrel[facing=south]" if x % 3 else "bookshelf")
        for x in range(-h + 3, h - 2, 2): f.set(x, 0, b + 4, "spruce_stairs[facing=south]")
        for x, z in ((-h + 3, -2), (h - 3, -2)): table(f, x, 0, z, r)
        for x in range(-h + 3, h - 1, 3): bed(f, x, up, b + 1, colour)
    elif rooms == "alchemist":
        f.fill(-h + 2, 0, mid, h - 1, 0, mid, "polished_andesite")
        for x, s in ((-1, "brewing_stand"), (0, "potted_red_mushroom"), (1, "brewing_stand"), (2, "candle[candles=3,lit=true]")): f.set(x, 1, mid, s)
        f.set(-h + 1, 0, -1, "water_cauldron[level=3]"); f.fill(-h + 2, 0, b + 1, h - 2, 1, b + 1, "bookshelf"); f.set(h - 1, 0, -1, "potted_crimson_fungus")
    elif rooms == "inn":
        f.fill(h - 4, 0, mid + 1, h - 1, 0, mid + 1, "spruce_planks"); f.set(h - 4, 0, mid, "spruce_planks"); f.set(h - 2, 1, mid + 1, "cake"); f.set(h - 3, 0, b + 1, "smoker[facing=south,lit=true]"); f.set(h - 4, 0, b + 1, "barrel[facing=south]"); f.set(h - 5, 0, b + 1, "barrel[facing=south]")
        for x, z in ((-h + 3, -2), (-h + 3, mid), (-2, b + 3)): table(f, x, 0, z, r)
        f.fill(-h + 2, 4, mid + 1, h - 1, 6, mid + 1, "spruce_planks")
        for x in range(-h + 3, h - 1, 3): bed(f, x, 4, b + 1, colour); f.fill(x + 1, 4, b + 1, x + 1, 6, mid, "spruce_planks") if x + 1 < h - 1 else None; f.set(x - 1 if x > -h + 3 else x, 4, mid + 1, "air"); f.set(x - 1 if x > -h + 3 else x, 5, mid + 1, "air")
        for x in range(-h + 3, h - 1, 3): bed(f, x, 4, -2, colour)
    elif rooms == "hall":
        f.fill(-2, 0, mid - 1, 2, 0, mid - 1, "spruce_slab[type=top]")
        for x in (-2, 0, 2): f.set(x, 0, mid, "spruce_stairs[facing=south]"); f.set(x, 0, mid - 2, "spruce_stairs[facing=north]")
        f.set(-1, 1, mid - 1, "candle[candles=3,lit=true]"); f.set(0, 0, b + 1, "lectern[facing=south]"); f.fill(-h + 3, 0, b + 1, -2, 1, b + 1, "bookshelf"); f.fill(0, -1, -1, 0, -1, mid, "red_wool"); bed(f, h - 1, up, b + 2, "red"); f.set(h - 1, up, -1, "chest[facing=north]")
    elif rooms == "guard":
        for x in range(-h + 2, h - 1, 2): bed(f, x, up, b + 1, "gray")
        f.set(h - 1, 0, -1, "barrel[facing=up]"); f.set(h - 1, 0, -2, "target"); table(f, 0, 0, mid + 1, r); f.set(-h + 1, 0, -1, "grindstone[face=floor,facing=east]")
    elif rooms in shops.ROOMS: shops.ROOMS[rooms](f, h, b, r)
    elif rooms in ("nook", "loft", "counter"): weathered.furnish(f, h, b, rooms, r)
    elif rooms == "barn":
        for x in range(-h + 1, h, 2): f.fill(x, 0, b + 1, x, r.randint(0, 2), b + 2, "hay_block[axis=x]")
        f.set(h - 1, 0, -1, "composter"); f.set(-h + 1, 0, -1, "barrel[facing=up]")


def stall(f, colour, goods, seed=0, sign=None):
    """An open market stall, 5 wide and 4 deep; the counter is in front."""
    r = random.Random(seed); f.fill(-2, 0, 1, 2, 4, -3, "air")
    for x in (-2, 2):
        for z in (0, -3): f.fill(x, 0, z, x, 2, z, "spruce_fence")
    for x in range(-2, 3):
        c = (colour if x % 2 == 0 else "white") + "_wool"
        for z in (0, -1, -2, -3): f.set(x, 3 + (z in (-1, -2)), z, c)
        f.set(x, 2, 1, "air"); f.set(x, 3, 1, f"spruce_trapdoor[facing=south,half=bottom,open=false]")
        if abs(x) < 2: f.set(x, 0, 0, r.choice(("barrel[facing=up]", "spruce_slab[type=top]", "barrel[facing=south]"))); f.set(x, 1, 0, goods[(x + 1) % len(goods)])
    f.set(0, 3, -1, "spruce_slab[type=top]"); f.set(0, 2, -1, "lantern[hanging=true]"); f.set(-2, 0, -2, "barrel[facing=up]"); f.set(2, 0, -2, r.choice(("hay_block[axis=y]", "barrel[facing=up]", "composter")))
    if sign: f.set(2, 1, 1, "spruce_wall_sign[facing=south]", ["", *sign]); f.set(2, 1, 0, "spruce_planks"); f.set(2, 0, 0, "spruce_planks")


def well(f):
    for x in range(-2, 3):
        for z in range(-2, 3):
            e = max(abs(x), abs(z)) == 2
            if abs(x) == 2 and abs(z) == 2: f.fill(x, -1, z, x, 3, z, "spruce_fence"); f.set(x, -1, z, "cobblestone"); f.set(x, 0, z, "stone_bricks")
            elif e: f.fill(x, -5, z, x, 0, z, "stone_bricks")
            else: f.fill(x, -5, z, x, -1, z, "water[level=0]"); f.set(x, -6, z, "stone_bricks"); f.fill(x, 0, z, x, 3, z, "air")
    roof(f, 2, -2, 2, 4, "dark_oak", "air", "z", False); f.fill(0, 4, -2, 0, 4, 2, "spruce_planks"); f.fill(0, 3, 0, 0, 3, 0, "iron_chain[axis=y]"); f.set(0, 2, 0, "lantern[hanging=true]")
    for z in (-2, 2): f.fill(-2, 4, z, 2, 4, z, "spruce_planks"); f.fill(-1, 5, z, 1, 5, z, "spruce_planks")


def chapel(f):
    """The chapel: a small nave with a bell tower over the door."""
    r = random.Random(7); h, b = 4, -16
    f.fill(-5, 0, 1, 5, 22, b - 1, "air"); f.fill(-h, -1, 0, h, -1, b, "polished_andesite")
    for x in range(-h, h + 1):
        for z in range(b, -3):
            if x in (-h, h) or z == b:
                for y in range(6): f.set(x, y, z, pick(r, STONES))
    roof(f, h, b, -4, 6, "dark_oak", "stone_bricks", "z", False); f.fill(-3, 6, b + 1, 3, 6, -5, "air")
    for x in range(-h, h + 1):
        for y in range(7): f.set(x, y, -4, pick(r, STONES))
    for z in range(-7, b + 1, -3):
        for x in (-h, h): f.fill(x, 2, z, x, 4, z, "yellow_stained_glass_pane" if z % 2 else "light_blue_stained_glass_pane")
        for x in (-3, -2, 2, 3): f.set(x, 0, z, "spruce_stairs[facing=south]")
    f.fill(0, 2, b, 0, 5, b, "yellow_stained_glass_pane"); f.fill(-1, 4, b, 1, 4, b, "yellow_stained_glass_pane"); f.fill(-1, 0, b + 2, 1, 0, b + 2, "smooth_quartz"); f.set(0, 1, b + 2, "candle[candles=3,lit=true]"); f.fill(0, -1, 0, 0, -1, b + 3, "red_wool")
    for x in range(-3, 4):                                     # the tower
        for z in range(-6, 1):
            e = x in (-3, 3) or z in (-6, 0); c = x in (-3, 3) and z in (-6, 0)
            for y in range(17):
                if e: f.set(x, y, z, "polished_andesite" if c else pick(r, STONES))
                elif y in (7, 12): f.set(x, y, z, "spruce_planks")
                else: f.set(x, y, z, "air")
    for y in (13, 14, 15):
        for q in (-1, 0, 1): f.set(q, y, 0, "air"); f.set(q, y, -6, "air"); f.set(3, y, -3 + q, "air"); f.set(-3, y, -3 + q, "air")
    f.fill(-1, 0, -6, 1, 3, -6, "air"); f.fill(-1, 0, 0, 1, 2, 0, "stone_bricks"); f.set(0, 3, 0, "chiseled_stone_bricks"); f.set(0, 16, -3, "spruce_planks"); f.fill(-2, 16, -3, 2, 16, -3, "spruce_log[axis=x]"); f.set(0, 15, -3, "bell[attachment=ceiling,facing=south]")
    for y, p in ((0, "lower"), (1, "upper")): f.set(0, y, 0, f"dark_oak_door[facing=north,half={p}]")
    for y in range(17, 25):                                    # its spire
        q = 4 - (y - 17) // 2 if y < 25 else 0; q = max(q, 0)
        for x in range(-q, q + 1):
            for z in range(-q, q + 1):
                if max(abs(x), abs(z)) == q: f.set(x, y, z - 3, ("dark_oak_planks" if (y - 17) % 2 else f"dark_oak_stairs[facing={'west' if x == q else 'east' if x == -q else 'north' if z == q else 'south'}]") if q else "dark_oak_fence")
    f.fill(0, 5, 0, 0, 6, 0, "yellow_stained_glass_pane")
    for y in range(12): f.set(-2, y, -5, "ladder[facing=south]")
    for x in (-2, 2): f.set(x, 2, 1, "wall_torch[facing=south]")


def smithy(f):
    """An open forge with a room behind it."""
    r = random.Random(3); f.fill(-6, 0, 1, 6, 10, -10, "air"); f.fill(-5, -1, 0, 5, -1, -8, "cobblestone")
    for x in range(-5, 6):
        for z in (-8, -4):
            if not (z == -4 and x == -3):
                for y in range(4): f.set(x, y, z, pick(r, STONES))
        for z in range(-8, 1): f.set(x, 4, z, "spruce_planks")
    for z in range(-8, -3):
        for x in (-5, 5):
            for y in range(4): f.set(x, y, z, pick(r, STONES))
    for x in (-5, 0, 5): f.fill(x, 0, 0, x, 3, 0, "dark_oak_log[axis=y]")
    f.fill(-5, 4, 0, 5, 4, 0, "dark_oak_log[axis=x]"); roof(f.sub(0, 0, -4), 4, -5, 5, 4, "dark_oak", "stone_bricks", "x", False)
    for y in range(2): f.set(-3, y, -4, f"spruce_door[facing=north,half={'upper' if y else 'lower'}]")
    f.set(-3, 2, -4, "dark_oak_log[axis=x]"); f.fill(2, 0, -3, 4, 0, -3, "bricks"); f.set(3, 0, -3, "lava_cauldron"); f.fill(2, 1, -3, 4, 1, -3, "air"); f.fill(3, 2, -3, 3, 11, -3, "bricks"); f.fill(2, 2, -3, 4, 2, -3, "bricks"); f.set(3, 12, -3, "brick_wall")
    f.set(1, 0, -3, "blast_furnace[facing=south,lit=true]"); f.set(0, 0, -2, "anvil[facing=east]"); f.set(-2, 0, -1, "grindstone[face=floor,facing=south]"); f.set(-4, 0, -2, "water_cauldron[level=3]"); f.set(4, 0, -1, "smithing_table"); f.set(-4, 0, -3, "barrel[facing=up]"); f.set(-1, 3, -2, "lantern[hanging=true]")
    bed(f, 3, 0, -7, "brown"); f.set(1, 0, -7, "chest[facing=south]"); f.set(-4, 0, -7, "crafting_table"); f.set(0, 3, -6, "lantern[hanging=true]"); f.set(5, 1, -6, "glass_pane"); f.set(-5, 1, -6, "glass_pane"); f.set(-4, 3, 1, "spruce_wall_hanging_sign[facing=east]", ["", "SMITH"])


def windmill(f):
    r = random.Random(11); disc = lambda y, q, s, only=None: [f.set(x, y, z, s() if callable(s) else s) for x in range(-6, 7) for z in range(-6, 7) if x * x + z * z <= q * q and (only is None or x * x + z * z > only * only)]
    for y in range(-3, 15): q = 5.4 - max(y, 0) * 0.13; disc(y, q, "air"); disc(y, q, (lambda: pick(r, STONES)) if y < 5 else "slf:cream_plaster", q - 1.2 if y > -1 else None)
    for y in (4, 9): disc(y, 5.4 - y * 0.13 - 1.2, "spruce_planks")
    for i in range(6): disc(15 + i, 4.6 - i * 0.85, "dark_oak_planks")
    disc(14, 4.6, "spruce_planks")
    for y in range(2): f.set(0, y, 5, f"spruce_door[facing=north,half={'upper' if y else 'lower'}]")
    f.fill(0, 0, 6, 0, 2, 6, "air"); f.set(0, 2, 5, "dark_oak_log[axis=x]"); f.set(1, 2, 6, "wall_torch[facing=south]")
    for y in range(10): f.set(-3, y, 0, "ladder[facing=east]")
    f.set(0, 7, 4, "glass_pane"); f.set(0, 0, 0, "grindstone[face=floor,facing=south]"); f.set(2, 0, -2, "hay_block[axis=y]"); f.set(2, 1, -2, "hay_block[axis=y]"); f.set(0, 3, 0, "lantern[hanging=true]")
    hub = 14; f.fill(0, hub, 3, 0, hub, 6, "dark_oak_log[axis=z]")
    for i in range(1, 10):                                     # the sails, a cross turned a little: each arm leans by one block every three
        k = i // 3
        for dx, dy, sx, sy in ((k, i, 1, 0), (i, -k, 0, -1), (-k, -i, -1, 0), (-i, k, 0, 1)):
            f.set(dx, hub + dy, 6, "spruce_fence")
            if i > 1: f.set(dx + sx, hub + dy + sy, 6, "white_wool"); f.set(dx + 2 * sx, hub + dy + 2 * sy, 6, "white_wool")


def scarecrow(f): f.set(0, 0, 0, "spruce_fence"); f.set(0, 1, 0, "hay_block[axis=y]"); f.set(1, 1, 0, "spruce_fence"); f.set(-1, 1, 0, "spruce_fence"); f.set(0, 2, 0, "carved_pumpkin[facing=south]")
def lamp(f): f.set(0, 0, 0, "cobblestone_wall"); f.fill(0, 1, 0, 0, 2, 0, "spruce_fence"); f.set(0, 3, 0, "lantern[hanging=false]")
def cart(f):
    f.fill(-1, 1, 0, 1, 1, -3, "spruce_slab[type=bottom]")
    for x in (-2, 2):
        for z in (0, -3): f.set(x, 0, z, "spruce_trapdoor[facing=%s,open=true,half=bottom]" % ("east" if x > 0 else "west"))
    for x in (-1, 1): f.set(x, 0, 0, "spruce_fence"); f.set(x, 0, -3, "spruce_fence")
    f.set(0, 1, -1, "hay_block[axis=x]"); f.set(1, 1, -2, "hay_block[axis=z]"); f.set(-1, 1, -3, "barrel[facing=up]"); f.fill(0, 0, 1, 0, 0, 2, "spruce_fence")
