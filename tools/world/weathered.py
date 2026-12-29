"""Firstia's houses, after the anime's two pictures of the town: grey boards, dark shingles, pale lattice windows, dormers, a lamp by the door, and what people put out in front.
houses.cottage builds the house, this dresses it (local coordinates as there: the door looks south, the front wall is z = 0)."""
from __future__ import annotations
import random

import glass

from .townhouse import prop

CLAP, BOARDS, LOW, HIGH, SMALL, EARTH = "waxed_copper_block", "waxed_copper_bulb[lit=false,powered=false]", "waxed_exposed_copper_bulb[lit=false,powered=false]", "waxed_weathered_copper_bulb[lit=false,powered=false]", "waxed_copper_grate[waterlogged=false]", "waxed_oxidized_copper_bulb[lit=false,powered=false]"
LOOKS = {"w_clap": (CLAP, "dark_oak_log", "tuff_brick", CLAP), "w_boards": (BOARDS, "dark_oak_log", "tuff_brick", BOARDS), "w_foot": (CLAP, "dark_oak_log", "tuff_brick", "stone_bricks"),
         "w_timber": ("slf:cream_plaster", "dark_oak_log", "tuff_brick", CLAP)}            # as in the manga: plaster between dark timbers over a floor of boards
WHOLE = "tuff_bricks"


def timbers(f, h, b, floors, top):
    """Posts, beams and braces round the upper floor (round all of a low house)."""
    for n in range(3 if floors > 1 else 0, top + 1):
        beam = n in (3 if floors > 1 else 0, top)
        for x in range(-h, h + 1):
            for z in range(b, 1):
                face = z in (b, 0); u, end = (x, h) if face else (z - b, -b)
                if not (face or x in (-h, h)): continue
                if beam: s = "oxidized_chiseled_copper"
                elif x in (-h, h) and face: s = "oxidized_copper"
                else: s = ("oxidized_copper", "oxidized_copper", "oxidized_copper_bulb[lit=false,powered=false]")[2 * (u % 4 == 2)]
                f.set(x, n, z, s)


def pair(f, x, y, z): f.set(x, y, z, LOW); f.set(x, y + 1, z, HIGH)
def shutters(f, x, y, z=1):
    for s in (-1, 1):
        for h in (0, 1): f.set(x + s, y + h, z, "dark_oak_trapdoor[facing=south,open=true,half=bottom]")


def gambrel(f, half, v0, v1, y, gable):
    """A barn's roof, broken in the middle: steep below, flat above. The ridge runs along z."""
    for v in range(v0, v1 + 1):
        for s, face in ((-1, "east"), (1, "west")):
            f.set(s * half, y + 1, v, WHOLE); f.set(s * half, y + 2, v, f"tuff_brick_stairs[facing={face}]"); f.set(s * (half - 1), y + 3, v, f"tuff_brick_stairs[facing={face}]")
        for u in range(-(half - 2), half - 1): f.set(u, y + 4, v, "tuff_brick_slab[type=bottom]")
    for v in (v0, v1):
        for i, q in ((1, half - 1), (2, half - 1), (3, half - 2)): f.fill(-q, y + i, v, q, y + i, v, gable)


def roof(w, d, floors, look, gable_front=True, barn=False, attic=0, **_):
    """Which model lies over a house: half its width, its length, the boards of its gables, their window, a barn's shape or not."""
    q = d // 2; return (w // 2, d, "upright_boards" if LOOKS[look][0] == BOARDS else "clapboard", "small_up" if attic else "small", barn) if gable_front else (q, w, "upright_boards" if LOOKS[look][0] == BOARDS else "clapboard", "small" if q > 2 or floors > 1 else "pair", barn)
def roof_name(half, length, wall, window, barn): return f"roof_{'barn_' if barn else ''}{half}_{length}_{wall}_{window}"
def roof_scale(half, length): return max(half + 3.4, length / 2 + 0.6, (half + 1.1) * 1.42) / 1.5          # (a model reaches one and a half blocks from its middle, before it is turned)


