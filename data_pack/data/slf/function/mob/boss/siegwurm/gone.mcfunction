# Every tick once Siegwurm is dead (or gone).
scoreboard players add #siegwurm slf.pose 1
execute if score #siegwurm slf.pose matches 2.. as @e[tag=slf.main_siegwurm,limit=1] at @s run function slf:mob/boss/siegwurm/fall
