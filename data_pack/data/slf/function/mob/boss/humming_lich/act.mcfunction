# Every 2 ticks as the body's main bone: picks the animation (mob/rig/humming_lich). slf.frame: how many ticks into it. slf.pose:
#   0 floating, 1 gliding, 2 striking (its prey within 4.5 blocks), 3 calling the grudge, 4 singing, 5 splitting, 7 dying (gone)
# A blow that has begun is finished. 3, 4 and 5 are started by play; it stands still until they are over.
scoreboard players set #lich slf.pose 0
scoreboard players set #do slf.pose 0
execute as @e[tag=slf.humming_lich,limit=1] if predicate slf:walking run scoreboard players set #do slf.pose 1
execute as @e[tag=slf.humming_lich,limit=1] at @s on target if entity @s[distance=..4.5] run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2..19 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 20.. run scoreboard players set @s slf.frame 0
execute if score @s slf.pose matches 3 if score @s slf.frame matches ..39 run scoreboard players set #do slf.pose 3
execute if score @s slf.pose matches 4 if score @s slf.frame matches ..59 run scoreboard players set #do slf.pose 4
execute if score @s slf.pose matches 5 if score @s slf.frame matches ..39 run scoreboard players set #do slf.pose 5
execute if score @s slf.pose matches 3..5 unless score #do slf.pose matches 3..5 run data modify entity @e[tag=slf.humming_lich,limit=1] NoAI set value 0b
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 2 unless score @s slf.frame matches 12..14 as @e[tag=slf.humming_lich,limit=1] run function slf:mob/boss/hit {part:"slf.main_humming_lich"}
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/humming_lich/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/humming_lich/walk
execute if score @s slf.pose matches 2 run return run function slf:mob/rig/humming_lich/attack
execute if score @s slf.pose matches 3 run return run function slf:mob/rig/humming_lich/cast
execute if score @s slf.pose matches 4 run return run function slf:mob/rig/humming_lich/sing
execute if score @s slf.pose matches 5 run return run function slf:mob/rig/humming_lich/split
