# Runs as the snake: its tail rises and trembles, with a ring on the ground around it, and 18 ticks later it opens like a flower (burst).
scoreboard players set @s slf.timer 0
scoreboard players set @e[tag=slf.main_ravenous_snake_tail] slf.pose 3
scoreboard players set @e[tag=slf.main_ravenous_snake_tail] slf.frame 0
execute at @e[tag=slf.seg8,limit=1] rotated ~ 0 run function slf:fx/snake_warn
execute at @e[tag=slf.seg8,limit=1] run playsound minecraft:entity.puffer_fish.blow_up hostile @a[distance=..24] ~ ~ ~ 1.5 0.6
