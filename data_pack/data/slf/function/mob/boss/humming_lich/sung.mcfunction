# As the body's main bone, at it: the Song ends in a scream. 8 damage and the curse, once for each player, however many bodies reach them.
function slf:fx/lich_song
playsound minecraft:entity.ghast.scream hostile @a[distance=..48] ~ ~ ~ 2 0.5
playsound minecraft:entity.warden.sonic_boom hostile @a[distance=..48] ~ ~ ~ 1 1.4
tag @a[gamemode=!creative,gamemode=!spectator,distance=..7] add slf.sung
execute at @e[type=minecraft:husk,tag=slf.ls_sing] rotated ~ 0 run function slf:fx/lich_echo
execute at @e[type=minecraft:husk,tag=slf.ls_sing] run tag @a[gamemode=!creative,gamemode=!spectator,distance=..3.6] add slf.sung
execute as @a[tag=slf.sung] at @s run function slf:mob/boss/humming_lich/curse {damage:8}
tag @a remove slf.sung
execute as @e[type=minecraft:husk,tag=slf.ls_sing] run data modify entity @s NoAI set value 0b
tag @e[type=minecraft:husk,tag=slf.ls_sing] remove slf.ls_sing
