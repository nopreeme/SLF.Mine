# Every second as the snake, at its lair: it does not leave the clearing, and with nobody left to fight it lies down in the middle and heals.
execute unless entity @s[distance=..20] run tp @s ~ ~ ~
execute if entity @a[gamemode=!creative,gamemode=!spectator,distance=..36] run return 1
execute store result entity @s Health float 1 run attribute @s minecraft:max_health get
execute unless entity @s[distance=..4] run tp @s ~ ~ ~
