# As Ctarnidd's main bone, at it, when its beam strikes.
playsound minecraft:entity.elder_guardian.curse hostile @a[distance=..48] ~ ~ ~ 0.7 1.4
playsound minecraft:entity.warden.sonic_boom hostile @a[distance=..48] ~ ~ ~ 0.6 1.5
execute rotated ~ 0 run particle minecraft:end_rod ^ ^2.6 ^2.6 0.3 0.3 0.3 0.12 24
execute at @s rotated ~ 0 run function slf:vfx/ctarnidd_release
