"""The fronts of Thirdrema's houses, after the anime's streets: flat walls in changing colours, thin beams between the floors, tall framed windows close together,
lamps, signs, flower crates and barrels along the street, small dormers in the roofs. houses.cottage builds the house, this dresses it."""
from __future__ import annotations
import random

DARK, QUARTZ = "stripped_dark_oak_log[axis=y]", "quartz_pillar[axis=y]"
STYLES = {                                                     # wall, post between the windows, beam over a floor, window, corner, lowest row
    "t_cream": ("slf:cream_plaster", "slf:cream_post", "slf:cream_beam", "oak", None, None), "t_red": ("slf:cream_plaster", "slf:cream_post", "slf:cream_braces", "oak", None, None), "t_rose": ("slf:rose_plaster", "slf:rose_post", "slf:rose_beam", "oak", None, None),
    "t_maroon": ("slf:rose_plaster", "slf:rose_post", "slf:rose_beam", "white", None, "slf:pale_paving"), "t_sage": ("slf:sage_plaster", None, "slf:sage_beam", "white", DARK, None), "t_ochre": ("slf:ochre_plaster", None, "slf:ochre_beam", "oak", DARK, "slf:white_town_bricks"),
    "t_grey": ("slf:grey_plaster", None, "slf:grey_beam", "white", DARK, None), "t_stone": ("slf:city_wall_bricks", None, "smooth_quartz", "white", "slf:city_wall_bricks", None), "t_blue": ("slf:sage_plaster", None, "slf:sage_beam", "oak", DARK, "slf:white_town_bricks"),
    "t_white": ("smooth_quartz", None, "slf:dentil_moulding", "white", QUARTZ, "slf:white_town_bricks"), "t_whiteblue": ("slf:white_town_bricks", None, "slf:dentil_moulding", "white", QUARTZ, "slf:pale_paving"), "t_teal": ("slf:cream_plaster", None, "smooth_quartz", "white", QUARTZ, "slf:white_town_bricks"),
    "t_gold": ("slf:ochre_plaster", None, "smooth_quartz", "white", QUARTZ, "slf:white_town_bricks"), "t_silver": ("slf:grey_plaster", None, "smooth_quartz", "white", QUARTZ, "slf:white_town_bricks"), "t_blush": ("slf:rose_plaster", None, "slf:dentil_moulding", "white", QUARTZ, "slf:white_town_bricks")}
TAN = "waxed_oxidized_copper_grate"                          # tan bricks (tools/gen_town.py)
STYLES.update({                                                # Secondil: half-timber with cross braces, tan and red brick
    "t_s_half": ("slf:cream_plaster", "slf:cream_post", "slf:cream_braces", "white", None, TAN), "t_s_tan": (TAN, None, "slf:cream_braces", "white", DARK, None), "t_s_red": ("bricks", None, "slf:cream_beam", "white", DARK, TAN), "t_s_ochre": ("slf:ochre_plaster", None, "slf:ochre_beam", "oak", DARK, TAN),
    "t_s_rose": ("slf:rose_plaster", "slf:rose_post", "slf:rose_beam", "oak", None, TAN), "t_s_bar": ("slf:cream_plaster", "slf:cream_post", "slf:cream_braces", "white", None, None), "t_s_florist": ("slf:cream_plaster", "slf:cream_post", "slf:cream_braces", "oak", None, None), "t_s_armour": ("slf:ochre_plaster", DARK, "slf:ochre_beam", "white", DARK, None)})
STYLES.update({                                                # its main street, house by house
    "t_s_lamp": ("slf:grey_town_stone", None, "dark_oak_planks", "oak", DARK, None), "t_s_fruit": ("slf:cream_plaster", "slf:cream_post", "slf:cream_braces", "oak", None, None), "t_s_clothes": ("slf:white_town_bricks", None, "smooth_sandstone", "white", "polished_andesite", None), "t_s_tool": ("slf:cream_plaster", "slf:cream_post", "slf:cream_beam", "oak", None, None),
    "t_s_bakery": ("slf:cream_plaster", DARK, "slf:ochre_beam", "white", DARK, None), "t_s_potion": ("slf:sage_plaster", None, "slf:sage_beam", "oak", DARK, None), "t_s_maps": (TAN, None, "slf:cream_braces", "oak", DARK, None), "t_s_smith": ("slf:ochre_plaster", DARK, "slf:ochre_beam", "white", DARK, None), "t_s_crimson": ("red_terracotta", DARK, "slf:rose_beam", "white", DARK, None)})
