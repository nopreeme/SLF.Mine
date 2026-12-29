# As a player in a dash, for its 5 ticks.
scoreboard players remove @s slf.dash 1
particle minecraft:cloud ~ ~0.3 ~ 0.15 0.2 0.15 0 2
execute if score @s slf.dash matches 1.. run return 0
attribute @s minecraft:movement_speed modifier remove slf:dash
attribute @s minecraft:sneaking_speed modifier remove slf:dash
