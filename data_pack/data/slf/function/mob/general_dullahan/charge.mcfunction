# As General Dullahan at a gallop, at it: one step of 0.8 blocks along the way it faces, up a block or down a slope. A wall ends the charge.
# whoever an earlier charge has hit can be hit again (it may have died before its charge ended)
execute if score @s slf.ride matches 29 run tag @a remove slf.gd_met
execute if score @s slf.ride matches 29 run function slf:vfx/dullahan_cleave
execute positioned ^ ^ ^1.4 unless block ~ ~1.1 ~ #minecraft:replaceable run return run function slf:mob/general_dullahan/crash
execute positioned ^ ^ ^1.4 unless block ~ ~0.1 ~ #minecraft:replaceable unless block ~ ~2.1 ~ #minecraft:replaceable run return run function slf:mob/general_dullahan/crash
execute positioned ^ ^ ^1.4 store success score #up slf.ride unless block ~ ~0.1 ~ #minecraft:replaceable
execute if score #up slf.ride matches 1 run tp @s ^ ^1 ^0.8
execute if score #up slf.ride matches 0 run tp @s ^ ^ ^0.8
execute at @s run function slf:mob/ground_sheep/fall
particle minecraft:dragon_breath ~ ~0.2 ~ 0.5 0.1 0.5 0.02 4
particle minecraft:sweep_attack ^-1.4 ^1.5 ^1.4 0.2 0.1 0.2 0 1
execute if score @s slf.ride matches 32 run playsound minecraft:entity.skeleton_horse.gallop_water hostile @a ~ ~ ~ 2 0.6
execute if predicate {condition:"minecraft:random_chance",chance:0.35} run playsound minecraft:entity.horse.gallop hostile @a ~ ~ ~ 2.5 0.6
execute at @s positioned ^-0.5 ^0.5 ^1.4 as @a[distance=..2.2,gamemode=!creative,gamemode=!spectator,tag=!slf.gd_met] run function slf:mob/general_dullahan/meet
