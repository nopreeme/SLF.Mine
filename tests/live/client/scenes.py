"""Ready-made scenes for checking the UI in the real client (after `game.py start`), each saving screenshots:

    python tests/live/client/scenes.py hud level class boss status menu stats skills quests damage showcase

    hud       the status line, HP / MP / STM bars, the hotbar (crystal and journal)
    level     LEVEL UP 12 > 14
    class     CLASS CHANGE Swordsman > Sword Master
    boss      Siegwurm: intro card, boss bar, COLOSSUS DEFEATED
    status    Poison and Paralysis cards
    menu      status window (Status Crystal) and the G launcher
    stats     Stats window with a plan
    skills    Skills window, Learn page
    quests    quest tracker and quest window
    damage    floating damage numbers on three zombies
    showcase  builds the showcase plaza and shoots it from above

Screenshots land in the current folder. Scenes leave the world as they found it where they can, but a scene can
change the player (class, level, standby after a boss): run `game.py start` again for a clean slate.
"""
from __future__ import annotations

import sys, time

from game import Game

g = Game()


def setup(gamemode: str = "survival") -> None:
    for c in ("kill @e[type=minecraft:slime]", f"gamemode {gamemode} Holo",
              "effect give Holo minecraft:resistance infinite 4 true", "tp Holo 0.5 -60 0.5 180 0"):
        g.cmd(c)
    if "slf.class_chosen" not in g.cmd("tag Holo list"):
        g.as_player("function slf:test/class/swordsman")
        time.sleep(4)


def hud() -> None:
    setup()
    g.key("1")
    time.sleep(1)
    g.shot("hud", crop="760x240+580+840")


def level() -> None:
    setup()
    g.cmd("scoreboard players set Holo slf.level 12")
    g.cmd("scoreboard players set Holo slf.exp 10500")                   # two level-ups, a second apart
    time.sleep(2.6)
    g.shot("level_up")


def class_change() -> None:
    setup()
    g.as_player("function slf:test/class/sword_master")
    time.sleep(1.2)
    g.shot("class_change")


def boss() -> None:
    setup()
    g.as_player("function slf:test/mob/boss_siegwurm")
    time.sleep(1.0)
    g.shot("boss_intro")
    time.sleep(3.5)
    g.shot("boss_bar")
    g.cmd("damage @e[tag=slf.boss_siegwurm,limit=1] 100000 minecraft:player_attack by Holo")
    time.sleep(1.0)
    g.shot("boss_defeated")


def status() -> None:
    setup()
    for fx in ("poison", "paralysis"):
        g.cmd(f"scoreboard players reset Holo slf.fx_t.{fx}")
    g.cmd("effect give Holo minecraft:poison 4 0")
    time.sleep(1.0)
    g.shot("status_poison")
    time.sleep(4)
    g.as_player("function slf:mob/boss/mud_digger/paralyse")
    time.sleep(1.0)
    g.shot("status_paralysis")


def menu() -> None:
    setup()
    g.key("9")
    time.sleep(0.4)
    g.click(3)                                                            # right-click the Status Crystal
    time.sleep(1.5)
    g.shot("menu_status")
    g.key("Escape")
    time.sleep(0.8)
    g.key("g")                                                            # Quick Actions
    time.sleep(1.5)
    g.shot("menu_quick")
    g.key("Escape")


def stats() -> None:
    setup()
    g.cmd("scoreboard players set Holo slf.sp_points 12")
    g.cmd("execute as Holo run trigger slf.menu set 4")
    for code in (125, 125, 101):                                          # STR +5, +5, HP +1
        time.sleep(0.5)
        g.cmd(f"execute as Holo run trigger slf.stat_plan set {code}")
    time.sleep(1.2)
    g.shot("stats_window")
    g.cmd("execute as Holo run trigger slf.stat_plan set 2")             # reset the plan
    g.key("Escape")


def skills() -> None:
    setup()
    g.cmd("execute as Holo run trigger slf.menu set 3")
    time.sleep(1.5)
    g.shot("skills_window")
    g.key("Escape")


def quests() -> None:
    setup()
    g.cmd("scoreboard players set Holo slf.q.outskirts 1")
    g.cmd("scoreboard players set Holo slf.q.goblins 3")
    time.sleep(1.5)
    g.key("1")
    time.sleep(1)
    g.shot("quest_tracker")
    g.key("8")
    time.sleep(0.4)
    g.click(3)                                                            # right-click the Quest Journal
    time.sleep(1.5)
    g.shot("quest_window")
    g.key("Escape")


def damage() -> None:
    setup()
    g.cmd("kill @e[tag=scene_dmg]")
    for x in (-1.5, 0.5, 2.5):
        g.cmd(f'summon minecraft:zombie {x} -60 -3 {{NoAI:1b,PersistenceRequired:1b,Tags:["scene_dmg"],'
              f'equipment:{{head:{{id:"minecraft:leather_helmet",count:1}}}}}}')
    g.cmd("tp Holo 0.5 -60 4.5 180 -8")
    time.sleep(1.5)
    g.cmd("execute as @e[tag=scene_dmg] run damage @s 3 minecraft:player_attack by Holo")
    time.sleep(0.45)
    g.shot("damage_numbers")
    time.sleep(1.5)
    g.cmd("kill @e[tag=scene_dmg]")


def showcase() -> None:
    setup("creative")
    g.as_player("function slf:test/showcase/build")
    time.sleep(20)
    g.cmd("kill @e[type=minecraft:slime]")
    g.cmd("gamemode spectator Holo")
    g.cmd("tp Holo 0.5 -44 30.5 180 32")
    time.sleep(6)
    g.shot("showcase")
    g.cmd("gamemode survival Holo")


SCENES = {"hud": hud, "level": level, "class": class_change, "boss": boss, "status": status, "menu": menu,
          "stats": stats, "skills": skills, "quests": quests, "damage": damage, "showcase": showcase}

if __name__ == "__main__":
    names = sys.argv[1:] or list(SCENES)
    for n in names:
        SCENES[n]()
        print("scene:", n)
