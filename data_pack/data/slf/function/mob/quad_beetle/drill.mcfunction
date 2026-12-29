# As a flying Quad Beetle, at it: 0.75 blocks along the way it faces, up a block or down a slope. A wall stops it hard.
execute positioned ^ ^ ^2 unless block ~ ~1.1 ~ #minecraft:replaceable run return run function slf:mob/quad_beetle/crash
execute positioned ^ ^ ^2 unless block ~ ~0.1 ~ #minecraft:replaceable unless block ~ ~2.4 ~ #minecraft:replaceable run return run function slf:mob/quad_beetle/crash
execute positioned ^ ^ ^2 store success score #up slf.beetle unless block ~ ~0.1 ~ #minecraft:replaceable
execute if score #up slf.beetle matches 1 run tp @s ^ ^1 ^0.75
execute if score #up slf.beetle matches 0 run tp @s ^ ^ ^0.75
execute at @s run function slf:mob/quad_beetle/fall
particle minecraft:cloud ^ ^1.4 ^-1.5 0.6 0.6 0.6 0.02 4
particle minecraft:sweep_attack ^ ^1.4 ^2.2 0.4 0.4 0.4 0 1
execute at @s positioned ^ ^0.8 ^1.8 as @a[distance=..2.2,gamemode=!creative,gamemode=!spectator,tag=!slf.qb_struck] run function slf:mob/quad_beetle/struck
# monsters in its way are hit as well
execute at @s positioned ^ ^0.8 ^1.8 as @e[type=#slf:drilled,distance=..2.2,tag=!slf.qb_struck,tag=!slf.quad_beetle] run function slf:mob/quad_beetle/struck
