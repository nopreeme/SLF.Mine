"""The status window, for tools/gen_menu.py: the look of the status screen in the series, and spending stat points in it.

    slf:menu/window              shows it (the Status Crystal, /trigger slf.menu, and every button in it)
    slf:menu/window/pad          how wide is this text, and how far is it to where it has to end?
    /trigger slf.stat_plan       1 open, 2 forget the plan, 3 spend it, 1xy: y more on stat x, 2x1: one less

With points to spend, gold arrows stand next to every number. They only plan; Confirm spends. The numbers with a plan are gold.

It is one long text, like the shops (tools/gen_shop.py has the how and why): pictures are letters of a font, and every line is
exactly as wide as the panel. What differs from player to player (name, numbers) is measured in the game letter by letter, from a
table of widths in eighths of a pixel, and the gap next to it filled with invisible steps.
"""
from __future__ import annotations

from PIL import Image

import gen_classes
from gen_shop import Fonts, Line, snbt
from ui import status_panel as art, talk

CYAN, SOFT, WHITE, GOLD, DIM, BLUE = "#A6E6FF", "#86A6C0", "#EAF4FA", "#FFD24A", "#5A6E84", "#62BEEA"
UP = 4                                             # a band's picture starts this far above its first line: text at y in the band has its baseline at y
STATS = {                                          # key: (short, name, what it does), in the order of the /trigger codes
    "hp": ("HP", "Health", "+1/2 heart of max health per 2 points (up to +20 hearts)"),
    "mp": ("MP", "Mana", "Mana pool of 20 + 2 per point; regenerates 1 + MP/10 per second"),
    "str": ("STR", "Strength", "+0.3 attack damage per point (up to +6); pushes harder at 10 and 20"),
    "dex": ("DEX", "Dexterity", "Attack speed +0.4 at 5, +0.8 at 10, +1.2 at 20; wider sweeps at 10 and 20"),
    "vit": ("VIT", "Vitality", "+2/4/6 armour at 5/15/30, harder to push; -20% damage at 15; no poison or weakness at 30"),
    "agi": ("AGI", "Agility", "Speed I at 5, II at 10, III at 20"),
    "tec": ("TEC", "Technique", "-1% skill threshold and recharge time per point (up to -50%); more reach at 15 and 30"),
    "lck": ("LUC", "Luck", "Luck 1/2/3/4 at 10/20/40/60; a LUC% chance to clench at 1 heart or less (always at 50+)"),
    "stm": ("STM", "Stamina", "+5 stamina a point, for sprinting and dashing; Haste I at 10"),
}
GRID = (("hp", "mp"), ("stm", None), ("str", "agi"), ("dex", "tec"), ("vit", "lck"))      # as in the series, with its empty place
STEPS = (1, 5)
RESET, CONFIRM, OPEN = 2, 3, 1
PAGES = (("Skills", 3), ("Class", 5), ("Quests", 10))                                      # the strip's names, after STATUS
SCALE = 8
NAME_ROOM = 146


def add_code(i: int, n: int) -> int: return 100 + 10 * i + n
def sub_code(i: int) -> int: return 200 + 10 * i + 1
def trigger(objective: str, n: int) -> dict: return {"click_event": {"action": "run_command", "command": f"trigger {objective} set {n}"}}
def tip(text) -> dict: return {"hover_event": {"action": "show_text", "value": text}}


