# As the body's main bone, at it, when the blade comes down.
playsound minecraft:entity.player.attack.sweep hostile @a[distance=..24] ~ ~ ~ 1.4 0.6
execute positioned ~ ~1.9 ~ positioned ^ ^ ^2 run function slf:fx/wethermon_cut
