"""The whole continent as land to look at, after the owner's map: for WorldPainter and for judging sizes. A proposal, not the game's world: outside the first region
(which is the real one, from land.py) heights and grounds only follow what the map and DESIGN.md say about each area. The outer lands stay blank.
The owner wants it about 6000 x 4000 blocks and in the very shape of the map: so all but the first region is worked out at a large scale (LARGE, eight blocks to a unit of the map) and drawn SMALL times as large, everything alike; only heights and the towns' widths stay.
Where the land is known better, a picture says so: traced.png in the folder, two dots to a unit of the map from TRACED_AT on, its numbers TRACED. It is made by hand from pictures that are not ours, so it stays out of this repo."""
from __future__ import annotations
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import land as L, thirdrema

STEP = 2                                                       # blocks to a dot
TOP = 320; PER = 200                                           # heights are written as y * PER
#          name: colour in the picture, WorldPainter's terrain, its biome (Minecraft's name), its trees
GROUNDS = {"sea": ((44, 84, 138), "SAND", "ocean", None), "beach": ((222, 206, 156), "SAND", "beach", None), "plains": ((126, 168, 84), "GRASS", "plains", None), "forest": ((74, 124, 60), "GRASS", "forest", "Deciduous"),
           "dark forest": ((48, 92, 52), "GRASS", "dark_forest", "Deciduous"), "marsh": ((134, 118, 92), "MUD", "swamp", None), "rock": ((132, 130, 126), "STONE", "stony_peaks", None), "canyon": ((128, 96, 134), "PURPLE_STAINED_CLAY", "badlands", None),
           "old iron": ((92, 96, 106), "GRAVEL", "windswept_gravelly_hills", None), "barren": ((112, 98, 86), "PERMADIRT", "savanna_plateau", None), "ash": ((84, 78, 78), "BASALT", "basalt_deltas", None), "under": ((62, 54, 74), "BLACKSTONE", "soul_sand_valley", None),
           "jade": ((52, 116, 92), "MOSS", "jungle", "Jungle"), "wind": ((146, 190, 122), "GRASS", "meadow", None), "desert": ((232, 212, 146), "DESERT", "desert", None), "myth": ((38, 104, 74), "PODZOL", "old_growth_spruce_taiga", "Pine"),
           "cloud": ((232, 236, 244), "DEEP_SNOW", "snowy_slopes", None), "plateau": ((104, 146, 74), "GRASS", "windswept_forest", "Deciduous"), "harvest": ((196, 178, 84), "GRASS", "sunflower_plains", None), "unnamed": ((150, 152, 156), "STONE", "stony_shore", None),
           "road": ((214, 186, 132), "GRASS_PATH", "plains", None), "town": ((226, 120, 92), "COBBLESTONE", "plains", None), "water": ((70, 128, 178), "SAND", "river", None)}
TRACED = {"sea": 1, "water": 2, "lowland": 3, "forest": 4, "hills": 5, "mountains": 6}           # 0: not known
NAMES = list(GROUNDS); WAY = {"The Rampant Forest": "forest", "Diremarsh Waste": "marsh", "Prismatic Forest Grotto": "dark forest", "Canyon of Ancient Souls": "canyon", "Ruins of Past Glories": "old iron", "Barren Darkruin": "barren", "Deathcrater Lake of Fortunes": "ash",
    "The Great Crater of Zenith Decay": "ash", "The Indomitable Path to The Underworld": "under", "The Subterranean Labyrinth of Tragic Jade Gloom": "jade", "Iron Ruin of the Divinity": "old iron", "The Torrential River of Soaring Winds": "wind",
    "The Great Desert Of Scorching Wastelands and Toxic Rain": "desert", "Great Mythological Forest": "myth", "The Floating Sea of Woven Clouds": "cloud", "Magnanimous Sanctuary": "plateau", "The Boardwalk of Flashing Thunder and Countless Harvests": "harvest"}
