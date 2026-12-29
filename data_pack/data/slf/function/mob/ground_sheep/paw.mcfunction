# As a Ground Sheep about to charge, at it: it turns with its prey until tick 14. From then on the way it will run is fixed.
# (Its prey is the nearest player: when NoAI is set, a hoglin forgets whom it was after.)
execute if score @s slf.sheep matches ..14 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..20] feet run rotate @s ~ 0
# first it needs room: up to 8 steps back, unless there is a wall or a drop behind it
scoreboard players set #back slf.sheep 0
execute if score @s slf.sheep matches 2..11 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..5.5] run scoreboard players set #back slf.sheep 1
execute if score #back slf.sheep matches 1 rotated as @s positioned ^ ^ ^-1.3 if block ~ ~0.1 ~ #minecraft:replaceable if block ~ ~1.1 ~ #minecraft:replaceable unless block ~ ~-0.6 ~ #minecraft:replaceable run tp @s ^ ^ ^0.9
execute if score @s slf.sheep matches 6 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ^0.5 ^0.1 ^0.6 0.3 0.1 0.3 0.1 12
execute if score @s slf.sheep matches 12 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ^0.5 ^0.1 ^0.6 0.3 0.1 0.3 0.1 12
execute if score @s slf.sheep matches 6 run playsound minecraft:block.gravel.break hostile @a ~ ~ ~ 1 0.7
execute if score @s slf.sheep matches 12 run playsound minecraft:block.gravel.break hostile @a ~ ~ ~ 1 0.7
execute unless score @s slf.sheep matches 20 run return 0
# whoever an earlier charge has hit can be hit again (it may have died before its charge ended)
tag @a remove slf.gs_struck
tag @s remove slf.gs_paw
tag @s add slf.gs_charge
playsound minecraft:entity.goat.screaming.long_jump hostile @a ~ ~ ~ 2 0.8
