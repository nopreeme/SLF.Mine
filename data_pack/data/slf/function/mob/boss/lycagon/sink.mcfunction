# Runs as Lycagon: it melts into its shadow, where it can't be hurt. slf.frame counts the ticks (shadow).
tag @s add slf.sunk
scoreboard players set @s slf.frame 0
data merge entity @s {Invulnerable:1b,NoAI:1b,CustomNameVisible:0b}
function slf:mob/boss/lycagon/play {pose:4}
execute at @s rotated ~ 0 run function slf:fx/lycagon_sink
playsound minecraft:entity.enderman.teleport hostile @a[distance=..32] ~ ~ ~ 1 0.5
