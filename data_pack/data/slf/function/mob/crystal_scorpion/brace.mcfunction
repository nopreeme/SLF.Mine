# As a Crystal Scorpion about to charge, at it: it turns with its prey (the nearest player) until tick 16. From then on its way is fixed.
execute if score @s slf.scorp matches ..16 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..26] feet run rotate @s ~ 0
particle minecraft:snowflake ~ ~0.2 ~ 1.2 0.1 1.2 0.05 3
execute unless score @s slf.scorp matches 20 run return 0
# whoever an earlier charge has hit can be hit again (it may have died before its charge ended)
tag @a remove slf.cs_struck
tag @s remove slf.cs_brace
tag @s add slf.cs_charge
playsound minecraft:entity.ravager.roar hostile @a ~ ~ ~ 2 1.8
