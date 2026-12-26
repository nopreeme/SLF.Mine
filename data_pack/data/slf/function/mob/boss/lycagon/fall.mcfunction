# Every 2 ticks as the dead body's main bone, at it: it falls on its side and sinks into its shadow, which bursts into light.
scoreboard players set #lycagon slf.pose 0
execute unless score @s slf.pose matches 7 run item modify entity @e[tag=slf.lycagon_part] contents slf:mob/hurt_on
execute unless score @s slf.pose matches 7 run kill @e[tag=slf.strike,tag=slf.claws]
execute unless score @s slf.pose matches 7 run playsound minecraft:entity.wolf.whine hostile @a[distance=..48] ~ ~ ~ 2 0.5
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.frame 0
scoreboard players set @s slf.pose 7
function slf:mob/rig/lycagon/death
execute unless score @s slf.frame matches 40.. run return 0
particle minecraft:end_rod ~ ~1.2 ~ 1.6 0.7 1.6 0.12 80
particle minecraft:witch ~ ~1 ~ 1.6 0.7 1.6 0.1 60
playsound minecraft:block.amethyst_block.break hostile @a[distance=..32] ~ ~ ~ 1.5 0.5
kill @e[tag=slf.lycagon_part]