def dress(f, w, d, floors, look, gable_front, door, rooms, sign, seed, top, front=None, side=None, dormers=None, shut=None, arch=False, icon=None, lamp=1, out=True, porch=None, attic=0, barn=False, low=0):
    """`front`, `side`: where windows go (x along the front, z along the sides); `dormers`: x in the slope over the street; `shut`: the windows with shutters."""
    r = random.Random(seed + 41); wall, _, _, foot = LOOKS[look]; h, b, q = w // 2, 1 - d, d // 2; up = top - 2
    front = front if front is not None else [x for x in range(-h + 1, h, 3 if w > 9 else 2) if abs(x - door) > 1]; side = side if side is not None else [z for z in range(-2, b + 1, -3) if z > b + 1]
    shut = shut if shut is not None else [x for x in front if abs(x - door) > 2 and x + 1 < h and x - 1 > -h and r.random() < 0.6][:1]
    # ---- flat walls to the corners
    for n in range(top + 1):
        s = foot if n < 3 and foot == wall or n > 2 else None; s = wall if n == top else s
        for x in range(-h, h + 1):
            for z in range(b, 1):
                if n == top and not (z in (b, 0) if gable_front or barn else x in (-h, h)) and low: continue          # (there the slope begins)
                if (x in (-h, h) or z in (b, 0)) and (s or (x in (-h, h) and z in (b, 0))): f.set(x, n, z, s or foot)
    if look == "w_timber": timbers(f, h, b, floors, top)
    for x in front:
        glass.window(f, x, 1, 0)
        if x in shut: shutters(f, x, 1)
    for z in side:
        for x, out in ((-h, "west"), (h, "east")): glass.window(f, x, 1, z, out)
    glass.window(f, 0, 1, b, "north")
    if floors > 1:
        for x in range(-h + 1, h, 3): glass.window(f, x, up, 0)
        for z in side: glass.window(f, -h, up, z, "west"); glass.window(f, h, up, z, "east")
    # ---- the gables
    if gable_front:
        for z in (0, b): f.set(0, top + 1 + attic, z, SMALL)
    else:
        for x in (-h, h):
            if q > 2 or floors > 1: f.set(x, top + 1, -q, SMALL)
            else: pair(f, x, 1, -q); pair(f, x, top + 1, -q)
        if dormers is None: dormers = [x for x in (-h + 2, h - 2) if q > 2] if r.random() < 0.7 else []
        for x in dormers:                                      # each a window two high in the slope, with its own bit of roof
            pair(f, x, top + 1, 0); f.set(x, top + 2, -1, wall); wide(f, x, top + 3, 0, "dormer")
    key = roof(w, d, floors, look, gable_front=gable_front, barn=barn, attic=attic); g = f.sub(0, top + key[0] + 3, b // 2, 0 if gable_front else 1); a, y, c = g.at(0, 0, 0); name, s = roof_name(*key), roof_scale(*key[:2])
    f.c.props.append((a + 0.5, y, c + 0.5, show(name, s, g), "item_display"))                       # the roof one sees (tools/gen_town.py's roof_model)
    # ---- the door
    kind = "waxed_weathered_copper_door" if arch else "spruce_door"; more = ",open=false,powered=false" if arch else ""
    f.fill(door, 0, 1, door, 1, 1, "air")
    for y, p in ((0, "lower"), (1, "upper")): f.set(door, y, 0, f"{kind}[facing=north,half={p},hinge=left{more}]")
    f.set(door, -1, 1, "smooth_stone"); shop = bool(sign) or rooms in ("shop", "counter")
    if porch if porch is not None else shop or r.random() < 0.25:
        wide(f, door, 2, 1, "porch")
    f.set(door + lamp, 2 if not shop else 1, 1, "light[level=13,waterlogged=false]"); prop(f, door + lamp, 2 if not shop else 1, 1, "wall_lamp", 1.0, True) if not shop else prop(f, door + lamp, 1, 1, "wall_lamp", 0.8, True)
    if sign == ["ITEM"]: prop(f, door, 3, 1, "sign_item")
    elif sign: s = door + 2 if door + 2 <= h else door - 2; f.set(s, 3, 1, "spruce_wall_hanging_sign[facing=east]", ["", *sign])
    if icon: prop(f, icon[0], icon[1], 1, icon[2], 1.1)
    # ---- in front of the wall
    if not out: return
    for x in shut: prop(f, x, 0, 1, "window_box")
    free = [x for x in range(-h, h + 1) if abs(x - door) > 1 and x not in shut and f.get(x, 0, 1) == "air"]; r.shuffle(free)
    for x, what in zip(free, r.sample(("barrel", "clay_jar", "fruit_red", "a_board", "stool", None, None, "barrel"), 3)):
        if what == "barrel": f.set(x, 0, 1, "barrel[facing=up]")
        elif what: put(f, x, 0, 1, what)


def show(name, scale, f): s = f"{scale:.5f}f"; return f'{{Tags:["slf.world_part"],view_range:4f,Rotation:[{(f.yaw() + 180) % 360}f,0f],item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:town/{name}"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[{s},{s},{s}]}}}}'
def wide(f, x, y, z, name): a, b, c = f.at(x, y, z); f.c.props.append((a + 0.5, b + 0.5, c + 0.5, show(name, 1, f), "item_display"))
def model(f, x, y, z, name, scale):
    """A model larger than a block; its middle is over the middle of the block at x, z, and y blocks above the ground."""
    a, b, c = f.at(x, 0, z); f.c.props.append((a + 0.5, b + y, c + 0.5, show(name, scale, f), "item_display"))
def light_sign(f, x, y, z, colour, words, scale, ink):
    """A sign of light that hangs in the air and is read from inside the frame's back (-z)."""
    model(f, x, y, z, f"holo_{colour}", scale); a, b, c = f.at(x, 0, z); g = f.sub(0, 0, 0, 2); s = f"{scale * 0.95:.4f}f"; q = f.at(x, 0, z - 1); dx, dz = q[0] - a, q[2] - c
    f.c.props.append((a + 0.5 + dx * 0.05, b + y - 0.13 * scale, c + 0.5 + dz * 0.05, f'{{Tags:["slf.world_part"],view_range:4f,Rotation:[{g.yaw()}f,0f],text:{{text:"{words}",color:"{ink}",bold:true}},line_width:400,background:0,shadow:0b,brightness:{{sky:15,block:15}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[{s},{s},{s}]}}}}', "text_display"))
def shop_light(f, x, y, z, off, turn, colour, words, under, ink, scale=1.4, size=2.3):
    """A shop's sign of light, `off` blocks out of the block at x, z, read by whoever stands on the side that `turn` names (0: before the house)."""
    a, b, c = f.at(x, 0, z); q = f.at(x, 0, z + 1); px, pz = a + 0.5 + (q[0] - a) * off, c + 0.5 + (q[2] - c) * off; g = f.sub(x, 0, z, (turn + 2) % 4); e = g.at(0, 0, -1); dx, dz = e[0] - a, e[2] - c; f.c.props.append((px + dx * 0.02, b + y, pz + dz * 0.02, show(f"glow_{colour}", scale, g), "item_display")); yaw = f.sub(x, 0, z, turn).yaw()
    for text, s, down in ((words, size * scale / 1.4, 0.13), (under, min(0.86, 13 / len(under)) * scale / 1.4, 0.35)):
        v = f"{s:.4f}f"; f.c.props.append((px + dx * 0.05, b + y - down * scale, pz + dz * 0.05, f'{{Tags:["slf.world_part"],view_range:3f,Rotation:[{yaw}f,0f],text:{{text:"{text}",color:"{ink}",bold:{"true" if s > 1 else "false"}}},line_width:400,background:0,shadow:0b,brightness:{{sky:15,block:15}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[{v},{v},{v}]}}}}', "text_display"))
def put(f, x, y, z, what, scale=1.0, solid=True): f.set(x, y, z, "barrier") if solid else None; prop(f, x, y, z, what, scale)


FLOWERS = ("poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium", "pink_tulip", "white_tulip")
def yard(f, x0, z0, x1, z1, house, gate, kind, r):
    """A fenced yard. `house`: the side (n e s w) the house stands on, left open; `gate`: the side with the gate; `kind`: what is grown or done here."""
    stone = kind == "flowers"; rail = "cobblestone_wall" if stone else "spruce_fence"
    edges = {"n": [(x, z0) for x in range(x0, x1 + 1)], "s": [(x, z1) for x in range(x0, x1 + 1)], "w": [(x0, z) for z in range(z0, z1 + 1)], "e": [(x1, z) for z in range(z0, z1 + 1)]}
    for side, cells in edges.items():
        if side != house: [f.set(x, 0, z, rail) for x, z in cells]
    x, z = edges[gate][len(edges[gate]) // 2]; f.set(x, 0, z, f"spruce_fence_gate[facing={'south' if gate in 'ns' else 'east'}]"); free = [(a, b) for a in range(x0 + (house != "w"), x1 + (house == "e")) for b in range(z0 + (house != "n"), z1 + (house == "s"))]
    x, z = edges[gate][0]; f.set(x, 1, z, "lantern[hanging=false]"); mx, mz = (x0 + x1) // 2, (z0 + z1) // 2; gx, gz = edges[gate][len(edges[gate]) // 2]
    near = lambda a, b: abs(a - gx) + abs(b - gz) < 2
    if kind == "crops":
        crop = r.choice(("wheat", "carrots", "potatoes", "beetroots"))
        for a, b in free:
            if near(a, b) or (a - mx) % 3 == 0: f.set(a, -1, b, "dirt_path" if (a, b) != (mx, mz) else "spruce_slab[type=top,waterlogged=true]")
            else: f.set(a, -1, b, "farmland[moisture=7]"); f.set(a, 0, b, f"{crop}[age={r.randint(1, 3) if crop == 'beetroots' else r.randint(3, 7)}]")
    elif kind == "flowers":
        for a, b in free:
            if near(a, b) or a == gx and gate in "ns" or b == gz and gate in "ew": f.set(a, -1, b, "dirt_path")
            elif r.random() < 0.62: f.set(a, -1, b, "grass_block[snowy=false]"); f.set(a, 0, b, r.choice(FLOWERS + ("azalea", "flowering_azalea", "short_grass", "short_grass", "fern")))
        for a, b in free[:1] + free[-1:]:
            if not near(a, b): f.set(a, 0, b, "bee_nest[facing=south,honey_level=3]")
    else:
        for a, b in free:
            if r.random() < 0.3: f.set(a, -1, b, "coarse_dirt")
        if kind == "wood":
            for a, b in free[:3]:
                for y in range(2):
                    if not near(a, b): f.set(a, y, b, "spruce_log[axis=x]" if y == 0 else "stripped_spruce_log[axis=x]")
            a, b = free[-1]; f.set(a, 0, b, "stripped_oak_log[axis=y]") if not near(a, b) else None
        elif x1 - x0 > 4: 
            for a in (mx - 1, mx + 1): f.fill(a, 0, mz, a, 1, mz, "spruce_fence") if not near(a, mz) else None
            if not near(mx - 1, mz) and not near(mx + 1, mz): prop(f, mx, 0, mz, "washing", 1.4)
        for a, b in (free[len(free) // 2], free[-2], free[2]):
            if not near(a, b) and f.get(a, 0, b) == "air": f.set(a, 0, b, r.choice(("barrel[facing=up]", "hay_block[axis=y]", "composter", "water_cauldron[level=3]")))


def flank(f, x, out, z0, z1, kind):
    """Something against a bare side wall: `x` is the row outside it, `out` where that looks, z0 to z1 its length."""
    glazed = [z for z in range(z0, z1 + 1) if "iron_door" in f.get(x - 1 if out == "east" else x + 1, 1, z)]; kind = "goods" if glazed and kind == "shed" else kind          # nothing before a window
    if kind == "shed":                                         # firewood under a little roof
        for z in range(z0, z1 + 1): f.set(x, 0, z, "spruce_log[axis=x]"); f.set(x, 1, z, "spruce_log[axis=x]" if z != z1 else "stripped_oak_log[axis=x]"); f.set(x, 2, z, f"tuff_brick_stairs[facing={'west' if out == 'east' else 'east'}]")
    elif kind == "ivy":
        for z in range(z0, z1 + 1):
            for y in range(4):
                if z not in glazed and (z * 5 + y * 3) % 7 and y < 3 + z % 2: f.set(x, y, z, f"vine[{'west' if out == 'east' else 'east'}=true]")
    else:
        for z in range(z0, z1 + 1, 2): f.set(x, 0, z, ("barrel[facing=up]", "hay_block[axis=y]", "composter")[(z - z0) // 2 % 3])
        if z1 - z0 > 1 and z0 not in glazed: f.set(x, 1, z0, "barrel[facing=up]")


def furnish(f, h, b, rooms, r):
    """Small rooms: a bed, a chest and a corner to work in; or a counter with shelves behind it."""
    if rooms == "nook":
        c = r.choice(("red", "green", "blue", "brown")); f.set(h - 2, 0, b + 1, f"{c}_bed[facing=east,part=foot]"); f.set(h - 1, 0, b + 1, f"{c}_bed[facing=east,part=head]"); f.set(h - 1, 0, -1, "barrel[facing=up]"); f.set(h - 1, 1, -1, "potted_poppy"); f.set(-h + 1, 0, b + 1, "chest[facing=south]"); f.set(0, 0, b + 1, "crafting_table")
    elif rooms == "loft":
        c = r.choice(("red", "green", "blue", "brown")); f.set(h - 2, 4, b + 1, f"{c}_bed[facing=east,part=foot]"); f.set(h - 1, 4, b + 1, f"{c}_bed[facing=east,part=head]"); f.set(h - 1, 4, -1, "chest[facing=west]"); f.set(h - 1, 0, b + 1, "furnace[facing=south,lit=true]"); f.set(h - 2, 0, b + 1, "crafting_table"); f.set(h - 3, 0, b + 1, "barrel[facing=south]")
        f.set(h - 1, 0, -1, "spruce_fence"); f.set(h - 1, 1, -1, "spruce_pressure_plate"); f.set(h - 2, 0, -1, "spruce_stairs[facing=west]")
    elif rooms == "counter":
        f.fill(-h + 2, 0, b + 3, h - 1, 0, b + 3, "spruce_planks"); f.set(-h + 1, 0, b + 3, "spruce_fence_gate[facing=south]"); f.set(h - 1, 1, b + 3, "lantern[hanging=false]"); f.set(0, 1, b + 3, "potted_dandelion")
        for x in range(-h + 1, h): f.set(x, 0, b + 1, "barrel[facing=south]"); f.set(x, 1, b + 1, "bookshelf" if x % 2 else "barrel[facing=south]")
