# Runs as Lycagon in its shadow: it leaps out where the ring is. Everyone within 3 blocks is hit.
tag @s remove slf.sunk
scoreboard players set @s slf.frame 1
data merge entity @s {Invulnerable:0b,NoAI:0b,CustomNameVisible:1b}
function slf:mob/boss/lycagon/play {pose:6}
kill @e[tag=slf.fx_lycagon_pounce_warn]
execute at @s facing entity @a[tag=slf.lycagon_target,limit=1] feet run rotate @s ~ 0
tag @a remove slf.lycagon_target
execute at @s rotated ~ 0 run function slf:fx/lycagon_pounce
playsound minecraft:entity.ravager.roar hostile @a[distance=..32] ~ ~ ~ 1.5 0.8
playsound minecraft:entity.generic.explode hostile @a[distance=..32] ~ ~ ~ 0.7 0.7
execute at @s as @a[gamemode=!creative,gamemode=!spectator,distance=..3] run damage @s 22 minecraft:mob_attack by @e[tag=slf.boss_lycagon,limit=1]
function slf:mob/boss/lycagon/hunt
