"""The people (tools/gen_npcs.py): everything their bodies point to exists, and none of them is too heavy for a crowd."""
import json, re, unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
A, FN = ROOT / "resource_pack" / "assets" / "slf", ROOT / "data_pack" / "data" / "slf" / "function"
BODIES = {p.stem: p.read_text(encoding="utf-8") for p in (FN / "npc" / "body").glob("*.mcfunction")}


class TestPeople(unittest.TestCase):
    def test_every_part_exists(self):
        self.assertTrue(BODIES)
        for who, text in BODIES.items():
            for t in re.findall(r'texture:"slf:([^"]+)"', text):
                with Image.open(A / "textures" / f"{t}.png") as img: self.assertEqual(img.size, (128, 128), t)
            for m in re.findall(r'item_model":"slf:([^"]+)"', text): self.assertTrue((A / "items" / f"{m}.json").exists(), (who, m))
            for e in re.findall(r'asset_id:"slf:([^"]+)"', text):
                layer = json.loads((A / "equipment" / f"{e}.json").read_text())["layers"]["humanoid"][0]["texture"].split(":")[1]
                self.assertTrue((A / "textures" / "entity" / "equipment" / "humanoid" / f"{layer}.png").exists(), e)

    def test_everyone_can_be_placed_and_answers(self):
        talk = (FN / "npc" / "talk_nearest.mcfunction").read_text() + (FN / "npc" / "folk.mcfunction").read_text()
        for who in BODIES:
            if who == "daughter": self.assertIn("function slf:npc/body/daughter\n", (FN / "quest" / "herd" / "camp.mcfunction").read_text())
            else: self.assertIn(f"slf:npc/body/{who}\n", (FN / "npc" / "place" / f"{who}.mcfunction").read_text())
            self.assertIn(f"run function slf:npc/{who}\n", talk); self.assertTrue((FN / "npc" / f"{who}.mcfunction").exists(), who)

    def test_a_body_never_calls_upkeep(self):
        """upkeep makes new bodies out of old villagers: the other way round it would never end, and the server would freeze."""
        for who, text in BODIES.items(): self.assertNotIn("function slf:npc/upkeep", text, who)

    def test_rabbits_have_all_their_parts(self):
        folk = {w: re.findall(r"slf\.look\.(\w+)", t) for w, t in BODIES.items() if "slf.npc_rabbit" in t}; self.assertEqual(set(folk), {"emul", "vysache", "bilac", "rabbit"})
        parts = (FN / "npc" / "rabbit" / "parts.mcfunction").read_text()
        for look in {l for v in folk.values() for l in v}:
            self.assertIn(f"run function slf:npc/rabbit/parts/{look}\n", parts); self.assertIn(f'"slf:npc/{look}_head"', (FN / "npc" / "rabbit" / "parts" / f"{look}.mcfunction").read_text())
            faces = sum(len(e["faces"]) for p in (A / "models" / "item" / "npc").glob(f"{look}_*.json") for e in json.loads(p.read_text())["elements"]); self.assertLessEqual(faces, {"vysache": 850, "emul": 550, "bilac": 640}.get(look, 350), look)

    def test_heads_are_light(self):
        for p in (A / "models" / "item" / "npc").glob("*_head.json"): self.assertLessEqual(sum(len(e["faces"]) for e in json.loads(p.read_text())["elements"]), 300, p.name)


if __name__ == "__main__":
    unittest.main()
