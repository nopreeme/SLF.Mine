# As the body's main bone, at it, when its jaws snap shut.
playsound minecraft:entity.ravager.attack hostile @a[distance=..24] ~ ~ ~ 1 0.9
playsound minecraft:entity.wolf.growl hostile @a[distance=..24] ~ ~ ~ 1.4 0.5
execute positioned ~ ~1.6 ~ positioned ^ ^ ^2.2 run function slf:fx/lycagon_bite
