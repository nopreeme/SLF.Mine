# As someone in the way of the drill: hit once a flight, for the beetle's attack + 5.
tag @s add slf.qb_struck
execute store result score #drill slf.beetle run attribute @n[tag=slf.qb_drill] minecraft:attack_damage base get
scoreboard players add #drill slf.beetle 5
execute store result storage slf:mob drill.damage int 1 run scoreboard players get #drill slf.beetle
function slf:mob/quad_beetle/struck_by with storage slf:mob drill
execute at @s run playsound minecraft:item.trident.hit hostile @a ~ ~ ~ 2 0.6
execute at @s run particle minecraft:crit ~ ~1 ~ 0.4 0.5 0.4 0.5 24
