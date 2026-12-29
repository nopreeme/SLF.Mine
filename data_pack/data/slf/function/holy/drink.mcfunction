# Reward of advancement slf:holy_water: this player drank Holy Water. For 3 minutes their blows are holy and no curse reaches them.
advancement revoke @s only slf:holy_water
scoreboard players set @s slf.holy 180
execute if score @s slf.hex matches 1.. run effect clear @s minecraft:weakness
execute if score @s slf.hex matches 1.. run function slf:holy/lift
particle minecraft:end_rod ~ ~1 ~ 0.5 0.8 0.5 0.08 40
playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 1 1.6
function slf:ui/notice/blessed