JETTY = {"t_s_lamp", "t_s_fruit", "t_s_tool", "t_s_bakery", "t_s_potion", "t_s_maps", "t_s_smith"}                                       # the upper floors stand out over the walkway
MAIN = JETTY | {"t_s_clothes"}; AWNING = {"t_s_fruit": "cream", "t_s_bakery": "red", "t_s_maps": "green", "t_tan": "teal", "t_awning": "violet"}; PLAIN_SIGNS = {"LAMPS": "lamp", "FRUITS": "apple", "TAILOR": "shirt", "TOOL SHOP": "item", "BAKERY": "bread"}
STYLES.update({                                                # Thirdrema's main street, on the right as in the anime: grey stone with an arch, tan brick with cream pilasters, a narrow cream house, a narrow tan one
    "t_arch": ("slf:grey_town_stone", None, "smooth_stone", "white", None, None), "t_tan": (TAN, None, "smooth_sandstone", "white", "smooth_sandstone", None), "t_awning": ("slf:cream_plaster", None, "slf:cream_plaster", "oak", None, "slf:white_town_bricks"),
    "t_gable": ("slf:ochre_plaster", "slf:ochre_plaster", "slf:ochre_beam", "oak", DARK, None), "t_dark": ("slf:cream_plaster", DARK, "dark_oak_planks", "white", None, "slf:grey_town_stone")})
GROUND = {"t_tan": ("dark_oak_planks", None, "smooth_sandstone"), "t_s_lamp": ("slf:grey_town_stone", None, "dark_oak_planks"), "t_s_fruit": ("dark_oak_planks", DARK, "slf:cream_braces"), "t_s_tool": ("waxed_copper_block", None, "dark_oak_planks"), "t_s_potion": ("spruce_planks", DARK, "dark_oak_planks"), "t_s_maps": ("spruce_planks", None, "slf:cream_braces"), "t_s_bar": ("mangrove_planks", DARK, "dark_oak_planks"), "t_s_florist": ("bricks", None, "slf:cream_beam")}                    # where the ground floor differs
SHOPS = {"BAR": ("bar", "yellow", "酒場", "Bar", "#ffe23a"), "FLORIST": ("flower", "magenta", "花屋", "Florist", "#ff9cf4"), "ARMOUR": ("check", "orange", "防具屋", "Armor Shop", "#ffc890"), "WEAPONS": ("sword", "green", "武器屋", "Weapon Shop", "#9cffc0"),
         "INN": ("bed", "blue", "宿屋", "Inn", "#b4dcff"), "REMEDIES": ("potion", "green", "薬屋", "Remedies", "#9cffc0"), "MAPS": ("map", "magenta", "地図屋", "Map Shop", "#ff9cf4"), "MARSH": ("map", "magenta", "道具屋", "Item Shop", "#ff9cf4")}      # board, colour, and the words of the sign of light over it
ICON = {"TAVERN": "cup", "SWEETS": "bread", "TAILOR": "shirt", "INN": "bed", "GRAND INN": "bed", "MAPS": "map", "PHARMACISTS'": "potion", "GUARD": "shield", "The Serpent's": "apple", "WEAPONS": "sword", "ARMOUR": "helmet", "FLORIST": "flower", "CAFE": "cup", "JEWELLER": "gem", "ADVENTURERS'": "notice"}
APART = {3: (0,), 4: (-2, 2), 5: (-3, 0, 3), 6: (-4, 0, 4), 7: (-5, 0, 5)}          # windows with a shutter on each side, by half the width


