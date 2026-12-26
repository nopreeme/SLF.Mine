# Siegwurm from before this look: throw the old body away, if there is one, and give it the new one.
execute as @e[tag=slf.boss_siegwurm,limit=1] at @s run function slf:mob/boss/siegwurm/dress
execute as @e[tag=slf.boss_siegwurm,limit=1] at @s run function slf:mob/boss/siegwurm/body
