# As an Empire Bee whose Queen is dead or gone, at it: the swarm falls apart. It flies off and from now on only fights back when hit.
tag @s remove slf.eb_swarm
tag @s add slf.eb_lost
data merge entity @s {anger_end_time:-1L}
data remove entity @s angry_at
effect clear @s minecraft:strength
attribute @s minecraft:flying_speed base set 0.6
data modify storage slf:mob push set value [0d,0.4d,0d]
execute store result storage slf:mob push[0] double 0.01 run random value -80..80
execute store result storage slf:mob push[2] double 0.01 run random value -80..80
data modify entity @s Motion set from storage slf:mob push
particle minecraft:angry_villager ~ ~0.6 ~ 0.2 0.2 0.2 0 1
