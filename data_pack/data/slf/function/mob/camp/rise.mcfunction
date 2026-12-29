# As a camp's marker, at it, when a player comes near: a chief and four goblins.
scoreboard players set @s slf.camp 1
function slf:mob/by_distance {town:"firstia",lo:7,hi:12,near:220,step:130}
execute positioned ~ ~ ~2 run function slf:mob/goblin_chief/spawn
execute positioned ~2 ~ ~ run function slf:mob/camp/goblin
execute positioned ~-2 ~ ~ run function slf:mob/camp/goblin
execute positioned ~2 ~ ~2 run function slf:mob/camp/goblin
execute positioned ~-2 ~ ~2 run function slf:mob/camp/goblin
execute as @e[type=minecraft:zombie,tag=slf.mob,tag=!slf.camp_mob,distance=..5] if entity @s[tag=slf.goblin_chief] run tag @s add slf.camp_mob
execute store result storage slf:mob camp.x int 1 run data get entity @s Pos[0]
execute store result storage slf:mob camp.y int 1 run data get entity @s Pos[1]
execute store result storage slf:mob camp.z int 1 run data get entity @s Pos[2]
execute as @e[type=minecraft:zombie,tag=slf.camp_mob,distance=..5] run function slf:mob/camp/home with storage slf:mob camp
