"""A piece of the map in blocks: the land, then the town if it lies in it, then everything that grows."""
from __future__ import annotations
import random

import numpy as np
from PIL import Image

from . import anvil, firstia, grotto, land as L, marsh, rabituza, rocks, secondil, thirdrema, trees as T, wilds
import gen_blocks
from .canvas import Canvas

ROCK = ("stone", "andesite", "tuff", "calcite")


TOWNS = (firstia, secondil, thirdrema, rabituza)


class Piece:
    """`world`: the box of the whole world this is a tile of, when it is one: only the world's own edge is brought down to the flat land."""
    def __init__(self, land, box, world=None): self.land, self.box, self.world = land, box, world or box; self.c = Canvas(box); x0, z0, x1, z1 = box; self.gx, self.gz = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1)); self.people = []; self.marks = {}; self.displays = []; self.veins = []
    def ix(self, x, z): return int(np.clip(x - self.box[0], 0, self.gx.shape[1] - 1)), int(np.clip(z - self.box[1], 0, self.gx.shape[0] - 1))
    def holds(self, x, z): return self.box[0] <= x < self.box[2] and self.box[1] <= z < self.box[3]
    def near(self, x, z, by): return self.box[0] - by <= x < self.box[2] + by and self.box[1] - by <= z < self.box[3] + by

    def paint(self, s, mask, table, seed, patch=5):
        """Turns the ground under `mask` (in the part `s` of the piece) into patches of blocks, about `patch` across."""
        k, i = np.nonzero(mask); gx, gz = self.gx[s][k, i], self.gz[s][k, i]; v = np.clip(0.5 + 0.62 * L.noise(gx, gz, patch, seed) + 0.16 * (L.rnd(gx, gz, seed + 500) - 0.5), 0, 0.999) * sum(b for _, b in table); at = np.cumsum([b for _, b in table]); K, I = gz - self.box[1], gx - self.box[0]
        ids = np.array([[self.c.id(gen_blocks.block(a[4:], odd)[10:] if a.startswith("slf:") else a) for a, _ in table] for odd in (0, 1)])[(gx + gz + self.h[K, I]) % 2, np.searchsorted(at, v, side="right")]
        self.c.a[self.h[K, I] - self.c.LOW, K, I] = ids; self.free[K, I] = self.plain[K, I] = False

    def make(self):
        F = self.F = self.land.fields(self.gx, self.gz); self.towns = towns = [t for t in TOWNS if self.holds(*t.BOX[:2]) and self.holds(t.BOX[2] - 1, t.BOX[3] - 1)]; self.land.edge(F, self.gx, self.gz, self.world)
        for t in towns: t.shape(self)
        wilds.shape(self); marsh.shape(self); grotto.shape(self); self.land.edge(F, self.gx, self.gz, self.world) if self.box[0] < grotto.BOX[2] and self.box[1] < -144 else None; self.h = F["h"] = np.clip(np.rint(F["height"]).astype(int), self.c.LOW + 1, self.c.LOW + self.c.TALL - 30); self.soil()
        self.free = np.ones(self.h.shape, bool); self.plain = np.ones(self.h.shape, bool)                   # where trees and where grass may go
        self.paint(np.s_[:], (F["road"] + 0.8 * L.noise(self.gx, self.gz, 6, 21) < 2.4) & (self.h >= L.WATER) & (F["gorge"] > 3), (("coarse_dirt", 24), ("dirt_path", 62), ("rooted_dirt", 14)), 22); self.free &= (F["road"] > 5.5) & (F["shore"] > 22)
        for t in towns: t.ground(self); t.keep(self)
        wilds.ground(self); marsh.ground(self); secondil.outskirts(self)
        for t in towns: t.build(self); self.people += t.people(self)
        wilds.build(self); marsh.build(self); secondil.horns(self); rocks.build(self); self.woods(); self.grow(); grotto.build(self)
        for t in towns: self.safe(t.safe(self))

    def safe(self, where):
        """No monsters appear here: a faint, invisible light wherever something could stand, on the ground, indoors and on the roofs."""
        a = self.c.a; full = (a != 0) & where; spot = full[:-1] & (a[1:] == 0); a[1:][spot] = self.c.id("light[level=2,waterlogged=false]")

    def soil(self):
        c, F, h = self.c, self.F, self.h; a = c.a; y = np.arange(c.TALL)[:, None, None] + c.LOW; steep = np.max(np.abs(np.gradient(F["height"])), axis=0); n = L.noise(self.gx, self.gz, 13, 11, 2); I = c.id
        a[np.broadcast_to(y <= h - 4, a.shape)] = I("stone"); a[(y > h - 4) & (y < h) & (steep < 1.5)] = I("dirt"); a[(y > h - 4) & (y < h) & (steep >= 1.5)] = I("stone"); top = np.full(h.shape, I("grass_block[snowy=false]"))
        wood = F["forest"] > 25; top[wood & (n > 0.42)] = I("podzol[snowy=false]"); top[wood & (n < -0.5)] = I("moss_block"); top[(F["biome"] == L.DEEP) & (n > 0.2)] = I("podzol[snowy=false]"); top[wood & (n > 0.36) & (n < 0.44)] = I("coarse_dirt")
        wet = F["biome"] == L.MARSH; bare = (F["mountain"] > 25) & ((steep > 1.1) | (n > 0.35)) | (steep > 1.9)
        for i, r in enumerate(ROCK): top[bare & (np.clip((n + 1) * 2, 0, 3.99).astype(int) == i)] = I(r)
        low = h < L.WATER + (F["river"] < 6); top[low & ~wet] = np.where(n[low & ~wet] > 0, I("gravel"), I("sand")); cliff = np.nonzero((F["gorge"] < 40) & (steep > 1.5))
        if cliff[0].size:                                      # the gorge shows the layers of the rock
            layers = np.array([I(q) for q in ("stone", "andesite", "stone", "tuff", "tuff", "stone", "granite", "andesite", "deepslate[axis=y]", "stone", "tuff", "granite")]); K2, I2 = cliff
            for q in range(0, 14): yy = h[K2, I2] - q; ok = yy > c.LOW; a[yy[ok] - c.LOW, K2[ok], I2[ok]] = layers[((yy[ok] + np.rint(3 * n[K2[ok], I2[ok]]).astype(int)) // 2) % len(layers)]
            top[cliff] = a[h[cliff] - c.LOW, cliff[0], cliff[1]]
        sand = F["shore"] < 16 + 5 * n; top[sand] = I("sand"); k, i = np.indices(h.shape); a[h - c.LOW, k, i] = top; a[(y > h) & (y <= L.WATER) & (a == 0)] = I("water[level=0]")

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
        v = L.rnd(self.gx, self.gz, 71); n = L.noise(self.gx, self.gz, 16, 72, 2); wood = self.F["forest"] > 8; tidy = np.logical_or.reduce([t.safe(self) for t in self.towns] or [np.zeros(h.shape, bool)]); put = np.zeros(h.shape, np.uint16); less = np.where(tidy, 0.4, 1.0); put[v < (0.32 + 0.22 * n) * less] = I("short_grass")
        put[wood & (v < 0.42)] = I("short_grass"); put[wood & (v < 0.16)] = I("fern"); put[wood & (v > 0.95)] = I("leaf_litter[segment_amount=3,facing=north]"); put[wood & (v > 0.992)] = I("brown_mushroom"); f = ("poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium"); m = (v > 0.93) & (n > 0.15) & ~wood
        kind = np.clip((L.noise(self.gx, self.gz, 40, 73) + 1) * 3 + L.rnd(self.gx, self.gz, 74) * 1.4 - 0.7, 0, 5.99).astype(int)
        for q, name in enumerate(f): put[m & (kind == q)] = I(name)
        put[wood & (v > 0.955) & (v < 0.965)] = I("lily_of_the_valley"); s = ok & (put > 0); a[(h + 1 - c.LOW)[s], k[s], i[s]] = put[s]
        tall = ok & (two == 0) & (v > 0.60) & (v < 0.60 + 0.07 * (n > 0) * ~tidy + 0.05 * wood); t = np.where(wood, 1, 0)
        for q, name in enumerate(("tall_grass", "large_fern")): s = tall & (t == q); a[(h + 1 - c.LOW)[s], k[s], i[s]] = I(name + "[half=lower]"); a[(h + 2 - c.LOW)[s], k[s], i[s]] = I(name + "[half=upper]")

    def chunks(self, box=None):
        """The finished piece (or a part of it) as packed chunks: {(cx, cz): bytes}."""
        c = self.c; x0, z0, x1, z1 = self.box; ents, settle, out = {}, {}, {}
        for (x, y, z), e in c.ents.items(): ents.setdefault((x >> 4, z >> 4), []).append(e)
        for x, y, z in c.settle: settle.setdefault((x >> 4, z >> 4), []).append((x, y, z))
        b = box or self.box
        for cx in range(b[0] >> 4, b[2] >> 4):
            for cz in range(b[1] >> 4, b[3] >> 4):
                X, Z = cx * 16 - x0, cz * 16 - z0; out[cx, cz] = anvil.packed(cx, cz, c.a[:, Z:Z + 16, X:X + 16], c.LOW, c.names, self.F["biome"][Z + 2:Z + 16:4, X + 2:X + 16:4], L.BIOMES, ents.get((cx, cz), []), settle.get((cx, cz), []), (self.F["under"][Z + 2:Z + 16:4, X + 2:X + 16:4], self.F["lid"]) if "under" in self.F else None)
        return out

    def picture(self, box=None):
        """Seen from above, in rough colours: for a quick look while planning."""
        a = self.c.a; seen = (a > 0) & (a != self.c.id("light[level=2,waterlogged=false]")); top = a.shape[0] - 1 - np.argmax(seen[::-1], axis=0); k, i = np.indices(top.shape); ids = a[top, k, i]; C = np.zeros((len(self.c.names), 3))
        table = (("dripstone", (146, 120, 100)), ("tuff", (120, 122, 114)), ("purple", (130, 70, 130)), ("sugar_cane", (140, 170, 90)), ("dry_grass", (170, 150, 90)), ("water", (70, 120, 200)), ("dark_oak_leaves", (34, 74, 34)), ("birch_leaves", (110, 150, 80)), ("spruce_leaves", (50, 90, 60)), ("leaves", (56, 110, 44)), ("grass_block", (128, 170, 84)), ("grass", (120, 164, 78)), ("fern", (104, 150, 70)), ("path", (168, 136, 78)), ("coarse", (124, 92, 62)), ("podzol", (104, 76, 44)), ("moss", (96, 124, 54)), ("wheat", (214, 184, 84)), ("carrots", (110, 160, 50)), ("potatoes", (110, 160, 50)), ("beetroots", (130, 120, 60)), ("farmland", (100, 70, 44)), ("dark_oak", (70, 46, 26)), ("spruce", (126, 94, 56)), ("oak", (170, 138, 86)), ("red_wool", (180, 50, 44)), ("blue_wool", (60, 74, 170)), ("green_wool", (90, 124, 40)), ("yellow_wool", (240, 196, 50)), ("orange_wool", (236, 126, 40)), ("purple_wool", (126, 54, 176)), ("white", (232, 230, 224)), ("brick", (150, 110, 96)), ("stone", (136, 136, 136)), ("andesite", (140, 140, 140)), ("hay", (190, 160, 40)), ("mud", (92, 76, 62)))
        for q, name in enumerate(self.c.names): C[q] = next((v for s, v in table if s in name.partition("[")[0] and not (s == "brick" and "stone" in name)), (150, 140, 130))
        im = C[ids]; gz, gx = np.gradient(top.astype(float)); im *= np.clip(1 - 0.16 * np.clip(gx + gz, -2, 2), 0.6, 1.4)[..., None]; im = np.clip(im, 0, 255).astype(np.uint8); b = box or self.box; return im[b[1] - self.box[1]:b[3] - self.box[1], b[0] - self.box[0]:b[2] - self.box[0]]


MARGIN = 48; CUTS = (-2384, -1936, -1424, -896, -432)                                # tiles overlap by this much, so that trees and houses at a seam are whole; no cut may run through a town


NORTH = (-3760, -1760, -2640, -512); CORNER = (-3136, -512, -3024, -256)                          # the land over the Prismatic Forest Grotto, north-west of the main piece


def whole(area):
    """The main piece with the north, as boxes that overlap (so that land.edge sees no edge between them)."""
    return (area, NORTH, CORNER, (area[0], NORTH[1], NORTH[2], area[3]), (CORNER[0], NORTH[1], NORTH[2], CORNER[3]), rabituza.AREA)


def tiles(area):
    if isinstance(area[0], tuple): x0, z0, x1, z1 = NORTH; return [*tiles(area[0]), (x0, -1136, x1, z1), (x0, z0, x1, -1136), CORNER, rabituza.AREA]
    x0, z0, x1, z1 = area; cut = [x0, *(x for x in CUTS if x0 < x < x1), x1]; return [(a, z0, b, z1) for a, b in zip(cut, cut[1:])]


def tile(job):
    area, box, want = job; land = L.Land(); p = Piece(land, tuple(v + s * MARGIN for v, s in zip(box, (-1, -1, 1, 1))), area); p.core = box; p.make()
    if want == "picture": return p.picture(box)
    x, z = FOREST
    if p.near(x, z, -MARGIN): p.marks["forest"] = (x, int(p.h[p.ix(x, z)[::-1]]) + 1, z, 0)
    return p.chunks(box), p.people, p.marks, p.displays, [v for v in p.veins if box[0] <= v[1] < box[2] and box[1] <= v[3] < box[3]], [t.__name__.split(".")[-1] for t in p.towns]


FOREST = (-300, 60)                                            # the mark round which Wanderers start


class World:
    """A piece of any size, built in tiles by several processes."""
    def __init__(self, area, want="chunks"):
        import concurrent.futures as cf
        self.boxes = [area] if not isinstance(area[0], tuple) else [*area[:3], area[5]]; self.box = self.boxes[0]; jobs = [(area, b, want) for b in tiles(area)]
        with cf.ProcessPoolExecutor(3) as ex: parts = list(ex.map(tile, jobs))
        if want == "picture":
            B = [j[1] for j in jobs]; x0, z0 = min(b[0] for b in B), min(b[1] for b in B); im = np.full((max(b[3] for b in B) - z0, max(b[2] for b in B) - x0, 3), 24, np.uint8)
            for b, q in zip(B, parts): im[b[1] - z0:b[3] - z0, b[0] - x0:b[2] - x0] = q
            self.image = Image.fromarray(im); return
        self.chunks, self.people, self.marks, self.displays, self.veins, self.towns = {}, [], {}, [], [], []
        for c, people, marks, displays, veins, towns in parts: self.chunks.update(c); self.people += people; self.marks.update(marks); self.displays += displays; self.veins += veins; self.towns += towns
    def regions(self):
        R = {}
        for (cx, cz), q in self.chunks.items(): R.setdefault((cx >> 5, cz >> 5), {})[cx, cz] = q
        return {r: anvil.region(q) for r, q in R.items()}
