# As a charging Ground Sheep, at it: one step of 0.65 blocks along the way it faces, up a block or down a slope. A wall ends the charge.
execute positioned ^ ^ ^1.3 unless block ~ ~1.1 ~ #minecraft:replaceable run return run function slf:mob/ground_sheep/crash
execute positioned ^ ^ ^1.3 unless block ~ ~0.1 ~ #minecraft:replaceable unless block ~ ~1.9 ~ #minecraft:replaceable run return run function slf:mob/ground_sheep/crash
execute positioned ^ ^ ^1.3 store success score #up slf.sheep unless block ~ ~0.1 ~ #minecraft:replaceable
execute if score #up slf.sheep matches 1 run tp @s ^ ^1 ^0.65
execute if score #up slf.sheep matches 0 run tp @s ^ ^ ^0.65
execute at @s run function slf:mob/ground_sheep/fall
particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.1 ~ 0.4 0.1 0.4 0.1 4
execute if predicate {condition:"minecraft:random_chance",chance:0.4} run playsound minecraft:entity.goat.step hostile @a ~ ~ ~ 1.5 0.6
execute at @s positioned ^ ^0.5 ^1.3 as @a[distance=..1.7,gamemode=!creative,gamemode=!spectator,tag=!slf.gs_struck] run function slf:mob/ground_sheep/struck
