# As a Ground Sheep at the end of its charge: it brakes and stands there panting for 2 seconds, without its armour.
tag @s remove slf.gs_charge
tag @a remove slf.gs_struck
tag @s add slf.gs_skid
attribute @s minecraft:armor base set 0
playsound minecraft:block.gravel.slide hostile @a ~ ~ ~ 1.5 0.7
particle minecraft:campfire_cosy_smoke ~ ~0.2 ~ 0.6 0.1 0.6 0.02 8
