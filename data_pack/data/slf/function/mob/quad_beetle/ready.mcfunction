# As a Quad Beetle that may take off: does it have prey within 14 blocks, at about its own height?
scoreboard players set #go slf.beetle 0
execute on target if entity @s[distance=..14] store success score #go slf.beetle if entity @s[gamemode=!creative,gamemode=!spectator]
execute if score #go slf.beetle matches 0 run return 0
scoreboard players set #go slf.beetle 0
execute positioned ~-15 ~-2.5 ~-15 on target if entity @s[dx=30,dy=4,dz=30] run scoreboard players set #go slf.beetle 1
execute if score #go slf.beetle matches 0 run return 0
execute unless predicate slf:on_ground run return 0
scoreboard players set @s slf.beetle 1
tag @s add slf.qb_lift
# from here until it lands it is moved by these functions, not by the hoglin's own mind
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
playsound minecraft:entity.bee.loop_aggressive hostile @a ~ ~ ~ 3 0.5
playsound minecraft:entity.ravager.roar hostile @a ~ ~ ~ 1 1.6
