# Every tick once Ctarnidd is dead (or gone).
scoreboard players add #ctarnidd slf.pose 1
execute if score #ctarnidd slf.pose matches 2.. as @e[tag=slf.main_ctarnidd,limit=1] at @s run function slf:mob/boss/ctarnidd/fall
