# {x, y, z}: the small steps don't add up to an error
$execute as @e[type=minecraft:interaction,tag=slf.npc_touch,distance=..0.6,limit=1] run tp @s $(x) $(y) $(z)
$tp @s $(x) $(y) $(z)
