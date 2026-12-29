# As a player who has just got stamina back: never more than the bar holds; with a quarter back the winded can run again.
execute if score @s slf.stm > @s slf.stm_max run scoreboard players operation @s slf.stm = @s slf.stm_max
execute if entity @s[tag=!slf.winded] run return 0
scoreboard players operation #q slf.tmp = @s slf.stm
scoreboard players set #4 slf.tmp 4
scoreboard players operation #q slf.tmp *= #4 slf.tmp
execute if score #q slf.tmp >= @s slf.stm_max run tag @s remove slf.winded
