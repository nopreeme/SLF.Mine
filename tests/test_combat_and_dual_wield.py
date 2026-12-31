"""Unit tests for the vanilla 26.2 Dual Wielding (slf:dual/*) and Active Combat Skills (slf:combat/*) systems."""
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

    def test_dual_wield_json_and_functions_exist(self):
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
        ):
            p = DP / rel
            self.assertTrue(p.exists(), f"Missing {rel}")
            json.loads(p.read_text(encoding="utf-8"))

        strike = (DP / "slf" / "function" / "dual" / "strike.mcfunction").read_text(encoding="utf-8")
        self.assertIn("swing @s offhand", strike)

    def test_all_five_combat_arts_exist_and_have_valid_macros(self):
        for art in ("power_slash", "spin_slash", "shakudanzan", "fatal_sting", "dual_impact"):
            p = DP / "slf" / "function" / "combat" / "cast" / f"{art}.mcfunction"
            self.assertTrue(p.exists(), f"Missing combat art {art}")
            txt = p.read_text(encoding="utf-8")
            self.assertIn("slf.mana", txt)
            self.assertIn("slf.cast_cd", txt)

        for dmg_fn in ("slf/function/dual/deal_dmg.mcfunction", "slf/function/combat/deal_dmg.mcfunction"):
            txt = (DP / dmg_fn).read_text(encoding="utf-8")
            self.assertIn("$damage @s $(dmg)", txt)

    def test_combat_menu_uses_26_2_click_event_command(self):
        menu = (DP / "slf" / "function" / "combat" / "menu.mcfunction").read_text(encoding="utf-8")
        self.assertIn('"action": "run_command", "command": "/trigger slf.cast set 1"', menu)


if __name__ == "__main__":
    unittest.main()
