# As a Crystal Scorpion drawing back its sting, at it: it turns with its prey until tick 106. Then a ring shows where it will land, 14 ticks later.
execute if score @s slf.scorp matches ..106 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..10] feet run rotate @s ~ 0
execute if score @s slf.scorp matches 106 at @s positioned ^ ^ ^2.6 run function slf:fx/scorpion_warn
execute unless score @s slf.scorp matches 120 run return 0
attribute @s minecraft:armor base set 0
attribute @s minecraft:armor_toughness base set 0
execute positioned ^ ^ ^2.6 run function slf:mob/crystal_scorpion/sting
