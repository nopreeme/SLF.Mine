# Every tick, as each player who isn't in creative: stamina (STM). Sprinting and dashing use it, it comes back by itself, and nobody gets hungry.
#   slf.stm / slf.stm_max: now and at most (100, +5 for each point of STM); slf.stm_w: ticks before it starts to come back; slf.stm_f: the fractions
#   tag slf.winded: it ran out. No sprinting or dashing until a quarter is back.
execute if predicate slf:talk/sneak unless entity @s[tag=slf.sneaks] run function slf:stamina/try_dash
execute unless predicate slf:talk/sneak run tag @s remove slf.sneaks
execute if score @s slf.dash matches 1.. run function slf:stamina/dashing
execute store result score #sprint slf.tmp if predicate slf:sprinting
execute if score #sprint slf.tmp matches 1 run function slf:stamina/sprint
execute if score #sprint slf.tmp matches 0 if score @s slf.stm < @s slf.stm_max run function slf:stamina/rest
# The game's own hunger only decides who may sprint (more than 6 of 20): held at 8, or at 6 for the winded.
execute if entity @s[tag=slf.legs] run return run function slf:stamina/legs
execute if entity @s[tag=!slf.winded] unless score @s slf.ui.food matches 8 run return run function slf:stamina/legs
execute if entity @s[tag=slf.winded] unless score @s slf.ui.food matches 6 run function slf:stamina/legs
