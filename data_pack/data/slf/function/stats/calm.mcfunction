# As every player once a second: slf.calm, the seconds since the last hit. Healing after a fight, inns and the shield go by it.
#   slf.dmg_in / slf.dmg_abs: damage taken and damage a shield took (statistics)
scoreboard players add @s slf.calm 1
execute if score @s slf.dmg_in matches 1.. run scoreboard players set @s slf.calm 0
execute if score @s slf.dmg_abs matches 1.. run scoreboard players set @s slf.calm 0
scoreboard players set @s slf.dmg_in 0
scoreboard players set @s slf.dmg_abs 0
