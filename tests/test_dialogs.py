"""
Static checks for the quest-giver dialogs (tools/gen_dialogs.py + tools/dialogs.json). No Minecraft needed.

A single malformed dialog stops the server from starting, so these check every dialog's shape, that every button
leads to a quest the pack handles, and that the generated files are up to date. tests/live opens each one for a
real player.

Run: python -m unittest tests/test_dialogs.py
"""
import json, re, sys, unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_dialogs  # noqa: E402

FN = ROOT / "data_pack" / "data" / "slf" / "function"
DIALOGS = ROOT / "data_pack" / "data" / "slf" / "dialog" / "quest"
TYPES = {"minecraft:notice", "minecraft:confirmation", "minecraft:multi_action", "minecraft:dialog_list"}
BODIES = {"minecraft:plain_message", "minecraft:item"}


class TestGenerated(unittest.TestCase):
    def test_up_to_date(self):
        files = gen_dialogs.files(gen_dialogs.load())
        stale = sorted(str(p.relative_to(ROOT)) for p, data in files.items() if not p.exists() or p.read_bytes() != data)
        self.assertEqual(stale, [], "dialogs are out of date: run python tools/gen_dialogs.py")
        extra = sorted(str(p.relative_to(ROOT)) for d in gen_dialogs.OWNED_DIRS for p in d.rglob("*")
                       if p.is_file() and p not in files)
        self.assertEqual(extra, [], "leftover dialog files: run python tools/gen_dialogs.py")


class TestDialogs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = gen_dialogs.load()
        cls.accept = (FN / "quest" / "accept.mcfunction").read_text(encoding="utf-8")

    def dialogs(self):
        for f in sorted(DIALOGS.glob("*.json")):
            yield f.stem, json.loads(f.read_text(encoding="utf-8"))

    def test_every_dialog_has_a_valid_shape(self):
        for name, d in self.dialogs():
            with self.subTest(name):
                self.assertIn(d["type"], TYPES)
                self.assertIn("title", d)
                self.assertIs(d.get("pause"), False, "dialogs must not pause a singleplayer world")
                for b in d["body"]:
                    self.assertIn(b["type"], BODIES)
                    self.assertTrue(1 <= b.get("width", 200) <= 1024)
                self.assertTrue(d["actions"], "multi_action needs at least one button")
                for a in d["actions"] + [d["exit_action"]]:
                    self.assertIn("label", a)
                    self.assertTrue(1 <= a.get("width", 150) <= 1024)
                self.assertIn(d.get("after_action", "close"), ("close", "none", "wait_for_response"))

    def test_every_button_is_a_quest_trigger_the_pack_handles(self):
        for name, d in self.dialogs():
            for a in d["actions"]:
                cmd = a["action"]["command"]
                m = re.fullmatch(r"trigger slf\.quest set (\d+)", cmd)
                self.assertTrue(m, f"{name}: a button may only run the quest trigger (players have no op): {cmd}")
                self.assertIn(f"#q slf.tmp matches {m.group(1)} ", self.accept, f"{name}: quest/accept ignores {cmd}")

    def test_every_offer_is_used_and_every_use_exists(self):
        used = set()
        for f in FN.rglob("*.mcfunction"):
            used |= set(re.findall(r"function slf:dialog/offer/([a-z0-9_]+)", f.read_text(encoding="utf-8")))
        self.assertEqual(sorted(used - set(self.cfg["offers"])), [], "calls to offers that don't exist")
        self.assertEqual(sorted(set(self.cfg["offers"]) - used), [], "offers nothing opens")

    def test_no_chat_offer_skips_the_dialog(self):
        """Quest buttons in chat come only from the generated record next to the dialog."""
        bad = [f"{f.relative_to(ROOT)}: {line[:60]}" for f in FN.rglob("*.mcfunction") if gen_dialogs.OFFER_FN not in f.parents
               for line in f.read_text(encoding="utf-8").splitlines()
               if "tellraw" in line and "trigger slf.quest set" in line]
        self.assertEqual(bad, [])

    def test_portrait_font_does_not_leak_into_the_blank_lines(self):
        """In-game check found this: a text list's first entry styles the rest, so it must be an empty string."""
        for name, d in self.dialogs():
            portrait = next(b["contents"] for b in d["body"] if isinstance(b["contents"], list)
                            and any(isinstance(c, dict) and c.get("font") == "slf:portrait" for c in b["contents"]))
            self.assertEqual(portrait[0], "", name)
            self.assertNotIn("font", portrait[2], name)

    def test_panel_behind_the_text(self):
        """The Holo panel glyph (tools/ui/window_art.py) must be the first body line, so it is drawn first."""
        for name, d in self.dialogs():
            self.assertEqual(d["body"][0]["contents"][1].get("font"), "slf:window", name)

    def test_every_npc_has_a_portrait_glyph(self):
        font = json.loads(gen_dialogs.PORTRAIT_FONT.read_text(encoding="utf-8"))
        chars = {p["chars"][0] for p in font["providers"]}
        for npc in self.cfg["npcs"]:
            self.assertIn(gen_dialogs.portrait_chars(self.cfg)[npc], chars)
        for p in font["providers"]:
            self.assertLessEqual(p["ascent"], p["height"])
            path = ROOT / "resource_pack" / "assets" / "slf" / "textures" / p["file"].split(":")[1]
            with Image.open(path) as img:
                self.assertEqual(img.size, (gen_dialogs.SIZE, gen_dialogs.SIZE), p["file"])

    def test_offers_name_known_npcs(self):
        for oid, o in self.cfg["offers"].items():
            self.assertIn(o["npc"], self.cfg["npcs"], oid)
            self.assertTrue(o["buttons"], oid)


if __name__ == "__main__":
    unittest.main()
