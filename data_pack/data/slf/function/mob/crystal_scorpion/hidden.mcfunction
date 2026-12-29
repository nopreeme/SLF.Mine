# Runs as a hoglin: a Crystal Scorpion lying in wait, facing any way.
function slf:mob/crystal_scorpion/convert
tag @s add slf.cs_sleep
data merge entity @s {NoAI:1b,CustomNameVisible:0b}
function slf:mob/body/name
execute store result storage slf:mob turn.yaw int 1 run random value 0..359
function slf:mob/crystal_scorpion/turn with storage slf:mob turn
