# Every tick once Wethermon is dead (or gone).
scoreboard players add #wethermon slf.pose 1
execute if score #wethermon slf.pose matches 2.. as @e[tag=slf.main_wethermon,limit=1] at @s run function slf:mob/boss/wethermon/fall
