"""Checks for the world map (tools/gen_world.py). No Minecraft needed, but numpy and Pillow.

Run: python -m unittest tests/test_world.py
"""
import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
try: import numpy as np
except ImportError: np = None
if np is not None: from world import anvil, build, firstia as F, land as L, marsh as M, rabituza as R, rocks as K, secondil as D, weathered, wilds  # noqa: E402
if np is not None: from world.canvas import Frame  # noqa: E402

OPEN = ("air", "light", "short_grass", "tall_grass", "poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium", "fern", "leaf_litter")


WORLD = (-1264, -720, 480, 720)                                # the main piece (gen_world.AREA)
def apart(a, b): return a[0] > b[2] or b[0] > a[2] or a[1] > b[3] or b[1] > a[3]


@unittest.skipIf(np is None, "needs numpy")
class TestWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.land = L.Land(); cls.p = build.Piece(cls.land, (-144, -160, 144, 192)); cls.p.make()

    def test_the_plan_hangs_together(self):
        for land in (L.Land(),):
            scale = land.scale; at = lambda k, f: float(land.fields(np.array([land.places[k][0]]), np.array([land.places[k][1]]))[f][0])
            self.assertLess(at("bridge", "river"), 3, "the bridge is not over the river"); self.assertGreater(at("firstia", "coast"), 90)
            for k in ("firstia", "secondil", "thirdrema"): self.assertLess(at(k, "forest"), 0); self.assertGreater(at(k, "h"), L.WATER + 5)
            for r in land.roads.values(): self.assertTrue(all(land.box[0] <= x <= land.box[2] and land.box[1] <= z <= land.box[3] for x, z in r))

    def test_the_bridge_is_the_only_way_over_land_to_secondil(self):
        """From Firstia's gate, two blocks at a time, swimming too, but not out in the sea or down the river's mouth."""
        x0, z0 = -560, -680; x, z = np.meshgrid(np.arange(x0, 330, 2), np.arange(z0, 470, 2)); F = L.Land().fields(x, z); h = np.maximum(F["h"], L.WATER - 1); ok = F["coast"] > 6; n, w = h.shape; at = lambda a, b: ((b - z0) // 2, (a - x0) // 2); seen = {at(-100, 0)}; todo = list(seen); h, ok = h.tolist(), ok.tolist()
        while todo:
            i, k = todo.pop()
            for a, b in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
                if 0 <= a < n and 0 <= b < w and (a, b) not in seen and ok[a][b] and h[a][b] - h[i][k] <= 2: seen.add((a, b)); todo.append((a, b))
        self.assertIn(at(-198, 45), seen, "no way to the snake"); self.assertNotIn(at(-411, 45), seen, "a way round the bridge")

    def test_the_towns_stand_where_the_owner_put_them(self):
        """world_map.json is the owner's map: the first region has to keep to it."""
        towns = json.loads(L.MAP.read_text(encoding="utf-8"))["towns"]; f = towns["Firstia"]["at"]
        for k in ("firstia", "secondil", "thirdrema"): self.assertEqual(self.land.plan["places"][k]["at"], [a - b for a, b in zip(towns[k.capitalize()]["at"], f)], k)

    def test_the_roads_leave_through_the_gates(self):
        for name, g in zip(("Forest road", "East road"), F.GATES): r = self.land.roads[name]; self.assertLess(abs(np.interp(abs(g), [abs(x) for x, _ in r], [z for _, z in r])), 2.5, name)

    def test_pieces_fit_together(self):
        x, z = np.meshgrid(np.arange(-180, -140), np.arange(0, 30)); a = self.land.fields(x, z)["h"]; b = self.land.fields(x[:, 20:], z[:, 20:])["h"]; self.assertTrue((a[:, 20:] == b).all())

    def test_houses_have_room(self):
        lots = F.lots(0); n = len(F.HOUSES)
        for i, a in enumerate(lots):
            for b in lots[:i]: self.assertTrue(apart(a, (b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1)), f"{a} touches {b}")
            if n <= i < n + len(F.FARM): continue
            for x in (a[0], a[2]):
                for z in (a[1], a[3]):
                    self.assertGreater(float(F.within(x, z)), 2.5, f"{a} stands in the wall")
                    for t in F.WALL: self.assertGreater(np.hypot(x - t[0], z - t[1]), 5.7, f"{a} stands in the tower {t}")
        for f in F.FIELDS: self.assertTrue(all(apart(f, a) for a in lots), f"a house in the field {f}")

    def test_windows_let_light_in_and_yards_can_be_entered(self):
        """Every pane has its other half, open air outside and no wall right behind it; and the fenced yards have gates."""
        import glass
        c = self.p.c; A = c.a; names = [n[10:] for n in c.names]; panes = {i: n for i, n in enumerate(names) if n.startswith("iron_door[")}; n = 0
        self.assertEqual({v for v in panes.values()} - {glass.state(l, o, h) for l in glass.LOOKS for o in glass.WAYS for h in glass.HALVES}, set())
        for y, k, i in np.argwhere(np.isin(A, list(panes))):
            x, y, z = int(i) + c.x0, int(y) + c.LOW, int(k) + c.z0; s = c.get(x, y, z)
            if "half=lower" not in s: continue
            n += 1; self.assertEqual(c.get(x, y + 1, z), s.replace("lower", "upper")); out = next(o for o in glass.WAYS if glass.state("lattice", o, "lower") == s); dx, dz = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}[out]
            self.assertIn(c.get(x + dx, y + 1, z + dz).split("[")[0], ("air", "light"), (x, y, z)); self.assertNotEqual(c.get(x - dx, y + 1, z - dz).split("[")[0], "spruce_planks", (x, y, z))
        self.assertGreater(n, 250); self.assertGreater(sum(int((A == i).sum()) for i, v in enumerate(names) if v.startswith("spruce_fence_gate")), 30)

    def test_the_wall_is_closed(self):
        """Walking along the ground, the gates are the only way out (the insides of the towers reach 5 blocks past the wall)."""
        c = self.p.c; walk = lambda x, z: all(c.get(x, F.Y + i, z).split("[")[0] in OPEN for i in (0, 1))
        def leaves(shut):
            seen = {(0, 8)}; todo = [(0, 8)]
            while todo:
                x, z = todo.pop()
                for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    if q in seen or not walk(*q) or q[0] in shut and abs(q[1]) <= 3: continue
                    if float(F.within(*q)) < -7: return True
                    seen.add(q); todo.append(q)
            return False
        west, east = F.GATES; self.assertFalse(leaves((west, east)), "a hole in the wall")
        for g in (west, east): self.assertTrue(leaves((g,)), "a gate is blocked")

    def test_no_monsters_appear_in_town(self):
        """Wherever there is something to stand on inside the wall, the air above it is lit."""
        a = self.p.c.a; names = np.array([n[10:].split("[")[0] for n in self.p.c.names]); inside = F.within(self.p.gx, self.p.gz) > 0; dark = (a[:-1] != 0) & (names[a[:-1]] != "light") & (a[1:] == 0) & inside
        self.assertEqual(int(dark.sum()), 0)

    def test_every_house_can_be_entered(self):
        """From the square one walks to every door; and no roof model reaches further than the game allows."""
        c = self.p.c; walk = lambda x, z: all(c.get(x, F.Y + i, z).split("[")[0] in OPEN + ("smooth_stone_slab",) for i in (0, 1)); seen = {(0, 8)}; todo = [(0, 8)]
        while todo:
            x, z = todo.pop()
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q not in seen and walk(*q) and float(F.within(*q)) > 0: seen.add(q); todo.append(q)
        for x, z, way, w, d, floors, look, more in F.HOUSES:
            a, _, b = Frame(c, x, 0, z, F.TURN[way]).at(more.get("door", 0), 0, 1); i, _, k = Frame(c, x, 0, z, F.TURN[way]).at(more.get("door", 0), 0, -1); self.assertIn((a, b), seen, f"nobody reaches the door at {x} {z}"); self.assertTrue(walk(i, k), f"something stands behind the door at {x} {z}")
            m = json.loads((ROOT / "resource_pack/assets/slf/models/town" / f"{weathered.roof_name(*weathered.roof(w, d, floors, look, **more))}.json").read_text(encoding="utf-8"))
            for e in m["elements"]: self.assertTrue(all(-16 <= v <= 32 for v in e["from"] + e["to"]), f"the roof of the house at {x} {z}")

    def test_people_stand_on_the_ground(self):
        for who, x, z, _ in F.PEOPLE:
            y = int(self.p.h[self.p.ix(x, z)[::-1]]) + 1; self.assertTrue((ROOT / "data_pack/data/slf/function/npc/body" / f"{who}.mcfunction").exists(), who)
            for i in (0, 1): self.assertIn(self.p.c.get(x, y + i, z).split("[")[0], OPEN, f"{who} at {x} {z} stands in something")
            self.assertNotIn(self.p.c.get(x, y - 1, z).split("[")[0], ("air", "water"), who)

    def test_nothing_stands_in_the_way_of_the_townsfolk_who_walk(self):
        import gen_walks
        self.assertEqual(gen_walks.trouble(self.p.c.get, [(q[1], q[3]) for q in F.people(self.p)], gen_walks.towns()["firstia"]), [])

    def test_blocks_are_packed_as_the_game_reads_them(self):
        r = np.random.default_rng(1)
        for n, least in ((2, 1), (3, 1), (17, 4), (40, 4)):
            idx = r.integers(0, n, 4096); a = anvil.pack(idx, n, least); bits = max(least, int(np.ceil(np.log2(n)))); per = 64 // bits
            self.assertEqual([int(a[i // per]) >> (i % per) * bits & (1 << bits) - 1 for i in range(4096)], idx.tolist())


@unittest.skipIf(np is None, "needs numpy")
class TestSecondil(unittest.TestCase):
    """The crafted city, the gorge before it and the bridge."""
    @classmethod
    def setUpClass(cls):
        cls.p = build.Piece(L.Land(), (-576, -112, -144, 240), WORLD); cls.p.make(); names = [n[10:].split("[")[0] for n in cls.p.c.names]
        free = np.array([n in OPEN or n in ("lily_pad", "wall_torch", "ladder", "rail") or n.endswith(("_wall_sign", "_wall_banner", "_tulip", "carpet")) for n in names])[cls.p.c.a]
        firm = ~free & ~np.array([n.endswith(("fence", "_wall", "leaves")) or n in ("water", "lava") for n in names])[cls.p.c.a]; cls.stand = np.zeros(free.shape, bool); cls.stand[1:-1] = free[1:-1] & free[2:] & firm[:-2]

    def walk(self, start, shut=()):
        """Everywhere someone gets to on foot, a block up or down at a time: {(x, z)}. `shut`: boxes nobody may enter."""
        ok = self.stand.copy(); x0, z0 = self.p.box[:2]
        for a, b, c, d in shut: ok[:, b - z0:d - z0, a - x0:c - x0] = False
        x, y, z = start; seen = {(y - self.p.c.LOW, z - z0, x - x0)}; self.assertTrue(ok[next(iter(seen))], f"nobody can stand at {start}"); todo = list(seen); _, h, w = ok.shape
        while todo:
            y, z, x = todo.pop()
            for a, b in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
                if not (0 <= a < h and 0 <= b < w): continue
                for q in ((y, a, b), (y + 1, a, b), (y - 1, a, b)):
                    if q not in seen and ok[q]: seen.add(q); todo.append(q)
        return {(x + x0, z + z0) for _, z, x in seen}

    def test_from_the_forest_over_the_bridge_and_through_the_town(self):
        (sx, sz), (bx, bz) = wilds.spots(self.p.land); X, Z = D.MID; been = self.walk((sx, 91, sz)); inside = lambda x, z: D.WALL - 5 > float(D.out(x - X, z - Z))
        for what, x, z in (("the bridge", bx, bz), ("the east gate", X + D.WALL, Z), ("the inn", X + 61, Z), ("the market square", X + 38, Z - 32), ("the back alley", X + 65, Z + 27), ("the plaza", X + 44, Z), ("the castle's gate", X + 26, Z), ("the west gate", X - D.WALL, Z), ("the marsh road", X - 120, Z), ("the north street", X, Z - 80), ("the south street", X, Z + 80)): self.assertTrue(any((x + a, z + b) in been for a in (-1, 0, 1) for b in (-1, 0, 1)), f"no way to {what}")
        x, y, z, _ = self.p.marks["magic_out"]; self.assertIn((x, z - 2), been); self.assertEqual(self.p.c.get(x, y, z + 1), "mud_bricks", "no wall behind the magic door")
        for u, v, way, *_, key in D.plots(): a, b = {"s": (0, 2), "n": (0, -2), "e": (2, 0), "w": (-2, 0)}[way]; self.assertIn((X + u + a, Z + v + b), been, f"no way to the door of {key}")
        self.assertFalse(any(max(abs(x - X), abs(z - Z)) < 19 for x, z in been), "the castle is open")
        there = self.walk((sx, 91, sz), [(bx - 2, bz - 3, bx + 2, bz + 4)]); self.assertFalse(any(np.hypot(x - X, z - Z) < D.WALL + 12 for x, z in there), "a way over the gorge beside the bridge")
        gates = [(X + s * D.WALL - 3, Z - 4, X + s * D.WALL + 4, Z + 5) for s in (-1, 1)]; self.assertTrue(all(float(D.out(x - X, z - Z)) < D.WALL + 7 for x, z in self.walk((X + 80, D.BASE + 1, Z), gates)), "a hole in the wall")

    def test_houses_have_room(self):
        P = D.plots(); lots = [F.footprint(u, v, way, w, d, 0) for u, v, way, w, d, *_ in P]; self.assertGreater(len(P), 60)
        for i, (a, q) in enumerate(zip(lots, P)):
            for b in lots[:i]: self.assertTrue(apart(a, b), f"{q[-1]} stands in another house")
            far = [float(D.deep(x, z)) for x in (a[0], a[2]) for z in (a[1], a[3])]; self.assertEqual(len({int(D.level(f)) for f in far}), 1, f"{q[-1]} hangs over a terrace"); self.assertLess(max(far), D.WALL - 2.4, f"{q[-1]} stands in the wall")

    def test_people_stand_on_the_ground(self):
        for who, x, y, z, _ in D.people():
            self.assertTrue((ROOT / "data_pack/data/slf/function/npc/body" / f"{who}.mcfunction").exists(), who)
            for i in (0, 1): self.assertIn(self.p.c.get(x, y + i, z).split("[")[0], OPEN, f"{who} at {x} {y} {z} stands in something")
            self.assertNotIn(self.p.c.get(x, y - 1, z).split("[")[0], ("air", "water"), who)

    def test_no_monsters_appear_in_town(self):
        a = self.p.c.a; names = np.array([n[10:].split("[")[0] for n in self.p.c.names]); inside = D.within(self.p.gx, self.p.gz) > 0; dark = (a[:-1] != 0) & (names[a[:-1]] != "light") & (a[1:] == 0) & inside; self.assertEqual(int(dark.sum()), 0)

    def test_the_snake_has_a_round_of_bare_dirt_to_fight_on(self):
        (sx, sz), _ = wilds.spots(self.p.land); r = wilds.DIRT - 5
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if a * a + b * b <= r * r: self.assertIn(self.p.c.get(sx + a, 90, sz + b).split("[")[0], ("coarse_dirt", "dirt", "rooted_dirt", "packed_mud")); self.assertEqual([self.p.c.get(sx + a, y, sz + b) for y in (91, 92, 93)], ["air"] * 3)
        self.assertEqual(self.p.marks["snake"][:3], (sx, 91, sz)); x, y, z, _ = self.p.marks["gate"]; self.assertGreater(sx - x, wilds.DIRT); self.assertIn((x, z), self.walk((sx, 91, sz)))

    def test_the_game_can_load_a_town_at_once_with_everyone_in_it(self):
        for m, people in ((F, [(who, x, z) for who, x, z, _ in F.PEOPLE]), (D, [(who, x, z) for who, x, _, z, _ in D.people()])):
            x0, z0, x1, z1 = m.BOX; self.assertEqual([q for q in people if not (x0 <= q[1] <= x1 and z0 <= q[2] <= z1)], []); self.assertLessEqual(((x1 >> 4) - (x0 >> 4) + 1) * ((z1 >> 4) - (z0 >> 4) + 1), 256)

    def test_tiles_meet_without_a_seam(self):
        """The world is built in tiles: where two overlap, both have to hold the same."""
        land = L.Land(); n = np.array
        for x, world in ((build.CUTS[-1], WORLD), (-576, WORLD)):          # the second runs through the dry ground before Secondil's marsh gate
            a, b = (build.Piece(land, box, world) for box in ((x - 112, 32, x + 48, 256), (x - 48, 32, x + (112 if x > -300 else 288), 256))); a.make(); b.make()
            A = n(a.c.names, object)[a.c.a[:, 32:-32, 112 - 4:112 + 4]]; B = n(b.c.names, object)[b.c.a[:, 32:-32, 48 - 4:48 + 4]]; self.assertEqual(int((A != B).sum()), 0, x)

    def test_one_can_climb_the_town_wall(self):
        """Up the stairs in a gate tower, through the wall's towers and round the whole town."""
        X, Z = D.MID; gates = [(X + s * D.WALL - 3, Z - 4, X + s * D.WALL + 4, Z + 5) for s in (-1, 1)]; been = self.walk((X + 80, D.BASE + 1, Z), gates)
        for side in (-1, 1): self.assertIn((X + 7, Z + side * (D.WALL - 1)), been, side); self.assertIn((X + side * (D.WALL - 1), Z + 30), been, side)


@unittest.skipIf(np is None, "needs numpy and Pillow")
class Loose:
    """Just enough of a canvas to draw one house on, outside of any land."""
    def __init__(self): self.d = {}; self.ents = {}; self.props = []; self.settle = set()
    def set(self, x, y, z, s, *_): self.d[x, y, z] = s
    def get(self, x, y, z): return self.d.get((x, y, z), "void")
    def fill(self, a, b, c, d, e, g, s, *_): [self.set(x, y, z, s) for x in range(min(a, d), max(a, d) + 1) for y in range(min(b, e), max(b, e) + 1) for z in range(min(c, g), max(c, g) + 1)]


def hole(draw, start):
    """Where one could fly out of a room without opening a door or a window; None if it is closed."""
    c = Loose(); draw(Frame(c, 0, 0, 0)); seen = {start}; todo = [start]
    while todo:
        x, y, z = todo.pop()
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            s = c.get(*q).split("[")[0].replace("minecraft:", "")
            if s == "void": return x, y, z
            if q not in seen and s in ("air", "light", "ladder", "candle", "lantern", "bell", "torch", "wall_torch"): seen.add(q); todo.append(q)


@unittest.skipIf(np is None, "needs numpy")
class Walls(unittest.TestCase):
    def test_no_building_has_a_hole_in_its_walls(self):
        """The chapel's end wall lacked the row under its gable."""
        from world import houses as B, shops, thirdrema as T
        self.assertIsNone(hole(B.chapel, (0, 1, -9)))
        for t, plots in (("firstia", F.HOUSES), ("secondil", D.plots()), ("thirdrema", T.plots())):
            for i, (_, _, _, w, d, n, look, more, *_) in enumerate(plots):
                self.assertIsNone(hole(shops.inn if look == "inn" else lambda f: B.cottage(f, w, d, n, look, seed=i, **more), (more.get("door") or 0, 1, -2)), (t, i, look))
        self.assertIsNone(hole(R.inn, (0, 1, -5)))
        for i, (_, _, _, w, d, floors, kind, roof, rooms, seed) in enumerate(R.plan()[2]):
            if rooms != "inn": self.assertIsNone(hole(lambda f: R.house(f, w, d, floors, kind, roof, rooms, seed), (0, 1, -2)), ("rabituza", i, kind))


@unittest.skipIf(np is None, "needs numpy")
class Places(unittest.TestCase):
    def test_one_can_rest_in_every_town(self):
        """The marks stand on the floor of a room, with a roof over them, and reach the inn's own beds but hardly the street."""
        from world import places
        at = places.inns(); self.assertTrue(all(at.values())); self.assertEqual({t: len(v) for t, v in at.items()}, dict(firstia=2, secondil=2, thirdrema=4, rabituza=2)); land_ = L.Land()
        for t, m in (("firstia", F), ("secondil", D)):
            x0, z0, x1, z1 = m.BOX; p = build.Piece(land_, (x0 // 16 * 16 - 16, z0 // 16 * 16 - 16, x1 // 16 * 16 + 32, z1 // 16 * 16 + 32)); p.make()
            for x, y, z in at[t]: self.assertRegex(p.c.get(x, y - 1, z), "planks|stone|slab|cobble", (t, x, z)); self.assertTrue(any("planks" in p.c.get(x, y + h, z) or "_log" in p.c.get(x, y + h, z) for h in range(2, 6)), (t, x, z))

    def test_the_white_room_is_deep_in_the_rock(self):
        from world import places
        x, y, z = places.START; self.assertLess(y + places.HIGH, 40); self.assertGreater(y, -62); self.assertLess(places.HALF, 16); self.assertGreater(L.TOWN + 1 - y, 80 + 8 + 8, "Firstia's banner would show in it")

    def test_lanterns_stand_beside_the_forest_road(self):
        land_ = L.Land(); posts = wilds.lamps(land_); self.assertGreater(len(posts), 14); road = np.array(land_.roads["Forest road"], float)
        a, b = road[:-1], road[1:]; ab = b - a; ab[(ab == 0).all(1)] = 1e-9
        for x, z, dx, dz in posts: q = np.array((x, z), float); s = np.clip(((q - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1)[:, None]; d = np.hypot(*(a + s * ab - q).T).min(); self.assertTrue(3.5 < d < 7, (x, z, d)); self.assertEqual(abs(dx) + abs(dz), 1)


class Packing(unittest.TestCase):
    def test_the_whole_pack_goes_into_the_world(self):
        """Players' own things stay out of the zip, but the pack has folders called stats too."""
        import os
        os.environ.setdefault("SLF_MC_SERVER_DIR", "."); from world import pack
        left = [f for f in (ROOT / "data_pack").rglob("*") if f.is_file() and pack.M.OWN.search("datapacks/SLF/" + f.relative_to(ROOT / "data_pack").as_posix())]; self.assertEqual(left, [])
        for n in ("players/data/a.dat", "playerdata/a.dat", "stats/a.json", "advancements/a.json", "session.lock", "level.dat_old", "dimensions/minecraft/overworld/stats/a"): self.assertTrue(pack.M.OWN.search(n), n)
        for n in ("level.dat", "data/minecraft/scoreboard.dat", "dimensions/minecraft/overworld/region/r.0.0.mca"): self.assertFalse(pack.M.OWN.search(n), n)


class SlantingRocks(unittest.TestCase):
    """The great rocks of the Rampant Forest."""
    land = None

    def setUp(self): type(self).land = self.land or L.Land()

    def test_they_keep_clear_of_the_road_and_the_places_in_the_forest(self):
        others = [*wilds.CAMPS, *wilds.LAIRS, wilds.SPRING, *(s[:2] for s in wilds.SIGNS), wilds.spots(self.land)[0]]
        for k, v in K.ROCKS.items():
            q = K.Rock(k, *v); u, w = np.meshgrid(np.linspace(0, q.long, 40), np.linspace(-1, 1, 9)); x, z = q.place(u, w * (q.wide(u) + 3)); F = self.land.fields(x, z)
            self.assertGreater(float(F["road"].min()), 10, k); self.assertLess(float(F["mountain"].max()), 1, k); self.assertGreater(min(float(np.hypot(x - a, z - b).min()) for a, b in others), 25, k)

    def test_the_goblins_have_room_in_their_lairs(self):
        for i, (x, z) in enumerate(wilds.LAIRS):
            p = build.Piece(self.land, (x // 16 * 16 - 48, z // 16 * 16 - 48, x // 16 * 16 + 64, z // 16 * 16 + 64)); p.make(); X, Y, Z, _ = p.marks[f"lair_{i + 1}"]
            for a in range(-2, 3):
                for b in range(-2, 3):
                    self.assertNotIn(p.c.get(X + a, Y - 1, Z + b), ("air",), i)
                    for h in (0, 1): self.assertIn(p.c.get(X + a, Y + h, Z + b).split("[")[0], (*OPEN, "large_fern"), i)

    def test_one_can_climb_them_and_the_cave_looks_out(self):
        for k, v in K.ROCKS.items():
            if not v[-1]: continue
            q = K.Rock(k, *v); x0, z0, x1, z1 = q.box; p = build.Piece(self.land, (int(x0) // 16 * 16 - 48, int(z0) // 16 * 16 - 48, int(x1) // 16 * 16 + 64, int(z1) // 16 * 16 + 64)); p.make(); c = p.c
            free = lambda x, y, z: c.get(x, y, z).split("[")[0] in OPEN + ("fern", "large_fern", "tall_grass", "short_grass", "moss_carpet", "leaf_litter", *K.T_FLOWERS)
            x, y, z, _ = p.marks[k]; goals = {(x, y, z)} | ({p.marks["rock_cave"][:3]} if k == K.CAVE[0] else set()); self.assertGreater(y, 100); a, b = map(round, q.place(-12, 0))
            for r in range(12):                                # the nearest open spot in the trees before its low end
                s = next(((i, int(p.h[p.ix(i, j)[::-1]]) + 1, j) for i in range(a - r, a + r + 1) for j in range(b - r, b + r + 1) if all(free(i, int(p.h[p.ix(i, j)[::-1]]) + 1 + e, j) for e in (0, 1))), None)
                if s: break
            seen, todo = {s}, [s]
            while todo and not goals <= seen:
                i, h, j = todo.pop()
                for d, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    for g in (h + 1, h, h - 1, h - 2):
                        n = (i + d, g, j + e)
                        if n in seen or not c.inside(*n) or not free(*n) or not free(n[0], g + 1, n[2]) or free(n[0], g - 1, n[2]) or (g > h and not free(i, h + 2, j)): continue
                        seen.add(n); todo.append(n)
            self.assertLessEqual(goals, seen, k)


@unittest.skipIf(np is None, "needs numpy")
class Diremarsh(unittest.TestCase):
    """The marsh behind Secondil: the track, the places its quests need, and rock to stand on."""
    FREE = {n.split(":")[1] for n in json.loads((ROOT / "data_pack/data/slf/tags/block/solid_ground.json").read_text())["values"] if n[0] != "#"} | {"stone", "andesite", "tuff"}

    @classmethod
    def setUpClass(cls):
        import concurrent.futures as cf
        with cf.ProcessPoolExecutor(2) as ex: cls.west, cls.east = ex.map(marsh_piece, ((-736, 48, -464, 368), (-544, 112, -272, 368)))

    def walk(self, p, start, shut=None):
        """Everywhere someone on foot gets to: steps of one block up or down, not into `shut`."""
        c = p.c; thin = np.array([n[10:].split("[")[0] in OPEN or n[10:].split("[")[0].endswith(("_slab", "grass", "rail", "bush", "mushroom")) for n in c.names])[c.a]; ok = ~thin[:-2] & thin[1:-1] & thin[2:]; ok = ok & ~shut if shut is not None else ok; _, h, w = ok.shape; x0, z0 = p.box[:2]; x, y, z = start; first = (y - 1 - c.LOW, z - z0, x - x0); self.assertTrue(ok[first], start); seen, todo = {first}, [first]
        while todo:
            y, z, x = todo.pop()
            for a, b in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
                if 0 <= a < h and 0 <= b < w:
                    for q in ((y, a, b), (y + 1, a, b), (y - 1, a, b)):
                        if q not in seen and ok[q]: seen.add(q); todo.append(q)
        return {(x + x0, z + z0) for _, z, x in seen}

    def reaches(self, been, x, z): return any((x + a, z + b) in been for a in range(-2, 3) for b in range(-2, 3))

    def test_the_track_leads_in_and_the_quests_places_can_be_reached(self):
        p = self.east; road = [(round(x), round(z)) for x, z in p.land.roads["Marsh track"] if -540 < x < -480 and z > 116]; been = self.walk(p, p.marks["miner"][:3])
        for x, z in road: self.assertTrue(self.reaches(been, x, z), f"the track breaks off at {x} {z}")
        x, _, z, _ = p.marks["redcaps"]; self.assertTrue(self.reaches(been, x, z)); self.assertIn((M.DIG[0], M.DIG[1] - 20), been, "the adit is shut")

    def test_the_canyon_is_open_only_where_the_track_runs(self):
        p = self.west; x, y, z, _ = p.marks["digger"]; been = self.walk(p, (x, y, z)); road = [(round(a), round(b)) for a, b in p.land.roads["Marsh track"] if -690 < a < -500 and b > 190]
        for a, b in road: self.assertTrue(self.reaches(been, a, b), f"the track breaks off at {a} {b}")
        q = M.canyon(p.gx, p.gz); shut = self.walk(p, (x, y, z), (q > M.FLOOR + 3) & (p.F["road"] < 14)); self.assertLess(max(float(M.canyon(a, b)) for a, b in shut), M.FLOOR + 16, "a way out over the cliffs")

    def test_mud_to_wade_in_and_rock_to_stand_on(self):
        p = self.west; x, _, z, _ = p.marks["digger"]; r = 70; names = [p.c.names[p.c.a[L.WATER - p.c.LOW, b - p.box[1], a - p.box[0]]][10:].split("[")[0] for a in range(x - r, x + r) for b in range(z - r, z + r) if M.canyon(a, b) < M.FLOOR - 5]
        mud = sum(n in ("mud", "soul_soil") for n in names) / len(names); self.assertGreater(mud, 0.75); self.assertGreater(sum(n in self.FREE for n in names), 60, "nothing in the canyon frees anyone from the mud")

    def test_veins_lie_in_rock_with_air_over_them(self):
        for p in (self.west, self.east):
            self.assertGreater(len(p.veins), 8)
            for kind, x, y, z in p.veins: self.assertIn(kind, ("gray", "silver", "fossil")); self.assertIn(p.c.get(x, y, z).split("[")[0], self.FREE); self.assertIn(p.c.get(x, y + 1, z).split("[")[0], OPEN); self.assertGreater(y, L.WATER)

    def test_tiles_meet_without_a_seam(self):
        x = build.CUTS[0]; n = np.array; a, b = (marsh_piece(box) for box in ((x - 112, 160, x + 48, 320), (x - 48, 160, x + 112, 320)))
        A = n(a.c.names, object)[a.c.a[:, 32:-32, 112 - 4:112 + 4]]; B = n(b.c.names, object)[b.c.a[:, 32:-32, 48 - 4:48 + 4]]; self.assertEqual(int((A != B).sum()), 0)


def marsh_piece(box): p = build.Piece(L.Land(), box, WORLD); p.make(); return p



def cavern(z0, z1):
    """A strip of the Prismatic Forest Grotto, cut into solid rock (for a worker of its own)."""
    from types import SimpleNamespace
    from world import grotto as G
    from world.canvas import Canvas
    box = (-1584, z0 - 32, -784, z1 + 32); c = type("Low", (Canvas,), {"TALL": 96})(box); c.a[:] = c.id("stone"); gx, gz = np.meshgrid(np.arange(box[0], box[2]), np.arange(box[1], box[3]))
    near = lambda x, z, by: box[0] - by <= x < box[2] + by and box[1] - by <= z < box[3] + by; p = SimpleNamespace(c=c, box=box, core=(box[0], z0, box[2], z1), gx=gx, gz=gz, F={}, displays=[], marks={}, near=near, holds=lambda x, z: near(x, z, 0)); G.build(p)
    kind = np.array([0 if n.split("[")[0][10:] in G.SOFT or "wall_sign" in n or "glow_lichen" in n else 1 if "water" in n and "waterlogged" not in n or "sea_pickle" in n or "lily_pad" in n else 2 for n in c.names], np.uint8); return kind[c.a[:, 32:-32]], p.displays


class Rabituza(unittest.TestCase):
    """The rabbits' town: whoever comes out of the magic door can walk to every house, the palace, the arena and up the towers."""
    @classmethod
    def setUpClass(cls):
        cls.p = p = build.Piece(L.Land(), (R.BOX[0] - 16, R.BOX[1] - 16, R.BOX[2] + 17, R.BOX[3] + 17), R.AREA); p.make(); names = [n[10:].split("[")[0] for n in p.c.names]
        soft = np.array([n in OPEN or n in ("ladder", "wall_torch") or n.endswith(("_door", "_tulip", "carpet", "_wall_sign", "_wall_banner", "pressure_plate", "candle")) for n in names])[p.c.a]; hold = np.array([n == "ladder" for n in names])[p.c.a]
        firm = ~soft & ~np.array([n.endswith(("fence", "_wall")) or n in ("water", "lava") for n in names])[p.c.a]; cls.stand = np.zeros(soft.shape, bool); cls.stand[1:-1] = soft[1:-1] & soft[2:] & (firm[:-2] | hold[1:-1]); cls.stand[1:-1] |= hold[1:-1] & soft[2:]
        _, w, _ = p.c.a.shape; layer = p.c.a.shape[2] * w; row = p.c.a.shape[2]; steps = np.array([h * layer + k for h in (-3, -2, -1, 0, 1) for k in (1, -1, row, -row)] + [layer, -layer]); x, y, z = R.DOOR_IN; flat = cls.stand.ravel(); cls.seen = np.zeros(flat.size, bool)
        at = np.array([(y - p.c.LOW) * layer + (R.MID[1] + z - p.c.z0) * row + R.MID[0] + x - p.c.x0]); cls.starts = bool(flat[at[0]]); cls.seen[at] = True
        while at.size: q = np.unique((at[:, None] + steps).ravel()); q = q[(q >= 0) & (q < flat.size)]; at = q[flat[q] & ~cls.seen[q]]; cls.seen[at] = True
        cls.seen = cls.seen.reshape(cls.stand.shape)

    def been(self, u, v, low=R.G + 1, high=None, r=0): a, b = R.MID[1] + v - self.p.c.z0, R.MID[0] + u - self.p.c.x0; return bool(self.seen[low - self.p.c.LOW:(high or low) + 1 - self.p.c.LOW, a - r:a + r + 1, b - r:b + r + 1].any())

    def test_one_can_walk_everywhere(self):
        self.assertTrue(self.starts, "the magic door ends in a wall"); _, _, houses = R.plan(); self.assertGreater(len(houses), 170); self.assertEqual(sum(h[8] == "inn" for h in houses), 1)
        for u, v, way, w, d, floors, kind, roof, rooms, _ in houses:
            if rooms == "inn": continue
            a, b = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "w": (-1, 0)}[way]; self.assertTrue(self.been(u + a, v + b), f"no way to the house at {u} {v}"); self.assertTrue(self.been(u - 2 * a, v - 2 * b), f"no way into the {rooms} at {u} {v}")
        for what, u, v in (("the outer gate", 0, 181), ("the inner gate", 0, -22), ("Peatz", R.PEATZ[0], R.PEATZ[1] - 2), ("the arena's floor", *R.ARENA), ("the passage to it", R.ARENA[0] + 60, R.ARENA[1]), ("the pumpkin house", R.PUMPKIN[0], R.PUMPKIN[1] + 1)): self.assertTrue(self.been(u, v), what)
        self.assertTrue(self.been(R.ARENA[0], R.ARENA[1] + 55, R.G + 8, R.G + 18, 2), "the stands")
        for u, v, look, k in R.TOWERS: self.assertTrue(self.been(u, v + (2 if k > 0.9 else 1)), f"into the tower at {u} {v}"); self.assertTrue(k < 0.9 or self.been(u, v, R.G + 18, R.G + 26, 2), f"up the tower at {u} {v}")

    def test_the_palace_can_be_reached(self):
        import gen_palace as Q
        y = R.G + R.HILL + 1; self.assertTrue(self.been(R.TREE[0] - Q.KEEP[0], R.TREE[1] - Q.KEEP[1] - 2, y + 48, y + 50, 1), "Vysache's hall")

    def test_the_closed_gates_stay_closed(self):
        for a, b in ((0, -32), (0, 32), (-32, 0)): self.assertFalse(self.been(R.ARENA[0] + a, R.ARENA[1] + b), "behind a portcullis")

    def test_people_stand_on_the_ground(self):
        self.assertGreater(len(self.p.people), 55)
        for who, x, y, z, _ in self.p.people:
            self.assertTrue((ROOT / "data_pack/data/slf/function/npc/body" / f"{who}.mcfunction").exists(), who); self.assertTrue(self.stand[y - self.p.c.LOW, z - self.p.c.z0, x - self.p.c.x0], f"{who} at {x} {y} {z}")

    def test_its_models_are_there(self):
        import re
        for q in self.p.displays:
            for m in re.findall(r'item_model":"slf:(town/[a-z0-9_]+)"', q[3]): self.assertTrue((ROOT / f"resource_pack/assets/slf/items/{m}.json").exists(), m)

    def test_it_lies_by_itself(self):
        """In a piece of its own, away from the others; and all of it is the rabbits' land, where no monsters appear."""
        import gen_world
        B = build.whole(gen_world.AREA); self.assertEqual(B[-1], R.AREA); self.assertTrue(all(apart(R.AREA, b) for b in B[:-1])); self.assertEqual([b for b in build.tiles(B) if not apart(b, R.BOX)], [R.AREA]); self.assertTrue((self.p.F["biome"] == L.RABITUZA).all())
        self.assertFalse(json.loads((ROOT / "data_pack/data/slf/worldgen/biome/rabituza.json").read_text())["spawners"].get("monster"))


class Grotto(unittest.TestCase):
    """The Prismatic Forest Grotto: one can walk from Thirdrema's gate to the far end and into every hall, and nowhere else."""
    @classmethod
    def setUpClass(cls):
        import concurrent.futures as cf
        from world import grotto as G
        cuts = (-1312, -976, -656, -336, -32)
        with cf.ProcessPoolExecutor(3) as ex: parts = list(ex.map(cavern, cuts, cuts[1:]))
        cls.G, cls.A, cls.displays = G, np.concatenate([q[0] for q in parts], axis=1), [d for q in parts for d in q[1]]; cls.x0, cls.z0 = -1584, cuts[0]; soft, hard = cls.A == 0, cls.A == 2
        cls.stand = np.zeros(cls.A.shape, bool); cls.stand[1:-1] = soft[1:-1] & soft[2:] & hard[:-2]; w = cls.A.shape[2]; layer = w * cls.A.shape[1]; at = (95 - 48) * layer + (G.MOUTH[1] - 1 - cls.z0) * w + G.MOUTH[0] - cls.x0; cls.starts = bool(cls.stand.ravel()[at]); cls.seen = cls.walk(np.zeros(cls.A.size, bool), at)

    @classmethod
    def walk(cls, seen, at):
        flat = cls.stand.ravel(); w = cls.A.shape[2]; layer = w * cls.A.shape[1]; at = np.array([at]); seen[at] = True; steps = np.array([h * layer + k for h in (-3, -2, -1, 0, 1) for k in (1, -1, w, -w)])
        while at.size: q = np.unique((at[:, None] + steps).ravel()); q = q[(q >= 0) & (q < flat.size)]; at = q[flat[q] & ~seen[q]]; seen[at] = True
        return seen.reshape(cls.A.shape)

    def near(self, x, z, r): return self.seen[:, z - r - self.z0:z + r + 1 - self.z0, x - r - self.x0:x + r + 1 - self.x0].any()

    def test_the_whole_way_can_be_walked(self):
        self.assertTrue(self.starts, "the tunnel is blocked")
        for name, (x, z, rx, *_) in self.G.HALLS.items(): self.assertTrue(self.near(x, z, min(26, int(rx * 0.7))), name)
        self.assertTrue(self.near(self.G.END[0], self.G.END[1] - 18, 2), "the far gate")

    def test_nobody_gets_out_or_into_the_garden(self):
        self.assertFalse(self.near(*self.G.GARDEN[:2], 50), "the Hidden Garden is open"); self.assertLess(np.nonzero(self.seen.any(axis=(1, 2)))[0].max() + 48, self.G.TOP + 1)
        self.assertFalse((self.seen[:, :3].any() or self.seen[:, :, :3].any() or self.seen[:, :, -3:].any()), "a way out at the side")

    def test_the_moon_door_leads_into_the_garden(self):
        """Both sides of the glowing wall: the hall reaches it, and from behind it one walks through the passage to the tree."""
        G = self.G; x, z = G.DOOR; self.assertTrue(self.near(x + 2, z, 1), "the wall can't be reached"); self.assertFalse(self.seen[:, z - self.z0, x - 3 - self.x0].any(), "the door is open")
        h = np.nonzero(self.stand[:, z - self.z0, x - 3 - self.x0])[0]; self.assertEqual(len(h), 1, "no passage behind the wall"); q = self.walk(np.zeros(self.A.size, bool), int(np.ravel_multi_index((h[0], z - self.z0, x - 3 - self.x0), self.A.shape)))
        self.assertTrue(np.array_equal(np.nonzero(self.seen[:, z - self.z0, x + 1 - self.x0])[0], h), "the floor is uneven at the door"); gx, gz = G.GARDEN[:2]; self.assertGreater(q[G.FIELD + 1 - 48, gz - 40 - self.z0:gz + 41 - self.z0, gx - 40 - self.x0:gx + 41 - self.x0].sum(), 3500); self.assertLess(q.sum(), 25000)

    def test_it_is_filled(self): self.assertGreater(self.seen.sum(), 100000); self.assertTrue(1000 < len(self.displays) < 4500, len(self.displays))

    def test_it_follows_the_owners_map(self):
        """The road of the owner's map, at half its length: no point of it is far from the way, up to the last hall."""
        m = json.loads((ROOT / "tools/world_map.json").read_text(encoding="utf-8")); road = next(r for r in m["roads"] if (r["from"], r["to"]) == ("Thirdrema", "Fourfolkshire"))["via"]
        for q in road: x, z = self.G.at(*q); self.assertLess(float(self.G.lane(np.array([x]), np.array([z]))[0]), 110, q)


class Thirdrema(unittest.TestCase):
    """The big city: every door can be reached, and what is to be shut is shut."""
    walk, reaches = Diremarsh.walk, Diremarsh.reaches

    @classmethod
    def setUpClass(cls):
        from world import thirdrema as T
        cls.T, cls.p = T, build.Piece(L.Land(), (-1248, -320, -656, 512), WORLD); cls.p.make(); g = np.array(cls.p.gx), np.array(cls.p.gz); cls.X, cls.Z = np.broadcast_arrays(*g); cls.u, cls.v = T.local(cls.X, cls.Z); cls.deep = T.depth(cls.u, cls.v)
        from world.grotto import GATE as N; assert T.at(*T.GATES["grotto"][:2]) == N; cls.gate = (np.abs(cls.X - T.GX) < 4) & (np.abs(cls.Z - T.GZ) < 6) | (np.abs(cls.X - N[0]) < 7) & (np.abs(cls.Z - N[1]) < 5)          # the great gate, and the one to the Grotto
        cls.out, cls.inside = (T.GX + 25, int(cls.p.h[cls.p.ix(T.GX + 25, T.GZ)[::-1]]) + 1, T.GZ), (T.GX - 15, T.LEVELS[0] + 1, T.GZ)

    def at(self, been): q = np.array(sorted(been)); return self.T.local(q[:, 0], q[:, 1])

    def test_the_marsh_road_leads_to_every_door_and_exit_but_not_into_the_castle(self):
        T = self.T; been = self.walk(self.p, self.out); P = T.plots(); self.assertGreater(len(P), 200)
        for q in P: k = {"e": (-2, 0), "w": (2, 0), "s": (0, 2), "n": (0, -2)}[q[2]]; self.assertTrue(self.reaches(been, *map(round, T.at(q[0] + k[0], q[1] + k[1]))), q)
        for name, (u, v, way, _) in T.GATES.items(): x, z = T.at(u, v); a, b = {"s": (0, 6), "n": (0, -6), "e": (6, 0)}[way]; self.assertTrue(self.reaches(been, x + a, z + b), name)
        u, v = self.at(been); self.assertFalse(((T.look_up("hill", u, v) > 0) & (u > T.STAIR[0] + 9)).any(), "the castle is open")

    def test_every_exit_is_on_the_side_its_road_leaves_by(self):
        """After the owner's map: whoever comes to a gate walks on the way the road to the next town goes."""
        m = json.loads((ROOT / "tools/world_map.json").read_text(encoding="utf-8")); x, y = m["towns"]["Thirdrema"]["at"]
        for gate, town in (("grotto", "Fourfolkshire"), ("lake", "Fivelle"), ("iron", "Sixenveldt")):
            a, b = next(r for r in m["roads"] if (r["from"], r["to"]) == ("Thirdrema", town))["via"][0]; dx, dy = a - x, b - y
            way = ("w" if dx < 0 else "e") if abs(dx) > abs(dy) else ("n" if dy < 0 else "s"); self.assertEqual(self.T.GATES[gate][2], {"n": "s", "s": "n", "w": "e", "e": "w"}[way], gate)

    def test_the_great_gate_is_the_only_way_in(self):
        self.assertFalse((self.T.depth(*self.at(self.walk(self.p, self.out, self.gate))) > 3).any(), "a way in beside the gate")
        parapet = np.array([n.split("[")[0].endswith("_wall") for n in self.p.c.names])[self.p.c.a][:-2]           # a block and a half high: nobody jumps onto it from the walk behind it
        self.assertFalse((self.T.depth(*self.at(self.walk(self.p, self.inside, self.gate | parapet))) < -8).any(), "a way out over the wall")

    def test_the_upper_tier_has_one_gate(self):
        T = self.T; x, z = T.at(*T.UPPER); shut = self.gate | (np.abs(self.X - x) < 5) & (np.abs(self.Z - z) < 6); u, v = self.at(self.walk(self.p, self.inside, shut)); self.assertFalse((T.look_up("up", u, v) > 4).any(), "a way round the gate")

    def test_people_stand_on_the_ground(self):
        for who, x, y, z, _ in self.T.people():
            c = [self.p.c.get(x, y + i, z).split("[")[0].replace("minecraft:", "") for i in (-1, 0, 1)]; self.assertNotIn(c[0], OPEN, who); self.assertIn(c[1], OPEN, who); self.assertIn(c[2], OPEN, who)

    def test_it_lies_in_one_tile_and_on_whole_chunks(self):
        B = self.T.BOX; self.assertTrue(all(v % 16 == 0 for v in (self.T.HOMES[0], self.T.HOMES[1], self.T.HOMES[2] + 1, self.T.HOMES[3] + 1)), self.T.HOMES)
        self.assertFalse([c for c in build.CUTS if B[0] < c < B[2]]); a = self.p.c.a; self.assertTrue((np.array([n.endswith("air") for n in self.p.c.names])[a[-1]]).all(), "something is cut off at the top")


class WholeContinent(unittest.TestCase):
    """The preview of the continent (tools/world/whole.py)."""
    def test_every_town_stands_on_land_and_every_area_has_a_ground(self):
        from world import whole
        w = whole.Whole(); self.assertEqual(set(whole.WAY), set(w.ways)); self.assertLessEqual(set(whole.WAY.values()), set(whole.NAMES)); self.assertEqual(((w.x1 - w.x0) % 128, w.x0 % 128), (0, 0))
        for name in ("Firstia", "Nineshill", "Fifticia"):
            i, k = (int(v) for v in w.dot(w.towns[name][:2])); H, G = w.rows(k - 1, k + 2)
            self.assertGreater(H[1, i] / whole.PER, 63, name); self.assertIn(whole.NAMES[G[1, i]], ("town", "road"), name)

    def test_land_that_is_known_takes_the_place_of_the_proposal(self):
        import tempfile
        from pathlib import Path
        from PIL import Image
        from world import whole
        w = whole.Whole(); u = (519, 602); x, z = ((u[k] - whole.TRACED_AT[k]) * 2 for k in (0, 1)); t = np.zeros((3584, 4992), np.uint8); t[z - 300:z + 300, x - 300:x + 300] = whole.TRACED["mountains"]; t[z - 40:z + 40, x - 40:x + 40] = whole.TRACED["water"]; t[z - 300:z - 150, x - 300:x + 300] = whole.TRACED["sea"]
        spot = lambda dz: tuple(int(v) for v in w.dot(w.q((u[0], u[1] + dz))))
        with tempfile.TemporaryDirectory() as d: f = Path(d) / "traced.png"; Image.fromarray(t).save(f); q = whole.Whole(f); y = [q.rows(k, k + 2)[0][0, i] / whole.PER for i, k in map(spot, (0, 70, -110))]
        self.assertLess(y[0], 62); self.assertGreater(y[1], 110); self.assertLess(y[2], 62)

    def test_it_has_the_owners_size_and_the_very_shape_of_the_map(self):
        import json
        from world import whole
        w = whole.Whole(); m = json.loads(L.MAP.read_text(encoding="utf-8")); A = np.array([p for o in (m["coast"], *m["outer_lands"].values()) for p in o], float); B = np.array([w.dot(p) for o in (w.coast, *w.outer) for p in o]) * whole.STEP; a, b = np.ptp(B, axis=0)
        self.assertTrue(5700 < a < 6300 and 3800 < b < 4300, (a, b)); np.testing.assert_allclose(np.ptp(A, axis=0) * whole.UNIT, (a, b)); np.testing.assert_allclose(B - B[0], (A - A[0]) * whole.UNIT, atol=1e-6)

if __name__ == "__main__": unittest.main()
