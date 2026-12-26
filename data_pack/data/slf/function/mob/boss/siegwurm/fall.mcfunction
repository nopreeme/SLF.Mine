# Every 2 ticks as the dead body's main bone, at it: he folds his wings, drops out of the sky and crashes. slf.timer: how long he falls.
scoreboard players set #siegwurm slf.pose 0
execute unless score @s slf.pose matches 7 run item modify entity @e[tag=slf.siegwurm_part] contents slf:mob/hurt_on
execute unless score @s slf.pose matches 7 run playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..96] ~ ~ ~ 3 0.6
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.timer 0
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.frame 0
scoreboard players set @s slf.pose 7
# Still in the air: 2 blocks further down, wings up (the movement waits at tick 14).
scoreboard players add @s slf.timer 1
execute if score @s slf.frame matches 14 if score @s slf.timer matches ..150 if block ~ ~-1 ~ #minecraft:replaceable if block ~ ~-2 ~ #minecraft:replaceable run return run function slf:mob/boss/siegwurm/drop
execute if score @s slf.frame matches 14 run function slf:mob/boss/siegwurm/crash
function slf:mob/rig/siegwurm/death
execute unless score @s slf.frame matches 60.. run return 0
particle minecraft:end_rod ~ ~2 ~ 3 1 3 0.14 120
particle minecraft:wax_on ~ ~2 ~ 3 1 3 1 80
playsound minecraft:block.amethyst_block.break hostile @a[distance=..48] ~ ~ ~ 2 0.5
kill @e[tag=slf.siegwurm_part]
