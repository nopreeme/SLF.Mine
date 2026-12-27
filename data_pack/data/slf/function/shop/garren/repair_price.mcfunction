# What mending the worn armour costs, before any discount: #price slf.tmp = 1 Mahni for every 10 points of wear, rounded up.
# Also leaves the wear of each piece in #head, #chest, #legs and #feet.
execute store result score #head slf.tmp run data get entity @s equipment.head.components."minecraft:damage"
execute store result score #chest slf.tmp run data get entity @s equipment.chest.components."minecraft:damage"
execute store result score #legs slf.tmp run data get entity @s equipment.legs.components."minecraft:damage"
execute store result score #feet slf.tmp run data get entity @s equipment.feet.components."minecraft:damage"
scoreboard players set #price slf.tmp 9
scoreboard players operation #price slf.tmp += #head slf.tmp
scoreboard players operation #price slf.tmp += #chest slf.tmp
scoreboard players operation #price slf.tmp += #legs slf.tmp
scoreboard players operation #price slf.tmp += #feet slf.tmp
scoreboard players set #ten slf.tmp 10
scoreboard players operation #price slf.tmp /= #ten slf.tmp
