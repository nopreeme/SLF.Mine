# As an Almiraj about to charge, at it: it turns with its prey until tick 11. From then on the way it will run is fixed.
execute if score @s slf.alm matches ..11 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..16] feet run rotate @s ~ 0
execute if score @s slf.alm matches 6 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ^ ^0.1 ^-0.6 0.2 0.1 0.2 0.1 8
execute if score @s slf.alm matches 11 run particle minecraft:crit ^ ^0.9 ^1.1 0.05 0.05 0.05 0.1 6
execute unless score @s slf.alm matches 16 run return 0
tag @s remove slf.al_aim
tag @s add slf.al_dash
playsound minecraft:entity.rabbit.jump hostile @a ~ ~ ~ 2 0.6
playsound minecraft:entity.goat.long_jump hostile @a ~ ~ ~ 0.8 1.6
