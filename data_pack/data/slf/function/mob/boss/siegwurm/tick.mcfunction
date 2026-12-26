# Every tick while Siegwurm's body exists (skills/tick): the body follows the ghast and moves on every 2 ticks.
execute unless entity @e[tag=slf.boss_siegwurm,limit=1] run return run function slf:mob/boss/siegwurm/gone
execute if entity @e[tag=slf.siegwurm_part,tag=!slf.part3,limit=1] run function slf:mob/boss/siegwurm/rebuild
execute as @e[tag=slf.siegwurm_part] at @e[tag=slf.boss_siegwurm,limit=1] run tp @s ~ ~ ~ ~ 0
scoreboard players add #siegwurm slf.pose 1
execute if score #siegwurm slf.pose matches 2.. as @e[tag=slf.main_siegwurm,limit=1] run function slf:mob/boss/siegwurm/act
