# Runs as Lycagon, a second before it leaps out of its shadow: it stops where it is and the ring shows what it will hit. A target it
# has not caught up with: it is there now. In its second phase its shadow is under everyone else near too, and in two more places.
execute unless entity @a[tag=slf.lycagon_target,distance=..3] at @a[tag=slf.lycagon_target,limit=1] run tp @s ~ ~ ~
execute at @s rotated ~ 0 run function slf:fx/lycagon_pounce_warn
execute at @s run playsound minecraft:entity.warden.nearby_closer hostile @a[distance=..32] ~ ~ ~ 2 1.2
execute unless entity @s[tag=slf.phase2] run return 0
execute at @s at @a[gamemode=!creative,gamemode=!spectator,tag=!slf.lycagon_target,distance=..24] run function slf:mob/boss/strike/place {kind:"claws",by:"lycagon",x:0,z:0}
execute at @s run function slf:mob/boss/strike/around {kind:"claws",by:"lycagon"}
execute at @s run function slf:mob/boss/strike/around {kind:"claws",by:"lycagon"}
execute at @s run function slf:mob/boss/strike/around {kind:"claws",by:"lycagon"}
