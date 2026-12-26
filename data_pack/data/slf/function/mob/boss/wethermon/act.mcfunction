# Every 2 ticks as the body's main bone: picks the animation (mob/rig/wethermon). slf.frame: how many ticks into it. slf.pose:
#   0 standing, 1 walking, 2 cutting (its prey within 4.5 blocks), 3 Wind Slash, 4 Thunderclap, 5 Nimbus Fist, 6 waking up, 7 dying (gone)
# A cut that has begun is finished. 3 to 6 are started by the function of that name; it stands still until they end.
scoreboard players set #wethermon slf.pose 0
scoreboard players set #do slf.pose 0
execute as @e[tag=slf.boss_wethermon,limit=1] if predicate slf:walking run scoreboard players set #do slf.pose 1
execute as @e[tag=slf.boss_wethermon,limit=1] at @s on target if entity @s[distance=..4.5] run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2..19 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 20.. run scoreboard players set @s slf.frame 0
execute if score @s slf.pose matches 3 if score @s slf.frame matches ..35 run scoreboard players set #do slf.pose 3
execute if score @s slf.pose matches 4 if score @s slf.frame matches ..71 run scoreboard players set #do slf.pose 4
execute if score @s slf.pose matches 5 if score @s slf.frame matches ..45 run scoreboard players set #do slf.pose 5
execute if score @s slf.pose matches 6 if score @s slf.frame matches ..53 run scoreboard players set #do slf.pose 6
execute if score @s slf.pose matches 3..6 unless score #do slf.pose matches 3..6 as @e[tag=slf.boss_wethermon,limit=1] run data modify entity @s NoAI set value 0b
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 2 unless score @s slf.frame matches 12..14 as @e[tag=slf.boss_wethermon,limit=1] run function slf:mob/boss/hit {part:"slf.main_wethermon"}
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/wethermon/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/wethermon/walk
execute if score @s slf.pose matches 2 run return run function slf:mob/rig/wethermon/attack
execute if score @s slf.pose matches 3 run return run function slf:mob/rig/wethermon/slash
execute if score @s slf.pose matches 4 run return run function slf:mob/rig/wethermon/thunder
execute if score @s slf.pose matches 5 run return run function slf:mob/rig/wethermon/fist
execute if score @s slf.pose matches 6 run return run function slf:mob/rig/wethermon/awaken
