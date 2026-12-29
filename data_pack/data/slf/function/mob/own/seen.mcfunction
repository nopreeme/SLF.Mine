# Once per wild monster of the game's own near a player, at it, in a world with only our monsters (admin/own_monsters). Zombies become what lives in the area
# (mob/zombie_seen); in the open country round the towns a few weak goblins. Everything else goes. Every monster that goes makes room for the game to spawn
# another, so there is a limit: six of ours within 48 blocks in the forest, four in the marsh, three in the open; and only one in three zombies counts.
# It counts round the monster, not for the whole server: players who are far apart each find as many. (About 33 goblins within 110 blocks of a player at night.)
# Named monsters, and those that never despawn (somebody placed them), stay.
tag @s add slf.seen
execute if data entity @s CustomName run return 0
execute if data entity @s {PersistenceRequired:1b} run return 0
# the mounts of the game's zombie horsemen: the rider gets off (and is dealt with by itself), the mount goes unless somebody tamed it
execute if entity @s[type=#slf:wild_mounts] if data entity @s {Tame:1b} run return 0
execute if entity @s[type=#slf:wild_mounts] on passengers run ride @s dismount
execute unless entity @s[type=minecraft:zombie] run return run function slf:mob/own/gone
execute if data entity @s {IsBaby:1b} run return run function slf:mob/own/gone
execute unless predicate {condition:"minecraft:random_chance",chance:0.33} run return run function slf:mob/own/gone
execute if entity @e[type=minecraft:marker,tag=slf.area.firstia,distance=..110,limit=1] run return run function slf:mob/own/gone
execute if entity @e[type=minecraft:marker,tag=slf.area.secondil,distance=..125,limit=1] run return run function slf:mob/own/gone
execute if entity @e[type=minecraft:marker,tag=slf.area.thirdrema,distance=..215,limit=1] run return run function slf:mob/own/gone
execute store result score #near slf.tmp if entity @e[tag=slf.mob,distance=..48]
execute if score #near slf.tmp matches 6.. run return run function slf:mob/own/gone
execute if score #near slf.tmp matches 4.. if biome ~ ~ ~ #slf:area/diremarsh run return run function slf:mob/own/gone
function slf:mob/zombie_seen
execute if entity @s[tag=slf.mob] run return 0
execute unless biome ~ ~ ~ #minecraft:is_forest unless biome ~ ~ ~ #minecraft:is_taiga unless biome ~ ~ ~ #slf:area/diremarsh unless biome ~ ~ ~ #slf:grotto_mobs run return run function slf:mob/own/open
function slf:mob/own/gone
