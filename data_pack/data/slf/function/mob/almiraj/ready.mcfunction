# As an Almiraj that may charge: is its prey at the right distance, and at about its own height?
scoreboard players set #go slf.alm 0
execute on target if entity @s[distance=3..10,gamemode=!creative,gamemode=!spectator] run scoreboard players set #go slf.alm 1
execute if score #go slf.alm matches 0 run return 0
scoreboard players set #go slf.alm 0
execute positioned ~-11 ~-2 ~-11 on target if entity @s[dx=22,dy=3,dz=22] run scoreboard players set #go slf.alm 1
execute if score #go slf.alm matches 0 run return 0
execute unless predicate slf:on_ground run return 0
scoreboard players set @s slf.alm 1
tag @s add slf.al_aim
# from here until it is free again it is moved by these functions, not by the hoglin's own mind
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
playsound minecraft:entity.rabbit.attack hostile @a ~ ~ ~ 1.5 0.6
playsound minecraft:entity.goat.prepare_ram hostile @a ~ ~ ~ 0.8 1.6
