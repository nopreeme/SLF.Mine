# Summons Lycagon the Nightslayer here (admins and tests: /function slf:mob/boss/lycagon/spawn). Only one exists at a time.
# Natural encounters: mob/boss/roll.
execute if entity @e[tag=slf.boss_lycagon,limit=1] run return fail
execute summon minecraft:wolf run function slf:mob/boss/lycagon/init
