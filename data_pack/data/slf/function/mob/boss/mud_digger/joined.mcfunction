# Reward of advancement slf:mob/mud_digger_fight: this player hit the Mud Digger, or it hit them. #digger slf.pid holds the number of
# the only player in the fight so far (0: nobody yet, -1: more than one).
advancement revoke @s only slf:mob/mud_digger_fight
execute if score #digger slf.pid matches 0 run return run scoreboard players operation #digger slf.pid = @s slf.pid
execute unless score #digger slf.pid = @s slf.pid run scoreboard players set #digger slf.pid -1
