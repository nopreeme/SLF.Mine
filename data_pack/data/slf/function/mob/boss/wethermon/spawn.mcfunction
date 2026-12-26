# Summons Wethermon the Tombguard here (admins and tests: /function slf:mob/boss/wethermon/spawn). Only one exists at a time.
# Natural encounters: mob/boss/roll.
execute if entity @e[tag=slf.boss_wethermon,limit=1] run return fail
execute summon minecraft:wither_skeleton run function slf:mob/boss/wethermon/init
