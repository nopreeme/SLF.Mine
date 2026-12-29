# Runs once per wild sheep near a player (mob/tick), at the sheep. In a swamp (the Diremarsh) one in three on dry ground is a
# Ground Sheep. Sheep that were sheared, dyed or named, lambs, and sheep elsewhere stay sheep.
tag @s add slf.seen
execute if data entity @s CustomName run return 0
execute if data entity @s {Sheared:1b} run return 0
execute unless biome ~ ~ ~ #slf:area/diremarsh run return 0
execute store result score #age slf.tmp run data get entity @s Age
execute if score #age slf.tmp matches ..-1 run return 0
execute if block ~ ~-0.6 ~ #slf:marsh_ground run return 0
execute unless predicate {condition:"minecraft:random_chance",chance:0.33} run return 0
execute summon minecraft:hoglin run function slf:mob/ground_sheep/convert
tp @s ~ -400 ~
kill @s
