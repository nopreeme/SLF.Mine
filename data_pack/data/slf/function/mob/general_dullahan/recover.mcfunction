# As General Dullahan, turned round: it fights on, and may charge again in 7 seconds.
tag @s remove slf.gd_skid
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
attribute @s minecraft:armor base set 14
scoreboard players set @s slf.ride -140
