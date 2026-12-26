# Summons Ctarnidd of the Abyss here (admins and tests: /function slf:mob/boss/ctarnidd/spawn). Only one exists at a time.
# Natural encounters: mob/boss/roll.
execute if entity @e[tag=slf.boss_ctarnidd,limit=1] run return fail
execute summon minecraft:elder_guardian run function slf:mob/boss/ctarnidd/init
