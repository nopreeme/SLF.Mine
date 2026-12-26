# Runs as Lycagon: it rears its head back and howls. 30 ticks later the howl goes out (howl_hit).
scoreboard players set @s slf.frame 0
execute at @s facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..32] feet run rotate @s ~ 0
data modify entity @s NoAI set value 1b
function slf:mob/boss/lycagon/play {pose:3}
execute at @s rotated ~ 0 run function slf:fx/lycagon_howl_warn
playsound minecraft:entity.wolf.growl hostile @a[distance=..48] ~ ~ ~ 2 0.5
