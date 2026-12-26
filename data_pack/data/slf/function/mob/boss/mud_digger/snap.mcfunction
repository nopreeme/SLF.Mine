# As the body's main bone, at it, when its jaws snap shut.
playsound minecraft:entity.ravager.attack hostile @a[distance=..24] ~ ~ ~ 1 0.7
execute positioned ~ ~1.5 ~ positioned ^ ^ ^1.8 rotated ~40 80 run function slf:fx/snap
