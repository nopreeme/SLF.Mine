# As a Ground Sheep that has caught its breath: it fights on, and may charge again in 4 seconds.
tag @s remove slf.gs_skid
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
attribute @s minecraft:armor base set 10
scoreboard players set @s slf.sheep -80