def prop(f, x, y, z, name, scale=1.0, glow=False):
    """One of tools/gen_town.py's models in the block in front of a wall."""
    a, b, c = f.at(x, y, z); s = f"{scale}f"; light = ",brightness:{sky:15,block:15}" if glow else ""
    f.c.props.append((a + 0.5, b + 0.5, c + 0.5, f'{{Tags:["slf.world_part"],Rotation:[{(f.yaw() + 180) % 360}f,0f],item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:town/{name}"}}}}{light},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[{s},{s},{s}]}}}}', "item_display"))


def dress(f, w, d, floors, look, gable_front, door, rooms, sign, seed, top, tiles):
    r = random.Random(seed + 77); wall, post, beam, win, corner, low = STYLES[look]; h, b, q = w // 2, 1 - d, d // 2; win = f"slf:{win}_window"; plain = look[2:] in ("white", "whiteblue", "teal", "gold", "silver", "blush")
    shut = ("green" if look == "t_ochre" else r.choice(("green", "plum", "plum"))) if not post and not plain and r.random() < 0.45 else None; shut = "green" if look == "t_s_florist" else shut; upper = wall, post, beam; cols = APART[h] if shut and h in APART else tuple(range(-h + 1, h, 2))
    jut = look in JETTY; back = lambda y: -1 if jut and y < 3 else 0
    if jut: f.fill(-h, 0, 0, h, 2, 0, "air"); f.fill(-h, -1, 0, h, -1, 0, "slf:street_bricks")
    walls = ((h, cols, lambda t, y: (t, y, back(y))), (h, tuple(t for t in range(-h + 2, h - 1, 4)), lambda t, y: (t, y, b)), (q, (-2, 2) if q > 3 else (0,), lambda t, y: (h, y, t - q)), (q, (-2, 2) if q > 3 else (0,), lambda t, y: (-h, y, t - q)))
    for i, (n, windows, at) in enumerate(walls):
        if plain and i: windows = tuple(range(-n + 1 + n % 2, n, 2))          # the grand houses have windows all round
        for y in range(4 * floors):
            row, ground = y % 4, y < 4; wall, post, beam = GROUND.get(look, upper) if ground else upper
            for t in range(-n, n + 1):
                by_door = i == 0 and ground and abs(t - door) <= 1
                if abs(t) == n and (corner or post) and (at(t, y)[0] < 0 or corner != DARK): s = corner or (beam if row == 3 else post)                       # (dark posts: one to a house, as houses stand side by side)
                elif row == 3: s = beam
                elif by_door: s = wall
                elif t in windows and row: s = f"{win}_{'low' if row == 1 else 'high'}"
                elif shut and i == 0 and row and (t - 1 in windows or t + 1 in windows) and not (ground and (abs(t + 1 - door) <= 1 or abs(t - 1 - door) <= 1)): s = f"slf:{shut}_shutters"
                elif post and t not in windows and (i == 0 or t % 2 == 0): s = post
                else: s = low if ground and row == 0 and low else wall
                f.set(*at(t, y), s)
    kind = "waxed_oxidized_copper_door" if r.random() < 0.45 or look == "t_s_clothes" else "waxed_exposed_copper_door"; kind = "waxed_exposed_copper_door" if look in JETTY else kind; f.fill(door, 0, 1, door, 2, 1, "air"); g = f.sub(0, 0, back(0))      # (g: the front of the ground floor)
    for y, p in ((0, "lower"), (1, "upper")): g.set(door, y, 0, f"{kind}[facing=north,half={p},hinge=left,open=false,powered=false]")
    f.set(door, -1, 1, "smooth_stone")
    if gable_front:                                            # the gable over the street
        for t in range(-h + 1, h): f.set(t, top, 0, beam) if abs(t) < h and f.get(t, top, 0) != "air" and not plain else None
        for z in (0, b): f.set(0, top + 1, z, f"{win}_low"); f.set(0, top + 2, z, f"{win}_high")
    else:
        for x in (-h, h):
            for t in (1, 2): f.set(x, top + t, b // 2, f"{win}_{'low' if t == 1 else 'high'}")
        whole, wood = tiles; k = h // 2 + 1
        for x in ((-k, k) if h > 3 else (0,)) if q > 3 else ():         # dormers
            for t in (-1, 0, 1): f.set(x + t, top + 3, -1, f"{win}_high" if t == 0 else wall)
            for z in (0, -1, -2): f.set(x - 1, top + 4, z, f"{wood}_stairs[facing=east]"); f.set(x, top + 4, z, whole); f.set(x + 1, top + 4, z, f"{wood}_stairs[facing=west]"); f.set(x, top + 5, z, f"{wood}_slab[type=bottom]")
    # ---- along the street
    s = 1 if r.random() < 0.5 else -1; g.set(door + s, 2, 1, "light[level=13,waterlogged=false]"); prop(g, door + s * (2 if look in ("t_s_lamp", "t_arch") else 1), 2 if look not in ("t_s_lamp", "t_arch") else 1, 1, "wall_lamp", 1.1, True)
    shop = SHOPS.get(sign[0]) if sign and look.startswith("t_s_") else None
    if shop:
        from . import weathered                                # (which itself needs prop)
        prop(f, door, 3, 1, f"sign_{shop[0]}", 1.25)
        if look == "t_s_armour": weathered.shop_light(f, door, 7.1, 0, 0.62, 0, *shop[1:], 1.9)
        else: [weathered.shop_light(f, door, 5.15, 0, 1.75, q, *shop[1:]) for q in (1, 3)]
    icon = None if shop else (PLAIN_SIGNS.get(sign[0]) or ICON.get(sign[0])) if sign else r.choice(("petal", "notice", "cup", "bed")) if r.random() < 0.09 else None
    if icon: prop(f, door - 2 * s if abs(door - 2 * s) < h else door, 4, 1, f"sign_{icon}", 1.3)
    free = [t for t in range(-h, h + 1) if abs(t - door) > 1]; seen = [t for t in cols if t in free]
    if look == "t_s_crimson":                                  # window frames of dark teal
        for n in range(floors): [prop(f, t, 4 * n + 1, 1, "teal_window") for t in cols if n or abs(t - door) > 1]
    if look in ("t_s_lamp", "t_arch"): prop(g, door, 0, 1, "stone_arch", 2.0)
    if look == "t_tan":                                        # cream pilasters from the shop front to the eaves
        for t in (-h + 4, h - 4): f.fill(t, 4, 0, t, 4 * floors - 1, 0, "smooth_sandstone")
    if look == "t_s_clothes": [prop(f, t, 0, 1, "bay_window", 2.0) for t in cols if t > door + 1][:1] or prop(f, door + 2, 0, 1, "bay_window", 2.0)
    if sign and rooms not in ("hall", "guard") and (look not in STYLES or look in AWNING or look not in MAIN) or r.random() < 0.06 and look not in MAIN:
        cloth = AWNING.get(look) or r.choice(("red", "red", "green"))
        for t in free: prop(f, t, 3, 1, f"awning_{cloth}") if abs(t) < h else None
    if look == "t_s_fruit":
        for t in free: f.set(t, 0, 0, "barrier"); prop(f, t, 0, 0, "fruit_red" if t % 2 else "fruit_gold")
        prop(f, h - 1, 0, 1, "a_board"); free = []
    elif jut: free = [t for t in free if t % 2]
    for t in free:
        if look in MAIN: f = g
        if f.get(t, 0, 1) != "air" or look == "t_s_clothes" and t > door: continue
        x = r.random()
        if t in seen and x < 0.38: f.set(t, 0, 1, "barrier"); prop(f, t, 0, 1, r.choice(("planter", "planter", "planter_white")))
        elif x > 0.9: f.set(t, 0, 1, "barrel[facing=up]")
    for n in range(1, floors):
        if r.random() < 0.28 or look == "t_awning":
            for t in cols: prop(f, t, 4 * n, 1, "window_box")
