# As a Ground Sheep that may charge: does it have prey within 12 blocks, at about its own height?
scoreboard players set #go slf.sheep 0
execute on target if entity @s[distance=..12] store success score #go slf.sheep if entity @s[gamemode=!creative,gamemode=!spectator]
execute if score #go slf.sheep matches 0 run return 0
scoreboard players set #go slf.sheep 0
execute positioned ~-13 ~-2.5 ~-13 on target if entity @s[dx=26,dy=4,dz=26] run scoreboard players set #go slf.sheep 1
execute if score #go slf.sheep matches 0 run return 0
execute unless predicate slf:on_ground run return 0
scoreboard players set @s slf.sheep 1
tag @s add slf.gs_paw
# from here to the end of the stop it is moved by these functions, not by the hoglin's own mind
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
playsound minecraft:entity.goat.screaming.ambient hostile @a ~ ~ ~ 2 0.9
playsound minecraft:entity.goat.screaming.prepare_ram hostile @a ~ ~ ~ 2 0.8
