"""Ready-made scenes for checking the UI in the real client (after `game.py start`), each saving screenshots:

    python tests/live/client/scenes.py hud level class boss status menu stats skills quests damage showcase armor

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
    armor     the Splitblade set worn by armour stands and the player (add sets to ARMOUR_SETS)
    items     the inventory holding the items in SHOW_ITEMS (new item icons)
    spear     the Ravenous Serpent Spear in hand (first and third person), then a real jab at a pig and a zombie
    held      a weapon in hand, first person and third (front and side); HELD picks the give functions
    mobs      close-ups of the full-body mobs in CLOSE_UPS, standing (front and side) and in another pose
    flash     the custom mobs flashing red when hit (goblin, Redcap, orc, Vorpal Bunny, Mud Frog; Ravenous Snake; Mud Digger;
              needs ffmpeg)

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


ARMOUR_SETS = {"splitblade": {"head": "mask_splitblade", "chest": "chest_splitblade", "legs": "pants_splitblade",
                              "feet": "boots_splitblade"},
               "secondil_guard": {"head": "mask_secondil_guard", "chest": "chest_secondil_guard", "legs": "pants_secondil_guard",
                                  "feet": "boots_secondil_guard"},
               "thirdrema_guard": {"head": "mask_thirdrema_guard", "chest": "chest_thirdrema_guard", "legs": "pants_thirdrema_guard",
                                   "feet": "boots_thirdrema_guard"},
               "guardian": {"head": "helm_guardian", "chest": "chest_guardian", "legs": "legs_guardian", "feet": "boots_guardian"},
               "leather": {"head": "leather_cap", "chest": "leather_tunic", "legs": "leather_pants", "feet": "leather_boots"},
               "battlehorn": {"head": "helm_battlehorn"}, "guard_cloak": {"chest": "guard_cloak"},
               "chainmail": {"chest": "chainmail_chestplate"}, "beginner_leather": {"chest": "beginner_leather_chestplate"}, "basic_armor": {"chest": "basic_armor_piece"},
               "basic_iron": {"head": "basic_iron_helmet", "chest": "basic_iron_chestplate", "legs": "basic_iron_leggings", "feet": "basic_iron_boots"},
               "red_hood": {"head": "red_hood"}, "lacedaemon": {"head": "helm_lacedaemon", "legs": "belt_lacedaemon"}}   # worn armour sets (tools/gen_armor.py): slot -> give function


def _give_spec(name: str) -> str:
    """The item part of give/<name>'s 'give @s <item>[...] 1' line, so the worn piece matches the real one."""
    from pathlib import Path
    f = Path(__file__).resolve().parents[3] / "data_pack" / "data" / "slf" / "function" / "give" / f"{name}.mcfunction"
    line = next(l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("give @s "))
    return line[len("give @s "):].rsplit(" ", 1)[0].strip()


def armor(name: str = "splitblade") -> None:
    """A worn armour set: three armour stands (front, turned, back) seen first person, then the player wearing it in
    third person from behind and in front."""
    setup("creative")
    pieces = {slot: _give_spec(give) for slot, give in ARMOUR_SETS[name].items()}
    g.cmd("kill @e[type=minecraft:armor_stand]")
    g.cmd("tp Holo 0.5 -60 0.5 180 0")
    for slot, spec in pieces.items():
        g.cmd(f"item replace entity Holo armor.{slot} with {spec}")
    for x, z, yaw, pose in ((-2.0, -4.5, 0, ""), (0.5, -5.0, 45, ",Pose:{RightArm:[-30f,0f,10f],LeftArm:[-20f,0f,-10f]}"),
                            (3.0, -4.5, 180, "")):
        g.cmd(f"summon minecraft:armor_stand {x} -60 {z} {{ShowArms:1b,NoBasePlate:1b,NoGravity:1b,Rotation:[{yaw}f,0f]{pose}}}")
        for slot, spec in pieces.items():
            g.cmd(f"item replace entity @e[type=minecraft:armor_stand,limit=1,sort=nearest,x={x},y=-60,z={z}] armor.{slot} with {spec}")
    time.sleep(3)
    g.key("F1"); time.sleep(1)                       # hide the HUD
    g.shot(f"{name}_stands")
    g.key("F5"); time.sleep(1); g.shot(f"{name}_back")
    g.key("F5"); time.sleep(1); g.shot(f"{name}_front")
    g.key("F5"); time.sleep(0.5); g.key("F1")
    g.cmd("kill @e[type=minecraft:armor_stand]")
    for slot in pieces: g.cmd(f"item replace entity Holo armor.{slot} with minecraft:air")


