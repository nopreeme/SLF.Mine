# As a charging Crystal Scorpion, at it: 0.9 blocks along the way it faces, up a block or down a slope. A wall ends the charge.
execute positioned ^ ^ ^2 unless block ~ ~1.1 ~ #minecraft:replaceable run return run function slf:mob/crystal_scorpion/recover
execute positioned ^ ^ ^2 unless block ~ ~0.1 ~ #minecraft:replaceable unless block ~ ~2.1 ~ #minecraft:replaceable run return run function slf:mob/crystal_scorpion/recover
execute positioned ^ ^ ^2 store success score #up slf.scorp unless block ~ ~0.1 ~ #minecraft:replaceable
execute if score #up slf.scorp matches 1 run tp @s ^ ^1 ^0.9
execute if score #up slf.scorp matches 0 run tp @s ^ ^ ^0.9
execute at @s run function slf:mob/ground_sheep/fall
particle minecraft:snowflake ~ ~0.3 ~ 1 0.2 1 0.08 6
execute if predicate {condition:"minecraft:random_chance",chance:0.4} run playsound minecraft:block.amethyst_block.step hostile @a ~ ~ ~ 2 0.6
execute at @s positioned ^ ^0.6 ^2 as @a[distance=..2.4,gamemode=!creative,gamemode=!spectator,tag=!slf.cs_struck] run function slf:mob/crystal_scorpion/struck
