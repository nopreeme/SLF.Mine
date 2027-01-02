# Contributing to SLF.Mine

Thank you for helping bring the world of Shangri-La Frontier into Minecraft. This guide covers everything you need to add skills, classes, items, or textures without breaking the existing system.

Read [DESIGN.md](DESIGN.md) first: what has been decided, what is still open and who is working on what. Update it in the
same change when you make or alter a decision.

---

## What We Need Most

| Priority | Contribution | Where |
|---|---|---|
| 🔥 High | Item textures and models, following [STYLE.md](STYLE.md) | `resource_pack/assets/slf/textures/item/`, `tools/ref_models/` |
| 🔥 High | Quest advancement JSON for class transitions | `data_pack/data/slf/advancement/` |
| ⬆ Medium | New skills (focus + learn + passive) | `data_pack/data/slf/function/skills/` |
| ⬆ Medium | New class nodes | `tools/gen_classes.py` |
| ➡ Normal | New SLF items (model + give function) | `resource_pack/` + `data_pack/` |
| ➡ Normal | Balance feedback (threshold values, exp curve) | GitHub Issues |
| ➡ Normal | Bug reports | GitHub Issues |

---

## Setup

```bash
git clone https://github.com/nopreeme/SLF.Mine.git
cd SLF.Mine
```

1. Copy `data_pack/` into a test world's `datapacks/` folder
2. Copy `resource_pack/` into `.minecraft/resourcepacks/` and enable it
3. Launch the world, run `/reload`
4. Run `/function slf:class/select` to choose a class and start testing

No external tools required to play or to edit the plain JSON and `.mcfunction` files. The generators in `tools/` and the tests need
Python 3.11 or newer: `python -m pip install -r tools/requirements.txt`.

---

## File Structure

```
SLF.Mine/
├── data_pack/
│   └── data/
│       ├── minecraft/tags/function/
│       │   ├── load.json          ← runs slf:setup on world load
│       │   └── tick.json          ← runs slf:skills/tick every game tick
│       └── slf/
│           ├── advancement/       ← quest advancement trees (mostly TODO)
│           ├── function/
│           │   ├── setup.mcfunction          ← creates all scoreboards
│           │   ├── admin/grant.mcfunction    ← OP shortcut to give items
│           │   ├── give/                     ← one file per giveable item
│           │   ├── class/
│           │   │   ├── select.mcfunction     ← starting class menu
│           │   │   ├── alignment_choice.mcfunction
│           │   │   ├── knight_trial_complete.mcfunction
│           │   │   └── grant/               ← one file per class node
│           │   ├── skills/
│           │   │   ├── tick.mcfunction       ← master dispatcher (runs every tick)
│           │   │   ├── sp_tick.mcfunction    ← delta math + SP accumulation
│           │   │   ├── exp_tick.mcfunction   ← EXP + level-up logic
│           │   │   ├── passives.mcfunction   ← passive effects every 20t
│           │   │   ├── menu.mcfunction       ← player-facing skill focus menu
│           │   │   ├── learn_focused.mcfunction ← dispatch ID → learn/
│           │   │   ├── ignition_check.mcfunction
│           │   │   ├── slash_ignition_check.mcfunction
│           │   │   ├── managarm_check.mcfunction
│           │   │   ├── bradion_tick.mcfunction
│           │   │   ├── focus/               ← one file per learnable skill
│           │   │   └── learn/               ← one file per learnable skill
│           │   ├── stats/
│           │   │   ├── menu.mcfunction
│           │   │   ├── level_up.mcfunction
│           │   │   ├── altar.mcfunction
│           │   │   ├── apply.mcfunction
│           │   │   └── spend_*.mcfunction   ← one per stat
│           │   ├── mask/
│           │   │   ├── karma_tick.mcfunction
│           │   │   ├── spawn_bounty_hunter.mcfunction
│           │   │   └── vorpal_kill_check.mcfunction
│           │   └── titles/
│           │       └── passives.mcfunction
│           ├── loot_table/        ← boss drop tables
│           ├── predicate/
│           │   └── ideal_motion.json  ← airborne + sprinting check
│           └── recipe/            ← skill fusion recipes
└── resource_pack/
    └── assets/slf/
        ├── textures/item/         ← PNG textures (replace placeholders here)
        ├── models/item/           ← item model JSON
        └── items/                 ← item_model definitions (1.21.4+)
```

