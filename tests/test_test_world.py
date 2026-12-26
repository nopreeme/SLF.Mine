"""Static checks for the full test world (tools/gen_test_world.py, tools/make_test_world.py). No Minecraft needed.

Run: python -m unittest tests/test_test_world.py
"""
import io, json, re, sys, unittest, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_blocks, gen_buildings, gen_palace, gen_showcase, gen_test_world as W, make_test_world as M  # noqa: E402

FN = ROOT / "data_pack" / "data" / "slf" / "function"


def ground():
    """{building with its number: (x0, z0, x1, z1)} as it stands in the street."""
    out = {}
    for i, (b, x, z, yaw) in enumerate(W.STREET):
        x0, _, z0, x1, _, z1 = gen_buildings.BUILDINGS[b]().box; at = {0: lambda a, c: (x - a, z + c), 90: lambda a, c: (x - c, z - a), -90: lambda a, c: (x + c, z + a)}[yaw]
        (a, c), (d, e) = at(x0, z0), at(x1, z1); out[f"{b} {i}"] = (min(a, d), min(c, e), max(a, d), max(c, e))
    return out


class TestTestWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.files = W.files(); cls.here = cls.files[W.OUT / "here.mcfunction"]

    def test_up_to_date(self):
        self.assertEqual([p.name for p, t in self.files.items() if not p.exists() or p.read_text(encoding="utf-8") != t], [], "run python tools/gen_test_world.py")
        self.assertEqual([p.name for p in W.OUT.glob("*.mcfunction") if p not in self.files], [])

    def test_everything_is_in_it(self):
        self.assertEqual({b for b, *_ in W.STREET}, set(gen_buildings.BUILDINGS))
        for b in gen_blocks.BLOCKS: self.assertEqual(self.here.count(f"slf:block/set/{b}\n"), 9, b)
        worn = [spec for parts in W.armour().values() for _, spec in parts]; self.assertTrue(all(W.armour().values()), "an empty stand")
        for spec in worn: self.assertIn(f"with {spec}\n", self.here)
        for slots in W.armour().values(): self.assertEqual(len(slots), len({s for s, _ in slots}), "two pieces for one slot")
        self.assertIn("function slf:test/showcase/here\n", self.here); self.assertIn("slf:build/palace/at", self.files[W.OUT / "start.mcfunction"])

    def test_nothing_stands_in_anything_else(self):
        g = ground(); half = gen_showcase.HALF
        for a, p in g.items():
            self.assertGreater(p[1], half, f"{a} stands in the plaza"); self.assertLess(p[3], W.ARMOUR_Z - 2, f"{a} stands among the armour")
            for b, q in g.items():
                if a < b: self.assertFalse(p[0] <= q[2] and q[0] <= p[2] and p[1] <= q[3] and q[1] <= p[3], f"{a} and {b} overlap")
        gen_palace.plan(); self.assertLess(W.PALACE - gen_palace.LO[2] + 1, -half, "the palace's ground reaches the plaza")

    def test_what_it_calls_exists(self):
        for p, t in self.files.items():
            for f in re.findall(r"function slf:([a-z0-9_/]+)", t): self.assertTrue((FN / f"{f}.mcfunction").exists(), f"{p.name}: {f}")

    def test_the_worlds_resource_pack(self):
        z = zipfile.ZipFile(io.BytesIO(M.resources())); names = z.namelist(); self.assertEqual(len(names), len(set(names)))
        self.assertEqual(json.loads(z.read("pack.mcmeta")), json.loads((ROOT / "resource_pack" / "pack.mcmeta").read_text(encoding="utf-8")))
        for d in (ROOT / "resource_pack", M.WEAPONS / "SLF_Weapons_ResourcePack"):
            self.assertEqual([p for p in d.rglob("assets/**/*") if p.is_file() and p.relative_to(d).as_posix() not in names], [])


if __name__ == "__main__": unittest.main()
