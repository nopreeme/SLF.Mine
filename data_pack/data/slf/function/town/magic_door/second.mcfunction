# Every second (mob/tick) as the mark before a magic door, at it: it sparkles, and takes along whoever stands right before it.
particle minecraft:end_rod ~ ~1.6 ~ 0.6 0.9 0.6 0.01 4
execute if entity @s[tag=slf.magic_door.secondil] as @a[gamemode=!spectator,distance=..0.95] run function slf:town/magic_door/enter
execute if entity @s[tag=slf.magic_door.rabituza] as @a[gamemode=!spectator,distance=..0.95] run function slf:town/magic_door/go with storage slf:world magic_door.secondil
