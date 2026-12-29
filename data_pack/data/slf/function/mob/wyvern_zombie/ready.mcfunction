# As a Wyvern Zombie that may pounce: is its prey at the right distance, and at about its own height?
scoreboard players set #go slf.wyv 0
execute on target if entity @s[distance=3.5..10,gamemode=!creative,gamemode=!spectator] run scoreboard players set #go slf.wyv 1
execute if score #go slf.wyv matches 0 run return 0
scoreboard players set #go slf.wyv 0
execute positioned ~-11 ~-2.5 ~-11 on target if entity @s[dx=22,dy=4,dz=22] run scoreboard players set #go slf.wyv 1
execute if score #go slf.wyv matches 0 run return 0
execute unless predicate slf:on_ground run return 0
scoreboard players set @s slf.wyv 1
tag @s add slf.wz_crouch
# from here until it has landed it is moved by these functions, not by the zombie's own mind
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
playsound minecraft:entity.skeleton_horse.ambient hostile @a ~ ~ ~ 2 1.3
playsound minecraft:entity.skeleton.step hostile @a ~ ~ ~ 2 0.5
