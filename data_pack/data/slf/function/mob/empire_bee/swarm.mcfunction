# At a cave monster that a swarm replaces (mob/grotto): one Worker and two or three Hunters, one swarm in ten with its Queen.
# None if four Empire Bees are near already: one swarm at a time, as two at once kill faster than anyone can fight.
execute store result score #bees slf.bee if entity @e[type=minecraft:bee,tag=slf.empire_bee,distance=..48]
execute if score #bees slf.bee matches 4.. run return 0
execute store result score #roll slf.bee run random value 1..10
execute if score #queen slf.bee matches 1.. run scoreboard players operation #roll slf.bee = #queen slf.bee
execute if score #roll slf.bee matches 1 unless entity @e[type=minecraft:bee,tag=slf.empire_bee_queen,distance=..96] if function slf:mob/room run function slf:mob/empire_bee_queen/spawn
execute positioned ~ ~0.5 ~ run function slf:mob/empire_bee_worker/spawn
execute positioned ~ ~0.5 ~ run function slf:mob/empire_bee_hunter/spawn
execute positioned ~ ~0.5 ~ run function slf:mob/empire_bee_hunter/spawn
execute if score #roll slf.bee matches ..5 positioned ~ ~0.5 ~ run function slf:mob/empire_bee_hunter/spawn
