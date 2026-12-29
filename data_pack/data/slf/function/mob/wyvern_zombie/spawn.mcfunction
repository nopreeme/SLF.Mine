# Summons a Wyvern Zombie here. Level: #spawn_lv slf.mob_level if set (tests and admins), otherwise random 40-46.
#   /function slf:mob/wyvern_zombie/spawn
execute summon minecraft:zombie run function slf:mob/wyvern_zombie/convert
