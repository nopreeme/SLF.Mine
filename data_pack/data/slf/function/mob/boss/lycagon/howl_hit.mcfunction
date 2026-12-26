# As the body's main bone, at it: the howl goes out. Whoever is within 7 blocks can't move for 2 seconds.
function slf:fx/lycagon_howl
playsound minecraft:entity.wolf_big.whine hostile @a[distance=..64] ~ ~ ~ 3 0.5
playsound minecraft:entity.warden.roar hostile @a[distance=..64] ~ ~ ~ 1.5 1.7
playsound minecraft:entity.warden.sonic_boom hostile @a[distance=..48] ~ ~ ~ 1 0.6
execute as @a[gamemode=!creative,gamemode=!spectator,distance=..7] run damage @s 4 minecraft:mob_attack by @e[tag=slf.boss_lycagon,limit=1]
effect give @a[gamemode=!creative,gamemode=!spectator,distance=..7] minecraft:slowness 2 255 true
