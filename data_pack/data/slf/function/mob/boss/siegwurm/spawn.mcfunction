# Summons Siegwurm the Sky Ruler here (admins and tests: /function slf:mob/boss/siegwurm/spawn). Only one exists at a time.
# Natural encounters: mob/boss/roll.
execute if entity @e[tag=slf.boss_siegwurm,limit=1] run return fail
execute summon minecraft:ghast run function slf:mob/boss/siegwurm/init
