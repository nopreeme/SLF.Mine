"""
Static checks for the player menu (tools/gen_menu.py): the status window, the Status Crystal and the Quick Actions
launcher. No Minecraft needed.

A malformed dialog file stops the server from starting and a malformed macro line breaks the whole function, so
these check the shapes, every $(key), and that the files are up to date.

Run: python -m unittest tests/test_menu.py
"""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_classes, gen_menu  # noqa: E402

DATA = ROOT / "data_pack" / "data"
FN = DATA / "slf" / "function" / "menu"


def _text(p: Path) -> str:
    return p.read_text(encoding="utf-8")


class TestGenerated(unittest.TestCase):
    def test_up_to_date(self):
        files = gen_menu.files()
        stale = sorted(str(p.relative_to(ROOT)) for p, data in files.items() if not p.exists() or p.read_bytes() != data)
        self.assertEqual(stale, [], "the menu is out of date: run python tools/gen_menu.py")
        extra = sorted(str(p.relative_to(ROOT)) for d in gen_menu.OWNED_DIRS for p in d.rglob("*")
                       if p.is_file() and p not in files)
        self.assertEqual(extra, [], "leftover menu files: run python tools/gen_menu.py")


class TestWindow(unittest.TestCase):
    def test_macro_lines(self):
        """A macro line must use a variable, and a plain line must not try to."""
        for p in sorted((FN / "window").glob("*.mcfunction")) + [FN / "window.mcfunction"]:
            for n, line in enumerate(_text(p).splitlines(), 1):
                if line.startswith("$"):
                    self.assertIn("$(", line, f"{p.name}:{n}")
                elif not line.startswith("#"):
                    self.assertNotIn("$(", line, f"{p.name}:{n}")

    def test_every_key_is_set(self):
        window = _text(FN / "window.mcfunction") + _text(FN / "window" / "bar.mcfunction") + \
            _text(FN / "window" / "class.mcfunction") + _text(FN / "window" / "buttons.mcfunction")
        set_keys = set(re.findall(r"storage slf:menu v\.([a-z_]+) ", window))
        set_keys |= {"class", "class_color"}
        for name in ("body", "show", "bar"):
            used = set(re.findall(r"\$\(([a-z_]+)\)", _text(FN / "window" / f"{name}.mcfunction")))
            self.assertEqual(sorted(used - set_keys), [], f"{name}: keys never put in storage")

    def test_every_class_has_a_name(self):
        text = _text(FN / "window" / "class.mcfunction")
        for key, cid, name, *_ in gen_classes.JOBS:
            self.assertIn(f"slf.class matches {cid} run", text, key)
            self.assertIn(json.dumps(name), text, key)

    def test_buttons_are_handled(self):
        dispatch = _text(FN / "dispatch.mcfunction")
        handled = {int(n) for n in re.findall(r"slf.tmp matches (\d+) run", dispatch)}
        cmds = re.findall(r"trigger slf\.menu set (\d+)", _text(FN / "window" / "buttons.mcfunction"))
        for d in (DATA / "slf" / "dialog" / "menu").glob("*.json"):
            cmds += re.findall(r"trigger slf\.menu set (\d+)", _text(d))
        self.assertTrue(cmds)
        self.assertEqual(sorted({int(c) for c in cmds} - handled), [])
        for n in (1, 7):
            self.assertIn(f"matches {n} run return run function slf:menu/window", dispatch)
        self.assertTrue(dispatch.rstrip().endswith("function slf:menu/window"))


class TestDialogs(unittest.TestCase):
    TYPES = {"minecraft:notice", "minecraft:multi_action"}

    def test_static_dialogs(self):
        for p in (DATA / "slf" / "dialog" / "menu").glob("*.json"):
            d = json.loads(_text(p))
            self.assertIn(d["type"], self.TYPES, p.name)
            for b in d["body"]:
                self.assertEqual(b["type"], "minecraft:plain_message", p.name)
            actions = d.get("actions", [d.get("action")])
            for a in actions:
                self.assertEqual(a["action"]["type"], "minecraft:run_command", p.name)
                self.assertFalse(a["action"]["command"].startswith("/function"), "buttons must work without OP")

    def test_quick_actions(self):
        tag = json.loads(_text(DATA / "minecraft" / "tags" / "dialog" / "quick_actions.json"))
        for ref in tag["values"]:
            ns, path = ref.split(":")
            self.assertTrue((DATA / ns / "dialog" / f"{path}.json").exists(), ref)
        self.assertIn("dialog show @s slf:menu/no_class", _text(FN / "window.mcfunction"))


class TestCrystal(unittest.TestCase):
    def test_wired_into_tick_and_load(self):
        tags = DATA / "minecraft" / "tags" / "function"
        self.assertIn("slf:menu/tick", json.loads(_text(tags / "tick.json"))["values"])
        self.assertIn("slf:menu/load", json.loads(_text(tags / "load.json"))["values"])

    def test_model_chain(self):
        m = re.search(r'item_model="([a-z_]+):([a-z_]+)"', gen_menu.CRYSTAL_ITEM)
        rp = ROOT / "resource_pack" / "assets" / m.group(1)
        item = json.loads(_text(rp / "items" / f"{m.group(2)}.json"))
        model_ns, model = item["model"]["model"].split(":")
        model_json = json.loads(_text(ROOT / "resource_pack" / "assets" / model_ns / "models" / f"{model}.json"))
        tex_ns, tex = model_json["textures"]["layer0"].split(":")
        self.assertTrue((ROOT / "resource_pack" / "assets" / tex_ns / "textures" / f"{tex}.png").exists())

    def test_one_crystal_in_slot_nine(self):
        tick = _text(FN / "tick.mcfunction")
        self.assertIn(f"unless items entity @s hotbar.8 {gen_menu.CRYSTAL_MATCH}", tick)
        fix = _text(FN / "crystal" / "fix.mcfunction")
        self.assertLess(fix.index("clear @s"), fix.index("item replace entity @s hotbar.8"))
        self.assertIn("vanishing_curse", gen_menu.CRYSTAL_ITEM)                 # never dropped on death


if __name__ == "__main__":
    unittest.main()
