"""
Static checks for the showcase plaza (tools/gen_showcase.py). No Minecraft needed.

The showcase is built from the pack itself, so these check that the generated functions are up to date (every give
command, NPC, monster and boss is in it), that everything it calls exists, and that it fits on the plaza.

Run: python -m unittest tests/test_showcase.py
"""
import re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_showcase as gs  # noqa: E402

FN = ROOT / "data_pack" / "data" / "slf" / "function"


def _function_exists(ref: str) -> bool:
    path = ref.split(":", 1)[1] + ".mcfunction"
    return (FN / path).exists()


class TestGenerated(unittest.TestCase):
    def test_up_to_date(self):
        files = gs.files()
        stale = sorted(str(p.relative_to(ROOT)) for p, data in files.items() if not p.exists() or p.read_bytes() != data)
        self.assertEqual(stale, [], "the showcase is out of date: run python tools/gen_showcase.py")
        extra = sorted(str(p.relative_to(ROOT)) for p in gs.OUT.glob("*.mcfunction") if p not in files)
        self.assertEqual(extra, [], "leftover showcase files: run python tools/gen_showcase.py")


class TestContents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = gs.files()
        cls.text = "\n".join(data.decode("utf-8") for data in cls.files.values())

    def test_every_give_command_is_shown(self):
        gives = sorted((FN / "give").glob("*.mcfunction"))
        specs = [gs.give_spec(line) for p in gives for line in p.read_text(encoding="utf-8").splitlines()
                 if line.startswith("give ")]
        self.assertTrue(specs and all(specs), "a give command could not be read")
        shown = [spec for _, spec in gs.items()]
        self.assertEqual(sorted(shown), sorted(set(specs)))
        for spec in shown:
            self.assertIn(f"contents with {spec}\n", self.text)

    def test_every_armour_set_has_a_stand(self):
        sets = gs.armour(); self.assertTrue(all(sets.values()), "a stand with nothing on"); text = (gs.OUT / "armour.mcfunction").read_text(encoding="utf-8")
        self.assertEqual(text.count("summon minecraft:armor_stand"), len(sets))
        for spec in (s for parts in sets.values() for _, s in parts): self.assertIn(f"with {spec}\n", text)

    def test_every_npc_is_placed(self):
        places = sorted(p.stem for p in (FN / "npc" / "place").glob("*.mcfunction"))
        self.assertTrue(places)
        for n in places:
            self.assertIn(f"function slf:npc/place/{n}\n", self.text)

    def test_every_monster_and_boss(self):
        spawns = sorted(p.parent.name for p in (FN / "mob").glob("*/spawn.mcfunction"))
        self.assertEqual(sorted({fn for _, fn, _ in gs.SLF_MOBS}), spawns, "a monster is missing from SLF_MOBS")
        bosses = sorted(p.stem for p in (FN / "test" / "mob").glob("boss_*.mcfunction"))
        self.assertEqual(sorted(fn for _, fn in gs.BOSSES), bosses, "a boss is missing from BOSSES")

    def test_called_functions_exist(self):
        refs = set(re.findall(r"function (slf:[a-z0-9_/]+)", self.text))
        self.assertTrue(refs)
        missing = sorted(r for r in refs if not _function_exists(r))
        self.assertEqual(missing, [])

    def test_fits_the_plaza(self):
        offsets = re.findall(r"~(-?\d+(?:\.\d+)?) ~-?\d*(?:\.\d+)? ~(-?\d+(?:\.\d+)?)", self.text)
        self.assertTrue(offsets)
        for x, z in offsets:
            self.assertTrue(-gs.HALF <= float(x) <= gs.WING, f"x {x} is off the plaza")
            self.assertLessEqual(abs(float(z)), gs.HALF, f"z {z} is off the plaza")
        self.assertLessEqual(len(gs.items()), gs.ITEM_COLS * len(gs.ITEM_ROWS_Z))

    def test_spots_are_unique(self):
        spots = re.findall(r"setblock ~(-?\d+) ~-1 ~(-?\d+) minecraft:sea_lantern", self.text)
        dupes = sorted({s for s in spots if spots.count(s) > 1})
        self.assertEqual(dupes, [], "two things share a spot")


if __name__ == "__main__":
    unittest.main()
