"""The shape of the land: tools/world/plan.json turned into heights, ground and biomes for any piece of the map.

Everything is a function of the block's position (and the plan), so two pieces built on different days fit together.
Water stands at y = 62; Firstia's ground is y = 71 (its people stand at 72).
"""
from __future__ import annotations
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PLAN = Path(__file__).resolve().parent / "plan.json"; MAP = PLAN.parent.parent / "world_map.json"             # the first region; the owner's map of the whole continent
WATER, TOWN = 62, 71
CELL = 4                                                       # the distance fields are kept at one value per 4 x 4 blocks
PLAINS, FOREST, DEEP, MARSH, PEAKS, RIVER, BEACH, OCEAN, GROTTO, GARDEN, RABITUZA, MEADOW = range(12)           # vanilla biomes, which the pack looks for, and its own one for the marsh
BIOMES = ("minecraft:plains", "minecraft:forest", "minecraft:dark_forest", "slf:diremarsh", "minecraft:stony_peaks", "minecraft:river", "minecraft:beach", "minecraft:ocean", "slf:grotto", "slf:hidden_garden", "slf:rabituza", "slf:bridge_meadow")
WALK, SPRINT = 4.317, 5.612                                    # blocks a second


def smooth(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)


def rnd(ix, iz, seed):
    """A fixed random number 0..1 for each whole position."""
    h = np.atleast_1d((np.asarray(ix, np.int64).astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15)) ^ (np.asarray(iz, np.int64).astype(np.uint64) * np.uint64(0xC2B2AE3D27D4EB4F)) ^ np.uint64(seed * 7919 + 13)); shape = np.broadcast(ix, iz).shape
    h ^= h >> np.uint64(31); h *= np.uint64(0xBF58476D1CE4E5B9); h ^= h >> np.uint64(29); h *= np.uint64(0x94D049BB133111EB); h ^= h >> np.uint64(32)
    return ((h >> np.uint64(11)).astype(np.float64) / 2.0 ** 53).reshape(shape)


def noise(x, z, size, seed, octaves=1):
    """Smooth noise, about -1..1, with bumps `size` blocks across."""
    out = 0.0; amp = 1.0; total = 0.0
    for o in range(octaves):
        u, v = np.asarray(x) / size + 0.37 * o, np.asarray(z) / size + 0.71 * o; i, k = np.floor(u), np.floor(v); a, b = smooth(u - i), smooth(v - k); s = seed + 101 * o
        g = lambda p, q: rnd(i + p, k + q, s)
        out = out + amp * ((g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b); total += amp; amp /= 2; size /= 2
    return out / total * 2 - 1


def line_distance(x, z, pts):
    """How far every position is from a chain of straight lines."""
    best = np.full(np.broadcast(x, z).shape, 1e18, np.asarray(x).dtype)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        dx, dz = bx - ax, bz - az; t = np.clip(((x - ax) * dx + (z - az) * dz) / max(dx * dx + dz * dz, 1e-9), 0, 1); best = np.minimum(best, (x - ax - t * dx) ** 2 + (z - az - t * dz) ** 2)
    return np.sqrt(best)


def curve(pts, n=6):
    """The same chain with rounded corners (Catmull-Rom)."""
    p = [pts[0], *pts, pts[-1]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n):
            t = i / n; out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [tuple(pts[-1])]


def place(name):
    """A place of the plan in blocks, for the modules that build there ("scale": how many blocks a unit of the map is)."""
    p = json.loads(PLAN.read_text(encoding="utf-8")); return p["scale"] if name == "scale" else tuple(round(v * p["scale"]) for v in p["places"][name]["at"])


def length(pts): return float(sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])))


