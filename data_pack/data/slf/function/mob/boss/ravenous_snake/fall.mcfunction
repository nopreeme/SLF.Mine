# Every 2 ticks as the dead snake's main bone.
scoreboard players set #snake slf.pose 0
execute unless score @s slf.pose matches 7 run item modify entity @e[tag=slf.snake_part] contents slf:mob/hurt_on
execute unless score @s slf.pose matches 7 run scoreboard players set @e[tag=slf.main_ravenous_snake_tail] slf.frame 0
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.hurt 0
execute unless score @s slf.pose matches 7 run scoreboard players set @s slf.frame 0
scoreboard players set @s slf.pose 7
function slf:mob/rig/ravenous_snake_head/death
function slf:mob/rig/ravenous_snake_coils/death
execute as @e[tag=slf.main_ravenous_snake_tail,limit=1] run function slf:mob/rig/ravenous_snake_tail/death
execute unless score @s slf.frame matches 38.. run return 0
execute at @e[tag=slf.snake_part] run particle minecraft:end_rod ~ ~0.8 ~ 0.6 0.4 0.6 0.08 5
execute at @e[tag=slf.snake_part] run particle minecraft:poof ~ ~0.6 ~ 0.5 0.3 0.5 0.03 3
execute at @s run playsound minecraft:block.amethyst_block.break hostile @a[distance=..32] ~ ~ ~ 1.5 0.7
kill @e[tag=slf.snake_part]
scoreboard players set #snake_rest slf.timer 900
