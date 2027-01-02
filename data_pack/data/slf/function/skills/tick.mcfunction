# --- Join / rejoin: greet new players and show the class menu to anyone without a class ---
execute as @a[tag=!slf.joined] run function slf:player/first_join
execute as @a[scores={slf.leave=1..}] run function slf:player/rejoin
execute as @a[scores={slf.deaths=1..}] run function slf:mask/on_death
# everybody knows every recipe, or "New Recipe(s) Unlocked!" keeps covering the quest tracker
execute as @a[tag=!slf.recipes] run recipe give @s *
tag @a[tag=!slf.recipes] add slf.recipes

# --- Stamina: sprinting, dashing, getting it back; nobody gets hungry ---
execute as @a[gamemode=!creative,gamemode=!spectator] at @s run function slf:stamina/tick

# --- The white room: newcomers choose an origin and a class ---
execute as @a[tag=slf.choosing] run function slf:start/tick

# --- Menu trigger: /trigger slf.menu (works for players without OP) ---
execute as @a[scores={slf.menu=1..}] run function slf:menu/dispatch
scoreboard players enable @a slf.menu

# --- Quest accept buttons: /trigger slf.quest set <quest> (enabled when an NPC offers one) ---
execute as @a[scores={slf.quest=1..}] run function slf:quest/accept
execute as @a[scores={slf.shop=1..}] run function slf:shop/buy
execute as @a[scores={slf.origin=1..}] run function slf:wanderer/origin

# --- SLF mob kills from last tick (EXP by mob level, Vorpal Soul) ---
execute as @a[tag=slf.mob_kill] run function slf:mob/kill_process
execute if entity @e[tag=slf.boss,limit=1] run function slf:mob/boss/bars
execute if entity @e[tag=slf.snake_part,limit=1] run function slf:mob/boss/ravenous_snake/tick
execute as @e[type=minecraft:marker,tag=slf.snake_gate,limit=1] at @s run function slf:mob/boss/ravenous_snake/lair/gate
execute if entity @e[tag=slf.digger_part,limit=1] run function slf:mob/boss/mud_digger/tick
execute if entity @e[tag=slf.lich_part,limit=1] run function slf:mob/boss/humming_lich/tick
execute if entity @e[tag=slf.lycagon_part,limit=1] run function slf:mob/boss/lycagon/tick
execute if entity @e[tag=slf.wethermon_part,limit=1] run function slf:mob/boss/wethermon/tick
execute if entity @e[tag=slf.ctarnidd_part,limit=1] run function slf:mob/boss/ctarnidd/tick
execute if entity @e[tag=slf.siegwurm_part,limit=1] run function slf:mob/boss/siegwurm/tick
execute if entity @e[tag=slf.strike,limit=1] run function slf:mob/boss/strike/tick
execute if entity @e[tag=slf.mob_body,limit=1] run function slf:mob/body/tick
execute as @e[tag=slf.flash_mob] run function slf:mob/flash/check
execute as @e[type=minecraft:hoglin,tag=slf.ground_sheep] at @s if entity @a[distance=..48] run function slf:mob/ground_sheep/tick
execute as @e[type=minecraft:hoglin,tag=slf.almiraj] at @s if entity @a[distance=..48] run function slf:mob/almiraj/tick
execute as @e[type=minecraft:zombie,tag=slf.goblin_chief] at @s if entity @a[distance=..48] run function slf:mob/goblin_chief/tick
execute as @e[type=minecraft:hoglin,tag=slf.quad_beetle] at @s if entity @a[distance=..48] run function slf:mob/quad_beetle/tick
execute as @e[type=minecraft:zombie,tag=slf.general_dullahan] at @s if entity @a[distance=..48] run function slf:mob/general_dullahan/tick
execute as @e[type=minecraft:zombie,tag=slf.wyvern_zombie] at @s if entity @a[distance=..48] run function slf:mob/wyvern_zombie/tick
execute as @e[type=minecraft:hoglin,tag=slf.golden_scorpion] at @s if entity @a[distance=..64] run function slf:mob/golden_scorpion/tick
execute as @e[type=minecraft:hoglin,tag=slf.crystal_scorpion] at @s if entity @a[distance=..48] run function slf:mob/crystal_scorpion/tick
execute as @e[type=minecraft:bee,tag=slf.empire_bee] at @s if entity @a[distance=..48] run function slf:mob/empire_bee/tick
execute if entity @e[tag=slf.fx,limit=1] run function slf:fx/tick

