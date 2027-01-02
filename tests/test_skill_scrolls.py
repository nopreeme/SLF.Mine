import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gen_skill_scrolls import load_scrolls, render_acquire, render_open, render_standby_check, render_trigger


def test_scrolls_registry_integrity():
    scrolls = load_scrolls()
    assert len(scrolls) == 8
    seen = set()
    for s in scrolls:
        assert s["id"] not in seen
        seen.add(s["id"])
        assert s["jp_name"].startswith("秘伝書")
        assert s["hint"]


def test_scrolls_mcfunctions_and_wiring():
    scrolls = load_scrolls()
    op = render_open(scrolls)
    trig = render_trigger(scrolls)
    stby = render_standby_check()
    assert "slf:scrolls/open" in trig
    assert "Standby Evolutions" in stby
    for s in scrolls:
        assert s["name"] in op
        assert f"slf:scrolls/get_{s['id']}" in trig
        acq = render_acquire(s)
        assert f"tag @s add slf.scroll.{s['id']}" in acq
    load_j = json.loads((ROOT / "data_pack/data/minecraft/tags/function/load.json").read_text(encoding="utf-8"))
    tick_j = json.loads((ROOT / "data_pack/data/minecraft/tags/function/tick.json").read_text(encoding="utf-8"))
    assert "slf:scrolls/load" in load_j["values"]
    assert "slf:scrolls/tick" in tick_j["values"]


def test_scroll_focus_boost_and_gardener_npc_wired():
    spt = (ROOT / "data_pack/data/slf/function/skills/sp_tick.mcfunction").read_text(encoding="utf-8")
    assert "slf:scrolls/focus_boost" in spt
    assert (ROOT / "data_pack/data/slf/function/scrolls/focus_boost.mcfunction").is_file()
    assert (ROOT / "data_pack/data/slf/function/prune/summon_gardener.mcfunction").is_file()


def load_tests(loader, tests, pattern):
    """These are plain functions: hand them to unittest, or `python -m unittest discover tests` skips them."""
    import unittest
    return unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items()) if n.startswith("test_"))
