# Every tick while any part of the snake exists (skills/tick). The head sits on the ravager and each coil stays a fixed distance
# behind the one in front, facing it. All of it moves on every 2 ticks (act).
execute unless entity @e[tag=slf.snake,limit=1] run return run function slf:mob/boss/ravenous_snake/gone
execute if entity @e[tag=slf.snake_part,tag=!slf.part3,limit=1] run function slf:mob/boss/ravenous_snake/rebuild
# Its own poison does not hurt it (a pool can reach it while it lies coiled up)
effect clear @e[tag=slf.snake,limit=1] minecraft:poison
execute as @e[tag=slf.seg0] at @e[tag=slf.snake,limit=1] run tp @s ~ ~ ~ ~ 0
execute as @e[tag=slf.seg1] at @e[tag=slf.seg0,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg0,limit=1] feet
execute as @e[tag=slf.seg2] at @e[tag=slf.seg1,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg1,limit=1] feet
execute as @e[tag=slf.seg3] at @e[tag=slf.seg2,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg2,limit=1] feet
execute as @e[tag=slf.seg4] at @e[tag=slf.seg3,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg3,limit=1] feet
execute as @e[tag=slf.seg5] at @e[tag=slf.seg4,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg4,limit=1] feet
execute as @e[tag=slf.seg6] at @e[tag=slf.seg5,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg5,limit=1] feet
execute as @e[tag=slf.seg7] at @e[tag=slf.seg6,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg6,limit=1] feet
execute as @e[tag=slf.seg8] at @e[tag=slf.seg7,limit=1] facing entity @s feet run tp @s ^ ^ ^1.5 facing entity @e[tag=slf.seg7,limit=1] feet
scoreboard players add #snake slf.pose 1
execute if score #snake slf.pose matches 2.. run function slf:mob/boss/ravenous_snake/act
execute as @e[tag=slf.snake,limit=1] at @s run function slf:mob/boss/bar {id:"ravenous_snake"}
