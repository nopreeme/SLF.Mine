# EXP needed for the next level, as the player. Used by skills/exp_tick and player/init_scores.
# Fitted to what the road to Thirdrema pays (README "Levelling", tests/test_balance.py):
#   1-9: 30, 45, 60, 75, 90, 110, 130, 150, 170    10-19: 200 + 60 a level    20-39: 800 + 210 a level    40 and up: 5000
execute if score @s slf.level matches 1 run return run scoreboard players set @s slf.exp_next 30
execute if score @s slf.level matches 2 run return run scoreboard players set @s slf.exp_next 45
execute if score @s slf.level matches 3 run return run scoreboard players set @s slf.exp_next 60
execute if score @s slf.level matches 4 run return run scoreboard players set @s slf.exp_next 75
execute if score @s slf.level matches 5 run return run scoreboard players set @s slf.exp_next 90
execute if score @s slf.level matches 6 run return run scoreboard players set @s slf.exp_next 110
execute if score @s slf.level matches 7 run return run scoreboard players set @s slf.exp_next 130
execute if score @s slf.level matches 8 run return run scoreboard players set @s slf.exp_next 150
execute if score @s slf.level matches 9 run return run scoreboard players set @s slf.exp_next 170
execute if score @s slf.level matches 40.. run return run scoreboard players set @s slf.exp_next 5000
execute unless score @s slf.level matches 10.. run return 0
# 10-19: 60 x level - 400; 20-39: 210 x level - 3400
scoreboard players operation @s slf.exp_next = @s slf.level
scoreboard players set #k slf.tmp 60
execute if score @s slf.level matches 20.. run scoreboard players set #k slf.tmp 210
scoreboard players operation @s slf.exp_next *= #k slf.tmp
execute if score @s slf.level matches ..19 run scoreboard players remove @s slf.exp_next 400
execute if score @s slf.level matches 20.. run scoreboard players remove @s slf.exp_next 3400
