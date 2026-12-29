# As a Queen who may command: does she have prey within 20 blocks?
scoreboard players set #prey slf.bee 0
execute on target if entity @s[distance=..20] run scoreboard players set #prey slf.bee 1
execute if score #prey slf.bee matches 0 run return 0
scoreboard players set @s slf.call 1
tag @s add slf.eb_call
playsound minecraft:entity.bee.loop_aggressive hostile @a ~ ~ ~ 2 0.6
