# Every tick as each of the Humming Lich's other bodies, at it.
execute store result score #now slf.hp_was run data get entity @s Health 10
execute if score #now slf.hp_was < @s slf.hp_was run function slf:mob/boss/humming_lich/shade/hurt
scoreboard players operation @s slf.hp_was = #now slf.hp_was
execute if entity @s[tag=slf.ls_bow,tag=!slf.ls_sing] run function slf:mob/boss/humming_lich/shade/bow
