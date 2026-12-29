# As General Dullahan, ready to charge: does it have prey within 18 blocks, at about its own height?
scoreboard players set #go slf.ride 0
execute on target if entity @s[distance=..18] store success score #go slf.ride if entity @s[gamemode=!creative,gamemode=!spectator]
execute if score #go slf.ride matches 0 run return 0
scoreboard players set #go slf.ride 0
execute positioned ~-19 ~-2.5 ~-19 on target if entity @s[dx=38,dy=4,dz=38] run scoreboard players set #go slf.ride 1
execute if score #go slf.ride matches 0 run return 0
execute unless predicate slf:on_ground run return 0
scoreboard players set @s slf.ride 1
tag @s add slf.gd_rear
# from here until it has pulled up it is moved by these functions, not by the zombie's own mind
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
playsound minecraft:entity.skeleton_horse.ambient hostile @a ~ ~ ~ 3 0.5
playsound minecraft:entity.horse.angry hostile @a ~ ~ ~ 3 0.5
