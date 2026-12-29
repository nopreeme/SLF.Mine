# As a Quad Beetle taking off, at it: it turns with its prey (the nearest player) until tick 18. From then on the way it will fly is fixed.
execute if score @s slf.beetle matches ..18 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..24] feet run rotate @s ~ 0
particle minecraft:cloud ~ ~0.2 ~ 1 0.1 1 0.05 2
execute if score @s slf.beetle matches 12 run playsound minecraft:entity.bee.loop_aggressive hostile @a ~ ~ ~ 3 0.7
execute unless score @s slf.beetle matches 24 run return 0
# whoever an earlier flight has hit can be hit again (it may have died before its flight ended)
tag @e[tag=slf.qb_struck] remove slf.qb_struck
tag @s remove slf.qb_lift
tag @s add slf.qb_drill
playsound minecraft:item.trident.riptide_3 hostile @a ~ ~ ~ 2 0.6