BUILT = {"Firstia": 170, "Secondil": 202, "Thirdrema": 300}    # how wide these towns are as built, in blocks
WIDE = {87: 300, 58: 200, 43: 170, 32: 150}                    # and the others, by their circle on the map
LARGE, UNIT = 8, L.place("scale"); FIRST = (-480, -250, 250, 260); SMALL = UNIT / LARGE; FAR = STEP / SMALL           # blocks to a unit of the map: in the sums here, and in the end; what a dot is in the sums; the first region, in units from Firstia
TRACED_AT = (-43, -69)
CRATER = (1695, 881)                                            # the middle of the Deathcrater Lake on the owner's map: where the anime's map has it once Thirdrema, the Grotto and the Iron Ruin lie on theirs


class Whole:
    def __init__(self, traced=None):
        self.land = L.Land(); m = json.loads(L.MAP.read_text(encoding="utf-8")); self.first = m["towns"]["Firstia"]["at"]; q = self.q = lambda p: ((p[0] - self.first[0]) * LARGE, (p[1] - self.first[1]) * LARGE)
        self.coast = [q(p) for p in m["coast"]]; self.outer = [[q(p) for p in v] for v in m["outer_lands"].values()]; T = m["towns"]; self.towns = {k: (*q(v["at"]), (BUILT.get(k) or WIDE[v["size"]]) / SMALL) for k, v in T.items()}
        self.ways = {r["area"]: [q(p) for p in (T[r["from"]]["at"], *r["via"], T[r["to"]]["at"])] for r in m["roads"]}
        P = np.array([p for o in (self.coast, *self.outer) for p in o]) * SMALL; a = 128 * STEP; self.x0, self.z0 = (int((v - 150) // a * a) for v in P.min(0)); self.x1, self.z1 = (int((v + 150) // a * a + a) for v in P.max(0)); self.W, self.H = (self.x1 - self.x0) // STEP, (self.z1 - self.z0) // STEP
        self.traced = t = self.known(traced); self.main, self.limbs = self.inland([self.coast], t), self.inland(self.outer)
        if t.any():                                            # how surely it is known (fading at its edges), and how high it lies
            blur = lambda a, r, top=1: np.asarray(Image.fromarray(np.uint8(a * 255 / top)).filter(ImageFilter.GaussianBlur(r * 4 / FAR)), np.float32) * top / 255; self.sure = L.smooth((blur(t > 0, 50) - 0.5) / 0.4); self.limbs = np.where(t > 0, -250, self.limbs)
            level = np.array([50, 50, 84, 76, 82, 106, 158], np.float32)[t]; self.level = 0.45 * blur(level, 9, 170) + 0.55 * blur(level, 34, 170); wet = (t == TRACED["water"]).astype(np.float32); self.wet = blur(wet, 3)

    def cell(self, p):
        """The dot of a place in blocks."""
        return (p[0] - self.x0) / STEP, (p[1] - self.z0) / STEP

    def dot(self, p):
        """The dot of a place in the sums (towns, ways, coast)."""
        return self.cell((p[0] * SMALL, p[1] * SMALL))

    def known(self, picture):
        """traced.png as it lies in this land."""
        out = np.zeros((self.H, self.W), np.uint8)
        if not picture or not picture.exists(): return out
        t = np.asarray(Image.open(picture)); at = lambda n, start, k: (((np.arange(n) * STEP + start) / UNIT + self.first[k] - TRACED_AT[k]) * 2).astype(int); i, k = at(self.W, self.x0, 0), at(self.H, self.z0, 1); ok = np.ix_((k >= 0) & (k < t.shape[0]), (i >= 0) & (i < t.shape[1])); out[ok] = t[np.ix_(k[(k >= 0) & (k < t.shape[0])], i[(i >= 0) & (i < t.shape[1])])]; return out

    def inland(self, shapes, traced=None):
        """How far a dot lies from the shore, in blocks of the sums, up to about 250; below 0 in the sea."""
        im = Image.new("L", (self.W, self.H))
        for s in shapes: ImageDraw.Draw(im).polygon([self.dot(p) for p in s], fill=255)
        if traced is not None and traced.any(): im = Image.fromarray(np.where(traced > 0, np.where(traced == TRACED["sea"], 0, 255), np.asarray(im)).astype(np.uint8))
        out = np.zeros((self.H, self.W), np.float32)
        for r in (6, 20, 60): out += (np.asarray(im.filter(ImageFilter.GaussianBlur(r * 4 / FAR)), np.float32) / 127.5 - 1) * r * 4 * 0.8
        return out

    def middle(self, area, t=0.5):
        p = np.array(self.ways[area]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; return np.interp(s[-1] * t, s, p[:, 0]), np.interp(s[-1] * t, s, p[:, 1])

    def rows(self, k0, k1):
        x, z = np.meshgrid((np.arange(self.W, dtype=np.float32) * STEP + self.x0) / SMALL, (np.arange(k0, k1, dtype=np.float32) * STEP + self.z0) / SMALL); n = lambda size, seed, o=1: np.asarray(L.noise(x, z, size, seed, o), np.float32); S = L.smooth
        main, limb = self.main[k0:k1], self.limbs[k0:k1]; shore = np.maximum(main, limb) + 14 * n(90, 301, 2); wx, wz = x + 260 * n(900, 302, 3), z + 260 * n(900, 303, 3); hills, rough, fold = n(700, 304, 4), n(120, 305, 3), 1 - np.abs(n(260, 306, 2)) * 2
        far = {a: L.line_distance(wx, wz, p) for a, p in self.ways.items()}; road = np.min([L.line_distance(x + 22 * n(160, 307), z + 22 * n(160, 308), p) for p in self.ways.values()], axis=0)
        ring = lambda c: np.hypot(x - c[0], z - c[1]) + 60 * n(300, 309, 2)
        lake = ring(self.q(CRATER)); pit = ring((lambda c: (c[0], c[1] - 250))(self.middle("The Great Crater of Zenith Decay"))); mid = self.middle("Magnanimous Sanctuary"); peak = ring((mid[0], mid[1] - 420))
        mesa = S((n(520, 310, 2) - 0.02) / 0.1); wild = 78 + 26 * hills + 5 * rough
        h = {"forest": wild - 2, "marsh": 65 + 5 * rough + 6 * hills, "dark forest": 104 + 24 * hills + 6 * rough, "canyon": 74 + 86 * S((np.abs(n(330, 311, 3)) - 0.07) / 0.1) + 8 * rough, "old iron": 82 + 12 * hills + 12 * S((n(150, 312) - 0.35) / 0.1), "barren": 88 + 22 * hills + 9 * rough,
             "ash": 92 + 20 * hills + 9 * rough, "under": 84 - 16 * S(fold) + 46 * S((n(300, 313, 3) - 0.1) / 0.3), "jade": 86 + 34 * mesa + 8 * rough, "wind": 80 + 30 * np.abs(hills) + 4 * rough, "desert": 74 + 14 * fold + 8 * hills, "myth": 92 + 34 * hills + 8 * rough, "cloud": 150 + 26 * hills + 10 * rough,
             "plateau": 88 + 62 * mesa + 8 * hills, "harvest": 80 + 5 * hills + 40 * S((x - self.towns["Fifticia"][0]) / 5000)}
        areas = list(self.ways); D = np.stack([far[a] for a in areas]); w = np.exp(-(D / 420) ** 1.5) + 1e-9; away = np.full(x.shape, np.exp(-(1150 / 420) ** 1.5), np.float32); height = (sum(w[i] * h[WAY[a]] for i, a in enumerate(areas)) + away * wild) / (w.sum(0) + away)
        near = np.argmin(D, 0); g = np.array([NAMES.index(WAY[a]) for a in areas])[near]; g = np.where(D.min(0) > 1150 + 200 * n(200, 314), np.where(n(420, 315, 2) > 0.05, NAMES.index("forest"), NAMES.index("plains")), g)
        def put(mask, name): g[mask] = NAMES.index(name)
        height = np.where(pit < 1000, height * S((pit - 560) / 330) + (66 + 5 * rough) * (1 - S((pit - 560) / 330)) + 38 * np.exp(-((pit - 780) / 110) ** 2), height); put(pit < 860, "ash")                                          # the great crater
        height = np.maximum(height, 262 * (1 - S((peak - 260) / 90)) + 4 * rough); put(peak < 300, "plateau")                                                                                                                       # the continent's highest plateau
        put((height > 172) & (g != NAMES.index("cloud")) & (g != NAMES.index("plateau")), "rock"); put((g == NAMES.index("plateau")) & (np.abs(mesa - 0.5) < 0.4), "rock")
        stream = np.abs(L.line_distance(x + 60 * n(300, 316, 2), z + 60 * n(300, 317, 2) + 190, self.ways["The Torrential River of Soaring Winds"])); height = np.where(stream < 170, height * S((stream - 26) / 140) + 55 * (1 - S((stream - 26) / 140)), height)
        if self.traced.any():                                  # the land as traced
            t, u = self.traced[k0:k1], self.sure[k0:k1]; high = self.level[k0:k1]; high = high + (high - 70) / 40 * (9 * hills + 5 * rough) + 3 * rough; height = height * (1 - u) + high * u; k = u > np.clip(0.5 + 1.3 * hills, 0.08, 0.95)
            put(k & (t == TRACED["forest"]) & ~np.isin(g, [NAMES.index(q) for q in ("jade", "myth", "dark forest")]), "forest"); put(k & (t == TRACED["hills"]), "wind"); put(k & (t == TRACED["mountains"]) & (height > 118 + 10 * rough), "rock"); put(k & (t == TRACED["mountains"]) & (height > 172 + 12 * hills), "cloud")
            low = k & (t == TRACED["lowland"]); put(low & (g == NAMES.index("rock")), "barren"); put(low & (g == NAMES.index("ash")), "plains"); wet = S((self.wet[k0:k1] - 0.12) / 0.3); height = height * (1 - wet) + 56 * wet
        height = np.where(lake < 1000, height * S((lake - 700) / 250) + (84 + 105 * np.exp(-((lake - 210) / 190) ** 2) + 4 * rough) * (1 - S((lake - 700) / 250)), height); height = np.where(lake < 190, np.minimum(height, 54 + 130 * S((lake - 120) / 80)), height)
        moat = np.abs(lake - 690 - 30 * n(160, 319)); height = np.minimum(height, 54 + 60 * S((moat - 60) / 90) + 400 * (moat > 150)); put(lake < 620, "wind"); put(lake < 400 + 60 * n(140, 320, 2), "rock")               # the dead volcano: a small lake in its crater, a ring of water around it
        only = (limb > 0) & (main <= 0); height = np.where(only, 82 + 12 * hills + 3 * rough, height); put(only, "unnamed")
        height = 62 + (height - 62) * S(shore / 130) + np.where(shore < 0, np.maximum(shore * 0.22, -30), 1.5 * S(shore / 12)); put((shore < 26) & (shore > -30), "beach")
        X0, Z0, X1, Z1 = (v * LARGE for v in FIRST); t = S(np.minimum.reduce([x - X0, X1 - x, z - Z0, Z1 - z]) / 500) * S((main + 60) / 60); k, i = np.nonzero(t.max(1) > 0)[0], np.nonzero(t.max(0) > 0)[0]
        if len(k) and len(i):                                  # the first region as it is
            s = np.s_[k[0]:k[-1] + 1, i[0]:i[-1] + 1]; F = self.land.fields(x[s] * SMALL, z[s] * SMALL); height[s] = height[s] * (1 - t[s]) + F["height"] * t[s]; b = np.array([NAMES.index(q) for q in ("plains", "forest", "dark forest", "marsh", "rock", "water", "beach", "sea", "dark forest", "forest", "plains", "plains")])[F["biome"]]; open_ = (b == NAMES.index("plains")) & (np.maximum(np.hypot(x[s] + 1000, (z[s] - 150) * 1.6) - 1750 - 200 * n(400, 318, 2)[s], 0) > 0); g[s] = np.where((t[s] > 0.5) & ~open_, b, g[s])
        dry = height > 62.5; put((road < 8) & dry, "road")
        for name, (a, b, size) in self.towns.items():          # towns: level ground, a wall as wide as the town is or will be
            r = np.hypot(x - a, z - b)
            if r.min() > size: continue
            if name == "Thirdrema":                            # (built: its true outline and tiers)
                u, v = thirdrema.local(x * SMALL, z * SMALL); d = thirdrema.depth(u, v); at = thirdrema.level(u, v); t = S(-d / (120 * SMALL)); height = height * t + np.where(d > 0, at, thirdrema.FRONT) * (1 - t); put(d > 0, "town"); height[(d > 0) & (d < 7)] = (at + 14)[(d > 0) & (d < 7)]; continue
            level = self.land.plan["places"].get(name.lower(), {}).get("level", L.TOWN if name == "Firstia" else 84); t = S((r - size / 2) / 120); height = height * t + level * (1 - t); put(r < size / 2, "town"); height[(r < size / 2) & (r > size / 2 - 18)] = level + 14
        dry = height > 62.5
        put(~dry & (main > 40), "water"); put(~dry & (main <= 40) & (shore < -30), "sea"); return np.clip(height * PER, 0, TOP * PER).astype(np.uint16), g.astype(np.uint8)


def work(k, traced):
    here = work.here = getattr(work, "here", None) or Whole(traced); return here.rows(k, min(k + 128, here.H))


def make(folder):
    """height.png (a dot is STEP blocks, y * PER), ground.png (a number a dot: NAMES) and Whole()."""
    import concurrent.futures as cf
    folder.mkdir(parents=True, exist_ok=True); traced = folder / "traced.png"; w = Whole(traced)
    print(f"land known better: {traced}" if traced.is_file() else f"NO {traced}: the north-west is only the plain proposal. Copy the traced picture there first (it is not in the repo).")
    with cf.ProcessPoolExecutor(3) as ex: H, G = zip(*ex.map(work, range(0, w.H, 128), [traced] * (w.H // 128)))
    H, G = np.vstack(H), np.vstack(G); Image.fromarray(H).save(folder / "height.png"); Image.fromarray(G).save(folder / "ground.png"); return w, H, G


def view(H, G):
    """The land from above in colours, lit from the north-west."""
    y = H.astype(np.float32) / PER; c = np.array([v[0] for v in GROUNDS.values()], np.float32)[G]; b, a = np.gradient(y); s = np.clip(1 - (a + b) * 0.15 / STEP, 0.55, 1.35); sea = y < 62; s = np.where(sea, 1 - (62 - y) * 0.012, s * (0.92 + (y - 62) / 900)); return Image.fromarray(np.clip(c * s[..., None], 0, 255).astype(np.uint8))


#        WorldPainter's colours for notes on the map (its Annotations layer; they never get into a world)
THIN, THICK, RED, ORANGE, YELLOW, BLACK = 8, 1, 14, 2, 5, 15


def notes(w):
    """Lines to judge sizes by, a dot a STEP: a thin one every 16 chunks (256 blocks), a thick one every 64 (1024); how far one sees from Thirdrema at 10, 16 and 32 chunks; names."""
    from .picture import font
    im = Image.new("L", (w.W, w.H)); d = ImageDraw.Draw(im); d.fontmode = "1"
    for every, colour, wide in ((256, THIN, 1), (1024, THICK, 4)):
        for x in range(w.x0 // every * every, w.x1 + 1, every): d.line([w.cell((x, w.z0)), w.cell((x, w.z1))], fill=colour, width=wide)
        for z in range(w.z0 // every * every, w.z1 + 1, every): d.line([w.cell((w.x0, z)), w.cell((w.x1, z))], fill=colour, width=wide)
    x, z = w.dot(w.towns["Thirdrema"][:2])
    for chunks, colour in ((10, RED), (16, ORANGE), (32, YELLOW)): r = chunks * 16 / STEP; d.ellipse((x - r, z - r, x + r, z + r), outline=colour, width=3)
    for name, (a, b, size) in w.towns.items(): x, z = w.dot((a, b)); d.text((x, z - size * SMALL / 2 / STEP - 20), name.upper(), font=font(27), fill=THICK, anchor="mm", stroke_width=6, stroke_fill=BLACK)
    return im


def worldpainter(folder, app, java="java"):
    """folder/SLF_continent.world, made by WorldPainter itself (`app`: its folder), and SLF_continent.png: how WorldPainter shows it from above, a dot a block, without lines or names."""
    import subprocess
    w = Whole(); f = folder.resolve(); big = lambda im, name: im.resize((w.W * STEP, w.H * STEP), Image.NEAREST).save(f / name, compress_level=1); big(Image.open(f / "ground.png"), "ground_full.png"); big(notes(w), "notes_full.png"); q = json.dumps
    y = Image.fromarray(np.asarray(Image.open(f / "height.png"), np.float32) / PER).resize((w.W * STEP, w.H * STEP), Image.BILINEAR); Image.fromarray(np.rint(np.asarray(y)).astype(np.uint16)).save(f / "height_full.png", compress_level=1)          # whole blocks: finer heights make the file five times as large
    table = [[i, t, b.upper(), tree] for i, (_, t, b, tree) in enumerate(GROUNDS.values())]
    (f / "make.js").write_text(f"""var T = Java.type('org.pepsoft.worldpainter.Terrain'), Terrains = Java.type('java.util.Arrays').asList(T.VALUES), B = Java.type('org.pepsoft.worldpainter.biomeschemes.Minecraft1_21Biomes').class, map = {q(table)}, dir = {q(str(f))};
function biome(n) {{ return B.getField('BIOME_' + n).getInt(null); }}
function image(n) {{ return wp.getHeightMap().fromFile(dir + '/' + n).go(); }}
function layer(n) {{ return wp.getLayer().withName(n).go(); }}          // (WorldPainter wants one operation finished before the next begins)
var land = image('height_full.png'), format = wp.getMapFormat().withId('org.pepsoft.anvil.1.20.5').go(), world = wp.createWorld().fromHeightMap(land).shift({w.x0}, {w.z0}).fromLevels(0, {TOP}).toLevels(0, {TOP}).withWaterLevel(62).withMapFormat(format).withLowerBuildLimit(-64).withUpperBuildLimit(320).go();
world.setName('SLF continent'); print('land'); var ground = image('ground_full.png'), on = function() {{ return wp.applyHeightMap(ground).toWorld(world).shift({w.x0}, {w.z0}); }};
var t = on().applyToTerrain(); map.forEach(function(m) {{ t = t.fromLevel(m[0]).toTerrain(Terrains.indexOf(T.valueOf(m[1]))); }}); t.go(); print('ground');
var L = layer('Biomes'), b = on().applyToLayer(L); map.forEach(function(m) {{ b = b.fromLevel(m[0]).toLevel(biome(m[2])); }}); b.go(); print('biomes');
['Deciduous', 'Pine', 'Jungle'].forEach(function(n) {{ var k = layer(n), l = on().applyToLayer(k); map.forEach(function(m) {{ if (m[3] === n) l = l.fromLevel(m[0]).toLevel(8); }}); l.go(); }}); print('trees');
var lines = image('notes_full.png'); L = layer('Annotations'); var a = wp.applyHeightMap(lines).toWorld(world).shift({w.x0}, {w.z0}).applyToLayer(L); [{THIN}, {THICK}, {RED}, {ORANGE}, {YELLOW}, {BLACK}].forEach(function(n) {{ a = a.fromLevel(n).toLevel(n); }}); a.go(); print('notes');
world.getDimensions().forEach(function(d) {{ d.setGridEnabled(true); d.setGridSize(16); }}); wp.saveWorld(world).toFile(dir + '/SLF_continent.world').go(); print('saved');
var dim = world.getDimensions().iterator().next(), R = Java.type('org.pepsoft.worldpainter.TileRenderer'), Picture = Java.type('java.awt.image.BufferedImage'), colours = Java.type('org.pepsoft.worldpainter.ColourScheme').DEFAULT;
var r = new R(dim, colours, new (Java.type('org.pepsoft.worldpainter.biomeschemes.CustomBiomeManager'))(), 0, false, null), x0 = dim.getLowestX(), z0 = dim.getLowestY(), im = new Picture(dim.getWidth() * 128, dim.getHeight() * 128, Picture.TYPE_INT_RGB);
r.setContourLines(false); r.setHiddenLayers(new (Java.type('java.util.HashSet'))(Java.type('java.util.Arrays').asList(layer('Annotations'), layer('Biomes')))); r.setLightOrigin(Java.type('org.pepsoft.worldpainter.TileRenderer$LightOrigin').NORTHWEST);
dim.getTiles().forEach(function(t) {{ r.renderTile(t, im, (t.getX() - x0) * 128, (t.getY() - z0) * 128); }}); Java.type('javax.imageio.ImageIO').write(im, 'png', new (Java.type('java.io.File'))(dir + '/SLF_continent.png')); print('picture');
""", encoding="utf-8")
    subprocess.run([java, "-Xmx9g", "-Djava.awt.headless=true", "-classpath", f"{app}/.install4j/*:{app}/lib/*", "org.pepsoft.worldpainter.tools.ScriptingTool", str(f / "make.js")], check=True, cwd=f)
