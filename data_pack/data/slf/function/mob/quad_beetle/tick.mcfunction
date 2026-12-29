# Every tick as each Quad Beetle, at it (skills/tick). slf.beetle counts:
#   below 0  it fights like any mob; the next flight is that many ticks away
#   0        ready: it takes off as soon as its prey is within 14 blocks
#   1-24     opens its wing cases and rises, turning with its prey until tick 18: the warning
#   25-46    drills straight ahead, 0.75 blocks a tick (16 blocks)
#   47       lands and fights on
#   60-119   it has hit a wall: stunned, its soft back open, so no armour
execute if score @s slf.hurt matches 9 run function slf:mob/quad_beetle/hit
execute if score @s slf.beetle matches ..-1 run return run scoreboard players add @s slf.beetle 1
execute if score @s slf.beetle matches 0 run return run function slf:mob/quad_beetle/ready
scoreboard players add @s slf.beetle 1
execute if score @s slf.beetle matches 2..24 run return run function slf:mob/quad_beetle/lift
execute if score @s slf.beetle matches 25..46 run return run function slf:mob/quad_beetle/drill
execute if score @s slf.beetle matches 47 run return run function slf:mob/quad_beetle/land
execute if score @s slf.beetle matches 61..119 run return run function slf:mob/quad_beetle/fall
execute if score @s slf.beetle matches 120.. run function slf:mob/quad_beetle/land
