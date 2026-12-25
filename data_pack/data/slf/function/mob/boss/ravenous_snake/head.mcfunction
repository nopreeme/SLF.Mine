# As the head's main bone: slf.pose 0 swaying, 1 on the move, 2 striking (its prey within 5 blocks), 7 dying (gone); slf.frame: how many ticks into
# it. A strike that has begun is finished.
scoreboard players operation #do slf.pose = #go slf.pose
execute as @e[tag=slf.snake,limit=1] at @s on target if entity @s[distance=..5] run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2..19 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 20.. run scoreboard players set @s slf.frame 0
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 2 unless score @s slf.frame matches 12..14 as @e[tag=slf.snake,limit=1] run function slf:mob/boss/hit {part:"slf.main_ravenous_snake_head"}
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/ravenous_snake_head/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/ravenous_snake_head/walk
execute if score @s slf.pose matches 2 run return run function slf:mob/rig/ravenous_snake_head/attack
