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
    assert len(cat["effects"]) >= 17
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