SHOW_ITEMS = ["tome_of_truth_tombguard", "inventoria_key", "seiten_skillbook", "ether_reactor", "brooch_of_faraway_prayer",
              "tome_of_truth_abyss", "abyssal_warning_bell", "ravenous_serpent_spear", "ravenous_fang"]   # give functions


def items() -> None:
    setup("survival")
    g.cmd("clear Holo")
    for n in SHOW_ITEMS: g.as_player(f"function slf:give/{n}")
    time.sleep(1)
    g.key("e"); time.sleep(1.5); g.shot("items_inventory")
    g.key("Escape"); time.sleep(0.5)


def spear() -> None:
    """The spear held, then a real jab (left click) at a pig and at a zombie 3 blocks ahead. Prints what each was left
    with: the pig poisoned, the zombie with Serpent Venom (slf.venom) as vanilla poison does nothing to the undead."""
    setup("survival")
    g.cmd("clear Holo"); g.as_player("function slf:give/ravenous_serpent_spear"); g.key("1")
    g.cmd("tp Holo 0.5 -60 0.5 180 15"); time.sleep(2)
    g.shot("spear_first_person")                    # with the HUD: F1 would hide the held item too
    g.key("F1"); g.key("F5"); g.key("F5"); time.sleep(1); g.shot("spear_third_person")
    g.key("F5"); time.sleep(0.5); g.key("F1")
    for mob in ("pig", "zombie"):
        g.cmd("kill @e[tag=slf.scene]")
        g.cmd(f'summon minecraft:{mob} 0.5 -60 -2.5 {{NoAI:1b,PersistenceRequired:1b,Tags:["slf.scene"],Rotation:[0f,0f]}}')
        time.sleep(2); g.click(1); time.sleep(0.6)
        g.shot(f"spear_jab_{mob}")
        print(mob, g.cmd("data get entity @e[tag=slf.scene,limit=1] Health"), g.cmd("data get entity @e[tag=slf.scene,limit=1] active_effects"),
              g.cmd("scoreboard players get @e[tag=slf.scene,limit=1] slf.venom"))
        time.sleep(3)
        print(mob, "3 s later", g.cmd("data get entity @e[tag=slf.scene,limit=1] Health"))
    g.cmd("kill @e[tag=slf.scene]")


HELD = ("give/togetsu_waxing", "give/ravenous_serpent_spear", "give/goblin_hand_axe")


def held() -> None:
    """Each weapon in HELD as the player sees it, then on an armour stand holding it, from the front and turned."""
    setup("creative")
    for give in HELD:
        n = give.split("/")[-1]
        g.cmd("clear Holo"); g.cmd("kill @e[type=minecraft:armor_stand]"); g.as_player(f"function slf:{give}"); g.key("1")
        g.cmd("tp Holo 0.5 -60 0.5 180 5"); time.sleep(2); g.shot(f"held_{n}_first")
        for x, yaw in ((-1.2, 0), (0.6, -90), (2.4, 90)):
            g.cmd(f"summon minecraft:armor_stand {x} -60 -2.6 {{ShowArms:1b,NoBasePlate:1b,NoGravity:1b,Rotation:[{yaw}f,0f]}}")
            g.cmd(f"item replace entity @e[type=minecraft:armor_stand,limit=1,sort=nearest,x={x},y=-60,z=-2.6] weapon.mainhand from entity Holo hotbar.0")
        g.key("F1"); time.sleep(1.5); g.shot(f"held_{n}_stands"); g.key("F1")
    g.cmd("kill @e[type=minecraft:armor_stand]")


CLOSE_UPS = {"vorpal_bunny": "_leap", "mud_frog": "_leap",
             "ravenous_snake_head": "_bite", "ravenous_snake_tail": "_open", "mud_digger": "_bite"}   # name: the other pose to show


def mobs() -> None:
    """Each mob's model close up: turned a little, from the side, and in another pose."""
    setup("creative"); g.cmd("clear Holo"); g.cmd("gamemode spectator Holo")
    for t in ("slf.mob", "slf.mob_body"): g.cmd(f"kill @e[tag={t}]")
    for n, pose in CLOSE_UPS.items():
        g.cmd("kill @e[type=minecraft:item_display,tag=slf.scene]")
        for x, yaw, m in ((-1.5, 25, n), (0.5, 90, n), (2.5, -25, n + pose)):
            g.cmd(f'summon minecraft:item_display {x} -59.5 -2 {{Tags:["slf.scene"],Rotation:[{yaw}f,0f],item:{{id:"minecraft:paper",count:1,components:{{"minecraft:item_model":"slf:{m}"}}}},transformation:{{left_rotation:[0f,1f,0f,0f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1f,1f,1f]}}}}')
        g.cmd("tp Holo 0.5 -60.4 1.2 180 8"); time.sleep(1.5); g.key("F1"); time.sleep(0.6); g.shot(f"mob_{n}"); g.key("F1")
    g.cmd("kill @e[type=minecraft:item_display,tag=slf.scene]"); g.cmd("gamemode creative Holo")


