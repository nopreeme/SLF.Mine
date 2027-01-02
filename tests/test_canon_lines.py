import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gen_canon_lines import CANON_SKILLS, PRESERVED_EXISTING, generate_all, render_mcfunction


def test_leveled_skills_do_not_evolve_or_branch():
    for skill in CANON_SKILLS.values():
        if skill.kind == "leveled":
            assert skill.evolves_to is None, f"Leveled skill {skill.id} must not evolve in canon"
            assert skill.variants == (), f"Leveled skill {skill.id} must not declare custom variants"


def test_evolution_targets_exist():
    for skill in CANON_SKILLS.values():
        if skill.evolves_to is not None:
            assert skill.evolves_to in CANON_SKILLS, f"Missing evolution target: {skill.evolves_to}"


def test_dual_wield_flurry_and_focus_lines_integrity():
    assert CANON_SKILLS["rurusenbu"].evolves_to == "hekaton_slash"
    assert CANON_SKILLS["hekaton_slash"].evolves_to == "spectrum_slash"
    assert CANON_SKILLS["ichinen_iwagachi"].evolves_to == "eiketsu_tensei"
    assert CANON_SKILLS["eiketsu_tensei"].evolves_to == "shining_sting"
    for sid in (
        "rurusenbu",
        "hekaton_slash",
        "spectrum_slash",
        "ichinen_iwagachi",
        "eiketsu_tensei",
        "shining_sting",
    ):
        skill = CANON_SKILLS[sid]
        assert skill.requires_dual_wield is True
        mc = render_mcfunction(skill)
        assert "slf:dual/mainhand_weapon" in mc
        assert "slf:dual/offhand_weapon" in mc


def test_parry_line_integrity():
    chain = ["flash_counter", "just_parry", "repel_counter", "parrying_protect", "setsunanomikiri"]
    for cur, nxt in zip(chain, chain[1:]):
        assert CANON_SKILLS[cur].evolves_to == nxt


def test_evasion_and_formula_drift_line_integrity():
    chain = [
        "tap_step",
        "slide_step",
        "slide_move",
        "skate_foot",
        "drift_step",
        "formula_drift",
        "limit_over_accel",
        "limit_break_race",
    ]
    for cur, nxt in zip(chain, chain[1:]):
        assert CANON_SKILLS[cur].evolves_to == nxt


def test_spin_line_integrity_and_exact_kanji():
    chain = ["spin_slash", "rush_slash", "mugen_renzan", "juoumujin"]
    for cur, nxt in zip(chain, chain[1:]):
        assert CANON_SKILLS[cur].evolves_to == nxt
    assert CANON_SKILLS["juoumujin"].jp_name == "獣鏖無尽"


def test_air_jump_guardian_and_sight_lines_integrity():
    air_chain = ["best_step", "moon_jumper", "skywalker", "flit_float", "hermes_boots", "dione_assistance"]
    for cur, nxt in zip(air_chain, air_chain[1:]):
        assert CANON_SKILLS[cur].evolves_to == nxt
    assert CANON_SKILLS["guardian_heart"].evolves_to == "spirit_of_guardian"
    sight_chain = ["moment_sight", "quantum_gaze", "chronotachysia"]
    for cur, nxt in zip(sight_chain, sight_chain[1:]):
        assert CANON_SKILLS[cur].evolves_to == nxt


def test_rendered_skills_have_playable_effects():
    for skill in CANON_SKILLS.values():
        mc = render_mcfunction(skill)
        assert (
            "slf:combat/deal_dmg" in mc
            or "effect give @s" in mc
        ), f"Skill {skill.id} lacks playable effect or damage dispatch"


def test_preserve_existing_skips_owned_files():
    with tempfile.TemporaryDirectory() as tmp:
        _check_preserve_existing(Path(tmp))


def _check_preserve_existing(tmp_path: Path):
    sentinel = "# existing full skill\n"
    for sid in PRESERVED_EXISTING:
        (tmp_path / f"{sid}.mcfunction").write_text(sentinel, encoding="utf-8")
    generate_all(tmp_path, preserve_existing=True)
    for sid in PRESERVED_EXISTING:
        assert (tmp_path / f"{sid}.mcfunction").read_text(encoding="utf-8") == sentinel


