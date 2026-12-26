# Runs as Wethermon the first time his health drops below 30%: he kneels, and wakes. 34 ticks later a shock wave goes out (awaken_hit).
tag @s add slf.phase2
data modify entity @s NoAI set value 1b
function slf:mob/boss/wethermon/play {pose:6}
execute at @s rotated ~ 0 run function slf:fx/wethermon_awaken_warn
tellraw @a[distance=..64] ["",{"text":"Wethermon wakes. ","color":"gray","italic":true},{"text":"Clear Sky Conquest!","color":"aqua","bold":true}]
playsound minecraft:block.beacon.activate hostile @a[distance=..48] ~ ~ ~ 2 0.6
