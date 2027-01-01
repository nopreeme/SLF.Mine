#!/usr/bin/env python3
"""Canon-aligned evolutionary skill lines & generator for SLF.Mine.

Grounded against the Japanese Shangri-La Frontier wiki (wikiwiki.jp/syanhuro/スキル):
- Leveled skills (kind="leveled"): Roman numeral enhancement (Lv.I–V), NO evolution.
- Evolutionary skills (kind="evolve"): Unleveled skills that evolve on mastery at level-up.
- Existing full skill files in combat/cast/ are preserved by default so their custom
  mastery hooks, particles, sounds, and combo logic are never clobbered.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

# Hand-tuned/already-generated skill files owned by gen_combat_skills.py.
PRESERVED_EXISTING = frozenset({
    "power_slash",
    "flash_counter",
    "hekaton_slash",
    "slide_step",
    "spin_slash",
    "skywalker",
    "unbreakable",
})


@dataclass(frozen=True)
class SkillDef:
    id: str
    name: str
    jp_name: str
    line: str
    kind: str  # "leveled" or "evolve"
    role: str  # "melee", "spin", "parry", "dual_flurry", "dual_focus", "evasion", "air_jump", "defense", "sight", "buff"
    stm_cost: int
    cd_ticks: int
    stat_scale: str  # "str", "vit", "dex", "tec", "agi", "luc"
    stat_div: int = 3
    base_dmg: int = 6
    hit_count: int = 1
    reach: float = 2.7
    evolves_to: Optional[str] = None
    requires_dual_wield: bool = False
    exclusive_tag: Optional[str] = None
    synergy_from: Optional[str] = None
    synergy_bonus: int = 0
    variants: tuple[str, ...] = field(default_factory=tuple)


CANON_SKILLS: dict[str, SkillDef] = {
    # --- Leveled Enhancement Skills (do NOT evolve in canon) ---
    "power_slash": SkillDef(
        id="power_slash",
        name="Power Slash",
        jp_name="パワースラッシュ",
        line="sword_basic",
        kind="leveled",
        role="melee",
        stm_cost=12,
        cd_ticks=140,
        stat_scale="str",
        base_dmg=8,
    ),
    "unbreakable": SkillDef(
        id="unbreakable",
        name="Unbreakable",
        jp_name="アンブレイカブル",
        line="defense_basic",
        kind="leveled",
        role="defense",
        stm_cost=20,
        cd_ticks=600,
        stat_scale="vit",
        base_dmg=0,
    ),
    "ignition": SkillDef(
        id="ignition",
        name="Ignition",
        jp_name="イグニッション",
        line="buff_basic",
        kind="leveled",
        role="buff",
        stm_cost=18,
        cd_ticks=900,
        stat_scale="dex",
        base_dmg=0,
    ),
    # --- Parry Line (wiki pp. 33, 40, 52, 59, 70) ---
    "flash_counter": SkillDef(
        id="flash_counter",
        name="Flash Counter",
        jp_name="フラッシュカウンター",
        line="parry",
        kind="evolve",
        role="parry",
        stm_cost=10,
        cd_ticks=120,
        stat_scale="tec",
        base_dmg=7,
        evolves_to="just_parry",
    ),
    "just_parry": SkillDef(
        id="just_parry",
        name="Just Parry",
        jp_name="ジャストパリィ",
        line="parry",
        kind="evolve",
        role="parry",
        stm_cost=12,
        cd_ticks=110,
        stat_scale="tec",
        base_dmg=9,
        evolves_to="repel_counter",
    ),
    "repel_counter": SkillDef(
        id="repel_counter",
        name="Repel Counter",
        jp_name="レペルカウンター",
        line="parry",
        kind="evolve",
        role="parry",
        stm_cost=14,
        cd_ticks=120,
        stat_scale="tec",
        base_dmg=11,
        evolves_to="parrying_protect",
    ),
    "parrying_protect": SkillDef(
        id="parrying_protect",
        name="Parrying Protect",
        jp_name="パリングプロテクト",
        line="parry",
        kind="evolve",
        role="parry",
        stm_cost=16,
        cd_ticks=140,
        stat_scale="tec",
        base_dmg=12,
        evolves_to="setsunanomikiri",
    ),
    "setsunanomikiri": SkillDef(
        id="setsunanomikiri",
        name="Setsunanomikiri",
        jp_name="セツナノミキリ",
        line="parry",
        kind="evolve",
        role="parry",
        stm_cost=22,
        cd_ticks=220,
        stat_scale="tec",
        base_dmg=16,
    ),
    # --- Dual-Wield Flurry Line (wiki pp. 38, 62, 70) ---
    "rurusenbu": SkillDef(
        id="rurusenbu",
        name="Rurusenbu",
        jp_name="縷々閃舞",
        line="dual_flurry",
        kind="evolve",
        role="dual_flurry",
        stm_cost=16,
        cd_ticks=200,
        stat_scale="str",
        base_dmg=5,
        hit_count=3,
        evolves_to="hekaton_slash",
        requires_dual_wield=True,
    ),
    "hekaton_slash": SkillDef(
        id="hekaton_slash",
        name="Hekaton Slash",
        jp_name="百閃の剣",
        line="dual_flurry",
        kind="evolve",
        role="dual_flurry",
        stm_cost=20,
        cd_ticks=260,
        stat_scale="str",
        base_dmg=6,
        hit_count=4,
        evolves_to="spectrum_slash",
        requires_dual_wield=True,
        synergy_from="flash_counter",
        synergy_bonus=5,
    ),
    "spectrum_slash": SkillDef(
        id="spectrum_slash",
        name="Spectrum Slash",
        jp_name="虹光の斬閃",
        line="dual_flurry",
        kind="evolve",
        role="dual_flurry",
        stm_cost=24,
        cd_ticks=300,
        stat_scale="str",
        base_dmg=9,
        hit_count=7,
        requires_dual_wield=True,
    ),
    # --- Dual-Wield Focus Line (wiki pp. 18, 21, 33) ---
    "ichinen_iwagachi": SkillDef(
        id="ichinen_iwagachi",
        name="Ichinen Iwagachi",
        jp_name="一念岩穿",
        line="dual_focus",
        kind="evolve",
        role="dual_focus",
        stm_cost=14,
        cd_ticks=180,
        stat_scale="dex",
        base_dmg=7,
        hit_count=2,
        evolves_to="eiketsu_tensei",
        requires_dual_wield=True,
    ),
    "eiketsu_tensei": SkillDef(
        id="eiketsu_tensei",
        name="Eiketsu Tensei",
        jp_name="鋭結点睛",
        line="dual_focus",
        kind="evolve",
        role="dual_focus",
        stm_cost=16,
        cd_ticks=200,
        stat_scale="dex",
        base_dmg=9,
        hit_count=2,
        evolves_to="shining_sting",
        requires_dual_wield=True,
    ),
    "shining_sting": SkillDef(
        id="shining_sting",
        name="Shining Sting",
        jp_name="光差す輝道",
        line="dual_focus",
        kind="evolve",
        role="dual_focus",
        stm_cost=20,
        cd_ticks=240,
        stat_scale="dex",
        base_dmg=14,
        hit_count=1,
        reach=3.6,
        requires_dual_wield=True,
    ),
    # --- Evasion / Step & Formula Drift Line (wiki pp. 36, 39, 43, 47, 58, 69) ---
    "tap_step": SkillDef(
        id="tap_step",
        name="Tap Step",
        jp_name="タップステップ",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=8,
        cd_ticks=60,
        stat_scale="dex",
        base_dmg=0,
        evolves_to="slide_step",
    ),
    "slide_step": SkillDef(
        id="slide_step",
        name="Slide Step",
        jp_name="スライドステップ",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=10,
        cd_ticks=60,
        stat_scale="dex",
        base_dmg=0,
        evolves_to="slide_move",
    ),
    "slide_move": SkillDef(
        id="slide_move",
        name="Slide Move",
        jp_name="スライドムーブ",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=12,
        cd_ticks=70,
        stat_scale="dex",
        base_dmg=0,
        evolves_to="skate_foot",
    ),
    "skate_foot": SkillDef(
        id="skate_foot",
        name="Skate Foot",
        jp_name="スケートフット",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=14,
        cd_ticks=80,
        stat_scale="dex",
        base_dmg=0,
        evolves_to="drift_step",
    ),
    "drift_step": SkillDef(
        id="drift_step",
        name="Drift Step",
        jp_name="ドリフトステップ",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=16,
        cd_ticks=90,
        stat_scale="dex",
        base_dmg=0,
        evolves_to="formula_drift",
    ),
    "formula_drift": SkillDef(
        id="formula_drift",
        name="Formula Drift",
        jp_name="フォーミュラ・ドリフト",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=18,
        cd_ticks=120,
        stat_scale="agi",
        base_dmg=0,
        evolves_to="limit_over_accel",
    ),
    "limit_over_accel": SkillDef(
        id="limit_over_accel",
        name="Limit Over Accel",
        jp_name="リミットオーバー・アクセル",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=20,
        cd_ticks=180,
        stat_scale="agi",
        base_dmg=0,
        evolves_to="limit_break_race",
    ),
    "limit_break_race": SkillDef(
        id="limit_break_race",
        name="Limit Break Race",
        jp_name="リミットブレイク・レェス",
        line="evasion",
        kind="evolve",
        role="evasion",
        stm_cost=24,
        cd_ticks=240,
        stat_scale="agi",
        base_dmg=0,
    ),
    # --- Spin Slash Line (wiki pp. 7, 34, 38, 64, 67–68) ---
    "spin_slash": SkillDef(
        id="spin_slash",
        name="Spin Slash",
        jp_name="スピンスラッシュ",
        line="spin",
        kind="evolve",
        role="spin",
        stm_cost=10,
        cd_ticks=120,
        stat_scale="str",
        base_dmg=6,
        reach=3.2,
        evolves_to="rush_slash",
    ),
    "rush_slash": SkillDef(
        id="rush_slash",
        name="Rush Slash",
        jp_name="ラッシュスラッシュ",
        line="spin",
        kind="evolve",
        role="spin",
        stm_cost=14,
        cd_ticks=140,
        stat_scale="str",
        base_dmg=7,
        hit_count=2,
        reach=3.2,
        evolves_to="mugen_renzan",
    ),
    "mugen_renzan": SkillDef(
        id="mugen_renzan",
        name="Mugen Renzan",
        jp_name="無尽連斬",
        line="spin",
        kind="evolve",
        role="spin",
        stm_cost=18,
        cd_ticks=180,
        stat_scale="str",
        base_dmg=9,
        hit_count=3,
        reach=3.5,
        evolves_to="juoumujin",
    ),
    "juoumujin": SkillDef(
        id="juoumujin",
        name="Juoumujin",
        jp_name="獣鏖無尽",
        line="spin",
        kind="evolve",
        role="spin",
        stm_cost=24,
        cd_ticks=220,
        stat_scale="str",
        base_dmg=13,
        hit_count=4,
        reach=3.8,
    ),
    # --- Air Jump / Skywalker Line (wiki pp. 35, 60, 62, 64) ---
    "best_step": SkillDef(
        id="best_step",
        name="Best Step",
        jp_name="ベストステップ",
        line="air_jump",
        kind="evolve",
        role="air_jump",
        stm_cost=8,
        cd_ticks=80,
        stat_scale="agi",
        base_dmg=0,
        evolves_to="moon_jumper",
    ),
    "moon_jumper": SkillDef(
        id="moon_jumper",
        name="Moon Jumper",
        jp_name="ムーンジャンパー",
        line="air_jump",
        kind="evolve",
        role="air_jump",
        stm_cost=10,
        cd_ticks=100,
        stat_scale="agi",
        base_dmg=0,
        evolves_to="skywalker",
    ),
    "skywalker": SkillDef(
        id="skywalker",
        name="Skywalker",
        jp_name="スカイウォーカー",
        line="air_jump",
        kind="evolve",
        role="air_jump",
        stm_cost=15,
        cd_ticks=240,
        stat_scale="agi",
        base_dmg=0,
        evolves_to="flit_float",
    ),
    "flit_float": SkillDef(
        id="flit_float",
        name="Flit Float",
        jp_name="フリットフロート",
        line="air_jump",
        kind="evolve",
        role="air_jump",
        stm_cost=14,
        cd_ticks=140,
        stat_scale="agi",
        base_dmg=0,
        evolves_to="hermes_boots",
    ),
    "hermes_boots": SkillDef(
        id="hermes_boots",
        name="Hermes Boots",
        jp_name="ヘルメスブート",
        line="air_jump",
        kind="evolve",
        role="air_jump",
        stm_cost=18,
        cd_ticks=220,
        stat_scale="agi",
        base_dmg=0,
        evolves_to="dione_assistance",
    ),
    "dione_assistance": SkillDef(
        id="dione_assistance",
        name="Dione's Assistance",
        jp_name="ディオーネーの神助",
        line="air_jump",
        kind="evolve",
        role="air_jump",
        stm_cost=22,
        cd_ticks=280,
        stat_scale="agi",
        base_dmg=0,
    ),
    # --- Guardian Heart Line (wiki pp. 23, 37) ---
    "guardian_heart": SkillDef(
        id="guardian_heart",
        name="Guardian Heart",
        jp_name="ガーディアンハート",
        line="guardian",
        kind="evolve",
        role="defense",
        stm_cost=14,
        cd_ticks=300,
        stat_scale="vit",
        base_dmg=0,
        evolves_to="spirit_of_guardian",
    ),
    "spirit_of_guardian": SkillDef(
        id="spirit_of_guardian",
        name="Spirit of Guardian",
        jp_name="スピリット・オブ・ガーディアン",
        line="guardian",
        kind="evolve",
        role="defense",
        stm_cost=18,
        cd_ticks=340,
        stat_scale="vit",
        base_dmg=0,
    ),
    # --- Moment Sight Line (wiki pp. 25, 28, 66) ---
    "moment_sight": SkillDef(
        id="moment_sight",
        name="Moment Sight",
        jp_name="瞬刻視界",
        line="sight",
        kind="evolve",
        role="sight",
        stm_cost=12,
        cd_ticks=240,
        stat_scale="tec",
        base_dmg=0,
        evolves_to="quantum_gaze",
    ),
    "quantum_gaze": SkillDef(
        id="quantum_gaze",
        name="Quantum Gaze",
        jp_name="真界観測眼",
        line="sight",
        kind="evolve",
        role="sight",
        stm_cost=16,
        cd_ticks=300,
        stat_scale="tec",
        base_dmg=0,
        evolves_to="chronotachysia",
    ),
    "chronotachysia": SkillDef(
        id="chronotachysia",
        name="Chronotachysia",
        jp_name="永劫の眼",
        line="sight",
        kind="evolve",
        role="sight",
        stm_cost=20,
        cd_ticks=400,
        stat_scale="tec",
        base_dmg=0,
    ),
    # --- Synthesized (Pruning / 剪定) Canon Skills (wiki pp. 14–15, 19, 49) ---
    "airgetlam": SkillDef(
        id="airgetlam",
        name="Airgetlám",
        jp_name="アガートラム",
        line="pruned",
        kind="evolve",
        role="melee",
        stm_cost=16,
        cd_ticks=180,
        stat_scale="luc",
        stat_div=2,
        base_dmg=10,
        reach=2.9,
    ),
    "climax_boost": SkillDef(
        id="climax_boost",
        name="Climax Boost",
        jp_name="クライマックス・ブースト",
        line="pruned",
        kind="leveled",
        role="buff",
        stm_cost=22,
        cd_ticks=600,
        stat_scale="str",
        base_dmg=0,
    ),
    "hate_trample": SkillDef(
        id="hate_trample",
        name="Hate Trample",
        jp_name="ヘイト・トランプル",
        line="pruned",
        kind="leveled",
        role="melee",
        stm_cost=16,
        cd_ticks=180,
        stat_scale="str",
        base_dmg=11,
        reach=3.0,
    ),
    "sengokuburai": SkillDef(
        id="sengokuburai",
        name="Sengokuburai",
        jp_name="戦極武頼",
        line="pruned",
        kind="evolve",
        role="buff",
        stm_cost=18,
        cd_ticks=360,
        stat_scale="str",
        base_dmg=0,
    ),
    "knock_actor": SkillDef(
        id="knock_actor",
        name="Knock Actor",
        jp_name="ノックアクター",
        line="pruned",
        kind="evolve",
        role="melee",
        stm_cost=15,
        cd_ticks=160,
        stat_scale="str",
        base_dmg=10,
        reach=2.8,
    ),
}


# Signature modular anime VFX preset per canon & pruned skill (defined in tools/vfx_catalog.json)
SKILL_VFX_MAP: dict[str, str] = {
    # Parry line
    "just_parry": "just_parry",
    "repel_counter": "just_parry",
    "parrying_protect": "just_parry",
    "setsunanomikiri": "setsunanomikiri",
    # Dual-wield flurry & focus lines
    "rurusenbu": "rurusenbu",
    "spectrum_slash": "spectrum_slash",
    "ichinen_iwagachi": "ichinen_iwagachi",
    "eiketsu_tensei": "ichinen_iwagachi",
    "shining_sting": "ichinen_iwagachi",
    # Spin / rush slash line
    "rush_slash": "juoumujin",
    "mugen_renzan": "juoumujin",
    "juoumujin": "juoumujin",
    # Evasion / Formula Drift line
    "tap_step": "formula_drift",
    "slide_move": "formula_drift",
    "skate_foot": "formula_drift",
    "drift_step": "formula_drift",
    "formula_drift": "formula_drift",
    "limit_over_accel": "formula_drift",
    "limit_break_race": "formula_drift",
    # Air jump / Skywalker line
    "best_step": "skywalker_ring",
    "moon_jumper": "skywalker_ring",
    "flit_float": "skywalker_ring",
    "hermes_boots": "skywalker_ring",
    "dione_assistance": "skywalker_ring",
    # Sight / perception line
    "moment_sight": "moment_sight",
    "quantum_gaze": "moment_sight",
    "chronotachysia": "moment_sight",
    # Defense / Guardian line
    "guardian_heart": "guardian_aegis",
    "spirit_of_guardian": "guardian_aegis",
    # Buff & Pruned skills
    "ignition": "climax_aura",
    "climax_boost": "climax_aura",
    "sengokuburai": "climax_aura",
    "airgetlam": "airgetlam_strike",
    "knock_actor": "airgetlam_strike",
    "hate_trample": "airgetlam_strike",
}


def render_mcfunction(skill: SkillDef) -> str:
    """Emit a playable, deterministic .mcfunction file for a canon-aligned skill."""
    lines = [
        "# GENERATED by tools/gen_canon_lines.py: edit that, not this file.",
        f"# Canon: {skill.name} ({skill.jp_name}) | line={skill.line} | kind={skill.kind}",
    ]
    if skill.exclusive_tag:
        lines.append(
            f'execute unless entity @s[tag={skill.exclusive_tag}] run return run '
            f'tellraw @s {{"text":"[SLF] {skill.name} requires {skill.exclusive_tag}.","color":"red"}}'
        )
    if skill.requires_dual_wield:
        lines.append(
            'execute unless predicate slf:dual/mainhand_weapon run return run '
            'tellraw @s {"text":"[SLF] Requires dual-wield weapons.","color":"red"}'
        )
        lines.append(
            'execute unless predicate slf:dual/offhand_weapon run return run '
            'tellraw @s {"text":"[SLF] Requires dual-wield weapons.","color":"red"}'
        )
    lines.extend([
        f'execute if entity @s[gamemode=!creative] unless score @s slf.stm matches {skill.stm_cost}.. '
        f'run return run tellraw @s {{"text":"[SLF] Not enough Stamina (needs {skill.stm_cost} STM).","color":"red"}}',
        f"execute if entity @s[gamemode=!creative] run scoreboard players remove @s slf.stm {skill.stm_cost}",
        "execute if entity @s[gamemode=!creative] run scoreboard players set @s slf.stm_w 25",
        f"scoreboard players set #cd slf.tmp {skill.cd_ticks}",
        "function slf:combat/apply_tec_cd",
        "scoreboard players operation @s slf.skill_cd = #cd slf.tmp",
        f'tellraw @s ["",{{"text":"[Skill] ","color":"gold"}},{{"text":"{skill.name}!","color":"#FFB84D","bold":true}}]',
    ])
    if skill.kind == "evolve" and skill.evolves_to:
        lines.append(f"function slf:combat/canon_mastery/{skill.id}")
    lines.extend([
    ])

    if skill.base_dmg > 0:
        lines.extend([
            f"scoreboard players set #dmg slf.tmp {skill.base_dmg}",
            f"scoreboard players operation #s slf.tmp = @s slf.stat.{skill.stat_scale}",
            f"scoreboard players set #div slf.tmp {skill.stat_div}",
            "scoreboard players operation #s slf.tmp /= #div slf.tmp",
            "execute if score #s slf.tmp matches 1.. run scoreboard players operation #dmg slf.tmp += #s slf.tmp",
        ])
        if skill.synergy_from and skill.synergy_bonus:
            lines.append(
                f"execute if score @s slf.chain_win matches 1.. run scoreboard players add #dmg slf.tmp {skill.synergy_bonus}"
            )
            lines.append(
                f'execute if score @s slf.chain_win matches 1.. run tellraw @s '
                f'["",{{"text":"[Combo Synergy!] ","color":"gold","bold":true}},'
                f'{{"text":"+{skill.synergy_bonus} bonus from {skill.synergy_from}!","color":"yellow"}}]'
            )
        lines.append("execute store result storage slf:combat hit.dmg int 1 run scoreboard players get #dmg slf.tmp")

    vfx_preset = SKILL_VFX_MAP.get(skill.id)
    if vfx_preset:
        lines.append(f"execute at @s rotated ~ 0 run function slf:vfx/{vfx_preset}")

    # Role-specific live in-game feedback and actual hit/effect execution
    if skill.role in ("melee", "spin", "dual_flurry", "dual_focus"):
        lines.append("swing @s mainhand")
        if skill.requires_dual_wield:
            lines.append("swing @s offhand")
        sound = "minecraft:entity.player.attack.sweep" if skill.role != "dual_focus" else "minecraft:entity.player.attack.crit"
        lines.append(f"playsound {sound} player @a ~ ~ ~ 1.0 1.0")
        lines.append("execute anchored eyes positioned ^ ^-0.2 ^2.2 run particle minecraft:sweep_attack ~ ~ ~ 0.9 0.2 0.9 0 4 force")
        lines.append("tag @s add slf.cast_me")
        for _ in range(max(1, skill.hit_count)):
            lines.append(
                f"execute anchored eyes positioned ^ ^-0.9 ^2.2 as @e[type=!#slf:not_struck,tag=!slf.cast_me,tag=!slf.npc,distance=..{skill.reach}] at @s run function slf:combat/deal_dmg with storage slf:combat hit"
            )
        lines.append("tag @s remove slf.cast_me")
    elif skill.role == "parry":
        lines.append("playsound minecraft:item.shield.block player @a ~ ~ ~ 1.0 1.25")
        lines.append("effect give @s minecraft:resistance 1 3 true")
        lines.append("execute anchored eyes positioned ^ ^-0.1 ^1.4 run particle minecraft:crit ~ ~ ~ 0.4 0.3 0.4 0.1 10 force")
        lines.append("tag @s add slf.cast_me")
        lines.append(
            f"execute anchored eyes positioned ^ ^-0.9 ^2.2 as @e[type=!#slf:not_struck,tag=!slf.cast_me,tag=!slf.npc,distance=..{skill.reach}] at @s run function slf:combat/deal_dmg with storage slf:combat hit"
        )
        lines.append("tag @s remove slf.cast_me")
    elif skill.role == "evasion":
        lines.append("playsound minecraft:entity.breeze.slide player @a ~ ~ ~ 0.9 1.35")
        lines.append("effect give @s minecraft:resistance 1 4 true")
        lines.append("effect give @s minecraft:speed 2 2 true")
        lines.append("particle minecraft:cloud ~ ~0.3 ~ 0.4 0.1 0.4 0.08 12 force")
        steps = 4 if skill.id in ("formula_drift", "limit_over_accel", "limit_break_race") else 3
        for _ in range(steps):
            lines.append("execute if block ^ ^ ^1 #minecraft:air if block ^ ^1 ^1 #minecraft:air run tp @s ^ ^ ^1")
    elif skill.role == "air_jump":
        lines.append("playsound minecraft:entity.breeze.jump player @a ~ ~ ~ 0.9 1.2")
        lines.append("effect give @s minecraft:levitation 1 1 true")
        lines.append("effect give @s minecraft:slow_falling 3 0 true")
        lines.append("particle minecraft:cloud ~ ~0.1 ~ 0.5 0.1 0.5 0.05 14 force")
    elif skill.role == "defense":
        lines.append("playsound minecraft:item.armor.equip_netherite player @a ~ ~ ~ 1.0 0.9")
        lines.append("effect give @s minecraft:resistance 6 1 true")
        lines.append("effect give @s minecraft:absorption 8 1 true")
        lines.append("particle minecraft:enchant ~ ~1 ~ 0.6 0.6 0.6 0.3 18 force")
    elif skill.role == "sight":
        lines.append("playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 0.7 1.6")
        lines.append("effect give @s minecraft:night_vision 10 0 true")
        lines.append("effect give @s minecraft:speed 4 0 true")
        lines.append("execute as @e[type=!#slf:not_struck,tag=!slf.npc,distance=..16] run effect give @s minecraft:glowing 4 0 true")
        lines.append("particle minecraft:end_rod ~ ~1.5 ~ 0.4 0.3 0.4 0.02 10 force")
    elif skill.role == "buff":
        lines.append("playsound minecraft:item.firecharge.use player @a ~ ~ ~ 0.8 1.2")
        lines.append("effect give @s minecraft:strength 30 0 true")
        lines.append("effect give @s minecraft:speed 30 1 true")
        lines.append("particle minecraft:flame ~ ~1 ~ 0.4 0.5 0.4 0.04 16 force")

    return "\n".join(lines) + "\n"


def render_evolve_on_levelup() -> str:
    """Emit the canon level-up evolution hook (skills only evolve when you level up)."""
    lines = [
        "# GENERATED by tools/gen_canon_lines.py: edit that, not this file.",
        "# Canon rule (wiki p. 1): Skills only evolve at the moment the player levels up.",
        "# Call this function when a player gains a level if their skill mastery tag is ready:",
    ]
    for skill in CANON_SKILLS.values():
        if skill.kind == "evolve" and skill.evolves_to:
            nxt = CANON_SKILLS[skill.evolves_to]
            lines.append(
                f"execute if entity @s[tag=slf.skill.{skill.id},tag=slf.ready.{skill.id}] run function slf:combat/evolve_step_{skill.id}"
            )
            lines.append(
                f"#   -> {skill.name} ({skill.jp_name}) => {nxt.name} ({nxt.jp_name})"
            )
    return "\n".join(lines) + "\n"



# Scoreboard SXP objective mapping for the 5 original evolving skills (uses existing slf.sxp.*)
EVOLVING_SXP_MAP: dict[str, int] = {
    "spin_slash": 2,
    "hekaton_slash": 3,
    "slide_step": 7,
    "flash_counter": 8,
    "skywalker": 10,
}
EVOLVE_MASTERY_THRESHOLD = 10


def canon_slot_ids() -> dict[str, int]:
    """Deterministic /trigger slf.skill IDs (60..99) for all non-preserved canon & pruned skills."""
    ids: dict[str, int] = {}
    cur = 60
    for sid in CANON_SKILLS:
        if sid not in PRESERVED_EXISTING:
            ids[sid] = cur
            cur += 1
    return ids


def render_canon_load() -> str:
    return "\n".join([
        "# GENERATED by tools/gen_canon_lines.py: edit that, not this file.",
        "scoreboard objectives add slf.canon_sxp dummy",
    ]) + "\n"


def render_evolve_step(skill: SkillDef, nxt: SkillDef) -> str:
    """Emit the actual evolution transition function called on level-up."""
    lines = [
        "# GENERATED by tools/gen_canon_lines.py: edit that, not this file.",
        f"# Canon Evolution (at level-up): {skill.name} ({skill.jp_name}) -> {nxt.name} ({nxt.jp_name})",
        f"tag @s remove slf.skill.{skill.id}",
        f"tag @s remove slf.ready.{skill.id}",
        f"tag @s add slf.skill.{nxt.id}",
        "playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.9 1.15",
        "particle minecraft:totem_of_undying ~ ~1 ~ 0.6 0.6 0.6 0.2 24 force",
        f'tellraw @s ["",{{"text":"[Skill Evolution!] ","color":"gold","bold":true}},'
        f'{{"text":"{skill.name}","color":"gray"}},{{"text":" → ","color":"white"}},'
        f'{{"text":"{nxt.name} ({nxt.jp_name})","color":"aqua","bold":true}}]',
    ]
    return "\n".join(lines) + "\n"


def render_canon_mastery(skill_id: str, sxp_idx: Optional[int] = None) -> str:
    """Emit canon mastery tracker (marks slf.ready.<id> instead of leveling up)."""
    skill = CANON_SKILLS[skill_id]
    nxt_name = CANON_SKILLS[skill.evolves_to].name if skill.evolves_to else "Next Form"
    obj = f"slf.sxp.{sxp_idx}" if sxp_idx is not None else "slf.canon_sxp"
    lines = [
        "# GENERATED by tools/gen_canon_lines.py: edit that, not this file.",
        f"# Canon mastery for evolving skill {skill.name} ({skill.jp_name}): waits for level-up to evolve.",
        f"execute if entity @s[tag=slf.ready.{skill_id}] run return 0",
        f"scoreboard players add @s {obj} 1",
        f"execute if score @s slf.stat.tec matches 20.. run scoreboard players add @s {obj} 1",
        f"execute if score @s {obj} matches {EVOLVE_MASTERY_THRESHOLD}.. run tag @s add slf.ready.{skill_id}",
        f"execute if score @s {obj} matches {EVOLVE_MASTERY_THRESHOLD}.. run tellraw @s "
        f'["",{{"text":"[Standby] ","color":"gold","bold":true}},'
        f'{{"text":"{skill.name} mastered! Evolves into {nxt_name} on next level-up.","color":"yellow"}}]',
    ]
    if sxp_idx is None:
        lines.append(
            f"execute if score @s {obj} matches {EVOLVE_MASTERY_THRESHOLD}.. run scoreboard players set @s {obj} 0"
        )
    return "\n".join(lines) + "\n"


def render_canon_dispatch() -> str:
    """Dispatch /trigger slf.skill IDs 60..99 to canon & pruned cast functions."""
    lines = [
        "# GENERATED by tools/gen_canon_lines.py: edit that, not this file.",
        "# Dispatches canon & pruned active skills (IDs 60..99) including Loadout Slots 1-4.",
    ]
    for sid, num in canon_slot_ids().items():
        lines.append(f"execute if score #act slf.tmp matches {num} run return run function slf:combat/cast/{sid}")
    return "\n".join(lines) + "\n"


def render_canon_menu() -> str:
    """Compact single-line Loadout entries for owned canon/pruned skills + Gardener/Scrolls/Standby bar."""
    lines = [
        "# GENERATED by tools/gen_canon_lines.py: edit that, not this file.",
    ]
    for sid, num in canon_slot_ids().items():
        sk = CANON_SKILLS[sid]
        hover = f"Cast {sk.name} ({sk.jp_name}) · {sk.stm_cost} STM · {sk.stat_scale.upper()}"
        lines.append(
            f'execute if entity @s[tag=slf.skill.{sid}] run tellraw @s '
            f'["",{{"text":" [{sk.name}] ","color":"#7CE8FF","bold":true,'
            f'"click_event":{{"action":"run_command","command":"/trigger slf.skill set {num}"}},'
            f'"hover_event":{{"action":"show_text","value":"{hover}"}}}},'
            f'{{"text":"[S1]","color":"dark_gray","click_event":{{"action":"run_command","command":"/trigger slf.skill set {100 + num}"}},'
            f'"hover_event":{{"action":"show_text","value":"Equip {sk.name} to Slot 1"}}}},'
            f'{{"text":" {sk.stm_cost} STM · {sk.stat_scale.upper()}","color":"gray"}}]'
        )
    lines.append(
        'tellraw @s ["",{"text":"Canon: ","color":"gray"},'
        '{"text":"[Skill Gardener] ","color":"gold","bold":true,"click_event":{"action":"run_command","command":"/trigger slf.prune set 1"},"hover_event":{"action":"show_text","value":"Open Skill Synthesis / Pruning (特技剪定所)"}},'
        '{"text":"[Skill Scrolls] ","color":"aqua","bold":true,"click_event":{"action":"run_command","command":"/trigger slf.scrolls set 1"},"hover_event":{"action":"show_text","value":"Browse Skill Scrolls (秘伝書)"}},'
        '{"text":"[Standby]","color":"yellow","bold":true,"click_event":{"action":"run_command","command":"/trigger slf.scrolls set 2"},"hover_event":{"action":"show_text","value":"Check mastered skills awaiting level-up (昇華)"}}]'
    )
    return "\n".join(lines) + "\n"


def generate_canon_evolution_support(combat_dir: Path) -> list[Path]:
    """Generate evolve_step_<id>, canon_mastery/<id>, canon_load, canon_dispatch, canon_menu."""
    written: list[Path] = []
    for name, content in (
        ("canon_load.mcfunction", render_canon_load()),
        ("canon_dispatch.mcfunction", render_canon_dispatch()),
        ("canon_menu.mcfunction", render_canon_menu()),
    ):
        p = combat_dir / name
        p.write_text(content, encoding="utf-8")
        written.append(p)

    mastery_dir = combat_dir / "canon_mastery"
    mastery_dir.mkdir(parents=True, exist_ok=True)
    for skill in CANON_SKILLS.values():
        if skill.kind == "evolve" and skill.evolves_to:
            nxt = CANON_SKILLS[skill.evolves_to]
            ep = combat_dir / f"evolve_step_{skill.id}.mcfunction"
            ep.write_text(render_evolve_step(skill, nxt), encoding="utf-8")
            written.append(ep)
            mp = mastery_dir / f"{skill.id}.mcfunction"
            mp.write_text(render_canon_mastery(skill.id, EVOLVING_SXP_MAP.get(skill.id)), encoding="utf-8")
            written.append(mp)
    return written


def generate_all(out_dir: Path, preserve_existing: bool = True) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for skill in CANON_SKILLS.values():
        path = out_dir / f"{skill.id}.mcfunction"
        if preserve_existing and skill.id in PRESERVED_EXISTING and path.exists():
            continue
        path.write_text(render_mcfunction(skill), encoding="utf-8")
        written.append(path)

    evolve_path = out_dir.parent / "canon_evolve_on_levelup.mcfunction"
    evolve_path.write_text(render_evolve_on_levelup(), encoding="utf-8")
    written.append(evolve_path)
    if out_dir.name == "cast":
        written.extend(generate_canon_evolution_support(out_dir.parent))
    return written


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "data_pack" / "data" / "slf" / "function" / "combat" / "cast"
    files = generate_all(target, preserve_existing=True)
    print(f"Generated {len(files)} canon-aligned .mcfunction files (preserving {len(PRESERVED_EXISTING)} existing skills) in {target}")
