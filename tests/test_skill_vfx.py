import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gen_skill_vfx import CATALOG_PATH, FN, RP, SHAPES, load_catalog


def test_vfx_catalog_shapes_and_palettes_valid():
    cat = load_catalog(CATALOG_PATH)
    assert len(cat["palettes"]) >= 11
    assert len(cat["effects"]) >= 24
    for eff_name, spec in cat["effects"].items():
        assert spec["layers"], f"Effect {eff_name} has no layers"
        for layer in spec["layers"]:
            assert layer["shape"] in SHAPES
            assert layer["palette"] in cat["palettes"]
            assert layer["orient"] in ("flat", "stand", "crossed", "pillar", "crown")
            assert len(layer["keys"]) >= 2


def test_vfx_assets_and_functions_generated_and_wired():
    cat = load_catalog(CATALOG_PATH)
    for fn_name in ("load", "new", "tick", "step"):
        assert (FN / f"{fn_name}.mcfunction").is_file()

    for eff_name, spec in cat["effects"].items():
        assert (FN / f"{eff_name}.mcfunction").is_file()
        for i, layer in enumerate(spec["layers"]):
            assert (FN / eff_name / f"{i}.mcfunction").is_file()
            asset = f"{layer['shape']}_{layer['palette']}_{layer['orient']}"
            tex = RP / "textures" / "item" / "vfx" / f"{asset}.png"
            mod = RP / "models" / "item" / "vfx" / f"{asset}.json"
            itm = RP / "items" / "vfx" / f"{asset}.json"
            assert tex.is_file(), f"Missing texture {tex}"
            assert mod.is_file(), f"Missing model {mod}"
            assert itm.is_file(), f"Missing item def {itm}"
            im = Image.open(tex)
            assert im.size == (128, 128) and im.mode == "RGBA"

    load_j = json.loads((ROOT / "data_pack/data/minecraft/tags/function/load.json").read_text(encoding="utf-8"))
    tick_j = json.loads((ROOT / "data_pack/data/minecraft/tags/function/tick.json").read_text(encoding="utf-8"))
    assert "slf:vfx/load" in load_j["values"]
    assert "slf:vfx/tick" in tick_j["values"]


def test_starter_skills_wired_to_modular_vfx():
    cat = load_catalog(CATALOG_PATH)
    cast_dir = ROOT / "data_pack/data/slf/function/combat/cast"
    starters = (
        "power_slash", "spin_slash", "hekaton_slash",
        "slide_step", "flash_counter", "skywalker", "unbreakable",
    )
    for sid in starters:
        txt = (cast_dir / f"{sid}.mcfunction").read_text(encoding="utf-8")
        assert "function slf:vfx/" in txt, f"{sid} missing modular VFX call"
        for line in txt.splitlines():
            if "function slf:vfx/" in line:
                preset = line.split("function slf:vfx/", 1)[1].strip()
                assert preset in cat["effects"], f"{sid} calls unknown VFX {preset}"


def test_colossi_bosses_wired_to_modular_vfx():
    cat = load_catalog(CATALOG_PATH)
    checks = {
        "data_pack/data/slf/function/mob/boss/siegwurm/act.mcfunction": "boss_cone_warn",
        "data_pack/data/slf/function/mob/boss/siegwurm/breath.mcfunction": "siegwurm_breath",
        "data_pack/data/slf/function/mob/boss/siegwurm/crash.mcfunction": "siegwurm_crash",
        "data_pack/data/slf/function/mob/boss/ctarnidd/act.mcfunction": "ctarnidd_charge",
        "data_pack/data/slf/function/mob/boss/ctarnidd/release.mcfunction": "ctarnidd_release",
    }
    for rel, preset in checks.items():
        assert preset in cat["effects"]
        txt = (ROOT / rel).read_text(encoding="utf-8")
        assert f"function slf:vfx/{preset}" in txt, f"{rel} missing slf:vfx/{preset}"


def test_area_bosses_and_mobs_wired_to_modular_vfx():
    checks = {
        "data_pack/data/slf/function/mob/empire_bee_queen/shriek.mcfunction": ["slf:vfx/bee_queen_shriek"],
        "data_pack/data/slf/function/mob/general_dullahan/rear.mcfunction": ["slf:vfx/dullahan_rear", "slf:vfx/boss_cone_warn"],
        "data_pack/data/slf/function/mob/general_dullahan/charge.mcfunction": ["slf:vfx/dullahan_cleave"],
        "data_pack/data/slf/function/mob/general_dullahan/meet.mcfunction": ["slf:vfx/dullahan_cleave"],
        "data_pack/data/slf/function/mob/general_dullahan/crash.mcfunction": ["slf:vfx/dual_impact"],
        "data_pack/data/slf/function/mob/goblin_chief/cry.mcfunction": ["slf:vfx/goblin_war_cry"],
        "data_pack/data/slf/function/mob/goblin_chief/choke.mcfunction": ["slf:vfx/just_parry"],
        "data_pack/data/slf/function/mob/body/leap.mcfunction": ["slf:vfx/vorpal_bunny_leap"],
    }
    for rel, expected in checks.items():
        txt = (ROOT / rel).read_text(encoding="utf-8")
        for ref in expected:
            assert ref in txt, f"{rel} missing {ref}"


def load_tests(loader, tests, pattern):
    """These are plain functions: hand them to unittest, or `python -m unittest discover tests` skips them."""
    import unittest
    return unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items()) if n.startswith("test_"))
