"""The shops (tools/shops.json -> tools/gen_shop.py)."""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_shop                                    # noqa: E402
from gen_dialogs import same_picture               # noqa: E402

FN = ROOT / "data_pack/data/slf/function"


class TestShops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads(gen_shop.SPEC.read_text(encoding="utf-8")); cls.files = gen_shop.files(cls.cfg)

    def test_up_to_date(self):
        old = [str(p.relative_to(ROOT)) for p, data in self.files.items() if not (p.exists() and p.read_bytes() == data or same_picture(p, data))]
        extra = [str(p.relative_to(ROOT)) for d in gen_shop.OWNED_DIRS for p in d.rglob("*") if p.is_file() and p not in self.files]
        self.assertEqual(old + extra, [], "run python tools/gen_shop.py")

    def test_every_shop_is_reached(self):
        """Somebody's talk ends in it, and the talk box knows it."""
        notes = json.loads((ROOT / "tools/dialogs.json").read_text(encoding="utf-8"))["notes"]
        for key, shop in self.cfg["shops"].items():
            if "at" in shop: self.assertEqual(shop["tab"] and self.cfg["shops"][shop["at"]]["tab"] and self.cfg["shops"][shop["at"]]["npc"], shop["npc"]); continue      # a tab of another window
            self.assertEqual(notes[f"shop_{key}"], {"run": f"slf:shop/after_talk/{key}"})
            self.assertIn(f"function slf:dialog/note/shop_{key}", (FN / f"npc/{key}.mcfunction").read_text(encoding="utf-8"))

    def test_letters_start_no_higher_than_they_are_tall(self):
        """The game throws a whole font away otherwise."""
        for p, data in self.files.items():
            if p.suffix == ".json":
                for g in json.loads(data)["providers"]:
                    if g["type"] == "bitmap": self.assertLessEqual(g["ascent"], g.get("height", 8), g["file"])

    def test_no_japanese_in_the_packs(self):
        """Everything players read is in English (the owner's choice)."""
        found = []
        for d in ("data_pack", "resource_pack"):
            for p in (ROOT / d).rglob("*"):
                if p.suffix not in (".json", ".mcfunction", ".mcmeta"): continue
                lines = p.read_text(encoding="utf-8").splitlines()
                found += [f"{p.relative_to(ROOT)}:{n}" for n, l in enumerate(lines, 1) if not l.lstrip().startswith("#") and re.search("[\u3040-\u30ff\u4e00-\u9fff]", l)]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
