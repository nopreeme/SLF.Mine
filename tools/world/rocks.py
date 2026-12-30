"""The giant slanting rocks of the Rampant Forest, after the anime's first episode: slabs that rise out of the trees like the bow of a ship, meadow
on top, sheer beneath. The low end of each lies hidden among the trees; from there one can walk up. Every column is a function of its place, so
a rock may lie across two tiles."""
from __future__ import annotations
import math

import numpy as np

from .land import noise, rnd

# As one sees them from the cave in rock_3 (the anime's first episode): rock_1 on the left with its bow to the right, rock_2 behind it on the right with its bow to the left, two shards before them.
ROCKS = {                                                      # low end x, z; bow x, z; how high; half its width; can one climb it
    "rock_1": (-200, -88, -78, -130, 78, 27, True), "rock_2": (50, -150, -20, -190, 54, 18, True), "rock_3": (-214, 158, -98, 152, 66, 23, True), "rock_4": (-70, -266, -138, -228, 44, 16, True),
    "shard_1": (-178, -20, -162, -27, 27, 6, False), "shard_2": (-167, 54, -152, 48, 22, 8, False), "shard_3": (-60, -95, -48, -104, 20, 5, False), "shard_4": (-104, 214, -94, 204, 18, 5, False)}
CAVE = ("rock_3", -1, 0.50)                                    # the rock with the cave, on which side it opens (towards rock_1), where on its back the way down begins
STONE, CREASE = "oxidized_copper_bulb[lit=false,powered=false]", "waxed_weathered_copper"


class Rock:
    def __init__(self, name, x0, z0, x1, z1, up, half, climb):
        self.name, self.o, self.up, self.half, self.climb = name, (x0, z0), up, half, climb; self.long = math.hypot(x1 - x0, z1 - z0); self.d = ((x1 - x0) / self.long, (z1 - z0) / self.long); self.seed = 900 + 7 * list(ROCKS).index(name); r = half + 12
        self.box = (min(x0, x1) - r, min(z0, z1) - r, max(x0, x1) + r, max(z0, z1) + r)
    def place(self, u, v): return self.o[0] + self.d[0] * u - self.d[1] * v, self.o[1] + self.d[1] * u + self.d[0] * v
    def local(self, x, z): a, b = x - self.o[0], z - self.o[1]; return a * self.d[0] + b * self.d[1], b * self.d[0] - a * self.d[1]
    def rise(self, u):
        """The back: gentle out of the ground, steady, flatter towards the point."""
        t = np.clip(u / self.long, 0, 1); return self.up * np.sin(t * math.pi / 2) ** 1.3
    def under(self, u):
        """Where the rock ends below: in the ground, then an overhang under the bow."""
        t = np.clip((u / self.long - 0.74) / 0.26, 0, 1); return (self.up - 3) * t ** 0.6
    def wide(self, u):
        t = np.clip(u / self.long, 0, 1); return self.half * np.minimum(1, (1 - t) / 0.52) ** 0.62 * (0.45 + 0.55 * np.clip(t / 0.3, 0, 1))


def rocks(p): return [q for q in (Rock(n, *v) for n, v in ROCKS.items()) if q.box[0] < p.box[2] and q.box[2] > p.box[0] and q.box[1] < p.box[3] and q.box[3] > p.box[1]]
T_FLOWERS = ("poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium", "lily_of_the_valley", "brown_mushroom")          # (what one walks through)
BASE = 70                                                      # the ground all about lies at 70 to 74


