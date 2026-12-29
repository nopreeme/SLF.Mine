# Runs once per wild hoglin near a player (mob/tick), at the hoglin. The biome slf:diremarsh spawns them by day and night to be
# Ground Sheep: only on its high, dry ground under the open sky. In a cave or in the mud they go again. Hoglins elsewhere stay hoglins.
tag @s add slf.seen
execute if data entity @s CustomName run return 0
# In the Grotto (biome slf:grotto) they are Quad Beetles, where there is room for one and none is near.
execute if biome ~ ~ ~ #slf:quad_beetle store result score #room slf.tmp run function slf:mob/quad_beetle/room
execute if biome ~ ~ ~ #slf:quad_beetle if score #room slf.tmp matches 0 run return run function slf:mob/vanish
execute if biome ~ ~ ~ #slf:quad_beetle run return run function slf:mob/quad_beetle/convert
execute unless biome ~ ~ ~ #slf:area/diremarsh run return 0
execute unless predicate slf:sky run return run function slf:mob/vanish
execute if block ~ ~-0.6 ~ #slf:marsh_ground run return run function slf:mob/vanish
execute if block ~ ~ ~ #slf:marsh_ground run return run function slf:mob/vanish
function slf:mob/ground_sheep/convert
