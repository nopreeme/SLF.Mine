# Runs once per wild rabbit near a player (mob/tick), at the rabbit. In forests and taiga (the Rampant Forest), one
# in three becomes a Vorpal Bunny, and half of them make way for an Almiraj. Named rabbits (a player's pet), babies and rabbits elsewhere stay rabbits.
tag @s add slf.seen
execute if data entity @s CustomName run return 0
execute unless data entity @s {Age:0} run return 0
execute unless biome ~ ~ ~ #minecraft:is_forest unless biome ~ ~ ~ #minecraft:is_taiga run return 0
execute store result score #roll slf.tmp run random value 1..6
execute if score #roll slf.tmp matches 1..2 run return run function slf:mob/vorpal_bunny/convert
execute if score #roll slf.tmp matches 3..5 run function slf:mob/almiraj/replace
