# Every tick as each Almiraj, at it (skills/tick). slf.alm counts:
#   below 0    it fights like any mob; the next charge is that many ticks away
#   0          ready: it charges when its prey is 3 to 10 blocks away
#   1-16       lowers its horn, turning with its prey until tick 11: the warning
#   17-29      runs straight ahead, 0.8 blocks a tick (10 blocks)
#   100-160    its horn is stuck in the tree or wall it ran into: it can do nothing, so this is when to strike
# (the hoglin is silent: its voice is ours)
execute if score @s slf.hurt matches 9 run playsound minecraft:entity.rabbit.hurt hostile @a ~ ~ ~ 1 0.8
execute if score @s slf.alm matches ..-1 run return run scoreboard players add @s slf.alm 1
execute if score @s slf.alm matches 0 run return run function slf:mob/almiraj/ready
scoreboard players add @s slf.alm 1
execute if score @s slf.alm matches 2..16 run return run function slf:mob/almiraj/aim
execute if score @s slf.alm matches 17..29 run return run function slf:mob/almiraj/dash
execute if score @s slf.alm matches 30..99 run return run function slf:mob/almiraj/recover
execute if score @s slf.alm matches 101..159 run return run function slf:mob/almiraj/pull
function slf:mob/almiraj/free
