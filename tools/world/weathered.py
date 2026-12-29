"""Firstia's houses, after the anime's two pictures of the town: grey boards, dark shingles, pale lattice windows, dormers, a lamp by the door, and what people put out in front.
houses.cottage builds the house, this dresses it (local coordinates as there: the door looks south, the front wall is z = 0)."""
from __future__ import annotations
import random

from .townhouse import prop

CLAP, BOARDS, LOW, HIGH, SMALL, EARTH = "waxed_copper_block", "waxed_copper_bulb[lit=false,powered=false]", "waxed_exposed_copper_bulb[lit=false,powered=false]", "waxed_weathered_copper_bulb[lit=false,powered=false]", "waxed_copper_grate[waterlogged=false]", "waxed_oxidized_copper_bulb[lit=false,powered=false]"
LOOKS = {"w_clap": (CLAP, "dark_oak_log", "tuff_brick", CLAP), "w_boards": (BOARDS, "dark_oak_log", "tuff_brick", BOARDS), "w_foot": (CLAP, "dark_oak_log", "tuff_brick", "stone_bricks")}
WHOLE = "tuff_bricks"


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
    for x in front:
        pair(f, x, 1, 0)
        if x in shut: shutters(f, x, 1)
    for z in side:
        for x in (-h, h): pair(f, x, 1, z)
    pair(f, 0, 1, b)
    if floors > 1:
        for x in range(-h + 1, h, 3): pair(f, x, up, 0)
        for z in side: pair(f, -h, up, z); pair(f, h, up, z)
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
