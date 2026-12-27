"""Checks for the world map (tools/gen_world.py). No Minecraft needed, but numpy and Pillow.

Run: python -m unittest tests/test_world.py
"""
import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
try: import numpy as np
except ImportError: np = None
if np is not None: from world import anvil, build, firstia as F, land as L  # noqa: E402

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


if __name__ == "__main__": unittest.main()
