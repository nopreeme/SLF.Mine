# Every tick as Lycagon while it is a shadow, at it: 14 ticks to melt, a second after its target, a second of warning, then it leaps out.
scoreboard players add @s slf.frame 1
execute if score @s slf.frame matches 14 run tag @a remove slf.lycagon_target
execute if score @s slf.frame matches 14 run tag @r[gamemode=!creative,gamemode=!spectator,distance=..32] add slf.lycagon_target
execute if score @s slf.frame matches 14..34 facing entity @a[tag=slf.lycagon_target,limit=1] feet unless entity @a[tag=slf.lycagon_target,distance=..1.4] run tp @s ^ ^ ^0.9 ~ 0
execute if score @s slf.frame matches 14..34 run particle minecraft:smoke ~ ~0.2 ~ 1 0.05 1 0.02 6
execute if score @s slf.frame matches 35 run function slf:mob/boss/lycagon/warn
execute if score @s slf.frame matches 55.. run function slf:mob/boss/lycagon/pounce
