# As a zombie on the cliff, at it (mob/zombie_seen): two or three Crystal Scorpions lie in wait here instead, unless some are near already.
execute if entity @e[type=minecraft:hoglin,tag=slf.crystal_scorpion,distance=..48] run return 0
execute unless function slf:mob/room run return 0
function slf:mob/crystal_scorpion/ambush
execute positioned ~5 ~ ~2 run function slf:mob/crystal_scorpion/place
execute positioned ~-3 ~ ~5 run function slf:mob/crystal_scorpion/place
tp @s ~ -400 ~
kill @s
