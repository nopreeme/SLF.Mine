# As a player in an inn's room: whole already?
execute store result score #hp slf.tmp run data get entity @s Health
execute store result score #max slf.tmp run attribute @s minecraft:max_health get
execute store result score #food slf.tmp run data get entity @s foodLevel
execute if score #hp slf.tmp >= #max slf.tmp if score #food slf.tmp matches 20.. run return 0
function slf:town/inn/rest
