# As a Ground Sheep moved by functions, at it: it has no weight of its own then, so it comes down here, up to a block a tick.
execute unless block ~ ~-0.1 ~ #minecraft:replaceable run return 0
execute if block ~ ~-0.6 ~ #minecraft:replaceable if block ~ ~-1 ~ #minecraft:replaceable run return run tp @s ~ ~-1 ~
execute align y run tp @s ~ ~ ~
