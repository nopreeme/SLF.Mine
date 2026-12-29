# As General Dullahan at the end of its charge: the horse pulls up, and for 1.5 seconds its armour does not count.
tag @s remove slf.gd_charge
tag @a remove slf.gd_met
tag @s add slf.gd_skid
attribute @s minecraft:armor base set 0
playsound minecraft:block.gravel.slide hostile @a ~ ~ ~ 2 0.5
particle minecraft:campfire_cosy_smoke ~ ~0.2 ~ 0.8 0.1 0.8 0.02 10