# --- Class selection ---
# Trigger-based (alignment_choice + admin direct grants)
execute as @a if score @s slf.choose_class matches 1 run function slf:class/grant/swordsman
execute as @a if score @s slf.choose_class matches 2 run function slf:class/grant/fighter
execute as @a if score @s slf.choose_class matches 3 run function slf:class/grant/thief
execute as @a if score @s slf.choose_class matches 4 run function slf:class/grant/priest
execute as @a if score @s slf.choose_class matches 5 run function slf:class/grant/monk
execute as @a if score @s slf.choose_class matches 6 run function slf:class/grant/magician
execute as @a if score @s slf.choose_class matches 20 run function slf:class/grant/brawler
execute as @a if score @s slf.choose_class matches 30 run function slf:class/grant/mercenary
execute as @a if score @s slf.choose_class matches 41 run function slf:class/grant/holy_knight
execute as @a if score @s slf.choose_class matches 42 run function slf:class/grant/dark_knight
execute as @a if score @s slf.choose_class matches 1.. run scoreboard players reset @s slf.choose_class
scoreboard players enable @a[tag=!slf.class_chosen] slf.choose_class

# --- Class evolution: /trigger slf.evolve set <class id> (from the evolution menu) ---
execute as @a[scores={slf.evolve=1..}] run function slf:class/evolve_apply
scoreboard players enable @a[tag=slf.class_chosen] slf.evolve

# --- Skill focus selection ---
execute as @a if score @s slf.focus_choose matches 1 run function slf:skills/focus/power_slash
execute as @a if score @s slf.focus_choose matches 2 run function slf:skills/focus/megaton_swing
execute as @a if score @s slf.focus_choose matches 3 run function slf:skills/focus/knuckle_rush
execute as @a if score @s slf.focus_choose matches 4 run function slf:skills/focus/manbufu
execute as @a if score @s slf.focus_choose matches 5 run function slf:skills/focus/sword_of_rough_waves
execute as @a if score @s slf.focus_choose matches 6 run function slf:skills/focus/spin_slash
execute as @a if score @s slf.focus_choose matches 7 run function slf:skills/focus/tap_step
execute as @a if score @s slf.focus_choose matches 8 run function slf:skills/focus/guardian_heart
execute as @a if score @s slf.focus_choose matches 9 run function slf:skills/focus/iron_skin
execute as @a if score @s slf.focus_choose matches 11 run function slf:skills/focus/flash_counter
execute as @a if score @s slf.focus_choose matches 12 run function slf:skills/focus/total_body_takeshi
execute as @a if score @s slf.focus_choose matches 13 run function slf:skills/focus/blaze_shot
execute as @a if score @s slf.focus_choose matches 14 run function slf:skills/focus/ignition
execute as @a if score @s slf.focus_choose matches 15 run function slf:skills/focus/duelism
execute as @a if score @s slf.focus_choose matches 16 run function slf:skills/focus/one_inch_impact
execute as @a if score @s slf.focus_choose matches 17 run function slf:skills/focus/best_step
execute as @a if score @s slf.focus_choose matches 18 run function slf:skills/focus/rurusenbu
execute as @a if score @s slf.focus_choose matches 19 run function slf:skills/focus/ichinen_iwagachi
execute as @a if score @s slf.focus_choose matches 21 run function slf:skills/focus/gigaton_swing
execute as @a if score @s slf.focus_choose matches 22 run function slf:skills/focus/strong_puncher
execute as @a if score @s slf.focus_choose matches 23 run function slf:skills/focus/slash_ignition
execute as @a if score @s slf.focus_choose matches 25 run function slf:skills/focus/big_tantrum
execute as @a if score @s slf.focus_choose matches 26 run function slf:skills/focus/rechette_step
execute as @a if score @s slf.focus_choose matches 27 run function slf:skills/focus/moment_sight
execute as @a if score @s slf.focus_choose matches 28 run function slf:skills/focus/shokenda
execute as @a if score @s slf.focus_choose matches 29 run function slf:skills/focus/fighting_spirit
execute as @a if score @s slf.focus_choose matches 31 run function slf:skills/focus/terraton_corapsa
execute as @a if score @s slf.focus_choose matches 34 run function slf:skills/focus/oppression_kick
execute as @a if score @s slf.focus_choose matches 35 run function slf:skills/focus/buraitoki
execute as @a if score @s slf.focus_choose matches 36 run function slf:skills/focus/critical_assist
execute as @a if score @s slf.focus_choose matches 1.. run scoreboard players reset @s slf.focus_choose
scoreboard players enable @a[tag=slf.class_chosen] slf.focus_choose

# --- Stat spend triggers ---
# Fail message if trying to spend with 0 points
execute as @a if score @s slf.stat_hp matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_mp matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_str matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_dex matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_vit matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_agi matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_tec matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_lck matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}
execute as @a if score @s slf.stat_stm matches 1.. if score @s slf.sp_points matches ..0 run tellraw @s {"text":"You don't have any stat points to spend!","color":"red"}

