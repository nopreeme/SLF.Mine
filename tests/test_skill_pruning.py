import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gen_skill_pruning import load_recipes, render_exec, render_open, render_preview, render_trigger


def test_recipes_are_valid_and_canon_confirmed():
    recipes = load_recipes()
    assert len(recipes) >= 5
    seen_ids = set()
    seen_triggers = set()
    for r in recipes:
        assert r["id"] not in seen_ids
        seen_ids.add(r["id"])
        assert r["trigger_idx"] not in seen_triggers
        seen_triggers.add(r["trigger_idx"])
        assert r["input_a"] != r["input_b"]
        assert r["canon_confirmed"] is True
        assert r["output_jp"]


def test_preview_and_execute_enforce_canon_safety():
    for r in load_recipes():
        prev = render_preview(r)
        assert "permanent" in prev.lower()
        assert "[Confirm]" in prev
        assert "[Cancel]" in prev
        assert f"/trigger slf.prune set {20 + r['trigger_idx']}" in prev

        exe = render_exec(r)
        assert f"tag @s remove slf.skill.{r['input_a']}" in exe
        assert f"tag @s remove slf.skill.{r['input_b']}" in exe
        assert f"tag @s add slf.skill.{r['output']}" in exe
        assert f"if entity @s[tag=slf.skill.{r['output']}]" in exe


def test_open_and_trigger_route_all_recipes():
    recipes = load_recipes()
    op = render_open(recipes)
    trig = render_trigger(recipes)
    assert "slf:prune/open" in trig
    assert "slf:prune/cancel" in trig
    for r in recipes:
        idx = r["trigger_idx"]
        assert r["output_name"] in op
        assert f"slf:prune/preview_{r['id']}" in trig
        assert f"slf:prune/exec_{r['id']}" in trig
        assert f"matches {10 + idx}" in trig
        assert f"matches {20 + idx}" in trig


def test_pruning_wired_into_load_tick_and_cast_files_exist():
    import json
    load_j = json.loads((ROOT / "data_pack/data/minecraft/tags/function/load.json").read_text(encoding="utf-8"))
    tick_j = json.loads((ROOT / "data_pack/data/minecraft/tags/function/tick.json").read_text(encoding="utf-8"))
    assert "slf:prune/load" in load_j["values"]
    assert "slf:prune/tick" in tick_j["values"]
    assert (ROOT / "data_pack/data/slf/function/prune/tick.mcfunction").is_file()
    cast_dir = ROOT / "data_pack/data/slf/function/combat/cast"
    for r in load_recipes():
        p = cast_dir / f"{r['output']}.mcfunction"
        assert p.is_file(), f"Missing playable cast file for pruned skill: {p}"


def load_tests(loader, tests, pattern):
    """These are plain functions: hand them to unittest, or `python -m unittest discover tests` skips them."""
    import unittest
    return unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items()) if n.startswith("test_"))
