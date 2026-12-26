# As the body's main bone, at it: everyone within 6.5 blocks before him is hit and thrown. Behind him it is safe.
function slf:fx/wethermon_fist
particle minecraft:cloud ^ ^1.5 ^4 2 1 2 0.15 50
playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1.2 0.6
playsound minecraft:entity.breeze.wind_burst hostile @a[distance=..48] ~ ~ ~ 2 0.5
execute as @a[gamemode=!creative,gamemode=!spectator,distance=..6.5] positioned ^ ^ ^100 if entity @s[distance=..100] run tag @s add slf.razed
execute as @a[tag=slf.razed] run damage @s 28 minecraft:mob_attack by @e[tag=slf.boss_wethermon,limit=1]
effect give @a[tag=slf.razed] minecraft:levitation 1 6 true
tag @a remove slf.razed
