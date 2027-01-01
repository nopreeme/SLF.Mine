import sys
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


def test_preserve_existing_skips_owned_files(tmp_path: Path):
    sentinel = "# existing full skill\n"
    for sid in PRESERVED_EXISTING:
        (tmp_path / f"{sid}.mcfunction").write_text(sentinel, encoding="utf-8")
    generate_all(tmp_path, preserve_existing=True)
    for sid in PRESERVED_EXISTING:
        assert (tmp_path / f"{sid}.mcfunction").read_text(encoding="utf-8") == sentinel