def test_evolve_steps_and_levelup_hook_wired():
    combat_dir = ROOT / "data_pack" / "data" / "slf" / "function" / "combat"
    level_up = ROOT / "data_pack" / "data" / "slf" / "function" / "stats" / "level_up.mcfunction"
    assert "function slf:combat/canon_evolve_on_levelup" in level_up.read_text(encoding="utf-8")
    for skill in CANON_SKILLS.values():
        if skill.kind == "evolve" and skill.evolves_to:
            step = combat_dir / f"evolve_step_{skill.id}.mcfunction"
            assert step.is_file(), f"Missing {step}"
            txt = step.read_text(encoding="utf-8")
            assert f"tag @s remove slf.skill.{skill.id}" in txt
            assert f"tag @s add slf.skill.{skill.evolves_to}" in txt


def test_preserved_skills_match_canon_rules():
    cast_dir = ROOT / "data_pack" / "data" / "slf" / "function" / "combat" / "cast"
    # Power Slash is leveled -> no custom slf.evo.ps branching
    ps_txt = (cast_dir / "power_slash.mcfunction").read_text(encoding="utf-8")
    assert "slf.evo.ps" not in ps_txt
    assert "slf.slv.1" in ps_txt
    # Unbreakable is leveled -> keeps slf.slv.9
    ub_txt = (cast_dir / "unbreakable.mcfunction").read_text(encoding="utf-8")
    assert "slf.slv.9" in ub_txt
    # Evolving preserved skills -> no slf.slv.*, use canon_mastery
    for sid in ("flash_counter", "hekaton_slash", "slide_step", "spin_slash", "skywalker"):
        txt = (cast_dir / f"{sid}.mcfunction").read_text(encoding="utf-8")
        assert "slf.slv." not in txt, f"Evolving skill {sid} must not use slf.slv.*"
        assert f"slf:combat/canon_mastery/{sid}" in txt


def test_new_skills_are_wired_like_the_others():
    """Each has its own number, recharge, slot buttons and place in the window, and can't be used before it is learned."""
    import gen_combat_skills
    from gen_canon_lines import canon_slot_ids, skill_ids
    combat = ROOT / "data_pack/data/slf/function/combat"
    read = lambda rel: (combat / f"{rel}.mcfunction").read_text(encoding="utf-8")
    disp, load, tick, menu = read("dispatch"), read("load"), read("tick"), read("menu")
    assert len({s[0] for s in gen_combat_skills.SKILLS}) == len(gen_combat_skills.SKILLS)
    assert "matches 101..499" in disp
    assert "matches 20 run return run function slf:combat/menu" in disp
    assert len(canon_slot_ids()) >= 35
    for sid, num in canon_slot_ids().items():
        cast = read(f"cast/{sid}")
        assert f"unless entity @s[tag=slf.skill.{sid}] run return" in cast
        assert f"scoreboard players operation @s slf.cd.{num} = #cd" in cast
        assert f"matches {num} run return run function slf:combat/cast/{sid}" in disp
        assert f"slf.cd.{num} dummy" in load and f"slf.cd.{num} 1" in tick
        assert f"slf:combat/menu_button/{sid} " in menu
    for skill in CANON_SKILLS.values():
        if skill.evolves_to:
            assert f"slf.sxp.{skill_ids()[skill.id]} 1" in read(f"canon_mastery/{skill.id}")
            assert f"slf.slot1 {skill_ids()[skill.evolves_to]}" in read(f"evolve_step_{skill.id}")


def test_scores_used_by_skills_exist():
    """A misspelt score reads as nothing, and the skill is weak without anyone noticing."""
    import re
    functions = ROOT / "data_pack/data/slf/function"
    made = set()
    for f in functions.rglob("*.mcfunction"):
        made |= set(re.findall(r"scoreboard objectives add (\S+)", f.read_text(encoding="utf-8")))
    for f in (functions / "combat/cast").glob("*.mcfunction"):
        for name in re.findall(r"\bslf\.stat\.[a-z]+\b", f.read_text(encoding="utf-8")):
            assert name in made, f"{f.name} uses {name}, which does not exist"


def load_tests(loader, tests, pattern):
    """These are plain functions: hand them to unittest, or `python -m unittest discover tests` skips them."""
    import unittest
    return unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items()) if n.startswith("test_"))