def build(p):
    c = p.c; I = c.id
    for q in rocks(p):
        (i0, k0), (i1, k1) = p.ix(q.box[0], q.box[1]), p.ix(q.box[2], q.box[3]); s = np.s_[k0:k1 + 1, i0:i1 + 1]; X, Z = p.gx[s], p.gz[s]; u, v = q.local(X.astype(float), Z.astype(float)); g = p.h[s].copy()
        n = noise(X, Z, 11, q.seed, 2); top = BASE + q.rise(u) - 0.07 * v * (q.climb) + 1.6 * noise(X, Z, 19, q.seed + 1) * np.clip(u / 20, 0, 1); w = q.wide(u); top = top - 0.13 * q.up * np.clip(np.abs(v) / np.maximum(w, 1), 0, 1.1) ** 3 * np.clip(u / 40, 0, 1)
        spot = q.long * 0.84; y1 = round(BASE + float(q.rise(spot)))
        if q.climb: e = np.clip((12 - np.hypot(u - spot, v)) / 8, 0, 1); top = top * (1 - e) + y1 * e                       # level ground near the point, for whatever waits there
        small = 1 if q.climb else 0.35
        low = BASE + q.under(u) + 4 * small * n * (u > q.long * 0.74); y = np.arange(c.TALL)[:, None, None] + c.LOW; ty = np.clip((y - BASE) / max(q.up, 1), 0, 1)
        rib = small * (3.4 * noise(u, y * 0.45 + 60 * np.sign(v), 9, q.seed + 2) + 2.2 * noise(u + 0.25 * y, 80 * np.sign(v) + y * 0.12, 4.5, q.seed + 3))                # upright ribs and clefts in the walls
        far = np.abs(v) - w; body = (u > -2) & (u < q.long) & (y <= np.rint(top)) & (far < -small * 6 * (1 - ty) * (u > 0.2 * q.long) + rib * np.clip((top - y) / 7, 0.15, 1)) & ((y >= low) | (low <= g + 2)) & (y > g - 4)
        a = c.a[(slice(None), *s)]; there = body.any(0); tip = c.TALL - 1 - np.argmax(body[::-1], axis=0) + c.LOW; raised = there & (tip > g)
        if not raised.any(): continue
        crease = noise(u + 0.3 * y, y * 0.3 + 50 * np.sign(v), 5, q.seed + 5) < -0.6; a[body] = I(STONE); a[body & crease] = I(CREASE); hang = 2.5 + 2.5 * noise(u, v, 6, q.seed + 9); a[body & (y > top - hang * q.climb) & (u > 6)] = I("moss_block")          # green hangs over the edge
        K, J = np.nonzero(raised); t = tip[K, J]; slope = np.max(np.abs(np.gradient(np.where(raised, tip, g).astype(float))), axis=0)[K, J]; rim = far[K, J] + 1.5 * n[K, J] > -0.2; soil = ~rim & (slope < 3) & (rnd(X[K, J], Z[K, J], q.seed + 6) > 0.015)
        a[t[soil] - c.LOW, K[soil], J[soil]] = I("grass_block[snowy=false]"); lower = np.zeros(raised.shape, bool); all_ = np.where(raised, tip, g)
        for ax in (0, 1):
            for r in (1, -1): lower |= np.roll(all_, r, ax) < all_
        m = soil & lower[K, J]; a[t[m] - c.LOW, K[m], J[m]] = I("moss_block")                        # (green to its sides: no brown steps)
        for e in (1, 2): a[t[soil] - e - c.LOW, K[soil], J[soil]] = I("dirt" if e > 1 else "moss_block")
        h = p.h[s]; h[K, J] = t; p.h[s] = h; F = p.F["forest"][s]; F[raised & (tip > g + 6)] = -1; p.F["forest"][s] = F          # a meadow on its back; the low end stays in the trees
        free = p.free[s]; free[(far < 6) & (u > 12) & (u < q.long + 3) & ~raised] = False; r2 = rnd(X, Z, q.seed + 8); free[raised & (far > -4)] = False; p.free[s] = free
        plain = p.plain[s]; plain[K[~soil], J[~soil]] = False; p.plain[s] = plain
        fallen = ~raised & (far < 7) & (u > 0.25 * q.long) & (u < q.long * 1.02) & (r2 < 0.035)                 # rubble at its foot
        for k, j in np.argwhere(fallen): c.set(int(X[k, j]), int(g[k, j]) + 1, int(Z[k, j]), STONE if r2[k, j] < 0.024 else CREASE)
        if q.climb:
            x, z = map(round, q.place(spot, 0)); p.free[s] &= np.hypot(u - spot, v) > 6
            if p.near(x, z, -8): p.marks[q.name] = (x, y1 + 1, z, 0)
        if q.name == CAVE[0]: cave(p, q)


def cave(p, q):
    """A stair from the back of the rock down to a chamber that opens high over the trees."""
    c = p.c; side, t0 = CAVE[1:]; u0 = q.long * t0; y0 = BASE + float(q.rise(u0)); u1 = u0 + 14; floor = round(y0) - 10; w = float(q.wide(u1)); v1 = side * (w - 9); solid = lambda n: n in ("oxidized_copper_bulb", "waxed_weathered_copper", "dirt", "grass_block", "moss_block")
    def dig(x, y, z):
        if solid(c.get(x, y, z).split("[")[0]) or y > floor and c.get(x, y, z) != "air": c.set(x, y, z, "air")
    steps = 40
    for n in range(steps + 1):                                 # the way down, three wide
        t = n / steps; x, z = q.place(u0 - 4 + (u1 - u0 + 4) * t, v1 * t * t); y = round(y0 + 1 + (floor + 1 - y0 - 1) * min(1, t * 1.12))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                X, Z = round(x) + a, round(z) + b
                for h in range(4): dig(X, y + h, Z)
                if n > 3 and c.get(X, y - 1, Z) == "air" and not a and not b: c.set(X, y - 1, Z, STONE)
        i, k = p.ix(round(x), round(z)); p.free[k, i] = False
    cx, cz = q.place(u1, v1); R = 7
    for X in range(round(cx) - 16, round(cx) + 17):            # the chamber, and its mouth
        for Z in range(round(cz) - 16, round(cz) + 17):
            u, v = q.local(X, Z); a, b = (u - u1), (v - v1) * side; e = float(noise(np.array(X), np.array(Z), 4, 77)) * 0.12
            for h in range(0, 7):
                if (a / R) ** 2 + (b / R) ** 2 + (h / 6.5) ** 2 + e < 1 or (0 <= b < 15 and (a / (5.5 + b * 0.12)) ** 2 + (h / (6 - b * 0.05)) ** 2 + e < 1): dig(X, floor + 1 + h, Z)
            if -6 < b < 13.5 - (a / 3.2) ** 2 + 6 * e and abs(a) < 8:                # a ledge of bare rock to stand on
                for h in range(0, 4 - max(0, int(b - 8) // 2)):
                    if c.get(X, floor - h, Z) == "air" or h == 0: c.set(X, floor - h, Z, STONE if h else ("tuff", "andesite")[float(noise(np.array(X), np.array(Z), 5, 79)) > 0.25] if b < 11 else STONE)
    if p.near(cx, cz, -8):
        p.marks["rock_cave"] = (round(cx), floor + 1, round(cz), 180); x, z = q.place(u1 - 4, v1 - side * 3); c.set(round(x), floor + 1, round(z), "lantern[hanging=false]"); x, z = q.place(u1 + 4, v1 - side * 3); c.set(round(x), floor + 1, round(z), "campfire[lit=false,facing=south]")
