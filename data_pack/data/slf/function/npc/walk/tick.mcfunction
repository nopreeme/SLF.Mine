# Every tick. With nobody in any of the towns (#on) only the two counters run.
scoreboard players add #second slf.walk 1
execute if score #second slf.walk matches 20.. run function slf:npc/walk/second
execute unless score #on slf.walk matches 1 run return 0
scoreboard players add #beat slf.walk 1
execute if score #beat slf.walk matches ..1 run return 0
scoreboard players set #beat slf.walk 0
execute as @e[type=minecraft:mannequin,tag=slf.walk_on] at @s run function slf:npc/walk/step
