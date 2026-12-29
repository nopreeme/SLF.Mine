# Summons a Crystal Scorpion here, awake. Level: #spawn_lv slf.mob_level if set (tests and admins), otherwise random 101-110.
#   /function slf:mob/crystal_scorpion/spawn        lying in wait: /function slf:mob/crystal_scorpion/ambush
execute summon minecraft:hoglin run function slf:mob/crystal_scorpion/convert
