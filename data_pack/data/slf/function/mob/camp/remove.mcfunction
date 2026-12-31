# Admin: takes away the nearest goblin camp within 16 blocks, goblins and chest too.
execute at @e[type=minecraft:marker,tag=slf.camp,distance=..16,limit=1,sort=nearest] run function slf:mob/camp/leave
execute at @e[type=minecraft:marker,tag=slf.camp,distance=..16,limit=1,sort=nearest] if block ~ ~ ~ minecraft:chest run setblock ~ ~ ~ minecraft:air
kill @e[type=minecraft:marker,tag=slf.camp,distance=..16,limit=1,sort=nearest]
