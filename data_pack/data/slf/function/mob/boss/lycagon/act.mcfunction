# Every 2 ticks as the body's main bone: picks the animation (mob/rig/lycagon). slf.frame: how many ticks into it. slf.pose:
#   0 standing, 1 walking, 2 biting (its prey within 5 blocks), 3 howling, 4 melting into its shadow, 5 a shadow, 6 leaping out, 7 dying (gone)
# A bite that has begun is finished. 3, 4 and 6 are started by howl, sink and pounce.
scoreboard players set #lycagon slf.pose 0
scoreboard players set #do slf.pose 0
execute as @e[tag=slf.boss_lycagon,limit=1] if predicate slf:walking run scoreboard players set #do slf.pose 1
execute as @e[tag=slf.boss_lycagon,limit=1] at @s on target if entity @s[distance=..5] run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2..19 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 20.. run scoreboard players set @s slf.frame 0
execute if score @s slf.pose matches 3 if score @s slf.frame matches ..45 run scoreboard players set #do slf.pose 3
execute if score @s slf.pose matches 3 if score @s slf.frame matches 46.. as @e[tag=slf.boss_lycagon,limit=1] run data modify entity @s NoAI set value 0b
execute if entity @e[tag=slf.boss_lycagon,tag=slf.sunk,limit=1] run scoreboard players set #do slf.pose 5
execute if score @s slf.pose matches 4 if score @s slf.frame matches ..13 run scoreboard players set #do slf.pose 4
execute if score @s slf.pose matches 6 if score @s slf.frame matches ..27 run scoreboard players set #do slf.pose 6
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 2 unless score @s slf.frame matches 12..14 as @e[tag=slf.boss_lycagon,limit=1] run function slf:mob/boss/hit {part:"slf.main_lycagon"}
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/lycagon/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/lycagon/walk
execute if score @s slf.pose matches 2 run return run function slf:mob/rig/lycagon/attack
execute if score @s slf.pose matches 3 run return run function slf:mob/rig/lycagon/howl
execute if score @s slf.pose matches 4 run return run function slf:mob/rig/lycagon/sink
execute if score @s slf.pose matches 5 run return run function slf:mob/rig/lycagon/under
execute if score @s slf.pose matches 6 run return run function slf:mob/rig/lycagon/pounce
