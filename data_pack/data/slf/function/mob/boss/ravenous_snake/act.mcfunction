# Every 2 ticks: the head, the coils and the tail each pick their animation. #go: the snake is moving.
scoreboard players set #snake slf.pose 0
scoreboard players set #go slf.pose 0
execute as @e[tag=slf.snake,limit=1] if predicate slf:walking run scoreboard players set #go slf.pose 1
execute as @e[tag=slf.main_ravenous_snake_head,limit=1] run function slf:mob/boss/ravenous_snake/head
execute as @e[tag=slf.main_ravenous_snake_head,limit=1] run function slf:mob/boss/ravenous_snake/coils
execute as @e[tag=slf.main_ravenous_snake_tail,limit=1] run function slf:mob/boss/ravenous_snake/tail
