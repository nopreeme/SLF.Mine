# Every tick as General Dullahan, at it (skills/tick). slf.ride counts:
#   below 0  it fights like any mob; the next charge is that many ticks away
#   0        ready: it charges as soon as its prey is within 18 blocks
#   1-28     the horse rears, then stands with the blade held out, turning with its prey until tick 22: the warning
#   29-52    gallops straight ahead, 0.8 blocks a tick (19 blocks), the blade at the height of a neck: ducking saves you
#   53-82    pulls up: no armour, so this is when to strike
# (the zombie is silent: its voice is ours)
particle minecraft:dust{color:[0.32,0.14,0.55],scale:2.2} ~ ~0.8 ~ 1.1 0.6 1.1 0 1
execute if score @s slf.hurt matches 9 run playsound minecraft:entity.skeleton_horse.hurt hostile @a ~ ~ ~ 1 0.6
execute if score @s slf.ride matches ..-1 run return run scoreboard players add @s slf.ride 1
execute if score @s slf.ride matches 0 run return run function slf:mob/general_dullahan/ready
scoreboard players add @s slf.ride 1
execute if score @s slf.ride matches 2..28 run return run function slf:mob/general_dullahan/rear
execute if score @s slf.ride matches 29..52 run return run function slf:mob/general_dullahan/charge
execute if score @s slf.ride matches 53 run return run function slf:mob/general_dullahan/stop
execute if score @s slf.ride matches 54..82 run return run function slf:mob/ground_sheep/fall
execute if score @s slf.ride matches 83.. run function slf:mob/general_dullahan/recover