FLASH_ROWS = {"small": ([("goblin", -3.5), ("red_hat_goblin", -1.5), ("orc", 0.5), ("vorpal_bunny", 2.5), ("mud_frog", 4.5)],
                        "0.5 -59 1 180 12"),
              "snake": ([("boss/ravenous_snake", 0.5)], "0.5 -56 7 180 25"),
              "digger": ([("boss/mud_digger", 0.5)], "0.5 -55 10 180 22")}
FLASH_TAGS = ("slf.goblin", "slf.red_hat_goblin", "slf.orc", "slf.vorpal_bunny", "slf.mud_frog", "slf.snake", "slf.mud_digger")


def flash() -> None:
    """Each custom mob standing still, hit once. The flash lasts half a second, shorter than a screenshot takes, so
    this records the screen with ffmpeg and keeps a frame before the hit (flash_<row>_before) and one during the
    flash (flash_<row>_hit). The snake and the digger are bosses, so each gets a row and a wider view of its own."""
    import subprocess
    setup("creative")
    for row, (mobs, cam) in FLASH_ROWS.items():
        g.cmd("kill @e[tag=slf.mob]"); g.cmd("kill @e[tag=slf.mob_body]"); g.cmd("kill @e[type=minecraft:item]")
        for fn, x in mobs:
            g.cmd(f"execute positioned {x} -60 -5 run function slf:mob/{fn}/spawn")
        for t in FLASH_TAGS:
            g.cmd(f"execute as @e[tag={t}] run data merge entity @s {{NoAI:1b,Rotation:[0f,0f]}}")
        for fn, x in mobs:                               # the first of each kind into its place in the row, the rest gone
            tag = "slf." + fn.split("/")[-1].replace("ravenous_", "")
            g.cmd(f"tag @e[tag={tag},limit=1] add slf.scene"); g.cmd(f"tp @e[tag={tag},tag=slf.scene] {x} -60 -5 0 0")
        g.cmd("kill @e[tag=slf.mob,tag=!slf.scene]")
        g.cmd(f"tp Holo {cam}"); time.sleep(3)           # mob/tick (once a second) tags them slf.flash_mob
        g.key("F1"); time.sleep(0.5)
        rec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab", "-framerate", "20",
                                "-video_size", "1920x1080", "-i", g_display(), "-t", "1.6", f"flash_{row}_%02d.png"])
        time.sleep(0.4)
        g.cmd("execute as @e[tag=slf.flash_mob] run damage @s 1 minecraft:player_attack by Holo")
        rec.wait(); g.key("F1")
        from pathlib import Path
        from PIL import Image
        frames = sorted(Path(".").glob(f"flash_{row}_[0-9][0-9].png"))
        def red(f):                                      # how red the middle of the screen is: the flash frame is the reddest
            im = Image.open(f).convert("RGB").crop((260, 200, 1660, 800)).resize((70, 30)); px = im.load()
            return sum(px[x, y][0] - (px[x, y][1] + px[x, y][2]) / 2 for x in range(70) for y in range(30))
        hit = max(frames, key=red)
        frames[1].rename(f"flash_{row}_before.png"); hit.rename(f"flash_{row}_hit.png")
        for f in frames: f.unlink(missing_ok=True)
    g.cmd("kill @e[tag=slf.mob]"); g.cmd("kill @e[tag=slf.mob_body]"); g.cmd("kill @e[type=minecraft:item]")


def g_display() -> str:
    from game import DISPLAY
    return DISPLAY


SCENES = {"hud": hud, "level": level, "class": class_change, "boss": boss, "status": status, "menu": menu,
          "stats": stats, "skills": skills, "quests": quests, "damage": damage, "showcase": showcase,
          "armor": armor, "items": items, "spear": spear, "held": held, "mobs": mobs, "flash": flash}

if __name__ == "__main__":
    names = sys.argv[1:] or list(SCENES)
    for n in names:
        SCENES[n]()
        print("scene:", n)
