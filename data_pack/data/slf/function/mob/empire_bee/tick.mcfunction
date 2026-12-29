# Every tick as each Empire Bee near a player, at it (skills/tick). slf.bee: ticks until it looks for prey again.
# A vanilla bee dies of its own sting and calms down: these do neither.
execute if data entity @s {HasStung:1b} run function slf:mob/empire_bee/stung
scoreboard players remove @s slf.bee 1
execute if score @s slf.bee matches ..0 run function slf:mob/empire_bee/think
execute if entity @s[tag=slf.empire_bee_queen] run function slf:mob/empire_bee_queen/tick
