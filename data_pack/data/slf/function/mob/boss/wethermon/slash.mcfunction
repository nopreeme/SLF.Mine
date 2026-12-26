# Runs as Wethermon: Wind Slash. He sinks down with the blade at his hip; 18 ticks later it is drawn (slash_hit).
function slf:mob/boss/wethermon/play {pose:3}
execute at @s rotated ~ 0 run function slf:fx/wethermon_slash_warn
playsound minecraft:item.trident.return hostile @a[distance=..32] ~ ~ ~ 1.5 0.5