# Success execution
execute as @a if score @s slf.stat_hp matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_hp
execute as @a if score @s slf.stat_mp matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_mp
execute as @a if score @s slf.stat_str matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_str
execute as @a if score @s slf.stat_dex matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_dex
execute as @a if score @s slf.stat_vit matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_vit
execute as @a if score @s slf.stat_agi matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_agi
execute as @a if score @s slf.stat_tec matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_tec
execute as @a if score @s slf.stat_lck matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_lck
execute as @a if score @s slf.stat_stm matches 1.. if score @s slf.sp_points matches 1.. run function slf:stats/spend_stm
execute as @a if score @s slf.stat_hp matches 1.. run scoreboard players reset @s slf.stat_hp
execute as @a if score @s slf.stat_mp matches 1.. run scoreboard players reset @s slf.stat_mp
execute as @a if score @s slf.stat_str matches 1.. run scoreboard players reset @s slf.stat_str
execute as @a if score @s slf.stat_dex matches 1.. run scoreboard players reset @s slf.stat_dex
execute as @a if score @s slf.stat_vit matches 1.. run scoreboard players reset @s slf.stat_vit
execute as @a if score @s slf.stat_agi matches 1.. run scoreboard players reset @s slf.stat_agi
execute as @a if score @s slf.stat_tec matches 1.. run scoreboard players reset @s slf.stat_tec
execute as @a if score @s slf.stat_lck matches 1.. run scoreboard players reset @s slf.stat_lck
execute as @a if score @s slf.stat_stm matches 1.. run scoreboard players reset @s slf.stat_stm
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_hp
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_mp
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_str
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_dex
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_vit
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_agi
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_tec
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_lck
scoreboard players enable @a[tag=slf.class_chosen] slf.stat_stm

# --- Knight alignment: only after 3 trials ---
execute as @a[tag=slf.was_knight,tag=!slf.was_holy_knight,tag=!slf.was_dark_knight] if score @s slf.knight_trials matches 3.. run function slf:class/alignment_choice

# --- NPCs look at whoever comes close, every 2 ticks ---
scoreboard players add #look_at slf.timer 1
execute if score #look_at slf.timer matches 2.. as @e[tag=slf.npc,tag=!slf.npc_attention] at @s run function slf:npc/look
execute if score #look_at slf.timer matches 2.. run scoreboard players set #look_at slf.timer 0

# --- The Diremarsh walking state, every 4 ticks ---
scoreboard players add #marsh slf.timer 1
execute if score #marsh slf.timer matches 4.. run function slf:marsh/tick
execute if score #marsh slf.timer matches 4.. run scoreboard players set #marsh slf.timer 0

# --- 20t cycle ---
scoreboard players add #timer slf.timer 1
execute if score #timer slf.timer matches 20.. as @a[tag=slf.class_chosen] run function slf:player/init_scores
execute if score #timer slf.timer matches 20.. run function slf:skills/sp_tick
execute if score #timer slf.timer matches 20.. run function slf:skills/exp_tick
execute if score #timer slf.timer matches 20.. run function slf:skills/passives
execute if score #timer slf.timer matches 20.. run function slf:mask/karma_tick
execute if score #timer slf.timer matches 20.. at @e[type=minecraft:marker,tag=slf.inn] run function slf:town/inn/second
execute if score #timer slf.timer matches 20.. run function slf:stats/apply
execute if score #timer slf.timer matches 20.. as @a[tag=slf.class_chosen] run function slf:stats/apply_derived
execute if score #timer slf.timer matches 20.. as @a if score @s slf.stat.lck matches 1.. run function slf:stats/lck_check
execute if score #timer slf.timer matches 20.. run function slf:class/select_expire
execute if score #timer slf.timer matches 20.. run function slf:altar/tick
# A world with only our own monsters (admin/own_monsters): the game's wild ones turn into ours or go. Every tick, or players see them blink.
# (`tag=`: whatever has no tag at all, so nothing of ours)
execute if score #own slf.mob_level matches 1 as @a at @s as @e[type=#slf:wild_monsters,tag=,distance=..128] at @s run function slf:mob/own/seen
execute if score #timer slf.timer matches 20.. run function slf:mob/tick
execute if score #timer slf.timer matches 20.. as @a[scores={slf.q.awaken=2}] store result score @s slf.q.herbs run clear @s minecraft:paper[minecraft:item_model="slf:wild_herb"] 0
execute if score #timer slf.timer matches 20.. as @a run function slf:ui/second
execute if score #timer slf.timer matches 20.. as @a[tag=slf.choosing] run function slf:start/second
execute if score #timer slf.timer matches 20.. run scoreboard players set #timer slf.timer 0
