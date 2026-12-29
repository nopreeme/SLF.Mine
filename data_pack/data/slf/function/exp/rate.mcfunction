# As a player, once a second, in a world with an EXP rate above 1 (admin/exp_rate): what they gained since the last second counts that many times.
# A player seen for the first time has gained nothing yet; whoever lost EXP (a level up, the Dream Penalty) has not gained any either.
execute unless score @s slf.exp_seen = @s slf.exp_seen run return run scoreboard players operation @s slf.exp_seen = @s slf.exp
scoreboard players operation #gain slf.exp_seen = @s slf.exp
scoreboard players operation #gain slf.exp_seen -= @s slf.exp_seen
execute unless score #gain slf.exp_seen matches 1.. run return 0
scoreboard players operation @s slf.exp -= #gain slf.exp_seen
scoreboard players operation #gain slf.exp_seen *= #exp_rate slf.exp_seen
scoreboard players operation @s slf.exp += #gain slf.exp_seen
