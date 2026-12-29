# As a player: the curse of the miasma for 15 seconds. A quarter less health, weaker blows and slower steps. Holy power keeps it off.
execute if function slf:holy/ward run return run particle minecraft:end_rod ~ ~1 ~ 0.4 0.6 0.4 0.05 10
execute unless score @s slf.hex matches 1.. run attribute @s minecraft:max_health modifier add slf:hex -0.25 add_multiplied_total
scoreboard players set @s slf.hex 15
effect give @s minecraft:weakness 15 0
effect give @s minecraft:slowness 6 0
function slf:ui/notice/cursed
