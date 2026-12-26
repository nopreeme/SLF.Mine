# Runs as Wethermon: Nimbus Fist. He draws his left hand back; 26 ticks later a hand of cloud strikes (fist_hit).
function slf:mob/boss/wethermon/play {pose:5}
execute at @s rotated ~ 0 run function slf:fx/wethermon_fist_warn
playsound minecraft:entity.breeze.charge hostile @a[distance=..32] ~ ~ ~ 2 0.5
