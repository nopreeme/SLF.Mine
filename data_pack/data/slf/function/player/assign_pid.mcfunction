# Gives this player a number of their own (slf.pid), once.
scoreboard players add #next slf.pid 1
scoreboard players operation @s slf.pid = #next slf.pid
# (the compass is a boss bar named after the number: a new one is needed)
tag @s remove slf.g_bar
