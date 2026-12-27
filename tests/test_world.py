"""Checks for the world map (tools/gen_world.py). No Minecraft needed, but numpy and Pillow.

Run: python -m unittest tests/test_world.py
"""
import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
try: import numpy as np
except ImportError: np = None
if np is not None: from world import anvil, build, firstia as F, land as L, secondil as D, wilds  # noqa: E402

OPEN = ("air", "light", "short_grass", "tall_grass", "poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium", "fern", "leaf_litter")


def apart(a, b): return a[0] > b[2] or b[0] > a[2] or a[1] > b[3] or b[1] > a[3]


@unittest.skipIf(np is None, "needs numpy")
class TestWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.land = L.Land(); cls.p = build.Piece(cls.land, (-144, -128, 224, 128)); cls.p.make()

    def test_the_plan_hangs_together(self):
        for scale in (4, 8):
            land = L.Land(scale); at = lambda k, f: float(land.fields(np.array([land.places[k][0]]), np.array([land.places[k][1]]))[f][0])
            self.assertLess(at("bridge", "river"), 3, "the bridge is not over the river"); self.assertGreater(at("firstia", "coast"), 100)
            for k in ("firstia", "secondil", "thirdrema"): self.assertLess(at(k, "forest"), 0); self.assertGreater(at(k, "h"), L.WATER + 5)
            for r in land.roads.values(): self.assertTrue(all(land.box[0] <= x <= land.box[2] and land.box[1] <= z <= land.box[3] for x, z in r))

    def test_the_towns_stand_where_the_owner_put_them(self):
        """world_map.json is the owner's map: the first region has to keep to it."""
        towns = json.loads(L.MAP.read_text(encoding="utf-8"))["towns"]; f = towns["Firstia"]["at"]
        for k in ("firstia", "secondil", "thirdrema"): self.assertEqual(self.land.plan["places"][k]["at"], [a - b for a, b in zip(towns[k.capitalize()]["at"], f)], k)

    def test_the_roads_leave_through_the_gates(self):
        for name, g in zip(("Forest road", "East road"), F.GATES): r = self.land.roads[name]; self.assertLess(abs(np.interp(abs(g), [abs(x) for x, _ in r], [z for _, z in r])), 2.5, name)

    def test_pieces_fit_together(self):
        x, z = np.meshgrid(np.arange(-420, -380), np.arange(0, 30)); a = self.land.fields(x, z)["h"]; b = self.land.fields(x[:, 20:], z[:, 20:])["h"]; self.assertTrue((a[:, 20:] == b).all())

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

    def test_people_stand_on_the_ground(self):
        for who, x, z, _ in F.PEOPLE:
            y = int(self.p.h[self.p.ix(x, z)[::-1]]) + 1; self.assertTrue((ROOT / "data_pack/data/slf/function/npc/body" / f"{who}.mcfunction").exists(), who)
            for i in (0, 1): self.assertIn(self.p.c.get(x, y + i, z).split("[")[0], OPEN, f"{who} at {x} {z} stands in something")
            self.assertNotIn(self.p.c.get(x, y - 1, z).split("[")[0], ("air", "water"), who)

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
        cls.p = build.Piece(L.Land(), (-1408, -16, -912, 288), (-1552, -416, 704, 608)); cls.p.make(); names = [n[10:].split("[")[0] for n in cls.p.c.names]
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
        for what, x, z in (("the bridge", bx, bz), ("the east gate", X + D.WALL, Z), ("the plaza", X + 54, Z), ("the castle's gate", X + 26, Z), ("the west gate", X - D.WALL, Z), ("the marsh road", X - 120, Z), ("the north street", X, Z - 80), ("the south street", X, Z + 80)): self.assertTrue(any((x + a, z + b) in been for a in (-1, 0, 1) for b in (-1, 0, 1)), f"no way to {what}")
        for u, v, way, *_, key in D.plots(): a, b = {"s": (0, 2), "n": (0, -2), "e": (2, 0), "w": (-2, 0)}[way]; self.assertIn((X + u + a, Z + v + b), been, f"no way to the door of {key}")
        self.assertFalse(any(max(abs(x - X), abs(z - Z)) < 19 for x, z in been), "the castle is open")
        there = self.walk((sx, 91, sz), [(bx - 2, bz - 3, bx + 2, bz + 4)]); self.assertFalse(any(x < bx - 25 for x, _ in there), "a way over the gorge beside the bridge")
        gates = [(X + s * D.WALL - 3, Z - 4, X + s * D.WALL + 4, Z + 5) for s in (-1, 1)]; self.assertTrue(all(float(D.out(x - X, z - Z)) < D.WALL + 7 for x, z in self.walk((X + 80, D.BASE + 1, Z), gates)), "a hole in the wall")

    def test_houses_have_room(self):
        P = D.plots(); lots = [F.footprint(u, v, way, w, d, 0) for u, v, way, w, d, *_ in P]; self.assertGreater(len(P), 60)
        for i, (a, q) in enumerate(zip(lots, P)):
            for b in lots[:i]: self.assertTrue(apart(a, b), f"{q[-1]} stands in another house")
            far = [float(D.out(x, z)) for x in (a[0], a[2]) for z in (a[1], a[3])]; self.assertEqual(len({int(D.level(f)) for f in far}), 1, f"{q[-1]} hangs over a terrace"); self.assertLess(max(far), D.WALL - 2.4, f"{q[-1]} stands in the wall")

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
        x = build.CUTS[-1]; land = L.Land(); world = (-1552, -416, 704, 608); a, b = (build.Piece(land, box, world) for box in ((x - 112, 96, x + 48, 256), (x - 48, 96, x + 112, 256))); a.make(); b.make(); n = np.array
        A = n(a.c.names, object)[a.c.a[:, 32:-32, 112 - 4:112 + 4]]; B = n(b.c.names, object)[b.c.a[:, 32:-32, 48 - 4:48 + 4]]; self.assertEqual(int((A != B).sum()), 0)


if __name__ == "__main__": unittest.main()
