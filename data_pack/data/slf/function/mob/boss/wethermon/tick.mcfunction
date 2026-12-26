# Every tick while Wethermon's body exists (skills/tick): the body follows the hitbox and moves on every 2 ticks.
execute unless entity @e[tag=slf.boss_wethermon,limit=1] run return run function slf:mob/boss/wethermon/gone
execute if entity @e[tag=slf.wethermon_part,tag=!slf.part3,limit=1] run function slf:mob/boss/wethermon/rebuild
execute as @e[tag=slf.wethermon_part] at @e[tag=slf.boss_wethermon,limit=1] run tp @s ~ ~ ~ ~ 0
scoreboard players add #wethermon slf.pose 1
execute if score #wethermon slf.pose matches 2.. as @e[tag=slf.main_wethermon,limit=1] run function slf:mob/boss/wethermon/act
