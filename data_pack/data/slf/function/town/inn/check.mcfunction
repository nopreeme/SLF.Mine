# As a player in an inn's room: whole already?
execute store result score #hp slf.tmp run data get entity @s Health
execute store result score #max slf.tmp run attribute @s minecraft:max_health get
execute if score #hp slf.tmp >= #max slf.tmp if score @s slf.mana >= @s slf.mana_max run return 0
function slf:town/inn/rest
