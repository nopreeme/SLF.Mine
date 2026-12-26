# Every 2 ticks as the dead body's main bone, at it: he kneels, plants the blade and lets go. Cherry petals, as in the Hidden Garden.
scoreboard players set #wethermon slf.pose 0
execute unless score @s slf.pose matches 7 run item modify entity @e[tag=slf.wethermon_part] contents slf:mob/hurt_off
execute unless score @s slf.pose matches 7 run kill @e[tag=slf.strike,tag=slf.bolt]
execute unless score @s slf.pose matches 7 run playsound minecraft:block.anvil.land hostile @a[distance=..48] ~ ~ ~ 0.6 0.6
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.frame 0
scoreboard players set @s slf.pose 7
function slf:mob/rig/wethermon/death
particle minecraft:cherry_leaves ~ ~4 ~ 2 0.6 2 0 6
execute unless score @s slf.frame matches 64.. run return 0
particle minecraft:end_rod ~ ~1.6 ~ 0.7 1 0.7 0.1 80
particle minecraft:cherry_leaves ~ ~2.5 ~ 1.2 1 1.2 0 80
playsound minecraft:block.amethyst_block.break hostile @a[distance=..32] ~ ~ ~ 1.5 0.7
kill @e[tag=slf.wethermon_part]
