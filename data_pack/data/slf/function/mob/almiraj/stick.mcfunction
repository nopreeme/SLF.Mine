# As an Almiraj that ran into something, at it: its horn is stuck for 3 seconds.
tag @s remove slf.al_dash
tag @s add slf.al_stuck
scoreboard players set @s slf.alm 100
playsound minecraft:item.trident.hit_ground hostile @a ~ ~ ~ 2 0.8
playsound minecraft:block.wood.hit hostile @a ~ ~ ~ 2 0.6
particle minecraft:block{block_state:"minecraft:oak_log"} ^ ^0.8 ^1.2 0.15 0.15 0.15 0.1 20
execute as @p[distance=..16,gamemode=!creative,gamemode=!spectator] unless score @s slf.alm_told matches 1 run function slf:mob/almiraj/tell
