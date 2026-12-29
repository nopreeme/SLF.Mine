# As a Golden Scorpion after a special attack or its rest: it fights on; the next one comes in 3 seconds at the earliest.
execute if entity @s[tag=slf.gs_bask] run scoreboard players set @s slf.moon 400
tag @s remove slf.gs_bask
tag @s remove slf.gs_spray
tag @s remove slf.gs_wide
tag @s remove slf.cs_brace
tag @s remove slf.cs_charge
tag @s remove slf.cs_stab
tag @a remove slf.cs_struck
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
attribute @s minecraft:armor base set 12
attribute @s minecraft:armor_toughness base set 6
scoreboard players set @s slf.scorp -60
