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
from gen_dialogs import same_picture  # noqa: E402

DATA = ROOT / "data_pack" / "data"
FN = DATA / "slf" / "function" / "menu"


def _text(p: Path) -> str:
    return p.read_text(encoding="utf-8")


class TestGenerated(unittest.TestCase):
    def test_up_to_date(self):
        files = gen_menu.files()
        stale = sorted(str(p.relative_to(ROOT)) for p, data in files.items() if not (p.exists() and p.read_bytes() == data or same_picture(p, data)))
        self.assertEqual(stale, [], "the menu is out of date: run python tools/gen_menu.py")
        extra = sorted(str(p.relative_to(ROOT)) for d in gen_menu.OWNED_DIRS for p in d.rglob("*")
                       if p.is_file() and p not in files)
        self.assertEqual(extra, [], "leftover menu files: run python tools/gen_menu.py")


class TestSkillsPage(unittest.TestCase):
    def test_shows_what_a_skill_really_costs(self):
        import gen_combat_skills as combat
        page = _text(FN / "skills" / "mine.mcfunction"); seen = 0
        for _, _, name, _, _, kind, cost, *_ in combat.SKILLS:
            for shown in re.findall(rf'value:"{re.escape(name)}\\\\?n\w+ Skill - (\d+ \w+),', page):
                self.assertEqual(shown, f"{cost} {kind.upper()}", name); seen += 1
        self.assertGreater(seen, 20)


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
            _text(FN / "window" / "class.mcfunction") + _text(FN / "window" / "buttons.mcfunction") + _text(FN / "window" / "texts.mcfunction")
        set_keys = set(re.findall(r"storage slf:menu v\.([a-z_]+) ", window)) | {"c", "name"}
        set_keys |= {k for obj in re.findall(r"merge value \{([^}]*)\}", window) for k in re.findall(r"(?:^|,)([a-z_]+):", obj)}
        set_keys |= {f"{side}_{key}" for key in re.findall(r'window/pad \{key:"([a-z_]+)"', window) for side in "hl"}      # the gap beside a text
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
        cmds = re.findall(r"trigger slf\.menu set (\d+)", _text(FN / "window" / "buttons.mcfunction") + _text(FN / "window" / "body.mcfunction"))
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



class TestStatsWindow(unittest.TestCase):
    def test_every_button_code_is_handled(self):
        act = _text(FN / "stats" / "act.mcfunction")
        buttons = _text(FN / "window" / "body.mcfunction")
        codes = {int(c) for c in re.findall(r"trigger slf\.stat_plan set (\d+)", buttons)}
        handled = {int(c) for c in re.findall(r"slf\.tmp matches (\d+) run", act)}
        self.assertEqual(sorted(codes - handled), [])
        self.assertEqual(len(codes), 3 * len(gen_menu.STAT_INFO) + 2)       # +1, +5 and -1 per stat, Reset, Confirm

    def test_letters_start_no_higher_than_they_are_tall(self):
        """The game throws a whole font away otherwise."""
        for g in json.loads(_text(ROOT / "resource_pack/assets/slf/font/status/art.json"))["providers"]: self.assertLessEqual(g["ascent"], g["height"], g["file"])

    def test_a_plan_never_goes_below_nothing(self):
        for key, *_ in gen_menu.STAT_INFO: self.assertIn(f"unless score @s slf.plan.{key} matches 1.. run return 0", _text(FN / "stats" / "sub" / f"{key}.mcfunction"))

    def test_every_stat_exists_and_is_confirmed(self):
        setup = _text(DATA / "slf" / "function" / "setup.mcfunction")
        confirm = _text(FN / "stats" / "confirm.mcfunction")
        for key, *_ in gen_menu.STAT_INFO:
            self.assertIn(f"objectives add slf.stat.{key} ", setup, key)
            self.assertIn(f"slf.stat.{key} += @s slf.plan.{key}", confirm, key)
        self.assertLess(confirm.index("slf.plan_total > @s slf.sp_points"), confirm.index("slf.stat.hp +="))
        self.assertIn("slf.sp_points -= @s slf.plan_total", confirm)

    def test_plans_never_exceed_the_points(self):
        for key, *_ in gen_menu.STAT_INFO:
            add = _text(FN / "stats" / "add" / f"{key}.mcfunction")
            self.assertLess(add.index("#n slf.tmp > #left slf.tmp"), add.index(f"slf.plan.{key} +="), key)

    def test_opened_by_the_stats_button(self):
        self.assertIn("matches 4 run return run function slf:menu/stats/window",
                      _text(FN / "dispatch.mcfunction"))
        self.assertIn("enable @a[tag=slf.class_chosen] slf.stat_plan", _text(FN / "tick.mcfunction"))

    def test_macro_lines(self):
        for p in sorted((FN / "stats").rglob("*.mcfunction")):
            for n, line in enumerate(_text(p).splitlines(), 1):
                if line.startswith("$"):
                    self.assertIn("$(", line, f"{p.name}:{n}")
                elif not line.startswith("#"):
                    self.assertNotIn("$(", line, f"{p.name}:{n}")


