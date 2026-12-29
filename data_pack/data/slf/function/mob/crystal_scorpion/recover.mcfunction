# As a Crystal Scorpion after a special attack: it fights on; the next one comes in 5 seconds at the earliest.
execute if entity @s[tag=slf.golden_scorpion] run return run function slf:mob/golden_scorpion/recover
tag @s remove slf.cs_brace
tag @s remove slf.cs_charge
tag @s remove slf.cs_stab
tag @a remove slf.cs_struck
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
attribute @s minecraft:armor base set 18
attribute @s minecraft:armor_toughness base set 10
scoreboard players set @s slf.scorp -100
