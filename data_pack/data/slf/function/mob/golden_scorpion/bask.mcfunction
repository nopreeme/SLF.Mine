# As a Golden Scorpion standing in the moonlight, at it: 8 health every half second, for 10 seconds at most. A blow ends it (not in the first half second).
scoreboard players add @s slf.scorp 1
particle minecraft:end_rod ~ ~5 ~ 1.6 2 1.6 0.01 2
particle minecraft:wax_on ~ ~2 ~ 1.6 1.2 1.6 2 2
execute if score @s slf.scorp matches 310.. if score @s slf.hurt matches 1.. run return run function slf:mob/golden_scorpion/startled
scoreboard players set #d slf.gold 10
scoreboard players operation #beat slf.gold = @s slf.scorp
scoreboard players operation #beat slf.gold %= #d slf.gold
execute if score #beat slf.gold matches 0 run effect give @s minecraft:instant_health 1 1 true
execute if score #beat slf.gold matches 0 run playsound minecraft:block.amethyst_block.chime hostile @a ~ ~ ~ 2 1.2
execute store result score #max slf.gold run attribute @s minecraft:max_health get
execute store result score #now slf.gold run data get entity @s Health
execute if score #now slf.gold >= #max slf.gold run scoreboard players set @s slf.scorp 500
execute if score @s slf.scorp matches 500.. run function slf:mob/golden_scorpion/recover
