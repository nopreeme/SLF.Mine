"""
Static checks for the fanfare banners (tools/gen_ui.py, "fanfare" and "bosses" in tools/ui_config.json): LEVEL UP,
CLASS CHANGE, the boss-defeated banner and the boss intro card. No Minecraft needed.

Run: python -m unittest tests/test_fanfare.py
"""
import json, re, sys, unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_classes, gen_ui  # noqa: E402

FN = ROOT / "data_pack" / "data" / "slf" / "function"
FONTS = ROOT / "resource_pack" / "assets" / "slf" / "font"
TEX = ROOT / "resource_pack" / "assets" / "slf" / "textures"


def _image(path: str) -> Image.Image:
    with Image.open(TEX / path.split(":")[1]) as img:
        img.load()
        return img


def _font(name: str) -> dict:
    return json.loads((FONTS / f"{name}.json").read_text(encoding="utf-8"))


def _advances(name: str) -> dict[str, int]:
    """Every character's advance in a font, computed the way the game does."""
    adv = {}
    for p in _font(name)["providers"]:
        if p["type"] == "space":
            adv.update(p["advances"])
        elif p["type"] == "bitmap":
            img = _image(p["file"])
            scale = p["height"] / img.height
            bbox = img.getchannel("A").getbbox()
            w = bbox[2] if bbox else 0
            adv[p["chars"][0]] = int(0.5 + w * scale) + 1
    return adv


class TestGlyphs(unittest.TestCase):
    def test_glyphs_fit_the_font_texture(self):
        """The game silently drops a glyph bigger than its 256 x 256 font pages (it shows a box instead)."""
        for name in ("fanfare", "fanfare_old", "fanfare_new"):
            for p in _font(name)["providers"]:
                if p["type"] != "bitmap":
                    continue
                img = _image(p["file"])
                self.assertLessEqual(img.width, 256, p["file"])
                self.assertLessEqual(img.height, 256, p["file"])
                self.assertLessEqual(p["ascent"], p["height"], p["file"])
                self.assertEqual(img.height, 2 * p["height"], f"{p['file']}: drawn at half size")

    def test_back_fonts_undo_the_digits(self):
        for name in ("fanfare_old", "fanfare_new"):
            fwd, back = _advances(name), _advances(f"{name}_back")
            for d in "0123456789":
                self.assertEqual(back[d], -fwd[d], f"{name} {d}")


class TestLevelUp(unittest.TestCase):
    def setUp(self):
        text = (FN / "ui" / "fanfare" / "level_up.mcfunction").read_text(encoding="utf-8")
        self.comp = json.loads(re.search(r"title @s subtitle (\{.*\})", text).group(1))
        self.adv = {f: _advances(f.split(":")[1]) for f in
                    ("slf:fanfare", "slf:fanfare_old", "slf:fanfare_new", "slf:fanfare_old_back", "slf:fanfare_new_back")}

    def _run(self, old: int, new: int) -> tuple[int, int]:
        """Walk the line: (where the arrow starts, total advance)."""
        x, arrow_at = 0, None
        arrow_char = None
        for part in self.comp["extra"]:
            font = self.adv[part["font"]]
            if "score" in part:
                value = old if part["score"]["objective"] == "slf.lvup_from" else new
                x += sum(font[c] for c in str(value))
                continue
            for c in part["text"]:
                if c not in gen_ui.shifts.space_advances() and part is not self.comp["extra"][0]:
                    arrow_char = c
                    arrow_at = x
                x += font[c]
        self.assertIsNotNone(arrow_char)
        return arrow_at, x

    def test_arrow_stays_put_and_line_keeps_its_width(self):
        spots = {self._run(old, new) for old, new in ((1, 2), (9, 10), (12, 14), (98, 99), (99, 100), (148, 150))}
        self.assertEqual(len(spots), 1, f"the arrow or the line width moved with the digits: {spots}")
        arrow_at, total = spots.pop()
        self.assertGreater(total, 0)
        self.assertLess(abs(arrow_at - total / 2), 12, "the arrow is not near the middle")

    def test_level_up_notes_the_start_level(self):
        text = (FN / "stats" / "level_up.mcfunction").read_text(encoding="utf-8")
        note = text.index("function slf:ui/fanfare/note_level_up")
        self.assertLess(note, text.index("scoreboard players add @s slf.level 1"), "must run before the level changes")
        tick = (FN / "ui" / "tick.mcfunction").read_text(encoding="utf-8")
        self.assertIn("function slf:ui/fanfare/level_up", tick)


class TestClassChange(unittest.TestCase):
    def test_every_grant_shows_its_banner_before_the_class_changes(self):
        for job in gen_classes.JOBS:
            key = job[0]
            text = (FN / "class" / "grant" / f"{key}.mcfunction").read_text(encoding="utf-8")
            call = f"function slf:ui/fanfare/class/{key}\n"
            self.assertIn(call, text, key)
            self.assertLess(text.index(call), text.index("scoreboard players set @s slf.class"), key)
            disp = (FN / "ui" / "fanfare" / "class" / f"{key}.mcfunction").read_text(encoding="utf-8")
            for parent in job[6]:
                self.assertIn(f"function slf:ui/fanfare/class/{key}/{parent}", disp)
                self.assertTrue((FN / "ui" / "fanfare" / "class" / key / f"{parent}.mcfunction").exists())
            self.assertTrue(disp.rstrip().endswith(f"function slf:ui/fanfare/class/{key}/new"))


