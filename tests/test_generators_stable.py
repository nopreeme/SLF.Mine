"""The texture generators leave unchanged files alone.

PNG bytes are not stable from run to run, so a generator that always saves rewrote ~30 icons on every run (same
pixels, new bytes) and they turned up in every PR. tools/png_out.save_png writes only when the pixels change; this
runs each generator on a copy of the repo and checks that no file came out different.
"""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERATORS = ["gen_item_textures.py", "gen_mob_models.py", "gen_weapons.py", "gen_armor_items.py", "gen_items.py", "gen_weapon_models.py", "gen_effects.py", "gen_spirit_fist.py", "gen_mob_anim.py", "gen_armor.py", "gen_npcs.py", "gen_walks.py", "gen_blocks.py", "gen_town.py", "gen_ore.py", "gen_buildings.py", "gen_palace.py"]


def snapshot(root: Path) -> dict:
    made = [root / "resource_pack", root / "data_pack/data/slf/function/fx", root / "data_pack/data/slf/function/mob/rig", root / "data_pack/data/slf/function/npc",
            root / "data_pack/data/slf/function/block", root / "data_pack/data/slf/function/ore", root / "data_pack/data/slf/function/fist", root / "data_pack/data/slf/function/give", root / "data_pack/data/slf/loot_table/ore", root / "data_pack/data/minecraft/tags", root / "data_pack/data/slf/function/build", root / "data_pack/data/slf/recipe", root / "data_pack/data/slf/structure", root / "data_pack/data/slf/worldgen", root / "data_pack/data/minecraft/loot_table"]
    return {p.relative_to(root): p.read_bytes() for d in made for p in d.rglob("*") if p.is_file()}


class TestGeneratorsLeaveFilesAlone(unittest.TestCase):
    def test_rerunning_changes_nothing(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for rel in ("resource_pack", "tools", "data_pack", ".claude/skills/minecraft-model"): shutil.copytree(ROOT / rel, tmp / rel)
            before = snapshot(tmp)
            for g in GENERATORS:
                r = subprocess.run([sys.executable, str(tmp / "tools" / g)], cwd=tmp, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, f"{g} failed:\n{r.stderr[-2000:]}")
            after = snapshot(tmp)
            changed = sorted(str(p) for p in after if before.get(p) != after[p])
            self.assertEqual(changed, [], "a generator rewrote files: either they are out of date (run it and commit) "
                                          "or it saves without tools/png_out.save_png")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
