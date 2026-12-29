# A flight ended by a wall: that costs the shell four blows, and the beetle lies stunned for 3 seconds with its back open.
tag @s remove slf.qb_drill
tag @e[tag=slf.qb_struck] remove slf.qb_struck
tag @s add slf.qb_stun
scoreboard players set @s slf.beetle 60
playsound minecraft:item.mace.smash_ground_heavy hostile @a ~ ~ ~ 2 0.7
particle minecraft:block{block_state:"minecraft:stone"} ^ ^1.2 ^2 0.6 0.6 0.6 0.1 50
attribute @s minecraft:armor base set 0
attribute @s minecraft:armor_toughness base set 0
execute unless score @s slf.shell matches 1.. run return 0
scoreboard players remove @s slf.shell 4
function slf:mob/quad_beetle/shell
