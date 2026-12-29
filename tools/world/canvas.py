"""Blocks in memory: a box of the world to draw in, and frames to draw something once and place it turned."""
from __future__ import annotations
import re

import numpy as np

import gen_blocks

DIRS = ("south", "west", "north", "east")                      # a quarter turn each (clockwise from above), as a sign's rotation counts them
HOLDS = {"chest": "chest", "barrel": "barrel", "furnace": "furnace", "smoker": "smoker", "blast_furnace": "blast_furnace", "campfire": "campfire", "bell": "bell", "brewing_stand": "brewing_stand", "decorated_pot": "decorated_pot", "lectern": "lectern", "enchanting_table": "enchanting_table", "chiseled_bookshelf": "chiseled_bookshelf"}
JOINS = re.compile(r"_(fence|wall|stairs|pane|bars)$")         # what the game joins to its neighbours


class Canvas:
    LOW, TALL = 48, 224                                        # y 48 to 271; below is rock, above is air
    def __init__(self, box):
        self.x0, self.z0, self.x1, self.z1 = box; assert not any(v % 16 for v in box), "whole chunks only"
        self.a = np.zeros((self.TALL, self.z1 - self.z0, self.x1 - self.x0), np.uint16); self.names = ["minecraft:air"]; self.ids = {"air": 0}; self.ents = {}; self.settle = set(); self.props = []
    def id(self, s):
        if s not in self.ids: self.ids[s] = len(self.names); self.names.append("minecraft:" + s)
        return self.ids[s]
    def inside(self, x, y, z): return self.x0 <= x < self.x1 and self.z0 <= z < self.z1 and self.LOW <= y < self.LOW + self.TALL
    def get(self, x, y, z): return self.names[self.a[y - self.LOW, z - self.z0, x - self.x0]][10:] if self.inside(x, y, z) else "air"
    def set(self, x, y, z, s, text=None):
        if not self.inside(x, y, z): return
        if s.startswith("slf:"): s = gen_blocks.block(s[4:], (x + y + z) % 2)[10:]                          # the pack's own blocks (tools/gen_blocks.py)
        self.a[y - self.LOW, z - self.z0, x - self.x0] = self.id(s); p = (x, y, z); n = s.partition("[")[0]; self.ents.pop(p, None); self.settle.discard(p)
        if JOINS.search(n): self.settle.add(p)
        e = HOLDS.get(n) or ("hanging_sign" if n.endswith("hanging_sign") else "sign" if n.endswith("_sign") else "banner" if n.endswith("_banner") else None)
        if e:
            self.ents[p] = {"id": "minecraft:" + e, "x": x, "y": y, "z": z}
            if e in ("sign", "hanging_sign"):
                L = [*(text or ()), "", "", "", ""][:4]; side = {"has_glowing_text": False, "color": "black", "messages": L}; self.ents[p].update(front_text=side, back_text=side, is_waxed=True)
    def fill(self, x0, y0, z0, x1, y1, z1, s):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                for x in range(min(x0, x1), max(x0, x1) + 1): self.set(x, y, z, s)


class Frame:
    """Draws around a spot, facing south (+z is towards the viewer), and turns it all by quarter turns: 0 south, 1 west, 2 north, 3 east."""
    def __init__(self, canvas, x, y, z, turn=0): self.c, self.o, self.k = canvas, (x, y, z), turn % 4
    def at(self, x, y, z):
        for _ in range(self.k): x, z = -z, x
        return self.o[0] + x, self.o[1] + y, self.o[2] + z
    def turned(self, s):
        k = self.k
        if not k or "[" not in s: return s
        s = re.sub(r"facing=(south|west|north|east)", lambda m: "facing=" + DIRS[(DIRS.index(m[1]) + k) % 4], s); s = re.sub(r"rotation=(\d+)", lambda m: f"rotation={(int(m[1]) + 4 * k) % 16}", s)
        return re.sub(r"axis=([xz])", lambda m: "axis=" + ("zx" if m[1] == "x" else "xz")[0], s) if k % 2 else s
    def set(self, x, y, z, s, text=None): self.c.set(*self.at(x, y, z), self.turned(s), text)
    def get(self, x, y, z): return self.c.get(*self.at(x, y, z))
    def fill(self, x0, y0, z0, x1, y1, z1, s): self.c.fill(*self.at(x0, y0, z0), *self.at(x1, y1, z1), self.turned(s))
    def sub(self, x, y, z, turn=0): return Frame(self.c, *self.at(x, y, z), self.k + turn)
    def yaw(self, y=0): return (y + 90 * self.k) % 360
