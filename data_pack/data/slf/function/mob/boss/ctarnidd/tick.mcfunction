# Every tick while Ctarnidd's body exists (skills/tick): the body follows the elder guardian and moves on every 2 ticks.
execute unless entity @e[tag=slf.boss_ctarnidd,limit=1] run return run function slf:mob/boss/ctarnidd/gone
execute if entity @e[tag=slf.ctarnidd_part,tag=!slf.part3,limit=1] run function slf:mob/boss/ctarnidd/rebuild
execute as @e[tag=slf.ctarnidd_part] at @e[tag=slf.boss_ctarnidd,limit=1] run tp @s ~ ~ ~ ~ 0
scoreboard players add #ctarnidd slf.pose 1
execute if score #ctarnidd slf.pose matches 2.. as @e[tag=slf.main_ctarnidd,limit=1] run function slf:mob/boss/ctarnidd/act
