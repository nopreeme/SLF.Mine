# Once a second, as each player: how much stamina they can have, the time a meal still works, and health.
scoreboard players set @s slf.stm_max 100
scoreboard players set #k slf.tmp 5
scoreboard players operation #k slf.tmp *= @s slf.stat.stm
scoreboard players operation @s slf.stm_max += #k slf.tmp
execute unless score @s slf.stm matches 0.. run scoreboard players operation @s slf.stm = @s slf.stm_max
execute if score @s slf.stm > @s slf.stm_max run scoreboard players operation @s slf.stm = @s slf.stm_max
execute if score @s slf.fed matches 1.. run scoreboard players remove @s slf.fed 1
execute if score @s slf.calm matches 6.. run function slf:stamina/heal
