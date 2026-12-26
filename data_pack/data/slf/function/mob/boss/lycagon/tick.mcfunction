# Every tick while Lycagon's body exists (skills/tick): the body follows the wolf and moves on every 2 ticks.
execute unless entity @e[tag=slf.boss_lycagon,limit=1] run return run function slf:mob/boss/lycagon/gone
execute if entity @e[tag=slf.lycagon_part,tag=!slf.part3,limit=1] run function slf:mob/boss/lycagon/rebuild
execute as @e[tag=slf.boss_lycagon,tag=slf.sunk,limit=1] at @s run function slf:mob/boss/lycagon/shadow
execute as @e[tag=slf.lycagon_part] at @e[tag=slf.boss_lycagon,limit=1] run tp @s ~ ~ ~ ~ 0
scoreboard players add #lycagon slf.pose 1
execute if score #lycagon slf.pose matches 2.. as @e[tag=slf.main_lycagon,limit=1] run function slf:mob/boss/lycagon/act
