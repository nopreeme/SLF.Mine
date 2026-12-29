# As a player in the way of a charge, at the horns: once a charge, the sheep's attack + 4, and thrown into the air.
tag @s add slf.gs_struck
tag @s add slf.gs_thrown
execute store result score #ram slf.sheep run attribute @n[tag=slf.gs_charge] minecraft:attack_damage base get
scoreboard players add #ram slf.sheep 4
execute store result storage slf:mob ram.damage int 1 run scoreboard players get #ram slf.sheep
function slf:mob/ground_sheep/struck_by with storage slf:mob ram
effect give @s minecraft:levitation 1 9 true
schedule function slf:mob/ground_sheep/thrown 6t
playsound minecraft:entity.goat.ram_impact hostile @a ~ ~ ~ 2 0.7
particle minecraft:crit ~ ~0.5 ~ 0.4 0.5 0.4 0.4 16
