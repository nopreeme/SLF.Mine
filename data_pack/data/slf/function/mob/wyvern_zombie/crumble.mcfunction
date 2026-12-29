# As a Wyvern Zombie, at it: it falls to a heap of bones. Four seconds later it stands again, unless the heap is smashed.
function slf:mob/wyvern_zombie/mine
kill @e[type=minecraft:marker,tag=slf.wz_mine,limit=1]
tag @s remove slf.wz_crouch
tag @s remove slf.wz_leap
tag @s add slf.wz_risen
tag @s add slf.wz_heap
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
scoreboard players set @s slf.wyv 200
playsound minecraft:entity.skeleton.death hostile @a ~ ~ ~ 2 0.5
playsound minecraft:block.bone_block.break hostile @a ~ ~ ~ 2 0.6
particle minecraft:block{block_state:"minecraft:bone_block"} ~ ~0.8 ~ 1 0.5 1 0.1 50
execute as @a[distance=..16] run function slf:ui/notice/bones
