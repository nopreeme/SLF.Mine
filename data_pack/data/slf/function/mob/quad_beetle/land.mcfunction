# As a Quad Beetle after its flight or when it comes to: it fights on, and may take off again in 5 seconds.
tag @s remove slf.qb_drill
tag @s remove slf.qb_stun
tag @e[tag=slf.qb_struck] remove slf.qb_struck
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
execute if score @s slf.shell matches 1.. run attribute @s minecraft:armor base set 20
execute if score @s slf.shell matches 1.. run attribute @s minecraft:armor_toughness base set 8
scoreboard players set @s slf.beetle -100