class TestSkillsWindow(unittest.TestCase):
    def setUp(self):
        self.skills = gen_menu.focus_skills()

    def test_every_focusable_skill(self):
        focus = sorted(p.stem for p in (DATA / "slf" / "function" / "skills" / "focus").glob("*.mcfunction"))
        self.assertEqual(sorted(s["key"] for s in self.skills), focus)
        tick = _text(DATA / "slf" / "function" / "skills" / "tick.mcfunction")
        for s in self.skills:                         # the window's id is the one /trigger slf.focus_choose uses
            self.assertIn(f"focus_choose matches {s['id']} run function slf:skills/focus/{s['key']}", tick, s["key"])
            self.assertTrue(s["effect"], f"{s['key']}: no effect in SKILL_EFFECTS.md")

    def test_buttons_are_handled(self):
        act = _text(FN / "skills" / "act.mcfunction")
        handled = {int(c) for c in re.findall(r"slf\.tmp matches (\d+) run", act)}
        codes = set()
        for p in (FN / "skills").rglob("*.mcfunction"):
            codes |= {int(c) for c in re.findall(r"trigger slf\.skill_ui set (\d+)", _text(p))}
        self.assertTrue(codes)
        self.assertEqual(sorted(codes - handled - {1}), [])                # 1 (Learn page) is the fallthrough
        for s in self.skills:
            self.assertIn(f"matches {100 + s['id']} run return run function slf:menu/skills/pick/{s['key']}", act)

    def test_switching_asks_first(self):
        for s in self.skills:
            pick = _text(FN / "skills" / "pick" / f"{s['key']}.mcfunction")
            self.assertLess(pick.index("function slf:menu/skills/ask"), pick.index(f"function slf:skills/focus/{s['key']}"))
        switch = _text(FN / "skills" / "switch.mcfunction")
        for s in self.skills:
            self.assertIn(f"slf.skill_pending matches {s['id']} run function slf:skills/focus/{s['key']}", switch)

    def test_opened_by_the_skills_button(self):
        self.assertIn("matches 3 run return run function slf:menu/skills/learn", _text(FN / "dispatch.mcfunction"))

    def test_macro_lines(self):
        for p in sorted((FN / "skills").rglob("*.mcfunction")):
            for n, line in enumerate(_text(p).splitlines(), 1):
                if line.startswith("$"):
                    self.assertIn("$(", line, f"{p.name}:{n}")
                elif not line.startswith("#"):
                    self.assertNotIn("$(", line, f"{p.name}:{n}")


class TestMacroLinesEverywhere(unittest.TestCase):
    def test_every_generated_menu_function(self):
        """A macro line must use a variable, or the game won't load the function (found in game: the quest window's
        'Tracking' line)."""
        for p in sorted(FN.rglob("*.mcfunction")):
            for n, line in enumerate(_text(p).splitlines(), 1):
                if line.startswith("$"):
                    self.assertIn("$(", line, f"{p.relative_to(FN)}:{n}")


class TestQuests(unittest.TestCase):
    def setUp(self):
        import quest_log
        self.quests = quest_log.quests()

    def test_every_quest_in_the_log_is_read(self):
        import re as _re
        log = _text(DATA / "slf" / "function" / "quest" / "log.mcfunction")
        named = set(_re.findall(r'\{"text":" ([^"]+): ","color":"(?:gold|dark_red)"\}', log))
        self.assertEqual(sorted(named), sorted(q.name for q in self.quests))

    def test_window_tracker_and_update_cover_every_quest(self):
        update = _text(FN / "quests" / "update.mcfunction")
        window = _text(FN / "quests" / "window.mcfunction")
        build = _text(DATA / "slf" / "function" / "ui" / "track" / "build.mcfunction")
        act = _text(FN / "quests" / "act.mcfunction")
        self.assertIn("matches 100.. run function slf:menu/quests/pin", act)
        for q in self.quests:
            self.assertIn(f"function slf:menu/quests/active/{q.key}", update, q.key)
            self.assertIn(f"trigger slf.quest_ui set {100 + q.index}", window, q.key)
            self.assertIn(f"matches {q.index} run return run function slf:ui/track/q/{q.key}", build, q.key)
            track = _text(DATA / "slf" / "function" / "ui" / "track" / "q" / f"{q.key}.mcfunction")
            for st in q.active_steps:
                self.assertIn(f"execute {st.conds} run", track, q.key)

    def test_quests_button_and_journal(self):
        self.assertIn("matches 10 run return run function slf:menu/quests/window", _text(FN / "dispatch.mcfunction"))
        tick = _text(FN / "tick.mcfunction")
        self.assertIn(f"unless items entity @s hotbar.7 {gen_menu.JOURNAL_MATCH}", tick)
        self.assertIn("vanishing_curse", gen_menu.JOURNAL_ITEM)

if __name__ == "__main__":
    unittest.main()
