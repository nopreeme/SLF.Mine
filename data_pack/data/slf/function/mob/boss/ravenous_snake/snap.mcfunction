# As the head's main bone, at it, when its jaws snap shut.
playsound minecraft:entity.ravager.attack hostile @a[distance=..24] ~ ~ ~ 1 1.3
execute positioned ~ ~1.9 ~ positioned ^ ^ ^2.4 rotated ~40 80 run function slf:fx/snap
