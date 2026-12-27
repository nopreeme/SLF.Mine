"""
Static checks for the talk box (tools/gen_dialogs.py + tools/dialogs.json). No Minecraft needed.

Every page must fit, sit at the same place and lead to a quest the pack handles; every line must be used; the generated
files must be up to date. tests/live reads the box as a real player and presses the keys.

Run: python -m unittest tests/test_dialogs.py
"""
import json, re, sys, unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_dialogs  # noqa: E402
from ui import talk  # noqa: E402

FN = ROOT / "data_pack" / "data" / "slf" / "function"
ASSETS = ROOT / "resource_pack" / "assets" / "slf"


class TestGenerated(unittest.TestCase):
    def test_up_to_date(self):
        files = gen_dialogs.files(gen_dialogs.load())
        same = lambda p, data: p.exists() and (p.read_bytes() == data or gen_dialogs.same_picture(p, data))
        stale = sorted(str(p.relative_to(ROOT)) for p, data in files.items() if not same(p, data))
        self.assertEqual(stale, [], "the talk box is out of date: run python tools/gen_dialogs.py")
        extra = sorted(str(p.relative_to(ROOT)) for d in gen_dialogs.OWNED_DIRS for p in d.rglob("*") if p.is_file() and p not in files)
        self.assertEqual(extra, [], "leftover files: run python tools/gen_dialogs.py")


class TestTalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = gen_dialogs.load(); cls.book = gen_dialogs.Book(cls.cfg); cls.book.driver()
        cls.accept = (FN / "quest" / "accept.mcfunction").read_text(encoding="utf-8")

    def test_every_answer_is_a_quest_the_pack_handles(self):
        for oid, o in self.cfg["offers"].items():
            self.assertIn(len(o["buttons"]), (1, 2), f"{oid}: jump and sneak are two keys")
            for b in o["buttons"]: self.assertIn(f"#q slf.tmp matches {b['trigger']} ", self.accept, f"{oid}: quest/accept ignores {b['trigger']}")

    def test_everything_is_used_and_exists(self):
        used = set()
        for f in FN.rglob("*.mcfunction"):
            used |= set(re.findall(r"function slf:dialog/(say|offer|done|note)/([a-z0-9_]+)", f.read_text(encoding="utf-8")))
        there = {(kind, i) for kind, name in (("say", "says"), ("offer", "offers"), ("done", "done"), ("note", "notes")) for i in self.cfg[name]}
        self.assertEqual(sorted(used - there), [], "calls to lines that don't exist"); self.assertEqual(sorted(there - used), [], "lines nobody says")

    def test_people_talk_in_the_box_not_in_chat(self):
        names = {n["name"] for n in self.cfg["npcs"].values()}
        bad = [f"{f.relative_to(ROOT)}: {line[:70]}" for d in ("npc", "quest", "wanderer") for f in (FN / d).rglob("*.mcfunction")
               for line in f.read_text(encoding="utf-8").splitlines() if "tellraw" in line and ("trigger slf.quest set" in line or any(f'"[{n}] "' in line for n in names))]
        self.assertEqual(bad, [])

    def test_text_stays_inside_the_box(self):
        for n, s in enumerate(self.book.shown, 1):
            for more in (False, True):
                rows = {}
                for x, y, row in s.page.with_keys(self.book.keys(s, more)).texts: rows.setdefault(y, []).append((x, x + sum(r.width for r in row), "".join(r.text for r in row)))
                for y, parts in rows.items():
                    parts.sort(); self.assertLessEqual(parts[-1][1], talk.BOX[0] - 12, (n, parts))
                    for a, b in zip(parts, parts[1:]): self.assertLess(a[1], b[0], (n, parts))                     # not over each other

    def test_a_quest_card_is_one_page(self):
        for e in self.book.entries:
            if e.kind == "offer": self.assertLessEqual(sum(1 for s in e.pages if any(r.text.strip() == "Reward" for *_, row in s.page.texts for r in row)), 1)
        for o in self.cfg["offers"].values():
            if o["quest"]:
                b = self.book; rows = b.wrap(o["npc"], [talk.Run(o["objective"])]) + b.wrap(o["npc"], [talk.Run("Reward  "), *gen_dialogs.rewards(o["reward"])])
                self.assertLessEqual(len(rows), talk.ROWS, o["quest"])

    def test_every_page_is_centered_the_same_way(self):
        """The game centers the action bar by its width: every page must end up equally wide, or the box jumps sideways."""
        moves = {c: v for p in json.loads((ASSETS / "font" / "talk" / "space.json").read_text())["providers"] for c, v in p["advances"].items()}; widths = set()
        for s in self.book.shown:
            at = 0.0
            for c in self.book.fonts.component(s.page.with_keys(self.book.keys(s, True))):
                font = c.get("font", "").split("/")[-1]
                if font == "space": at += sum(moves[ch] for ch in c["text"])
                elif font == "art": at += (talk.TILE if c["text"] == self.art_first(s.page) else talk.BOX[0] - talk.TILE) + 1
                elif font: at += talk.width(c["text"], font.split("_")[0])
            widths.add(round(at * 4) / 4)
        self.assertLessEqual(max(widths) - min(widths), 0.5, widths)

    def art_first(self, page): return self.book.fonts.picture(page)[0]

    def test_glyphs_fit_the_game(self):
        for p in json.loads((ASSETS / "font" / "talk" / "art.json").read_text())["providers"]:
            self.assertLessEqual(p["ascent"], p["height"])
            with Image.open(ASSETS / "textures" / p["file"].split(":")[1]) as img: self.assertLessEqual(max(img.size), 256, p["file"])

    def test_the_status_line_makes_room(self):
        self.assertIn("execute if score @s slf.talk matches 1.. run return 0", (FN / "player" / "hud.mcfunction").read_text())
        self.assertIn("function slf:talk/tick", (FN / "ui" / "tick.mcfunction").read_text())

    def test_quest_givers_have_portraits_and_the_fonts_their_licenses(self):
        for npc in {x["npc"] for name in ("offers", "done") for x in self.cfg[name].values()} | {"alchemist", "daughter", "emul", "vysache", "bilac"}:
            self.assertEqual(gen_dialogs.portrait(npc).size, talk.PORTRAIT_BOX, npc)
        self.assertIn("SIL OPEN FONT LICENSE", (ROOT / "resource_pack" / "font_licenses.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
