# As a Golden Scorpion drawing back its sting, at it: it turns with its prey until tick 106. Then a ring shows where it will land, 14 ticks later.
scoreboard players add @s slf.scorp 1
execute if score @s slf.scorp matches ..106 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..12] feet run rotate @s ~ 0
execute if score @s slf.scorp matches 106 at @s positioned ^ ^ ^3.4 run function slf:fx/scorpion_warn
execute unless score @s slf.scorp matches 120 run return 0
attribute @s minecraft:armor base set 0
attribute @s minecraft:armor_toughness base set 0
execute store result score @s slf.gold_hp run data get entity @s Health
execute positioned ^ ^ ^3.4 run function slf:mob/crystal_scorpion/sting
