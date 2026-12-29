# Every tick as an Empire Bee Queen, at her. slf.call counts:
#   below 0  that many ticks until her next command
#   0        ready: she commands as soon as she has prey
#   1-30     she rises and spreads her legs, at 12 she shrieks: the swarm attacks as one
execute if score @s slf.call matches ..-1 run return run scoreboard players add @s slf.call 1
execute if score @s slf.call matches 0 run return run function slf:mob/empire_bee_queen/ready
scoreboard players add @s slf.call 1
execute if score @s slf.call matches 12 run function slf:mob/empire_bee_queen/shriek
execute if score @s slf.call matches 31.. run function slf:mob/empire_bee_queen/done
