# Every tick once Lycagon is dead (or gone).
scoreboard players add #lycagon slf.pose 1
execute if score #lycagon slf.pose matches 2.. as @e[tag=slf.main_lycagon,limit=1] at @s run function slf:mob/boss/lycagon/fall
