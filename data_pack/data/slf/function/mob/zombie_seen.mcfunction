# Runs once per wild zombie near a player (mob/tick), at the zombie. Design doc V9:
#   Rampant Forest (forests and taiga above y=55): 8 in 20 become Goblins, 1 in 20 an Orc leading two more goblins,
#   3 in 20 make way for an Almiraj, 4 in 20 more become Orcs near a player on The Brute Threat,
#   1 in 20 is replaced by a rare Vorpal Bunny
#   Prismatic Forest Grotto (lush caves): 1 in 5 is replaced by a Quad Beetle or a swarm of Empire Bees (mob/grotto)
#   Canyon of the Ancient Souls (badlands, until the map has it), at night only: 1 in 30 is replaced by General Dullahan,
#   3 in 10 by a Wyvern Zombie
#   Crystal Nest Cliff (ice spikes, until the map has it): 1 in 5 makes way for Crystal Scorpions lying in wait;
#   at night 1 in 30 is replaced by a Golden Scorpion
#   Diremarsh (swamps above y=55), at night only: 1 in 2 become Redcap Goblins
# Named, baby, AI-less zombies and zombies elsewhere stay zombies.
tag @s add slf.seen
execute if data entity @s CustomName run return 0
execute if data entity @s {IsBaby:1b} run return 0
execute if data entity @s {NoAI:1b} run return 0
execute store result score #roll slf.tmp run random value 1..5
execute if score #roll slf.tmp matches 1 if biome ~ ~ ~ #slf:grotto_mobs run return run function slf:mob/grotto
execute unless entity @s[y=55,dy=400] run return 0
execute store result score #roll slf.tmp run random value 1..20
execute if predicate slf:night if biome ~ ~ ~ #slf:area/diremarsh if score #roll slf.tmp matches 1..10 run return run function slf:mob/red_hat_goblin/convert
execute store result score #rare slf.tmp run random value 1..30
execute if score #dullahan slf.tmp matches 1.. run scoreboard players operation #rare slf.tmp = #dullahan slf.tmp
execute if score #rare slf.tmp matches 1 if predicate slf:night if predicate slf:sky if biome ~ ~ ~ #slf:canyon_mobs run return run function slf:mob/general_dullahan/replace
execute if score #wyvern slf.tmp matches 1.. run scoreboard players operation #roll slf.tmp = #wyvern slf.tmp
execute if score #roll slf.tmp matches 1..6 if predicate slf:night if predicate slf:sky if biome ~ ~ ~ #slf:canyon_mobs run return run function slf:mob/wyvern_zombie/replace
execute if score #golden slf.tmp matches 1.. run scoreboard players operation #rare slf.tmp = #golden slf.tmp
execute if score #rare slf.tmp matches 1 if predicate slf:night if predicate slf:sky if biome ~ ~ ~ #slf:crystal_mobs run return run function slf:mob/golden_scorpion/replace
execute if score #roll slf.tmp matches 1..4 if biome ~ ~ ~ #slf:crystal_mobs run return run function slf:mob/crystal_scorpion/replace
execute unless biome ~ ~ ~ #minecraft:is_forest unless biome ~ ~ ~ #minecraft:is_taiga run return 0
execute if score #roll slf.tmp matches 1 run return run function slf:mob/vorpal_bunny/replace_zombie
execute if score #roll slf.tmp matches 2..9 run return run function slf:mob/goblin/convert
execute if score #roll slf.tmp matches 10 run return run function slf:mob/orc/convert
execute if score #roll slf.tmp matches 11..13 run return run function slf:mob/almiraj/replace
# (whoever is on The Brute Threat meets orcs five times as often)
execute if score #roll slf.tmp matches 14..17 if entity @a[distance=..64,scores={slf.q.brute=1,slf.q.orcs=..1}] run function slf:mob/orc/convert
