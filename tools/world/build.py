"""A piece of the map in blocks: the land, then the town if it lies in it, then everything that grows."""
from __future__ import annotations
import random

import numpy as np
from PIL import Image

from . import anvil, firstia, land as L, trees as T
from .canvas import Canvas

ROCK = ("stone", "andesite", "tuff", "calcite")


class Piece:
    def __init__(self, land, box): self.land, self.box = land, box; self.c = Canvas(box); x0, z0, x1, z1 = box; self.gx, self.gz = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1)); self.people = []
    def ix(self, x, z): return int(np.clip(x - self.box[0], 0, self.gx.shape[1] - 1)), int(np.clip(z - self.box[1], 0, self.gx.shape[0] - 1))
    def holds(self, x, z): return self.box[0] <= x < self.box[2] and self.box[1] <= z < self.box[3]

    def paint(self, s, mask, table, seed, patch=5):
        """Turns the ground under `mask` (in the part `s` of the piece) into patches of blocks, about `patch` across."""
        k, i = np.nonzero(mask); gx, gz = self.gx[s][k, i], self.gz[s][k, i]; v = np.clip(0.5 + 0.62 * L.noise(gx, gz, patch, seed) + 0.16 * (L.rnd(gx, gz, seed + 500) - 0.5), 0, 0.999) * sum(b for _, b in table); at = np.cumsum([b for _, b in table]); ids = np.array([self.c.id(a) for a, _ in table])[np.searchsorted(at, v, side="right")]
        K, I = gz - self.box[1], gx - self.box[0]; self.c.a[self.h[K, I] - self.c.LOW, K, I] = ids; self.free[K, I] = self.plain[K, I] = False

    def make(self):
        F = self.F = self.land.fields(self.gx, self.gz); self.land.edge(F, self.gx, self.gz, self.box); town = self.holds(0, 0) and self.holds(-90, -84) and self.holds(90, 84)
        if town: firstia.shape(self)
        self.h = F["h"] = np.clip(np.rint(F["height"]).astype(int), self.c.LOW + 1, self.c.LOW + self.c.TALL - 30); self.soil()
        self.free = np.ones(self.h.shape, bool); self.plain = np.ones(self.h.shape, bool)                   # where trees and where grass may go
        self.paint(np.s_[:], (F["road"] + 0.8 * L.noise(self.gx, self.gz, 6, 21) < 2.4) & (self.h >= L.WATER), (("coarse_dirt", 24), ("dirt_path", 62), ("rooted_dirt", 14)), 22); self.free &= (F["road"] > 5.5) & (F["shore"] > 22)
        if town:
            inner = firstia.within(self.gx, self.gz); self.free &= (inner < -7) | (inner > 6); firstia.ground(self)
            for x0, z0, x1, z1 in firstia.lots(3): (a, b), (d, e) = self.ix(x0, z0), self.ix(x1, z1); self.free[b:e + 1, a:d + 1] = False
            a, b = self.ix(*firstia.MILL); self.free[b - 14:b + 15, a - 14:a + 15] = False; firstia.build(self); self.people = firstia.PEOPLE
        self.woods(); self.grow()
        if town: self.safe(firstia.within(self.gx, self.gz) > -3)

    def safe(self, where):
        """No monsters appear here: a faint, invisible light wherever something could stand, on the ground, indoors and on the roofs."""
        a = self.c.a; full = (a != 0) & where; spot = full[:-1] & (a[1:] == 0); a[1:][spot] = self.c.id("light[level=2,waterlogged=false]")

    def soil(self):
        c, F, h = self.c, self.F, self.h; a = c.a; y = np.arange(c.TALL)[:, None, None] + c.LOW; steep = np.max(np.abs(np.gradient(F["height"])), axis=0); n = L.noise(self.gx, self.gz, 13, 11, 2); I = c.id
        a[np.broadcast_to(y <= h - 4, a.shape)] = I("stone"); a[(y > h - 4) & (y < h)] = I("dirt"); top = np.full(h.shape, I("grass_block[snowy=false]"))
        wood = F["forest"] > 25; top[wood & (n > 0.42)] = I("podzol[snowy=false]"); top[wood & (n < -0.5)] = I("moss_block"); top[(F["biome"] == L.DEEP) & (n > 0.2)] = I("podzol[snowy=false]"); top[wood & (n > 0.36) & (n < 0.44)] = I("coarse_dirt")
        wet = F["biome"] == L.MARSH; top[wet] = I("mud"); top[wet & (n > 0.3)] = I("packed_mud"); top[wet & (n < -0.45)] = I("grass_block[snowy=false]"); bare = (F["mountain"] > 25) & ((steep > 1.1) | (n > 0.35)) | (steep > 1.9)
        for i, r in enumerate(ROCK): top[bare & (np.clip((n + 1) * 2, 0, 3.99).astype(int) == i)] = I(r)
        low = h < L.WATER + (F["river"] < 6); top[low & ~wet] = np.where(n[low & ~wet] > 0, I("gravel"), I("sand")); sand = F["shore"] < 16 + 5 * n; top[sand] = I("sand"); k, i = np.indices(h.shape); a[h - c.LOW, k, i] = top; a[(y > h) & (y <= L.WATER) & (a == 0)] = I("water[level=0]")

    def woods(self):
        """One try for a tree in every square of 6 x 6: more and taller the deeper in the forest."""
        c = self.c; x0, z0, x1, z1 = self.box; D = self.F["forest"]; glade = L.noise(self.gx, self.gz, 34, 65)
        for gx in range(x0 // 6, x1 // 6):
            for gz in range(z0 // 6, z1 // 6):
                v = [float(L.rnd(gx, gz, s)) for s in (61, 62, 63, 64)]; x, z = gx * 6 + int(v[0] * 6), gz * 6 + int(v[1] * 6)
                if not self.holds(x - 1, z - 1) or not self.holds(x + 2, z + 2): continue
                i, k = self.ix(x, z); d = float(D[k, i]); y = int(self.h[k, i]) + 1
                if not self.free[k, i] or y <= L.WATER + 1: continue
                r = random.Random(gx * 100003 + gz); chance = 0.012 if d < 0 else (0.3 + 0.42 * min(1, d / 110)) * (0.25 if d > 30 and float(glade[k, i]) > 0.62 else 1)
                if self.F["mountain"][k, i] > 14: chance = 0.25 if self.F["mountain"][k, i] < 60 else 0
                if v[2] > chance:
                    if d > 4 and v[2] > 0.93: T.rock(c, x, y, z, r)
                    elif d > 4 and v[2] > 0.80: T.bush(c, x, y, z, r)
                    elif d > 15 and v[2] > 0.785: T.fallen(c, x, y, z, r, lambda a, b: int(self.h[self.ix(a, b)[::-1]]))
                    continue
                deep = d > 95; big = 0 if d < 0 else 2 if v[3] < (0.34 if deep else 0.10 if d > 40 else 0) else 1 if v[3] < (0.95 if deep else 0.62) else 0
                if self.F["mountain"][k, i] > 14 or (d < 25 and 0.62 < v[3] < 0.7): T.pine(c, x, y, z, r)
                elif not deep and v[3] > 0.9: T.broad(c, x, y, z, r, 1 if big else 0, "birch_leaves", "birch_log")
                else: T.broad(c, x, y, z, r, big, *(("dark_oak_leaves", "dark_oak_log") if deep and v[3] > 0.7 else ("oak_leaves", "oak_log")))

    def grow(self):
        """Grass, ferns and flowers wherever grass lies open."""
        c, h = self.c, self.h; k, i = np.indices(h.shape); a = c.a; top, over, two = a[h - c.LOW, k, i], a[h + 1 - c.LOW, k, i], a[h + 2 - c.LOW, k, i]; I = c.id; ok = self.plain & (over == 0) & np.isin(top, [I("grass_block[snowy=false]"), I("podzol[snowy=false]"), I("moss_block")])
        v = L.rnd(self.gx, self.gz, 71); n = L.noise(self.gx, self.gz, 16, 72, 2); wood = self.F["forest"] > 8; tidy = np.hypot(self.gx, self.gz) < 84; put = np.zeros(h.shape, np.uint16); less = np.where(tidy, 0.4, 1.0); put[v < (0.32 + 0.22 * n) * less] = I("short_grass")
        put[wood & (v < 0.42)] = I("short_grass"); put[wood & (v < 0.16)] = I("fern"); put[wood & (v > 0.95)] = I("leaf_litter[segment_amount=3,facing=north]"); put[wood & (v > 0.992)] = I("brown_mushroom"); f = ("poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium"); m = (v > 0.93) & (n > 0.15) & ~wood
        kind = np.clip((L.noise(self.gx, self.gz, 40, 73) + 1) * 3 + L.rnd(self.gx, self.gz, 74) * 1.4 - 0.7, 0, 5.99).astype(int)
        for q, name in enumerate(f): put[m & (kind == q)] = I(name)
        put[wood & (v > 0.955) & (v < 0.965)] = I("lily_of_the_valley"); s = ok & (put > 0); a[(h + 1 - c.LOW)[s], k[s], i[s]] = put[s]
        tall = ok & (two == 0) & (v > 0.60) & (v < 0.60 + 0.07 * (n > 0) * ~tidy + 0.05 * wood); t = np.where(wood, 1, 0)
        for q, name in enumerate(("tall_grass", "large_fern")): s = tall & (t == q); a[(h + 1 - c.LOW)[s], k[s], i[s]] = I(name + "[half=lower]"); a[(h + 2 - c.LOW)[s], k[s], i[s]] = I(name + "[half=upper]")

    def regions(self):
        """The finished piece as region files: {(rx, rz): bytes}."""
        c = self.c; x0, z0, x1, z1 = self.box; ents, settle, out = {}, {}, {}
        for (x, y, z), e in c.ents.items(): ents.setdefault((x >> 4, z >> 4), []).append(e)
        for x, y, z in c.settle: settle.setdefault((x >> 4, z >> 4), []).append((x, y, z))
        for cx in range(x0 >> 4, x1 >> 4):
            for cz in range(z0 >> 4, z1 >> 4):
                X, Z = cx * 16 - x0, cz * 16 - z0; out.setdefault((cx >> 5, cz >> 5), {})[cx, cz] = anvil.chunk(cx, cz, c.a[:, Z:Z + 16, X:X + 16], c.LOW, c.names, self.F["biome"][Z + 2:Z + 16:4, X + 2:X + 16:4], L.BIOMES, ents.get((cx, cz), []), settle.get((cx, cz), []))
        return {r: anvil.region(q) for r, q in out.items()}

    def picture(self, out):
        """Seen from above, in rough colours: for a quick look while planning."""
        a = self.c.a; seen = (a > 0) & (a != self.c.id("light[level=2,waterlogged=false]")); top = a.shape[0] - 1 - np.argmax(seen[::-1], axis=0); k, i = np.indices(top.shape); ids = a[top, k, i]; C = np.zeros((len(self.c.names), 3))
        table = (("water", (70, 120, 200)), ("dark_oak_leaves", (34, 74, 34)), ("birch_leaves", (110, 150, 80)), ("spruce_leaves", (50, 90, 60)), ("leaves", (56, 110, 44)), ("grass_block", (128, 170, 84)), ("grass", (120, 164, 78)), ("fern", (104, 150, 70)), ("path", (168, 136, 78)), ("coarse", (124, 92, 62)), ("podzol", (104, 76, 44)), ("moss", (96, 124, 54)), ("wheat", (214, 184, 84)), ("carrots", (110, 160, 50)), ("potatoes", (110, 160, 50)), ("beetroots", (130, 120, 60)), ("farmland", (100, 70, 44)), ("dark_oak", (70, 46, 26)), ("spruce", (126, 94, 56)), ("oak", (170, 138, 86)), ("red_wool", (180, 50, 44)), ("blue_wool", (60, 74, 170)), ("green_wool", (90, 124, 40)), ("yellow_wool", (240, 196, 50)), ("orange_wool", (236, 126, 40)), ("purple_wool", (126, 54, 176)), ("white", (232, 230, 224)), ("brick", (150, 110, 96)), ("stone", (136, 136, 136)), ("andesite", (140, 140, 140)), ("hay", (190, 160, 40)), ("mud", (110, 90, 74)))
        for q, name in enumerate(self.c.names): C[q] = next((v for s, v in table if s in name and not (s == "brick" and "stone" in name)), (150, 140, 130))
        im = C[ids]; gz, gx = np.gradient(top.astype(float)); im *= np.clip(1 - 0.16 * np.clip(gx + gz, -2, 2), 0.6, 1.4)[..., None]; Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((im.shape[1] * 2, im.shape[0] * 2), 0).save(out)
