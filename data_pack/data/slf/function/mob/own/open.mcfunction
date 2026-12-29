# As a zombie in the open country, at it (mob/own/seen): a weak goblin, up to three of them.
execute if score #near slf.tmp matches 3.. run return run function slf:mob/own/gone
execute unless entity @s[y=55,dy=400] run return run function slf:mob/own/gone
execute store result score #spawn_lv slf.mob_level run random value 2..4
function slf:mob/goblin/convert