class TestBosses(unittest.TestCase):
    def setUp(self):
        self.cfg = gen_ui.load_config()
        self.bosses = dict(gen_ui.boss_list(self.cfg))

    def test_every_boss_bar_has_a_card(self):
        """mob/boss/bar calls slf:ui/boss_intro/<id> by macro: a boss missing from the config would break its bar."""
        ids = set()
        for p in (FN / "mob").rglob("*.mcfunction"):
            ids |= set(re.findall(r'function slf:mob/boss/bar \{id:"([a-z_]+)"\}', p.read_text(encoding="utf-8")))
        self.assertTrue(ids)
        self.assertEqual(sorted(ids - set(self.bosses)), [], "add these bosses to ui_config.json \"bosses\"")
        for bid in ids:
            self.assertTrue((FN / "ui" / "boss_intro" / f"{bid}.mcfunction").exists(), bid)
        bar = (FN / "mob" / "boss" / "bar.mcfunction").read_text(encoding="utf-8")
        self.assertIn("function slf:ui/boss_intro/$(id)", bar)

    def test_names_and_levels_match_the_bosses(self):
        for bid, b in self.bosses.items():
            init = (FN / "mob" / "boss" / bid / "init.mcfunction").read_text(encoding="utf-8")
            m = re.search(r'name:"([^"]+)",[^}]*lv:(\d+)', init)
            if m:                                                 # Colossi: slf:mob/boss/init {name, lv, ...}
                self.assertEqual(m.group(1), f"{b['name']} {b['epithet']}", bid)
                self.assertEqual(int(m.group(2)), b["level"], bid)
            else:                                                 # area bosses set them by hand
                self.assertIn(f'name set value "{b["name"]}"', init, bid)
                self.assertIn(f"slf.mob_level {b['level']}\n", init, bid)
                self.assertIn(f"tag @s add slf.boss_{bid}\n", init, bid)
            self.assertIn(b["type"], self.cfg["fanfare"]["boss_intro"]["labels"])

    def test_kill_advancements(self):
        for bid in self.bosses:
            adv = json.loads((ROOT / "data_pack" / "data" / "slf" / "advancement" / "ui" / "boss_kill" /
                              f"{bid}.json").read_text(encoding="utf-8"))
            pred = adv["criteria"]["kill"]["conditions"]["entity"][0]["predicate"]["nbt"]
            self.assertIn(f'slf.boss_{bid}', pred)
            self.assertEqual(adv["rewards"]["function"], f"slf:ui/fanfare/boss_kill/{bid}")



class TestStatusCards(unittest.TestCase):
    def setUp(self):
        self.cfg = gen_ui.load_config()
        self.cards = dict(gen_ui.status_list(self.cfg))

    def test_every_card_is_checked_and_drawn(self):
        check = (FN / "ui" / "status" / "check.mcfunction").read_text(encoding="utf-8")
        font = _font("status")
        chars = {p["chars"][0] for p in font["providers"] if p["type"] == "bitmap"}
        for key, fx in self.cards.items():
            self.assertIn(f"run function slf:ui/status/start/{key}", check, key)
            card = (FN / "ui" / "status" / "card" / f"{key}.mcfunction").read_text(encoding="utf-8")
            comp = json.loads(re.search(r"title @s subtitle (\{.*\})", card).group(1))
            self.assertEqual(comp["extra"][0]["font"], "slf:status")
            self.assertTrue(set(comp["extra"][0]["text"]) & chars, key)
            pred = json.loads((ROOT / "data_pack" / "data" / "slf" / "predicate" / "ui" / "status" /
                               f"{key}.json").read_text(encoding="utf-8"))
            self.assertIn(fx["effect"], pred["predicate"]["effects"], key)

    def test_card_line_has_no_width(self):
        """The card is placed with space shifts that add up to nothing, so it can't push other text around."""
        adv = _advances("status")
        for key in self.cards:
            card = (FN / "ui" / "status" / "card" / f"{key}.mcfunction").read_text(encoding="utf-8")
            text = json.loads(re.search(r"title @s subtitle (\{.*\})", card).group(1))["extra"][0]["text"]
            self.assertEqual(sum(adv[c] for c in text), 0, key)

    def test_unless_names_exist(self):
        for key, fx in self.cards.items():
            for other in fx.get("unless", []):
                self.assertIn(other, self.cards, key)

    def test_paralysis_is_the_mud_digger(self):
        """Paralysis is told apart from Slowness by its amplifier: it must match what the Mud Digger gives."""
        para = (FN / "mob" / "boss" / "mud_digger" / "paralyse.mcfunction").read_text(encoding="utf-8")
        amp = int(re.search(r"minecraft:slowness \d+ (\d+)", para).group(1))
        self.assertGreaterEqual(amp, self.cards["paralysis"]["min_amplifier"])
        self.assertLess(self.cards["slowness"]["max_amplifier"], self.cards["paralysis"]["min_amplifier"])

if __name__ == "__main__":
    unittest.main()
