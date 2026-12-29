# As a Quad Beetle that was just hit, at it: one blow less for the shell. Half way it cracks, at the eighth it breaks.
execute unless score @s slf.shell matches 1.. run return run playsound minecraft:entity.silverfish.hurt hostile @a ~ ~ ~ 1.2 0.5
playsound minecraft:item.shield.block hostile @a ~ ~ ~ 0.8 0.7
particle minecraft:crit ~ ~1.6 ~ 0.7 0.4 0.7 0.1 6
scoreboard players remove @s slf.shell 1
function slf:mob/quad_beetle/shell
