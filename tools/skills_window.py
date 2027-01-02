"""The holographic Skills window, after the SKILL tab in the series (tools/ui/skills_panel.py).

    slf:menu/skills/mine         shows the player's Skills panel (Active, Hybrid, Synthesized, Passive,
                                 Standby evolutions, and Skill Scrolls) with zebra-striped dark rows,
                                 gold highlight rows, and ????? placeholders for undiscovered slots.

Uses the same 256 px Holo frame, chamfered cyan corners, left vertical tab strip, and bitmap-font bands as
tools/status_window.py so switching between STATUS and SKILLS feels like one seamless interface.
"""
from __future__ import annotations

import json, unicodedata
from pathlib import Path
from PIL import Image

from gen_shop import Fonts, Line, snbt
from ui import skills_panel as art, talk

CYAN = "#B8EEFF"
SOFT = "#86A6C0"
WHITE = "#EAF4FA"
GOLD = "#FFE066"
MINT = "#8CFFB8"
DIM_CYAN = "#5D9BB8"
DARK_INK = "#141824"
UP = 4


def _clean(text: str) -> str:
    """Keep every character inside Jersey15-Regular.ttf (talk.py's font) so no tofu boxes ever appear."""
    repl = {
        "→": "->", "·": "/", "★": "*", "▲": "^", "•": "-", "—": "-", "–": "-",
        "’": "'", "‘": "'", "“": '"', "”": '"', "×": "x",
    }
    for k, v in repl.items():
        text = text.replace(k, v)
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    miss = talk.missing(text)
    if miss:
        for ch in miss:
            text = text.replace(ch, "")
    return text


def _fit(text: str, style: str, max_px: float) -> str:
    text = _clean(text)
    if talk.width(text, style) <= max_px:
        return text
    ell = "..."
    while text and talk.width(text + ell, style) > max_px:
        text = text[:-1].rstrip()
    return text + ell


def _trigger(objective: str, n: int) -> dict:
    return {"click_event": {"action": "run_command", "command": f"trigger {objective} set {n}"}}


def _tip(text) -> dict:
    return {"hover_event": {"action": "show_text", "value": text}}


def _add_tab_hits(lines: list[Line], y_top: int) -> None:
    """Add clickable invisible hit-boxes over non-active tabs (STATUS, CLASS, QUESTS) in the left strip."""
    tab_targets = ((art.TABS[0], "Status", 1), (art.TABS[2], "Class", 5), (art.TABS[3], "Quests", 10))
    for i, line in enumerate(lines):
        y0 = y_top + 9 * i + UP
        for (_, top, bottom), label, code in tab_targets:
            if y0 + 9 > top and y0 < bottom:
                line.picture("tab", Image.new("RGBA", (18, 9)), 4, **_trigger("slf.menu", code), **_tip(label))


def _band_lines(f: Fonts, n: int, y_top: int, pic_name: str, pic: Image.Image) -> list[Line]:
    lines = [Line(f, art.WIDTH) for _ in range(n)]
    lines[0].picture(pic_name, pic, up=UP)
    _add_tab_hits(lines, y_top)
    return lines