class Window:
    def __init__(self):
        self.f, self.pads, self.y = Fonts("status"), [], 0

    # -- lines. A band is a list of them; y is measured from the band's top
    def band(self, n: int, picture: Image.Image, name: str) -> list[Line]:
        lines = [Line(self.f, art.WIDTH) for _ in range(n)]; lines[0].picture(name, picture, up=UP)
        for i, line in enumerate(lines):
            y0 = self.y + 9 * i + UP
            for (_, top, bottom), (label, code) in zip(art.TABS[1:], PAGES):
                if y0 + 9 > top and y0 < bottom: line.picture("tab", Image.new("RGBA", (18, 9)), 4, **trigger("slf.menu", code), **tip(label))
        self.y += 9 * n; return lines

    def say(self, lines: list[Line], y: float, text: str, x: float, color: str, style: str = "text", **more) -> Line:
        i = max(0, min(len(lines) - 1, int((y - UP) // 9))); return lines[i].say(text, x, color, style, y - 11 - 9 * i, **more)

    def fill(self, lines: list[Line], y: float, key: str, x0: float, x1: float, color: str, style: str, right: bool = True, **more) -> None:
        """A text of the player's (storage slf:menu v.<key>) between x0 and x1, at the right or left end."""
        i = max(0, min(len(lines) - 1, int((y - UP) // 9))); line = lines[i]; self.pads.append((key, style, x1 - x0)); line.to(x0)
        gap = {"text": f"$(h_{key})$(l_{key})", "font": "slf:talk/space"}; text = {"text": f"$({key})", "font": self.f.letters(style, y - 11 - 9 * i), "color": color, **more}
        line.out += [gap, text] if right else [text, gap]; line.at = x1


def segments(f: Fonts) -> list[tuple[str, int]]:
    """The letters of the EXP bar: a full piece and an empty one."""
    return [f.drawn(name, art.segment(full), 4)[0] for name, full in (("seg_on", True), ("seg_off", False))]


def body() -> tuple[Window, list[tuple[str, list]]]:
    """(condition, parts) for every band."""
    w, art_of, out = Window(), art.bands(), []; segments(w.f)
    flat = lambda lines: [c for l in lines for c in l.end()]
    # the name, the level, the job
    for long in (False, True):
        w.y = 0; a = w.band(4, art_of[0], "head")
        w.fill(a, 19, "name", art.LEFT, art.LEFT + NAME_ROOM, CYAN, "text" if long else "big", right=False, italic=True)
        w.fill(a, 19, "lv", art.LEFT + NAME_ROOM, art.RIGHT, BLUE, "level")
        a[2].to(art.LEFT); a[2].out += [{"text": "$(class)", "font": w.f.letters("text", 1), "color": WHITE}, {"text": "$(class_gap)", "font": "slf:talk/space"}]; a[2].at = art.LEFT + 120
        w.fill(a, 30, "points_text", art.LEFT + 120, art.RIGHT, "$(points_color)", "small")
        out.append((("if" if long else "unless") + " score #long slf.tmp matches 1", flat(a)))
    # EXP, skill focus and money
    for standby in (False, True):
        w.y = art.HEAD; b = w.band(4, art_of[1], "money")
        if standby: w.say(b, 13, "Level 99: your EXP waits for the Altar", art.BAR + 2, "#E8B8FF", "small", **tip("Standby: level 99 reached. Your EXP is banked for the Altar of Awakening."))
        w.say(b, 13, "EXP", art.LEFT, SOFT, "small")
        if not standby:
            b[0].to(art.BAR); b[0].out += [{"text": "$(bar_on)", "font": "slf:status/art"}, {"text": "$(bar_off)", "font": "slf:status/art"}]; b[0].at += 4 * art.SEGMENTS
            w.fill(b, 13, "exp_text", art.BAR + 4 * art.SEGMENTS, art.RIGHT, WHITE, "small")
        w.fill(b, 27, "focus_text", art.LEFT, 104, SOFT, "small", right=False)
        b[1].picture("purse", art.purse(), 107, -4); w.say(b, 27, "Mahni", 121, CYAN); w.fill(b, 27, "mahni", 150, art.RIGHT, WHITE, "number")
        out.append((("if" if standby else "unless") + " score @s slf.standby matches 1", flat(b)))
    # the stats, without and with arrows
    order = list(STATS)
    for r, pair in enumerate(GRID):
        for points in (False, True):
            w.y = art.HEAD + art.MONEY + r * art.ROW; c = w.band(2, art_of[2 + r], f"row{r}")
            for x, key in zip(art.COLUMNS, pair):
                if not key: continue
                short, name, what = STATS[key]; i = order.index(key); now = {"hp": "Now $(hp) / $(hp_max). ", "mp": "Now $(mana) / $(mana_max). "}.get(key, ""); info = tip(f"{name}: {now}{what}")
                for k, letter in enumerate(short): w.say(c, 7, letter, x + 6 + k * 9, BLUE, "tiny", **info)
                if points: c[0].picture("less", art.arrow(-1), x + 46, 1, **{**trigger("slf.stat_plan", sub_code(i)), "color": f"$(d_{key})"}, **tip(f"-1 {name}"))
                w.fill(c, 14, f"n_{key}", x + 57, x + (80 if points else 96), f"$(c_{key})", "number", **info)
                if points:
                    for n, dx in zip(STEPS, (82, 94)): c[0].picture(f"more{n}", art.arrow(1 if n == 1 else 2), x + dx, 1, **{**trigger("slf.stat_plan", add_code(i, n)), "color": "$(add)"}, **tip(f"+{n} {name}"))
                w.say(c, 16, name, x + 3, CYAN, "small", **info)
            out.append(("if score @s slf.sp_points matches 1.." if points else "unless score @s slf.sp_points matches 1..", flat(c)))
    # the foot: what to do, or the plan's two buttons
    for cond, hint in (("unless score @s slf.sp_points matches 1..", "Point at a stat to see what it does."), ("if score @s slf.sp_points matches 1.. unless score @s slf.plan_total matches 1..", "Spend your points with the arrows."), ("if score @s slf.sp_points matches 1.. if score @s slf.plan_total matches 1..", None)):
        w.y = art.HEIGHT - art.FOOT; d = w.band(3, art_of[-1], "foot"); mid = (art.LEFT + art.RIGHT) / 2
        if hint: w.say(d, 14, hint, mid - talk.width(hint, "small") / 2, SOFT, "small")
        else:
            for word, code, picture, x, color, more in (("Reset", RESET, art.reset(), mid - 54, SOFT, "Forget the plan"), ("Confirm", CONFIRM, art.confirm(), mid + 8, "#FFF2C8", "Spend the planned points (this can't be undone)")):
                press = {**trigger("slf.stat_plan", code), **tip([word, {"text": f"\n{more}", "color": "gray"}])}
                d[1].picture(f"{word.lower()}_low", Image.new("RGBA", (46, 9)), x, 0, **press); d[0].picture(word.lower(), picture, x, 0, **press); w.say(d, 14, word, x + (46 - talk.width(word)) / 2, color, **press)
        out.append((cond, flat(d)))
    out[-1][1][-1:], out[-2][1][-1:], out[-3][1][-1:] = [], [], []                          # no line break after the last line
    return w, out


def bar_tables(w: Window) -> dict:
    (on, _), (off, _) = segments(w.f); n = art.SEGMENTS
    return {"on": [on * k for k in range(n + 1)], "off": [off * (n - k) for k in range(n + 1)]}


def widths() -> dict:
    """{style: {letter: width in eighths of a pixel}} for whatever a name or a number can hold."""
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-./: "
    return {s: {c: round(talk._advance(c, s) * SCALE) for c in chars} for s in ("big", "text", "small", "number", "level")}


def class_gap(name: str) -> str: return talk.space(round((120 - talk.width(name)) * SCALE) / SCALE)


def files(fn_dir, fn, scores: list, colors: dict) -> tuple[dict, dict]:
    """({path: bytes}, what slf:menu/load puts in storage slf:menu)"""
    out, (w, bands), J = {}, body(), snbt; put = lambda name, *lines: out.__setitem__(fn_dir / f"{name}.mcfunction", fn(list(lines)))
    W = "window/"
    lines = ["# Opens the status window for this player (a dialog). Dialogs can't read scores, so the numbers are copied",
             "# into storage first and the window is shown by a macro.",
             "function slf:player/init_scores", "execute if score @s slf.talk matches 1.. run function slf:talk/leave",
             "execute unless entity @s[tag=slf.class_chosen] run return run dialog show @s slf:menu/no_class",
             'data modify storage slf:menu v set value {c:[],name:"Player"}', "execute at @s run function slf:menu/window/name", "execute store result score @s slf.ui.hp_max run attribute @s minecraft:max_health get"]
    for key, obj in scores: lines += [f"data modify storage slf:menu v.{key} set value 0", f"execute store result storage slf:menu v.{key} int 1 run scoreboard players get @s {obj}"]
    lines += ["# The EXP bar: how many of its segments are full", "scoreboard players operation #n slf.tmp = @s slf.exp", f"scoreboard players set #k slf.tmp {art.SEGMENTS}", "scoreboard players operation #n slf.tmp *= #k slf.tmp",
              "execute if score @s slf.exp_next matches 1.. run scoreboard players operation #n slf.tmp /= @s slf.exp_next", "execute unless score @s slf.exp_next matches 1.. run scoreboard players set #n slf.tmp 0",
              f"execute if score #n slf.tmp matches {art.SEGMENTS + 1}.. run scoreboard players set #n slf.tmp {art.SEGMENTS}", "execute if score #n slf.tmp matches ..-1 run scoreboard players set #n slf.tmp 0",
              "execute store result storage slf:menu v.n int 1 run scoreboard players get #n slf.tmp", "function slf:menu/window/bar with storage slf:menu v", "function slf:menu/window/class",
              "# The plan: a stat with one shows what it will be, in gold", "scoreboard players add @s slf.plan_total 0", "execute if score @s slf.plan_total > @s slf.sp_points run function slf:menu/stats/reset"]
    for k in STATS:
        lines += [f"scoreboard players add @s slf.plan.{k} 0", f"scoreboard players operation #new slf.tmp = @s slf.stat.{k}", f"scoreboard players operation #new slf.tmp += @s slf.plan.{k}",
                  f"execute store result storage slf:menu v.n_{k} int 1 run scoreboard players get #new slf.tmp", f'data modify storage slf:menu v merge value {{c_{k}:"{WHITE}",d_{k}:"#5C5C5C"}}',
                  f'execute if score @s slf.plan.{k} matches 1.. run data modify storage slf:menu v merge value {{c_{k}:"{GOLD}",d_{k}:"#FFFFFF"}}']
    lines += ["scoreboard players operation #left slf.tmp = @s slf.sp_points", "scoreboard players operation #left slf.tmp -= @s slf.plan_total", "execute store result storage slf:menu v.left int 1 run scoreboard players get #left slf.tmp",
              f'data modify storage slf:menu v merge value {{add:"#5C5C5C",points_color:"{SOFT}",focus_text:"",zero:"0"}}', f'execute if score #left slf.tmp matches 1.. run data modify storage slf:menu v merge value {{add:"#FFFFFF",points_color:"{GOLD}"}}',
              'execute if score @s slf.level matches 10.. run data modify storage slf:menu v.zero set value ""', "function slf:menu/window/texts with storage slf:menu v",
              "# Where every one of them starts and ends"]
    for key, style, room in dict.fromkeys(w.pads):
        if key == "name": continue
        for_ = "if score @s slf.sp_points matches 1.. " if key.startswith("n_") and room == 23 else "unless score @s slf.sp_points matches 1.. " if key.startswith("n_") else ""
        call = f'function slf:menu/window/pad {{key:"{key}",style:"{style}",room:{round(room * SCALE)}}}'; lines.append(f"execute {for_}run {call}" if for_ else call)
    lines += ["# A long name is written smaller", "scoreboard players set #long slf.tmp 0", f'function slf:menu/window/pad {{key:"name",style:"big",room:{NAME_ROOM * SCALE}}}', "execute if score #p slf.tmp matches ..0 run scoreboard players set #long slf.tmp 1",
              f'execute if score #long slf.tmp matches 1 run function slf:menu/window/pad {{key:"name",style:"text",room:{NAME_ROOM * SCALE}}}',
              "function slf:menu/window/body with storage slf:menu v", "function slf:menu/window/buttons", "function slf:menu/window/show with storage slf:menu v"]
    out[fn_dir / "window.mcfunction"] = fn(lines)
    put(W + "name", "# The player's name as plain text (storage slf:menu v.name): a head of theirs knows it.", 'summon minecraft:item_display ~ ~ ~ {Tags:["slf.naming"],item:{id:"minecraft:player_head",count:1}}',
        'item modify entity @n[type=minecraft:item_display,tag=slf.naming] contents {function:"minecraft:fill_player_head",entity:"this"}',
        'data modify storage slf:menu v.name set from entity @n[type=minecraft:item_display,tag=slf.naming] item.components."minecraft:profile".name', "kill @e[type=minecraft:item_display,tag=slf.naming]")
    put(W + "bar", "# Macro: the EXP bar's full and empty segments, from the tables made on load.", "$data modify storage slf:menu v.bar_on set from storage slf:menu bar.on[$(n)]", "$data modify storage slf:menu v.bar_off set from storage slf:menu bar.off[$(n)]")
    put(W + "texts", "# Macro: texts made of more than one number.", '$data modify storage slf:menu v merge value {lv:"LV:$(zero)$(level)",exp_text:"$(exp) / $(exp_next)",points_text:"Stat points left: $(left)"}',
        '$execute if score @s slf.focus matches 1.. run data modify storage slf:menu v.focus_text set value "Focus $(sp) / $(threshold)"')
    put(W + "pad", "# Macro: v.h_<key> and v.l_<key> become the invisible steps that fill what the text v.<key> leaves of `room` (in 1/8 pixel). #p: how much that is.",
        "$data modify storage slf:menu m set value {style:\"$(style)\",key:\"$(key)\"}", "$data modify storage slf:menu m.rest set string storage slf:menu v.$(key)", "scoreboard players set #w slf.tmp 0",
        'execute unless data storage slf:menu {m:{rest:""}} run function slf:menu/window/letter', "$scoreboard players set #p slf.tmp $(room)", "scoreboard players operation #p slf.tmp -= #w slf.tmp",
        "scoreboard players operation #lo slf.tmp = #p slf.tmp", "execute if score #lo slf.tmp matches ..-1 run scoreboard players set #lo slf.tmp 0", "scoreboard players operation #hi slf.tmp = #lo slf.tmp", "scoreboard players set #k slf.tmp 64",
        "scoreboard players operation #hi slf.tmp /= #k slf.tmp", "scoreboard players operation #lo slf.tmp %= #k slf.tmp", "execute store result storage slf:menu m.hi int 1 run scoreboard players get #hi slf.tmp", "execute store result storage slf:menu m.lo int 1 run scoreboard players get #lo slf.tmp",
        "function slf:menu/window/gap with storage slf:menu m")
    put(W + "letter", "# Adds the width of the first letter of m.rest to #w, and goes on with the others.", "data modify storage slf:menu m.ch set string storage slf:menu m.rest 0 1", "function slf:menu/window/letter_width with storage slf:menu m",
        "scoreboard players operation #w slf.tmp += #c slf.tmp", "data modify storage slf:menu m.rest set string storage slf:menu m.rest 1", 'execute unless data storage slf:menu {m:{rest:""}} run function slf:menu/window/letter')
    put(W + "letter_width", "# Macro.", '$execute store result score #c slf.tmp run data get storage slf:menu wide.$(style)."$(ch)"')
    put(W + "gap", "# Macro.", "$data modify storage slf:menu v.h_$(key) set from storage slf:menu steps.hi[$(hi)]", "$data modify storage slf:menu v.l_$(key) set from storage slf:menu steps.lo[$(lo)]")
    cls = ["# The class name, and the gap after it, from the slf.class score (tools/gen_classes.py's table).", "data modify storage slf:menu v merge value " + J({"class": "No class", "class_gap": class_gap("No class")})]
    for key, cid, name, *_ in gen_classes.JOBS: cls.append(f"execute if score @s slf.class matches {cid} run return run data modify storage slf:menu v merge value " + J({"class": name, "class_gap": class_gap(name)}))
    put(W + "class", *cls)
    text = ["# Macro: the window's lines, top to bottom, with this player's numbers in them."]
    for cond, parts in bands: text.append(f"$execute {cond} run data modify storage slf:menu v.c append value " + J({"text": "", "extra": parts}))
    put(W + "body", *(l[1:] if l[0] == "$" and "$(" not in l else l for l in text))
    out.update(w.f.write())
    step = lambda n: talk.space(n / SCALE) if n else ""
    return out, {"wide": widths(), "steps": {"hi": [step(64 * i) for i in range(30)], "lo": [step(i) for i in range(64)]}, "bar": bar_tables(w)}
