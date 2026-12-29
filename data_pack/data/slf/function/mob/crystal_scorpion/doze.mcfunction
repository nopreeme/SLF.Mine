# As a hidden Crystal Scorpion, at it: now and then it glints, for those who look closely. It wakes when someone is within 6 blocks or hits it.
execute if predicate {condition:"minecraft:random_chance",chance:0.02} run particle minecraft:end_rod ~ ~1.6 ~ 1 0.6 1 0 1
execute if entity @a[gamemode=!creative,gamemode=!spectator,distance=..6] run return run function slf:mob/crystal_scorpion/wake
execute if score @s slf.hurt matches 1.. run function slf:mob/crystal_scorpion/wake