---

## Naming Conventions

### Scoreboard objectives

```
slf.<name>           — top-level (slf.class, slf.level, slf.exp …)
slf.<group>.<name>   — grouped  (slf.stat.str, slf.raw.dmg …)
```

Never use vanilla objective names or non-`slf` prefixes.

### Entity tags on players

| Pattern | Purpose | Example |
|---|---|---|
| `slf.skill.<name>` | Learned skill | `slf.skill.rush_slash` |
| `slf.was_<class>` | Class history (permanent) | `slf.was_swordsman` |
| `slf.title.<name>` | Earned title | `slf.title.tombguard_destroyer` |
| `slf.avail.<name>` | T3 skill unlocked by class | `slf.avail.skywalker` |
| `slf.class_chosen` | Player has selected a class | — |
| `slf.tantrum_active` | Big Tantrum currently active | — |

### Function paths

```
slf:<dir>/<name>     — matches folder structure under function/
```

### Focus IDs

| Range | Tier |
|---|---|
| 1 – 19 | T1 (universal) |
| 20 – 29 | T2 (class-accelerated) |
| 30 – 39 | T3 (class-gated) |

Leave gaps within each range so related skills can be grouped.

---

## How to Add a Skill

This example adds a hypothetical T2 skill **Iron Fist** (Fighter-aligned, DEF-type, focus ID 23).

### 1. Create the focus file

`data_pack/data/slf/function/skills/focus/iron_fist.mcfunction`

```mcfunction
# Guard: already learned or already focusing
execute if entity @s[tag=slf.skill.iron_fist] run return fail
execute if entity @s[scores={slf.focus=23}] run return fail

# Require prerequisite if this is a lineage evolution
# execute unless entity @s[tag=slf.skill.knuckle_rush] run return fail

scoreboard players set @s slf.focus 23
scoreboard players set @s slf.focus_stat 4      # 4 = DEF
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 2000    # T2 base
execute if entity @s[tag=slf.was_fighter] run scoreboard players set @s slf.threshold 300
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Iron Fist","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
```

**Focus stat values:** `1` = DMG, `2` = MOVE, `3` = EVADE, `4` = DEF

### 2. Create the learn file

`data_pack/data/slf/function/skills/learn/iron_fist.mcfunction`

```mcfunction
# If this is a lineage replacement, remove the predecessor:
# tag @s remove slf.skill.knuckle_rush

tag @s add slf.skill.iron_fist
scoreboard players set @s slf.focus 0
scoreboard players set @s slf.sp 0
tellraw @s ["",{"text":"Skill learned: ","color":"green"},{"text":"Iron Fist","color":"gold"}]
```

### 3. Register in `learn_focused.mcfunction`

Add one line in `data_pack/data/slf/function/skills/learn_focused.mcfunction`:

```mcfunction
execute if score @s slf.focus matches 23 run function slf:skills/learn/iron_fist
```

### 4. Register in `skills/tick.mcfunction` (focus_choose dispatch)

Add one line in the focus_choose dispatch block:

```mcfunction
execute as @a[scores={slf.focus_choose=23}] run function slf:skills/focus/iron_fist
```

### 5. Add to the menu

Add a `{"text":"[Iron Fist]", ...}` entry in `data_pack/data/slf/function/skills/menu.mcfunction`, in the T2 row, with:

```json
"clickEvent": {"action": "run_command", "value": "/trigger slf.focus_choose set 23"},
"hoverEvent": {"action": "show_text", "value": "DEF • Requires Knuckle Rush • Fighter affinity"}
```

### 6. Add a passive effect (if the skill has one)

In `data_pack/data/slf/function/skills/passives.mcfunction`, add:

