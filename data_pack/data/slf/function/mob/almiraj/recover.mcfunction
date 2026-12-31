# As an Almiraj at the end of a charge: it fights on, and may charge again in 3 seconds.
tag @s remove slf.al_dash
tag @s remove slf.al_stuck
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
scoreboard players set @s slf.alm -60
