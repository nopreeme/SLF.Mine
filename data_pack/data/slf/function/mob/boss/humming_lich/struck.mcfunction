# Reward of advancement slf:mob/humming_lich_struck: this player hit one of its bodies. Without holy power it hardly feels it: say so.
advancement revoke @s only slf:mob/humming_lich_struck
execute if function slf:holy/blow run return run execute at @e[type=minecraft:husk,tag=slf.flashing,distance=..8,limit=1,sort=nearest] run particle minecraft:end_rod ~ ~1.8 ~ 0.4 0.6 0.4 0.08 8
execute unless score @s slf.notice_t matches 1.. run function slf:ui/notice/needs_holy
