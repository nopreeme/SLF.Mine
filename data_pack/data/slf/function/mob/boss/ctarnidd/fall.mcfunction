# Every 2 ticks as the dead body's main bone, at it: it folds up and comes apart into light, the way magic does.
scoreboard players set #ctarnidd slf.pose 0
execute unless score @s slf.pose matches 7 run item modify entity @e[tag=slf.ctarnidd_part] contents slf:mob/hurt_on
execute unless score @s slf.pose matches 7 run playsound minecraft:entity.elder_guardian.death hostile @a[distance=..48] ~ ~ ~ 2 0.5
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.frame 0
scoreboard players set @s slf.pose 7
function slf:mob/rig/ctarnidd/death
execute if score @s slf.frame matches 20.. run particle minecraft:end_rod ~ ~2 ~ 1.4 1 1.4 0.04 6
execute unless score @s slf.frame matches 50.. run return 0
particle minecraft:end_rod ~ ~1.6 ~ 1.6 0.8 1.6 0.14 90
particle minecraft:witch ~ ~1.6 ~ 1.8 1 1.8 0.1 80
playsound minecraft:block.amethyst_block.break hostile @a[distance=..32] ~ ~ ~ 1.5 0.5
kill @e[tag=slf.ctarnidd_part]
