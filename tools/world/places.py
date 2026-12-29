"""What the pack is told about a finished world, wherever it came from (a build or a repack): where one can rest, and the white room where a newcomer chooses."""
from __future__ import annotations

from . import firstia, land as L, rabituza, secondil, thirdrema
from .canvas import Frame

START = (0, -40, 0); HALF, HIGH = 10, 9                        # the white room, deep under the well of Firstia (loaded with the town's middle): the floor one stands on at its middle, how far it goes and how high


def rest(f, wide, deep):
    """Marks in the common room of an inn: a player within 8 blocks of one rests. Far enough back that the street gets no more than two steps of it."""
    z = -min(6, deep - 2); return [f.at(x, 0, z) for x in ((0,) if wide < 13 else (-(wide - 1) // 4, (wide - 1) // 4))]


def inns():
    """town: [(x, y, z)]."""
    out = {t: [] for t in ("firstia", "secondil", "thirdrema", "rabituza")}
    for x, z, way, w, d, *_, more in firstia.HOUSES:
        if more.get("rooms") == "inn": out["firstia"] += rest(Frame(None, x, L.TOWN + 1, z, firstia.TURN[way]), w, d)
    for u, v, way, w, d, _, _, _, key in secondil.plots():
        if key == "inn": out["secondil"] += rest(Frame(None, *_xyz((secondil.MID[0] + u, secondil.MID[1] + v), int(secondil.level(secondil.deep(u, v))) + 1), secondil.TURN[way]), w, d)
    for u, v, way, w, d, *_, name in thirdrema.plots():
        if name in ("inn", "grand"): out["thirdrema"] += rest(Frame(None, *_xyz(thirdrema.at(u, v), int(thirdrema.level(u - float(thirdrema.bow(v)))) + 1), thirdrema.TURN[way]), w, d)
    u, v = rabituza.INN; out["rabituza"] += rest(Frame(None, rabituza.MID[0] + u, rabituza.G + 1, rabituza.MID[1] + v, "swne".index("s")), 15, 11)
    return out


def _xyz(xz, y): return xz[0], y, xz[1]


def room():
    """The commands that make the white room: nothing but white and even light, and no monster ever (the biome has none)."""
    x, y, z = START; a = (x - HALF, y, z - HALF); b = (x + HALF, y + HIGH - 1, z + HALF); box = lambda p, q: " ".join(str(v) for v in (*p, *q)); wall = lambda n: ([v - n for v in a], [v + n for v in b])
    mid, near = (x + 0.5, z + 0.5), HALF + 0.48; w, h = 2 * HALF + 2, HIGH + 1; head = 'Tags:["slf.world_part","slf.white_room"],view_range:8f,brightness:{sky:15,block:15}'; turn = "left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]"
    def sheet(x, y, z, yaw, pitch, w, h): return f'summon minecraft:text_display {x} {y} {z} {{{head},Rotation:[{yaw}f,{pitch}f],text:" ",background:-1,transformation:{{translation:[{-0.1 * w:.2f}f,0f,0f],{turn},scale:[{8 * w}f,{4 * h}f,1f]}}}}'          # (the ground of a text, w x h, its lower edge at this spot)
    # just inside the walls hang sheets of light: the game shades the sides of a block, and of an item, grey
    walls = [sheet(mid[0] + near * a, y - 0.5, mid[1] + near * b, yaw, 0, w, h) for a, b, yaw in ((0, -1, 0), (1, 0, 90), (0, 1, 180), (-1, 0, -90))]; roof = sheet(mid[0], y + HIGH - 0.02, mid[1] - HALF - 1, 0, 90, w, w)
    floor = f'summon minecraft:item_display {mid[0]} {y + 0.02} {mid[1]} {{{head},item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:town/white_floor"}}}},transformation:{{translation:[0f,0f,0f],{turn},scale:[{w - 1}f,1f,{w - 1}f]}}}}'
    return ["kill @e[tag=slf.white_room]", *walls, roof, floor, f"fill {box(*wall(1))} minecraft:white_concrete", f"fill {box(a, b)} minecraft:light[level=15]", f"fillbiome {box(*wall(1))} minecraft:the_void"]
