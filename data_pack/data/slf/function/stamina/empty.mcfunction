# As a player who has just used stamina: is it all gone?
execute if score @s slf.stm matches ..0 run scoreboard players set @s slf.stm 0
execute if score @s slf.stm matches ..0 if entity @s[tag=!slf.winded] run function slf:stamina/winded
