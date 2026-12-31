# As a charging Almiraj, at it: one step of 0.8 blocks along the way it faces, up a block or down a slope. In a tree or a wall its horn gets stuck.
execute positioned ^ ^ ^1.4 unless block ~ ~1.1 ~ #minecraft:replaceable run return run function slf:mob/almiraj/stick
execute positioned ^ ^ ^1.4 unless block ~ ~0.1 ~ #minecraft:replaceable unless block ~ ~1.9 ~ #minecraft:replaceable run return run function slf:mob/almiraj/stick
execute positioned ^ ^ ^0.9 store success score #up slf.alm unless block ~ ~0.1 ~ #minecraft:replaceable
execute if score #up slf.alm matches 1 run tp @s ^ ^1 ^0.8
execute if score #up slf.alm matches 0 run tp @s ^ ^ ^0.8
execute at @s run function slf:mob/ground_sheep/fall
particle minecraft:block{block_state:"minecraft:grass_block"} ~ ~0.1 ~ 0.2 0.1 0.2 0.1 2
execute at @s positioned ^ ^0.4 ^0.9 as @p[distance=..1.4,gamemode=!creative,gamemode=!spectator] run function slf:mob/almiraj/struck
