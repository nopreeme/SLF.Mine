# As General Dullahan about to charge, at it: it turns with its prey (the nearest player) until tick 22. From then on its way is fixed.
execute if score @s slf.ride matches ..22 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..28] feet run rotate @s ~ 0
particle minecraft:dragon_breath ~ ~0.2 ~ 0.8 0.1 0.8 0.02 3
execute if score @s slf.ride matches 20 run playsound minecraft:item.trident.return hostile @a ~ ~ ~ 3 0.5
execute if score @s slf.ride matches 20 run playsound minecraft:entity.horse.land hostile @a ~ ~ ~ 3 0.5
execute if score @s slf.ride matches 20 run function slf:vfx/dullahan_rear
execute if score @s slf.ride matches 20 run function slf:vfx/boss_cone_warn
execute unless score @s slf.ride matches 28 run return 0
tag @s remove slf.gd_rear
tag @s add slf.gd_charge
playsound minecraft:entity.phantom.death hostile @a ~ ~ ~ 3 0.5
