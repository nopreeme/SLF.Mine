# Once a second, as a player in an inn's room who isn't whole: 2 health, all stamina and some mana. From nothing to whole in about ten seconds.
# Not within five seconds of a hit (slf.inn_calm, from the damage statistics; stats/shield empties those once a second, so they are read before it).
execute if score @s slf.dmg_in matches 1.. run scoreboard players set @s slf.inn_calm -5
execute if score @s slf.dmg_abs matches 1.. run scoreboard players set @s slf.inn_calm -5
scoreboard players add @s slf.inn_calm 1
execute if score @s slf.inn_calm matches ..-1 run return 0
scoreboard players set @s slf.inn_calm 0
scoreboard players operation @s slf.stm = @s slf.stm_max
tag @s remove slf.winded
effect give @s minecraft:regeneration 2 3 true
effect clear @s minecraft:poison
scoreboard players operation #m slf.tmp = @s slf.mana_max
scoreboard players set #k slf.tmp 10
scoreboard players operation #m slf.tmp /= #k slf.tmp
scoreboard players operation @s slf.mana += #m slf.tmp
execute if score @s slf.mana > @s slf.mana_max run scoreboard players operation @s slf.mana = @s slf.mana_max
function slf:ui/notice/resting
