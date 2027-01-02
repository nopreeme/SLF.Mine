# Every 2 ticks as the body's main bone: picks the animation (mob/rig/siegwurm). slf.frame: how many ticks into it. slf.pose:
#   0 hovering, 1 flying, 2 breathing fire, 7 dying (gone)
# A ghast's fireballs come 60 ticks apart as long as it sees its prey. slf.timer (of this bone): how many ticks since the last one. So the
# dragon rears its head back in time for the next, and if a fireball comes unexpectedly (the first one) it strikes right then.
scoreboard players set #siegwurm slf.pose 0
scoreboard players set #do slf.pose 0
execute as @e[tag=slf.boss_siegwurm,limit=1] if predicate slf:walking run scoreboard players set #do slf.pose 1
scoreboard players add @s slf.timer 2
execute if score @s slf.timer matches 42..58 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2..39 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 40.. run scoreboard players set @s slf.frame 0
execute if score @s slf.pose matches 0..1 if score #do slf.pose matches 0..1 if score @s slf.frame matches 2.. run scoreboard players operation #do slf.pose = @s slf.pose
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute at @s as @e[type=minecraft:fireball,tag=!slf.breathed,distance=..16] run function slf:mob/boss/siegwurm/breath
execute if score @s slf.pose matches 0..1 if score @s slf.frame matches 8 at @s run playsound minecraft:entity.ender_dragon.flap hostile @a[distance=..64] ~ ~ ~ 2 0.7
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2 at @s run playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..64] ~ ~ ~ 1.5 1.1
execute if score @s slf.pose matches 2 if score @s slf.frame matches 2 at @s rotated ~ 0 run function slf:vfx/boss_cone_warn
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/siegwurm/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/siegwurm/walk
execute if score @s slf.pose matches 2 run return run function slf:mob/rig/siegwurm/attack
