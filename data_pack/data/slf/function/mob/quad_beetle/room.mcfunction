# At a mob in a cave: is there room for a beetle here (3 x 3 blocks, 3 high)? Returns 1 if so.
execute if block ~ ~-0.5 ~ #minecraft:replaceable run return 0
execute unless block ~-1 ~ ~-1 #minecraft:replaceable run return 0
execute unless block ~-1 ~ ~ #minecraft:replaceable run return 0
execute unless block ~-1 ~ ~1 #minecraft:replaceable run return 0
execute unless block ~ ~ ~-1 #minecraft:replaceable run return 0
execute unless block ~ ~ ~ #minecraft:replaceable run return 0
execute unless block ~ ~ ~1 #minecraft:replaceable run return 0
execute unless block ~1 ~ ~-1 #minecraft:replaceable run return 0
execute unless block ~1 ~ ~ #minecraft:replaceable run return 0
execute unless block ~1 ~ ~1 #minecraft:replaceable run return 0
execute unless block ~-1 ~1 ~-1 #minecraft:replaceable run return 0
execute unless block ~-1 ~1 ~ #minecraft:replaceable run return 0
execute unless block ~-1 ~1 ~1 #minecraft:replaceable run return 0
execute unless block ~ ~1 ~-1 #minecraft:replaceable run return 0
execute unless block ~ ~1 ~ #minecraft:replaceable run return 0
execute unless block ~ ~1 ~1 #minecraft:replaceable run return 0
execute unless block ~1 ~1 ~-1 #minecraft:replaceable run return 0
execute unless block ~1 ~1 ~ #minecraft:replaceable run return 0
execute unless block ~1 ~1 ~1 #minecraft:replaceable run return 0
execute unless block ~-1 ~2 ~-1 #minecraft:replaceable run return 0
execute unless block ~-1 ~2 ~ #minecraft:replaceable run return 0
execute unless block ~-1 ~2 ~1 #minecraft:replaceable run return 0
execute unless block ~ ~2 ~-1 #minecraft:replaceable run return 0
execute unless block ~ ~2 ~ #minecraft:replaceable run return 0
execute unless block ~ ~2 ~1 #minecraft:replaceable run return 0
execute unless block ~1 ~2 ~-1 #minecraft:replaceable run return 0
execute unless block ~1 ~2 ~ #minecraft:replaceable run return 0
execute unless block ~1 ~2 ~1 #minecraft:replaceable run return 0
execute if entity @e[tag=slf.quad_beetle,distance=..24] run return 0
return 1
