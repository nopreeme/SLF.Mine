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


def test_every_ingredient_and_line_can_be_learned():
    """A recipe or a line nobody can start is no use: each is learned on the Learn page, given by a class, or evolved into."""
    import re
    from gen_canon_lines import CANON_SKILLS
    fn = ROOT / "data_pack/data/slf/function"
    text = "".join(f.read_text(encoding="utf-8") for d in ("skills/learn", "class/grant") for f in (fn / d).glob("*.mcfunction"))
    known = set(re.findall(r"add slf\.skill\.(\w+)", text))
    for _ in CANON_SKILLS:
        known |= {CANON_SKILLS[k].evolves_to for k in known if k in CANON_SKILLS and CANON_SKILLS[k].evolves_to}
    for r in load_recipes():
        assert {r["input_a"], r["input_b"]} <= known, r["id"]
        known.add(r["output"])
    assert set(CANON_SKILLS) <= known


def test_old_ids_are_gone_and_players_move_over():
    """One id per skill: nothing gives an old one, and whoever has one gets the new one and loses the old bonus."""
    from gen_skill_passives import GONE_FOCUS, RENAMED
    fn = ROOT / "data_pack/data/slf/function"
    move = (fn / "skills/migrate.mcfunction").read_text(encoding="utf-8")
    assert "function slf:skills/migrate\n" in (fn / "skills/passives.mcfunction").read_text(encoding="utf-8")
    for old, new in RENAMED.items():
        assert move.index(f"tag @a[tag=slf.skill.{old}] add slf.skill.{new}\n") < move.index(f"tag @a[tag=slf.skill.{old}] remove slf.skill.{old}\n")
        for f in fn.rglob("*.mcfunction"):
            if f.stem not in ("migrate", "reset_player"):
                assert f"slf.skill.{old}]" not in (t := f.read_text(encoding="utf-8")) and f"add slf.skill.{old}\n" not in t, (old, f)
    tick = (fn / "skills/tick.mcfunction").read_text(encoding="utf-8")
    for n in GONE_FOCUS:
        assert f"focus_choose matches {n} " not in tick


def test_only_beside_a_gardener():
    from gen_skill_pruning import NEAR
    from gen_skill_scrolls import PRICE, load_scrolls, render_acquire
    trig = render_trigger(load_recipes())
    assert trig.index(f"unless {NEAR} run return run") < trig.index("slf:prune/open")
    for s in load_scrolls():
        got = render_acquire(s)
        assert got.index(f"unless {NEAR} run return run") < got.index(f"remove @s slf.mahni {PRICE}") < got.index(f"tag @s add slf.scroll.{s['id']}")


def load_tests(loader, tests, pattern):
    """These are plain functions: hand them to unittest, or `python -m unittest discover tests` skips them."""
    import unittest
    return unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items()) if n.startswith("test_"))