def _say(lines: list[Line], y: float, text: str, x: float, color: str, style: str = "text", **more) -> None:
    i = max(0, min(len(lines) - 1, int((y - UP) // 9)))
    lines[i].say(_clean(text), x, color, style, y - 11 - 9 * i, **more)


def _row_bg_parts(f: Fonts, idx: int, style: str) -> list:
    """Background tile components for row idx (using Line.picture so 256 px splits cleanly into <=150 px tiles),
    ending with cursor reset to x = 0 so foreground text overlays cleanly on top."""
    tag = f"r{idx}" if idx >= 0 else "more"
    line = Line(f, art.WIDTH)
    line.picture(f"{tag}_{style}", art.row(idx, style), up=UP)
    if 0 <= idx < art.ROWS:
        y0 = art.HEAD + idx * art.ROW + UP
        for (_, top, bottom), label, code in ((art.TABS[0], "Status", 1), (art.TABS[2], "Class", 5), (art.TABS[3], "Quests", 10)):
            if y0 + 9 > top and y0 < bottom:
                line.picture("tab", Image.new("RGBA", (18, 9)), 4, **_trigger("slf.menu", code), **_tip(label))
    line.to(0)
    return line.out


def _row_fg(f: Fonts, left_text: str, left_color: str, right_text: str = "", right_color: str = SOFT,
            badge: tuple[str, str, tuple, tuple] | None = None, hover: str = "") -> list:
    """Foreground (optional anime pill badge + left-aligned name + right-aligned meta) for a 256 x 18 row."""
    lines = [Line(f, art.WIDTH), Line(f, art.WIDTH)]
    extra = _tip(hover) if hover else {}
    x_name = art.LEFT
    if badge:
        bkey, blabel, bfill, bedge = badge
        bw = max(24, int(talk.width(blabel, "tiny") + 8))
        pic = art.pill(bw, bfill, bedge)
        lines[0].picture(f"badge_{bkey}", pic, x_name, up=0, **extra)
        bx = x_name + (bw - talk.width(blabel, "tiny")) / 2
        _say(lines, 13.5, blabel, bx, DARK_INK, "tiny", **extra)
        x_name += bw + 5
    right_clean = _clean(right_text)
    rw = talk.width(right_clean, "small") if right_clean else 0
    max_left = (art.RIGHT - rw - 6) - x_name if right_clean else (art.RIGHT - x_name)
    name_clean = _fit(left_text, "text", max(40, max_left))
    _say(lines, 14, name_clean, x_name, left_color, "text", **extra)
    if right_clean:
        _say(lines, 14, right_clean, art.RIGHT - rw, right_color, "small", **extra)
    return [c for l in lines for c in l.end()]


def in_a_fight(sdef) -> tuple[str, list[str]]:
    """What a skill really costs and which stats it scales with. The first twelve are played by gen_combat_skills.py, which has its own numbers."""
    import gen_combat_skills as combat                      # (here: it imports gen_menu, which imports this file)
    for row in combat.SKILLS:
        if row[0] < 60 and row[3] == f"slf.skill.{sdef.id}": return f"{row[6]} {row[5].upper()}", row[9].split(" · ")
    return f"{sdef.stm_cost} STM", [sdef.stat_scale.upper()]


def build(skills_fn: Path, fn, tools_dir: Path, names: dict, effects: dict, by_key: dict,
          ui_learn: int, scrolls_btn: dict, back_btn: dict) -> dict[Path, bytes]:
    """Generate all slf:menu/skills/mine* functions and the slf:skills bitmap font."""
    import gen_canon_lines
    prune_recipes = json.loads((tools_dir / "prune_recipes.json").read_text(encoding="utf-8"))
    scrolls = json.loads((tools_dir / "skill_scrolls.json").read_text(encoding="utf-8"))
    pruned_ids = {rec["output"] for rec in prune_recipes}
    canon_ids = set(gen_canon_lines.CANON_SKILLS)

    f = Fonts("skills")
    out: dict[Path, bytes] = {}
    flat = lambda lines: [c for l in lines for c in l.end()]

    # -- Header band (256 x 36, 4 lines)
    head_lines = _band_lines(f, 4, 0, "head", art.head())
    _say(head_lines, 18, "SKILLS", art.LEFT, CYAN, "big", italic=True)
    _say(head_lines, 18, "SHANGRI-LA FRONTIER", art.RIGHT - talk.width("SHANGRI-LA FRONTIER", "tiny"), SOFT, "tiny")
    _say(head_lines, 29, "Active / Hybrid / Passive / Standby", art.LEFT, SOFT, "small")
    head_parts = flat(head_lines)

    # -- Footer band (256 x 27, 3 lines, no trailing newline)
    foot_lines = _band_lines(f, 3, art.HEIGHT - art.FOOT, "foot", art.foot())
    hint = "Click left tabs to switch pages"
    hx = (art.LEFT + art.RIGHT - talk.width(hint, "small")) / 2
    _say(foot_lines, 14, hint, hx, SOFT, "small")
    foot_parts = flat(foot_lines)[:-1]

    # -- Pre-build row background component lists (rows 0..7 + overflow -1, across 4 styles)
    bg_parts: dict[tuple[int, str], list] = {}
    for idx in (*range(art.ROWS), -1):
        for st in art.ROW_STYLES:
            bg_parts[(idx, st)] = _row_bg_parts(f, idx, st)

    # -- Pure NBT row pusher (zero macros!): combines s.bg[] + s.fg[] into s.c[-1].extra
    out[skills_fn / "push_row.mcfunction"] = fn([
        "# Appends one 256 x 18 Holo row (s.bg + s.fg) to storage slf:menu s.c.",
        "data modify storage slf:menu s.line set from storage slf:menu s.bg",
        "data modify storage slf:menu s.line append from storage slf:menu s.fg[]",
        'data modify storage slf:menu s.c append value {text:"",extra:[]}',
        "data modify storage slf:menu s.c[-1].extra set from storage slf:menu s.line",
    ])

    def _write_adder(name: str, style_for):
        lines = [f"# Selects the {name} row background for #row slf.tmp, pushes the row, and increments #row."]
        for idx in range(art.ROWS):
            st = style_for(idx)
            lines.append(f"execute if score #row slf.tmp matches {idx} run data modify storage slf:menu s.bg set value {snbt(bg_parts[(idx, st)])}")
        if name == "zebra":
            lines += [
                "execute if score #row slf.tmp matches 8.. run scoreboard players operation #par slf.tmp = #row slf.tmp",
                "execute if score #row slf.tmp matches 8.. run scoreboard players set #two slf.tmp 2",
                "execute if score #row slf.tmp matches 8.. run scoreboard players operation #par slf.tmp %= #two slf.tmp",
                f"execute if score #row slf.tmp matches 8.. if score #par slf.tmp matches 0 run data modify storage slf:menu s.bg set value {snbt(bg_parts[(-1, 'dark')])}",
                f"execute if score #row slf.tmp matches 8.. if score #par slf.tmp matches 1 run data modify storage slf:menu s.bg set value {snbt(bg_parts[(-1, 'alt')])}",
            ]
        else:
            st = style_for(0)
            lines.append(f"execute if score #row slf.tmp matches 8.. run data modify storage slf:menu s.bg set value {snbt(bg_parts[(-1, st)])}")
        lines += [
            "function slf:menu/skills/push_row",
            "scoreboard players add #row slf.tmp 1",
        ]
        out[skills_fn / f"add_{name}.mcfunction"] = fn(lines)

    _write_adder("zebra", lambda i: "dark" if i % 2 == 0 else "alt")
    _write_adder("gold", lambda _i: "gold")
    _write_adder("scroll", lambda _i: "scroll")

    # -- Unknown / undiscovered slot filler ("?????") so the panel always fills all 8 tab-strip rows cleanly
    unknown_fg = _row_fg(f, "?????", DIM_CYAN, "", SOFT, hover="Undiscovered skill slot")
    out[skills_fn / "pad_unknown.mcfunction"] = fn([
        "# Pads remaining slots up to 8 rows with anime-style '?????' entries so the left tab strip stays full.",
        f"data modify storage slf:menu s.fg set value {snbt(unknown_fg)}",
        "function slf:menu/skills/add_zebra",
        f"execute if score #row slf.tmp matches ..{art.ROWS - 1} run function slf:menu/skills/pad_unknown",
    ])

    # -- Main builder: slf:menu/skills/mine.mcfunction
    mine = [
        "# Opens the holographic Skills window (My Skills): Active, Hybrid, Synthesized, Passive, Standby, and Skill Scrolls.",
        "execute unless entity @s[tag=slf.class_chosen] run return run dialog show @s slf:menu/no_class",
        "function slf:player/init_scores",
        "execute if score @s slf.talk matches 1.. run function slf:talk/leave",
        "data remove storage slf:menu s",
        "data modify storage slf:menu s set value {c:[]}",
        f'data modify storage slf:menu s.c append value {snbt({"text": "", "extra": head_parts})}',
        "scoreboard players set #row slf.tmp 0",
    ]

    # 1. Active & Hybrid skills
    for sid, sdef in gen_canon_lines.CANON_SKILLS.items():
        if sid in pruned_ids:
            continue
        mode = "Hybrid" if effects.get(sid) else "Active"
        cost, stats = in_a_fight(sdef)
        meta = f"{mode} / {cost} / {stats[0]}"
        hover = f"{sdef.name}\n{mode} Skill - {cost}, scales with {' and '.join(stats)}"
        if effects.get(sid):
            hover += f"\nPassive: {effects[sid]}"
        fg = _row_fg(f, sdef.name, CYAN, meta, SOFT, hover=hover)
        mine += [
            f"execute if entity @s[tag=slf.skill.{sid}] run data modify storage slf:menu s.fg set value {snbt(fg)}",
            f"execute if entity @s[tag=slf.skill.{sid}] run function slf:menu/skills/add_zebra",
        ]

    # 2. Synthesized skills (anime olive-gold highlight row + yellow SYNTH badge)
    synth_badge = ("synth", "SYNTH", (245, 220, 96, 255), (255, 240, 156, 255))
    for rec in prune_recipes:
        oid = rec["output"]
        sdef = gen_canon_lines.CANON_SKILLS.get(oid)
        meta = f"{sdef.stm_cost} STM / {sdef.stat_scale.upper()}" if sdef else "Synthesized"
        hover = f"{rec['output_name']}\nSynthesized Skill\n{rec['effect']}"
        fg = _row_fg(f, rec["output_name"], GOLD, meta, "#E6D89C", badge=synth_badge, hover=hover)
        mine += [
            f"execute if entity @s[tag=slf.skill.{oid}] run data modify storage slf:menu s.fg set value {snbt(fg)}",
            f"execute if entity @s[tag=slf.skill.{oid}] run function slf:menu/skills/add_gold",
        ]

    # 3. Passive / Focus skills not already listed above
    all_keys = sorted(names, key=lambda k: names[k].lower())
    for k in all_keys:
        if k in canon_ids or k in pruned_ids:
            continue
        if not effects.get(k) and k not in by_key:
            continue
        eff = effects.get(k) or "Passive"
        short_eff = _fit(eff, "small", 112)
        fg = _row_fg(f, names[k], WHITE, short_eff, SOFT, hover=f"{names[k]}\nPassive: {eff}")
        mine += [
            f"execute if entity @s[tag=slf.skill.{k}] run data modify storage slf:menu s.fg set value {snbt(fg)}",
            f"execute if entity @s[tag=slf.skill.{k}] run function slf:menu/skills/add_zebra",
        ]

    # 4. Standby Evolutions (昇華) — olive-gold highlight row + yellow UP badge
    up_badge = ("up", "UP", (255, 214, 88, 255), (255, 240, 156, 255))
    for sid, sdef in gen_canon_lines.CANON_SKILLS.items():
        if not sdef.evolves_to or sdef.evolves_to not in gen_canon_lines.CANON_SKILLS:
            continue
        nxt = gen_canon_lines.CANON_SKILLS[sdef.evolves_to]
        fg = _row_fg(f, f"{sdef.name} -> {nxt.name}", GOLD, "Standby", "#E6D89C", badge=up_badge,
                     hover=f"Standby Evolution\n{sdef.name} will evolve into {nxt.name} on your next level-up.")
        mine += [
            f"execute if entity @s[tag=slf.ready.{sid}] run data modify storage slf:menu s.fg set value {snbt(fg)}",
            f"execute if entity @s[tag=slf.ready.{sid}] run function slf:menu/skills/add_gold",
        ]

    # 5. Owned Skill Scrolls (秘伝書) — emerald-teal row + mint SCROLL badge
    scr_badge = ("scroll", "SCROLL", (120, 244, 168, 255), (186, 255, 214, 255))
    for sc in scrolls:
        scid = sc["id"]
        fg = _row_fg(f, sc["name"], MINT, f"+50% {sc['category']} SP", "#A8E6C4", badge=scr_badge,
                     hover=f"{sc['name']}\nGrants +50% Focus SP for {sc['category']} skills.\n{sc['hint']}")
        mine += [
            f"execute if entity @s[tag=slf.scroll.{scid}] run data modify storage slf:menu s.fg set value {snbt(fg)}",
            f"execute if entity @s[tag=slf.scroll.{scid}] run function slf:menu/skills/add_scroll",
        ]

    # Pad to 8 rows with ????? slots, then append the bottom chamfered frame
    mine += [
        f"execute if score #row slf.tmp matches ..{art.ROWS - 1} run function slf:menu/skills/pad_unknown",
        f'data modify storage slf:menu s.c append value {snbt({"text": "", "extra": foot_parts})}',
        "function slf:menu/skills/mine_show with storage slf:menu s",
    ]
    out[skills_fn / "mine.mcfunction"] = fn(mine)

    # -- Macro dialog shower (same 256 + 14 width & shadow_color: 0 as status_window!)
    body = {"type": "minecraft:plain_message", "width": art.WIDTH + 14,
            "contents": {"text": "", "shadow_color": 0, "extra": "$(c)"}}
    learn_btn = {"label": {"text": "Learn", "color": "#BEF5FF"}, "tooltip": {"text": "Focus a new skill"},
                 "width": 84, "action": {"type": "minecraft:run_command", "command": f"trigger slf.skill_ui set {ui_learn}"}}
    s_btn = {**scrolls_btn, "width": 94}
    b_btn = {**back_btn, "width": 74}
    mine_dialog = {
        "type": "minecraft:multi_action",
        "title": {"text": "Skills", "color": "#BEF5FF"},
        "external_title": {"text": "Skills"},
        "body": [body],
        "actions": [learn_btn, s_btn, b_btn],
        "columns": 3,
        "exit_action": {"label": {"text": "Close"}, "width": 90},
        "can_close_with_escape": True,
        "pause": False,
        "after_action": "none",
    }
    text = snbt(mine_dialog).replace('"$(c)"', "$(c)")
    out[skills_fn / "mine_show.mcfunction"] = fn(["# Macro: shows the holographic Skills window.", f"$dialog show @s {text}"])

    out.update(f.write())
    return out
