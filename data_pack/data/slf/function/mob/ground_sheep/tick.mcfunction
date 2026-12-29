# Every tick as each Ground Sheep, at it (skills/tick). slf.sheep counts:
#   below 0  it fights like any mob; the next charge is that many ticks away
#   0        ready: it charges as soon as its prey is within 12 blocks
#   1-20     backs off if its prey is close, scrapes the ground and screams, turning with its prey until tick 14: the warning
#   21-36    charges straight ahead, 0.65 blocks a tick (10 blocks)
#   37-76    stops to turn, out of breath: no armour, so this is when to strike
# (the hoglin is silent: its voice is ours)
execute if score @s slf.hurt matches 9 run playsound minecraft:entity.goat.screaming.hurt hostile @a ~ ~ ~ 1 0.85
execute if score @s slf.sheep matches ..-1 run return run scoreboard players add @s slf.sheep 1
execute if score @s slf.sheep matches 0 run return run function slf:mob/ground_sheep/ready
scoreboard players add @s slf.sheep 1
execute if score @s slf.sheep matches 2..20 run return run function slf:mob/ground_sheep/paw
execute if score @s slf.sheep matches 21..36 run return run function slf:mob/ground_sheep/charge
execute if score @s slf.sheep matches 37 run return run function slf:mob/ground_sheep/stop
execute if score @s slf.sheep matches 38..76 run return run function slf:mob/ground_sheep/fall
execute if score @s slf.sheep matches 77.. run function slf:mob/ground_sheep/recover
