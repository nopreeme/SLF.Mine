# {x}: a small step to the side. It is off its line then, and heads for the end of the leg from where it is (npc/walk/off).
$execute as @e[type=minecraft:interaction,tag=slf.npc_touch,distance=..0.4,limit=1] run tp @s ^$(x) ^ ^0.06
$tp @s ^$(x) ^ ^0.06
tag @s add slf.walk_off
