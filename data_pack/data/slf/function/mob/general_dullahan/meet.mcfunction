# As a player in the way of the charge, once a charge: ducked, the blade goes over their head; standing, it finds the neck.
tag @s add slf.gd_met
execute if predicate slf:ducking run return run function slf:mob/general_dullahan/missed
execute store result score #cut slf.ride run attribute @n[tag=slf.gd_charge] minecraft:attack_damage base get
scoreboard players add #cut slf.ride 10
execute store result storage slf:mob cut.damage int 1 run scoreboard players get #cut slf.ride
function slf:mob/general_dullahan/cut with storage slf:mob cut
execute at @s run playsound minecraft:entity.player.attack.crit hostile @a ~ ~ ~ 2 0.5
execute at @s run particle minecraft:crit ~ ~1.5 ~ 0.3 0.1 0.3 0.5 24
execute at @s run function slf:vfx/dullahan_cleave
