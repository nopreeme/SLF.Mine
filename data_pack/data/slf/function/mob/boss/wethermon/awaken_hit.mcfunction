# As the body's main bone, at it: the shock wave. Everyone within 8 blocks is hit.
function slf:fx/wethermon_awaken
particle minecraft:cherry_leaves ~ ~4 ~ 5 2 5 0 120
playsound minecraft:item.trident.thunder hostile @a[distance=..64] ~ ~ ~ 2 0.8
playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1 0.6
execute as @a[gamemode=!creative,gamemode=!spectator,distance=..8] run damage @s 18 minecraft:mob_attack by @e[tag=slf.boss_wethermon,limit=1]
