"""Unit tests for vanilla 26.2 Dual Wielding (slf:dual/*) and Active/Hybrid Skills (slf:combat/*)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DP = ROOT / "data_pack" / "data"


class TestDualWieldAndCombatSkills(unittest.TestCase):
    def test_load_and_tick_tags_registered(self):
        load_vals = json.loads((DP / "minecraft" / "tags" / "function" / "load.json").read_text(encoding="utf-8"))["values"]
        tick_vals = json.loads((DP / "minecraft" / "tags" / "function" / "tick.json").read_text(encoding="utf-8"))["values"]
        for fn in ("slf:dual/load", "slf:combat/load"):
            self.assertIn(fn, load_vals)
        for fn in ("slf:dual/tick", "slf:combat/tick"):
            self.assertIn(fn, tick_vals)

    def test_dual_wield_uses_canon_hekaton_slash_and_swing_offhand(self):
        for rel in (
            "slf/tags/item/dual_weapons.json",
            "slf/item_modifier/dual/enable_offhand.json",
            "slf/item_modifier/dual/disable_mainhand.json",
            "slf/item_modifier/dual/wear_offhand.json",
            "slf/predicate/dual/offhand_weapon.json",
            "slf/predicate/dual/offhand_ready.json",
            "slf/predicate/dual/mainhand_weapon.json",
            "slf/predicate/dual/mainhand_dirty.json",
            "slf/predicate/dual/pair_togetsu.json",
            "slf/predicate/dual/pair_empire_bee.json",
            "slf/advancement/dual/offhand_use.json",
            "slf/advancement/dual/mainhand_hit.json",
            "slf/advancement/combat/flash_counter_hit.json",
        ):
            p = DP / rel
            self.assertTrue(p.exists(), f"Missing {rel}")
            json.loads(p.read_text(encoding="utf-8"))

        strike = (DP / "slf" / "function" / "dual" / "strike.mcfunction").read_text(encoding="utf-8")
        self.assertIn("swing @s offhand", strike)
        self.assertIn("slf.skill.hekaton_slash", strike)

    def test_all_ten_skills_mastery_and_macros(self):
        skills = (
            "power_slash", "spin_slash", "hekaton_slash", "shakudanzan", "fatal_sting",
            "dual_impact", "slide_step", "flash_counter", "unbreakable", "skywalker",
        )
        for key in skills:
            p = DP / "slf" / "function" / "combat" / "cast" / f"{key}.mcfunction"
            self.assertTrue(p.exists(), f"Missing skill {key}")
            txt = p.read_text(encoding="utf-8")
            self.assertIn("slf.skill_cd", txt)
            self.assertNotIn("Combat Art", txt)
            self.assertTrue((DP / "slf" / "function" / "combat" / "mastery" / f"{key}.mcfunction").exists())

        for dmg_fn in ("slf/function/dual/deal_dmg.mcfunction", "slf/function/combat/deal_dmg.mcfunction"):
            txt = (DP / dmg_fn).read_text(encoding="utf-8")
            self.assertIn("$damage @s $(dmg)", txt)

    def test_menu_uses_canon_skill_loadout_and_26_2_click_event(self):
        menu = (DP / "slf" / "function" / "combat" / "menu.mcfunction").read_text(encoding="utf-8")
        self.assertIn("Active Skills & Loadout", menu)
        self.assertNotIn("Combat Art", menu)
        self.assertIn('"action": "run_command", "command": "/trigger slf.skill set 1"', menu)
        self.assertIn("/trigger slf.skill set 21", menu)


if __name__ == "__main__":
    unittest.main()