```mcfunction
# Iron Fist — Resistance I
effect give @a[tag=slf.skill.iron_fist] minecraft:resistance 3 0 true
```

---

## How to Add a Class

Every job lives in one table, `JOBS` in `tools/gen_classes.py`: its id, name, Japanese name, colour, the level it
evolves at, the jobs it evolves from, the skills it grants and any extra lines (starting gear, titles). Add a row, then:

```
python tools/gen_classes.py        # grant files, the evolution menu and checks, the status sheet's class name
python tools/gen_test_commands.py  # the test menu's one-click class setups
```

`tests/test_test_suite.py` fails while the class files are out of date. Pick an unused id from the
[Class ID Table](#class-id-table). Starting classes also need a button in `class/select.mcfunction` and a
`choose_class` line in `skills/tick.mcfunction`.

## How to Add an Item

### 1. Create the texture

Add `resource_pack/assets/slf/textures/item/<name>.png` — 16×16 pixels, RGBA PNG.

### 2. Create the model

`resource_pack/assets/slf/models/item/<name>.json`

```json
{
  "parent": "minecraft:item/handheld",
  "textures": {
    "layer0": "slf:item/<name>"
  }
}
```

### 3. Create the item_model definition (1.21.4+)

`resource_pack/assets/slf/items/<name>.json`

```json
{
  "model": {
    "type": "minecraft:model",
    "model": "slf:item/<name>"
  }
}
```

### 4. Create the give function

`data_pack/data/slf/function/give/<name>.mcfunction`

```mcfunction
give @s minecraft:iron_sword[item_model="slf:<name>",custom_name='{"text":"My Item","italic":false}',lore=["{\"text\":\"Flavour text\",\"italic\":true,\"color\":\"gray\"}"],attribute_modifiers=[{type:"minecraft:generic.attack_damage",amount:8.0,operation:"add_value",slot:"mainhand",id:"slf:my_item"}]]
```

### 5. Add a loot table entry (if it drops from a mob)

Create or edit `data_pack/data/slf/loot_table/<boss>_drops.json` and add an entry for the new item.

---

## How to Change the UI

The Holo look (menus, containers, hotbar, buttons, boss bars) and the status pills under the compass are generated
by `tools/gen_ui.py` from **`tools/ui_config.json`**. Edit the config, then run:

```bash
python tools/gen_ui.py                    # rewrites the UI textures, fonts and slf:player/hud
python tools/gen_ui.py --preview hud.png  # also saves a picture of every state of the pills and every notice
```

- **`gui`**: the style preset and which vanilla textures to redraw (`"all"` or a list of texture keys). With
  `"status_icons": true` every heart, food, armor and air icon is redrawn too (half, poisoned, frozen, hardcore...),
  so no vanilla icon shows up next to a Holo one.
- **`boss_bars`**: the fill color of each boss-bar color. Bosses keep their vanilla color names, so
  `bossbar ... color yellow` still picks the Holo yellow bar.
- **`status_line`**: the pills under the compass. Like the compass, they are the title of a boss bar of each player's own, so real boss
  bars line up below them; `slf:guide/bars` shows both, in that order. (The lower left belongs to the chat: nothing that has to stay
  readable goes there.) Each segment has an `icon` (`star`, `flask`, `mana`, `focus`, `points`, `coin`, ...
  or `none`), a `color`, its `parts` (text, or `{"score": "<objective>"}`) and a `reserve`: the widest text the pill
  must hold. `states` are checked top to bottom; the first `when` (an `execute` condition) that matches is shown,
  and the last one has no condition.

- **`notices`**: short messages shown above the hotbar for a few seconds (quest counts, Mahni pickups,
  the marsh). Show one with `function slf:ui/notice/<name>`; for notices that print `slf.notice_v`, set it first.
  **Never use `title ... actionbar` directly**: it would wipe the player HUD (a test checks this).
- **`player_hud`**: the HUD at the bottom right (name, level, HP on an arc, armour, MP, stamina) and EXP at the bottom left. It comes from MCGUI
  Maker's Player HUD tab; the drawing, the places and the shader are in `tools/ui/player_hud.py`. `size` is in percent, `labels` are the short
  names, `colors` all its colours: HP turns `poisoned`, `withered` or `frozen` like the vanilla hearts, stamina `fed` or `winded`. It is text in the
  action bar whose glyphs have marked corners; `assets/minecraft/shaders/core/text.*` puts those at their place on the screen, so it looks the same
  at every GUI scale. **After a Minecraft update, compare those two files with the game's own `text.vsh` and `text.fsh`.** A test checks that no part
  of it changes the width of the action bar.

- **`areas`**: the banner that pops up when a player enters a town or region. A town is marked in the world by an
  admin (`/function slf:area/set/<town>`) and has a `radius`; a region is a list of biomes plus its future
  `custom_biome` (optional until the pack adds it, so nothing breaks before then). Towns are checked first. Each
  player is checked every `check_every` ticks; coming back to the same area within `cooldown_seconds` shows nothing.

- **`mob_panels`**: the anime-style card over a mob after a player hits it: its name (SLF mobs show "Goblin Lv.3")
  over a rule, then an HP bar and numbers. The frame, name and background are shaded by hostility (`tiers`):
  passive, neutral, hostile (the default, and SLF's own monsters always), elite (SLF's `#slf:exp_elite` list,
  Redcaps, Orcs). It is a `text_display` riding the mob, refreshed on every hit and once a second, and removed
  `seconds` after the last hit (or when the mob dies). `mobs` is the list of mob types that get one; it leaves out
  mounts (a rider would take the saddle), villagers (NPCs), and bosses (they have boss bars).

- **`fanfare`**: the big gold banners. **LEVEL UP** shows `old > new` (level-ups that follow each other while it is
  on screen count up on the same banner: 12 > 13 > 14; the stat points go to chat). **CLASS CHANGE** shows
  `old class > new class` (a first class shows **NEW CLASS**); it is called from every `class/grant/*` function,
  which `tools/gen_classes.py` writes, before the class score changes. The **boss-defeated** banner (its header by
  boss type) shows to everyone within `range` blocks of the player who landed the kill. Headers and names are drawn
  as beveled metal letters from the pixel font, so English only; each banner uses the biggest letters that fit
  `max_width`. The game drops any font glyph wider than 256 px, so wide banners are cut into slices (a test checks).
- **`bosses`**: every boss's intro card and defeated banner: its type (`colossus` or `area_boss`), name, epithet
  and level (tests check they match the boss's `init` function). When a boss's bar would first show
  (`slf:mob/boss/bar`), players within `boss_intro.range` see the card and the bar waits `seconds`. **Adding a
  boss?** Give it an entry here, or its bar won't show (a test checks every `mob/boss/bar` id has one).

- **`status_cards`**: the card on the left when a harmful effect starts (Poison, the Mud Digger's Paralysis, Wither,
  Blindness...): its name and what it does. Each effect shows at most once per `cooldown_seconds`; if several start
  together, the first in the list wins. Paralysis is Slowness 255, told apart by `min_amplifier`; `unless` skips a
  card while another is on. A new ailment in the pack? Add it here. Show one by hand with
  `/function slf:ui/status/card/<name>`.
- **`damage_numbers`**: a number pops off a mob when a player hurts it (melee, arrows, skills): the health it lost
  x10 (health is kept in tenths), so armour and resistance are already counted. Gold and bigger for a jump crit.
  Each hit mob remembers its health (`slf.ui.hp_last`, refreshed every 5 ticks so poison and regeneration don't
  count); a mob hit for the first time is assumed to have been at full health.
- **The 256 px rule**: the game drops any font glyph wider or taller than 256 px and shows a box instead. Keep notice
  text short; wide art is sliced. `tests/test_ui.py` checks every glyph.

Every live score is printed twice: in `slf:hud`, then in `slf:hud_back`, a font whose digits move the cursor back
by their own width. So the pills stay put while the numbers change. The player HUD is part of the action bar;
it is redrawn when health, stamina, MP or armour changes (`slf:ui/tick`) and once a second. The pixel font has no Japanese; keep Japanese
text for chat and dialogs. The art code is in `tools/ui/` (copied from MCGUI Maker).

---

## The Player Menu

The status window, the Status Crystal and the Quick Actions launcher are generated by `tools/gen_menu.py` (the lines,
buttons and crystal are at the top of the file). Run `python tools/gen_menu.py` after changing it, or after adding a
class (the window names the class from `tools/gen_classes.py`'s table).

- `/trigger slf.menu` (no value, or 1 or 7), the crystal and the launcher's first button open `slf:menu/window`. It
  copies the player's scores into storage `slf:menu v`, builds the lines and buttons there, and shows them with a
  macro, because dialogs can't read scores. A new number in the window: add it to `SCORES` and use `$(key)` in a line.
- Buttons run `/trigger slf.menu set <n>` (see `slf:menu/dispatch`), so they work without OP.
- How the status window looks is in `tools/status_window.py` (what stands where) and `tools/ui/status_panel.py` (the pictures). It
  is one long text in which every line is exactly as wide as the panel; names and numbers are measured in the game, letter by
  letter (`menu/window/pad`). A line may not reach further than it ends, or the game leaves empty lines under the window.
- **Stat points** are spent in it (`slf:menu/stats/*`): the gold arrows (+1, +5, -1) change a plan
  (`slf.plan.<stat>`, never more than the unspent points), Reset forgets it, Confirm spends it exactly as the old
  one-point triggers do. Its buttons use `/trigger slf.stat_plan`. The stats, their colors and tooltips are
  `STATS` in `tools/status_window.py`; keep the tooltips in step with the stat table in the README.
- The **Skills window** (`/trigger slf.menu set 3`, `slf:menu/skills/*`) reads every focusable skill from
  `skills/focus/*` (id, focus type, required skill; tiers follow the requirements) and names and effects from
  `tools/gen_skill_passives.py` / `SKILL_EFFECTS.md`. Add a skill there and re-run the generators: it appears in the
  window. Learn shows each skill's state; picking one while focusing another asks first (the old progress is lost);
  Hide locked is a per-player tag (`slf.skills_hide`). My skills lists every `slf.skill.*` the player has.
- The **quest window** (Quest Journal in slot 8, `/trigger slf.menu set 10`, `slf:menu/quests/*`) and the **quest
  tracker** (`slf:ui/track/*`, `quest_tracker` in `tools/ui_config.json`) are both read from the quest log,
  `quest/log.mcfunction` (`tools/quest_log.py`). Keep writing each step there as
  `execute <conditions> run tellraw @s ["",{"text":" <Quest name>: ","color":"gold"}, <step>]`, with
  `"complete"` as the last step, then run `python tools/gen_menu.py` and `python tools/gen_ui.py`. A step may hold
  scores (`Goblins <score>/5`); keep steps short enough for 4 tracker lines (the generator says if one isn't).
- Every window starts with the Holo panel (`tools/ui/window_art.py`): a 300 x 512 glyph in four slices, clipped by
  the game to the window's body.
- The crystal is a carrot on a stick with `custom_data {slf_crystal:true}` and the model `slf:status_crystal`;
  `slf:menu/tick` keeps exactly one in slot 9. Don't give players carrots on a stick for anything else: using one
  counts as a crystal click (it only opens the window if it is the crystal, but the counter is shared).
- Dialog files (`data/slf/dialog/`) load when the world starts: after changing one, restart the world; `/reload`
  is not enough.

## How to Add a Quest Offer, or Anything an NPC Says

NPCs talk in the **talk box** at the bottom of the screen (from MCGUI Maker, `tools/ui/talk.py`): portrait, text, and
two keys, jump and sneak. It is generated by `tools/gen_dialogs.py` from **`tools/dialogs.json`**:

- `npcs`: each NPC's name and color. The portrait is `tools/portraits/<npc>.png`, 40x52 (`tools/gen_portraits.py`
  makes them from the 3D looks); without one the box has no picture.
- `offers`: the `npc`, its `speech`, the quest card (`kind`, `quest`, `objective`, `reward`; together at most four
  rows) and one or two `buttons` with the number that `slf:quest/accept` handles. Jump takes the first button; sneak
  takes the second, or says "Not now".
- `says`: single lines. `{n}` with a `count` is a number from a score. Text in (brackets) is drawn softer.
- `done`: the "Quest complete" page: quest and reward. Give the reward itself in your function.
- `notes`: chat lines (a place, a shop's wares). Chat is drawn over the box, so they wait until the talk is over.

Then run `python tools/gen_dialogs.py` and call, as the player: `function slf:dialog/say/<id>` (or `offer/`, `done/`,
`note/`). Calls in a row become one conversation. Don't use `tellraw` for what an NPC says. Rewards are paid in Mahni:
write "20 Mahni" and it is drawn in gold. The lines of townsfolk and rabbits are in `tools/gen_npcs.py` and
`tools/rabbit_npcs.py`. The box's fonts have the letters of most languages in the Latin alphabet; the generator stops at a
letter they don't have. `python tools/gen_dialogs.py --preview DIR` draws every page into DIR.

---

## Scoreboard Reference

| Objective | Type | Description |
|---|---|---|
| `slf.class` | dummy | Integer class ID of the player |
| `slf.choose_class` | trigger | Player trigger for class/alignment selection |
| `slf.focus_choose` | trigger | Player trigger for skill focus selection |
| `slf.talk` | dummy | Page of the talk box a player is on (0: not talking); `slf.talk_*` belong to it |
| `slf.level` | dummy | Custom level (1–150) |
| `slf.exp` | dummy | Current EXP toward next level |
| `slf.sp_points` | dummy | Unspent stat points |
| `slf.boss_kills` | dummy | Boss kill counter (also used for first-10 title tracking) |
| `slf.stat.str` | dummy | Strength stat |
| `slf.stat.dex` | dummy | Dexterity stat |
| `slf.stat.vit` | dummy | Vitality stat |
| `slf.stat.agi` | dummy | Agility stat |
| `slf.stat.int` | dummy | Intelligence stat |
| `slf.stat.tec` | dummy | Technique stat |
| `slf.stat.lck` | dummy | Luck stat |
| `slf.stat.stm` | dummy | Stamina stat |
| `slf.stat_str` | trigger | Player spend trigger for STR |
| `slf.stat_dex` | trigger | Player spend trigger for DEX |
| `slf.stat_vit` | trigger | Player spend trigger for VIT |
| `slf.stat_agi` | trigger | Player spend trigger for AGI |
| `slf.stat_int` | trigger | Player spend trigger for INT |
| `slf.stat_tec` | trigger | Player spend trigger for TEC |
| `slf.stat_lck` | trigger | Player spend trigger for LUC |
| `slf.stat_stm` | trigger | Player spend trigger for STM |
| `slf.raw.dmg` | criterion | Vanilla: `damage_dealt` (read-only, auto-tracked) |
| `slf.raw.move` | criterion | Vanilla: `sprint_one_cm` (read-only) |
| `slf.raw.evade` | criterion | Vanilla: `jump` (read-only) |
| `slf.raw.def` | criterion | Vanilla: `damage_taken` (read-only) |
| `slf.dmg_prev` | dummy | Snapshot of `slf.raw.dmg` from previous 20t cycle |
| `slf.dmg_delta` | dummy | `raw.dmg - dmg_prev` this cycle |
| `slf.move_prev` | dummy | Snapshot of `slf.raw.move` |
| `slf.move_delta` | dummy | `raw.move - move_prev` this cycle |
| `slf.evade_prev` | dummy | Snapshot of `slf.raw.evade` |
| `slf.evade_delta` | dummy | `raw.evade - evade_prev` this cycle |
| `slf.def_prev` | dummy | Snapshot of `slf.raw.def` |
| `slf.def_delta` | dummy | `raw.def - def_prev` this cycle |
| `slf.focus` | dummy | Active focus skill ID (0 = none) |
| `slf.focus_stat` | dummy | Stat category of focused skill (1–4) |
| `slf.sp` | dummy | Accumulated skill progress toward threshold |
| `slf.threshold` | dummy | SP required to learn the focused skill |
| `slf.exp_extend` | dummy | EXP banked at 99 Extend |
| `slf.standby` | dummy | 1 = at 99 Extend (a level 100+ monster defeated at level 99), awaiting the Altar of Awakening |
| `slf.boss_gate` | dummy | 1 = has defeated a boss (kept for records; the altar only needs 99 Extend) |
| `slf.awakened` | dummy | 1 = Altar used; levels 100–150 accessible |
| `slf.vorpal_soul` | dummy | Hidden: rises killing high-level mobs, falls on death |
| `slf.karma` | dummy | Hidden: rises killing passives, triggers bounty hunter at 100 |
| `slf.karma_timer` | dummy | Secondary tick counter for karma decay (cycles at 60×20t) |
| `slf.bt_kills` | dummy | Kills made while `slf.tantrum_active` tag is set |
| `slf.knight_quest` | dummy | Knight questline step |
| `slf.knight_trials` | dummy | Knight trials completed (alignment unlocks at 3) |
| `slf.mob_level` | dummy | Level of a mob entity (set at spawn) |
| `slf.ign.prev` | dummy | Ignition-specific prev snapshot (separate from `slf.def_prev`) |
| `slf.hp` | dummy | Temp: player Health read via `data get` |
| `slf.tmp` | dummy | Temp scratch for scoreboard math |
| `slf.timer` | dummy | Tick counter for 20t cycle gate |

---

## Class ID Table

Copied from the table in `tools/gen_classes.py`; ids are what players' saves hold, so never reuse one.

| ID | Class | ID | Class |
|---|---|---|---|
| 1 | Swordsman | 40 | Knight |
| 2 | Fighter | 41 | Holy Knight |
| 3 | Thief | 42 | Dark Knight |
| 4 | Priest | 43 | Paladin |
| 5 | Monk | 44 | Dark Crusader |
| 6 | Magician | 50 | Master Thief |
| 10 | Sword Master | 51 | Ninja |
| 11 | Magic Swordsman | 52 | Star Ninja |
| 12 | Master Swordsman | 53 | Sacred Star Ninja |
| 13 | Mysterious Swordsman | 54 | Phantom Thief |
| 14 | Barbarian | 55 | Great Stealth |
| 15 | War King | 56 | Jonin |
| 16 | Assassin | 57 | Shinobi |
| 17 | Killing Joker | 58 | Still Joker |
| 18 | Bishop | 60 | Monk Soldier |
| 19 | The Saint | 61 | Warrior Monk |
| 20 | Brawler | 70 | Sage |
| 21 | Destroyer | 71 | Sorcerer |
| 22 | Berserker | 80 | Cleric |
| 30 | Mercenary | 81 | Enchanter |
| 31 | Veteran | 82 | Pilgrim |
| 32 | Warlord |  |  |

---

## PR Checklist

Before opening a pull request:

- [ ] `/reload` completes without errors in the log
- [ ] `/function slf:class/select` shows the class menu and class selection works
- [ ] If you added a skill: focus → accumulate SP → skill learned, passive applies
- [ ] If you added a class: grant fires, class ID is correct, was_* tag is set
- [ ] If you added an item: give function works, item renders with correct model
- [ ] If you changed the UI: you ran `python tools/gen_ui.py` and `python -m unittest discover tests`
- [ ] If you added an item, monster, boss or NPC: you ran `python tools/gen_showcase.py` (it adds them to the showcase)
- [ ] No new objectives or tags outside the `slf.*` namespace
- [ ] No hardcoded player names — use `@s` / `@a` / fake-player names like `#counter`
- [ ] Function files use Unix line endings (LF) and UTF-8 encoding
- [ ] PR description explains what the change does and how to test it
