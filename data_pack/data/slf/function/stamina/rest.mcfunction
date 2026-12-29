# As a player who isn't sprinting: after a second without effort the whole bar comes back within 5 seconds, twice as fast after a proper meal (slf.fed).
execute if score @s slf.stm_w matches 1.. run return run scoreboard players remove @s slf.stm_w 1
execute if score @s slf.stm_f matches ..-1 run scoreboard players set @s slf.stm_f 0
scoreboard players operation @s slf.stm_f += @s slf.stm_max
execute if score @s slf.fed matches 1.. run scoreboard players operation @s slf.stm_f += @s slf.stm_max
scoreboard players set #100 slf.tmp 100
scoreboard players operation #gain slf.tmp = @s slf.stm_f
scoreboard players operation #gain slf.tmp /= #100 slf.tmp
scoreboard players operation @s slf.stm_f %= #100 slf.tmp
scoreboard players operation @s slf.stm += #gain slf.tmp
function slf:stamina/full