class Land:
    def __init__(self, scale=None, plan=None):
        self.plan = plan or json.loads(PLAN.read_text(encoding="utf-8")); self.scale = s = scale or self.plan["scale"]; self.cache = {}; m = json.loads(MAP.read_text(encoding="utf-8")); x, z = m["towns"]["Firstia"]["at"]; self.coast = [(a - x, b - z) for a, b in m["coast"]]
        self.box = [round(v * s) for v in self.plan["bounds"]]
        self.places = {k: tuple(round(v * s) for v in p["at"]) for k, p in self.plan["places"].items()}
        self.roads = {r["name"]: curve([(x * s, z * s) for x, z in r["at"]]) for r in self.plan["roads"]}

    # ---- distance fields: positive inside, in blocks
    def inside(self, key, i, pts):
        if (key, i) in self.cache: return self.cache[key, i]
        s = self.scale; x0, z0, x1, z1 = self.box; pad = 64; pts = [(x * s, z * s) for x, z in pts]; w, h = (x1 - x0 + 2 * pad) // CELL + 2, (z1 - z0 + 2 * pad) // CELL + 2
        im = Image.new("1", (w, h)); ImageDraw.Draw(im).polygon([((x - x0 + pad) / CELL, (z - z0 + pad) / CELL) for x, z in pts], fill=1); mask = np.array(im)
        d = self.grid(pts + pts[:1]); f = np.where(mask, d, -d).astype(np.float32); self.cache[key, i] = f; return f
    def grid(self, pts):
        """How far every cell of the map is from a line."""
        x0, z0, x1, z1 = self.box; gx, gz = np.meshgrid(np.arange((x1 - x0 + 128) // CELL + 2, dtype=np.float32) * CELL + x0 - 64, np.arange((z1 - z0 + 128) // CELL + 2, dtype=np.float32) * CELL + z0 - 64); return line_distance(gx, gz, pts)
    def lines(self, key, i, pts):
        if (key, i) not in self.cache: self.cache[key, i] = self.grid(pts)
        return self.cache[key, i]
    def at(self, f, x, z):
        u, v = (x - self.box[0] + 64) / CELL, (z - self.box[1] + 64) / CELL; u, v = np.clip(u, 0, f.shape[1] - 1.001), np.clip(v, 0, f.shape[0] - 1.001); i, k = u.astype(int), v.astype(int); a, b = u - i, v - k
        return (f[k, i] * (1 - a) + f[k, i + 1] * a) * (1 - b) + (f[k + 1, i] * (1 - a) + f[k + 1, i + 1] * a) * b
    def area(self, key, x, z): return np.max([self.at(self.inside(key, i, a["at"]), x, z) for i, a in enumerate(self.plan[key])], axis=0)

    def fields(self, x, z):
        """x, z: arrays of blocks. Everything the builders need to know about the land there."""
        blocks = self.scale; s = blocks * 3 / 16; tight = min(1, s / 1.5)                                   # s: how large the small shapes are (1.5 at 8 blocks to a unit); tight: how much nearer to each other the large ones lie than there
        x, z = np.asarray(x, float), np.asarray(z, float); F = {}; b = self.places["bridge"]
        f = self.places["firstia"]; wob = 34 * s * smooth((np.hypot(x - b[0], z - b[1]) - 20) / 200) * smooth((np.hypot(x - f[0], z - f[1]) - 110) / 90); wx, wz = x + wob * noise(x, z, 130 * s, 1, 4), z + wob * noise(x, z, 130 * s, 2, 4)        # no straight coasts; the bridge stays where it is, and the shore by Firstia
        F["forest"], F["marsh"], F["lake"] = (self.area(k, wx, wz) for k in ("forests", "marsh", "lakes"))
        F["marsh"] = F["marsh"] + 16 * noise(x, z, 60, 18, 2)
        for k, p in self.plan["places"].items():
            if "clearing" in p: F["forest"] = np.minimum(F["forest"], np.hypot(x - self.places[k][0], z - self.places[k][1]) - p["clearing"] + 9 * noise(x, z, 40, 3, 2))
        F["meadow"] = 1 - np.hypot((x - b[0]) / 88, (z - b[1]) / 64) + 0.16 * noise(x, z, 24, 27, 2); F["forest"] = np.minimum(F["forest"], -70 * F["meadow"])                 # open yellow-green grass with a few trees at both ends of the bridge, as in the anime
        r = [(self.at(self.lines("rivers", i, curve([(a * blocks, b * blocks) for a, b in q["at"]])), wx, wz) - q["width"] * (blocks / self.plan["scale"]) ** 0.5) for i, q in enumerate(self.plan["rivers"])]; delta, isle = (self.area(k, wx, wz) if self.plan.get(k) else np.full(x.shape, -1e4) for k in ("delta", "islets")); r[0] = np.minimum(r[0], -delta); F["river"] = np.maximum(np.min(r, axis=0), isle); F["islet"] = isle; F["lake"] = np.minimum(F["lake"], -isle); F["forest"] = np.maximum(F["forest"], isle)      # (negative: in the water; the delta belongs to the first river)
        F["coast"] = self.at(self.inside("coast", 0, self.coast), wx, wz)                                      # (negative: in the sea)
        F["road"] = np.min([self.at(self.lines("roads", i, p), x, z) for i, p in enumerate(self.roads.values())], axis=0)

        F["gorge"] = np.min([v for v, q in zip(r, self.plan["rivers"]) if "gorge" in q] or [np.full(x.shape, 1e4)], axis=0); rim = max([q.get("gorge", 0) for q in self.plan["rivers"]])
        h = TOWN + 2.5 * noise(x, z, 170, 4, 2) + noise(x, z, 45, 5); rough = smooth(F["forest"] / 160)
        h = h + rough * (4 + 8 * noise(x, z, 120, 6, 3)) + 13 * smooth(F["forest"] / 420) * smooth((-x - 60 * blocks) / (60 * blocks))                 # the forest climbs towards the gorge
        m = np.zeros_like(h)
        for i, q in enumerate(self.plan["mountains"]):
            d = self.at(self.inside("mountains", i, q["at"]), wx, wz); m = np.maximum(m, q["peak"] * np.clip(d / (105 * max(s, 0.8)), 0, 1) ** 0.75 * (0.38 + 0.95 * (1 - np.abs(noise(x, z, 95 * max(s, 0.8), 7, 4))) ** 2.2) + 10 * smooth((d + 30 * s) / (45 * s)))
        m = m * smooth((F["coast"] - 15 * tight) / (90 * tight)); F["mountain"] = m; h = h + m
        if self.plan.get("spine"): d = np.min([self.at(self.lines("spine", i, [(a * blocks, b * blocks) for a, b in q["at"]]), x, z) for i, q in enumerate(self.plan["spine"])], axis=0) + 3 * noise(x, z, 14, 22, 2); F["spine"] = spine = np.where(d < 7, 17 + 5 * noise(x, z, 20, 23, 2), 0) * smooth((F["coast"] + 12) / 8)
        wet = smooth((F["marsh"] + 12) / 40) * (1 - smooth(m / 14)); v = noise(x, z, 105, 8, 3) - 0.04; F["bank"] = v; way = smooth((13 - F["road"]) / 8); up = 9 * smooth(v / 0.5) + (5 * np.maximum(noise(x, z, 24, 15, 2), 0) + 1.7 * noise(x, z, 6, 19, 2)) * smooth(v / 0.2)       # the marsh: level mud, shallow pools in it, and banks of rock
        flat = WATER - 1.0 * (np.minimum(-v - 0.13, noise(x, z, 38, 17, 2) - 0.12) > 0.05 * noise(x, z, 9, 16)) * (way < 0.05) + np.where(v > 0, 1 + up, 0) * (1 - way) + way * 2.4 * smooth(v / 0.25); h = h * (1 - wet) + wet * flat; F["wet"] = wet
        k = smooth((F["lake"] + 10) / 22); h = h * (1 - k) + k * (WATER - 3 - 6 * smooth(F["lake"] / 60))
        near = np.hypot(x - b[0], z - b[1]); t = smooth(((190 if tight == 1 else 74) - F["gorge"]) / (150 if tight == 1 else 58)) * (1 - smooth(m / 25)) * (1 - smooth((F["lake"] + 26) / 22)); h = h * (1 - t) + t * (rim + 5 * noise(x, z, 60, 12, 2) * smooth((near - 34) / 60))      # high ground along the gorge, level at the bridge
        if self.plan.get("spine"): h = h + spine
        bank = np.maximum(F["river"], 0); bank = np.where(F["gorge"] < F["river"] + 1, np.maximum(bank - 5 * np.clip(noise(x, z, 26, 13, 2), -0.2, 1), 0) * 5 - 2 * noise(x, z, 9, 14), bank * (2.6 + 0.9 * noise(x, z, 18, 9, 2))); h = np.minimum(h, np.where(F["river"] < 0, WATER - 4 + F["river"] * 0.15, WATER - 2 + bank))
        if self.plan.get("bars"): h = np.where((np.min([self.at(self.lines("bars", i, [(a * blocks, b * blocks) for a, b in q["at"]]), x, z) for i, q in enumerate(self.plan["bars"])], axis=0) + 2 * noise(x, z, 9, 25, 2) < 5) & (F["river"] < 4), np.maximum(h, WATER + 6 + 2.5 * noise(x, z, 7, 26, 2)), h)
        h = np.where(isle > 0, np.minimum(h, WATER + 0.6 + np.minimum(isle * 0.9, 5) + 1.5 * noise(x, z, 9, 24, 2)), h)
        for k, p in self.plan["places"].items():
            if "clearing" in p: fade = p.get("fade", 90); t = smooth((p["clearing"] + (fade if "fade" in p else 60) - np.hypot(x - self.places[k][0], z - self.places[k][1])) / fade) * smooth((F["river"] - 6) / 25); h = h * (1 - t) + t * p.get("level", TOWN if k == "firstia" else 84)
        out = F["coast"] + 4 * noise(x, z, 22, 10, 2); t = smooth(out / (70 * tight)); t = np.maximum(t, smooth(spine / 8)) if self.plan.get("spine") else t; shore = WATER + 1 - np.where(out < 0, np.minimum(-out * 0.16, 14), 0) + np.clip(out, 0, 40) * 0.05; h = h * t + shore * (1 - t); F["shore"] = out
        h = np.where(out < 70, np.minimum(h, np.where(F["river"] < 0, WATER - 4 + F["river"] * 0.15, WATER - 2 + np.maximum(F["river"], 0) * 2.6)), h)          # a river runs out into the sea, not into the beach
        F["height"] = h; hgt = np.rint(h).astype(int); F["h"] = hgt
        b = np.full(h.shape, PLAINS); b[F["forest"] > 0] = FOREST; b[F["forest"] > 50 * s] = DEEP; b[wet > 0.5] = MARSH; b[np.logical_or.reduce([np.hypot(x - self.places[k][0], z - self.places[k][1]) < p.get("clear sky", 0) for k, p in self.plan["places"].items()])] = PLAINS; b[(m > 40)] = PEAKS; b[(F["river"] < 3) | (F["lake"] > 0)] = RIVER; b[out < 14] = BEACH; b[out < -4] = OCEAN; t = self.places["secondil"]; b[np.isin(b, (PLAINS, FOREST, DEEP)) & (F["meadow"] > 0) & (np.hypot(x - t[0], z - t[1]) > 100)] = MEADOW; F["biome"] = b
        return F

    def edge(self, F, x, z, box, flat=TOWN - 1, over=40):
        """Lets a piece that is built alone end level with the flat land the game makes around it. `box` may be several that overlap: together they are the world."""
        t = smooth(np.max([np.minimum.reduce([x - x0, x1 - 1 - x, z - z0, z1 - 1 - z]) for x0, z0, x1, z1 in (box if isinstance(box[0], tuple) else (box,))], axis=0) / over); F["height"] = F["height"] * t + flat * (1 - t); F["h"] = np.rint(F["height"]).astype(int)

    def distances(self):
        """Blocks along the roads between the places (for the walking times)."""
        near = lambda pts, p: int(np.argmin([np.hypot(a - p[0], b - p[1]) for a, b in pts])); f, m = self.roads["Forest road"], self.roads["Marsh track"]; i = near(f, self.places["bridge"])
        return {"Firstia to the snake's bridge": length(f[: i + 1]), "Firstia to Secondil": length(f), "Secondil to Thirdrema": length(m)}
