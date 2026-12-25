# Every 2 ticks as the body's main bone: picks the animation (mob/rig/mud_digger). slf.frame: how many ticks into it. slf.pose:
#   0 standing, 1 walking, 2 biting (its prey within 5 blocks), 3 diving, 4 underground, 5 bursting out, 6 roaring, 7 dying (gone)
# A bite that has begun is finished. 3, 5 and 6 are started by dive, emerge and phase2.
scoreboard players set #digger slf.pose 0
scoreboard players set #do slf.pose 0
execute as @e[tag=slf.mud_digger,limit=1] if predicate slf:walking run scoreboard players set #do slf.pose 1
execute as @e[tag=slf.mud_digger,limit=1] at @s on target if entity @s[distance=..5] run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2..19 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 20.. run scoreboard players set @s slf.frame 0
execute if entity @e[tag=slf.mud_digger,tag=slf.dug,limit=1] run scoreboard players set #do slf.pose 4
execute if score @s slf.pose matches 3 if score @s slf.frame matches ..15 run scoreboard players set #do slf.pose 3
execute if score @s slf.pose matches 5 if score @s slf.frame matches ..25 run scoreboard players set #do slf.pose 5
execute if score @s slf.pose matches 6 if score @s slf.frame matches ..19 run scoreboard players set #do slf.pose 6
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 2 unless score @s slf.frame matches 12..14 as @e[tag=slf.mud_digger,limit=1] run function slf:mob/boss/hit {part:"slf.main_mud_digger"}
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/mud_digger/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/mud_digger/walk
execute if score @s slf.pose matches 2 run return run function slf:mob/rig/mud_digger/attack
execute if score @s slf.pose matches 3 run return run function slf:mob/rig/mud_digger/dive
execute if score @s slf.pose matches 4 run return run function slf:mob/rig/mud_digger/under
execute if score @s slf.pose matches 5 run return run function slf:mob/rig/mud_digger/burst
execute if score @s slf.pose matches 6 run return run function slf:mob/rig/mud_digger/roar
