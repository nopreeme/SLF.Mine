# As the tail's main bone: slf.pose 0 or 1 like the head, 3 opening like a flower (poison).
scoreboard players operation #do slf.pose = #go slf.pose
execute if score @s slf.pose matches 3 if score @s slf.frame matches ..55 run scoreboard players set #do slf.pose 3
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/ravenous_snake_tail/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/ravenous_snake_tail/walk
execute if score @s slf.pose matches 3 run return run function slf:mob/rig/ravenous_snake_tail/poison
