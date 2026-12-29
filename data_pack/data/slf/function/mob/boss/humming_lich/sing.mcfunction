# As the body's main bone, at it: the Song begins. The ring of 7 blocks shows how far it reaches; each of its other bodies sings in a ring of 3.6.
function slf:fx/lich_song_warn
playsound minecraft:entity.ghast.warn hostile @a[distance=..48] ~ ~ ~ 2 0.5
playsound minecraft:block.beacon.ambient hostile @a[distance=..48] ~ ~ ~ 2 0.6
tag @e[type=minecraft:husk,tag=slf.lich_shade] remove slf.ls_draw
execute as @e[type=minecraft:husk,tag=slf.lich_shade] run data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
tag @e[type=minecraft:husk,tag=slf.lich_shade] add slf.ls_sing
execute at @e[type=minecraft:husk,tag=slf.lich_shade] rotated ~ 0 run function slf:fx/lich_echo_warn
