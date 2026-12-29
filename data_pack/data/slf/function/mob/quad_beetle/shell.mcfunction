# As a Quad Beetle whose shell has lost something, at it.
execute if score @s slf.shell matches 1..4 run playsound minecraft:block.deepslate.break hostile @a ~ ~ ~ 1.5 0.8
execute if score @s slf.shell matches 1..4 run particle minecraft:block{block_state:"minecraft:lapis_block"} ~ ~2.2 ~ 0.7 0.2 0.7 0.1 16
execute if score @s slf.shell matches 1.. run return 0
# it breaks: the wing cases fly off, and from now on nothing takes the edge off a blow
scoreboard players set @s slf.shell 0
attribute @s minecraft:armor base set 0
attribute @s minecraft:armor_toughness base set 0
attribute @s minecraft:movement_speed base set 0.28
execute on passengers if entity @s[tag=slf.bone_case] run kill @s
execute on passengers if entity @s[tag=slf.bone_case_m] run kill @s
playsound minecraft:item.shield.break hostile @a ~ ~ ~ 2 0.6
playsound minecraft:block.deepslate.break hostile @a ~ ~ ~ 2 0.5
particle minecraft:block{block_state:"minecraft:lapis_block"} ~ ~2 ~ 0.9 0.4 0.9 0.2 80
particle minecraft:item{item:"minecraft:lapis_block"} ~ ~2.2 ~ 0.5 0.3 0.5 0.25 30
