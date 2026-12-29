# Summons the Humming Lich here (admins and tests: /function slf:mob/boss/humming_lich/spawn). Only one exists at a time.
# Natural encounters: mob/boss/roll (the Canyon of the Ancient Souls, players level 35-65).
execute if entity @e[tag=slf.humming_lich,limit=1] run return fail
execute summon minecraft:husk run function slf:mob/boss/humming_lich/init
