# As the body's main bone, at it: its six other bodies come out of the smoke around it.
playsound minecraft:entity.evoker.prepare_summon hostile @a[distance=..64] ~ ~ ~ 2 0.6
particle minecraft:large_smoke ~ ~1.5 ~ 2 1.4 2 0.05 120
execute store result storage slf:mob y int 1 run data get entity @e[tag=slf.humming_lich,limit=1] Pos[1] 1
execute summon minecraft:husk run function slf:mob/boss/humming_lich/shade/init {weapon:"sword"}
execute summon minecraft:husk run function slf:mob/boss/humming_lich/shade/init {weapon:"spear"}
execute summon minecraft:husk run function slf:mob/boss/humming_lich/shade/init {weapon:"axe"}
execute summon minecraft:husk run function slf:mob/boss/humming_lich/shade/init {weapon:"bow"}
execute summon minecraft:husk run function slf:mob/boss/humming_lich/shade/init {weapon:"scythe"}
execute summon minecraft:husk run function slf:mob/boss/humming_lich/shade/init {weapon:"hammer"}
execute store result score #y slf.tmp run data get storage slf:mob y
execute store result storage slf:mob y int 1 run scoreboard players add #y slf.tmp 4
function slf:mob/boss/humming_lich/shade/spread with storage slf:mob
execute at @e[type=minecraft:husk,tag=slf.lich_shade] run particle minecraft:large_smoke ~ ~1.2 ~ 0.6 1 0.6 0.03 30
