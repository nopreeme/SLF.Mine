# As a Golden Scorpion, at it: its stinger breaks off and stays behind for whoever cut it. No more sting, no more poison.
tag @s add slf.gs_broken
execute on passengers if entity @s[tag=slf.bone_sting] run kill @s
data merge entity @s {DeathLootTable:"slf:golden_scorpion_broken_drops"}
execute positioned ^ ^0.4 ^3.4 run loot spawn ~ ~ ~ loot slf:golden_scorpion_stinger
execute positioned ^ ^1 ^3.4 run particle minecraft:block{block_state:"minecraft:gold_block"} ~ ~ ~ 0.6 0.8 0.6 0.2 80
execute positioned ^ ^1 ^3.4 run particle minecraft:end_rod ~ ~ ~ 0.4 0.6 0.4 0.15 25
playsound minecraft:block.amethyst_cluster.break hostile @a ~ ~ ~ 3 0.5
playsound minecraft:entity.item.break hostile @a ~ ~ ~ 3 0.5
playsound minecraft:entity.ravager.hurt hostile @a ~ ~ ~ 3 1.6
execute as @a[distance=..32] run function slf:ui/notice/stinger_off
function slf:mob/golden_scorpion/recover
