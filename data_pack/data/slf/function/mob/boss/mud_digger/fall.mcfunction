# Every 2 ticks as the dead body's main bone, at it.
scoreboard players set #digger slf.pose 0
execute unless score @s slf.pose matches 7 run item modify entity @e[tag=slf.digger_part] contents slf:mob/hurt_on
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.frame 0
scoreboard players set @s slf.pose 7
function slf:mob/rig/mud_digger/death
execute unless score @s slf.frame matches 38.. run return 0
particle minecraft:end_rod ~ ~1.2 ~ 1.4 0.7 1.4 0.12 60
particle minecraft:poof ~ ~1 ~ 1.5 0.7 1.5 0.05 40
playsound minecraft:block.amethyst_block.break hostile @a[distance=..32] ~ ~ ~ 1.5 0.6
kill @e[tag=slf.digger_part]
