# Every tick while the Mud Digger's body exists (skills/tick): the body follows the hitbox and moves on every 2 ticks.
execute unless entity @e[tag=slf.mud_digger,limit=1] run return run function slf:mob/boss/mud_digger/gone
execute if entity @e[tag=slf.digger_part,tag=!slf.part3,limit=1] run function slf:mob/boss/mud_digger/rebuild
execute as @e[tag=slf.mud_digger,tag=slf.hunting,limit=1] at @s run function slf:mob/boss/mud_digger/hunt
execute as @e[tag=slf.digger_part] at @e[tag=slf.mud_digger,limit=1] run tp @s ~ ~ ~ ~ 0
scoreboard players add #digger slf.pose 1
execute if score #digger slf.pose matches 2.. as @e[tag=slf.main_mud_digger,limit=1] run function slf:mob/boss/mud_digger/act
execute as @e[tag=slf.mud_digger,limit=1] at @s run function slf:mob/boss/bar {id:"mud_digger"}
