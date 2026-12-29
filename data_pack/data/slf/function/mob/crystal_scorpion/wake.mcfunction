# As a hidden Crystal Scorpion: it springs up, and so do all the others within 16 blocks.
tag @s remove slf.cs_sleep
data merge entity @s {NoAI:0b,CustomNameVisible:1b,Motion:[0d,0d,0d]}
function slf:mob/body/name
tag @s add slf.cs_wake
scoreboard players set @s slf.scorp -30
execute facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..24] feet run rotate @s ~ 0
schedule function slf:mob/crystal_scorpion/woken 14t append
playsound minecraft:block.amethyst_cluster.break hostile @a ~ ~ ~ 3 0.5
playsound minecraft:entity.ravager.roar hostile @a ~ ~ ~ 2 1.8
particle minecraft:block{block_state:"minecraft:snow_block"} ~ ~0.5 ~ 1.4 0.4 1.4 0.1 60
execute as @e[type=minecraft:hoglin,tag=slf.cs_sleep,distance=..16] at @s run function slf:mob/crystal_scorpion/wake
