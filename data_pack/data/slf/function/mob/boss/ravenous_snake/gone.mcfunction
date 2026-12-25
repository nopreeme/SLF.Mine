# Every tick once the snake is dead (or gone): head, coils and tail roll over, then burst into light.
scoreboard players add #snake slf.pose 1
execute if score #snake slf.pose matches 2.. as @e[tag=slf.main_ravenous_snake_head,limit=1] run function slf:mob/boss/ravenous_snake/fall
